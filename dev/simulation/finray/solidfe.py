"""Second, independent solver: 2D solid elements (6-node triangles, gmsh mesh), large rotations.

Total Lagrangian, Green strain with Hooke's law, plane stress or plane strain. Contact is
integrated along the element edges with a penalty and Coulomb friction. It shares no element,
contact or solver code with beamfe.py, only the rigid shapes. Units: mm, N, MPa.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

# 6-node triangle: corner 1, 2, 3 then mid sides 12, 23, 31
_G3 = np.array([[1 / 6, 1 / 6], [2 / 3, 1 / 6], [1 / 6, 2 / 3]])
_E3 = np.array([-np.sqrt(0.6), 0.0, np.sqrt(0.6)])
_W3 = np.array([5 / 9, 8 / 9, 5 / 9])


def _dshape(r, s):
    t = 1 - r - s
    return np.array([[1 - 4 * t, 1 - 4 * t], [4 * r - 1, 0], [0, 4 * s - 1],
                     [4 * (t - r), -4 * r], [4 * s, 4 * r], [-4 * s, 4 * (t - s)]])


def mesh_polygon(poly, h, hmin=None, near=None, simplify=0.01):
    """second order triangles for a shapely polygon. near = list of (x, z, radius, size) for finer spots"""
    import gmsh
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber('General.Terminal', 0)
    gmsh.option.setNumber('General.NumThreads', 1)
    gmsh.model.add('m')
    poly = poly.simplify(simplify)
    loops = []
    for ring in [poly.exterior] + list(poly.interiors):
        c = np.array(ring.coords)[:-1]
        keep = np.hypot(*(c - np.roll(c, 1, 0)).T) > 1e-6
        c = c[keep]
        pt = [gmsh.model.geo.addPoint(x, z, 0) for x, z in c]
        ln = [gmsh.model.geo.addLine(pt[i], pt[(i + 1) % len(pt)]) for i in range(len(pt))]
        loops.append(gmsh.model.geo.addCurveLoop(ln))
    gmsh.model.geo.addPlaneSurface(loops)
    gmsh.model.geo.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeFromPoints', 0)
    gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary', 0)
    gmsh.option.setNumber('Mesh.MeshSizeMax', h)
    gmsh.option.setNumber('Mesh.MeshSizeMin', hmin or h * 0.3)
    fields = []
    for x, z, r, size in near or []:
        f = gmsh.model.mesh.field.add('Ball')
        for k, v in dict(XCenter=x, YCenter=z, Radius=r, Thickness=r, VIn=size, VOut=h).items():
            gmsh.model.mesh.field.setNumber(f, k, v)
        fields.append(f)
    if fields:
        f = gmsh.model.mesh.field.add('Min')
        gmsh.model.mesh.field.setNumbers(f, 'FieldsList', fields)
        gmsh.model.mesh.field.setAsBackgroundMesh(f)
    gmsh.option.setNumber('Mesh.Algorithm', 6)
    gmsh.model.mesh.generate(2)
    gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    _, _, en = gmsh.model.mesh.getElements(2)
    X = xyz.reshape(-1, 3)[:, :2]
    look = np.zeros(int(tags.max()) + 1, int)
    look[tags.astype(int)] = np.arange(len(tags))
    T = look[en[0].astype(int)].reshape(-1, 6)
    gmsh.finalize()
    used = np.unique(T)
    ren = np.zeros(len(X), int)
    ren[used] = np.arange(len(used))
    X, T = X[used], ren[T]
    a, b, c = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
    flip = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) < 0
    T[flip] = T[flip][:, [0, 2, 1, 5, 4, 3]]
    return X, T


class Touch:
    """edges (k, 3) of the solid that may touch one rigid shape, 3 points per edge"""

    def __init__(self, X, edges, width, obj, mu, kc=300.0):
        self.e, self.obj, self.mu = edges, obj, mu
        x = _E3
        self.N = np.stack([x * (x - 1) / 2, x * (x + 1) / 2, 1 - x * x], 1)         # end, end, middle
        L = np.hypot(*(X[edges[:, 1]] - X[edges[:, 0]]).T)
        self.w = (np.outer(L / 2, _W3)).ravel()
        self.kn, self.kt = kc * self.w, 0.5 * kc * self.w
        self.width = width
        m = len(self.w)
        self.T, self.old, self.was = np.zeros(m), np.zeros((m, 2)), np.zeros(m, bool)

    def state(self, x):
        p = np.einsum('ga,eai->egi', self.N, x[self.e]).reshape(-1, 2)
        g, n, cur = self.obj.query(p)
        act = g < 0
        P = np.where(act, -self.kn * g, 0.0)
        tau = np.column_stack([-n[:, 1], n[:, 0]])
        rel = p - self.obj.c
        T = np.where(self.was & act, self.T + self.kt * np.sum(tau * (rel - self.old), 1), 0.0)
        lim = self.mu * P
        slip = np.abs(T) >= lim
        return p, g, n, tau, cur, act, P, np.clip(T, -lim, lim), slip

    def add(self, x, R, trip):
        p, g, n, tau, cur, act, P, T, slip = self.state(x)
        f = P[:, None] * n - T[:, None] * tau
        i = np.flatnonzero(act)
        if len(i) == 0:
            return
        nodes = np.repeat(self.e, 3, axis=0)[i]
        N = np.tile(self.N, (len(self.e), 1))[i]
        np.subtract.at(R, (2 * nodes[:, :, None] + np.arange(2)), N[:, :, None] * f[i][:, None, :])
        v = np.where((slip | ~self.was)[:, None], (-np.sign(T) * self.mu * self.kn)[:, None] * n, self.kt[:, None] * tau)
        v[~self.was] = 0.0
        K = (np.einsum('i,ij,ik->ijk', self.kn, n, n) - np.einsum('i,ij,ik->ijk', P * cur, tau, tau)
             + np.einsum('ij,ik->ijk', tau, v) - np.einsum('i,ij,ik->ijk', T * cur, n, tau))[i]
        Ke = np.einsum('ga,gb,gij->gaibj', N, N, K).reshape(len(i), 6, 6)
        d = (2 * nodes[:, :, None] + np.arange(2)).reshape(len(i), 6)
        trip.append((np.repeat(d, 6, 1).ravel(), np.tile(d, (1, 6)).ravel(), Ke.ravel()))

    def commit(self, x):
        p, g, n, tau, cur, act, P, T, slip = self.state(x)
        self.T, self.old, self.was = T, p - self.obj.c, act

    def report(self, x):
        p, g, n, tau, cur, act, P, T, slip = self.state(x)
        f = P[:, None] * n - T[:, None] * tau
        return dict(F=f.sum(0), N=P, p=p, act=act, g=g, w=self.w)


class Solid:
    def __init__(self, poly, width, E, nu=0.45, plane='stress', h=0.7, near=None, mesh=None):
        self.X, self.T = mesh if mesh is not None else mesh_polygon(poly, h, near=near)
        self.width = width
        self.nd = 2 * len(self.X)
        m = len(self.T)
        E = np.broadcast_to(np.asarray(E, float), (m,))
        if plane == 'stress':
            a, b, c = E / (1 - nu ** 2), E * nu / (1 - nu ** 2), E / (2 * (1 + nu))
        else:
            k = E / ((1 + nu) * (1 - 2 * nu))
            a, b, c = k * (1 - nu), k * nu, E / (2 * (1 + nu))
        self.D = np.zeros((m, 3, 3))
        self.D[:, 0, 0] = self.D[:, 1, 1] = a
        self.D[:, 0, 1] = self.D[:, 1, 0] = b
        self.D[:, 2, 2] = c
        self.plane, self.nu, self.E = plane, nu, E
        dN, w = [], []
        for r, s in _G3:
            d = _dshape(r, s)
            J = np.einsum('ai,eaj->eij', d, self.X[self.T])
            det = np.linalg.det(J)
            dN.append(np.einsum('eij,aj->eai', np.linalg.inv(J), d))
            w.append(det / 6 * width)
        self.dN, self.w = np.stack(dN, 1), np.stack(w, 1)             # (m, 3, 6, 2), (m, 3)
        self.dof = (2 * self.T[:, :, None] + np.arange(2)).reshape(m, 12)
        self.rows, self.cols = np.repeat(self.dof, 12, 1).ravel(), np.tile(self.dof, (1, 12)).ravel()
        self.fixed = np.zeros(self.nd, bool)
        self.touch, self.fext = [], np.zeros(self.nd)
        self.area = self.w.sum() / width
        self._boundary()

    def _boundary(self):
        e = np.vstack([self.T[:, [0, 1, 3]], self.T[:, [1, 2, 4]], self.T[:, [2, 0, 5]]])
        k = np.sort(e[:, :2], 1)
        _, first, count = np.unique(k, axis=0, return_index=True, return_counts=True)
        self.edges = e[first[count == 1]]                                   # seen once = outside edge
        a, b = self.X[self.edges[:, 0]], self.X[self.edges[:, 1]]
        t = b - a
        self.normal = np.column_stack([t[:, 1], -t[:, 0]]) / np.hypot(t[:, 0], t[:, 1])[:, None]
        self.mid = 0.5 * (a + b)

    def fix(self, pick, comps=(0, 1)):
        nodes = np.flatnonzero(pick(self.X[:, 0], self.X[:, 1]))
        for c in comps:
            self.fixed[2 * nodes + c] = True
        return nodes

    def add_touch(self, pick, obj, mu, kc=300.0):
        sel = pick(self.mid[:, 0], self.mid[:, 1], self.normal[:, 0], self.normal[:, 1])
        self.touch.append(Touch(self.X, self.edges[sel], self.width, obj, mu, kc))
        return self.touch[-1]

    def _strain(self, u):
        F = np.eye(2) + np.einsum('eai,egaj->egij', u.reshape(-1, 2)[self.T], self.dN)
        C = np.einsum('egki,egkj->egij', F, F)
        e = np.stack([0.5 * (C[..., 0, 0] - 1), 0.5 * (C[..., 1, 1] - 1), C[..., 0, 1]], -1)
        return F, e

    def residual(self, u, tangent=True):
        F, e = self._strain(u)
        s = np.einsum('eij,egj->egi', self.D, e)
        dN = self.dN
        B = np.zeros(dN.shape[:2] + (3, 12))
        for i in (0, 1):
            Fi = F[..., i, :]
            B[..., 0, i::2] = Fi[..., 0, None] * dN[..., 0]
            B[..., 1, i::2] = Fi[..., 1, None] * dN[..., 1]
            B[..., 2, i::2] = Fi[..., 0, None] * dN[..., 1] + Fi[..., 1, None] * dN[..., 0]
        fe = np.einsum('eg,egij,egi->ej', self.w, B, s)
        R = np.bincount(self.dof.ravel(), fe.ravel(), self.nd) - self.fext
        trip = []
        x = self.X + u.reshape(-1, 2)
        for t in self.touch:
            t.add(x, R, trip)
        if not tangent:
            return R, None
        DB = np.einsum('eij,egjk->egik', self.D, B) * self.w[..., None, None]
        Ke = np.einsum('egij,egik->ejk', B, DB, optimize=True)
        S = np.stack([np.stack([s[..., 0], s[..., 2]], -1), np.stack([s[..., 2], s[..., 1]], -1)], -2) * self.w[..., None, None]
        G = np.einsum('egai,egij,egbj->eab', dN, S, dN, optimize=True)
        Ke[:, 0::2, 0::2] += G
        Ke[:, 1::2, 1::2] += G
        r, c, v = [self.rows], [self.cols], [Ke.ravel()]
        for a, b, k in trip:
            r.append(a); c.append(b); v.append(k)
        K = sp.csc_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), shape=(self.nd, self.nd))
        fr = self.free
        return R, K[fr][:, fr]

    def solve(self, u, tol=1e-5, maxit=20):
        self.free = np.flatnonzero(~self.fixed)
        R, K = self.residual(u)
        for it in range(maxit):
            rn = np.linalg.norm(R[self.free])
            if rn < tol:
                return True, u, it
            dx = spl.splu(K, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True)).solve(-R[self.free])
            if not np.all(np.isfinite(dx)) or np.abs(dx).max() > 80:
                return False, u, it
            s = min(1.0, 5.0 / np.abs(dx).max())
            g0 = dx @ R[self.free]
            for _ in range(5):
                un = u.copy()
                un[self.free] += s * dx
                Rn, Kn = self.residual(un)
                g1 = dx @ Rn[self.free]
                if abs(g1) <= 1.5 * abs(g0) or s < 0.05:
                    break
                s *= 0.4
            u, R, K = un, Rn, Kn
        return np.linalg.norm(R[self.free]) < tol, u, maxit

    def push(self, obj, direction, steps, stop=None, log=None, u0=None):
        """moves obj through the list of travel values, halves a step that does not converge. u0 carries on
        from an earlier run"""
        direction = np.asarray(direction, float)
        c0, u, d = obj.c.copy(), np.zeros(self.nd) if u0 is None else u0.copy(), 0.0
        rows = [dict(d=0.0, u=u.copy(), rep=[t.report(self.X + u.reshape(-1, 2)) for t in self.touch])]
        du, last = np.zeros(self.nd), 1.0
        todo = list(steps)
        while todo:
            t = todo[0]
            obj.c = c0 + t * direction
            ok, u2, it = self.solve(u + du * ((t - d) / last if last > 1e-6 else 0.0))
            if not ok:
                ok, u2, it = self.solve(u)
            if not ok:
                if t - d < 0.02:
                    rows[-1]['fail'] = True
                    break
                todo.insert(0, 0.5 * (d + t))
                continue
            todo.pop(0)
            du, last = u2 - u, t - d
            u, d = u2, t
            x = self.X + u.reshape(-1, 2)
            for c in self.touch:
                c.commit(x)
            rows.append(dict(d=d, u=u.copy(), rep=[c.report(x) for c in self.touch]))
            if log:
                log(rows[-1], it)
            if stop and stop(rows[-1]):
                break
        return rows

    def principal(self, u):
        """largest absolute principal strain (Green) and principal stress per element"""
        F, e = self._strain(u)
        s = np.einsum('eij,egj->egi', self.D, e)
        m, r = 0.5 * (e[..., 0] + e[..., 1]), np.sqrt((0.5 * (e[..., 0] - e[..., 1])) ** 2 + (0.5 * e[..., 2]) ** 2)
        ms, rs = 0.5 * (s[..., 0] + s[..., 1]), np.sqrt((0.5 * (s[..., 0] - s[..., 1])) ** 2 + s[..., 2] ** 2)
        big = np.maximum(np.abs(m + r), np.abs(m - r)).max(1)
        return big, (ms + rs).max(1), (ms - rs).min(1)

    def centre(self):
        return self.X[self.T[:, :3]].mean(1)
