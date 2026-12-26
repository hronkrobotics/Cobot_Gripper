"""Designed experiments for OLGA Rail: which size matters, and is the chosen value a good one? Everything is calculated, nothing was measured.

    python experiments.py jaw        strength of the jaw: 9 jaws, hand closed and open            (about 12 minutes)
    python experiments.py body       both shells: 9 bodies, hand open, six load cases              (about 10 minutes, 3 GB of memory)
    python experiments.py fine       finer steps of the body depth                                  (about 4 minutes, 3 GB)
    python experiments.py side       single questions: mesh, corner, wall, preload, bigger rail      (about 8 minutes, 3 GB)
    python experiments.py close      closer to screws and joints: stress counts from 1.0 mm on, as in dev/simulation/fea/olga    (about 4 minutes, 3 GB)
    python experiments.py drive      grip, torque, time, play, give and margins of all runs         (1 minute)
    python experiments.py stop       the real firmware closes a simulated hand without fingers     (1 minute, needs a C++ compiler, see software/firmware_ak/tools/run_tests.py)
    python experiments.py report     effects, tables and charts                                  (seconds)

Files in mechanical/ are only read: the numbers are changed while the scripts are loaded. Results: data/*.csv. A finished row is not calculated again.
After the CAD has changed delete the folder data/ and run everything again. Needs the packages of dev/simulation/fea/requirements.txt.

The plan: 7 parameters, two levels, 16 runs, 2^(7-3), resolution IV. Main effects are not mixed with each other nor with pairs of parameters.
Pairs are mixed with other pairs: DEPTH = PLATE x SPACING x BLOCK, PINION = PLATE x SPACING x FINGER, COILS = PLATE x BLOCK x FINGER."""
import contextlib
import csv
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
RAIL = os.path.join(ROOT, 'mechanical', 'rail')
DATA = os.environ.get('DOE_DATA') or os.path.join(HERE, 'data')
TMP = os.environ.get('DOE_TMP') or os.path.join(tempfile.gettempdir(), 'doe_rail')            # the solver writes a json file per run here
sys.dont_write_bytecode = True
for _d in ('dev/simulation/fea', 'mechanical/cadkit', 'mechanical/common', 'mechanical/rail'):
    sys.path.insert(0, os.path.join(ROOT, *_d.split('/')))
import geometry as GEO                                                  # noqa: E402

# name: (low, as designed, high, unit, what a maker would call it)
PAR = dict(
    PLATE=(4.6, 5.2, 5.8, 'mm', 'Jaw plate, thickness'),
    SPACING=(36.0, 40.0, 44.0, 'mm', 'Rail blocks, spacing'),
    BLOCK=(9.0, 9.0, 12.0, 'mm', 'Rail size, MGN9C or MGN12C'),
    FINGER=(62.0, 62.0, 80.0, 'mm', 'Finger, length'),
    DEPTH=(70.0, 72.0, 74.0, 'mm', 'Body, depth'),
    PINION=(22.0, 24.0, 26.0, 'teeth', 'Gear, teeth'),
    COILS=(49.0, 54.0, 59.0, 'coils', 'Springs, coils of the thick one'))
BASE = {k: v[1] for k, v in PAR.items()}
JAW, BODY = ('PLATE', 'SPACING', 'BLOCK'), ('DEPTH', 'SPACING', 'BLOCK')   # only these change the shape of the jaw, of the shells


def plan():
    """run 0 = as designed, 1 to 16 = the plan"""
    out = [dict(run=0, **BASE)]
    for i, (d, c, b, a) in enumerate(itertools.product((-1, 1), repeat=4)):
        s = dict(PLATE=a, SPACING=b, BLOCK=c, FINGER=d, DEPTH=a * b * c, PINION=a * b * d, COILS=a * c * d)
        out.append(dict(run=i + 1, **{k: PAR[k][0 if s[k] < 0 else 2] for k in PAR}))
    return out


# ================================================================ the scripts of the gripper with other numbers
# the two block sizes. H height, half width, half length of the steel, rows of balls from the middle, stiffness N/mm (HIWIN catalogue, Z0), roll N m (static), holes, mass g, rail g/mm
SIZE = {9.0: dict(H=10, w=10.0, l=9.45, row=4.6, k=37e3, Mr=11.8, hole=(7.5, 5.0), g=16, rail=.38, web=9.0),
        12.0: dict(H=13, w=13.5, l=10.85, row=6.1, k=44e3, Mr=25.5, hole=(7.5, 10.0), g=34, rail=.65, web=12.0)}
SIZE[9.0]['hole'] = (5.0, 7.5)                                          # as drawn: 10 along the rail, 15 across it


def changes(p):
    """what has to be changed in params.py of the rail gripper. With MGN12 the jaw and everything above the racks is 7 taller"""
    r = p['PINION'] / 2
    q = {'RP': r, 'RACK_Y': r + .05, 'JAW_Y': (20.1 - p['PLATE'], 20.1), 'BLK_X': (-16.0 - p['SPACING'], -16.0), 'JAW_X': (-30.4 - p['SPACING'], 36.0), 'TIP_Z': 106.5 + p['FINGER']}
    k = (p['COILS'] - 6) / 48                                           # six of the 54 coils sit on the plugs. The thin spring is cut in the same proportion
    q.update({'SPR.K44.active': 57.0 * k, 'SPR.K17.active': 78.0 * k})
    if p['BLOCK'] > 9:
        # block 85.4 to 112.4, 1.1 of the jaw above and below it as before. The rail (12 x 8) goes 3 outward, face of the block and gear stay
        q.update(RAIL_Z=98.9, SEAT_Z=113.5, LIP_Z=114.3, TIP_Z=113.5 + p['FINGER'], BLK_HOLE=SIZE[12.0]['hole'], JAW_Z=(84.3, 113.5), RAIL_Y=33.2, BLOCK_Y=20.2, RAIL_FRONT=25.2)
    return q


def body_changes(p):
    """what has to be changed for the shells: {'module.name': value}. A deeper body grows outward, rails and jaws stay. MGN12C: everything above the racks 7 taller, 3 deeper on each side"""
    q = {'params_body.YO': p['DEPTH'] / 2}
    if p['BLOCK'] > 9:
        q.update({'params.' + k: v for k, v in changes(p).items() if k in ('RAIL_Z', 'SEAT_Z', 'LIP_Z', 'RAIL_Y', 'BLOCK_Y', 'RAIL_FRONT')})
        q.update({'params_body.YO': p['DEPTH'] / 2 + 3, 'params_body.TOP_Z': 116.5, 'params_body.ROOM_Y': 30.6, 'params_body.RAIL_W': 12.25, 'params_body.LIP_ROOT': (23.9, 113.05), 'params_body.CORNER_X': (-75.5, 73.9), 'params_body.HAUNCH.c': 181.9,
                  'params_body.PAD_Y': 20.6})                           # the thicker end wall must stay clear of the longer block. It ends with a 45 degree slope: at the face of the block (y 20.2) only 0.4 of its 2.2 is left. As designed it reaches to 23.2. The rubber stop would have to get narrower
    return q


def _load(name, params=(), patch=()):
    sys.modules.pop(name, None)
    f = os.path.join(RAIL, name + '.py')
    sp = importlib.util.spec_from_file_location(name, f, loader=GEO._Loader(name, f, dict(params), list(patch)))
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    sp.loader.exec_module(m)
    return m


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
        w = csv.DictWriter(h, cols)
        w.writeheader()
        w.writerows([{k: (float('%.5g' % v) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
    os.replace(f + '.tmp', f)


def do(name, rows, fn):
    """runs fn for every row that is not in the csv file yet"""
    have = read(name)
    for r in rows:
        if any(all(h.get(k) == v for k, v in r.items()) for h in have):
            continue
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


def unique(rows, keys):
    return list({tuple(r[k] for k in keys): {k: r[k] for k in keys} for r in rows}.values())


def found(case, field, body, zone='free'):
    """largest stress of a body in a case: (MPa, place). free = away from supports and sharp inside corners"""
    v = [(w['MPa'], w['body'] + ' ' + ' '.join(f'{x:.1f}' for x in w['at'])) for w in case['used'].get(field, {}).get(zone, []) if w['body'].endswith(body)]
    return max(v) if v else (0.0, '')


# ================================================================ strength of the jaw: model of mechanical/rail/fem_jaw.py
def _fine_jaw(BLOCK):
    """small elements where the stress is highest: beside the upper right screw of block 2, root of the neck, end of the finger seat"""
    up, hx, hz = (7.0, 7.5, 10.0) if BLOCK > 9 else (0.0, 5.0, 7.5)
    zc = 98.9 if BLOCK > 9 else 95.4
    return [((-16.0 + hx, 16.2, zc + hz + 1.7), 3.0, .7), ((.2, 20.3, 85.2), 2.5, .7), ((.2, 13.6, 106.3 + up), 2.5, .8)]


def jaw(OPEN, PLATE, SPACING, BLOCK, max_dof=170000, meshes=1, size=1.8, k=None, near=None):
    """one jaw with both finger lengths, smaller elements at the three places of the highest stress. The shape and the supports are those of fem_jaw.py, only the numbers of the block are changed.
    near: stress closer than this to a joint or a sharp inside corner does not count, 1.8 when nothing is given"""
    p, z = dict(BASE, PLATE=PLATE, SPACING=SPACING, BLOCK=BLOCK), SIZE[BLOCK]
    q = changes(p)
    q.pop('RP'), q.pop('RACK_Y')                                       # the rack stays at its place, the gear is looked at in "drive"
    _load('params', q)
    F = _load('fem_jaw', {'K_BLOCK': k or z['k']}, [
        ('meshes=meshes, max_dof=max_dof)', f'meshes=meshes, max_dof=max_dof, near={near}, refine={_fine_jaw(BLOCK)!r})'),
        ("m.add('jaw', source, '6061')", f"m.add('jaw', source, '6061', params={ {'params.' + k: v for k, v in q.items() if not k.startswith('SPR')}!r})"),
        ('B(x - 9.45, x + 9.45, ya, ya + 8, zc - 10, zc + 10) - B(x - 10, x + 10, ya + 3.5, ya + 9, zc - 4.6, zc + 4.6)',
         f"B(x - {z['l']}, x + {z['l']}, ya, ya + 8, zc - {z['w']}, zc + {z['w']}) - B(x - 12, x + 12, ya + 3.5, ya + 9, zc - {z['row']}, zc + {z['row']})"),
        ('Rect(\'z\', on=zc + s * 4.6, x=(x - 9.4, x + 9.4)', f"Rect('z', on=zc + s * {z['row']}, x=(x - {z['l'] - .05}, x + {z['l'] - .05})"),
        ('    r = m.run(', "    for L in (62.0, 80.0):\n        t = P.SEAT_Z + L\n        m.remote(seat, point=(0, 0, t - 5), F=(100, 0, 0), case=f'g{L:.0f}', name='pad')\n"
                           "        m.remote(mesh, point=(xp, P.RACK_Y, (z0 + z1) / 2), F=(0, 36.4, 0), case=f'g{L:.0f}', name='teeth')\n"
                           "        m.remote(seat, point=(0, 0, t), F=(0, 100, 0), case=f's{L:.0f}', name='tip')\n"
                           "        m.combine(f'b{L:.0f}', **{f'g{L:.0f}': 1.0, f's{L:.0f}': .5})\n"
                           "        m.combine(f'c{L:.0f}', **{f'g{L:.0f}': 1.0, f's{L:.0f}': -.5})\n    r = m.run(")])
    F.OUT = TMP
    os.makedirs(TMP, exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()):
        r = F.run(OPEN, name='jaw', max_dof=max_dof, meshes=meshes, size=size)
    D = r.data['cases']
    out = dict(unknowns=r.data['meshes'][-1]['unknowns'], jaw_g=r.data['bodies']['jaw']['mass_g'])
    for L in (62, 80):
        for c, n in (('g', 'grip100'), ('s', 'side100'), ('b', 'both'), ('c', 'both_back')):  # both = 100 N grip and 50 N from the side toward the rail, both_back = toward the middle
            s, at = found(D[f'{c}{L}'], 'von Mises', 'jaw')
            out[f'{n}_{L}'], out[f'{n}_{L}_at'] = s, at
        out[f'moves_grip_{L}'], out[f'moves_side_{L}'] = D[f'g{L}']['stiffness']['pad']['moves_mm'], D[f's{L}']['stiffness']['tip']['moves_mm']
    return out


# ================================================================ strength of the shells: model of mechanical/rail/fem_body.py
LARGEST = 299000                                                        # unknowns, 3 GB of memory
# small details that cost many elements and carry nothing in this comparison: (text in parts_body.py that gets switched off)
_OFF = ["t.hole([(x, P.RAIL_Y, P.RAIL_Z) for x in P.RAIL_X]", "t.cut('xz', [circle(x, P.RAIL_Z, P.MOUTH[0])", "t.hole([(x, y, P.FLOOR_Z) for x, y in P.MP_IN[back]]", "t.cut('xy', [rounded([(x - h, yc - 1)", "t.hole([(x, 0, z) for x, z in q]",
        "_cable(p)\n    x, y1, z1", "t.hole((-P.W, y, z), '+x'", "p.cut('xy', rect(min(x0, x1), P.Y_IN - 1", "p.hole([(x, -P.YO, z) for x, z in pos]", "p.hole([(x, 0, z) for x, z in pos]", "p.spin([('M', (0, 3.5))", "p.cut('xy', [circle(x, y, 3.1) for x, y in q]",
        "t.cut('xy', circle(-x, y, r), d['z'][0] - c"]
PLAIN = [('parts_body', q, '0 and ' + q) for q in _OFF] + [('parts_body', 'h, n = P.HAUNCH, 4', 'h, n = P.HAUNCH, 1')]


def body(DEPTH, SPACING, BLOCK=9.0, OPEN=140.0, sizes=(7.0, 7.2, 7.5, 8.0, 8.5), fine=1.0, change=None, near=3.0):
    """both shells, rails, motor plate, foot strips. Hand open. The first element size of the list that stays below LARGEST is taken"""
    p = dict(BASE, DEPTH=DEPTH, SPACING=SPACING, BLOCK=BLOCK)
    cad = {**body_changes(p), **(change or {})}
    _load('params', changes(p))
    _load('params_body', {k.split('.', 1)[1]: v for k, v in cad.items() if k.startswith('params_body.')})
    big = [('D.RAIL_Z - 4.5, D.RAIL_Z + 4.5)', 'D.RAIL_Z - 6.0, D.RAIL_Z + 6.0)'), ('(c - 9.4, c + 9.4), z=(D.RAIL_Z - 4.3, D.RAIL_Z + 4.3)', '(c - 10.8, c + 10.8), z=(D.RAIL_Z - 5.8, D.RAIL_Z + 5.8)')] if BLOCK > 9 else []
    B = _load('fem_body', {}, [("{'params_body.WORD_H': 0,", f"{ {'params_body.WORD_H': 0, **cad}!r} | {{"), ("load=load, holes=4.9,", f"load=load, holes=4.9, patch={PLAIN!r},")] + big)
    from fea import Cyl, make_mesh
    m = B.model('OLGA Rail body')
    o, seat, bore, zr = OPEN, B.D.SEAT_Z, Cyl('z', at=(0, 0), r=19.3), 79.3
    for L in (62, 80):
        t = seat + L
        m.remote(B.patches(1, o), point=(o / 2 + 5, 0, t), F=(0, 50, 0), case=f'side{L}', name='tip')
        for s in (1, -1):                                               # the racks pull both jaws in, the gear passes the same forces on to motor and motor plate
            m.remote(B.patches(s, o), point=(s * o / 2, 0, t - 5), F=(s * 100, 0, 0), case=f'grip{L}', name='pad ' + ('right' if s > 0 else 'left'))
            m.remote(B.patches(s, o), point=(s * o / 2, s * 12, zr), F=(-s * 100, 0, 0), case=f'grip{L}', name='rack ' + ('right' if s > 0 else 'left'))
        m.remote(bore, point=(0, 0, zr), M=(0, 0, -2400), case=f'grip{L}', name='motor')
        # one finger alone, 100 N on the right one: nothing answers on the left, the foot takes it all
        m.remote(B.patches(1, o), point=(o / 2, 0, t - 5), F=(100, 0, 0), case=f'alone{L}', name='pad')
        m.remote(B.patches(1, o), point=(o / 2, 12, zr), F=(-100, 0, 0), case=f'alone{L}', name='rack')
        m.remote(bore, point=(0, 12, zr), F=(100, 0, 0), case=f'alone{L}', name='motor')
        m.combine(f'back{L}', **{f'side{L}': -1})                       # the other way. Layers are only weak against pull, so this is not the same
        m.combine(f'both{L}', **{f'side{L}': 1, f'grip{L}': 1})
        m.combine(f'bothback{L}', **{f'side{L}': -1, f'grip{L}': 1})
    corner = [((79.0, 23.2, 83.8), 5.0, fine)]                          # lower round corner of the side window, the highest stress of the side push
    kw = dict(refine=corner, curvature=4, smallest=2.0 * min(1, fine))
    for size in sizes:                                                  # the retries of run() are not used: they raise "curvature" to 6, and then the mesh gets bigger
        n = 3 * len(make_mesh(m.bodies, m.sels(), size, bonds=m.bonds, **kw).X)
        print(f'   size {size}: {n} unknowns', flush=True)
        if n < LARGEST:
            break
    else:
        raise RuntimeError('every mesh is too big')
    r = m.run(size=size, near=near, meshes=1, max_dof=230000, **kw)
    D = r.data['cases']
    out = dict(unknowns=r.data['meshes'][-1]['unknowns'], size=r.data['meshes'][-1]['size_mm'], shells_g=sum(b['mass_g'] for n, b in r.data['bodies'].items() if n.endswith('Shell')))
    for c, v in D.items():
        for f, k in (('along layers', 'along'), ('across layers', 'across')):
            s, at = found(v, f, 'Shell')
            out[f'{c}_{k}'], out[f'{c}_{k}_at'] = s, at
        if c.startswith('side'):
            out[f'{c}_moves'] = v['stiffness']['tip']['moves_mm']
        elif c.startswith('grip'):
            out[f'{c}_moves'] = (v['stiffness']['pad right']['moves_mm'] + v['stiffness']['pad left']['moves_mm']) / 2
        elif c.startswith('alone'):
            out[f'{c}_moves'] = v['stiffness']['pad']['moves_mm']
    return out


# ================================================================ grip, torque, time, play, give, margins (calc.py)
FINGER = {62.0: dict(grip=.155, side=.051, along=7.707, across=3.285, g=38.0 + 4.0), 80.0: dict(grip=.217, side=.081, along=7.735, across=3.706, g=52.0 + 5.0)}       # dev/simulation/finray/results/hard_final.csv: mm and MPa at 100 N grip, mm at 50 N sideways; weight with pad
with open(os.path.join(RAIL, 'motion.json'), encoding='utf8') as _h:
    MASS = json.load(_h)['mass_g']                                      # the whole hand as designed


def rubber(P, which):
    """thickness of a rubber stop. The closed one sits on the thicker part of the end wall, on 0.1 of glue. The end wall moves with a longer jaw"""
    return P.STOP_OPEN['x1'] - P.STOP_OPEN_X if which == 'open' else P.END_IN - P.END_PAD - .1 + P.STOP_CLOSED_X - 56 - P.BLK_X[0]


def hit(C, P, which, rpm, Nm, more=0.0):
    """largest force on a rubber stop, the same sum as in calc.py. The springs hold back at the open stop and push at the closed one. Nm: torque from the first moment of the contact on"""
    s = P.STOP_OPEN if which == 'open' else P.STOP_CLOSED
    area, t = (s['y'][1] - s['y'][0]) * (s['z'][1] - s['z'][0]), more + rubber(P, which)
    v = 2 * math.pi * C.R * rpm / 60 / 1000
    E, F0 = .5 * (C.J / (C.R / 1000) ** 2 / 2 + C.M_JAW) * v * v, C.rack(Nm) + (-C.F_spr(140) if which == 'open' else C.F_spr(0))
    x = e = F = 0.0
    while e < E + F0 * x / 1000 and x < .8 * t:
        x += .002
        F = 45.0 * area * (x / t) * (1 + 1.5 * x / t)
        e += F * .002 / 1000
    return F


def slow_end(C, v, a, way=70.0, zone=2.5, rpm=30):
    """time for one jaw when the last 5 mm of the opening go with 30 rpm, as motion.json asks. v mm/s, a mm/s2"""
    s = 2 * math.pi * C.R * rpm / 60
    return v / a + (way - zone - v * v / 2 / a - (v * v - s * s) / 2 / a) / v + (v - s) / a + zone / s


def drive(p, jaws=(), shells=None, q=(), patch=()):
    """all answers for one set of numbers. jaws: rows of data/jaw.csv (closed, open), shells: row of data/body.csv. q: more names of params.py"""
    z, f, L = SIZE[p['BLOCK']], FINGER[p['FINGER']], int(p['FINGER'])
    P = _load('params', {**changes(p), **dict(q)})
    C = _load('calc', {}, [('2 * H / 9.0)', f"2 * H / {z['web']})"), *patch])
    out = {}
    with contextlib.redirect_stdout(io.StringIO()):
        C.springs(out), C.force(out), C.play(out), C.motion(out)
        if not hasattr(drive, 'ever'):                                   # the heat of the motor does not know the gripper: calculated once
            C.heat(out)
            drive.ever = math.floor(out['ever_safe'] * 20) / 20
    ever, R = drive.ever, C.R
    F16 = min(16 / f['along'], 8 / f['across']) * 100                     # N on one printed finger alone
    a_max = min(5000.0, (C.rack(2.43) - C.F_spr(140) - 1.5) / out['m_eff'] * 1000)
    set_ = min(.45 * C.SUT[k] / s['tau'](s['F'](140)) for k, s in C.S.items())                  # 45 % of the tensile strength: above it the spring gets longer for good
    need, alone = C.need(0), (F16 - 2 * C.F_spr(0)) * R / 1000 / C.EFF
    w = lambda o: 2 * C.F_spr(o) * R / 1000
    a = dict(grip_hours_N=min(80.0, C.pad(ever, 0)), grip_short_N=C.pad(2.43, 0), need_100N_Nm=need, no_power_N=C.F_spr(0), no_power_open_N=C.F_spr(140), wait_open_Nm=w(140),
             wait_mm=max((o for o in range(141) if w(o) <= ever), default=0), stroke_s=max(out['time_open'], out['time_close']), stroke_slow_end_s=slow_end(C, 4 * math.pi * R, a_max), stroke_firmware_s=slow_end(C, min(125.0, 4 * math.pi * R), 1250.0),      # 125 mm/s and 1250 mm/s2 for one finger: controller.h
             play_grip_mm=out['play grip direction, no springs']['p50'], play_side_mm=out['play sideways']['p50'], play_side_high_mm=out['play sideways']['p95'],
             stop_open_N=hit(C, P, 'open', 30, 2.4), stop_closed_N=hit(C, P, 'closed', 30, 2.4), stop_full_N=out['crash_open'][1],
             width_mm=160 + 2 * (p['SPACING'] - 40), depth_mm=p['DEPTH'] + 2 * (R - 12) + (6 if p['BLOCK'] > 9 else 0), height_mm=P.TIP_Z,
             spring_fits='yes' if max(s['solid'] for s in C.S.values()) <= P.SPR_L else 'no', m_spring=min(1 / max(out['use_K44'], out['use_K17']), set_), m_spring_wear=1 / max(out['use_K44'], out['use_K17']), m_spring_set=set_, m_finger=min(16 / f['along'], 8 / f['across']),
             m_alone=alone / need, m_roll=z['Mr'] / (100 * (P.TIP_Z - P.RAIL_Z) * .7 / 1000))
    if not jaws or not shells:
        return a
    jg, js = max(j[f'moves_grip_{L}'] for j in jaws) / 2, max(j[f'moves_side_{L}'] for j in jaws) / 2
    gear = 50 / 2 / 9.0 / 14 * 1e-3 + math.radians(1.5 / 60) * R
    load = {'side': 1, 'back': 1, 'grip': 1, 'both': 1, 'bothback': 1, 'alone': F16 / 100}       # the worst of all load cases counts. alone: as much as the limit of motion.json lets one blocked finger have
    use = {c: max(shells[f'{c}{L}_across'] / 8, shells[f'{c}{L}_along'] / 16) * k for c, k in load.items()}
    a.update(give_grip_mm=jg + shells[f'grip{L}_moves'] / 2 + gear + f['grip'] / 2, give_side_mm=js + shells[f'side{L}_moves'] + f['side'], give_side_jaw_mm=js, give_side_body_mm=shells[f'side{L}_moves'],
             jaw_both_MPa=max(j[f'both{w}_{L}'] for j in jaws for w in ('', '_back')), jaw_side100_MPa=max(j[f'side100_{L}'] for j in jaws), jaw_alone_MPa=max(j[f'grip100_{L}'] for j in jaws) * F16 / 100,
             **{f'body_{c}_use': v for c, v in use.items()}, body_worst=max(use, key=use.get))
    a.update(m_jaw=130 / max(a['jaw_both_MPa'], a['jaw_alone_MPa']), m_body=1 / max(use.values()), m_jaw_side100=276 / a['jaw_side100_MPa'])
    same = lambda name, keys, c: next(r[c] for r in read(name) if all(r[k] == BASE[k] for k in keys))
    a['mass_g'] = MASS + 2 * (jaws[0]['jaw_g'] - same('jaw', JAW, 'jaw_g')) + shells['shells_g'] - same('body', BODY, 'shells_g') + 2 * (f['g'] - 42) + 4 * (z['g'] - 16) + 300 * (z['rail'] - .38) + math.pi * 10 * 7.85e-3 * (R * R - 144)
    m = {k: a[k] for k in ('m_jaw', 'm_body', 'm_finger', 'm_spring')}
    a['weakest'], a['margin'] = min(m, key=m.get)[2:], min(m.values())
    return a


def pick(p):
    """the finished strength rows that belong to a set of numbers"""
    return [q for q in read('jaw') if all(q[k] == p[k] for k in JAW)], next((q for q in read('body') if all(q[k] == p[k] for k in BODY)), None)


def rows_drive():
    out = []
    for r in plan():
        p = {k: r[k] for k in PAR}
        out.append({**r, **drive(p, *pick(p))})
        print(r['run'], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out[-1].items() if k not in r}, flush=True)
    write('drive', out)


# ================================================================ after the plan: finer steps of what matters most, and single questions
FINE = dict(DEPTH=(70.0, 72.0, 74.0, 76.0, 78.0, 80.0), PINION=(20.0, 22.0, 24.0, 26.0, 28.0), COILS=(46.0, 48.0, 50.0, 52.0, 54.0, 56.0, 58.0, 60.0))
SIDE = {'finer mesh': dict(fine=.6, sizes=(8.0, 9.0)), 'window corner r 3.5 instead of 2.5': dict(change={'params_body.WIN_R': 3.5}), 'front and rear wall 3.0 instead of 2.4': dict(change={'params_body.SKIN': 3.0}),
        'MGN12C instead of MGN9C': dict(BLOCK=12.0)}
CLOSE = [dict(PLATE=t, BLOCK=b) for t, b in ((4.6, 9.0), (5.2, 9.0), (5.8, 9.0), (5.2, 12.0))]
SIDE_JAW = {'finer mesh': dict(meshes=2, max_dof=205000), 'blocks with more preload, Z1 instead of Z0': dict(k=48e3), 'MGN12C instead of MGN9C': dict(BLOCK=12.0)}


def rows_stop():
    """closed_stop.cpp with the real controller of the firmware"""
    from pathlib import Path
    sys.path.insert(0, os.path.join(ROOT, 'software', 'firmware_ak', 'tools'))
    import run_tests
    text = subprocess.run([str(run_tests.build([Path(HERE) / 'closed_stop.cpp'], 'closed_stop'))], capture_output=True, text=True, check=True).stdout
    rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(io.StringIO(text))]
    write('closed_stop', rows)
    print('complete: closed_stop,', len(rows), 'runs, peak', min(r['peak_N'] for r in rows), 'to', max(r['peak_N'] for r in rows), 'N, later at most', max(r['later_N'] for r in rows), 'N, still pressing in', sum(r['still_pressing'] for r in rows))


# ================================================================ effects, tables, charts
ANSWERS = dict(grip_hours_N=('Grip for hours, hand closed', 'N', 1, 1), no_power_N=('Grip without power, closed', 'N', 1, 1), wait_open_Nm=('Torque to wait wide open', 'N m', 2, -1), wait_mm=('Widest opening to wait for ever', 'mm', 0, 1),
               stroke_s=('Time for the full stroke, motor at 120 rpm', 's', 2, -1), play_grip_mm=('Play in the grip direction, springs not counted', 'mm', 2, -1), play_side_mm=('Play from the side', 'mm', 3, -1), give_grip_mm=('Give at 50 N grip', 'mm', 3, -1), give_side_mm=('Give at 50 N from the side', 'mm', 2, -1),
               m_body=('Margin of the shells', '', 2, 1), m_jaw=('Margin of the jaw', '', 2, 1), m_spring=('Margin of the springs', '', 2, 1), mass_g=('Mass', 'g', 0, -1))
STEP = {'BLOCK': ('MGN12C instead of MGN9C', 1.0), 'FINGER': ('80 mm finger instead of 62', 1.0), 'DEPTH': ('2 mm deeper body', .5)}       # a real step, not 10 %: 10 % of the depth is far outside of the plan, and not a straight line there


def effects(rows, y):
    """{parameter: change of y from the low to the high level} and the largest rest that pairs of parameters leave"""
    r = [q for q in rows if q['run'] > 0]
    sign = lambda q, k: 1 if q[k] == PAR[k][2] else -1
    e = {k: sum(sign(q, k) * q[y] for q in r) / 8 for k in PAR}
    pairs = {}                                                           # pairs that the plan cannot tell apart are listed together
    for a, b in itertools.combinations(PAR, 2):
        pairs.setdefault(tuple(sign(q, a) * sign(q, b) for q in r), []).append(f'{a} x {b}')
    pair = max((abs(sum(x * q[y] for x, q in zip(k, r)) / 8), ' or '.join(n)) for k, n in pairs.items())
    mean = sum(q[y] for q in r) / 16
    guess = mean + sum(e[k] / 2 * (-1 if PAR[k][0] == BASE[k] else 0) for k in PAR)              # what the plan says about the hand as designed
    return e, pair, guess


def table():
    rows, out, eff = read('drive'), [], []
    for y, (name, unit, nd, _) in ANSWERS.items():
        e, pair, guess = effects(rows, y)
        base = next(q for q in rows if q['run'] == 0)[y]
        per = {k: e[k] * STEP[k][1] if k in STEP else e[k] / (PAR[k][2] - PAR[k][0]) * .1 * BASE[k] for k in PAR}
        eff.append(dict(answer=y, as_designed=base, plan_says=guess, **{k + '_low_to_high': v for k, v in e.items()}, **{k + '_table': v for k, v in per.items()}, largest_pair=pair[0], pair=pair[1]))
        small = .5 * 10 ** -nd
        out.append([name + (f', {unit}' if unit else ''), f'{base:.{nd}f}'] + [('0' if abs(per[k]) < small else f'{per[k]:+.{nd}f}'.replace('-', '−')) for k in PAR])
    write('effects', eff)
    head = ['Answer', 'As designed'] + [STEP[k][0] if k in STEP else dict(PLATE='10 % thicker jaw plate', SPACING='10 % more block spacing', PINION='10 % more gear teeth', COILS='10 % more spring coils')[k] for k in PAR]
    return '\n'.join('| ' + ' | '.join(q) + ' |' for q in [head, ['---'] + ['---:'] * (len(head) - 1)] + out)


def look():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': '#191919', 'axes.labelcolor': '#666666', 'axes.edgecolor': '#b8b8b8', 'xtick.color': '#666666', 'ytick.color': '#666666',
                         'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#e8e8e8', 'grid.linewidth': .8, 'axes.axisbelow': True, 'figure.facecolor': 'white', 'axes.labelsize': 11})
    return plt


def heads(fig, title, sub):
    fig.text(.02, .975, title, fontsize=14, va='top', ha='left')
    fig.text(.02, .975 - .36 / fig.get_figheight(), sub, fontsize=10.5, va='top', ha='left', color='#666666')


def chart_side(plt):
    """bars: what the plan says about the give from the side"""
    e = effects(read('drive'), 'give_side_mm')[0]
    lab = {'PLATE': 'Jaw plate 4.6 → 5.8 mm', 'SPACING': 'Block spacing 36 → 44 mm', 'BLOCK': 'Rail MGN12C, hand 6 mm deeper', 'FINGER': 'Finger 62 → 80 mm', 'DEPTH': 'Body depth 70 → 74 mm', 'PINION': 'Gear 22 → 26 teeth', 'COILS': 'Springs 49 → 59 coils'}
    k = sorted(PAR, key=lambda q: abs(e[q]))
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.barh(range(len(k)), [e[q] for q in k], height=.5, color='#257de0')
    for i, q in enumerate(k):
        right = e[q] > -.005
        ax.text(e[q] + (.012 if right else -.012), i, '0' if abs(e[q]) < .005 else f'{e[q]:+.2f}'.replace('-', '−'), va='center', ha='left' if right else 'right')
    ax.set_yticks(range(len(k)), [lab[q] for q in k])
    ax.tick_params(axis='y', length=0, labelcolor='#191919')
    ax.axvline(0, color='#8a8a8a', lw=1)
    ax.grid(axis='y', visible=False)
    ax.spines['left'].set_visible(False)
    ax.set_xlabel('change of the give at the fingertip, mm (to the left: stiffer)')
    ax.set_xlim(min(e.values()) - .22, max(e.values()) + .13)
    fig.tight_layout(rect=(0, 0, 1, .86))
    now = next(q for q in read('drive') if q['run'] == 0)['give_side_mm']
    heads(fig, 'A longer finger is the worst for side stiffness', f'50 N from the side on one fingertip, hand open. As designed {now:.2f} mm. Calculated, 16 runs')
    fig.savefig(os.path.join(HERE, 'side_stiffness.png'), dpi=130)


def chart_drive(plt):
    """grip for hours against the opening where the hand can wait for ever, for 3 gears and 8 spring lengths"""
    rows = read('fine_drive')
    fig, ax = plt.subplots(figsize=(7.4, 5.0))
    for t, c in ((20, '#257de0'), (24, '#f47230'), (28, '#00b894')):
        r = sorted((q for q in rows if q['PINION'] == t and q['spring_fits'] == 'yes'), key=lambda q: q['COILS'])
        ax.plot([q['grip_hours_N'] for q in r], [q['wait_mm'] for q in r], color=c, lw=2, zorder=2)
        for q in r:
            ok = q['m_spring'] >= 1
            ax.plot(q['grip_hours_N'], q['wait_mm'], 'o', ms=9, mfc=c if ok else 'white', mec='white' if ok else c, mew=1.6, zorder=3)
        q = next(q for q in r if q['COILS'] == 50)
        ax.annotate(f"{t:.0f} teeth", (q['grip_hours_N'], q['wait_mm']), xytext=(11, 5), textcoords='offset points', va='center')
    q = next(q for q in rows if q['PINION'] == 24 and q['COILS'] == 54)
    ax.annotate('as designed\n24 teeth, 54 coils', (q['grip_hours_N'], q['wait_mm']), xytext=(19, 45), textcoords='offset points', ha='center', va='center', arrowprops=dict(arrowstyle='-', color='#666666', lw=1, shrinkB=6))
    ax.set_xlabel('grip for hours, hand closed, N per finger')
    ax.set_ylabel('may wait for ever up to this opening, mm')
    ax.set_xlim(51, 85)
    ax.set_ylim(0, 150)
    fig.tight_layout(rect=(0, 0, 1, .85))
    heads(fig, 'A smaller gear gives more grip and less heat', 'Dots along a line: springs of 58 (left) to 46 coils (right), 2 coils apart. Calculated.\nOpen dots: this spring is above its endless wear limit')
    fig.savefig(os.path.join(HERE, 'gear_and_springs.png'), dpi=130)


def chart_depth(plt):
    """two small charts with the same x: give and stress against the body depth, for both fingers"""
    j = [q for q in read('jaw') if all(q[k] == BASE[k] for k in JAW)]
    r = sorted((q for q in read('body') if q['SPACING'] == 40 and q['BLOCK'] == 9), key=lambda q: q['DEPTH'])
    fig, ax = plt.subplots(1, 2, figsize=(7.4, 4.4))
    for L, c in ((80, '#f47230'), (62, '#257de0')):
        give = [max(i[f'moves_side_{L}'] for i in j) / 2 + q[f'side{L}_moves'] + FINGER[float(L)]['side'] for q in r]
        for a, y in ((ax[0], give), (ax[1], [max(q[f'side{L}_across'], q[f'back{L}_across']) for q in r])):
            a.plot([q['DEPTH'] for q in r], y, 'o-', color=c, lw=2, ms=8, mec='white', mew=1.4)
            a.annotate(f'{L} mm finger', (r[-1]['DEPTH'], y[-1]), xytext=(4, 25 if L == 80 else -15), textcoords='offset points', fontsize=10, ha='right', va='center')
    ax[1].axhline(8, color='#666666', lw=1.5, ls=(0, (6, 4)))
    ax[1].annotate('allowed 8', (80, 8), xytext=(0, 5), textcoords='offset points', ha='right', fontsize=10, color='#666666')
    ax[0].set_title('Give at the fingertip, mm', loc='left', fontsize=11)
    ax[1].set_title('Highest pull between the layers, MPa', loc='left', fontsize=11)
    for a, top in zip(ax, (2.1, 11)):
        a.set_ylim(0, top)
        a.set_xlabel('depth of the body, mm (72 as designed)')
        a.set_xticks([q['DEPTH'] for q in r])
        a.grid(axis='x', visible=False)
    fig.tight_layout(rect=(0, 0, 1, .86))
    heads(fig, 'A deeper body is stiffer and stronger', '50 N from the side on one fingertip, hand open. Calculated')
    fig.savefig(os.path.join(HERE, 'body_depth.png'), dpi=130)


def report():
    """charts, and the table of main effects between the two marks in README.md"""
    plt = look()
    chart_side(plt), chart_drive(plt), chart_depth(plt)
    t, f = table(), os.path.join(HERE, 'README.md')
    print(t)
    if os.path.exists(f):
        s = open(f, encoding='utf8').read()
        a, b = '<!-- table effects -->', '<!-- /table -->'
        if a in s:
            with open(f, 'w', encoding='utf8', newline='\n') as h:
                h.write(s[:s.index(a)] + a + '\n' + t + '\n' + s[s.index(b):])


def rows_fine():
    out = []
    for t in FINE['PINION']:
        for n in FINE['COILS']:
            out.append(dict(PINION=t, COILS=n, **drive(dict(BASE, PINION=t, COILS=n))))
    write('fine_drive', out)
    P = _load('params', changes(BASE))                                   # rubber stops: thickness, speed and torque
    C = _load('calc')
    write('stops', [dict(stop=w, rubber_mm=t + rubber(P, w), rpm=n, Nm=T, peak_N=hit(C, P, w, n, T, t), standing_N=max(0.0, C.rack(T) + (-C.F_spr(140) if w == 'open' else C.F_spr(0))))
                    for w in ('open', 'closed') for t in (-.6, 0.0, 1.0, 2.0) for n, T in ((30, 2.4), (30, 2.07), (30, 1.8), (30, 1.5), (30, 1.2), (30, 1.0), (30, 0.0), (10, 2.4), (150, 2.43))])
    print('complete: fine_drive, stops')


if __name__ == '__main__':
    for a in sys.argv[1:] or ['help']:
        if a == 'jaw':
            do('jaw', [dict(OPEN=o, **r) for r in unique(plan(), JAW) for o in (0.0, 140.0)], jaw)
        elif a == 'body':
            do('body', unique(plan(), BODY), body)
        elif a == 'fine':
            do('body', [dict(DEPTH=d, SPACING=40.0, BLOCK=9.0) for d in FINE['DEPTH']], body)
        elif a == 'side':
            do('side_body', [dict(WHAT=k) for k in SIDE], lambda WHAT: body(**{**dict(DEPTH=72.0, SPACING=40.0, BLOCK=9.0), **SIDE[WHAT]}))
            do('side_jaw', [dict(WHAT=k) for k in SIDE_JAW], lambda WHAT: jaw(**{**dict(OPEN=0.0, PLATE=5.2, SPACING=40.0, BLOCK=9.0), **SIDE_JAW[WHAT]}))
        elif a == 'close':
            do('close_jaw', CLOSE, lambda PLATE, BLOCK: jaw(0.0, PLATE, 40.0, BLOCK, near=1.0))
            do('close_body', [dict(DEPTH=72.0)], lambda DEPTH: body(DEPTH, 40.0, near=1.0))
        elif a == 'drive':
            rows_drive()
            rows_fine()
        elif a == 'stop':
            rows_stop()
        elif a == 'report':
            report()
        else:
            print(__doc__)
