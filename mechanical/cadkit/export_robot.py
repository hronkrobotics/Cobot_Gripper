"""Writes robot models of a gripper from its table: MuJoCo (MJCF), URDF for ROS 2 and URDF for other programs.

    python export_robot.py rail               writes dev/simulation/robots/rail/ and runs the tests
    python export_robot.py rail notest        models only, no tests
    python export_robot.py D:/x/mytable out=D:/y      any folder with a table.py, the models go to D:/y/mytable, the test results to D:/y/results

Files in dev/simulation/robots/<gripper>/
    <gripper>.xml           MuJoCo model, one motor, everything else follows
    <gripper>.urdf          mesh paths relative to the file
    <gripper>_ros.urdf      the same with package://cobot_gripper_robots/... paths
    <gripper>.json          masses, forces, limits, frames, names. Read by dev/simulation/robots/gripper_sim.py
    <gripper>_curves.csv    every joint value, spring force and tip height over the opening
    meshes/                 STL in mm: v_* to look at (one per group and colour), c_* convex pieces for contact. Coarse on purpose, see MESHES. Groups with equal shapes share their files

Everything is calculated, nothing was measured. Masses are volume x density of asm.py, or the given grams.

Optional field in table.py, every key is optional too:
    ROBOT = dict(motor='pinion',                        group that the motor turns
                 fingers=('finR', 'finL'),              groups with the pads, the +x one first. Three or more: round fingers that stand in a circle, like OLGA Iris
                 spring=((0, 25), (70, 36), (140, 48)), closing spring: (opening mm, N on every finger). This is the default, () = no spring
                 camera=(origin, x, y, z),              lens frame at the flange: z looks forward, x right, y down in the picture. Else the part cam_*
                 tip=62.0,                              finger length above its seat when the table has no finger parts
                 motor_data=dict(hold=2.43, ...))       other motor, see MOTOR below
"""
import csv
import fnmatch
import json
import math
import os
import re
import shutil
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import joints as jt                                                    # noqa: E402
from asm import Asm, RHO                                               # noqa: E402
from frames import inverse, matrix4, mul                               # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'dev', 'simulation', 'robots')
PACKAGE = 'cobot_gripper_robots'
CREDIT = 'Design: Haroon Khalid. Written by mechanical/cadkit/export_robot.py, do not edit by hand.'
# AK45-10 V3.0 KV75, numbers of mechanical/common/hand_calc.py (maker page and calculation). Torque in N m at the output, kt_out in V s/rad.
# hold: for ever from 0.6 A at 24 V, the 10 % loss of the motor's own gearbox is already taken off. efficiency: what rack, pins and bearings behind the motor leave (guess of the study)
# brake: what the board does with a motor that has lost its power (electrical/olga_board/docs/BRAKE.md). Its switch Q1 begins to conduct at 2 to 4 V, here 3, and the diodes of the motor driver take 1.4 V. Then 3 ohm:
# 2.2 of the motor, and the rest for Q1, which opens only as far as the current needs. The full model of this curve is in dev/tests/expected_calc.py, test_robot.py compares the times with it
MOTOR = dict(name='AK45-10 V3.0 KV75', hold=2.43, rated=2.5, peak=7.0, inertia=157.33e-7 * 100, friction=0.1, noload_rpm=150.0, kt_out=10 / (75 * 2 * math.pi / 60),
             brake_ohm=3.0, brake_volt=4.4, efficiency=0.95, kp=150.0)
SPRING = ((0, 25.0), (70, 36.0), (140, 48.0))
DRAG = 1.5                                                             # N, every sliding group on its rail. The .1 kg armature of class slide only makes the ties stiffer, next to the rotor (about 10 kg at a jaw) it is nothing
PAD_MU, PAD_SPIN = 0.35, 0.0053                                        # friction rubber on part 0.3 to 0.4, arm of the contact patch against spinning in m
CAMERA = dict(rail=(66.0, 63.1, 30.0), link=(66.0, 63.1, 24.0))         # lens y, z in mm and tilt in degrees when the table has no camera: the bracket of common/olga_camera.py with the 62 mm finger. It does not fit on OLGA Iris, whose body is wider in front
STOP = 0.5                                                             # mm of opening that the rubber end stops give at both ends
MAX_TRI = 5800                                                         # 50 bytes each, so under 300 kB
MESHES = 1.9e6                                                         # bytes, all mesh files of a hand together. They are in the repository, so everybody who clones it loads them
TOL = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.65, 0.8, 1.2, 2.0, 3.0)       # mm that a mesh to look at may differ from the part. The first one that fits into MESHES is taken
ROUGH = 4                                                              # bought parts (motor, bearings, springs, screws) are mostly inside: they may differ this many times more
MM = 1e-3


def poly(c, u):
    return (((c[3] * u + c[2]) * u + c[1]) * u + c[0]) * u


FITS = []                                                              # curves that were fitted already: (wanted, polynomials)


def run_in_a_row(p, u):
    """(end value, slope of every curve on the way)"""
    flat = []
    for k in range(0, len(p), 4):
        c = p[k:k + 4]
        flat.append(((4 * c[3] * u + 3 * c[2]) * u + 2 * c[1]) * u + c[0])
        u = poly(c, u)
    return u, flat


def scaled(p, sx, sy):
    """polynomials for real units: the first one takes the motor angle, the last one gives the joint value"""
    C = [np.array(p[k:k + 4], float) for k in range(0, len(p), 4)]
    C[0] = C[0] / sx ** np.arange(1, 5)
    C[-1] = C[-1] * sy
    return C


def curves_in_a_row(x, y, unit):
    """polynomials of 4th degree without a constant, one after the other, so that y = c3(c2(c1(x))): (list, largest error in mm or degrees, largest error of the slope in %).
    One is enough for smooth drives, a cam with a dwell needs three. The values between them run from 0 to about 1 rad"""
    from scipy.interpolate import PchipInterpolator
    from scipy.optimize import least_squares
    sx, sy = x[np.abs(x).argmax()], y[np.abs(y).argmax()]
    o = np.argsort(x / sx)
    X = np.linspace(0, 1, 600)
    Y = PchipInterpolator((x / sx)[o], (y / sy)[o])(X)
    D = np.gradient(Y, X)
    live = D > 0.35 * np.abs(D).max()                                  # where the motor really pushes, not in the dwell
    for Y0, P0 in FITS:                                                # left and right, tube and post move alike
        if np.abs(Y0 - Y).max() < 1e-6:
            return scaled(P0, sx, sy), np.abs(run_in_a_row(P0, X)[0] - Y).max() * abs(sy) * unit, np.abs(np.gradient(run_in_a_row(P0, X)[0], X)[live] / D[live] - 1).max() * 100

    def miss(p):
        q, flat = run_in_a_row(p, X)
        w = [np.maximum(0, .3 - s) * 3 for s in flat[:-1]]             # every curve before the last one has to rise steadily, else the ties work against each other
        return np.concatenate([(q - Y) * 40, np.gradient(q, X) - D, *w])
    one = np.linalg.lstsq(np.stack([X ** n for n in range(1, 5)], 1), Y, rcond=None)[0]
    best = None
    for n in (1, 2, 3):
        rng = np.random.default_rng(3)
        found = [one] if n == 1 else []
        for _ in range(0 if n == 1 else 8):
            p0 = np.concatenate([np.array([1.0, 0, 0, 0])] * (n - 1) + [one]) + rng.normal(0, .15, 4 * n)
            with np.errstate(all='ignore'):
                try:
                    s = least_squares(miss, p0, max_nfev=400)
                except ValueError:
                    continue
            if n == 1 or min(f.min() for f in run_in_a_row(s.x, X)[1][:-1]) > .15:
                found.append(s.x)
        for p in found:
            q = run_in_a_row(p, X)[0]
            e, f = np.abs(q - Y).max() * abs(sy) * unit, np.abs(np.gradient(q, X)[live] / D[live] - 1).max() * 100
            if best is None or e + .02 * f < best[1] + .02 * best[2]:
                best = p, e, f
        if best[1] < 0.05 and best[2] < 1.0:
            break
    p, e, f = best
    FITS.append((Y, p))
    return scaled(p, sx, sy), e, f


def num(*a):
    out = []
    for x in a:
        out += [f'{float(v) + 0.0:.9g}' if abs(float(v)) > 1e-12 else '0' for v in np.ravel(x)]
    return ' '.join(out)


def safe(n):
    return re.sub(r'\W+', '_', n).strip('_')


def quat(R):
    """rotation matrix to (w, x, y, z)"""
    K = np.array([[R[0, 0] - R[1, 1] - R[2, 2], 0, 0, 0], [R[0, 1] + R[1, 0], R[1, 1] - R[0, 0] - R[2, 2], 0, 0],
                  [R[0, 2] + R[2, 0], R[1, 2] + R[2, 1], R[2, 2] - R[0, 0] - R[1, 1], 0],
                  [R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1], np.trace(R)]]) / 3
    w, v = np.linalg.eigh(K)
    q = v[[3, 0, 1, 2], np.argmax(w)]
    return q if q[0] >= 0 else -q


def rpy(R):
    """roll, pitch, yaw as URDF wants them"""
    p = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    if abs(R[2, 0]) > 1 - 1e-12:
        return 0.0, p, math.atan2(-R[0, 1], R[1, 1])
    return math.atan2(R[2, 1], R[2, 2]), p, math.atan2(R[1, 0], R[0, 0])


def m4(f):
    return np.array(matrix4(f), float)


def stl(path, tri):
    """binary STL, tri: n x 3 x 3 in mm"""
    tri = np.asarray(tri, float)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(tri), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, tri
    with open(path, 'wb') as f:
        f.write(b'cobot gripper, mm'.ljust(80, b' ') + len(tri).to_bytes(4, 'little') + rec.tobytes())


class Robot:
    def __init__(self, name):
        try:
            self.A = Asm(name)
        except ModuleNotFoundError as e:
            if e.name != 'table':
                raise
            sys.exit(f'no table.py for "{name}" in the folder mechanical')
        self.T = self.A.T
        self.name = os.path.basename(os.path.normpath(self.A.dir))
        title = self.T.NAME if self.T.NAME != self.name else getattr(self.T, 'DOC', self.name)
        self.title = re.sub('--+', '-', title)                         # -- is not allowed in an XML comment
        self.cfg = dict(getattr(self.T, 'ROBOT', {}))
        for what, got, may in (('ROBOT', self.cfg, ('motor', 'fingers', 'spring', 'camera', 'tip', 'motor_data')), ('ROBOT motor_data', self.cfg.get('motor_data', {}), MOTOR)):
            if set(got) - set(may):
                raise SystemExit(f'{what}: unknown field {sorted(set(got) - set(may))}, there are {sorted(may)}')
        self.M = jt.Mechanism(self.T)
        self.err = self.M.check()
        self.F0 = {g: m4(f) for g, f in self.M.F0.items()}
        self.fixed = self.M.fixed
        self.motor = dict(MOTOR, **self.cfg.get('motor_data', {}))
        self.notes = []
        self.joint_of = {j.child: j for j in self.M.tree}
        self.moving = [j for j in self.M.tree if j.kind != 'fixed']
        self.drive = self.M.motor(self.cfg.get('motor'))
        if min(np.diff(self.drive.grid) * np.sign(self.drive.grid[-1] or 1)) <= 0:
            raise SystemExit(f'the motor joint {self.drive.name} stops or turns back during the travel. Name the right group in ROBOT motor')
        self.body = {g: 'grip_base' if g == self.fixed else safe(g) for g in self.M.names}
        if len(set(self.body.values())) < len(self.body):
            raise SystemExit(f'two groups get the same name in the models: {self.body}')
        self.jname = {j.child: safe(j.child) + '_joint' for j in self.moving}
        for g in self.M.stretched:
            self.notes.append(f'group {g} is a stretched spring: the models show it at its first length, it sits still on {self.joint_of[g].parent}')
        long = {g: np.diag([*(jt.norm(q) for q in f[1:]), 1.0]) for g, f in self.T.groups(self.M.lo).items()}        # 1 1 1 1 unless a stretched group starts stretched
        self.items = {g: [] for g in self.M.names}                     # group: [(part, 4 x 4 in the group)]
        for g, part, f, _ in self.T.CH:
            if g not in self.items:
                raise SystemExit(f'table: part {part} sits in group {g}, but groups(o) does not give that group')
            self.items[g].append((part, long[g] @ m4(f)))
        self._fingers()
        e = np.array([.01, .03, .06, .1, .15, .2, .3, .4, .5, .6, .7, .8, .9]) * (self.M.hi - self.M.lo) / 140      # closer at both ends, a cam may turn a lot there
        self.o = np.unique(np.concatenate([np.linspace(self.M.lo, self.M.hi, 141), self.M.lo + e, self.M.hi - e]).round(6))
        self.q = {j.child: np.array([j.value(o) for o in self.o]) for j in self.moving}       # mm or degrees
        self._forces()

    # ---- fingers, tool point, camera
    def _fingers(self):
        N, pick = self.M.names, self.cfg.get('fingers')
        if not pick:
            pick = next(((a, b) for a, b in (('finR', 'finL'), ('Finger R', 'Finger L'), ('jawR', 'jawL')) if a in N and b in N), None)
        elif any(p not in N for p in pick):
            raise SystemExit(f'ROBOT fingers {pick}: groups are {N}')
        self.fingers, self.pad, self.standin = pick, {}, False
        self.round = bool(pick) and len(pick) > 2
        self.tip = None
        if not pick:
            self.notes.append('no finger groups (finR, finL) in the table: model without pads and without grip tests')
            return
        if self.round:
            return self._round_fingers()
        rid = lambda g: [q for q in N if q == g or (q in self.joint_of and self.joint_of[q].kind == 'fixed' and self.joint_of[q].parent == g)]
        for k, g in enumerate(pick):
            s, box = 1 - 2 * k, None
            for pat in ('*Pad*', 'Soft Finger*', '*Finger*'):          # the pad, else the whole finger
                hit = [(q, p, f) for q in rid(g) for p, f in self.items[q] if fnmatch.fnmatch(p, pat) and not fnmatch.fnmatch(p, '*Shell*')]
                if hit:
                    v = np.vstack([self._in(self.F0[q] @ f, self.A.mesh(p)[0]) for q, p, f in hit])
                    lo, hi = v.min(0), v.max(0)
                    box = [s * (lo[0] if s > 0 else hi[0]), lo[1], hi[1], lo[2], hi[2]]
                    break
            F = self.F0[g]
            if box is None:
                self.standin = True
                L = float(self.cfg.get('tip', 62.0))
                box = [s * F[0, 3], F[1, 3] - 13.25, F[1, 3] + 13.25, F[2, 3] + 0.4, F[2, 3] + L]
            x, y0, y1, z0, z1 = box
            # pad box in the world of the first opening: 3 mm thick rubber behind the pad face
            self.pad[g] = dict(side='rl'[k], sign=s, lo=np.array([min(s * x, s * (x + 3)), y0, z0]), hi=np.array([max(s * x, s * (x + 3)), y1, z1]), face=s * x)
        if self.standin:
            self.notes.append('the table has no finger parts: thin boxes without mass stand in for the fingers')
        p = self.pad[pick[0]]
        self.tip = p['hi'][2]
        self.pad_mid = (p['lo'][2] + p['hi'][2]) / 2
        gap = self.pad[pick[0]]['face'] - self.pad[pick[1]]['face']
        if abs(gap - self.M.lo) > 0.1:
            self.notes.append(f'pads are {gap:.2f} mm apart at opening {self.M.lo:g} in the table')

    def _round_fingers(self):
        """upright round fingers that stand in a circle: middle, radius and half height from the part with Finger in its name, in the frame of its group"""
        from scipy.spatial import ConvexHull
        for k, g in enumerate(self.fingers):
            v = [self._in(f, self.A.mesh(p)[0]) for p, f in self.items[g] if fnmatch.fnmatch(p, '*Finger*')]
            if not v:
                raise SystemExit(f'group {g} has no part with Finger in its name')
            v = np.vstack(v)
            out = v[ConvexHull(v[:, :2]).vertices, :2]                 # corners of the outline, they lie on the circle
            x, y, q = np.linalg.lstsq(np.column_stack([2 * out, np.ones(len(out))]), (out ** 2).sum(1), rcond=None)[0].round(6)
            lo, hi = v[:, 2].min(), v[:, 2].max()
            self.pad[g] = dict(side=str(k + 1), at=np.array([x, y, (lo + hi) / 2]), r=round(math.sqrt(q + x * x + y * y), 3), h=(hi - lo) / 2)
        p = self.pad[self.fingers[0]]
        self.pad_mid = self._in(self.F0[self.fingers[0]], p['at'][None])[0, 2]
        self.tip = self.pad_mid + p['h']
        gap = 2 * (self.from_middle(self.fingers[0], self.M.lo) - p['r'])
        if abs(gap - self.M.lo) > 0.1:
            self.notes.append(f'a round part of {gap:.2f} mm fits between the fingers at opening {self.M.lo:g} in the table')

    def from_middle(self, g, o):
        """distance of a round finger from the middle of the hand"""
        return float(np.hypot(*(m4(self.M.frames(o)[g]) @ np.array([*self.pad[g]['at'], 1.0]))[:2]))

    @staticmethod
    def _in(f, v):
        return v @ f[:3, :3].T + f[:3, 3]

    def camera(self):
        """4 x 4 of the lens at the flange and True when it comes from the table. None: no camera"""
        if self.cfg.get('camera'):
            return m4(self.cfg['camera']), True
        for part, f in self.items[self.fixed]:                         # camera board of common/camera.py: lens along +Z, plug at +Y, eye 18.6 in front of the rear face
            if fnmatch.fnmatch(part, 'cam_*'):
                return self.F0[self.fixed] @ f @ np.array([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 18.6], [0, 0, 0, 1.0]]), True
        if self.round:
            return None, False
        y, z, a = CAMERA['link' if 'link' in self.name.lower() else 'rail']
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return np.array([[-1, 0, 0, 0], [0, -c, -s, y], [0, -s, c, z], [0, 0, 0, 1.0]]), False

    # ---- forces over the travel
    def finger_x(self, g, o):
        """way of a finger since the first opening, outward positive. Along x, or away from the middle for round fingers"""
        if self.round:
            return self.from_middle(g, o) - self.from_middle(g, self.M.lo)
        return self.pad[g]['sign'] * (self.M.frames(o)[g][0][0] - self.F0[g][0, 3])

    def _forces(self):
        """all from virtual work: speed of the pads against speed of the joints"""
        si = lambda j, v: v * MM if j.kind == 'slide' else np.radians(v)
        self.qsi = {j.child: si(j, self.q[j.child]) for j in self.moving}
        self.springs = []
        if not self.fingers:
            return
        way = {g: np.array([self.finger_x(g, o) for o in self.o]) * MM for g in self.fingers}
        d = lambda y: np.gradient(y, self.o, edge_order=2)
        self.lever = d(way[self.fingers[0]] + way[self.fingers[1]]) / d(self.qsi[self.drive.child])     # m of opening per rad of the motor. Three fingers: the opening is the diameter, twice the way of one
        S = np.array(self.cfg.get('spring', SPRING) or ((0, 0),), float)
        if S.ndim != 2 or S.shape[1] != 2 or S.min() < 0 or np.any(np.diff(S[:, 0]) <= 0):
            raise SystemExit(f'ROBOT spring must be a list of (opening in mm, N on every finger) with rising openings, not {self.cfg["spring"]}')
        if 'spring' not in self.cfg:
            self.notes.append('spring force is the default of the design rules (25 N closed, 48 N open on every finger), not a spring from the table')
        self.spring = np.interp(self.o, S[:, 0], S[:, 1])
        if self.round:                                                 # a torsion spring: its torque is a straight line over the angle of the arm, the force at the finger is not
            j = self.joint_of[self.fingers[0]]
            a = d(way[self.fingers[0]]) / d(self.qsi[j.child])         # m from the pivot to the line of the force
            at = np.interp(S[:, 0], self.o, self.qsi[j.child]), S[:, 1] * np.interp(S[:, 0], self.o, a)
            line = np.polyfit(*at, 1)
            self.spring = np.polyval(line, self.qsi[j.child]) / a
            e = np.abs(np.polyval(line, at[0]) / at[1] - 1).max() * 100
            if e > 2:
                self.notes.append(f'the forces of the spring in the table are up to {e:.0f} % off a straight line of torque over the angle')
        for g in self.fingers if self.spring.any() else ():                                         # one straight spring on the joint that holds each finger on the fixed group
            j = self.joint_of[g]
            while j.parent != self.fixed:
                j = self.joint_of[j.parent]
            if j.kind == 'fixed':
                raise SystemExit(f'finger group {g} does not move')
            q, t = self.qsi[j.child], self.spring * d(way[g]) / d(self.qsi[j.child])
            k = max(np.polyfit(q, t, 1)[0], 1e-3 * np.abs(t).mean())   # MuJoCo has no springs that get weaker: those become a constant force
            c = np.mean(t - k * q)
            e = np.abs(k * q + c - t).max() / np.abs(t).max() * 100
            self.springs.append(dict(joint=j, k=k, ref=-c / k, error=e))
            if e > 5:
                self.notes.append(f'closing spring on {j.name}: the straight line in the model is up to {e:.0f} % off the wanted force')

    # ---- masses
    def _inertia(self, part):
        """grams, centre (mm), inertia at the centre (g mm2) in the part frame, even density"""
        import trimesh
        if part not in self._mem:
            v, t = self.A.mesh(part)
            p = trimesh.triangles.mass_properties(v[t], density=1.0)
            if not p.volume > 0 or abs(p.volume / self.A.vol[part] - 1) > 0.03:
                self.notes.append(f'{part}: mesh is not closed, inertia of its outer hull is used')
                h = trimesh.convex.convex_hull(v)
                p = trimesh.triangles.mass_properties(h.triangles, density=1.0)
            g = self.A.grams(part)
            self._mem[part] = g, np.array(p.center_mass), np.array(p.inertia) * g / p.volume
        return self._mem[part]
    _mem = {}

    def mass(self, g):
        """kg, centre (m), inertia at the centre (kg m2) of a group, axes of the group frame"""
        P = []
        for part, f in self.items[g]:
            w, c, J = self._inertia(part)
            R = f[:3, :3]
            P.append((w, R @ c + f[:3, 3], R @ J @ R.T))
        W = sum(p[0] for p in P)
        if W <= 0:
            self.notes.append(f'group {g} has no parts: 1 g is used')
            return 1e-3, np.zeros(3), np.eye(3) * 1e-7
        c = sum(p[0] * p[1] for p in P) / W
        J = np.zeros((3, 3))
        for w, q, i in P:
            r = q - c
            J += i + w * (r @ r * np.eye(3) - np.outer(r, r))
        return W * 1e-3, c * MM, J * 1e-9

    # ---- meshes
    def put(self, folder, name, tri):
        """writes a mesh file and returns its name, or the name of an equal one: the three arms of OLGA Iris share theirs"""
        tri = np.asarray(tri, float).round(4) + 0.0
        key = name[0], tri.tobytes()
        if key not in self.files:
            stl(os.path.join(folder, name), tri)
            self.files[key] = name
        return self.files[key]

    def joined(self, L, k):
        """triangles of these parts [(part, frame)] with TOL[k], or with a later one when a file would get too big"""
        for tol in TOL[k:]:
            tris = []
            for part, f in L:
                v, t = self.light(part, tol * (ROUGH if self.T.PARTS[part].get('kind') == 'bought' else 1))
                tris.append(self._in(f, v)[t])
            if sum(map(len, tris)) <= MAX_TRI:
                return np.concatenate(tris)
        for k in np.argsort([-len(t) for t in tris]):                  # still too many: the worst parts as their hull, then drop the smallest
            if sum(map(len, tris)) > MAX_TRI:
                me = self.solid(L[k][0]).hull().simplify(0.5).to_mesh()
                tris[k] = self._in(L[k][1], np.array(me.vert_properties[:, :3], float))[np.array(me.tri_verts)]
        tris.sort(key=lambda t: -np.ptp(t.reshape(-1, 3), axis=0).prod())
        while sum(map(len, tris)) > MAX_TRI and len(tris) > 1:
            tris.pop()
        return np.concatenate(tris)

    def visuals(self, folder):
        """{group: [(file, colour)]}, one light mesh per group and colour. Together with the files that are in the folder already they stay below MESHES"""
        L = {}
        for g in self.M.names:
            for part, f in self.items[g]:
                L.setdefault((g, tuple(round(float(q), 2) for q in self.A.colour(part))), []).append((part, f))
        room = MESHES - sum(os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder))
        for k, self.tol in enumerate(TOL):
            shape = {q: self.joined(l, k) for q, l in L.items()}
            if sum(84 + 50 * n for n in {(t.round(4) + 0.0).tobytes(): len(t) for t in shape.values()}.values()) <= room:
                break
        out = {g: [] for g in self.M.names}
        for g, c in sorted(shape):
            out[g].append((self.put(folder, f'v_{self.body[g]}_{len(out[g])}.stl', shape[g, c]), c))
        size = [os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder)]
        self.biggest, self.all_meshes = max(size), sum(size)
        return out

    def solid(self, part):
        import manifold3d as m3
        if part not in self._solids:
            v, t = self.A.mesh(part)
            m = self.A.closed(v, t)
            self._solids[part] = m if m is not None else m3.Manifold.hull_points(v.astype(np.float32))
        return self._solids[part]
    _solids = {}

    def light(self, part, tol):
        """(vertices, triangles) of a part with fewer triangles, tol = allowed difference in mm"""
        if (part, tol) not in self._light:
            m = self.solid(part)
            s, lost = m.simplify(tol) if tol > 0.05 else m, lambda s, m: s.is_empty() or s.volume() < 0.5 * m.volume()
            if lost(s, m):
                h = m.hull()                                           # a coil spring becomes a rod
                s = next((q for q in (h.simplify(tol / k) for k in (1, 4, 16)) if not lost(q, h)), h)      # a part thinner than tol would vanish
            me = s.to_mesh()
            self._light[part, tol] = np.array(me.vert_properties[:, :3], float), np.array(me.tri_verts)
        return self._light[part, tol]
    _light = {}

    def _split(self, m, least, deep=0):
        """convex pieces round a solid: cut it as long as that saves at least 10 % and least mm3 of empty space"""
        H = m.hull()
        if deep < 4 and H.volume() - m.volume() > least:
            b, best = m.bounding_box(), None
            for k in range(3):
                n = [float(k == i) for i in range(3)]
                for t in np.linspace(0, 1, 9)[1:-1]:
                    a, c = m.split_by_plane(n, b[k] + t * (b[k + 3] - b[k]))
                    if a.is_empty() or c.is_empty():
                        continue
                    save = H.volume() - a.hull().volume() - c.hull().volume()
                    if best is None or save > best[0]:
                        best = save, a, c
            if best and best[0] > max(least, 0.10 * H.volume()):
                return self._split(best[1], least, deep + 1) + self._split(best[2], least, deep + 1)
        return [H]

    def collisions(self, folder):
        """{group: [mesh file]}: convex pieces of the big parts; pieces that stay inside others are left out"""
        import manifold3d as m3
        out, self.files = {}, {}
        for g in self.M.names:
            P = []
            size = m3.Manifold.batch_hull([self.solid(part).transform(f[:3]) for part, f in self.items[g]]).volume() if self.items[g] else 0
            for part, f in self.items[g] if g not in self.M.stretched else ():      # a drawn spring has no contact, it would be at the wrong place
                if fnmatch.fnmatch(part, '*Pad*') or fnmatch.fnmatch(part, '*cable*') or fnmatch.fnmatch(part, '*lead*') or self.round and fnmatch.fnmatch(part, '*Finger*'):
                    continue
                m = self.solid(part)
                m = (m.simplify(0.2) if m.num_tri() > 1000 else m).transform(f[:3])
                if m.is_empty() or m.hull().volume() < 800:
                    continue
                if self.fingers and not self.round and fnmatch.fnmatch(part, '*Finger*'):          # stay 1.5 mm behind the pad face, only the pad touches the part
                    for q, p in self.pad.items():
                        if g == q or (g in self.joint_of and self.joint_of[g].kind == 'fixed' and self.joint_of[g].parent == q):
                            w = np.linalg.inv(self.F0[g])
                            n = w[:3, :3] @ np.array([p['sign'], 0, 0.0])
                            x = w[:3, :3] @ np.array([p['face'] + p['sign'] * 1.5, 0, 0]) + w[:3, 3]
                            m = m.trim_by_plane(n.tolist(), float(n @ x))
                P += self._split(m, max(2000, 0.01 * size))
            P.sort(key=lambda m: -m.volume())
            keep, all_ = [], m3.Manifold()
            if self.round and g in self.pad:                           # the round finger is a shape of its own, nothing inside it counts
                p = self.pad[g]
                all_ = m3.Manifold.cylinder(2 * p['h'], p['r'], p['r'], 48, True).translate(p['at'].tolist())
            for m in P:
                left = (m - all_).volume()
                if left > max(1000.0, 0.03 * m.volume(), 0.002 * size):
                    keep.append(m)
                    all_ = all_ + m
            if g == self.fixed:
                shell = all_
            else:                                                      # never comes out of the body: nothing can touch it
                at = [(np.linalg.inv(m4(self.M.frames(o)[self.fixed])) @ m4(self.M.frames(o)[g]))[:3] for o in np.linspace(self.M.lo, self.M.hi, 5)]
                keep = [m for m in keep if max((m.transform(f) - shell).volume() for f in at) > max(500.0, 0.02 * m.volume())]
            out[g] = []
            for i, m in enumerate(keep):
                s = m.simplify(0.4).hull()
                me = (s if not s.is_empty() else m).to_mesh()
                out[g].append(self.put(folder, f'c_{self.body[g]}_{i}.stl', np.array(me.vert_properties[:, :3], float)[np.array(me.tri_verts)]))
        return out

    def side(self, g):
        """'_r', '_l', '_1' ... or '' for the names of the contact shapes"""
        while g != self.fixed and self.fingers:
            for f, p in self.pad.items():
                j = self.joint_of[f]
                chain = {f}
                while True:
                    chain.add(j.child)
                    if j.parent == self.fixed:
                        break
                    j = self.joint_of[j.parent]
                if g in chain:
                    return '_' + p['side']
            if self.round:
                return ''
            x = self.F0[g][0, 3]
            m = re.search(r'[a-z _]([RL])$', g)
            return '_' + m.group(1).lower() if m else ('' if abs(x) < 1 or self.joint_of[g] is self.drive else '_r' if x > 0 else '_l')
        return ''

    def geom_name(self, g, i):
        """names like in dev/simulation/mujoco: body_*, link_*_r, knuckle_*_r (finger seat), blade_*_r (finger)"""
        s = self.side(g)
        if not s:
            return f'body_{self.body[g]}_{i}'
        k = 'knuckle' if self.fingers and (g in self.fingers) else 'link'
        return f'{k}_{self.body[g]}_{i}{s}'

    # ---- couplings for the simulation
    def couplings(self):
        """(joint ratios [(a, b, k)], loops to close with a point, curves [(b, polynomials one after the other, error, error of the slope)]).
        Loops whose joints keep fixed ratios (parallel arms) become ratios, that is the most stable way. The others are closed as they are."""
        M = self.M
        R = jt.Rank(6 * len(M.names))
        R.gain([[float(i == k) for i in range(R.n)] for k in range(6)])
        for j in M.tree:
            R.gain(M._equations(j))
        lin, pts = [], []

        def tie(a, b):
            k = M.ratio(a, b)
            un = lambda j: 0.01 if j.kind == 'slide' else math.radians(1.0)
            if k is not None and abs(k) > 1e-9 and R.gain([[y - k * un(b) / un(a) * x for x, y in zip(M.speed(a), M.speed(b))]]):
                lin.append((a, b, k))

        def chain(g):
            c = []
            while g != M.fixed:
                c.append(self.joint_of[g])
                g = self.joint_of[g].parent
            return c
        later = []
        for l in M.loops:
            a, b = chain(l.child), chain(l.parent)
            ring = [j for j in a + b if (j in a) != (j in b) and j.kind != 'fixed']
            ring.sort(key=self.moving.index)
            if all(M.ratio(ring[0], j) is not None for j in ring[1:]):
                for j in ring[1:]:
                    tie(ring[0], j)
            else:
                later.append(l)
        for l in later:
            if l.kind == 'turn':
                if R.gain(M._equations(l)):
                    pts.append(l)
        for a, b, _ in M.gears:
            tie(a, b)
        for b in self.moving:                                          # whatever is still loose follows the motor by a curve
            if R.n - len(R.rows) <= 1:
                break
            if b is not self.drive and R.gain([[y - self._slope(b) * x for x, y in zip(M.speed(self.drive), M.speed(b))]]):
                self.curves = getattr(self, 'curves', [])
                self.curves.append((b, *curves_in_a_row(self.qsi[self.drive.child], self.qsi[b.child], 1000 if b.kind == 'slide' else 180 / math.pi)))
        self.left = R.n - len(R.rows)
        return lin, pts, getattr(self, 'curves', [])

    def _slope(self, b):
        """d b / d motor half way, in the units of Mechanism.speed"""
        un = lambda j: 10.0 if j.kind == 'slide' else 1.0
        h, o = 0.05, self.M.mid
        d = lambda j: (j.value(o + h) - j.value(o - h)) * (MM if j.kind == 'slide' else math.pi / 180) * un(j)
        return d(b) / d(self.drive)

    def helpers(self, b, C):
        """names of the helper joints between motor and joint b"""
        return [f'{self.jname[b.child][:-6]}_help{k + 1}_joint' for k in range(len(C) - 1)]

    # ---- MuJoCo
    def mjcf(self, vis, col):
        M, mo, dr = self.M, self.motor, self.drive
        self.lin, self.pts, self.curv = self.couplings()
        if self.left != 1:
            self.notes.append(f'{self.left} free movements are left in the simulation, it should be 1')
        q = self.qsi[dr.child]
        top = abs(q).max()
        give = STOP * MM / np.abs(self.lever).min() if self.fingers else 0.01
        rng = (q.min() - give, q.max() + give)
        spring = {s['joint'].child: s for s in self.springs}
        kv = 2 * 0.9 * math.sqrt(mo['kp'] * mo['inertia'])
        base_inv = np.linalg.inv(self.F0[self.fixed])
        cam, own = self.camera()
        if cam is None:
            self.notes.append('no camera in the table, and the bracket in common/olga_camera.py does not fit here: the model has no camera')
        elif not own:
            self.notes.append('no camera in the table: the camera frame is the one of the bracket in common/olga_camera.py')

        def frame(f):
            return f'pos="{num(f[:3, 3] * MM)}" quat="{num(quat(f[:3, :3]))}"'

        def body(g, ind):
            s = '  ' * ind
            j = self.joint_of.get(g)
            rel = base_inv * 0 + np.eye(4) if j is None else np.linalg.inv(self.F0[j.parent]) @ self.F0[g]
            w, c, J = self.mass(g)
            L = [f'{s}<body name="{self.body[g]}" {frame(rel)}>']
            L.append(f'{s}  <inertial pos="{num(c)}" mass="{num(w)}" fullinertia="{num(J[0, 0], J[1, 1], J[2, 2], J[0, 1], J[0, 2], J[1, 2])}"/>')
            if j is not None and j.kind != 'fixed':
                inv = np.linalg.inv(self.F0[g])
                ax, p = inv[:3, :3] @ np.array(j.axis), (inv[:3, :3] @ np.array(j.point) + inv[:3, 3]) * MM
                a = ''
                if j is dr:
                    a += f' armature="{num(mo["inertia"])}" frictionloss="{num(mo["friction"])}" damping=".0005" range="{num(rng)}" solreflimit=".006 1"'
                if g in spring:
                    a += f' stiffness="{num(spring[g]["k"])}" springref="{num(spring[g]["ref"])}"'
                L.append(f'{s}  <joint name="{self.jname[g]}" class="{"slide" if j.kind == "slide" else "pin"}" pos="{num(p)}" axis="{num(ax)}"{a}/>')
            for fn, c_ in vis[g]:
                L.append(f'{s}  <geom class="gvis" type="mesh" mesh="{fn[:-4]}" rgba="{num(c_)} 1"/>')
            for i, fn in enumerate(col[g]):
                L.append(f'{s}  <geom name="{self.geom_name(g, i)}" class="gcol" type="mesh" mesh="{fn[:-4]}"/>')
            if self.round and g in self.pad:
                p = self.pad[g]
                L.append(f'{s}  <geom name="pad_{p["side"]}" class="gpad" type="cylinder" size="{num(p["r"] * MM, p["h"] * MM)}" pos="{num(p["at"] * MM)}"/>')
                L.append(f'{s}  <site name="pad_{p["side"]}" pos="{num(p["at"] * MM)}" class="mark"/>')
            elif self.fingers and g in self.pad:
                p, inv = self.pad[g], np.linalg.inv(self.F0[g])
                mid = np.eye(4)
                mid[:3, 3] = (p['lo'] + p['hi']) / 2
                h = (p['hi'] - p['lo']) / 2 * MM
                L.append(f'{s}  <geom name="pad_{p["side"]}" class="gpad" type="box" size="{num(h)}" {frame(inv @ mid)}/>')
                if self.standin:
                    L.append(f'{s}  <geom class="gvis" type="box" size="{num(h)}" {frame(inv @ mid)} rgba=".9 .5 .2 1"/>')
                mid[0, 3] = p['face']
                L.append(f'{s}  <site name="pad_{p["side"]}" {frame(inv @ mid)} class="mark"/>')
            for l in self.pts:
                for k, gg in ((1, l.parent), (2, l.child)):
                    if gg == g:
                        x = np.linalg.inv(self.F0[g]) @ np.array([*l.point, 1.0])
                        L.append(f'{s}  <site name="{safe(l.name)}_{k}" pos="{num(x[:3] * MM)}" class="mark"/>')
            if j is None:
                for n, z in [('flange', 0.0)] + ([('tcp', self.tip), ('pad_centre', self.pad_mid)] if self.fingers else []):
                    f = np.eye(4)
                    f[2, 3] = z
                    L.append(f'{s}  <site name="{n}" {frame(base_inv @ f)} class="mark"/>')
                if cam is not None:
                    L.append(f'{s}  <site name="camera" {frame(base_inv @ cam)} class="mark"/>')
                    turn = np.diag([1.0, -1.0, -1.0, 1.0])             # a MuJoCo camera looks along -z with y up
                    L.append(f'{s}  <camera name="wrist" {frame(base_inv @ cam @ turn)} fovy="68"/>')
                for b, C, _, _ in self.curv:
                    for n in self.helpers(b, C):                       # they carry nothing, they only pass the angle on
                        L.append(f'{s}  <body name="{n[:-6]}"><inertial pos="0 0 0" mass="1e-9" diaginertia="1e-9 1e-9 1e-9"/><joint name="{n}" type="hinge" axis="0 1 0" armature="1e-3"/></body>')      # lighter ones make the ties soft. It adds about 3 % to the rotor
            for k in M.tree:
                if k.parent == g:
                    L += body(k.child, ind + 1)
            return L + [f'{s}</body>']
        B = '\n'.join(body(self.fixed, 2))
        E = []
        jn = lambda j: self.jname[j.child]
        si = lambda j: MM if j.kind == 'slide' else math.pi / 180
        for a, b, k in self.lin:
            E.append(f'    <joint name="{jn(b)[:-6]}_follows_{jn(a)[:-6]}" joint1="{jn(b)}" joint2="{jn(a)}" polycoef="0 {num(k * si(b) / si(a))} 0 0 0" class="tie"/>')
        for l in self.pts:
            E.append(f'    <connect name="{safe(l.name)}" site1="{safe(l.name)}_1" site2="{safe(l.name)}_2" class="tie"/>')
        for b, C, _, _ in self.curv:                                   # MuJoCo ties two joints by a polynomial of 4th degree at most: a cam needs several in a row
            names = [jn(dr)] + self.helpers(b, C) + [jn(b)]
            for k, c in enumerate(C):
                E.append(f'    <joint name="{jn(b)[:-6]}_curve{k + 1 if len(C) > 1 else ""}" joint1="{names[k + 1]}" joint2="{names[k]}" polycoef="0 {num(c)}" class="tie"/>')
        meshes = '\n'.join(f'    <mesh name="{fn[:-4]}" file="{fn}" scale=".001 .001 .001"{x}/>' for D, x in (({g: [f for f, _ in v] for g, v in vis.items()}, ' inertia="shell"'), (col, ' maxhullvert="48"')) for fn in dict.fromkeys(fn for v in D.values() for fn in v))
        n = [self.pad[g]['side'] for g in self.fingers or ()]
        pairs = [('pads' if len(n) == 2 else f'pads_{a}_{b}', a, b) for i, a in enumerate(n) for b in n[i + 1:]]
        pair = '\n  <contact>\n' + '\n'.join(f'    <pair name="{q}" geom1="pad_{a}" geom2="pad_{b}" condim="3" friction="{PAD_MU} {PAD_MU} .005 .0001 .0001" solref=".008 1" solimp=".9 .97 .001"/>' for q, a, b in pairs) + '\n  </contact>' if pairs else ''
        return f'''<mujoco model="{self.name}">
  <!-- {CREDIT}
       {self.title}. Metres, kilograms, rad. Origin at the middle of the robot flange, +Z to the fingertips, {'the fingers stand round Z' if self.round else 'X opens'}. All joints are 0 at opening {M.lo:g} mm.
       The actuator holds an angle; its forcerange is the torque limit and so the grip force, see gripper_sim.py and the README one folder up. -->
  <compiler angle="radian" meshdir="meshes" autolimits="true"/>
  <option timestep=".001" integrator="implicitfast" cone="elliptic" impratio="50" iterations="50" tolerance="1e-9"/>
  <visual><global offwidth="1600" offheight="1200"/></visual>
  <default>
    <default class="pin"><joint type="hinge" armature="2e-6" damping=".0002" frictionloss=".001"/></default>
    <default class="slide"><joint type="slide" armature=".1" damping=".5" frictionloss="{DRAG}"/></default>
    <default class="tie"><equality solref=".002 1" solimp=".9999 .9999 .001"/></default>
    <default class="gvis"><geom contype="0" conaffinity="0" group="2" mass="0"/></default>
    <default class="gcol"><geom contype="4" conaffinity="3" group="3" mass="0" friction=".3 .003 .0001" rgba=".9 .3 .3 .35"/></default>
    <default class="gpad"><geom contype="4" conaffinity="3" group="3" mass="0" priority="1" condim="4" friction="{PAD_MU} {num(PAD_MU * PAD_SPIN)} .0001" solref=".008 1" solimp=".9 .97 .001" rgba=".2 .6 .9 .5"/></default>
    <default class="mark"><site size=".003" group="4"/></default>
  </default>
  <asset>
{meshes}
  </asset>
  <worldbody>
{B}
  </worldbody>{pair}
  <equality>
{chr(10).join(E)}
  </equality>
  <actuator>
    <position name="motor" joint="{jn(dr)}" kp="{num(mo['kp'])}" kv="{num(kv)}" ctrlrange="{num(rng)}" forcerange="{num(-mo['hold'], mo['hold'])}"/>
  </actuator>
  <sensor>
    <jointpos name="motor_angle" joint="{jn(dr)}"/>
    <actuatorfrc name="motor_torque" actuator="motor"/>
    <force name="flange_f" site="flange"/>
    <torque name="flange_t" site="flange"/>
  </sensor>
</mujoco>
'''

    # ---- URDF
    def urdf(self, vis, col, prefix):
        """link frame = joint point with the axes of the group frame at the first opening, see link_offset in the json"""
        M = self.M
        L0 = {}
        for g in M.names:
            f = self.F0[g].copy()
            if g in self.joint_of and self.joint_of[g].kind == 'turn':
                f[:3, 3] = self.joint_of[g].point
            L0[g] = f
        self.link_offset = {g: np.linalg.inv(L0[g]) @ self.F0[g] for g in M.names}
        # the finger joint leads: most others keep a fixed ratio to it
        j = self.joint_of[self.fingers[0]] if self.fingers else self.drive
        while j.parent != M.fixed:
            j = self.joint_of[j.parent]
        lead = self.lead = j
        self.mimic = {k.child: M.ratio(lead, k) for k in self.moving if k is not lead}
        org = lambda f: f'<origin xyz="{num(f[:3, 3] * MM)}" rpy="{num(rpy(f[:3, :3]))}"/>'
        scale = 'scale="0.001 0.001 0.001"'
        X = [f'<?xml version="1.0"?>\n<!-- {CREDIT}\n     {self.title}. Metres, kilograms, rad. All joints are 0 at opening {M.lo:g} mm. Leading joint: {self.jname[lead.child]}',
             '     Joints without mimic do not keep a fixed ratio to it: the driver node must publish them, see the README. -->' if None in self.mimic.values() else '     Every other joint follows with mimic. -->',
             f'<robot name="{self.name}_gripper">', '  <link name="flange"/>',
             f'  <joint name="flange_fixed" type="fixed"><parent link="flange"/><child link="grip_base"/>{org(self.F0[M.fixed])}</joint>']
        for g in M.names:
            n, O = self.body[g], self.link_offset[g]
            w, c, J = self.mass(g)
            X.append(f'  <link name="{n}">')
            R = O[:3, :3]                                              # identity, kept for safety
            c = R @ c + O[:3, 3] * MM
            J = R @ J @ R.T
            X.append(f'    <inertial><origin xyz="{num(c)}"/><mass value="{num(w)}"/><inertia ixx="{num(J[0, 0])}" iyy="{num(J[1, 1])}" izz="{num(J[2, 2])}" ixy="{num(J[0, 1])}" ixz="{num(J[0, 2])}" iyz="{num(J[1, 2])}"/></inertial>')
            for fn, rgb in vis[g]:
                X.append(f'    <visual>{org(O)}<geometry><mesh filename="{prefix}{fn}" {scale}/></geometry><material name="c_{"_".join("%02x" % round(255 * q) for q in rgb)}"><color rgba="{num(rgb)} 1"/></material></visual>')
            for fn in col[g]:
                X.append(f'    <collision>{org(O)}<geometry><mesh filename="{prefix}{fn}" {scale}/></geometry></collision>')
            if self.round and g in self.pad:
                p, mid = self.pad[g], np.eye(4)
                mid[:3, 3] = p['at']
                X.append(f'    <collision name="pad_{p["side"]}">{org(O @ mid)}<geometry><cylinder radius="{num(p["r"] * MM)}" length="{num(2 * p["h"] * MM)}"/></geometry></collision>')
            elif self.fingers and g in self.pad:
                p = self.pad[g]
                mid = np.eye(4)
                mid[:3, 3] = (p['lo'] + p['hi']) / 2
                shape = f'{org(np.linalg.inv(L0[g]) @ mid)}<geometry><box size="{num((p["hi"] - p["lo"]) * MM)}"/></geometry>'
                X.append(f'    <collision name="pad_{p["side"]}">{shape}</collision>')
                if self.standin:
                    X.append(f'    <visual>{shape}</visual>')
            X.append('  </link>')
        for j in M.tree:
            rel = np.linalg.inv(L0[j.parent]) @ L0[j.child]
            a = L0[j.child][:3, :3].T @ np.array(j.axis)
            kind = {'turn': 'revolute', 'slide': 'prismatic', 'fixed': 'fixed'}[j.kind]
            X.append(f'  <joint name="{self.jname.get(j.child, safe(j.child) + "_fixed")}" type="{kind}">')
            X.append(f'    <parent link="{self.body[j.parent]}"/><child link="{self.body[j.child]}"/>{org(rel)}')
            if j.kind != 'fixed':
                q = self.qsi[j.child]
                v = np.abs(np.gradient(q, self.qsi[self.drive.child])).max() * self.motor['noload_rpm'] * math.pi / 30
                e = self.motor['hold'] * (1 if j is self.drive else 1 / max(np.abs(np.gradient(q, self.qsi[self.drive.child])).max(), 1e-3))
                k = self.mimic.get(j.child)
                X.append(f'    <axis xyz="{num(a)}"/><limit lower="{num(q.min())}" upper="{num(q.max())}" effort="{e:.4g}" velocity="{v:.4g}"/>')
                if k is not None and j is not lead:
                    k *= (MM if j.kind == 'slide' else math.pi / 180) / (MM if lead.kind == 'slide' else math.pi / 180)
                    X.append(f'    <mimic joint="{self.jname[lead.child]}" multiplier="{num(k)}" offset="0"/>')
            X.append('  </joint>')
        b = np.linalg.inv(self.F0[M.fixed])
        frames = [('camera_optical', self.camera()[0])] if self.camera()[0] is not None else []
        if self.fingers:
            t = np.eye(4)
            t[2, 3] = self.tip
            frames.append(('tcp', t))
        for n, f in frames:
            X.append(f'  <link name="{n}"/>\n  <joint name="{n}_fixed" type="fixed"><parent link="grip_base"/><child link="{n}"/>{org(b @ f)}</joint>')
        return '\n'.join(X + ['</robot>', ''])

    def limits(self):
        """what the strength of the parts allows, from motion.json beside the table: the highest motor torque over the opening when all fingers touch, and when one finger alone is blocked. Nothing without that file"""
        p = os.path.join(self.A.dir, 'motion.json')
        if not os.path.exists(p):
            return {}
        q = json.load(open(p, encoding='utf8'))
        return dict(torque_limit_mm_Nm=q['torque_limit'], torque_limit_one_finger_mm_Nm=q['torque_limit_one_printed_finger'], speed_limit_rpm=q['speed_limit']['motor_rpm'])

    # ---- write everything
    def write(self, final):
        """into <folder>_new first, so the old models work until the new ones are complete"""
        folder = final + '_new'
        me, old = os.path.join(folder, 'meshes'), os.path.join(final, 'meshes')
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(me)
        os.makedirs(old, exist_ok=True)
        col = self.collisions(me)                                      # first: the meshes to look at get the room that is left
        vis = self.visuals(me)
        put = lambda n, s: open(os.path.join(folder, n), 'w', encoding='utf8', newline='\n').write(s)
        put(self.name + '.xml', self.mjcf(vis, col))
        put(self.name + '.urdf', self.urdf(vis, col, 'meshes/'))
        put(self.name + '_ros.urdf', self.urdf(vis, col, f'package://{PACKAGE}/{self.name}/meshes/'))
        head = ['opening_mm'] + [self.jname[j.child] + ('_m' if j.kind == 'slide' else '_rad') for j in self.moving]
        cols = [self.o] + [self.qsi[j.child] for j in self.moving]
        for b, C, _, _ in self.curv:
            u = self.qsi[self.drive.child]
            for n, c in zip(self.helpers(b, C), C):
                u = poly(c, u)
                head.append(n + '_rad')
                cols.append(u)
        if self.fingers:
            head += ['spring_N', 'opening_m_per_motor_rad', 'tip_height_m']
            z = np.array([self.M.frames(o)[self.fingers[0]][0][2] for o in self.o])
            cols += [self.spring, self.lever, (z - z[0] + self.tip) * MM]
        with open(os.path.join(folder, self.name + '_curves.csv'), 'w', newline='', encoding='utf8') as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows([[f'{v:.8g}' for v in r] for r in np.stack(cols, 1)])
        tot = sum(self.mass(g)[0] for g in self.M.names)
        want = self.A.mass(self.M.lo)['TOTAL'][0] / 1000
        J = dict(name=self.name, title=self.title, credit=CREDIT, status='calculated, nothing measured', openings_mm=[self.M.lo, self.M.hi],
                 mass_kg=round(tot, 5), mass_table_kg=round(want, 5), motor=dict(self.motor, joint=self.jname[self.drive.child], actuator='motor'),
                 bodies={g: self.body[g] for g in self.M.names}, group_mass_kg={g: round(self.mass(g)[0], 5) for g in self.M.names},
                 joints={self.jname[j.child]: dict(kind=j.kind, parent=self.body[j.parent], limits=[float(self.qsi[j.child].min()), float(self.qsi[j.child].max())],
                                                   lead=j is self.lead, mimic=self.mimic.get(j.child) is not None) for j in self.moving},
                 link_offset_mm={self.body[g]: (self.link_offset[g][:3, 3]).round(6).tolist() for g in self.M.names},
                 ties=dict(ratio=[f'{self.jname[b.child]} = {k:.7g} x {self.jname[a.child]} (mm or degrees)' for a, b, k in self.lin], loop_points=[safe(l.name) for l in self.pts],
                           curves=[dict(joint=self.jname[b.child], helpers=self.helpers(b, C), error=round(float(e), 5), slope_error_percent=round(float(f), 2)) for b, C, e, f in self.curv]),
                 helpers=[n for b, C, _, _ in self.curv for n in self.helpers(b, C)],
                 drag_N=DRAG, slides=[self.jname[j.child] for j in self.moving if j.kind == 'slide'],
                 springs=[dict(joint=self.jname[s['joint'].child], stiffness=s['k'], ref=s['ref'], worst_error_percent=round(float(s['error']), 2)) for s in self.springs],
                 tcp_mm=self.tip, pad_centre_mm=self.pad_mid if self.fingers else None, stretched=[self.body[g] for g in self.M.stretched], fingers=[self.body[g] for g in self.fingers] if self.fingers else None, standin_fingers=self.standin,
                 camera_from_table=self.camera()[1], camera=None if self.camera()[0] is None else self.camera()[0].round(6).tolist(),
                 contact_shapes={self.body[g]: len(col[g]) for g in self.M.names}, biggest_mesh_kB=round(self.biggest / 1000, 1), all_meshes_kB=round(self.all_meshes / 1000, 1), mesh_tolerance_mm=self.tol, notes=list(dict.fromkeys(self.notes)))
        if self.round:
            J |= dict(pads=[self.pad[g]['side'] for g in self.fingers], pad_radius_mm=round(float(self.pad[self.fingers[0]]['r']), 4), **self.limits())
        put(self.name + '.json', json.dumps(J, indent=1, default=float))
        if abs(tot - want) > 1e-6:
            raise SystemExit(f'mass of the model {tot:.6f} kg is not the mass of the table {want:.6f} kg')
        for f in os.listdir(old):
            if re.match(r'[vc]_.*\.stl$', f):
                os.remove(os.path.join(old, f))
        for d in ('meshes', '.'):
            for f in os.listdir(os.path.join(folder, d)):
                if f != 'meshes':
                    os.replace(os.path.join(folder, d, f), os.path.join(final, d, f))
        shutil.rmtree(folder)
        return J


def main(a):
    t0 = time.time()
    bad = [q for q in a[1:] if q != 'notest' and not q.startswith('out=')]
    if bad:
        sys.exit(f'do not know {bad}, there are notest and out=<folder>')
    kw = dict(q.split('=', 1) for q in a[1:] if '=' in q)
    try:
        R = Robot(a[0])
    except jt.JointError as e:
        print('The joints do not work out:\n' + str(e))
        return 1
    folder = os.path.abspath(os.path.join(kw.get('out') or OUT, R.name))
    J = R.write(folder)
    print(R.M.text())
    print(f"{R.name}: {J['mass_kg'] * 1000:.1f} g, motor joint {J['motor']['joint']}, {sum(J['contact_shapes'].values())} contact pieces, all meshes {J['all_meshes_kB'] / 1000:.2f} MB with {J['mesh_tolerance_mm']:g} mm, biggest {J['biggest_mesh_kB']} kB")
    for n in J['notes']:
        print('note:', n)
    print(f'wrote {folder} ({time.time() - t0:.1f} s)', flush=True)
    if 'notest' in a:
        return 0
    import subprocess
    return subprocess.call([sys.executable, os.path.join(OUT, 'test_robot.py'), folder, os.path.abspath(R.A.dir)])


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
