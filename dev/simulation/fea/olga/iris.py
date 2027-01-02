"""Strength of every loaded part of OLGA Iris on the final CAD. Everything is calculated, nothing was measured. Uses dev/simulation/fea.

    python iris.py                      every load case of every part, writes results/iris.json, iris.csv, iris.md, numbers_fea_iris.json and pictures
    python iris.py list                 names of the cases
    python iris.py side_50N stop_fast   only these, the other rows in the files stay as they are
    python iris.py solve arm 1 crown 0  only the slow step of these models (names: see MODELS), mesh 0 = coarse, 1 = fine
    python iris.py report               table, numbers and text again from the rows that are there

How it works. The slow models are solved once for unit forces (1 N at every place where something pushes). Every load case is then a sum of these results. That is exact, because the calculation is linear.
  arm       one arm with its sector, the steel core of the pivot, the inner ring of the big bearing and the steel core of the finger. Five loose parts: they only push on each other, and the two M6 pull them together.
            A joint is divided into pieces with one force on each. Their borders are cut into the faces first, so both meshes have the same pieces. The glue round the core of the finger counts as a filling: it takes the air away and can be pressed, but it does not pull.
  socket    the head of the arm alone, with the steel core of the finger, and very small pieces and elements where the core leaves its socket. Only this model counts there. first_socket is the same with the hexagon as it stood in the first drawing
  soft, soft_socket, soft_first   the same arm and heads with plastic that has crept to half of its stiffness, for the forces in the joints when a load stays for hours
  house     crown and body, each with its own mesh. They only push on each other at the seam, the three M4 pull them together. The foot only pushes on the robot plate
  tooth     a slice of three teeth of a sector. A whole tooth in the big model would be far too coarse
  fine      where a model is too coarse, it is solved again with small elements at these places (arm_floor, arm_screws, arm_sector, arm_core, crown_stop, crown_seat, crown_web): first 0.55 to 0.6 mm in the whole place, then 0.3 mm round its weakest points
            The round roots of the three columns of the crown (crown_root, crown_left, crown_rear) have 1.1 mm and then 0.7 mm all round. Their weakest points were solved once more with 0.55 and 0.3 mm (roots), as a check
  joint     crown and body again with small elements round one of the three M4 (crown_screw, body_screw)
  robot, hub, foot   Robot Plate with the forces of the foot, hub with its glued gear, and a piece of the foot round one side screw
The forces at bearings and teeth follow from the balance of an arm, so they do not depend on how stiff the parts are.
Slow results are kept in a cache folder outside the repo (OLGA_FEA_CACHE, or olga_iris_fea in the temp folder). They are made new when the CAD changes. No model has more than about 235,000 unknowns, that needs 2 to 5 GB of memory. All models together take a bit more than one hour, then the load cases some minutes.
Units mm, N, MPa. World frame of the hand: +Y front, +Z to the fingertips, z = 0 on the robot flange. Arm frame: the pivot is the z axis, the finger stands at x = 45, heights are world heights."""
import contextlib
import csv
import glob
import hashlib
import io
import json
import math
import os
import re
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
IRIS, COMMON = os.path.join(ROOT, 'mechanical', 'iris'), os.path.join(ROOT, 'mechanical', 'common')
sys.path[:0] = [IRIS, os.path.join(HERE, '..'), COMMON, os.path.join(ROOT, 'mechanical', 'cadkit')]
import numpy as np                                                     # noqa: E402
import params as D                                                     # noqa: E402
import params_body as P                                                # noqa: E402
import olga_shared as S                                                # noqa: E402
import calc as K                                                       # noqa: E402   springs, grip forces, stops: the same numbers as the design
from select_faces import All, Box, Cyl, Plane, Rect, Ring, Sel         # noqa: E402

OUT = os.path.join(HERE, 'results')
CACHE = os.environ.get('OLGA_FEA_CACHE') or os.path.join(tempfile.gettempdir(), 'olga_iris_fea')
LIMITS = dict(short=(16.0, 8.0), held=(10.0, 5.0), accident=(40.0, 20.0))      # PET-CF along, across the layers. accident: yield, the lower end of 20 to 25. The same as for OLGA Link and OLGA Rail
AL5 = dict(E=69000.0, yield_=193.0, allow=90.0)                        # 5052-H32, the weaker one of the two sheets that the drawings allow
HARD = dict(yield_=600.0, allow=300.0)                                 # bearing ring and pinion: hardened steel, far from their limit. Low values on purpose
OPEN = (4.0, 40.0, 80.0, 120.0, 150.0)                                 # the openings of calc.py
MOTION = json.load(open(os.path.join(IRIS, 'motion.json'), encoding='utf8'))
PAD_Z, UP, LOW, TOOTH_Z = K.PAD_Z, K.UP, K.LOW, K.TOOTH_Z              # 165.1 force at a fingertip, 5 below its end; middle of the two bearings; middle of the teeth
T20 = math.tan(math.radians(20))
WASHER = 82.0                                                          # N, every wave washer lifts its arm. 57 to 82 N with the tolerances of the parts (Smalley SSB-0095, see params.py), the larger one counts
TORQUE = dict(m6=0.5, m4=0.5)                                          # N m, M6 of arm and finger, M4 of the crown: as in the build guide (steps.json)
FIRST_M6 = 1.0                                                         # N m, the M6 in the first drawing. There the steel core of the finger had no glue
CLAMP6 = 1000 * TORQUE['m6'] / (.2 * 6)                                # N, pull of a tight M6
CLAMP4 = 1000 * TORQUE['m4'] / (.2 * 4)                                # N, pull of a tight M4 of the crown
STOP_AT = sum(P.PAD['r']) / 2                                          # 23.6 from the pivot: middle of a rubber stop
LAND = (12.8, 13.6)                                                    # where a 6805 with seals has steel at the face of its inner ring: bore and its round, shoulder 27.2
K_UP, K_LOW = 50e3, 32e3                                               # N/mm, radial stiffness of 6805 and 6802 at some hundred N (usual values for ball bearings of this size without preload)
K_GEAR = 2 * 25 / .0026 * 12 ** 2                                      # N mm/rad at the output of the motor: the same gearbox as in rail.py, 25 N at each of two racks at 12 mm move them by 0.0026 mm
say = lambda *a: print(*a, flush=True)
rad, polar = math.radians, P.polar


# ================================================================ unit results of one mesh, kept on disk
def stamp(*extra):
    """changes when a part changes. Comments, the texts of the parts and the notes for the drawings (DRAW) do not count"""
    import ast
    h = hashlib.sha256(repr(extra).encode())
    for f in sorted(glob.glob(os.path.join(IRIS, 'par*.py')) + [os.path.join(COMMON, n) for n in ('olga_shared.py', 'olga_shared_parts.py', 'gear2d.py')]):
        tree = ast.parse(open(f, encoding='utf8').read())
        tree.body = [n for n in tree.body if not (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'DRAW' or isinstance(n, ast.Import) and n.names[0].name.startswith('gdt'))]
        for n in ast.walk(tree):
            if isinstance(n, (ast.Module, ast.FunctionDef)) and ast.get_docstring(n, False) is not None:
                n.body = n.body[1:] or [ast.Pass()]
        h.update(ast.dump(tree).encode())
    return h.hexdigest()[:10]


class Basis:
    """one mesh with the results of many unit loads, only on the surface: there every stress is highest.
    X nodes of the surface, F triangles of six nodes, u (case, node, 3); n, b node and body of every stress s (case, n, 6), only at corners of elements; cc (case, case) movements; jf (joint, case, 6) forces in bonded joints; sf forces of the supports"""

    def __init__(self, file):
        d = np.load(file, allow_pickle=True)
        for k in ('X', 'F', 'FB', 'lines', 'u', 's', 'n', 'b', 'far', 'cc', 'jf', 'sf', 'net'):
            setattr(self, k, d[k])
        self.names, self.cases, self.info = list(d['names']), list(d['cases']), d['info'].item()
        self.at = self.X[self.n]
        self.ix = {c: i for i, c in enumerate(self.cases)}

    def vec(self, load):
        v = np.zeros(len(self.cases))
        for c, f in load.items():
            v[self.ix[c]] += f
        return v

    def mix(self, a, load):
        v = self.vec(load)
        k = np.flatnonzero(v)
        return np.tensordot(v[k], a[k], 1)

    def moves(self, load):
        """{unit load: movement of its place in its direction}"""
        return dict(zip(self.cases, self.cc @ self.vec(load)))

    def shape(self, load):
        """movement of every surface node, loose parts with the way that they move as a whole"""
        u, v = self.mix(self.u, load).astype(float), self.vec(load)
        for (b, c), net in zip(self.info['loose'], self.net):
            a = net.T @ v / WEAK
            k = np.unique(self.F[self.FB == b])
            u[k] += a[:3] + np.cross(a[3:], self.X[k] - c)
        return u

    def joints(self, load):
        """{joint: force and moment (N, N mm) that the second body puts on the first one, about the middle of the joint}"""
        v = self.vec(load)
        return {n: np.einsum('cj,c->j', self.jf[i], v) for i, n in enumerate(self.info['joints'])}

    def holds(self, load):
        """{support: force and moment on the part}"""
        v = self.vec(load)
        return {n: np.einsum('cj,c->j', self.sf[i], v) for i, n in enumerate(self.info['sup'])}


def joint_forces(sol, spec):
    """forces that go through a bonded joint, from the elements of its first body. spec: {name: (body a, body b, middle, test(points))}"""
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


WEAK = np.array([.1, .1, .1, 250, 250, 250])                           # N/mm and N mm/rad: a loose part is held so softly that it takes no force from the real joints


def three_points(x):
    """holds a loose part at three points of its surface, just enough that it cannot move away. All loads of a part together are in balance, so no force is left there"""
    v = np.full(x.shape, np.nan)
    far = lambda d: int(np.argmax(d))
    a = far(np.linalg.norm(x - x.mean(0), axis=1))
    b = far(np.linalg.norm(x - x[a], axis=1))
    w = (x[b] - x[a]) / np.linalg.norm(x[b] - x[a])
    c = far(np.linalg.norm(np.cross(x - x[a], w), axis=1))
    n = np.cross(w, x[c] - x[a])
    v[a] = 0
    v[b, np.argsort(np.abs(w))[:2]] = 0
    v[c, far(np.abs(n))] = 0
    return v


def float_(m, *names):
    """these parts are not fastened to anything in the model. keep() adds the way they move as a whole"""
    for n in names:
        m.prescribe(All().of(n), three_points, name='three points of ' + n)
    m.loose_parts = names


def keep(model, mesh, sols, file):
    """writes the results of one mesh, solved in several portions of cases (sols makes them one after the other)"""
    import scipy.sparse as sp
    from scipy.spatial import cKDTree
    N, F, FB = len(mesh.names), mesh.F, mesh.FB
    ns, inv = np.unique(F, return_inverse=True)                        # nodes of the surface
    F = inv.reshape(F.shape)
    key = np.unique(mesh.F[:, :3].astype(np.int64) * N + FB[:, None])   # a stress for every corner node and body
    cases, U, us, Sg, Fs, jf, sf, net = [], [], [], [], [], [], [], []
    loose = []
    for n in getattr(model, 'loose_parts', ()):
        b = mesh.names.index(n)
        k = np.unique(mesh.T[mesh.B == b])
        loose.append((b, k, mesh.X[k].mean(0)))
    for sol in sols:
        cases += sol.cases
        g = sol.f.reshape(len(sol.cases), -1, 3)
        net.append(np.array([np.concatenate([g[:, k].sum(1), np.cross(mesh.X[k] - c, g[:, k]).sum(1)], 1) for _, k, c in loose]).reshape(len(loose), len(sol.cases), 6))
        row = np.searchsorted(sol.rkey, key)
        U.append(sol.u.reshape(len(sol.cases), -1)), us.append(np.asarray(sol.u[:, ns], np.float32))
        Sg.append(np.asarray([q[row] for q in sol.sig], np.float32)), Fs.append(sp.csr_matrix(sol.f.reshape(len(sol.cases), -1)))
        jf.append(joint_forces(sol, getattr(model, 'joints', {})))
        q = []
        for s in sol.sup:
            f = s['R'][:, s['nodes']] if 'R' in s else s['F']
            q.append(np.concatenate([f.sum(1), np.cross((mesh.X[s['nodes']] - s['centre'])[None], f).sum(1)], 1))
        sf.append(np.array(q).reshape(len(sol.sup), len(sol.cases), 6))
        last = sol
        sol.K = sol.P = sol.f = sol.back = None
    cc = np.asarray(sp.vstack(Fs) @ np.concatenate(U).T)
    skew = abs(cc - cc.T).max() / abs(cc).max()
    net = np.concatenate(net, 1)
    for q in net:
        cc = cc + q / WEAK @ q.T
    n, b = key // N, (key % N).astype(int)
    X = mesh.X[n]
    far = np.full((len(X), 2), 99.0)
    sup = [s['nodes'] for s in last.sup if s['kind'] != 'spring' and not s['quiet'] and not s['name'].startswith('three points')] + [np.unique(mesh.F[s.mask(mesh.tri)]) for s in getattr(model, 'pressed', [])]
    for k, q in enumerate((last.sharp, np.unique(np.concatenate(sup)) if sup else [])):
        if len(q):
            far[:, k] = cKDTree(mesh.X[q]).query(X)[0]
    info = dict(unknowns=last.ndof, elements=len(mesh.T), size=mesh.size, flat=len(mesh.flat), mats=model.mats, joints=list(getattr(model, 'joints', {})), sup=[s['name'] for s in last.sup], gaps=getattr(model, 'gaps', {}), skew=skew, loose=[(b, c) for b, _, c in loose])
    look = np.full(len(mesh.X), -1)
    look[ns] = np.arange(len(ns))
    L = look[mesh.edge_lines] if len(mesh.edge_lines) else np.zeros((0, 3), int)
    np.savez(file, X=mesh.X[ns], F=F, FB=FB, lines=L[(L >= 0).all(1)], u=np.concatenate(us), s=np.concatenate(Sg), n=look[n], b=b, far=far, cc=(cc + cc.T) / 2, jf=np.concatenate(jf, 1), sf=np.concatenate(sf, 1), net=net, names=np.array(mesh.names), cases=np.array(cases), info=np.array(info, dtype=object))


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


def mesh_of(model, size, smallest, refine=(), curvature=6, max_dof=200000, outside=None):
    """a mesh below max_dof unknowns. The mesh program fails at some sizes with thin rings, then the next size is tried. outside = smallest element away from the fine places"""
    from fea import make_mesh
    for k in range(14):
        try:
            with only_there(refine, outside) if outside else contextlib.nullcontext():
                m = make_mesh(model.bodies, model.sels(), size, refine=refine, curvature=curvature, smallest=smallest, bonds=model.bonds)
        except Exception as e:
            say(f'   size {size:.2f}: no mesh ({str(e).splitlines()[0][:90]})')
            size = size * (0.96 if k % 2 else 1.07)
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
        refine = [(*r[:-1], r[-1] * q) for r in refine]
    raise RuntimeError(f'{model.title}: no mesh found')


def solve(model, file, portion=40, near=1.0, **size):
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
    keep(model, m, portions(), file)


_open = {}
base = lambda n: n.split('_')[0]                                       # 'arm_socket' is the arm with a fine mesh at its socket


def opened(name, file):
    B = Basis(file)
    B.model = name
    if base(name) in ('crown', 'body'):                                # where these two stand on each other is a joint, too
        B.far[:, 1] = np.minimum(B.far[:, 1], from_seam(B.at))
    return B


def basis(name, mesh=1):
    """unit results of a model, from the cache or new"""
    if (name, mesh) in _open:
        return _open[name, mesh]
    os.makedirs(CACHE, exist_ok=True)
    make, sizes = MODELS[name]
    f = os.path.join(CACHE, f'{name}_{mesh}_{stamp(name, sizes[mesh], VERSION.get(name, 1))}.npz')
    if not os.path.exists(f):
        for old in glob.glob(os.path.join(CACHE, f'{name}_{mesh}_*.npz')):
            os.remove(old)
        t = time.time()
        solve(make(mesh) if name.endswith(('socket', '_first')) else make(), f, **sizes[mesh])      # the pieces of contact at the socket are smaller in the finer mesh
        say(f'   {name}, mesh {mesh}: {time.time() - t:.0f} s')
    _open[name, mesh] = opened(name, f)
    return _open[name, mesh]


# ================================================================ small helpers for the models
def bx(x0, x1, y0, y1, z0, z1):
    from build123d import Box as B3, Pos
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * B3(x1 - x0, y1 - y0, z1 - z0)


def rod(r, z0, z1, x=0.0, y=0.0):
    from build123d import Cylinder, Pos
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cone(r0, r1, z0, z1, x=0.0, y=0.0):
    from build123d import Cone, Pos
    return Pos(x, y, (z0 + z1) / 2) * Cone(r0, r1, z1 - z0)


def hexa(af, z0, z1, x=0.0, turn=0.0):
    from build123d import Polygon, Pos, extrude
    r = af / 2 / math.cos(rad(30))
    return Pos(x, 0, z0) * extrude(Polygon(*[(r * math.cos(rad(turn + 60 * i)), r * math.sin(rad(turn + 60 * i))) for i in range(6)], align=None), z1 - z0)


def solid(s):
    return max(s.solids(), key=lambda q: q.volume)


_cad = {}


def cad(name, **k):
    """a part of the CAD as a solid. Kept in the cache folder, because the body needs more than a minute"""
    from build123d import export_brep, import_brep
    from geometry import solid as load
    n = f'cad_{stamp(name, k)}'
    if n not in _cad:
        f = os.path.join(CACHE, n + '.brep')
        if not os.path.exists(f):
            os.makedirs(CACHE, exist_ok=True)
            export_brep(solid(load(name, **k)), f)
        _cad[n] = solid(import_brep(f))
    return _cad[n]


class Where(Sel):
    """all surface elements for which test(middles, normals) is true"""

    def __init__(self, test, name):
        self.test, self.name = test, name

    def __repr__(self):
        return self.name

    def mask(self, t):
        return self.test(t.c, t.n)


def turned(c, a, at=(0.0, 0.0)):
    """points or directions seen in a frame at the place at, turned by a degrees"""
    k, s, x, y = math.cos(rad(a)), math.sin(rad(a)), c[:, 0] - at[0], c[:, 1] - at[1]
    return np.column_stack([k * x + s * y, k * y - s * x, c[:, 2]])


def scored(shape, lines):
    """the same solid. Its faces are divided along these lines and circles, so that every mesh finds the same pieces of a joint. lines: (point, point) or (x, radius, z) for a level circle"""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Splitter
    from build123d import Compound, Edge, Plane as Flat
    lists = type(BRepAlgoAPI_Splitter().Arguments())
    a, b = lists(), lists()
    a.Append(shape.wrapped)
    for q in lines:
        b.Append((Edge.make_line(*[tuple(map(float, p)) for p in q]) if len(q) == 2 else Edge.make_circle(q[1], Flat((q[0], 0, q[2])))).wrapped)
    s = BRepAlgoAPI_Splitter()
    s.SetArguments(a)
    s.SetTools(b)
    s.SetFuzzyValue(1e-3)
    s.Build()
    new = solid(Compound(s.Shape()))
    say(f'      faces {len(shape.faces())} -> {len(new.faces())}, volume {shape.volume:.4f} -> {new.volume:.4f}')
    assert abs(new.volume / shape.volume - 1) < 1e-5 and len(new.faces()) > len(shape.faces()), 'the lines do not lie on the faces'
    return new


def spokes(angles, r0, z0, r1, z1, x=0.0):
    """borders on a flat ring or a cone round (x, 0)"""
    return [((x + r0 * math.cos(rad(a)), r0 * math.sin(rad(a)), z0), (x + r1 * math.cos(rad(a)), r1 * math.sin(rad(a)), z1)) for a in angles]


def levels(r, turn, heights, x=0.0):
    """borders across the six upright flats of a hexagon round (x, 0), r: from the middle to a flat, turn: direction of a corner"""
    c = [(x + r / math.cos(rad(30)) * math.cos(rad(turn + 60 * i)), r / math.cos(rad(30)) * math.sin(rad(turn + 60 * i))) for i in range(7)]
    return [((*c[i], z), (*c[i + 1], z)) for i in range(6) for z in heights]


def ahead(c, x=0.0, y=0.0):
    """direction of points seen from (x, y), degrees"""
    return np.degrees(np.arctan2(c[:, 1] - y, c[:, 0] - x))


def off(a, b):
    return np.abs((a - b + 180) % 360 - 180)


UNITS = (('x', (1, 0, 0), (0, 0, 0)), ('y', (0, 1, 0), (0, 0, 0)), ('z', (0, 0, 1), (0, 0, 0)), ('A', (0, 0, 0), (1, 0, 0)), ('B', (0, 0, 0), (0, 1, 0)), ('C', (0, 0, 0), (0, 0, 1)))


def six(m, sel, point, name, only='xyzABC', back=None):
    """six unit loads on one area, about a point. back: the same loads the other way on the area of another part, for a joint between two loose parts"""
    for k, F, M in UNITS:
        if k in only:
            m.remote(sel, point=point, F=F, M=M, case=name + k, name=name + k)
            if back is not None:
                m.remote(back, point=point, F=-np.array(F), M=-np.array(M), case=name + k, name=name + k + ' back')


def pair(m, a, b, n, name, gap=0.0):
    """two loose parts that push each other apart with 1 N: on area a along n, on area b against n. gap: air between them, minus = they are pulled together"""
    m.force(a, n, case=name, name=name)
    m.force(b, -np.array(n, float), case=name, name=name + ' back')
    m.gaps = getattr(m, 'gaps', {}) | {name: gap}


def settle(C, w, gap, loose):
    """forces between parts that only push. C (n, n): how far every pair opens for 1 N at every pair, w: how far the loads open it, gap: air at the start. loose: False = this pair is fastened, its force can have both signs.
    Found with least squares without negative numbers (the energy of the parts is smallest)"""
    from scipy.linalg import cholesky, solve_triangular
    from scipy.optimize import nnls
    b = w + gap
    e, i = np.flatnonzero(~loose), np.flatnonzero(loose)
    x = np.zeros(len(b))
    if len(e):
        H = np.linalg.solve(C[np.ix_(e, e)], np.column_stack([C[np.ix_(e, i)], b[e]]))
        C2, b2 = C[np.ix_(i, i)] - C[np.ix_(i, e)] @ H[:, :-1], b[i] - C[np.ix_(i, e)] @ H[:, -1]
    else:
        C2, b2 = C, b
    s = 1 / np.sqrt(np.diag(C2))
    L = cholesky((C2 + C2.T) / 2 * s[:, None] * s, lower=True)
    x[i] = s * nnls(L.T, -solve_triangular(L, b2 * s, lower=True), maxiter=50 * len(i))[0]
    if len(e):
        x[e] = -(H[:, :-1] @ x[i] + H[:, -1])
    return x


# ================================================================ the models
PLAIN = {'params_body.WORD': dict(h=0, z=0, r=0)}                      # no letters
RIM = 29.3                                                             # the sector of the arm model ends here, just below its tooth roots
HEX = [D.CORE_TURN + 30 + 60 * i for i in range(6)]                    # directions of the six flats of a finger socket, arm frame
WALLS = [(D.CORE_Z, 112.0), (112.0, 115.5), (115.5, 118.8), (118.8, D.ARM_Z[1])]      # four heights of every flat
INSIDE = [('Sector', D.PIVOT_Z - D.CORE['gap'], 63.0), ('Sector', 72.0, 80.0), ('Sector', 84.0, 91.0), ('Arm', D.NECK_END, 101.0), ('Arm', 109.0, D.PIVOT_Z + D.CORE['l'] + D.CORE['gap'])]      # where the steel core of the pivot can lean on the flats of its hole when the play is used up
SINK = D.M6['sink']
LEG_AT, COIL_Z = 17.0, 72.0                                            # the legs of a spring push this far from the pivot (they end at 19), and its coil leans on the sleeve of the sector at about this height
FOOT_AREA = math.sqrt(3) / 2 * D.CORE['af'] ** 2 - math.pi * (D.M6['d'] / 2) ** 2      # mm2, end of a steel core on the floor of its socket, without the screw hole


def tooth_way(o):
    """(along the pitch circle, away from the pivot) at the place where the pinion touches the sector, arm frame"""
    p = rad(D.phi(o))
    return np.array([math.sin(p), math.cos(p), 0]), np.array([math.cos(p), -math.sin(p), 0])


def sector(hi=RIM):
    """the sector without its teeth"""
    return solid(cad('iris/parts_drive.py:Sector') - (rod(40, 70, 95) - rod(hi, 70, 95)))


def arm(load='short'):
    """One arm in its own frame, everything that turns with it. All loads of a case together are in balance. load='held': the plastic has crept to half of its stiffness."""
    from fea import Model
    m = Model('Arm of OLGA Iris')
    m6, (z0, z1), L = D.M6, D.TOP_BRG, D.L
    rh, rs = m6['head'] / 2, m6['d'] / 2
    zt, zb, zf = D.ARM_Z[1] - SINK, D.SLEEVE_Z + SINK, D.ARM_Z[0] + SINK      # big end of the three cones
    rm = 6.0                                                           # M6 heads are 12 wide, the holes 12.6
    k, g = rm - rs, rh - rm
    a, b, c = D.PIVOT_Z, D.PIVOT_Z + D.CORE['l'], D.CORE_Z
    af, pl = D.CORE['af'] / 2, D.CORE['play'] / 2
    six_, eight = [30 + 60 * i for i in range(6)], [22.5 + 45 * i for i in range(8)]      # borders between the pieces of a joint
    head, tail, screw = spokes(six_, rs, zt - g - k, rm, zt - g), spokes(six_, rm, zb + g, rs, zb + g + k), spokes(six_, rm, zf + g, rs, zf + g + k, L)
    neck_, seat_ = [spokes(eight, LAND[0], z, LAND[1], z) + [(0, r, z) for r in LAND] for z in (z1, z0)]
    floor_ = lambda r0, r1: [p for q in six_ for p in spokes([q], r0, c, r1 / math.cos(rad((q - D.CORE_TURN) % 60 - 30)), c, L)]
    steps = lambda who, lo, hi: sorted({z for w, p, q in INSIDE if who in (None, w) for z in (p, q) if lo + .01 < z < hi - .01})
    walls = [lo for lo, _ in WALLS[1:]]
    m.add('Arm', scored(cad('iris/parts_drive.py:Arm'), head + screw + neck_ + floor_(rs, af + pl) + levels(af + pl, D.CORE_TURN, walls, L) + levels(af + pl, 0, steps('Arm', D.NECK_END, b + D.CORE['gap']))
                        + [(0, rm, zt - g), (L, rm, zf + g)]), 'petcf', layers='z', load=load)
    m.add('Sector', scored(sector(), tail + seat_ + levels(af + pl, 0, steps('Sector', a - D.CORE['gap'], D.NECK_END)) + [(0, rm, zb + g)]), 'petcf', layers='z', load=load)
    core = hexa(D.CORE['af'], a, b) + rod(rs - .3, b - 1, zt - g - k + .01) + cone(rs, rm, zt - g - k, zt - g) + rod(rs - .3, zb + g + k - .01, a + 1) + cone(rm, rs, zb + g, zb + g + k)
    m.add('Pivot core', scored(solid(core), head + tail + levels(af, 0, steps(None, a, b))), 'steel')
    mid = (z0 + z1) / 2
    m.add('Ring', scored(solid(rod(13.7, z0, z1) + rod(14.6, mid - 2, mid + 2) - rod(12.5, z0 - 1, z1 + 1)), neck_ + seat_), 'steel', **HARD)
    post = hexa(D.CORE['af'], c, c + D.CORE['l'], L, D.CORE_TURN) - rod(2.5, 116.8, c + 15, L) - cone(2.5, 0.01, c + 15 - .001, c + 16.5, L) + rod(rs - .3, zf + g + k - .01, c + 1, L) + cone(rm, rs, zf + g, zf + g + k, L)
    m.add('Finger post', scored(solid(post), screw + floor_(rs - .3, af) + levels(af, D.CORE_TURN, walls + [D.ARM_Z[1]], L)), 'steel')
    for p, q in (('Arm', 'Ring'), ('Ring', 'Sector'), ('Arm', 'Pivot core'), ('Sector', 'Pivot core'), ('Arm', 'Finger post')):
        m.loose(p, q)
    float_(m, 'Arm', 'Sector', 'Pivot core', 'Ring', 'Finger post')
    # loads from outside
    top = Box(z=(D.ARM_Z[1] + 15, None)).of('Finger post')
    six(m, top, (L, 0, PAD_Z), 'tip', 'xyzAB')
    six(m, Cyl('z', at=(0, 0), r=14.6).of('Ring'), (0, 0, UP), 'up', 'xyz')
    six(m, Cyl('z', at=(0, 0), r=D.SHAFT[1], span=D.LOW_BRG).of('Sector'), (0, 0, LOW), 'low', 'xy')
    m.force(Plane(z=D.LOW_BRG[1]).of('Sector'), (0, 0, 1), case='lowz')
    for i, o in enumerate(OPEN):
        t, e = tooth_way(o)
        at = (D.RS * e[0], D.RS * e[1], TOOTH_Z)
        q = Cyl('z', at=(0, 0), r=RIM, span=(D.SEC_Z[0], D.PIN_Z[1])).of('Sector') & Where(lambda c, n, a=-D.phi(o): off(ahead(c), a) < 5.5, f'teeth at {o:g}')
        m.remote(q, point=at, F=t, case=f'tooth{i}t')
        m.remote(q, point=at, F=e, case=f'tooth{i}r')
    m.remote(Cyl('z', at=(0, 0), r=D.SPR_ROOM).of('Sector'), point=(0, 0, 80.3), M=(0, 0, 1), case='spring')
    six(m, Cyl('z', at=(0, 0), r=D.SHAFT[0], span=(D.LOW_BRG[1], D.SEC_Z[0])).of('Sector'), (0, 0, COIL_Z), 'coil', 'xy')
    f = D.SEC_FIRST
    m.remote(Where(lambda c, n: (np.abs(turned(c, f)[:, 1]) < .01) & (turned(c, f)[:, 0] > P.PAD['r'][0]) & (c[:, 2] > P.PAD['z'][0] - .5), 'end of the sector at the open stop').of('Sector'), point=(*polar(STOP_AT, f), sum(P.PAD['z']) / 2), F=(*polar(1, f - 90), 0), case='stop')
    m.force(Ring('z', at=(0, 0), on=D.ARM_Z[0], r=(P.LIP_R, 17.2)).of('Arm'), (0, 0, 1), case='rest')
    # joints: six pieces of every cone, eight of every clamped ring, four heights of every flat of the socket
    def rim(sel, body, x, a, w):
        return sel.of(body) & Where(lambda c, n: off(ahead(c, x), a) <= w / 2, f'{a:.0f} deg round {x:g}')
    for n, body, x, s, lo, hi in (('head', 'Arm', 0.0, 1, zt - g - k, zt - g), ('tail', 'Sector', 0.0, -1, zb + g, zb + g + k), ('screw', 'Arm', L, -1, zf + g, zf + g + k)):
        on = lambda c, n_, lo=lo, hi=hi, x=x: (c[:, 2] > lo - .01) & (c[:, 2] < hi + .01) & (np.hypot(c[:, 0] - x, c[:, 1]) < rm + .01) & (np.abs(n_[:, 2]) > .4) & (np.abs(n_[:, 2]) < .95)
        steel = 'Finger post' if x else 'Pivot core'
        for i in range(6):
            q = math.cos(rad(45))
            w = np.array([*polar(q, 60 * i), -s * q])                  # the steel head pushes the plastic outward and away from itself
            pair(m, rim(Where(on, f'cone {n}'), body, x, 60 * i, 60), rim(Where(on, f'cone {n}'), steel, x, 60 * i, 60), w, f'{n}{i}', gap=-q)
    neck, seat = Ring('z', at=(0, 0), on=z1, r=LAND), Ring('z', at=(0, 0), on=z0, r=LAND)
    for i in range(8):
        pair(m, rim(neck, 'Arm', 0, 45 * i, 45), rim(neck, 'Ring', 0, 45 * i, 45), (0, 0, 1), f'neck{i}')
        pair(m, rim(seat, 'Ring', 0, 45 * i, 45), rim(seat, 'Sector', 0, 45 * i, 45), (0, 0, 1), f'seat{i}')
    floor = Where(lambda q, n: (np.abs(q[:, 2] - c) < .01) & (np.hypot(q[:, 0] - L, q[:, 1]) < 5.9) & (np.abs(n[:, 2]) > .9), 'floor of the socket')
    for i in range(6):
        pair(m, rim(floor, 'Finger post', L, 60 * i, 60), rim(floor, 'Arm', L, 60 * i, 60), (0, 0, 1), f'floor{i}')
    for i, a in enumerate(HEX):
        d = np.array([*polar(1, a), 0])
        for j, (lo, hi) in enumerate(WALLS):
            on = lambda r, s: Where(lambda c, n, r=r, s=s, d=d, lo=lo, hi=hi: (np.abs((c[:, 0] - L) * d[0] + c[:, 1] * d[1] - r) < .01) & (n @ d * s > .99) & (c[:, 2] > lo) & (c[:, 2] < hi), f'flat {i} {j} {r:.2f}')
            pair(m, on(af + pl, -1).of('Arm'), on(af, 1).of('Finger post'), d, f'wall{i}{j}', gap=pl)
    for i in range(6):
        a = 30 + 60 * i
        d = np.array([*polar(1, a), 0])
        for j, (body, lo, hi) in enumerate(INSIDE):
            on = lambda r, s: Where(lambda c, n, r=r, s=s, d=d, lo=lo, hi=hi: (np.abs(c[:, 0] * d[0] + c[:, 1] * d[1] - r) < .01) & (n @ d * s > .99) & (c[:, 2] > lo) & (c[:, 2] < hi), f'inside {i} {j} {r:.2f}')
            pair(m, on(af + pl, -1).of(body), on(af, 1).of('Pivot core'), d, f'core{i}{j}', gap=pl)
    # friction holds the clamped faces against sliding and turning
    six(m, neck.of('Arm'), (0, 0, z1), 'hold neck ', 'xyC', back=neck.of('Ring'))
    six(m, seat.of('Ring'), (0, 0, z0), 'hold seat ', 'xyC', back=seat.of('Sector'))
    six(m, floor.of('Finger post'), (L, 0, c), 'hold floor ', 'xyC', back=floor.of('Arm'))
    m.pressed = [neck.of('Arm'), neck.of('Ring'), seat.of('Sector'), seat.of('Ring'), floor.of('Arm')] + [Where(lambda c, n, lo=lo, hi=hi, x=x: (c[:, 2] > lo - .01) & (c[:, 2] < hi + .01) & (np.hypot(c[:, 0] - x, c[:, 1]) < rm + .01) & (np.abs(n[:, 2]) > .4) & (np.abs(n[:, 2]) < .95), 'cones') for lo, hi, x in ((zt - g - k, zt - g, 0.0), (zb + g, zb + g + k, 0.0), (zf + g, zf + g + k, L))]
    return m


def tooth():
    """a slice 2 mm thick of three teeth with the real outline, held far from the teeth. 1 N along the pitch circle for every mm of the width, on one tooth alone.
    flank: the highest place where a tooth carries everything in a good gear. tip: at its very tip, when a neighbour is printed badly. The layers lie in the plane of the gear, so a tooth is bent along its layers"""
    import gear2d
    from build123d import Polygon, extrude
    from fea import Model
    st = rad(D.STEP)
    root, flank = gear2d.space(D.M, D.ZS, D.THIN, n_f=7, n_i=9, rho=D.ROOT)
    half = root + flank[1:]                                            # from the middle of a space to the tip
    pts = []
    for k in range(-1, 2):
        o, e = (k - .5) * st, (k + .5) * st
        pts += [(o + a, r) for a, r in half] + [(e - a, r) for a, r in half[::-1]]
    pts = [p for i, p in enumerate(pts) if i == 0 or abs(p[0] - pts[i - 1][0]) + abs(p[1] - pts[i - 1][1]) > 1e-9]
    w = 1.5 * st
    ring = [(24.0, w - 2 * w * i / 6) for i in range(7)]
    m = Model('One tooth of OLGA Iris')
    m.add('Sector', extrude(Polygon(*[(r * math.cos(a), r * math.sin(a)) for a, r in pts] + [(r * math.cos(a), r * math.sin(a)) for r, a in ring], align=None), 2.0), 'petcf', layers='z')
    m.fix(Box(x=(22.0, 24.02)), name='rest of the sector')
    side = [(r * math.cos(st / 2 - a), r * math.sin(st / 2 - a), r) for a, r in flank]
    m.pressed = []
    for case, want in zip(('flank', 'tip'), contact()):
        i = max(k for k in range(len(side) - 1) if side[k][2] <= want - 1e-6)
        (x0, y0, _), (x1, y1, _) = side[i], side[i + 1]
        m.pressed.append(Box(x=(x0 - .02, x1 + .02), y=(min(y0, y1) - .02, max(y0, y1) + .02)))          # right under the force a stress has no true value
        m.remote(m.pressed[-1], point=((x0 + x1) / 2, (y0 + y1) / 2, 1.0), F=(-T20 * 2.0, -2.0, 0), case=case)
    return m


WIDTH = D.PIN_Z[1] - D.SEC_Z[0]                                        # 14.7: teeth in contact


def contact():
    """radii on the sector: the highest place where one tooth is alone, and the tip"""
    a = rad(20)
    ra1, rb1, ra2, rb2 = D.RP + D.M, D.RP * math.cos(a), D.RS + D.M, D.RS * math.cos(a)
    e2 = math.sqrt(ra2 ** 2 - rb2 ** 2)
    z = math.sqrt(ra1 ** 2 - rb1 ** 2) + e2 - (D.RP + D.RS) * math.sin(a)
    return math.hypot(rb2, e2 - (z - math.pi * D.M * math.cos(a))), ra2


# ================================================================ the head of an arm: very small pieces and elements where the steel core leaves its socket
CUT = 24.0                                                             # the arm is cut here, 21 mm from the middle of the socket, and held
FLAT = (D.CORE['af'] + D.CORE['play']) / 2 / math.sqrt(3)              # 2.92: half the width of a flat of the socket
TALL = [(D.CORE_Z, 112.0), (112.0, 115.5), (115.5, 117.3), (117.3, 118.8), (118.8, 120.0), (120.0, 120.8), (120.8, 121.3), (121.3, D.ARM_Z[1])]      # eight heights of a flat. The two lowest are one piece each
STRIPS = (.35, .8, 1.4), (.15, .35, .7, 1.4)                           # the others are divided into strips. Their borders, mm from both ends of a flat, for the coarser and the finer mesh
FIRST_TURN = 24.0                                                      # CORE_TURN of the first drawing


def socket(load='short', turn=D.CORE_TURN, strips=STRIPS[0]):
    """The head of an arm with the steel core of its finger. The steel presses hardest at the corners of the hexagon, on the last half millimetre under the rim. One force on a whole flat hides that, so the pieces are small here. load: as for arm(). turn: direction of a corner"""
    from fea import Model
    m, L = Model('Head of an arm of OLGA Iris'), D.L
    rh, rs, rm = D.M6['head'] / 2, D.M6['d'] / 2, 6.0
    zf, c, top = D.ARM_Z[0] + SINK, D.CORE_Z, D.ARM_Z[1]
    k, g = rm - rs, rh - rm
    af, pl = D.CORE['af'] / 2, D.CORE['play'] / 2
    whole = cad('iris/parts_drive.py:Arm', **({'params': {'params.CORE_TURN': turn}} if turn != D.CORE_TURN else {}))
    sides, mid = [30 + 60 * i for i in range(6)], [turn + 30 + 60 * i for i in range(6)]      # borders of the pieces of the cone, directions of the flats
    screw = spokes(sides, rm, zf + g, rs, zf + g + k, L)
    floor_ = lambda r: spokes(mid, rs - .3 if r == af else rs, c, r, c, L)

    def spot(i, r, s, z):
        a = rad(mid[i])
        return L + r * math.cos(a) - s * math.sin(a), r * math.sin(a) + s * math.cos(a), z
    cuts = [-FLAT + q for q in strips] + [FLAT - q for q in strips[::-1]]
    flats, lines = {}, {af + pl: [], af: []}
    for i in range(6):
        for j, (lo, hi) in enumerate(TALL):
            edges = [-9.0, *cuts, 9.0] if j > 1 else [-9.0, 9.0]
            flats |= {(i, j, n): (lo, hi, *q) for n, q in enumerate(zip(edges, edges[1:]))}
        for r, q in lines.items():
            w = r / math.sqrt(3)
            q += [(spot(i, r, -w, z), spot(i, r, w, z)) for z in [lo for lo, _ in TALL[1:]] + [top] * (r == af)]
            q += [(spot(i, r, s, TALL[2][0]), spot(i, r, s, top)) for s in cuts]
    m.add('Arm', scored(solid(whole & bx(CUT, 90, -60, 60, 90, 130)), screw + floor_(af + pl) + lines[af + pl] + [(L, rm, zf + g)]), 'petcf', layers='z', load=load)
    post = hexa(D.CORE['af'], c, 142.0, L, turn) - rod(2.5, 116.8, c + 15, L) - cone(2.5, 0.01, c + 15 - .001, c + 16.5, L) + rod(rs - .3, zf + g + k - .01, c + 1, L) + cone(rm, rs, zf + g, zf + g + k, L)
    m.add('Finger post', scored(solid(post), screw + floor_(af) + lines[af]), 'steel')
    m.loose('Arm', 'Finger post')
    float_(m, 'Finger post')
    m.fix(Plane(x=CUT).of('Arm'), name='rest of the arm')
    six(m, Box(z=(top + 15, None)).of('Finger post'), (L, 0, PAD_Z), 'tip', 'xyzAB')
    near = lambda a: Where(lambda q, n: off(ahead(q, L), a) <= 30, f'{a:.0f} deg')
    in_cone = Where(lambda q, n: (q[:, 2] > zf + g - .01) & (q[:, 2] < zf + g + k + .01) & (np.hypot(q[:, 0] - L, q[:, 1]) < rm + .01) & (np.abs(n[:, 2]) > .4) & (np.abs(n[:, 2]) < .95), 'cone')
    on_floor = Where(lambda q, n: (np.abs(q[:, 2] - c) < .01) & (np.hypot(q[:, 0] - L, q[:, 1]) < 5.9) & (np.abs(n[:, 2]) > .9), 'floor of the socket')
    for i in range(6):
        q = math.cos(rad(45))
        pair(m, in_cone.of('Arm') & near(60 * i), in_cone.of('Finger post') & near(60 * i), np.array([*polar(q, 60 * i), q]), f'screw{i}', gap=-q)
        pair(m, on_floor.of('Finger post') & near(turn + 60 * i), on_floor.of('Arm') & near(turn + 60 * i), (0, 0, 1), f'floor{i}')
    for (i, j, n), (lo, hi, s0, s1) in flats.items():
        d = np.array([*polar(1, mid[i]), 0])
        on = lambda r, s, d=d, lo=lo, hi=hi, s0=s0, s1=s1: Where(lambda c, n: (np.abs((c[:, 0] - L) * d[0] + c[:, 1] * d[1] - r) < .01) & (n @ d * s > .99) & (c[:, 2] > lo) & (c[:, 2] < hi)
                                                                 & (c[:, 1] * d[0] - (c[:, 0] - L) * d[1] > s0) & (c[:, 1] * d[0] - (c[:, 0] - L) * d[1] < s1), f'flat {i} {j} {n} {r:.2f}')
        pair(m, on(af + pl, -1).of('Arm'), on(af, 1).of('Finger post'), d, f'wall{i}{j}{n}', gap=pl)
    six(m, on_floor.of('Finger post'), (L, 0, c), 'hold floor ', 'xyC', back=on_floor.of('Arm'))
    m.pressed = [on_floor.of('Arm'), in_cone.of('Arm')]
    return m


def corner(i, r, z, turn=D.CORE_TURN):
    """a point near the corner i of the socket, r from its middle"""
    x, y = polar(r, turn + 60 * i)
    return round(D.L + x, 2), round(y, 2), z


# ================================================================ the two housings. World frame
PIV = [np.array(polar(D.R, a)) for a in D.PIVOTS]
BOLT = [np.array(polar(P.SCREW_R, a)) for a in P.SCREW_A]
RIM_N = 24                                                             # the seam under the wall of the crown is cut into so many pieces, each can push but not pull
REST_RING = (17.0, 18.0)                                               # the underside of an arm lies here on the crown when it is pressed down
OVER_CROWN = OPEN[:3]                                                  # up to this opening a finger stands above the top of the crown
FOOT_AT = [(y, x) for y in ((25.4, 33.0), (-33.0, -25.4)) for x in ((-36.0, -18.0), (-18.0, 0.0), (0.0, 18.0), (18.0, 36.0))]      # the ledges on the robot plate, in pieces


def inward(c):
    """distance from the outline of the hand at the seam, mm. The outline is a rounded triangle: three circles round the corners of a small triangle"""
    v, q, best = [np.array(polar(P.HEAD_C, a)) for a in D.PIVOTS], c[:, :2], np.inf
    for a, b in zip(v, v[1:] + v[:1]):
        t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        best = np.minimum(best, np.linalg.norm(q - a - t[:, None] * (b - a), axis=1))
    return P.HEAD_R - best


COLUMN = P.SPIGOT[0] + P.SPIGOT_PLAY, P.COL_R                          # every column of the crown stands on this ring of the body: round its nose up to its own radius


def ring_pieces(k, fine=None):
    """{name: (direction from, direction to, radius from, radius to, mm2)} of the ring under column k. At the screw with the fine mesh twelve pieces in two rows, else eight pieces in one"""
    n, (r0, r1) = 12 if fine == k else 8, COLUMN
    rows = {'a': (r0, (r0 + r1) / 2), 'b': ((r0 + r1) / 2, r1)} if fine == k else {'': (r0, r1)}
    return {f'column{k}_{i}{j}': (360 / n * (i - .5), 360 / n * (i + .5), a, b, math.pi * (b * b - a * a) / n) for i in range(n) for j, (a, b) in rows.items()}


def seam(part, depth, fine=None):
    """{name: area on this part} of the places where crown and body push on each other. depth: how far the wall lies inside the outline"""
    flat = lambda c, n: (np.abs(c[:, 2] - P.SEAM) < .01) & (np.abs(n[:, 2]) > .99)
    out = {}
    for k, (b, a) in enumerate(zip(BOLT, P.SCREW_A)):
        for name, (a0, a1, r0, r1, _) in ring_pieces(k, fine).items():
            def on_ring(c, n, b=b, a=a, a0=a0, a1=a1, r0=r0, r1=r1, small=fine == k):
                q = turned(c, a, b)
                r, w = np.hypot(q[:, 0], q[:, 1]), np.degrees(np.arctan2(q[:, 1], q[:, 0]))
                return flat(c, n) & (r > (r0 - .01 if small else 0)) & (r < (r1 if small else r1 + .5)) & (off(w, (a0 + a1) / 2) <= (a1 - a0) / 2)
            out[name] = Where(on_ring, f'ring under {name}').of(part)

        def web(c, n, b=b, a=a, small=fine == k):
            q = turned(c, a, b)
            r = np.hypot(q[:, 0], q[:, 1])
            return flat(c, n) & (inward(c) > depth) & (r > COLUMN[1] + (0 if small else .5)) & (np.abs(q[:, 1]) < P.RIBS['t'] / 2 + (.1 if small else .6)) & (q[:, 0] > 0)
        out[f'web{k}'] = Where(web, f'web at screw {k}').of(part)
    for i in range(RIM_N):
        out[f'rim{i}'] = Where(lambda c, n, a=360 / RIM_N * i: flat(c, n) & (inward(c) <= depth) & (off(ahead(c), a) <= 180 / RIM_N), f'rim {i}').of(part)
    return out


def from_seam(x):
    """distance of points from the areas where the crown stands on the body (ring and web of every column, and the wall) and from the walls of the M4 inserts"""
    flat, out, pull = inward(x), np.full(len(x), 99.0), np.full(len(x), 99.0)
    between = lambda v, a, b: np.maximum(np.maximum(a - v, v - b), 0.0)
    for b, a in zip(BOLT, P.SCREW_A):
        q = turned(x, a, b)
        web = np.hypot(np.maximum(COLUMN[1] - q[:, 0], 0.0), between(q[:, 1], -P.RIBS['t'] / 2, P.RIBS['t'] / 2))      # it runs from the ring outward to the wall
        out = np.minimum(out, np.minimum(between(np.hypot(q[:, 0], q[:, 1]), *COLUMN), np.where((flat > P.WALL) & (q[:, 0] > 0), web, 99.0)))
        pull = np.minimum(pull, np.hypot(np.hypot(q[:, 0], q[:, 1]) - 2.8, between(x[:, 2], P.INSERT_Z - P.INSERT_L, P.INSERT_Z)))
    return np.minimum(pull, np.hypot(np.minimum(out, between(flat, 0.0, P.WALL)), x[:, 2] - P.SEAM))


def half(m, sel, n, name, gap=0.0):
    """one side of a contact between two models: this part is pushed along n"""
    m.force(sel, n, case=name, name=name)
    m.gaps = getattr(m, 'gaps', {}) | {name: gap}


def crown(fine=None):
    """The crown alone. It lies on the body and is pulled down by three M4, so nothing holds it here. The forces at the seam come from house(). fine: number of a screw where the seam is cut into small pieces"""
    from fea import Model
    m = Model('Crown of OLGA Iris')
    m.add('Crown', cad('iris/parts_body.py:Crown', params=PLAIN), 'petcf', layers='z')
    float_(m, 'Crown')
    for k, (c, p) in enumerate(zip(PIV, D.PIVOTS)):
        for i in range(8):
            m.bearing(Cyl('z', at=c, r=P.TOP_SEAT, span=D.TOP_BRG), (*polar(1, p + 45 * i), 0), case=f'up{k}_{i}')
        m.force(Ring('z', at=c, on=D.TOP_BRG[1], r=(17.0, 18.4)), (0, 0, 1), case=f'lip{k}')
        m.force(Ring('z', at=c, on=P.TOP, r=REST_RING), (0, 0, -1), case=f'rest{k}')
        (r0, r1), (z0, z1) = P.PAD['r'], P.PAD['z']
        for case, a, y, s in (('open', p + P.STOP_A, P.PAD['t'], 1), ('shut', p + P.REST_A, 0.0, -1)):
            def face(q, n, c=c, a=a, y=y, s=s):
                w = turned(q, a, c)
                return (np.abs(w[:, 1] - y) < .01) & (turned(n, a)[:, 1] * s < -.99) & (w[:, 0] > r0) & (w[:, 0] < r1) & (w[:, 2] > z0 - .3) & (w[:, 2] < z1 + .3)
            m.force(Where(face, f'stop {case} {k}'), (*polar(s, a + 90), 0), case=f'{case}{k}')
    for i, o in enumerate(OVER_CROWN):
        m.force(Ring('z', at=PIV[0] + polar(D.L, D.PIVOTS[0] + 180 + D.phi(o)), on=P.TOP, r=(6.4, 8.0)), (0, 0, -1), case=f'top{i}')
    for n, s in seam('Crown', P.WALL + .05, fine).items():
        half(m, s, (0, 0, 1), n)
    for k, b in enumerate(BOLT):
        def cone_(c, n, b=b):
            return (np.hypot(c[:, 0] - b[0], c[:, 1] - b[1]) < 4.45) & (np.abs(n[:, 2]) > .3) & (np.abs(n[:, 2]) < .95) & (c[:, 2] > 100)
        half(m, Where(cone_, f'head {k}'), (0, 0, -1), f'bolt{k}', gap=-1.0)
        six(m, Cyl('z', at=b, r=P.SPIGOT[0], span=(P.SEAM - P.SPIGOT[1], P.SEAM)), (*b, P.SEAM), f'hold nose{k} ', 'xy')
    m.pressed = [Where(lambda c, n: (np.min([np.hypot(c[:, 0] - b[0], c[:, 1] - b[1]) for b in BOLT], axis=0) < 4.45) & (np.abs(n[:, 2]) > .3) & (np.abs(n[:, 2]) < .95) & (c[:, 2] > 100), 'heads')]
    return m


def foot_strips(m, part, hold=True):
    """the four Foot Strips, glued into the foot, each held at its countersink by the tight M4"""
    k, z = S.STRIP, S.SIDE_Z + S.SIDE_UP
    for s in (1, -1):
        for y in S.SIDE_Y:
            n, t = f'Foot Strip {"right" if s > 0 else "left"} {"front" if y > 0 else "rear"}', 1 if y > 0 else -1
            x, e = s * S.FOOT_X, abs(y) + k['l'] / 2
            m.add(n, bx(x - s * k['t'], x, 0, t * e, z - k['h'] / 2, z + k['h'] / 2) - side_cone(x, y, z), '6061', **AL5)
            box = Where(lambda c, q, s=s, t=t: (s * c[:, 0] > 36) & (s * c[:, 0] < 40.5) & (t * c[:, 1] > -1) & (t * c[:, 1] < 25) & (c[:, 2] < 11), f'pocket {s} {t}')
            for a, b, w in ((Plane(x=s * (S.FOOT_X - k['t'])), Plane(x=s * (S.FOOT_X - k['t'] - k['glue'])), 'behind'), (Plane(z=z + k['h'] / 2), Plane(z=z + k['h'] / 2 + k['gap']), 'above'), (Plane(y=t * e), Plane(y=t * (e + k['gap'])), 'end')):
                m.tie(b.of(part) & box, a.of(n), gap=.22, name=f'epoxy {w}, {n}')
            if hold:
                m.fix(on_cone(x, y, z).of(n), name='M4 ' + n[11:])


def side_cone(x, y, z):
    """what the M4 countersink takes out of a Foot Strip, x = its outside"""
    from build123d import Cone, Cylinder, Pos, Rot
    t, h, s = S.STRIP['t'], (S.SIDE_HEAD - S.SIDE_D) / 2, 1 if x > 0 else -1
    return Pos(x - s * t / 2, y, z) * Rot(0, 90, 0) * Cylinder(S.SIDE_D / 2, t + 2) + Pos(x - s * (S.SCREW_SINK + h / 2), y, z) * Rot(0, 90 * s, 0) * Cone(S.SIDE_D / 2, S.SIDE_HEAD / 2, h) + Pos(x, y, z) * Rot(0, 90, 0) * Cylinder(S.SIDE_HEAD / 2, 2 * S.SCREW_SINK)


def on_cone(x, y, z):
    """the cone of a Foot Strip where the head of the M4 sits"""
    s = 1 if x > 0 else -1
    return Where(lambda c, n: (np.hypot(c[:, 1] - y, c[:, 2] - z) < S.SIDE_HEAD / 2 + .05) & (s * c[:, 0] > abs(x) - S.STRIP['t'] + .1) & (np.abs(n[:, 0]) > .3) & (np.abs(n[:, 0]) < .95), f'cone {x:g} {y:g}')


RING_AT = [polar(D.RING_R, a) for a in D.RING_A]
EAR_AT = [polar(r, a) for r, a in D.MP_EARS]


def body(fine=None):
    """The body with its foot strips, the Motor Plate and a stiff motor. Held by the four side screws. The Motor Plate touches it only round its four M3.
    fine: number of a screw of the crown where the seam is cut into small pieces. This model has no foot, it is held at a cut at z = 34, far from the seam"""
    from fea import Model
    m = Model('Body of OLGA Iris' + (' round a crown screw' if fine is not None else ''))
    whole = cad('iris/parts_body.py:Body', params=PLAIN)
    m.add('Body', whole if fine is None else solid(whole & bx(-90, 90, -90, 90, 34, 90)), 'petcf', layers='z', holes=1.8)
    if fine is None:
        foot_strips(m, 'Body')
    else:
        m.fix(Plane(z=34).of('Body'), name='cut below')
    m.add('Motor Plate', cad('iris/parts_drive.py:Motor Plate'), '6061', holes=3.0, **AL5)
    m.add('Motor', solid(rod(26.4, 58.0, D.M_RING) - rod(19.6, 50, 80)), '6061')
    m.screws('Body', 'Motor Plate', [Ring('z', at=c, on=D.MP_TOP, r=(1.9, 3.3)) for c in EAR_AT])
    m.screws('Motor Plate', 'Motor', [Ring('z', at=c, on=D.M_RING, r=(1.4, 2.6)) for c in RING_AT])
    for k, (c, p) in enumerate(zip(PIV, D.PIVOTS)):
        for i in range(8):
            m.bearing(Cyl('z', at=c, r=P.LOW_SEAT, span=D.LOW_BRG).of('Body'), (*polar(1, p + 45 * i), 0), case=f'low{k}_{i}')
        m.force(Ring('z', at=c, on=D.LEDGE, r=(P.LEDGE_FLAT, 12.0)).of('Body'), (0, 0, -1), case=f'ledge{k}')
        (x, y), b = D.leg_low()
        q = c + np.array(turned(np.array([[x, y, 0.0]]), -p)[0, :2])   # where the lower leg leaves the coil, world
        b = p + b                                                      # and the way it runs

        def wall(w, n, q=q, b=b):
            v = turned(w, b, q)
            return (np.abs(v[:, 1] - D.LEG_W / 2) < .01) & (v[:, 0] > 12) & (v[:, 0] < P.LEG['reach'] + .1) & (v[:, 2] > D.LOW_BRG[1]) & (v[:, 2] < D.LOW_BRG[1] + 4)
        m.remote(Where(wall, f'slot for leg {k}').of('Body'), point=(*(q + polar(LEG_AT, b)), D.LOW_BRG[1] + 1), F=(*polar(1, b + 90), 0), case=f'leg{k}')
    six(m, Plane(z=58.0).of('Motor'), (0, 0, TOOTH_Z), 'motor')
    for i, (y, x) in enumerate(FOOT_AT if fine is None else ()):
        half(m, Plane(z=S.LEDGE_Z).of('Body') & Where(lambda c, n, x=x, y=y: (c[:, 0] > x[0]) & (c[:, 0] < x[1]) & (c[:, 1] > y[0]) & (c[:, 1] < y[1]), f'ledge {i}'), (0, 0, 1), f'foot{i}')
    for n, s in seam('Body', P.WALL + .05, fine).items():
        if n.startswith('rim'):                                        # the strip under the wall of the crown is 2.6 wide, the elements here are bigger: a wider strip gets the same force at the right place
            a = 360 / RIM_N * int(n[3:])
            wide = Where(lambda c, n_, a=a: (np.abs(c[:, 2] - P.SEAM) < .01) & (np.abs(n_[:, 2]) > .99) & (inward(c) <= 5.5) & (off(ahead(c), a) <= 180 / RIM_N), 'wide ' + n).of('Body')
            m.remote(wide, point=(*polar(P.head_r(a) - P.WALL / 2, a), P.SEAM), F=(0, 0, -1), case=n)
            m.gaps[n] = 0.0
        else:
            half(m, s, (0, 0, -1), n)
    for k, b in enumerate(BOLT):
        half(m, Cyl('z', at=b, r=2.8, span=(P.SCREW_BOSS[1], P.INSERT_Z)).of('Body'), (0, 0, 1), f'bolt{k}', gap=-1.0)
        s = Cyl('z', at=b, r=P.SPIGOT[0] + P.SPIGOT_PLAY, span=(P.SEAM - P.SPIGOT[1], P.SEAM)).of('Body')
        for n, F, M in UNITS[:2]:
            m.remote(s, point=(*b, P.SEAM), F=-np.array(F), M=M, case=f'hold nose{k} {n}')
    at = lambda c, z, r: lambda p: (np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]) < r) & (np.abs(p[:, 2] - z) < .02)
    m.joints = {f'plate{i}': ('Body', 'Motor Plate', (*c, D.MP_TOP), at(c, D.MP_TOP, 3.5)) for i, c in enumerate(EAR_AT)} | {f'ring{i}': ('Motor Plate', 'Motor', (*c, D.M_RING), at(c, D.M_RING, 2.8)) for i, c in enumerate(RING_AT)}
    return m


# ================================================================ balance of one arm
def grip_way(o):
    """(away from the middle, sideways) at a fingertip, arm frame. A part pushes the finger the first way when the hand grips"""
    a = rad(90 - D.phi(o) / 2)
    return np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])


def balance(o, f=(0.0, 0.0, 0.0), z=PAD_Z, stop=0.0, shut=0.0, springs=1.0, washer=WASHER):
    """everything that pushes on one arm at opening o when the force f (arm frame, N) acts on its finger at height z. stop, shut: force of the rubber stop on the open and on the closed end.
    Returns (unit loads of the model 'arm', what the arm puts on its surroundings). The tooth force is what is missing in the balance round the pivot, + opens"""
    f = np.array(f, float)
    T = springs * K.spring_T(o)
    t = (T - D.L * f[1] + (stop - shut) * STOP_AT) / D.RS
    tau, e = tooth_way(o)
    g = t * tau - abs(t) * T20 * e
    a = rad(D.LEG_LOW - D.phi(o))
    c = T / LEG_AT * np.array([math.cos(a), math.sin(a), 0])           # the spring leans on the arm: the other side of the force of its lower leg on the body
    s0, s1 = np.array([*polar(stop, D.SEC_FIRST - 90), 0]), np.array([*polar(shut, D.SEC_LAST + 90), 0])
    zs = sum(P.PAD['z']) / 2
    up = ((z - LOW) * f + (TOOTH_Z - LOW) * g + (COIL_Z - LOW) * c + (zs - LOW) * (s0 + s1)) / (UP - LOW)
    up[0] -= D.L * f[2] / (UP - LOW)
    low = f + g + c + s0 + s1 - up
    lift = washer + f[2]                                               # + the upper bearing lifts the crown at its lip, - the arm lies on the crown
    i = OPEN.index(o)
    u = {'tipx': f[0], 'tipy': f[1], 'tipz': f[2], 'tipA': 0.0, 'tipB': (z - PAD_Z) * f[0], f'tooth{i}t': t, f'tooth{i}r': -abs(t) * T20, 'spring': -T, 'coilx': c[0], 'coily': c[1], 'stop': stop,
         'upx': -up[0], 'upy': -up[1], 'upz': -max(lift, 0.0), 'lowx': -low[0], 'lowy': -low[1], 'lowz': washer, 'rest': max(-lift, 0.0)}
    u['tipA'] = -(z - PAD_Z) * f[1]
    return {k: v for k, v in u.items() if v}, dict(up=up[:2], low=low[:2], lift=max(lift, 0.0), rest=max(-lift, 0.0), tooth=t, gear=-g[:2], leg=T, coil=c[:2], stop=stop, shut=shut)


# ================================================================ the arm with its real joints
AIR = D.CORE['play'] / 2                                               # mm round a steel core that is as wide as in the drawing
GLUE = ('wall',)                                                       # the guide glues the steel core of the finger into its socket (joints 'wall'). The one of the pivot is only screwed (joints 'core')


def joints_of(B, air=AIR):
    """names of the joints, their places in the unit loads, air at the start (minus: the turn of a screw pulls them together), True = can only push. air: mm on every side of both steel cores"""
    n = list(B.info['gaps']) + [c for c in B.cases if c.startswith('hold ')]
    return n, np.array([B.ix[c] for c in n]), np.array([air if c.startswith(('wall', 'core')) else B.info['gaps'].get(c, 0.0) for c in n]), np.array([c in B.info['gaps'] for c in n])


def turned_by(n, gap, d):
    """air at the start when the M6 of the pivot is turned by d[0] and the one of the finger by d[1] mm"""
    return np.where(gap < 0, gap * np.where([c.startswith('screw') for c in n], d[1], d[0]), gap)


def tighten(B, pull=CLAMP6):
    """how far the two M6 are turned (mm) so that each pulls with this force while nothing else acts. The glue is still soft then. The models of the head have only the M6 of the finger"""
    k = ('tight', id(B), pull)
    if k not in _open:
        n, i, gap, loose = joints_of(B)
        C, q = B.cc[np.ix_(i, i)], math.cos(rad(45))
        there = [h for h in ('head', 'screw') if any(c.startswith(h) for c in n)]

        def force(d):
            x = settle(C, np.zeros(len(i)), turned_by(n, gap, d), loose)
            return [q * sum(v for c, v in zip(n, x) if c.startswith(h)) if h in there else pull for h in ('head', 'screw')]
        d = np.array([.02, .02])
        for _ in range(12):
            f = np.array(force(d))
            d = d * pull / np.maximum(f, 1e-6)
            if abs(f / pull - 1).max() < 1e-4:
                break
        _open[k] = d
    return _open[k]


CREPT = {'arm': 'soft', 'socket': 'soft_socket', 'first_socket': 'soft_first'}      # the same model with crept plastic


def arm_case(B, load, pull=CLAMP6, glue=GLUE, holds=False, air=AIR, soft=False, mesh=1):
    """(all unit loads with the forces in the joints, {joint: N}) for outside loads on the model 'arm' or on one of its head. They are in balance. pull: N of both tight M6. air: mm on every side of a steel core without glue.
    glue: joints that it fills. It sets when the two M6 are tight and nothing else pushes, so from then on the core has no air in the place where it stands at that moment. holds: the glue can also pull, else it can only be pressed.
    soft: after hours. The plastic has crept to half of its stiffness, and the screws stay turned as far as they are, so they pull less. mesh: of the soft model"""
    n, i, gap, loose = joints_of(B, air)
    gap, C = turned_by(n, gap, tighten(B, pull)), B.cc[np.ix_(i, i)]
    if glue:
        full = np.array([c.startswith(tuple(glue)) for c in n])
        gap = np.where(full, -(C @ settle(C, np.zeros(len(i)), gap, loose)), gap)
        loose = loose & ~(full & holds)
    A = basis(CREPT[B.model], mesh) if soft else B
    k = np.array([A.ix[c] for c in n])
    x = settle(A.cc[np.ix_(k, k)], A.cc[k] @ A.vec(load), gap, loose)
    j = dict(zip(n, x))
    return dict(load) | {c: v for c, v in j.items() if v}, j


# ================================================================ stress from the unit results
EDGE = 1.0                                                             # closer than this to an edge without a radius, a joint or a support a stress has no true value


def judge(mt, s, kind):
    """{name: (stress at every point, allowed, yield)}"""
    from materials import von_mises
    if not mt.printed:
        return {'von Mises': (von_mises(s), mt.d['allow'] if kind != 'accident' else mt.yield_, mt.yield_)}
    q, lim = mt.judge(s), LIMITS[kind]
    return {'along': (q['along layers'] * mt.along, lim[0], LIMITS['accident'][0]), 'across': (q['across layers'] * mt.across, lim[1], LIMITS['accident'][1])}


# ================================================================ crown and body with their real joints
M4_LONG = 205000 * 8.78 / 31.0                                         # N/mm: how stiff one M4 x 35 of the crown is, 31 mm of it are pulled
NO_ARM = dict(up=np.zeros(2), low=np.zeros(2), lift=0.0, rest=0.0, leg=0.0, stop=0.0, shut=0.0, gear=np.zeros(2))


def spun(v, a):
    """a flat vector turned by a degrees"""
    c, s = math.cos(rad(a)), math.sin(rad(a))
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def eight(name, f):
    """a force on a bearing seat (pivot frame) as a sum of two of its eight unit loads"""
    n = math.hypot(*f)
    if n < 1e-9:
        return {}
    a = math.degrees(math.atan2(f[1], f[0])) % 360
    i = int(a // 45) % 8
    return {f'{name}_{i}': n * math.sin(rad(45 * (i + 1) - a)) / math.sin(rad(45)), f'{name}_{(i + 1) % 8}': n * math.sin(rad(a - 45 * i)) / math.sin(rad(45))}


def house_loads(o, arms):
    """(loads of the crown, loads of the body, force and moment of the three teeth on the motor at the height of the teeth) for what three arms put on them at opening o"""
    c, b, g = {}, {}, np.zeros(6)
    for k, (q, p) in enumerate(zip(arms, D.PIVOTS)):
        w = 180 + D.phi(o)                                             # the arm frame, seen in the pivot frame
        c |= eight(f'up{k}', spun(q['up'], w)) | {f'lip{k}': q['lift'], f'rest{k}': q['rest'], f'open{k}': q['stop'], f'shut{k}': q['shut']}
        b |= eight(f'low{k}', spun(q['low'], w)) | {f'ledge{k}': WASHER if q is not NO_ARM else 0.0, f'leg{k}': q['leg'] / LEG_AT}
        F, at = spun(q['gear'], p + w), polar(D.RP, p)
        g += [F[0], F[1], 0, 0, 0, at[0] * F[1] - at[1] * F[0]]
    b |= {'motor' + a: v for a, v in zip('xyzABC', g)}
    return {k: v for k, v in c.items() if v}, {k: v for k, v in b.items() if v}, g


def seam_of(C, B):
    """names, places and sizes of the joints between crown and body, and under the foot"""
    k = ('seam', id(C), id(B))
    if k not in _open:
        both = [n for n in C.info['gaps']] + [n for n in C.cases if n.startswith('hold nose')]
        foot = [n for n in B.info['gaps'] if n.startswith('foot')]
        i, j, f = np.array([C.ix[n] for n in both]), np.array([B.ix[n] for n in both]), np.array([B.ix[n] for n in foot], int)
        M = np.zeros((len(both) + len(foot),) * 2)
        a, z = slice(0, len(both)), slice(len(both), None)
        M[a, a] = C.cc[np.ix_(i, i)] + B.cc[np.ix_(j, j)]
        M[a, z], M[z, a], M[z, z] = B.cc[np.ix_(j, f)], B.cc[np.ix_(f, j)], B.cc[np.ix_(f, f)]
        for n, name in enumerate(both):
            if name.startswith('bolt'):
                M[n, n] += 1 / M4_LONG
        loose = np.array([not n.startswith('hold') for n in both + foot])
        _open[k] = both, foot, i, np.concatenate([j, f]), M, loose
    return _open[k]


def house(c, b, clamp=CLAMP4, mesh=(1, 1), place=''):
    """(crown loads, body loads, {joint: N}) with the forces at the seam, at the three M4 and under the foot. clamp: force of every M4 while nothing else acts. place: '_screw' = the two models with the fine mesh at one screw"""
    C, B = basis('crown' + place, mesh[0]), basis('body' + place, mesh[1])
    both, foot, i, j, M, loose = seam_of(C, B)
    w = B.cc[j] @ B.vec(b)
    w[:len(both)] += C.cc[i] @ C.vec(c)
    names = both + foot
    bolts = [n for n, name in enumerate(names) if name.startswith('bolt')]
    k = ('bolts', id(C), id(B), clamp)
    if k not in _open:                                                 # how far every screw is turned, mm
        d = np.full(3, clamp / M4_LONG * 2)
        for _ in range(30):
            gap = np.zeros(len(names))
            gap[bolts] = -d
            f = settle(M, np.zeros(len(names)), gap, loose)[bolts]
            if abs(f / clamp - 1).max() < 1e-5:
                break
            d = d * clamp / np.maximum(f, 1e-3)
        _open[k] = d
    gap = np.zeros(len(names))
    gap[bolts] = -_open[k]
    x = settle(M, w, gap, loose)
    j = {n: float(v) for n, v in zip(names, x) if v}
    add = lambda a, d: {k: a.get(k, 0.0) + d.get(k, 0.0) for k in {**a, **d}}
    return add(c, {n: v for n, v in j.items() if not n.startswith('foot')}), add(b, j), j


# ================================================================ hub and foot
def hub():
    """hub with the pinion glued on, held at the three M2.5 of the motor disc and in its recess. The pinion is a plain steel ring without teeth"""
    from fea import Model
    m = Model('Hub of OLGA Iris')
    m.add('Hub', cad('iris/parts_drive.py:Hub'), '6061')
    m.add('Pinion', solid(rod(11.5, *D.PIN_Z) - rod(D.HUB['stem'], 70, 100)), 'steel', **HARD)
    for i, a in enumerate(D.DISC_A):
        m.fix(Ring('z', at=polar(D.DISC_R, a), on=D.M_DISC, r=(1.4, 2.7)).of('Hub'), name=f'M2.5 {i + 1}')
    m.slide(Cyl('z', at=(0, 0), r=D.HUB['boss'][0], span=(D.HUB['boss'][1], D.M_DISC)).of('Hub'), name='boss in the motor')
    m.screws('Hub', 'Pinion', [Cyl('z', at=(0, 0), r=D.HUB['stem'], span=(D.PIN_Z[0] + .3, D.HUB_Z[2] - .6))])
    six(m, Cyl('z', at=(0, 0), r=11.5).of('Pinion'), (0, 0, TOOTH_Z), 'motor')
    return m


def robot():
    """the Robot Plate, clamped round its four M6 (heads above, robot flange below), pulled at its four M4 threads and pressed by the foot. The same part and the same model as for OLGA Rail, here with the forces of this hand"""
    from fea import Model
    m = Model('Robot Plate')
    m.add('Robot Plate', cad('common/olga_shared_parts.py:Robot Plate'), '6061')
    for i, c in enumerate(S.M6):
        m.fix(Ring('z', at=c, on=S.M6_SEAT, r=(3.3, 5.0)) | Ring('z', at=c, on=0.0, r=(3.3, 6.0)), name=f'M6 {i + 1}')
    for s in (1, -1):
        for y in S.SIDE_Y:
            six(m, Cyl('x', at=(y, S.SIDE_Z), r=1.65, span=sorted((s * 29.8, s * 35.2))), (s * 38.0, y, S.SIDE_Z), f'{"right" if s > 0 else "left"} {"front" if y > 0 else "rear"} ', 'xyz')
    for i, (y, x) in enumerate(FOOT_AT):
        m.force(Plane(z=S.PLATE['t']) & Where(lambda c, n, x=x, y=y: (c[:, 0] > x[0]) & (c[:, 0] < x[1]) & (c[:, 1] > y[0]) & (c[:, 1] < y[1]), f'ledge {i}'), (0, 0, -1), case=f'foot{i}')
    return m


def plate_loads(body_load):
    """what the body does to the Robot Plate: forces of the four side screws and of the foot"""
    w = {f'{k[3:]} {c}': -float(f) for k, v in strip_forces(body_load).items() for c, f in zip('xyz', v)}
    return w | {k: v for k, v in body_load.items() if k.startswith('foot')}


PRESS = [(y, z) for y in ((0.5, 6.0), (6.0, 9.5), (9.5, 14.5), (14.5, 18.0), (18.0, 23.5)) for z in ((0.5, 4.0), (4.0, 7.8))]


def foot(which, load='short'):
    """the wall round one side screw with its Foot Strip and countersink, right side, held at the cuts. One screw pulls on the cone, the robot plate can push back at ten places of the inside. As for OLGA Rail"""
    from fea import Model
    t = 1 if which == 'front' else -1
    m = Model(f'Foot of OLGA Iris round one side screw, {which}')
    m.add('Body', solid(cad('iris/parts_body.py:Body', params=PLAIN) & bx(28, 41, 0, t * 37, 0, 34)), 'petcf', layers='z', load=load)
    y, z, q = t * abs(S.SIDE_Y[0]), S.SIDE_Z + S.SIDE_UP, S.STRIP
    m.add('Foot Strip', solid(bx(40 - q['t'], 40, 0, t * (abs(y) + q['l'] / 2), z - q['h'] / 2, z + q['h'] / 2) - side_cone(40.0, y, z)), '6061', **AL5)
    x, e = 40.0, abs(y) + q['l'] / 2
    for a, b, w in ((Plane(x=x - q['t']), Plane(x=x - q['t'] - q['glue']), 'behind'), (Plane(z=z + q['h'] / 2), Plane(z=z + q['h'] / 2 + q['gap']), 'above'), (Plane(y=t * e), Plane(y=t * (e + q['gap'])), 'end')):
        m.tie(b.of('Body') & Where(lambda c, n: (c[:, 2] < 11) & (t * c[:, 1] < 25), 'pocket'), a.of('Foot Strip'), gap=.22, name=f'epoxy {w}')
    m.fix(Plane(z=34).of('Body'), name='cut above')
    m.fix(Plane(x=28).of('Body'), name='cut beside')
    m.remote(on_cone(40.0, y, z).of('Foot Strip'), point=(38.5, y, z), F=(-1, 0, 0), case='screw')
    for i, (a, b) in enumerate(PRESS):
        m.force(Plane(x=S.PLATE['x'] + S.PLAY).of('Body') & Where(lambda c, n, a=a, b=b: (t * c[:, 1] > a[0]) & (t * c[:, 1] < a[1]) & (c[:, 2] > b[0]) & (c[:, 2] < b[1]), f'inside {i}'), (1, 0, 0), case=f'press{i}')
    return m


M4_PULL = 1000 / (.2 * 4)                                              # N, side screw M4 with 1.0 N m


def squeeze(model, gap=S.PLAY):
    """loads of a tight side screw: it pulls the wall onto the robot plate, which pushes back where the air is used up"""
    B = basis(model, 1)
    i = np.array([B.ix[f'press{k}'] for k in range(len(PRESS))])
    p = settle(B.cc[np.ix_(i, i)] + np.diag([1 / 2e5] * len(i)), B.cc[i, B.ix['screw']] * M4_PULL, np.full(len(i), gap), np.ones(len(i), bool))
    return {'screw': M4_PULL} | {f'press{k}': float(v) for k, v in enumerate(p) if v > 0}


# ================================================================ load cases
FINGERS = ('front', 'rear left', 'rear right')
REST = (0.0, 0.0, 0.0)                                                 # a finger that touches nothing
at_o = lambda key, o: float(np.interp(o, *np.array(MOTION[key]).T))
allowed = lambda o: at_o('torque_limit_one_printed_finger', o)         # N m: the firmware always keeps this one, because it cannot see how many fingers touch
most = lambda o: at_o('torque_limit', o)                               # N m: never more, also when a program is wrong
G = 9.81
CARGO, SWING = 1.0, 20.0                                               # kg, m/s2: part in the hand and how hard the robot moves it


def stop_force(rpm, Nm):
    """N on each of the three rubber stops when the hand opens at full width, with the formulas of calc.py"""
    hold = 3 * K.spring_T(150) / D.RATIO / 1000                        # N m that the springs take
    return float(round(K.hit(.5 * K.J * (2 * math.pi * rpm / 60) ** 2, max(0.0, Nm - hold))[1]))


def snap_force():
    """N between the fingers when only the motor driver stops and the springs shut the open hand"""
    w = K.snap(150, robot=24.0)[1] / K.lever(D.CLOSED) * D.RATIO       # rad/s of the motor at the end
    return float(round(K.meet(.5 * K.J * w * w)[0]))


def _cases():
    """{name: (text, limits, [(opening, (away from the middle, sideways, up) in N for the front, left and right finger, options)])}. The worst line counts"""
    c, r1 = {}, lambda v: round(float(v), 1)
    every = lambda F, **opt: [(o, 3 * ((r1(F(o)), 0.0, 0.0),), opt) for o in OPEN]
    only = lambda p: [tuple(p if k == i else REST for k in range(3)) for i in range(3)]
    one = lambda F: [(o, q, {}) for o in OPEN for q in only((r1(F(o)), 0.0, 0.0))]
    span = lambda F: '{:.0f} to {:.0f} N'.format(min(map(F, OPEN)), max(map(F, OPEN)))
    grip, full = lambda o: K.pad(allowed(o), o), lambda o: K.pad(most(o), o)
    c['grip_limit'] = (f'all three fingers on a round part, the most that the firmware gives, {span(grip)} each', 'short', every(grip))
    c['grip_full'] = (f'all three fingers on a round part with the torque that nothing may pass, {span(full)} each', 'short', every(full))
    hours = lambda o: float(np.interp(o, *np.array(MOTION['grip']['long_N']).T))
    c['grip_held'] = (f'all three fingers on a part for hours, {span(hours)} each', 'held', every(hours, soft=True))
    c['springs_held'] = ('only the springs, all the time', 'held', every(lambda o: 0.0, soft=True))
    pull = lambda o: K.inside(at_o('torque_limit_opening', o), o)
    c['inside_grip'] = (f'part held from inside, the fingers push outward, {span(pull)} each', 'short', every(lambda o: -pull(o)))
    c['one_finger_100N'] = ('100 N at the tip of one finger, the other two touch nothing', 'short', one(lambda o: 100.0))
    alone = lambda o: K.alone(allowed(o), o)
    c['one_finger_limit'] = (f'one finger alone is blocked and gets the motor and all three springs, {span(alone)}', 'short', one(alone))
    alone2 = lambda o: K.alone(most(o), o)
    c['one_finger_full'] = (f'the same with the torque that nothing may pass, {span(alone2)} (accident)', 'accident', one(alone2))
    way = [(math.cos(rad(a)), math.sin(rad(a)), 0.0) for a in range(0, 360, 45)] + [(0.0, 0.0, 1.0), (0.0, 0.0, -1.0)]
    knock = lambda f: [(o, q, {}) for o in OPEN for d in way for q in only(tuple(r1(f * v) + 0.0 for v in d))]
    c['side_50N'] = ('50 N at one fingertip from any side, from above and from below', 'short', knock(50.0))
    c['side_100N'] = ('100 N at one fingertip from any side, from above and from below (accident)', 'accident', knock(100.0))
    c['table_100N'] = ('100 N presses the hand onto the table, on all three tips or on one', 'short', [(o, q, {}) for o in OPEN for q in [3 * ((0.0, 0.0, -33.3),)] + only((0.0, 0.0, -100.0))])
    w = CARGO * (SWING + G)

    def swing(o, a):
        """the part pushes along direction a (world): more on the fingers in front of it, less on those behind it"""
        return tuple((max(r1(grip(o) + w * 2 / 3 * math.cos(rad(a - q - 270 - D.phi(o) / 2))), 0.0), 0.0, 0.0) for q in D.PIVOTS)
    c['robot_1kg'] = (f'the robot swings a part of {CARGO:g} kg with {SWING:g} m/s2, its weight on top, gripped as hard as the firmware allows', 'short',
                      [(o, swing(o, a), {}) for o in OPEN for a in range(0, 360, 30)] + [(o, 3 * ((r1(grip(o)), 0.0, r1(s * w / 3)),), {}) for o in OPEN for s in (1, -1)])
    v, top = MOTION['near_the_stops'], MOTION['speed_limit']['motor_rpm']
    N = lambda rpm, Nm: [(150.0, 3 * (REST,), dict(stop=stop_force(rpm, Nm)))]
    c['stop_slow'] = (f'into the open stops as the programs do it, {v["rpm"]} rpm and {v["max_Nm_open"]} N m, {N(v["rpm"], v["max_Nm_open"])[0][2]["stop"]:.0f} N on each', 'short', N(v['rpm'], v['max_Nm_open']))
    c['stop_limit'] = (f'into the open stops with the speed limit of the motor, {top} rpm and 2.43 N m, {N(top, 2.43)[0][2]["stop"]:.0f} N on each (accident)', 'accident', N(top, 2.43))
    c['stop_fast'] = (f'into the open stops at the full speed of the motor, 138 rpm, {N(138, 2.43)[0][2]["stop"]:.0f} N on each (accident)', 'accident', N(138, 2.43))
    s = snap_force()
    c['snap_shut'] = (f'the motor driver stops while the hand is open, the springs shut it: the fingers meet with {s:.0f} N (accident)', 'accident', [(OPEN[0], 3 * ((s, 0.0, 0.0),), {})])
    c['motor_7Nm'] = ('7 N m of the motor against the open stops (accident)', 'accident', [(150.0, 3 * (REST,), dict(stop=float(round((7000 * K.EFF * D.RATIO / 3 - K.spring_T(150)) / STOP_AT))))])
    c['motor_7Nm_grip'] = (f'7 N m of the motor and the springs on a part between all three fingers, {span(lambda o: K.pad(7.0, o))} each (accident)', 'accident', every(lambda o: K.pad(7.0, o)))
    c['motor_7Nm_one_finger'] = (f'7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, {span(lambda o: K.alone(7.0, o))} (accident)', 'accident', one(lambda o: K.alone(7.0, o)))
    return c


CASES = _cases()


def tell(pushes, opt):
    """a load line in words. Left and right: seen from the middle of the hand toward this finger, fingertips up"""
    if opt.get('stop'):
        return f'{opt["stop"]:.0f} N on each open stop'

    def one(p):
        a, b, z = p
        w = [f'{abs(a):g} N ' + ('outward' if a > 0 else 'inward')] * bool(a) + [f'{abs(b):g} N to the ' + ('left' if b > 0 else 'right')] * bool(b) + [f'{abs(z):g} N ' + ('up' if z > 0 else 'down')] * bool(z)
        return ' and '.join(w)
    if len(set(pushes)) == 1:
        return one(pushes[0]) + ' on every finger' if any(pushes[0]) else 'springs only'
    return ', '.join(f'{n} finger {one(p)}' for n, p in zip(FINGERS, pushes) if any(p))


def minus(a, b):
    return {k: a.get(k, 0.0) - b.get(k, 0.0) for k in {**a, **b}}


_arms, _heads, _lines = {}, {}, {}


def one_arm(o, p, stop=0.0, mesh=1, **how):
    """(loads of the model 'arm' without the ones of the tight screws, what it puts on its surroundings, forces in its joints). how: pull, glue, holds, air, soft of arm_case(). mesh: the one that the forces in the joints come from"""
    way = mesh, *sorted(how.items())
    k = (o, p, stop, way)
    if k not in _arms:
        A, (u, v) = basis('arm', mesh), grip_way(o)
        L, q = balance(o, p[0] * u + p[1] * v + np.array([0, 0, p[2]]), stop=stop)
        U, j = arm_case(A, L, mesh=mesh, **how)
        if way not in _arms:                                           # only the tight screws
            _arms[way] = arm_case(A, {}, mesh=mesh, **how)[0]
        _arms[k] = minus(U, _arms[way]), q, j
    return _arms[k]


class Load(dict):
    """loads of a model whose pieces of contact are not the same in both meshes. again(): the same push on the coarser one"""
    again = None


def one_head(o, p, mesh=1, head='socket', **how):
    """loads of a model of the head of an arm for the push p on its fingertip, without the ones of the tight M6. p None: only the tight M6. how: see one_arm()"""
    k = o, p, head, mesh, *sorted(how.items())
    if k not in _heads:
        B, (u, v) = basis(head, mesh), grip_way(o or OPEN[0])
        f = dict(zip(('tipx', 'tipy', 'tipz'), p[0] * u + p[1] * v + np.array([0, 0, p[2]]))) if p else {}
        U = arm_case(B, {c: float(x) for c, x in f.items() if x}, mesh=mesh, **how)[0]
        _heads[k] = Load(minus(U, one_head(None, None, mesh, head, **how)) if p else U)
        _heads[k].again = lambda: one_head(o, p, 0, head, **how)
    return _heads[k]


def line(o, pushes, opt):
    """all loads of one load line: three arms, crown, body, motor, and the forces in the joints"""
    k = (o, pushes, opt.get('stop', 0.0), opt.get('soft', False))
    if k not in _lines:
        arms = [one_arm(o, p, k[2], **({'soft': True} if k[3] else {})) for p in pushes]
        c, b, g = house_loads(o, [a[1] for a in arms])
        c1, b1, j = house(c, b)
        c0, b0, _ = house({}, {})
        c2, b2, _ = house(c, b, place='_screw')
        c3, b3, _ = house({}, {}, place='_screw')
        free = house(c, b, clamp=1.0)[2]                               # the same with screws that are only just tight: then a screw pulls as much as the loads ask for
        _lines[k] = dict(o=o, arms=arms, crown=minus(c1, c0), body=minus(b1, b0), crown_screw=minus(c2, c3), body_screw=minus(b2, b3), motor=g, seam=j, outside=(c, b), pull=max(free.get(f'bolt{i}', 0.0) for i in range(3)) - 1.0)
    return _lines[k]


# ================================================================ rows of the table
GROUP = {'Ring': None, 'Motor': None, 'Pinion': None, 'Pivot core': 'Steel core of the pivot', 'Finger post': 'Steel core of the finger', 'Foot Strip': 'Foot Strips'} | {f'Foot Strip {a} {b}': 'Foot Strips' for a in ('right', 'left') for b in ('front', 'rear')}
KIND = {'along': 'along the layers', 'across': 'across the layers'}
TEETH = 'Sector, teeth'


def at_screw(B, which=(0, 1, 2)):
    """stress points round the crown screws near the seam"""
    return (np.abs(B.at[:, 2] - P.SEAM) < 7.0) & (np.min([np.hypot(B.at[:, 0] - BOLT[i][0], B.at[:, 1] - BOLT[i][1]) for i in which], axis=0) < 7.5)


def at_mouth(B):
    """stress points of an arm round the mouth of its finger socket. They count only in the model 'socket', where the pieces of contact are small"""
    return (B.b == B.names.index('Arm')) & (B.at[:, 2] > 113.0) & (np.hypot(B.at[:, 0] - D.L, B.at[:, 1]) < 11.0)


def region(n, B):
    """stress points of a model that count: only the fine places in a model with a fine place, everything else in the plain one"""
    ball = lambda p, r: np.linalg.norm(B.at - np.asarray(p), axis=1) < .85 * r
    thrice = lambda p: [(*polar(math.hypot(p[0], p[1]), math.degrees(math.atan2(p[1], p[0])) + a), p[2]) for a in ((0, 120, 240) if n == 'crown' else (0,))]      # the crown has every place three times, and every load comes at every finger
    if n.endswith('_screw'):                                           # fine at the first screw. Every load comes at every finger, so the other two screws get the same
        return at_screw(B, (0,))
    on = np.any([ball(p, r) for p, r, _ in FINE[n]], axis=0) if n in FINE else np.ones(len(B.at), bool)
    if n.startswith('foot_'):                                          # squeezed between the screw head and the robot plate: a joint and not free material, as for OLGA Rail
        on = np.hypot(np.abs(B.at[:, 1]) - abs(S.SIDE_Y[0]), B.at[:, 2] - S.SIDE_Z - S.SIDE_UP) > 7.0
        on &= (B.at[:, 2] < 34 - 5) & (B.at[:, 0] > 28 + 5)            # and not beside the cuts, which are held stiffly
    if n in ('crown', 'body'):
        on = ~at_screw(B)
    if n in CREPT and n != 'arm':
        return at_mouth(B)
    if base(n) == 'arm':
        on &= ~at_mouth(B)                                             # and the two screw heads belong to the M6, which are judged by formula
        for name, z in (('Finger post', D.CORE_Z), ('Pivot core', D.PIVOT_Z)):
            on &= (B.b != B.names.index(name)) | (B.at[:, 2] > z + .01) & (B.at[:, 2] < z + D.CORE['l'] - .01)
    for k, v in FINE.items():
        if base(k) == n:
            for p, r, _ in v:
                for q in thrice(p):
                    on &= ~ball(q, r)
    return on


def stress(B, load, kind, pick, edge=EDGE):
    """{(part, kind of stress): highest stress in the free material, highest stress at edges, joints and supports with the free stress within 3 mm of it, allowed stress, yield}"""
    v = B.vec(load)
    c = np.flatnonzero(v)
    out = {}
    for b, k, s in pick:                                               # body, stress points, their unit results
        name = B.names[b]
        for w, q in judge(B.info['mats'][b], np.tensordot(v[c], s[c], 1), kind).items():
            z = dict(allowed=q[1], yields=q[2])
            free = (B.far[k] > edge).all(1)
            for zone, on in (('free', free), ('edge', ~free)):
                if on.any():
                    j = np.flatnonzero(on)[np.argmax(q[0][on])]
                    z[zone] = float(q[0][j]), [round(float(x), 1) for x in B.at[k[j]]]
            if 'edge' in z:
                near = free & (np.linalg.norm(B.at[k] - B.at[k[j]], axis=1) < 3)
                z['beside'] = float(q[0][near].max(initial=0))
            out[name, w] = z
    return out


def picked(B, on):
    """the stress points that count, body by body"""
    out = []
    for b, name in enumerate(B.names):
        if GROUP.get(name, name):
            k = np.flatnonzero((B.b == b) & on)
            if len(k):
                out.append((b, k, B.s[:, k].astype(np.float32)))
    return out


def jobs(names):
    """{model: [(case, opening, words, loads)]} for these load cases, every different load once"""
    out, seen = {k: [] for k in ('arm', 'socket', 'tooth', 'crown', 'body', 'crown_screw', 'body_screw', 'hub', 'robot')}, set()
    for name in names:
        for o, pushes, opt in CASES[name][2]:
            q = line(o, pushes, opt)
            for k, (p, a) in enumerate(zip(pushes, q['arms'])):
                one = (name, o, p, opt.get('stop'))
                if one in seen:
                    continue
                seen.add(one)
                text = tell(3 * (p,), opt).replace(' on every finger', '')
                out['arm'].append((name, o, text, a[0]))
                if any(p):
                    out['socket'].append((name, o, text, one_head(o, p, **({'soft': True} if opt.get('soft') else {}))))
                out['tooth'].append((name, o, text, {'flank': abs(a[1]['tooth']) / WIDTH}))
            for n in ('crown', 'body', 'crown_screw', 'body_screw'):
                out[n].append((name, o, tell(pushes, opt), q[n]))
            out['hub'].append((name, o, tell(pushes, opt), {'motor' + a: v for a, v in zip('xyzABC', q['motor'])}))
            out['robot'].append((name, o, tell(pushes, opt), plate_loads(q['body'])))
    return out


def fem_rows(names):
    """rows of these load cases: for every part and kind of stress the worst line, from the fine meshes, and the same place in the coarser one"""
    todo, best = jobs(names), {}
    for n in [m for m in MODELS if base(m) in todo]:
        B = basis(n, 1)
        pick, lines = picked(B, region(n, B)), todo.get(n) or todo[base(n)]
        for name, o, text, load in lines:
            for (part, w), v in stress(B, load, CASES[name][1], pick).items():
                e = best.setdefault((name, TEETH if n == 'tooth' else GROUP.get(part, part), w), dict(allowed=v['allowed'], yields=v['yields']))
                for z in ('free', 'edge'):
                    if z in v and v[z][0] > e.get(z, (0,))[0]:
                        e[z] = *v[z], o, text, n, load, part
                        if z == 'edge':
                            e['beside'] = v['beside']
        _open.pop((n, 1)) if n in FINE else None                       # free the memory
        say(f'   {n}: {len(lines)} load lines')
    return [row(name, CASES[name][0], part, w, e, CASES[name][1], coarse(e, w, CASES[name][1])) for (name, part, w), e in sorted(best.items(), key=lambda t: (t[1].get('free') or t[1]['edge'])[4])]


def row(case, text, part, what, e, kind, old=None, model=None):
    f, g = e.get('free'), e.get('edge')
    v, word = f or g, ''
    if g and f:
        word = 'below the limit' if g[0] <= e['allowed'] else 'line where the gear pushes, no true value' if g[4] == 'tooth' else 'sharp corner or joint, grows with a finer mesh, no true value' if g[0] > 1.3 * e['beside'] else 'real, about the same within 3 mm beside it'
    return dict(case=case, load=text, part=part, kind_of_stress=KIND.get(what, what), limits=kind, opening_mm=v[2], push=v[3], model=model or v[4], stress_MPa=round(v[0], 2), at=v[1], edge_MPa=round(g[0], 2) if g else None, edge_at=g[1] if g else None,
                edge_word=word, allowed_MPa=e['allowed'], margin=round(e['allowed'] / max(v[0], 1e-6), 2), yield_MPa=e['yields'], margin_to_yield=round(e['yields'] / max(v[0], 1e-6), 2),
                other_mesh_percent=round((v[0] / old - 1) * 100, 1) if old else None, fingertip_moves_mm=None, unknowns=None if model else basis(v[4], 1).info['unknowns'])


# ---------------------------------------------------------------- screws, inserts, glue, bearings, springs by formula, with the forces of the models
RIB = (D.KEY['h'] - .1) * (D.KEY['r'][1] - D.KEY['r'][0]), sum(D.KEY['r']) / 2      # mm2 of one side of a rib, its distance from the pivot
NOSE = 2 * P.SPIGOT[0] * P.SPIGOT[1]                                   # mm2 of a nose of the crown, seen from the side
CORE8, CORE6 = 8.78, 20.1                                              # mm2, core of M4 and stress area of M6
C0 = {'upper': 3150.0, 'lower': 1300.0}                                # N, static load of 6805 (mechanical/common/bought_motion.py) and of 6802 (usual catalogue value)
M4_INSERT = float(round(math.pi * 5.6 * P.INSERT_L * 4.43))             # N that a long M4 insert of the crown may pull for good: plastic round it times 4.43 MPa, as in mechanical/iris/calc.py. An M3 insert gets 250 N
GLUED = D.HUB_Z[2] - D.PIN_Z[0] - .6                                   # mm, length of the glue between hub and pinion
SUT = 2211 / D.SPRING['d'] ** .145                                     # MPa, strength of music wire of this thickness
STRIP_GLUE = (S.STRIP['l'] - 1) * S.STRIP['h'] - math.pi / 4 * 4.8 ** 2


def sleeve_pressure(F, o):
    """N/mm2 in the middle of the line where a finger sleeve (TPU, 45 MPa, 8.5 radius, 45 long) touches a round part of diameter o. Formula of Hertz"""
    return math.sqrt(abs(F) * 45 / (1 - .48 ** 2) * (1 / D.FINGER_R + 2 / max(o, 1.0)) / (math.pi * 45))


def strip_forces(load):
    """forces of the robot plate on the four Foot Strips: {name: (x, y, z, moments)}"""
    return {n: v for n, v in basis('body', 1).holds(load).items() if n.startswith('M4')}


def by_hand(name):
    text, kind, L = CASES[name]
    acc, M = 2 if kind == 'accident' else 1, {}

    def put(k, v, why):
        if v > M.get(k, (0,))[0]:
            M[k] = float(v), why
    q45 = math.cos(rad(45))
    for o, pushes, opt in L:
        q = line(o, pushes, opt)
        why = o, tell(pushes, opt)
        for p, (_, a, j) in zip(pushes, q['arms']):
            u, v = grip_way(o)
            f = p[0] * u + p[1] * v
            put('rib', abs(D.L * f[1]) / 3 / RIB[1], why)
            put('upper', math.hypot(*a['up']), why), put('lower', math.hypot(*a['low']), why)
            put('m6 finger', q45 * sum(x for n, x in j.items() if n.startswith('screw')), why)
            put('core glue', max(j[n] / mm2 for n, mm2 in GLUED_AT.items()), why)
            put('m6 pivot', q45 * sum(x for n, x in j.items() if n.startswith('head')), why)
            put('sleeve', sleeve_pressure(p[0], o if name in ('grip_limit', 'grip_full', 'grip_held', 'robot_1kg') else 1e9), why)
            put('leg', a['leg'] / LEG_AT, why)
            put('pinion', abs(a['tooth']), why)
        put('bolt', q['pull'], why)
        for k in range(3):
            put('nose', math.hypot(q['seam'].get(f'hold nose{k} x', 0.0), q['seam'].get(f'hold nose{k} y', 0.0)), why)
        g = q['motor']
        put('glue', math.hypot(g[5] / D.HUB['stem'], math.hypot(g[0], g[1])) / (2 * math.pi * D.HUB['stem'] * GLUED), why)
        put('ring', abs(g[5]) / (3 * D.RING_R) + math.hypot(g[0], g[1]) / 3, why)
        put('disc', abs(g[5]) / (3 * D.DISC_R) + math.hypot(g[0], g[1]) / 3, why)
        for n, v in basis('body', 1).joints(q['body']).items():
            if n.startswith('plate'):
                put('plate', math.hypot(v[0], v[1]), why)
                put('plate pull', abs(v[2]) + math.hypot(v[3], v[4]) / 6, why)
        for n, v in strip_forces(q['body']).items():
            put('strip', math.hypot(v[1], v[2]), why)
            put('strip pull', abs(v[0]), why)
    # In an accident the limits of screws, inserts and glue are doubled (acc = 2), as for OLGA Rail
    tab = [('rib', 'Three ribs between arm and sector', 'pressure on their sides', 1 / RIB[0], LIMITS[kind][0], 40.0, f'moment / (3 x {RIB[1]:.1f} mm x {RIB[0]:.1f} mm2), as if friction and the steel core held nothing'),
           ('m6 finger', 'M6 of the finger', 'pull, N', 1, 6000.0 * acc, 12000.0, f'forces of the model, {CLAMP6:.0f} N of it from tightening. 8.8: 300 MPa on 20.1 mm2'),
           ('m6 pivot', 'M6 of the pivot', 'pull, N', 1, 6000.0 * acc, 12000.0, f'forces of the model, {CLAMP6:.0f} N of it from tightening. 8.8: 300 MPa on 20.1 mm2'),
           ('core glue', 'Glue round the steel core of a finger', 'pressure', 1, LIMITS[kind][0], 40.0, 'forces of the model / area, the largest of 24 pieces: six flats, four heights. The limit is the one of the plastic behind it. Pull does not count, see the text'),
           ('sleeve', 'Finger Sleeve', 'pressure on the part', 1, 2.0 if kind == 'held' else 4.0 * acc, 8.0, 'formula of Hertz for a soft cylinder of 8.5 mm radius on a length of 45 mm'),
           ('upper', 'Big bearings 6805', 'percent of the static load', 100 / C0['upper'], 50.0 * acc, 100.0, f'{C0["upper"]:.0f} N'),
           ('lower', 'Small bearings 6802', 'percent of the static load', 100 / C0['lower'], 50.0 * acc, 100.0, f'{C0["lower"]:.0f} N, usual catalogue value'),
           ('pinion', 'Pinion', 'bending of a tooth', 1 / (D.PIN_Z[1] - D.PIN_Z[0]) / D.M / .31, 110.0 if acc == 1 else 235.0, 235.0, 'force / (15 x 1.5 x 0.31), Lewis, 18 teeth, plain steel'),
           ('leg', 'Slot for the leg of a spring', 'pressure', 1 / (D.SPRING['d'] * 7.0), LIMITS[kind][0], 40.0, 'moment of the spring / 17 mm, on 7 mm of the wire'),
           ('bolt', 'M4 inserts of the crown', 'pull, N', 1, M4_INSERT * acc, 2 * M4_INSERT, f'as if the screws were only just tight. {M4_INSERT:.0f} N allowed: 4.43 MPa on the plastic round the insert'),
           ('nose', 'Round noses of the crown', 'pressure on their sides', 1 / NOSE, LIMITS[kind][0], 40.0, f'force / {NOSE:.1f} mm2, as if friction held nothing'),
           ('plate', 'M3 of the Motor Plate', 'shear, N', 1, 200.0 * acc, 500.0, 'forces of the model. Friction 0.2 x 500 N and the plastic round the insert hold about 200 N'),
           ('plate pull', 'M3 inserts of the Motor Plate', 'pull, N', 1, 250.0 * acc, 500.0, 'pull at one screw + its moment / 6 mm, without the force from tightening'),
           ('glue', 'Glue between hub and pinion', 'mean shear', 1, 5.0 * acc, 14.0, f'torque and side force / (12 x pi x {GLUED:.1f} mm)'),
           ('ring', 'M2.5 in the motor ring', 'shear, N', 1, 300.0 * acc, 1200.0, 'as if friction held nothing'),
           ('disc', 'M2.5 in the hub', 'shear, N', 1, 300.0 * acc, 1200.0, 'as if friction held nothing'),
           ('strip', 'M4 x 10 at the side of the foot', 'shear', 1 / CORE8, 180.0 * acc, 360.0, 'force / core area 8.78 mm2'),
           ('strip pull', 'M4 thread in the Robot Plate', 'pull, N', 1, 1500.0 * acc, 3000.0, 'force along the screw, 5 mm of thread in aluminium'),
           ('strip', 'Glue of a Foot Strip', 'shear', (1 + 6 * 1.6 / S.STRIP['h']) / STRIP_GLUE, 5.0 * acc, 10.0, f'force / {STRIP_GLUE:.0f} mm2, 1.6 in front of the glue')]
    out = []
    for k, part, what, f, a, y, how in tab:
        v, why = M.get(k, (0, (None, '')))
        v *= f
        if v > .01 * a:
            out.append(formula(name, text, part, what, v, a, kind, y, how, *why))
    return out


def formula(case, text, part, what, v, allowed, kind, yields, how, o=None, push=''):
    return dict(case=case, load=text, part=part, kind_of_stress=what, limits=kind, opening_mm=o, push=push, model='formula: ' + how, stress_MPa=round(v, 2), at=None, edge_MPa=None, edge_at=None, edge_word='', allowed_MPa=round(allowed, 1), margin=round(allowed / v, 2),
                yield_MPa=round(yields, 1), margin_to_yield=round(yields / v, 2), other_mesh_percent=None, fingertip_moves_mm=None, unknowns=None)


def spring_row():
    """the torsion spring is bent, not twisted: 0.7 of its strength is allowed for a few hundred thousand strokes, it yields at about 0.78"""
    c = (D.SPRING['od'] - D.SPRING['d']) / D.SPRING['d']
    s = (4 * c * c - c - 1) / (4 * c * (c - 1)) * 32 * K.spring_T(150) / (math.pi * D.SPRING['d'] ** 3)
    return formula('springs_held', CASES['springs_held'][0], 'Spring on a pivot', 'bending of the wire', s, .7 * SUT, 'held', .78 * SUT, f'torque of the spring, wire {D.SPRING["d"]} mm with {SUT:.0f} MPa, factor for the curved wire', 150.0, f'{K.spring_T(150):.0f} N mm')


# ---------------------------------------------------------------- tight screws
def worst_of(todo, kind):
    """{(part, kind of stress): worst line} of [(model, opening, words, loads)]"""
    best = {}
    for n, o, text, load in todo:
        B = basis(n, 1)
        k = ('pick', n)
        if k not in _open:
            _open[k] = picked(B, region(n, B))
        for (part, w), v in stress(B, load, kind, _open[k]).items():
            e = best.setdefault((GROUP.get(part, part), w), dict(allowed=v['allowed'], yields=v['yields']))
            for z in ('free', 'edge'):
                if z in v and v[z][0] > e.get(z, (0,))[0]:
                    e[z] = *v[z], o, text, n, load, part
                    if z == 'edge':
                        e['beside'] = v['beside']
    return best


def at_point(B, load, part, p, kind):
    """{kind of stress: value} at a point of the surface, between the three corners of the nearest element face"""
    b = B.names.index(part)
    T = B.F[B.FB == b][:, :3]
    T = T[np.linalg.norm(B.X[T] - p, axis=2).min(1) < 12]
    o, e1, e2 = B.X[T[:, 0]], B.X[T[:, 1]] - B.X[T[:, 0]], B.X[T[:, 2]] - B.X[T[:, 0]]
    d = p - o
    a, b_, c, g, h = (np.einsum('ij,ij->i', x, y) for x, y in ((e1, e1), (e1, e2), (e2, e2), (e1, d), (e2, d)))
    q = np.maximum(a * c - b_ * b_, 1e-30)
    w = np.column_stack([1 - (c * g - b_ * h + a * h - b_ * g) / q, (c * g - b_ * h) / q, (a * h - b_ * g) / q]).clip(0, 1)
    w /= w.sum(1)[:, None]
    i = np.argmin(np.linalg.norm(np.einsum('ij,ijk->ik', w, B.X[T]) - p, axis=1))
    s = [B.mix(B.s[:, (B.n == n) & (B.b == b)], load)[0] for n in T[i]]
    return {k: float(v[0][0]) for k, v in judge(B.info['mats'][b], (w[i] @ np.array(s))[None].astype(float), kind).items()}


def coarse(e, w, kind, load=None):
    """the same stress at the same point of the coarser mesh. load: when the other model has its own forces at the joints"""
    f = e.get('free') or e['edge']
    n = f[4]
    return at_point(basis(n, 0), load or (f[5].again() if isinstance(f[5], Load) else f[5]), f[6], np.asarray(f[1]), kind)[w]


HEAD4 = math.pi / 4 * (8.0 ** 2 - 4.5 ** 2)                            # mm2 under the flat head of an M4


def tight_rows():
    """what the screws do to the parts when nothing else pushes. Held limits, because they stay tight for years"""
    text, out = TIGHT, []
    loads = {'arm': arm_case(basis('arm', 1), {})[0], 'socket': one_head(None, None)} | dict(zip(('crown', 'body'), house({}, {})[:2]))
    joint = house({}, {}, place='_screw')
    loads |= {'crown_screw': joint[0], 'body_screw': joint[1]}
    best = worst_of([(n, None, f'M6 {TORQUE["m6"]} N m, M4 of the crown {TORQUE["m4"]} N m', loads.get(n) or loads[base(n)]) for n in MODELS if base(n) in loads], 'held')
    for (part, w), e in best.items():
        f = e.get('free') or e['edge']
        if f[0] > .05 * e['allowed']:
            out.append(row('screws_tight', text, part, w, e, 'held', coarse(e, w, 'held')))
    put = lambda part, what, v, a, y, how: out.append(formula('screws_tight', text, part, what, v, a, 'held', y, how))
    pull = lambda Nm, d: Nm * 1000 / .2 / d
    ring = lambda a, b: math.pi / 4 * (a * a - b * b)
    put(f'M4 inserts of the crown, {TORQUE["m4"]} N m', 'pull, N', CLAMP4, M4_INSERT, 2 * M4_INSERT, f'torque / (0.2 x 4). {M4_INSERT:.0f} N allowed: 4.43 MPa on the plastic round the insert, as for an M3 insert with 250 N')
    put(f'Ring under a column of the crown, M4 {TORQUE["m4"]} N m', 'pressure', ring_pressure(joint[2]), 10.0, 40.0, RING_HOW)
    put(f'Crown under the heads of its M4, {TORQUE["m4"]} N m', 'pressure', CLAMP4 / HEAD4, 10.0, 40.0, 'pull of the screw / ring 8.0 to 4.5 of a flat head')
    put('M3 inserts of the Motor Plate, 0.3 N m', 'pull, N', pull(.3, 3), 250.0, 500.0, 'torque / (0.2 x 3)')
    put(f'Arm and sector under the heads of the M6, {TORQUE["m6"]} N m', 'pressure', CLAMP6 / ring(12.0, D.M6['d']), 10.0, 40.0, f'pull of the screw / ring 12.0 to {D.M6["d"]} of a flat head')
    put(f'Arm under the steel core of the finger, M6 {TORQUE["m6"]} N m', 'pressure', CLAMP6 / FOOT_AREA, 10.0, 40.0, f'pull of the screw / {FOOT_AREA:.0f} mm2, end of the hexagon less the hole')
    put('M2.5 x 8 in the motor ring, 0.25 N m', 'shear of the thread', pull(.25, 2.5) / (math.pi * 2.5 * .75 * 1.15), 75.0, 160.0, 'pull of the screw / thread area of 1.6 mm less one broken turn, counted like 6061')
    return out


TIGHT = 'all screws tight, as the build guide says, nothing else pushes'
JOINT = f'the three M4 of the crown tight with {CLAMP4:.0f} N each, and {{}} N at one fingertip from any side'


RING_HOW = f'highest mean pressure of 24 pieces of the ring ({COLUMN[0]:.1f} to {COLUMN[1]:.1f} mm radius, {math.pi * (COLUMN[1] ** 2 - COLUMN[0] ** 2):.0f} mm2), contact forces of the model'


def ring_pressure(j, fine=0):
    """highest mean pressure of a piece of the ring under column 0, N/mm2"""
    return max(j.get(n, 0.0) / q[-1] for n, q in ring_pieces(0, fine).items())


def joint_rows(name, N, kind):
    """crown and body round one crown screw with a fine mesh: the pull of the tight screws and N newton on a fingertip together"""
    text, todo, top, other = JOINT.format(N), [], (0, None, '', 0), {}
    for o, pushes, opt in CASES[f'side_{N}N'][2]:
        c, b = line(o, pushes, opt)['outside']
        words = tell(pushes, opt)
        c1, b1, j = house(c, b, place='_screw')
        p = ring_pressure(j)
        if p > top[0]:
            top = p, o, words, ring_pressure(house(c, b, mesh=(0, 0), place='_screw')[2])
        todo += [('crown_screw', o, words, c1), ('body_screw', o, words, b1)]
        other[o, words] = c, b
    out = []
    for (part, w), e in worst_of(todo, kind).items():
        if part in ('Crown', 'Body'):
            f = e.get('free') or e['edge']
            load = dict(zip(('crown', 'body'), house(*other[f[2], f[3]], mesh=(0, 0), place='_screw')[:2]))[base(f[4])]
            out.append(row(name, text, part, w, e, kind, coarse(e, w, kind, load=load)))
    out.append(formula(name, text, 'Ring under a column of the crown', 'pressure', top[0], LIMITS[kind][0], kind, 40.0, RING_HOW, top[1], top[2]))
    out[-1]['other_mesh_percent'] = round((top[0] / top[3] - 1) * 100, 1)
    return out


def foot_rows(held):
    """the wall of the foot while a tight side screw pulls it onto the robot plate"""
    out, kind = [], 'held' if held else 'short'
    name = 'foot_tightened' + '_held' * held
    text = 'the same after weeks: the plastic has crept to half of its stiffness' if held else f'a side screw with 1.0 N m pulls the wall over {S.PLAY} mm of air onto the robot plate, first day'
    for w in ('front', 'rear'):
        n = f'foot_{w}' + '_held' * held
        q = squeeze(n)
        best = worst_of([(n, None, f'{M4_PULL:.0f} N, {sum(q.values()) - M4_PULL:.0f} N of it go straight into the robot plate', q)], kind)
        for (part, v), e in best.items():
            if part == 'Body':                                         # of the strip only the thin lip beside the countersink bends, squeezed under the screw head
                out.append(row(name, text, part, v, e, kind, coarse(e, v, kind)))
    return out


# ================================================================ how far the fingertip gives
def give(o, p, every, side=0, **how):
    """movement (mm) of one fingertip along the force p = (away from the middle, sideways, up) N, by the part that gives. every: the same force on all three fingers. The springs alone count as zero. Without play, only the air round the steel cores is in it. how: see one_arm()
    Work of a force of 1 N at this fingertip, in balance with its supports, on the movements of all parts"""
    n = math.hypot(*p)
    e = tuple(v / n for v in p)
    u, v = grip_way(o)
    way = e[0] * u + e[1] * v + np.array([0, 0, e[2]])
    A, C, B, H = basis('arm', 1), basis('crown', 1), basis('body', 1), basis('hub', 1)
    one, q1 = balance(o, way, springs=0.0, washer=0.0)                 # the unit force and what it needs at bearings and teeth
    rest = [one_arm(o, REST, **how) for _ in range(3)]
    load = [one_arm(o, p, **how) if every or k == side else one_arm(o, REST, **how) for k in range(3)]
    out = {'arm with its steel cores': float(A.vec(one) @ A.cc @ A.vec(minus(load[side][0], rest[side][0])))}
    dq = {k: np.asarray(load[side][1][k]) - np.asarray(rest[side][1][k]) for k in ('up', 'low', 'tooth')}
    out['ball bearings'] = float(dq['up'] @ q1['up'] / K_UP + dq['low'] @ q1['low'] / K_LOW)
    T = basis('tooth', 1)
    out['teeth'] = float(dq['tooth'] * q1['tooth'] / WIDTH * T.cc[T.ix['flank'], T.ix['flank']] / 2)       # a slice 2 mm thick with 2 N
    quiet = dict(NO_ARM, rest=0.0)
    c1, b1, g1 = house_loads(o, [q1 if k == side else quiet for k in range(3)])
    b1 = {k: v for k, v in b1.items() if not k.startswith('ledge')}
    a = [house(*house_loads(o, [q[1] for q in arms])[:2]) for arms in (load, rest)]
    g = house_loads(o, [q[1] for q in load])[2] - house_loads(o, [q[1] for q in rest])[2]
    out['crown, body and foot'] = float(C.vec(c1) @ C.cc @ C.vec(minus(a[0][0], a[1][0])) + B.vec(b1) @ B.cc @ B.vec(minus(a[0][1], a[1][1])))
    m = lambda w: H.vec({'motor' + x: v for x, v in zip('xyzABC', w)})
    out['hub'] = float(m(g1) @ H.cc @ m(g))
    out['gearbox of the motor'] = float(g1[5] * g[5] / K_GEAR)
    return out


def worst_give(F, push, **how):
    """(mm, opening, parts) at the worst opening. push 'grip': F on all three fingers, 'side': F sideways on one"""
    tries = [((F, 0.0, 0.0), True)] if push == 'grip' else [((0.0, F, 0.0), False), ((0.0, -F, 0.0), False)]
    return max(((sum(q.values()), o, q) for o in OPEN for p, every in tries for k in range(3) for q in [give(o, p, every, k, **how)]), key=lambda t: t[0])


# ================================================================ the arm as first drawn and as the guide builds it
DRAWN = dict(pull=1000 * FIRST_M6 / (.2 * 6), glue=(), head='first_socket')      # head: the model of the head of the arm, here with the hexagon as it stood in the first drawing
NOW = 'as the guide builds it: M6 with 0.5 N m, core of the finger in epoxy, hexagon turned by 30 degrees'
THIN, THIN_NOW = 'the same with bought cores that are only 9.8 mm wide', 'the same with bought cores that are only 9.8 mm wide, too'
GLUE_ONLY = 'M6 with 0.5 N m and epoxy'
WAYS = {'as first drawn: M6 with 1 N m, no epoxy': DRAWN, THIN: dict(DRAWN, air=AIR + .1), 'M6 with 0.5 N m, no epoxy': dict(glue=(), head='first_socket'), GLUE_ONLY: dict(head='first_socket'), NOW: {},
        THIN_NOW: dict(air=AIR + .1), 'if the epoxy could also hold against pull': dict(holds=True), 'if the core of the pivot had epoxy, too': dict(glue=('wall', 'core'))}
plain = lambda way: {k: v for k, v in way.items() if k != 'head'}      # what the model of the whole arm needs of it


def arm_use(way, o=None, p=REST, kind='held', mouth=True):
    """(most used percent of a limit, part) of arm, sector and steel cores for a push p at opening o. way: see arm_case(). No opening: only the tight screws. mouth: with the mouth of the finger socket"""
    whole, head = plain(way), way.get('head', 'socket')
    if o is not None and kind == 'held':
        whole['soft'] = True
    U = arm_case(basis('arm', 1), {}, **whole)[0] if o is None else one_arm(o, p, **whole)[0]
    H = one_head(o, p if o is not None else None, head=head, **whole) if mouth and (o is None or any(p)) else None
    top = 0, ''
    for n in [m for m in MODELS if base(m) == 'arm'] + [head] * (H is not None):
        B = basis(n, 1)
        if ('pick', n) not in _open:
            _open['pick', n] = picked(B, region(n, B))
        for (part, _), v in stress(B, H if n == head else U, kind, _open['pick', n]).items():
            if 'free' in v:
                top = max(top, (100 * v['free'][0] / v['allowed'], str(GROUP.get(part, part))))
    return top


def pushes(name):
    """every different (opening, force on a finger) of a load case"""
    return {(o, p) for o, three, _ in CASES[name][2] for p in three if any(p)}


ARM_CASES = 'grip_held', 'one_finger_limit', 'side_50N'


def arm_changes():
    """{way: ({case: (percent of the limit, part)}, mm that a fingertip moves with 50 N of grip, and from the side)}, the worst opening and direction"""
    out = {}
    for w, way in WAYS.items():
        q = {'screws_tight': arm_use(way)} | {name: max(arm_use(way, o, p, CASES[name][1]) for o, p in pushes(name)) for name in ARM_CASES}
        out[w] = q, worst_give(50.0, 'grip', **plain(way))[0], worst_give(50.0, 'side', **plain(way))[0]
    return out


GLUED_AT = {f'wall{i}{j}': D.CORE['af'] / math.sqrt(3) * (hi - lo) for i in range(6) for j, (lo, hi) in enumerate(WALLS)}      # mm2 of every piece of glue: six flats, four heights


def glue_pull(name):
    """N/mm2, highest mean pull on one piece of the glue round the steel core of a finger, if it could hold against pull"""
    how = dict(holds=True, soft=True) if CASES[name][1] == 'held' else dict(holds=True)
    return max(-min(one_arm(o, p, **how)[2][k] / mm2 for k, mm2 in GLUED_AT.items()) for o, p in pushes(name))


def crown_torque(Nm):
    """what the three M4 of the crown do with this torque: pull of each, pressure under its head, on the ring under its column, stress across the layers in the body above its insert, and the last two with 50 N from the side on top"""
    N, top = 1000 * Nm / (.2 * 4), lambda b, kind: worst_of([('body_screw', None, '', b)], kind)['Body', 'across']['free'][0]
    _, b, j = house({}, {}, clamp=N, place='_screw')
    side = [house(*line(*l)['outside'], clamp=N, place='_screw')[1:] for l in CASES['side_50N'][2]]
    return N, N / HEAD4, ring_pressure(j), top(b, 'held'), max(ring_pressure(j) for _, j in side), max(top(b, 'short') for b, _ in side)


def crown_slip(Nm):
    """(N sideways on the crown, N that friction holds at the seam) for 50 N at one fingertip from the side, at the worst opening, with this torque on its three M4. Friction 0.2, as in mechanical/iris/calc.py"""
    worst = (0.0, 1.0)
    for l in CASES['side_50N'][2]:
        c, b = line(*l)['outside']
        push = sum((v * np.array(polar(1, D.PIVOTS[int(n[2])] + 45 * int(n[4:]))) for n, v in c.items() if n.startswith('up')), np.zeros(2))
        hold = .2 * sum(v for n, v in house(c, b, clamp=1000 * Nm / (.2 * 4))[2].items() if n.startswith(('column', 'web', 'rim')))
        worst = max(worst, (math.hypot(*push), hold), key=lambda q: q[0] / q[1])
    return worst


def may_press(use):
    """(N, weakest part) that uses 100 percent of a limit. use(N) gives (percent, part)"""
    F = 60.0
    for _ in range(25):
        u = use(F)
        if abs(u[0] - 100) < .2:
            return F, u[1]
        F *= (100 / u[0]) ** .8
    raise RuntimeError(f'no force uses the whole limit, {F:.1f} N uses {u[0]:.1f} percent')


def house_use(todo, kind):
    """{opening: (most used percent of a limit, part)} of crown and body without their tight screws. todo: {opening: [pushes on the three fingers]}"""
    c0, b0, _ = house({}, {})
    loads = {o: [[minus(a, b) for a, b in zip(house(*house_loads(o, [one_arm(o, p)[1] for p in q])[:2])[:2], (c0, b0))] for q in L] for o, L in todo.items()}
    top = dict.fromkeys(todo, (0, ''))
    for n in [m for m in MODELS if base(m) in ('crown', 'body') and not m.endswith('_screw')]:
        new = (n, 1) not in _open
        B = basis(n, 1)
        pick = picked(B, region(n, B))
        for o, L in loads.items():
            for l in L:
                for (part, _), v in stress(B, l[base(n) == 'body'], kind, pick).items():
                    if 'free' in v:
                        top[o] = max(top[o], (100 * v['free'][0] / v['allowed'], str(GROUP.get(part, part))))
        if new and n in FINE:
            _open.pop((n, 1))                                          # free the memory
    return top


def house_may(pushes, kind):
    """{opening: (N, weakest part)} that uses 100 percent of a limit in crown or body. pushes(N): a list of pushes on the three fingers"""
    a, b = dict.fromkeys(OPEN, 30.0), dict.fromkeys(OPEN, 90.0)
    v = house_use({o: pushes(a[o]) for o in OPEN}, kind)
    for _ in range(9):                                                 # the washers under the bearings push all the time, so the stress does not grow from zero with the force
        u = house_use({o: pushes(b[o]) for o in OPEN}, kind)
        left = [o for o in OPEN if abs(u[o][0] - 100) > .2]
        if not left:
            return {o: (b[o], u[o][1]) for o in OPEN}
        c = {o: max(2.0, b[o] + (100 - u[o][0]) * (b[o] - a[o]) / (u[o][0] - v[o][0])) if o in left else b[o] for o in OPEN}
        a, v, b = b, u, c
    raise RuntimeError(f'no force uses the whole limit at {left} mm')


def one_finger():
    """[(opening, N from the springs alone, N at the torque limit for one finger, N that the hand may carry as the guide builds it, weakest part, the same as first drawn)] when one finger alone is blocked"""
    T = basis('tooth', 1)
    pick = picked(T, region('tooth', T))

    def teeth(o, F):
        q = stress(T, {'flank': abs(one_arm(o, (F, 0.0, 0.0))[1]['tooth']) / WIDTH}, 'short', pick)
        return max(100 * v['free'][0] / v['allowed'] for v in q.values()), 'teeth'
    other = house_may(lambda N: [tuple((N, 0.0, 0.0) if k == i else REST for k in range(3)) for i in range(3)], 'short')
    may = lambda o, way: (may_press(lambda F: teeth(o, F)), may_press(lambda F: arm_use(way, o, (F, 0.0, 0.0), 'short')), other[o])
    now = {o: may(o, {}) for o in OPEN}
    _open['one finger'] = [[now[o][i][0] for o in OPEN] for i in range(3)]
    return [(o, FREE(o), FULL(o), *min(now[o]), *min(may(o, DRAWN))) for o in OPEN]


FULL, FREE = (lambda o: K.alone(allowed(o), o)), (lambda o: K.alone(0.0, o))      # N on one finger alone at the opening o: with the torque limit of the firmware, and with the springs alone


def too_much_from(force):
    """smallest opening (mm) where one finger alone gets more than it may carry. force: FULL or FREE. Between the openings of the table teeth, arm and crown follow straight lines"""
    for o in np.arange(OPEN[0], OPEN[-1] + .1, .5):
        if force(o) > min(np.interp(o, OPEN, q) for q in _open['one finger']):
            return float(o)


def for_hours():
    """[(opening, N of every finger from the springs alone, N that the firmware holds for hours, N that the hand may hold as the guide builds it, weakest part, the same as first drawn)]"""
    other = house_may(lambda N: [3 * ((N, 0.0, 0.0),)], 'held')
    may = lambda o, way: min(may_press(lambda F: arm_use(way, o, (F, 0.0, 0.0), 'held')), other[o])
    return [(o, K.alone(0.0, o) / 3, float(np.interp(o, *zip(*MOTION['grip']['long_N']))), *may(o, {}), *may(o, DRAWN)) for o in OPEN]


# ================================================================ everything together
PARTS = {'screws_tight': tight_rows, 'crown_joint_50N': lambda: joint_rows('crown_joint_50N', 50, 'short'), 'crown_joint_100N': lambda: joint_rows('crown_joint_100N', 100, 'accident'), 'foot_tightened': lambda: foot_rows(False), 'foot_tightened_held': lambda: foot_rows(True)}
COLS = 'case,load,part,kind_of_stress,limits,opening_mm,push,model,stress_MPa,at,edge_MPa,edge_at,edge_word,allowed_MPa,margin,yield_MPa,margin_to_yield,other_mesh_percent,fingertip_moves_mm,unknowns'.split(',')


def solve_cases(names):
    rows = []
    if any(n in CASES for n in names):
        mine = [n for n in names if n in CASES]
        rows += fem_rows(mine)
        for n in mine:
            rows += by_hand(n) + ([spring_row()] if n == 'springs_held' else [])
    for n in names:
        if n in PARTS:
            rows += PARTS[n]()
    for n, F, way in (('side_50N', 50.0, 'side'), ('side_100N', 100.0, 'side'), ('one_finger_100N', 100.0, 'one')):
        if n in names:                                                 # how far the fingertip goes at the worst opening
            g = max(sum(give(o, (F, 0.0, 0.0), False, k).values()) for o in OPEN for k in range(3)) if way == 'one' else worst_give(F, way)[0]
            for r in rows:
                if r['case'] == n:
                    r['fingertip_moves_mm'] = round(g, 2)
    for n in names:
        q = [r for r in rows if r['case'] == n]
        m = min(q, key=lambda r: r['margin'])
        say(f'{n}: {q[0]["load"]}, smallest margin {m["margin"]} ({m["part"]}, {m["kind_of_stress"]})')
    return rows


def store(new):
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, 'iris.json')
    d = json.load(open(f, encoding='utf8')) if os.path.exists(f) else {'rows': []}
    names, order = {r['case'] for r in new}, [*CASES, *PARTS]
    rows = [r for r in d['rows'] if r['case'] not in names and r['case'] in order] + new
    rows.sort(key=lambda r: (order.index(r['case']), r['margin']))
    d = {'about': 'OLGA Iris, highest stress of every loaded part in every load case. Calculated, not measured. Units mm, N, MPa. margin = allowed / highest stress away from sharp edges; formula rows can be N or percent, see kind_of_stress', 'rows': rows}
    json.dump(d, open(f, 'w', encoding='utf8', newline='\n'), indent=1)
    with open(os.path.join(OUT, 'iris.csv'), 'w', encoding='utf8', newline='') as h:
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
    names = [n for n in B.names if GROUP.get(n, n)] if body is None else [n for n in B.names if n in body]
    ids = [B.names.index(n) for n in names]
    s, u = B.mix(B.s, load).astype(float), B.shape(load)
    use = np.zeros(len(B.n))
    for i in ids:
        k = np.flatnonzero(B.b == i)
        use[k] = np.max([100 * v / a for v, a, _ in judge(B.info['mats'][i], s[k], kind).values()], 0)
    N = len(B.names)
    key = B.n.astype(np.int64) * N + B.b
    order = np.argsort(key)
    keep_ = np.isin(B.FB, ids)
    F, FB = B.F[keep_], B.FB[keep_]
    if zoom:
        near_ = np.linalg.norm(B.X[F].mean(1) - np.array(zoom[0]), axis=1) < zoom[1]
        F, FB = F[near_], FB[near_]
    at = order[np.searchsorted(key[order], F[:, :3].astype(np.int64) * N + FB[:, None])]
    c = use[at]                                                        # at the corners; in the middle of an edge the mean of its ends
    V = np.column_stack([c, (c[:, 0] + c[:, 1]) / 2, (c[:, 1] + c[:, 2]) / 2, (c[:, 2] + c[:, 0]) / 2]).ravel()
    ix = np.arange(6 * len(F)).reshape(-1, 6)
    tri = np.vstack([ix[:, [0, 3, 5]], ix[:, [3, 1, 4]], ix[:, [5, 4, 2]], ix[:, [3, 4, 5]]])
    diag = np.linalg.norm(np.ptp(B.X[F.ravel()], axis=0))
    u -= u[np.unique(F)].mean(0)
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
    fig.text(.02, .93, note + (' ' if note else '') + (f'Movement drawn {big:g} times larger' if big > 1 else 'Movement drawn as large as it is') + '. Calculated, not measured.', fontsize=10.5, color='#666666', va='center')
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


# ================================================================ pictures of the worst lines
def worst_line(rows, case, part, model=None):
    """(row of the table, loads) of the load line with the smallest margin of this part. model: the one that the loads are for, if not the one of the row"""
    r = min((r for r in rows if r['case'] == case and r['part'] == part and r['unknowns']), key=lambda r: r['margin'])
    todo, n = jobs([case]), model or r['model']
    for _, o, text, load in todo.get(n) or todo[base(n)]:
        if o == r['opening_mm'] and text == r['push']:
            return r, load
    raise KeyError((case, part))


def pictures(rows):
    below = (.35, -.45, -.8)
    for file, case, part, model, body, view, title, note in (
            ('iris_one_finger_arm.jpg', 'one_finger_limit', 'Arm', 'socket', ('Arm',), (-.35, -.5, .8), 'One finger alone is blocked: the head of its arm, steel core of the finger left out', 'Compared with our limit for a short time.'),
            ('iris_one_finger_crown.jpg', 'one_finger_limit', 'Crown', 'crown', None, below, 'One finger alone is blocked: the crown from below', 'Compared with our limit for a short time.'),
            ('iris_one_finger_body.jpg', 'one_finger_limit', 'Body', 'body', ('Body',), (.85, -.35, .4), 'One finger alone is blocked: the body', 'Compared with our limit for a short time.'),
            ('iris_one_finger_teeth.jpg', 'one_finger_full', TEETH, 'tooth', None, (.2, -.5, 1), 'One finger alone is blocked, full torque: teeth of its sector', 'Compared with yield.'),
            ('iris_grip_held_arm.jpg', 'grip_held', 'Arm', 'arm', ('Arm', 'Sector'), (.5, -.75, .45), 'Grip for hours: an arm and its sector', 'Compared with our limit for hours.'),
            ('iris_stop_slow_crown.jpg', 'stop_slow', 'Crown', 'crown', None, below, 'Slowly into the open stops: the crown from below', 'Compared with our limit for a short time.')):
        r, l = worst_line(rows, case, part, model)                     # the whole part in the plain mesh, the one with fine places is coarse outside of them
        push = re.sub(r'\d{2,}\.\d+', lambda t: f'{float(t[0]):.0f}', r['push'])
        shot(file, title, model, l, CASES[case][1], body=body, view=view, note=f'{push[0].upper()}{push[1:]}, {r["opening_mm"]:g} mm open. {note}')
    shot('iris_tight_body.jpg', f'Body with the three screws of the crown tight, {CLAMP4:.0f} N each', 'body', house({}, {})[1], 'held', body=('Body',), view=(.25, -.45, .85), note='Nothing else pushes. Compared with our limit for hours.')


# ================================================================ results by hand calculation next to the model
def checks():
    """[(what, by hand, model)]"""
    out, f = [], lambda n: f'{n:.3g}'
    o = 80.0                                                           # balance of the whole hand
    q = next(line(*l) for l in CASES['side_50N'][2] if l[0] == o and l[1][0] == (50.0, 0.0, 0.0))
    u, _ = grip_way(o)
    way = spun(u[:2], D.PIVOTS[0] + 180 + D.phi(o)) * 50
    holds = strip_forces(q['body'])
    s = sum(holds.values()) + np.array([0, 0, sum(v for k, v in q['body'].items() if k.startswith('foot')), 0, 0, 0])
    out.append((f'50 N outward at the tip of the front finger, {o:g} mm open: the foot must hold the hand with the same force. The seats of the small bearings are made of flat pieces in the model, so their push points 1 % up or down', f'{-way[0]:.1f}, {-way[1]:.1f}, 0 N', ', '.join(f'{x + 0.0:.1f}' for x in s[:3]) + ' N'))
    T = allowed(o)                                                     # torque of the motor against the balance of the arms
    g = line(o, 3 * ((round(K.pad(T, o), 1), 0.0, 0.0),), {})['motor']
    out.append((f'Grip with {T:.2f} N m at {o:g} mm: the three arms together must need this torque, less 5 % that the gears lose and the friction of the seals', f'0.95 x {T:.2f} - 3 x {K.DRAG / D.RATIO / 1000:.4f} = {.95 * T - 3 * K.DRAG / D.RATIO / 1000:.3f} N m', f'{abs(g[5]) / 1000:.3f} N m'))
    t = math.pi * D.M / 2 - D.THIN                                     # a tooth as a short beam
    y = .397 * (t / (math.pi * D.M / 2)) ** 2
    tooth_ = lambda c: max(v['free'][0] for (_, w), v in stress(basis('tooth', 1), {c: 100 / WIDTH}, 'short', picked(basis('tooth', 1), True)).items() if w == 'along')
    out.append((f'One tooth with 100 N at its tip, formula of Lewis: F / (width x module x form), thinner by {D.THIN:g} mm for the play', f'100 / ({WIDTH:.1f} x {D.M:g} x {y:.3f}) = {f(100 / (WIDTH * D.M * y))} MPa without the notch at the root', f'{f(tooth_("tip"))} MPa with the notch. {f(tooth_("flank"))} MPa where a tooth carries alone in a good gear'))
    M = 50.0 * (PAD_Z - sum(D.TOP_BRG) / 2)                             # bearings of an arm
    _, a, _ = one_arm(o, (50.0, 0.0, 0.0))
    b0 = one_arm(o, REST)[1]
    d = np.asarray(a['low']) - np.asarray(b0['low']) - (np.asarray(a['gear']) * -1 - np.asarray(b0['gear']) * -1) * (UP - TOOTH_Z) / (UP - LOW)
    out.append((f'50 N at a fingertip: force at the small bearing, without the part that comes from the teeth. 50 N x {PAD_Z - UP:.1f} mm / {UP - LOW:.1f} mm between the bearings', f'{f(M / (UP - LOW))} N', f'{f(math.hypot(*d))} N'))
    j = house({}, {}, place='_screw')[2]                               # ring under a column
    area = sum(q_[-1] for q_ in ring_pieces(0, 0).values())
    on = sum(j.get(n, 0.0) for n in ring_pieces(0, 0))
    out.append((f'Column of the crown, screw tight with {CLAMP4:.0f} N, all of it on a ring of {area:.0f} mm2', f'{CLAMP4:.0f} / {area:.1f} = {CLAMP4 / area:.1f} MPa', f'{on / area:.1f} MPa mean and {ring_pressure(j):.1f} at the worst of 24 pieces. The web and the wall beside the column take {j.get("bolt0", 0) - on:.0f} N'))
    return out


# ================================================================ numbers and text
def once(f):
    """the result of a slow function, kept"""
    if f not in _open:
        _open[f] = f()
    return _open[f]


about = lambda mm: 5.0 * math.floor(mm / 5 + .1)                       # an opening in steps of 5 mm, rounded down. Half a millimetre below a step counts as the step


ONE_FORCE = 124.0                                                      # percent of our limit for 100 N on one finger at 150 mm, from the first model of the joint: epoxy, hexagon as first drawn, one force on each flat and height (24 in all). Kept for the text
one_100 = lambda way, o: arm_use(way, o, (100.0, 0.0, 0.0), 'short')[0]      # percent of our limit in an arm when 100 N push on one finger
over_limit = lambda o: arm_use({}, o, (FULL(o), 0.0, 0.0), 'short')[0] / 100      # how many times our limit an arm gets when one finger alone takes the torque limit of the firmware


def numbers(rows):
    """numbers for the texts of the repository and for the paper: {name: [value, digits after the point]}. Margins and forces that the hand may carry are rounded down, used shares up, all others to the nearest"""
    m = lambda c: min(r['margin'] for r in rows if r['case'] == c)
    y = 100 * min(r['margin_to_yield'] for r in rows if r['case'] == 'side_100N' and r['unknowns'])
    down = lambda v, s=.1: round(math.floor(v / s + 1e-6) * s, 6)
    near_ = lambda v, n=0: round(float(v), n)
    d = {f'fea.iris_{c}_margin': [down(m(c)), 1] for c in ('grip_limit', 'grip_full', 'grip_held', 'side_50N', 'side_100N', 'one_finger_100N')}
    d['fea.iris_grip_held_printed_margin'] = [down(min(r['margin'] for r in rows if r['case'] == 'grip_held' and r['part'] != 'Finger Sleeve')), 1]
    d |= {'fea.iris_give_grip_50N_mm': [near_(worst_give(50.0, 'grip')[0], 2), 2], 'fea.iris_give_side_50N_mm': [near_(worst_give(50.0, 'side')[0], 2), 2], 'fea.iris_yield_side_N': [down(y, 5), 0]}
    ways = once(arm_changes)
    first = next(iter(WAYS))                                           # what an arm uses of its limit, as first drawn and now: for hours, only the tight screws, one finger alone with the torque limit of the firmware
    for k, c in (('hours', 'grip_held'), ('tight', 'screws_tight'), ('one_finger', 'one_finger_limit')):
        for end, v in ('_before', first), ('', NOW):
            d[f'fea.iris_arm_{k}{end}_pct'] = [float(math.ceil(ways[v][0][c][0] - 1e-6)), 0]
    one = {o: q for o, *q in once(one_finger)}
    d['fea.iris_one_finger_springs_150_N'] = [near_(one[150.0][0]), 0]
    for o in (120, 150):
        d[f'fea.iris_one_finger_firmware_{o}_N'], d[f'fea.iris_arm_carries_{o}_N'] = [near_(one[o][1]), 0], [down(one[o][2], 1), 0]
    d |= {'fea.iris_socket_first_pct': [ONE_FORCE, 0], 'fea.iris_socket_corner_pct': [near_(one_100(WAYS[GLUE_ONLY], 150.0)), 0], 'fea.iris_socket_flat_pct': [near_(one_100({}, 150.0)), 0]}
    d |= {f'fea.iris_one_finger_over_{k}_times': [near_(over_limit(o), 1), 1] for k, o in (('closed', OPEN[0]), ('80', 80.0), ('150', 150.0))}
    d['fea.iris_one_finger_150_MPa'] = [near_(max(r['stress_MPa'] for r in rows if r['case'] == 'one_finger_limit' and r['part'] == 'Arm' and r['kind_of_stress'] == KIND['along'])), 0]
    d['fea.iris_crown_root_150_MPa'] = [near_(root_use('one_finger_limit')[1]), 0]
    d['fea.iris_snap_teeth_MPa'] = [near_(next(r for r in rows if r['case'] == 'snap_shut' and r['part'] == TEETH)['stress_MPa']), 0]
    d['fea.iris_snap_meet_N'] = [snap_force(), 0]
    d |= {f'fea.iris_grip_held_max_{o:g}_N': [down(n, 1), 0] for o, _, _, n, *_ in once(for_hours)}
    json.dump(d, open(os.path.join(OUT, 'numbers_fea_iris.json'), 'w', encoding='utf8', newline='\n'), indent=1)
    return d


unit = lambda r: 'N' if r['kind_of_stress'].endswith(', N') else '%' if r['kind_of_stress'].startswith('percent') else 'MPa'
amount = lambda v: f'{v:.0f}' if abs(v) >= 100 else f'{v:.3g}'


def weakest(rows, case, many):
    """lines of the table: the weakest parts of a case"""
    seen = {}
    for r in rows:
        if r['case'] == case and (r['part'] not in seen or r['margin'] < seen[r['part']]['margin']):
            seen[r['part']] = r
    return [f'| {case} | {r["part"]} | {r["kind_of_stress"].replace(", N", "")} | {amount(r["stress_MPa"])} {unit(r)} | {amount(r["allowed_MPa"])} {unit(r)} | {math.floor(r["margin"] * 100 + 1e-6) / 100:.2f} |'
            for r in sorted(seen.values(), key=lambda r: r['margin'])[:many]]


def mesh_table(rows):
    """the weakest place of every part in both meshes"""
    seen = {}
    for r in sorted((r for r in rows if r['unknowns'] and r['other_mesh_percent'] is not None), key=lambda r: r['margin'] * (1 if r['limits'] != 'accident' else 1.5)):
        if r['case'] not in ('motor_7Nm_one_finger', 'motor_7Nm_grip'):
            seen.setdefault((r['part'], r['kind_of_stress']), r)
    return ['| {} | {} | {} | {:.3g} MPa | {:.3g} MPa | {:+.0f} % | {} |'.format(r['part'], r['kind_of_stress'], r['case'], r['stress_MPa'] / (1 + r['other_mesh_percent'] / 100), r['stress_MPa'], r['other_mesh_percent'], f'{r["unknowns"]:,}')
            for r in seen.values() if r['margin'] < 2.5]


def root_use(case):
    """(most used percent of a limit, N/mm2 across the layers) in the round roots of the columns of the crown, the worst line of a case. No case: only the three wave washers push, for hours"""
    if case:
        loads, kind = [q[3] for q in jobs([case])['crown']], CASES[case][1]
    else:
        arms = 3 * [balance(OPEN[0], springs=0.0)[1]]
        loads, kind = [minus(house(*house_loads(OPEN[0], arms)[:2])[0], house({}, {})[0])], 'held'
    top, mpa = 0.0, 0.0
    for n in ('crown_root', 'crown_left', 'crown_rear'):
        B = basis(n, 1)
        pick = picked(B, region(n, B))
        for load in loads:
            for (_, w), v in stress(B, load, kind, pick).items():
                if 'free' in v:
                    top, mpa = max(top, 100 * v['free'][0] / v['allowed']), max(mpa, v['free'][0] if w == 'across' else 0.0)
    return top, mpa


def root_check():
    """N/mm2 across the layers at the weakest point of the round roots that the model 'roots' has, one finger alone blocked: with elements of 0.7 mm, and with 0.3 mm the highest and the lowest value close by along the round"""
    def across(B, load, on):
        v = B.vec(load)
        c, k = np.flatnonzero(v), np.flatnonzero(on & (B.b == B.names.index('Crown')))
        return k, judge(B.info['mats'][B.names.index('Crown')], np.tensordot(v[c], B.s[c][:, k], 1), 'short')['across'][0]
    near = lambda B, p, r: np.linalg.norm(B.at - np.asarray(p), axis=1) < r
    best, spots = (0.0,), [q[:2] for q in MODELS['roots'][1][0]['refine']]
    for n in ('crown_root', 'crown_rear'):
        B = basis(n, 1)
        on = np.any([near(B, p, .85 * r) for p, r in spots], axis=0) & (B.far > EDGE).all(1)
        for _, _, _, load in jobs(['one_finger_limit'])['crown']:
            k, s = across(B, load, on)
            if s.max() > best[0]:
                best = float(s.max()), B.at[k[np.argmax(s)]], load
    top, p, load = best
    B, c = basis('roots', 1), min(BOLT, key=lambda q: math.dist(q, p[:2]))
    q = np.array([p[0] - c[0], p[1] - c[1]])
    side = np.abs((B.at[:, 0] - c[0]) * q[1] - (B.at[:, 1] - c[1]) * q[0]) / np.linalg.norm(q)      # mm beside the plane through the axis of the column and this point
    s = across(B, load, near(B, p, 1.2) & (side < .5))[1]
    return top, float(s.max()), float(s.min())


def joint_check():
    """largest change (percent) of the used share of the limit in an arm, without the mouth of its socket, when the forces in its joints come from the coarser mesh. For the weakest push of three cases"""
    worst = 0.0
    for name in ('grip_held', 'one_finger_100N', 'side_50N'):
        kind = CASES[name][1]
        o, p = max(pushes(name), key=lambda q: arm_use({}, *q, kind))
        worst = max(worst, 100 * abs(arm_use(dict(mesh=0), o, p, kind, mouth=False)[0] / arm_use({}, o, p, kind, mouth=False)[0] - 1))
    return worst


def with_tight_screws():
    """[(percent of the limit in an arm, the same with the stress of its tight M6 added)] for the weakest push of three cases"""
    out = []
    for name in ('grip_held', 'one_finger_100N', 'side_50N'):
        kind, top = CASES[name][1], 0.0
        o, p = max(pushes(name), key=lambda q: arm_use({}, *q, kind))
        how = dict(soft=True) if kind == 'held' else {}
        load, tight = dict(one_arm(o, p, **how)[0]), arm_case(basis('arm', 1), {}, **how)[0]
        for c, v in tight.items():
            load[c] = load.get(c, 0.0) + v
        mouth = {c: v + one_head(o, p, **how).get(c, 0.0) for c, v in {**dict.fromkeys(one_head(o, p, **how), 0.0), **one_head(None, None, **how)}.items()}
        for n in [m for m in MODELS if base(m) == 'arm'] + ['socket']:
            B = basis(n, 1)
            top = max([top] + [100 * v['free'][0] / v['allowed'] for v in stress(B, mouth if n == 'socket' else load, kind, picked(B, region(n, B))).values() if 'free' in v])
        out.append((arm_use({}, o, p, kind)[0], top))
    return out


def blow(part, start, **how):
    """(N on each finger, MPa in the arm beside its steel core by calc.py, the same by the model here) when the motor is dead and the springs shut the hand from the opening start on a round part"""
    at = max(part, D.CLOSED)
    w = K.snap(start, end=part, **how)[1] / K.lever(at) * D.RATIO      # rad/s of the motor at the end
    F, _, arm = K.meet(.5 * K.J * w * w, at)
    return F, arm, float(np.interp(at, OPEN, [arm_use({}, o, (F, 0.0, 0.0), 'accident')[0] / 100 * LIMITS['accident'][0] for o in OPEN]))


def words(rows):
    """numbers of the text"""
    def r(case, part, kind=''):
        return min((q for q in rows if q['case'] == case and q['part'].startswith(part) and q['kind_of_stress'].startswith(kind)), key=lambda q: q['margin'])
    v = lambda *a: r(*a)['stress_MPa']
    force = lambda case: CASES[case][2][0][2]['stop']
    one, hours, ch = once(one_finger), once(for_hours), once(arm_changes)
    f, up = lambda x: f'{x:.0f}', lambda x: f'{math.ceil(x - 1e-6):d}'
    small = lambda p: p[:1].lower() + p[1:]
    both = lambda q: ' and '.join([', '.join(q[:-1]), q[-1]][-len(q):])
    at = {o: q for o, *q in one}
    lines = lambda q: '\n'.join(f'| {o:g} mm | {f(a)} N | {f(b)} N | {math.floor(c):.0f} N, {small(p)} | {math.floor(d):.0f} N, {small(w)} |' for o, a, b, c, p, d, w in q)
    use = lambda q: f'{up(q[0])} %, {small(q[1])}'
    first = next(iter(WAYS))
    t2 = '\n'.join(f'| {w[:1].upper() + w[1:]} | ' + ' | '.join(use(q[c]) for c in ('screws_tight', *ARM_CASES)) + f' | {a:.1f} mm |' for w, (q, a, b) in ch.items())
    t3 = '\n'.join(f'| {name} | ' + ' | '.join(f'{x:.0f} N' if i == 0 else f'{x:.1f} MPa' for i, x in enumerate(q)) + ' |' for name, q in ((f'{TORQUE["m4"]:g} N m, as in the build guide', crown_torque(TORQUE['m4'])), ('0.25 N m', crown_torque(.25)),
                    ('Allowed', (M4_INSERT, LIMITS['held'][0], LIMITS['held'][0], LIMITS['held'][1], LIMITS['short'][0], LIMITS['short'][1]))))
    (push, hold), (_, less) = crown_slip(TORQUE['m4']), crown_slip(.25)
    g, s = worst_give(50.0, 'grip'), worst_give(50.0, 'side')
    parts = lambda q: ', '.join(f'{k} {v:.2f}' for k, v in sorted(q[2].items(), key=lambda t: -t[1]) if v > .02)
    moved = [q['other_mesh_percent'] for q in rows if q['unknowns'] and q['other_mesh_percent'] is not None and q['margin'] < 1.2 and q['case'] != 'motor_7Nm_one_finger']
    alone = min((q for q in rows if q['case'] == 'one_finger_limit'), key=lambda q: q['margin_to_yield'])
    over = {o: over_limit(o) for o in OPEN}
    flat, corner_ = ({o: one_100(way, o) for o in OPEN} for way in ({}, WAYS[GLUE_ONLY]))      # 100 N on one finger, the hexagon as it stands now and as first drawn, both with epoxy
    top = max(OPEN, key=flat.get)
    assert alone['margin_to_yield'] > 1, 'the text says that one finger alone stays below the yield point'
    assert min(over.values()) > 1 and max(over, key=over.get) == 150.0, 'the text says that one finger alone is over our limit at every opening, most at 150 mm'
    assert all(q[2] <= q[3] for q in hours), 'the text says that a grip for hours is inside the limit at every opening'
    assert flat[150.0] < corner_[150.0] and flat[top] > corner_[top] and top != 150.0, 'the text says where the turn of the hexagon helps and where not'
    thin, now = ch[THIN_NOW][0], ch[NOW][0]
    assert thin['side_50N'][1] == 'Sector' and now['side_50N'][1] == 'Arm' and all(abs(thin[c][0] / now[c][0] - 1) < .02 for c in ('screws_tight', 'one_finger_limit', 'grip_held')), 'the text says what thin cores change'
    assert all(b < a + .5 for a, b in with_tight_screws()), 'the text says that the tight M6 do not raise the values of the weakest places'
    arms = [may_press(lambda F: arm_use({}, o, (F, 0.0, 0.0), 'held'))[0] for o in OPEN]
    weak = [o for o, *q in hours if q[3] == 'Crown']                   # openings where the crown is weaker than the arms
    wide, free = OPEN[-1], MOTION['wait_above_part_mm']
    most_on = lambda o, a=SWING: K.pad(allowed(o), o) + CARGO * (a + G) * 2 / 3      # the finger in front of a swung part
    heavy = {o: arm_use({}, o, (most_on(o), 0.0, 0.0), 'short')[0] for o in OPEN}
    calm = math.floor((may_press(lambda F: arm_use({}, wide, (F, 0.0, 0.0), 'short'))[0] - K.pad(allowed(wide), wide)) * 1.5 / CARGO - G)
    assert [o for o in OPEN if heavy[o] > 100] == [wide] and calm > 0, 'the text says that a robot with a part goes over our limit only wide open'
    soft = {p: blow(p, p + free, robot=24.0) for p in (*OPEN[:-1], wide - free)}       # only a short free way in front of the part
    full = [blow(p, wide, robot=24.0) for p in (0.0, *OPEN[:-1], wide - free)]         # from wide open, empty and on parts of any size
    bare = blow(0.0, wide, lead=False)
    teeth_ = v('snap_shut', TEETH)
    both_ = lambda q: max(q[1:])
    assert all(abs(q[1] - q[2]) < 1.5 for q in (*full, *soft.values())), 'the text has the stress of the arm from calc.py, as the other pages. The model here must give the same'
    assert max(teeth_, *map(both_, full)) < LIMITS['accident'][0] < min(*bare[1:], teeth_ * bare[0] / snap_force()) / 1.5, 'the text says that a snap with the brake stays just below yield, and without it far above'
    assert max(map(both_, soft.values())) < LIMITS['accident'][0], 'the text says that a snap after a short free way stays below yield'
    high = {o: arm_use({}, o, (K.alone(most(o), o), 0.0, 0.0), 'accident')[0] for o in OPEN}       # percent of the yield point with the torque that nothing may pass
    bent = [o for o in OPEN if high[o] > 100]
    assert weak and weak == list(OPEN[:len(weak)]), 'the text says that the crown is weaker up to some opening'
    _, kink, smooth = root_check()
    assert smooth < root_use('one_finger_limit')[1] < kink, 'the text says that the round roots lie between the two values of the finest mesh'
    ceiling = (f'A second, higher table in `motion.json` (`torque_limit`) is the torque that nothing may pass, also when a program is wrong. The firmware never gets there. With this torque one finger alone gets up to {max(K.alone(most(o), o) for o in OPEN):.0f} N, and the arm beside its socket '
               + (f'goes over the yield point: {max(high.values()) / 100:.1f} times at {max(high, key=high.get):g} mm. It stays below it at {both([f"{o:g}" for o in OPEN if o not in bent])} mm.' if bent else 'stays below the yield point.')
               + f' On a part between all three fingers the same torque uses {up(max(r("grip_full", "Arm", k)["stress_MPa"] / r("grip_full", "Arm", k)["allowed_MPa"] for k in ("along", "across")) * 100)} % of our short limit.')
    return dict(cargo=f'{CARGO:g}', swing=f'{SWING:g}', swing_at=f'{wide:g}', swing_N=f(most_on(wide)), swing_pct=up(100 * max(r('robot_1kg', 'Arm', k)['stress_MPa'] / r('robot_1kg', 'Arm', k)['allowed_MPa'] for k in ('along', 'across'))), swing_ok=calm, swing_in=f'{OPEN[-2]:g}', ceiling=ceiling, root=P.COL_ROOT, kink=f'{kink:.1f}', flat_root=f'{smooth:.1f}', root100=up(root_use('one_finger_100N')[0]), root50=up(root_use('side_50N')[0]), root150=f'{root_use("one_finger_limit")[1]:.1f}', mesh_up=up(max(moved)), mesh_down=up(-min(moved)),
                one_table=lines(one), springs150=f(at[150.0][0]), limit150=f(at[150.0][1]), arm150=f(v('one_finger_limit', 'Arm', 'along')), springs_over=f'{about(too_much_from(FREE)):g}', over_closed=f'{over[OPEN[0]]:.1f}', over_80=f'{over[80.0]:.1f}', over_150=f'{over[150.0]:.1f}',
                hours_table=lines(hours), hours_ask=f(max(q[2] for q in hours)), hours_first='80', arms_least=f(math.floor(min(arms))), arms_most=f(math.floor(max(arms))), washer=up(root_use(None)[0]), washer_N=f(WASHER),
                crown_words=f'Up to {weak[-1]:g} mm the round roots of the crown are weaker, with {math.floor(hours[0][3]):.0f} N when the hand is closed.',
                arm_table=t2, one_force=f(ONE_FORCE), corner=f(corner_[150.0]), flat=f(flat[150.0]), flat_most=f(flat[top]), flat_most_at=f'{top:g}', corner_there=f(corner_[top]), full_there=f(FULL(top)), yield_pct=f(100 * LIMITS['accident'][0] / LIMITS['short'][0]),
                tight_before=up(ch[first][0]['screws_tight'][0]), tight_now=up(ch[NOW][0]['screws_tight'][0]), pull_hours=f'{glue_pull("grip_held"):.1f}', pull_side=f'{glue_pull("side_50N"):.1f}', side_thin=up(thin['side_50N'][0]), side_now=up(now['side_50N'][0]), give_now=f'{ch[NOW][1]:.2f}', give_thin=f'{ch[THIN_NOW][1]:.2f}', joint=up(joint_check()),
                pieces0=sum(c.startswith(('wall', 'floor', 'screw')) for c in basis('socket', 0).cases), pieces1=sum(c.startswith(('wall', 'floor', 'screw')) for c in basis('socket', 1).cases),
                crown_table=t3, crown_push=f(push), crown_holds=f(hold), crown_less=f(less), nose_play=f'{P.SPIGOT_PLAY:g}', mesh_table='\n'.join(mesh_table(rows)), lim_crown=f(v('stop_limit', 'Crown', 'across')),
                sleeve=f'{v("grip_held", "Finger Sleeve"):.1f}', slow_N=f(force('stop_slow')), slow_teeth=f(v('stop_slow', TEETH)), slow_crown=f'{v("stop_slow", "Crown", "across"):.1f}', lim_N=f(force('stop_limit')), lim_teeth=f(v('stop_limit', TEETH)),
                fast_N=f(force('stop_fast')), fast_teeth=f(v('stop_fast', TEETH)), fast_crown=f(v('stop_fast', 'Crown', 'across')), snap_N=f(snap_force()), snap_arm=f(full[0][1]), snap_most=f(max(q[1] for q in full)), snap_most_N=f(max(q[0] for q in full)), way=f'{free:g}', way_arm=f(max(q[1] for q in soft.values())), way_at=f'{max(soft, key=lambda p: soft[p][1]):g}', bare_N=f(bare[0]), bare_arm=f'{round(bare[2], -1):.0f}', bare_teeth=f'{round(teeth_ * bare[0] / snap_force(), -1):.0f}', grip7=f(v('motor_7Nm_grip', 'Arm', 'along')), one7=f(K.alone(7.0, 150)),
                m6=f'{TORQUE["m6"]:g}', m6_arm=f'{v("screws_tight", "Arm", "along"):.1f}', m6_sector=f'{v("screws_tight", "Sector", "across"):.1f}', insert3=f(1000 * .3 / .2 / 3), foot1=f(v('foot_tightened', 'Body', 'along')), foot2=f(v('foot_tightened_held', 'Body', 'along')), grip_parts=parts(g), side_parts=parts(s), grip_at=f'{g[1]:g}', side_at=f'{s[1]:g}')


def report():
    rows = json.load(open(os.path.join(OUT, 'iris.json'), encoding='utf8'))['rows']
    have = {r['case'] for r in rows}
    if not {*CASES, *PARTS} <= have:
        return say('not all cases are there yet, no text written:', *sorted({*CASES, *PARTS} - have))
    d = numbers(rows)
    n = {k.replace('fea.iris_', ''): v[0] for k, v in d.items()}
    L = sum((weakest(rows, c, 5 if c in CASES else 12) for c in (*CASES, *PARTS)), [])
    hard = [c for c, v in CASES.items() if v[1] == 'accident'] + ['crown_joint_100N']
    t = TEXT.format(**n, **words(rows)) + '\n## Table\n\nThe five parts with the smallest margin of every load case. Margin = allowed divided by calculated, above 1 is inside our limit. All parts: [iris.csv](iris.csv).\n\n| Load case | Part | Stress | Calculated | Allowed | Margin |\n|---|---|---|---|---|---|\n' + '\n'.join(L)
    t += '\n\n' + '\n'.join(f'- {c}: {next(r["load"] for r in rows if r["case"] == c)}' for c in (*CASES, *PARTS)) + f'\n\nAccident cases ({", ".join(hard)}) are compared with yield, all others with our own limits. Screws, inserts and glue get twice our normal limit there.\n'
    t += '\n## Checked by hand\n\n| What | By hand | Model |\n|---|---|---|\n' + '\n'.join(f'| {a} | {b} | {c} |' for a, b, c in checks()) + '\n'
    open(os.path.join(OUT, 'iris.md'), 'w', encoding='utf8', newline='\n').write(t)
    pictures(rows)
    say(json.dumps(d, indent=1))


TEXT = """# Strength of OLGA Iris

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress more than 1 mm away from sharp edges and joints. Above 1 is inside our limit. Accidents are compared with the yield point, where the part bends for good. All rows are in [iris.csv](iris.csv). Outward means away from the middle of the hand. Left and right are seen from the middle toward this finger, fingertips up. Make the numbers again with `python dev/simulation/fea/olga/iris.py`.

The hand is calculated as the build guide builds it: 0.5 N m on the M6 x 12 of the arms, and epoxy round the steel core of each finger. Our first drawing had 1 N m, no epoxy, and a corner of each core where a part pushes. The section about the arm shows what we changed and why.

Smallest margins: grip with all that the firmware gives {grip_limit_margin}, grip for hours {grip_held_printed_margin} (the soft sleeve on a thin rod {grip_held_margin}), 50 N from the side {side_50N_margin}, 100 N on one finger alone {one_finger_100N_margin}, 100 N from the side against yield {side_100N_margin}. In normal use nothing bends for good. The next sections show the places that are over our own limit or close to it.

One more load is just over our short limit: a robot that swings a part of {cargo} kg with {swing} m/s2 and grips it as hard as the firmware allows. Wide open, at {swing_at} mm, one finger gets {swing_N} N then, and the arm uses {swing_pct} % of the limit. With {swing_ok} m/s2 it is inside, and with a part of {swing_in} mm or less also with {swing}.

## One finger alone

One motor moves all three fingers. When only one finger meets a part, it takes the whole motor and all three springs. The table shows this force, and how much the hand may carry inside our limits.

| Open | Springs alone | With the torque limit of the firmware | The hand may carry | As first drawn |
|---|---|---|---|---|
{one_table}

Even with the torque limit of the firmware one finger alone gets more than our short limit at every opening: {over_closed} times when the hand is closed, {over_80} times at 80 mm and {over_150} times at 150 mm. Wide open that is {arm150} MPa in the arm, 1 mm beside a corner of the finger socket, and at about 40 the plastic bends for good. Right in the corner it is more, so a small dent can stay there. Of the {limit150} N at 150 mm the springs alone give {springs150}, and no torque limit can change that. From about {springs_over} mm on the springs alone are enough to go over our limit, also with the motor off.

{ceiling}

So never close OLGA Iris on a fixed part that only one finger can touch. That finger then gets the whole motor and all three springs, up to {limit150} N, more than our limit for a printed arm. A loose part is fine, because it moves until all three fingers touch it.

## The arm and its steel cores

Each arm has two steel cores, one at its pivot and one that carries the finger. They are bought hexagon bars with an M6 at each end. The calculation found three faults in our first drawing, and each of them changed the hand:

1. The M6 were tightened with 1 N m. The tight screws alone press the plastic with {tight_before} % of our limit for years. Now they get 0.5 N m, and it is {tight_now} %.
2. Every side of both cores had 0.05 mm of air, or 0.15 mm with a bought core that is only 9.8 mm wide. So the arm bent before the steel touched the plastic and helped. Now a thin film of epoxy round the core of each finger fills this air.
3. A corner of the hexagon pointed the way a part pushes, both when the hand is closed and when it is wide open. Steel presses hardest at its corners. Our first model had only one force on each flat and did not show that. It gave {one_force} % of our limit for 100 N on one finger at 150 mm. A model with very small pieces under the rim of the socket gives {corner} %. So the core is now turned by 30 degrees, a flat takes the push, and it is {flat} %.

The third change is not better everywhere. With 100 N on one finger the arm uses up to {flat_most} % now, at {flat_most_at} mm, where it was {corner_there} % before. But the firmware gives one finger only {full_there} N there, and {limit150} N at 150 mm.

The table has the used share of our limit in percent, with the part that uses most, and the movement of the fingertips at 50 N of grip. One finger alone gets the torque limit of the firmware, and {yield_pct} % is the yield point there.

| Arm | Only the tight M6, for years | Grip for hours | One finger alone | 50 N from the side | Fingertip |
|---|---|---|---|---|---|
{arm_table}

Less torque helps only against the tight screws. The epoxy lets the steel carry from the start, and the turn takes a corner of the steel out of the way of the part. With cores of 9.8 mm the hand as it is now has the same values, only a push from the side is worse: 50 N use {side_thin} % then, at the lower end of the sector, instead of {side_now} % in the arm.

The model counts the epoxy only where it is pressed. If it also had to hold against pull, it would need {pull_hours} MPa in the grip for hours and {pull_side} MPa with 50 N from the side, and we allow 5 MPa for glue. So the epoxy may come off the steel without harm, as long as it stays in the gap.

The core of the pivot has only its M6, so the air round it stays. A thin one makes the hand a little softer: {give_thin} mm at the fingertip instead of {give_now}.

## Tight screws

A tight screw presses the plastic all the time, so it is compared with the limits for hours: 10 MPa along the layers and 5 across them. What is over them does not break. The plastic creeps there and the screw gets loose, so the guide tells you to tighten the screws again after a day.

The crown stands on three columns, each pulled down by an M4 x 35. The column stands on a narrow ring of the body, and the insert pulls the body up from below.

| Torque of the three M4 | Pull of each | Under its head | Ring under the column | Body above the insert | Ring, with 50 N from the side | Body, with 50 N from the side |
|---|---|---|---|---|---|---|
{crown_table}

With 0.25 N m all of these places are inside our limits. But a tight crown also has to stay where it is. 50 N at one fingertip from the side push it with {crown_push} N. Friction holds {crown_holds} N with 0.5 N m, and only {crown_less} with 0.25. Then the crown would slip until its three round noses touch the body, and they have {nose_play} mm of air. So the guide stays at 0.5 N m. Bench test T23 measures how much an insert holds.

The other screws:

- M6 of an arm, {m6} N m: {m6_arm} MPa in the arm round the socket, {m6_sector} across the layers at the lower end of the sector. See the table above.
- M3 in an insert, 0.3 N m: {insert3} N. We allow 250 N for years and guess that an insert holds 500. OLGA Link and OLGA Rail have the same screws.
- Side screws of the foot, 1.0 N m: they close 0.2 mm of air to the robot plate and bend the wall, {foot1} MPa on the first day and {foot2} after the plastic has crept. It is the same foot as in the other two hands, with nearly the same result.

## End stops, and a motor driver that stops

Near both ends the firmware drives slowly, and a program should open the hand only {way} mm wider than the part. This is what happens when it does not:

- Into the open stops with 30 rpm and 1.5 N m, the slowest way: {slow_N} N on each stop. The teeth have {slow_teeth} MPa, 16 are allowed and 40 is yield. The crown has {slow_crown} MPa across the layers in the corner between a stop and the ring of a big bearing, 8 are allowed and 20 is yield. The sector turns right under this corner, so there is no room for more plastic.
- With the speed limit that is set in the motor: {lim_N} N, {lim_teeth} MPa in the teeth and {lim_crown} across the layers in the crown, both just below yield.
- At full speed: {fast_N} N, {fast_teeth} MPa in the teeth and {fast_crown} across the layers in the crown. That breaks both. So the speed limit must be set in the motor itself.
- The motor driver stops while the hand is wide open: the springs shut it, empty or on a part of any size. The fingers meet with {snap_N} to {snap_most_N} N. That puts {snap_arm} to {snap_most} MPa on the printed arms beside the steel cores of the fingers, and less on the teeth. At about 40 the plastic bends for good, and the strength of our own print is not measured yet. So open the hand only about {way} mm wider than the part, and after a snap look at the arms around the finger cores and at the teeth.
- The same with a free way of only {way} mm in front of the part: {way_arm} MPa on the arms at most, with a part of {way_at} mm.
- The motor lead is not in the board, so nothing brakes: the fingers meet with {bare_N} N. That is close to {bare_arm} MPa in the arm and about {bare_teeth} in the teeth. Both are far above yield. So the motor lead stays in the board whenever an arm can move with its spring.

The motor can give 7 N m. On a part between all three fingers the arm would have {grip7} MPa, and on one finger alone it would be {one7} N. Both bend the arm for good. The torque limit in the firmware protects the hand and must be tested.

## Grip for hours

All three fingers on a part, force of every finger. Our limits for hours are lower, because printed plastic creeps.

| Open | Springs alone | The firmware holds | The hand may hold | As first drawn |
|---|---|---|---|---|
{hours_table}

The arms may hold {arms_least} to {arms_most} N for hours. {crown_words} The wave washers under the three arms press the bearings together with {washer_N} N each, and this alone uses {washer} % of the limit there, all the time.

The firmware asks for less than the hand may hold at every opening, {hours_ask} N at most. So a grip for hours is inside our limit. At 150 mm this is just what the springs give alone, the motor adds nothing there. The first simple model of an arm allowed {hours_first} N at 150 mm. The small pieces at the socket of the finger corrected it, and then the table of the firmware was changed.

The soft sleeve of a finger gets a lasting dent from a thin part: {sleeve} MPa on a rod of 4 mm, 2 are allowed for hours. Turn the sleeve from time to time.

## The crown

The crown stands on its three columns, and its wall only rests on the body and can slide. So a push from the side bends the columns, and the stress is highest in their round roots under the flat top. Our first drawing had a sharp corner there. A sharp corner has no true stress in such a model, so its value was read 1 mm beside it and looked better than it was. Now each root has a radius of {root:g} mm, and the table has its true stress. With 100 N on one finger the roots use {root100} % of our limit, with 50 N from the side {root50} %, and with one finger alone at 150 mm {root150} MPa across the layers, where 8 is our limit and 20 is yield.

## How far a fingertip gives way

{give_grip_50N_mm:.2f} mm at 50 N of grip on every finger ({grip_at} mm open), and {give_side_50N_mm:.2f} mm at 50 N from the side on one finger ({side_at} mm open). This is the worst opening, 5 mm below the tip, all parts together. The air round the steel cores of the pivots is in it, other play is not. In the grip: {grip_parts} mm. From the side: {side_parts} mm.

Most of it comes from the arm that bends, and from the crown that twists on its three columns. `mechanical/iris/fem_house.py seam` has a crown with a wall that cannot slide, it is about six times stiffer.

## What is not covered

- Crown and body only push on each other at the seam, and so do the five parts of an arm. That is calculated for every load. Friction at the seam is left out, so the three noses of the crown take the side force alone, and without their air. The wall gets only a small part of the screw force, too little to count on its friction.
- The epoxy fills the air and passes the pressure on, as if it were as hard as steel.
- The stress of the tight M6 of an arm has a column of its own. Added to the other loads it does not raise the values of the weakest places.
- These joints count as glued although they are only screwed: the ears of the Motor Plate on the body, the motor on three rings round its screws.
- The Robot Plate has its own model with the forces of this hand. It is clamped at its four M6.
- Left out: small screw holes in the model of the body, heat, wear, fatigue, a hit by a fast robot, bad prints.
- Screws, inserts, glue, bearings, springs and the sleeve are calculated by formula with the forces from the models. The limits for inserts are not measured. Pull some in a test print.
- Sharp corners and edges have no true stress in such a model. The table has the value beside them, the csv file has both.
- Within 7 mm of a side screw of the foot the plastic is squeezed between the screw and the robot plate. This is not judged.

## Two meshes

Every part is calculated with two meshes, and the finer one counts. The weakest places of arm, sector and crown have models of their own, with elements of 0.3 mm round the weakest points, of 0.7 mm in the round roots of the crown, and of 0.5 mm in the thin edge of a foot strip under its screw head. The table compares both meshes at the same point. Where the margin is below 1.2, the finer mesh raised the stress by at most {mesh_up} % and lowered it by at most {mesh_down} %. Places with more reserve can differ more. The forces in the other joints of an arm come from its plain model. Both meshes of it give the same used share of the limit within {joint} %.

The finger socket needs more than small elements. The steel presses on the last half millimetre under the rim and at the corners of the hexagon, and one force on a whole flat spreads that out. So the head of the arm is a model of its own. Its joint has {pieces0} pieces and elements of 0.3 mm in the coarser mesh, and {pieces1} pieces and 0.17 mm at the hardest corners in the one that counts. A corner without a radius has no true stress in such a model. The value is read 1 mm beside it, and right in the corner it is higher.

The round roots of the crown change most. In the CAD they are rows of flat rings, with a small kink of 15 degrees between two of them. Elements of 0.3 mm show these kinks: with one finger alone at 150 mm the stress is {kink} MPa at a kink and {flat_root} beside it. The mesh that counts here gives {root150}, between both, as in a true round.

| Part | Stress | Load case | Coarser mesh | Used here | Difference | Unknowns |
|---|---|---|---|---|---|---|
{mesh_table}

## Pictures

![Arm of a finger that is blocked alone](iris_one_finger_arm.jpg)
![Crown from below, one finger is blocked alone](iris_one_finger_crown.jpg)
![Body, one finger is blocked alone](iris_one_finger_body.jpg)
![Teeth of a sector, full torque on one finger](iris_one_finger_teeth.jpg)
![Arm and sector, grip for hours](iris_grip_held_arm.jpg)
![Crown from below, slowly into the open stops](iris_stop_slow_crown.jpg)
![Body with the screws of the crown tight](iris_tight_body.jpg)
"""


# ================================================================ the meshes
VERSION = {k: 2 for k in ('arm', 'soft', 'arm_floor', 'arm_screws', 'arm_sector', 'arm_core')}                                                           # a higher number here makes the results of a model new, when its program has changed
ROOT = lambda i, size: [(tuple(round(float(v), 2) for v in (*(BOLT[i] + polar(P.COL_R + .35 * P.COL_ROOT, a)), P.TOP - P.CROWN_T - .4 * P.COL_ROOT)), round(.6 * P.COL_ROOT + 1.9, 2), size) for a in range(0, 360, 30)]      # round root of a column of the crown, all round
FINE = {                                                               # {name: [(middle, radius, size)]}: the same model again with small elements at these places. Found with the plain meshes, where both meshes differ and the margin is small
    'arm_floor': [((50.2, .4, 109.6), 2.2, .55), ((41.9, .8, 105.1), 2.2, .55), ((-12.6, .6, 92.5), 2.2, .55)],
    'arm_screws': [((-4.0, -1.1, 55.1), 2.2, .55), ((48.9, 3.6, 109.6), 2.2, .55), ((50.2, -6.2, 104.7), 2.2, .55)],
    'arm_sector': [((7.3, 1.9, 60.2), 2.2, .55), ((-3.8, -7.5, 80.3), 2.2, .55), ((42.0, 4.4, 109.6), 2.2, .55)],
    'arm_core': [((40.1, -6.5, 104.7), 2.2, .55), ((3.8, 7.5, 80.3), 2.2, .55), ((-20.0, -21.5, 90.7), 2.5, .6)],
    'crown_stop': [((-59.9, -19.5, 92.1), 3.5, .6), ((10.5, 64.0, 80.5), 3.0, .6)],
    'crown_seat': [((57.2, -18.9, 93.6), 2.5, .6), ((23.5, -12.2, 93.6), 2.5, .6), ((52.1, -9.4, 93.6), 2.5, .6)],
    'crown_web': [((48.1, 30.0, 79.8), 2.5, .6), ((50.0, 26.7, 79.8), 2.5, .6)],
    'crown_root': ROOT(0, .7), 'crown_left': ROOT(1, .7), 'crown_rear': ROOT(2, .7),
    'body_strip': [((-40.0, -15.9, .4), 3.0, .5)],                     # the thin edge of a foot strip under its screw head
}
HOT = {                                                                # the weakest points that they found. The second mesh of these models has elements of 0.3 mm round them
    'arm_floor': [(49.9, 1.4, 109.4), (42.2, .4, 105.1)], 'arm_screws': [(-3.5, -2.5, 55.3), (49.5, 2.3, 109.4), (48.5, -6.4, 104.7)],
    'arm_sector': [(6.8, 3.1, 60.5), (-2.4, -8.0, 81.0)], 'arm_core': [(39.8, -6.3, 105.1), (3.4, 7.7, 80.7), (-19.3, -22.0, 90.3)], 'crown_stop': [(-58.2, -20.0, 92.5), (-60.2, -18.2, 93.6)],
    'crown_seat': [(52.1, -9.4, 93.6), (57.2, -18.9, 94.4)], 'crown_web': [(48.1, 30.0, 79.8), (50.0, 26.7, 79.8)],
}
RIM_OF = lambda turn, rest, hot: [(corner(i, 2 * FLAT + .5, 120.8, turn), 2.0, hot if i in HARDEST[turn] else rest) for i in range(6)]      # small elements round the six corners of the finger socket under its rim
HARDEST = {D.CORE_TURN: (0, 1, 5), FIRST_TURN: (1, 2)}                 # the corners that a part presses on most
AT_SOCKET = lambda turn: (dict(size=3.8, smallest=.3, curvature=8, max_dof=230000, outside=1.4, refine=RIM_OF(turn, .48, .3)),
                          dict(size=4.4, smallest=.17, curvature=6, max_dof=240000, outside=1.6, refine=RIM_OF(turn, .6, .3) + [(corner(i, 2 * FLAT + .2, 121.0, turn), 1.1, .17) for i in HARDEST[turn][:2]]))
SEATS = lambda size, n=(0, 1, 2): [((*BOLT[i], P.SEAM), 7.5, size) for i in n]      # round the crown screws. 'smallest' must not be larger than this size, or the mesh program ignores it
MODELS = {                                                             # name: (program, (coarse mesh, fine mesh))
    'arm': (arm, (dict(size=3.4, smallest=1.0, curvature=6, max_dof=170000), dict(size=2.95, smallest=.7, curvature=7, max_dof=200000, portion=30))),
    'soft': (lambda: arm('held'), (dict(size=3.4, smallest=1.0, curvature=6, max_dof=170000), dict(size=2.95, smallest=.7, curvature=7, max_dof=200000, portion=30))),      # the same arm with crept plastic. Only its movements are used, for the forces in the joints
    'socket': (lambda mesh: socket(strips=STRIPS[mesh]), AT_SOCKET(D.CORE_TURN)),
    'soft_socket': (lambda mesh: socket('held', strips=STRIPS[mesh]), AT_SOCKET(D.CORE_TURN)),
    'first_socket': (lambda mesh: socket(turn=FIRST_TURN, strips=STRIPS[mesh]), AT_SOCKET(FIRST_TURN)),
    'soft_first': (lambda mesh: socket('held', FIRST_TURN, STRIPS[mesh]), AT_SOCKET(FIRST_TURN)),
    'tooth': (tooth, (dict(size=.6, smallest=.15, curvature=6, max_dof=200000, near=.4), dict(size=.5, smallest=.12, curvature=7, max_dof=200000, near=.4))),
    'crown': (crown, (dict(size=6.5, smallest=1.8, curvature=5, max_dof=130000), dict(size=3.7, smallest=1.0, curvature=6, max_dof=210000))),
    'body': (body, (dict(size=11.85, smallest=2.37, curvature=4, max_dof=185000, refine=SEATS(2.37)), dict(size=8.86, smallest=2.32, curvature=5, max_dof=203000, refine=SEATS(2.32)))),
    'hub': (hub, (dict(size=2.6, smallest=.6, curvature=8, max_dof=90000), dict(size=1.7, smallest=.35, curvature=12, max_dof=200000))),
    'robot': (robot, (dict(size=4.0, smallest=.8, curvature=8, max_dof=120000), dict(size=2.8, smallest=.6, curvature=10, max_dof=200000))),
    'crown_screw': (lambda: crown(0), (dict(size=7.5, smallest=.9, curvature=3, max_dof=190000, refine=SEATS(1.1, (0,)) + SEATS(2.5, (1, 2))), dict(size=7.5, smallest=.6, curvature=3, max_dof=210000, refine=SEATS(.7, (0,)) + SEATS(2.5, (1, 2))))),
    'body_screw': (lambda: body(0), (dict(size=9.0, smallest=1.1, curvature=3, max_dof=190000, refine=SEATS(1.2, (0,)) + SEATS(2.5, (1, 2))), dict(size=9.5, smallest=.8, curvature=3, max_dof=203000, refine=SEATS(.8, (0,)) + SEATS(2.7, (1, 2))))),
}
places = lambda fine, hot, **k: (dict(dict(smallest=.5, curvature=5, max_dof=190000, outside=1.5, refine=fine, portion=30), **k),
                                 dict(dict(smallest=.3, curvature=5, max_dof=205000, outside=1.5, refine=fine + [(p, 1.3, .3) for p in hot], portion=30), **k))
PLACES = lambda n, **k: places(FINE[n], HOT[n], **k)
MODELS |= {k: (arm, PLACES(k, size=4.0)) for k in FINE if k.startswith('arm')} | {k: (crown, PLACES(k, size=6.0, outside=1.8)) for k in HOT if k.startswith('crown')}
for i_, k_ in enumerate(('crown_root', 'crown_left', 'crown_rear')):    # the three columns
    MODELS[k_] = crown, tuple(dict(size=7.5, smallest=h_, curvature=4, max_dof=n_, outside=2.4, refine=ROOT(i_, h_), portion=30) for h_, n_ in ((1.1, 190000), (.7, 212000)))
MODELS['body_strip'] = body, tuple(dict(size=11.85, smallest=.9 * h_, curvature=4, max_dof=204000, outside=2.37, refine=SEATS(2.37) + [(FINE['body_strip'][0][0], 3.0, h_)], portion=30) for h_ in (1.0, .5))
MODELS['roots'] = crown, 2 * places([((47.7, 19.4, 98.4), 2.2, .55), ((40.8, 17.3, 99.6), 2.8, .55), ((-3.1, -40.7, 100.5), 2.2, .55), ((-7.1, -50.4, 98.4), 2.2, .55)],      # the weakest points of these roots once more, only to see how much a still finer mesh changes, see root_check()
                                [(47.7, 19.4, 98.4), (42.4, 17.2, 99.4), (39.7, 17.2, 100.0), (-3.1, -40.7, 100.5), (-7.1, -50.4, 98.4)], size=6.0, outside=1.8)[1:]
for w_ in ('front', 'rear'):
    for h_ in ('', '_held'):
        MODELS[f'foot_{w_}{h_}'] = (lambda w=w_, h=h_: foot(w, 'held' if h else 'short'), (dict(size=2.0, smallest=.5, curvature=8, max_dof=90000), dict(size=1.3, smallest=.3, curvature=10, max_dof=200000)))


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
            raise SystemExit(f'no case {bad}, see: python iris.py list')
        store(solve_cases(a or [*CASES, *PARTS]))
        report()
