"""Designed experiments for OLGA Iris: which size matters, and is the chosen value a good one? Everything is calculated, nothing was measured.

    python experiments.py teeth      one tooth of every gear pair of the plan, finite elements       (9 pairs, about 2 minutes, 1 GB of memory)
    python experiments.py arm        one arm with sector and steel cores, finite elements            (17 runs, about 40 minutes, 2 GB)
    python experiments.py parts      size and mass of the printed parts from the CAD                  (17 runs, about 20 minutes, 10 GB)
    python experiments.py mesh       the arm as designed with a coarser and a finer mesh             (2 runs)
    python experiments.py drive      force, opening, time, play and give for all 256 combinations    (1 minute, after "teeth")
    python experiments.py springs    other springs that one can buy, from data/shop_springs.csv      (seconds)
    python experiments.py search     every hand that can be built from a fine grid of sizes          (1 minute)
    python experiments.py variants   the hand as designed with one change at a time                  (seconds)
    python experiments.py report     effects, and the tables in README.md                            (seconds)

Files in mechanical/ are only read: the numbers are changed while the scripts are loaded. Results: data/*.csv. A finished row is not calculated again.
After the CAD has changed delete the files in data/ except shop_springs.csv and run everything again. Needs the packages of dev/simulation/fea/requirements.txt.

The plan: 8 sizes, two levels, 16 runs, 2^(8-4), resolution IV. The effect of one size is not mixed with another size nor with a pair of sizes.
Pairs are mixed with other pairs: SHORT = RATIO x MODULE x WIDTH, HEIGHT = SIZE x MODULE x WIDTH, SPRING = SIZE x RATIO x MODULE, FINGER = SIZE x RATIO x WIDTH.
What needs no finite elements of the arm is calculated for all 2^8 = 256 combinations. There nothing is mixed, and it shows how good the 16 runs are."""
import contextlib
import csv
import concurrent.futures as futures
import importlib.util
import io
import itertools
import json
import math
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '../../../..'))
IRIS = os.path.join(ROOT, 'mechanical', 'iris')
DATA = os.path.join(HERE, 'data')
TMP = os.environ.get('DOE_TMP') or os.path.join(tempfile.gettempdir(), 'doe_iris')            # the solver writes a json file per run here
sys.dont_write_bytecode = True
for _d in ('dev/simulation/fea', 'mechanical/cadkit', 'mechanical/common'):
    sys.path.insert(0, os.path.join(ROOT, *_d.split('/')))
import geometry as GEO                                                  # noqa: E402

# name: (low, as designed, high, unit, what a maker would call it)
PAR = dict(
    SIZE=(42.0, 45.0, 48.0, 'mm', 'Pivots, distance from the middle'),
    SHORT=(0.0, 0.0, 4.0, 'mm', 'Arms, shorter than this distance'),
    MODULE=(1.5, 1.5, 2.0, 'mm', 'Teeth, module'),
    RATIO=(2.0, 2.333, 2.75, '', 'Gear ratio, sector to gear'),
    WIDTH=(12.0, 15.0, 18.0, 'mm', 'Teeth, width'),
    HEIGHT=(15.0, 17.0, 19.0, 'mm', 'Arms, height'),
    SPRING=(65.0, 80.0, 95.0, 'degrees', 'Springs, wound in the closed hand'),
    FINGER=(7.5, 8.5, 10.0, 'mm', 'Fingers, radius'))
BASE = {k: v[1] for k, v in PAR.items()}
LIMIT = dict(short=(16.0, 8.0), held=(10.0, 5.0))                       # PET-CF, MPa along and across the layers
END = 2 * math.degrees(math.asin((150 / 2 + 8.5) / 90.0))               # every run opens its arms as far as the hand as designed, 136.2 degrees. So the largest opening is a result
LONG_NM = 1.10                                                          # N m of the motor for hours (motion.json, heat.for_ever_Nm)
SHORT_NM = 2.43                                                         # N m of the motor for a short time
LINE = 0.38                                                             # mm, thinnest line that we count on. The print profile draws 0.42 and may make a line as thin as 0.34 where a wall ends (0.4 nozzle, wall generator Arachne)

GEN = dict(SHORT=('RATIO', 'MODULE', 'WIDTH'), HEIGHT=('SIZE', 'MODULE', 'WIDTH'), SPRING=('SIZE', 'RATIO', 'MODULE'), FINGER=('SIZE', 'RATIO', 'WIDTH'))


def plan():
    """run 0 = as designed, 1 to 16 = the plan"""
    out = [dict(run=0, **BASE)]
    for i, q in enumerate(itertools.product((-1, 1), repeat=4)):
        s = dict(zip(('WIDTH', 'MODULE', 'RATIO', 'SIZE'), q))
        s.update({k: s[a] * s[b] * s[c] for k, (a, b, c) in GEN.items()})
        out.append(dict(run=i + 1, **{k: PAR[k][0 if s[k] < 0 else 2] for k in PAR}))
    return out


def everything():
    """run 0 and all 256 combinations of low and high"""
    return [dict(run=0, **BASE)] + [dict(run=i + 1, **dict(zip(PAR, q))) for i, q in enumerate(itertools.product(*[(v[0], v[2]) for v in PAR.values()]))]


# ================================================================ the scripts of the hand with other numbers
def gear(p):
    """module, teeth of pinion and sector, distance of their axes. The number of teeth of the pinion can be divided by 3: three screws lie under it, 120 degrees apart, and a key has to reach each of them through a gap.
    So the ratio of a run is only near its level. The effects are calculated with the ratio that the run really has"""
    m = p['MODULE']
    n = round(2 * p['SIZE'] / m)
    zp = p.get('ZP') or 3 * round(n / (1 + p['RATIO']) / 3)
    return m, zp, n - zp, m * n / 2


def angle(R, L, d):
    """arm angle at which the finger stands d away from the middle of the hand"""
    return math.degrees(math.acos((R * R + L * L - d * d) / (2 * R * L)))


def reach(R, L, ph):
    return math.sqrt(R * R + L * L - 2 * R * L * math.cos(math.radians(ph)))


def changes(p):
    """what has to be changed in params.py. The steel cores (60 mm), bearings, motor, hub screws, springs and foot stay the same"""
    m, zp, zs, R = gear(p)
    L, f, w, h = R - p['SHORT'], p['FINGER'], p['WIDTH'], p['HEIGHT']
    z1 = 78.6 + w                                                       # upper face of the sectors, everything above follows
    arm = z1 + 7.0 + 3.1 + 1.0
    end = p.get('END') or END
    q = dict(R=R, L=L, M=m, ZP=zp, ZS=zs, FINGER_R=f, TIP_R=f - .4, OPEN_MAX=2 * (reach(R, L, end) - f), PIN_Z=(78.3, 78.3 + w), SEC_Z=(78.6, z1), ARM_Z=(arm, arm + h), TIP_Z=arm + 65.4, HUB_Z=(71.5, 73.7, 73.0 + w))
    q['SPRING.preload'] = p['SPRING']
    if 'RATE' in p:
        q['SPRING.rate'] = p['RATE']
    step = 360.0 / zs
    q['SEC_SPACES'] = 1 + math.ceil((end - angle(R, L, f / math.cos(math.radians(30))) + 13.4) / step - 1e-6)
    return q


PATCH = [('params', 'PHI0 = 2 * math.degrees(math.asin(FINGER_R / math.cos(math.radians(30)) / (2 * L)))', 'PHI0 = math.degrees(math.acos((R * R + L * L - (FINGER_R / math.cos(math.radians(30))) ** 2) / (2 * R * L)))'),
         ('params', 'return 2 * math.degrees(math.asin((o / 2 + FINGER_R) / (2 * L)))', 'return math.degrees(math.acos((R * R + L * L - (o / 2 + FINGER_R) ** 2) / (2 * R * L)))'),
         ('params', 'return 2 * (2 * L * math.sin(math.radians(ph) / 2) - FINGER_R)', 'return 2 * (math.sqrt(R * R + L * L - 2 * R * L * math.cos(math.radians(ph))) - FINGER_R)')]          # the same formulas for arms that are shorter than the pivot circle


def _load(name, params=(), patch=()):
    sys.modules.pop(name, None)
    f = os.path.join(IRIS, name + '.py')
    sp = importlib.util.spec_from_file_location(name, f, loader=GEO._Loader(name, f, dict(params), list(patch)))
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    sp.loader.exec_module(m)
    return m


def load(p):
    """params.py and calc.py with the numbers of one run"""
    for n in ('params', 'params_body', 'calc'):
        sys.modules.pop(n, None)
    P = _load('params', changes(p), [q[1:] for q in PATCH])
    s = (P.RS / 31.5) ** 4 * p['WIDTH'] / 15
    C = _load('calc', {}, [('lever = lambda o: P.L * math.cos(rad(P.phi(o) / 2))', 'lever = lambda o: P.R * P.L * math.sin(rad(P.phi(o))) / (o / 2 + P.FINGER_R)'),
                           ('.066 * .045 ** 2', f'.066 * {P.L / 1000} ** 2'), ('.027 * .018 ** 2', f'{.027 * s} * .018 ** 2')])
    return P, C


# ================================================================ csv
def read(name):
    f = os.path.join(DATA, name + '.csv')
    if not os.path.exists(f):
        return []

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return v
    with open(f, encoding='utf8', newline='') as h:
        return [{k: num(v) for k, v in r.items()} for r in csv.DictReader(h)]


def write(name, rows):
    os.makedirs(DATA, exist_ok=True)
    f = os.path.join(DATA, name + '.csv')
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with open(f + '.tmp', 'w', encoding='utf8', newline='') as h:
        w = csv.DictWriter(h, cols, lineterminator='\n')
        w.writeheader()
        w.writerows([{k: (float('%.5g' % v) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
    os.replace(f + '.tmp', f)


def own_process(name, tries, r):
    """runs the function name(**r, **try) in a new Python, the next try when it fails. The mesher keeps the error of a failed mesh until its process ends, so a second try in the same process fails as well"""
    for k, more in enumerate(tries):
        q = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), 'one', name, json.dumps({**r, **more})], capture_output=True, text=True, encoding='utf8', errors='replace')
        got = [z for z in q.stdout.splitlines() if z.startswith('RESULT ')]
        if got:
            return json.loads(got[-1][7:])
        print(f'   {name}: try {k + 1} failed {more}:', (q.stderr.strip().splitlines() or ['?'])[-1][:140], flush=True)
    raise RuntimeError('no try worked')


def do(name, rows, fn, jobs=1):
    """runs fn for every row that is not in the csv file yet. jobs = so many at the same time"""
    have = read(name)
    same = lambda a, b: a == b or str(a) == str(b) or (isinstance(a, float) and isinstance(b, (int, float)) and abs(a - b) < 1e-4 * max(1, abs(b)))
    todo = [r for r in rows if not any(all(same(h.get(k), v) for k, v in r.items()) for h in have)]

    def one(r):
        t = time.time()
        try:
            return r, {**fn(**r), 'seconds': round(time.time() - t, 1)}
        except Exception as e:                                          # a shape that cannot be built must not stop the others
            return r, f'{type(e).__name__} {str(e)[:300]}'
    with futures.ThreadPoolExecutor(jobs) as pool:
        for f in futures.as_completed([pool.submit(one, r) for r in todo]):
            r, q = f.result()
            if isinstance(q, str):
                print('FAILED', r, q, flush=True)
                continue
            have.append({**r, **q})
            write(name, sorted(have, key=lambda h: h.get('run', 0)))
            print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in have[-1].items()}, flush=True)
    print('complete:', name)


# ================================================================ finite elements: one tooth
ROOT_R, THIN = 0.46, 0.30                                               # params.py: round of the tooth root, play of the teeth since 2 January 2027 (0.20 before)
TOOTH_W = 14.7                                                          # mm of width that carry in the hand as designed
AL = math.radians(20)


def contact(m, zp, zs):
    """radii on the sector: tip, and the highest place where one tooth is alone in a perfect gear; contact ratio"""
    r1, r2 = m * zp / 2, m * zs / 2
    ra1, rb1, ra2, rb2 = r1 + m, r1 * math.cos(AL), r2 + m, r2 * math.cos(AL)
    pb = math.pi * m * math.cos(AL)
    e2 = math.sqrt(ra2 ** 2 - rb2 ** 2)
    z = math.sqrt(ra1 ** 2 - rb1 ** 2) + e2 - (r1 + r2) * math.sin(AL)
    return ra2, math.hypot(rb2, e2 - (z - pb)), z / pb


def tooth(M, ZP, ZS, play=THIN, size=1.0):
    """the model of mechanical/iris/fem_tooth.py for any gear: three teeth of the sector, 100 N along the pitch circle on the middle one. Stress at the root, MPa"""
    import gear2d
    import numpy as np
    from build123d import Polygon, extrude
    from fea import Box, Model
    ZP, ZS, k, T, rs = int(ZP), int(ZS), M / 1.5, 2.0, M * ZS / 2
    st = 2 * math.pi / ZS
    root, flank = gear2d.space(M, ZS, play, n_f=7, n_i=9, rho=ROOT_R)
    half, pts = root + flank[1:], []
    for i in range(-1, 2):
        o, e = (i - .5) * st, (i + .5) * st
        pts += [(o + a, r) for a, r in half] + [(e - a, r) for a, r in half[::-1]]
    pts = [q for i, q in enumerate(pts) if i == 0 or abs(q[0] - pts[i - 1][0]) + abs(q[1] - pts[i - 1][1]) > 1e-9]
    w, ri = 1.5 * st, rs - 5 * M
    ring = [(ri, w - 2 * w * i / 6) for i in range(7)]
    body = extrude(Polygon(*[(r * math.cos(a), r * math.sin(a)) for a, r in pts], *[(r * math.cos(a), r * math.sin(a)) for r, a in ring], align=None), T)
    m = Model(f'One tooth, module {M}, {ZP} and {ZS} teeth')
    m.add('Teeth', body, 'petcf', layers='z')
    m.fix(Box(x=(ri - 2 * k, ri + .02)), name='rest of the sector')
    tip, one, ratio = contact(M, ZP, ZS)
    side = [(r * math.cos(st / 2 - a), r * math.sin(st / 2 - a), r) for a, r in flank]
    for case, want in (('flank', one), ('tip', tip)):
        i = max([j for j in range(len(side) - 1) if side[j][2] <= want - 1e-6] or [0])
        (x0, y0, _), (x1, y1, _) = side[i], side[i + 1]
        m.remote(Box(x=(x0 - .02, x1 + .02), y=(min(y0, y1) - .02, max(y0, y1) + .02)), point=((x0 + x1) / 2, (y0 + y1) / 2, T / 2), F=(-100 * math.tan(AL) * T / TOOTH_W, -100 * T / TOOTH_W, 0), case=case, name=case)
    f = min(half, key=lambda q: abs(q[1] - (rs - M - .05)))
    spots = [((f[1] * math.cos(st / 2 - f[0]), s * f[1] * math.sin(st / 2 - f[0]), T / 2), 1.6 * k, .22 * k) for s in (1, -1)]
    r = m.run(size=size * k, smallest=.25 * k, curvature=4, refine=spots, meshes=2, finer=.8, max_dof=200000, near=.4, quiet=True)
    q = r.sols[-1]
    X = q.m.X[q.rn]
    R = np.hypot(X[:, 0], X[:, 1])
    at = (R < rs - .5 * M) & (R > rs - 2.5 * M) & (np.abs(np.arctan2(X[:, 1], X[:, 0])) < .75 * st)      # the root of the middle tooth, without the loaded face
    mt = q.model.mats[0]
    out = {c: float((mt.judge(q.sig[q.cases.index(c)][at])['along layers'] * mt.along).max()) for c in ('flank', 'tip')}
    return dict(flank_MPa=out['flank'], tip_MPa=out['tip'], contact_ratio=ratio, unknowns=q.ndof)


def pairs_of_gears():
    """the nine pairs of the plan, and the pair of the hand with the play of its first drawings, for which mechanical/iris/fem_tooth.py gave 15.6 and 21.6 MPa"""
    return [dict(M=m, ZP=zp, ZS=zs, play=THIN) for m, zp, zs in dict.fromkeys(gear(r)[:3] for r in everything())] + [dict(M=1.5, ZP=18, ZS=42, play=.20)]


# ================================================================ finite elements: one arm
EDGE = 2.0                                                              # mm. Closer than this to an edge without a radius, a glued face or a support a stress has no true value: left out
MESH = dict(size=3.2, finer=.8, max_dof=130000, smallest=1.0)


def cad(p):
    return {'params.' + k: v for k, v in changes(p).items()}


def arm_model(p, o=80.0, sink=.1, wedge=.87):
    """arm, sector, inner ring and both steel cores as in mechanical/iris/fem_arm.py. Cases: 100 N of grip at one finger, 5 mm below its tip, and 100 N square to the grip. sink = depth of the M6 heads below the surface, wedge = width of the piece with the loaded teeth, in teeth"""
    from fea import Box, Cyl, Model
    for n in ('params', 'fem_arm'):
        sys.modules.pop(n, None)
    if IRIS not in sys.path:
        sys.path.insert(0, IRIS)
    D = _load('params', {**changes(p), 'M6.sink': sink}, [q[1:] for q in PATCH])
    import fem_arm as A                                                 # only its small helpers for round and hexagon bars
    shape = lambda n: GEO.solid('iris/parts_drive.py:' + n, params={**cad(p), 'params.M6.sink': sink}, patch=PATCH, simplify=False)
    ph, m6 = D.phi(o), D.M6
    rh, rs = m6['head'] / 2, m6['d'] / 2
    k = rh - rs
    c, s = math.cos(math.radians(ph)), math.sin(math.radians(ph))
    FR = ((0, 0, 0), (c, s, 0), (-s, c, 0), (0, 0, 1))
    m = Model(f'Arm of OLGA Iris, opening {o:g} mm')
    t, half = math.radians(-ph), wedge * math.radians(D.STEP)
    far, zt = D.RS + D.M + 7, D.SEC_Z[1] + 1.4                          # only the teeth near the pinion stay in the mesh
    keep = A.solid(A.extr([(0, 0), (far * math.cos(t - half), far * math.sin(t - half)), (far * math.cos(t + half), far * math.sin(t + half))], 70, zt))
    sec = A.solid(shape('Sector') - (A.cyl(D.RS + D.M + 3, 70, zt) - A.cyl(D.RS - 1.25 * D.M - .32, 70, zt) - keep))
    m.add('Arm', A.solid(shape('Arm')), 'petcf', layers='z', load='short', frame=FR)
    m.add('Sector', sec, 'petcf', layers='z', load='short', frame=FR)
    zt, zb = D.ARM_Z[1] - m6['sink'], D.SLEEVE_Z + m6['sink']
    core = A.hexa(D.CORE['af'] - .2, D.PIVOT_Z, D.PIVOT_Z + D.CORE['l']) + A.cyl(rs - .3, D.PIVOT_Z + D.CORE['l'] - 1, zt - k + .01) + A.cone(rs, rh, zt - k, zt) + A.cyl(rs - .3, zb + k - .01, D.PIVOT_Z + 1) + A.cone(rh, rs, zb, zb + k)
    STEEL = dict(E=205000.0, yield_=640.0, allow=300.0)
    m.add('Core', A.solid(core), 'steel', frame=FR, **STEEL)
    z0, z1 = D.TOP_BRG
    mid = (z0 + z1) / 2
    m.add('Ring', A.solid(A.cyl(14.5, z0, z1) + A.cyl(14.6, mid - 1.5, mid + 1.5) - A.cyl(D.NECK[1] + .025, z0 - 1, z1 + 1)), 'steel', **STEEL)
    zf = D.ARM_Z[0] + m6['sink']
    fin = A.hexa(D.CORE['af'] + D.CORE['play'], D.CORE_Z, D.CORE_Z + D.CORE['l'], D.L, 0, D.CORE_TURN) + A.cyl(rs - .3, zf + k - .01, D.CORE_Z + 1, D.L) + A.cone(rh, rs, zf, zf + k, D.L)
    m.add('Finger', A.solid(fin), 'steel', frame=FR, **STEEL)
    m.tie(Cyl('z', at=(0, 0), r=D.NECK[1]).of('Arm'), Cyl('z', at=(0, 0), r=D.NECK[1] + .025).of('Ring'), gap=.06, name='neck in the inner ring')
    m.cylinder(Cyl('z', at=(0, 0), r=14.6).of('Ring'), radial=True, axial=True, turning=False, name='upper bearing')
    m.cylinder(Cyl('z', at=(0, 0), r=D.SHAFT[1], span=D.LOW_BRG).of('Sector'), radial=True, axial=False, turning=False, name='lower bearing')
    zm = (D.SEC_Z[0], min(D.SEC_Z[1], D.PIN_Z[1]))
    teeth = Box(x=(D.RS - 1.07 * D.M, D.RS + 1.67 * D.M), y=(-2.4 * D.M, 2.4 * D.M), z=(zm[0] - .1, zm[1])).of('Sector')
    m.spring(teeth, (0, 3e5, 0), name='pinion')
    pad = (D.L * c, D.L * s, D.TIP_Z - 5)
    u = (pad[0] - D.R, pad[1])
    n = math.hypot(*u)
    u = (u[0] / n, u[1] / n)                                            # a gripped part pushes the finger away from the middle
    v = (-u[1], u[0])
    top = Box(z=(D.ARM_Z[1] + 15, None)).of('Finger')
    for case, w in (('grip', u), ('side', v)):
        Ft = 100.0 * (pad[0] * w[1] - pad[1] * w[0]) / D.RS
        m.remote(top, point=pad, F=(100 * w[0], 100 * w[1], 0), case=case, name='pad')
        m.remote(teeth, point=(D.RS, 0, sum(zm) / 2), F=(-abs(Ft) * math.tan(AL), 0, 0), case=case, name='teeth push apart')
    m.probe_face('finger', top)
    return m, u, v


TRIES = [dict(sink=a, wedge=b) for a, b in ((.1, .87), (0.0, .87), (0.0, .80), (.1, .95), (.3, .83), (0.0, .93))]           # the mesher sometimes finds no way round the heads of the M6 or along the cut between two teeth. Nothing is loaded there, so these places may move a little


def arm(p, mesh=1.0, o=80.0, sink=.1, wedge=.87):
    """solves arm_model()"""
    import numpy as np
    m, u, v = arm_model(p, o, sink, wedge)
    r = m.run(size=MESH['size'] * mesh, meshes=2, finer=MESH['finer'], max_dof=MESH['max_dof'] if mesh >= 1 else 200000, smallest=MESH['smallest'] * mesh, quiet=True)
    os.makedirs(TMP, exist_ok=True)
    r.save('arm', folder=TMP)
    d = json.load(open(os.path.join(TMP, 'arm.json'), encoding='utf8'))
    from scipy.spatial import cKDTree
    q = r.sols[-1]
    X = q.m.X[q.rn]
    bad = np.unique(np.concatenate([q.sharp] + [np.unique(z['nodes']) for z in q.sup if z['kind'] != 'spring' and not z['quiet']]).astype(int))
    dist = cKDTree(q.m.X[bad]).query(X)[0]
    out = {}
    for case, w in (('grip', u), ('side', v)):
        S = q.sig[q.cases.index(case)]
        for tag, away in (('', EDGE), ('_edge', 0.0)):
            best = [0.0, 0.0, '']
            for b, name in enumerate(q.m.names):
                if name not in ('Arm', 'Sector'):
                    continue
                i = np.flatnonzero((q.rb == b) & (dist >= away))
                j, mt = q.model.mats[b].judge(S[i]), q.model.mats[b]
                a, x = j['along layers'] * mt.along, j['across layers'] * mt.across
                if a.max() > best[0]:
                    best[0], best[2] = float(a.max()), name + ' ' + ' '.join(f'{z:.1f}' for z in X[i[np.argmax(a)]])
                best[1] = max(best[1], float(x.max()))
            out[f'{case}_along{tag}'], out[f'{case}_across{tag}'], out[f'{case}_at{tag}'] = best
        mv = d['cases'][case]['probes']['finger']['u_mm']
        out[f'{case}_mm'] = mv[0] * w[0] + mv[1] * w[1]
        out[f'{case}_mm_cross'] = mv[0] * (v if case == 'grip' else u)[0] + mv[1] * (v if case == 'grip' else u)[1]
    return dict(**out, unknowns=q.ndof)


# ================================================================ outside of the housing, mass
AIR = None


def swept(P, n=90):
    """places that the tips of the teeth reach, seen from the middle of the hand, pivot on the x axis"""
    lo, hi, ra = P.PHI0 + P.SEC_LAST, P.PHI1 + P.SEC_FIRST, P.RS + P.M
    return [(P.R - ra * math.cos(math.radians(lo + (hi - lo) * i / n)), -ra * math.sin(math.radians(lo + (hi - lo) * i / n))) for i in range(n + 1)]


def head(P, air=None):
    """(HEAD_C, HEAD_R) of params_body.py: the rounded triangle that holds the three sectors with the same wall and the same air as in the hand as designed, and its largest width"""
    global AIR
    c = 30.0 * P.R / 45
    S = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3) for x, y in swept(P)]
    need = max(max(x * math.cos(t) + y * math.sin(t) for x, y in S) - c * max(math.cos(t - a) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)) for t in (math.radians(3 * i) for i in range(120)))
    if air is None:
        if AIR is None:
            AIR = 47.6 - head(_load('params', changes(BASE), [q[1:] for q in PATCH]), 0.0)[1]
        air = AIR
    r = need + air
    return c, r, 2 * (r + c * math.cos(math.radians(30)))


def parts(p):
    """volume of the five printed parts from the CAD, mass of the hand"""
    D = _load('params', changes(p), [q[1:] for q in PATCH])
    c, r, _ = head(D)
    flat = c * .5 + r
    q = cad(p) | {'params_body.HEAD_C': c, 'params_body.HEAD_R': r, 'params_body.SCREW_R': round(flat - 12.6, 2), 'params_body.PINION_ROOM': max(17.6, D.RP + D.M + .6)}
    out = {}
    for n, f in (('Arm', 'parts_drive'), ('Sector', 'parts_drive'), ('Finger Sleeve', 'parts_drive'), ('Crown', 'parts_body'), ('Body', 'parts_body')):
        v = GEO.solid(f'iris/{f}.py:{n}', params=q, patch=PATCH, simplify=False).volume
        out[n.lower().replace(' ', '_') + '_g'] = v * (1.21e-3 if n == 'Finger Sleeve' else 1.31e-3)
    out['pinion_g'] = math.pi * (D.RP ** 2 - 36) * p['WIDTH'] * 7.85e-3
    return out


with open(os.path.join(IRIS, 'motion.json'), encoding='utf8') as _f:
    MASS = json.load(_f)['mass_g']                                      # g, whole hand as designed


def mass(q, base):
    """g. Only the parts that change"""
    return MASS + sum(k * (q[n] - base[n]) for n, k in (('arm_g', 3), ('sector_g', 3), ('finger_sleeve_g', 3), ('crown_g', 1), ('body_g', 1), ('pinion_g', 1)))


# ================================================================ can it be built?
def problems(p, P, C):
    """why a run cannot be built, short texts"""
    import gear2d
    out = []
    root, flank = gear2d.space(P.M, P.ZS, P.THIN, rho=P.ROOT)
    tip = 2 * (math.pi / P.ZS - flank[-1][0]) * (P.RS + P.M)             # a printed tooth at its tip
    if tip < 2 * LINE:
        out.append(f'teeth too fine for the printer: {tip:.2f} mm at the tip')
    if P.ZP < 14:
        out.append(f'gear with {P.ZP} teeth: cut away at the root')
    if P.RP - 1.25 * P.M - 6 < 2.0:
        out.append(f'{P.RP - 1.25 * P.M - 6:.1f} mm of steel round the bore of the gear')
    if key_room(P) < 0.05:
        out.append('no way for the key to the screws under the gear')
    turn = (P.PHI1 - P.PHI0 + 4.0) * P.RATIO
    if turn > 355:
        out.append(f'motor turns {turn:.0f} degrees')
    wound = P.SPRING['preload'] + P.PHI1 - P.PHI0 + 1.5
    if wound > P.SPRING['most'] - 25:
        out.append(f'spring wound {wound:.0f} degrees')
    if P.SLEEVE_Z + .5 > P.LOW_BRG[0]:
        out.append('steel core too short')
    return out


def key_room(P, r0=13.5, k=0.87):
    """air between a 1.5 mm key and the teeth of the pinion, when it goes down to the three screws of the hub on radius 13.5. They stand 120 degrees apart, so only a pinion whose teeth can be divided by 3 has a gap over each of them"""
    import gear2d
    if P.RP + P.M <= r0 - k:
        return 9.9
    try:
        root, flank = gear2d.space(P.M, P.ZP, 0.0, n_i=15, rho=.25)
        prof = sorted([(r, a) for a, r in root + flank])
    except ValueError:                                                   # very few teeth: straight line between root and tip is good enough here
        prof = [(P.RP - 1.25 * P.M, math.pi / 2 / P.ZP * .6), (P.RP, math.pi / 2 / P.ZP), (P.RP + P.M, math.pi / 2 / P.ZP * 1.55)]
    off = 0.0 if P.ZP % 3 == 0 else 2 * math.pi / P.ZP / 3
    best = 9.9
    if prof[0][0] > r0 - k:
        return -(prof[0][0] - r0 + k)
    for i in range(61):
        r = r0 - k + 2 * k * i / 60
        if r > P.RP + P.M:
            break
        a = next((a0 + (a1 - a0) * (r - q0) / max(q1 - q0, 1e-9) for (q0, a0), (q1, a1) in zip(prof, prof[1:]) if q0 <= r <= q1), prof[-1][1])
        half = math.acos(max(-1.0, min(1.0, (r * r + r0 * r0 - k * k) / (2 * r * r0))))       # the key covers this angle at the radius r
        best = min(best, r * (a - off - half))
    return best


# ================================================================ force, opening, time, play, give
def close_time(P, C, torque=1.0, dt=2e-4):
    """seconds from wide open to closed, as in calc.py: 48 rpm, slow over the last 6 mm"""
    full, slow = (2 * math.pi * n / 60 for n in (C.PLAN_RPM, C.NEAR['rpm']))
    end, acc, a, v, t = math.radians(P.motor_deg(P.OPEN_MAX)), torque / C.J, 0.0, 0.0, 0.0
    near = math.radians(P.motor_deg(P.CLOSED + C.NEAR['mm']))
    while a < end - 1e-4 and t < 5:
        top = min(slow if end - a < near else full, math.sqrt(2 * acc * max(end - a, 1e-6)))
        v = max(min(v + acc * dt, top), .05)
        a += v * dt
        t += dt
    return t


def one_finger(P, C, o, tooth, arm_):
    """N m of the motor at which a finger that is blocked alone stays inside 16 MPa, in its teeth and in its arm. MPa for 100 N"""
    a = (100 * LIMIT['short'][0] / arm_ * C.lever(o) - 3 * C.spring_T(o)) / (1000 * C.EFF * P.RATIO)
    b = (100 * LIMIT['short'][0] / tooth - 2 * C.spring_T(o) / P.RS) * P.RP / 1000 / C.EFF
    return max(.3, min(SHORT_NM, a, b))


def drive(p, teeth, arm_=None, guess=None):
    """teeth: {(module, pinion, sector): MPa at the root for 100 N on 14.7 mm of width}. arm_: row of arm.csv. guess: MPa in the arm for 100 N when there is no row"""
    P, C = load(p)
    sig = root(teeth, P.M, P.ZP, P.ZS) * TOOTH_W / (p['WIDTH'] - .3)
    any_ = arm_['grip_along_edge'] if arm_ else guess                    # the limit of the firmware counts the largest value anywhere, as calc.py does
    ops = [P.CLOSED + .2] + [o for o in range(4, int(P.OPEN_MAX) + 1, 2)]
    one = {o: one_finger(P, C, o, sig, any_) for o in set(ops + [80])}
    grip = lambda T: T * 1000 * C.EFF / P.RP / 3                         # N on one sector when all three fingers touch
    free = lambda o: (C.spring_T(o) - C.DRAG - C.BACK * 1000 * P.RATIO / 3) / C.lever(o)        # the friction in the motor is taken off, as for the other two hands
    low = lambda f: min(f(o) for o in ops)
    hours, most = (lambda o: C.pad(min(LONG_NM, one[o]), o)), (lambda o: C.pad(one[o], o))
    q, spring = {}, C.F_spr
    C.F_spr = lambda o: spring(min(o, P.OPEN_MAX))                       # calc.py prints a line for 150 mm, a hand of this plan may open less
    with contextlib.redirect_stdout(io.StringIO()):
        C.play(q)
    out = dict(grip_long_N=low(hours), grip_short_N=low(most), grip_motor_N=low(lambda o: C.pad(SHORT_NM, o)), no_power_N=low(free), long_closed_N=hours(ops[0]), long_80_N=hours(80), short_80_N=most(80), no_power_80_N=free(80), one_closed_Nm=one[ops[0]], one_80_Nm=one[80],
               opening_mm=P.OPEN_MAX, smallest_mm=P.CLOSED, size_mm=head(P)[2], ratio=P.RATIO, pinion=P.ZP, sector=P.ZS, pivot_mm=P.R, close_s=close_time(P, C), turn_deg=P.motor_deg(P.OPEN_MAX), wait_Nm=3 * C.spring_T(P.OPEN_MAX) / P.RATIO / 1000,
               wait_mm=max((o for o in ops if 3 * C.spring_T(o) / P.RATIO / 1000 <= LONG_NM), default=0), play_mm=q['play no springs']['p50'], play_springs_mm=q['play springs press']['p50'], spring_wound_deg=P.SPRING['preload'] + P.PHI1 - P.PHI0 + 1.5,
               tooth_MPa=grip(SHORT_NM) * sig / 100, tooth_one_MPa=C.tooth(LONG_NM, 80) * sig / 100, tooth_100N_MPa=sig)
    if arm_:
        k = (C.PAD_Z - C.UP) / (C.UP - C.LOW)
        seats = (C.HOUSE[0] + k * sum(C.HOUSE)) / 2
        a = math.radians(P.phi(80))
        pad = (P.L * math.cos(a), P.L * math.sin(a))
        n = math.hypot(pad[0] - P.R, pad[1])
        u = ((pad[0] - P.R) / n, pad[1] / n)
        back = lambda w: abs(pad[0] * w[1] - pad[1] * w[0])              # lever of the force about the pivot
        box = math.radians(1.5 / 60) / P.RATIO                           # the gearbox of the motor gives 1.5 arc minutes (assumed, calc.py)
        out |= dict(arm_MPa=arm_['grip_along'], arm_across_MPa=arm_['grip_across'], arm_edge_MPa=arm_['grip_along_edge'], give_mm=arm_['grip_mm'] / 2 + box * back(u) + seats, side_mm=arm_['side_mm'] / 2 + box * back((-u[1], u[0])) + seats)
    out['problems'] = '; '.join(problems(p, P, C))
    return out


def arm_guess(rows):
    """stress in the arm for 100 N (largest value anywhere) as a product of powers of the sizes, from the 17 arms with finite elements. Only used where no arm was calculated. Returns a function of a run and how far it is off, percent"""
    import numpy as np
    sizes = lambda r: [1.0, math.log(r['HEIGHT'] / 17), math.log(r['WIDTH'] / 15), math.log(r['SIZE'] / 45), (r['SHORT'] - 2) / 2, r['FINGER'] - 8.5]
    if len(rows) < 8:
        return (lambda r: ARM_MPA), 0.0
    A, y = np.array([sizes(r) for r in rows]), np.log([r['grip_along_edge'] for r in rows])
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    return (lambda r: math.exp(float(np.dot(sizes(r), b)))), 100 * float(np.abs(np.exp(A @ b - y) - 1).max())


ARM_MPA = 12.3                                                          # calc.py, ARM['along'] at 80 mm


def tooth_table():
    return {(r['M'], int(r['ZP']), int(r['ZS'])): r['flank_MPa'] for r in read('teeth') if r['play'] == THIN}


def root(teeth, m, zp, zs):
    """MPa at the root of this pair. A pair that was not calculated gets the value of the nearest one with the same module: between the pairs of one module it changes by 4 % only"""
    return teeth[min((q for q in teeth if q[0] == m), key=lambda q: abs(q[1] - zp) + .3 * abs(q[2] - zs))]


def rows_drive():
    T, A, G = tooth_table(), {int(r['run']): r for r in read('arm')}, {int(r['run']): r for r in read('parts')}
    guess, off = arm_guess(list(A.values()))
    print(f'arm without finite elements: at most {off:.1f} % off in the {len(A)} arms with them')
    write('all_combinations', [{**r, **drive({k: r[k] for k in PAR}, T, guess=guess(r))} for r in everything()])
    out = []
    for r in plan():
        i = r['run']
        q = drive({k: r[k] for k in PAR}, T, A.get(i), guess(r))
        if i in G and 0 in G:
            q['mass_g'] = mass(G[i], G[0])
        out.append({**r, **q})
        print(i, {k: round(v, 3) for k, v in q.items() if isinstance(v, float)}, q['problems'], flush=True)
    write('all_runs', out)


# ================================================================ other springs that one can buy
LBF_IN = 112.985                                                        # N mm
ROOM = dict(high=19.8, wide=26.0, shaft=16.8)                           # params.py: height of the spring room, its bore (2 x SPR_ROOM), outside of the sleeve inside the spring (2 x SHAFT[0])
OD_TOL = 0.51                                                           # mm, what the shop allows on the outside of a spring
USE = 0.90                                                              # a spring is wound to 90 % of what its shop allows at most: the shop gives this number with 10 % of spread


def spring_row(s, preload, P, C, room=ROOM):
    """one spring of data/shop_springs.csv, wound so far in the closed hand"""
    rate, d, D = s['rate_lbf_in_per_deg'] * LBF_IN, s['wire_in'] * 25.4, (s['outside_in'] - s['wire_in']) * 25.4
    turn = P.PHI1 - P.PHI0
    far = preload + turn + 1.5                                          # wound so far at the rubber stop
    T = lambda o: rate * (preload + P.phi(o) - P.PHI0)
    free = lambda o: (T(o) - C.DRAG - C.BACK * 1000 * P.RATIO / 3) / C.lever(o)
    ops = [P.CLOSED + .2] + list(range(4, int(P.OPEN_MAX) + 1))
    c = D / d
    sig = (4 * c * c - c - 1) / (4 * c * (c - 1)) * 32 * T(P.OPEN_MAX) / (math.pi * d ** 3)
    low = sig * T(P.CLOSED) / T(P.OPEN_MAX)
    sut = (2211 if 'music' in s['wire_kind'] else 1700 if '17-7' in s['wire_kind'] else 1867) / d ** (.145 if 'music' in s['wire_kind'] else .146)     # music wire as in calc.py. Stainless: usual textbook values, only for comparing
    half = .5 * sut / 2
    life = (sig - low) / 2 / (1 - ((sig + low) / 2 / sut) ** 2) / (half / (1 - (half / sut) ** 2))      # 1.0 = a million full strokes, Gerber line, wire that is not shot peened
    high = (s['coils'] + 1 + far / 360) * d
    small = D * s['coils'] / (s['coils'] + far / 360) - d
    why = []
    if high > room['high'] + .05:
        why.append(f"{high - room['high']:.1f} mm too long")
    if (D + d) + OD_TOL > room['wide']:
        why.append(f"{D + d + OD_TOL - room['wide']:.1f} mm too wide")
    if small - OD_TOL < room['shaft']:
        why.append(f"{room['shaft'] - small + OD_TOL:.1f} mm too narrow on the shaft")
    return dict(part=s['part'], wire_mm=d, outside_mm=D + d, rate=rate, preload=preload, wound_deg=far, allowed_deg=s['most_deg'], closed_N=free(ops[0]), at_80_N=free(80), weakest_N=min(free(o) for o in ops), open_Nm=3 * T(P.OPEN_MAX) / P.RATIO / 1000,
                wait_mm=max((o for o in ops if 3 * T(o) / P.RATIO / 1000 <= LONG_NM), default=0), high_mm=high, inside_mm=small, wire_MPa=sig, wire_use=sig / sut, million_strokes=life, usd=s['usd'], ships=s['ships'], same_size_elsewhere=s['same_size_elsewhere'], does_not_fit='; '.join(why))


def springs():
    """springs.csv: every spring of the shop that can turn far enough, wound as far as the spring and the motor allow (the hand can then wait wide open for hours).
    spring_lines.csv: force without power against the widest opening for waiting, for every spring and every preload in steps of 5 degrees"""
    P, C = load(BASE)
    turn, shop = P.PHI1 - P.PHI0, read('shop_springs')
    now = next(s for s in shop if s['part'].startswith('PT076-970'))
    out, lines = [dict(case='as designed', **spring_row(now, P.SPRING['preload'], P, C))], []
    for s in shop:
        rate = s['rate_lbf_in_per_deg'] * LBF_IN
        wire, motor = USE * s['most_deg'] - turn - 1.5, LONG_NM * 1000 * P.RATIO / 3 / rate - turn
        if wire < 20:                                                   # it cannot even turn as far as the arm
            continue
        for case, pre in (('waits at every opening', min(wire, motor)), ('as strong as its wire allows', wire)):
            if pre >= 10:
                out.append(dict(case=case, **spring_row(s, math.floor(pre), P, C)))
        for pre in range(10, int(wire) + 1, 5):
            lines.append(spring_row(s, pre, P, C))
    write('springs', out)
    write('spring_lines', lines)
    for r in sorted(out, key=lambda r: -r['closed_N']):
        print(f"{r['case']:30s}{r['part']:34s} {r['rate']:5.2f} N mm/deg, wound {r['preload']:5.0f} to {r['wound_deg']:4.0f} of {r['allowed_deg']:4.0f}: {r['closed_N']:5.1f} N closed, {r['at_80_N']:5.1f} at 80, waits to {r['wait_mm']:4.0f} mm, {r['open_Nm']:.2f} N m, {r['wire_MPa']:5.0f} MPa, {r['does_not_fit'] or 'fits'}")


# ================================================================ every hand that can be built
def search():
    """search.csv: all hands of a fine grid that open to 150 mm, can be printed and built, and can wait wide open for hours. The springs are the chosen ones, wound as far as they and the motor allow"""
    T, out, n = tooth_table(), [], 0
    for m in (1.5, 2.0):
        for zp in range(15, 31, 3):                                     # fewer teeth are cut away at the root, and the key to the three hub screws needs a number that can be divided by 3
            for zs in range(20, 61):
                R = m * (zp + zs) / 2
                if not 38 <= R <= 52 or not 1.5 <= zs / zp <= 3.6:
                    continue
                for short in range(0, 10):                              # an arm more than 9.8 mm shorter than its pivot circle can not bring its finger to the other two
                    n += 1
                    L, f = R - short, BASE['FINGER']
                    c = (R * R + L * L - (75 + f) ** 2) / (2 * R * L)
                    if c < -.95:                                        # the arm nearly in line with its pivot: no way left
                        continue
                    end = math.degrees(math.acos(c))
                    p = dict(BASE, MODULE=m, SIZE=R, SHORT=float(short), ZP=zp, END=end, RATIO=zs / zp)
                    first = angle(R, L, f / math.cos(math.radians(30)))
                    p['SPRING'] = math.floor(min(USE * 250.15 - 1.5 - (end - first), LONG_NM * 1000 * zs / zp / 3 / 3.88 - (end - first)))
                    if p['SPRING'] < 20:
                        continue
                    P, C = load(p)
                    if problems(p, P, C):
                        continue
                    q = drive(p, T, guess=ARM_MPA)
                    out.append(dict(module=m, pinion=zp, sector=zs, pivot_mm=R, arm_mm=L, preload=p['SPRING']) | {k: q[k] for k in ('size_mm', 'grip_long_N', 'long_closed_N', 'long_80_N', 'no_power_N', 'no_power_80_N', 'opening_mm', 'close_s', 'turn_deg', 'wait_Nm', 'play_mm', 'spring_wound_deg')})
        print(m, len(out), 'of', n, flush=True)
    write('search', out)


# ================================================================ one change at a time on the chosen hand
def variants():
    """variants.csv: the hand as designed with one change, and the largest opening as in the name of the row (150 mm if nothing is said). The arm stress of these hands comes from arm_guess()"""
    T = tooth_table()
    guess, _ = arm_guess(read('arm'))
    soft = next(s for s in read('shop_springs') if s['part'].startswith('PT075-985-10500-MW'))
    LIST = [('As designed', '', {}),
            ('Teeth 18 mm wide, not 15', 'hand 3 mm longer', dict(WIDTH=18.0)),
            ('Arms 4 mm shorter', 'hand 4 mm wider', dict(SHORT=4.0)),
            ('Teeth 18 mm wide and arms 4 mm shorter', '', dict(WIDTH=18.0, SHORT=4.0)),
            ('Pivots 3 mm further out', 'hand 6 mm wider', dict(SIZE=48.0, ZP=18, RATIO=46 / 18)),
            ('Coarser teeth, module 2', 'weaker for hours', dict(MODULE=2.0, ZP=15, RATIO=2.0, SPRING=65.0)),
            ('Springs wound 16 degrees more', 'no new part', dict(SPRING=96.0)),
            ('Softer, longer spring', 'hand 4 mm longer', dict(SPRING=178.0, RATE=soft['rate_lbf_in_per_deg'] * LBF_IN)),
            ('Arms 19 mm high, not 17', 'hand 2 mm longer', dict(HEIGHT=19.0)),
            ('Fingers 20 mm thick, not 17', 'hand 1 mm wider', dict(FINGER=10.0)),
            ('Opens 120 mm, not 150', 'hand 14 mm narrower', dict(open=120))]
    out = []
    for name, price, k in LIST:
        p = dict(BASE, **{q: v for q, v in k.items() if q != 'open'})
        R = gear(p)[3]
        L, f = R - p['SHORT'], p['FINGER']
        p['END'] = math.degrees(math.acos((R * R + L * L - (k.get('open', 150) / 2 + f) ** 2) / (2 * R * L)))
        q = drive(p, T, guess=guess(p))
        keep = ('grip_long_N', 'long_closed_N', 'long_80_N', 'short_80_N', 'grip_short_N', 'grip_motor_N', 'no_power_N', 'no_power_80_N', 'one_closed_Nm', 'one_80_Nm', 'opening_mm', 'size_mm', 'close_s', 'turn_deg', 'wait_Nm', 'play_mm', 'spring_wound_deg', 'tooth_one_MPa', 'problems')
        out.append(dict(name=name, price=price) | {c: q[c] for c in keep})
        r = out[-1]
        print(f"{name:30s} hours {r['long_closed_N']:5.1f} closed {r['long_80_N']:5.1f} at 80, short {r['grip_short_N']:5.1f} {r['short_80_N']:5.1f}, without power {r['no_power_N']:4.1f} {r['no_power_80_N']:5.1f}, width {r['size_mm']:.1f}, closes in {r['close_s']:.2f} s, motor turns {r['turn_deg']:.0f}, waits with {r['wait_Nm']:.2f} N m {r['problems']}")
    write('variants', out)


# ================================================================ effects
# answer: (name, unit, digits, better: +1 more, -1 less, 0 neither; from: 'all' = all 256 combinations, 'plan' = the 16 runs)
WHAT = dict(
    grip_long_N=('Grip for hours, weakest opening, each finger', 'N', 1, 1, 'all'),
    grip_short_N=('Grip, short, weakest opening, each finger', 'N', 1, 1, 'all'),
    grip_motor_N=('What the motor could press, weakest opening, each finger', 'N', 1, 1, 'all'),
    no_power_N=('Grip without power, weakest opening, each finger', 'N', 1, 1, 'all'),
    opening_mm=('Largest opening', 'mm', 0, 1, 'all'),
    size_mm=('Width of the hand', 'mm', 1, -1, 'all'),
    close_s=('Time to close from wide open', 's', 2, -1, 'all'),
    wait_Nm=('Torque to wait wide open (the motor holds 1.10)', 'N m', 2, -1, 'all'),
    play_mm=('Play at a fingertip, springs not pressing', 'mm', 2, -1, 'all'),
    tooth_MPa=('Root of a tooth, all three fingers touch, 2.43 N m (limit 16)', 'MPa', 1, -1, 'all'),
    tooth_one_MPa=('Root of a tooth, one finger blocked alone, 1.10 N m (limit 16)', 'MPa', 1, -1, 'all'),
    arm_MPa=('Arm, 100 N at the finger (limit 16)', 'MPa', 1, -1, 'plan'),
    arm_across_MPa=('Arm, across the layers, 100 N at the finger (limit 8)', 'MPa', 1, -1, 'plan'),
    give_mm=('Give of a fingertip, 50 N of grip', 'mm', 2, -1, 'plan'),
    side_mm=('Give of a fingertip, 50 N from the side', 'mm', 2, -1, 'plan'),
    mass_g=('Mass of the hand', 'g', 0, -1, 'plan'))


def coded(r):
    """sizes of a run between -1 (low) and +1 (high). The gear ratio is the one the run really has"""
    return [((r['ratio'] if k == 'RATIO' else r[k]) - (v[0] + v[2]) / 2) / ((v[2] - v[0]) / 2) for k, v in PAR.items()]


def fit(rows, key, pairs=False):
    """least squares: mean, effect of every size from low to high, effect of every pair (twice its factor), scatter of the rest"""
    import numpy as np
    X = np.array([coded(r) for r in rows])
    y = np.array([r[key] for r in rows], float)
    cols, names = [np.ones(len(y))] + list(X.T), list(PAR)
    if pairs:
        for a, b in itertools.combinations(range(len(PAR)), 2):
            cols.append(X[:, a] * X[:, b])
            names.append((list(PAR)[a], list(PAR)[b]))
    A = np.array(cols).T
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    left = y - A @ b
    dof = len(y) - A.shape[1]
    return b[0], dict(zip(names, 2 * b[1:])), math.sqrt(float(left @ left) / dof) if dof > 0 else 0.0, 1 - float(left @ left) / max(1e-12, float(((y - y.mean()) ** 2).sum()))


STUDENT_7 = 2.365                                                       # 95 %, 16 runs - 9 numbers = 7


def report():
    runs, every = read('all_runs'), read('all_combinations')
    zero, plan16, all256 = runs[0], runs[1:], every[1:]
    eff, prs = [], []
    for k, (name, unit, dig, better, src) in WHAT.items():
        have = [r for r in plan16 if isinstance(r.get(k), float)]
        if len(have) < 16:
            print('not complete:', k, len(have))
            continue
        m16, e16, s16, r16 = fit(have, k)
        m, e, s, r2 = fit(all256, k) if src == 'all' else (m16, e16, s16, r16)
        row = dict(answer=k, name=name, unit=unit, better=better, source='all 256' if src == 'all' else '16 runs', as_designed=zero[k], mean=m, **{q: e[q] for q in PAR}, **{q + '_16': e16[q] for q in PAR}, chance_16=2 * STUDENT_7 * s16 / 4, explained=r2)
        if src == 'all':
            _, ep, _, rp = fit(all256, k, True)
            two = {q: v for q, v in ep.items() if isinstance(q, tuple)}
            best = max(two, key=lambda q: abs(two[q]))
            row |= dict(biggest_pair=' x '.join(best), pair_effect=two[best], explained_with_pairs=rp)
            prs += [dict(answer=k, pair=' x '.join(q), effect=v) for q, v in sorted(two.items(), key=lambda q: -abs(q[1]))]
        eff.append(row)
        print(f"{name:55s}{zero[k]:8.2f} " + ' '.join(f'{q[:6]} {e[q]:+.3g}' for q in PAR) + f"   scatter of the 16 runs {row['chance_16']:.2g}, explained {r2:.2f}")
    write('effects', eff)
    write('pairs', prs)
    can = [r for r in plan16 if not r.get('problems')]
    ok = [r for r in all256 if not r.get('problems')]
    print(len(can), 'of 16 and', len(ok), 'of 256 can be built')
    table(eff, runs, every)


def table(eff, runs, every):
    """writes the tables into README.md, between its marks"""
    f = os.path.join(HERE, 'README.md')
    if not os.path.exists(f):
        return
    t = open(f, encoding='utf8', newline='').read()
    num = lambda v, d: ('%.*f' % (d, v)).replace('-', '\u2212')

    def change(v, now, d):
        return '0' if abs(v) < .015 * abs(now) else ('+' if v > 0 else '\u2212') + '%.*f' % (d, abs(v))
    rows = ['| Answer | As designed | ' + ' | '.join(f'{v[4]}, {v[0]:g} to {v[2]:g}{" " + v[3] if v[3] else ""}' for v in PAR.values()) + ' |', '|---|---:|' + '---:|' * len(PAR)]
    for r in eff:
        d = WHAT[r['answer']][2]
        rows.append(f"| {r['name']}, {r['unit']} | {num(r['as_designed'], d)} | " + ' | '.join(change(r[k], r['as_designed'], d) for k in PAR) + ' |')
    bad = ['| Run | ' + ' | '.join(v[4] for v in PAR.values()) + ' | Why it cannot be built |', '|---:|' + '---:|' * len(PAR) + '---|']
    for r in runs[1:]:
        if r.get('problems'):
            bad.append(f"| {r['run']:.0f} | " + ' | '.join(f'{r[k]:g}' for k in PAR) + f" | {r['problems']} |")
    for name, lines in (('effects', rows), ('not buildable', bad)):
        a, b = f'<!-- table {name} -->\n', f'<!-- end of {name} -->'
        if a in t and b in t:
            t = t[:t.index(a) + len(a)] + '\n'.join(lines) + '\n' + t[t.index(b):]
    open(f, 'w', encoding='utf8', newline='').write(t)


if __name__ == '__main__':
    a = sys.argv[1:] or ['help']
    some = lambda rows: [r for r in rows if len(a) < 2 or str(r['run']) in a[1:]]         # "arm 3 4" calculates only these runs
    if a[0] == 'teeth':
        do('teeth', pairs_of_gears(), lambda **r: own_process('tooth', [dict(size=k) for k in (1.0, .93, 1.08)], r))
    elif a[0] == 'arm':
        do('arm', some(plan()), lambda run, **p: own_process('arm', TRIES, dict(p=p)))
    elif a[0] == 'mesh':
        do('mesh', [dict(mesh=k) for k in (1.25, .85)], lambda mesh: own_process('arm', TRIES, dict(p=BASE, mesh=mesh)))
    elif a[0] == 'one':                                                 # used by own_process()
        print('RESULT ' + json.dumps(dict(tooth=tooth, arm=arm, parts=parts)[a[1]](**json.loads(a[2]))), flush=True)
    elif a[0] == 'parts':
        do('parts', some(plan()), lambda run, **p: own_process('parts', [{}], dict(p=p)), jobs=2)          # each one needs about 5 GB
    elif a[0] == 'drive':
        rows_drive()
    elif a[0] in ('springs', 'search', 'variants', 'report'):
        globals()[a[0]]()
    else:
        print(__doc__)
