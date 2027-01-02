"""One full run: fill the source bin, then pick every part and put it in the target bin.

  python pick_place.py --gripper link --seed 3               one run, prints the result
  python pick_place.py --gripper rail --bin deep --view      in the live viewer. Bins: shallow, deep, tray

State machine:  PLAN -> APPROACH -> CLOSE -> CARRY -> RELEASE -> PLAN ... -> DONE, and PLAN -> PUSH -> PLAN when nothing can be gripped
CLOSE and CARRY ask the gripper itself (motor torque and angle) if it holds something. If not: open, plan again.
"""
import argparse
import csv
import gzip
import json
import math
import time

import mujoco
import numpy as np

import arm_model
import grasping
import motion
import common
from common import MM, RAD, quat, rot, rotvec
from scene_model import compile_scene

HOME = ((.36, .285, 1.150), 0.0)                       # flange position and tool turn of the ready pose


def columns(keys):
    """names and decimals of the log. Every finger has its own normal and shear force: r and l, or 1 2 3"""
    joints = lambda a, b, n: [(f'{a}{i}_{b}', n) for i in range(1, 7)]
    C = [('t_s', 3), ('state', None), ('pick', None), ('part', None), *joints('q', 'deg', 2), *joints('dq', 'deg_s', 1), *joints('tau', 'Nm', 2),
         ('opening_mm', 2), ('motor_Nm', 3), ('drive_N', 1), *((f'pad_{k}_N', 1) for k in keys), *((f'shear_{k}_N', 1) for k in keys),
         ('part_x_mm', 1), ('part_y_mm', 1), ('part_z_mm', 1), ('part_qw', 3), ('part_qx', 3), ('part_qy', 3), ('part_qz', 3),
         ('flange_fx_N', 1), ('flange_fy_N', 1), ('flange_fz_N', 1), ('flange_tx_Nm', 2), ('flange_ty_Nm', 2), ('flange_tz_Nm', 2),
         *((f'base_f{k}_N', 1) for k in 'xyz'), *((f'base_m{k}_Nm', 1) for k in 'xyz')]
    return [n for n, _ in C], [d for _, d in C]


class Cell:
    """the simulated cell: physics, arm servo, gripper firmware, logger"""
    STOP_N = 80.0                                                  # outside force that stops the arm for good
    REACT, BRAKE = 20, 145                                         # ms: to react, then to stop from 90 deg/s. Together the 165 ms that the maker gives for joint 2
                                                                   # from full speed (180 deg/s), so the arm here stops rather late. Slower moves stop sooner

    def __init__(self, seed, log_hz=25, record_hz=0, viewer=None, model=None, **k):
        self.seed = seed
        self.m, self.info = model or compile_scene(seed, **k)
        self.d = mujoco.MjData(self.m)
        self.hand, self.lim = self.info['hand'], motion.Limits(self.info['limits'])
        m, d = self.m, self.d
        self.parts = self.info['parts']
        self.adr = [m.jnt_qposadr[m.joint(q['name']).id] for q in self.parts]
        self.dof = [m.jnt_dofadr[m.joint(q['name']).id] for q in self.parts]
        self.pid = [m.body(q['name']).id for q in self.parts]
        self.Binv = np.linalg.inv(self.info['base'])
        q0 = np.radians([-83.0, 10, 116, -37, -90, 0])             # arm posture: elbow up, joint 6 near the middle of its range
        T = np.eye(4)
        T[:3, :3], T[:3, 3] = rot('z', HOME[1]) @ np.diag([1., -1, -1]), HOME[0]
        self.home = self.q = arm_model.ik_near(self.Binv @ T, q0)
        d.qpos[:6] = self.q
        for i, a in enumerate(self.adr):                            # waiting on the floor next to the cell
            d.qpos[a:a + 3] = [2.6 + .15 * (i % 4), -1 - .15 * (i // 4), self.parts[i]['half'][2] + .001]
        mujoco.mj_forward(m, d)
        self.drive, self.fw = self.hand.drive(m, d)
        self.kp, self.kv = m.actuator_gainprm[:6, 0].copy(), -m.actuator_biasprm[:6, 2]
        side = lambda n: next((k for k, s in enumerate(self.hand.KEYS) if n.startswith((f'pad_{s}', f'line_{s}', f'end_{s}'))), -1)      # number of the finger, -1 other
        self.pad_of = np.array([side(m.geom(i).name) for i in range(m.ngeom)])
        self.sens = {n: m.sensor(n).adr[0] for n in ('flange_f', 'flange_t', 'base_f', 'base_t')}
        self.grip_body, self.fence = m.body('grip_base').id, [i for i in range(m.ngeom) if m.geom(i).name.startswith('fence_')]
        self.every, self.rec_every = round(1000 / log_hz), round(1000 / record_hz) if record_hz else 0
        self.rows, self.rec, self.rec_t, self.n = [], [], [], 0
        self.state, self.pick, self.part, self.logging = 'FILL', 0, -1, False
        self.viewer, self.peak, self.t0, self.fastest = viewer, {}, 0.0, 0.0
        self.f6, self.t_real, self.crash, self.hard = np.zeros(6), time.time(), False, 0.0
        self.top_acc = [0.0, 0.0]                                    # highest joint acceleration (rad/s2): in moves, and when the arm stops for a contact

    # ---- one millisecond ----
    def tick(self, q=None, qd=None):
        d = self.d
        if q is not None:
            self.q = q
        d.ctrl[:6] = self.q + ((self.kv * qd if qd is not None else 0) + d.qfrc_bias[:6]) / self.kp
        self.fw.step()
        self.drive.update()
        mujoco.mj_step(self.m, d)
        self.n += 1
        if self.logging:
            self.fastest = max(self.fastest, abs(d.qvel[:6]).max())
            if self.part >= 0 and self.state != 'APPROACH':
                self.track()
            if self.n % self.every == 0:
                self.log()
        if self.rec_every and self.n % self.rec_every == 0 and self.logging:
            self.rec.append(d.qpos.astype(np.float32))
            self.rec_t.append(d.time - self.t0)
        if self.viewer and self.n % 16 == 0:
            self.viewer.sync()
            time.sleep(max(0, d.time - (time.time() - self.t_real)))

    def pad_forces(self):
        """normal and shear force at every finger (N): right and left, or 1 2 3"""
        F, d = np.zeros((self.hand.COUNT, 2)), self.d
        side = self.pad_of[d.contact.geom[:d.ncon]].reshape(-1, 2).max(1)
        for i in np.flatnonzero(side >= 0):
            mujoco.mj_contactForce(self.m, d, i, self.f6)
            k = side[i]
            F[k, 0] += self.f6[0]
            F[k, 1] += math.hypot(self.f6[1], self.f6[2])
        return F

    def wrench(self):
        s, a = self.d.sensordata, self.sens
        return s[a['flange_f']:a['flange_f'] + 3], s[a['flange_t']:a['flange_t'] + 3]

    def push_force(self):
        """size of the outside force on the gripper: flange force without the gripper's own weight (N)"""
        up = self.d.xmat[self.grip_body].reshape(3, 3)[2] * self.m.body_subtreemass[self.grip_body] * 9.81
        return float(np.linalg.norm(self.wrench()[0] - up))

    def track(self):
        """peak values of the current pick, at full rate"""
        p = self.peak
        f, t = self.wrench()
        a = dict(flange_N=math.sqrt(f @ f), bend_Nm=math.hypot(t[0], t[1]), twist_Nm=abs(t[2]), thrust_N=abs(self.drive.thrust))
        if self.n % 5 == 0:
            a['pad_N'] = float(self.pad_forces()[:, 0].max())
        for k, v in a.items():
            if v > p.get(k, 0.0):
                p[k] = v

    def log(self):
        d, F = self.d, self.pad_forces()
        a = self.adr[self.part] if self.part >= 0 else None
        o = d.qpos[a:a + 7] if a is not None else np.zeros(7)
        f, t = self.wrench()
        s, k = d.sensordata, self.sens
        self.rows.append([d.time - self.t0, self.state, self.pick, self.parts[self.part]['name'] if self.part >= 0 else '', *np.degrees(d.qpos[:6]), *np.degrees(d.qvel[:6]),
                          *d.actuator_force[:6], self.fw.opening() / MM, self.drive.motor_torque(), self.drive.thrust, *F[:, 0], *F[:, 1],
                          *(o[:3] / MM), *o[3:], *f, *t, *s[k['base_f']:k['base_f'] + 3], *s[k['base_t']:k['base_t'] + 3]])

    # ---- arm and gripper commands ----
    def go(self, traj, watch=None, ready_by=None, left=None):
        """follow a joint path (1 ms steps). watch(k) may return True: brake, then back off 40 ms of path to let go of
        whatever was hit. ready_by: step at which the gripper must have finished its move, left() gives the seconds it
        still needs, the arm slows down for that.
        An outside force above STOP_N stops the arm for good, like a protective stop. Returns True if it got to the end"""
        self.hard = 0.0
        qd = np.gradient(traj, 1e-3, axis=0)
        qa = np.gradient(qd, 1e-3, axis=0)
        n, k, r, brake = len(traj), 0.0, 1.0, 0.0
        at = lambda k: traj[int(k)] * (1 - k % 1) + traj[min(int(k) + 1, n - 1)] * (k % 1)
        stop = lambda: 1 / (self.REACT + self.BRAKE * np.abs(qd[int(k)]).max() * r / math.radians(90))      # share of the speed lost per ms
        while k < n - 1:
            self.tick(at(k), qd[int(k)] * r)
            if watch and not brake and watch(int(k)):
                brake = stop()
            self.hard += (self.push_force() - self.hard) * .1              # 10 ms filter, a short knock does not stop the arm
            if not self.crash and self.hard > self.STOP_N:
                self.crash, brake = True, brake or stop()
            v, a, dr = qd[int(k)], qa[int(k)] * r * r, 0.0
            if brake:
                dr = -brake
            elif ready_by is not None:
                t = left() * 1000
                want = min(1.0, max(.01, (ready_by - k) / t)) if t > 1 else 1.0
                e = np.where(np.abs(v) < 1e-6, 1e-6, v) * 1000                 # r may change by so much that no joint gets over its acceleration limit
                x, y = (-self.lim.a - a) / e, (self.lim.a - a) / e
                dr = min(.003, max(0.0, np.maximum(x, y).min()), max(-.006, min(0.0, np.minimum(x, y).max()), want - r))
            self.top_acc[1 if brake else 0] = max(self.top_acc[1 if brake else 0], np.abs(a + v * dr * 1000).max())
            r += dr
            if brake:
                if r <= 0 and self.crash:
                    return False
                if r <= 0:
                    for j in np.linspace(k, max(0, k - 40), 80):
                        self.tick(at(j))
                    return False
            k += r
        self.tick(traj[-1], qd[-1] * 0)
        return True

    def wait(self, t):
        for _ in range(int(t * 1000)):
            self.tick()

    def settle(self):
        """wait until the gripper has finished its move. Returns 2 if it holds something, 3 if it reached its target"""
        while self.fw.obj == 0:
            self.tick()
        return self.fw.obj

    def tool(self):
        """commanded flange pose (R, p) in the world"""
        T = self.info['base'] @ arm_model.fk(self.q)
        return T[:3, :3], T[:3, 3]

    def in_hand(self, i):
        """part pose in the gripper frame, from the simulation (only used to judge the result)"""
        d = self.d
        R, p = d.xmat[self.grip_body].reshape(3, 3), d.xpos[self.grip_body]
        return R.T @ d.xmat[self.pid[i]].reshape(3, 3), R.T @ (d.xpos[self.pid[i]] - p)

    def where(self, i):
        """which bin a part is in, or 'outside'"""
        x = self.d.xpos[self.pid[i]]
        for k, c in self.info['bins'].items():
            a, b = np.array(self.info['box'][k]['outer']) / 2 * MM
            if abs(x[0] - c[0]) < a and abs(x[1] - c[1]) < b and x[2] > c[2] - .005:
                return k
        return 'outside'

    # ---- filling the source bin ----
    def fill(self):
        rng, d, m = np.random.default_rng(self.seed), self.d, self.m
        c = self.info['bins']['source']
        box = self.info['box']['source']
        a, b = np.array(box['outer']) / 2 * MM
        if common.BIN == 'tray':
            return self.lay_out(rng, c, box)
        if common.GRIPPER != 'first_design':
            return self.same_pile()

        def drop(i):
            k, v = self.adr[i], self.dof[i]
            q = rng.normal(size=4)
            top = max([d.xpos[self.pid[j]][2] for j in range(len(self.parts)) if self.where(j) == 'source'] + [c[2]])
            d.qpos[k:k + 3] = c[0] + rng.uniform(-1, 1) * (a - .045), c[1] + rng.uniform(-1, 1) * (b - .045), max(top + .05, c[2] + .07)
            d.qpos[k + 3:k + 7] = q / np.linalg.norm(q)
            d.qvel[v:v + 6] = 0

        for i in rng.permutation(len(self.parts)):
            drop(i)
            self.wait(.30)
        for rnd in range(8):
            self.wait(.3)
            t = np.arange(900) * 1e-3                                # shake the bin level, like a person would
            for g in np.column_stack([3.2 * np.sin(2 * np.pi * 4 * t), 2.6 * np.sin(2 * np.pi * 5 * t + 1), -9.81 + 0 * t]) * [1, 1, 1]:
                m.opt.gravity[:] = g
                self.tick()
            m.opt.gravity[:] = 0, 0, -9.81
            self.wait(.8)
            bad = [i for i in range(len(self.parts)) if self.where(i) != 'source' or
                   d.xpos[self.pid[i]][2] - c[2] > (box['height'] + 22) * MM or
                   abs(d.xpos[self.pid[i]][0] - c[0]) > a - .004 or abs(d.xpos[self.pid[i]][1] - c[1]) > b - .004]
            if not bad:
                break
            for i in bad:
                drop(i)
                self.wait(.35)
        for g in self.fence:
            m.geom_contype[g] = m.geom_conaffinity[g] = 0
        self.wait(.3)

    def same_pile(self):
        """the pile that the first design gets with this seed. Falling parts end up centimetres away as soon as anything else in the model
        is different, so the pile is made once with the model of the first design and copied"""
        own, d = common.GRIPPER, self.d
        try:
            common.GRIPPER = 'first_design'
            other = Cell(self.seed)
            other.fill()
        finally:
            common.GRIPPER = own
        for a, v, a2, v2 in zip(self.adr, self.dof, other.adr, other.dof):
            d.qpos[a:a + 7], d.qvel[v:v + 6] = other.d.qpos[a2:a2 + 7], other.d.qvel[v2:v2 + 6]
        for g in self.fence:
            self.m.geom_contype[g] = self.m.geom_conaffinity[g] = 0
        self.wait(.3)

    def lay_out(self, rng, c, box):
        """tray: every small part lies alone in a field of 4 x 3, turned by any angle"""
        d = self.d
        X = [(x, y) for x in (-.0675, -.0225, .0225, .0675) for y in (-.042, 0, .042)]
        for i, k in zip(rng.permutation(len(self.parts)), range(12)):
            q, a, t = self.parts[i], self.adr[i], rng.uniform(0, math.pi)
            R = rot('z', t) @ (rot('y', math.pi / 2) if q['lying'] else np.eye(3))
            d.qpos[a:a + 3] = c[0] + X[k][0] + rng.uniform(-.005, .005), c[1] + X[k][1] + rng.uniform(-.005, .005), c[2] + box['floor'] * MM + (q['r'] if q['lying'] else q['half'][2]) + .0005
            d.qpos[a + 3:a + 7] = quat(R)
            d.qvel[self.dof[i]:self.dof[i] + 6] = 0
        self.wait(.5)
        for g in self.fence:
            self.m.geom_contype[g] = self.m.geom_conaffinity[g] = 0
        self.wait(.3)


def traj_z(c, traj, every=20):
    """flange height along a joint path"""
    k = np.arange(0, len(traj), every)
    z = [(c.info['base'] @ arm_model.fk(traj[i]))[2, 3] for i in k]
    return np.interp(np.arange(len(traj)), k, z)


class Picker:
    """the state machine"""
    TRIES = 3
    HEIGHTS = (.012, .022, .034, .048, .064, .082)                  # m above the bin rim, tried in this order
    PUSH, PUSHES = 30.0, 12                                         # force (N) that stops a move, most pushes in one run

    def __init__(self, cell, verbose=False):
        self.c, self.w = cell, grasping.World(cell.m, cell.info)
        self.picks, self.avoid, self.tries, self.verbose = [], [], [0] * len(cell.parts), verbose
        self.skip, self.g, self.last, self.spot, self.back = {}, None, None, None, 0.0
        self.stop, self.pushes, self.moved, self.again, self.climbs = '', [], False, 0, 0

    def say(self, *a):
        if self.verbose:
            print(f'{self.c.d.time - self.c.t0:7.2f}', *a)

    def run(self, max_time=600):
        c = self.c
        c.state, c.t0, c.logging = 'PLAN', c.d.time, True
        while c.state != 'DONE' and c.d.time - c.t0 < max_time:
            c.state = getattr(self, c.state.lower())()
        c.part = -1
        if not c.crash:
            self.go_home()
        c.wait(.3)
        return self

    def crashed(self):
        """the arm stopped because it hit something. A person has to look at it, so the run ends here"""
        c = self.c
        self.stop = 'arm stopped, hit something'
        if c.state != 'PUSH':
            self.rec['t_end'] = c.d.time - c.t0
            self.finish('fail', self.stop)
        return 'DONE'

    def look(self, longest=2.0):
        """wait until nothing moves in the source bin any more, then take over the poses"""
        c = self.c
        for _ in range(int(longest / .05)):
            v = [c.d.qvel[k:k + 6] for i, k in enumerate(c.dof) if c.where(i) == 'source']
            if all(np.linalg.norm(x[:3]) < .004 and np.linalg.norm(x[3:]) < .15 for x in v):
                break
            c.wait(.05)
        self.w.sync(c.d)

    # ---- states ----
    def plan(self):
        """choose the next part and grip from the known poses"""
        c, w = self.c, self.w
        c.part = -1
        self.look()
        todo = [i for i in range(len(c.parts)) if c.where(i) == 'source' and self.tries[i] < self.TRIES]
        if not todo:
            self.stop = 'bin empty' if all(c.where(i) != 'source' for i in range(len(c.parts))) else 'parts given up'
            return 'DONE'
        if self.choose(todo):
            return 'APPROACH'
        if np.abs(c.q - c.home).max() > .01 and (self.go_home() or self.climb() and self.go_home()):      # second look from the ready pose
            self.look()
            if self.choose(todo):
                return 'APPROACH'
        if self.choose(todo, covered=True):                          # nothing else is free: also take a part with another part on it
            return 'APPROACH'
        self.stop = 'no free grip'
        return 'PUSH' if len(self.pushes) < self.PUSHES else 'DONE'

    def choose(self, todo, covered=False):
        """find a grip with a clear way in and a free spot in the target bin. True if there is one"""
        c, w = self.c, self.w
        ban, seen = set(), None
        for room in np.repeat(w.box.get('finger_gap_mm', c.info['limits']['finger_gap_mm']), 2) * MM:      # second choice: tighter gaps to the parts next to it
            if seen == (room, len(ban)):                             # nothing new to look at
                continue
            seen = (room, len(ban))
            w.sync(c.d)
            for g in w.plan_pick([i for i in todo if i not in ban], c.q, self.avoid, room=room, covered=covered):
                q = c.parts[g['part']]
                for up in self.HEIGHTS:                              # lowest travel height that is clear
                    w.sync(c.d)
                    tr = w.route(c.q, c.tool(), w.come_in(g), self.back, .055, w.rim + max(w.tip_z(g['open']), w.tip_z(c.fw.opening()) if self.w.hand.name != 'first_design' else 0) + up, g['open'], slow_end=.045 if g['brush'] else .022, lim=c.lim, now=c.fw.opening())
                    if tr is not None:
                        g['traj'] = tr
                        break
                if 'traj' not in g:
                    continue
                bad = []
                for _ in range(3):                                   # a spot that can also be reached with the part in hand
                    w.sync(c.d)
                    spot = w.plan_place(g, g['q'], bad)
                    if spot is None or self.way_over(g, spot, g['q'], w.flange(g)) is not None:
                        break
                    bad.append(spot['P'][:2])
                    spot = None
                if spot is None:
                    ban.add(g['part'])
                    continue
                w.sync(c.d)
                self.g, self.spot = g, spot
                c.pick += 1
                self.tries[g['part']] += 1
                self.rec = dict(seed=c.seed, pick=c.pick, part=q['name'], attempt=self.tries[g['part']], t_start=c.d.time - c.t0, width_mm=g['w'] / MM, mass_g=q['mass'] * 1000,
                                mu=q['mu'], force_set_N=w.hand.force(q), tilt_deg=math.degrees(math.acos(min(1, -g['a'][2]))), offset_mm=g['off'] / MM, gap_mm=g['gap'] / MM,
                                result='', cause='')
                return True
        return False

    def way_over(self, g, s, q0, T0):
        """arm path from the grip to the place spot with the part in hand, None if there is none"""
        c, w = self.c, self.w
        w.sync(c.d)
        Rh, ph = s['Rh'], s['ph']
        Rf, pf = T0
        below = max(0.0, grasping.lowest(c.parts[g['part']], Rf @ Rh) - (Rf @ ph)[2] - w.tip_z(g['w']))       # part sticking out under the tips
        for up in self.HEIGHTS:
            w.sync(c.d)
            tr = w.route(q0, T0, (s['R'], s['p']), .045, .045, w.rim + below + w.tip_z(g['w']) + up, g['w'], held=(g['part'], Rh, ph), slow_end=.016, lim=c.lim)
            if tr is not None:
                return tr

    def climb(self):
        """no clear way out from here, for example after a grip was lost low in the bin and the open fingers stand close to
        something: go straight up over the rim, slowly, and stop at 30 N"""
        c, w = self.c, self.w
        w.sync(c.d)
        R, p = c.tool()
        top = w.rim + w.tip_z(c.fw.opening()) + .03
        if p[2] > top - .002:
            return False
        P, Rs, S = motion.sample([motion.Way(p, R), motion.Way([p[0], p[1], top], R, slow=.05)])
        Q = motion.follow(P, Rs, c.q, w.Binv)
        if Q is None:
            return False
        lim = motion.Limits(c.info['limits'])
        lim.vt = .08
        c.go(motion.timing(Q, P, S, lim), lambda k: c.push_force() > self.PUSH)
        self.back = 0.0
        self.climbs += 1
        self.say('climbed out')
        return not c.crash

    def go_home(self):
        """back to the ready pose"""
        c = self.c
        self.w.sync(c.d)
        tr = self.w.route(c.q, c.tool(), (rot('z', HOME[1]) @ np.diag([1., -1, -1]), np.array(HOME[0])), self.back, 0, HOME[0][2], c.fw.opening(), lim=c.lim)
        if tr is None:
            return False
        c.go(tr)
        self.back = 0.0
        return True

    def way_in(self, h):
        """arm path to the start of a push, None if there is none"""
        c, w = self.c, self.w
        for up in self.HEIGHTS:
            w.sync(c.d)
            tr = w.route(c.q, c.tool(), (h['R'], h['p']), self.back, .05, w.rim + max(w.tip_z(0), w.tip_z(c.fw.opening()) if w.hand.name != 'first_design' else 0) + up, 0.0, lim=c.lim, now=c.fw.opening())
            if tr is not None:
                return tr

    def push(self):
        """nothing free: push a part with closed fingers, then look again"""
        c, w = self.c, self.w
        w.sync(c.d)
        todo = [i for i in range(len(c.parts)) if c.where(i) == 'source' and self.tries[i] < self.TRIES]
        used = [(i, f if far < 10 else f + math.pi) for i, f, n, far in self.pushes if n == c.pick]      # no use: same push again, or straight back
        tr = None
        while tr is None:                                             # the best push that the arm can also get to
            w.sync(c.d)
            h = w.plan_push(todo, c.q, used) if len(used) < 20 else None
            if h is None:
                return 'DONE'
            used.append((h['part'], h['f']))
            tr = self.way_in(h)
        c.part = h['part']
        x0 = c.d.xpos[c.pid[h['part']]].copy()
        there = self.travel(tr, 0.0)
        Q = motion.follow(h['P'], h['Rs'], c.q, w.Binv) if there else None
        if Q is not None:
            lim = motion.Limits(c.info['limits'])
            lim.vt = .04
            c.go(motion.timing(Q, h['P'], np.zeros(len(Q), bool), lim), lambda k: c.push_force() > self.PUSH)
        if c.crash:
            return self.crashed()
        self.back = .05 if there else max(.03, .05 - (c.tool()[1][2] - h['p'][2]))
        self.avoid.clear()                                            # things have moved
        far = float(np.linalg.norm(c.d.xpos[c.pid[h['part']]] - x0) / MM)
        self.pushes.append((h['part'], h['f'], c.pick, far))
        self.say('push', c.parts[h['part']]['name'], f"towards {math.degrees(h['f']):.0f} deg, it moved {far:.0f} mm")
        return 'PLAN'

    def travel(self, traj, w):
        """drive to a grip or push start. The opening changes above the bins, the lowering is guarded. Right before
        it goes down it looks again: if a part in the bin has moved by more than 2 mm it stops, and the plan is made again"""
        c = self.c
        n, sent = len(traj), [False]
        inside = [i for i in range(len(c.parts)) if c.where(i) == 'source']
        x0 = {i: (c.d.xpos[c.pid[i]].copy(), c.d.xmat[c.pid[i]].copy()) for i in inside}
        self.moved = False

        def watch(k):
            if not looked[0] and k >= low - 150:
                looked[0] = True
                self.moved = any(np.linalg.norm(c.d.xpos[c.pid[i]] - x) > .002 or np.abs(c.d.xmat[c.pid[i]] - R).max() > .10 for i, (x, R) in x0.items())
                if self.moved:
                    return True
            if not sent[0] and k % 10 == 0 and (self.free() or k > low - 40):
                c.fw.open(w)
                sent[0] = True
            return k > n - 1200 and c.push_force() > self.PUSH      # something is in the way
        z, looked = traj_z(c, traj), [False]
        deep = max(.058, self.w.rims['source'] + .003 - (z[-1] - self.w.tip_z(w)))      # from here on the fingers are in the bin
        low = int(np.flatnonzero(z > z[-1] + min(deep, .9 * (z[n // 3:].max() - z[-1])))[-1])        # last point above the bin
        return c.go(traj, watch, ready_by=low, left=lambda: c.fw.time_left() if sent[0] else c.fw.time_for(w))

    def free(self):
        """True if the fingertips are above the bin rim and above every part near the tool"""
        c = self.c
        p = c.d.xpos[c.grip_body]
        top = self.w.rims['source']
        for i, q in enumerate(c.parts):
            x = c.d.xpos[c.pid[i]]
            if math.hypot(x[0] - p[0], x[1] - p[1]) < .10:
                top = max(top, x[2] + grasping.lowest(q, c.d.xmat[c.pid[i]].reshape(3, 3), -grasping.DOWN))
        return p[2] - self.w.tip_z(c.fw.opening()) > top + .003

    def approach(self):
        c = self.c
        c.part, c.peak = self.g['part'], {}
        self.say('pick', c.pick, self.rec['part'], f"w {self.g['w'] / MM:.0f} gap {self.g['gap'] / MM:.1f} tilt {self.rec['tilt_deg']:.0f}")
        if not self.travel(self.g['traj'], self.g['open']):
            if c.crash:
                return self.crashed()
            if self.moved:                                             # not a pick yet, so it is not counted as a try
                self.back, self.tries[self.g['part']], c.pick = 0.0, self.tries[self.g['part']] - 1, c.pick - 1
                self.again += 1
                self.say('    a part has moved, plan again')
                return 'PLAN'
            self.back = max(.03, .055 - (c.tool()[1][2] - self.w.come_in(self.g)[1][2]))
            self.rec['open_at_stop_mm'] = c.fw.opening() / MM
            self.rec['short_mm'] = (c.tool()[1][2] - self.w.come_in(self.g)[1][2]) / MM
            if self.rec['short_mm'] > 5:
                self.pre = self.part_xyz()
                return self.failed('blocked on the way down')
        while c.fw.obj == 0:
            c.tick()
        self.pre = self.part_xyz()
        return 'CLOSE'

    def part_xyz(self):
        return self.c.d.xpos[self.c.pid[self.g['part']]].copy()

    def close(self):
        """squeeze, then judge from the gripper's own state"""
        c, q = self.c, self.c.parts[self.g['part']]
        t = c.d.time
        c.fw.grip(c.hand.force(q), self.g['w'])
        flag = c.settle()
        self.rec['close_s'] = c.d.time - t
        c.wait(.08)
        w = c.fw.opening()
        ok = flag == 2 and abs(c.fw.width() - self.g['w']) < c.hand.WIDTH_TOL      # the encoder must read what this part should give
        self.rec.update(opening_mm=w / MM, pad_N=float(c.pad_forces()[:, 0].mean()), flag=flag)
        self.hold0 = c.in_hand(self.g['part'])
        self.back = .055
        if not ok:
            return self.failed('closed on nothing' if flag == 3 else 'wrong width')
        return 'CARRY'

    def carry(self):
        """lift, travel, lower. The gripper watches its grip all the way"""
        c, g = self.c, self.g
        q = c.parts[g['part']]
        R, p = c.in_hand(g['part'])                                    # second look: how the part really sits in the hand
        self.rec['shift_mm'] = float(np.linalg.norm(p - self.spot['ph']) / MM)
        self.w.sync(c.d)
        spot = self.w.plan_place(g, c.q, held=(R, p))
        tr = spot and self.way_over(g, spot, c.q, c.tool())
        if tr is None:                                                 # the spot from before the pick was reachable
            tr = self.way_over(g, self.spot, c.q, c.tool())
        else:
            self.spot = spot
        if tr is None:
            return self.failed('no way to the target')
        self.rec['lift_t'] = c.d.time - c.t0
        z0, xy0 = c.d.xpos[c.grip_body][2], c.d.xpos[c.grip_body][:2].copy()
        c.fw.watch_start(c.hand.force(q))
        st = dict(lost=False, down=False, stuck=False)

        def watch(k):
            if math.dist(c.d.xpos[c.grip_body][:2], xy0) < .015 and k < len(tr) - 700 and c.push_force() > self.PUSH + q['mass'] * 9.81:      # another part or the bin holds it back
                st['stuck'] = True
                return True
            st['lost'] = st['lost'] or c.fw.watch(c.d.xpos[c.grip_body][2] - z0)      # every lift goes at least 45 mm up
            st['down'] = k > len(tr) - 700 and c.push_force() > self.PUSH + q['mass'] * 9.81        # touches down early: let go here
            return st['lost'] or st['down']

        done = c.go(tr, watch)
        if c.crash:
            return self.crashed()
        c.wait(.04)
        if st['stuck']:
            self.back = max(.01, .055 - (c.d.xpos[c.grip_body][2] - z0))
            return self.failed('stuck on the way up')
        if st['lost']:
            self.back = 0.0
            return self.failed('slipped out')
        self.back = .045
        self.hold1 = c.in_hand(g['part'])
        R0, p0 = self.hold0
        R1, p1 = self.hold1
        self.rec.update(held_x_mm=p1[0] / MM, held_y_mm=p1[1] / MM, held_z_mm=p1[2] / MM, slip_mm=float(np.linalg.norm(p1 - p0) / MM), turn_deg=float(np.degrees(np.linalg.norm(rotvec(R0.T @ R1)))), pad_end_N=float(c.pad_forces()[:, 0].mean()))
        return 'RELEASE'

    def release(self):
        c, g, s = self.c, self.g, self.spot
        c.fw.open(s['open'], gentle=True)
        c.settle()
        c.wait(.12)
        here = c.where(g['part'])
        moved = np.linalg.norm(self.part_xyz()[:2] - s['P'][:2]) / MM
        self.rec.update(t_end=c.d.time - c.t0, place_error_mm=float(moved))
        if here == 'target':
            self.finish('ok', '')
        else:
            self.finish('fail', 'dropped on the way')
        return 'PLAN'

    def failed(self, cause):
        """open again and get ready for another try"""
        c, g = self.c, self.g
        c.state = 'RETRY'
        self.avoid.append((g['part'], g['u'].copy(), g['c'].copy()))
        if not cause.startswith('blocked'):
            c.fw.open(min(c.hand.MAX, g['w'] + .02))
            c.settle()
        c.wait(.2)
        self.rec['t_end'] = c.d.time - c.t0
        here = c.where(g['part'])
        self.finish('fail', cause + {'outside': ', fell outside', 'target': ', fell into the second bin'}.get(here, ''))
        return 'PLAN'

    def finish(self, result, cause):
        c = self.c
        r = self.rec
        r.update(result=result, cause=cause, cycle_s=r['t_end'] - r['t_start'], **{f'peak_{k}': v for k, v in c.peak.items()})
        self.picks.append(r)
        self.say('   ', result, cause, f"cycle {r['cycle_s']:.1f} s, pad {r.get('pad_N', 0):.0f} N, slip {r.get('slip_mm', float('nan')):.2f} mm, bend {r.get('peak_bend_Nm', 0):.2f} N m")


def run(seed, verbose=False, save=None, record_hz=0, log_hz=25, viewer=False):
    """a full run. Returns (summary dict, list of picks)"""
    t = time.time()
    cell = Cell(seed, record_hz=record_hz, log_hz=log_hz)
    if viewer:
        import mujoco.viewer
        cell.viewer = mujoco.viewer.launch_passive(cell.m, cell.d)
    cell.fill()
    start = cell.d.qpos.copy()
    p = Picker(cell, verbose).run()
    n = len(cell.parts)
    end = [cell.where(i) for i in range(n)]
    ok = [r for r in p.picks if r['result'] == 'ok']
    own, name = {r['part'] for r in ok}, [q['name'] for q in cell.parts]      # parts that were moved by a grip of their own
    S = dict(seed=seed, parts=n, moved=end.count('target'), own_grip=sum(e == 'target' and k in own for e, k in zip(end, name)), left=end.count('source'), outside=end.count('outside'), attempts=len(p.picks), good=len(ok), pushes=len(p.pushes), replans=p.again, climbs=p.climbs,
             time_s=round(cell.d.time - cell.t0, 2), top_joint_speed_deg_s=round(math.degrees(cell.fastest), 1),
             top_joint_acc_deg_s2=round(math.degrees(cell.top_acc[0])), top_stop_acc_deg_s2=round(math.degrees(cell.top_acc[1])), stop=p.stop, left_parts=' '.join(k for e, k in zip(end, name) if e != 'target'),
             came_along=' '.join(k for e, k in zip(end, name) if e == 'target' and k not in own),
             wall_s=round(time.time() - t, 1), steps=cell.n)
    if save:
        save.mkdir(parents=True, exist_ok=True)
        with gzip.open(save / f'log_seed{seed:03d}.csv.gz', 'wt', newline='', compresslevel=9) as f:
            w = csv.writer(f)
            names, digits = columns(cell.hand.KEYS)
            w.writerow(names)
            for r in cell.rows:
                w.writerow([v if k is None else f'{v:.{k}f}'.rstrip('0').rstrip('.') for v, k in zip(r, digits)])
        if record_hz:
            np.savez_compressed(save / f'replay_seed{seed:03d}.npz', qpos=np.array(cell.rec), t=np.array(cell.rec_t), start=start,
                                picks=json.dumps(p.picks), seed=seed)
    return S, p.picks


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--seed', type=int, default=0)
    a.add_argument('--gripper', default=common.GRIPPER)
    a.add_argument('--bin', default=common.BIN, choices=('shallow', 'deep', 'tray'))
    a.add_argument('--view', action='store_true')
    a = a.parse_args()
    common.select(a.gripper, a.bin)
    s, picks = run(a.seed, verbose=True, viewer=a.view)
    print(json.dumps(s, indent=1))
