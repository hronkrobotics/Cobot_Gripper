"""Soft finger of the final set: every candidate through the same cases of the study, with the hole for the straight key.

  python compare_final.py run [name ...]    all cases for the named candidates (default: all)  -> results/compare_final.csv
  python compare_final.py heights [name ...] bars at all heights, 20 N                         -> results/compare_final_heights.csv
  python compare_final.py robust            the pick with other plastic and friction           -> results/compare_final_robust.csv
  python compare_final.py solid             the pick against the second code (solid elements)  -> results/compare_final_solid.csv
  python compare_final.py foot              the drawn part with its real foot                  -> results/compare_final_foot.csv
  python compare_final.py whole [old]       bars against the WHOLE drawn front, solid foot too    -> results/compare_final_whole.csv
  python compare_final.py show              short table

The beam model starts 13 mm above the seat. It does not know the solid foot below, which stands 5.4 mm further forward than the leaning
wall of design C. Bars of about 65 mm and more (2 mm of finger below them) rest on that foot, so for C use "whole" for them.

The key hole: a round hole along z at x = 13.86 goes through the sloping back wall and through every rib in its way.
In the beam model each element there gets the width that is left: 27 mm minus the mean chord of the hole over the thickness
of the wall. That is the net section. It leaves out that plastic just above and below a hole is partly idle, so there is
also a run with a hole of 1.5 times the size. Strain is the mean of the section that is left, the edge of the hole sees more
(factor KT, plate in bending with a hole).
All forces are per finger. What each pull means is in COLUMNS. FINGERS.md mixed two of them."""
import math
import os
import sys
import time
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(k, '1')
import numpy as np
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from beamfe import Rounded
from finger import Soft, Current, chosen
from cases import bar, grip, limit, pull_below, pull_kept, pull_out, responses, slide, slide_to

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results')
NAMES = ('tip', 'mid', 'b20', 'b40', 'b80', 'flat')
KEY_X0 = 13.86
KT = 1.6
COLUMNS = {
    'slide': 'pull when the bar has moved 1 mm, gripper still. This is when it starts to slide',
    'kept': 'largest pull when the gripper keeps pushing with the same force',
    'below50': 'largest pull, gripper still, counted until the grip force has climbed to 50 N',
    'pull': 'largest pull, gripper still, no limit on the grip force. FINGERS.md showed this one for design A',
    'force': 'grip force reached in that last case'}


class Holed(Soft):
    """Soft with a straight key hole of diameter hole. shell='free': the shell of the old CAD part. It stands upright to 30 mm and
    then leans 1.2 mm AWAY from the finger up to 42 mm, so it does not hold the sloping part of the back wall"""

    def __init__(self, hole=0.0, shell='follows', **kw):
        super().__init__(**kw)
        self.hole, self.shell = hole, shell

    def shell_plates(self, gap=0.1, r=3.0):
        if self.shell == 'follows':
            return super().shell_plates(gap, r)
        out, T, H = [], 12.0, 300.0
        for lean, z0, z1, ext in ((0.0, -99.0, 30.0, 0.0), (-math.atan(0.1), 30.0, 42.0, 0.0)):
            n, up = np.array([math.cos(lean), math.sin(lean)]), np.array([-math.sin(lean), math.cos(lean)])
            end = np.array([self.wb, 30.0]) + up * ((z1 - 30.0) / up[1] + (r if lean == 0 else 0.0))
            shape = Rounded(end + n * (gap + T / 2) - up * H / 2, r, T / 2 - r, H / 2 - r, lean)
            out.append((shape, (lambda x, z: z <= 30.0) if lean == 0 else (lambda x, z: (z > 30.0) & (z < 54.0))))
        return out

    def frame(self, h=1.0, E=75.0, nu=0.45, eps0=None, free_front=False, **kw):
        f = super().frame(h, E, nu, eps0, free_front, **kw)
        if self.hole:
            X = f.X[f.el]
            mid, d = X.mean(1), X[:, 1] - X[:, 0]
            nx = np.abs(d[:, 1]) / np.hypot(d[:, 0], d[:, 1])                    # x part of the direction through the wall
            y = np.linspace(-0.5, 0.5, 21)[None] * f.t[:, None] * nx[:, None]
            r = self.hole / 2
            chord = 2 * np.sqrt(np.maximum(r * r - (mid[:, :1] + y - KEY_X0) ** 2, 0)).mean(1)
            on = np.isin(f.tag, ('back', 'rib')) & (mid[:, 1] > self.z0 + 5)
            f.b = f.b - np.where(on, chord, 0.0)
            f.EA, f.EI = f.E * f.b * f.t, f.E * f.b * f.t ** 3 / 12
            GA = 5 / 6 * f.EA / (2 * (1 + nu))
            f.ka = 3 * f.EI / (f.L0 * (1 + 12 * f.EI / (GA * f.L0 ** 2)))
        return f


# A as drawn in fingers.py: shell to 42, ribs lean 30 deg, hole 6 mm
A = dict(tf=1.68, tb=2.94, tr=1.26, n=2, ang=30.0, wb=26.5, wt=8.0, L=62.0, hs=42.0, scoop=3.0, hook=0.0, zk=28.0, zc=24.0, ht=4.0, z0=13.0, z1=34.0, rf=1.0)
B = chosen().p
B62 = dict(B, L=62.0, hs=42.0, zk=28.0, zc=31.0, wb=26.5)
# C: three fins, the face leans forward to the tip (hook) instead of a hollow, low shell. Found with 590 designs of 62 mm
C = dict(tf=2.52, tb=2.52, tr=1.26, n=3, ang=20.0, wb=26.5, wt=8.0, L=62.0, hs=34.0, scoop=0.0, hook=6.0, zk=32.0, zc=21.0, ht=4.0, z0=13.0, z1=38.0, rf=1.0)
CAND = {
    'C62 fins, key hole': dict(C, hole=6.0),
    'C62 fins, no hole': dict(C),
    'C62 fins, hole x1.5': dict(C, hole=9.0),
    'D62 arch, leaning face': dict(C, tf=1.68, tb=2.94, n=0, hs=46.0, hook=4.0, zk=28.0, zc=25.0, hole=6.0),
    'A62 as drawn, no hole': dict(A, shell='free'),
    'A62 as drawn, key hole': dict(A, shell='free', hole=6.0),
    'A62 as drawn, hole x1.5': dict(A, shell='free', hole=9.0),
    'A62 better shell, key hole': dict(A, hole=6.0),
    'B75 arch': dict(B),
    'B75 arch, key hole': dict(B, hole=6.0),
    'B62 arch, key hole': dict(B62, hole=6.0),
    'Current finger': None}


def make(p):
    return Current() if p is None else Holed(**p)


def one(job):
    name, p = job
    t, s = time.time(), make(p)
    r = dict(name=name, **(p or {}))
    try:
        r.update(responses(s, names=NAMES, more=True))
        folds = []
        for k, (d, z) in dict(tip=(20, s.L - 10), mid=(20, s.zmid()), b20=(20, s.L - 12), b40=(40, s.L - 22), b80=(80, s.L - 42)).items():
            F, snapped = limit(grip(s, bar(d), z, fmax=80.0))
            if snapped or F < 79:
                folds.append(F)
        r['fold'] = min(folds) if folds else 80.0                           # 80 = no wall folds up to 80 N
        r['strain40'] = max(r[k + '_strain40'] for k in ('tip', 'mid', 'b20', 'b40', 'b80'))
        r['cm3'] = s.polygon().area * s.width / 1000
    except Exception as e:
        r['bad'] = repr(e)[:120]
    r['sec'] = time.time() - t
    return r


HEIGHTS = [(d, float(b)) for d, end in ((10, 40), (20, 40), (30, 42), (40, 42)) for b in np.arange(d / 2 + 2, end + 0.1, 4.0)]


def height(job):
    name, p, d, below = job
    s = make(p)
    r = dict(name=name, bar_mm=d, below_tip_mm=below)
    try:
        c = grip(s, bar(d), s.L - below, fmax=24.0)
        x, pull, _ = pull_out(c)
        u, kept, _ = pull_kept(c)
        r.update(slide=slide(x, pull), pull=pull.max(), kept=kept.max(), mm_to_10N=slide_to(u, kept))
    except Exception as e:
        r['bad'] = repr(e)[:80]
    return r


PICK = 'C62 fins, key hole'
# name: E in MPa, strain where the material turns soft (None = straight line), friction
ROBUST = {'E 75, friction 0.3': (75, None, 0.3), 'E 50': (50, None, 0.3), 'E 110': (110, None, 0.3), 'softer with strain': (75, 0.163, 0.3),
          'TPU 95A': (67, 0.175, 0.3), 'friction 0.2': (75, None, 0.2), 'friction 0.4': (75, None, 0.4), 'width factor 1.15': (75 * 1.15 / 1.2, None, 0.3)}


def robust(job):
    name, (E, eps0, mu) = job
    return dict(name=name, **responses(make(CAND[PICK]), E, 1.0, eps0, mu, names=NAMES, more=True))


def solid(job):
    """one check of the pick (without the hole) against the solid-element code of the study"""
    import verify
    from cases import at_force
    nm, d, below, what = job
    s, shape, t = make(CAND['C62 fins, no hole']), bar(d), time.time()
    c = grip(s, shape, s.L - below, fmax=24.0)
    x, pull, held = pull_out(c)
    r = dict(case=f'{nm}: {d} mm bar, centre {below:g} mm below the tip', travel20_beam=at_force(c, 'd', 20), slide_beam=slide(x, pull))
    m, q, first, F = verify._solid_grip(s, 0.8, shape, c)
    r['travel20_solid'] = q[-1]['d']
    r['grip_solid'] = F[-1]
    shape.c = first + np.array([q[-1]['d'], 0.0])
    top = 1.6 if what == 'slide' else 60.0
    o = m.push(shape, (0, 1), np.arange(0.25, top, 0.25 if what == 'slide' else 0.5), lambda w: w['rep'][0]['F'][0] >= 50 or (w['rep'][0]['F'][0] < 0.3 and shape.c[1] > s.L), u0=q[-1]['u'])
    u, p, h = (np.array(v) for v in ([w['d'] for w in o], [w['rep'][0]['F'][1] for w in o], [w['rep'][0]['F'][0] for w in o]))
    r['slide_solid'] = float(np.interp(1.0, u, p))
    if what == 'pull':
        r['below50_beam'], r['below50_solid'] = pull_below(pull, held), pull_below(p, h)
        r['stopped_early'] = bool(o[-1].get('fail'))
    r['sec'] = time.time() - t
    return r


SOLID = [('tip', 20, 12.0, 'pull'), ('deep', 20, 20.0, 'slide'), ('deep', 20, 28.0, 'slide'), ('tip', 40, 22.0, 'pull'), ('deep', 40, 30.0, 'slide'), ('tip', 80, 42.0, 'pull')]


def cad_section(y=8.0, file='fingers'):
    """section of the drawn soft finger at this y as a shapely polygon in x, z"""
    import importlib
    from shapely.geometry import Polygon
    mech = os.path.join(HERE, '..', '..', '..', 'mechanical')
    sys.path[:0] = [os.path.join(mech, 'common'), os.path.join(mech, 'cadkit')]
    import cadkit_local                                                  # noqa: F401
    import fx_local
    from build123d import Plane
    fx_local.QUIET = True
    importlib.import_module(file).soft_finger_62()
    f = max(fx_local.REG['Soft Finger 62'].intersect(Plane.XZ.offset(-y)).faces(), key=lambda q: q.area)

    def ring(w):
        pts = []
        for e in w.order_edges():
            n = 1 if e.geom_type.name == 'LINE' else 10
            q = [e @ (k / n) for k in range(n + 1)]
            q = [(v.X, v.Z) for v in q]
            if pts and math.dist(pts[-1], q[0]) > math.dist(pts[-1], q[-1]):
                q = q[::-1]
            elif not pts:
                nxt = w.order_edges()[1]
                if min(math.dist(q[0], (v.X, v.Z)) for v in (nxt @ 0, nxt @ 1)) < 1e-4:
                    q = q[::-1]
            pts += q if not pts else q[1:]
        return pts
    return Polygon(ring(f.outer_wire()), [ring(w) for w in f.inner_wires()]).buffer(0)


def foot(job):
    """the drawn finger with its real foot in the second code: held where it lies on the shell plate, under the shell lip and at the ridge.
    Travel at 20 N against the model with walls clamped 13 mm above the seat. Plastic without the key hole"""
    from finger import WIDE
    from solidfe import Solid
    nm, d, below = job
    s, poly = make(CAND['C62 fins, no hole']), cad_section()
    c = grip(s, bar(d), s.L - below, fmax=24.0)
    from cases import at_force
    beam, shape = at_force(c, 'd', 20), bar(d)
    m = Solid(poly, s.width, 75.0 * WIDE * (1 - 0.45 ** 2), 0.45, 'strain', h=0.8)
    m.fix(lambda x, z: (np.abs(z - 8.5) < 0.05) & (x > 3.0) & (x < 26.4))
    m.fix(lambda x, z: (np.abs(z - 4.1) < 0.05) & (x > 3.0) | (z < 0.05))
    shape.c = c['shape'].c - np.array([c['d'][-1], 0.0])
    m.add_touch(lambda x, z, nx, nz: (nx < -0.1) & (x < s.front_x(z, 0.0) + 1.0) & (z > 13), shape, 0.3)
    for plate, sel in s.shell_plates():
        m.add_touch(lambda x, z, nx, nz, sel=sel: (nx > 0.6) & sel(x, z) & (z > 13), plate, 0.2)
    r = m.push(shape, (1, 0), np.linspace(beam / 6, beam * 1.8, 11), lambda w: w['rep'][0]['F'][0] >= 20)
    F, u = [w['rep'][0]['F'][0] for w in r], [w['d'] for w in r]
    return dict(case=nm, travel20_clamped=beam, travel20_real_foot=float(np.interp(20, F, u)), force_end=F[-1], strain_in_foot=float(m.principal(r[-1]['u'])[0][m.centre()[:, 1] < 13].max()))


WHOLE = [(20, 12.0), (40, 22.0), (40, 42.0), (50, 27.0), (60, 32.0), (70, 37.0), (80, 42.0)]


def whole(job):
    """bar against the whole front of the drawn part in the second code, solid foot included. Pull with the gripper still and with the
    grip force kept at 20 N. Plastic without the key hole. file = 'fingers_v1' takes the older part"""
    from finger import WIDE
    from solidfe import Solid
    file, d, below = job
    new = file == 'fingers'
    s, poly, shape, z, t = make(CAND['C62 fins, no hole' if new else 'A62 as drawn, no hole']), cad_section(file=file), bar(d), 62.0 - below, time.time()
    pts = np.array([poly.exterior.interpolate(q).coords[0] for q in np.arange(0, poly.exterior.length, 0.1)])
    pts = pts[(pts[:, 0] < 9) & (pts[:, 1] > 0.2) & (np.abs(pts[:, 1] - z) < d / 2)]
    first = np.array([(pts[:, 0] - np.sqrt((d / 2) ** 2 - (pts[:, 1] - z) ** 2)).min(), z])                  # bar just touches

    def model():
        m = Solid(poly, s.width, 75.0 * WIDE * (1 - 0.45 ** 2), 0.45, 'strain', h=0.8)
        if new:
            m.fix(lambda x, z: (np.abs(z - 8.5) < 0.05) & (x > 3.0) & (x < 26.4))
            m.fix(lambda x, z: (np.abs(z - 4.1) < 0.05) & (x > 3.0) | (z < 0.05))
        else:
            m.fix(lambda x, z: (z < 8.6) & (x > 3.0))
        shape.c = first.copy()
        m.add_touch(lambda x, z, nx, nz: (nx < 0.2) & (z > 0.2) & ((x < s.front_x(z, 0.0) + 1.0) | (z < 14.6) & (x < 6.6)), shape, 0.3)
        for plate, sel in s.shell_plates():
            m.add_touch(lambda x, z, nx, nz, sel=sel: (nx > 0.6) & sel(x, z) & (z > 13), plate, 0.2)
        return m
    m = model()
    r = m.push(shape, (1, 0), np.arange(0.05, 12, 0.1), lambda w: w['rep'][0]['F'][0] >= 20)
    go = float(np.interp(20, [w['rep'][0]['F'][0] for w in r], [w['d'] for w in r]))
    m = model()
    r = m.push(shape, (1, 0), np.linspace(go / 6, go, 6))
    q, u0, T = r[-1]['rep'][0], r[-1]['u'], [(c.T.copy(), c.old.copy(), c.was.copy()) for c in m.touch]
    zz, on = q['p'][:, 1], q['N'] > 1e-3
    out = dict(part=file, bar_mm=d, below_tip_mm=below, travel20=go, touch_from=zz[on].min(), touch_to=zz[on].max(), on_foot=q['N'][on & (zz < 13)].sum() / q['N'][on].sum())
    at = first + np.array([go, 0.0])
    shape.c = at.copy()
    o = m.push(shape, (0, 1), np.arange(0.25, 60, 0.5), lambda w: w['rep'][0]['F'][0] >= 50 or (w['rep'][0]['F'][0] < 0.3 and shape.c[1] > s.L), u0=u0)
    x, p, h = (np.array(v) for v in ([w['d'] for w in o], [w['rep'][0]['F'][1] for w in o], [w['rep'][0]['F'][0] for w in o]))
    out.update(slide=slide(x, p), below50=pull_below(p, h), early=bool(o[-1].get('fail')))
    # the same pull, the bar gives way sideways so that the grip force stays 20 N
    for c, (a, b, e) in zip(m.touch, T):
        c.T, c.old, c.was = a, b, e
    u, dx, pull = u0, 0.0, [(0.0, 0.0)]

    def feel(x, up):                                                      # grip force and pull with the bar at (x, up)
        shape.c = at + np.array([x, up])
        ok, w, _ = m.solve(u)
        return (m.touch[0].report(m.X + w.reshape(-1, 2))['F'], w) if ok else (None, None)

    def settle(up):
        """x where the grip force is 20 N, by halving"""
        lo = hi = None
        x, step = dx, 0.02
        for _ in range(40):
            F, w = feel(x, up)
            if F is None:
                return None
            if abs(F[0] - 20) < 0.1:
                return x, F[1], w
            if F[0] < 20:
                lo = x
            else:
                hi = x
            if lo is None or hi is None:
                x, step = x + (step if hi is None else -step), min(step * 2, 0.4)
            else:
                x = 0.5 * (lo + hi)
        return None
    while z + pull[-1][0] <= s.L and pull[-1][0] < 60:
        for dz in (0.5, 0.15, 0.05):
            got = settle(pull[-1][0] + dz)
            if got:
                break
        if not got:
            break
        dx, f, u = got
        shape.c = at + np.array([dx, pull[-1][0] + dz])
        for c in m.touch:
            c.commit(m.X + u.reshape(-1, 2))
        pull.append((pull[-1][0] + dz, f))
    v = np.array(pull)
    hit = np.flatnonzero(v[:, 1] >= 10)
    out.update(kept=v[:, 1].max(), kept_start=v[1:7, 1].min() if len(v) > 1 else np.nan, mm_to_10N=v[hit[0], 0] if len(hit) else np.nan, kept_until_mm=v[-1, 0], sec=time.time() - t)
    return out


def store(rows, file):
    """new rows replace the old ones with the same name"""
    d, path = pd.DataFrame(rows), os.path.join(OUT, file)
    if os.path.exists(path):
        old = pd.read_csv(path)
        d = pd.concat([old[~old.name.isin(set(d.name))], d], ignore_index=True)
    order = {k: i for i, k in enumerate(CAND)}
    d = d[d.name.isin(order)].sort_values('name', key=lambda c: c.map(order), kind='stable')
    d.round(4).to_csv(path, index=False)
    return d


def show():
    d = pd.read_csv(os.path.join(OUT, 'compare_final.csv')).set_index('name')
    f = os.path.join(OUT, 'compare_final_heights.csv')
    if os.path.exists(f):
        h = pd.read_csv(f)
        g = h.groupby('name')
        d['mean_slide'], d['mean_kept'], d['holds10'] = g.slide.mean(), g.kept.mean(), g.kept.apply(lambda v: (v >= 10).mean())
        d['pushes_on'] = g.slide.apply(lambda v: (v < 0).mean())
    keys = ['L', 'n', 'tip_d20', 'mid_d20', 'tip_d40', 'mid_d40'] + [f'{b}_{k}' for k in ('wrap20', 'arc20', 'slide', 'kept', 'below50', 'pull', 'force', 'slide40', 'kept40') for b in ('b20', 'b40', 'b80')]
    keys += ['flat_arc20', 'side', 'fold', 'press', 'strain40', 'cm3', 'mean_slide', 'mean_kept', 'holds10', 'pushes_on']
    print(d[[k for k in keys if k in d]].T.round(2).to_string())


if __name__ == '__main__':
    what, pick = (sys.argv[1] if len(sys.argv) > 1 else 'run'), sys.argv[2:]
    use = {k: v for k, v in CAND.items() if not pick or k in pick}
    if what == 'run':
        with ProcessPoolExecutor(4) as p:
            store(list(p.map(one, use.items())), 'compare_final.csv')
        show()
    elif what == 'heights':
        with ProcessPoolExecutor(4) as p:
            store(list(p.map(height, [(k, v, d, b) for k, v in use.items() for d, b in HEIGHTS])), 'compare_final_heights.csv')
        show()
    elif what == 'whole':
        with ProcessPoolExecutor(3) as p:
            d = pd.DataFrame(p.map(whole, [('fingers', *q) for q in WHOLE] + ([('fingers_v1', *WHOLE[1]), ('fingers_v1', *WHOLE[-1])] if 'old' in pick else []))).round(3)
        d.to_csv(os.path.join(OUT, 'compare_final_whole.csv'), index=False)
        print(d.to_string())
    elif what in ('robust', 'solid', 'foot'):
        with ProcessPoolExecutor(4) as p:
            d = pd.DataFrame(dict(robust=lambda: p.map(robust, ROBUST.items()), solid=lambda: p.map(solid, SOLID),
                                  foot=lambda: p.map(foot, [('bar 20 near the tip', 20, 10.0), ('bar 20 in the middle', 20, 24.5), ('bar 40 near the tip', 40, 22.0)]))[what]()).round(4)
        d.to_csv(os.path.join(OUT, f'compare_final_{what}.csv'), index=False)
        if what == 'robust':
            d = d[['name', 'tip_d20', 'mid_d20', 'b40_wrap20'] + [f'{b}_{k}' for k in ('slide', 'kept', 'below50') for b in ('b20', 'b40', 'b80')] + ['mid_strain40', 'b40_strain40', 'tip_strain40', 'press']]
        print(d.round(2).to_string())
    else:
        show()
