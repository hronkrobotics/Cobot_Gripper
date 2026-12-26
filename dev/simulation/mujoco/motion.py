"""Arm moves: a tool path with rounded corners, inverse kinematics along it, then the fastest timing that keeps
every joint and the tool inside its speed and acceleration limits."""
import math

import numpy as np

import arm_model
from common import MM, RAD, from_rotvec, rotvec

K_ROT = 0.20                                            # metres of path per radian of turning


class Limits:
    def __init__(self, c):
        self.v = arm_model.V_MAX * c['speed_fraction'] * .985       # a little under the cap, the servo needs the rest
        self.a = np.full(6, c['joint_acc_deg_s2'] * RAD)
        self.vt, self.at = c['tool_speed_mm_s'] * MM, c['tool_acc_mm_s2'] * MM
        self.slow, self.box = c['slow_mm_s'] * MM, c['smoothing_s']


class Way:
    """tool pose on a path. blend = corner radius (m). slow = distance (m) before this point that is driven slowly"""
    def __init__(self, p, R, blend=0.0, slow=0.0, slow_after=0.0):
        self.p, self.R, self.blend, self.slow, self.slow_after = np.array(p, float), np.array(R, float), blend, slow, slow_after


def sample(ways, ds=2.0 * MM):
    """points along the path: position, rotation, slow flag"""
    P, Rs, S = [], [], []
    n = len(ways) - 1
    L = [np.linalg.norm(ways[i + 1].p - ways[i].p) for i in range(n)]
    W = [rotvec(ways[i].R.T @ ways[i + 1].R) for i in range(n)]
    r = [0.0] + [min(ways[i].blend, .48 * L[i - 1], .48 * L[i]) for i in range(1, n)] + [0.0]
    sm = lambda t: t * t * (3 - 2 * t)

    def add(p, i, t):
        P.append(p)
        Rs.append(ways[i].R @ from_rotvec(W[i] * sm(min(max(t, 0), 1))))
        S.append((1 - t) * L[i] < ways[i + 1].slow or t * L[i] < ways[i].slow_after)

    for i in range(n):
        a, b, l = ways[i].p, ways[i + 1].p, L[i]
        ang = np.linalg.norm(W[i])
        t0, t1 = (r[i] / l, 1 - r[i + 1] / l) if l > 1e-9 else (0.0, 1.0)
        k = max(2, int(math.ceil(max(l * (t1 - t0), ang * K_ROT) / ds)) + 1)
        for t in np.linspace(t0, t1, k)[0 if i == 0 else 1:]:
            add(a + (b - a) * t, i, t)
        if i < n - 1 and r[i + 1] > 0:                              # round the corner
            c, q = b - (b - a) / l * r[i + 1], b + (ways[i + 2].p - b) / L[i + 1] * r[i + 1]
            for u in np.linspace(0, 1, max(4, int(2 * r[i + 1] / ds)))[1:]:
                p = (1 - u) ** 2 * c + 2 * u * (1 - u) * b + u * u * q
                if u < .5:
                    add(p, i, 1 - r[i + 1] / l * (1 - 2 * u))
                else:
                    add(p, i + 1, r[i + 1] / L[i + 1] * (2 * u - 1))
    return np.array(P), np.array(Rs), np.array(S)


def follow(P, Rs, q0, Binv, limit=arm_model.LIMIT):
    """joint angles along sampled poses, staying on the arm posture of q0. None if a pose is out of reach."""
    Q, q = np.empty((len(P), 6)), np.array(q0, float)
    T = np.eye(4)
    for i in range(len(P)):
        T[:3, :3], T[:3, 3] = Rs[i], P[i]
        s = arm_model.ik_near(Binv @ T, q)
        if s is None or np.abs(s - q).max() > .35:
            return None
        Q[i] = q = s
    return Q


def timing(Q, P, slow, lim):
    """joint angles every millisecond. The path is only sampled, so a sharp corner can end up over the acceleration limit:
    then the timing is made again with less, until the finished move keeps the limits of the joints and of the tool"""
    share = .95
    for _ in range(6):
        q, p = scaled(Q, P, slow, lim, share)
        if len(q) < 4:
            break
        top = 1e6 * max((np.abs(np.diff(q, 2, axis=0)).max(0) / lim.a).max(), np.linalg.norm(np.diff(p, 2, axis=0), axis=1).max() / lim.at)
        if top <= 1:
            break
        share *= .99 / top
    return q


def scaled(Q, P, slow, lim, share):
    """joint angles and tool position every millisecond with this share of the acceleration limits.
    One backward and one forward pass over the path (time optimal scaling)"""
    d = np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), np.abs(np.diff(Q, axis=0)).max(1) * K_ROT)
    keep = np.r_[True, d > 1e-7]
    Q, P, slow = Q[keep], P[keep], slow[keep]
    if len(Q) < 3:
        return np.repeat(Q[:1], 2, 0), np.repeat(P[:1], 2, 0)
    d = np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), np.abs(np.diff(Q, axis=0)).max(1) * K_ROT)
    s = np.r_[0, np.cumsum(d)]
    # uniform grid
    n = max(8, int(s[-1] / .0025))
    g = np.linspace(0, s[-1], n + 1)
    Y = np.column_stack([np.interp(g, s, Q[:, j]) for j in range(6)] + [np.interp(g, s, P[:, j]) for j in range(3)])
    h = g[1]
    Yp = np.vstack([Y[:1], Y, Y[-1:]])
    k = np.array([1, 2, 1]) / 4
    Yf = np.column_stack([np.convolve(Yp[:, j], k, 'valid') for j in range(9)])
    Yf[0], Yf[-1] = Y[0], Y[-1]
    D1, D2 = np.gradient(Yf, h, axis=0), np.gradient(np.gradient(Yf, h, axis=0), h, axis=0)
    q1, q2 = np.abs(D1[:, :6]) + 1e-9, np.abs(D2[:, :6])
    p1, p2 = np.linalg.norm(D1[:, 6:], axis=1) + 1e-9, np.linalg.norm(D2[:, 6:], axis=1)
    lim1, lim2 = np.column_stack([q1, p1]), np.column_stack([q2, p2])
    a = np.r_[lim.a, lim.at] * share
    x = np.minimum((np.r_[lim.v, lim.vt] / lim1).min(1) ** 2, (.6 * a / (lim2 + 1e-9)).min(1))
    sl = np.interp(g, s, slow.astype(float)) > .5
    x[sl] = np.minimum(x[sl], (lim.slow / p1[sl]) ** 2)
    x[0] = x[-1] = 0.0
    for i in range(n - 1, -1, -1):
        x[i] = min(x[i], x[i + 1] + 2 * h * ((a - lim2[i + 1] * x[i + 1]) / lim1[i + 1]).min())
    for i in range(n):
        x[i + 1] = min(x[i + 1], x[i] + 2 * h * ((a - lim2[i] * x[i]) / lim1[i]).min())
    v = np.sqrt(x)
    dt = 2 * h / (v[1:] + v[:-1])
    t = np.r_[0, np.cumsum(dt)]
    tt = np.arange(0, t[-1], 1e-3)
    i = np.clip(np.searchsorted(t, tt, 'right') - 1, 0, n - 1)
    u = tt - t[i]
    sg = g[i] + v[i] * u + .5 * (v[i + 1] - v[i]) / dt[i] * u * u
    q = np.column_stack([np.interp(sg, g, Yf[:, j]) for j in range(9)])
    m = int(lim.box * 1000)                                        # moving average takes the jerk out
    q = np.vstack([np.repeat(Y[:1], m, 0), q, np.repeat(Y[-1:], m, 0)])
    c = np.cumsum(np.vstack([np.zeros(9), q - Y[0]]), axis=0)
    q = (c[m:] - c[:-m]) / m + Y[0]
    return q[:, :6], q[:, 6:]


def joint_move(q0, q1, lim):
    """straight move in joint space"""
    n = max(20, int(np.abs(q1 - q0).max() / .01))
    Q = q0 + (q1 - q0) * np.linspace(0, 1, n)[:, None]
    P = np.zeros((n, 3))
    P[:, 0] = np.linspace(0, np.abs(q1 - q0).max() * K_ROT, n)
    fast = Limits.__new__(Limits)
    fast.__dict__.update(lim.__dict__, vt=9.0, at=99.0)
    return timing(Q, P, np.zeros(n, bool), fast)


def self_test():
    """a pick shaped move: checks that speed, acceleration and end points are kept"""
    from common import load, rot
    lim = Limits(load('scene')['limits'])
    sc = load('scene')['robot']
    B = np.eye(4)
    B[:3, :3], B[:3, 3] = rot('z', sc['yaw_deg'] * RAD), np.array([*sc['axis_xy'], sc['mount_z'] + 6.5]) * MM
    Binv = np.linalg.inv(B)
    down = lambda a: rot('z', a) @ np.diag([1., -1, -1])
    w = [Way((.43, .18, 1.03), down(.2)), Way((.43, .18, 1.14), down(.2), .04), Way((.54, .40, 1.14), down(1.9), .04), Way((.54, .40, 1.03), down(1.9), 0, .02)]
    P, R, S = sample(w)
    q0 = arm_model.ik_near(Binv @ np.block([[R[0], P[0][:, None]], [np.zeros((1, 3)), 1]]), np.radians([-83, 10, 116, -37, -90, 107]))
    Q = follow(P, R, q0, Binv)
    q = timing(Q, P, S, lim)
    v, a = np.gradient(q, 1e-3, axis=0), np.gradient(np.gradient(q, 1e-3, axis=0), 1e-3, axis=0)
    X = np.array([(B @ arm_model.fk(x))[:3, 3] for x in q[::5]])
    sp = np.linalg.norm(np.gradient(X, 5e-3, axis=0), axis=1)
    dev = max(np.linalg.norm(P - x, axis=1).min() for x in X)
    return dict(time_s=len(q) / 1000, joint_speed_deg_s=float(np.degrees(np.abs(v).max())), joint_acc_deg_s2=float(np.degrees(np.abs(a).max())),
                tool_speed_mm_s=float(sp.max() * 1000), end_error_mm=float(np.linalg.norm(X[-1] - P[-1]) * 1000), path_error_mm=float(dev * 1000))


if __name__ == '__main__':
    import time
    t = time.time()
    print(self_test(), f'{time.time() - t:.3f} s')
