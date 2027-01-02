"""Strength of every loaded part of OLGA Link on the final CAD. Calculated, not tested. Uses dev/simulation/fea.

    python link.py                      every load case of every part, writes results/link.json, link.csv, link.md, numbers_fea_link.json and pictures
    python link.py list                 names of the cases
    python link.py side_100N cam        only these, the other rows in the files stay as they are
    python link.py solve body 1         only the slow step of one model (body, inner, outer, knuckle ...), mesh 0 = coarse, 1 = fine

How it works. All forces are found by statics first, then the parts are solved once for unit forces (1 N at every bearing, at the motor, at every contact patch).
Every load case at every opening is then a sum of these unit results. This is exact, because the calculation is linear.
  statics   both arms, the lever plate and the finger seat of one finger as one system: the outer arm and the inner arm share a push from the side by their stiffness
  bearings  a 688 lets its pin tilt freely by its play, then it pushes back. The arms can slide 0.1 mm along their pins
  contact   foot on the robot plate, front shell on back shell: only push, never pull. Solved for every load case
  fine      whole parts are too coarse for the thin places. They are solved again, each time with a fine mesh round other places, and read only there
  reading   stress is judged 2 mm away from sharp inside corners, joints and supports. The value 1 mm away is in the files, too
Slow results are kept in a cache folder outside the repo (OLGA_FEA_CACHE, or olga_link_fea in the temp folder). They are made new when the CAD changes.
Units mm, N, MPa. World frame of the hand: X opening, +Y front, +Z to the fingertips, z = 0 on the robot flange."""
import ast
import csv
import functools
import glob
import hashlib
import json
import math
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LINK, COMMON = os.path.join(ROOT, 'mechanical', 'link'), os.path.join(ROOT, 'mechanical', 'common')
sys.path[:0] = [LINK, os.path.join(HERE, '..'), COMMON, os.path.join(ROOT, 'mechanical', 'cadkit')]
import numpy as np                                                     # noqa: E402
import params as D                                                     # noqa: E402
import params_body as P                                                # noqa: E402
import fem_body as FB                                                  # noqa: E402  forces of one finger, shells without small things
import olga_shared as S                                                # noqa: E402
from helpers import groove_ends, lever_end                                          # noqa: E402

OUT = os.path.join(HERE, 'results')
CACHE = os.environ.get('OLGA_FEA_CACHE') or os.path.join(tempfile.gettempdir(), 'olga_link_fea')
LIMITS = dict(short=(16.0, 8.0), held=(10.0, 5.0), accident=(40.0, 20.0))      # PET-CF along, across the layers. accident: yield
METAL = {'6061': (130.0, 276.0), '5052': (90.0, 193.0), '7075': (200.0, 503.0), 'pin': (600.0, 1000.0), 'sleeve': (110.0, 235.0)}      # allowed, yield
PIN = dict(E=205000.0, yield_=1000.0, allow=600.0)
AL7 = dict(E=71700.0, yield_=503.0, allow=200.0)
AL5 = dict(E=69000.0, yield_=193.0, allow=90.0)
EDGE = 1.0                                                             # closer than this to an edge without a radius a stress has no true value
TIP = 57.0                                                             # a push at the fingertip acts 5 below the end of the finger 62, as in finray/hard_final.py
TIP80 = 75.0                                                           # the same on the finger 80
GIVE80 = (.00217, .001615)                                             # mm per N at the tip of the finger 80, grip and side (finray/hard_final.py)
OPEN = (0.0, 70.0, 100.0, 134.0)                                       # the motor grips up to 134 (motion.json), wider open the cam runs into its parking place
WIDE = (0.0, 70.0, 100.0, 139.9)                                       # a push from the side, a table and the springs also reach a hand that is wide open
RIM = 10.4                                                             # flat flange of a spring post or tube: it touches its seat from the bore out to this radius
SPAN = D.BRG_F                                                         # middle of the 688 bearings, +-32.1
YT = 15.55                                                             # middle of the 695 bearings in the tips
say = lambda *a: print(*a, flush=True)


# ================================================================ unit results of one mesh, kept on disk
ARMS, BODY = ('parts_arm',), ('parts_body', 'params_body', 'olga_shared')                    # files that belong to one side only
UNUSED = {'body': ARMS, 'door': ARMS, 'plate': ARMS} | dict.fromkeys(('inner', 'outer', 'knuckle', 'screwed', 'post', 'tube', 'cam'), BODY)


def stamp(*extra):
    """changes when the CAD of this model changes, or for no model in particular when anything changes. A new comment or text in a part script does not count, the notes for the drawings (DRAW) do not count"""
    h = hashlib.sha256(repr(extra).encode())
    for f in sorted(glob.glob(os.path.join(LINK, 'par*.py')) + glob.glob(os.path.join(COMMON, 'olga_shared*.py')) + [os.path.join(COMMON, 'fingers.py')]):
        if os.path.basename(f).startswith(UNUSED.get(str(extra[0]).split('_')[0], ('-',))):
            continue
        t = ast.parse(open(f, encoding='utf8').read())
        t.body = [q for q in t.body if not (isinstance(q, ast.Assign) and getattr(q.targets[0], 'id', '') == 'DRAW' or isinstance(q, ast.Import) and q.names[0].name.startswith('gdt'))]
        for q in ast.walk(t):
            if isinstance(q, (ast.Module, ast.FunctionDef, ast.ClassDef)) and q.body and isinstance(q.body[0], ast.Expr) and isinstance(q.body[0].value, ast.Constant):
                q.body = q.body[1:] or [ast.Pass()]
        h.update(ast.dump(t).encode())
    return h.hexdigest()[:10]


class Basis:
    """one mesh with the results of many unit loads. cases: their names. u (case, node, 3), s (case, result node, 6)"""

    def __init__(self, file):
        self.file, self.d = file, np.load(file + '.npz', allow_pickle=True)
        d = self.d
        self.X, self.T, self.B, self.names, self.cases = d['X'], d['T'], d['B'], list(d['names']), list(d['cases'])
        self.rt, self.rn, self.rb, self.far, self.cc = d['rt'], d['rn'], d['rb'], d['far'], d['cc']
        self.F, self.FB, self.info = d['F'], d['FB'], d['info'].item()
        self.u, self.s = np.load(file + '_u.npy', mmap_mode='r'), np.load(file + '_s.npy', mmap_mode='r')
        self.ix = {c: i for i, c in enumerate(self.cases)}

    def mix(self, what, load):
        """sum of unit results, load = {case: factor}"""
        a, out = getattr(self, what), 0.0
        for c, f in load.items():
            if f:
                out = out + f * np.asarray(a[self.ix[c]], float)
        return out if np.ndim(out) else np.zeros(a.shape[1:])

    def part_s(self, key, on):
        """stress of the chosen result nodes only, kept in memory under this key"""
        if not hasattr(self, 'kept'):
            self.kept = {}
        if key not in self.kept:
            k = np.flatnonzero(on)
            self.kept[key] = k, np.stack([np.asarray(q[k], np.float32) for q in self.s])
        return self.kept[key]

    def moves(self, load):
        """work conjugate movement of every unit load, {case: mm}"""
        v = np.zeros(len(self.cases))
        for c, f in load.items():
            v += f * self.cc[:, self.ix[c]]
        return dict(zip(self.cases, v))


def keep(sol, file):
    from scipy.spatial import cKDTree
    m = sol.m
    X = m.X[sol.rn]
    far = np.full((len(X), 2), 99.0)
    sup = [s['nodes'] for s in sol.sup if s['kind'] != 'spring' and not s['quiet']]
    for k, n in enumerate((sol.sharp, np.unique(np.concatenate(sup)) if sup else [])):
        if len(n):
            far[:, k] = cKDTree(m.X[n]).query(X)[0]
    f = np.asarray(sol.f)
    cc = np.einsum('ani,bni->ab', f, sol.u)
    info = dict(unknowns=sol.ndof, elements=len(m.T), size=m.size, flat=len(m.flat), mats=sol.model.mats, contact=m.contact, tied={t['name']: (t['area'], t['of']) for t in sol.tied},
                sup=[dict(name=s['name'], at=s['centre'], F=(s['R'][:, s['nodes']] if 'R' in s else s['F']).sum(1), M=np.array([np.cross(m.X[s['nodes']] - s['centre'], v).sum(0) for v in (s['R'][:, s['nodes']] if 'R' in s else s['F'])])) for s in sol.sup])
    np.savez(file, X=m.X, T=m.T, B=m.B, names=np.array(m.names), cases=np.array(sol.cases), rt=sol.rt, rn=sol.rn, rb=sol.rb, far=far, cc=cc, F=m.F, FB=m.FB, info=np.array(info, dtype=object))
    np.save(file + '_u.npy', sol.u)
    np.save(file + '_s.npy', np.asarray(sol.sig, np.float32))


def solve(model, size, smallest, file=None, refine=(), curvature=6, max_dof=300000, near=1.0, like=None):
    """one mesh below max_dof unknowns. The mesh program fails at some sizes with thin rings, then the next size is tried.
    like: coarse model whose element sizes are used everywhere outside the refined places, so that nothing else gets finer"""
    from fea import EDGE as SIDES, Solution, make_mesh
    if like:
        C = basis(like, 0)
        corner = C.X[C.T[:, :4]]
        long_ = np.mean([np.linalg.norm(corner[:, i] - corner[:, j], axis=1) for i, j in SIDES], 0)
        nd = np.full(len(C.X), np.inf)
        np.minimum.at(nd, C.T[:, :4].ravel(), np.repeat(long_, 4))

    def sizes(scale):
        h = nd * scale
        for p, r, f in refine:
            h = np.minimum(h, f + .45 * np.maximum(np.linalg.norm(C.X - np.asarray(p), axis=1) - r, 0))
        return corner, h[C.T[:, :4]]
    for k in range(14):
        try:
            m = make_mesh(model.bodies, model.sels(), size, curvature=curvature, smallest=smallest, bonds=model.bonds, **(dict(view=sizes(size / 6.2)) if like else dict(refine=refine)))
        except Exception as e:
            say(f'   size {size:.2f}: no mesh ({str(e).splitlines()[0][:90]})')
            size, smallest = size * (0.96 if k % 2 else 1.07), smallest * 1.03
            continue
        n = 3 * len(m.X)
        say(f'   {model.title}: {len(m.T)} elements, {n} unknowns, size {size:.2f}, {m.time:.0f} s' + (f', {len(m.flat)} flat elements' if len(m.flat) else ''))
        if n <= max_dof:
            break
        q = min(max((n / max_dof) ** 0.5, 1.03), 1.4)
        size, smallest, refine = size * q, smallest * q, [(*r[:-1], r[-1] * (1.04 if like else q)) for r in refine]
    else:
        raise RuntimeError(f'{model.title}: no mesh found')
    s = Solution(model, m, near)
    say(f'   solved in {s.time:.0f} s, {len(s.cases)} load cases')
    if file:
        keep(s, file)
    return s


def basis(name, mesh=1):
    """unit results of a model, from the cache or new"""
    os.makedirs(CACHE, exist_ok=True)
    make, sizes = MODELS[name]
    f = os.path.join(CACHE, f'{name}_{mesh}_{stamp(name, sizes[mesh], VERSION.get(name.split('_')[0], 1))}')
    if not os.path.exists(f + '_s.npy'):
        if os.environ.get('OLGA_FEA_NO_SOLVE'):
            raise SystemExit(f'{name}, mesh {mesh} is not solved yet')
        for old in glob.glob(os.path.join(CACHE, f'{name}_{mesh}_*')):
            if len(os.path.basename(old)[len(f'{name}_{mesh}_'):].split('.')[0].split('_')[0]) == 10:
                os.remove(old)
        t = time.time()
        solve(make(), file=f, **sizes[mesh])
        say(f'   {name}, mesh {mesh}: {time.time() - t:.0f} s')
    return Basis(f)


# ================================================================ models with unit loads
def ring(y0, y1, x, z, ro, ri):
    from build123d import Cylinder, Location
    c = Cylinder(ro, y1 - y0)
    return Location((x, (y0 + y1) / 2, z), (90, 0, 0)) * (c - Cylinder(ri, y1 - y0) if ri else c)


PIV = {('A', 1): D.A, ('B', 1): D.B, ('A', -1): (-D.A[0], D.A[1]), ('B', -1): (-D.B[0], D.B[1])}
LEDGE = [((s * 32.0, s * 35.6), y) for s in (1, -1) for y in ((-28.5, -14.0), (-14.0, -0.05), (0.0, 9.0), (9.0, 18.4))] + [((a, b), (18.4, 29.5)) for a, b in ((-35.5, -18.0), (-18.0, 0.0), (0.0, 18.0), (18.0, 35.5))]
SEAM = [(s, z) for s in (1, -1) for z in ((26.0, 38.0), (38.0, 50.0), (50.0, 62.0), (62.0, 74.1))]


def near(x=None, y=None, z=None):
    """all surface elements with their middle in this box"""
    from fea import Box

    class Near(Box):
        def mask(self, t):
            m = np.ones(len(t.c), bool)
            for i, q in enumerate(self.lim):
                if q is not None:
                    m &= (t.c[:, i] > min(q)) & (t.c[:, i] < max(q))
            return m
    return Near(x, y, z)


INSERT = (2.0, 4.3)                                                   # M3 insert: radius of its hole in the plastic, length


def body(patch=(), inserts=False):
    """both shells, motor plate, foot strips, a stiff motor and the outer rings of the 688 bearings, glued in their seats.
    inserts: the motor plate sits only on the ends of its brass inserts, as in the real hand. Without: glued to the plastic in a ring round every screw, as if the screw pressed the plate on the plastic"""
    from build123d import Plane as BP
    from fea import Box, Cyl, Model, Plane, Ring
    import geometry
    m = Model('Body of OLGA Link')
    m.add('Back Shell', 'link/parts_body.py:Back Shell', 'petcf', layers='y', patch=FB.NO_LIP + list(patch), holes=3.5)
    m.add('Front Shell', 'link/parts_body.py:Front Shell', 'petcf', layers='y', patch=FB.NO_LIP, holes=3.5)
    m.add('Motor Plate', 'link/parts_drive.py:Motor Plate', '6061', holes=3.5, **AL5)
    m.screws('Back Shell', 'Front Shell', [Ring('y', at=p, on=P.Y0, r=(P.POST_R + .2, P.POST_R + 1.5)) for p in P.SHOULDER])
    for i, p in enumerate(P.SHOULDER):
        m.tie(Cyl('y', at=p, r=P.POST_R, span=(P.POST_Y, P.Y0)).of('Front Shell'), Cyl('y', at=p, r=P.POST_R + .15).of('Back Shell'), gap=.25, name=f'post {i + 1}')
    if inserts:
        for i, (x, z) in enumerate(P.LUGS):
            m.add(f'Insert {i + 1}', ring(D.YR - INSERT[1], D.YR, x, z, INSERT[0], 0), '6061', E=100000.0, yield_=250.0, allow=150.0)
        m.loose('Back Shell', 'Motor Plate')
    else:
        m.screws('Back Shell', 'Motor Plate', [Ring('y', at=p, on=D.YR, r=(2.2, 4.4)) for p in P.LUGS])
    m.add('Motor', ring(D.YR - 44.0, D.YR, 0, D.MZ, 26.4, 5.0), '6061')
    m.screws('Motor Plate', 'Motor', [Ring('y', at=q, on=D.YR, r=(1.4, 2.7)) for q in D.motor_holes(23.75, (15, 135, 255))])
    strip = {(f[0][0] > 0, f[0][1] > 0): BP(origin=f[0], x_dir=f[1], z_dir=f[3]).location for _, _, f, _ in S.foot_strips()[1]}
    x_in = S.FOOT_X - S.STRIP['t']
    for s in (1, -1):
        for y, part, nm in ((S.SIDE_Y[0], 'Front Shell', 'front'), (S.SIDE_Y[1], 'Back Shell', 'rear')):
            nm += ' right' if s > 0 else ' left'
            st = 'Strip ' + nm
            m.add(st, strip[s > 0, y > 0] * geometry.solid('common/olga_shared_parts.py:Foot Strip'), '6061', **AL5)
            m.tie(Plane(x=s * x_in).of(st), Plane(x=s * (x_in - S.STRIP['glue'])).of(part), gap=.22, name='epoxy ' + nm)
            z, r = S.SIDE_Z + S.SIDE_UP, S.SIDE_HEAD / 2 + .05
            m.fix(Box(x=sorted((s * (x_in + .7), s * (S.FOOT_X - .06))), y=(y - r, y + r), z=(z - r, z + r)).of(st), 'M4 ' + nm)
    for (k, s), (x, z) in PIV.items():
        for n, y0, y1 in (('front', P.CF + .05, P.CF + P.BRG_D), ('rear', P.CB - P.BRG_D, P.CB - .05)):
            q = f'Ring {k} {n} {"right" if s > 0 else "left"}'
            m.add(q, ring(y0, y1, x, z, P.BRG_R, 6.9), 'steel', **PIN)
            bore = Cyl('y', at=(x, z), r=6.9).of(q)
            for d, v in (('x', (1, 0, 0)), ('z', (0, 0, 1)), ('y', (0, 1, 0))):
                m.force(bore, v, case=f'{k}{n[0]}{s:+d}{d}')
            if (k, n) == ('A', 'front'):                                             # the front pin of the inner arm tilts more than its bearing can follow
                for d, v in (('mx', (1000, 0, 0)), ('mz', (0, 0, 1000))):
                    m.remote(bore, point=(x, D.BRG_F, z), M=v, case=f'{k}{n[0]}{s:+d}{d}')
    for c, F, M in (('Mx', (1, 0, 0), (0, 0, 0)), ('Mz', (0, 0, 1), (0, 0, 0)), ('MT', (0, 0, 0), (0, 1000, 0))):
        m.remote(Plane(y=D.YR).of('Motor'), point=(0, D.ROLL_Y, D.MZ), F=F, M=M, case=c)
    for i, (x, y) in enumerate(LEDGE):
        m.force(Plane(z=S.LEDGE_Z, side=-1).of('Back Shell', 'Front Shell') & near(x, y), (0, 0, 1), case=f'foot{i}')
    for i, (s, z) in enumerate(SEAM):
        q = Plane(y=P.Y0) & near((s * 20, s * 70), None, z)
        m.force(q.of('Front Shell'), (0, 1, 0), case=f'seam{i}')
        m.force(q.of('Back Shell'), (0, -1, 0), case=f'seam{i}')
    return m


def pivots(m):
    """The two 688 bearings. A ball bearing lets its pin tilt a little: a support over its whole width would act like a clamp. So both pins end in the middle plane of their bearing
    and are held there, free to tilt (what the front bearing of the inner arm does against more tilt is added in finger): the front one on a small disc (it also stops the turning, that moment is zero because all loads are in balance), the rear one in its middle. Along y only the front one, in its middle"""
    from fea import Ring

    def held(front):
        def fn(x):
            out = np.full((len(x), 3), np.nan)
            c = np.argmin(np.hypot(x[:, 0], x[:, 2]))
            out[slice(None) if front else c, 0] = out[slice(None) if front else c, 2] = 0.0
            if front:
                out[c, 1] = 0.0
            return out
        return fn
    for n, y in (('front', D.BRG_F), ('rear', D.BRG_B)):
        m.prescribe(Ring('y', at=(0, 0), on=y, r=1.5).of(n.title() + ' Pin'), held(n == 'front'), name='bearing 688, ' + n)


def _arm(m, kind):
    """tip bearings as steel rings, supports in the pivots, unit loads at both eyes"""
    import arm_fem as AF
    pivots(m)
    AF.rings(m)
    for n, q in m.eye.items():
        for d, v in (('x', (1, 0, 0)), ('z', (0, 0, 1)), ('y', (0, 1, 0))):
            m.force(q, v, case=f'eye {n[0]}{d}')
    return m


def spring_push(m, seat, crown_x, axis_x, z, bore):
    """unit loads of a spring on its round seat. The flange is a flat ring, it touches the round only on one line along y: from its bore to RIM, 1.5 wide to each side.
    'spr' is this line, 'wide' the same push over the whole seat (a check: the flange cannot reach that far)"""
    d = abs(crown_x - axis_x)
    a, b = math.sqrt(bore ** 2 - d ** 2), math.sqrt(RIM ** 2 - d ** 2)
    x = (crown_x - 1.5, crown_x + 1.5)
    for case, face in (('spr', seat & (near(x, (a, b)) | near(x, (-b, -a)))), ('wide', seat)):
        for d, v in (('x', (1, 0, 0)), ('z', (0, 0, 1))):
            m.remote(face, point=(crown_x, 0, z), F=v, case=f'{case} {d}')
        m.remote(face, point=(crown_x, 0, z), M=(0, 1, 0), case=f'{case} m')


def inner(patch=None):
    """right inner arm with its lever plate, steel sleeves and pins. Frame of the arm"""
    from build123d import Plane as BP, Polygon, extrude
    from fea import Cyl, Model
    from shapes2d import hexagon
    import arm_fem as AF
    m = Model('Inner arm of OLGA Link')
    m.add('Inner Arm', 'link/parts_arm.py:Inner Arm Right', 'petcf', layers='x', patch=patch)
    m.add('Lever Plate', 'link/parts_drive.py:Lever Plate Right', '6061', holes=2.6, **AL7)
    y0, y1 = D.LEV_Y
    for i, z in enumerate(D.LEV_S):
        pts = [q[1] for q in hexagon(D.LEV_X, z, D.SLEEVE_AF, 30)[:6]]
        m.add(f'Sleeve {i + 1}', extrude(BP(origin=(0, y0 - 8.05, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Polygon(*[(x, -q) for x, q in pts], align=None), 8.05, dir=(0, 1, 0)), 'steel')
    m.add('Front Pin', AF.cyl(8.0, y0, D.BRG_F), 'steel', **PIN)
    m.add('Rear Pin', AF.cyl(D.PIN_D, D.BRG_B, -10.7), 'steel', **PIN)
    e = lever_end()
    m.add('Roller Pin', AF.cyl(5.0, 18.1, y1, *e), 'steel', **PIN)
    m.loose('Inner Arm', 'Lever Plate')
    _arm(m, 'inner')
    pin = Cyl('y', at=e, r=2.5, span=(18.2, 22.2)).of('Roller Pin')
    seat = Cyl('y', at=(D.CROWN_IN, D.SPR_IN[1] + D.CROWN), r=D.CROWN, span=(-13, 13)).of('Inner Arm')
    for d, v in (('x', (1, 0, 0)), ('z', (0, 0, 1))):
        m.remote(pin, point=(e[0], D.ROLL_Y, e[1]), F=v, case='roll ' + d)
    spring_push(m, seat, D.CROWN_IN, D.SPR_IN[0], D.SPR_IN[1], 5.0)
    neck = Cyl('y', at=(0, 0), r=4.0, span=(29.5, D.BRG_F)).of('Front Pin')
    for d, v in (('x', (1, 0, 0)), ('z', (0, 0, 1))):
        m.remote(neck, point=(0, D.BRG_F, 0), M=v, case='tilt ' + d)
    return m


def outer():
    """right outer arm with its two pins. Frame of the arm"""
    from fea import Cyl, Model
    import arm_fem as AF
    m = Model('Outer arm of OLGA Link')
    m.add('Outer Arm', 'link/parts_arm.py:Outer Arm Right', 'petcf', layers='x')
    m.add('Front Pin', AF.cyl(D.PIN_D, 10.45, D.BRG_F), 'steel', **PIN)
    m.add('Rear Pin', AF.cyl(D.PIN_D, D.BRG_B, -10.45), 'steel', **PIN)
    _arm(m, 'outer')
    seat = Cyl('y', at=(D.CROWN_OUT, D.SPR_OUT[1] - D.CROWN), r=D.CROWN, span=(-13, 13)).of('Outer Arm')
    spring_push(m, seat, D.CROWN_OUT, D.SPR_OUT[0], D.SPR_OUT[1], 5.1)
    return m


KP = {'i': (D.T_PAD, -D.H_SEAT), 'o': (D.T_PAD + D.OFF[0], -D.H_SEAT + D.OFF[1])}


def knuckle():
    """finger seat with its two pins 5 x 36. Weak springs only stop it from flying away, all loads together are in balance. Frame of the seat"""
    from fea import Cyl, Model, Plane
    import arm_fem as AF
    m = Model('Knuckle Seat of OLGA Link')
    m.add('Knuckle Seat', 'link/parts_arm.py:Knuckle Seat', 'petcf', layers='y')
    for a, (x, z) in KP.items():
        m.add('Pin ' + a, AF.cyl(5.04, -18, 18, x, z), 'steel', **PIN)
        for n, sg in (('f', 1), ('r', -1)):
            q = Cyl('y', at=(x, z), r=2.52, span=sorted((sg * 13.6, sg * 17.6))).of('Pin ' + a)
            m.spring(q, (50, 50, 50), name=f'hold {a}{n}')
            for d, v in (('x', (1, 0, 0)), ('z', (0, 0, 1)), ('y', (0, 1, 0))):
                m.force(q, v, case=f'{a}{n}{d}')
    top = Plane(z=0.0).of('Knuckle Seat')
    for i, d in enumerate('xyz'):
        m.remote(top, point=(0, 0, 0), F=np.eye(3)[i], case='F' + d)
        m.remote(top, point=(0, 0, 0), M=100 * np.eye(3)[i], case='M' + d)
    return m


def screwed():
    """finger seat with the foot of the hard finger on it, pressed together by the M5 x 16 and its flange nut. The foot is 8.5 thick, it touches in a circle of 7.0 round the screw: the pressure of a screw spreads about that far"""
    from build123d import Box, Cylinder, Pos
    from fea import Cyl, Model, Plane
    import arm_fem as AF
    x, z = D.KN_NUT['x'], D.KN_NUT['z']
    m = Model('Knuckle Seat of OLGA Link with the foot of the finger')
    m.add('Knuckle Seat', 'link/parts_arm.py:Knuckle Seat', 'petcf', layers='y')
    for a, (u, w) in KP.items():
        m.add('Pin ' + a, AF.cyl(5.04, -18, 18, u, w), 'steel', **PIN)
        for n, sg in (('f', 1), ('r', -1)):
            m.spring(Cyl('y', at=(u, w), r=2.52, span=sorted((sg * 13.6, sg * 17.6))).of('Pin ' + a), (50, 50, 50), name=f'hold {a}{n}')
    m.add('Foot of the finger', Pos(18.2, 0, 4.3) * Box(35.6, 27, 8.4) + Pos(x, 0, .05) * Cylinder(7.0, .1) - Pos(x, 0, 4) * Cylinder(2.75, 12), 'petcf', layers='x')
    m.force(Plane(z=z).of('Knuckle Seat') & spot((x, 0, z), 5.2), (0, 0, 1), case='bolt')
    m.force(Plane(z=8.5).of('Foot of the finger') & spot((x, 0, 8.5), 5.0), (0, 0, -1), case='bolt')
    return m


def spot(at, r, n=None, span=None):
    """surface elements with their middle closer than r to a point. n: only faces that look this way. span: ((axis, low, high), ...)"""
    from fea import Box

    class Spot(Box):
        def mask(self, t):
            m = np.linalg.norm(t.c - np.asarray(at), axis=1) < r
            if n is not None:
                m &= t.n @ np.asarray(n, float) > 0.6
            return m & super().mask(t)
    return Spot()


CAM_AT = [(o, s) for o in (0.0, 66.0, 100.0, 134.0) for s in (1, -1)]           # at 66 the wall between the two grooves is thinnest


@functools.lru_cache
def cam_spots():
    """[(name, contact point, direction of the push, middle of the roller)] in the frame of the closed cam: roller of the right and of the left arm against both walls, and against the ends of the grooves"""
    out = []
    for o, s in CAM_AT:
        f = math.radians(D.phi(o))
        g = np.array(D.groove(s, 721))
        x, z = D.roller(D.theta(o))
        x, z = s * x, z - D.MZ
        p = np.array([x * math.cos(f) - z * math.sin(f), x * math.sin(f) + z * math.cos(f)])
        k = int(np.argmin(np.linalg.norm(g - p, axis=1)))
        t = g[min(k + 1, len(g) - 1)] - g[max(k - 1, 0)]
        n = np.array([t[1], -t[0]]) / np.linalg.norm(t)
        n *= np.sign(n @ p) or 1
        out += [(f'o{o:g} {"right" if s > 0 else "left"} {w}', p + sg * n * D.GROOVE_W / 2, sg * n, p) for sg, w in ((1, 'outer wall'), (-1, 'inner wall'))]
    for s in (1, -1):
        for (x, z, a), w in zip(groove_ends(s), ('closed', 'open')):
            d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
            p = np.array([x, z])
            out.append((f'end {w} {"right" if s > 0 else "left"}', p + d * D.GROOVE_W / 2, d, p))
    return out


def cam():
    from fea import Model, Ring
    m = Model('Cam Disc of OLGA Link')
    m.add('Cam Disc', 'link/parts_drive.py:Cam Disc', '6061', **AL7)
    for i, q in enumerate(D.round3(13.5, D.HUB_A)):
        m.fix(Ring('y', at=q, on=D.YM, r=(1.45, 3.2)), f'M2.5 number {i + 1}')
    for name, c, d, _ in cam_spots():
        at = (c[0], D.ROLL_Y, c[1] + D.MZ)
        m.force(spot(at, 2.3, (-d[0], 0, -d[1])), (d[0], 0, d[1]), case=name)
    return m


def plate():
    """robot plate: held at the four M6 heads, the flange behind it is not counted. Unit loads at the side threads and under the foot"""
    from fea import Cyl, Model, Plane, Ring
    m = Model('Robot Plate')
    m.add('Robot Plate', 'common/olga_shared_parts.py:Robot Plate', '6061')
    for i, q in enumerate(S.M6):
        m.fix(Ring('z', at=q, on=S.M6_SEAT, r=(3.35, 5.0)), f'M6 number {i + 1}')
    for s in (1, -1):
        for y, n in zip(S.SIDE_Y, ('front', 'rear')):
            q = Cyl('x', at=(y, S.SIDE_Z), r=1.65, span=sorted((s * 29.5, s * 35.2)))
            for d, v in (('x', (1, 0, 0)), ('y', (0, 1, 0)), ('z', (0, 0, 1))):
                m.force(q, v, case=f'M4 {n} {"right" if s > 0 else "left"} {d}')
    for i, (x, y) in enumerate(LEDGE):
        m.force(Plane(z=8.0) & near([min(max(c, -35.2), 35.2) for c in x], y), (0, 0, -1), case=f'foot{i}')
    return m


def door():
    """rear door: two M3 in its lugs, the tongue behind the shell. A push from outside rests on the edge of the opening, a pull hangs on screws and tongue"""
    from fea import Box, Cyl, Model, Plane
    m = Model('Rear Door of OLGA Link')
    m.add('Rear Door', 'link/parts_body.py:Rear Door', 'petcf', layers='y', patch=[('parts_body', "    p.word('LINK', (0, yb, P.MZ), '-y', P.NAME_H)", '    pass')])
    for s, y, z in P.DOOR_SCREWS:
        m.fix(Cyl('x', at=(y, z), r=2.05, span=sorted((s * 29.5, s * 35.3))), 'M3 ' + ('right' if s > 0 else 'left'))
    yi, h = P.YB + P.DOOR_T, P.HOOK
    m.slide(Plane(y=yi + P.HOOK_GAP, side=-1) & Box(z=(85.0, 90.0)), 'tongue')
    out = Plane(y=P.YB, side=-1)
    m.remote(out & spot((0, P.YB, 60.0), 9.0), point=(0, P.YB, 60.0), F=(0, 1, 0), case='middle')
    m.remote(out & spot((0, P.YB, 16.0), 9.0), point=(0, P.YB, 16.0), F=(0, 1, 0), case='bottom')
    return m


SPRING_PART = {'post': ('Spring Post', 5.0, 6.75, (34, 40.5)), 'tube': ('Spring Tube', 5.1, 9.55, (34, 39.6))}


def spring_flange(n, off):
    """post or tube of the spring at work: the coil presses on the flange, the round seat of the arm holds it in a line, off mm beside the middle"""
    from fea import Box, Model, Rect, Ring

    def make():
        name, ri, ro, end = SPRING_PART[n]
        m = Model(name + ' at work')
        m.add(name, f'link/parts_arm.py:{name}', 'petcf', layers='z')
        y0 = math.sqrt(max(ri ** 2 - max(off - .5, 0) ** 2, 0)) + .15
        y1 = math.sqrt(RIM ** 2 - (off + .5) ** 2) - .1
        line = Rect('z', on=0.0, x=(off - .5, off + .5), y=(y0, y1)) | Rect('z', on=0.0, x=(off - .5, off + .5), y=(-y1, -y0))
        m.prescribe(line, lambda x: np.tile([np.nan if off else 0.0, 0, 0], (len(x), 1)), 'line on the round seat')
        if off:
            m.prescribe(Box(z=end, x=(4, None), y=(-6, 6)) | Box(z=end, x=(None, -4), y=(-6, 6)), lambda x: np.tile([0, np.nan, np.nan], (len(x), 1)), 'guide')
        m.force(Ring('z', at=(0, 0), on=3.0, r=(10.3, 11.9)), (0, 0, -1), case='coil')
        return m
    return make


def spring_lock(n, patch=None):
    """post or tube of a locked spring: the coil pushes the two flanges apart, the two small lugs hold them. The lugs touch the notches only outside the bore of the tube, radius 7.1 to 8.3"""
    from fea import Cyl, Model, Ring

    def make():
        name, ri, ro, _ = SPRING_PART[n]
        m = Model(name + ' locked')
        m.add(name, f'link/parts_arm.py:{name}', 'petcf', layers='z', patch=patch)
        m.spring(Cyl('z', at=(0, 0), r=ro, span=(8, 34)), (300, 300, 300), name='guide')
        m.force(Ring('z', at=(0, 0), on=3.0, r=(10.3, 11.9)), (0, 0, -1), case='lock')
        z, a = (37.5, 0.0) if n == 'post' else (58.3 - 37.5, 60.0)
        from fea import Box

        class Lug(Box):
            def mask(self, t):
                r, w = np.hypot(t.c[:, 0], t.c[:, 1]), np.degrees(np.arctan2(t.c[:, 1], t.c[:, 0])) - a
                return (np.abs(t.p[:, :, 2] - z).max(1) < .01) & (r > 7.1) & (r < 8.3) & (np.abs((w + 90) % 180 - 90) < 13.6)
        m.force(Lug(), (0, 0, 1), case='lock')
        return m
    return make


# finer round the stressed places of the coarse models, the rest stays coarse. (x, y, z), radius, size
FINE = {'body_seat': [((26.7, 31.0, 81.7), 10.5, 1.5), ((46.7, 31.0, 78.5), 10.5, 1.8), ((17.0, 29.8, 82.7), 5.5, 1.3)],
        'body_foot': [((36.8, 20.0, 9.0), 8.5, 1.3), ((-36.8, 20.0, 9.0), 8.5, 1.6), ((36.8, -20.0, 9.0), 7.0, 1.5)],
        'body_back': [((-41.5, 11.0, 48.7), 7.5, 1.2), ((-50.0, 14.5, 58.5), 6.5, 1.3), ((40.5, 11.4, 49.5), 7.0, 1.5)],
        'body_rear': [((26.7, -31.5, 81.7), 9.8, 1.4), ((46.7, -31.5, 78.5), 9.8, 1.6), ((-33.4, -30.5, 45.5), 5.0, 1.3)],
        'body_side': [((46.0, 26.5, 68.2), 7.0, 1.05), ((-53.4, 19.3, 61.3), 4.0, 1.2)],
        'inner_shelf': [((8.0, 13.6, 62.4), 4.0, .45), ((8.0, -13.6, 62.4), 4.0, .45), ((6.6, 0.0, 67.5), 5.0, 1.2)],
        'inner_wall': [((6.6, -20.0, 47.0), 7.0, .9), ((-2.0, 10.0, 18.5), 5.5, .8), ((-8.0, 17.0, 27.0), 5.0, .9), ((0.5, -28.0, 5.5), 5.0, 1.0), ((-3.8, -26.7, 0.5), 3.5, .8)],
        'outer_eye': [((5.4, -12.0, 71.0), 6.0, .7), ((5.4, 12.0, 71.0), 6.0, .7), ((6.8, -12.5, 78.0), 3.0, .7), ((6.8, 12.5, 78.0), 3.0, .7), ((3.9, 26.7, 0.6), 4.0, .8), ((3.9, -26.7, 0.6), 4.0, .8)]}
THIRD = {'body_side_third': [((45.8, 23.5, 68.6), 4.0, .6)], 'body_foot_third': [((36.2, 24.0, 5.0), 5.2, .75)], 'body_back_third': [((-41.8, 11.0, 48.0), 4.2, .7)],
         'inner_shelf_third': [((8.2, 13.4, 61.2), 2.8, .24), ((8.2, -13.4, 61.2), 2.8, .24)], 'outer_eye_third': [((5.0, -11.4, 70.5), 3.0, .35)]}          # still finer at the worst places, only to see how much the stress still grows
VERSION = dict.fromkeys(('body', 'inner', 'outer', 'cam'), 5) | {'knuckle': 6}          # raise the number when a model above is changed
_f = lambda k, d: dict(refine=(FINE | THIRD)[k], **d)
_cam = lambda h: [((c[0], D.ROLL_Y, c[1] + D.MZ), 3.5, h) for _, c, _, _ in cam_spots()]
MODELS = {'body': (body, (dict(size=10.0, smallest=3.4, curvature=12, max_dof=255000), dict(size=7.6, smallest=2.5, curvature=12, max_dof=298000))),          # with a smaller curvature the thin bearing rings cut their own surface, and no mesh is found
          'inner': (inner, (dict(size=5.0, smallest=1.5, max_dof=190000), dict(size=3.8, smallest=1.1, max_dof=290000))),
          'outer': (outer, (dict(size=5.0, smallest=1.5, max_dof=150000), dict(size=3.6, smallest=1.1, max_dof=280000))),
          'screwed': (screwed, (dict(size=3.4, smallest=.8, max_dof=250000, refine=[((D.KN_NUT['x'], 0, -1.1), 6.5, 1.1)]), dict(size=2.6, smallest=.6, max_dof=300000, refine=[((D.KN_NUT['x'], 0, -1.1), 6.5, .8)]))),
          'knuckle': (knuckle, (dict(size=3.5, smallest=1.0, max_dof=130000), dict(size=2.4, smallest=.7, max_dof=250000))),
          'cam': (cam, (dict(size=5.0, smallest=1.2, max_dof=220000, refine=_cam(1.7)), dict(size=4.5, smallest=.8, max_dof=290000, refine=_cam(1.25)))),
          'plate': (plate, (dict(size=4.5, smallest=.8, max_dof=130000), dict(size=3.0, smallest=.6, max_dof=280000))),
          'door': (door, (dict(size=4.0, smallest=.9, max_dof=130000), dict(size=2.8, smallest=.6, max_dof=280000)))}
for _n in ('post', 'tube'):
    for _o in (0.0, 1.3):
        MODELS[f'{_n}_{_o:g}'] = (spring_flange(_n, _o), (dict(size=2.2, smallest=.5, max_dof=130000), dict(size=1.5, smallest=.35, max_dof=280000)))
    _z, _a = (37.5, 0.0) if _n == 'post' else (20.8, math.radians(60))
    _r = lambda h: [((_s * 7.3 * math.cos(_a), _s * 7.3 * math.sin(_a), _z), 2.6, h) for _s in (1, -1)]
    MODELS[_n + '_lock'] = (spring_lock(_n), (dict(size=2.2, smallest=.4, max_dof=150000, refine=_r(.5)), dict(size=1.8, smallest=.25, max_dof=290000, refine=_r(.3))))
for _n in (*FINE, *THIRD):
    _k, _b = _n.split('_')[0], _n.endswith('_third')
    MODELS[_n] = (dict(body=body, inner=inner, outer=outer)[_k], 2 * (_f(_n, dict(size=9.0, smallest=.6 if _b else 1.0, curvature=0, max_dof=298000, like='body') if _k == 'body' else dict(size=5.5, smallest=.22 if _b else .35, curvature=5, max_dof=298000)),))
MODELS['body_back_insert'] = (lambda: body(inserts=True), 2 * (dict(MODELS['body_back'][1][1], refine=FINE['body_back'] + [((x, D.YR - 2.0, z), 2.6, .95) for x, z in P.LUGS]),))          # check: motor plate on its brass inserts
FINE_LIKE = {'body_back_insert': 'body_back'}


def half(kind):
    """arm whose pivot pins hold only on the half that is pressed: the glue on the other half has let go"""
    from fea import Box

    def make():
        m = inner() if kind == 'inner' else outer()
        for p in (('Rear Pin',) if kind == 'inner' else ('Front Pin', 'Rear Pin')):
            m.screws('Inner Arm' if kind == 'inner' else 'Outer Arm', p, [Box(z=(None, 0.0)) if kind == 'inner' else Box(z=(0.0, None))])
        return m
    return make


for _n, _y in (('inner', (-26.7,)), ('outer', (26.7, -26.7))):
    _z = -1 if _n == 'inner' else 1
    _p = [((x, y, _z * .5), 4.0, .75) for x in (3.6, -3.6) for y in _y] + [((x, y, _z * 5.5), 2.5, .9) for x in (3.6, -3.6) for y in _y]
    MODELS[_n + '_half'] = (half(_n), 2 * (dict(size=5.5, smallest=.4, curvature=5, max_dof=285000, refine=_p),))


# ================================================================ statics of one finger
KB = 1 / (1 / 20000.0 + 1 / 25000.0)                                   # N/mm: seat of a 695 bearing in plastic, and its balls (Palmgren at 250 N)
SAME = {'f': 1, 'r': -1}
# Bearing 688: 9 balls 2.381 on a circle of 12.2 mm, static rating 710 N (bought_motion.py). It lets the pin tilt freely by its play, about 5.5 mrad to each side (0.3 degrees, for 8 um of radial play),
# then 1 N m tilts it 3.9 mrad more, 2 N m 6.2 mrad: ball load Q = 4.37 M / (9 x 12.2 mm x sin 20 degrees), Palmgren. Our estimate, no maker gives it.
# The printed seat round the bearing turns, too: 4 (about z) to 6 (about x) mrad per N m in the model 'body', we take 5
TILT_FREE, TILT_1NM, TILT_SEAT = float(os.environ.get('OLGA_TILT_FREE', 5.5e-3)), 3.9e-3, 5.0e-3


def tilt_stiffness(w):
    """moment of a 688 bearing in its seat divided by the tilt w (rad) of its pin, N mm per rad"""
    lo, hi = 0.0, 100.0                                                   # N m
    for _ in range(50):
        M = (lo + hi) / 2
        lo, hi = (M, hi) if TILT_FREE + TILT_1NM * M ** (2 / 3) + TILT_SEAT * M < w else (lo, M)
    return 1000 * lo / w


GAP_Y = float(os.environ.get('OLGA_GAP_Y', .1))                         # mm: each arm can slide this far to the front or to the rear before its collar touches a bearing (params.py COLLAR)
SOFT_Y = {'i': .0040, 'o': .0027}                                       # mm per N: a cheek of the shells bends when an arm pushes it along the pins (model 'body', between 2.6 and 4.2 um/N)


def finger(o, F=(0.0, 0.0, 0.0), h=TIP, mesh=1, **k):
    """one_finger with the play of the arms along their pins. A push from the side slides an arm until its collar touches the front (+1) or the rear (-1) bearing, or it floats between them (0). Only one combination fits"""
    if not F[1]:
        return one_finger(o, F, h, mesh, touch=(1, 0), **k)
    s, best = int(np.sign(F[1])), None
    for a, b in ((1, 0), (1, -1), (1, 1), (0, 1), (-1, 1)):
        q = one_finger(o, F, h, mesh, touch=(a * s, b * s), **k)
        bad = max(max(0.0, -c * p) / 100 if c else max(0.0, abs(d) - GAP_Y) for c, p, d in zip((a * s, b * s), q['py'], q['slide']))
        if best is None or bad < best[0]:
            best = bad, q
        if bad < 1e-6:
            break
    return best[1]


def one_finger(o, F=(0.0, 0.0, 0.0), h=TIP, mesh=1, spring=True, stop=0.0, end='closed', side=1, touch=(1, 0)):
    """right finger (side = 1), or the left one (side = -1) seen in a mirror, at the opening o with the force F = (outward, front, up) on the pad, h above the seat. Arms elastic (unit results), knuckle stiff, 695 bearings as springs.
    The two grooves are not mirror images: the cam turns the same way for both, so the push on the left roller has another direction than on the right one.
    stop: the end of the groove presses on the roller with this force. Returns the loads of every part"""
    import calc
    I, Q = basis_('inner', mesh), basis_('outer', mesh)
    F, th = np.array(F, float), D.theta(o)
    u, v = (np.array(q) for q in D.dirs(th))
    n = np.array(calc.groove(min(max(o, -2.5), 139.0), side)['n'], float) * (side, 1)
    n = np.array([n @ u, n @ v]) / np.linalg.norm(n)
    e, w = np.array(lever_end()), 1 if end == 'open' else -1
    t = np.array([n[1], -n[0]])
    r = np.array(D.roller(th)) - (0, D.MZ)
    tw = t[0] * u + t[1] * v
    t = t * np.sign((r[1] * tw[0] - r[0] * tw[1]) * w * side)                       # against the turning direction of the cam
    a, b, ln = D.spring_line(th)
    lean = D.CROWN * a / ln                                                  # the flat flanges roll on the round seats: the push goes from one line of contact to the other
    a = D.CROWN_IN - D.CROWN_OUT - 2 * lean - D.perp(th)
    fs = (D.spring_force(th) if spring else 0.0) * np.array([a, b]) / math.hypot(a, b)
    ey = ['f' if c >= 0 else 'r' for c in touch]
    con = [(k, q, d) for k in 'io' for q in 'fr' for d in 'xz'] + [('i', ey[0], 'y'), ('o', ey[1], 'y')]
    W = lambda d: np.array([u[0], 0, u[1]]) if d == 'x' else np.array([v[0], 0, v[1]]) if d == 'z' else np.array([0, 1.0, 0])
    at = {(k, q): np.array([KP[k][0], SAME[q] * YT, KP[k][1]]) for k in 'io' for q in 'fr'}

    def arms(x):
        L = {'i': {'roll x': x[10] * n[0] + stop * t[0], 'roll z': x[10] * n[1] + stop * t[1], 'spr x': fs[0], 'spr z': fs[1], 'spr m': lean * fs[1], 'tilt x': x[19] * 100, 'tilt z': x[20] * 100},
             'o': {'spr x': -fs[0], 'spr z': -fs[1], 'spr m': lean * fs[1]}}
        for (k, q, d), p in zip(con, x):
            L[k][f'eye {q}{d}'] = L[k].get(f'eye {q}{d}', 0.0) + p
        return L

    def rest(x, kb=0.0):
        L, g = arms(x), []
        m = {'i': I.moves(L['i']), 'o': Q.moves(L['o'])}
        f = {'i': x[11] / 1000, 'o': x[12] / 1000}
        U, T = x[13:16] / 1000, x[16:19] / 1e6
        eq = np.concatenate([F, np.cross((0, 0, h), F)])
        for (k, q, d), p in zip(con, x):
            c = touch['io'.index(k)]
            if d == 'y' and not c:                                              # floats in its play along the pins
                g.append(p)
            else:
                g.append((W(d) @ (U + np.cross(T, at[k, q])) - m[k][f'eye {q}{d}'] - (f[k] * D.R if d == 'x' else 0) - (c * GAP_Y * bool(F[1]) if d == 'y' else 0) - (p * SOFT_Y[k] if d == 'y' else 0) - p / KB) * 1000)
            eq -= np.concatenate([p * W(d), np.cross(at[k, q], p * W(d))])
        g.append((m['i']['roll x'] * n[0] + m['i']['roll z'] * n[1] + f['i'] * (e[1] * n[0] - e[0] * n[1]) + x[10] / KB) * 1000)
        for k, (sx, sz) in (('i', (D.CROWN_IN, D.SPR_IN[1])), ('o', (D.CROWN_OUT, D.SPR_OUT[1]))):
            q = L[k]
            g.append((D.R * (q.get('eye fx', 0) + q.get('eye rx', 0)) + e[1] * q.get('roll x', 0) - e[0] * q.get('roll z', 0) + sz * q['spr x'] - sx * q['spr z'] + q['spr m']) / 10)
        g += [m['i']['tilt ' + d] * kb / 100 + x[19 + j] for j, d in enumerate('xz')]                 # the bearing pushes against the tilt
        return np.concatenate([g, eq[:3], eq[3:] / 10])
    g0 = [rest(np.zeros(21), k) for k in (0.0, 1e5)]
    A = [np.array([rest(c, k) - g for c in np.eye(21)]).T for k, g in zip((0.0, 1e5), g0)]
    lo, hi = 0.0, 1e8                                                     # the stiffness at which bearing and arm agree
    for _ in range(60):
        k = (lo + hi) / 2 if hi < 1 else math.sqrt(max(lo, 1.0) * hi)
        q = k / 1e5
        x = np.linalg.solve(A[0] + q * (A[1] - A[0]), -(g0[0] + q * (g0[1] - g0[0])))
        L = arms(x)['i']
        w = I.moves(L)
        w = math.hypot(w['tilt x'], w['tilt z'])
        lo, hi = (k, hi) if tilt_stiffness(w) > k else (lo, k)
    L = arms(x)
    m = {'i': I.moves(L['i']), 'o': Q.moves(L['o'])}
    slide = [(x[13:16] / 1000 + np.cross(x[16:19] / 1e6, at[k, q]))[1] - m[k][f'eye {q}y'] for k, q in zip('io', ey)]                    # with the bending of the cheek
    piv = {}
    for k, B in (('A', (I, L['i'])), ('B', (Q, L['o']))):
        for s, q in zip(B[0].info['sup'][:2], 'fr'):
            f = -sum(c * s['F'][B[0].ix[j]] for j, c in B[1].items())
            piv[k + q] = np.array([f[0] * u[0] + f[2] * v[0], f[1], f[0] * u[1] + f[2] * v[1]])
        if piv[k + 'f'][1] < 0:                                                   # a push to the rear goes into the rear bearing
            piv[k + 'r'][1], piv[k + 'f'][1] = piv[k + 'f'][1], 0.0
    b = -np.array([L['i']['tilt x'], L['i']['tilt z']]) / 1000                     # moment of the pin on the front bearing of the inner arm, N m
    piv['m'] = np.array([b[0] * u[0] + b[1] * v[0], b[0] * u[1] + b[1] * v[1]])
    fr = np.array([L['i']['roll x'], L['i']['roll z']])
    K = {f'F{d}': F[i] for i, d in enumerate('xyz')} | {f'M{d}': c / 100 for d, c in zip('xyz', np.cross((0, 0, h), F))}
    for (k, q, d), p in zip(con, x):
        for j, c in zip('xyz', W(d)):
            K[f'{k}{q}{j}'] = K.get(f'{k}{q}{j}', 0.0) - c * p
    pad = x[13:16] / 1000 + np.cross(x[16:19] / 1e6, (0, 0, h))
    return dict(i=L['i'], o=L['o'], k=K, piv=piv, cam=-(fr[0] * u + fr[1] * v), roller=float(np.hypot(*fr)), at=np.array(D.roller(th)), pad=pad, twist=x[16:19] / 1e6, N=x[10], n=x[10] * (n[0] * u + n[1] * v), t=stop * (t[0] * u + t[1] * v), open=o, end=end, tilt=w, M688=float(np.hypot(*b)), py=x[8:10], slide=slide, touch=touch)


def hand(o, right, left, hr=TIP, hl=TIP, mesh=1, **k):
    """loads of the body from both fingers"""
    R, L = finger(o, right, hr, mesh, side=1, **k), finger(o, left, hl, mesh, side=-1, **k)
    B = {}
    for s, q in ((1, R), (-1, L)):
        B[f'Af{s:+d}mx'], B[f'Af{s:+d}mz'] = q['piv']['m'] * (1, s)
        for a, f in q['piv'].items():
            for d, c in zip('xyz', f if a != 'm' else ()):
                B[f'{a}{s:+d}{d}'] = c * (s if d == 'x' else 1)
        c, r = q['cam'] * (s, 1), q['at'] * (s, 1) - (0, D.MZ)
        for n, val in (('Mx', c[0]), ('Mz', c[1]), ('MT', (r[1] * c[0] - r[0] * c[1]) / 1000)):
            B[n] = B.get(n, 0.0) + val
    return dict(right=R, left=L, body=B)


def presses(B, load):
    """adds the forces of the robot plate under the foot and between the two shells: they push only"""
    c = [k for k in B.cases if k.startswith(('foot', 'seam'))]
    i = [B.ix[k] for k in c]
    C = B.cc[np.ix_(i, i)] + np.diag([1 / 60000.0] * len(i))                    # 60 kN/mm: skin of the plastic under one patch
    C = (C + C.T) / 2
    w = np.array([B.moves(load)[k] for k in c])
    p = np.zeros(len(i))
    for _ in range(4000):
        old = p.copy()
        for j in range(len(i)):
            p[j] = max(0.0, p[j] - (w[j] + C[j] @ p) / C[j, j])
        if np.abs(p - old).max() < 1e-4:
            break
    return load | {k: v for k, v in zip(c, p) if v > 0}


# ================================================================ stress of a part
def region(name, B):
    """nodes of a model that count: the fine places of the fine models, and everything else of the coarse one"""
    if hasattr(B, 'reg'):
        return B.reg
    X, base = B.X[B.rn], name.split('_')[0]
    ball = lambda p, r: np.linalg.norm(X - np.asarray(p), axis=1) < .85 * r
    if FINE_LIKE.get(name, name) in FINE:
        B.reg = np.any([ball(p, r) for p, r, _ in FINE[FINE_LIKE.get(name, name)]], axis=0)
    else:
        B.reg = np.ones(len(X), bool)
        for k, v in FINE.items():
            if k.split('_')[0] == base:
                for p, r, _ in v:
                    for m in ((1, -1) if base == 'body' else (1,)):
                        B.reg &= ~ball(np.multiply(p, (m, 1, 1)), r)
    return B.reg


SKIN, SKIN_NAME = D.PIN_D / 2 + 1.0, ', skin on its glued pins'                    # the first 1 mm of plastic round a pin: the glue pulls at its sides, see pins()


def stress(B, load, kind='short', edge=EDGE, where=None, key=None):
    """{(part, kind of stress): result}: highest stress in the free material, the same beside edges, joints and supports, allowed stress"""
    if key:                                                              # the same nodes as before
        kk, S6 = B.part_s(key, where)
        f = np.array([load.get(c, 0.0) for c in B.cases], np.float32)
        s = np.zeros((len(B.rn), 6))
        s[kk] = np.tensordot(f, S6, 1)
    else:
        s = B.mix('s', load)
    free, deep = ((B.far[:, 0] > e) & (B.far[:, 1] > e) for e in (edge, 2.0))
    out = {}
    places = []
    for b, name in enumerate(B.names):
        if name.startswith('Ring') or name == 'Motor':
            continue
        on = (B.rb == b) & (True if where is None else where)
        if name in ('Inner Arm', 'Outer Arm'):
            if not hasattr(B, 'skin'):
                B.skin = np.hypot(B.X[B.rn][:, 0], B.X[B.rn][:, 2]) < SKIN
            places += [(b, name, np.flatnonzero(on & ~B.skin)), (b, name + SKIN_NAME, np.flatnonzero(on & B.skin))]
        else:
            places.append((b, name, np.flatnonzero(on)))
    for b, name, k in places:
        if not len(k):
            continue
        for w, v in judge(B.info['mats'][b], s[k], kind).items():
            z = dict(allowed=v[1], yields=v[2])
            for zone, on in (('free', free[k]), ('edge', ~free[k]), ('deep', deep[k])):
                if on.any():
                    j = np.flatnonzero(on)[np.argmax(v[0][on])]
                    z[zone] = (float(v[0][j]), [round(float(c), 1) for c in B.X[B.rn[k[j]]]])
            out[name, w] = z
    return out


def judge(mt, s, kind):
    """{name: (stress at every point, allowed, yield)}"""
    from materials import von_mises
    if not mt.printed:
        a = mt.d['allow'] if kind != 'accident' else mt.yield_
        return {'von Mises': (von_mises(s), a, mt.yield_)}
    q, lim = mt.judge(s), LIMITS[kind]
    return {'along': (q['along layers'] * mt.along, lim[0], LIMITS['accident'][0]), 'across': (q['across layers'] * mt.across, lim[1], LIMITS['accident'][1])}


# ================================================================ load cases of the hand
def _cases():
    """{name: (text, limits, [(opening, right pad, left pad, height above the seat, options)])}. The worst line counts"""
    O = OPEN
    both = lambda q: q + [(o, l, r, h, k) for o, r, l, h, k in q]                       # the same on the other finger: the two grooves are different
    c = {}
    c['grip_100N'] = ('grip 100 N at both fingers, middle of the pad or fingertip', 'short', [(o, (100, 0, 0), (100, 0, 0), h, {}) for o in O for h in (31.0, TIP)])
    c['grip_70N_held'] = ('grip 70 N at both fingers for hours', 'held', [(o, (70, 0, 0), (70, 0, 0), h, {}) for o in O for h in (31.0, TIP)])
    c['springs_held'] = ('only the springs, all the time', 'held', [(o, (0, 0, 0), (0, 0, 0), TIP, {}) for o in WIDE])
    c['one_finger_100N'] = ('100 N at the tip of one finger, the other one touches nothing', 'short', both([(o, (100, 0, 0), (0, 0, 0), TIP, {}) for o in O]))
    side = lambda f, h=TIP: both([(o, q, (0, 0, 0), h, {}) for o in WIDE for q in ((0, f, 0), (0, -f, 0), (0, 0, f), (0, 0, -f))])
    c['side_50N'] = ('50 N at one fingertip across the grip: front, rear, up, down', 'short', side(50))
    c['side_100N'] = ('100 N at one fingertip across the grip: front, rear, up, down (accident)', 'accident', side(100))
    c['grip_70N_side_50N'] = ('grip 70 N and 50 N across at one fingertip together', 'short', both([(o, (70, y, z), (70, 0, 0), TIP, {}) for o in O for y, z in ((50, 0), (-50, 0), (0, 50), (0, -50))]))
    c['table_100N'] = ('100 N presses the hand onto the table, on both tips or on one', 'short', [(o, (0, 0, -a), (0, 0, -b), 62.0, {}) for o in WIDE for a, b in ((50, 50), (100, 0), (0, 100))])
    c['stop_slow'] = ('against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller', 'short', [(0.0, (0, 0, 0), (0, 0, 0), TIP, dict(stop=82.0, end='closed')), (139.9, (0, 0, 0), (0, 0, 0), TIP, dict(stop=74.0, end='open'))])
    c['stop_fast'] = ('full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident)', 'accident', [(0.0, (0, 0, 0), (0, 0, 0), TIP, dict(stop=447.0, end='closed')), (139.9, (0, 0, 0), (0, 0, 0), TIP, dict(stop=422.0, end='open'))])
    c['motor_7Nm'] = ('7 N m of the motor against the end of the groove (accident)', 'accident', [(0.0, (0, 0, 0), (0, 0, 0), TIP, dict(stop=97.0, end='closed')), (139.9, (0, 0, 0), (0, 0, 0), TIP, dict(stop=324.0, end='open'))])
    c['one_finger_cap'] = ('one finger alone gets all that the torque limit allows: 500 N at its roller (accident)', 'accident', both([(o, 'cap', (0, 0, 0), TIP, {}) for o in O]))
    c['finger80_grip_100N'] = ('hard finger 80: grip 100 N at both fingertips', 'short', [(o, (100, 0, 0), (100, 0, 0), TIP80, {}) for o in O])
    c['finger80_grip_70N_held'] = ('hard finger 80: grip 70 N at both fingertips for hours', 'held', [(o, (70, 0, 0), (70, 0, 0), TIP80, {}) for o in O])
    c['finger80_one_finger_100N'] = ('hard finger 80: 100 N at the tip of one finger', 'short', both([(o, (100, 0, 0), (0, 0, 0), TIP80, {}) for o in O]))
    c['finger80_side_50N'] = ('hard finger 80: 50 N at one fingertip across the grip', 'short', side(50, TIP80))
    c['finger80_side_100N'] = ('hard finger 80: 100 N at one fingertip across the grip (accident)', 'accident', side(100, TIP80))
    return c


CASES = _cases()
GROUP = {'Strip front right': 'Foot Strip', 'Strip front left': 'Foot Strip', 'Strip rear right': 'Foot Strip', 'Strip rear left': 'Foot Strip', 'Sleeve 1': 'Sleeves', 'Sleeve 2': 'Sleeves', 'Sleeve 3': 'Sleeves', 'Front Pin': 'Pins', 'Rear Pin': 'Pins', 'Roller Pin': 'Pins', 'Pin i': 'Pins', 'Pin o': 'Pins'}


def lines(name, mesh, B=None):
    """every load line of a case with the loads of all parts"""
    for o, r, l, h, k in CASES[name][2]:
        if 'cap' in (r, l):
            s = 1 if r == 'cap' else -1
            a, b = (finger(o, (f, 0, 0), h, side=s)['N'] for f in (0.0, 100.0))
            f = (round((500.0 * np.sign(b - a) - a) / (b - a) * 100, 1), 0, 0)
            r, l = (f, l) if s > 0 else (r, f)
        q = hand(o, r, l, h, h, mesh, **k)
        q['o'], q['F'], q['L'], q['h'] = o, r, l, h
        q['body'] = presses(basis_('body', mesh), q['body'])
        yield q


_B = {}


def basis_(n, mesh):
    if (n, mesh) not in _B:
        _B[n, mesh] = basis(n, mesh)
    return _B[n, mesh]


def swap(load):
    """the same loads with right and left changed (body)"""
    out = {}
    for k, v in load.items():
        if k[1:2] in 'fr' and k[2:4] in ('+1', '-1'):
            out[k[:2] + ('-1' if k[2] == '+' else '+1') + k[4:]] = v * (-1 if k[4:] in ('x', 'mz') else 1)
        elif k in ('Mx', 'MT'):
            out[k] = -v
        elif k == 'Mz':
            out[k] = v
    return out


def plate_load(q, B):
    """what the body does to the robot plate"""
    out = {}
    for s in B.info['sup']:
        if s['name'].startswith('M4'):
            F = -sum(c * s['F'][B.ix[k]] for k, c in q.items())
            out |= {f'{s["name"]} {d}': c for d, c in zip('xyz', F)}
    return out | {k: v for k, v in q.items() if k.startswith('foot')}


def cam_load(q):
    """both rollers on the cam"""
    out, spots = {}, {k: d for k, _, d, _ in cam_spots()}
    for s, f in ((1, q['right']), (-1, q['left'])):
        o = min((a for a, _ in CAM_AT), key=lambda a: abs(a - f['open']))
        w, c = -np.array(f['n']) * (s, 1), math.radians(D.phi(f['open']))
        g = np.array([w[0] * math.cos(c) - w[1] * math.sin(c), w[0] * math.sin(c) + w[1] * math.cos(c)])
        side = 'right' if s > 0 else 'left'
        d = g @ spots[f'o{o:g} {side} outer wall']
        out[f'o{o:g} {side} ' + ('outer wall' if d > 0 else 'inner wall')] = abs(d)
        if np.hypot(*f['t']):
            out[f'end {f["end"]} {side}'] = float(np.hypot(*f['t']))
    return out


HAND = ('body', 'body_seat', 'body_foot', 'body_back', 'body_rear', 'body_side', 'inner', 'inner_shelf', 'inner_wall', 'outer', 'outer_eye', 'knuckle', 'plate', 'cam')
JUDGED = {'along', 'across', 'von Mises'}                                    # judged 2 mm away from sharp edges, corners and joints. The value 1 mm away is in the files, too
COARSER = lambda n: (n.split('_')[0], 1) if n in FINE else (n, 0)


def hand_loads(n, q, B1):
    """the loads of model n for one load line, a list because right and left are different"""
    k = n.split('_')[0]
    if k == 'body':
        out = [(q['body'], 'both')]
        return out + [(presses(B1, swap(q['body'])), 'both, seen in a mirror')] if n in FINE else out
    if k == 'plate':
        return [(plate_load(q['body'], B1), 'both')]
    if k == 'cam':
        return [(cam_load(q), 'both')]
    return [(q[s][k[0]], s) for s in ('right', 'left')]


def hand_case(name, models=HAND):
    """rows of a load case: for every part and kind of stress the worst line"""
    best, kind, B1 = {}, CASES[name][1], basis_('body', 1)
    for q in lines(name, 1):
        for n in models:
            B = basis_(n, 1)
            for load, side in hand_loads(n, q, B1):
                for (part, w), v in stress(B, load, kind, where=region(n, B), key='region').items():
                    key = GROUP.get(part, part), w
                    e = best.setdefault(key, dict(allowed=v['allowed'], yields=v['yields']))
                    for z in ('free', 'edge', 'deep'):
                        if z in v and v[z][0] > e.get(z, (0,))[0]:
                            e[z] = (*v[z], q['o'], [*q['F'], *q['L']], q['h'], n, load, part, side)
    rows = []
    for (part, w), e in best.items():
        z = 'deep' if w in JUDGED and 'deep' in e else 'free'
        f = e.get(z) or e['edge']
        n, load, body = f[5], f[6], f[7]
        cn, cm = COARSER(n)
        C = basis_(cn, cm)
        if n in FINE:                                                        # the same place in the coarser mesh
            X = C.X[C.rn]
            at = np.any([np.linalg.norm(X - np.asarray(p), axis=1) < .85 * r for p, r, _ in FINE[n]], axis=0)
        else:
            at = region(cn, C)
        old = stress(C, load, kind, where=at).get((body, w), {}).get(z, (0,))[0]
        rows.append(row(name, CASES[name][0], part, w, e, kind, old, moves=None))
    return rows


def row(case, text, part, what, e, kind, old=None, moves=None, model=None, hand=False):
    f, g, d = e.get('free'), e.get('edge'), e.get('deep')
    v = (d if what in JUDGED else None) or f or g
    word = ''
    if g and f:
        word = 'below the limit' if g[0] <= e['allowed'] else 'sharp corner or joint: grows with a finer mesh, no true value' if g[0] > 1.3 * f[0] else 'real, about the same as beside it'
    B = basis_(v[5], 1) if len(v) > 5 and not model else None
    return dict(case=case, load=text, part=part, kind_of_stress={'along': 'along the layers', 'across': 'across the layers'}.get(what, what), limits=kind, opening_mm=v[2] if len(v) > 2 else None,
                push_N=list(v[3]) if len(v) > 3 and v[3] is not None else None, height_mm=v[4] if len(v) > 4 else None, model=model or v[5], stress_MPa=round(v[0], 2), at=v[1],
                one_mm_from_edges_MPa=round(f[0], 2) if f else None, one_mm_at=f[1] if f else None, two_mm_from_edges_MPa=round(d[0], 2) if d else None, edge_MPa=round(g[0], 2) if g else None, edge_at=g[1] if g else None, edge_word=word,
                allowed_MPa=e['allowed'], margin=round(e['allowed'] / max(v[0], 1e-6), 2), margin_one_mm=round(e['allowed'] / max((f or v)[0], 1e-6), 2), yield_MPa=e['yields'],
                margin_to_yield=round(e['yields'] / max(v[0], 1e-6), 2), other_mesh_percent=round((v[0] / old - 1) * 100, 1) if old else None, fingertip_moves_mm=moves,
                unknowns=B.info['unknowns'] if B else None)


# ================================================================ parts with their own model
def part_case(name, model, load, kind, text, note=None):
    """rows of one part from its own model"""
    out = []
    for (part, w), v in stress(basis_(model, 1), load, kind).items():
        old = stress(basis_(model, 0), load, kind).get((part, w), {}).get('deep' if w in JUDGED and 'deep' in v else 'free', (0,))[0]
        e = dict(allowed=v['allowed'], yields=v['yields'], **{z: (*v[z], None, None, None, model) for z in ('free', 'edge', 'deep') if z in v})
        out.append(row(name, text, part, w, e, kind, old))
    return out


def spring_parts():
    lock = D.SPR['k'] * (D.SPR['free'] - (58.3 - D.CAPS))
    top, r = D.spring_force(D.TH_O), []
    for n in ('post', 'tube'):
        for off in ('0', '1.3'):
            r += part_case('spring_work', f'{n}_{off}', {'coil': top}, 'held', f'spring at work, {top:.0f} N for ever, line of contact {off} mm off the middle')
        r += part_case('spring_lock', n + '_lock', {'lock': lock}, 'short', f'spring locked short for the assembly, {lock:.0f} N on the two lugs')
    return r


def rear_door():
    return part_case('rear_door', 'door', {'middle': 50.0}, 'short', 'thumb presses 50 N on the middle of the door, only screws and tongue hold') + part_case('rear_door', 'door', {'bottom': 50.0}, 'short', 'thumb presses 50 N on the lower edge of the door') \
        + part_case('rear_door', 'door', {'middle': -20.0}, 'held', 'a cable pulls 20 N on the door')


def knuckle_screw():
    r = part_case('knuckle_screw', 'screwed', {'bolt': 550.0}, 'held', 'M5 of the finger at 0.55 N m, 550 N for ever')
    return [q for q in r if not q['part'].startswith('Foot')]            # the finger is judged as a whole in fingers(), 2 mm away from its washer


def fingers():
    """hard fingers 62 and 80 with dev/simulation/finray/hard_final.py, smaller mesh"""
    f = os.path.join(CACHE, f'fingers_{stamp("fingers", 1)}.json')
    if not os.path.exists(f):
        sys.path.insert(0, os.path.join(ROOT, 'dev', 'simulation', 'finray'))
        import hard_final as H
        out = []
        for L in (62, 80):
            r = H.run(L, 'new', max_dof=170000)
            for c, q in r.data['cases'].items():
                for w, z in q['used'].items():
                    a = max(z['free'], key=lambda e: e['MPa'])
                    b = max(z['corner'] + z['support'], key=lambda e: e['MPa'], default=None)
                    out.append(dict(L=L, case=c, w=w.split()[0], free=(a['MPa'], a['at']), edge=(b['MPa'], b['at']) if b else None, moves=q['stiffness']['remote load']['moves_mm'], change=q['verdict'].get('mesh_change_percent')))
        json.dump(out, open(f, 'w'))
    rows = []
    for q in json.load(open(f)):
        side = q['case'].startswith('side')
        for case, text, kind, k in ((('side_50N', '50 N from the side', 'short', 1.0), ('side_100N', '100 N from the side (accident)', 'accident', 2.0)) if side else
                                    (('grip_100N', 'grip 100 N, 5 mm below the tip', 'short', 1.0), ('one_finger_100N', '100 N at the tip of one finger', 'short', 1.0), ('grip_70N_held', 'grip 70 N for hours, 5 mm below the tip', 'held', .7), ('one_finger_cap', 'one finger alone, 207 N at the tip (accident)', 'accident', 2.07))):
            a, y = LIMITS[kind][q['w'] == 'across'], LIMITS['accident'][q['w'] == 'across']
            e = dict(allowed=a, yields=y, free=(q['free'][0] * k, q['free'][1]))
            if q['edge']:
                e['edge'] = (q['edge'][0] * k, q['edge'][1])
            case = 'finger80_' + case if q['L'] == 80 and 'finger80_' + case in CASES else case
            w = row(case, text, f'Hard Finger {q["L"]}', q['w'], e, kind, None, round(q['moves'] * k, 3), 'finray/hard_final.py')
            w['other_mesh_percent'] = q['change']
            rows.append(w)
    return rows


# ================================================================ screws, inserts and pins by formula
def by_hand():
    """rows from formulas with the largest forces of the finite element runs"""
    B, rows = basis_('body', 1), []
    M = {}
    for c in CASES:
        for q in lines(c, 1):
            b, F = q['body'], {}
            for s in B.info['sup']:
                F[s['name']] = sum(v * s['F'][B.ix[k]] for k, v in b.items())
            side = max(np.linalg.norm(v[1:]) for v in F.values())
            top = np.sum(list(F.values()), 0)
            arm = np.sum([np.cross((s['at'] - np.array([0, 0, 3.7])), F[s['name']]) for s in B.info['sup']], 0) + np.sum([np.cross([sum(LEDGE[int(k[4:])][0]) / 2, sum(LEDGE[int(k[4:])][1]) / 2, 4.3], [0, 0, v]) for k, v in b.items() if k.startswith('foot')] or [np.zeros(3)], 0)
            m6 = np.hypot(arm[0], arm[1]) / (2 * 35.36) * 1.2 + abs(top[2]) / 4
            f, m, at = np.zeros(3), np.zeros(3), np.array([0, P.Y0, 64.6])                                  # everything that acts on the front shell, about the middle between the two shoulder screws
            for k, v in b.items():
                if k[1:2] == 'f' and k[2:4] in ('+1', '-1'):
                    s, piv = int(k[2:4]), D.A if k[0] == 'A' else D.B
                    if k[4] == 'm':
                        m = m + 1000 * v * np.eye(3)['xyz'.index(k[5])]
                        continue
                    e = v * np.eye(3)['xyz'.index(k[4])]
                    p = np.array([s * piv[0], D.BRG_F, piv[1]])
                elif k.startswith('seam'):
                    s, z = SEAM[int(k[4:])]
                    e, p = np.array([0, v, 0]), np.array([s * 45.0, P.Y0, sum(z) / 2])
                elif k.startswith('foot') and LEDGE[int(k[4:])][1][0] >= 0:
                    x, y = LEDGE[int(k[4:])]
                    e, p = np.array([0, 0, v]), np.array([sum(x) / 2, sum(y) / 2, 8.0])
                else:
                    continue
                f, m = f + e, m + np.cross(p - at, e)
            for s in B.info['sup']:
                if 'front' in s['name'] and s['name'].startswith('M4'):
                    f, m = f + F[s['name']], m + np.cross(s['at'] - at, F[s['name']])
            pull = abs(f[1]) / 2 + abs(m[2]) / (2 * 49.4)                                                 # shoulder screw: along y
            r = np.array([b.get('Mx', 0), 0, b.get('Mz', 0)])
            tilt = np.linalg.norm(r) * (D.ROLL_Y - D.YR) / 55.0                                              # lugs of the motor plate: the cam pushes 8.8 in front of them
            lug = np.linalg.norm(r) / 3 + abs(b.get('MT', 0)) * 1000 / (3 * 38.0)
            ring_ = abs(b.get('MT', 0)) * 1000 / (3 * 23.75) + np.linalg.norm(r) / 3
            ball = max(4.37 * q[s]['M688'] / (9 * .0122 * math.sin(math.radians(20))) + 5 / 9 * np.linalg.norm(q[s]['piv']['Af']) for s in ('right', 'left'))
            x = dict(m6=m6, side=side, pull=pull, tilt=tilt, lug=lug, ring=ring_, T=abs(b.get('MT', 0)), ball=ball, M688=max(q[s]['M688'] for s in ('right', 'left')))
            for k, v in x.items():
                M.setdefault(c, {})[k] = max(M.get(c, {}).get(k, 0), v)

    def add(case, part, what, val, allowed, kind, yields, how):
        rows.append(dict(case=case, load=CASES[case][0] if case in CASES else case, part=part, kind_of_stress=what, limits=kind, opening_mm=None, push_N=None, height_mm=None, model='formula: ' + how, stress_MPa=round(val, 2), at=None, one_mm_from_edges_MPa=None, one_mm_at=None, two_mm_from_edges_MPa=None, edge_MPa=None,
                         edge_at=None, edge_word='', allowed_MPa=allowed, margin=round(allowed / val, 2), margin_one_mm=round(allowed / val, 2), yield_MPa=yields, margin_to_yield=round(yields / val, 2), other_mesh_percent=None, fingertip_moves_mm=None, unknowns=None))
    ga = (S.STRIP['l'] - 1) * S.STRIP['h'] - math.pi / 4 * 4.8 ** 2
    for c, v in M.items():
        k = CASES[c][1]
        t = 1 if k != 'accident' else 2
        add(c, 'M4 x 10 at the side of the foot', 'shear', v['side'] / 8.78, 180.0 * t / 1, k, 360.0, 'force / core area 8.78 mm2, steel 8.8')
        add(c, 'Glue of a Foot Strip', 'shear', v['side'] / ga * (1 + 6 * 1.6 / S.STRIP['h']), 5.0 if t == 1 else 10.0, k, 10.0, f'force / glue area {ga:.0f} mm2, force 1.6 in front of the glue')
        add(c, 'M3 insert, front post at the shoulder', 'pull, N', max(v['pull'], .1), 250.0 * t, k, 500.0, 'balance of the front shell, two screws')
        add(c, 'M3 insert, motor plate in the back shell', 'pull, N', max(v['tilt'], .1), 250.0 * t, k, 500.0, 'cam force x 8.8 mm / 55 mm')
        add(c, 'M3 insert, motor plate in the back shell', 'bearing pressure', v['lug'] / (4.0 * 4.0), LIMITS[k][0], k, 40.0, 'shear of one screw / (diameter 4.0 x length 4.0)')
        add(c, 'M2.5 x 8 in the motor ring', 'shear', v['ring'] / 3.39, 180.0 * t, k, 360.0, 'as if nothing is held by friction')
        add(c, 'M4 x 10 at the side of the foot', 'bending', 420.0 / 250 * v['side'], 600.0 if t == 1 else 940.0, k, 940.0, 'finite elements of the designers, 420 MPa at 250 N, in proportion. Class 10.9')
        add(c, 'M6 x 10 of the Robot Plate', 'pull', v['m6'] / 20.1, 300.0 if t == 1 else 640.0, k, 640.0, 'moment / (2 x 35.4 mm) x 1.2 / 20.1 mm2. The preload of about 4200 N keeps the joint closed')
        add(c, 'Bearing 688, front pivot of the inner arm', 'load of one ball, N', v['ball'], 394.0 * t, k, 788.0, '4.37 x tilting moment / (9 balls x 12.2 mm x sin 20 degrees) + 5 x force / 9. 394 N = static rating of 710 N')
        if v['T'] > .5:
            add(c, 'Friction under the motor plate', 'torque, N m', v['T'], 5.3, k, 5.3, '3 screws x 500 N x 0.15 x 23.75 mm; more than that slips until the screws touch their holes')
    lo, hi, d = D.spring_force(D.TH_C), D.spring_force(D.TH_O), D.SPR['wire']
    c = (D.SPR['od'] - d) / d
    tau = ((4 * c - 1) / (4 * c - 4) + .615 / c) * 8 * hi * (D.SPR['od'] - d) / (math.pi * d ** 3)
    tight = lambda T, dia: T * 1000 / (.2 * dia)
    a = math.pi * 2.5 * (1.6 - .45) * .75
    add('screws_tight', 'M2.5 x 8 in the motor ring, 0.25 N m', 'shear of the thread', tight(.25, 2.5) / a, 75.0, 'held', 160.0, 'pull of the screw / thread area of 1.6 mm less one broken turn, counted like 6061')
    add('screws_tight', 'Lever Cover under its M2.5 head, 0.1 N m', 'pressure', tight(.1, 2.5) / (math.pi / 4 * (5.7 ** 2 - 2.8 ** 2)), 10.0, 'held', 40.0, 'pull of the screw / ring 5.7 to 2.8')
    add('screws_tight', 'Flange nut M5 in the knuckle, 0.55 N m', 'pressure', tight(.55, 5.0) / (math.pi / 4 * (10.4 ** 2 - D.KN_NUT['screw'] ** 2)), 10.0, 'held', 40.0, 'pull of the screw / flat ring 10.4 to 5.6')
    add('screws_tight', 'M3 insert with 0.4 N m', 'pull, N', tight(.4, 3.0), 250.0, 'held', 500.0, 'torque / (0.2 x 3). Counts only when the insert is melted in deeper than the face, else the metal part rests on the insert')
    add('screws_tight', 'M3 insert with 0.2 N m (front posts)', 'pull, N', tight(.2, 3.0), 250.0, 'held', 500.0, 'torque / (0.2 x 3)')
    add('springs_held', 'Spring 9657K517', 'shear', tau, round(.45 * 2211 / d ** .145), 'held', round(.67 * 2211 / d ** .145), 'wire shear with the Wahl factor')
    return rows, M


# ================================================================ how far the fingertip gives
def give(o, F, both, h=TIP, side=1):
    """movement of the fingertip in the direction of the force F (N, right finger, or the left one with side = -1), the springs alone count as zero. {part: mm}"""
    z, f = np.zeros(3), np.array(F, float)
    a, b = hand(o, *((f, f) if both else (f, z) if side > 0 else (z, f)), h, h), hand(o, z, z, h, h)
    k_ = 'right' if side > 0 else 'left'
    n = np.linalg.norm(f)
    u = f / n
    d = {'arms, lever, tip bearings': (a[k_]['pad'] - b[k_]['pad']) @ u}
    B, K = basis_('body', 1), basis_('knuckle', 1)
    p, q = presses(B, a['body']), presses(B, b['body'])
    e = {k: p.get(k, 0) - q.get(k, 0) for k in {*p, *q}}
    d['shells, motor plate, foot'] = sum(v * B.moves(e)[k] for k, v in e.items() if not k.startswith(('foot', 'seam')) and k[4:5] not in ('m', 'y')) / n / (2 if both else 1)
    e = {k: a[k_]['k'][k] - b[k_]['k'].get(k, 0) for k in a[k_]['k']}
    m = K.moves(e)
    d['knuckle'] = sum(v * m[k] for k, v in e.items()) / n
    d['finger'] = n * ((abs(u[0]) * .00155 + abs(u[1]) * .00102) if h < 62 else (abs(u[0]) * GIVE80[0] + abs(u[1]) * GIVE80[1]))                                 # finray/hard_final.py
    ball = lambda Q: 4.4e-4 * ((5 * max(Q, 1e-9) / 9) ** 2 / 2.381) ** (1 / 3)                    # Palmgren, 688
    d['ball bearings 688'] = sum(ball(np.hypot(v[0], v[2])) * np.hypot(*(a[k_]['piv'][k] - b[k_]['piv'][k])[[0, 2]]) for k, v in a[k_]['piv'].items() if k != 'm') / n
    return d


def moves(case):
    """largest movement of the fingertip of a load case, mm"""
    out = 0.0
    for o, r, l, h, k in CASES[case][2]:
        if 'cap' in (r, l) or k:
            continue
        for a, b, s in ((r, l, 1), (l, r, -1)):
            if np.linalg.norm(a) > np.linalg.norm(b) or a == b != (0, 0, 0):
                out = max(out, sum(give(o, a, a == b, h, s).values()))
    return round(out * (2 if CASES[case][1] == 'held' else 1), 2) if out else None                 # held: PET-CF counts with half its stiffness


LIMIT_OPEN = (0.0, 35.0, 70.0, 100.0, 134.0, 139.9)
STEPS = {'short': (0.0, 25.0, 50.0, 75.0, 100.0, 140.0, 190.0), 'held': (0.0, 35.0, 70.0, 100.0, 130.0), 'accident': (0.0, 100.0, 150.0, 200.0, 260.0, 330.0)}


def largest(o, unit, lim, twice=False, h=TIP):
    """largest push at opening o in the direction unit (right finger, and the same on the left one) until the first place reaches the limits lim (short, held, accident = yield): {'deep' or 'free': [(N, part, stress, place), ...]}.
    deep = judged 2 mm away from sharp edges, free = 1 mm. Several loads, a straight line between them"""
    B1, val = basis_('body', 1), {}
    for f in STEPS[lim]:
        a = tuple(f * c for c in unit)
        for r, l in ((a, a),) if twice else ((a, (0, 0, 0)), ((0, 0, 0), a)):
            q = hand(o, r, l, h, h)
            q['body'] = presses(B1, q['body'])
            for n in HAND:
                B = basis_(n, 1)
                for load, _ in hand_loads(n, q, B1):
                    for (part, w), v in stress(B, load, lim, where=region(n, B), key='region').items():
                        for z in ('deep', 'free'):
                            y = v.get(z if w in JUDGED else 'free') or v.get('free')
                            if y:
                                e = val.setdefault((z, GROUP.get(part, part), w), {})
                                if y[0] / v['allowed'] > e.get(f, (0,))[0]:
                                    e[f] = y[0] / v['allowed'], y[1]
    out = {'deep': [], 'free': []}
    for (z, part, w), e in val.items():
        F = [f for f in STEPS[lim] if f in e]
        g = [e[f][0] for f in F]
        N = None
        if g[0] >= 1:
            N, at = 0.0, e[F[0]][1]
        for i in range(1, len(F)):
            if N is None and g[i] >= 1:
                N, at = F[i - 1] + (1 - g[i - 1]) / (g[i] - g[i - 1]) * (F[i] - F[i - 1]), e[F[i]][1]
        if N is None and len(F) > 1 and g[-1] > g[-2]:
            N, at = F[-1] + (1 - g[-1]) / (g[-1] - g[-2]) * (F[-1] - F[-2]), e[F[-1]][1]
        if N is not None:
            out[z].append((round(N, 1), part, w, at))
    return {z: sorted(v, key=lambda q: q[0]) for z, v in out.items()}


ACROSS = {'front': (0, 1, 0), 'rear': (0, -1, 0), 'up': (0, 0, 1), 'down': (0, 0, -1)}


def all_limits(only=None):
    """{what: {opening: {'deep': [...], 'free': [...]}}}, the first six parts each"""
    out = {}
    for what, units, lim, twice, h in (('side short', ACROSS, 'short', False, TIP), ('side yield', ACROSS, 'accident', False, TIP), ('one finger short', {'out': (1, 0, 0)}, 'short', False, TIP), ('one finger held', {'out': (1, 0, 0)}, 'held', False, TIP),
                                      ('one finger yield', {'out': (1, 0, 0)}, 'accident', False, TIP), ('grip short', {'out': (1, 0, 0)}, 'short', True, TIP), ('grip held', {'out': (1, 0, 0)}, 'held', True, TIP), ('grip yield', {'out': (1, 0, 0)}, 'accident', True, TIP),
                                      ('finger 80 side short', ACROSS, 'short', False, TIP80), ('finger 80 side yield', ACROSS, 'accident', False, TIP80), ('finger 80 one finger short', {'out': (1, 0, 0)}, 'short', False, TIP80), ('finger 80 grip held', {'out': (1, 0, 0)}, 'held', True, TIP80)):
        if only and what != only:
            continue
        out[what] = {}
        for o in LIMIT_OPEN if 'side' in what else LIMIT_OPEN[:-1]:
            e = {'deep': {}, 'free': {}}
            for d, u in units.items():
                for z, v in largest(o, u, lim, twice, h).items():
                    for N, part, w, at in v:
                        if N < e[z].get(part, (1e9,))[0]:
                            e[z][part] = N, w, d, at
            out[what][f'{o:g}'] = {z: [dict(N=q[0], part=p, stress=q[1], push=q[2], at=q[3]) for p, q in sorted(v.items(), key=lambda q: q[1][0])[:6]] for z, v in e.items()}
        say('   limit', what, {o: (v['deep'][0]['N'], v['deep'][0]['part'], v['free'][0]['N'], v['free'][0]['part']) for o, v in out[what].items()})
    return out


def tip_eyes(F=50.0):
    """a push from the side at one fingertip: which of the two tip bearings of each arm carries it along the pins. The collar can only push, so the force must fit the bearing"""
    out = []
    for o in WIDE:
        for f in (F, -F):
            q = finger(o, (0, f, 0))
            for k, name, c, p, d in zip('io', ('Inner Arm', 'Outer Arm'), q['touch'], q['py'], q['slide']):
                own = {e: q[k].get(f'eye {e}y', 0.0) for e in 'fr'}
                out.append(dict(opening_mm=o, push_N=f, arm=name, touches={1: 'front', -1: 'rear', 0: 'none, floats'}[c], force_front_eye_N=round(own['f'], 1), force_rear_eye_N=round(own['r'], 1), slides_mm=round(float(d), 3)))
    return out


# ================================================================ before and after the last change of the CAD
def before(data):
    """[{case, part, stress, before and after}]: from an older link.json (OLGA_FEA_BEFORE) and the rows of now"""
    f = os.environ.get('OLGA_FEA_BEFORE')
    if not f:
        return data.get('before', [])
    old = {(r['case'], r['part'], r['kind_of_stress']): r for r in json.load(open(f, encoding='utf8'))['rows'] if 'formula' not in str(r['model'])}
    out = []
    new = {}
    for r in data['rows']:                                               # an arm together with the skin on its pins, that was one part before
        k = r['case'], r['part'].replace(SKIN_NAME, ''), r['kind_of_stress']
        e = new.setdefault(k, dict(r, part=k[1]))
        for z in ('one_mm_from_edges_MPa', 'two_mm_from_edges_MPa'):
            e[z] = max(e[z] or 0, r[z] or 0) or None
    for r in new.values():
        q = old.get((r['case'], r['part'], r['kind_of_stress']))
        if q and r['one_mm_from_edges_MPa']:
            one = q.get('one_mm_from_edges_MPa') or q['stress_MPa']
            two = (q.get('two_mm_from_edges_MPa') or one, r['two_mm_from_edges_MPa'] or r['one_mm_from_edges_MPa'])
            out.append(dict(case=r['case'], part=r['part'], stress=r['kind_of_stress'], allowed=r['allowed_MPa'], allowed_before=q['allowed_MPa'], one_mm=[one, r['one_mm_from_edges_MPa']], two_mm=list(two), printed='layers' in r['kind_of_stress']))
    return out


# ================================================================ how much does the stress still grow
def third():
    """[{place, case, stress in the three meshes}]: highest stress at the worst places, more than 1 mm and more than 2 mm from sharp edges, the same loads in every mesh"""
    out, B1 = [], basis_('body', 1)
    for case, part, n3 in (('side_50N', 'Front Shell', 'body_side_third'), ('one_finger_100N', 'Front Shell', 'body_foot_third'), ('one_finger_100N', 'Back Shell', 'body_back_third'), ('springs_held', 'Inner Arm', 'inner_shelf_third'), ('side_50N', 'Outer Arm', 'outer_eye_third')):
        n2 = n3[:-6]
        names_, e = ((n2.split('_')[0], 1), (n2, 1), (n3, 1)), {}
        places = [(p, .8 * r) for p, r, _ in THIRD[n3]]
        for q in lines(case, 1):
            for n, m in names_:
                B = basis_(n, m)
                near_ = np.any([np.linalg.norm(B.X[B.rn] - np.asarray(p), axis=1) < d for p, d in places], axis=0)
                for load, _ in hand_loads(n2, q, B1):
                    for (p, w), v in stress(B, load, CASES[case][1], where=near_, key='near ' + n3).items():
                        if p == part:
                            for z in ('free', 'deep'):
                                if z in v:
                                    e[w, z, n, m] = max(e.get((w, z, n, m), 0.0), v[z][0])
        for w in ('along', 'across'):
            out.append(dict(case=case, part=part, at=[list(p) for p, _ in places], stress=w, one_mm=[round(e.get((w, 'free', n, m), 0.0), 1) for n, m in names_], two_mm=[round(e.get((w, 'deep', n, m), 0.0), 1) for n, m in names_]))
    return out


def pins():
    """[{arm, case, stress}]: plastic round the pivot pins with the glue all round and with glue that holds only on the pressed half"""
    out = []
    for n, part, z in (('inner', 'Inner Arm', -1), ('outer', 'Outer Arm', 1)):
        for case in ('springs_held', 'grip_70N_held', 'grip_100N', 'side_50N'):
            e = {}
            for q in lines(case, 1):
                for m, glue in ((n + '_half', 'pressed half only'), (n + '_wall' if n == 'inner' else 'outer_eye', 'all round')):
                    B = basis_(m, 1)
                    X = B.X[B.rn]
                    on = (np.hypot(X[:, 0], X[:, 2]) < 11) & (X[:, 2] < 7) & (np.abs(X[:, 1]) > 11) & ((X[:, 1] < 0) | (n == 'outer'))
                    if 'half' in m:                                                                       # 2 mm away from the end of the joint
                        on &= np.minimum(np.hypot(X[:, 0] - D.PIN_D / 2, X[:, 2]), np.hypot(X[:, 0] + D.PIN_D / 2, X[:, 2])) > 2.0
                    for s in ('right', 'left'):
                        for (p, w), v in stress(B, q[s][n[0]], CASES[case][1], where=on, key='pins').items():
                            for y in ('deep', 'free'):
                                if p.startswith(part) and y in v and v[y][0] > e.get((glue, w, y), (0,))[0]:
                                    e[glue, w, y] = v[y][0], v[y][1], q['o'], v['allowed']
            for glue in ('all round', 'pressed half only'):
                out.append(dict(arm=part, case=case, glue=glue, **{f'{w}_{dict(deep="2mm", free="1mm")[y]}': round(e[glue, w, y][0], 1) for w in ('along', 'across') for y in ('deep', 'free')}, allowed=[e[glue, w, 'deep'][3] for w in ('along', 'across')], opening_mm=e[glue, 'across', 'deep'][2], at=e[glue, 'across', 'deep'][1]))
    return out


def inserts():
    """[{case, stress}]: back shell at the lugs of the motor plate, with the plate glued to a ring round each screw (as in all other results) and with the plate only on its brass inserts"""
    out, B1 = [], basis_('body', 1)
    for case in ('one_finger_100N', 'side_50N', 'stop_fast'):
        e = {}
        for q in lines(case, 1):
            for m in ('body_back', 'body_back_insert'):
                B = basis_(m, 1)
                for load, _ in hand_loads('body_back', q, B1):
                    for (p, w), v in stress(B, load, CASES[case][1], where=region(m, B), key='region').items():
                        for y in ('deep', 'free'):
                            if p == 'Back Shell' and y in v and v[y][0] > e.get((m, w, y), (0,))[0]:
                                e[m, w, y] = v[y][0], v[y][1], v['allowed']
        for m, how in (('body_back', 'glued ring'), ('body_back_insert', 'brass inserts')):
            out.append(dict(case=case, joint=how, **{f'{w}_{dict(deep="2mm", free="1mm")[y]}': round(e[m, w, y][0], 1) for w in ('along', 'across') for y in ('deep', 'free')}, allowed=[e[m, w, 'deep'][2] for w in ('along', 'across')], at_1mm=e[m, 'along', 'free'][1]))
    return out


# ================================================================ three results by hand
def hand_checks():
    """[(what, by hand, finite elements, how)]"""
    out = []
    q = next(iter(lines('one_finger_100N', 1)))                                                      # closed
    B = basis_('body', 1)
    up = -sum(sum(v * s['F'][B.ix[k]][2] for k, v in q['body'].items()) for s in B.info['sup'] if s['name'].startswith('M4') and s['name'].endswith('left'))
    h = D.seat_z(q['o']) + TIP - S.SIDE_Z
    press = [(v, sum(LEDGE[int(k[4:])][0]) / 2) for k, v in q['body'].items() if k.startswith('foot')]
    x = sum(v * a for v, a in press) / sum(v for v, _ in press)
    right = -sum(sum(v * s['F'][B.ix[k]][2] for k, v in q['body'].items()) for s in B.info['sup'] if s['name'].startswith('M4') and s['name'].endswith('right'))
    out.append(('Lift on the two left side screws, 100 N at one fingertip, closed', (100 * h + right * (38.5 - x)) / (38.5 + x), up, f'balance about the line where the foot presses (x = {x:.0f} mm): (100 N x {h:.0f} mm {right:+.0f} N at the right screws x {38.5 - x:.0f} mm) / {38.5 + x:.0f} mm'))
    q, c = hand(70.0, (100, 0, 0), (100, 0, 0), 31.0, 31.0), np.array(json.load(open(os.path.join(LINK, 'motion.json')))['curve'])
    rate, spring = np.interp(70.0, c[:, 1], c[:, 2]) / 2, np.interp(70.0, c[:, 1], c[:, 3])
    out.append(('Torque of the cam on the body, N m, grip 100 N, opening 70', 2 * (100 - spring) * rate / 1000, q['body']['MT'], f'work: 2 fingers x (100 - {spring:.1f} N of the springs) x {rate:.1f} mm per radian of the cam'))
    f = finger(0.0, (100, 0, 0), TIP)['o']                                                       # force through a cut of the outer arm at z = 25, tetrahedra 3 mm thick
    O = basis_('outer', 1)
    b, z = O.names.index('Outer Arm'), 25.0
    at = np.full(len(O.X), -1)
    at[O.rn[O.rb == b]] = np.flatnonzero(O.rb == b)
    T = O.T[O.B == b][:, :4]
    X = O.X[T]
    k = np.abs(X.mean(1)[:, 2] - z) < 1.5
    V = np.abs(np.einsum('ij,ij->i', np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), X[:, 3] - X[:, 0])) / 6
    out.append(('Push along the outer arm at half height, N, grip 100 N at the tips, closed', f['eye fz'] + f['eye rz'], float((O.mix('s', f)[at[T[k]]][..., 2].mean(1) * V[k]).sum() / 3), 'balance: sum of the two forces at the tip bearings of the arm'))
    f = finger(70.0, (100, 0, 0), 31.0)
    a = D.LEV_Y[0] - D.ROLL_Y
    v = f['roller'] * a * 32 / (math.pi * 5 ** 3)
    I = basis_('inner', 1)
    s_ = I.mix('s', f['i'])
    b = I.names.index('Roller Pin')
    from materials import von_mises
    e = lever_end()
    k = np.flatnonzero((I.rb == b) & (np.abs(I.X[I.rn][:, 1] - 22.9) < .5))
    out.append(('Roller pin 5 at the lever plate, grip 100 N, opening 70', v, float(von_mises(s_[k]).max()), f'bending: {f["roller"]:.0f} N x {a:.1f} mm x 32 / (pi x 5^3)'))
    f = D.SPR['k'] * (D.SPR['free'] - (58.3 - D.CAPS))                                            # locked spring: the post is pulled between its flange and its two lugs
    K = basis_('post_lock', 1)
    s_ = K.mix('s', {'lock': f})
    k = np.abs(K.X[K.rn][:, 2] - 24.0) < 3.0
    out.append(('Spring post locked, pull along the post at half height', f / (math.pi * (6.75 ** 2 - 3.0 ** 2)), float(s_[k, 2].mean()), f'pull: {f:.0f} N / (pi x (6.75^2 - 3^2))'))
    return out


# ================================================================ pictures
def picture(file, title, case, model, parts, eye=(1, -1, .5), zoom=None, where=None):
    """one part, colours = stress in percent of the allowed stress"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from PIL import Image
    from picture import _bar, _up, OVER, STRESS, Scene
    B, best = basis_(model, 1), None
    for q in lines(case, 1):
        for load, _ in hand_loads(model, q, basis_('body', 1)):
            on = region(model, B) if where is None else region(model, B) & (np.linalg.norm(B.X[B.rn] - np.asarray(where), axis=1) < 9)
            for k, w in stress(B, load, CASES[case][1], where=on).items():
                w = w.get('deep' if k[1] in JUDGED else 'free') and dict(allowed=w['allowed'], spot=w.get('deep' if k[1] in JUDGED else 'free'))
                if w and k[0].replace(SKIN_NAME, '') in parts and (best is None or w['spot'][0] / w['allowed'] > best[0]):
                    best = (w['spot'][0] / w['allowed'], k, w, load, q)
    g, k, w, load, q = best
    s_, ids = B.mix('s', load), [B.names.index(p) for p in parts]
    val = np.zeros(len(s_))
    for b in ids:
        n = B.rb == b
        r = judge(B.info['mats'][b], s_[n], CASES[case][1])
        val[n] = np.max([100 * v[0] / v[1] for v in r.values()], axis=0)
    on = np.isin(B.FB, ids)
    F, FB = B.F[on], B.FB[on]
    code = B.rn * len(B.names) + B.rb
    o = np.argsort(code)
    rn = o[np.searchsorted(code[o], F * len(B.names) + FB[:, None])]
    n = len(F)
    ix = np.arange(6 * n).reshape(n, 6)
    tri = np.vstack([ix[:, [0, 3, 5]], ix[:, [3, 1, 4]], ix[:, [5, 4, 2]], ix[:, [3, 4, 5]]])
    X, u = B.X[F].reshape(-1, 3), B.mix('u', load)[F].reshape(-1, 3)
    P_ = B.X[F[:, :3]]
    nr = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0])
    nr = np.repeat(nr / np.linalg.norm(nr, axis=1)[:, None], 6, 0)
    ims, at = [], np.array(w['spot'][1])
    for z in (None, zoom or 14.0):
        d = np.asarray(eye, float) / np.linalg.norm(eye)
        sc = Scene(760, 760, d, _up(d), X.mean(0), 1)
        sc.add(X, tri, colors=(val[rn].ravel(), STRESS, 100), normals=nr)
        sc.fit(X if z is None else at + z * np.array([[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]) * .7)
        im = sc.shot()
        x, y, seen = sc.spot(at)
        ims.append((im, x, y, seen))
        sc.close()
    fig = plt.figure(figsize=(13.2, 7.9), dpi=100, facecolor='white')
    for i, (im, x, y, seen) in enumerate(ims):
        ax = fig.add_axes([.01 + .495 * i, .115, .485, .77])
        ax.imshow(im)
        ax.set_axis_off()
        ax.plot([x], [y], 'o', ms=17, mfc='none', mec=OVER, mew=2.2)
    fig.text(.02, .955, title, fontsize=15, weight='bold')
    fig.text(.02, .912, f'{k[0]}: {w["spot"][0]:.1f} MPa, {w["allowed"]:.0f} allowed{ {"along": ", along the layers", "across": ", across the layers"}.get(k[1], "")}. Orange circle, 2 mm away from sharp edges. Opening {q["o"]:.0f} mm. Calculated.', fontsize=11.5)
    _bar(fig, (.02, .06, .55, .022), STRESS, 100, '%', True)
    p = os.path.join(OUT, file + '.png')
    fig.savefig(p)
    plt.close(fig)
    im = Image.open(p).convert('RGB')
    for qu in (90, 85, 78, 70, 60):
        im.save(p[:-4] + '.jpg', quality=qu, optimize=True)
        if os.path.getsize(p[:-4] + '.jpg') < 240000:
            break
    os.remove(p)
    say('   picture', file + '.jpg', k, round(w['spot'][0], 1), w['spot'][1])


SHOTS = {
    'link_1_one_finger_back_shell': dict(title='100 N at the tip of one finger, back shell from the front, beside the left lug of the motor plate', case='one_finger_100N', model='body_back', parts=('Back Shell',), eye=(.55, 1, .55)),
    'link_2_one_finger_foot': dict(title='100 N at the tip of one finger, front shell at the foot', case='one_finger_100N', model='body_foot', parts=('Front Shell',), eye=(-1, -.8, .1)),
    'link_3_side_inner_arm': dict(title='50 N from the side at one fingertip, inner arm at the spring shelf', case='side_50N', model='inner_shelf', parts=('Inner Arm',), eye=(1, -.6, -.35)),
    'link_4_side_outer_arm': dict(title='50 N from the side at one fingertip, outer arm between its tip eyes', case='side_50N', model='outer_eye', parts=('Outer Arm',), eye=(-1, .55, .35), where=(5.0, -12.0, 71.0)),
    'link_5_side_front_shell': dict(title='50 N from the side at one fingertip, front shell from inside, beside the shoulder screw', case='side_50N', model='body_side', parts=('Front Shell',), eye=(-.6, -1, -.1)),
    'link_6_one_finger_lever': dict(title='100 N at the tip of one finger, lever plate', case='one_finger_100N', model='inner', parts=('Lever Plate',), eye=(.6, 1, .2), zoom=9.0),
    'link_7_hours_outer_arm': dict(title='Grip 70 N for hours, outer arm at its pins', case='grip_70N_held', model='outer_eye', parts=('Outer Arm',), eye=(1, -.9, -.25), where=(0, -26.7, 0))}


# ================================================================ files
KINDS = ('along the layers', 'across the layers', 'von Mises')                     # calculated with finite elements. The other rows are formulas
SINGLE = {'spring_parts': spring_parts, 'rear_door': rear_door, 'knuckle_screw': knuckle_screw, 'fingers': fingers}


COLS = 'case,load,part,kind_of_stress,limits,opening_mm,push_N,height_mm,model,stress_MPa,at,one_mm_from_edges_MPa,one_mm_at,two_mm_from_edges_MPa,edge_MPa,edge_at,edge_word,allowed_MPa,margin,margin_one_mm,yield_MPa,margin_to_yield,other_mesh_percent,fingertip_moves_mm,unknowns'.split(',')


def names():
    return list(CASES) + list(SINGLE) + ['formulas', 'limits', 'eyes', 'give', 'third', 'pins', 'inserts', 'checks', 'before', 'pictures', 'page']


def numbers(data):
    """keys for the documents. Margins are rounded down: stress 2 mm away from sharp edges, _1mm = 1 mm away. The yield from the side is a warning, so it is the careful reading, 1 mm away, the same as for OLGA Rail"""
    R, L = data['rows'], data['limits']
    down = lambda x, s=1.0: math.floor(x / s + 1e-6) * s
    m = lambda c, k='margin', skin=True: round(down(min(r[k] for r in R if r['case'] == c and r['kind_of_stress'] in KINDS and (skin or SKIN_NAME not in r['part'])), .1), 1)
    g = lambda *c: round(max(sum(v.values()) for k in c for v in data['give'][k].values()), 2)
    n = lambda w, o=None, z='deep', skin=True: min(q['N'] for a, v in L[w].items() if o is None or a == f'{o:g}' for q in v[z] if skin or SKIN_NAME not in q['part'])
    d = {}
    for c in ('grip_100N', 'side_50N', 'side_100N', 'one_finger_100N', 'grip_70N_held', 'springs_held'):
        d |= {f'fea.link_{c}_margin': [m(c), 1], f'fea.link_{c}_margin_1mm': [m(c, 'margin_one_mm'), 1]}
    d |= {'fea.link_grip_70N_held_margin_without_pins': [m('grip_70N_held', skin=False), 1], 'fea.link_give_grip_50N_mm': [g('grip_50N'), 2], 'fea.link_give_side_50N_mm': [g('side_50N', 'side_50N_rear'), 2], 'fea.link_yield_side_N': [down(n('side yield', z='free'), 5.0), 0], 'fea.link_yield_side_2mm_N': [down(n('side yield'), 5.0), 0]}
    d |= {f'fea.link_side_max_{o:g}_N': [down(n('side short', o if o < 140 else 139.9), 5.0), 0] for o in (0, 70, 100, 140)}
    d |= {'fea.link_grip_max_N': [down(n('grip short'), 5.0), 0], 'fea.link_grip_held_max_N': [down(n('grip held'), 5.0), 0], 'fea.link_grip_held_max_without_pins_N': [down(n('grip held', skin=False), 5.0), 0], 'fea.link_one_finger_max_N': [down(n('one finger short'), 5.0), 0], 'fea.link_one_finger_held_max_N': [down(n('one finger held'), 5.0), 0], 'fea.link_one_finger_held_max_without_pins_N': [down(n('one finger held', skin=False), 5.0), 0], 'fea.link_one_finger_yield_N': [down(n('one finger yield'), 5.0), 0]}
    d |= {f'fea.link_side_max_{o:g}_N_1mm': [down(n('side short', o if o < 140 else 139.9, 'free'), 5.0), 0] for o in (0, 70, 100, 140)}
    d |= {f'fea.link_grip_held_max_{o:g}_N': [down(n('grip held', o), 5.0), 0] for o in (0, 70, 100, 134)}
    k = next(q['along_2mm'] for q in data['inserts'] if (q['joint'], q['case']) == ('brass inserts', 'one_finger_100N'))
    d['fea.link_one_finger_max_on_inserts_N'] = [down(100 * 16.0 / k, 5.0), 0]                              # the motor plate held by its three brass inserts alone, as it is assembled
    json.dump(d, open(os.path.join(OUT, 'numbers_fea_link.json'), 'w', encoding='utf8', newline='\n'), indent=1)
    return d


def page(data):
    """link.md and numbers_fea_link.json, as soon as every case is there"""
    R, L = data['rows'], data.get('limits', {})
    miss = [n for n in [*CASES, *SINGLE, 'formulas'] if not any(r['from'] == n for r in R)] + [n for k, n in (('limits', 'limits'), ('give', 'give'), ('by_hand', 'checks'), ('third', 'third'), ('pins', 'pins'), ('inserts', 'inserts'), ('tip_eyes', 'eyes')) if k not in data]
    if miss:
        return say('no link.md yet, still missing:', *miss)
    n = {k.replace('fea.link_', ''): v[0] for k, v in numbers(data).items()}
    fe = [r for r in R if r['kind_of_stress'] in KINDS]

    def worst(case, part, what='', k='stress_MPa'):
        return max((r for r in R if r['case'] == case and r['part'] == part and r['kind_of_stress'].startswith(what)), key=lambda r: r['stress_MPa'] / r['allowed_MPa'])[k]
    first = lambda c, k='margin', skin=True: min((r for r in fe if r['case'] == c and (skin or SKIN_NAME not in r['part'])), key=lambda r: r[k])
    down = lambda x: math.floor(x * 100 + 1e-6) / 100
    M = []
    for c, text in (('springs_held', 'springs alone, all the time'), ('grip_100N', 'grip 100 N, short'), ('grip_70N_held', 'grip 70 N for hours'), ('side_50N', '50 N from the side at one fingertip'), ('one_finger_100N', '100 N at the tip of one finger alone'), ('table_100N', '100 N presses the hand onto a table'), ('side_100N', '100 N from the side, against yield')):
        p, q = first(c), first(c, 'margin_one_mm')
        M.append(f"| {text} | {down(p['margin']):.2f} | {p['part']}, {p['kind_of_stress']} | {down(q['margin_one_mm']):.2f} | {q['part']}, {q['kind_of_stress']} |")
    low = lambda w, o, skin=True, z='deep': min([q['N'] for q in L[w].get(f'{o:g}', {}).get(z, []) if skin or SKIN_NAME not in q['part']], default=None)
    s = lambda w, o, skin=True, z='deep': '' if low(w, o, skin, z) is None else f"{math.floor(low(w, o, skin, z)):.0f}"
    both = lambda w, o: '' if low(w, o) is None else f"{s(w, o)} ({s(w, o, z='free')})"
    N = [f"| {o:.0f} | {both('side short', o)} | {both('side yield', o)} | {both('grip short', o)} | {both('grip held', o)} | {s('grip held', o, False)} | {both('one finger short', o)} | {both('one finger held', o)} | {both('one finger yield', o)} |" for o in LIMIT_OPEN]
    B = []
    for q in data.get('before', []):
        if q['case'] in ('springs_held', 'grip_70N_held', 'side_50N', 'one_finger_100N', 'side_100N') and q['part'] in ('Inner Arm', 'Outer Arm', 'Front Shell', 'Back Shell') and max(q['one_mm'] + q['two_mm']) > .45 * q['allowed']:
            B.append(f"| {q['case']} | {q['part']} | {q['stress']} | {q['two_mm'][0]:.1f} | {q['two_mm'][1]:.1f} | {q['one_mm'][0]:.1f} | {q['one_mm'][1]:.1f} | {q['allowed']:.0f} |")
    E = [f"| {q['opening_mm']:.0f} | {'front' if q['push_N'] > 0 else 'rear'} | {q['arm']} | {q['touches']} | {abs(q['force_front_eye_N']):.0f} | {abs(q['force_rear_eye_N']):.0f} |" for q in data['tip_eyes']]
    G = [f"| {q['arm']} | {q['case']} | {q['glue']} | {q['along_2mm']} of {q['allowed'][0]:.0f} | {q['across_2mm']} of {q['allowed'][1]:.0f} |" for q in data['pins'] if q['case'] in ('springs_held', 'grip_70N_held', 'grip_100N')]
    H = [f"| {q['part']} | {q['case']} | {q['stress']} | {' / '.join(str(x or '-') for x in q['one_mm'])} | {' / '.join(str(x or '-') for x in q['two_mm'])} |" for q in data['third'] if max(q['two_mm']) > 1.5 or max(q['one_mm']) > 3]
    T = []
    for c in dict.fromkeys(r['case'] for r in R):
        seen = {}
        for r in R:
            if r['case'] == c and (r['part'] not in seen or r['margin'] < seen[r['part']]['margin']):
                seen[r['part']] = r
        for r in [r for r in sorted(seen.values(), key=lambda r: r['margin'])[:5] if r['margin'] < 10]:
            w, u = (r['kind_of_stress'].split(', ') + ['MPa'])[:2]
            T.append(f"| {c} | {r['part']} | {w} | {r['stress_MPa']:.{0 if r['stress_MPa'] >= 100 else 1}f} {u} | {r['allowed_MPa']:.{0 if r['allowed_MPa'] >= 10 else 1}f} {u} | {down(r['margin']):.2f} | {down(r['margin_one_mm']):.2f} |")
    pin = lambda arm, glue, k, case='grip_70N_held': next(q[k] for q in data['pins'] if (q['arm'], q['glue'], q['case']) == (arm, glue, case))
    ins = lambda case, k: next(q[k] for q in data['inserts'] if (q['joint'], q['case']) == ('brass inserts', case))
    skin = 'Outer Arm' + SKIN_NAME
    rest = first('grip_70N_held', skin=False)
    v = dict(n, main='\n'.join(M), limits='\n'.join(N), before='\n'.join(B), eyes='\n'.join(E), glue='\n'.join(G), third='\n'.join(H), rows='\n'.join(T), n_rows=len(R), hand='\n'.join(f"| {q['what']} | {q['by_hand']} | {q['finite_elements']} | {q['how']} |" for q in data['by_hand']),
             skin70=worst('grip_70N_held', skin, 'across'), skin0=worst('springs_held', skin, 'across'), skin80=worst('finger80_grip_70N_held', skin, 'across'), half70=pin('Outer Arm', 'pressed half only', 'across_2mm'), in_across=pin('Inner Arm', 'pressed half only', 'across_2mm'), in_along=pin('Inner Arm', 'pressed half only', 'along_2mm'),
             rest=down(rest['margin']), rest_part=rest['part'].lower(), ins=ins('one_finger_100N', 'along_2mm'), ins_N=n['one_finger_max_on_inserts_N'], held134=n['grip_held_max_134_N'], ins_side=ins('side_50N', 'along_2mm'), ins_fast=ins('stop_fast', 'along_2mm'),
             shelf=worst('springs_held', 'Inner Arm', 'along', 'one_mm_from_edges_MPa'), shelf2=worst('springs_held', 'Inner Arm', 'along'), shelfx=worst('springs_held', 'Inner Arm', 'across', 'one_mm_from_edges_MPa'), shelfx2=worst('springs_held', 'Inner Arm', 'across'),
             foot=worst('one_finger_100N', 'Front Shell', 'across'), lug=worst('one_finger_100N', 'Back Shell', 'along'), lug1=worst('one_finger_100N', 'Back Shell', 'along', 'one_mm_from_edges_MPa'), cap=worst('one_finger_cap', 'Front Shell', 'across'),
             lock=worst('spring_lock', 'Spring Post', 'across'), lock1=worst('spring_lock', 'Spring Post', 'across', 'one_mm_from_edges_MPa'), fast=worst('stop_fast', 'Back Shell', 'along'), fast1=worst('stop_fast', 'Back Shell', 'along', 'one_mm_from_edges_MPa'),
             m5=worst('knuckle_screw', 'Knuckle Seat', 'across'), m5a=worst('knuckle_screw', 'Knuckle Seat', 'along'), ball=worst('grip_100N', 'Bearing 688, front pivot of the inner arm'), door=worst('rear_door', 'Rear Door', 'along'), cam=max(r['stress_MPa'] for r in fe if r['part'] == 'Cam Disc' and r['limits'] != 'accident'))
    x = TEXT.format(**v)
    open(os.path.join(OUT, 'link.md'), 'w', encoding='utf8', newline='\n').write(x)
    say(json.dumps(n))


TEXT = """# Strength of OLGA Link

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress. Above 1 is inside our limit. We judge the stress **2 mm away** from sharp inside corners, joints and supports, because right at such an edge the calculation has no true value. The tables also give the value 1 mm away. Accidents are compared with the yield point, where the part bends for good. Allowed for printed PET-CF: 16 MPa along the layers and 8 across for a short load, 10 and 5 for a load that stays for hours, yield about 40 and 20. All {n_rows} rows are in [link.csv](link.csv), the largest value of every part in every case.

**With the hard finger 62 every part stays inside our limits in normal use, except two small places:** the skin of plastic on the glued pins of the outer arm when a grip of 70 N stays for hours, and the skin round the brass inserts of the motor plate with 100 N on one finger alone. Both are explained below. Some hand formulas are above their limit as well: the ball load of the 688 bearings at 100 N, and the pull and pressure of three tightened screws, see the rows screws_tight.

| Load | Margin, 2 mm | Weakest place | Margin, 1 mm | Weakest place |
|---|---|---|---|---|
{main}

## How much it takes

Largest force in N until the first place reaches the limit, 2 mm away from sharp edges. In brackets the same 1 mm away. Hard finger 62, push 5 mm below the tip. From the side is the worst of front, rear, up and down. The motor grips up to 134 mm. A straight line, so values far above 100 N are only a guide. A 0 in brackets means that the springs alone are above the limit there, 1 mm from the corner of the spring shelf.

| Opening mm | From the side, short | From the side, yield | Grip, short | Grip for hours | Grip for hours, without the skin on the pins | One finger alone, short | One finger alone, for hours | One finger alone, yield |
|---|---|---|---|---|---|---|---|---|
{limits}

The motor program asks for at most 100 N of grip. With the motor plate only on its brass inserts one finger alone may take about {ins_N:.0f} N, see below. The hard finger 80 is longer and gives up to 20 % more stress in the arms. Its rows start with finger80.

## What to know

- **Skin on the pins of the outer arm.** The glue carries a part of the load at the sides of each 8 mm pin. The first 1 mm of plastic there sees {skin0:.1f} MPa from the springs alone and {skin70:.1f} MPa across the layers with 70 N of grip, 5 allowed for hours ({skin80:.1f} with the finger 80). There is no room for a longer or thicker pin. If the glue lets go at the side, the pin only presses, and the value falls to {half70:.1f} MPa. So a small crack there should not grow into a break by our calculation. By the strict limit the hand may hold about {held134:.0f} N for hours when it is wide open. Look at these eight holes after the first long grip. Everything else has a margin of {rest:.2f} or more, the {rest_part} is next.
- **The epoxy on the pins of the inner arms is needed.** With glue only on the pressed half of the pin the plastic sees {in_along:.0f} MPa along and {in_across:.0f} MPa across the layers at 70 N, 10 and 5 allowed.
- **The spring shelf of the inner arm** is loaded all the time, also when the hand rests: {shelf2:.1f} MPa along the layers (10 allowed) and {shelfx2:.1f} across (5 allowed). 1 mm from the corner it is {shelf:.1f} and {shelfx:.1f}. It may creep a little in this small place.
- **One finger alone** loads the front shell at the foot most: {foot:.1f} MPa across the layers at 100 N, 8 allowed. If one finger ever gets all that the torque limit allows, 180 to 280 N, it is {cap:.0f} MPa there. The plastic bends for good at about 20.
- **The motor plate stands on three brass inserts.** The main results count the plate as glued to a ring round each screw, then the back shell sees {lug:.0f} MPa at 100 N on one finger alone ({lug1:.0f} at 1 mm). If only the inserts hold it, the skin of plastic round an insert sees {ins:.0f} MPa, 16 allowed. That limit is reached at about {ins_N:.0f} N. 50 N from the side give {ins_side:.0f} MPa.
- **A locked spring** pulls at two small lugs of the post: {lock:.1f} MPa across the layers, {lock1:.0f} at 1 mm, 8 allowed. Keep the cable tie on and your eyes protected.
- **Full speed into the end of a groove** gives {fast:.0f} MPa in the back shell, {fast1:.0f} at 1 mm, {ins_fast:.0f} at the inserts. Yield is about 40. The motor program must stay away from the ends.
- **The M5 screw of a finger** pulls {m5:.1f} MPa across the layers in the knuckle when it is tightened to 0.55 N m, 5 allowed for years. It goes into a steel flange nut in a slot, so the plastic between finger and nut is pressed together and nothing hangs on a melted-in thread. Along the layers it is {m5a:.1f} of 10 MPa, so do not tighten it more.
- **The cam disc** with its 1.9 mm groove floor is far from any limit: at most {cam:.0f} MPa in normal use, 200 allowed.
- **The front bearing of each inner arm** (688) gets tilted by the arm. At 100 N one of its balls carries about {ball:.0f} N by our estimate, its rating is 394 N. Expect a little more play there after many hard grips.

**How far the fingertip gives way:** {give_grip_50N_mm} mm at 50 N of grip, {give_side_50N_mm} mm at 50 N from the side, at the worst opening. All parts together. Most of it is the bending of the two arms round their pins. The small tilt that the 688 bearings allow is in it. The play of the rollers in their grooves is not.

## Before and after the last change of the CAD

MPa, highest value of the part, 2 mm and 1 mm away from sharp edges.

| Load case | Part | Stress | 2 mm: before | after | 1 mm: before | after | Allowed |
|---|---|---|---|---|---|---|---|
{before}

The outer arm did not get weaker at its pins. Its mesh is finer there now and sees more.

## Which tip bearing carries a push of 50 N from the side

A collar can only push. The arm slides on its pin until one of its two tip bearings touches. Force in N along the pins.

| Opening mm | Push to the | Arm | Touches | Front bearing | Rear bearing |
|---|---|---|---|---|---|
{eyes}

## Glue on the pivot pins

Highest stress in MPa round the pins, 2 mm away from the ends of the glue.

| Part | Load case | Glue holds | Along the layers | Across the layers |
|---|---|---|---|---|
{glue}

## Three meshes

Stress in MPa at the worst places in the mesh of the whole part, in the fine mesh and in a third, still finer mesh.

| Part | Load case | Stress | 1 mm | 2 mm |
|---|---|---|---|---|
{third}

## What is not covered

- **The weakest guess is the 688 bearing.** Nobody gives its stiffness against tilting. We let it tilt 0.3 degrees to each side freely, then it pushes back. With 0.17 or 0.46 degrees instead, the stress in arms, sleeves and lever plate changed by up to 7 % in the version before.
- Contact is simple. These joints count as glued although they are only pressed:
  - posts of the front shell in their sockets, and the ring round each shoulder screw
  - motor plate on its three rings, motor on its three rings
  - outer rings of the 688 bearings in their seats, steel sleeves in the arms
- The steel sleeves see their highest stress right at such a joint, so read their value at 1 mm as a warning, not as a value.
- The foot on the robot plate and the front shell on the back shell can only push, never pull. That is calculated for every load. The arms can slide 0.1 mm along their pins, that is in it, too.
- Left out: the small lip between the shells, the rear door as a stiffener, the pull of the tightened screws, friction at the four M4 screws, heat, wear, fatigue, a hit by a fast robot.
- Print quality. Values across the layers depend on it most.

## Pictures

![Back shell](link_1_one_finger_back_shell.jpg)
![Front shell at the foot](link_2_one_finger_foot.jpg)
![Inner arm](link_3_side_inner_arm.jpg)
![Outer arm](link_4_side_outer_arm.jpg)
![Front shell beside the shoulder screw](link_5_side_front_shell.jpg)
![Lever plate](link_6_one_finger_lever.jpg)
![Outer arm at its pins](link_7_hours_outer_arm.jpg)

## Table

The five parts with the smallest margin in every case, without those above 10. Accidents (side_100N, stop_fast, motor_7Nm, one_finger_cap, finger80_side_100N) are compared with yield. Names that start with finger80 are the same loads with the hard finger 80.

| Load case | Part | Stress | Calculated | Allowed | Margin, 2 mm | Margin, 1 mm |
|---|---|---|---|---|---|---|
{rows}

## Checked by hand

| What | By hand | Finite elements | How |
|---|---|---|---|
{hand}
"""


def run(which):
    f = os.path.join(OUT, 'link.json')
    os.makedirs(OUT, exist_ok=True)
    data = json.load(open(f, encoding='utf8')) if os.path.exists(f) else {}
    data.setdefault('rows', [])
    for n in which:
        t = time.time()
        if n in CASES or n in SINGLE or n == 'formulas':
            if n in CASES:
                new = hand_case(n)
                mv = moves(n)
                for r in new:
                    r['fingertip_moves_mm'] = mv
            elif n in SINGLE:
                new = SINGLE[n]()
            else:
                new, data['forces'] = by_hand()
            for r in new:
                r['from'] = n
            data['rows'] = [r for r in data['rows'] if r['from'] != n] + new
        elif n == 'limits':
            data['limits'] = all_limits()
        elif n == 'eyes':
            data['tip_eyes'] = tip_eyes()
        elif n == 'third':
            data['third'] = third()
        elif n == 'pins':
            data['pins'] = pins()
        elif n == 'inserts':
            data['inserts'] = inserts()
        elif n == 'give':
            data['give'] = {c: {f'{o:g}': {k: round(float(v), 4) for k, v in max((give(o, F, b, h, s) for s in (1, -1)), key=lambda q: sum(q.values())).items()} for o in (WIDE if F[0] == 0 else OPEN)} for c, F, b, h in (('grip_50N', (50, 0, 0), True, TIP), ('side_50N', (0, 50, 0), False, TIP), ('side_50N_rear', (0, -50, 0), False, TIP), ('up_down_50N', (0, 0, -50), False, TIP), ('finger80_grip_50N', (50, 0, 0), True, TIP80), ('finger80_side_50N', (0, 50, 0), False, TIP80), ('finger80_side_50N_rear', (0, -50, 0), False, TIP80))}
        elif n == 'checks':
            data['by_hand'] = [dict(what=a, by_hand=round(float(b), 1), finite_elements=round(float(c), 1), how=d) for a, b, c, d in hand_checks()]
        elif n == 'before':
            data['before'] = before(data)
        elif n == 'page':
            continue
        elif n == 'pictures':
            for k, v in SHOTS.items():
                picture(k, **v)
        else:
            raise SystemExit(f'no case {n!r}. There are: {", ".join(names())}')
        say(f'{n}: {time.time() - t:.0f} s')
        data['note'] = 'Calculated, not tested. Linear: stress grows in proportion to the load. MPa, N, mm'
        order = {c: i for i, c in enumerate(list(CASES) + ['spring_work', 'spring_lock', 'rear_door', 'knuckle_screw', 'screws_tight'])}
        data['rows'].sort(key=lambda r: (order.get(r['case'], 99), r['margin']))
        json.dump(data, open(f, 'w', encoding='utf8'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
    with open(os.path.join(OUT, 'link.csv'), 'w', newline='', encoding='utf8') as g:
        w = csv.DictWriter(g, COLS, extrasaction='ignore', restval='')
        w.writeheader()
        w.writerows(data['rows'])
    page(data)
    return data


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['solve']:
        basis(a[1], int(a[2]))
    elif a[:1] == ['list']:
        print('\n'.join(names()))
    else:
        for r in run(a or names())['rows']:
            if not a or r['from'] in a:
                print(f"{r['case']:18s} {r['part'][:38]:38s} {r['kind_of_stress']:18s} {r['stress_MPa']:7.1f} of {r['allowed_MPa']:6.1f} margin {r['margin']:6.2f} | open {r['opening_mm']} push {r['push_N']} h {r['height_mm']} | {r['at']} {str(r['model'])[:14]} mesh {r['other_mesh_percent']} % | edge {r['edge_MPa']} {r['edge_word'][:20]}")
