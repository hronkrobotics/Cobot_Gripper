"""Load cases and responses for one finger. One finger is modelled and the object moves toward it.
All forces are per finger, the same as the pad force of the gripper."""
import numpy as np
from beamfe import Rounded, Pair
from finger import sideways

FORCES = (10.0, 20.0, 40.0)
MU = 0.3


def bar(d):
    return Rounded((0, 0), d / 2)


def block(h=40.0, r=1.0, w=30.0):
    """flat block, h tall, edges rounded by r"""
    return Rounded((0, 0), r, w / 2 - r, h / 2 - r)


def edge(r=1.0, w=30.0):
    """square bar turned by 45 deg, so a corner with radius r points at the finger"""
    return Rounded((0, 0), r, w / 2 - r, w / 2 - r, np.pi / 4)


def grip_cases(s):
    """name -> (shape, height of its centre). Bars b20, b40, b80 sit as if picked off a table,
    with 2 mm of finger below the bar. tip and mid are the two stiffness checks with a 20 mm bar."""
    return dict(tip=(bar(20), s.L - 10), mid=(bar(20), s.zmid()), b20=(bar(20), s.L - 12), b40=(bar(40), s.L - 22),
                b80=(bar(80), s.L - 42), flat=(block(40), s.L - 22), edge=(edge(), s.L - 22))


def place(s, f, shape, z, mu=MU):
    """puts the shape in front of the finger at height z so that it just touches"""
    shape.c = np.array([-200.0, z])
    pr = s.front_pair(f, shape, mu)
    q = np.zeros(f.nd)
    for _ in range(2000):                 # move by the gap, that can never pass through the finger
        g = shape.query(pr.surface(f.X, q)[0])[0].min()
        if g < 1e-9:
            break
        shape.c[0] += g
    return pr


def contact(row, shape):
    """angle covered around the shape centre and length of wall in contact"""
    r = row['rep'][0]
    i = np.flatnonzero(r['act'] & (r['N'] > 1e-3))
    if len(i) == 0:
        return 0.0, 0.0
    g, p = r['g'], r['p']

    def end(k, j):                          # contact edge between two nodes, from the gaps
        if 0 <= j < len(g) and g[j] > 0:
            return p[k] + (p[j] - p[k]) * (-g[k] / (g[j] - g[k]))
        return p[k]
    a, b = end(i[0], i[0] - 1) - shape.c, end(i[-1], i[-1] + 1) - shape.c
    ang = abs(np.degrees(np.arctan2(a[0] * b[1] - a[1] * b[0], a @ b)))
    arc = 0.0
    for s in np.split(i, np.flatnonzero(np.diff(i) > 1) + 1):
        q = np.vstack([end(s[0], s[0] - 1), p[s], end(s[-1], s[-1] + 1)])
        arc += np.hypot(*np.diff(q, axis=0).T).sum()
    return ang, arc


def grip(s, shape, z, mu=MU, E=75.0, nu=0.45, eps0=None, fmax=44.0, dmax=25.0, h=1.0, shell=True, ds=0.4,
         dsmax=1.0, free_front=False, shell_mu=0.2, wide=None):
    """closes the finger on the shape. Returns the curves as arrays plus the frame, rows and contact pair"""
    kw = {} if wide is None else dict(wide=wide)
    f = s.frame(h, E, nu, eps0, free_front, **kw)
    pr = place(s, f, shape, z, mu)
    f.pairs = [pr] + (s.shell_pairs(f, mu=shell_mu) if shell else [])
    rows = f.push(shape, (1.0, 0.0), dmax, lambda r: r['rep'][0]['F'][0] >= fmax, ds, dsmax)
    tip, end = s.tip_node(), shape.c.copy()
    out = {k: [] for k in ('d', 'F', 'Fz', 'tipx', 'tipz', 'strain', 'wrap', 'arc', 'pmax', 'snap')}
    for r in rows:
        shape.c = end + np.array([r['d'] - rows[-1]['d'], 0.0])
        q, rep = r['q'], r['rep'][0]
        a, l = contact(r, shape)
        for k, v in dict(d=r['d'], F=rep['F'][0], Fz=-rep['F'][1], tipx=q[3 * tip], tipz=q[3 * tip + 1],
                         strain=f.strain(q)[0].max(), wrap=a, arc=l, pmax=(rep['N'] / (pr.trib * s.width)).max(),
                         snap=r['snap']).items():
            out[k].append(v)
    shape.c = end
    out = {k: np.array(v) for k, v in out.items()}
    out.update(frame=f, rows=rows, pair=pr, shape=shape)
    return out


def at_force(c, key, F):
    """value of a curve when the force first reaches F, nan if it never does"""
    f = c['F']
    i = np.flatnonzero(f >= F)
    if len(i) == 0:
        return np.nan
    i = i[0]
    if i == 0:
        return c[key][0]
    w = (F - f[i - 1]) / (f[i] - f[i - 1])
    return c[key][i - 1] + w * (c[key][i] - c[key][i - 1])


def limit(c):
    """force at the first drop or snap (a buckled wall or rib), else the largest force seen.
    Second value tells which of the two it was."""
    f = c['F']
    drop = np.flatnonzero((np.diff(f) < -0.02 * max(1.0, f.max())) | c['snap'][1:])
    if len(drop):
        return f[:drop[0] + 1].max(), True
    return f.max(), False


def wall_gap(s, c, F=40.0, start=3.0):
    """smallest clear distance between front and back wall when the force reaches F. The model lets the walls
    pass through each other, so this must stay above 0. Only where the walls are more than start apart at rest"""
    i = np.flatnonzero(c['F'] >= F)
    if len(i) == 0:
        return np.nan
    f, q = c['frame'], c['rows'][i[0]]['q']

    def clear(x):
        P, Q = x[s.front_ids], x[s.back_ids]
        d = Q[1:] - Q[:-1]
        t = np.clip(((P[:, None] - Q[:-1]) * d).sum(2) / (d ** 2).sum(1), 0, 1)
        r = P[:, None] - Q[:-1] - t[..., None] * d
        return np.sqrt((r ** 2).sum(2)).min(1) - 0.5 * (s.tf + s.tb)
    return clear(f.X + q.reshape(-1, 3)[:, :2])[clear(f.X) > start].min()


def _back_to(c, F):
    """after a grip run: the state in which the grip force was F. The shape is moved there, returns the node movements"""
    f, pr, rows = c['frame'], c['pair'], c['rows']
    i = int(np.flatnonzero(c['F'] >= F)[0])
    w = (F - c['F'][i - 1]) / (c['F'][i] - c['F'][i - 1])
    d = c['d'][i - 1] + w * (c['d'][i] - c['d'][i - 1])
    q = (1 - w) * rows[i - 1]['q'] + w * rows[i]['q']
    pr.obj.c = pr.obj.c + np.array([d - rows[-1]['d'], 0.0])
    for p in f.pairs:                     # drop the friction history, it builds up again within the first mm
        g = p.forces(f.X, q)
        p.T, p.old, p.was = 0.0 * g[8], g[0] - p.obj.c, g[6]
    return f.newton(q)[1]


def pull_out(c, F=20.0, dmax=95.0):
    """gripper held still at grip force F, like with a self-locking screw, and the shape pulled toward the fingertip
    until it is free. The shape wedges the finger open on its way, so the grip force climbs. A bar may go loose in the
    hollow, so it only counts as free when its centre has passed the tip. Returns travel, pull and grip force per finger"""
    f, pr, end = c['frame'], c['pair'], c['shape'].c.copy()
    q, top = _back_to(c, F), f.X[:, 1].max()
    out = f.push(pr.obj, (0.0, 1.0), dmax, lambda r: r['rep'][0]['F'][0] < 0.3 and pr.obj.c[1] > top, 0.3, 1.0, q0=q)
    pr.obj.c = end
    v = np.array([r['rep'][0]['F'] for r in out])
    return np.array([r['d'] for r in out]), v[:, 1], v[:, 0]


def pull_kept(c, F=20.0, dmax=95.0):
    """the same pull, but the finger gives way so that the grip force stays F, like with a motor that can be pushed back.
    Returns travel, pull per finger and how far the shape has pushed the finger open"""
    f, pr, end = c['frame'], c['pair'], c['shape'].c.copy()
    q, top = _back_to(c, F), f.X[:, 1].max()
    x0, z0 = pr.obj.c
    out, ds, dq, dx, last = [(0.0, 0.0, 0.0)], 0.3, 0.0 * q, 0.0, 0.3
    while out[-1][0] < dmax and pr.obj.c[1] <= top:
        d, x, w = out[-1][0], pr.obj.c[0], ds / last
        for guess, move in ((q + dq * w, dx * w), (q, 0.0)):
            pr.obj.c = np.array([x + move, z0 + d + ds])
            ok, q2, it = f.newton_load(pr, guess, F)
            if ok:
                break
        if not ok:
            pr.obj.c = np.array([x, z0 + d])
            if ds < 0.01:                 # no rest position near by: the shape jumps out
                break
            ds *= 0.35
            continue
        dq, dx, last, q = q2 - q, pr.obj.c[0] - x, ds, q2
        for p in f.pairs:
            p.commit(f.X, q)
        out.append((d + ds, pr.report(f.X, q)['F'][1], x0 - pr.obj.c[0]))
        ds = min(ds * 1.4, 1.0) if it <= 6 else ds
    pr.obj.c = end
    return tuple(np.array(out).T)


def pull_below(pull, held, top=50.0):
    """largest pull before the grip force passes top"""
    i = np.flatnonzero(held >= top)
    if len(i) == 0:
        return pull.max()
    k = i[0]
    return max(pull[:k].max(), pull[k - 1] + (pull[k] - pull[k - 1]) * (top - held[k - 1]) / (held[k] - held[k - 1]))


def slide(x, pull):
    """pull when the shape has moved 1 mm. Before that it mostly stretches the finger, after that it slides"""
    return float(np.interp(1.0, x, pull))


def slide_to(x, pull, F=10.0):
    """how far the shape slides before the finger holds F for the first time, nan if it never does"""
    i = np.flatnonzero(pull >= F)
    return float(x[i[0]]) if len(i) else np.nan


def press_down(s, E=75.0, nu=0.45, eps0=None, mu=MU, dmax=6.0, h=1.0, fmax=150.0):
    """fingertip pushed straight down on a table. Returns travel, force, frame and rows"""
    f = s.frame(h, E, nu, eps0)
    top = f.X[:, 1].max()
    if s.kind == 'current':
        ids, half = np.flatnonzero(f.X[:, 1] > top - 0.51), 0.0
    else:
        ids, half = np.r_[s.front_ids[-1], s.back_ids[-1]], np.array([0.0, s.ht / 2])
    m = len(ids)
    plate = Rounded((5.0, top + 10.0), 1.0, 60.0, 9.0)
    pr = Pair(ids, np.broadcast_to(half, (m,)), np.tile([0.0, 1.0], (m, 1)), np.full(m, 3.0), plate, mu)
    f.pairs = [pr] + s.shell_pairs(f)
    rows = f.push(plate, (0.0, -1.0), dmax, lambda r: -r['rep'][0]['F'][1] >= fmax, 0.1, 0.25, 0.005)
    return np.array([r['d'] for r in rows]), np.array([-r['rep'][0]['F'][1] for r in rows]), f, rows


def side_stiffness(s, E=75.0, nu=0.45, rail=False):
    """N/mm for a sideways push 10 mm below the fingertip"""
    f = s.frame(1.0, E, nu, wide=1.0)
    base = np.flatnonzero(f.fixed[::3] & f.fixed[1::3])
    ids = np.r_[s.front_ids[:-1], s.nose_ids] if s.kind == 'current' else s.front_ids
    zb = f.X[s.back_ids, 1]
    held = s.back_ids[(zb > s.z0) & (zb <= s.hs)] if rail or s.kind == 'current' else ()
    load = ids[np.argmin(np.abs(f.X[ids, 1] - (s.L - 10)))]
    return sideways(f, base, load, held)


def responses(s, E=75.0, h=1.0, eps0=None, mu=MU, names=('tip', 'mid', 'b20', 'b40', 'b80', 'flat'), more=False):
    """all responses of one finger as a flat dict. more adds the pull at 40 N grip and with the grip force kept"""
    r = {}
    cases = grip_cases(s)
    for nm in names:
        sh, z = cases[nm]
        c = grip(s, sh, z, mu, E, eps0=eps0, h=h, fmax=80.0 if nm in ('tip', 'mid') else 44.0)
        for F in FORCES:
            for key in ('d', 'tipx', 'strain', 'wrap', 'arc', 'Fz'):
                r[f'{nm}_{key}{F:.0f}'] = at_force(c, key, F)
        r[nm + '_limit'], r[nm + '_snap'] = limit(c)
        r[nm + '_gap40'] = wall_gap(s, c)
        r[nm + '_Fend'], r[nm + '_dend'] = c['F'][-1], c['d'][-1]
        if nm in ('b20', 'b40', 'b80'):
            for F, tag in ((20.0, ''), (40.0, '40'))[:1 + more]:
                if c['F'].max() > F:
                    x, pull, held = pull_out(c, F)
                    r[nm + '_pull' + tag], r[nm + '_slide' + tag], r[nm + '_force' + tag] = pull.max(), slide(x, pull), held.max()
                    if more:
                        r[nm + '_below50' + tag], r[nm + '_kept' + tag] = pull_below(pull, held), pull_kept(c, F)[1].max()
    d, F, _, _ = press_down(s, E, h=h, eps0=eps0)
    r['press'] = F.max()
    r['side'] = side_stiffness(s, E)
    return r
