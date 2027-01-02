"""Tolerance stacks of OLGA Iris, the drive: motor unit, gear, three toothed sectors, three arms, three fingers, springs. Calculated, nothing is measured.

    python iris_drive.py        writes iris_drive.md and in results/: iris_drive.csv (all stacks), _sizes.csv (every size that makes 0.05 % or more of a spread), _steps.csv (one change after the other), _shares.csv (what matters most), _springs.csv (springs wound more or less) and two pictures. Four processes, 4 minutes, 2 GB
    python iris_drive.py one    the same in one process: 11 minutes, 0.5 GB

States of every hand:
    before the change  the drawings of 1 January 2027: 0.20 mm of play in the teeth, big bearings not glued, motor unit not centered, less air at the bearings. With the coupon
    as printed         the drawings and the guide of today, but no coupon and no pointer on the gear
    our pages today    the drawings and the guide of today (mechanical/iris/steps.json), with the coupon
    with both proposals  the same with the two things that iris_drive.md proposes: a gauge for the arms, and springs wound by 88 degrees
One model for everything: one hand has 120 errors. Every stack looks at another result of the same hand, and the same error has the same random number in all of them.
World frame of iris/params.py: the gear stands on the Z axis, z to the fingertips. Error = real minus drawn."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IRIS = os.environ.get('OLGA_IRIS') or os.path.join(os.path.dirname(HERE), 'iris')          # OLGA_IRIS = another copy of the folder iris/
sys.path[:0] = [HERE, IRIS, os.path.join(os.path.dirname(HERE), 'common')]
import numpy as np                                                 # noqa: E402
import params as P                                                 # noqa: E402
import params_body as PB                                           # noqa: E402
from stack import Stack, process, write_csv                        # noqa: E402

OUT = os.path.join(HERE, 'results')
Z, A, B, C = 'before the change', 'as printed', 'our pages today', 'with both proposals'
# fits = five sizes at bearings and sleeves. raw = no coupon. teeth = play of the teeth on the drawing. glue = outer ring of the big bearing in epoxy. centered = four M3 loose, hand moved five times, then tightened. moved = the openings it passes then. outward = every arm pushed outward while its M6 is tightened. gauge = instead of that the three M6 are tightened while the fingers touch a round post that stands in the middle of the crown. wound = spring, degrees when closed
MOVED = (P.CLOSED + .2, 10.0, 20.0)                                 # mm: step 8 opens the hand 20 mm on a string and lets it close, five times
NOW = dict(top=2 * PB.TOP_SEAT, seat=2 * PB.LOW_SEAT, neck=2 * P.NECK[1], shaft=2 * P.SHAFT[1], tight=P.SLEEVE['tight'])      # five sizes of the drawings: seat of the 6805, seat of the 6802, neck of the arm, lower end of the sector, soft sleeve tighter than its core
OLD = dict(top=37.10, seat=24.10, neck=24.95, shaft=14.98, tight=.2)                                                            # the same five before 2 January 2027. iris_fits.py says why they were changed
STATES = {Z: dict(fits=OLD, raw=False, teeth=.20, glue=False, centered=False, outward=False, gauge=False, wound=80.0),
          A: dict(fits=NOW, raw=True, teeth=.30, glue=True, centered=True, moved=MOVED, outward=True, gauge=False, wound=80.0),
          B: dict(fits=NOW, raw=False, teeth=.30, glue=True, centered=True, moved=MOVED, outward=True, gauge=False, wound=80.0),
          C: dict(fits=NOW, raw=False, teeth=.30, glue=True, centered=True, moved=MOVED, outward=False, gauge=True, wound=88.0)}
N = 200_000
EST = 'our estimate: '
n_ = lambda a, s: (-a, a, 'normal', s)
u_ = lambda a, s: (-a, a, 'uniform', s)

# ---------------------------------------------------------------- limits, fixed before the calculation, with the reason
LIMIT = dict(tooth=(0, None), play=(None, .6), center=(None, 1.0), wander=(None, .5), last=(None, .8), height=(None, .5), stop=(150, None), power=(5, None), wait=(None, 1.10), wound=(0, None), drift=(-.04, None))
WHY = dict(tooth='below 0 the teeth jam at one place of the stroke',
           play='the same limit as for OLGA Link, whose arms also turn in bearings',
           center='the same limit as for the tool point of OLGA Link and OLGA Rail',
           wander='half of the limit above. A robot can learn a constant error, but not one that changes with the size of the part',
           last='so far the first finger gives way before the torque is reached that the firmware allows: 0.25 from the teeth, 0.6 from the arm, which then carries 89 N at 147 N/mm. This counts arm and bearings only. The whole hand gives way more, so 0.8 is on the safe side',
           height='the same limit as for OLGA Link',
           stop='the opening that our pages promise',
           power='the same limit as for OLGA Rail: below it the teeth are not pressed to one side any more',
           wait='the torque that the motor can hold for ever, motion.json',
           wound='more than the spring maker allows would bend the wire',
           drift='the same limit as for OLGA Rail, the smallest play of its teeth')

# ---------------------------------------------------------------- sizes that follow from the drawings
K3 = ('front', 'left', 'right')                                    # pivots at 90, 210 and 330 degrees
TAN = math.tan(math.radians(20))
UP, LOW = sum(P.TOP_BRG) / 2, sum(P.LOW_BRG) / 2                   # middle of the two bearings: 97.1 and 59.7
TIP = P.TIP_Z - 5                                                  # 165.1 here the fingertip holds
G_UP = (TIP - LOW) / (UP - LOW)                                    # 2.82 an error of the big bearing counts so much at the fingertip
G_LOW = G_UP - 1                                                   # 1.82 and one of the small bearing so much, the other way
Z_TEETH = (P.SEC_Z[0] + P.PIN_Z[1]) / 2
W_UP = (Z_TEETH - LOW) / (UP - LOW)                                # 0.70 share of the big bearing at the height of the teeth
RIB_R = sum(P.KEY['r']) / 2                                        # 9.3 from the pivot
NOSE, NOSE_HOLE = 2 * PB.SPIGOT[0], 2 * (PB.SPIGOT[0] + PB.SPIGOT_PLAY)       # 8.9 and 9.2
M3_HOLE, M3 = 3.4, 2.94
with open(os.path.join(IRIS, 'motion.json'), encoding='utf8') as _f:
    MOTION = json.load(_f)
STIFF = np.interp([P.CLOSED, 80, 150], *zip(*MOTION['stiffness_N_mm']))        # N/mm of one fingertip against a motor that holds: arm and bearings
TIP_K = float(MOTION['finger_with_pad_N_mm'])                      # N/mm, the same with the joints of the arm, the crown and the body in it: dev/simulation/fea/olga/results/iris.md. A part that cannot move feels this one
with open(os.path.join(IRIS, 'steps.json'), encoding='utf8') as _f:
    M6_TORQUE = float(re.search(r'M6: ([\d.]+) N m', next(s['torque'] for s in json.load(_f)['steps'] if s['title'] == 'Springs'))[1])        # N m, the screw on top of each arm
RING = {'big': 36.994, 'small': 23.995, 'neck': 24.995, 'shaft': 14.996}      # middle of the bearing limits, JTEKT table 7-3, class 0
DRAG, BACK, EFF = 15.0, 0.1, 0.95                                  # iris/calc.py: N mm per arm, N m of the motor, teeth
SPRING_TOP = (250.0, 25.0)                                         # degrees, shop page of the spring
POST = 40.0                                                        # mm, diameter of the gauge
GEARBOX = (14, 18)                                                 # arc minutes, as rail_drive.py
FORCE = {80: float(round(np.interp(80, *zip(*MOTION['grip']['long_N']))))}     # N of each finger, the most that the firmware gives at 80 mm
FIXED = f'on a part that cannot move, 80 mm open, mean {FORCE[80]:.0f} N'
ALL, SIZES, VAL = [], [], {}
STROKE = (P.CLOSED + .2, 20, 40, 60, 80, 100, 120, 135, 150.0)
turn_mm = lambda o: P.L * math.cos(math.radians(P.phi(o) / 2))     # fingertip, mm toward the middle for one radian of the arm
HOLDS = lambda o: M6_TORQUE * 1000 / 6 * (14.6 ** 3 - 12.5 ** 3) / (14.6 ** 2 - 12.5 ** 2) * 2 / 3 / turn_mm(o)      # N at one fingertip that friction holds before an arm turns in the play of its ribs. The M6 presses the arm on the inner ring of its bearing, 25 to 29.2 wide. Friction 0.2 in the thread and on the ring, the head of the screw is not counted


def keep(s, state, name=None, note=''):
    name = name or s.name
    r = s.result
    big = '; '.join(f'{q[0]} {q[1]:.0f} %' for q in r.sensitivity[:4] if q[1] >= 3)
    p = np.percentile(r.values, (5, 50, 95))
    ALL.append(dict(state=state, stack=name, unit=s.unit, need=s.need_text(), nominal=round(r.nominal, 3), worst_lo=round(r.worst[0], 3), worst_hi=round(r.worst[1], 3), mean=round(r.mean, 3),
                    usual_lo=round(r.usual[0], 3), usual_hi=round(r.usual[1], 3), p5=round(p[0], 3), p50=round(p[1], 3), p95=round(p[2], 3), below_percent=round(r.below, 2), above_percent=round(r.above, 2),
                    outside_percent=round(r.outside, 2), verdict=r.verdict, contributors=big, note=note))
    for q in s.csv_rows():
        SIZES.append(dict(state=state, stack=name) | q)
    VAL[name, state] = r.values.astype(np.float32)
    return r


# ================================================================ one hand
def errors(s, how):
    """adds all errors of a hand to the stack s. The same list for every question"""
    raw, fits = how['raw'], how['fits']
    hole, size = ('print_hole_raw', 'print_xy_raw') if raw else ('print_hole_tuned', 'print_xy_tuned')
    any_, part = (0, 2 * math.pi, 'uniform', 'any direction'), (0, 1, 'uniform', EST + 'anywhere in its play')
    both = (-1, 1, 'uniform', EST + 'anywhere between its two sides')
    s.add('shrinkage of the prints', P.R, 'print_scale_raw' if raw else 'print_scale_tuned')
    s.add('right angle of the printer', 0, 'print_skew', unit='deg')
    for k in K3:
        for q in 'xy':
            s.add(f'seat of the big bearing in the crown, {k}, {q}', 0, 'print_pos')
            s.add(f'seat of the small bearing in the body, {k}, {q}', 0, 'print_pos')
        s.add(f'bore for the big bearing, {k}', fits['top'], hole)
        s.add(f'bore for the small bearing, {k}', fits['seat'], hole)
        s.add(f'neck of the arm, {k}', fits['neck'], size)
        s.add(f'lower end of the sector, {k}', fits['shaft'], size)
        s.add(f'clearance inside the big bearing, {k}', 0, (.005, .020, 'uniform', 'JTEKT table 10-2, CN, bore 24 to 30'))
        s.add(f'clearance inside the small bearing, {k}', 0, (.003, .018, 'uniform', 'JTEKT table 10-2, CN, bore 10 to 18'))
        for w in ('big bearing in its bore', 'neck in the big bearing'):
            s.add(f'{w}, {k}, direction', 0, any_)
            s.add(f'{w}, {k}, how far', 0, part)
    # the crown on the body: three noses in three holes
    s.add('noses of the crown', NOSE, size)
    s.add('holes for the noses', NOSE_HOLE, hole)
    for j in (1, 2, 3):
        for q in 'xy':
            s.add(f'nose {j} against its hole, {q}', 0, n_(.141, 'two times `print_pos`, one for each part'))
    s.add('crown, direction', 0, any_)
    s.add('crown, pushed or turned', 0, both)
    s.add('crown, how far', 0, part)
    # the motor unit: four M3 through the holes of its plate
    for j in (1, 2, 3, 4):
        for q in 'xy':
            s.add(f'M3 insert {j} against its hole in the plate, {q}', 0, n_(.206, '`insert_pos`, `print_pos` and `laser_pos` together'))
    s.add('holes of the motor plate', M3_HOLE, 'laser_size')
    s.add('motor unit, direction', 0, any_)
    s.add('motor unit, how far', 0, part)
    for q in 'xy':
        s.add(f'post of the gauge off the middle, {q}', 0, n_(.15, EST + '`print_pos` of the recess in the crown, its air and the gauge itself'))
        s.add(f'motor on its plate, {q}', 0, n_(.10, EST + 'three countersunk M2.5, screw circle `motor_circle_47`'))
    s.add('gear off the axis of the motor', 0, (0, .12, 'uniform', EST + 'as in rail_drive.py, nobody looked') if raw else (0, .05, 'uniform', 'steps.json, step 2: the teeth swing 0.10 at most'))
    s.add('tooth of the gear that stands off', 0, any_)
    s.add('teeth of the gear thinner', 0, (.02, .105, 'uniform', EST + 'half of `gear_play`'))
    # sectors and arms. One printer, one spool, one plate: most of the plastic that is too much or too little is the same on all three
    s.add('plastic on the tooth faces, all sectors', 0, 'print_face_raw' if raw else n_(.07, EST + '`print_face_tuned`, the common part'))
    s.add('soft sleeves thicker, all', 0, n_(.13, EST + 'half of `tpu_all`, the common part'))
    for k in K3:
        s.add(f'plastic on the tooth faces, {k}', 0, n_(.04, EST + '`print_face_tuned`, the part that differs'))
        s.add(f'teeth not equal, {k}', 0, (0, .06, 'uniform', EST + 'seams and corners of single teeth'))
        s.add(f'ribs of the arm, {k}', P.KEY['w'], size)
        s.add(f'grooves of the sector, {k}', P.KEY['w'] + 2 * P.KEY['play'], 'print_slot_raw' if raw else 'print_slot_open_tuned')
        for w in ('turned', 'x', 'y'):
            s.add(f'arm in its ribs, {k}, {w}', 0, both)
        for q in 'xy':
            s.add(f'lower end of the sector leans, {k}, {q}', 0, n_(.10, '`print_square` over 42'))
            s.add(f'finger off its place, {k}, {q}', 0, n_(.14, '`print_pos`, and the place where the steel core stood in its socket when the glue set: 0.10 each'))
            s.add(f'finger leans, {k}, {q}', 0, n_(.20, EST + 'at the tip, 57 above the floor of the socket. The core stands on this floor while the glue sets: floor and end of the core square within 0.035 over 10'))
        s.add(f'soft sleeve, {k}', P.FINGER_R, n_(.07, EST + 'the part that differs, and the wall not equal all round'))
        s.add(f'rubber stop, {k}', PB.PAD['t'], n_(.20, EST + '`tpu_all` on 3 mm, `print_face_tuned` of the sector and `print_pos` of the slot together'))
    return s


def in_play(e, c, angle, far, at=None, mix=None):
    """a part with several round pins in several holes. e = pin against hole (..., j, 2), c = play of a pin to every side (...), at = places of the pins. Gives how far the part is off (..., 2), its turn in rad, and the room that is left (below 0: it does not go in)"""
    mid = e.mean(-2)
    rest = e - mid[..., None, :]
    psi, t, r = 0.0, None, 1.0
    if at is not None:
        t = np.stack([-at[:, 1], at[:, 0]], -1)
        psi = (rest * t).sum((-1, -2)) / (t ** 2).sum()
        rest = rest - psi[..., None, None] * t
        r = math.hypot(*at[0])
    way = np.stack([np.cos(angle), np.sin(angle)], -1)
    m = np.zeros_like(far) if mix is None else mix                      # -1 to 1: only turned, 0: only pushed
    v = way[..., None, :] * np.sqrt(1 - m ** 2)[..., None, None] + (0 if t is None else m[..., None, None] * t / r)
    a, b, q = (v ** 2).sum(-1), (rest * v).sum(-1), (rest ** 2).sum(-1) - c[..., None] ** 2
    left = np.min(c[..., None] - np.sqrt((rest ** 2).sum(-1)), -1)
    lam = np.min((-b + np.sqrt(np.maximum(b ** 2 - a * q, 0))) / np.maximum(a, 1e-9), -1)
    lam = np.where(left > 0, lam, 0.0) * far
    return -mid + (lam * np.sqrt(1 - m ** 2))[..., None] * way, -psi + lam * m / r, left


class Hand:
    """everything that one hand does. Shape of the arrays: hands, openings, three pivots, x and y"""

    def __init__(self, d, how, openings):
        g = lambda n: np.asarray(d[n], float)
        three = lambda n: np.stack([g(n.format(k)) for k in K3], -1)
        two = lambda n: np.stack([g(n + ', x'), g(n + ', y')], -1)
        three2 = lambda n: np.stack([two(n.format(k)) for k in K3], -2)
        pos = lambda q: np.maximum(q, 0.0)
        polar = lambda n, far: (three(n + ', {}, how far') * far)[..., None] * np.stack([np.cos(three(n + ', {}, direction')), np.sin(three(n + ', {}, direction'))], -1)
        self.d, self.how, self.o = d, how, np.array(openings, float)
        a = np.radians(P.PIVOTS)
        self.out, self.tang = np.stack([np.cos(a), np.sin(a)], -1), np.stack([-np.sin(a), np.cos(a)], -1)      # outward and round the hand (pivot, 2)
        place = P.R * self.out
        self.shrink = (g('shrinkage of the prints') / P.R - 1)[..., None]
        skew = np.radians(g('right angle of the printer'))[..., None] * place[:, 1]
        common = self.shrink[..., None] * place + np.stack([skew, 0 * skew], -1)
        # crown on the body
        js = np.radians(PB.SCREW_A)
        e = np.stack([two(f'nose {j} against its hole') for j in (1, 2, 3)], -2)
        move, turn, self.nose_room = in_play(e, (g('holes for the noses') - g('noses of the crown')) / 2, g('crown, direction'), g('crown, how far'), PB.SCREW_R * np.stack([np.cos(js), np.sin(js)], -1), g('crown, pushed or turned'))
        self.crown = move
        # bearings: gaps across, mm
        gap_up = pos(three('bore for the big bearing, {}') - RING['big'])
        self.gap_low = pos(three('bore for the small bearing, {}') - RING['small']) + pos(RING['shaft'] - three('lower end of the sector, {}')) + three('clearance inside the small bearing, {}')
        self.gap_up = (0 if how['glue'] else gap_up) + three('clearance inside the big bearing, {}')
        up = common + three2('seat of the big bearing in the crown, {}') + move[..., None, :] + turn[..., None, None] * P.R * self.tang
        self.up = up + (polar('big bearing in its bore', gap_up / 2) if how['glue'] else 0)                     # a glued ring stays where it was when the glue set
        self.low = common + three2('seat of the small bearing in the body, {}')
        # motor unit
        q = np.stack([two(f'M3 insert {j} against its hole in the plate') for j in (1, 2, 3, 4)], -2)
        unit, _, self.m3_room = in_play(q, (g('holes of the motor plate') - M3) / 2, g('motor unit, direction'), g('motor unit, how far'))
        self.seat, self.room = -q.mean(-2), pos(self.m3_room)                                              # middle of its play, and how far it can go from there
        self.gear = unit + two('motor on its plate')
        # arms on sectors, frame of the arm: x from pivot to finger
        rib = pos(three('grooves of the sector, {}') - three('ribs of the arm, {}')) / 2
        t, sx, sy = (three('arm in its ribs, {}, ' + w) for w in ('turned', 'x', 'y'))
        neck = pos(RING['neck'] - three('neck of the arm, {}')) / 2
        if how['outward']:
            t, sx, sy = np.ones_like(t), 0 * t, 0 * t
        f = np.maximum(1, np.abs(t) + np.maximum(np.abs(sx), np.abs(sy)))
        self.turned = rib / RIB_R * t / f                                                                  # rad, plus = this arm stands more open than its sector
        n = np.stack([0 * neck, neck], -1) if how['outward'] else polar('neck in the big bearing', neck)
        s = np.stack([sx, sy], -1) * (rib / f)[..., None]
        lean = three2('lower end of the sector leans, {}')
        self.q = W_UP * (n + s) - (1 - W_UP) * lean                                                        # teeth against the axis they turn about
        tip = n + G_LOW * (n + s + lean) + three2('finger off its place, {}') + three2('finger leans, {}')
        self.fx, self.fy = P.L * (1 + self.shrink) + tip[..., 0], tip[..., 1]
        self.r = three('soft sleeve, {}') + g('soft sleeves thicker, all')[..., None]
        # teeth
        self.axis = W_UP * self.up + (1 - W_UP) * self.low
        self.half = (how['teeth'] + g('teeth of the gear thinner')[..., None]) / 2 - g('plastic on the tooth faces, all sectors')[..., None] - three('plastic on the tooth faces, {}')      # half of the play at the drawn distance
        self.uneven = three('teeth not equal, {}')
        if how['centered']:
            self.gear = self.set_gear(Hand.at(self, how['moved']))
        if how['gauge']:
            self.turned = self.set_arms(Hand.at(self, (POST,)), rib / RIB_R, move + np.stack([g('post of the gauge off the middle, x'), g('post of the gauge off the middle, y')], -1))
        Hand.at(self, self.o)

    def at(self, openings):
        """directions of the arms and run-out of the gear at these openings"""
        world = np.radians(np.array(P.PIVOTS) + 180 + np.array([P.phi(o) for o in openings])[:, None])     # (opening, pivot)
        self.u, self.v = np.stack([np.cos(world), np.sin(world)], -1), np.stack([-np.sin(world), np.cos(world)], -1)
        th = np.asarray(self.d['tooth of the gear that stands off'], float)[..., None] - np.radians([P.motor_deg(o) for o in openings])
        self.ecc = np.asarray(self.d['gear off the axis of the motor'], float)[..., None, None] * np.stack([np.cos(th), np.sin(th)], -1)
        self.shift = self.q[..., None, :, :1] * self.u + self.q[..., None, :, 1:] * self.v
        return self

    def mesh(self, gear=None):
        """pivot and teeth of the sector against the gear: outward and round the hand, (hand, opening, pivot)"""
        w = self.axis[..., None, :, :] - (self.gear if gear is None else gear)[..., None, None, :] - self.ecc[..., :, None, :] + self.shift
        return (w * self.out).sum(-1), (w * self.tang).sum(-1)

    def backlash(self, gear=None):
        """play along the pitch circle, (hand, opening, pivot)"""
        return 2 * self.half[..., None, :] + 2 * TAN * self.mesh(gear)[0]

    def set_gear(self, _):
        """four M3 loose, the sectors turned to and fro, then tightened: a mesh that is too tight pushes the motor unit away from it, as far as the holes of its plate let it"""
        gear = self.gear
        on_plate = gear - self.seat                                    # motor on its plate and where the unit stood by chance
        home = gear
        for _ in range(8):
            j = self.backlash(gear).min(-2) - self.uneven
            i = j.argmin(-1)
            need = np.maximum(.02 - np.take_along_axis(j, i[..., None], -1)[..., 0], 0) / (2 * TAN)
            gear = gear - need[..., None] * self.out[i]
            way = gear - home + (home - self.seat - self._plate())      # from the middle of the play
            n = np.hypot(way[..., 0], way[..., 1])
            gear = self.seat + self._plate() + way * np.minimum(1, self.room / np.maximum(n, 1e-9))[..., None]
        del on_plate
        return gear

    def set_arms(self, _, most, middle):
        """the three M6 of the arms are loose, every finger is pushed against the round post of the gauge, then they are tightened. Gives the turn of each arm against its sector, as far as its ribs let it"""
        self.turned = np.zeros_like(most)
        p = self.tips(-1)[..., 0, :, :] - middle[..., None, :]
        want = -(np.hypot(p[..., 0], p[..., 1]) - self.r) / turn_mm(POST)
        x = -((want + most).min(-1) + (want - most).max(-1)) / 2       # the motor stands where all three arms have the most room
        return np.clip(want + x[..., None], -most, most)

    def _plate(self):
        return np.stack([np.asarray(self.d['motor on its plate, x'], float), np.asarray(self.d['motor on its plate, y'], float)], -1)

    def turn(self, side):
        """sector against its drawn angle, rad, plus = open. side -1: the spring presses the teeth, +1: the motor pushes the finger"""
        a, t = self.mesh()
        return (t + side * (TAN * a + self.half[..., None, :])) / P.RS

    def tips(self, side, free=True):
        """middle of each finger at the height of the fingertip, motor at the angle that belongs to the opening. free = nothing pulls at the finger, else the part pushes it outward as far as the bearings let it"""
        turn = self.turn(side) + self.turned[..., None, :]
        foot = (G_UP * self.up - G_LOW * self.low)[..., None, :, :] + P.R * self.out
        u, v = self.u + turn[..., None] * self.v, self.v - turn[..., None] * self.u
        p = foot + self.fx[..., None, :, None] * u + self.fy[..., None, :, None] * v
        if free:
            return p
        return p + (self.rock() / 2)[..., None, :, None] * p / np.hypot(p[..., 0], p[..., 1])[..., None]

    def rock(self):
        """how far a fingertip can be rocked to and fro because the bearings have air, both ways added"""
        return G_UP * self.gap_up + G_LOW * self.gap_low

    def circle(self):
        """the round part that all three fingers touch when the motor presses: its middle (hand, opening, 2) and its diameter"""
        p = self.tips(1, free=False)
        e, rho = np.zeros(p.shape[:-2] + (2,)), np.broadcast_to(self.o / 2, p.shape[:-2]).copy()
        for _ in range(4):
            w = p - e[..., None, :]
            n = np.hypot(w[..., 0], w[..., 1])
            f = n - self.r[..., None, :] - rho[..., None]
            J = np.concatenate([-w / n[..., None], -np.ones(n.shape + (1,))], -1)
            x = np.linalg.solve(J, -f[..., None])[..., 0]
            e, rho = e + x[..., :2], rho + x[..., 2]
        return e, 2 * rho

    def reach(self, side):
        """distance from the axis of the hand to the inside of each finger, (hand, opening, pivot)"""
        p = self.tips(side)
        return np.hypot(p[..., 0], p[..., 1]) - self.r[..., None, :]

    def fixed(self, force, stiff=None):
        """a part that cannot move stands on the axis of the hand. force = mean of the three, stiff = N/mm of one finger. N of each finger"""
        near, push = self.reach(-1)[..., 0, :], self.reach(1)[..., 0, :]                 # here the spring brings the finger to the part, here the motor pushes it
        k = stiff or TIP_K
        spring = spring_force(self.o[0], self.how['wound'])
        zero = near.min(-1, keepdims=True)
        near, push = near - zero, push - zero
        lo, hi = np.zeros(near.shape[:-1]), np.full(near.shape[:-1], 30.0)
        f = lambda x: np.where(x[..., None] >= near, spring, 0.0) + k * np.maximum(0, x[..., None] - push)
        for _ in range(40):
            m = (lo + hi) / 2
            more = f(m).sum(-1) < 3 * force
            lo, hi = np.where(more, m, lo), np.where(more, hi, m)
        return f(hi)


def spring_force(o, wound, back=0.0):
    """N of one finger from its spring. back = friction of the motor, N m"""
    return (P.SPRING['rate'] * (wound + P.phi(o) - P.PHI0) - DRAG - back * 1000 * P.RATIO / 3) / turn_mm(o)


def many(f, d, size=20_000):
    """f(dict) in pieces, so that 200,000 hands need little memory"""
    n = max(np.shape(v)[0] for v in d.values())
    if n <= size:
        return f(d)
    return np.concatenate([f({k: v[i:i + size] for k, v in d.items()}) for i in range(0, n, size)])


def ask(state, name, need, openings, what, unit='mm', note='', how=None):
    """one question to the hand: what(Hand) gives one number for each hand"""
    how = how or STATES[state]
    s = errors(Stack(name, need, unit=unit, samples=N), how)
    s.chain(lambda d: many(lambda q: what(Hand(q, how, openings)), {k: np.atleast_1d(v) for k, v in d.items()}))
    return keep(s, state, name, note)


def sample(how, n=N):
    """all random hands: dict name -> sizes"""
    box = {}
    s = errors(Stack('sample', (None, None), samples=n), how)
    s.chain(lambda d: (box.update(d) if np.shape(d['noses of the crown']) == (n,) else None, np.asarray(d['noses of the crown'], float))[1])
    s.result
    return box


CENTER = lambda h: np.hypot(*np.moveaxis(h.circle()[0][..., 0, :], -1, 0))
PLACES = ((P.CLOSED + .2, 'closed'), (80.0, '80 mm open'), (150.0, '150 mm open'))


def questions(st):
    ask(st, 'Teeth, play at the tightest place of the whole stroke', LIMIT['tooth'], STROKE, lambda h: (h.backlash().min(-2) - h.uneven).min(-1), note=WHY['tooth'])
    ask(st, 'Play of one fingertip while its spring presses, 80 mm open', LIMIT['play'], (80.0,), lambda h: h.rock()[..., 0], note=WHY['play'])
    ask(st, 'Play of one fingertip without spring force, 80 mm open', LIMIT['play'], (80.0,),
        lambda h: h.rock()[..., 0] + (np.maximum(h.backlash()[..., 0, 0], 0) + math.radians(16 / 60) * P.RP) * turn_mm(80) / P.RS, note=WHY['play'])
    for o, n in PLACES:
        ask(st, f'Middle of a held round part, distance from the axis of the hand, {n}', LIMIT['center'], (o,), CENTER, note=WHY['center'])
    ask(st, 'The same middle moves between closed and 150 mm', LIMIT['wander'], (P.CLOSED + .2, 150.0), lambda h: np.hypot(*np.moveaxis(np.diff(h.circle()[0], axis=-2)[..., 0, :], -1, 0)), note=WHY['wander'])
    for o, n in PLACES:
        ask(st, f'Last finger behind the first one, part that cannot move, {n}', LIMIT['last'], (o,), lambda h: np.ptp(h.reach(-1)[..., 0, :], -1), note=WHY['last'])
    for w, n, f in (('Strongest', 'strongest', np.max), ('Weakest', 'weakest', np.min)):
        ask(st, f'{w} finger {FIXED}', (None, None), (80.0,), lambda h, f=f: f(h.fixed(FORCE[80]), -1), 'N')
    ask(st, 'Opening when the first sector meets its rubber stop', LIMIT['stop'], (150.0,),
        lambda h: h.circle()[1][..., 0] + 2 * turn_mm(150) * (np.radians(PB.OVER) - (np.stack([h.d[f'rubber stop, {k}'] for k in K3], -1) - PB.PAD['t']) / (sum(PB.PAD['r']) / 2) - h.turn(-1)[..., 0, :]).min(-1), note=WHY['stop'])


def heights(st):
    """fingertips: one higher than the other. The arm lies on the inner ring of its big bearing, the sleeve stands on the arm"""
    how = STATES[st]
    s = errors(Stack('Highest fingertip above the lowest one, closed', LIMIT['height'], samples=N), how)
    for k in K3:
        s.add(f'lip of the crown, height, {k}', 0, 'print_height_own')
        s.add(f'arm from the bearing to its top, {k}', 0, 'print_height_own')
        s.add(f'soft sleeve, length, {k}', 48.4, 'tpu_all')

    def f(d):
        h = Hand(d, how, (P.CLOSED + .2,))
        lean = -P.L * ((h.up - h.low) / (UP - LOW) * h.u[0]).sum(-1)         # each pivot leans, its finger goes down or up
        z = np.stack([d[f'lip of the crown, height, {k}'] + d[f'arm from the bearing to its top, {k}'] + d[f'soft sleeve, length, {k}'] for k in K3], -1) + lean
        return np.ptp(z, -1)
    s.chain(lambda d: many(f, {k: np.atleast_1d(v) for k, v in d.items()}))
    keep(s, st, note=WHY['height'])


def spring_fill(s, wound, three=False):
    s.add('springs stiffer, %', 0, tuple(process('spring_rate'))[:4], unit='%')
    for k in (K3 if three else ('one',)):
        s.add(f'free angle of the spring, {k}', wound, n_(15, EST + 'the shop gives no limit for the angle of the free legs'), unit='deg')
        s.add(f'slots for the legs, {k}', 0, n_(1.5, EST + '0.4 at 18 from the pivot'), unit='deg')
    return s


def spring_turn(d, o, k='one'):
    """N mm on one arm at the opening o"""
    return P.SPRING['rate'] * (1 + d['springs stiffer, %'] / 100) * (d[f'free angle of the spring, {k}'] + d[f'slots for the legs, {k}'] + P.phi(o) - P.PHI0)


def power_stack(wound):
    s = spring_fill(Stack('Force of each finger without power, closed', LIMIT['power'], 'N', samples=N), wound)
    s.add('drag of the two bearings of an arm', DRAG, (-5, 10, 'skewed', 'iris/calc.py: 10 to 25 N mm, assumed'), unit='N mm').add('friction of the motor', BACK, (-.05, .05, 'uniform', EST + 'CubeMars gives 0.1 N m without a limit'), unit='N m')
    return s.chain(lambda d: (spring_turn(d, 4) - d['drag of the two bearings of an arm'] - d['friction of the motor'] * 1000 * P.RATIO / 3) / turn_mm(4))


def wait_stack(wound, o=150):
    s = spring_fill(Stack(f'Torque to keep the hand open at {o} mm', LIMIT['wait'], 'N m', samples=N), wound, True)
    return s.chain(lambda d: sum(spring_turn(d, o, k) for k in K3) / P.RATIO / 1000)


def left_stack(wound):
    s = spring_fill(Stack('Spring, degrees left to its limit when the hand is fully open', LIMIT['wound'], 'deg', samples=N), wound)
    s.add('limit of the spring', SPRING_TOP[0], n_(SPRING_TOP[1], 'shop page: 250 +/-25 degrees'), unit='deg')
    return s.chain(lambda d: d['limit of the spring'] - (d['free angle of the spring, one'] + d['slots for the legs, one'] + P.PHI1 - P.PHI0))


def springs(st):
    w = STATES[st]['wound']
    keep(power_stack(w), st, note=WHY['power'])
    keep(wait_stack(w), st, note=WHY['wait'])
    keep(left_stack(w), st, note=WHY['wound'])


def winding():
    """the same springs wound less or more: hands of 100 that miss the one or the other limit, and how far open 99 of 100 hands can wait"""
    rows = []
    for w in (80, 84, 88, 92, 96):
        p, t = power_stack(w).result, wait_stack(w).result
        wide = next((o for o in range(150, 60, -5) if wait_stack(w, o).result.outside <= 1), 0)
        q, u = np.percentile(p.values, (5, 50, 95)), np.percentile(t.values, (5, 50, 95))
        rows.append(dict(wound_deg=w, **{f'power_{k}_N': round(float(v), 2) for k, v in zip(('p5', 'p50', 'p95'), q)}, below_limit_percent=round(p.outside, 2), **{f'wait_{k}_Nm': round(float(v), 3) for k, v in zip(('p5', 'p50', 'p95'), u)}, above_limit_percent=round(t.outside, 2), waits_to_mm=wide, over_spring_limit_percent=round(left_stack(w).result.outside, 2)))
    return rows


def drift():
    """body, crown and sectors are the same plastic, only the gear is steel"""
    s = Stack('Teeth, change of the play after the build (warm, damp, settled)', LIMIT['drift'], samples=N)
    w = P.R - P.RS
    s.add('body warmer than on the bench, K', 0, (-10, 35, 'uniform', 'room 10 to 25 °C at rest, 60 °C at the motor'), gain=2 * TAN * 1e-6 * (w * 24 - P.RP * 11.7), unit='K')
    s.add('PET-CF takes up water, %', 0, tuple(process('print_water_flat'))[:4], gain=2 * TAN * w / 100, unit='%')
    s.add('teeth and bearings wear in', 0, (0, .02, 'uniform', EST + 'no figure published'), gain=1)
    keep(s, B, note=WHY['drift'])


# ================================================================ what moves the middle of a held part, and what each step brings
GROUPS = {'Arms turned in the play of their ribs': ('arm in its ribs', 'ribs of the arm', 'grooves of the sector'),
          'Crown pushed or turned on its three noses': ('crown, ', 'noses of the crown', 'holes for the noses', 'nose '),
          'Motor unit off the middle': ('M3 insert', 'holes of the motor plate', 'motor unit', 'motor on its plate', 'gear off', 'tooth of the gear'),
          'Places of the six bearing seats': ('seat of the', 'right angle', 'shrinkage'),
          'Air in and around the bearings': ('bore for the', 'neck of the arm', 'lower end of the sector, ', 'clearance inside', 'big bearing in its bore', 'neck in the big'),
          'Teeth of the three sectors not equal': ('plastic on the tooth', 'teeth of the gear', 'teeth not equal'),
          'Fingers and sectors not straight': ('lower end of the sector leans', 'finger off', 'finger leans', 'soft sleeve')}


def shares(state, n=40_000):
    """only one group of errors at a time, all others as drawn: how far the middle of a held part moves, 95 of 100 hands below"""
    how = STATES[state]
    d = sample(how, n)
    drawn = {c.name: c.nominal for c in errors(Stack('x'), how).items}
    left = set(d)
    rows = []
    for name, keys in GROUPS.items():
        own = {q for q in d if q.startswith(keys)}
        left -= own
        x = {q: d[q] if q in own else np.full(n, drawn[q]) for q in d}
        c = many(lambda q: Hand(q, how, (80.0,)).circle()[0][..., 0, :], x)
        rows.append((name, float(np.percentile(np.hypot(*(c - c.mean(0)).T), 95))))
    assert left <= {f'rubber stop, {k}' for k in K3} | {f'post of the gauge off the middle, {q}' for q in 'xy'}, left
    return sorted(rows, key=lambda r: -r[1])


def more(n=40_000):
    """for the text only: what if every steel core stood in the middle of its socket, and what if only the arms gave way"""
    how, out = STATES[B], {}
    d = sample(how, n)
    late = lambda q: np.percentile(many(lambda x: np.ptp(Hand(x, how, (80.0,)).reach(-1)[..., 0, :], -1), q), 50)
    out['core'] = float(late(d | {k: v * .10 / .14 for k, v in d.items() if k.startswith('finger off its place')}))         # only `print_pos` is left
    rib = np.stack([np.maximum(d[f'grooves of the sector, {k}'] - d[f'ribs of the arm, {k}'], 0) for k in K3], -1)
    out['ribs'] = float(np.median(rib)) / RIB_R * turn_mm(80)                                                                # from one end of their play to the other
    f = many(lambda x: np.sort(Hand(x, how, (80.0,)).fixed(FORCE[80], STIFF[1]), -1), d)
    out |= dict(strong=float(np.median(f[:, 2])), weak=float(np.median(f[:, 0])), none=100 * float((f[:, 0] < 1).mean()))
    return out


def alike(d, c=.87):
    """the same spread for every single part, but three parts of one print job come out alike: c = share of the common part. process.json counts every part on its own"""
    d = dict(d)
    for n in ('neck of the arm, {}', 'lower end of the sector, {}', 'bore for the big bearing, {}', 'bore for the small bearing, {}', 'ribs of the arm, {}', 'grooves of the sector, {}'):
        x = np.stack([d[n.format(k)] for k in K3], -1)
        m, sd = x.mean(), x.std()
        z = (x - m) / sd
        y = m + sd * (c * z.sum(-1, keepdims=True) / math.sqrt(3) + math.sqrt(1 - c * c) * (z - z.mean(-1, keepdims=True)) * math.sqrt(1.5))
        d |= {n.format(k): y[:, i] for i, k in enumerate(K3)}
    return d


def steps():
    """the changes one after the other: percent of hands with a tight mesh, and the other results, middle and 95 of 100"""
    rows, today = [], STATES[B]
    for name, how, same in (('first drawings, play 0.20', STATES[Z], False),
                            ('motor unit centered', STATES[Z] | dict(centered=True, moved=MOVED), False),
                            ('play 0.30', STATES[Z] | dict(teeth=.30), False),
                            ('play 0.30 and motor unit centered', today | dict(fits=OLD, glue=False, outward=False), False),
                            ('the same, and the big bearings glued', today | dict(fits=OLD, outward=False), False),
                            ('the same, and every arm pushed outward', today | dict(fits=OLD), False),
                            ('the same, and more air at the bearings: our pages today', today, False),
                            ('our pages today, but with the hand opened all the way while the gear finds the middle', today | dict(moved=STROKE), False),
                            ('our pages today, if the three arms come out of the printer alike', today, True),
                            ('arms set with the gauge instead', STATES[C], False)):
        d = sample(how)
        d = alike(d) if same else d
        tight = many(lambda x: (lambda h: (h.backlash().min(-2) - h.uneven).min(-1))(Hand(x, how, STROKE)), d)
        h80 = many(lambda x: (lambda h: np.stack([h.rock()[..., 0], CENTER(h), np.ptp(h.reach(-1)[..., 0, :], -1)], -1))(Hand(x, how, (80.0,))), d)
        rows.append(dict(name=name, tight=100 * float((tight < 0).mean()), last_out=100 * float((h80[:, 2] > LIMIT['last'][1]).mean()), **{k: [float(v) for v in np.percentile(h80[:, i], (5, 50, 95))] for i, k in enumerate(('play', 'center', 'last'))}))
    return rows


def task(what, n):
    """one piece of the work, for a process of its own"""
    global N
    N = n
    if what[0] == 'state':
        st = what[1]
        questions(st), heights(st)
        if st in (B, C):
            springs(st)
        if st == B:
            drift()
        return ALL, SIZES, VAL
    return dict(steps=steps, shares=shares, winding=winding, more=more)[what[0]](*what[1:])


def calculate(n=N, workers=4):
    """everything, in several processes. Each piece gets a fresh one, because it adds its stacks to the lists of its process"""
    from concurrent.futures import ProcessPoolExecutor
    jobs = [('state', st) for st in (Z, A, B, C)] + [('steps',), ('shares', B), ('shares', C), ('winding',), ('more',)]
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as pool:
        got = list(pool.map(task, jobs, [n] * len(jobs)))
    for a, b, v in got[:4]:
        ALL.extend(a), SIZES.extend(b), VAL.update(v)
    return dict(steps=got[4], share={B: got[5], C: got[6]}, winding=got[7], more=got[8])


# ================================================================ pictures and page
INK, GREY, LIGHT, BLUE, RED = '#191919', '#666666', '#c4c4c4', '#257de0', '#ec4647'


def figure(w, h, title, sub):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    fig = Figure(figsize=(w, h), facecolor='white')
    FigureCanvasAgg(fig)
    fig.text(.04, 1 - .30 / h, title, fontsize=14, fontweight='bold', color=INK, va='center')
    for i, t in enumerate(sub.split('\n')):
        fig.text(.04, 1 - (.62 + .25 * i) / h, t, fontsize=11, color=GREY, va='center')
    return fig


def targets(path, title, sub, rows, rings=(.5, 1.0)):
    """rows = [(name, x and y of the hands)]: each dot is one hand, the rings are distances from the axis"""
    fig = figure(8, 5.3, title, sub)
    for i, (name, xy) in enumerate(rows):
        ax = fig.add_axes([.05 + .48 * i, .05, .42, .42 * 8 / 5.3])
        r = np.hypot(*xy.T)
        for q in rings:
            ax.add_patch(__import__('matplotlib.patches', fromlist=['Circle']).Circle((0, 0), q, fill=False, color=INK if q == rings[-1] else LIGHT, lw=1.6 if q == rings[-1] else 1.2))
            ax.text(0, q + .02, f'{q:.1f} mm', ha='center', va='bottom', fontsize=10, color=GREY)
        ax.scatter(*xy[:600].T, s=7, color=np.where(r[:600] > rings[-1], RED, BLUE), alpha=.55, lw=0)
        ax.plot([-.06, .06], [0, 0], color=INK, lw=1.4)
        ax.plot([0, 0], [-.06, .06], color=INK, lw=1.4)
        ax.set_xlim(-1.14, 1.14), ax.set_ylim(-1.14, 1.14)
        ax.axis('off')
        ax.set_title(f'{name}\n95 of 100 hands within {np.percentile(r, 95):.2f} mm', fontsize=11.5, color=INK, pad=6)
    fig.savefig(path, dpi=130)


def panels(path, title, sub, rows, lim, xlabel, lo, top):
    """the same bars in every row: how many hands have this value"""
    h = 1.75 + 1.15 * len(rows)
    fig = figure(8, h, title, sub)
    edges = np.arange(math.floor(lo / .01) * .01, top + .005, .01)
    for i, (name, v) in enumerate(rows):
        ax = fig.add_axes([.04, (.62 + 1.15 * (len(rows) - 1 - i)) / h, .93, .75 / h])
        n, _ = np.histogram(v, edges)
        m = (edges[1:] + edges[:-1]) / 2
        ax.bar(m, n, .008, color=np.where((m < lim[0]) | (m > lim[1]), RED, BLUE))
        for x in lim:
            if edges[0] < x < edges[-1]:
                ax.axvline(x, color=INK, lw=1.2)
        out = 100 * float(((v < lim[0]) | (v > lim[1])).mean())
        ax.text(.995, 1.02, f'{name}: {share(out)} of 100 hands', transform=ax.transAxes, ha='right', va='bottom', fontsize=11, color=INK)
        ax.set_xlim(edges[0], edges[-1])
        ax.set_yticks([])
        for q in ('left', 'right', 'top'):
            ax.spines[q].set_visible(False)
        ax.spines['bottom'].set_color(LIGHT)
        ax.tick_params(colors=GREY, labelsize=10, labelbottom=i == len(rows) - 1)
    ax.set_xlabel(xlabel, color=GREY, fontsize=11)
    fig.savefig(path, dpi=130)


f2 = lambda v: f'{v:.2f}'.replace('-0.00', '0.00')
span = lambda a, b: f'{f2(a)} to {f2(b)}'


def share(x):
    return 'under 0.1' if x < .05 else f'{x:.1f}' if x < 9.95 else f'{x:.0f}'


def table(rows, states):
    """all stacks as a table in Markdown"""
    out = ['| Stack | State | Needed | Drawn | Worst case | Usual | Half of the hands are below | Outside, of 100 | Verdict | Biggest causes |', '|---|---|---|---|---|---|---|---|---|---|']
    for n in dict.fromkeys(x['stack'] for x in rows):
        for st in states:
            for x in rows:
                if x['stack'] == n and x['state'] == st:
                    out.append(f"| {n} | {st} | {x['need']}, {x['unit']} | {f2(x['nominal'])} | {span(x['worst_lo'], x['worst_hi'])} | {span(x['usual_lo'], x['usual_hi'])} | {f2(x['p50'])} | {share(x['outside_percent'])} | {x['verdict']} | {'; '.join(x['contributors'].split('; ')[:2])} |")
    return '\n'.join(out)


def page(F):
    q = {(x['stack'], x['state']): x for x in ALL}
    t = lambda st: q['Teeth, play at the tightest place of the whole stroke', st]
    mid = lambda st, o='80 mm open': q[f'Middle of a held round part, distance from the axis of the hand, {o}', st]
    last = lambda st, o='80 mm open': q[f'Last finger behind the first one, part that cannot move, {o}', st]
    play, free = (lambda st, n=n: q[f'Play of one fingertip {n}, 80 mm open', st] for n in ('while its spring presses', 'without spring force'))
    wander = lambda st: q['The same middle moves between closed and 150 mm', st]
    hi, lo = (lambda st, n=n: q[f'{n} finger {FIXED}', st] for n in ('Strongest', 'Weakest'))
    power, wait, left = (lambda st, n=n: q[n, st] for n in ('Force of each finger without power, closed', 'Torque to keep the hand open at 150 mm', 'Spring, degrees left to its limit when the hand is fully open'))
    tip, stop, dr = q['Highest fingertip above the lowest one, closed', B], q['Opening when the first sector meets its rubber stop', B], q['Teeth, change of the play after the build (warm, damp, settled)', B]
    none = 100 * float((VAL[f'Weakest finger {FIXED}', B] < 1).mean())
    over3 = 100 * float((VAL['Play of one fingertip without spring force, 80 mm open', B] > .3).mean())
    seat = float(np.median(sample(STATES[B], 20_000)['bore for the big bearing, front'])) - RING['big']
    p3 = lambda x: f"{f2(x['p5'])}, {f2(x['p50'])} and {f2(x['p95'])}"
    s3 = lambda r: p3(dict(zip(('p5', 'p50', 'p95'), r['play'])))
    M = F['more']
    step = {r['name']: r for r in F['steps']}
    at = lambda n: next(r for k, r in step.items() if k.startswith(n))
    steps_ = '\n'.join(f"| {n[0].upper() + n[1:]} | {share(r['tight'])} | {f2(r['play'][1])} ({span(r['play'][0], r['play'][2])}) | {f2(r['center'][1])} ({f2(r['center'][2])}) | {f2(r['last'][1])} ({f2(r['last'][2])}) | {share(r['last_out'])} |" for n, r in step.items())
    a, b = dict(F['share'][B]), dict(F['share'][C])
    shares_ = '\n'.join(f'| {k} | {f2(v)} | {f2(b[k])} |' for k, v in a.items())
    springs_ = '\n'.join(f"| {r['wound_deg']}°{', as drawn' if r['wound_deg'] == STATES[B]['wound'] else ''} | {r['power_p50_N']:.1f} N ({r['power_p5_N']:.1f} to {r['power_p95_N']:.1f}) | {share(r['below_limit_percent'])} | {r['wait_p50_Nm']:.2f} N m ({r['wait_p5_Nm']:.2f} to {r['wait_p95_Nm']:.2f}) | {share(r['above_limit_percent'])} | {r['waits_to_mm']} mm |" for r in F['winding'])
    limits = '\n'.join(f'| {n} | {nd} | {w} |' for n, nd, w in (
        ('Play of the teeth at the tightest place', '0 or more', WHY['tooth']), ('Play of one fingertip', f"{LIMIT['play'][1]} or less", WHY['play']), ('Middle of a held round part off the axis of the hand', f"{LIMIT['center'][1]} or less", WHY['center']),
        ('The same middle moves while the opening changes', f"{LIMIT['wander'][1]} or less", WHY['wander']), ('Last finger behind the first one, part that cannot move', f"{LIMIT['last'][1]} or less", WHY['last']), ('One fingertip higher than another', f"{LIMIT['height'][1]} or less", WHY['height']),
        ('Opening at the rubber stops', f"{LIMIT['stop'][0]} or more", WHY['stop']), ('Force of a finger without power, closed', f"{LIMIT['power'][0]} N or more", WHY['power']), ('Torque to keep the hand open at 150 mm', f"{LIMIT['wait'][1]} N m or less", WHY['wait'])))
    text = f"""# OLGA Iris, the drive: how the errors add up

> **Status: calculated.** Nothing is measured yet. The limits of each part come from [process.json](process.json), most limits of printed parts are our estimate.

This page follows the drive of the Iris: motor unit, steel gear, three toothed sectors, three arms, three fingers and three springs. It says what is left when every part is a little off, how well the three fingers meet, and what has to be done by hand. All numbers come from [iris_drive.py](iris_drive.py): {N:,} random hands, each with {len(errors(Stack('x'), STATES[B]).items)} errors. The way of counting is on the [first page](README.md#how-the-calculation-works). The fits of bearings, cores and screws are in [iris_fits.md](iris_fits.md). The steps are those of the [build guide](../iris/BUILD.md). A typical hand is the one in the middle: half of the hands are better, half are worse. Sizes in mm, forces in N.

## In short

1. The teeth run free since the change of 2 January 2027. With the first drawings {share(t(Z)['outside_percent'])} of 100 hands had a place where the teeth jam. Now the teeth have 0.30 of play instead of 0.20, and the gear finds its middle before the motor unit is screwed tight: {share(t(B)['outside_percent'])} of 100.
2. A fingertip has {f2(play(B)['p50'])} of play in a typical hand while its spring presses, and {f2(play(B)['p95'])} or less in 95 of 100. Our limit is {LIMIT['play'][1]}.
3. The three fingers do not arrive at the same moment. At 80 mm the last one is {f2(last(B)['p50'])} behind the first in a typical hand, and {f2(last(B)['p95'])} or less in 95 of 100.
4. A round part that can move is still held by three equal forces, because the fingers push it to the place where all three touch. That place is {f2(mid(B)['p50'])} from the axis of the hand in a typical hand and {f2(mid(B)['p95'])} or less in 95 of 100. Our limit is {LIMIT['center'][1]:.1f}. {share(mid(B)['outside_percent'])[0].upper() + share(mid(B)['outside_percent'])[1:]} of 100 hands miss it.
5. A part that cannot move gets three different forces. With {FORCE[80]:.0f} N as the mean, the strongest finger of a typical hand presses with {hi(B)['p50']:.0f} N and the weakest with {lo(B)['p50']:.0f} N. In {share(none)} of 100 hands one finger does not touch at all.
6. A small gauge would make the hand twice as exact. The last finger is then {f2(last(C)['p50'])} behind the first instead of {f2(last(B)['p50'])}, and a held part is {f2(mid(C)['p50'])} off the axis instead of {f2(mid(B)['p50'])}. It lasts only as long as no fingertip is pushed with more than about {HOLDS(80):.0f} N. Our guide does not have this step.
7. Without power the closed fingers hold with little force. {power(B)['p50']:.1f} N are left at each finger after friction, and {share(power(B)['outside_percent'])} of 100 hands are below the {LIMIT['power'][0]} N that we ask of the other hands.

![Where the middle of a held round part lies](results/iris_drive_center.png)

## What the builder does

### Big bearings, step 1

Each 6805 goes in with a thin film of epoxy on its outer ring. Its printed seat is {f2(seat)} wider than the bearing in the middle case. Without glue the arm can rock in it. With the first drawings the play of a fingertip was {s3(at('play 0.30 and motor'))} in 5, 50 and 95 of 100 hands without glue, and {s3(at('the same, and the big'))} with it.

The small bearing under each sector cannot be glued, because its wave washer has to lift it. Since 2 January 2027 it has more air outside and inside, so that most of these parts go together without sandpaper ([iris_fits.md](iris_fits.md#bearing-seats-sleeves-and-cores)). That costs {f2(at('the same, and more')['play'][1] - at('the same, and every')['play'][1])} of play at the fingertip of a typical hand: now it is {p3(play(B))}.

### Steel cores of the fingers, step 1

Each finger stands on a steel core that is glued into the socket of its arm. The glue holds the core where it stands, so it does not tilt when the finger is pushed. It does not put the core into the middle of the socket. We count 0.10 for that, and 0.10 for the place of the socket in the arm. A core exactly in the middle would not help: the last finger would still be {f2(M['core'])} behind the first in a typical hand.

### Gear and motor unit, steps 2, 7 and 8

The teeth of the gear swing 0.10 at most against a pointer. When the motor unit goes into the body, its four M3 stay one turn loose until the hand was opened 20 mm on a string and closed by its springs, five times. Teeth that are too tight push the motor unit away, as far as its holes let it. Then the screws are tightened.

| What is done | Hands with a tight place in the teeth, of 100 | Play of a fingertip while its spring presses: half of the hands below (5 to 95 of 100) | Middle of a held part off the axis, 80 mm open: half below (95 of 100 below) | Last finger behind the first: half below (95 of 100 below) | Hands in which that is more than {LIMIT['last'][1]}, of 100 |
|---|---|---|---|---|---|
{steps_}

### Arms, step 8

The three ribs under each arm have 0.1 of play to each side. At the fingertip that is about 0.4 to each side, more than any other error. The guide says: push the arm outward while you tighten it. That takes the hands in which the last finger is too late from {share(at('the same, and the big bearings glued')['last_out'])} to {share(at('the same, and every arm')['last_out'])} of 100. It brings more when the three arms come out of the printer alike, and we do not know if they do.

After that only friction under the M6 on top holds the arm, up to about {HOLDS(80):.0f} N at its fingertip, 80 mm open ({M6_TORQUE} N m, friction 0.2, the head of the screw not counted). A grip from outside pushes the arm against its ribs, where it stands already. A finger that is pulled outward harder than that, for example when it catches on something, moves to the other end of its ribs, {M['ribs']:.1f} at the fingertip. Then it stays there until a grip from outside is just as hard. A grip from inside is too weak for that.

To close the hand on a loose round bar does not help, because three fingers always meet on a bar that can move. It takes a post that stands still in the middle of the crown. This is our proposal:

1. The crown gets a round recess in the middle of its top, 10.2 wide and 1.6 deep. The gauge is a printed post {POST:.0f} thick and 64 high with a pin of 10.0 that goes into the recess.
2. Do this after the first brake test, with the board on the motor lead. Open the hand on the string, set the gauge in and let the springs close the hand on it.
3. Loosen the three M6 on top of the arms by half a turn. Push each finger against the post and tighten its M6 again. The drop of Loctite belongs to this moment, not to the first time.

This proposal has a weak point. Only friction holds an arm in this place, and the hardest grip at 80 mm presses with {FORCE[80]:.0f} N on each finger, as much as friction can hold. So a hard grip can move the arms to the end of their ribs, and the work with the gauge is lost.

## What matters most

Each line lets only one group of errors act, all others are as drawn. The number is how far the middle of a held part moves, 95 of 100 hands below, 80 mm open.

| What is off | Our pages today | With the gauge |
|---|---|---|
{shares_}

### Teeth

The printed teeth make most of the spread. 0.1 more plastic on each face takes 0.2 of play away, so the flow of the printer matters more than the place of any bearing. After some weeks the play grows by {span(dr['usual_lo'], dr['usual_hi'])}. Body, crown and sectors are the same plastic and grow together when they get warm or damp.

### Play at the fingertip

While the springs press it is {p3(play(B))} in 5, 50 and 95 of 100 hands. When something pulls a finger outward harder than its spring, the teeth and the gearbox of the motor add their play: {p3(free(B))}. {share(free(B)['outside_percent'])} of 100 hands are then above {LIMIT['play'][1]}, and {share(over3)} of 100 above the 0.3 that we ask of OLGA Rail. Here the larger play in the teeth has its price.

### Middle of a held part

Closed, at 80 mm and at 150 mm half of the hands are within {f2(mid(B, 'closed')['p50'])}, {f2(mid(B)['p50'])} and {f2(mid(B, '150 mm open')['p50'])}. A robot can learn a constant error. It cannot learn that the middle moves when the opening changes: {f2(wander(B)['p50'])} in a typical hand between closed and 150 mm, and more than {LIMIT['wander'][1]} in {share(wander(B)['outside_percent'])} of 100 hands. With the gauge that is {share(wander(C)['outside_percent'])} of 100.

### A part that cannot move

The play of the teeth helps here. The first finger that touches waits with the force of its spring, about 13 N at 80 mm, until the motor has taken up the play of its teeth. Then it gives way until the others arrive. With the gauge the strongest finger of a typical hand has {hi(C)['p50']:.0f} N instead of {hi(B)['p50']:.0f}, and the weakest {lo(C)['p50']:.0f} instead of {lo(B)['p50']:.0f}.

We count {TIP_K:.0f} N/mm for one fingertip, from the [strength calculation](../../dev/simulation/fea/olga/results/iris.md) of the whole hand. A stiffer hand would share the force worse. If only the arms and their bearings gave way ({STIFF[1]:.0f} N/mm), the strongest finger of a typical hand would have {M['strong']:.0f} N and the weakest {M['weak']:.0f}, and in {share(M['none'])} of 100 hands one finger would not touch at all.

### Heights and opening

One fingertip stands up to {f2(tip['p95'])} higher than another in 95 of 100 hands, mostly because the soft sleeves are not equally long. The first sector meets its rubber stop at {span(stop['usual_lo'], stop['usual_hi'])} of opening, so the hand opens to 150.

### Springs

The springs are wound by 80 degrees when the hand is closed. Then {power(B)['p5']:.1f} to {power(B)['p95']:.1f} N are left at a closed finger without power. To keep the hand open at 150 mm takes {wait(B)['p5']:.2f} to {wait(B)['p95']:.2f} N m, and the motor can hold {LIMIT['wait'][1]:.2f} for ever. The same springs can be wound more, but what the closed hand wins, the open hand loses:

| Wound in the closed hand | Each finger without power, closed: half of the hands below (5 to 95 of 100) | Less than {LIMIT['power'][0]} N, of 100 hands | Torque to wait at 150 mm | More than {LIMIT['wait'][1]:.2f} N m, of 100 hands | 99 of 100 hands can wait at |
|---|---|---|---|---|---|
{springs_}

This spring cannot give both in every hand. A softer one with more turns can, see [the experiments](../../dev/simulation/experiments/iris/README.md). The winding does not change the play of a fingertip. It only changes how hard one must pull before the play of the teeth shows. At 88 degrees the spring keeps {left(C)['usual_lo']:.0f} degrees or more to its limit.

![Play of the teeth](results/iris_drive_teeth.png)

## Limits

They were fixed before the calculation.

| Question | Limit | Why |
|---|---|---|
{limits}

## All stacks

"Usual" holds 99.7 of 100 hands. "Outside" is the share of hands outside the need. Worst case means all errors of a hand at their limits at once, each in the worst direction. No hand is like this. "Before the change" are the drawings of 1 January 2027 after the coupon. In "as printed" the parts that are too tight were scraped until they fit, see [iris_fits.md](iris_fits.md). "With both proposals" has the gauge for the arms and springs that are wound by {STATES[C]['wound']:.0f} degrees, which our guide does not have.

{table(ALL, (Z, A, B, C))}

## What we do not know

- How straight a finger stands. We count 0.2 at the tip, from the floor of the socket and the end of the steel core. No figure is published.
- How much alike three equal parts of one print job are. We count every part on its own. Only for the teeth and the soft sleeves we count most of the error as the same on all three.
- The free angle of the springs: the shop gives no limit. We count 15 degrees.
- How well the epoxy keeps the big bearing in the middle of its seat while it sets. We count any place inside the gap.
"""
    with open(os.path.join(HERE, 'iris_drive.md'), 'w', encoding='utf-8', newline='\n') as h:
        h.write(text)


def pictures(F):
    def middle(st):
        how = STATES[st]
        return many(lambda x: Hand(x, how, (80.0,)).circle()[0][..., 0, :], sample(how, 20_000))
    targets(os.path.join(OUT, 'iris_drive_center.png'), 'Where the middle of a held round part lies', 'Each dot is one of 600 random hands, 80 mm open. The cross is the axis of the hand,\nthe black ring our limit. Calculated, nothing is measured.', [('Our pages today', middle(B)), ('Arms set with the gauge', middle(C))])
    tooth = lambda how: many(lambda x: (lambda h: (h.backlash().min(-2) - h.uneven).min(-1))(Hand(x, how, STROKE)), sample(how))
    panels(os.path.join(OUT, 'iris_drive_teeth.png'), 'The teeth no longer jam', 'Play of the teeth at the tightest place of each hand. Red: below 0, the teeth jam there.\nCalculated, nothing is measured.',
           [('First drawings, play 0.20', tooth(STATES[Z])), ('Play 0.30', tooth(STATES[Z] | dict(teeth=.30))), ('Play 0.30 and motor unit centered', tooth(STATES[B]))], (0, 9), 'Play of the teeth, mm. Higher bar = more hands', -.2, .45)


def main(n=N, workers=4):
    os.makedirs(OUT, exist_ok=True)
    F = calculate(n, workers)
    write_csv(os.path.join(OUT, 'iris_drive.csv'), ALL)
    write_csv(os.path.join(OUT, 'iris_drive_sizes.csv'), [r for r in SIZES if r['share_of_spread_percent'] >= .05])      # the others change nothing
    write_csv(os.path.join(OUT, 'iris_drive_steps.csv'), [dict(name=r['name'], tight_percent=r['tight'], last_over_limit_percent=r['last_out'], **{f'{k}_{p}': r[k][i] for k in ('play', 'center', 'last') for i, p in enumerate(('p5', 'p50', 'p95'))}) for r in F['steps']])
    write_csv(os.path.join(OUT, 'iris_drive_springs.csv'), F['winding'])
    write_csv(os.path.join(OUT, 'iris_drive_shares.csv'), [dict(group=k, today_mm=v, gauge_mm=dict(F['share'][C])[k]) for k, v in F['share'][B]])
    pictures(F)
    page(F)
    return F


if __name__ == '__main__':
    import time
    t0 = time.time()
    F = main(20_000 if 'quick' in sys.argv else N, 1 if 'one' in sys.argv else 4)
    for q in ALL:
        print(f"{q['state'][:16]:16s} {q['stack'][:84]:84s} {q['need'][:13]:13s} n {q['nominal']:8.3f} w {q['worst_lo']:7.2f} {q['worst_hi']:7.2f} u {q['usual_lo']:7.3f} {q['usual_hi']:7.3f} p {q['p5']:7.3f} {q['p50']:7.3f} {q['p95']:7.3f} out {q['outside_percent']:6.2f} {q['contributors'][:90]}")
    print(round(time.time() - t0), 's')
