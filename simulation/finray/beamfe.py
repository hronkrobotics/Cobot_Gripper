"""2D large-deflection beam frame solver with frictional contact. Units: mm, N, MPa.

Beams: co-rotational, two nodes, shear flexible (Timoshenko), any size of rotation.
Contact: beam nodes carry a surface point half a wall thickness off the centre line. That point
is pushed out of rigid rounded shapes (bar, block, edge, hard shell) by a stiff spring, with
Coulomb friction. The shapes move, the base of the finger stands still.
Axes: x = behind the pad plane, z = up the finger, rotation is positive from x to z.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

_GP, _GW = np.polynomial.legendre.leggauss(8)      # points through the wall for the softening law


class Rounded:
    """Rigid rounded box. Core half sizes a, b (0, 0 gives a round bar), corner radius r, turned by phi (rad)."""

    def __init__(self, c, r, a=0.0, b=0.0, phi=0.0):
        self.c = np.array(c, float)
        self.r, self.a, self.b, self.phi = r, a, b, phi

    def query(self, p):
        """gap, outward normal and surface curvature seen from the points p"""
        c, s = np.cos(self.phi), np.sin(self.phi)
        d = p - self.c
        lx, lz = c * d[:, 0] + s * d[:, 1], -s * d[:, 0] + c * d[:, 1]
        sx, sz = np.where(lx < 0, -1.0, 1.0), np.where(lz < 0, -1.0, 1.0)
        qx, qz = np.abs(lx) - self.a, np.abs(lz) - self.b
        corner = (qx > 0) & (qz > 0)
        rho = np.where(corner, np.hypot(qx, qz), np.maximum(qx, qz))
        safe = np.where(corner, np.maximum(rho, 1e-9), 1.0)
        nx = np.where(corner, qx / safe, (qx >= qz) * 1.0) * sx
        nz = np.where(corner, qz / safe, (qx < qz) * 1.0) * sz
        n = np.column_stack([c * nx - s * nz, s * nx + c * nz])
        return rho - self.r, n, np.where(corner, 1.0 / safe, 0.0)


class Pair:
    """Contact between some beam nodes (with half thickness h and outward normal n0) and one rigid shape."""

    def __init__(self, nodes, h, n0, trib, obj, mu, kc=300.0):
        self.nodes, self.h, self.n0 = np.asarray(nodes), np.asarray(h, float), np.asarray(n0, float)
        self.trib, self.obj, self.mu = np.asarray(trib, float), obj, mu
        self.kn, self.kt = kc * self.trib, 0.5 * kc * self.trib
        m = len(self.nodes)
        self.T, self.old, self.was = np.zeros(m), np.zeros((m, 2)), np.zeros(m, bool)

    def surface(self, X, q):
        u = q.reshape(-1, 3)[self.nodes]
        c, s = np.cos(u[:, 2]), np.sin(u[:, 2])
        a = np.column_stack([c * self.n0[:, 0] - s * self.n0[:, 1], s * self.n0[:, 0] + c * self.n0[:, 1]]) * self.h[:, None]
        return X[self.nodes] + u[:, :2] + a, a

    def forces(self, X, q):
        p, a = self.surface(X, q)
        g, n, cur = self.obj.query(p)
        act = g < 0
        N = np.where(act, -self.kn * g, 0.0)
        tau = np.column_stack([-n[:, 1], n[:, 0]])
        rel = p - self.obj.c
        T = np.where(self.was & act, self.T + self.kt * np.einsum('ij,ij->i', tau, rel - self.old), 0.0)
        lim = self.mu * N
        slip = np.abs(T) >= lim
        T = np.clip(T, -lim, lim)
        return p, a, g, n, tau, cur, act, N, T, slip

    def assemble(self, X, q):
        """generalised nodal forces (m, 3) and stiffness blocks (m, 3, 3) of the contact"""
        p, a, g, n, tau, cur, act, N, T, slip = self.forces(X, q)
        f = N[:, None] * n - T[:, None] * tau
        v = np.where((slip | ~self.was)[:, None], (-np.sign(T) * self.mu * self.kn)[:, None] * n, self.kt[:, None] * tau)
        v = np.where((~self.was)[:, None], 0.0, v)
        Kp = (np.einsum('i,ij,ik->ijk', self.kn, n, n) - np.einsum('i,ij,ik->ijk', N * cur, tau, tau)
              + np.einsum('ij,ik->ijk', tau, v) - np.einsum('i,ij,ik->ijk', T * cur, n, tau)) * act[:, None, None]
        J = np.zeros((len(a), 2, 3))
        J[:, 0, 0] = J[:, 1, 1] = 1.0
        J[:, 0, 2], J[:, 1, 2] = -a[:, 1], a[:, 0]
        F = np.einsum('ikj,ik->ij', J, f)
        K = np.einsum('iaj,iab,ibk->ijk', J, Kp, J)
        K[:, 2, 2] += np.einsum('ij,ij->i', a, f)
        return F, K

    def commit(self, X, q):
        p, a, g, n, tau, cur, act, N, T, slip = self.forces(X, q)
        self.T, self.old, self.was = T, p - self.obj.c, act

    def report(self, X, q):
        p, a, g, n, tau, cur, act, N, T, slip = self.forces(X, q)
        f = N[:, None] * n - T[:, None] * tau
        return dict(F=f.sum(0), N=N, T=T, p=p, g=g, act=act)


class Frame:
    """Plane frame. X nodes (n, 2), el elements (m, 2), t thickness, b width out of plane.
    gain > 1 makes an element stiffer (solid corners). eps0 switches on the softening law
    stress = E e / (1 + |e| / eps0)."""

    def __init__(self, X, el, t, b, E, nu=0.45, gain=None, eps0=None):
        self.X, self.el = np.asarray(X, float), np.asarray(el, int)
        m = len(self.el)
        self.t = np.broadcast_to(np.asarray(t, float), (m,)).copy()
        self.b = np.broadcast_to(np.asarray(b, float), (m,)).copy()
        self.E = np.broadcast_to(np.asarray(E, float), (m,)) * (1.0 if gain is None else np.asarray(gain, float))
        self.stiff = np.zeros(m, bool) if gain is None else np.asarray(gain) > 1.0
        self.nu, self.eps0 = nu, eps0
        d = self.X[self.el[:, 1]] - self.X[self.el[:, 0]]
        self.L0 = np.hypot(d[:, 0], d[:, 1])
        self.c0, self.s0 = d[:, 0] / self.L0, d[:, 1] / self.L0
        self.EA = self.E * self.b * self.t
        self.EI = self.E * self.b * self.t ** 3 / 12
        GA = 5 / 6 * self.EA / (2 * (1 + nu))
        self.ka = 3 * self.EI / (self.L0 * (1 + 12 * self.EI / (GA * self.L0 ** 2)))
        self.nd = 3 * len(self.X)
        self.dof = np.column_stack([3 * self.el[:, [0]] + [0, 1, 2], 3 * self.el[:, [1]] + [0, 1, 2]])
        self.pairs, self.fixed, self.fext = [], np.zeros(self.nd, bool), np.zeros(self.nd)
        self.damp, self.qref = 0.0, None
        self.umax = 4.0                            # largest move of a node in one iteration

    # ---- set-up ---------------------------------------------------------
    def fix(self, nodes, comps=(0, 1, 2)):
        for c in comps:
            self.fixed[3 * np.asarray(nodes) + c] = True
        self._pattern()

    def _pattern(self):
        self.free = np.flatnonzero(~self.fixed)
        self.num = -np.ones(self.nd, int)
        self.num[self.free] = np.arange(len(self.free))
        n = len(self.free)
        r = np.repeat(self.dof, 6, axis=1).ravel()
        c = np.tile(self.dof, (1, 6)).ravel()
        nb = np.arange(self.nd).reshape(-1, 3)
        rn, cn = np.repeat(nb, 3, axis=1).ravel(), np.tile(nb, (1, 3)).ravel()
        r, c = self.num[np.r_[r, rn]], self.num[np.r_[c, cn]]
        self.keep = (r >= 0) & (c >= 0)
        key = c[self.keep] * n + r[self.keep]
        uk, self.inv = np.unique(key, return_inverse=True)
        self.nnz, self.indices = len(uk), (uk % n).astype(np.int32)
        self.indptr = np.r_[0, np.cumsum(np.bincount(uk // n, minlength=n))].astype(np.int32)

    # ---- element forces ---------------------------------------------------
    def _section(self, e, k):
        if self.eps0 is None:
            z = np.zeros_like(e)
            return self.EA * e, self.EI * k, self.EA, z, self.EI
        y = 0.5 * self.t[:, None] * _GP
        w = 0.5 * self.t[:, None] * _GW * self.b[:, None]
        eps = e[:, None] - y * k[:, None]
        q = 1 + np.abs(eps) / self.eps0
        sg, Et = self.E[:, None] * eps / q, self.E[:, None] / q ** 2
        N, M = (w * sg).sum(1), -(w * sg * y).sum(1)
        a, b, c = (w * Et).sum(1), -(w * Et * y).sum(1), (w * Et * y * y).sum(1)
        lin = self.stiff
        return (np.where(lin, self.EA * e, N), np.where(lin, self.EI * k, M), np.where(lin, self.EA, a),
                np.where(lin, 0.0, b), np.where(lin, self.EI, c))

    def _kin(self, q):
        u = q.reshape(-1, 3)
        a, b = u[self.el[:, 0]], u[self.el[:, 1]]
        d = self.X[self.el[:, 1]] + b[:, :2] - self.X[self.el[:, 0]] - a[:, :2]
        ln = np.hypot(d[:, 0], d[:, 1])
        c, s = d[:, 0] / ln, d[:, 1] / ln
        db = np.arctan2(s * self.c0 - c * self.s0, c * self.c0 + s * self.s0)
        db += 2 * np.pi * np.round((0.5 * (a[:, 2] + b[:, 2]) - db) / (2 * np.pi))
        return ln, c, s, (ln - self.L0) / self.L0, (b[:, 2] - a[:, 2]) / self.L0, a[:, 2] + b[:, 2] - 2 * db

    def internal(self, q, tangent=True):
        ln, c, s, e, k, pa = self._kin(q)
        N, M, C11, C12, C22 = self._section(e, k)
        Ma = self.ka * pa
        o = np.zeros_like(c)
        r, z = np.stack([-c, -s, o, c, s, o], 1), np.stack([s, -c, o, -s, c, o], 1)
        B2 = np.array([0, 0, -1.0, 0, 0, 1.0])
        B3 = np.array([0, 0, 1.0, 0, 0, 1.0]) - 2 * z / ln[:, None]
        fe = N[:, None] * r + M[:, None] * B2 + Ma[:, None] * B3
        f = np.bincount(self.dof.ravel(), fe.ravel(), self.nd)
        if not tangent:
            return f, None
        rz = np.einsum('ij,ik->ijk', r, z)
        rb = np.einsum('ij,k->ijk', r, B2)
        K = ((C11 / self.L0)[:, None, None] * np.einsum('ij,ik->ijk', r, r)
             + (C12 / self.L0)[:, None, None] * (rb + rb.transpose(0, 2, 1))
             + (C22 / self.L0)[:, None, None] * np.outer(B2, B2)
             + self.ka[:, None, None] * np.einsum('ij,ik->ijk', B3, B3)
             + (N / ln)[:, None, None] * np.einsum('ij,ik->ijk', z, z)
             + (2 * Ma / ln ** 2)[:, None, None] * (rz + rz.transpose(0, 2, 1)))
        return f, K

    def residual(self, q, tangent=True):
        f, Ke = self.internal(q, tangent)
        R = f - self.fext
        Kn = np.zeros((len(self.X), 3, 3)) if tangent else None
        for pr in self.pairs:
            F, K = pr.assemble(self.X, q)
            np.subtract.at(R, (3 * pr.nodes[:, None] + np.arange(3)), F)
            if tangent:
                np.add.at(Kn, pr.nodes, K)
        if self.damp:
            R = R + self.damp * (q - self.qref)
            if tangent:
                Kn[:, [0, 1, 2], [0, 1, 2]] += self.damp
        if not tangent:
            return R, None
        data = np.bincount(self.inv, np.r_[Ke.ravel(), Kn.ravel()][self.keep], self.nnz)
        n = len(self.free)
        return R, sp.csc_matrix((data, self.indices, self.indptr), shape=(n, n))

    # ---- solution ---------------------------------------------------------
    def newton(self, q, tol=1e-6, maxit=25):
        """equilibrium from the guess q, returns (ok, q, iterations)"""
        R, K = self.residual(q)
        rn = np.linalg.norm(R[self.free])
        for it in range(maxit):
            if rn < tol:
                return True, q, it
            try:
                dx = spl.splu(K).solve(-R[self.free])
            except RuntimeError:
                return False, q, it
            if not np.all(np.isfinite(dx)):
                return False, q, it
            dq = np.zeros(self.nd)
            dq[self.free] = dx
            big = max(np.abs(dq.reshape(-1, 3)[:, :2]).max() / self.umax, np.abs(dq[2::3]).max() / 0.5)
            s = 1.0 / max(1.0, big)
            g0 = dx @ R[self.free]
            for _ in range(6):                       # energy line search, only acts when a step overshoots
                Rn, Kn = self.residual(q + s * dq)
                g1 = dx @ Rn[self.free]
                if abs(g1) <= 1.5 * abs(g0) or s < 0.02:
                    break
                s *= min(0.5, max(0.1, g0 / (g0 - g1))) if g0 * g1 < 0 else 0.4
            q, R, K = q + s * dq, Rn, Kn
            rn = np.linalg.norm(R[self.free])
        return rn < tol, q, maxit

    def newton_load(self, pair, q, F, tol=1e-6, maxit=30):
        """like newton, but the shape of this pair may move along x until it pushes with the force F"""
        start, dof, free = pair.obj.c[0], 3 * pair.nodes[:, None] + np.arange(3), self.free
        for it in range(maxit):
            R, K = self.residual(q)
            P, C = pair.assemble(self.X, q)
            g = P[:, 0].sum() - F
            if np.hypot(np.linalg.norm(R[free]), g) < tol:
                return True, q, it
            a, b = np.zeros(self.nd), np.zeros(self.nd)
            np.add.at(a, dof, -C[:, 0, :])                # push force against node movement
            np.add.at(b, dof, C[:, :, 0])                 # node forces against shape movement
            try:
                lu = spl.splu(K)
            except RuntimeError:
                break
            u, v = lu.solve(-R[free]), lu.solve(b[free])
            dc = -(g + a[free] @ u) / (a[free] @ v + C[:, 0, 0].sum())
            dq = np.zeros(self.nd)
            dq[free] = u + dc * v
            if not np.all(np.isfinite(dq)):
                break
            big = max(1.0, np.abs(dq.reshape(-1, 3)[:, :2]).max() / 2.0, np.abs(dq[2::3]).max() / 0.3, abs(dc) / 2.0)
            q = q + dq / big
            pair.obj.c[0] += dc / big
        pair.obj.c[0] = start
        return False, q, maxit

    def settle(self, q, c0=2.0, tol=1e-6, nmax=200):
        """finds a stable rest shape after a snap: Newton with a drag term that fades out"""
        c = c0
        for _ in range(nmax):
            self.damp, self.qref = c, q.copy()
            ok, q2, it = self.newton(q, tol, 20)
            self.damp = 0.0
            if not ok:
                c *= 5
                if c > 1e5:
                    return False, q
                continue
            move = np.abs(q2 - q).max()
            q = q2
            if it <= 5:
                c *= 0.4
            if c < 1e-3 and move < 5e-2:
                ok, q3, _ = self.newton(q, tol, 25)
                if ok:
                    return True, q3
                c = 0.05
        return False, q

    def push(self, obj, direction, dmax, stop, ds0=0.4, dsmax=1.0, dsmin=0.02, q0=None):
        """moves obj along direction by up to dmax. stop(row) ends the run. Returns a list of rows
        (d, q, reports of all pairs). q0 carries on from an earlier run."""
        direction = np.asarray(direction, float)
        q = np.zeros(self.nd) if q0 is None else q0.copy()
        c0, d, ds = obj.c.copy(), 0.0, ds0
        rows = [dict(d=0.0, q=q.copy(), rep=[p.report(self.X, q) for p in self.pairs], snap=False)]
        dq = np.zeros(self.nd)
        last = ds
        while d < dmax - 1e-9:
            step = min(ds, dmax - d)
            obj.c = c0 + (d + step) * direction
            ok, q2, it = self.newton(q + dq * step / last)
            if not ok:
                ok, q2, it = self.newton(q)
            snap = False
            if not ok:
                if step > dsmin:
                    ds = step * 0.35
                    continue
                ok, q2 = self.settle(q)
                snap = True
                if not ok:
                    obj.c = c0 + d * direction
                    rows[-1]['fail'] = True
                    break
            dq, last = (q2 - q) * (not snap), step
            q, d = q2, d + step
            for p in self.pairs:
                p.commit(self.X, q)
            row = dict(d=d, q=q.copy(), rep=[p.report(self.X, q) for p in self.pairs], snap=snap)
            rows.append(row)
            if stop(row):
                break
            if it <= 5:
                ds = min(ds * 1.4, dsmax)
            elif it > 10:
                ds = max(ds * 0.6, dsmin)
        return rows

    # ---- results ----------------------------------------------------------
    def strain(self, q):
        """largest fibre strain of each element (tension or squeeze), and its axial part"""
        ln, c, s, e, k, pa = self._kin(q)
        # the end moments differ from the mean by Ma, so use the larger end
        ke = np.abs(k) + np.abs(self.ka * pa) / self.EI
        return np.where(self.stiff, 0.0, np.abs(e) + ke * self.t / 2), np.where(self.stiff, 0.0, e)

    def axial(self, q):
        ln, c, s, e, k, pa = self._kin(q)
        return self._section(e, k)[0]

    def lowest(self, q):
        """lowest eigenvalue of the symmetric tangent stiffness, a sign change marks buckling"""
        _, K = self.residual(q)
        K = ((K + K.T) / 2).toarray()
        D = np.sqrt(np.abs(np.diag(K)))
        return np.linalg.eigvalsh(K / np.outer(D, D))[0]


def line_nodes(p, q, h):
    """points from p to q about h apart, ends included"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    n = max(1, int(np.ceil(np.hypot(*(q - p)) / h - 1e-9)))
    return p + (q - p) * np.linspace(0, 1, n + 1)[:, None]


class Builder:
    """collects poly-lines into one frame, joins points that coincide"""

    def __init__(self):
        self.X, self.el, self.t, self.gain, self.tag = [], [], [], [], []
        self.key = {}

    def node(self, p):
        p = float(p[0]), float(p[1])
        k = round(p[0], 6), round(p[1], 6)
        if k not in self.key:
            self.key[k] = len(self.X)
            self.X.append(p)
        return self.key[k]

    def path(self, pts, t, tag, gain=1.0):
        ids = [self.node(p) for p in pts]
        t = np.broadcast_to(np.asarray(t, float), (len(ids) - 1,))
        gain = np.broadcast_to(np.asarray(gain, float), (len(ids) - 1,))
        for a, b, tt, g in zip(ids[:-1], ids[1:], t, gain):
            self.el.append((a, b)); self.t.append(tt); self.gain.append(g); self.tag.append(tag)
        return np.array(ids)

    def frame(self, b, E, nu=0.45, eps0=None):
        f = Frame(np.array(self.X), np.array(self.el), np.array(self.t), b, E, nu, np.array(self.gain), eps0)
        f.tag = np.array(self.tag)
        return f
