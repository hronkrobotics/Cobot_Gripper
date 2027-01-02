"""Reads a gripper folder of the CAD (table.py, params.py, motion.json or calc.py) and writes what the simulation needs.

  python from_cad.py link                                     the hand in mechanical/link (or rail, iris)
  python from_cad.py rail --folder D:/x/R2                    any folder with a table.py
  python from_cad.py link --fingers fingers_v2                other finger file from mechanical/common

Writes config/<gripper>.json (masses, joints, motion, forces, contact shapes), assets/<gripper>/ (v_* to look at, c_* convex
pieces for contact) and results/<gripper>/contact_shapes.png (the proof that the pieces follow the CAD).
Lengths in mm, g, N, N m, degrees. Nothing here is measured. Runs alone: table.py and params.py of two grippers have the same names."""
import argparse
import fnmatch
import hashlib
import importlib
import importlib.util
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
MECH = REPO / 'mechanical'
FINE, FINE_LEN, LOW, COARSE = 0.5, 30.0, 1.0, 2.0       # mm: allowed extra size of the pieces near the fingertip, how far that reaches down, rest of the finger, everything else
FINE_OK = 0.55                                               # still accepted near the fingertip, the measuring grid is that coarse
MAX_TRI = 5000                                          # triangles of one picture mesh
SKIP_CONTACT = ('spring_*', 'insert_*', 'shim_*')       # inside or flexible
SKIP_ROUND = ('standoff_*', 'm6x12_csk', 'wave_washer_*')      # OLGA Iris: the steel cores are inside of arm, sector and finger
SOFT_FINGER = 'Finger Sleeve'                           # the round finger of OLGA Iris
eye4 = lambda: np.eye(4)


# ---- load ------------------------------------------------------------------------------------------------
def ready(folder):
    """does this folder have a table that loads? Tried in a process of its own"""
    import subprocess
    if not (folder / 'table.py').exists():
        return 'no table.py'
    code = f"import sys; sys.path.insert(0, r'{MECH / 'cadkit'}'); import asm; A = asm.Asm(r'{folder}'); [A.mesh(c[1]) for c in A.T.CH]; g = A.T.groups(A.T.OPENINGS[0]); assert all(k in g for k in (*A.T.ROBOT['fingers'], 'body')), 'groups missing'"
    r = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return '' if r.returncode == 0 else (r.stderr.strip().splitlines() or ['does not load'])[-1]


def pick_folder(name, folder=None):
    """folder to use and True if it is a study version"""
    if folder:
        folder = Path(folder).resolve()
        return folder, folder != (MECH / name).resolve()
    why = ready(MECH / name)
    if not why:
        return MECH / name, False
    sys.exit(f'mechanical/{name} can not be drawn ({why}). Repair its table.py, or name another CAD folder with --folder')


def load_asm(folder, fingers=None):
    sys.path.insert(0, str(MECH / 'cadkit'))
    import asm
    if fingers and fingers != 'fingers':                               # another finger file takes the place of fingers.py, also in the cache keys
        f = MECH / 'common' / f'{fingers}.py'
        sys.path.insert(0, str(MECH / 'common'))
        spec = importlib.util.spec_from_file_location('fingers', f)
        mod = importlib.util.module_from_spec(spec)
        sys.modules['fingers'] = mod
        spec.loader.exec_module(mod)
        plain = asm._files
        asm._files = lambda: {**plain(), 'fingers': str(f)}
    return asm.Asm(str(folder)), asm


# ---- joints ----------------------------------------------------------------------------------------------
def mechanism(T):
    """joints and loops from the table. Drawn springs change their length, so they are left out here"""
    import joints as jt
    G0 = T.groups(T.OPENINGS[0])
    soft = [g for g in G0 if g.lower().startswith('spr')]
    M = jt.Mechanism(groups=lambda o: {k: f for k, f in T.groups(o).items() if k not in soft}, openings=T.OPENINGS)
    return M, soft


def from_params(T, P):
    """no joints in the table: pivots of a parallelogram hand from params.py"""
    class J:
        def __init__(s, child, parent, kind, point, axis, val):
            s.child, s.parent, s.kind, s.point, s.axis, s.value = child, parent, kind, point, axis, val
    tree, loops = [], []
    th0 = P.theta(0)
    for s, n in ((1, 'R'), (-1, 'L')):
        A, B = P.A, (P.A[0] + P.OFF[0], P.A[1] + P.OFF[1])
        t = math.radians(th0)
        C = (A[0] + P.R * math.sin(t), A[1] + P.R * math.cos(t))
        v = lambda o, s=s: s * (P.theta(o) - th0)
        tree += [J('in' + n, 'body', 'turn', (s * A[0], 0, A[1]), (0, 1, 0), v), J('out' + n, 'body', 'turn', (s * B[0], 0, B[1]), (0, 1, 0), v),
                 J('fin' + n, 'in' + n, 'turn', (s * C[0], 0, C[1]), (0, 1, 0), lambda o, v=v: -v(o))]
        loops.append(J('fin' + n, 'out' + n, 'turn', (s * (C[0] + P.OFF[0]), 0, C[1] + P.OFF[1]), (0, 1, 0), lambda o, v=v: -v(o)))
    tree.append(J('cam', 'body', 'turn', (0, 0, P.MZ), (0, 1, 0), P.phi))
    return tree, loops


# ---- masses ----------------------------------------------------------------------------------------------
class Shapes:
    """solids and masses of the parts"""
    def __init__(self, A):
        self.A, self.mem, self.sol, self.hulls = A, {}, {}, set()

    def inertia(self, part):
        """g, centre (mm), inertia at the centre (g mm2), even density"""
        import trimesh
        if part not in self.mem:
            v, t = self.A.mesh(part)
            p = trimesh.triangles.mass_properties(v[t], density=1.0)
            if not p.volume > 0 or abs(p.volume / self.A.vol[part] - 1) > .03:
                p = trimesh.triangles.mass_properties(trimesh.convex.convex_hull(v).triangles, density=1.0)
            g = self.A.grams(part)
            self.mem[part] = g, np.array(p.center_mass), np.array(p.inertia) * g / p.volume
        return self.mem[part]

    def solid(self, part):
        import manifold3d as m3
        if part not in self.sol:
            v, t = self.A.mesh(part)
            m = self.A.closed(v, t)
            if m is None:
                self.hulls.add(part)
                m = m3.Manifold.hull_points(v.astype(np.float32))
            self.sol[part] = m
        return self.sol[part]

    def mass(self, items):
        P = []
        for part, f in items:
            w, c, J = self.inertia(part)
            R = f[:3, :3]
            P.append((w, R @ c + f[:3, 3], R @ J @ R.T))
        return add_mass(P)


def add_mass(P):
    """[(g, centre, inertia)] to one"""
    W = sum(p[0] for p in P)
    c = sum(p[0] * p[1] for p in P) / W
    J = np.zeros((3, 3))
    for w, q, i in P:
        r = q - c
        J += i + w * (r @ r * np.eye(3) - np.outer(r, r))
    return W, c, J


# ---- convex pieces ---------------------------------------------------------------------------------------
class Grid:
    """where is outside? Voxels of a solid. Hollows between its front and its rear (along y) count as solid, so do holes inside
    and gaps narrower than 2 x close: what counts for a bin is the outline"""
    def __init__(self, m, h, close):
        from PIL import Image, ImageDraw
        from scipy import ndimage as nd
        b = np.array(m.bounding_box())
        self.h, pad = h, close + 4 * COARSE
        self.lo = b[:3] - pad
        n = np.ceil((b[3:] - b[:3] + 2 * pad) / h).astype(int) + 1
        V = np.zeros(n, bool)
        for k in range(n[2]):
            z = self.lo[2] + k * h
            if not b[2] < z < b[5]:
                continue
            a = np.zeros((n[1], n[0]), bool)
            for poly in m.slice(float(z)).to_polygons():
                im = Image.new('1', (int(n[0]), int(n[1])))
                ImageDraw.Draw(im).polygon([tuple(q) for q in (np.asarray(poly)[:, :2] - self.lo[:2]) / h], fill=1)
                a ^= np.array(im)
            V[:, :, k] = a.T
        V = np.maximum.accumulate(V, 1) & np.maximum.accumulate(V[:, ::-1], 1)[:, ::-1]
        far = nd.distance_transform_edt(~V) * h
        grown = far <= close                                           # closing: grow, then shrink again
        lab, _ = nd.label(~grown)
        out = lab == lab[0, 0, 0]
        self.outside = nd.distance_transform_edt(~out) * h <= close + 1e-9 if close else out
        self.outside &= ~V
        self.d = nd.distance_transform_edt(self.outside) * h           # distance of a point outside to the solid

    def extra(self, x):
        """mm that points x stand off the solid, 0 inside"""
        from scipy import ndimage as nd
        return np.maximum(0, nd.map_coordinates(self.d, ((x - self.lo) / self.h).T, order=1, mode='nearest') - .5 * self.h)


def surface(m, step=1.5, weights=False):
    """points on the surface of a mesh, about `step` mm apart. weights: also the area (mm2) of every point"""
    me = m.to_mesh()
    T = np.array(me.vert_properties[:, :3], float)[np.array(me.tri_verts)]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    k = np.clip(np.ceil(np.sqrt(np.linalg.norm(n, axis=1)) / step), 1, 60).astype(int)
    out, W = [], []
    for q in np.unique(k):
        i, j = np.meshgrid(np.arange(q + 1), np.arange(q + 1), indexing='ij')
        ok = i + j <= q
        a, b = i[ok] / q, j[ok] / q
        t = T[k == q]
        out.append((t[:, None, 0] * (1 - a - b)[None, :, None] + t[:, None, 1] * a[None, :, None] + t[:, None, 2] * b[None, :, None]).reshape(-1, 3))
        W.append(np.repeat(np.linalg.norm(n[k == q], axis=1) / 2 / ok.sum(), ok.sum()))
    return (np.vstack(out), np.concatenate(W)) if weights else np.vstack(out)


def convex(m, step):
    """outer hull with few corners, a little too big rather than too small. Returns a manifold"""
    import manifold3d as m3
    from scipy.spatial import ConvexHull, HalfspaceIntersection
    H = m.hull()
    s = H.simplify(step).hull()
    if s.is_empty() or s.volume() <= 0:
        return H
    v, V = np.array(s.to_mesh().vert_properties[:, :3], float), np.array(H.to_mesh().vert_properties[:, :3], float)
    q = ConvexHull(v).equations
    _, k = np.unique(np.round(q, 4), axis=0, return_index=True)
    q = q[k]
    q[:, 3] -= np.maximum(0, (V @ q[:, :3].T + q[:, 3]).max(0))        # push every face out until all corners are inside
    try:
        w = HalfspaceIntersection(q, v.mean(0)).intersections
        big = m3.Manifold.hull_points(w.astype(np.float32))
        return big if big.volume() < 1.25 * H.volume() + 20 else H
    except Exception:                                                  # very flat piece
        return H


def split(m, grid, tol, most, least=3.0, goal=.95):
    """cuts a solid until the outer hull of every piece stands off the solid by no more than tol(points). Worst piece first,
    and always the cut that leaves the least empty space under the hulls"""
    def judge(q):
        H = q.hull()
        x, w = surface(H, weights=True)
        e, t = grid.extra(x), tol(x)
        return dict(m=q, over=float((e / t).max()), empty=float((e / t * w).sum()))
    done, todo = [], [judge(m)]
    while todo:
        todo.sort(key=lambda p: p['over'])
        p = todo.pop()
        if p['over'] <= goal or len(todo) + len(done) + 1 >= most:
            done.append(p)
            continue
        b, best = p['m'].bounding_box(), None
        for k in range(3):
            L = b[k + 3] - b[k]
            if L < 1.6:
                continue
            n = [float(i == k) for i in range(3)]
            for t in np.linspace(0, 1, 15)[1:-1]:
                q = p['m'].split_by_plane(n, float(b[k] + t * L))
                if any(c.is_empty() or c.volume() < least for c in q):
                    continue
                q = [judge(c) for c in q]
                v = q[0]['empty'] + q[1]['empty'] + 40 * max(q[0]['over'], q[1]['over'])
                if best is None or v < best[0]:
                    best = v, q
        if best is None or best[0] > .99 * (p['empty'] + 40 * p['over']):
            done.append(p)
            continue
        todo += best[1]
    return done


def join(solids):
    import manifold3d as m3
    return m3.Manifold.batch_boolean(solids, m3.OpType.Add) if len(solids) > 1 else solids[0]


def proof(cad, pieces, grid, tip_z, rng, hidden, other=None):
    """how well do the pieces follow the CAD? Extra size on the free surface of the pieces, and what sticks out of them.
    other: grid of the pad for the finger and of the finger for the pad. A groove that the other one fills does not count"""
    from scipy.spatial import ConvexHull
    E = [ConvexHull(np.array(p.to_mesh().vert_properties[:, :3], float)).equations for p in pieces]
    inside = lambda x, k: (E[k][:, :3] @ x.T + E[k][:, 3:]).max(0)
    X = []
    for i, p in enumerate(pieces):
        x = surface(p, .8)
        x = x[rng.permutation(len(x))[:6000]]
        free = np.ones(len(x), bool)
        for k in range(len(pieces)):
            if k != i:
                free &= inside(x, k) > -.02
        X.append(x[free])
    X = np.vstack(X)
    X = X[~hidden(X)]                                                  # what never comes out of the body cannot touch anything
    e = grid.extra(X)
    if other is not None:
        e = np.where(other.extra(X) <= .05, 0.0, e)
    s = surface(cad, 1.0)
    s = s[rng.permutation(len(s))[:40000]]
    miss = np.min([inside(s, k) for k in range(len(pieces))], axis=0).max()
    out = dict(pieces=len(pieces), sticks_out_max_mm=round(float(max(miss, 0)), 3))
    for n, q in (('near_tip', X[:, 2] > tip_z - FINE_LEN), ('rest', X[:, 2] <= tip_z - FINE_LEN)):
        if q.any():
            out[n] = dict(extra_max_mm=round(float(e[q].max()), 2), extra_99_mm=round(float(np.percentile(e[q], 99)), 2), extra_mean_mm=round(float(e[q].mean()), 2))
    return out


def play_and_stiffness(folder):
    """free play of one fingertip without springs (mm, typical) and its stiffness against the motor (N/mm at 50 N), as calc.py of this folder
    gives them. Empty if it does not. In a process of its own, because it prints a lot and other folders have the same file names"""
    import subprocess
    code = f"""import sys, io, contextlib, json
sys.path.insert(0, r'{folder}'); sys.path += {[str(MECH / k) for k in ('cadkit', 'common', 'design/drive_study', 'design/arm_study', 'design')]}; sys.argv = ['calc.py']
with contextlib.redirect_stdout(io.StringIO()):
    import calc
    o = calc.main()
g = lambda *k: next((o[q] for q in k if isinstance(o, dict) and o.get(q)), None)
p, f = g('play_no_springs', 'play grip direction, no springs'), g('give_50N', 'flex_grip')
print(json.dumps(dict(play=p['p50'] if isinstance(p, dict) else p[0] if p else None, give=f)))"""
    try:
        r = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=240, cwd=folder)
        q = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as e:                                             # studies have another calc.py
        print('CAREFUL: play and stiffness are taken from assume.json, calc.py gives none:', (r.stderr.strip().splitlines() or [repr(e)])[-1] if isinstance(e, (IndexError, ValueError)) else repr(e))
        return {}
    out = {}
    if q['play']:
        out['play_mm'] = float(q['play'])
    if q['give']:
        out['stiffness'] = [[0, round(50 / q['give'], 1)], [140, round(50 / q['give'], 1)]]
    return out


# ---- motion and forces -----------------------------------------------------------------------------------
def motion_tables(name, folder, A, openings, motor_deg, asm):
    """spring, loss, limits and proof numbers: motion.json, else the functions of params.py and calc.py, else assumptions"""
    P = sys.modules.get('params')
    as_ = json.loads((ROOT / 'config' / 'assume.json').read_text(encoding='utf-8'))[name]
    out = dict(efficiency=as_['efficiency'], drag_Nm=as_['drag_Nm'], play_mm=as_['play_mm'], stiffness=as_['stiffness_N_mm'], torque_limit=as_['torque_limit'],
               spring=as_['spring'], stops=[-as_['overtravel_mm'], 0.0], park=None, source={k: 'assume.json' for k in ('spring', 'loss', 'torque_limit', 'play', 'stiffness')}, expect={})
    mj = folder / 'motion.json'
    if name != 'iris':                                                     # its motion.json says both
        for k, v in play_and_stiffness(folder).items():
            out[k], out['source'][k.split('_')[0]] = v, 'calc.py'
    if mj.exists():
        J = json.loads(mj.read_text(encoding='utf-8'))
        col = {k: i for i, k in enumerate(J.get('curve_columns', ['motor_deg', 'opening_mm', 'opening_mm_per_rad', 'spring_N', 'tip_drop_mm']))}
        C = np.array(J['curve'], float)
        out['spring'] = [[float(r[col['opening_mm']]), float(r[col['spring_N']])] for r in C]
        out['source']['spring'] = 'motion.json'
        if J.get('loss'):
            out.update(efficiency=J['loss'].get('efficiency', out['efficiency']), drag_Nm=J['loss'].get('drag_Nm', out['drag_Nm']))
            out['source']['loss'] = 'motion.json'
        if J.get('torque_limit'):
            out['torque_limit'], out['source']['torque_limit'] = J['torque_limit'], 'motion.json'
        for k, key in (('play_mm', 'play'), ('stiffness_N_mm', 'stiffness')):
            if J.get(k) is not None:
                out[key if key == 'stiffness' else 'play_mm'], out['source'][key] = J[k], 'motion.json'
        out['park'] = J.get('park')
        if J.get('torque_limit_one_printed_finger'):                       # the controller cannot know whether all three fingers touch, so the lower limit holds
            out['torque_limit'], out['source']['torque_limit'] = J['torque_limit_one_printed_finger'], 'motion.json, limit for one finger alone'
        if J.get('speed_limit'):
            q = J['near_the_stops']
            out['speed_limit'] = dict(rpm=J['speed_limit']['plan_rpm'], near_mm=q['mm'], near_rpm=q['rpm'])
            out['open_limit'] = max(t for _, t in J['torque_limit_opening'])   # N m, the motor must not drive the hand hard against its open stop
        out['expect'] = dict(curve=[[float(r[col['motor_deg']]), float(r[col['opening_mm']]), float(r[col['opening_mm_per_rad']]), float(r[col['tip_drop_mm']])] for r in C],
                             tip_height_closed=J.get('tip_height_closed'), mass_g=J.get('mass_g'), centre_of_mass=J.get('centre_of_mass'), from_='motion.json')
        return out
    x = [0, 20, 40, 60, 80, 100, 120, 140]
    if hasattr(P, 'spring_pad'):
        out['spring'], out['source']['spring'] = [[o, float(P.spring_pad(o))] for o in x], 'params.py spring_pad()'
    if hasattr(P, 'EFF'):
        out['efficiency'], out['source']['loss'] = P.EFF, 'params.py EFF'
    if hasattr(P, 'pad_force'):
        out['expect'].update(pad_force=[[o, 1.5, float(P.pad_force(o, 1.5, 1.0) - (P.spring_pad(o) if hasattr(P, 'spring_pad') else 0))] for o in x], from_='params.py pad_force() without friction, less the springs that it contains')
    if hasattr(P, 'phi'):
        out['expect']['motor_deg'] = [[o, float(P.phi(o))] for o in x]
    if name == 'rail':
        keep = sys.argv
        try:
            sys.argv = ['calc.py']
            sys.path.insert(0, str(folder))
            calc = importlib.import_module('calc')
            sys.modules['params'] = P
            s = calc.springs()['jaw']
            out['spring'], out['source']['spring'] = [[0, s[0]], [70, s[1]], [140, s[2]]], 'calc.py springs()'
            import common as c
            out['expect'].update(pad_force=[[o, 1.5, float(c.rack_force(1.5, P.RP, 1.0))] for o in x], from_='calc.py, rack_force() without friction')
        except Exception as e:
            print('calc.py could not be used:', type(e).__name__, e)
        finally:
            sys.argv = keep
    return out


def firmware_numbers(gripper):
    """the numbers of the controller, read from the firmware as it is now. Two of them belong to the hand and stand in its table"""
    from ak45 import FIRMWARE, FIRST
    f = REPO / 'software' / 'firmware_ak' / 'lib' / 'grip_control' / 'src' / 'controller.h'
    if not f.exists():
        print('CAREFUL: no', f, ', the controller keeps the numbers in ak45.py')
        return {}
    text, out = f.read_text(encoding='utf-8'), {}
    table = (f.parent / 'gripper_tables.h').read_text(encoding='utf-8').split(f'constexpr Gripper {gripper.upper()}{{')[1].split('};')[0]
    own = dict(zip(('fingerStiffness', 'peakPerSpeed'), re.findall(r'([0-9.]+)f', table.rsplit('\n', 1)[1])))                     # the last line of the table
    for k, n in FIRMWARE.items():
        m = (n, own[n]) if n in own else re.search(rf'\b{n} = ([0-9.]+)f?[,;]', text)
        if not m:
            print(f'CAREFUL: {n} is not in controller.h any more, the controller keeps {FIRST[k]}')
            continue
        out[k] = float(m[1])
        if out[k] != FIRST[k]:
            print(f'firmware: {n} is {out[k]:g}, it was {FIRST[k]:g} in the study runs')
    return out


# ---- main ------------------------------------------------------------------------------------------------
def tidy(x, n=5):
    """round numbers for the file"""
    if isinstance(x, dict):
        return {k: tidy(v, n) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)):
        return [tidy(v, n) for v in x]
    if isinstance(x, (float, np.floating)):
        return float(f'{float(x):.{n + 1}g}')
    return x.item() if isinstance(x, np.generic) else x


def stl(path, T):
    """binary STL from n x 3 x 3"""
    T = np.asarray(T, float)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, T
    with open(path, 'wb') as f:
        f.write(b'made by dev/simulation/mujoco/from_cad.py'.ljust(80, b' ') + len(T).to_bytes(4, 'little') + rec.tobytes())


def tris(m):
    me = m.to_mesh()
    return np.array(me.vert_properties[:, :3], float)[np.array(me.tri_verts)]


def build(name, folder=None, fingers=None, quiet=False, save_as=None):
    t0, which, name = time.time(), name, save_as or name
    folder, study = pick_folder(which, folder)
    A, asm = load_asm(folder, fingers)
    T = A.T
    for c in T.CH:
        A.mesh(c[1])
    S = Shapes(A)
    m4 = lambda f: np.array(asm.matrix4(f), float)
    o0, o1 = float(T.OPENINGS[0]), float(T.OPENINGS[-1])
    F0 = {g: m4(f) for g, f in T.groups(o0).items()}
    fixed = next(iter(F0))
    try:
        M, soft = mechanism(T)
        tree, loops, how = M.tree, M.loops, 'found in table.py by cadkit/joints.py'
        motor = M.motor(getattr(T, 'ROBOT', {}).get('motor'))
    except (Exception, SystemExit) as e:                               # noqa: B902
        print('joints: the table gives none,', e, '| pivots of params.py are used')
        soft = [g for g in F0 if g.lower().startswith('spr')]
        tree, loops = from_params(T, sys.modules['params'])
        motor, how = tree[-1], 'pivots of params.py'

    # groups without a joint of their own move with their parent
    into = {fixed: fixed}
    for j in tree:
        into[j.child] = into.get(j.parent, j.parent) if j.kind == 'fixed' else j.child
    for _ in range(4):
        into = {k: into[v] for k, v in into.items()}
    items = {g: [] for g in dict.fromkeys(into.values())}
    springs = {}
    for g, part, f, _ in T.CH:
        if g in soft:
            springs.setdefault(g, []).append((part, F0[g] @ m4(f)))
        else:
            items[into[g]].append((part, F0[g] @ m4(f)))
    J = {j.child: j for j in tree if j.kind != 'fixed'}
    grid_o = np.r_[np.linspace(o0, o1, 141)[:-1], o1 - np.array([.8, .6, .4, .25, .15, .08, .04, .015, .004, 0])]      # finer at the open end, where the cam of OLGA Link runs out flat
    side, FIN = {}, getattr(T, 'ROBOT', {}).get('fingers') or ('finR', 'finL')
    FIN = dict(zip('rl' if len(FIN) == 2 else '123', FIN))              # names of the fingers here: r and l, or 1 2 3
    for s, g in FIN.items():
        q = into[g]
        while q != fixed:
            side[q] = s
            last, q = q, into[J[q].parent]
        side[s] = last                                                 # joint on the body that carries this finger
    for g in items:
        if g not in side and g not in (fixed, into[motor.child]):
            side[g] = 'r' if F0[g][0, 3] > 0 or g.endswith('R') else 'l'
    fin = {s: into[g] for s, g in FIN.items()}
    three = len(fin) == 3
    is_pad = lambda p: p == SOFT_FINGER if three else fnmatch.fnmatch(p, '*Pad*')

    # drawn springs: the two ends sit on different groups. Half the mass goes to each end, in the pictures they become a cord
    cords = []
    where = lambda o: {g: m4(f) for g, f in T.groups(o).items()}
    W0, W1 = where(o0), where(o1)
    extra = {g: [] for g in items}
    for g, L in springs.items():
        P0 = np.vstack([(f[:3, :3] @ A.mesh(p)[0].T).T + f[:3, 3] for p, f in L])
        loc = (P0 - W0[g][:3, 3]) @ np.linalg.inv(W0[g][:3, :3]).T     # points in the (stretched) frame of the spring
        ax = int(np.argmax(np.ptp(loc, axis=0)))
        ends = []
        for v in (loc[:, ax].min(), loc[:, ax].max()):
            q = loc.mean(0).copy()
            q[ax] = v
            a0, a1 = W0[g][:3, :3] @ q + W0[g][:3, 3], W1[g][:3, :3] @ q + W1[g][:3, 3]
            best = min(items, key=lambda b: np.linalg.norm(np.linalg.inv(W1[b])[:3, :3] @ (a1 - W1[b][:3, 3]) - np.linalg.inv(W0[b])[:3, :3] @ (a0 - W0[b][:3, 3])))
            ends.append((best, a0))
        w, c, I = S.mass(L)
        mid = (ends[0][1] + ends[1][1]) / 2
        for b, a in ends:
            extra[b].append((w / 2, c + (a - mid) / 2, I / 4))
        width = float(np.sort(np.ptp(P0 @ F0[g][:3, :3], axis=0))[1]) if len(P0) else 6.0
        cords.append(dict(name=g, ends=[[b, a.tolist()] for b, a in ends], colour=list(A.colour(L[0][0])), radius=max(2.0, min(7.0, width / 2)), grams=w))
        side[g] = side.get(ends[0][0]) or side.get(ends[1][0]) or 'r'

    # pads
    tip, pad = 0.0, {}
    for s, g in fin.items():
        if three:                                                          # a round upright finger: where its middle stands, and its radius
            v = np.vstack([(f[:3, :3] @ A.mesh(p)[0].T).T + f[:3, 3] for p, f in items[g] if is_pad(p)])
            lo, hi = v.min(0), v.max(0)
            pad[s] = dict(post=((lo + hi) / 2)[:2].tolist(), r=float(hi[0] - lo[0]) / 2, z=[float(lo[2]), float(hi[2])])
            tip = max(tip, float(hi[2]))
            continue
        sg = 1 if s == 'r' else -1
        hit = [np.vstack([(f[:3, :3] @ A.mesh(p)[0].T).T + f[:3, 3]]) for p, f in items[g] if fnmatch.fnmatch(p, '*Pad*')]
        v = np.vstack(hit)
        pad[s] = dict(face=float((v[:, 0] * sg).min() * sg), thick=float(np.ptp(v[:, 0])), y=[float(v[:, 1].min()), float(v[:, 1].max())], z=[float(v[:, 2].min()), float(v[:, 2].max())])
        from shapely.geometry import LineString, Polygon
        from shapely.ops import unary_union
        flat = unary_union([Polygon(np.asarray(q)[:, :2]).buffer(0) for p, f in items[g] if fnmatch.fnmatch(p, '*Pad*')
                            for q in S.solid(p).transform(f[:3]).transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)).project().to_polygons()])
        lines = []
        for y in np.linspace(pad[s]['y'][0] + 1.75, pad[s]['y'][1] - 1.75, 5):      # five upright lines, as high as the pad is there
            z = [flat.intersection(LineString([(q, 0), (q, 999)])).bounds for q in (y - 1.2, y, y + 1.2)]
            lines.append([float(y), max(q[1] for q in z) + .2, min(q[3] for q in z) - .3])
        pad[s]['lines'] = lines
        tip = max(tip, max(float(((f[:3, :3] @ A.mesh(p)[0].T).T + f[:3, 3])[:, 2].max()) for p, f in items[g]))
    seat = {s: pad[s]['z'][0] if three else float(m4(T.groups(o0)[FIN[s]])[2, 3]) for s in fin}

    # contact pieces and pictures
    d = ROOT / 'assets' / name
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.stl'):
        f.unlink()
    rng = np.random.default_rng(0)
    bodies, shapes, test, core = {}, {}, {}, None
    ways = [{g: m4(f) @ np.linalg.inv(F0[g]) for g, f in T.groups(float(o)).items() if g in items} for o in np.linspace(o0, o1, 5)]
    for g in sorted(items, key=lambda g: g != fixed):
        hidden = lambda x, g=g: np.zeros(len(x), bool) if g == fixed else np.all([core.extra(x @ w[g][:3, :3].T + w[g][:3, 3]) <= 0 for w in ways], axis=0)      # inside the body at every opening
        org = np.array(J[g].point, float) if g in J else np.zeros(3)
        w, c, I = add_mass([S.mass(items[g])] + extra[g])
        pcs = []
        finger = g in fin.values()
        pads = [(p, f) for p, f in items[g] if finger and is_pad(p)]
        hard = [(p, f) for p, f in items[g] if not (finger and is_pad(p)) and not any(fnmatch.fnmatch(p, k) for k in SKIP_CONTACT + (SKIP_ROUND if three else ()))]
        if g != into[motor.child]:                                     # the disc or pinion on the motor is always inside the body
            one = lambda L: join([(lambda m: m.simplify(.02) if m.num_tri() > 800 else m)(S.solid(p)).transform(f[:3]) for p, f in L])
            for kind, L, L2 in (('hard', hard, pads), ('pad', pads, hard)):
                if not L:
                    continue
                cad = one(L)
                zs = seat.get(side.get(g), 0)
                if kind == 'pad':
                    tol, h, close, most = (lambda x: np.full(len(x), FINE)), .25, 1.0, 5
                elif finger:
                    tol = lambda x: np.where(x[:, 2] > tip - FINE_LEN, FINE, np.where(x[:, 2] > zs, LOW, COARSE))
                    h, close, most = (.4, 2.0, 24)
                elif g == fixed:
                    tol, h, close, most = (lambda x: np.full(len(x), COARSE)), 1.0, 5.0, 20
                else:
                    tol, h, close, most = (lambda x: np.full(len(x), COARSE)), .75, 3.0, 14
                gr = Grid(cad, h, close)
                if g == fixed:
                    core = gr
                base = tol
                tol = lambda x: np.where(hidden(x), 12.0, base(x))
                pad_grid = Grid(one(L2), .25, 1.0) if finger and L2 else None
                for goal in (.95, .8, .65, .5):                        # measured again when finished. Too big: once more, with a tighter goal and more pieces
                    raw = [convex(p['m'], (.08 if finger else .3) * goal / .95) for p in split(cad, gr, tol, most if goal > .9 else most + 8, goal=goal)]
                    keep, all_ = [], None                              # pieces that stay inside others are left out
                    for m in sorted(raw, key=lambda m: -m.volume()):
                        if all_ is None or (m - all_).volume() > max(1.0, .002 * m.volume()):
                            keep.append(m)
                            all_ = m if all_ is None else all_ + m
                    res = proof(cad, keep, gr, tip if finger else 1e9, rng, hidden, pad_grid)
                    if res.get('near_tip', {}).get('extra_max_mm', 0) <= FINE_OK and res.get('rest', {}).get('extra_max_mm', 0) <= COARSE:
                        break
                test[f'{g}{" pad" if kind == "pad" else ""}'] = res
                shapes[g, kind] = cad, keep
                for i, m in enumerate(keep):
                    z = m.bounding_box()[5]
                    cls = 'pad' if kind == 'pad' else ('finger' if finger and z > zs + 6 else 'knuckle' if finger else 'link' if g != fixed else 'body')
                    fn = f'c_{g}_{kind}_{i}.stl'
                    stl(d / fn, tris(m) - org)
                    pcs.append(dict(file=fn, cls=cls))
        vis = []
        col = {}
        for part, f in items[g]:
            mat = T.PARTS[part].get('mat', '')
            col.setdefault((tuple(round(float(q), 3) for q in A.colour(part)), 'metal' if mat in ('steel', 'stainless', '6061', 'brass') else 'soft' if mat in ('tpu', 'peba') else 'plastic'), []).append((part, f))
        for i, ((rgb, look), L) in enumerate(sorted(col.items())):
            for tol in (.03, .06, .1, .2, .3, .5, .8, 1.2, 2.0):
                X = []
                for p, f in L:
                    m = S.solid(p)
                    q = m.simplify(tol) if tol > .03 else m
                    if q.is_empty() or q.volume() < .5 * m.volume():
                        q = m.hull()
                    X.append(tris(q.transform(f[:3])))
                if sum(map(len, X)) <= MAX_TRI:
                    break
            fn = f'v_{g}_{i}.stl'
            stl(d / fn, np.concatenate(X) - org)
            vis.append(dict(file=fn, rgb=list(rgb), look=look))
        bodies[g] = dict(parent=into[J[g].parent] if g in J else None, side=side.get(g, ''), origin=org, mass_g=w, com=c, inertia=[I[0, 0], I[1, 1], I[2, 2], I[0, 1], I[0, 2], I[1, 2]],
                         joint=dict(kind=J[g].kind, axis=list(J[g].axis), curve=[J[g].value(float(o)) for o in grid_o]) if g in J else None, visual=vis, contact=pcs)

    # tip height and pad distance over the opening
    fr = lambda o: {g: m4(f) for g, f in T.groups(float(o)).items()}
    rise, gap = [], []
    f0 = fr(o0)
    for o in grid_o:
        q = fr(o)
        if three:                                                          # the round part that touches all three fingers
            at = [(q[g] @ np.linalg.inv(f0[g]) @ np.array([*pad[s]['post'], 0, 1]))[:2] for s, g in FIN.items()]
            rise.append(0.0)
            gap.append(float(2 * (np.mean([math.hypot(*x) for x in at]) - pad['1']['r'])))
            continue
        rise.append(float(q[FIN['r']][2, 3] - f0[FIN['r']][2, 3]))
        gap.append(float((q[FIN['r']][0, 3] - f0[FIN['r']][0, 3]) - (q[FIN['l']][0, 3] - f0[FIN['l']][0, 3])) + pad['r']['face'] - pad['l']['face'])
    mg = into[motor.child]
    deg = np.array(bodies[mg]['joint']['curve'])
    if deg[-1] < 0:                                                    # motor angle grows when the hand opens
        bodies[mg]['joint']['axis'] = [-q for q in bodies[mg]['joint']['axis']]
        bodies[mg]['joint']['curve'] = (-deg).tolist()
    ax, I = np.array(bodies[mg]['joint']['axis']), bodies[mg]['inertia']
    r = np.cross(np.array(bodies[mg]['com']) - bodies[mg]['origin'], ax)
    bodies[mg]['about_axis'] = (float(ax @ np.array([[I[0], I[3], I[4]], [I[3], I[1], I[5]], [I[4], I[5], I[2]]]) @ ax) + bodies[mg]['mass_g'] * float(r @ r)) * 1e-9      # kg m2
    mt = motion_tables(which, folder, A, grid_o, deg, asm)
    W, cm, _ = add_mass([(b['mass_g'], np.array(b['com']), np.zeros((3, 3))) for b in bodies.values()])
    P = sys.modules.get('params')
    src = hashlib.sha1()
    for f in sorted([*folder.glob('*.py'), *folder.glob('*.json'), *(MECH / 'common').glob('*.py')]):
        src.update(f.name.encode() + f.read_bytes().replace(b'\r\n', b'\n'))
    out = dict(
        _about='Written by from_cad.py, do not edit by hand. mm, g, g mm2, N, N m, degrees, in the frame of the robot flange with the hand closed. Everything is calculated, nothing was measured.',
        gripper=which, name=name, title=json.loads((folder / 'motion.json').read_text(encoding='utf-8')).get('name', T.NAME) if (folder / 'motion.json').exists() else re.sub('--+', '-', T.NAME), folder=folder.relative_to(REPO).as_posix() if folder.is_relative_to(REPO) else str(folder), study=study,
        status='study version, not the final design' if study else f"design in {folder.relative_to(REPO).as_posix()} as it was on {time.strftime('%Y-%m-%d %H:%M')}", fingers=fingers or 'fingers', source_sha1=src.hexdigest()[:12], joints_from=how,
        fixed=fixed, motor=mg, drive_joint={s: side[s] for s in fin}, finger={s: fin[s] for s in fin}, bodies=bodies,
        loops=[dict(a=into[l.child], b=into[l.parent], point=list(l.point)) for l in loops if l.kind == 'turn'],
        cords=cords, pad=pad, tip_z=tip, seat_z=next(iter(seat.values())), opening=grid_o, rise=rise, gap=gap, motion=mt, mass_g=W, com=cm, cad_mass_g=A.mass(o0)['TOTAL'][0], cad_com=list(A.mass(o0)['TOTAL'][1]),
        controller=firmware_numbers(name),
        contact_check=dict(allowed_mm=dict(near_tip=FINE, finger=LOW, rest=COARSE), groups=test), hull_only=sorted(S.hulls),
        size=dict(closed=None, open=None))
    out['size'] = {k: size_at(T, A, m4, o) for k, o in (('closed', o0), ('open', o1))}
    (ROOT / 'config' / f'{name}.json').write_text(json.dumps(tidy(out), indent=1), encoding='utf-8')
    picture(name, shapes, bodies, fin, tip, test, out)
    if not quiet:
        report(out, time.time() - t0)
    return out


def size_at(T, A, m4, o):
    """outer size of the whole hand (mm): x, y, z limits"""
    G = {g: m4(f) for g, f in T.groups(float(o)).items()}
    V = []
    for g, p, f, _ in T.CH:
        F = G[g] @ m4(f)
        v = A.mesh(p)[0]
        V.append(np.array([(v @ F[:3, :3].T + F[:3, 3]).min(0), (v @ F[:3, :3].T + F[:3, 3]).max(0)]))
    V = np.array(V)
    return dict(min=V[:, 0].min(0).tolist(), max=V[:, 1].max(0).tolist())


def picture(name, shapes, bodies, fin, tip, test, out):
    """outline of the CAD against the outline of the contact pieces, front and side view"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 7.2), gridspec_kw=dict(width_ratios=[2.2, 1, 1]))

    def outline(m, view):
        R = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], float) if view == 'front' else np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)
        return [np.asarray(p)[:, :2] for p in m.transform(R).project().to_polygons()]
    g = next(iter(fin.values()))
    near = (tip - 45, tip + 2)
    who = 'One fingertip' if len(fin) == 3 else 'Right fingertip'
    V = np.vstack([np.array(m.to_mesh().vert_properties[:, :3]) for m in shapes[g, 'pad'][1]])
    lim = ((-2, 26), (-18, 18)) if len(fin) == 2 else tuple((V[:, k].min() - 9, V[:, k].max() + 9) for k in (0, 1))
    for a, view, which, zs in ((ax[0], 'front', list(shapes), None), (ax[1], 'front', [k for k in shapes if k[0] == g], near), (ax[2], 'side', [k for k in shapes if k[0] == g], near)):
        for k in which:
            cad, keep = shapes[k]
            c = '#257de0' if k[1] == 'pad' else '#f47230'
            for m in keep:
                for p in outline(m, view):
                    a.fill(p[:, 0], p[:, 1], fc=c, ec=c, alpha=.15, lw=0)
                    a.plot(*np.vstack([p, p[:1]]).T, color=c, lw=.8)
            for p in outline(cad, view):
                a.plot(*np.vstack([p, p[:1]]).T, color='#191919', lw=1.1)
        a.set_aspect('equal')
        a.grid(alpha=.25)
        if zs:
            a.set_ylim(*zs)
    ax[0].set(title=f'{out["title"]}, outline from the front, closed', xlabel='x, mm', ylabel='height above the robot flange, mm')
    ax[1].set(title=f'{who} from the front', xlabel='x, mm')
    ax[1].set_xlim(*lim[0])
    ax[2].set(title=f'{who} from the side', xlabel='y, mm')
    ax[2].set_xlim(*lim[1])
    n = sum(len(b['contact']) for b in bodies.values())
    fig.text(.01, .01, f'Black: CAD. Orange and blue: the {n} convex contact pieces of the simulation. Allowed extra size 0.5 mm near the tip, 1 mm on the finger, 2 mm elsewhere.', fontsize=9)
    fig.tight_layout(rect=(0, .03, 1, 1))
    p = ROOT / ('results_quick' if name.endswith('_quick') else 'results') / name / 'contact_shapes.png'
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(p, dpi=110)
    plt.close(fig)


def report(o, sec):
    print(f"\n{o['title']} from {o['folder']} | {o['status']} | fingers: {o['fingers']} | joints {o['joints_from']}")
    print(f"mass {o['mass_g']:.0f} g (CAD kit {o['cad_mass_g']:.0f}), centre {np.round(o['com'], 1)} (CAD kit {np.round(o['cad_com'], 1)}), tip {o['tip_z']:.1f} mm")
    for g, b in o['bodies'].items():
        j = b['joint']
        print(f"  {g:7s} {b['mass_g']:7.1f} g  parent {str(b['parent']):7s} {'%s %.1f to %.1f' % (j['kind'], j['curve'][0], j['curve'][-1]) if j else 'fixed':26s} pieces {len(b['contact']):2d}  pictures {len(b['visual'])}")
    print('  motor', o['motor'], '| side joints', o['drive_joint'], '| loops', [(l['a'], l['b'], np.round(l['point'], 2).tolist()) for l in o['loops']], '| springs', [(c['name'], [e[0] for e in c['ends']]) for c in o['cords']])
    print('  springs N on each finger', [[round(a), round(b, 1)] for a, b in o['motion']['spring']][:: max(1, len(o['motion']['spring']) // 8)], '| sources', o['motion']['source'])
    print('  contact pieces against the CAD (mm):')
    for g, t in o['contact_check']['groups'].items():
        print('   ', g.ljust(10), {k: v for k, v in t.items()})
    print(f'  {sec:.0f} s')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('gripper', choices=('link', 'rail', 'iris'))
    a.add_argument('--folder')
    a.add_argument('--fingers', help='file in mechanical/common that replaces fingers.py, for example fingers_v2')
    a.add_argument('--save-as', help='another name for the files, to keep two versions side by side')
    a = a.parse_args()
    build(a.gripper, a.folder, a.fingers, save_as=a.save_as)
