"""The simple formulas behind the expected values. Everything is calculated, nothing was measured.

    python expected_calc.py            prints what they give for all grippers

All numbers of a gripper come from its mechanical/<gripper>/motion.json, those of the motor from mechanical/common/hand_calc.py and those of the brake
from electrical/olga_board/design/brake_sim.py. Nothing about a gripper is typed in here. update_expected.py uses these functions and writes expected.json.
"""
import bisect
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(ROOT, 'mechanical', 'common'), os.path.join(ROOT, 'electrical', 'olga_board', 'design')]
from brake_sim import DIODES, J as _J, KM, KT, RM, fet                 # noqa: E402,F401
from hand_calc import AK45, ak45_hold                                 # noqa: E402

ROOM = 25.0                                                            # C, the room of all heat calculations
R11 = 1.0                                                              # ohm, brake resistor of the board (its name in board.py is "1R")
THRESHOLDS = (2.0, 3.0, 4.0)                                           # V, where Q1 begins to conduct: its data sheet says 2 to 4
MOTOR_LETS_GO = 10.0                                                   # V, guess of the board page: below this the motor stops holding


class Hand:
    """the drive of one gripper, read from motion.json"""

    def __init__(self, gripper):
        self.name = gripper
        d = self.d = json.load(open(os.path.join(ROOT, 'mechanical', gripper, 'motion.json'), encoding='utf8'))
        col = {n: i for i, n in enumerate(d['curve_columns'])}
        self.rows = sorted(([r[col[c]] for c in ('opening_mm', 'motor_deg', 'opening_mm_per_rad', 'spring_N', 'tip_drop_mm')] for r in d['curve']), key=lambda r: r[1])
        self.eff, self.drag = d['loss']['efficiency'], d['loss']['drag_Nm']
        self.fingers, self.closed, self.full = d.get('fingers', 2), d['opening'][0], round(d['opening'][1])
        self.share = self.fingers / 2                                  # every finger moves half of the opening, so N m = N on each finger x share x slope / 1000
        moving = d['moving_mass_g']
        self.finger_kg = 0.0 if moving.get('in_output_inertia') else moving['each_finger_side'] / 1000
        self.J = d.get('output_inertia_kgm2') or AK45['J_rotor'] * AK45['ratio'] ** 2                # rotor seen from the output, with what turns with it
        self.for_ever = d['heat']['for_ever_Nm']

    def at(self, column, x, by=0):
        """linear between the rows of the curve. by = 0: x is an opening, by = 1: x is a motor angle in degrees"""
        r = self.rows
        i = min(max(bisect.bisect_left([q[by] for q in r], x), 1), len(r) - 1)
        a, b = r[i - 1], r[i]
        return a[column] + (b[column] - a[column]) * (x - a[by]) / (b[by] - a[by])

    def slope(self, o):
        """mm of opening for one rad of the motor. Every finger moves half of it"""
        return self.at(2, o)

    def spring(self, o):
        """N on each finger"""
        return self.at(3, o)

    def lever(self, o):
        """N m of the motor for one N on each finger, without losses"""
        return self.share * self.slope(o) / 1000

    def friction(self, o, force=0.0):
        """N on each finger that friction can hold: drag of the motor and guides, and the lost part of the force in the gears or the cam"""
        return self.drag / self.lever(o) + (1 - self.eff) * force

    def torque(self, o, force):
        """N m of the motor for a pad force on each finger. The springs do a part of the work. Below 0 = the motor holds the springs back"""
        return (force - self.spring(o)) * self.lever(o) / (self.eff if force > self.spring(o) else 1 / self.eff)

    def pad(self, o, torque):
        """N on each finger from motor and springs together"""
        return self.spring(o) + torque * self.eff / self.lever(o)

    def limit(self, o, name='torque_limit'):
        """N m that the motion file allows at this opening, None if the file does not say"""
        t = self.d.get(name)
        if not t:
            return None
        i = min(max(bisect.bisect_left([q[0] for q in t], o), 1), len(t) - 1)
        a, b = t[i - 1], t[i]
        return a[1] + (b[1] - a[1]) * (o - a[0]) / (b[0] - a[0])

    def lasting(self, o):
        """N on each finger that may stay for hours: grip.long_N in the motion file. OLGA Iris: not more than what its motor can build up against friction, as in its guide"""
        long_ = self.d['grip']['long_N']
        i = min(max(bisect.bisect_left([q[0] for q in long_], o), 1), len(long_) - 1)
        a, b = long_[i - 1], long_[i]
        plastic = a[1] + (b[1] - a[1]) * (o - a[0]) / (b[0] - a[0])
        if self.fingers == 2:
            return plastic
        torque = min(self.for_ever, self.limit(o), self.limit(o, 'torque_limit_one_printed_finger'))
        return min(plastic, (self.spring(o) + (torque - self.drag) / self.lever(o)) * self.eff)

    def wait_opening(self):
        """widest opening at which the motor may hold the springs back for ever. From the motion file, or worked out here, friction not counted"""
        if self.d.get('wait_opening_mm'):
            return round(self.d['wait_opening_mm'])
        good = [o for o in range(0, self.full + 1) if all(self.spring(q) * self.lever(q) <= self.for_ever for q in range(0, o + 1, 1))]
        return max(good, default=0)

    def warmer(self, torque, limit_C=60.0):
        """K above the room in the end. The motion file says which torque ends at 60 C, and the heat grows with the power lost in the motor"""
        watt = lambda t: ak45_hold(abs(t))['watt'] - AK45['standby_w'] + .8        # about half of the standby power stays in the motor (assumed, as in calc.py of the grippers)
        return (limit_C - ROOM) * watt(torque) / watt(self.for_ever)

    def close(self, start, threshold=3.0, springs=1.0, drag=1.0, robot=0.0, port=0.0, brake=True, diode=30.0, upto=0.0, dt=5e-5):
        """An open hand and a dead motor: how the springs close it. (seconds, fastest mm/s of a finger, speed at the end, highest V on the motor side)

        The motor is one DC motor at the output, its driver six diodes that feed its own supply plug (ASSUMED, nobody has tested it). Behind them sits the brake Q1 with R11.
        threshold  V between motor side and robot side at which Q1 starts to conduct
        springs    share of the spring force, for the test with weak springs. A number, or a function of the opening
        robot      V on the robot side: 0 = plug pulled, 24 = power still there. port = capacitor in the robot that keeps this voltage for a while, farad
        upto       opening at which something stops the fingers, for example foam between them
        brake      False = Q1 does nothing. diode = V where the clamp diode D2 of the board helps, None = nothing helps at all
        """
        f, w, t, fast, high = math.radians(self.at(1, start)), 0.0, 0.0, 0.0, 0.0
        end = math.radians(self.at(1, max(upto, self.closed)))
        while f > end and t < 20:
            deg = math.degrees(f)
            r, s = self.at(2, deg, 1) / 1000, self.at(3, deg, 1) * (springs(self.at(0, deg, 1)) if callable(springs) else springs)
            e, i = KT * w - DIODES, 0.0
            if e > 0:
                lo, hi = 0.0, e / RM
                for _ in range(18):
                    i = (lo + hi) / 2
                    v = e - i * RM
                    takes = (fet(min(v - robot, 15) - threshold, v, R11) if brake else 0.0) + (max(0.0, (v - diode) / .6) if diode else 0.0)
                    lo, hi = (i, hi) if i < takes else (lo, i)
                high = max(high, e - i * RM)
            push = s * r * self.share * self.eff - KT * i              # every finger x N x half of the opening
            stick = drag * self.drag
            w = max(0.0, w + (push - stick) / (self.J + self.fingers * self.finger_kg * (r / 2) ** 2) * dt) if w > 0 or push > stick else 0.0
            if w == 0 and t > 1:
                return math.inf, fast, 0.0, high                       # friction holds it open
            f -= w * dt
            t += dt
            robot *= 1 - dt / (5170 * port) if port else 1             # R1 and R2 empty the capacitor of the robot
            fast = max(fast, w * r * 500)
        return t, fast, w * r * 500, high


def turned_by_hand(turns_per_second=1.0, board=False, threshold=3.0):
    """V on the plug of the motor when somebody turns its output, and N m that the hand feels. board = the board with its brake is plugged in, without power"""
    e = KT * turns_per_second * 2 * math.pi - DIODES
    i = 0.0
    if board and e > 0:
        lo, hi = 0.0, e / RM
        for _ in range(40):
            i = (lo + hi) / 2
            v = e - i * RM
            lo, hi = (i, hi) if i < fet(v - threshold, v, R11) else (lo, i)
    return max(0.0, e - i * RM), KT * i + AK45['backdrive']


def main():
    for g in ('rail', 'link', 'iris'):
        h = Hand(g)
        top = h.full if not h.d.get('park') else 130
        print(f'\n{g.upper()}')
        for o in (40, 75, 120):
            s, f = h.spring(o), h.friction(o, h.spring(o))
            print(f'  opening {o:3d}: springs {s:4.1f} N on each finger, left after a power cut between {s - f:4.1f} and {s + f:4.1f} N. 50 N need {h.torque(o, 50):+.2f} N m, that ends {h.warmer(h.torque(o, 50)):.0f} K above the room')
        print(f'  may wait for ever up to {h.wait_opening()} mm')
        for what, k in (*((f'plug pulled, Q1 starts at {v:g} V', dict(threshold=v)) for v in THRESHOLDS), ('robot switches off, plug stays in, 10 uF in the robot', dict(robot=MOTOR_LETS_GO, port=1e-5)),
                        ('the same with 1000 uF', dict(robot=MOTOR_LETS_GO, port=1e-3)), ('24 V still there, driver dead', dict(robot=24.0)), ('Q1 does nothing, only the diode D2', dict(brake=False)),
                        ('motor does not feed its plug: no brake at all', dict(brake=False, diode=None))):
            t, v, e, u = h.close(top, **k)
            print(f'  closes from {top} mm, {what:54s} {t:5.2f} s, {e:4.0f} mm/s at the end, {u:5.1f} V on the motor side')
    v, t = turned_by_hand()
    vb, tb = turned_by_hand(board=True)
    print(f'\nMOTOR turned by hand, one turn in a second: {v:.1f} V on its plug, {t:.1f} N m. With the board plugged in {vb:.1f} V and {tb:.1f} N m')
    print('MOTOR holding: ' + ', '.join(f'{T} N m = {ak45_hold(T)["amp"]} A at 24 V' for T in (.5, 1, 1.5, 2)))


if __name__ == '__main__':
    main()
