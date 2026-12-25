"""Designed experiments for OLGA Link: which size matters, and is the chosen value a good one? Everything is calculated, nothing was measured.

    python experiments.py strength     all finite elements (about 40 minutes, 3 GB of memory). The pieces alone: arms, body, shell, side, fine
    python experiments.py drive        grip, torque, time, play and give of every run (calc.py with other numbers), after "strength"
    python experiments.py fine_drive   finer steps of spring, cam slope and roller lever
    python experiments.py play         ball bearings, groove and gearbox, and another spring in a finished cam
    python experiments.py report       effects, tables, charts

Files in mechanical/ are only read: the numbers are changed while the scripts are loaded. Results: data/*.csv. A finished row is not calculated again.
After the CAD has changed delete the folder data/ and run everything again. Needs the packages of simulation/fea/requirements.txt.

The plan: 7 parameters, two levels, 16 runs, 2^(7-3), resolution IV. Main effects are not mixed with each other nor with pairs of parameters.
Pairs are mixed with other pairs: SPRING = LEVER x PLATE x WALL, SLOPE = PLATE x WALL x WIDTH, FINGER = LEVER x WALL x WIDTH."""
import csv
import itertools
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '../../..'))
LINK = os.path.join(ROOT, 'mechanical', 'link')
DATA = os.path.join(HERE, 'data')
sys.dont_write_bytecode = True
for _d in ('simulation/fea', 'mechanical/cadkit'):
    sys.path.insert(0, os.path.join(ROOT, *_d.split('/')))
import geometry as GEO                                                  # noqa: E402

# name: (low, as designed, high, unit, what a maker would call it)
PAR = dict(
    LEVER=(24.85, 26.85, 28.85, 'mm', 'Roller lever, length'),
    PLATE=(3.0, 4.0, 5.0, 'mm', 'Lever Plate, thickness'),
    WALL=(3.4, 4.2, 5.0, 'mm', 'Arms, side wall thickness'),
    WIDTH=(15.1, 16.0, 16.9, 'mm', 'Arms, width of the side walls'),
    SPRING=(2.522, 2.802, 3.082, 'N/mm', 'Spring rate'),
    SLOPE=(68.4, 76.0, 83.6, 'N', 'Cam slope (grip at 1.5 N m)'),
    FINGER=(62.0, 62.0, 80.0, 'mm', 'Finger length'))
BASE = {k: v[1] for k, v in PAR.items()}
OPEN = (0, 134)                                                         # openings for the strength runs. 134 mm is the widest with the motor


def plan():
    """run 0 = as designed, 1 to 16 = the plan"""
    out = [dict(run=0, **BASE)]
    for i, (d, c, b, a) in enumerate(itertools.product((-1, 1), repeat=4)):
        s = dict(LEVER=a, PLATE=b, WALL=c, WIDTH=d, SPRING=a * b * c, SLOPE=b * c * d, FINGER=a * c * d)
        out.append(dict(run=i + 1, **{k: PAR[k][0 if s[k] < 0 else 2] for k in PAR}))
    return out


# ================================================================ the scripts of the gripper with other numbers
def changes(p):
    """what has to be changed in params.py and parts_arm.py"""
    t, w = p['PLATE'], p['WIDTH'] - BASE['WIDTH']
    q = {'params.LEV_R': p['LEVER'], 'params.LEV_Y': (23.2, 23.2 + t), 'params.COVER_Y': (23.3 + t, 24.7 + t), 'params.FACE_IN': 7.0 + w, 'params.FACE_OUT': -7.2 - w,
         'params.SPR.k': p['SPRING'], 'params.SPR.wire': 2.44 * (p['SPRING'] / 2.802) ** .25, 'params.SPR.g': 33.7 * (p['SPRING'] / 2.802) ** .5, 'params.F_AIM': p['SLOPE']}
    return q, {'parts_arm.CHAN': 28.7 - p['WALL']}


def _load(name, params, patch):
    import importlib.util
    sys.modules.pop(name, None)
    f = os.path.join(LINK, name + '.py')
    sp = importlib.util.spec_from_file_location(name, f, loader=GEO._Loader(name, f, params, patch))
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    sp.loader.exec_module(m)
    return m


def load(p, calc_patch=()):
    """params, calc, fem_body, arm_fem with the numbers of one run"""
    for n in ('params', 'calc', 'helpers', 'fem_body', 'arm_fem', 'params_body', 'common', 'arms', 'backlash'):
        sys.modules.pop(n, None)
    if LINK not in sys.path:
        sys.path.insert(0, LINK)
    q = {k.split('.', 1)[1]: v for k, v in changes(p)[0].items()}
    P = _load('params', q, [])
    r = max(math.hypot(*c) for s in (1, -1) for c in P.groove(s, 300))
    if p['LEVER'] != BASE['LEVER'] or p['SLOPE'] != BASE['SLOPE'] or p['SPRING'] != BASE['SPRING']:
        q['CAM_R'] = round(r + P.GROOVE_W / 2 + P.RIM, 2)                 # the disc grows with the lever, same outer wall
        P = _load('params', q, [])
    L = p['FINGER']
    c = _load('calc', {}, [('TIP = P.H_SEAT + 62.0', f'TIP = P.H_SEAT + {L}'), ('P.seat_z(o) + 62.0', f'P.seat_z(o) + {L - 5}'), ('50 * (62 + P.H_SEAT)', f'50 * ({L - 5} + P.H_SEAT)'),
                           ("    print(f'  shortest time:", "    out.update(t_open=t_open, t_close=t_close)\n    print(f'  shortest time:"), *calc_patch])
    sys.modules['params'] = P
    import helpers                                                       # noqa: F401
    import fem_body as FB
    import arm_fem as AF
    AF.TIP = P.H_SEAT + L
    return P, c, FB, AF


def cad(p):
    q, r = changes(p)
    P = load(p)[0]
    return {**q, **r, 'params.CAM_R': P.CAM_R}


# ================================================================ csv
def read(name):
    f = os.path.join(DATA, name + '.csv')
    if not os.path.exists(f):
        return []
    num = lambda v: v if v is None else (float(v) if v.replace('.', '', 1).replace('-', '').replace('e', '').replace('+', '').isdigit() else v)
    with open(f, encoding='utf8', newline='') as h:
        return [{k: num(v) for k, v in r.items()} for r in csv.DictReader(h)]


def write(name, rows):
    os.makedirs(DATA, exist_ok=True)
    f = os.path.join(DATA, name + '.csv')
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with open(f + '.tmp', 'w', encoding='utf8', newline='') as h:
        w = csv.DictWriter(h, cols)
        w.writeheader()
        w.writerows([{k: (float('%.5g' % v) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
    os.replace(f + '.tmp', f)


START = time.time()


def do(name, rows, fn, limit=float(os.environ.get('LIMIT_S', 100000))):
    """runs fn for every row that is not in the csv file yet"""
    from sweep import _same
    have, t0 = read(name), START
    for r in rows:
        if any(all(_same(h.get(k), v) for k, v in r.items()) for h in have):
            continue
        if time.time() - t0 > limit:
            return print('not finished, start the same command again')
        t = time.time()
        try:
            q = fn(**r)
        except Exception as e:                                          # a shape that cannot be built must not stop the others
            print('FAILED', r, type(e).__name__, str(e)[:300], flush=True)
            continue
        have.append({**r, **q, 'seconds': round(time.time() - t, 1)})
        write(name, have)
        print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in have[-1].items()}, flush=True)
    print('complete:', name)


# ================================================================ reading a result
EDGE = 2.0                                                              # mm. Closer than this to an edge without a radius, a glued face or a support a stress has no true value: left out
LIMIT = dict(short=(16.0, 8.0), held=(10.0, 5.0))                       # PET-CF, MPa along and across the layers


class Read:
    """stress of one solved mesh. mix: sum of load cases, {case: factor}"""

    def __init__(self, r):
        import numpy as np
        from scipy.spatial import cKDTree
        self.r, self.s = r, r.sols[-1] if hasattr(r, 'sols') else r
        q = self.s
        n = np.unique(np.concatenate([q.sharp] + [np.unique(k['nodes']) for k in q.sup if k['kind'] != 'spring' and not k['quiet']]).astype(int))
        self.free = cKDTree(q.m.X[n]).query(q.m.X[q.rn])[0] > EDGE

    def mix(self, load):
        return sum(f * self.s.sig[self.s.cases.index(c)] for c, f in load.items() if f)

    def worst(self, load, bodies):
        """(along, across, place of the first) for printed parts, (von Mises, 0, place) for metal"""
        import numpy as np
        from materials import von_mises
        S, best = self.mix(load), [0.0, 0.0, '']
        for b, n in enumerate(self.s.m.names):
            if not n.startswith(bodies):
                continue
            k = np.flatnonzero((self.s.rb == b) & self.free)
            mt = self.s.model.mats[b]
            if mt.printed:
                j = mt.judge(S[k])
                v, w = j['along layers'] * mt.along, float((j['across layers'] * mt.across).max())
            else:
                v, w = von_mises(S[k]), 0.0
            if v.max() > best[0]:
                best[0], best[2] = float(v.max()), n + ' ' + ' '.join(f'{x:.1f}' for x in self.s.m.X[self.s.rn[k[np.argmax(v)]]])
            best[1] = max(best[1], w)
        return best

    def work(self, a, b):
        """work of the loads a on the movements of b, N mm"""
        import numpy as np
        i, j = self.s.cases.index(a), self.s.cases.index(b)
        return float(np.sum(np.asarray(self.s.f[i]).ravel() * np.asarray(self.s.u[j]).ravel()))


def two_steps(m, size, smallest, refine, max_dof=290000):
    """solves a big model with thin rings on one mesh: first a coarse mesh gives the element sizes everywhere, then the same sizes with small elements at the places in refine"""
    import numpy as np
    from fea import EDGE as SIDES, Solution, make_mesh

    def mesh(size, smallest, curvature, limit, **k):
        for i in range(12):
            try:
                q = make_mesh(m.bodies, m.sels(), size, curvature=curvature, smallest=smallest, bonds=m.bonds, **(k if 'refine' in k else dict(view=k['view'](1.0 * GROW[0]))))
            except Exception as x:
                print('   no mesh:', str(x).splitlines()[0][:80], flush=True)
                size, smallest = size * (.96 if i % 2 else 1.07), smallest * 1.03
                continue
            n = 3 * len(q.X)
            print(f'   {n} unknowns, size {size:.2f}', flush=True)
            if n <= limit:
                return q
            f = min(max((n / limit) ** .5, 1.03), 1.4)
            size, smallest, GROW[0] = size * f, smallest * f, GROW[0] * f
        raise RuntimeError('no mesh found')
    GROW = [1.0]
    q = mesh(size, smallest, 5, 230000, refine=())
    if refine:
        GROW[0] = 1.12
        corner = q.X[q.T[:, :4]]
        long_ = np.mean([np.linalg.norm(corner[:, i] - corner[:, j], axis=1) for i, j in SIDES], 0)
        nd = np.full(len(q.X), np.inf)
        np.minimum.at(nd, q.T[:, :4].ravel(), np.repeat(long_, 4))

        def view(k, X=q.X, T=q.T[:, :4]):
            h = nd * k
            for p, r, f in refine:
                h = np.minimum(h, f + .45 * np.maximum(np.linalg.norm(X - np.asarray(p), axis=1) - r, 0))
            return corner, h[T]
        q = mesh(9.0, 1.2, 0, max_dof, view=view)
    return Solution(m, q, 2.0)


def margin(along, across, kind='short'):
    return min(LIMIT[kind][0] / max(along, 1e-9), LIMIT[kind][1] / max(across, 1e-9))


# ================================================================ strength of the arms
ARM_OPEN = (0, 100, 134)                                                # the spring pulls hardest at the shelf near 100 mm
MESH = dict(size=5.0, smallest=.5, curvature=5, meshes=1, max_dof=215000, quiet=True)
KB = 1 / (1 / 20000.0 + 1 / 25000.0)                                    # N/mm of one 695 bearing in its plastic seat, as in simulation/fea/olga/link.py


def pivots(m, P):
    """the two 688 bearings, each holds its pin in one plane only: a ball bearing lets the pin tilt. (A support as wide as the bearing would clamp it.) The front one also stops turning and moving along y"""
    import numpy as np
    from fea import Ring

    def held(front):
        def fn(x):
            out = np.full((len(x), 3), np.nan)
            c = np.argmin(np.hypot(x[:, 0], x[:, 2]))
            k = slice(None) if front else c
            out[k, 0] = out[k, 2] = 0.0
            if front:
                out[c, 1] = 0.0
            return out
        return fn
    for n, y in (('front', P.BRG_F), ('rear', P.BRG_B)):
        m.prescribe(Ring('y', at=(0, 0), on=y, r=1.5).of(n.title() + ' Pin'), held(n == 'front'), name='bearing 688, ' + n)


def arm(kind, p, layers='x', mesh=None, plate='7075'):
    """one arm, solved. Cases for every opening: grip = 100 N at the middle of the pad, tip = 100 N, 5 mm below the fingertip, spring = the spring alone. Sy, Sx, Sz = 25 N and 1 N m at the tip bearings, for the push from the side.
    Model as in mechanical/link/arm_fem.py, bearings and shelf corner as in simulation/fea/olga/link.py"""
    import numpy as np
    from build123d import Plane as BP, Polygon, extrude
    from fea import Cyl, Model
    q = cad(p)
    P, _, FB, AF = load(p)
    from shapes2d import hexagon
    L = p['FINGER']

    def forces(o, F, h):
        keep, FB.finger = FB.finger, (lambda o, s, f, _g=FB.finger: _g(o, s, f, h=h))
        try:
            return AF.forces(o, F)
        finally:
            FB.finger = keep
    m = Model(f'{kind} arm')
    if kind == 'inner':
        m.add('Arm', 'link/parts_arm.py:Inner Arm Right', 'petcf', layers=layers, holes=0, params=q)
        m.add('Lever Plate', 'link/parts_drive.py:Lever Plate', '6061', holes=2.6, params={k: v for k, v in q.items() if k.startswith('params.')},
              patch=[('parts_drive', 'q[4] - q[1] > 3.9 and', 'q[4] - q[1] > 2.9 and')], **(dict(AF.AL, yield_=503.0, allow=200.0) if plate == '7075' else dict(E=205000.0, yield_=345.0, allow=160.0)))      # the script looks for edges of a 4 mm plate
        y0, y1 = P.LEV_Y
        for i, z in enumerate(P.LEV_S):
            pts = [c[1] for c in hexagon(P.LEV_X, z, P.SLEEVE_AF, 30)[:6]]
            s = extrude(BP(origin=(0, y0 - 8.05, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Polygon(*[(x, -c) for x, c in pts], align=None), 8.05, dir=(0, 1, 0))
            m.add(f'Sleeve {i + 1}', s, 'steel', **AF.SLEEVE)
        m.add('Front Pin', AF.cyl(8.0, y0, P.BRG_F), 'steel', **AF.PIN)
        m.add('Rear Pin', AF.cyl(P.PIN_D, P.BRG_B, -10.7), 'steel', **AF.PIN)
        e = AF.H.lever_end()
        m.add('Roller Pin', AF.cyl(5.0, 18.1, y1, *e), 'steel', **AF.PIN)
        m.loose('Arm', 'Lever Plate')
        rol = Cyl('y', at=e, r=2.5, span=(18.2, 22.2)).of('Roller Pin')
    else:
        m.add('Arm', 'link/parts_arm.py:Outer Arm Right', 'petcf', layers=layers, params=q)
        m.add('Front Pin', AF.cyl(P.PIN_D, 10.45, P.BRG_F), 'steel', **AF.PIN)
        m.add('Rear Pin', AF.cyl(P.PIN_D, P.BRG_B, -10.45), 'steel', **AF.PIN)
    pivots(m, P)
    AF.rings(m)
    back = {}
    for o in ARM_OPEN:
        for n, F, h in (('grip', 100.0, L / 2), ('tip', 100.0, L - 5.0), ('spring', 0.0, L / 2)):
            c = f'{n}{o}'
            f = back[c] = forces(o, F, h)
            t = f['tip1' if kind == 'inner' else 'tip2']
            for k, s in m.eye.items():
                m.bearing(s, (t[0] / 2, 0, t[1] / 2), case=c, name=f'{c} {k}')
            a, g = f['spr'], P.CROWN
            if kind == 'inner':
                m.remote(rol, point=(e[0], P.ROLL_Y, e[1]), F=(f['roll'][0], 0, f['roll'][1]), case=c, name=c + ' roller')
                m.remote(Cyl('y', at=(P.CROWN_IN, P.SPR_IN[1] + g), r=g, span=(-13, 13)).of('Arm'), point=(P.CROWN_IN - g * f['lean'], 0, P.SPR_IN[1]), F=(a[0], 0, a[1]), case=c, name=c + ' spring')
            else:
                m.remote(Cyl('y', at=(P.CROWN_OUT, P.SPR_OUT[1] - g), r=g, span=(-13, 13)).of('Arm'), point=(P.CROWN_OUT + g * f['lean'], 0, P.SPR_OUT[1]), F=(-a[0], 0, -a[1]), case=c, name=c + ' spring')
    for c, F, M in (('Sy', (0, 25.0, 0), (0, 0, 0)), ('Sx', (0, 0, 0), (1000.0, 0, 0)), ('Sz', (0, 0, 0), (0, 0, 1000.0))):
        m.remote(m.eye['front'] | m.eye['rear'], point=(0, 0, P.R), F=F, M=M, case=c, name=c)
    for k, s in m.eye.items():
        m.probe_face('eye ' + k, s)
    if kind == 'inner':
        m.probe_face('roller', rol)
        fine = [((7.0, k * 13.8, 62.4), 4.0, .6) for k in (1, -1)] + [((P.FACE_IN, -(28.7 - p['WALL']), 43.0), 5.0, .9)]        # corners of the spring shelf, free edge of the side wall
    else:
        fine = [((6.7, k * 13.1, 78.5), 4.0, .9) for k in (1, -1)]
    fine = [(*q[:2], q[2] * (mesh or 1.0)) for q in fine]
    for size in (5.0, 5.2, 4.8, 5.5, 4.6, 6.0):                              # now and then a mesh has a bad element: again with a slightly different size
        try:
            r = m.run(**{**MESH, 'refine': fine, 'size': size * (mesh or 1.0), 'smallest': MESH['smallest'] * (mesh or 1.0)})
            break
        except (np.linalg.LinAlgError, RuntimeError, ValueError) as x:
            print('   no good mesh, again with another size:', str(x)[:80], flush=True)
    r.back, r.e, r.P = back, (e if kind == 'inner' else None), P
    return r


def together(p, I, O, o, case, F=0.0, h=None):
    """both arms hold the same stiff finger seat: same movement along y, same tilt, same twist. The part of the load that goes over between the arms follows from their stiffness.
    case: load case in the plane of the grip. F: push along +y at the fingertip (5 mm below its end) on top. Without a push the play along the pins leaves the outer arm free along y.
    Returns {case: factor} for the inner and for the outer arm, the movement (along y mm, tilt, twist) at the tip of the inner arm, and the forces along y"""
    import numpy as np
    P = I.r.P
    h = p['FINGER'] - 5 if h is None else h
    unit, n = np.array((25.0, 1000.0, 1000.0)), ('Sy', 'Sx', 'Sz')
    lev = P.TIP_IN + 17.6                                                # distance of the two tip bearings
    ball = np.diag((1 / KB, 2 / (KB * lev ** 2), 2 / (KB * lev ** 2)))
    if not hasattr(I, 'C'):
        for q in (I, O):
            c = np.array([[q.work(a, b) for b in n] for a in n]) / np.outer(unit, unit) + ball
            q.C = (c + c.T) / 2
    Ci, Co = I.C.copy(), O.C.copy()
    if not F:
        Co[0, 0] += 1e4
    Ki, Ko = np.linalg.inv(Ci), np.linalg.inv(Co)
    di, do = (np.array([q.work(a, case) for a in n]) / unit for q in (I, O))
    u, v = (np.array(q) for q in P.dirs(P.theta(o)))
    d, t = ((np.array(q) @ u, np.array(q) @ v) for q in (P.OFF, (0.0, P.H_SEAT + h)))
    at = lambda q: np.array([[1, 0, 0], [-q[1], 1, 0], [q[0], 0, 1.0]])         # force and moments at a point -> the same about the tip of the inner arm
    T, W = at(d), at(t) @ np.array((F, 0, 0))
    x = np.linalg.solve(Ki + T @ Ko @ T.T, W + Ki @ di + T @ Ko @ do)
    wi, wo = Ki @ (x - di), Ko @ (T.T @ x - do)
    return {case: 1.0} | dict(zip(n, wi / unit)), {case: 1.0} | dict(zip(n, wo / unit)), at(t).T @ x, (wi[0], wo[0])


def mixed(a, fa, b, fb):
    return {k: fa * a.get(k, 0.0) + fb * b.get(k, 0.0) for k in {**a, **b}}


def pair(p, layers='x', mesh=None, plate='7075'):
    """both arms of one side with all answers"""
    import numpy as np
    I, O = (Read(arm(k, p, layers, mesh, plate)) for k in ('inner', 'outer'))
    out = dict(unknowns=I.s.ndof + O.s.ndof)
    b = I.r.data['bodies']
    out |= dict(inner_g=b['Arm']['mass_g'], outer_g=O.r.data['bodies']['Arm']['mass_g'], plate_g=b['Lever Plate']['mass_g'])
    for o in ARM_OPEN:
        g, t, s = (together(p, I, O, o, f'{c}{o}') for c in ('grip', 'tip', 'spring'))
        sd = [together(p, I, O, o, f'spring{o}', F) for F in (50.0, -50.0)]
        out[f'side{o}_arms_mm'] = (sd[0][2][0] - sd[1][2][0]) / 2          # without what the springs alone do
        out[f'side{o}_inner_N'], out[f'side{o}_outer_N'] = sd[0][3]
        hold = 0.7 if o < 110 else 0.65                                    # 70 N for hours, 65 N from 110 mm on
        for j, (k, q) in enumerate((('inner', I), ('outer', O))):
            for n, c in (('grip', [g[j]]), ('tip', [t[j]]), ('spring', [s[j]]), ('held', [mixed(t[j], hold, s[j], 1 - hold)]), ('side', [sd[0][j], sd[1][j]])):
                a = [q.worst(z, 'Arm') for z in c]
                out[f'{k}_{n}{o}_along'], out[f'{k}_{n}{o}_across'], out[f'{k}_{n}{o}_at'] = max(z[0] for z in a), max(z[1] for z in a), max(a)[2]
        out[f'plate{o}'] = max(I.worst(c, 'Lever Plate')[0] for c in (g[0], t[0], sd[0][0], sd[1][0]))
        D, e, P = I.r.data['cases'], I.r.e, I.r.P                         # give of the fingertip for 50 N more, the way arm_fem.py does it
        n = np.array(I.r.back[f'grip{o}']['roll']) / np.hypot(*I.r.back[f'grip{o}']['roll'])

        def tip(load):
            a, b, r = (sum(f * np.array(D[c]['probes'][k]['u_mm']) for c, f in load.items()) for k in ('eye front', 'eye rear', 'roller'))
            turn = (r[0] * n[0] + r[2] * n[1]) / (e[1] * n[0] - e[0] * n[1])
            return a[0] - turn * P.R, b[0] - turn * P.R
        c = .5 * math.cos(math.radians(P.theta(o)))
        out[f'give{o}_front'], out[f'give{o}_rear'] = ((x - y) * c for x, y in zip(tip(g[0]), tip(s[0])))
    return out


# ================================================================ strength of the shells
def shell_loads(o, p, F=(100.0, 100.0), h=31.0):
    """forces of fem_body.loads with the numbers of one run, force of the part h above the finger seat"""
    P, _, FB, _ = load(p)
    g = FB.finger
    FB.finger = lambda o, s, f, _g=g: _g(o, s, f, h=h)
    try:
        q, R, T = FB.loads(o, *F)
    finally:
        FB.finger = g
    return dict(q=[(k, [float(x) for x in v]) for k, v in q.items()], F=[float(x) for x in R], T=float(T), roll=P.ROLL_Y)


def less(a, b):
    """loads a minus loads b"""
    return dict(q=[(k, [x - y for x, y in zip(v, w)]) for (k, v), (_, w) in zip(a['q'], b['q'])], F=[x - y for x, y in zip(a['F'], b['F'])], T=a['T'] - b['T'], roll=a['roll'])


SEATS = [((26.7, 30.5, 81.7), 10.0, 1.7), ((46.7, 30.5, 78.5), 10.0, 1.9)]                       # front bearing seats, right side
LUGS = [((-49.4, 12.0, 52.0), 6.0, 1.3), ((42.0, 11.4, 43.5), 6.0, 1.6)]                         # corners at the lugs of the motor plate in the back shell


def shell(cases, change=None, rings='glued', fine=None, size=7.0):
    """both shells with motor plate, motor and foot strips, the model of mechanical/link/fem_body.py, plus the steel outer rings of the 688 bearings (rings='none' leaves them out). cases: {name: shell_loads(...)}"""
    import numpy as np
    from build123d import Cylinder, Location, Plane as BP
    from fea import Box, Cyl, Model, Plane, Ring
    D, _, FB, AF = load(BASE)
    import olga_shared as S
    import params_body as P
    tube = lambda y0, y1, x, z, ro, ri: Location((x, (y0 + y1) / 2, z), (90, 0, 0)) * (Cylinder(ro, y1 - y0) - Cylinder(ri, y1 - y0))
    strips = {(f[0][0] > 0, f[0][1] > 0): BP(origin=f[0], x_dir=f[1], z_dir=f[3]).location for _, _, f, _ in S.foot_strips()[1]}
    m = Model('Shells')
    for n in ('Back Shell', 'Front Shell'):
        m.add(n, 'link/parts_body.py:' + n, 'petcf', layers='y', patch=FB.NO_LIP, holes=3.5, params=change or {})
    m.add('Motor Plate', 'link/parts_drive.py:Motor Plate', '6061', holes=3.5)
    m.screws('Back Shell', 'Front Shell', [Ring('y', at=c, on=P.Y0, r=(P.POST_R + .2, P.POST_R + 1.5)) for c in P.SHOULDER])
    for i, c in enumerate(P.SHOULDER):
        m.tie(Cyl('y', at=c, r=P.POST_R, span=(P.POST_Y, P.Y0)).of('Front Shell'), Cyl('y', at=c, r=P.POST_R + .15).of('Back Shell'), gap=0.25, name=f'post {i + 1}')
    m.screws('Back Shell', 'Motor Plate', [Ring('y', at=c, on=D.YR, r=(2.2, 4.4)) for c in P.LUGS])
    m.add('Motor', tube(D.YR - 44.0, D.YR, 0, D.MZ, 26.4, 5.0), '6061')
    m.screws('Motor Plate', 'Motor', [Ring('y', at=c, on=D.YR, r=(1.4, 2.7)) for c in D.motor_holes(23.75, (15, 135, 255))])
    x_in = S.FOOT_X - S.STRIP['t']
    for s in (1, -1):
        n = 'right' if s > 0 else 'left'
        for y, part, nm in ((S.SIDE_Y[0], 'Front Shell', 'front '), (S.SIDE_Y[1], 'Back Shell', 'rear ')):
            st = 'Strip ' + nm + n
            m.add(st, strips[s > 0, y > 0] * GEO.solid('common/olga_shared_parts.py:Foot Strip'), '6061')
            m.tie(Plane(x=s * x_in).of(st), Plane(x=s * (x_in - S.STRIP['glue'])).of(part), gap=.12, name='epoxy ' + nm + n)
            z, r = S.SIDE_Z + S.SIDE_UP, S.SIDE_HEAD / 2 + .05
            m.fix(Box(x=sorted((s * (x_in + .7), s * (S.FOOT_X - .06))), y=(y - r, y + r), z=(z - r, z + r)).of(st), 'M4 ' + nm + n)
            m.spring(Plane(z=S.LEDGE_Z).of(part) & Box(x=sorted((s * 30, s * 39))), (0, 0, 20000), name='robot plate ' + nm + n)
    where, piv = {'front': (P.CF, P.CF + P.BRG_D), 'rear': (P.CB - P.BRG_D, P.CB)}, {'A': D.A, 'B': D.B}
    hole = {}
    for k, (x, z) in piv.items():
        for s in (1, -1):
            for y, (y0, y1) in where.items():
                n, a, b = f'Ring {k} {y} {s}', y0 + .05 * (y == 'front'), y1 - .05 * (y == 'rear')
                if rings == 'none':
                    hole[s, k, y] = Cyl('y', at=(s * x, z), r=P.BRG_R, span=(y0, y1))
                else:                                                      # not glued: only the half that presses touches the plastic, the other half has 0.02 of air
                    body = tube(a, b, s * x, z, P.BRG_R, 6.9)
                    if rings == 'loose':
                        f = np.array(next(iter(cases.values()))['q'][[q for q, _ in next(iter(cases.values()))['q']].index((s, k, y))][1])
                        f = f / np.hypot(*f)
                        half = Location(BP(origin=(s * x + f[0] * 50, (a + b) / 2, z + f[1] * 50), x_dir=(f[0], 0, f[1]), z_dir=(0, 1, 0))) * _box(100, 100, 20)
                        body = tube(a, b, s * x, z, P.BRG_R - .02, 6.9) + (tube(a, b, s * x, z, P.BRG_R, 6.9) & half)
                    m.add(n, body, 'steel', **AF.PIN)
                    hole[s, k, y] = Cyl('y', at=(s * x, z), r=6.9).of(n)
    for c, w in cases.items():
        if 'q' in w:
            for (s, k, y), f in w['q']:
                m.bearing(hole[s, k, y], (f[0], 0, f[1]), case=c, name=f'{c} {k} {y} {s}')
            m.remote(Plane(y=D.YR).of('Motor'), point=(0, w['roll'], D.MZ), F=(w['F'][0], 0, w['F'][1]), M=(0, w['T'], 0), case=c, name=c + ', motor')
        else:                                                            # 50 N toward the front at one fingertip
            g = np.array(w['side'])
            for k, (x, z) in piv.items():
                for yy, t in (('front', 1), ('rear', -1)):
                    m.bearing(hole[1, k, yy], (t * g[0], 0, t * g[1]), case=c, name=f'{c} {k} {yy}')
                m.force(Plane(y=P.CF + P.BRG_D).of('Front Shell') & Box(x=(x - 8.2, x + 8.2), z=(z - 8.2, z + 8.2)), (0, 25.0, 0), case=c, name=f'{c} {k} push')
    fine = SEATS + LUGS if fine is None else fine
    r = two_steps(m, size, 2.4, fine)
    R, out = Read(r), {}
    for c in cases:
        a, b = (R.worst({c: 1.0}, n) for n in ('Front Shell', 'Back Shell'))
        out[c] = dict(front_along=a[0], front_across=a[1], front_at=a[2], back_along=b[0], back_across=b[1], back_at=b[2], shell_along=max(a[0], b[0]), shell_across=max(a[1], b[1]), energy_mJ=R.work(c, c) / 2)
    return dict(unknowns=r.ndof, shells_g=sum(x.volume for n, x in m.bodies if n.endswith('Shell')) * 1.31e-3), out


def _box(x, y, z):
    from build123d import Box
    return Box(x, y, z)


def shell_side(o, p):
    P, _, FB, _ = load(p)
    k = (P.seat_z(o) + p['FINGER'] - 5 - (P.A[1] + P.B[1]) / 2) / (P.seat_z(o) + 62.0 - (P.A[1] + P.B[1]) / 2)
    return dict(side=[float(x) for x in FB.side_push(o, 50.0) * (1, k)])


def body():
    """all runs in one go: the shells stay the same, only the forces change. grip = 100 N on both fingers at the middle of the pad, tip = near the fingertip, one = one finger alone near its tip, held = 65 N for hours near the fingertip,
    more = what 100 N add to the springs, for the give"""
    cases, key = {}, {}
    for r in plan():
        p = {k: r[k] for k in PAR}
        L = p['FINGER']
        q = dict(grip=shell_loads(134, p, h=L / 2), tip=shell_loads(134, p, h=L - 5), one=shell_loads(134, p, (100, 0), L - 5), held=shell_loads(134, p, (65, 65), L - 5))
        q['more'] = less(q['tip'], shell_loads(134, p, (0, 0), L - 5))
        for n, w in q.items():
            cases[f"{n}{r['run']}"], key[f"{n}{r['run']}"] = w, (r['run'], n)
    for L in (62.0, 80.0):
        for o in (0, 134):
            cases[f'side{L:g} {o}'], key[f'side{L:g} {o}'] = shell_side(o, dict(BASE, FINGER=L)), (f'finger {L:g}, open {o}', 'side')
    head, out = shell(cases)
    write('shells', [dict(run=key[c][0], load=key[c][1], **q, **head) for c, q in out.items()])
    print('complete: shells', head)


# ================================================================ grip, torque, time, play, give (calc.py)
FINGER = {62.0: (.051, .155), 80.0: (.081, .217)}                       # mm at 50 N sideways and at 100 N of grip (simulation/finray/results/hard_final.csv)
HEAT_NM = 1.25                                                          # N m for hours, motion.json heat.for_ever_Nm


def drive(p, A=None, shells=None, quiet=True, **change):
    """A: row of arms.csv. shells: rows of shells.csv for this run and finger, {name: energy}"""
    import contextlib
    import io
    P, C, FB, _ = load(p)
    L = p['FINGER']
    if A:
        for o in (0, 134):
            C.FE_GIVE[o] = (A[f'give{o}_front'], A[f'give{o}_rear'])
            C.FE_SIDE[o] = (50 / A[f'side{o}_arms_mm'], 0.0, 2 * shells[f'side{o}'] / 50)
        C.FE_GIVE.pop(70, None)
    C.FE_FINGER = FINGER[L][0]
    out, txt = {}, io.StringIO()
    with contextlib.redirect_stdout(txt if quiet else sys.stdout):
        C.geometry(out), C.cam_table(out), C.one_table(out), C.play_table(out), C.give_table(out), C.side_table(out), C.stops(out)
        E = C.spring(out)
        C.moving(out, E)
    ops = [o for o in range(0, 135, 2)]
    grip = lambda T: min(P.pad_force(o, T) for o in ops)
    limit = lambda o: max(min(C.torque_cap(o), P.T_MIN), .3)              # torque_limit of motion.json: ONE finger alone may put 500 N on its roller, not more
    short = [min(P.pad_force(o, limit(o)), C.GRIP_MAX) for o in ops]
    D = P.SPR['od'] - P.SPR['wire']
    c = D / P.SPR['wire']
    tau = ((4 * c - 1) / (4 * c - 4) + .615 / c) * 8 * P.spring_force(P.TH_O) * D / (math.pi * P.SPR['wire'] ** 3)
    more = dict(give_all_mm=out['give_50N'] + FINGER[L][1] / 2 + shells['more'] / 100 / 2) if A else {}          # 2 fingers x 100 N x movement / 2 = energy
    return dict(grip_long_N=grip(HEAT_NM), grip_short_N=min(short), grip_short_at_mm=ops[short.index(min(short))], grip_no_limit_N=grip(P.T_MIN), no_power_N=min(P.spring_pad(o) - C.DRAG * 1000 / P.rate(o) for o in range(0, 131, 2)),
                hold_70N_Nm=max((70 - P.spring_pad(o)) * P.rate(o) / P.EFF / 1000 for o in ops),
                wait_Nm=max(v for _, v in out['hold_open']), wait_opening_mm=next((o for o, v in out['hold_open'] if v > HEAT_NM), 140), open_s=out['t_open'], close_s=out['t_close'],
                play_mm=out['play_typical_high'][1], play_no_spring_mm=out['play_no_springs'][1], give_mm=out['give_50N'], **more, give_turn_mm=out['give_front_rear_50N'], side_closed_mm=out['give_side_50N_closed'], side_open_mm=out['give_side_50N'],
                roller_N=out['roller_N'], hertz_MPa=out['hertz_MPa'], cam_turn_deg=out['turn_deg'], cam_wall_mm=out['wall_between'], cam_bend_mm=min(abs(C.groove(o, s)['rho']) for o in range(0, 140, 2) for s in (1, -1)), cam_dia_mm=2 * P.CAM_R,
                spring_share=tau / (2211 / P.SPR['wire'] ** .145), spring_goodman=out['spring_goodman'], stop_30rpm_Nm=max(q[2] for q in out['stop_slow'].values()))


def rows_drive():
    a, h = {r['run']: r for r in read('arms')}, read('shells')
    out = []
    for r in plan():
        p = {k: r[k] for k in PAR}
        q = {}
        if r['run'] in a:
            q = {f'side{o}': next(x['energy_mJ'] for x in h if x['run'] == f"finger {p['FINGER']:g}, open {o}") for o in (0, 134)} | dict(more=next(x['energy_mJ'] for x in h if x['run'] == r['run'] and x['load'] == 'more'))
        out.append({**r, **drive(p, a.get(r['run']), q)})
        print(r['run'], {k: round(v, 3) for k, v in out[-1].items() if k not in r}, flush=True)
    write('drive', out)


# ================================================================ side studies
def side_rows():
    return [dict(layers=l, mesh='same', **BASE) for l in 'yz'] + [dict(layers='x', mesh=m, **BASE) for m in ('coarser', 'finer')] + [dict(layers='x', mesh=f'steel plate {t:g}', **dict(BASE, PLATE=t)) for t in (3.0, 4.0)]


def side_one(layers, mesh, **p):
    if 'steel' in mesh:
        return pair(p, plate='steel')
    return pair(p, layers=layers, mesh=dict(same=1.0, coarser=1.2, finer=.87)[mesh])


SHELLS = dict(asdesigned=(2.6, 2.6), wall=(2.6, 3.2), thick=(3.4, 2.6))  # front and rear skin, side walls


def shell_one(skin, wall):
    """front and rear skin or the side walls thicker, forces as designed"""
    cases = dict(grip=shell_loads(134, BASE), tip=shell_loads(134, BASE, h=57.0), one=shell_loads(134, BASE, (100, 0), 57.0), side=shell_side(134, BASE))
    head, out = shell(cases, change={'params_body.SKIN': skin, 'params_body.WALL': wall})
    head['side_mm'] = 2 * out['side']['energy_mJ'] / 50
    for n, q in out.items():
        head |= {f'{n}_{k}': v for k, v in q.items() if k != 'energy_mJ'}
    return head


def shell_seat(rings):
    """how the bearing seat of the front shell is modelled decides its stress: bare plastic with the pressure of the pin right on it, the steel ring of the bearing glued in, or the ring only pressing"""
    cases = {'tip': shell_loads(134, BASE, h=57.0), 'grip': shell_loads(134, BASE)}
    head, out = shell(cases, rings=rings, fine=SEATS)
    for n, q in out.items():
        head |= {f'{n}_{k}': q[k] for k in ('front_along', 'front_across', 'front_at')}
    return head


def play():
    """one thing at a time: clearance of the ball bearings, width of the groove, play in the gearbox. And another spring in a cam that is already cut"""
    import contextlib
    import io
    b, g, z = '(k, .002, .007, .013, g[k])', 'GROOVE = 13.075', "rad(10 / 60), rad(14 / 60), rad(18 / 60)"
    out = []
    for name, value, patch in [('as designed', '', []),
                               ('ball bearings', 'half the clearance (C2 or pressed)', [(b, '(k, .001, .0035, .0065, g[k])')]), ('ball bearings', 'double the clearance', [(b, '(k, .004, .014, .026, g[k])')]),
                               ('ball bearings', 'worn, 0.05 mm each', [(b, '(k, .04, .05, .06, g[k])')]),
                               ('cam groove', '0.05 narrower (13.00 to 13.05)', [(g, 'GROOVE = 13.030')]), ('cam groove', '0.10 wider (13.15 to 13.20)', [(g, 'GROOVE = 13.175')]),
                               ('gearbox', 'half the play', [(z, 'rad(5 / 60), rad(7 / 60), rad(9 / 60)')]), ('gearbox', 'double the play', [(z, 'rad(20 / 60), rad(28 / 60), rad(36 / 60)')])]:
        _, C, _, _ = load(BASE, patch)
        q = {}
        with contextlib.redirect_stdout(io.StringIO()):
            C.play_table(q)
        out.append(dict(what=name, value=value, play_springs_mm=q['play_typical_high'][1], play_no_springs_mm=q['play_no_springs'][1]))
    write('play', out)
    P, C, _, _ = load(BASE)
    ops, out = range(0, 135, 2), []
    for k in (.7, .8, .9, 1.0, 1.1, 1.2, 1.3):                           # cam as cut for the spring as designed
        s = lambda o: P.spring_pad(o) * k
        mot = lambda o, T: T * 1000 * P.EFF / P.rate(o)
        cap = lambda o: max(min(C.torque_cap(o) + (P.spring_pad(o) - s(o)) * P.rate(o) / 2000 / P.EFF, P.T_MIN), .3)        # torque limit for this spring: a stiffer one takes a part of the 500 N of the roller
        out.append(dict(SPRING=P.SPR['k'] * k, grip_long_N=min(mot(o, HEAT_NM) + s(o) for o in ops), grip_short_N=min(min(mot(o, cap(o)) + s(o), C.GRIP_MAX) for o in ops), no_power_N=min(s(o) - C.DRAG * 1000 / P.rate(o) for o in range(0, 131, 2)),
                        wait_Nm=max(s(o) * P.rate(o) / 1000 for o in range(0, 141)), open_Nm=max(s(o) * P.rate(o) / 1000 / P.EFF for o in range(0, 141))))
    write('spring_swap', out)


def shell_openings():
    """how much the place of the part on the finger matters: the middle of the pad (31 mm above the seat) or the fingertip (57 mm), at every opening"""
    cases = {f'{n} {o}': shell_loads(o, BASE, F, h) for o in (0, 35, 70, 90, 110, 134) for n, h, F in (('middle', 31.0, (100, 100)), ('tip', 57.0, (100, 100)), ('one middle', 31.0, (100, 0)), ('one tip', 57.0, (100, 0)), ('held tip', 57.0, (70, 70) if o < 110 else (65, 65)))}
    head, out = shell(cases)
    write('shell_openings', [dict(opening=float(c.split()[-1]), load=c.rsplit(' ', 1)[0], **q, **head) for c, q in out.items()])
    print('complete: shell_openings', head)


# ================================================================ finer steps
def fine_arm_rows():
    return [dict(WALL=w, WIDTH=b) for w in (3.4, 4.2, 5.0) for b in (15.1, 15.55, 16.0, 16.45, 16.9)]


def fine_arm(WALL, WIDTH):
    return pair(dict(BASE, WALL=WALL, WIDTH=WIDTH))


def fine_drive():
    out = []
    for k in (2.24, 2.52, 2.802, 3.08, 3.36):
        for f in (64.0, 68.0, 72.0, 76.0, 80.0, 84.0, 88.0):
            out.append(dict(SPRING=k, SLOPE=f, **drive(dict(BASE, SPRING=k, SLOPE=f))))
    write('fine_drive', out)
    out = []
    for l in (24.85, 25.85, 26.35, 26.85, 27.35, 27.85, 28.35, 28.85):
        out.append(dict(LEVER=l, **drive(dict(BASE, LEVER=l))))
    write('fine_lever', out)


# ================================================================ effects, tables, charts
WHAT = dict(                                                             # result: (name, unit, digits, what is better: +1 more, -1 less, 0 neither)
    grip_short_N=('Grip, short, weakest opening', 'N', 0, 1), grip_long_N=('Grip for hours, weakest opening', 'N', 1, 1), no_power_N=('Grip without power', 'N', 1, 1),
    wait_Nm=('Torque to wait, worst opening', 'N m', 2, -1), wait_opening_mm=('Widest opening for waiting', 'mm', 0, 1), open_s=('Fastest opening', 's', 3, -1), roller_N=('Force on a roller', 'N', 0, -1),
    cam_wall_mm=('Wall between the cam grooves', 'mm', 2, 1), play_no_spring_mm=('Play, springs not pressing', 'mm', 2, -1), give_mm=('Give at 50 N grip', 'mm', 2, -1), side_open_mm=('Give at 50 N sideways, open', 'mm', 2, -1),
    arm_MPa=('Stress in the inner arm, 100 N', 'MPa', 1, -1), arm_tip_MPa=('Same, part at the fingertip', 'MPa', 1, -1), side_arm_MPa=('Stress in the outer arm, 50 N sideways', 'MPa', 1, -1),
    shell_MPa=('Stress in the shells, 100 N', 'MPa', 1, -1), shell_tip_MPa=('Same, part at the fingertip', 'MPa', 1, -1), shell_one_MPa=('Same, one finger alone, at the tip', 'MPa', 1, -1), mass_g=('Mass of the hand', 'g', 0, -1))


def joined():
    """one row per run with all answers"""
    inn, out, shl = ({r['run']: r for r in read(n)} for n in ('arms_inner', 'arms_outer', 'x'))
    for r in read('shells'):
        if not isinstance(r['run'], str):
            shl.setdefault(r['run'], {})[r['load']] = r
    rows = []
    for r in read('drive'):
        i, o, s = inn.get(r['run']), out.get(r['run']), shl.get(r['run'], {})
        if i:
            r['arm_MPa'], r['arm_tip_MPa'] = max(i['grip0_along'], i['grip134_along']), max(i['tip0_along'], i['tip134_along'])
            r['arm_across_MPa'] = max(i[f'{k}{q}_across'] for k in ('grip', 'tip', 'spring') for q in OPEN)
        if i and o:                                                      # the two arms share a push along y like two springs side by side
            r['side_arm_MPa'] = max(o[f'side{q}_along'] * 2 * o[f'side{q}_N_per_mm'] / (o[f'side{q}_N_per_mm'] + i[f'side{q}_N_per_mm']) for q in OPEN)
            r['outer_tip_MPa'] = max(o['tip0_along'], o['tip134_along'])
            r['mass_g'] = 1268 + 2 * (i['arm_g'] - inn[0]['arm_g'] + o['arm_g'] - out[0]['arm_g'] + i['plate_g'] - inn[0]['plate_g']) + 67.4 * (((r['SPRING'] / 2.802) ** .5) - 1) + 72.1 * ((r['cam_dia_mm'] / 89.4) ** 2 - 1) + (2 * (51 + 5 - 37 - 4) if r['FINGER'] > 70 else 0)
        for n, k in (('grip', 'shell_MPa'), ('tip', 'shell_tip_MPa'), ('one', 'shell_one_MPa')):
            if n in s:
                r[k] = s[n]['shell_along']
        rows.append(r)
    return rows


def effects(rows):
    """effect of every parameter from low to high, and for 10 % more of it. Pairs that cannot be told apart stand together"""
    P16 = [r for r in rows if r['run'] > 0]
    base = next(r for r in rows if r['run'] == 0)
    sign = lambda r, k: 1 if r[k] > (PAR[k][0] + PAR[k][2]) / 2 else -1
    out, pairs = [], []
    for w in WHAT:
        if any(w not in r for r in P16):
            continue
        eff = {k: sum(sign(r, k) * r[w] for r in P16) / 8 for k in PAR}
        two = {}
        for a, b in itertools.combinations(PAR, 2):
            key = tuple(sign(r, a) * sign(r, b) for r in P16)
            two.setdefault(key, []).append(f'{a} x {b}')
        tw = {' = '.join(v): sum(k * r[w] for k, r in zip(key, P16)) / 8 for key, v in two.items()}
        big = max(tw, key=lambda k: abs(tw[k]))
        every = sorted([abs(v) for v in list(eff.values()) + list(tw.values())])
        s0 = 1.5 * every[len(every) // 2]
        pse = 1.5 * (lambda q: q[len(q) // 2])([v for v in every if v < 2.5 * s0] or [0.0])       # Lenth: how big an effect is by chance
        row = dict(result=w, now=base[w], mean_of_plan=sum(r[w] for r in P16) / 16)
        row |= {k: eff[k] for k in PAR} | {k + '_per_10_percent': eff[k] * .1 * PAR[k][1] / (PAR[k][2] - PAR[k][0]) for k in PAR}
        out.append({**row, 'chance_level': 2.57 * pse, 'biggest_pair': big, 'pair_effect': tw[big]})
        pairs += [dict(result=w, pairs=k, effect=v) for k, v in tw.items()]
    write('effects', out)
    write('pairs', pairs)
    return out


# ================================================================ charts, one message each, readable at 700 px width
WALL_MIN = 1.25                                                         # mm, at this wall between the grooves one roller with 500 N bends it with 330 MPa (formula "cam wall" of calc.py)
INK, SOFT, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
BLUE, ORANGE, AQUA, GRAY = '#257de0', '#f47230', '#00b894', '#b8b8b8'
STYLE = {'font.family': ['Segoe UI', 'DejaVu Sans'], 'font.size': 11, 'text.color': INK, 'axes.edgecolor': AXIS, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': 'white', 'axes.facecolor': 'white'}


def head(fig, title, sub, note='Calculated, nothing was measured.'):
    fig.text(.02, .975, title, fontsize=14.5, weight='bold', va='top')
    fig.text(.02, .975 - .42 / fig.get_figheight(), sub, fontsize=11, color=SOFT, va='top')
    fig.text(.02, .012, note, fontsize=9.5, color=SOFT, va='bottom')


def save(fig, name):
    fig.savefig(os.path.join(HERE, name), dpi=140)
    plt.close(fig)
    print(name)


NAME = dict(LEVER='Roller lever longer', PLATE='Lever Plate thicker', WALL='Arm walls thicker', WIDTH='Arms wider', SPRING='Spring stiffer', SLOPE='Cam slope flatter, more grip', FINGER='Finger longer')
PANEL = [('grip_long_N', 'Grip for hours', 1), ('no_power_N', 'Grip without power', 1), ('side_open_mm', 'Give sideways', -1), ('arm_MPa', 'Stress in the inner arm', -1), ('shell_MPa', 'Stress in the shells', -1)]


def chart_effects():
    """chart 1: every parameter hits another number"""
    E = {e['result']: e for e in read('effects')}
    order = ['SLOPE', 'SPRING', 'WIDTH', 'WALL', 'PLATE', 'LEVER', 'FINGER']
    fig, axs = plt.subplots(1, len(PANEL), figsize=(8.8, 4.9), sharey=True)
    fig.subplots_adjust(left=.235, right=.985, top=.70, bottom=.10, wspace=.16)
    for ax, (k, t, better) in zip(axs, PANEL):
        v = [100 * E[k][n + '_per_10_percent'] / E[k]['now'] for n in order]
        for y, q in enumerate(v):
            ax.barh(y, q, height=.52, color=GRAY if abs(q) < 1 else BLUE if q * better > 0 else ORANGE)
            ax.text(q + (.7 if q >= 0 else -.7), y, f'{q:+.0f}' if abs(q) >= .5 else '0', va='center', ha='left' if q >= 0 else 'right', fontsize=10.5)
        ax.axvline(0, color=AXIS, lw=1)
        ax.set_xlim(-23, 23)
        ax.set_xticks([])
        ax.spines['bottom'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.tick_params(axis='y', length=0)
        ax.set_title(t.replace(' in the ', ' in\nthe ').replace(' without ', '\nwithout ').replace(' for ', '\nfor ').replace(' side', '\nside'), fontsize=11, loc='center', color=INK, pad=8)
    axs[0].set_yticks(range(len(order)), [NAME[n] for n in order], color=INK, fontsize=11)
    axs[0].invert_yaxis()
    head(fig, 'Each size has its own job: the cam makes the grip, the arms carry it', 'Change in percent when one size gets 10 % bigger')
    for x, c, t in ((.02, BLUE, 'better'), (.105, ORANGE, 'worse'), (.185, GRAY, 'less than 1 %')):
        fig.patches.append(plt.Rectangle((x, .825), .013, .024, transform=fig.transFigure, color=c))
        fig.text(x + .019, .837, t, fontsize=10.5, va='center')
    save(fig, 'chart_1_effects.png')


def chart_window():
    """chart 2: spring and cam slope, the free window"""
    import numpy as np
    from scipy.interpolate import RectBivariateSpline
    R = read('fine_drive')
    a, b = sorted({r['SPRING'] for r in R}), sorted({r['SLOPE'] for r in R})
    f = lambda k: RectBivariateSpline(a, b, np.array([[next(r[k] for r in R if r['SPRING'] == p and r['SLOPE'] == q) for q in b] for p in a]), kx=2, ky=2)
    x, y = np.linspace(a[0], a[-1], 400), np.linspace(66, 88, 400)          # tighter bends of the groove than 6.55 mm lie at the lower left, outside the window
    G, W, B = (f(k)(x, y).T for k in ('grip_short_N', 'cam_wall_mm', 'cam_bend_mm'))
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    fig.subplots_adjust(left=.115, right=.97, top=.82, bottom=.185)
    ok = (G >= 100) & (W >= WALL_MIN) & (B >= 6.55)
    ax.contourf(x, y, ok, levels=[.5, 1.5], colors=['#cce3fd'])
    ax.contour(x, y, G, levels=[100], colors=[INK], linewidths=1.6)
    ax.contour(x, y, np.where(B >= 6.4, W, np.nan), levels=[WALL_MIN], colors=[INK], linewidths=1.6)
    ax.plot(2.802, 76, 'o', ms=11, color=BLUE, mec='white', mew=2)
    ax.annotate('as designed', (2.802, 76), xytext=(3.0, 77.6), fontsize=11.5, weight='bold', arrowprops=dict(arrowstyle='-', color=SOFT, lw=1), va='center')
    ax.text(3.33, 74.3, 'less than 100 N of grip', ha='right', va='top', fontsize=11, color=SOFT)
    ax.text(3.33, 84.5, f'wall between the two\ngrooves under {WALL_MIN} mm', ha='right', va='center', fontsize=11, color=SOFT)
    ax.text(2.60, 77.2, 'works', ha='center', va='center', fontsize=11.5, color='#0f4a96')
    ax.set_xlim(a[0], a[-1]); ax.set_ylim(66, 88)
    ax.set_yticks(range(66, 89, 4))
    ax.set_xlabel('Spring rate, N/mm'); ax.set_ylabel('Cam slope: grip in N that 1.5 N m gives')
    head(fig, 'Only a small window works, and the design sits in it', 'Blue: 100 N of grip and a cam that holds. A new cam for every point.')
    save(fig, 'chart_2_spring_and_cam.png')



def chart_arms():
    """chart 3: width and wall of the inner arm"""
    R = [r for r in read('fine_arms') if r['kind'] == 'inner']
    base = next(r for r in read('arms_inner') if r['run'] == 0)
    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    fig.subplots_adjust(left=.10, right=.80, top=.81, bottom=.17)
    for w, c in ((3.4, ORANGE), (4.2, BLUE), (5.0, AQUA)):
        q = sorted((r['WIDTH'], max(r['grip0_along'], r['grip134_along'])) for r in R if r['WALL'] == w)
        ax.plot(*zip(*q), '-', color=c, lw=2, marker='o', ms=8, mec='white', mew=1.5)
        ax.annotate(f'wall {w} mm', q[-1], xytext=(10, 0), textcoords='offset points', va='center', fontsize=11.5)
    s = max(base['grip0_along'], base['grip134_along'])
    ax.plot(16, s, 'o', ms=13, mfc='none', mec=INK, mew=1.6)
    ax.text(16.03, s + .42, 'as designed', fontsize=11.5, weight='bold')
    ax.axhline(16, color=SOFT, lw=1.5, ls=(0, (6, 4)))
    ax.text(15.1, 16.15, 'our limit 16 MPa', fontsize=11, color=SOFT, va='bottom')
    ax.set_ylim(0, 18); ax.set_xlim(15.0, 17.0)
    ax.set_xticks([15.1, 15.55, 16, 16.45, 16.9])
    ax.set_xlabel('Width of the side walls, mm'); ax.set_ylabel('Highest stress, MPa')
    ax.grid(axis='y', color=GRID, lw=1); ax.set_axisbelow(True)
    head(fig, 'One millimeter of wall helps twice as much as one of width', 'Inner arm, 100 N at the middle of each pad, 134 mm open')
    save(fig, 'chart_3_arm_walls.png')




def charts():
    global plt
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update(STYLE)
    chart_effects()
    chart_window()
    chart_arms()


def readme_table():
    """the table of effects in README.md, between its two marks"""
    f = os.path.join(HERE, 'README.md')
    if not os.path.exists(f):
        return
    short = dict(SLOPE='flatter cam', SPRING='stiffer spring', LEVER='longer roller lever', WIDTH='wider arm walls', WALL='thicker arm walls', PLATE='thicker Lever Plate', FINGER='longer finger')
    out = ['| Answer | As designed | ' + ' | '.join('10 % ' + v for v in short.values()) + ' |', '|---|' + '---:|' * 8]
    for e in read('effects'):
        name, unit, d, _ = WHAT[e['result']]
        if name.startswith('Same'):
            name = {'arm_tip_MPa': 'Stress in the inner arm, 100 N near the fingertip', 'shell_tip_MPa': 'Stress in the shells, 100 N near the fingertip', 'shell_one_MPa': 'Stress in the shells, one finger alone'}[e['result']]
        num = lambda v, n: f'{v:+.{n}f}'.replace('-', '\u2212') if abs(v) >= .5 * 10 ** -n else '0'
        out.append(f"| {name}, {unit} | {e['now']:.{d}f} | " + ' | '.join(num(e[k + '_per_10_percent'], d) for k in short) + ' |')
    s = open(f, encoding='utf8').read()
    a, b = '<!-- table effects -->', '<!-- end of table -->'
    s = s[:s.index(a) + len(a)] + '\n' + '\n'.join(out) + '\n' + s[s.index(b):]
    open(f, 'w', encoding='utf8', newline='\n').write(s)


if __name__ == '__main__':
    a = sys.argv[1:] or ['help']
    pick = lambda r: {k: r[k] for k in PAR}
    if a[0] == 'try':
        t = time.time()
        print(pair(dict(BASE)), round(time.time() - t))
    elif a[0] in ('strength', 'arms', 'body', 'shell', 'side', 'fine'):       # everything with finite elements, or one piece. LIMIT_S = seconds after which no new row starts
        on = lambda n: a[0] in ('strength', n)
        if on('body') and not read('shells'):
            body()
        if on('arms'):
            do('arms', plan(), lambda run, **p: pair(p))
        if on('shell'):
            if not read('shell_openings'):
                shell_openings()
            do('shell_seat', [dict(rings=n) for n in ('none', 'glued', 'loose')], shell_seat)
            do('shell_walls', [dict(skin=x, wall=w) for x, w in SHELLS.values()], shell_one)
        if on('side'):
            do('side_arms', side_rows(), side_one)
        if on('fine'):
            do('fine_arms', fine_arm_rows(), fine_arm)
    elif a[0] == 'drive':
        rows_drive()
    elif a[0] == 'play':
        play()
    elif a[0] == 'fine_drive':
        fine_drive()
    elif a[0] == 'report':
        R = joined()
        write('all_runs', R)
        for e in effects(R):
            u = WHAT[e['result']]
            print(f"{u[0]:42s} now {e['now']:8.3f} {u[1]:4s} | 10 % more: " + '  '.join(f"{k} {e[k + '_per_10_percent']:+.3f}" for k in PAR) + f" | chance {e['chance_level']:.3f} | {e['biggest_pair']} {e['pair_effect']:+.3f}")
        charts()
        readme_table()
    else:
        print(__doc__)
