"""Motor, transmission, springs and controller of the OLGA grippers.

Drive       the AK45-10 turns the cam disc (Link) or the pinion (Rail, Iris). What it turns moves all fingers through play and a
            stiffness, both ways: a finger that is pushed also pushes back on the motor. Closing springs act on every finger.
Opening     two fingers: the way between the pads. Three fingers: the diameter of the round part that fits between them. A finger moves half of
            it, so n fingers that press with F each need the motor torque F * n/2 * slope. n/2 is called self.pairs here: 1 or 1.5.
Controller  the same thinking as software/firmware_ak (lib/grip_control, described in CONTROL.md there), ready state only: planned
            move, contact seen from the motor torque, force ramp, hold, part lost. It only knows angle, speed and torque of the motor.
            Homing, faults and temperature are left out. The gripper is taken as homed.
Units inside: rad, N m, mm and N for the controller as in the firmware, metres for MuJoCo."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

MM = 1e-3
# CubeMars AK45-10 V3.0 KV75, maker page: rotor 157.33 g cm2, 10:1, 150 rpm without load, 7 N m peak
ROTOR, PEAK, NO_LOAD = 157.33e-7 * 100, 7.0, 15.7
LOSS = 2.18                                            # W per (N m)^2, as in the firmware
TORQUE_MAX = 3.0                                       # N m, the firmware never asks for more


class Table:
    """smooth curve through points, fast to read, without waves between the points. Straight on outside of them"""
    def __init__(self, x, y, n=1200):
        x, y = np.asarray(x, float), np.asarray(y, float)
        if x[0] > x[-1]:
            x, y = x[::-1], y[::-1]
        c, g = PchipInterpolator(x, y) if len(x) > 3 else (lambda q: np.interp(q, x, y)), np.linspace(x[0], x[-1], n + 1)
        self.a, self.k, self.n = x[0], n / (x[-1] - x[0]), n
        self.y, self.s = c(g).tolist(), np.gradient(c(g), g, edge_order=2).tolist()

    def both(self, x):
        """value and slope"""
        t = (x - self.a) * self.k
        i = int(t) if t > 0 else 0
        if i >= self.n:
            i = self.n - 1
        f = t - i
        if f < 0 or f > 1:                                             # outside: straight on
            j = 0 if f < 0 else self.n
            return self.y[j] + self.s[j] * (t - j) / self.k, self.s[j]
        return self.y[i] + (self.y[i + 1] - self.y[i]) * f, self.s[i] + (self.s[i + 1] - self.s[i]) * f

    def __call__(self, x):
        return self.both(x)[0]


class Gearing:
    """motor angle (rad) to opening (mm), slope (mm/rad) and spring force on each finger (N), and back"""
    def __init__(self, J):
        g = J['bodies'][J['motor']]['joint']['curve']
        self.table = Table(np.radians(g), J['opening'])
        way = np.linspace(*np.radians([g[0], g[-1]]), 4000)
        at = np.maximum.accumulate([self.table(q) for q in way]) + np.arange(4000) * 1e-9
        self.back = lambda x: float(np.interp(x, at, way)) + (min(x - at[0], 0.0) + max(x - at[-1], 0.0)) / 30      # motor angle for an opening
        o, f = np.array(J['motion']['spring'], float).T
        self.springs, self.eff = Table(o, f), J['motion']['efficiency']
        o, t = np.array(J['motion']['torque_limit'], float).T
        self.limit = Table(o, t) if len(o) > 1 else (lambda x: float(t[0]))
        self.top = float(J['opening'][-1])


class Drive:
    def __init__(self, m, d, J, play=None):
        self.m, self.d, self.J, self.g = m, d, J, Gearing(J)
        M = J['motion']
        j = m.joint('motor').id
        self.q, self.v = m.jnt_qposadr[j], m.jnt_dofadr[j]
        self.half = Table(self.g.table.a + np.linspace(0, 1, 400) * self.g.table.n / self.g.table.k, [self.g.table(a) / 2 * MM for a in self.g.table.a + np.linspace(0, 1, 400) * self.g.table.n / self.g.table.k])
        self.side = []
        self.keys = list(J['finger'])                                  # 'r', 'l' or '1', '2', '3'
        for s in self.keys:
            b = J['drive_joint'][s]
            c = J['bodies'][b]['joint']
            k = m.joint(f'drive_{s}').id
            x = np.array(c['curve']) * (MM if c['kind'] == 'slide' else math.pi / 180)
            self.side.append((m.jnt_qposadr[k], m.jnt_dofadr[k], Table(x, np.array(J['opening']) / 2 * MM)))      # joint value to way of one finger
        self.play = (M['play_mm'] if play is None else play) * MM / 2
        o, k = np.array(M['stiffness'], float).T
        self.k = Table(o, k * 1000)
        mass = sum(b['mass_g'] for b in J['bodies'].values() if b['side'] == self.keys[0]) / 1000
        self.c = 2 * .15 * math.sqrt(float(np.max(k)) * 1000 * mass)   # 15 % of critical, assumed
        self.drag, self.eta = M['drag_Nm'], M['efficiency']
        self.a = m.actuator('motor').id
        self.push, self.load, self.thrust = [0.0] * len(self.keys), 0.0, 0.0       # N that the motor puts on each finger (+ = closing), N m that comes back to it
        self.torque = 0.0
        self.springs_on = True

    def update(self):
        """call before every mj_step"""
        d = self.d
        h, slope = self.half.both(d.qpos[self.q])
        w = d.qvel[self.v]
        o = 2000 * h
        k, back = self.k(o), 0.0
        for i, (q, v, tab) in enumerate(self.side):
            x, r = tab.both(d.qpos[q])
            e = x - h
            pen, f = abs(e) - self.play, 0.0
            if pen > 0:
                s = 1.0 if e > 0 else -1.0
                f = -s * max(0.0, k * pen + s * self.c * (d.qvel[v] * r - w * slope))
            self.push[i] = -f
            back -= f
            F = f - (self.g.springs(2000 * x) if self.springs_on else 0.0)
            d.qfrc_applied[v] = F * r
        self.load = back * slope
        self.thrust = sum(self.push) / len(self.push) + self.g.springs(o)          # force on one pad when the fingers stand still, N
        d.qfrc_applied[self.v] = self.load
        self.m.dof_frictionloss[self.v] = self.drag + (1 - self.eta) * abs(self.load)

    def set(self, T):
        """motor torque (N m at the output, + = opening) inside what the motor can do"""
        w = self.d.qvel[self.v]
        up, dn = PEAK * min(1.0, 1 - w / NO_LOAD), -PEAK * min(1.0, 1 + w / NO_LOAD)
        self.torque = min(max(T, dn), up)
        self.d.ctrl[self.a] = self.torque

    def motor_torque(self):
        return self.torque


MOVING, STANDING, PRESSING, GRIPPING = 'moving', 'standing', 'pressing', 'gripping'
clamp = lambda x, lo, hi: lo if x < lo else hi if x > hi else x


class Controller:
    """see lib/grip_control/src/controller.cpp. Names and numbers are those of 25 December 2026, 11:13. from_cad.py puts newer numbers in.
    Not here: slowly near the stops of OLGA Link and OLGA Rail (below 5 mm and at the open end), homing, parking, heat"""
    DT = .001
    BAND, PRESS_DAMP, OBSERVER, LATENCY = 100.0, 1.3, 250.0, .002
    CONTACT_N, CONTACT_MS, MOVE_N, PEAK_PER_SPEED = 4.0, 2, 15.0, .30
    MIN_V, MAX_V, MIN_F, MAX_F, ACC = 10.0, 125.0, 5.0, 100.0, 1250.0      # mm/s of one finger, N, mm/s2
    SLOW_ZONE, RAMP, EMPTY, LOST = 6.0, 400.0, 1.0, 1.5
    GRIP_V = 50.0                                                          # mm/s of one finger when it closes on a part, the default of the firmware
    MIN_SLOPE = 6.0                                                        # mm/rad
    PAD_K = 20.0                                                           # N/mm of one finger, the estimate in the firmware. It sets the damping and what counts as lost
    AMPS, AVERAGE, VOLT, STANDBY, BRAKE_W = 1.0, .6, 24.0, 3.0, 2.0

    def __init__(self, drive, amps=None):
        J = drive.J
        self.dr, self.g = drive, drive.g
        self.AMPS = amps or self.AMPS
        for k, v in J.get('controller', {}).items():                         # numbers that from_cad.py read from the firmware. Studies without them keep the ones above
            if getattr(Controller, k) == FIRST[k]:                          # a test may have changed one on purpose
                setattr(self, k, v)
        self.pairs = len(drive.keys) / 2
        self.mass = sum(b['mass_g'] for b in J['bodies'].values() if b['side'] == drive.keys[0]) / 1000
        self.rotor = ROTOR + J['bodies'][J['motor']].get('about_axis', 0.0)
        self.friction = drive.drag
        self.K = Table(*np.array(J['motion']['stiffness'], float).T)       # the calculated one of this hand, only the robot program uses it: see width()
        q = J['motion'].get('speed_limit')                                 # only OLGA Iris has one: dict(rpm, near_mm, near_rpm). Its printed teeth must not hit the stops fast
        self.fast = (lambda o: 1e3) if not q else lambda o: (q['rpm'] if q['near_mm'] < o < self.g.top - q['near_mm'] else q['near_rpm']) * math.pi / 30
        self.open_max = J['motion'].get('open_limit', TORQUE_MAX)          # N m, the most it may open with. Only OLGA Iris has a lower one
        self.steepest = max(self.g.table.both(a)[1] for a in np.linspace(self.g.back(0.0), self.g.back(self.g.top), 60))
        self.motion, self.contact, self.reason = STANDING, 3, ''
        self.goal = dict(opening=0.0, speed=50.0, force=30.0, expected=None)
        self.plan_at = self.plan_v = self.plan_a = 0.0
        self.obs = self.outside = self.calm = self.force_now = self.contact_at = self.grip_at = self.hit = 0.0
        self.sign, self.relax, self.lost, self.power = 1.0, False, False, True
        self.ms = self.still = self.stall = self.moved = self.done = 0
        self.cmd = (0.0, 0.0, 0.0, 0.0, 0.0)
        self.used, self.amps_now = 0.0, 0.0
        self.energy = 0.0
        self.read()
        self.plan_at = self.o
        self.obj = 3

    # ---- measuring
    def read(self):
        d, dr = self.dr.d, self.dr
        self.angle, self.closing = d.qpos[dr.q], -d.qvel[dr.v]
        self.o, s = self.g.table.both(self.angle)
        self.slope = max(s, self.MIN_SLOPE)                                # OLGA Link: the cam disc runs out flat into its parking place
        self.calm += .05 * (self.closing - self.calm)
        self.push = -dr.torque
        arm = self.slope * .0005
        self.J = self.rotor + 2 * self.pairs * self.mass * arm * arm
        self.spring = self.g.springs(self.o) * self.pairs * self.slope * .001      # N m

    def torque_for(self, F):
        """N m for F on each pad, with the losses of the way"""
        return F * self.pairs * self.slope * .001 / self.g.eff

    def force_of(self, T):
        return T * 1000 * self.g.eff / (self.pairs * self.slope)

    def observe(self):
        """force that somebody puts against closing, from the torque balance of the rotor"""
        applied, m = self.push + self.spring, clamp(abs(self.closing) / .3, 0.0, 1.0)
        drag = m * math.copysign(self.friction, self.closing) + (1 - m) * clamp(applied, -self.friction, self.friction)
        self.obs += (applied - drag - self.outside) * self.DT
        self.outside = self.OBSERVER * (self.obs - self.J * self.closing)

    # ---- commands
    def go(self, opening, speed, force, expected=None):
        self.goal = dict(opening=clamp(opening, 0.0, self.g.top), speed=clamp(speed, self.MIN_V, self.MAX_V), force=clamp(force, self.MIN_F, self.MAX_F), expected=expected)
        if self.motion in (PRESSING, GRIPPING) and self.goal['opening'] < self.o + .5:
            return                                                         # only the force changes
        if self.motion == STANDING and abs(self.goal['opening'] - self.o) < .2 and self.goal['opening'] >= self.EMPTY:
            self.contact = self.obj = 3
            return
        if self.motion != MOVING:
            self.start()
        self.obj = 0

    def start(self):
        self.plan_at, self.plan_v = self.o, clamp(-self.closing * self.slope, -2 * self.MAX_V, 2 * self.MAX_V)
        self.ms = self.stall = self.moved = self.done = 0
        self.motion, self.contact, self.reason, self.lost = MOVING, 0, '', False

    def stand(self, contact, why):
        self.plan_at, self.plan_v, self.plan_a = self.o, 0.0, 0.0
        self.motion, self.contact, self.reason = STANDING, contact, why

    def plan(self, target, speed):
        rate, way = 2 * self.ACC, target - self.plan_at
        top = min(2 * speed, math.sqrt(1.8 * rate * abs(way)), self.fast(self.plan_at) * self.slope)
        before = self.plan_v
        self.plan_v = clamp(top if way >= 0 else -top, before - rate * self.DT, before + rate * self.DT)
        self.plan_a = (self.plan_v - before) / self.DT
        self.plan_at = target if abs(way) < abs(self.plan_v) * self.DT else self.plan_at + self.plan_v * self.DT
        if abs(target - self.plan_at) < .01 and abs(self.plan_v) < 2 * rate * self.DT:
            self.plan_at, self.plan_v, self.plan_a = target, 0.0, 0.0
        self.plan_at = clamp(self.plan_at, self.o - 5, self.o + 5)

    def touch_speed(self, F):
        return clamp(F / self.PEAK_PER_SPEED, self.MIN_V, self.MAX_V)

    def brake_speed(self):
        """fastest finger speed (mm/s) at which the springs do not push too much power back into the supply"""
        T = self.spring - self.friction
        return (LOSS * T + self.BRAKE_W / T if T > .02 else 1e3) * self.slope * .5

    def press(self):
        self.contact, self.reason, self.contact_at = 2, 'part', self.o
        self.force_now = min(self.goal['force'], max(self.CONTACT_N, self.force_of(self.outside)))
        self.sign, self.hit, self.relax, self.still, self.motion = 1.0, 0.0, False, 0, PRESSING

    # ---- one millisecond of thinking
    def think(self):
        G, dt = self.goal, self.DT
        if self.motion == MOVING:
            target = -10.0 if G['opening'] < .5 * self.EMPTY else G['opening']
            closes, speed = target < self.plan_at, G['speed']
            if closes:
                speed, touch = min(speed, self.brake_speed()), self.touch_speed(G['force'])
                if G['expected'] is not None:
                    way = max(0.0, self.plan_at - max(G['expected'], 0) - self.SLOW_ZONE) * .5
                    speed = min(speed, math.sqrt(touch * touch + 1.8 * self.ACC * way))
                else:
                    speed = min(speed, touch)
            self.plan(target, speed)
            self.moved += 1
            against = self.outside if closes else -self.outside
            need = self.CONTACT_N * self.pairs * max(self.slope, .5 * self.steepest) * .001 / self.g.eff + .35 * self.friction + .3 * self.J * abs(self.plan_a) / self.slope
            self.ms = self.ms + 1 if against > need else 0
            slow = abs(self.calm * self.slope) < .1 * abs(self.plan_v) or abs(self.plan_at - self.o) > 4.9
            self.stall = self.stall + 1 if slow and self.moved > 50 else 0
            if self.ms >= self.CONTACT_MS or self.stall > 80:
                if not closes:
                    self.stand(1, 'blocked while opening')
                elif self.o < self.EMPTY:
                    self.stand(3, 'closed on nothing')
                else:
                    self.press()
                return
            if self.plan_v or self.plan_at != target:
                self.done = 0
                return
            miss = abs(self.o - target)
            self.done += 1
            if miss < .3 or self.done > 250:
                if miss < 2:
                    self.stand(3, 'target')
                elif self.o > target:
                    self.press()
                else:
                    self.stand(1, 'blocked while opening')
                if miss < .3:
                    self.plan_at = target
            return
        if self.motion == PRESSING:
            step, way = self.RAMP * dt, G['force'] - self.force_now
            if abs(way) > step:
                self.sign = 1.0 if way > 0 else -1.0
            self.force_now += clamp(way, -step, step)
            if self.contact_at - self.o > 2 * self.force_now / self.PAD_K + 2 * self.LOST and self.closing * self.slope * .5 > 5:
                if self.o < self.EMPTY:
                    return self.stand(3, 'closed on nothing')
                self.goal['speed'] = min(self.goal['speed'], self.touch_speed(self.goal['force']))
                return self.start()                                        # it was only a tight spot, or a part that gave way: come again
            self.hit = max(self.hit, self.force_of(self.outside))
            self.still = self.still + 1 if self.force_now == G['force'] and abs(self.calm * self.slope) < 1.5 else 0
            if self.still <= 60:
                return
            self.still = 0
            if not self.relax and self.hit > 1.1 * G['force']:
                self.relax, self.sign = True, -1.0                         # hit too hard: friction works the other way until the force is down
            elif self.relax and self.sign < 0 and self.hit > 0:
                self.sign, self.hit = 1.0, -1e9
            else:
                self.motion, self.grip_at = GRIPPING, self.o
            return
        if self.motion == GRIPPING:
            self.sign -= clamp(self.sign, -dt / .3, dt / .3)               # friction holds, so the motor needs less
            if self.force_now != G['force']:
                self.motion, self.still, self.relax, self.hit, self.contact_at = PRESSING, 0, True, -1e9, self.o
            elif self.grip_at - self.o > self.LOST:
                self.stand(3, 'part lost')
                self.lost = True

    def torque_limit(self, speed):
        """N m that the supply allows at this motor speed"""
        share = clamp((.90 - self.used) / .55, 0.0, 1.0)
        W = .96 * (self.AVERAGE + share * (self.AMPS - self.AVERAGE)) * self.VOLT - self.STANDBY
        w = abs(speed)
        return (math.sqrt(w * w + 4 * LOSS * W) - w) / (2 * LOSS)

    def command(self):
        """position, speed, kp, kd, torque of the frame for the motor. Opening is positive"""
        spring, S = self.spring, self.slope
        if self.motion in (PRESSING, GRIPPING):
            F, loss = self.force_now, 1 + (1 / self.g.eff - 1) * self.sign
            T = spring - (F * self.pairs * S * .001 * loss + self.sign * self.friction)
            K = self.PAD_K * self.pairs * S * S / 2000
            kd = clamp(self.PRESS_DAMP * 2 * math.sqrt(K * self.J), 2 * self.J * self.BAND, 4.5)
            c, lo, hi = [0.0, 0.0, 0.0, kd, T], -TORQUE_MAX, TORQUE_MAX
            lim = self.g.limit(self.o)
            lo, hi = -lim, max(lim, 1.1 * spring)
        else:
            if self.motion == STANDING:
                self.plan_at = clamp(self.plan_at, self.o - 2, self.o + 2)
            kp, kd = self.J * self.BAND ** 2, 2 * self.J * self.BAND
            T = spring + .8 * self.friction * clamp(self.plan_v / 5, -1, 1) + self.J * self.plan_a / S
            allowed = max(2 * self.CONTACT_N, min(self.goal['force'], self.MOVE_N)) if self.motion == MOVING else 2 * self.MOVE_N
            room = allowed * self.pairs * S * .001 / self.g.eff + self.friction + .0015 * abs(self.closing) * kp
            c, lo, hi = [self.g.back(self.plan_at), self.plan_v / S, kp, kd, T], T - room, min(T + room, self.open_max)
        along, brake = min(TORQUE_MAX, self.torque_limit(self.closing)), min(TORQUE_MAX, self.torque_limit(0.0))
        cap_close, cap_open = (along, brake) if self.closing > 0 else (brake, along)
        total = c[2] * (c[0] - (self.angle - self.closing * self.LATENCY)) + c[3] * (c[1] + self.closing) + c[4]
        c[4] += clamp(clamp(total, lo, hi), -cap_close, cap_open) - total
        return c

    def step(self):
        """one millisecond: the motor makes torque from the last frame, the board thinks and sends the next one"""
        dr = self.dr
        if not self.power:                                                 # no current at all, not even a brake
            dr.set(0.0)
            return
        a, w = dr.d.qpos[dr.q], dr.d.qvel[dr.v]
        c = self.cmd
        dr.set(c[2] * (c[0] - a) + c[3] * (c[1] - w) + c[4])
        self.read()
        T, mech = dr.torque, dr.torque * w
        self.amps_now = (self.STANDBY + LOSS * T * T + max(mech, 0.0)) / self.VOLT
        self.energy += self.amps_now * self.VOLT * self.DT
        self.used = max(0.0, self.used + (self.amps_now - .96 * self.AVERAGE) * self.DT)
        self.observe()
        self.think()
        self.cmd = self.command()
        # The register gOBJ says 2 at the first touch. That is too early to lift: one finger may still be pushing a heavy part towards the
        # other one. So the robot program also waits until the full force is asked for and the opening has stood still for 20 ms.
        self.obj = 0 if self.motion == MOVING or self.motion == PRESSING and self.still < 20 else self.contact

    # ---- the words that pick_place.py uses
    def opening(self):
        """m between the pads, from the motor angle"""
        return self.o * MM

    def width(self):
        """width of the part in the hand (m): the opening plus what the fingers bend"""
        return (self.o + 2 * self.force_now / self.K(self.o)) * MM if self.contact == 2 else self.o * MM

    def open(self, width, gentle=False):
        self.go(width / MM, 40.0 if gentle else self.MAX_V, 30.0)

    def grip(self, force, width=None):
        self.go(0.0, self.GRIP_V, force, None if width is None else width / MM)

    def watch_start(self, force):
        pass

    def watch(self, lifted):
        """True if the part got lost: the controller sees the fingers close further"""
        return self.lost or self.contact != 2

    def time_for(self, width):
        way = abs(width / MM - self.o) / 2
        v = min(self.MAX_V, self.fast((width / MM + self.o) / 2) * self.slope / 2)
        v = v if width / MM > self.o else min(v, self.brake_speed())
        return way / v + v / self.ACC + .05

    def time_left(self):
        return self.time_for(self.goal['opening'] * MM) if self.obj == 0 else 0.0


# our name: name in lib/grip_control/src/controller.h
FIRMWARE = dict(BAND='bandwidth', PRESS_DAMP='pressDamping', OBSERVER='observer', LATENCY='latency', CONTACT_N='contactForce', MOVE_N='moveForce', PEAK_PER_SPEED='peakPerSpeed', MIN_V='minSpeed', MAX_V='maxSpeed',
                MIN_F='minForce', MAX_F='maxForce', ACC='acceleration', SLOW_ZONE='slowZone', RAMP='ramp', EMPTY='emptyWidth', LOST='lostWay', GRIP_V='float speed', PAD_K='fingerStiffness')
FIRST = {k: getattr(Controller, k) for k in FIRMWARE}
