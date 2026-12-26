"""3D solid check: the 6-node triangle mesh of solidfe.py pulled out along y into 18-node wedges.

Used to settle two things the 2D models cannot: how much the 27 mm width stiffens the walls
(plane stress or plane strain), and the stiffness against a sideways push.
Small or large displacement (Green strain, Hooke's law). Units: mm, N, MPa.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from solidfe import _G3, _E3, _W3, _dshape


def _shape(r, s):
    t = 1 - r - s
    return np.array([t * (2 * t - 1), r * (2 * r - 1), s * (2 * s - 1), 4 * t * r, 4 * r * s, 4 * s * t])


class Solid3:
    """X2, T2 is the 2D mesh, ys the layer limits along y (each layer is quadratic)"""

    def __init__(self, X2, T2, ys, E, nu):
        yn = np.sort(np.r_[ys, 0.5 * (np.array(ys[1:]) + np.array(ys[:-1]))])
        n2, ny = len(X2), len(yn)
        self.X = np.column_stack([np.tile(X2[:, 0], ny), np.repeat(yn, n2), np.tile(X2[:, 1], ny)])
        self.yn, self.n2 = yn, n2
        el = []
        for k in range(len(ys) - 1):
            el.append(np.hstack([T2 + n2 * (2 * k), T2 + n2 * (2 * k + 1), T2 + n2 * (2 * k + 2)]))
        self.T = np.vstack(el)
        m = len(self.T)
        self.nd = 3 * len(self.X)
        E = np.broadcast_to(np.asarray(E, float), (len(T2),))
        E = np.tile(E, len(ys) - 1)
        lam, mu = E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))
        self.D = np.zeros((m, 6, 6))
        for i in range(3):
            for j in range(3):
                self.D[:, i, j] = lam
            self.D[:, i, i] += 2 * mu
            self.D[:, 3 + i, 3 + i] = mu
        dN, w = [], []
        for r, s in _G3:
            N2, d2 = _shape(r, s), _dshape(r, s)
            for t, wt in zip(_E3, _W3):
                l = np.array([t * (t - 1) / 2, 1 - t * t, t * (t + 1) / 2])
                dl = np.array([t - 0.5, -2 * t, t + 0.5])
                d = np.zeros((18, 3))
                for k in range(3):
                    d[6 * k:6 * k + 6, 0] = d2[:, 0] * l[k]
                    d[6 * k:6 * k + 6, 1] = d2[:, 1] * l[k]
                    d[6 * k:6 * k + 6, 2] = N2 * dl[k]
                J = np.einsum('ai,eaj->eij', d, self.X[self.T])
                det = np.linalg.det(J)
                dN.append(np.einsum('eij,aj->eai', np.linalg.inv(J), d))
                w.append(np.abs(det) / 6 * wt)
        self.dN, self.w = np.stack(dN, 1), np.stack(w, 1)
        self.dof = (3 * self.T[:, :, None] + np.arange(3)).reshape(m, 54)
        self.fixed = np.zeros(self.nd, bool)
        self.vol = self.w.sum()

    def fix(self, nodes, comps=(0, 1, 2)):
        for c in comps:
            self.fixed[3 * np.asarray(nodes) + c] = True

    def residual(self, u, tangent=True):
        dN, m, g = self.dN, len(self.T), self.dN.shape[1]
        F = np.eye(3) + np.einsum('eai,egaj->egij', u.reshape(-1, 3)[self.T], dN, optimize=True)
        C = np.einsum('egki,egkj->egij', F, F, optimize=True)
        e = np.stack([0.5 * (C[..., 0, 0] - 1), 0.5 * (C[..., 1, 1] - 1), 0.5 * (C[..., 2, 2] - 1),
                      C[..., 0, 1], C[..., 1, 2], C[..., 0, 2]], -1)
        s = np.einsum('eij,egj->egi', self.D, e)
        B = np.zeros((m, g, 6, 54))
        for i in range(3):
            Fi = F[..., i, :]
            for r, (a, b) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
                B[..., r, i::3] = Fi[..., a, None] * dN[..., b] + (Fi[..., b, None] * dN[..., a] if a != b else 0.0)
        R = np.bincount(self.dof.ravel(), np.einsum('eg,egij,egi->ej', self.w, B, s, optimize=True).ravel(), self.nd)
        if not tangent:
            return R, None
        DB = np.einsum('eij,egjk->egik', self.D, B, optimize=True) * self.w[..., None, None]
        Ke = np.einsum('egij,egik->ejk', B, DB, optimize=True)
        S = np.empty((m, g, 3, 3))
        for r, (a, b) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
            S[..., a, b] = S[..., b, a] = s[..., r] * self.w
        G = np.einsum('egai,egij,egbj->eab', dN, S, dN, optimize=True)
        for i in range(3):
            Ke[:, i::3, i::3] += G
        r, c = np.repeat(self.dof, 54, 1).ravel(), np.tile(self.dof, (1, 54)).ravel()
        num = -np.ones(self.nd, int)
        num[self.free] = np.arange(len(self.free))
        r, c = num[r], num[c]
        k = (r >= 0) & (c >= 0)
        n = len(self.free)
        return R, sp.csc_matrix((Ke.ravel()[k], (r[k], c[k])), shape=(n, n))

    def linear(self, given):
        """small displacement answer for prescribed dofs {dof: value}, returns u and the reactions"""
        u = np.zeros(self.nd)
        d = np.array(list(given), int)
        self.fixed[d] = True
        self.free = np.arange(self.nd)
        _, K = self.residual(np.zeros(self.nd))
        self.free = np.flatnonzero(~self.fixed)
        u[d] = list(given.values())
        rhs = -(K @ u)[self.free]
        A = K[self.free][:, self.free]
        u[self.free] = spl.splu(A, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True)).solve(rhs)
        self.fixed[d] = False
        return u, K @ u
