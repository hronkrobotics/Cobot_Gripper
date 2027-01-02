"""Strength of every loaded part of OLGA Rail on the final CAD. Calculated, not tested. Uses dev/simulation/fea.

    python rail.py                      every load case of every part, writes results/rail.json, rail.csv, rail.md, numbers_fea_rail.json and pictures
    python rail.py list                 names of the cases
    python rail.py side_50N deck        only these, the other rows in the files stay as they are
    python rail.py solve body 1 jaw 0   only the slow step of these models (names: see MODELS), mesh 0 = coarse, 1 = fine
    python rail.py report               table, numbers and text again from the rows that are there

How it works. The slow models are solved once for unit forces (1 N at every place where something pushes). Every load case is then a sum of these results. That is exact, because the calculation is linear.
  hand      finger, jaw, both blocks, rail and body work together: the share of the two blocks comes from the stiffness of all parts
  contact   foot on the robot plate, front shell on back shell: only push, never pull. Found anew for every load case
  fine      where the whole body is too coarse (side window, end walls, foot), the whole body is solved again with a fine mesh at this place (body_window, body_end, body_pocket, body_rail, body_foot ...)
  pieces    wall behind the open stop, lip and the wall round a side screw also as a small piece with all holes. A piece is clamped at its cut, so its stress is on the high side
Slow results are kept in a cache folder outside the repo (OLGA_FEA_CACHE, or olga_rail_fea in the temp folder). They are made new when the CAD changes.
Units mm, N, MPa. World frame of the hand: X opening, +Y front, +Z to the fingertips, z = 0 on the robot flange. "Local" = frame of the right jaw; the left jaw is the same thing turned half a turn."""
import contextlib
import csv
import glob
import hashlib
import io
import json
import math
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
RAIL, COMMON = os.path.join(ROOT, 'mechanical', 'rail'), os.path.join(ROOT, 'mechanical', 'common')
sys.path[:0] = [RAIL, os.path.join(HERE, '..'), COMMON, os.path.join(ROOT, 'mechanical', 'cadkit')]
import numpy as np                                                     # noqa: E402
import params as D                                                     # noqa: E402
import params_body as P                                                # noqa: E402
import olga_shared as S                                                # noqa: E402

OUT = os.path.join(HERE, 'results')
CACHE = os.environ.get('OLGA_FEA_CACHE') or os.path.join(tempfile.gettempdir(), 'olga_rail_fea')
LIMITS = dict(short=(16.0, 8.0), held=(10.0, 5.0), accident=(40.0, 20.0))      # PET-CF along, across the layers. accident: yield, the lower end of 20 to 25
AL5 = dict(E=69000.0, yield_=193.0, allow=90.0)                        # 5052-H32, the weaker one of the two sheets that the drawings allow
HARD = dict(yield_=600.0, allow=300.0)                                 # rail, rack, blocks: hardened steel, far from their limit. Low values on purpose
OPEN = (0.0, 70.0, 100.0, 140.0)
C0 = (-56.0, -16.0)                                                    # blocks of the closed right jaw
POS = sorted({c + o / 2 for c in C0 for o in OPEN})
YB, ZB = 26.0, D.RAIL_Z                                                # a block is counted at the middle of its balls
ZR = sum(D.RACK_Z) / 2                                                 # height of the teeth, 79.3
S0 = np.array([14.3, 0.0, D.SEAT_Z])                                   # loads of the finger seat are written about this point
K_BLOCK = 37e3                                                         # N/mm, one MGN9C with light preload (HIWIN), as in fem_jaw.py
KROLL, KTURN = K_BLOCK * 4.6 ** 2, K_BLOCK * 18.8 ** 2 / 12            # N mm per rad: two rows of balls 9.2 apart, 18.8 long
K_GEAR = 25 / .0026                                                    # N/mm at one rack: teeth and gearbox, from calc.py moves()
WALL_IN = P.XI - D.END_PAD                                             # inside of the closed end wall above the racks, where it is thicker: the rubber is glued on there
RUBBER = {'open': D.STOP_OPEN['x1'] - D.STOP_OPEN_X, 'closed': WALL_IN - .1 + D.STOP_CLOSED_X}       # thickness of the rubber, 0.1 of glue behind the closed one
STOP_AT = {'open': (P.STOP['x'], sum(D.STOP_OPEN['y']) / 2, sum(D.STOP_OPEN['z']) / 2), 'closed': (-WALL_IN, sum(D.STOP_CLOSED['y']) / 2, sum(D.STOP_CLOSED['z']) / 2)}      # middle of the rubber, local
T20 = math.tan(math.radians(20))
say = lambda *a: print(*a, flush=True)


# ================================================================ unit results of one mesh, kept on disk
def stamp(*extra):
    """changes when a part changes. Comments, the texts of the parts and the notes for the drawings (DRAW) do not count"""
    import ast
    h = hashlib.sha256(repr(extra).encode())
    for f in sorted(glob.glob(os.path.join(RAIL, 'par*.py')) + glob.glob(os.path.join(COMMON, 'olga_shared*.py')) + [os.path.join(COMMON, 'fingers.py')]):
        tree = ast.parse(open(f, encoding='utf8').read())
        tree.body = [n for n in tree.body if not (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'DRAW' or isinstance(n, ast.Import) and n.names[0].name.startswith('gdt'))]
        for n in ast.walk(tree):
            if isinstance(n, (ast.Module, ast.FunctionDef)) and ast.get_docstring(n, False) is not None:
                n.body = n.body[1:] or [ast.Pass()]
        h.update(ast.dump(tree).encode())
    return h.hexdigest()[:10]


class Basis:
    """one mesh with the results of many unit loads. u (case, node, 3), s (case, result node, 6), cc (case, case) movements, jf (joint, case, 6) forces in the joints"""

    def __init__(self, file):
        d = np.load(file + '.npz', allow_pickle=True)
        self.X, self.T, self.B, self.names, self.cases = d['X'], d['T'], d['B'], list(d['names']), list(d['cases'])
        self.rt, self.rn, self.rb, self.far, self.cc = d['rt'], d['rn'], d['rb'], d['far'], d['cc']
        self.F, self.FB, self.lines, self.info = d['F'], d['FB'], d['lines'], d['info'].item()
        self.jf, self.sf = d['jf'], d['sf']                            # joints on their first body, supports on the part
        self.u, self.s = np.load(file + '_u.npy', mmap_mode='r'), np.load(file + '_s.npy', mmap_mode='r')
        self.ix = {c: i for i, c in enumerate(self.cases)}

    def vec(self, load):
        v = np.zeros(len(self.cases))
        for c, f in load.items():
            v[self.ix[c]] += f
        return v

    def mix(self, a, load):
        out = np.zeros(a.shape[1:])
        for c, f in load.items():
            if f:
                out += f * np.asarray(a[self.ix[c]], float)
        return out

    def moves(self, load):
        return self.cc @ self.vec(load)

    def joints(self, load):
        """{joint: force and moment (N, N mm) that the second body puts on the first one, about the middle of the joint}"""
        v = self.vec(load)
        return {n: np.einsum('cj,c->j', self.jf[i], v) for i, n in enumerate(self.info['joints'])}

    def holds(self, load):
        """{support: force and moment on the part}"""
        v = self.vec(load)
        return {n: np.einsum('cj,c->j', self.sf[i], v) for i, n in enumerate(self.info['sup'])}

    def at(self, x, u, body):
        """movement at points in or on a body, u = mix(self.u, load)"""
        from scipy.spatial import cKDTree
        from fea import EDGE
        el = np.flatnonzero(self.B == self.names.index(body))
        P4 = self.X[self.T[el][:, :4]]
        k = cKDTree(P4.mean(1)).query(x, k=60)[1]
        best, out = np.full(len(x), np.inf), np.zeros((len(x), 3))
        for c in range(k.shape[1]):
            e = k[:, c]
            A = P4[e]
            q = np.linalg.solve(np.swapaxes(A[:, 1:] - A[:, :1], 1, 2), (x - A[:, 0])[:, :, None])[:, :, 0]
            L = np.column_stack([1 - q.sum(1), q])
            miss = np.maximum(-L.min(1), 0)
            hit = miss < best
            if hit.any():
                L = np.clip(L[hit], -.15, 1.15)
                N = np.column_stack([L[:, i] * (2 * L[:, i] - 1) for i in range(4)] + [4 * L[:, i] * L[:, j] for i, j in EDGE])
                out[hit] = np.einsum('na,nai->ni', N, u[self.T[el[e[hit]]]])
                best[hit] = miss[hit]
        return out


def joint_forces(sol, spec):
    """forces that go through a joint, from the elements of its first body. spec: {name: (body a, body b, middle, test(points))}"""
    m, out = sol.m, []
    for n, (a, b, c, test) in spec.items():
        ia, ib = m.names.index(a), m.names.index(b)
        both = np.intersect1d(np.unique(m.T[m.B == ia]), np.unique(m.T[m.B == ib]))
        nodes = both[test(m.X[both])]
        if not len(nodes):
            raise ValueError(f'joint {n}: no common nodes')
        on = np.zeros(len(m.X), bool)
        on[nodes] = True
        el = np.flatnonzero((m.B == ia) & on[m.T].any(1))
        dN, w = sol._B(el)
        Bm = sol._strain(dN)
        DB = np.einsum('ij,egjk->egik', sol.model.mats[ia].D, Bm)
        Ke = np.einsum('egji,egjk,eg->eik', Bm, DB, w)
        dof = (3 * m.T[el][:, :, None] + np.arange(3)).reshape(len(el), 30)
        f = np.einsum('eij,cej->cei', Ke, sol.u.reshape(len(sol.cases), -1)[:, dof]).reshape(len(sol.cases), len(el), 10, 3)
        f = f * on[m.T[el]][None, :, :, None]
        r = m.X[m.T[el]] - np.asarray(c, float)
        out.append(np.concatenate([f.sum((1, 2)), np.cross(r[None], f).sum((1, 2))], 1))
    return np.array(out).reshape(len(spec), len(sol.cases), 6)


def keep(model, mesh, sols, file):
    """the results of one mesh, solved in several portions of cases (sols makes them one after the other)"""
    from scipy.spatial import cKDTree
    cases, U, Sg, Fs, jf, sf, area = [], [], [], [], [], [], {}
    for sol in sols:
        cases += sol.cases
        area |= {q['case']: q['area'] for q in sol.load}
        U.append(sol.u.astype(np.float64)), Sg.append(np.asarray(sol.sig, np.float32)), Fs.append(sol.f.reshape(len(sol.cases), -1))
        jf.append(joint_forces(sol, getattr(model, 'joints', {})))
        q = []
        for s in sol.sup:
            f = s['R'][:, s['nodes']] if 'R' in s else s['F']
            q.append(np.concatenate([f.sum(1), np.cross((mesh.X[s['nodes']] - s['centre'])[None], f).sum(1)], 1))
        sf.append(np.array(q).reshape(len(sol.sup), len(sol.cases), 6))
        last = sol
        sol.K = sol.P = sol.f = None
    import scipy.sparse as sp
    F = sp.csr_matrix(np.concatenate(Fs))
    U = np.concatenate(U)
    cc = np.asarray(F @ U.reshape(len(U), -1).T)
    X = mesh.X[last.rn]
    far = np.full((len(X), 2), 99.0)
    sup = [s['nodes'] for s in last.sup if s['kind'] != 'spring' and not s['quiet']]
    for k, n in enumerate((last.sharp, np.unique(np.concatenate(sup)) if sup else [])):
        if len(n):
            far[:, k] = cKDTree(mesh.X[n]).query(X)[0]
    info = dict(unknowns=last.ndof, elements=len(mesh.T), size=mesh.size, flat=len(mesh.flat), mats=model.mats, contact=mesh.contact, tied={t['name']: (t['area'], t['of']) for t in last.tied},
                joints=list(getattr(model, 'joints', {})), sup=[s['name'] for s in last.sup], area=area)
    np.savez(file, X=mesh.X, T=mesh.T, B=mesh.B, names=np.array(mesh.names), cases=np.array(cases), rt=last.rt, rn=last.rn, rb=last.rb, far=far, cc=cc, F=mesh.F, FB=mesh.FB, lines=mesh.edge_lines,
             jf=np.concatenate(jf, 1), sf=np.concatenate(sf, 1), info=np.array(info, dtype=object))
    np.save(file + '_u.npy', U)
    np.save(file + '_s.npy', np.concatenate(Sg))


@contextlib.contextmanager
def only_there(places, outside):
    """small elements only at the fine places (middle, radius, size). The mesh program has one lower limit for the whole part, here no element is smaller than 'outside' anywhere else"""
    import gmsh
    plain = gmsh.model.mesh.generate

    def size(dim, tag, x, y, z, h):
        return h if any(math.dist((x, y, z), p) < 1.3 * r for p, r, _ in places) else max(h, outside)

    def generate(dim=3):
        gmsh.model.mesh.setSizeCallback(size)
        return plain(dim)
    gmsh.model.mesh.generate = generate
    try:
        yield
    finally:
        gmsh.model.mesh.generate = plain


def mesh_of(model, size, smallest, refine=(), curvature=6, max_dof=290000, outside=None):
    """a mesh below max_dof unknowns. The mesh program fails at some sizes with thin rings, then the next size is tried. outside = smallest element away from the fine places"""
    from fea import make_mesh
    for k in range(14):
        try:
            with only_there(refine, outside) if outside else contextlib.nullcontext():
                m = make_mesh(model.bodies, model.sels(), size, refine=refine, curvature=curvature, smallest=smallest, bonds=model.bonds)
        except Exception as e:
            say(f'   size {size:.2f}: no mesh ({str(e).splitlines()[0][:90]})')
            size, smallest = size * (0.96 if k % 2 else 1.07), smallest * 1.03
            continue
        n = 3 * len(m.X)
        say(f'   {model.title}: {len(m.T)} elements, {n} unknowns, size {size:.2f}, {m.time:.0f} s' + (f', {len(m.flat)} flat elements' if len(m.flat) else ''))
        if n <= max_dof:
            return m
        q = min(max((n / max_dof) ** 0.5, 1.03), 1.4)
        if outside:                                                    # the fine places stay as fine as they were asked for
            size, outside = size * q, outside * q
            continue
        size, smallest = size * q, smallest * q
        refine = [(*r[:-1], r[-1] * q) if not hasattr(r[0], 'mask') else (r[0], r[1] * q, *r[2:]) for r in refine]
    raise RuntimeError(f'{model.title}: no mesh found')


def solve(model, file=None, portion=60, near=1.0, **size):
    from fea import Solution
    m = mesh_of(model, **size)
    loads, names = model.loads, list(dict.fromkeys(d['case'] for d in model.loads))

    def portions():
        for a in range(0, len(names), portion):
            model.loads = [d for d in loads if d['case'] in names[a:a + portion]]
            s = Solution(model, m, near)
            say(f'   solved in {s.time:.0f} s, {len(s.cases)} load cases')
            yield s
        model.loads = loads
    if file:
        return keep(model, m, portions(), file)
    return next(portions())


_open = {}


def basis(name, mesh=1):
    """unit results of a model, from the cache or new"""
    if (name, mesh) in _open:
        return _open[name, mesh]
    os.makedirs(CACHE, exist_ok=True)
    make, sizes = MODELS[name]
    f = os.path.join(CACHE, f'{name}_{mesh}_{stamp(name, sizes[mesh], VERSION.get(name, 1))}')
    if not os.path.exists(f + '_s.npy'):
        for old in glob.glob(os.path.join(CACHE, f'{name}_{mesh}_*')):
            os.remove(old)
        t = time.time()
        solve(make(), file=f, **sizes[mesh])
        say(f'   {name}, mesh {mesh}: {time.time() - t:.0f} s')
    _open[name, mesh] = Basis(f)
    return _open[name, mesh]


# ================================================================ small helpers for the models
def bx(x0, x1, y0, y1, z0, z1):
    from build123d import Box, Pos
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def tube(ro, ri, z0, z1):
    from build123d import Cylinder, Pos
    q = Pos(0, 0, (z0 + z1) / 2) * Cylinder(ro, z1 - z0)
    return q - Pos(0, 0, (z0 + z1) / 2) * Cylinder(ri, z1 - z0 + 1) if ri else q


def near(x=None, y=None, z=None, out=(), up=None):
    """all surface elements with their middle in this box. out: [(x, z, r)] places to leave out. up: (axis, least, most) of the normal"""
    from fea import Box

    class Near(Box):
        def mask(self, t):
            m = np.ones(len(t.c), bool)
            for i, q in enumerate(self.lim):
                if q is not None:
                    m &= (t.c[:, i] > min(q)) & (t.c[:, i] < max(q))
            for a, b, r in out:
                m &= np.hypot(t.c[:, 0] - a, t.c[:, 2] - b) > r
            if up:
                m &= (t.n[:, up[0]] > up[1]) & (t.n[:, up[0]] < up[2])
            return m
    return Near(x, y, z)


def turned(s, a, b):
    """range in the local frame -> world, s = 1 right, -1 left"""
    return tuple(sorted((s * a, s * b)))


UNITS = (('x', (1, 0, 0), (0, 0, 0)), ('y', (0, 1, 0), (0, 0, 0)), ('z', (0, 0, 1), (0, 0, 0)), ('A', (0, 0, 0), (1, 0, 0)), ('B', (0, 0, 0), (0, 1, 0)), ('C', (0, 0, 0), (0, 0, 1)))
BLK = 'yzABC'                                                          # what a block can carry: two forces, three moments


def six(m, sel, point, name, only='xyzABC', s=1):
    """six unit loads on one area, about a point. s = -1: directions of the left jaw"""
    t = np.array([s, s, 1.0])
    for k, F, M in UNITS:
        if k in only:
            m.remote(sel, point=point, F=t * F, M=t * M, case=name + k, name=name + k)


# ================================================================ the models
SHELL = {'params_body.WORD_H': 0}
# the whole body: screw holes, nut slots and one small outside round are left out, they are far from the stressed places or have steel in them. The pieces have them all
PLAIN = [('parts_body', q, '        pass' if q[4] == ' ' else '    pass') for q in (
    "    t.fillet(t.rim(yo), P.EDGE_r, 'Outside edge, small round', must=False)",
    "        self.p.hole(pts, _FLIP[into] if self.b else into, d, depth, name=name, **k)",
    "        p.hole([(x, -P.YO, z) for x, z in pos], '+y', 3.4, 40, head=6.6, name='M3 countersunk, long screws')",
    "        p.hole([(x, 0, z) for x, z in pos], '+y', 4.0, 4.7, name='M3 insert, long screws')",
    "    t.cut('xz', [circle(x, P.RAIL_Z, P.MOUTH[0]) for x in P.RAIL_X], P.RAIL_Y - 1, P.RAIL_Y + P.MOUTH[1], name='Room for melted plastic at the mouth')")]
PLAIN += [('parts_body', "          *k['z'], name='Slot for the M3 nut, small ribs hold it')", "          60.0, 60.1, name='Slot for the M3 nut, small ribs hold it')")]
LEDGE = [(y, x) for y in ((25.4, 33.0), (-33.0, -25.4)) for x in ((-36.0, -18.0), (-18.0, 0.0), (0.0, 18.0), (18.0, 36.0))]
SEAM = [(s, z) for s in (1, -1) for z in ((0.0, 14.0), (14.0, 28.0), (28.0, 40.0), (40.0, 52.0), (52.0, 64.0), (64.0, 82.0))]
SCREWS = [(s * x, z) for x, z in P.COLS for s in (1, -1)]
DOWELS = [(s * x, z) for x, z in P.PINS[:1] for s in (1, -1)]           # the lower two. The upper two have 0.1 of air in the rear shell, they carry nothing until the shells have moved that far
UPPER = [(s * x, z) for x, z in P.PINS[1:] for s in (1, -1)]


def cone_of(x, y, z):
    """what the M4 countersink takes out of a Foot Strip, x = its outside"""
    from build123d import Cone, Cylinder, Pos, Rot
    t, h = S.STRIP['t'], (S.SIDE_HEAD - S.SIDE_D) / 2
    s = 1 if x > 0 else -1
    return Pos(x - s * t / 2, y, z) * Rot(0, 90, 0) * Cylinder(S.SIDE_D / 2, t + 2) + Pos(x - s * (S.SCREW_SINK + h / 2), y, z) * Rot(0, 90 * s, 0) * Cone(S.SIDE_D / 2, S.SIDE_HEAD / 2, h) + Pos(x, y, z) * Rot(0, 90, 0) * Cylinder(S.SIDE_HEAD / 2, 2 * S.SCREW_SINK)


def on_cone(x, y, z):
    """the cone of a Foot Strip where the head of the M4 sits"""
    from fea import Box
    s = 1 if x > 0 else -1

    class Head(Box):
        def mask(self, t):
            q = np.hypot(t.c[:, 1] - y, t.c[:, 2] - z)
            return (q < S.SIDE_HEAD / 2 + .05) & (s * t.c[:, 0] > abs(x) - S.STRIP['t'] + .1) & (np.abs(t.n[:, 0]) > .3) & (np.abs(t.n[:, 0]) < .95)
    return Head()


def epoxy(m, strip, shell, s, t, swap=False):
    """the strip follows the walls of its pocket behind it, above it and at its end, over the gap that the epoxy fills. s = right or left, t = front or rear.
    swap: the walls follow the strip, for a strip that is held at the edge of its back face"""
    from fea import Plane
    k, z, e = S.STRIP, S.SIDE_Z + S.SIDE_UP, abs(S.SIDE_Y[0]) + S.STRIP['l'] / 2
    near_ = near(turned(s, 36.0, 40.5), turned(t, -1, 25), (-1, 11))
    for a, b, n in ((Plane(x=s * (S.FOOT_X - k['t'])), Plane(x=s * (S.FOOT_X - k['t'] - k['glue'])), 'behind'), (Plane(z=z + k['h'] / 2), Plane(z=z + k['h'] / 2 + k['gap']), 'above'), (Plane(y=t * e), Plane(y=t * (e + k['gap'])), 'end')):
        a, b = a.of(strip), b.of(shell) & near_
        m.tie(*((b, a) if swap else (a, b)), gap=.22, name=f'epoxy {n}, {strip}')


def strips(m, hold=True, cone=False):
    """cone: with the real countersink, held at the cone by the tight screw. Without: a plain hole, held like a pin"""
    from build123d import Cylinder, Pos, Rot
    from fea import Cyl
    k, z = S.STRIP, S.SIDE_Z + S.SIDE_UP
    for s in (1, -1):
        for y in S.SIDE_Y:
            n = f'Foot Strip {"right" if s > 0 else "left"} {"front" if y > 0 else "rear"}'
            m.add(n, bx(s * (S.FOOT_X - k['t']), s * S.FOOT_X, 0, math.copysign(abs(y) + k['l'] / 2, y), z - k['h'] / 2, z + k['h'] / 2) - (cone_of(s * S.FOOT_X, y, z) if cone else Pos(s * 38, y, z) * Rot(0, 90, 0) * Cylinder(S.SIDE_D / 2, 9)), '6061', **AL5)
            epoxy(m, n, 'Front Shell' if y > 0 else 'Back Shell', s, 1 if y > 0 else -1, swap=True)
            if cone:
                m.fix(on_cone(s * S.FOOT_X, y, z).of(n), name='M4 ' + n[11:])
            elif hold:
                m.cylinder(Cyl('x', at=(y, z), r=S.SIDE_D / 2, span=sorted((s * 37.0, s * 40.0))).of(n), radial=True, axial=True, name='M4 ' + n[11:])


def body(cone=False):
    """both shells, foot strips, rails, motor plate and a stiff motor. Rails and strips are glued to the plastic, the shells hold together only at the four long screws and the two lower dowels"""
    from build123d import Cylinder, Pos
    from fea import Model, Plane, Ring
    m = Model('Body of OLGA Rail')
    for n in ('Front Shell', 'Back Shell'):
        m.add(n, 'rail/parts_body.py:' + n, 'petcf', layers='y', holes=4.9, params=SHELL, patch=PLAIN)
    strips(m, cone=cone)
    for s, n in ((1, 'Rail right'), (-1, 'Rail left')):
        m.add(n, bx(-75, 75, s * D.RAIL_FRONT, s * D.RAIL_Y, ZB - 4.5, ZB + 4.5), 'steel', **HARD)
    z1 = P.FLOOR_Z
    plate = bx(-30, 30, -24.5, 24.5, z1 - D.MP_T, z1 - .1) - Pos(0, 0, 70) * Cylinder(D.MP_BORE, 20)
    e = D.MP_EAR[1] - D.MP_SCREW[1]
    for x, y in D.MP_SCREWS:
        plate += bx(x - 3.2, x + 3.2, math.copysign(20, y), y + math.copysign(e, y), z1 - D.MP_T, z1 - .1) + bx(x - 3.2, x + 3.2, math.copysign(24.2, y), y + math.copysign(e, y), z1 - .2, z1)
    m.add('Motor Plate', plate.solids()[0], '6061', **AL5)
    m.add('Motor', tube(26.4, 19.6, 58.0, D.M_RING), '6061')
    m.screws('Motor Plate', 'Motor', [Ring('z', at=(D.RING_R * math.cos(math.radians(a)), D.RING_R * math.sin(math.radians(a))), on=D.M_RING, r=(1.4, 2.6)) for a in D.RING_A])
    m.loose('Front Shell', 'Back Shell')
    m.screws('Front Shell', 'Back Shell', [Ring('y', at=q, on=0, r=(2.1, 3.9)) for q in SCREWS] + [Ring('y', at=q, on=0, r=(.6, 3.6)) for q in DOWELS])
    for s, r in ((1, 'R'), (-1, 'L')):
        rail = 'Rail right' if s > 0 else 'Rail left'
        for i, x in enumerate(POS):
            six(m, Plane(y=s * D.RAIL_FRONT).of(rail) & near(turned(s, x - 9.4, x + 9.4)), (s * x, s * YB, ZB), f'{r}{i}', BLK, s)
        m.remote(Plane(x=-s * P.XI) & near(None, turned(s, D.SPR_Y - 6, D.SPR_Y + 6), (D.SPR_Z - 6, D.SPR_Z + 6)), point=(-s * P.XI, s * D.SPR_Y, D.SPR_Z), F=(s, 0, 0), case='spring' + r)
        m.remote(Plane(x=s * P.STOP['x']) & near(None, turned(s, 12, 23), (74, 79.5)), point=s * np.array(STOP_AT['open']) * (1, 1, s), F=(s, 0, 0), case='open' + r)
        y, z = D.STOP_CLOSED['y'], D.STOP_CLOSED['z']
        m.remote(Plane(x=-s * WALL_IN) & near(None, turned(s, y[0] - .1, y[1] + .1), (z[0], z[1])), point=s * np.array(STOP_AT['closed']) * (1, 1, s), F=(-s, 0, 0), case='closed' + r)
    six(m, Plane(z=58.0).of('Motor'), (0, 0, ZR), 'motor')
    for i, (y, x) in enumerate(LEDGE):
        m.force(Plane(z=S.LEDGE_Z, side=-1).of('Front Shell' if y[0] > 0 else 'Back Shell') & near(x, y), (0, 0, 1), case=f'foot{i}')
    for i, (s, z) in enumerate(SEAM):
        q = Plane(y=0.0) & near((s * 20, s * 81), None, z, out=[(*c, 5.2) for c in SCREWS + DOWELS])
        m.force(q.of('Front Shell'), (0, 1, 0), case=f'seam{i}')
        m.force(q.of('Back Shell'), (0, -1, 0), case=f'seam{i}')
    J = {}
    for s, r, f in ((1, 'right', 'Front Shell'), (-1, 'left', 'Back Shell')):
        for x in D.RAIL_HOLES:
            J[f'rail {r} {s * x:+.0f}'] = ('Rail ' + r, f, (s * x, s * D.RAIL_Y, ZB), lambda q, a=s * x: np.abs(q[:, 0] - a) <= (10.0 if abs(a) < 69 else 11))
    for n, pts, rr in (('long screw', SCREWS, 4.0), ('dowel', DOWELS, 3.7)):
        for x, z in pts:
            J[f'{n} {x:+.1f} {z:.1f}'] = ('Front Shell', 'Back Shell', (x, 0, z), lambda q, x=x, z=z, rr=rr: np.hypot(q[:, 0] - x, q[:, 2] - z) <= rr)
    for x, y in D.MP_SCREWS:
        J[f'plate screw {x:+.1f} {y:+.1f}'] = ('Motor Plate', 'Front Shell' if y > 0 else 'Back Shell', (x, y, z1), lambda q, x=x, y=y: np.hypot(q[:, 0] - x, q[:, 1] - y) <= 9)
    m.joints = J
    return m


def jaw():
    """right jaw, closed, with its rack (joined at three screws) and the steel part of two blocks (joined at eight shims). Weak springs only stop it from flying away, all loads together are in balance"""
    from fea import Model, Plane, Rect, Ring
    m = Model('Jaw of OLGA Rail')
    m.add('Jaw', 'rail/parts_drive.py:Jaw', '6061')
    x0, x1 = D.RACK_X - D.RACK_L / 2, D.RACK_X + D.RACK_L / 2
    y0, y1, (z0, z1) = D.RACK_Y + 1.25, D.RACK_BACK, D.RACK_Z
    m.add('Rack', bx(x0, x1, y0, y1, z0, z1), 'steel', **HARD)
    m.screws('Jaw', 'Rack', [Ring('z', at=(x, D.RACK_SCREW_Y), on=z1, r=(1.35, 2.2)) for x in D.RACK_HOLES])
    J = {f'rack screw {x:+.0f}': ('Rack', 'Jaw', (x, D.RACK_SCREW_Y, z1), lambda q, x=x: np.abs(q[:, 0] - x) < 5) for x in D.RACK_HOLES}
    ya = D.JAW_Y[1]
    for i, x in enumerate(C0):
        n = f'Block {i + 1}'
        m.add(n, bx(x - 9.45, x + 9.45, ya, ya + 8, ZB - 10, ZB + 10) - bx(x - 10, x + 10, ya + 3.5, ya + 9, ZB - 4.6, ZB + 4.6), 'steel', **HARD)
        q = [(x + a * D.BLK_HOLE[0], ZB + b * D.BLK_HOLE[1]) for a in (1, -1) for b in (1, -1)]
        m.screws('Jaw', n, [Ring('y', at=c, on=ya, r=(1.72, 3.0)) for c in q])
        for a, b in q:
            J[f'block screw {a:+.0f} {b:.1f}'] = (n, 'Jaw', (a, ya, b), lambda q, a=a, b=b: np.hypot(q[:, 0] - a, q[:, 2] - b) < 3.3)
        balls = [Rect('z', on=ZB + t * 4.6, x=(x - 9.4, x + 9.4), y=(ya + 4, ya + 7)).of(n) for t in (1, -1)]
        for t, q in enumerate(balls):
            m.spring(q, (30, 30, 30), name=f'hold {i}{t}')
        six(m, balls[0] | balls[1], (x, YB, ZB), f'b{i}', BLK)
    for i, o in enumerate(OPEN):
        xp = -o / 2
        q = Rect('y', on=y0, x=(max(x0 + .3, xp - 3), min(x1 - .3, xp + 3)), z=(z0 + .5, z1 - .5))
        six(m, q, (xp, D.RP, ZR), f'mesh{i}', 'xy')
    m.remote(Plane(x=x1).of('Rack'), point=(x1, *STOP_AT['open'][1:]), F=(-1, 0, 0), case='open')
    m.remote(Plane(x=D.JAW_X[0]).of('Jaw') & near(None, (16, 20), (87, 99)), point=(D.JAW_X[0], *STOP_AT['closed'][1:]), F=(1, 0, 0), case='closed')
    m.remote(Plane(y=D.NOSE['y'][1]).of('Jaw') & near((25, 36), None, (84.8, 98)), point=(D.SPR_MOV_X, D.SPR_Y, D.SPR_Z), F=(-1, 0, 0), case='spring')
    six(m, Rect('z', on=D.SEAT_Z, x=(D.SEAT_X0 + .4, D.GROOVE_X - 3.3), y=(-D.SEAT_Y + .4, D.SEAT_Y - .4)), tuple(S0), 'seat')
    m.joints = J
    return m


def finger(L, heel=False):
    """hard finger, held by its washer, its seat and the cross key as in dev/simulation/finray/hard_final.py. heel: the seat pushes only at the rear end (x > 24), for forces that are larger than the screw can hold down"""
    sys.path.append(os.path.join(ROOT, 'dev', 'simulation', 'finray'))
    import hard_final as H
    from fea import Box, Model, Plane, Ring
    m = Model(f'Hard finger {L}' + (', seat at the heel only' if heel else ''))
    m.add('Finger', f'common/fingers.py:Hard Finger {L}', 'petcf', layers='y')
    if heel:
        m.fix(Ring('z', at=(13.86, 0), on=8.5, r=(2.75, 5.0)), name='washer')
        m.slide(Plane(z=0.0) & Box(x=(24, None)), name='seat')
        m.slide(Plane(x=32.95) & Box(z=(None, 0)), name='cross key, back')
    else:
        H.supports(m)
    six(m, Plane(x=2.0) & Box(z=(L - 12, None)), (0, 0, L - 5.0), 'pad')
    m.force(Plane(z=float(L)), (0, 0, 1), case='end')
    up = 0 if L == 62 else 17.3
    m.fine = [((x, s * y, z + up), 2.5, .6) for x, y, z in H.EXIT for s in (1, -1)] + [((3.5, y, H.GROOVE_Z[L][1] - 2.5), 2.2, .7) for y in (-8, 0, 8, 13)]
    return m


def plate():
    """the real motor plate, held at the shell round its four M3, with a stiff motor at three M2.5"""
    from fea import Model, Plane, Ring
    m = Model('Motor Plate of OLGA Rail')
    m.add('Motor Plate', 'rail/parts_drive.py:Motor Plate', '6061', **AL5)
    m.add('Motor', tube(26.4, 19.6, 58.0, D.M_RING), 'steel')
    q = [(D.RING_R * math.cos(math.radians(a)), D.RING_R * math.sin(math.radians(a))) for a in D.RING_A]
    m.screws('Motor Plate', 'Motor', [Ring('z', at=c, on=D.M_RING, r=(1.5, 2.6)) for c in q])
    for x, y in D.MP_SCREWS:
        m.fix(Plane(z=D.MP_TOP).of('Motor Plate') & near((x - 3.3, x + 3.3), (y - 3.5, y + 3.5)), name=f'M3 {x:+.1f} {y:+.1f}')
    six(m, Plane(z=58.0).of('Motor'), (0, 0, ZR), 'motor')
    m.joints = {f'motor screw {i + 1}': ('Motor Plate', 'Motor', (*c, D.M_RING), lambda p, c=c: np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]) < 3) for i, c in enumerate(q)}
    return m


GLUE = [74.35 + 1.86 * i for i in range(6)]                            # five rings of the glue, from below


def hub():
    """hub with the gear glued on, held at the three M2.5 of the motor disc and in its recess. The gear is a plain steel ring without teeth"""
    from fea import Cyl, Model, Ring
    m = Model('Hub of OLGA Rail')
    m.add('Hub', 'rail/parts_drive.py:Hub', '6061')
    m.add('Gear', tube(10.75, 5.9825, D.RACK_Z[0], D.HUB_Z[2] - .6), 'steel', **HARD)
    q = [(D.DISC_R * math.cos(math.radians(a)), D.DISC_R * math.sin(math.radians(a))) for a in D.DISC_A]
    for i, c in enumerate(q):
        m.fix(Ring('z', at=c, on=D.M_DISC, r=(1.4, 2.7)).of('Hub'), name=f'M2.5 {i + 1}')
    m.slide(Cyl('z', at=(0, 0), r=D.HUB['boss'][0], span=(69.9, 71.5)).of('Hub'), name='boss in the motor')
    m.screws('Hub', 'Gear', [Cyl('z', at=(0, 0), r=5.9825, span=(74.3, 83.4))])
    six(m, Cyl('z', at=(0, 0), r=10.75).of('Gear'), (0, 0, ZR), 'gear')
    m.joints = {f'glue {i + 1}': ('Gear', 'Hub', (0, 0, (a + b) / 2), lambda p, a=a, b=b: (p[:, 2] > a - .05) & (p[:, 2] <= b + 1e-6) & (np.hypot(p[:, 0], p[:, 1]) < 6.1)) for i, (a, b) in enumerate(zip([74.2] + GLUE[1:-1], GLUE[1:-1] + [83.5]))}
    return m


def robot():
    """the robot plate, clamped round its four M6 (heads above, robot flange below), pulled at its four M4 threads"""
    from fea import Cyl, Model, Plane, Ring
    m = Model('Robot Plate')
    m.add('Robot Plate', 'common/olga_shared_parts.py:Robot Plate', '6061', holes=0)
    for i, c in enumerate(S.M6):
        m.fix(Ring('z', at=c, on=S.M6_SEAT, r=(3.3, 5.0)) | Ring('z', at=c, on=0.0, r=(3.3, 6.0)), name=f'M6 {i + 1}')
    for s in (1, -1):
        for y in S.SIDE_Y:
            n = f'{"right" if s > 0 else "left"} {"front" if y > 0 else "rear"} '
            six(m, Cyl('x', at=(y, S.SIDE_Z), r=1.65, span=sorted((s * 29.8, s * 35.2))), (s * 38.0, y, S.SIDE_Z), n, 'xyz')
    for i, (y, x) in enumerate(LEDGE):
        m.force(Plane(z=S.PLATE['t']) & near(x, y), (0, 0, -1), case=f'foot{i}')
    return m


def nose():
    """Nose, held at its two inserts, pulled by the springs at the seat of the screw head in its end face"""
    from fea import Cyl, Model
    m = Model('Nose of OLGA Rail')
    m.add('Nose', 'rail/parts_drive.py:Nose', 'petcf', layers='x')
    for z in D.NOSE_SCREW[1]:
        m.fix(Cyl('y', at=(D.NOSE_SCREW[0], z), r=2.05, span=(10.3, 14.9)), name=f'insert z {z:g}')
    m.force(near((32.5, 36.0), (D.SPR_Y - 3.4, D.SPR_Y + 3.4), (D.SPR_Z - 3.4, D.SPR_Z + 3.4), up=(0, .2, .95)), (-1, 0, 0), case='spring')
    return m


def plug():
    """Spring Plug, held at its insert, pulled at the lower flanks of its ridges"""
    from fea import Cyl, Model
    q = D.PLUG
    m = Model('Spring Plug of OLGA Rail')
    m.add('Spring Plug', 'rail/parts_drive.py:Spring Plug', 'petcf', layers='z')
    m.fix(Cyl('z', at=(0, 0), r=2.0, span=(0, 4.4)), name='insert')

    def flank(r0, r1, z0, z1):
        from fea import Box

        class Flank(Box):
            def mask(self, t):
                r = np.hypot(t.c[:, 0], t.c[:, 1])
                return (r > r0) & (r < r1) & (t.c[:, 2] > z0) & (t.c[:, 2] < z1) & (t.n[:, 2] < -.2)
        return Flank()
    m.force(flank(q['r1'] - .15, 7, .6, q['l1']), (0, 0, 1), case='K44')
    m.force(flank(q['r2'] - .15, 4, q['l1'] + .2, 9.4), (0, 0, 1), case='K17')
    return m


def deck():
    """Deck, lies on the two closed end walls: at the left end only its front half, at the right end only its rear half, the other halves are open for the jaws. Touched in the middle or pushed at a tongue"""
    from fea import Model, Plane, Rect
    m = Model('Deck of OLGA Rail')
    m.add('Deck', 'rail/parts_drive.py:Deck', '6061', **AL5)
    z0, z1 = D.DECK_Z
    for s, n in ((-1, 'left'), (1, 'right')):
        m.spring(Rect('z', on=z0, x=turned(s, 75.5, 76.0), y=turned(s, .9, -14.2)), (0, 0, 1e4), name='end wall ' + n)       # only the inner edge of the wall and a stiff spring, so the end of the deck is free to tilt
    m.slide(Plane(y=D.DECK_Y) & near((-40, 80)), name='lip of the shell')
    m.spring(Plane(z=z0), (5, 5, 1e-4), name='weak, only sideways')
    m.force(Rect('z', on=z1, x=(-10, 10), y=(-8, 8)), (0, 0, -1), case='thumb')
    c = D.DECK_CLICK
    m.force(near((c['x'] - 2.5, c['x'] + 2), (-15.2, -14.2)), (0, 1, 0), case='tongue')
    return m


# ---------------------------------------------------------------- pieces: the real shell with all its holes, cut out and held at the cut, for places that are too fine for the whole body
def _piece(n, b, **k):
    from fem_local import piece
    return piece(n, bx(*b), **k)


def open_end():
    """end wall with the pocket of the open stop, as in mechanical/rail/fem_local.py"""
    from fea import Model, Plane
    m = Model('Wall behind the open stop')
    m.add('Front Shell', _piece('Front Shell', (48, 81, 0, 37, 58, 110)), 'petcf', layers='y')
    m.fix(Plane(x=48), name='cut')
    m.remote(Plane(x=P.STOP['x']) & near(None, (12.2, 22.6), (74.2, 79.2)), point=STOP_AT['open'], F=(1, 0, 0), case='stop')
    return m


def closed_end():
    """Only to compare shapes of the wall quickly, no row of the table uses it: held at the cuts it gives up to 1.7 times the stress of the whole body.
    the other end wall with the closed stop and the screw of the Spring Plug, which hangs with its countersunk head in this wall"""
    from fea import Model, Plane
    m = Model('Wall behind the closed stop')
    m.add('Front Shell', _piece('Front Shell', (-81, -48, 0, 37, 58, 110)), 'petcf', layers='y')
    m.fix(Plane(x=-48), name='cut')
    y, z = D.STOP_CLOSED['y'], D.STOP_CLOSED['z']
    m.remote(Plane(x=-WALL_IN) & near(None, y, z), point=STOP_AT['closed'], F=(-1, 0, 0), case='stop')
    m.force(near((-79.95, -78.2), (D.SPR_Y - 3.4, D.SPR_Y + 3.4), (D.SPR_Z - 3.4, D.SPR_Z + 3.4), up=(0, -.95, -.2)), (1, 0, 0), case='spring')
    return m


def lip():
    """the lip above the rail, a thumb on its edge"""
    from fea import Model, Plane, Rect
    m = Model('Lip over the rail')
    m.add('Front Shell', _piece('Front Shell', (-40, 40, 0, 37, 84, 110)), 'petcf', layers='y')
    m.fix(Plane(z=84), name='cut')
    m.force(Rect('z', on=P.TOP_Z, x=(-10, 10), y=(P.LIP_Y + .1, 22.6)), (0, 0, -1), case='thumb')
    return m


FOOT_PLAY = S.PLAY                                                     # air between the robot plate and the inside of the foot, each side
PRESS = [(y, z) for y in ((0.5, 6.0), (6.0, 9.5), (9.5, 14.5), (14.5, 18.0), (18.0, 23.5)) for z in ((0.3, 4.0), (4.0, 7.8))]


def foot(which, load='short'):
    """the wall round one side screw with its Foot Strip and countersink, right side, held at the cuts. The strip is glued with its back, its top and its end, over the real gap of its pocket.
    One screw pulls on the cone, the robot plate can push back at ten places of the inside"""
    from fea import Model, Plane
    t = 1 if which == 'front' else -1
    m = Model(f'Foot round one side screw, {which}')
    n = 'Front Shell' if t > 0 else 'Back Shell'
    m.add(n, _piece(n, (28, 41, 0, t * 37, 0, 34)), 'petcf', layers='y', load=load)
    y, z, q = t * abs(S.SIDE_Y[0]), S.SIDE_Z + S.SIDE_UP, S.STRIP
    m.add('Foot Strip', bx(40 - q['t'], 40, 0, t * (abs(y) + q['l'] / 2), z - q['h'] / 2, z + q['h'] / 2) - cone_of(40.0, y, z), '6061', **AL5)
    epoxy(m, 'Foot Strip', n, 1, t)
    m.fix(Plane(z=34).of(n), name='cut above')
    m.fix(Plane(x=28).of(n), name='cut beside')
    m.remote(on_cone(40.0, y, z).of('Foot Strip'), point=(38.5, y, z), F=(-1, 0, 0), case='screw')
    xi = S.PLATE['x'] + S.PLAY
    for i, (a, b) in enumerate(PRESS):
        m.force(Plane(x=xi).of(n) & near(None, turned(t, *a), b, out=[]), (1, 0, 0), case=f'press{i}')
    return m


VERSION = {'jaw': 3, 'foot_front': 4, 'foot_rear': 4, 'foot_front_held': 4, 'foot_rear_held': 4, 'deck': 2, 'closed_end': 2} | {n: 5 for n in ('body', 'body_window', 'body_end', 'body_pocket', 'body_stop', 'body_rail', 'body_seat', 'body_foot', 'body_seam')}
_two = lambda *b: [(tuple(m * c for m, c in zip((s, s, 1), p)), r, h) for p, r, h in b for s in (1, -1)]
FINE = {'body_window': _two(((77.0, 22.9, 83.0), 6.0, .9)),                                    # lower corner of the side window
        'body_end': _two(((-75.5, 15.5, 100.5), 7.0, 1.0)),                                     # closed end wall at the slot of the deck, with the pocket for the springs
        'body_pocket': _two(((-76.2, 9.4, 97.6), 4.5, .7)),                                    # closed end wall: ceiling of the pocket for the springs
        'body_stop': _two(((-66.0, 16.5, 107.0), 5.0, 1.1), ((-79.8, 15.6, 94.0), 5.0, 1.1)),   # closed end wall: other end of the slot, outside behind the stop
        'body_rail': _two(((-73.8, 26.3, 90.2), 4.5, 1.0), ((-73.5, 27.4, 100.0), 4.0, 1.0)),   # closed end wall: corners where the groove of the rail ends beside the thicker wall
        'body_seat': _two(((45.0, 24.0, 75.0), 8.0, 1.4)),                                      # pocket in the solid cheek behind the racks
        'body_foot': [((38.5, 5.5 * s, 20.5), 6.0, 1.1) for s in (1, -1)] + [((38.5, 12.5 * s, 5.5), 6.5, 1.1) for s in (1, -1)],       # beside the USB window and round the side screws, right wall
        'body_seam': _two(((71.0, -.5, 71.5), 5.0, 1.2), ((-74.0, 1.5, 73.5), 5.0, 1.2))}       # lower corner of the end walls at the joint of the shells. Places where the coarse body shows its highest values: (middle, radius, size)
OUTSIDE = {'closed_end': (D.SPR_Y, D.SPR_Z, 5.15)} | {f'foot_{w}{h}': (s * S.SIDE_Y[0], S.SIDE_Z + S.SIDE_UP, 7.0) for w, s in (('front', 1), ('rear', -1)) for h in ('', '_held')}       # y, z, radius: squeezed between screw head and the part behind it, counted as a joint and not as free material
ROOT_ = (0.0, 19.8, 84.6)                                               # root of the neck of the jaw beside a rack screw
MODELS = {
    'body': (body, (dict(size=9.0, smallest=2.6, curvature=5, max_dof=215000), dict(size=6.6, smallest=2.0, curvature=5, max_dof=290000, portion=40))),
    'jaw': (jaw, (dict(size=3.4, smallest=.8, curvature=8, max_dof=150000, refine=[(ROOT_, 3.0, .8)]), dict(size=2.6, smallest=.5, curvature=10, max_dof=290000, refine=[(ROOT_, 3.0, .45)]))),
    'finger62': (lambda: finger(62), (dict(size=3.0, smallest=.6, max_dof=140000), dict(size=2.0, smallest=.4, curvature=9, max_dof=290000))),
    'finger80': (lambda: finger(80), (dict(size=3.4, smallest=.6, max_dof=140000), dict(size=2.2, smallest=.4, curvature=9, max_dof=290000))),
    'heel62': (lambda: finger(62, True), (dict(size=3.0, smallest=.6, max_dof=140000), dict(size=2.0, smallest=.4, curvature=9, max_dof=290000))),
    'heel80': (lambda: finger(80, True), (dict(size=3.4, smallest=.6, max_dof=140000), dict(size=2.2, smallest=.4, curvature=9, max_dof=290000))),
    'plate': (plate, (dict(size=2.6, smallest=.6, curvature=8, max_dof=120000), dict(size=1.6, smallest=.35, curvature=12, max_dof=280000))),
    'hub': (hub, (dict(size=2.2, smallest=.4, curvature=10, max_dof=120000), dict(size=1.4, smallest=.25, curvature=14, max_dof=280000))),
    'robot': (robot, (dict(size=4.0, smallest=.8, curvature=8, max_dof=120000), dict(size=2.6, smallest=.5, curvature=12, max_dof=280000))),
    'nose': (nose, (dict(size=2.0, smallest=.4, curvature=8, max_dof=120000), dict(size=1.2, smallest=.25, curvature=12, max_dof=280000))),
    'plug': (plug, (dict(size=1.2, smallest=.2, curvature=10, max_dof=150000), dict(size=.7, smallest=.12, curvature=14, max_dof=280000))),
    'deck': (deck, (dict(size=2.4, smallest=.5, curvature=8, max_dof=120000), dict(size=1.5, smallest=.3, curvature=12, max_dof=280000))),
    **{n: (f, (dict(size=2.8, smallest=.7, curvature=6, max_dof=150000), dict(size=1.9, smallest=.45, curvature=8, max_dof=290000))) for n, f in (('open_end', open_end), ('lip', lip), ('foot_rear', lambda: foot('rear')), ('foot_front', lambda: foot('front')), ('foot_rear_held', lambda: foot('rear', 'held')), ('foot_front_held', lambda: foot('front', 'held')))},
}
_slot = [((-75.5, 15.5, 100.5), 7.0)]                                    # end of the slot for the deck
MODELS['closed_end'] = (closed_end, (dict(size=2.6, smallest=.7, curvature=6, max_dof=180000, refine=[(*_slot[0], 1.1)]), dict(size=2.0, smallest=.45, curvature=8, max_dof=290000, refine=[(*_slot[0], .7)])))
for _k, _v in FINE.items():                                              # two meshes: elements of 1.5 times this size in the fine places, and of this size
    MODELS[_k] = ((lambda: body(True)) if _k == 'body_foot' else body, tuple(dict(size=14.0, smallest=round(min(r[2] for r in _v) * q_, 2), outside=3.8, curvature=5, max_dof=225000, portion=30, refine=[(p, r, round(h * q_, 2)) for p, r, h in _v]) for q_ in (1.5, 1.0)))

# ================================================================ forces: springs, stops, and the whole hand as one system
def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


_calc = quiet(__import__, 'calc')                                      # spring forces, masses, screws: the same numbers as the design
F_spr = _calc.F_spr
MOTION = json.load(open(os.path.join(RAIL, 'motion.json'), encoding='utf8'))


def one_finger(o):
    """force on a finger that is blocked alone, at the torque limit of motion.json: motor and both springs"""
    T = np.interp(o, *np.array(MOTION['torque_limit_one_printed_finger']).T)
    return T * 1000 * _calc.EFF / D.RP + 2 * F_spr(o)


def hit(end, rpm, Nm):
    """force on a rubber stop (N) when a jaw arrives with this speed and the motor keeps pushing, as in calc.py. At the closed end the spring pushes too"""
    q, t = (D.STOP_OPEN if end == 'open' else D.STOP_CLOSED), RUBBER[end]
    A = (q['y'][1] - q['y'][0]) * (q['z'][1] - q['z'][0])
    m = _calc.J / (D.RP / 1000) ** 2 / 2 + _calc.M_JAW
    E = .5 * m * (2 * math.pi * D.RP * rpm / 60 / 1000) ** 2
    push = Nm * 1000 * _calc.EFF / 2 / D.RP + (-F_spr(140) if end == 'open' else F_spr(0))
    if not rpm:
        return push
    x = e = F = 0.0
    while e < E + push * x / 1000 and x < .8 * t:
        x += .001
        F = 45.0 * A * (x / t) * (1 + 1.5 * x / t)
        e += F * .001 / 1000
    return F


JPT = {'mesh': lambda i: (-OPEN[i] / 2, D.RP, ZR), 'spring': (D.SPR_MOV_X, D.SPR_Y, D.SPR_Z), 'open': (D.RACK_X + D.RACK_L / 2, *STOP_AT['open'][1:]), 'closed': (D.JAW_X[0], *STOP_AT['closed'][1:])}


def rigid(name):
    """force and moment about S0 of one unit load of the jaw. The same six numbers give its movement when the jaw moves as a stiff body"""
    k = {q: (np.array(F, float), np.array(M, float)) for q, F, M in UNITS}
    if name[0] == 'b' and name[1] in '01':
        p, (F, M) = (C0[int(name[1])], YB, ZB), k[name[2]]
    elif name.startswith('mesh'):
        p, (F, M) = JPT['mesh'](int(name[4])), k[name[5]]
    elif name.startswith('seat'):
        p, (F, M) = S0, k[name[4]]
    else:
        p, F, M = JPT[name], np.array([1.0 if name == 'closed' else -1.0, 0, 0]), np.zeros(3)
    return np.concatenate([F, M + np.cross(np.array(p) - S0, F)])


def presses(B, load, contacts):
    """forces of the robot plate under the foot and between the two shells: they push only"""
    i = [B.ix[k] for k in contacts]
    C = B.cc[np.ix_(i, i)] + np.diag([1 / 60000.0] * len(i))                # 60 kN/mm: skin of the plastic under one patch
    C, w, p = (C + C.T) / 2, B.moves(load)[i], np.zeros(len(i))
    for _ in range(4000):
        old = p.copy()
        for j in range(len(i)):
            p[j] = max(0.0, p[j] - (w[j] + C[j] @ p) / C[j, j])
        if np.abs(p - old).max() < 1e-4:
            break
    return {k: v for k, v in zip(contacts, p) if v > 0}


def hand(o, right=None, left=None, stop=None, push=(0.0, 0.0), springs=True, mesh=(1, 1), stiff_body=False):
    """forces in the whole hand at the opening o. right, left = (F, point): force on this finger, both in the local frame of the jaw (outward, front of this half, up), point from the pad line.
    stop = 'open' or 'closed', push = force of the two jaws on their stops. Returns the loads of both jaws, of the body and the movement of the fingertips"""
    J, B = basis('jaw', mesh[0]), basis('body', mesh[1])
    k, Fs = OPEN.index(o), F_spr(o) if springs else 0.0
    side = {}
    body = {}
    for r, s, q, N in (('R', 1, right, push[0]), ('L', -1, left, push[1])):
        F, pt = (np.array(v, float) for v in (q or ((0, 0, 0), S0)))
        jl = {'seat' + c: v for c, v in zip('xyzABC', np.concatenate([F, np.cross(pt - S0, F)]))}
        Px = Fs - F[0] + (N if stop == 'open' else -N if stop == 'closed' else 0)
        jl |= {f'mesh{k}x': Px, f'mesh{k}y': abs(Px) * T20, 'spring': Fs}
        body |= {'spring' + r: Fs}
        if stop:
            jl[stop], body[stop + r] = N, N
        for c, v in zip('xyC', (-s * Px, -s * abs(Px) * T20, 12 * Px)):     # the gear hands the forces of both racks to the motor
            body['motor' + c] = body.get('motor' + c, 0.0) + v
        ib = [POS.index(c + o / 2) for c in C0]
        side[r] = dict(s=s, F=F, pt=pt, jl=jl, Px=Px, names=[f'{r}{i}{c}' for i in ib for c in BLK], own=[f'b{j}{c}' for j in (0, 1) for c in BLK])
    comp = np.array(2 * [1 / K_BLOCK, 1 / K_BLOCK, 1 / KROLL, 1 / KTURN, 1 / KTURN])
    G = np.array([rigid(n) for n in side['R']['own']])                       # 10 x 6
    Jb = [J.ix[n] for n in side['R']['own']]
    Bi = [B.ix[n] for r in 'RL' for n in side[r]['names']]
    mot = [B.ix['motor' + c] for c in 'xyC']
    cb = B.cc * (0.0 if stiff_body else 1.0)
    contacts = [c for c in B.cases if c.startswith(('foot', 'seam'))]
    press = {}
    old = np.zeros(20)
    for _ in range(40):
        vb = B.vec(body | press)
        A, y = np.zeros((32, 32)), np.zeros(32)
        for n, r in enumerate('RL'):
            q, a = side[r], 10 * n
            vj = J.vec(q['jl'])
            row = slice(16 * n, 16 * n + 10)
            A[row, a:a + 10] -= J.cc[np.ix_(Jb, Jb)] + np.diag(comp)
            A[row, 20 + 6 * n:26 + 6 * n] = G
            A[row, :20] -= cb[np.ix_(Bi[a:a + 10], Bi)]
            y[row] = cb[Bi[a:a + 10]] @ vb - J.cc[Jb] @ vj
            m, im = J.ix[f'mesh{k}x'], 16 * n + 10                           # the teeth keep the jaw where the motor is
            t = np.array([q['s'], 0, -12.0])
            A[im, a:a + 10] -= J.cc[m, Jb]
            A[im, 20 + 6 * n:26 + 6 * n] = rigid(f'mesh{k}x')
            A[im, :20] -= t @ cb[np.ix_(mot, Bi)]
            y[im] = t @ cb[mot] @ vb - q['Px'] / K_GEAR - J.cc[m] @ vj
            E = sum(v * rigid(c) for c, v in q['jl'].items())
            A[im + 1:im + 6, a:a + 10] = G[:, 1:].T
            y[im + 1:im + 6] = E[1:]
        w = 1 / np.abs(A).max(1)
        cs = 1 / np.abs(A * w[:, None]).max(0)
        x = np.linalg.solve(A * w[:, None] * cs, y * w) * cs
        p = x[:20]
        load = body | {n: v for n, v in zip([n for r in 'RL' for n in side[r]['names']], p)}
        if np.abs(p - old).max() < .02:
            break
        old = p
        press = presses(B, load, contacts)
    out = dict(o=o, body=load | press, press=press, k=k)
    for n, r in enumerate('RL'):
        q = side[r]
        jl = q['jl'] | {c: -v for c, v in zip(q['own'], p[10 * n:10 * n + 10])}
        g = x[20 + 6 * n:26 + 6 * n]
        w = J.moves(jl)[[J.ix['seat' + c] for c in 'xyzABC']]
        arm = q['pt'] - S0
        out[r] = dict(load=jl, block=p[10 * n:10 * n + 10].reshape(2, 5), Px=q['Px'], F=q['F'], pt=q['pt'], tip=g[:3] + w[:3] + np.cross(g[3:] + w[3:], arm))
    return out


def at_finger(F, pt, L=62):
    """loads of the finger model for a force on its pad, point from the pad line, height above the flange"""
    F, r = np.array(F, float), np.array(pt, float) - (0, 0, D.SEAT_Z)
    if F[2] and not F[:2].any():
        return {'end': F[2]}
    return {'pad' + c: v for c, v in zip('xyzABC', np.concatenate([F, np.cross(r - (0, 0, L - 5.0), F)])) if v}


# ================================================================ stress of a part
EDGE = 1.0                                                             # closer than this to an edge without a radius, a joint or a support a stress has no true value
SKIP = ('Motor',)
GROUP = {f'Foot Strip {a} {b}': 'Foot Strips' for a in ('right', 'left') for b in ('front', 'rear')} | {'Foot Strip': 'Foot Strips', 'Rail right': 'Rails', 'Rail left': 'Rails', 'Block 1': 'Blocks', 'Block 2': 'Blocks', 'Finger': None}


def judge(mt, s, kind):
    """{name: (stress at every point, allowed, yield)}"""
    from materials import von_mises
    if not mt.printed:
        a = mt.d['allow'] if kind != 'accident' else mt.yield_
        return {'von Mises': (von_mises(s), a, mt.yield_)}
    q, lim = mt.judge(s), LIMITS[kind]
    return {'along': (q['along layers'] * mt.along, lim[0], LIMITS['accident'][0]), 'across': (q['across layers'] * mt.across, lim[1], LIMITS['accident'][1])}


def region(name, B):
    """nodes of a model that count: only the fine places in a fine model, everything else in the coarse one"""
    if not hasattr(B, 'reg'):
        X, ball = B.X[B.rn], lambda p, r: np.linalg.norm(X - np.asarray(p), axis=1) < .85 * r
        if name in FINE:
            B.reg = np.any([ball(p, r) for p, r, _ in FINE[name]], axis=0)
        else:
            B.reg = np.ones(len(X), bool)
            for k, v in FINE.items():
                if k.split('_')[0] == name:
                    for p, r, _ in v:
                        B.reg &= ~ball(p, r)
        if name != 'body_foot':                                        # the strips are judged only with their countersink
            B.reg &= ~np.isin(B.rb, [i for i, n in enumerate(B.names) if n.startswith('Foot Strip ')])
    return B.reg


def name_of(B):
    return next((n for (n, _), b in _open.items() if b is B), '')


def stress(B, load, kind='short', edge=EDGE, where=None):
    """{(part, kind of stress): highest stress in the free material, highest stress at edges, joints and supports with the free stress within 3 mm of it, allowed stress}"""
    s = B.mix(B.s, load)
    free = (B.far[:, 0] > edge) & (B.far[:, 1] > edge)
    if name_of(B) in OUTSIDE:
        y, z, r = OUTSIDE[name_of(B)]
        free &= np.hypot(B.X[B.rn][:, 1] - y, B.X[B.rn][:, 2] - z) > r
    out = {}
    for b, name in enumerate(B.names):
        if name in SKIP:
            continue
        k = np.flatnonzero((B.rb == b) & (True if where is None else where))
        if not len(k):
            continue
        for w, v in judge(B.info['mats'][b], s[k], kind).items():
            z = dict(allowed=v[1], yields=v[2])
            for zone, on in (('free', free[k]), ('edge', ~free[k])):
                if on.any():
                    j = np.flatnonzero(on)[np.argmax(v[0][on])]
                    z[zone] = (float(v[0][j]), [round(float(c), 1) for c in B.X[B.rn[k[j]]]])
            if 'edge' in z:
                near = free[k] & (np.linalg.norm(B.X[B.rn[k]] - B.X[B.rn[k[j]]], axis=1) < 3)
                z['beside'] = float(v[0][near].max(initial=0))
            out[name, w] = z
    return out


# ================================================================ load cases of the hand
GRIP_H, TIP_H, TIP80 = 163.5, 163.5, 180.8                             # height of a push at the fingertip: 5 below the end of the finger, as in dev/simulation/finray/hard_final.py
SOON, RPM_MAX = MOTION['near_the_stops'], 150                         # rule of the firmware for the last millimetres; speed without load


def _cases():
    """{name: (text, limits, [(opening, right, left, options)])}, right and left = (force, height). The worst line counts"""
    O, c, no = OPEN, {}, ((0, 0, 0), GRIP_H)
    both = lambda f, h=GRIP_H: [(o, ((f, 0, 0), h), ((f, 0, 0), h), {}) for o in O]
    c['grip_100N'] = ('grip 100 N at both fingertips', 'short', both(100))
    c['grip_70N_held'] = ('grip 70 N at both fingertips for hours', 'held', both(70))
    c['springs_held'] = ('only the springs, all the time', 'held', both(0))
    one = lambda f, h=GRIP_H: [(o, *q, {}) for o in O for q in ((((f(o), 0, 0), h), no), (no, ((f(o), 0, 0), h)))]
    c['one_finger_100N'] = ('100 N at the tip of one finger, the other one touches nothing', 'short', one(lambda o: 100.0))
    c['one_finger_limit'] = ('one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N', 'short', one(lambda o: round(float(one_finger(o)), 1)))
    side = lambda f, h=TIP_H: [(o, *q, {}) for o in O for d in ((0, f, 0), (0, -f, 0), (0, 0, f), (0, 0, -f)) for q in (((d, h), no), (no, (d, h)))]
    c['side_50N'] = ('50 N at one fingertip across the grip: front, rear, up, down', 'short', side(50.0))
    c['side_100N'] = ('100 N at one fingertip across the grip: front, rear, up, down (accident)', 'accident', side(100.0))
    c['side_50N_finger80'] = ('50 N at one fingertip of the long finger 80 across the grip', 'short', side(50.0, TIP80))
    c['grip_100N_finger80'] = ('grip 100 N at both fingertips of the long fingers 80', 'short', both(100, TIP80))
    c['table_100N'] = ('100 N presses the hand onto the table, on both tips or on one', 'short', [(o, ((0, 0, -a), 168.5), ((0, 0, -b), 168.5), {}) for o in O for a, b in ((50.0, 50.0), (100.0, 0.0), (0.0, 100.0))])
    q = lambda rpm, Nm: [(0.0, no, no, dict(stop='closed', push=2 * (float(round(hit('closed', rpm, Nm))),))), (140.0, no, no, dict(stop='open', push=2 * (float(round(hit('open', rpm, Nm))),)))]
    v = SOON
    c['stop_slow'] = ('into the stops as the programs do it, {:.0f} rpm and {:.1f} N m'.format(v['rpm'], v['Nm']), 'short', q(v['rpm'], v['Nm']))
    c['motor_7Nm'] = ('7 N m of the motor against a stop (accident)', 'accident', q(0.0, 7.0))
    c['motor_7Nm_grip'] = ('7 N m of the motor and the springs on a part between both fingers (accident)', 'accident', [(o, *2 * (((round(7000 * _calc.EFF / 2 / D.RP + float(F_spr(o)), 1), 0, 0), GRIP_H),), {}) for o in O])
    c['motor_7Nm_one_finger'] = ('7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident)', 'accident', one(lambda o: round(7000 * _calc.EFF / D.RP + 2 * float(F_spr(o)), 1)))
    c['stop_fast'] = ('full speed into a stop, the motor pushes on (accident)', 'accident', q(RPM_MAX, 2.43))
    return c


CASES = _cases()


def lines(name, mesh=(1, 1)):
    """every load line of a case with the loads of all parts"""
    for o, r, l, k in CASES[name][2]:
        q = hand(o, (r[0], (0, 0, r[1])), (l[0], (0, 0, l[1])), mesh=mesh, **k)
        q |= dict(right=r, left=l, opt=k)
        yield q


def tell(q):
    """a load line in words"""
    if q['opt'].get('stop'):
        return f'{q["opt"]["push"][0]:.0f} N on each {q["opt"]["stop"]} stop'
    f = lambda v: '/'.join(f'{x:g}' for x in v[0])
    return f'right {f(q["right"])}, left {f(q["left"])} N' if any(q['right'][0]) or any(q['left'][0]) else 'springs only'


# ================================================================ rows of the table
HAND = ('body', *FINE, 'open_end', 'jaw', 'plate', 'hub', 'robot')
BODYLIKE = ('body', *FINE)


def strip_forces(q, B):
    """force of each side screw on its Foot Strip (what the robot plate does to the body), as seen from the right front strip: outward, front, up and three moments, and the plain force"""
    out = {}
    for n, v in B.holds(q['body']).items():
        if n.startswith('M4'):
            s = 1 if 'right' in n else -1
            t = 1 if 'front' in n else -1
            out[n[3:]] = (np.array([v[0] * s, v[1] * t, v[2], v[3] * t, v[4] * s, v[5] * s * t]), v[:3])
    return out


def hand_loads(n, q):
    """[(loads of model n, which one)] for one load line"""
    B = basis('body', 1)
    if n in BODYLIKE:
        return [(q['body'], 'both')]
    if n == 'jaw':
        same = q['right'] == q['left']
        return [(q['R']['load'], 'right')] + ([] if same else [(q['L']['load'], 'left')])
    if n == 'plate':
        return [({k: v for k, v in q['body'].items() if k.startswith('motor')}, 'both')]
    if n == 'hub':
        return [({'gear' + k[5:]: v for k, v in q['body'].items() if k.startswith('motor')}, 'both')]
    if n == 'robot':
        w = {f'{k} {c}': -f for k, (_, v) in strip_forces(q, B).items() for c, f in zip('xyz', v)}
        return [(w | {k: v for k, v in q['body'].items() if k.startswith('foot')}, 'both')]
    if n == 'open_end':
        N = q['opt']['push'][0] if q['opt'].get('stop') == 'open' else 0
        return [({'stop': N}, 'both')] if N else []
    raise KeyError(n)


def rail_pull(blocks, x0, bed=1000.0, insert=15000.0, n=76):
    """largest pull on an M3 behind a rail. The rail is a beam and a torsion bar, the plastic seat (N/mm3) only pushes, eight screws pull. No tightening force counted.
    blocks: the five loads of both blocks, x0: their places. The seat lies 4.2 behind the middle of the balls"""
    x, h = np.linspace(-75, 75, n), 150 / (n - 1)
    EI, GJ = 205000 * 9 * 6.5 ** 3 / 12 * .8, 79000 * 9 * 6.5 ** 3 / 3 * (1 - .63 * 6.5 / 9) * .75
    K, f = np.zeros((3 * n, 3 * n)), np.zeros(3 * n)                   # movement away from the shell, slope, roll
    e = EI / h ** 3 * np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
    for i in range(n - 1):
        K[np.ix_(*2 * [[3 * i, 3 * i + 1, 3 * i + 3, 3 * i + 4]])] += e
        K[np.ix_(*2 * [[3 * i + 2, 3 * i + 5]])] += GJ / h * np.array([[1, -1], [-1, 1]])
    for v, c in zip(blocks, x0):
        k = np.flatnonzero(np.abs(x - c) <= 9.5)
        f[3 * k] += -v[0] / len(k)
        f[3 * k + 2] += (v[2] - (D.RAIL_Y - YB) * v[1]) / len(k)
    screws = np.array([np.argmin(np.abs(x - a)) for a in D.RAIL_HOLES])
    z = np.linspace(-4.4, 4.4, 23)
    A = h * (z[1] - z[0]) * bed * (np.min([(x[:, None] - x[s]) ** 2 + z ** 2 for s in screws], 0) > 2.8 ** 2)
    on = np.ones(A.shape, bool)
    K[3 * screws, 3 * screws] += insert
    K[3 * screws + 2, 3 * screws + 2] += 1.0
    i = 3 * np.arange(n)
    for _ in range(60):
        a, Q = A * on, K.copy()
        Q[i, i] += a.sum(1)
        Q[i + 2, i + 2] += (a * z * z).sum(1)
        Q[i, i + 2] += (a * z).sum(1)
        Q[i + 2, i] += (a * z).sum(1)
        u = np.linalg.solve(Q, f)
        new = u[i][:, None] + u[i + 2][:, None] * z < 0
        if (new == on).all():
            break
        on = new
    return insert * float(u[3 * screws].max())


def hand_case(name, models=HAND):
    """rows of a load case: for every part and kind of stress the worst line"""
    best, kind = {}, CASES[name][1]
    for q in lines(name):
        for n in models:
            B = basis(n, 1)
            for load, which in hand_loads(n, q):
                for (part, w), v in stress(B, load, kind, where=region(n, B)).items():
                    key = GROUP.get(part, part), w
                    e = best.setdefault(key, dict(allowed=v['allowed'], yields=v['yields']))
                    for z in ('free', 'edge'):
                        if z in v and v[z][0] > e.get(z, (0,))[0]:
                            e[z] = (*v[z], q['o'], tell(q) + ('' if which == 'both' else f' ({which})'), n, load, part)
                            if z == 'edge':
                                e['beside'] = v['beside']
    rows = []
    for (part, w), e in best.items():
        n, load, body = (e.get('free') or e['edge'])[4:7]
        C = basis(n, 0)                                                # the same place in the coarser mesh
        old = stress(C, load, kind, where=region(n, C)).get((body, w), {}).get('free', (0,))[0]
        rows.append(row(name, CASES[name][0], part, w, e, kind, old))
    return rows


KIND = {'along': 'along the layers', 'across': 'across the layers'}


def row(case, text, part, what, e, kind, old=None, moves=None, model=None):
    f, g = e.get('free'), e.get('edge')
    v = f or g
    word = ''
    if g and f:
        word = 'below the limit' if g[0] <= e['allowed'] else 'sharp corner or joint, grows with a finer mesh, no true value' if g[0] > 1.3 * e['beside'] else 'real, about the same within 3 mm beside it'
    return dict(case=case, load=text, part=part, kind_of_stress=KIND.get(what, what), limits=kind, opening_mm=v[2], push=v[3], model=model or v[4], stress_MPa=round(v[0], 2), at=v[1], edge_MPa=round(g[0], 2) if g else None, edge_at=g[1] if g else None,
                edge_word=word, allowed_MPa=e['allowed'], margin=round(e['allowed'] / max(v[0], 1e-6), 2), yield_MPa=e['yields'], margin_to_yield=round(e['yields'] / max(v[0], 1e-6), 2),
                other_mesh_percent=round((v[0] / old - 1) * 100, 1) if old else None, fingertip_moves_mm=moves, unknowns=basis(v[4], 1).info['unknowns'] if model is None else None)


def part_case(name, model, load, kind, text, note='', where=None):
    """rows of one part from its own model"""
    out = []
    for (part, w), v in stress(basis(model, 1), load, kind, where=region(model, basis(model, 1))).items():
        if model.startswith('foot_') and part == 'Foot Strip':         # only the thin lip beside the countersink bends, squeezed under the screw head
            continue
        old = stress(basis(model, 0), load, kind, where=region(model, basis(model, 0))).get((part, w), {}).get('free', (0,))[0]
        e = dict(allowed=v['allowed'], yields=v['yields'], beside=v.get('beside'), **{z: (*v[z], None, note, model) for z in ('free', 'edge') if z in v})
        out.append(row(name, text, GROUP.get(part) or part, w, e, kind, old))
    return out


# ---------------------------------------------------------------- finger
def finger_rows(name):
    """hard fingers 62 and 80 under the loads of a case. Above 100 N the screw cannot hold the front of the foot down, then the finger stands on its heel only. Closer than 2 mm to the edge of the washer the pressure of the screw counts as edge"""
    text, kind, L = CASES[name]
    out = []
    for n in (62, 80):
        if (name.endswith('finger80') and n == 62) or name in ('springs_held', 'stop_slow', 'motor_7Nm', 'stop_fast'):
            continue
        best = {}
        for o, r, l, k in L:
            for F, h in (r, l):
                if not any(F):
                    continue
                table = name == 'table_100N'
                m = ('heel' if abs(F[0]) > 120 else 'finger') + str(n)
                q = {'end': F[2]} if table else at_finger(F, (0, 0, D.SEAT_Z + n - 5.0), n)
                for (part, w), v in stress(basis(m, 1), q, kind, 2.0).items():
                    e = best.setdefault(w, dict(allowed=v['allowed'], yields=v['yields']))
                    for z in ('free', 'edge'):
                        if z in v and v[z][0] > e.get(z, (0,))[0]:
                            e[z] = (*v[z], o, '/'.join(f'{x:g}' for x in F) + ' N on it', m, q)
                            if z == 'edge':
                                e['beside'] = v['beside']
        for w, e in best.items():
            v = e.get('free') or e['edge']
            old = stress(basis(v[4], 0), v[5], kind, 2.0).get(('Finger', w), {}).get('free', (0,))[0]
            B = basis(v[4], 1)
            u = np.array([B.moves(v[5])[B.ix['pad' + a]] for a in 'xyz'])
            out.append(row(name, text, f'Hard Finger {n}', w, e, kind, old, moves=round(float(np.linalg.norm(u)), 3)))
    return out


# ---------------------------------------------------------------- screws, inserts, glue, blocks and springs by formula, with the forces of the model
def by_hand(name):
    text, kind, _ = CASES[name]
    acc = 2 if kind == 'accident' else 1
    M = {}

    def put(k, v, why):
        if v > M.get(k, (0,))[0]:
            M[k] = (float(v), why)
    for q in lines(name):
        why = (q['o'], tell(q))
        B = basis('body', 1)
        J = B.joints(q['body'])
        for n, v in J.items():
            if n.startswith('rail '):                                  # the shell pulls the rail towards itself: + = pull on the insert
                s = 1 if 'right' in n else -1
                put('rail glued', max(0.0, s * v[1]) + abs(v[3]) / 4.5, why)
                put('rail side', math.hypot(v[0], v[2]), why)
            elif n.startswith('long'):
                put('long', max(0.0, -v[1]) + math.hypot(v[3], v[5]) / 6, why)
                put('long side', math.hypot(v[0], v[2]), why)
            elif n.startswith('dowel'):
                put('dowel', math.hypot(v[0], v[2]), why)
            elif n.startswith('plate'):
                put('plate', math.hypot(v[0], v[1]), why)
                put('plate pull', abs(v[2]) + math.hypot(v[3], v[4]) / 6, why)
        for k, (_, v) in strip_forces(q, B).items():
            put('strip', math.hypot(v[1], v[2]), why)
            put('strip pull', abs(v[0]), why)
        f = q['body']
        put('glue', math.hypot(f.get('motorC', 0) / 5.9825, math.hypot(f.get('motorx', 0), f.get('motory', 0))) / (2 * math.pi * 5.9825 * 9.2), why)
        put('ring', abs(f.get('motorC', 0)) / (3 * D.RING_R) + math.hypot(f.get('motorx', 0), f.get('motory', 0)) / 3, why)
        put('disc', abs(f.get('motorC', 0)) / (3 * D.DISC_R) + math.hypot(f.get('motorx', 0), f.get('motory', 0)) / 3, why)
        for r in 'RL':
            put('rail', rail_pull(q[r]['block'], [c + q['o'] / 2 for c in C0]), why)
            for b in q[r]['block']:
                put('block', max(math.hypot(b[0], b[1]) / 2550, abs(b[2]) / 11760, abs(b[3]) / 7350, abs(b[4]) / 7350) * 100, why)
            F = q[r]['F']
            h = GRIP_H - D.SEAT_Z if not name.endswith('80') else TIP80 - D.SEAT_Z
            put('m5', max(abs(F[0]) * h / 15.8, abs(F[1]) * h / 9.0), why)
        JB = basis('jaw', 1)
        for r in 'RL':
            for n, v in JB.joints(q[r]['load']).items():
                if n.startswith('block'):
                    put('jaw screw', max(0.0, abs(v[1])) + math.hypot(v[3], v[5]) / 2.5, why)
                else:
                    put('rack screw', math.hypot(v[0], v[1]), why)
    # In an accident the limits of screws and glue are doubled (acc = 2). For the M5 of the finger that is 6000 N, more than its 5000 N yield load: there only margin_to_yield counts.
    # The largest pull in an accident is less than half of both, see rail.csv.
    gs = (S.STRIP['l'] - 1) * S.STRIP['h'] - math.pi / 4 * 4.8 ** 2
    tab = [('rail', 'M3 inserts behind the rails', 'pull, N', 1, 250.0 * acc, 500.0, 'rail as a beam and torsion bar on a seat that only pushes, no tightening force counted'),
           ('long', 'M3 inserts of the four long screws', 'pull, N', 1, 250.0 * acc, 500.0, 'pull at the joint of the shells + its moment / 6 mm'),
           ('long side', 'Long screws and plastic round them', 'shear, N', 1, 200.0 * acc, 500.0, 'friction 0.15 x 700 N and pressure 16 MPa on 3 x 4 mm hold 200 N'),
           ('dowel', 'Dowels between the shells', 'pressure on the hole', 1 / 12.0, 16.0 if acc == 1 else 40.0, 40.0, 'force / (3 x 4 mm)'),
           ('plate', 'M3 of the Motor Plate in the slots', 'shear, N', 1, 200.0 * acc, 500.0, 'friction 0.2 x 500 N and pressure 16 MPa on 3.4 x 2 mm hold about 200 N'),
           ('plate pull', 'M3 nuts of the Motor Plate', 'pull, N', 1, 250.0 * acc, 600.0, 'pull at one screw + its moment / 6 mm'),
           ('strip', 'M4 x 10 at the side of the foot', 'shear', 1 / 8.78, 180.0 * acc, 360.0, 'force / core area 8.78 mm2'),
           ('strip pull', 'M4 thread in the Robot Plate', 'pull, N', 1, 1500.0 * acc, 3000.0, 'force along the screw, 5 mm of thread in aluminium'),
           ('strip', 'Glue of a Foot Strip', 'shear', (1 + 6 * 1.6 / S.STRIP['h']) / gs, 5.0 * acc, 10.0, f'force / {gs:.0f} mm2, 1.6 in front of the glue'),
           ('glue', 'Glue between hub and gear', 'mean shear', 1, 5.0 * acc, 14.0, 'torque and side force / (12 x pi x 9.2 mm)'),
           ('ring', 'M2.5 in the motor ring', 'shear, N', 1, 300.0 * acc, 1200.0, 'as if friction held nothing'),
           ('disc', 'M2.5 in the hub', 'shear, N', 1, 300.0 * acc, 1200.0, 'as if friction held nothing'),
           ('block', 'Blocks MGN9C', 'percent of the static load', 1, 50.0 * acc, 100.0, 'maker: 2550 N, 11.8 and 7.35 N m'),
           ('m5', 'M5 of the finger', 'pull, N', 1, 3000.0 * acc, 5000.0, 'moment at the foot of the finger / distance to its edge'),
           ('jaw screw', 'M3 between jaw and block', 'pull, N', 1, 1300.0 * acc, 2600.0, 'force at one screw + its moment / 2.5 mm'),
           ('rack screw', 'M3 between rack and jaw', 'shear, N', 1, 600.0 * acc, 1800.0, 'force at one screw')]
    out = []
    for k, part, what, f, a, y, how in tab:
        v, why = M.get(k, (0, (None, '')))
        v *= f
        if v > .01 * a:
            out.append(dict(case=name, load=text, part=part, kind_of_stress=what, limits=kind, opening_mm=why[0], push=why[1], model='formula: ' + how, stress_MPa=round(v, 2), at=None, edge_MPa=None, edge_at=None, edge_word='', allowed_MPa=a, margin=round(a / v, 2),
                            yield_MPa=y, margin_to_yield=round(y / v, 2), other_mesh_percent=None, fingertip_moves_mm=None, unknowns=None))
    return out


def spring_rows():
    out = []
    for k, n in (('K44', 'thick'), ('K17', 'thin')):
        q = _calc.S[k]
        F, s = q['F'](140), _calc.SUT[k]
        t = q['tau'](F)
        out.append(dict(case='springs_held', load=CASES['springs_held'][0], part=f'Spring {k}, the {n} one', kind_of_stress='shear', limits='held', opening_mm=140.0, push=f'{F:.1f} N', model='formula: wire shear with the Wahl factor', stress_MPa=round(t, 1), at=None, edge_MPa=None,
                        edge_at=None, edge_word='', allowed_MPa=min(700, round(.45 * s)), margin=round(min(700, .45 * s) / t, 2), yield_MPa=round(.67 * s), margin_to_yield=round(.67 * s / t, 2), other_mesh_percent=None, fingertip_moves_mm=None, unknowns=None))
    return out


# ================================================================ how far the fingertip gives
def give(o, F, both, L=62, mesh=(1, 1)):
    """movement of the fingertip along the force F (N, right finger). The springs alone count as zero. {part: mm}"""
    h = D.SEAT_Z + L - 5.0
    f, z = (F, (0, 0, h)), ((0, 0, 0), (0, 0, h))
    a, b = hand(o, f, f if both else z, mesh=mesh), hand(o, z, z, mesh=mesh)
    n = np.linalg.norm(F)
    u = np.array(F, float) / n
    r = hand(o, f, f if both else z, mesh=mesh, stiff_body=True), hand(o, z, z, mesh=mesh, stiff_body=True)
    all_, jaw_ = (a['R']['tip'] - b['R']['tip']) @ u, (r[0]['R']['tip'] - r[1]['R']['tip']) @ u
    B = basis(f'finger{L}', 1)
    q = at_finger(F, (0, 0, h), L)
    return {'body': float(all_ - jaw_), 'jaw, blocks, teeth': float(jaw_), f'finger {L}': float(sum(B.moves(q)[B.ix['pad' + c]] * e for c, e in zip('xyz', u)))}


# ================================================================ everything together
PARTS = {'deck': lambda: part_case('deck', 'deck', {'thumb': thumb()}, 'short', 'thumb presses on the middle of the deck until it lies on the springs, 0.5 mm', f'{thumb():.1f} N, the rest goes into the springs') + part_case('deck', 'deck', {'tongue': tongue()}, 'short', 'tongue of the deck while it clicks in, bent as far as its bump stands out', 'click'),
         'lip': lambda: part_case('lip', 'lip', {'thumb': 50.0}, 'short', 'thumb presses 50 N on the lip beside the slot', '50 N'),
         'foot_tightened': lambda: sum((part_case('foot_tightened', f'foot_{w}', squeeze(f'foot_{w}'), 'short', 'a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day', f'{M4_PULL:.0f} N, {sum(squeeze(f"foot_{w}").values()) - M4_PULL:.0f} N of it go straight into the robot plate') for w in ('front', 'rear')), []),
         'foot_tightened_held': lambda: sum((part_case('foot_tightened_held', f'foot_{w}_held', squeeze(f'foot_{w}_held'), 'held', 'the same after weeks: the plastic has crept to half of its stiffness', f'{M4_PULL:.0f} N, {sum(squeeze(f"foot_{w}_held").values()) - M4_PULL:.0f} N of it go straight into the robot plate') for w in ('front', 'rear')), []),
         'spring_seats': lambda: part_case('spring_seats', 'nose', {'spring': F_spr(140)}, 'held', 'springs pull on the Nose, hand open for ever', f'{F_spr(140):.1f} N')
         + part_case('spring_seats', 'plug', {'K44': _calc.S['K44']['F'](140), 'K17': _calc.S['K17']['F'](140)}, 'held', 'springs pull on the Spring Plug, hand open for ever', f'{F_spr(140):.1f} N')}


M4_PULL = 1000 / (.2 * 4)                                               # N, M4 with 1.0 N m


def squeeze(model, gap=FOOT_PLAY):
    """loads of the tight side screw: it pulls the wall onto the robot plate, which pushes back where the air is used up"""
    B = basis(model, 1)
    i = [B.ix[f'press{k}'] for k in range(len(PRESS))]
    a = B.ix['screw']
    C, w, p = B.cc[np.ix_(i, i)] + np.diag([1 / 2e5] * len(i)), B.cc[i, a] * M4_PULL, np.zeros(len(i))
    for _ in range(20000):
        old = p.copy()
        for j in range(len(i)):                                        # movement outward >= -gap
            p[j] = max(0.0, p[j] - (w[j] + C[j] @ p + gap) / C[j, j])
        if np.abs(p - old).max() < 1e-5:
            break
    return {'screw': M4_PULL} | {f'press{k}': float(v) for k, v in enumerate(p) if v > 0}


def solve_case(name):
    if name in PARTS:
        return PARTS[name]()
    rows = hand_case(name) + finger_rows(name) + by_hand(name)
    if name == 'springs_held':
        rows += spring_rows()
    text = CASES[name][0]
    F = {'grip_100N': (100, True), 'grip_70N_held': (70, True), 'one_finger_100N': (100, False), 'side_50N': (50, None), 'side_100N': (100, None)}.get(name)
    if F:                                                              # how far the fingertip goes in the worst opening
        d = [(F[0], 0, 0)] if F[1] is not None else [(0, F[0], 0), (0, -F[0], 0)]
        g = max((sum(give(o, f, bool(F[1])).values()), o) for o in OPEN for f in d)
        for r in rows:
            if r['fingertip_moves_mm'] is None:
                r['fingertip_moves_mm'] = round(g[0], 2)
    say(f'{name}: {text}, smallest margin {min(r["margin"] for r in rows)}')
    return rows


COLS = 'case,load,part,kind_of_stress,limits,opening_mm,push,model,stress_MPa,at,edge_MPa,edge_at,edge_word,allowed_MPa,margin,yield_MPa,margin_to_yield,other_mesh_percent,fingertip_moves_mm,unknowns'.split(',')


def store(new):
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, 'rail.json')
    d = json.load(open(f, encoding='utf8')) if os.path.exists(f) else {'rows': []}
    names = {r['case'] for r in new}
    rows = [r for r in d['rows'] if r['case'] not in names] + new
    order = [*CASES, *PARTS]
    rows.sort(key=lambda r: (order.index(r['case']), r['margin']))
    d['about'] = 'OLGA Rail, highest stress of every loaded part in every load case. Calculated, not measured. Units mm, N, MPa. margin = allowed / highest stress away from sharp edges; formula rows can be N or percent, see kind_of_stress'
    d['rows'] = rows
    json.dump(d, open(f, 'w', encoding='utf8', newline='\n'), indent=1)
    with open(os.path.join(OUT, 'rail.csv'), 'w', encoding='utf8', newline='') as h:
        w = csv.DictWriter(h, COLS)
        w.writeheader()
        w.writerows(rows)
    return rows


# ================================================================ pictures
def shot(file, title, model, load, kind, body=None, view=(.6, .8, .45), zoom=None, mesh=1, note=''):
    """surface of a model, colour = used strength in percent of the allowed one, movement drawn larger"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from picture import STRESS, Scene, _up
    B = basis(model, mesh)
    names = [n for n in B.names if n not in SKIP] if body is None else [n for n in B.names if n in body]
    ids = [B.names.index(n) for n in names]
    s, u = B.mix(B.s, load), B.mix(B.u, load)
    use = np.zeros(len(B.rn))
    for i in ids:
        k = np.flatnonzero(B.rb == i)
        use[k] = np.max([100 * v / a for v, a, _ in judge(B.info['mats'][i], s[k], kind).values()], 0)
    N = len(B.names)
    key = B.rn.astype(np.int64) * N + B.rb
    order = np.argsort(key)
    keep_ = np.isin(B.FB, ids)
    F, FB = B.F[keep_], B.FB[keep_]
    if zoom:
        near_ = np.linalg.norm(B.X[F].mean(1) - np.array(zoom[0]), axis=1) < zoom[1]
        F, FB = F[near_], FB[near_]
    q = F.astype(np.int64) * N + FB[:, None]
    V = use[order[np.searchsorted(key[order], q)]].ravel()
    ix = np.arange(6 * len(F)).reshape(-1, 6)
    tri = np.vstack([ix[:, [0, 3, 5]], ix[:, [3, 1, 4]], ix[:, [5, 4, 2]], ix[:, [3, 4, 5]]])
    diag = np.linalg.norm(np.ptp(B.X[F.ravel()], axis=0))
    big = min(200.0, .04 * diag / max(np.linalg.norm(u[np.unique(F)], axis=1).max(), 1e-9))
    big = float(max(k for k in (1, 2, 5, 10, 20, 50, 100, 200) if k <= max(big, 1)))
    X = B.X + big * u
    d = np.array(view, float) / np.linalg.norm(view)
    sc = Scene(1200, 820, d, _up(d), X[F].reshape(-1, 3).mean(0), diag / 2)
    a = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    a /= np.maximum(np.linalg.norm(a, axis=1), 1e-30)[:, None]
    sc.add(X[F].reshape(-1, 3), tri, (V, STRESS, 100.0), np.repeat(a, 6, 0))
    e = B.lines[np.isin(B.lines, np.unique(F)).all(1)] if len(B.lines) else np.zeros((0, 3), int)
    if len(e):
        sc.lines(X, np.vstack([e[:, [0, 2]], e[:, [2, 1]]]), (.35, .35, .38), 1.0)
    sc.fit(X[F].reshape(-1, 3))
    im = sc.shot()
    sc.close()
    fig = plt.figure(figsize=(12, 9.2), dpi=100, facecolor='white')
    ax = fig.add_axes([0, .07, 1, .84])
    ax.imshow(im), ax.axis('off')
    fig.text(.02, .965, title, fontsize=15, va='center')
    fig.text(.02, .93, note + ('  ' if note else '') + f'Movement drawn {big:g} x larger. Calculated, not measured.', fontsize=10.5, color='#666666', va='center')
    cb = fig.add_axes([.02, .045, .4, .016])
    cb.imshow(np.linspace(0, 1, 256)[None], cmap=STRESS, aspect='auto', extent=(0, 100, 0, 1))
    cb.set_yticks([]), cb.set_xticks([0, 25, 50, 75, 100])
    fig.text(.44, .05, 'percent of the allowed stress. Orange = above it, no true value at sharp corners', fontsize=10.5, va='center')
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, file)
    for ql in (88, 80, 70, 60, 45):
        fig.savefig(f, dpi=100, pil_kwargs=dict(quality=ql))
        if os.path.getsize(f) < 245000:
            break
    plt.close(fig)
    say(f'   {file}, {os.path.getsize(f) // 1000} kB')


def pictures():
    rows = json.load(open(os.path.join(OUT, 'rail.json'), encoding='utf8'))['rows']

    def worst_line(case, part, model):
        """the load line that the table names for this part"""
        r = min((r for r in rows if r['case'] == case and r['part'] == part and r['unknowns']), key=lambda r: r['margin'])
        for q in lines(case):
            for load, which in hand_loads(model, q):
                if q['o'] == r['opening_mm'] and r['push'].startswith(tell(q)) and (which == 'both' or which in r['push']):
                    return r, load
        raise KeyError((case, part))
    r, l = worst_line('side_100N', 'Front Shell', 'body')
    shot('rail_side_100N_body.jpg', f'100 N from the side at one fingertip, {r["opening_mm"]:.0f} mm open: {r["push"]}', 'body', l, 'short', view=(.7, .75, .35), note='Compared with our limits for normal use.')
    r, l = worst_line('side_100N', 'Jaw', 'jaw')
    shot('rail_side_100N_jaw.jpg', f'Jaw, 100 N from the side: {r["push"]}', 'jaw', l, 'short', body=('Jaw',), view=(.5, -.8, .4), note='Compared with our limit for normal use, 130 MPa.')
    r, l = worst_line('grip_100N', 'Jaw', 'jaw')
    shot('rail_grip_100N_jaw.jpg', f'Jaw, grip 100 N, {r["opening_mm"]:.0f} mm open', 'jaw', l, 'short', body=('Jaw',), view=(.5, -.8, .4))
    shot('rail_one_finger_limit_finger62.jpg', f'Hard Finger 62, blocked alone, {one_finger(0):.0f} N at its tip', 'heel62', at_finger((float(one_finger(0)), 0, 0), (0, 0, D.SEAT_Z + 57), 62), 'short', view=(-.8, .6, .35))
    q = next(q for q in lines('stop_fast') if q['o'] == 0.0)
    shot('rail_stop_fast_closed.jpg', f'Wall behind the closed stop, full speed, {q["opt"]["push"][0]:.0f} N', 'body_end', q['body'], 'accident', body=('Front Shell',), view=(.75, -.6, .5), zoom=((-74, 14, 93), 24), note='Compared with yield, 40 along and 20 MPa across the layers.')
    q = next(q for q in lines('springs_held') if q['o'] == 140.0)
    shot('rail_springs_held_end_wall.jpg', f'Closed end wall, the springs pull with {F_spr(140):.0f} N for hours', 'body_end', q['body'], 'held', body=('Front Shell',), view=(.75, -.6, .5), zoom=((-74, 14, 93), 24), note='Compared with our limits for hours.')


# ================================================================ results by hand calculation next to the model
def checks():
    """[(what, by hand, model)]"""
    out = []
    B = basis('deck', 1)
    b, (z0, z1) = 28.6, D.DECK_Z
    t, L = z1 - z0, 2 * 75.6
    f = lambda n: f'{n:.3g}'
    d1 = 50.0 * L ** 3 / (48 * 69000 * b * t ** 3 / 12)
    out.append(('Deck as a beam on two ends, 50 N in the middle, not touching the springs: bend = F L^3 / (48 E I)', f'50 x {L:.0f}^3 / (48 x 69000 x {b * t ** 3 / 12:.2f}) = {f(d1)} mm', f'{f(-B.moves({"thumb": 50.0})[B.ix["thumb"]] if B.moves({"thumb": 50.0})[B.ix["thumb"]] < 0 else B.moves({"thumb": 50.0})[B.ix["thumb"]])} mm'))
    c = D.DECK_CLICK
    I, F = t * c['t'] ** 3 / 12, 3 * 69000 * (t * c['t'] ** 3 / 12) * .45 / c['arm'] ** 3
    out.append(('Tongue of the Deck as a beam held at one end, bent by 0.45 mm: F = 3 E I d / L^3', f'3 x 69000 x {I:.2f} x 0.45 / {c["arm"]:.0f}^3 = {f(F)} N, stress 6 F L / (b t^2) = {f(6 * F * c["arm"] / (t * c["t"] ** 2))} MPa', f'{f(tongue())} N, {f(max(v["free"][0] for v in stress(B, {"tongue": tongue()}).values()))} MPa'))
    q = next(q for q in lines('side_50N') if q['o'] == 140.0 and q['right'][0] == (0, 50.0, 0))
    B = basis('body', 1)
    s = sum(v for _, v in strip_forces(q, B).values()) + np.array([0, 0, sum(v for k, v in q['body'].items() if k.startswith('foot'))])
    out.append(('Balance of the hand, 50 N to the front at the right fingertip: the foot must hold the same force', '0, -50, 0 N', ', '.join(f'{x:.1f}' for x in s) + ' N'))
    M = 50.0 * (GRIP_H - S.SIDE_Z)
    r = max(math.hypot(v[1], v[2]) for v, _ in strip_forces(q, B).values())
    out.append(('Side screws, same load: moment 50 N x height, held by the screws 24 mm apart on both sides', f'50 x {GRIP_H - S.SIDE_Z:.0f} / 24 / 2 = {f(M / 24 / 2)} N', f'{f(r)} N at the worst screw, more at the open end, because the push is 70 mm beside the middle'))
    J, e, m = basis('jaw', 1), 95.3 - 84.3, 100.0 * (GRIP_H - 95.3)       # section of the jaw at x = -0.4 measured on the CAD: 116 mm2, middle 95.3 high, I 4600 mm4, wall 5.2 thick and 17.5 beside the finger
    b1, b2 = m * e / 4600, 100.0 * 17.5 * 2.6 / (22.2 * 5.2 ** 3 / 12)
    q = next(q for q in lines('one_finger_100N') if q['o'] == 0.0 and q['right'][0][0])
    out.append(('Jaw as a beam where the wall beside the rack meets the wide part, 100 N at the fingertip', f'bending {b1:.0f} + sideways {b2:.0f} + pull {100 / 116:.0f} = {b1 + b2 + 100 / 116:.0f} MPa without the corner and the screw hole', f'{stress(J, q["R"]["load"])["Jaw", "von Mises"]["free"][0]:.0f} MPa beside the hole in the corner, so the corner doubles it'))
    T = 2430.0
    m = 2 * math.pi * 5.9825 ** 2 * 9.2
    H = basis('hub', 1)
    j = H.joints({'gearC': T})
    out.append(('Glue of the gear, 2.43 N m: shear = T / (2 pi r^2 L)', f'2430 / {m:.0f} = {T / m:.2f} MPa', f'{sum(abs(v[5]) for v in j.values()) / m:.2f} MPa mean, up to {max(abs(v[5]) / (2 * math.pi * 5.9825 ** 2 * h) for v, h in zip(j.values(), GLUE_H)):.2f} MPa at the ring next to the motor'))
    return out


GLUE_H = [GLUE[1] - 74.3] + [GLUE[i + 1] - GLUE[i] for i in range(1, 4)] + [83.4 - GLUE[4]]


def tongue():
    """force that bends the tongue as far as its bump stands out over the channel"""
    B = basis('deck', 1)
    return .45 / abs(B.moves({'tongue': 1.0})[B.ix['tongue']])


def thumb():
    """force that bends the deck down to the springs, 0.5 mm. What a thumb pushes above that goes into the springs below it"""
    B = basis('deck', 1)
    return min(50.0, .5 / abs(B.moves({'thumb': 1.0})[B.ix['thumb']]))


# ================================================================ numbers and text
def used(o, F):
    """{(part, kind of stress): (percent of the limit for hours, row)} when both fingers press with F at the opening o. The springs pull, too"""
    CASES['hours'], out = ('', 'held', [(o, *2 * (((F, 0, 0), GRIP_H),), {})]), {}
    try:
        for r in hand_case('hours') + finger_rows('hours') + by_hand('hours'):
            out[r['part'], r['kind_of_stress']] = max(out.get((r['part'], r['kind_of_stress']), (0.0, r)), (100 * r['stress_MPa'] / r['allowed_MPa'], r), key=lambda q: q[0])
    finally:
        del CASES['hours']
    return out


def hours():
    """for every opening a dict. springs, springs_part = percent of the limit that the springs alone use, and where. springs_with_grip = the same place while the hand grips. asks = N that the firmware holds for hours on each finger, used, used_part = percent with it, and where.
    may, part = N that each finger may hold for hours, and the weakest of the places that the grip itself loads. A place where the springs do it all, and the grip less than one percent, does not count there"""
    out, top = [], lambda q: max(q, key=lambda t: t[0])
    for o in OPEN:
        rest = used(o, 0.0)
        (s, at), asks = top(rest.values()), float(np.interp(o, *np.array(MOTION['grip']['long_N']).T))
        gripped = used(o, asks)
        now, where = top(gripped.values())
        grip = lambda F: top([q for k, q in used(o, F).items() if q[0] > 1.01 * rest.get(k, (0.0,))[0]])
        lo, hi, r = 0.0, 300.0, None
        for _ in range(9):
            F = (lo + hi) / 2
            u, q = grip(F)
            lo, hi, r = (F, hi, r) if u <= 100 else (lo, F, q)
        out.append(dict(o=o, may=lo, part=r['part'], model=r['model'], springs=s, springs_part=at['part'], springs_model=at['model'], springs_with_grip=gripped[at['part'], at['kind_of_stress']][0], asks=asks, used=now, used_part=where['part'], used_kind=where['kind_of_stress'], used_model=where['model']))
        say('   for hours:', out[-1])
    return out


def numbers(rows, hold):
    m = lambda c: min(r['margin'] for r in rows if r['case'] == c)
    g = lambda F, b: max(sum(give(o, f, b).values()) for o in OPEN for f in F)
    y = 100 * min(r['margin_to_yield'] for r in rows if r['case'] == 'side_100N' and r['unknowns'])
    down = lambda v: math.floor(v * 10 + 1e-6) / 10                       # margins are rounded down
    d = {f'fea.rail_{c}_margin': [down(m(c)), 1] for c in ('grip_100N', 'side_50N', 'side_100N', 'one_finger_100N', 'grip_70N_held')}
    d |= {'fea.rail_give_grip_50N_mm': [round(g([(50.0, 0, 0)], True), 2), 2], 'fea.rail_give_side_50N_mm': [round(g([(0, 50.0, 0), (0, -50.0, 0)], False), 2), 2], 'fea.rail_yield_side_N': [float(5 * math.floor(y / 5)), 0]}
    d |= {f'fea.rail_grip_held_max_{h["o"]:g}_N': [float(5 * math.floor(h['may'] / 5 + 1e-6)), 0] for h in hold}      # each finger, springs included, rounded down
    json.dump(d, open(os.path.join(OUT, 'numbers_fea_rail.json'), 'w', encoding='utf8', newline='\n'), indent=1)
    return d


def report():
    rows = json.load(open(os.path.join(OUT, 'rail.json'), encoding='utf8'))['rows']
    have = {r['case'] for r in rows}
    if not {*CASES, *PARTS} <= have:
        return say('not all cases are there yet, no text written:', *sorted({*CASES, *PARTS} - have))
    hold = hours()
    d = numbers(rows, hold)
    n = {k.replace('fea.rail_', ''): v[0] for k, v in d.items()}
    L = []
    for c in (*CASES, *PARTS):
        seen = {}
        for r in rows:
            if r['case'] == c and (r['part'] not in seen or r['margin'] < seen[r['part']]['margin']):
                seen[r['part']] = r
        for r in sorted(seen.values(), key=lambda r: r['margin'])[:5 if c in CASES else 9]:
            u = 'N' if 'N' in r['kind_of_stress'].split(', ')[-1:] else '%' if 'percent' in r['kind_of_stress'] else 'MPa'
            L.append(f'| {c} | {r["part"]} | {r["kind_of_stress"].replace(", N", "")} | {r["stress_MPa"]:.3g} {u} | {r["allowed_MPa"]:.3g} {u} | {r["margin"]:.2f} |')
    top = lambda c, p, w='': max(r['stress_MPa'] for r in rows if r['case'] == c and r['part'] in p and r['kind_of_stress'].startswith(w))
    shells = ('Front Shell', 'Back Shell')

    def closed_stop(F):
        """highest stress along and across in the shells when both jaws hit the closed stop with F"""
        q, m = hand(0.0, stop='closed', push=(F, F)), {'along': 0.0, 'across': 0.0}
        for k in BODYLIKE:
            for (p, w), v in stress(basis(k, 1), q['body'], 'short', where=region(k, basis(k, 1))).items():
                if p in shells and 'free' in v:
                    m[w] = max(m[w], v['free'][0])
        return m
    soft = hit('closed', 30, 1.0)
    s = closed_stop(soft)
    say('closed stop with 1.0 N m at 30 rpm:', round(soft), 'N', s)
    F0, F1 = 100.0, hit('closed', SOON['rpm'], SOON['Nm'])
    a, b = closed_stop(F0), closed_stop(F1)
    ok = min(F0 + (LIMITS['short'][i] - a[w]) * (F1 - F0) / (b[w] - a[w]) for i, w in enumerate(('along', 'across')))      # force on the closed stop that the wall takes
    held = dict(held_across=top('springs_held', shells, 'across'), held_along=top('springs_held', shells, 'along'))
    o = np.linspace(0, 140, 141)
    f1 = one_finger(0.0)
    more = held | dict(hold_to=float(5 * (np.interp(F_spr(140) * min(5 / held['held_across'], 10 / held['held_along'], 1), F_spr(o), o) // 5)), stop_along=top('stop_slow', shells, 'along'), stop_across=top('stop_slow', shells, 'across'), soft=soft, soft_along=s['along'], closed_slow=F1, open_slow=hit('open', SOON['rpm'], SOON['Nm']), closed_fast=hit('closed', RPM_MAX, 2.43), rubber=RUBBER['closed'], soon_rpm=SOON['rpm'], soon_Nm=SOON['Nm'],
                       stop_ok=5 * (ok // 5), stop_ok_Nm=math.floor(10 * max(T for T in np.arange(.02, 4, .02) if hit('closed', SOON['rpm'], T) <= ok) + 1e-6) / 10,
                       jaw_limit=top('one_finger_limit', ('Jaw',)), one_ok=5 * (f1 * min(1, 130 / top('one_finger_limit', ('Jaw',))) // 5), jaw_7=top('motor_7Nm_grip', ('Jaw',)), one_7=max(q[1][0][0] for q in CASES['motor_7Nm_one_finger'][2]),
                       jaw_yield=10 * (276 / top('one_finger_limit', ('Jaw',)) * f1 // 10), tight=top('foot_tightened', shells, 'along'), tight_held=top('foot_tightened_held', shells, 'along'),
                       insert=top('side_100N', ('M3 inserts behind the rails',)), insert_side=5 * (100 * 500 / top('side_100N', ('M3 inserts behind the rails',)) // 5), window_ok=5 * (100 * 8 / top('side_100N', shells, 'across') // 5))
    more |= {f'finger{n}': math.ceil(max(100 * r['stress_MPa'] / r['allowed_MPa'] for r in rows if r['case'] == 'one_finger_limit' and r['part'] == f'Hard Finger {n}')) for n in (62, 80)}
    moved = [r['other_mesh_percent'] for r in rows if r['unknowns'] and r['other_mesh_percent'] is not None and r['margin'] < 1.3]
    more |= dict(mesh_up=math.ceil(max(moved)), mesh_down=math.ceil(-min(moved)))
    say({k: round(float(v), 1) for k, v in more.items()})
    up = lambda v: f'{math.ceil(v - 1e-6):.0f} %'
    more |= dict(hours_table='\n'.join(f'| {h["o"]:g} mm | {F_spr(h["o"]):.0f} N | {up(h["springs"])}, {h["springs_part"]} | {h["asks"]:.0f} N | {up(h["used"])}, {h["used_part"]} | {5 * math.floor(h["may"] / 5 + 1e-6):.0f} N, {h["part"]} |' for h in hold))
    low, wide = hold[0], hold[-1]
    assert all(h['springs_part'] in shells and h['springs_with_grip'] < 1.01 * h['springs'] for h in hold), 'the text says that the springs load the end walls, and that a grip adds nothing there'
    assert all(h['asks'] < h['may'] for h in hold) and low['springs'] == min(h['springs'] for h in hold) and wide['springs'] == max(h['springs'] for h in hold), 'the text says that the grip itself stays inside our limit, and that the wide hand is the worst'
    assert round(held['held_across'], 2) == 5.11, 'the third mesh and the thicker wall were tried when this was 5.11 MPa: try them again or take both sentences out'
    weak, plain = min(hold, key=lambda h: h['may']), {'Hard Finger 62': 'printed finger of 62 mm', 'Hard Finger 80': 'printed finger of 80 mm', 'Jaw': 'jaw'}
    more['hours_words'] = (f'The springs alone use {up(low["springs"])} of the limit in the end walls that hold them when the hand is closed, and {up(wide["springs"])} when it is wide open. A grip adds less than 1 % there. '
                           + (f'So with a part of more than about {more["hold_to"]:.0f} mm these walls are over our limit for hours, by up to {math.ceil(wide["springs"] - 100 - 1e-6)} %, with any force. They stay far from the yield point of 20 MPa. ' if wide['springs'] > 100 else '')
                           + f'The places that carry the grip itself have more room. The weakest of them is the {plain[weak["part"]]}, and it may hold {5 * math.floor(weak["may"] / 5 + 1e-6):.0f} N for hours. The firmware asks for {max(h["asks"] for h in hold):.0f} N at most.')
    words = 'So it is inside our limit at every opening.' if more['hold_to'] >= 140 else f'It is inside this limit up to an opening of about {more["hold_to"]:.0f} mm.'
    t = TEXT.format(**n, **more, hold_words=words, thumb=thumb()) + '\n## Table\n\nThe five parts with the smallest margin of every load case. Margin = allowed divided by calculated, above 1 is inside our limit. All parts: [rail.csv](rail.csv).\n\n| Load case | Part | Stress | Calculated | Allowed | Margin |\n|---|---|---|---|---|---|\n' + '\n'.join(L)
    t += '\n\nAccident cases (side_100N, motor_7Nm, motor_7Nm_grip, motor_7Nm_one_finger, stop_fast) are compared with yield, all others with our own limits. Screws, inserts and glue get twice our normal limit there.\n\n## Checked by hand\n\n| What | By hand | Model |\n|---|---|---|\n' + '\n'.join(f'| {a} | {b} | {c} |' for a, b, c in checks()) + '\n'
    open(os.path.join(OUT, 'rail.md'), 'w', encoding='utf8', newline='\n').write(t)
    pictures()
    say(json.dumps(d, indent=1))


TEXT = """# Strength of OLGA Rail

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress more than 1 mm away from sharp edges. Above 1 is inside our limit. Accidents are compared with the yield point, where the part bends for good. All rows are in [rail.csv](rail.csv). A push such as 0/50/0 N there means: outward, toward the shell of this finger, up. Make them again with `python dev/simulation/fea/olga/rail.py`.

Nothing breaks in normal use. Smallest margins: grip 100 N {grip_100N_margin}, grip 70 N for hours {grip_70N_held_margin}, 50 N from the side {side_50N_margin}, 100 N on one finger alone {one_finger_100N_margin}, 100 N from the side against yield {side_100N_margin}. The next sections show the places that need care.

## The closed stop

With {soon_rpm:.0f} rpm and {soon_Nm:.1f} N m a jaw without fingers hits the closed stop with {closed_slow:.0f} N, because the springs push too and the rubber is only {rubber:.1f} mm thick. That gives {stop_along:.0f} MPa along the layers (16 allowed, 40 is yield) and {stop_across:.1f} across (8 allowed, 20 is yield). Up to about {stop_ok:.0f} N the wall is inside our limit, that is {stop_ok_Nm:.1f} N m at {soon_rpm:.0f} rpm. With 1.0 N m it is {soft:.0f} N and {soft_along:.0f} MPa. The open stop gets {open_slow:.0f} N and is fine. Full speed gives {closed_fast:.0f} N at both ends and is above yield.

## The end walls that hold the springs

The springs pull with 55 N on each wall when the hand is wide open. The wall then sees {held_across:.1f} MPa across the layers and {held_along:.1f} along. For hours we allow 5 and 10. {hold_words} Warm plastic creeps faster. So do not let the hand wait wide open, and look at these walls now and then. At the weakest place a third mesh with elements of 0.5 mm gives the same value. For a next version we tried a wall that is 0.5 mm thicker behind the springs, 5.0 instead of 4.5 mm. It gives 4.9 MPa, only 3 % less. The thick spring itself is at our limit for the wire when the hand is wide open.

## Grip for hours

Both fingers on a part, force of each finger. Our limits for hours are lower, because printed plastic creeps. The springs pull on the end walls all the time, so a part of the limit is used before the hand grips.

| Open | Each spring pulls | The springs alone use | The firmware holds | With this grip | The grip itself may be |
|---|---|---|---|---|---|
{hours_table}

{hours_words}

## One finger alone

With all that the torque limit allows (208 N) the jaw sees {jaw_limit:.0f} MPa beside a screw of the rack, 130 allowed, 276 is yield. Up to about {one_ok:.0f} N every part is inside its limit. This counts for the 62 mm finger, which uses {finger62:.0f} % of its own limit with 208 N. The 80 mm finger uses {finger80:.0f} %, and with it the jaw reaches its limit at about 160 N ([experiments](../../../experiments/rail/README.md)).

The motor can give 7 N m. On a part between both fingers nothing yields, but the jaw is close: {jaw_7:.0f} of 276 MPa. On one finger alone it would be {one_7:.0f} N: the jaw bends for good from about {jaw_yield:.0f} N, the printed finger from about 500 N. So the torque limit in the firmware protects the hand and must be tested.

## The side screws of the foot

The wall has 0.2 mm of air to the robot plate. A tight screw closes it and bends the wall as long as the hand is mounted: {tight:.0f} MPa along the layers on the first day (16 allowed), and {tight_held:.0f} after the plastic has crept (10 allowed). It is far from yield, and most of the screw force goes straight into the robot plate.

## What gives way first from the side

The melted-in inserts behind the rails. 100 N from the side pull with {insert:.0f} N on one insert. We guess that it holds 500 N for a short time, that would be about {insert_side:.0f} N from the side. Close behind it is the lower round corner of the side window in the end wall. It is inside our limit up to about {window_ok:.0f} N and yields at about {yield_side_N:.0f} N, hand wide open.

## How far a fingertip gives way

{give_grip_50N_mm} mm at 50 N of grip, {give_side_50N_mm} mm at 50 N from the side, at the worst opening, 5 mm below the tip. All parts together, without play.

## What is not covered

- Contact is simple. These joints count as glued although they are only pressed:
  - rails on the shells over their whole length
  - ears of the motor plate on the shells, motor on three rings round its screws
  - the shells to each other in rings round the four long screws and the two lower dowels. The two upper dowels have 0.1 mm of air and carry nothing here
  - jaw to blocks and rack in rings round the screws
- The foot on the robot plate and one shell on the other can only push, never pull. That is calculated for every load.
- Left out: the pull of the tightened screws (only the side screws of the foot have a case), friction at the foot, soldered inserts, the small screw holes in the model of the whole body, heat, wear, fatigue, a hit by a fast robot.
- The deck is calculated until it lies on the springs. What a thumb pushes above {thumb:.0f} N goes into the springs.
- Screws, inserts and glue are calculated by formula with forces from the model. The limits for inserts in plastic (250 N for hours, 500 N short) are not measured. A rail screw with 0.3 N m pulls with about 500 N on its insert. That is more than any load of the hand, and as much as we guess an insert can hold. Pull some in a test print, and tighten one until it gives way.
- Sharp corners and edges have no true stress in such a model. The table has the value beside them, the csv file has both.
- The thin edge of a foot strip under the screw head is not judged. It is squeezed there and may yield a little.
- Every part is calculated with two meshes, and the finer one counts. The weakest places of the two shells have models of their own, with elements of 0.7 to 1.4 mm. Where the margin is below 1.3, the finer mesh raised the stress by at most {mesh_up:.0f} % and lowered it by at most {mesh_down:.0f} %. Places with more reserve can differ more, see the column other_mesh_percent.
- The foot strips are glued to their pockets over 0.2 mm. The model joins them stiffly over this gap.

## Pictures

![Body, 100 N from the side](rail_side_100N_body.jpg)
![Jaw, 100 N from the side](rail_side_100N_jaw.jpg)
![Jaw, grip 100 N](rail_grip_100N_jaw.jpg)
![Finger alone](rail_one_finger_limit_finger62.jpg)
![Closed end wall, full speed](rail_stop_fast_closed.jpg)
![End wall, springs for hours](rail_springs_held_end_wall.jpg)
"""


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['list']:
        for k, v in CASES.items():
            print(f'{k:20s} {v[0]}')
        print(*PARTS)
    elif a[:1] == ['solve']:
        for n, k in zip(a[1::2], a[2::2]):
            basis(n, int(k))
            _open.clear()
    elif a[:1] == ['report']:
        report()
    else:
        bad = [k for k in a if k not in CASES and k not in PARTS]
        if bad:
            raise SystemExit(f'no case {bad}, see: python rail.py list')
        for k in a or [*CASES, *PARTS]:
            store(solve_case(k))
        report()
