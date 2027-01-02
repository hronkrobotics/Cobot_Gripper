"""Tubes that stand upright: the tests that were made for OLGA Iris. All hands do them in the same way.

    python tubes.py off      the hand is not quite over the tube. How far is the tube beside the middle of the hand afterwards?
    python tubes.py pull     something pulls the tube, harder and harder, until it slips
    python tubes.py room     how close together may tubes stand so that the hand still gets in between?
    python tubes.py table    the robot takes six tubes from a table and puts each on its mark. It sees every tube up to 6 mm beside its true place
    options: --quick (few runs, into results_quick/), --jobs 4, --hands link,rail,iris

Plan, limits and what came out: TUBES.md. The tubes are aluminium, 2.5 mm wall. Every hand reaches 42 mm down over the tube and presses with 60 N
in total: 2 x 30 N or 3 x 20 N. Lengths in mm, forces in N, angles in degrees, seen from the robot side. 0 degrees is the way the right finger (or finger 1) stands.
"""
import argparse
import csv
import itertools
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor

for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_k, '1')
import mujoco                                                            # noqa: E402
import numpy as np                                                       # noqa: E402

import common                                                            # noqa: E402
import olga_model as om                                                  # noqa: E402
from common import MM, OPTION, RAD, fmt, load                              # noqa: E402
from olga_checks import Rig                                              # noqa: E402

HANDS = ('link', 'rail', 'iris')
TOTAL = 60.0                                                             # N, all fingers of a hand together
OVER, HEIGHT, WALL, RHO = 42.0, 80.0, 2.5, 2.7e-3                        # mm: the hand reaches so far down over the tube, height of the tube, its wall. g/mm3, aluminium
MU, MU_TABLE = .40, .35                                                  # friction: tube on the fingers (the value for metal in config/parts.json), tube on the table
MUS = (.2, .3, .4, .6)                                                   # the same runs with other friction: cardboard, hard plastic, metal, and a grippy pad
WIDE = 28.0                                                              # mm, so much wider than the tube the hand comes down. Every hand can do that up to the 100 mm tube
OFF = dict(D=(20, 40, 60, 80, 100), e=(0, 2, 4, 6, 8, 10, 12), phi=tuple(range(0, 360, 15)), mu=MUS)
PULL = dict(D=(20, 40, 60, 80, 100), psi=tuple(range(0, 360, 15)), way=('middle', 'end'), mu=(MU,))
PULL_MU = PULL | dict(D=(40,), mu=tuple(m for m in MUS if m != MU))
DOWN = dict(D=PULL['D'], psi=(0,), way=('down',), mu=MUS)                 # a check of the simulation: here friction x force must come out for every hand
SLIPS, RESTS = 2.0, 1.5                                                  # mm that the tube may move in the hand before we say that it slips. mm/s, slower than this it is at rest


def tube_mass(D, H=HEIGHT):
    """kg, and kg m2 across and along the axis, of an aluminium tube"""
    a, b = D / 2, D / 2 - WALL
    m = RHO * math.pi * (a * a - b * b) * H / 1000
    return m, m * (3 * (a * a + b * b) + H * H) / 12 * 1e-6, m * (a * a + b * b) / 2 * 1e-6


class Bench(Rig):
    """one hand that stands still over one tube on a table, tips down. The flange is at z = 0"""
    def __init__(self, name, D, mu=MU, H=HEIGHT, play=None):
        J, hand = load(name), om.Hand(name)
        J['gripper_name'] = name
        self.D, self.H = D, H
        self.top = -(hand.tip_z(D * MM) - OVER * MM)                      # upper end of the tube, m
        g, (m, a, c) = om.gripper(J, parts=[('tube', mu, 'stand')]), tube_mass(D, H)
        xml = f'''<mujoco model="tube">
  <compiler angle="radian" meshdir="../assets" autolimits="true"/>
  {OPTION}
  <default>{g['default']}</default>
  <asset>{g['asset']}</asset>
  <worldbody>
    <body name="mount" euler="3.14159265358979 0 0">{g['body']}</body>
    <geom name="table" type="plane" size="1 1 .1" pos="0 0 {fmt(self.top - H * MM)}" contype="1" conaffinity="2" friction="{MU_TABLE} .003 .0001" solref=".005 1"/>
    <body name="tube" pos="0 0 {fmt(self.top - H / 2 * MM)}"><freejoint name="tube"/><inertial pos="0 0 0" mass="{fmt(m)}" diaginertia="{fmt(a, a, c)}"/>
      <geom name="tube" type="cylinder" size="{fmt(D / 2 * MM, H / 2 * MM)}" contype="2" conaffinity="3" friction=".3 .003 .0001" solref=".005 1" solimp=".95 .99 .001"/></body>
  </worldbody>
  <tendon>{g['tendon']}</tendon>
  <contact>{g['contact']}</contact>
  <equality>{g['equality']}</equality>
  <actuator>{g['actuator']}</actuator>
  <sensor>{g['sensor']}</sensor>
</mujoco>'''
        super().__init__(name, play=play, xml=xml)
        self.tube, self.adr, self.table = self.m.body('tube').id, self.m.jnt_qposadr[self.m.joint('tube').id], self.m.geom('table').id
        v = self.m.jnt_dofadr[self.m.joint('tube').id]
        self.m.dof_damping[v + 3:v + 6] = c / .35                         # as in scene_model.py

    def put(self, e, phi):
        """stand the tube e mm beside the middle of the hand, in direction phi. Seen from the flange, x to finger 1, as in the frame of the hand"""
        a = math.radians(phi)
        self.d.qpos[self.adr:self.adr + 7] = [e * math.cos(a) * MM, -e * math.sin(a) * MM, self.top - self.H / 2 * MM, 1, 0, 0, 0]

    def where(self):
        """tube beside the middle of the hand at half the height where the fingers hold it (x, y in the frame of the hand, mm), its lean (deg), its height (mm)"""
        z = self.d.xmat[self.tube].reshape(3, 3)[:, 2]
        x = self.d.xpos[self.tube] + z * (self.H - OVER) / 2 * MM
        return x[0] / MM, -x[1] / MM, math.degrees(math.acos(min(1.0, abs(z[2])))), x[2] / MM

    def close(self, force=None):
        """close with the controller of the hand, which knows how wide the tube is. Returns True if it says that it holds something"""
        self.fw.go(0, self.fw.GRIP_V, force or TOTAL / self.hand.COUNT, self.D)
        for _ in range(4000):
            self.step()
            if self.fw.obj:
                break
        self.step(200)
        return self.fw.contact == 2

    def lift(self):
        """the same as lifting: the table is gone"""
        self.m.geom_contype[self.table] = self.m.geom_conaffinity[self.table] = 0


def off(name, D, e, phi, mu=MU, twice=0):
    """the hand comes down e mm beside the tube and closes, then the table is taken away.
    twice: it opens again, turns (a quarter turn with two fingers, a sixth of a turn with three) and closes a second time before the table goes"""
    r = Bench(name, D, mu)
    r.start(min(r.hand.MAX, (D + WIDE) * MM))
    r.put(e, phi)
    r.step(200)
    on = r.close()
    if twice:                                                            # the tube is round: to turn the hand is the same as to walk around it with the tube
        x, y = r.where()[:2]
        r = Bench(name, D, mu)
        r.start(min(r.hand.MAX, (D + WIDE) * MM))
        r.put(math.hypot(x, y), math.degrees(math.atan2(y, x)) - 180 / r.hand.COUNT)
        r.step(200)
        on = r.close()
    x, y, lean, _ = r.where()
    width = r.fw.width() / MM - D
    r.lift()
    z0 = r.where()[3]
    r.step(500)
    X, Y, Lean, Z = r.where()
    p = r.pads()
    return dict(hand=name, D=D, e=e, phi=phi, mu=mu, twice=twice, grips=int(on), width_off_mm=width, on_table_mm=math.hypot(x, y), on_table_lean=lean, beside_mm=math.hypot(X, Y), x_mm=X, y_mm=Y,
                lean_deg=Lean, sank_mm=z0 - Z, held=int(abs(z0 - Z) < 2 and Lean < 10), pads_N=' '.join(f'{f:.1f}' for f in p))


def pull(name, D, psi, way='middle', mu=MU, top=150.0, rate=40.0):
    """the tube is held in the middle, then something pulls it, harder and harder. Sideways in direction psi, at half the height where the fingers hold it ('middle') or at its
    lower end ('end'). Or straight down ('down'). The pull only grows while the tube is at rest. When it creeps we wait, so a slow slide counts as well"""
    r = Bench(name, D, mu)
    r.start((D + 14) * MM)
    r.put(0, 0)
    r.step(200)
    r.close()
    r.lift()
    r.step(300)
    (x0, y0, l0, z0), total = r.where(), float(r.pads().sum())
    a = math.radians(psi)
    u = np.array([0, 0, -1.0]) if way == 'down' else np.array([math.cos(a), -math.sin(a), 0.0])
    F, last, rest = 0.0, None, True
    for i in range(20000):
        arm = r.d.xmat[r.tube].reshape(3, 3)[:, 2] * (-r.H / 2 if way == 'end' else (r.H - OVER) / 2) * MM
        r.d.xfrc_applied[r.tube, :3], r.d.xfrc_applied[r.tube, 3:] = F * u, np.cross(arm, F * u)
        if i % 10 == 0:
            p = r.d.xpos[r.tube] + arm                                     # the point that is pulled
            rest, last = last is None or np.linalg.norm(p - last) / .010 < RESTS * MM, p
            x, y, l, z = r.where()
            if math.dist((x, y), (x0, y0)) > SLIPS or l > 5 or abs(z - z0) > SLIPS or F >= top:
                break
        if rest:
            F += rate / 1000
        r.step()
    own = tube_mass(D)[0] * 9.81 if way == 'down' else 0                   # its own weight pulls down as well
    return dict(hand=name, D=D, psi=psi, way=way, mu=mu, total_N=total, slips_at_N=F + own, moved_mm=math.dist((x, y), (x0, y0)), lean_deg=l, sank_mm=z0 - z, took_s=i / 1000)


# ---- how close together ------------------------------------------------------------------------------------------------------------------------
FIELDS = dict(row=(2, 180.0), square=(8, 90.0), hexagon=(6, 60.0))        # tubes around the one in the middle


def field(kind, pitch):
    """places (mm) of the tubes around the one in the middle"""
    if kind == 'row':
        return [(pitch, 0), (-pitch, 0)]
    if kind == 'square':
        return [(i * pitch, j * pitch) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    return [(pitch * math.cos(k * math.pi / 3), pitch * math.sin(k * math.pi / 3)) for k in range(6)]


def room(name, D, kind, clear=7.0, keep=1.5, step=5):
    """smallest gap (mm) between standing tubes at which the hand still gets down over the one in the middle, in its best direction.
    Every finger starts `clear` mm beside the tube and stays `keep` mm away from all the others, on the way down and while it closes"""
    r = Bench(name, D)
    m, d, h = r.m, r.d, r.hand
    hand = np.array([i for i in range(m.ngeom) if m.geom(i).name.startswith(h.ALL)])
    o = min(h.MAX / MM, D + 2 * clear)
    shapes = []                                                            # the hand on its way: opening, mm above its lowest place
    for w, up in [(o, k) for k in (60, 45, 30, 15, 0)] + [(D + (o - D) * k, 0) for k in (.66, .33, 0)]:
        r.set(w * MM)
        mujoco.mj_kinematics(m, d)
        shapes.append((d.geom_xpos[hand].copy(), d.geom_xmat[hand].copy(), up))
    probe, ft = m.geom('tube').id, np.zeros(6)
    rb = m.geom_rbound[hand]

    def free(x, y):
        """smallest distance (mm) of a tube that stands at x, y to the hand on its way"""
        best = 99.0
        for X, R, up in shapes:
            p = np.array([x * MM, y * MM, r.top - r.H / 2 * MM - up * MM])
            d.geom_xpos[probe], d.geom_xmat[probe] = p, np.eye(3).ravel()
            d.geom_xpos[hand], d.geom_xmat[hand] = X, R
            far = np.linalg.norm(X - p, axis=1) - rb - m.geom_rbound[probe]
            for g in hand[far < best * MM]:
                best = min(best, mujoco.mj_geomDistance(m, d, int(g), probe, .099, ft) / MM)
                if best < keep:
                    return best
        return best

    turns = np.arange(0, 360, step) * RAD
    for gap in range(0, 81):
        P = field(kind, D + gap)
        for t in turns:
            if all(free(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)) >= keep for x, y in P):
                return dict(hand=name, D=D, field=kind, gap_mm=gap, turn_deg=round(math.degrees(t)), open_mm=o)
    return dict(hand=name, D=D, field=kind, gap_mm=float('nan'), turn_deg=float('nan'), open_mm=o)


# ---- the robot clears a table -------------------------------------------------------------------------------------------------------------------
SIZES = (25, 25, 40, 40, 55, 55)                                          # mm, outside diameters of the six tubes, all HEIGHT tall
GAPS, SEES = (10, 15, 25, 35), 6.0                                        # mm: gap between neighbours on the table, and so far beside its true place the camera may see a tube
TABLES = range(100, 130)                                                 # seeds of the runs that count. Seeds below 100 were used up while the program was written
FLOOR_GAP, KEEP, ENOUGH = 1.0, 2.0, 8.0                                   # mm: the tube is let go so high over the board, the hand stays this far from other tubes, more room than this is no better
FITS = 1.5                                                               # mm: if the closed hand is further open or closed than the tube is wide, the grip is not good and the robot tries again
WIDER = (28, 24, 20, 16, 14)                                              # mm wider than the tube. The fingers go down in the middle between the tube and its neighbours, if they can
CELL = dict(source=(425, 205), target=(425, 408), box=dict(outer=[300, 200], height=HEIGHT, draft_deg=0, wall=0, floor=0, corner_cut=0, mu=MU_TABLE))
MARKS = [(330, 458), (425, 458), (520, 458), (330, 360), (425, 360), (520, 360)]      # mm, filled in this order, the far row first


def make_tubes(seed, mu=MU):
    """six tubes in the form that scene_model.py wants, in the order in which they are numbered"""
    out = []
    for k, D in enumerate(np.random.default_rng(5000 + seed).permutation(SIZES)):
        r, h = D / 2 * MM, HEIGHT / 2 * MM
        out.append(dict(name=f'tube{k + 1}', shape='tube', material='metal', color='p_alu', size=np.array([D, D - 2 * WALL, HEIGHT]) * MM, r=r, z0=-h, z1=h, half=np.array([r, r, h]),
                        mass=tube_mass(D)[0], mu=mu, mu_plan=mu, pad_N=TOTAL / 2, thrust=0, lying=False, stand=True, D=int(D)))
    return out


def places(seed, gap):
    """(x, y) mm of the tubes. Each one goes to the free place nearest to the middle, at least `gap` away from all before it. So neighbours stand close to `gap` apart.
    If there is no place left for the last one, all six start again from another middle"""
    rng, D, P = np.random.default_rng(6000 + seed), [q['D'] for q in make_tubes(seed)], []
    while len(P) < len(D):
        d = D[len(P)]
        c = np.column_stack([rng.uniform(-118, 118, 4000), rng.uniform(-72, 72, 4000)])
        if not P:
            c = rng.uniform(-15, 15, (1, 2))
        for (x, y), e in zip(P, D):
            c = c[np.hypot(c[:, 0] - x, c[:, 1] - y) >= (d + e) / 2 + gap]
        P = P + [tuple(c[np.argmin(np.hypot(c[:, 0], c[:, 1] * 1.3))])] if len(c) else []
    return np.array(P) + CELL['source']


def table_parts():
    """loaded late: these modules look at the chosen gripper when they start"""
    import grasping
    import motion
    import pick_place
    import scene_model

    class Eyes(grasping.World):
        """what the robot believes: every tube stands beside its true place by an error of its own. Where it has put one down itself, it believes the mark"""
        def __init__(self, m, info, err):
            super().__init__(m, info)
            self.err, self.put = np.asarray(err) * MM, {}

        def sync(self, d):
            super().sync(d)
            for i, a in enumerate(self.adr):
                if i in self.put:
                    self.d.qpos[a:a + 2], self.d.qpos[a + 3:a + 7] = np.array(MARKS[self.put[i]]) * MM, (1, 0, 0, 0)
                else:
                    self.d.qpos[a:a + 2] += self.err[i]

    class Clear(pick_place.Picker):
        """above a tube, down, close, up, over its mark, down, open. The same for every hand. It only chooses which tube is next, from which side, and how far the hand is open"""
        TRIES, UP = 2, .060

        def __init__(self, cell, err, twice=False, verbose=False):
            super().__init__(cell, verbose)
            self.w, self.twice, self.marks, self.out = Eyes(cell.m, cell.info, err), twice, list(range(len(MARKS))), [dict() for _ in cell.parts]
            self.yaws = np.arange(0, 180 if cell.hand.COUNT == 2 else 120, 15) * RAD
            self.low = cell.info['bins']['source'][2] + (HEIGHT - OVER) * MM      # height of the fingertips when they hold

        def stands(self, i):
            return self.c.d.xmat[self.c.pid[i]][8] > .98

        def stop_over(self, i, x, y, z, yaws=None, no=()):
            """best way to stand with the hand around a tube at (x, y): dict(room, open, R, p). None if nothing keeps KEEP mm away from all other things.
            room: smallest distance (m) of the open hand to another tube or to this one. no: turns of the last joint that were tried already"""
            c, w, D, best = self.c, self.w, self.c.parts[i]['D'], None
            others, turned = w.others(i), lambda y0: any(j == i and abs(math.remainder(y0 - y1, 2 * math.pi / c.hand.COUNT)) < 20 * RAD for j, y1 in self.avoid)
            for more in WIDER:
                o = min(c.hand.MAX, (D + more) * MM)
                most = min(ENOUGH * MM, (o - D * MM) / 2)
                if best and best['room'] >= most - 1e-6:                     # a smaller opening cannot be better
                    break
                for y0 in self.yaws if yaws is None else yaws:
                    if turned(y0):                                           # this side went wrong before
                        continue
                    Q = []                                               # the same places for the fingers, another turn of the last joint: the nearest one
                    for turn in (0, math.pi) if c.hand.COUNT == 2 else (0, 2 * math.pi / 3, -2 * math.pi / 3):
                        if (y0, turn) in no:
                            continue
                        R, p = grasping.frame(np.array([math.cos(y0 + turn), math.sin(y0 + turn), 0]), grasping.DOWN), np.array([x, y, z + w.tip_z(D * MM)])
                        q = w.reach(R, p + [0, 0, self.UP], c.q)
                        if q is not None:
                            Q.append((abs(q[5] - c.q[5]), len(Q), R, p, q, turn))
                    if not Q:
                        continue
                    R, p, q, turn = min(Q)[2:]
                    clear = most
                    for op, up in [(o, 0), (o, .020), (o, .040), (o, .058), ((o + D * MM) / 2, 0), (D * MM, 0)]:
                        q = w.reach(R, p + [0, 0, up], q)
                        if q is None:
                            clear = 0
                            break
                        w.open(op)
                        w.update()
                        clear = min(clear, w.gap(w.grip, others, KEEP * MM, ENOUGH * MM))
                        if clear < KEEP * MM:
                            break
                    if clear >= KEEP * MM and (best is None or clear > best['room'] + 1e-6):
                        best = dict(part=i, room=clear, open=o, R=R, p=p, yaw=y0, turn=(y0, turn))
            return best

        def place(self, i, x, y, z, held=None, first=None):
            """the best place around a tube that the arm can also get to, with the way to it. None if there is none.
            A way can fail because the last joint would have to turn past its end. Then the next best place has its try"""
            no = []
            for _ in range(8):
                self.w.sync(self.c.d)
                g, first = first or self.stop_over(i, x, y, z, no=no), None
                if g is None:
                    return None
                g['traj'] = self.way(g, held=held)
                if g['traj'] is not None:
                    return g
                no.append(g['turn'])
            return None

        def way(self, g, held=None):
            """arm path from here to g, over all tubes"""
            c, w, D = self.c, self.w, self.c.parts[g['part']]['D'] * MM
            top = c.info['bins']['source'][2] + HEIGHT * MM
            for up in self.HEIGHTS:
                w.sync(c.d)
                z = top + up + (w.tip_z(D) + (HEIGHT - OVER) * MM if held else max(w.tip_z(g['open']), w.tip_z(c.fw.opening())))
                tr = w.route(c.q, c.tool(), (g['R'], g['p']), self.back, self.UP, z, D if held else g['open'], held=held, lim=c.lim, now=None if held else c.fw.opening())
                if tr is not None:
                    return tr

        def plan(self):
            c, w = self.c, self.w
            c.part = -1
            self.look()
            todo = [i for i in range(len(c.parts)) if c.where(i) == 'source' and self.stands(i) and self.tries[i] < self.TRIES]
            G = []
            for i in todo:
                w.sync(c.d)
                x = w.pose(i)[1]
                g = self.stop_over(i, x[0], x[1], self.low)
                if g:
                    G.append(g)
            for g in sorted(G, key=lambda g: (-g['room'], -g['open'], g['part'])):
                w.sync(c.d)
                g = self.place(g['part'], *w.pose(g['part'])[1][:2], self.low, first=g)
                if g:
                    c.pick += 1
                    self.g = g
                    self.tries[g['part']] += 1
                    self.out[g['part']].update(tries=self.tries[g['part']], room_mm=g['room'] / MM, wider_mm=g['open'] / MM - c.parts[g['part']]['D'])
                    return 'APPROACH'
            self.stop = 'done' if not todo else 'no room'
            for i in todo:
                self.out[i]['why'] = 'no room'
            return 'DONE'

        def failed(self, cause):
            c, i = self.c, self.g['part']
            self.say('    ', cause)
            self.out[i]['why'] = cause
            self.avoid.append((i, self.g['yaw']))
            if c.crash:
                self.stop = 'arm stopped'
                return 'DONE'
            c.fw.open(self.g['open'])
            c.settle()
            return 'PLAN'

        def approach(self):
            c, i = self.c, self.g['part']
            c.part, c.peak, self.t0 = i, {}, c.d.time
            self.say('tube', i + 1, f"D {c.parts[i]['D']} room {self.g['room'] / MM:.1f} open +{self.g['open'] / MM - c.parts[i]['D']:.0f} yaw {math.degrees(self.g['yaw']):.0f}")
            there, low = self.travel(self.g['traj'], self.g['open']), self.g['p'][2]
            self.back = max(0.0, self.UP - (c.tool()[1][2] - low))
            if not there:
                if self.moved and not c.crash:
                    self.tries[i] -= 1
                    self.again += 1
                    return 'PLAN'
                return self.failed('hit something on the way down')
            while c.fw.obj == 0:
                c.tick()
            return 'CLOSE'

        def squeeze(self):
            """close on the tube. True if the hand says that it holds something as wide as the tube"""
            c, q = self.c, self.c.parts[self.g['part']]
            c.fw.grip(c.hand.force(q), q['D'] * MM)
            flag = c.settle()
            c.wait(.08)
            return flag == 2 and abs(c.fw.width() - q['D'] * MM) < FITS * MM

        def close(self):
            c, i = self.c, self.g['part']
            self.back = self.UP
            ok = self.squeeze()
            self.out[i]['width_off_mm'] = c.fw.width() / MM - c.parts[i]['D']
            if not ok:
                return self.failed('the width does not fit')
            return 'TURN' if self.twice else 'CARRY'

        def turn(self):
            """a second grip from another side: open, up, turn, down, close. A quarter turn for two fingers, a sixth of a turn for three"""
            c, w, i = self.c, self.w, self.g['part']
            c.fw.open(self.g['open'])
            c.settle()
            (R0, p0), tr = c.tool(), None
            for more in (0, 15, -15, 30, -30):
                w.sync(c.d)
                h = self.stop_over(i, self.g['p'][0], self.g['p'][1], self.low, yaws=[self.g['yaw'] + math.pi / c.hand.COUNT + more * RAD])
                if h:
                    z = np.array([0, 0, self.UP + .005])
                    P, Rs, S = motion.sample([motion.Way(p0, R0, slow_after=.010), motion.Way(p0 + z, R0), motion.Way(h['p'] + z, h['R']), motion.Way(h['p'], h['R'], slow=.022)])
                    Q = motion.follow(P, Rs, c.q, w.Binv)
                    if Q is not None:
                        tr = motion.timing(Q, P, S, c.lim)
                        break
            self.out[i]['second_grip'] = tr is not None
            if tr is not None:
                self.g = h
                c.fw.open(h['open'])
                if not c.go(tr, lambda k: k > len(tr) - 1200 and c.push_force() > self.PUSH):
                    self.back = max(0.0, self.UP - (c.tool()[1][2] - h['p'][2]))
                    return self.failed('hit something on the way down')
            return 'CARRY' if self.squeeze() else self.failed('the width does not fit')

        def carry(self):
            c, w, i = self.c, self.w, self.g['part']
            D, k = c.parts[i]['D'] * MM, self.marks[0]
            g = self.place(i, *(np.array(MARKS[k]) * MM), self.low + FLOOR_GAP * MM, held=(i, np.diag([1.0, -1, -1]), np.array([0, 0, w.tip_z(D) + (HEIGHT / 2 - OVER) * MM])))
            if g is None:
                return self.failed('no way to the mark')
            tr = g['traj']
            z0, lost = c.d.xpos[c.grip_body][2], [False]
            c.fw.watch_start(c.hand.force(c.parts[i]))

            def watch(k):
                lost[0] = lost[0] or c.fw.watch(c.d.xpos[c.grip_body][2] - z0)
                return lost[0] or k > len(tr) - 700 and c.push_force() > self.PUSH
            c.go(tr, watch)
            if c.crash or lost[0]:
                self.back = 0.0
                return self.failed('lost on the way')
            self.g, self.back = g, self.UP
            self.marks.pop(0)
            w.put[i] = k
            self.out[i].update(mark=k, why='')
            return 'RELEASE'

        def release(self):
            c, i = self.c, self.g['part']
            c.fw.open(self.g['open'], gentle=True)
            c.settle()
            c.wait(.12)
            self.out[i]['time_s'] = c.d.time - self.t0
            return 'PLAN'
    return scene_model, pick_place, Clear


def table(name, seed, gap=25, sees=SEES, twice=0, mu=MU, verbose=False, record_hz=0, save=None):
    """one table with six tubes. Returns one line for each tube: where it stands at the end"""
    common.select(name, 'shallow')
    scene_model, pick_place, Clear = table_parts()
    tubes, P = make_tubes(seed, mu), places(seed, gap)
    c = pick_place.Cell(seed, record_hz=record_hz, model=scene_model.compile_scene(seed, parts=tubes, table=CELL))
    for (x, y), a, q in zip(P, c.adr, tubes):
        c.d.qpos[a:a + 7] = [x * MM, y * MM, c.info['bins']['source'][2] + q['z1'] + .0002, 1, 0, 0, 0]
    c.wait(.5)
    rng = np.random.default_rng(7000 + seed)
    e, t = SEES * np.sqrt(rng.uniform(size=6)), rng.uniform(0, 2 * math.pi, 6)
    err = np.column_stack([e * np.cos(t), e * np.sin(t)]) * (sees / SEES)
    start = c.d.qpos.copy()
    job = Clear(c, err, bool(twice), verbose).run()
    R = []
    for i, q in enumerate(tubes):
        x, k, o = c.d.xpos[c.pid[i]] / MM, job.w.put.get(i), job.out[i]
        up = c.d.xmat[c.pid[i]][8] > .98
        state = 'on its mark' if k is not None and up else 'fallen' if not up else 'left'
        R.append(dict(hand=name, seed=seed, gap=gap, sees=sees, twice=int(twice), mu=mu, tube=i + 1, D=q['D'], state=state, why='' if state == 'on its mark' else o.get('why') or job.stop,
                      beside_mark_mm=math.dist(x[:2], MARKS[k]) if state == 'on its mark' else float('nan'), dx_mm=x[0] - MARKS[k][0] if state == 'on its mark' else float('nan'), dy_mm=x[1] - MARKS[k][1] if state == 'on its mark' else float('nan'), camera_off_mm=math.hypot(*err[i]), tries=o.get('tries', 0), room_mm=o.get('room_mm', float('nan')),
                      wider_mm=o.get('wider_mm', float('nan')), second_grip=int(o.get('second_grip', 0)), width_off_mm=o.get('width_off_mm', float('nan')), time_s=o.get('time_s', float('nan')), pushed_mm=math.dist(x[:2], P[i]) if state == 'left' else 0.0,
                      total_s=c.d.time - c.t0, stop=job.stop))
    if save:
        np.savez_compressed(save, qpos=np.array(c.rec), t=np.array(c.rec_t), start=start, seed=seed)
    return R


# ---- many runs --------------------------------------------------------------------------------------------------------------------------------
def _one(job):
    f, k = job
    return globals()[f](**k)


def grid(f, hands, **k):
    return [(f, dict(zip(('name', *k), v))) for v in itertools.product(hands, *k.values())]


def run(jobs, path, n=4):
    t = time.time()
    if n > 1:
        with ProcessPoolExecutor(n) as ex:
            R = list(ex.map(_one, jobs, chunksize=max(1, min(8, len(jobs) // (4 * n)))))
    else:
        R = [_one(j) for j in jobs]
    R = [q for r in R for q in (r if isinstance(r, list) else [r])]
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(R[0]))
        w.writeheader()
        for q in R:
            w.writerow({k: round(v, 3) if isinstance(v, float) else v for k, v in q.items()})
    print(f'{path}: {len(R)} runs, {time.time() - t:.0f} s', flush=True)
    return R


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('what', choices=('off', 'pull', 'room', 'table'))
    a.add_argument('--hands', default=','.join(HANDS))
    a.add_argument('--jobs', type=int, default=4)
    a.add_argument('--quick', action='store_true')
    a = a.parse_args()
    hands, out = a.hands.split(','), common.ROOT / ('results_quick' if a.quick else 'results') / 'tubes'
    if a.what == 'off':
        k = dict(D=(40,), e=(0, 8), phi=(0, 30, 60, 90), mu=(MU,)) if a.quick else OFF
        once = [j for j in grid('off', hands, **k) if j[1]['e'] or not j[1]['phi']]
        run(once + [(f, q | dict(twice=1)) for f, q in once if q['e'] and q['mu'] == MU], out / 'off.csv', a.jobs)
    elif a.what == 'pull':
        k = dict(D=(40,), psi=(0, 30, 60, 90), way=('middle', 'end'), mu=(MU,)) if a.quick else PULL
        run(grid('pull', hands, **k) + ([] if a.quick else grid('pull', hands, **PULL_MU)) + grid('pull', hands, **(DOWN | (dict(D=(40,)) if a.quick else {}))), out / 'pull.csv', a.jobs)
    elif a.what == 'room':
        run(grid('room', hands, D=(40,) if a.quick else (20, 40, 60, 80), kind=tuple(FIELDS)), out / 'room.csv', a.jobs)
    else:
        seeds = range(50, 52) if a.quick else TABLES
        jobs = grid('table', hands, seed=seeds, gap=(25,) if a.quick else GAPS)
        if not a.quick:                                                  # controls: the camera is right, a second grip from another side, other friction
            jobs += grid('table', hands, seed=seeds, gap=(25,), sees=(0.0,)) + grid('table', hands, seed=seeds, gap=(35,), twice=(1,)) + grid('table', hands, seed=seeds, gap=(25,), mu=(.2, .6))
        run(jobs, out / 'table.csv', a.jobs)


if __name__ == '__main__':
    main()
