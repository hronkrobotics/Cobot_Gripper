"""Tolerances of the body, the foot, the robot side, the board and the options of OLGA Link and OLGA Rail.

    python body_foot.py          about half a minute, no CAD program. Writes body_foot.md, results/body_foot.csv and results/body_foot_*.png

Drawn sizes are read from the CAD files (common/olga_shared.py, link/params*.py, rail/params*.py, common/fingers.py, common/olga_camera.py), so a change there
comes through here. Limits come from process.json. How the adding up works: stack.py and README.md. Nothing is built, all results are calculations.
raw = first print, no coupon.  tuned = after the coupon.  "new" in a name = with the proposed change.
"""
import importlib
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'results')
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.path.join(MECH, 'cadkit'), os.path.join(MECH, 'common')]
from stack import OURS, Stack, expansion, layer_steps, play, write_csv        # noqa: E402
import olga_shared as S                                                      # noqa: E402
import fingers as F                                                          # noqa: E402
import camera as C                                                           # noqa: E402
import olga_camera as OC                                                     # noqa: E402
from changed_sizes import before                                             # noqa: E402


def hand(name):
    """params.py and params_body.py of one hand. Both hands use the same file names"""
    sys.path.insert(0, os.path.join(MECH, name))
    for m in ('params', 'params_body'):
        sys.modules.pop(m, None)
    d, b = importlib.import_module('params'), importlib.import_module('params_body')
    sys.path.pop(0)
    return d, b


LD, LB = hand('link')
RD, RB = hand('rail')

MODES = ('raw', 'tuned')
E = lambda lo, hi, why, kind='normal': (lo, hi, kind, f'{OURS}: {why}')
HALF = lambda lo, hi, src, kind='normal': (lo / 2, hi / 2, kind, src)


class St(Stack):
    """Stack with short words for printed sizes. part = one print, all its lengths shrink together"""

    def __init__(self, name, need, mode, unit='mm', samples=100_000):
        super().__init__(name, need, unit, samples=samples)
        self.mode = mode

    def shrink(self, name, length, part, gain=1.0):
        return self.add(f'{name}, shrinkage', 0, f'print_scale_{self.mode}', gain, share=f'shrinkage {part}', length=length)

    def flat(self, name, length, part, gain=1.0, tol='print_pos'):
        """distance of two places in the plane of the bed"""
        return self.add(name, length, tol, gain).shrink(name, length, part, gain)

    def face(self, name, gain=1.0):
        """one printed wall face, + = more plastic. On top of print_pos, which is only the distance of two hole centers"""
        return self.add(f'{name}, face', 0, 'print_face_' + self.mode, gain)

    def slot(self, name, length, part, gain=1.0, open_=False):
        t = 'print_slot_raw' if self.mode == 'raw' else 'print_slot_open_tuned' if open_ else 'print_slot_tuned'
        return self.flat(name, length, part, gain, t)

    def outside(self, name, length, part, gain=1.0):
        return self.flat(name, length, part, gain, f'print_xy_{self.mode}')

    def high(self, name, top, bottom=0.0, gain=1.0):
        """height above the bed, or distance of two faces above the bed, in whole layers"""
        h = layer_steps(top, 0.2, bottom=bottom).printed
        own = 'print_height_tall' if h > 15 else 'print_height_own' if bottom else 'print_height_tuned'
        return self.add(name, h, own, gain)


T = {}                  # (key, mode, version) -> stack
INFO = {}               # key -> dict(area, why, hands)


def stack(key, area, name, need, why, versions=('now',)):
    """decorator: function(s, version) fills the stack. Builds raw and tuned for every version"""
    INFO[key] = dict(area=area, name=name, why=why, versions=versions)

    def deco(f):
        for v in versions:
            for m in MODES:
                s = St(f'{key} {name}' + ('' if v == 'now' else f' ({v})') + f' [{m}]', need, m)
                f(s, v)
                T[key, m, v] = s
        return f
    return deco


# ================================================================ foot
FL = 'common/olga_shared.py'
P, ST = S.PLATE, dict(S.STRIP, gap=before(FL, S.STRIP['gap'], .1), glue=before(FL, S.STRIP['glue'], .05))      # the sizes before the change, see changed_sizes.py
FOOT_Z0, UR_SEAT, MP_TIP = before(FL, S.FOOT_Z0, .2), before(FL, S.UR_SEAT, 5.4), before('rail/params_body.py', RB.MP_TIP, 8.9)
RADM = math.pi / 180
SKIRT = S.LEDGE_Z - FOOT_Z0
DEEPER = 'pocket 0.1 deeper, 0.1 longer'
NEW_STRIP = dict(gap=0.2, glue=0.15)


def glue(v):
    return ST['glue'] if v == 'now' else NEW_STRIP['glue']


@stack('F1', 'Foot', 'Skirt of the shells over the robot flange', (0.0, None), 'The hand must stand on the metal plate. If the plastic skirt touches the flange first, the hand rocks', ('now', 'skirt 0.2 shorter'))
def _(s, v):
    s.add('Robot Plate, thickness', P['t'], 'cnc_m_30')
    s.flat('Skirt, ledge to lower edge', SKIRT - (0 if v == 'now' else 0.2), 'shell', -1)
    s.add('Ledge, layer peaks pressed flat', 0, 'print_settle_wall')
    s.face('Ledge', -1).face('Lower edge', -1)


@stack('F1d', 'Foot', 'Rear Door over the UR Adapter, OLGA Link on UR20 and UR30', (0.0, None), 'The adapter is 100 wide and reaches under the door. The flange of 63 does not', ('now', 'skirt 0.2 shorter'))
def _(s, v):
    z = LB.DOOR_SCREWS[0][2]
    s.add('Robot Plate, thickness', P['t'], 'cnc_m_30')
    s.flat('Back shell, ledge to the screw of the door', z - S.LEDGE_Z, 'back').face('Ledge', -1)
    s.add('Insert of the door', 0, 'insert_pos')
    s.flat('Door, screw to lower edge', z - FOOT_Z0 - (0 if v == 'now' else 0.2), 'door', -1).face('Door, lower edge', -1)


@stack('F2', 'Foot', 'Screw hole of the strip above the thread, strips glued WITHOUT the plate as gauge', (0.0, 0.3), 'Below 0 the side screws lift the body off its ledge. Above 0.3 the screw does not find its thread')
def _(s, v):
    s.add('Thread below the front face of the plate', P['t'] - S.SIDE_Z, 'cnc_m_6')
    s.flat('Ledge to the middle of the strip pocket', S.LEDGE_Z - S.SIDE_Z - S.SIDE_UP, 'shell', -1).face('Ledge', -1)
    s.add('Strip somewhere in its pocket', 0, play(2 * ST['gap'], 0, 'play drawn in olga_shared.STRIP'))
    s.add('Hole in the strip', 0, 'laser_pos')


@stack('F2g', 'Foot', 'The same, strips glued WITH the plate as gauge', (-0.1, 0.1), 'The screws hold the strip while the glue sets, so only small errors stay')
def _(s, v):
    s.add('Body not quite down while gluing', 0, E(-0.05, 0.0, 'a person presses it down by hand, a sheet of paper (0.1) does not go in', 'uniform'), -1)
    s.add('Screw heads settle in the cones', 0, E(-0.03, 0.03, 'light screws while gluing, full torque later'))
    s.add('Ledge, layer peaks pressed flat', 0, 'print_settle_wall')


@stack('F3x', 'Foot', 'Robot Plate in the foot, across (x)', (0.0, 0.8), 'The foot must go over the plate by hand')
def _(s, v):
    s.slot('Pocket between the side walls', 2 * (P['x'] + S.PLAY), 'shell')
    s.add('Robot Plate, 70.4', 2 * P['x'], (-0.1, 0.1, 'normal', 'drawing robot_plate.pdf, note 7'), -1)


@stack('F3y', 'Foot', 'Robot Plate in the foot, front to rear (y), OLGA Rail', (0.0, 0.9), 'The same. Here the size is a height of the print')
def _(s, v):
    d = P['y'] + S.PLAY
    for h in ('front', 'rear'):
        s.high(f'{h} shell, parting line to skirt', RB.YO, RB.YO - d)
    s.add('Robot Plate, 58', 2 * P['y'], (-0.1, 0.1, 'normal', 'drawing robot_plate.pdf, note 7'), -1)


@stack('F4L', 'Foot', 'Ledges of front and back shell at one height, OLGA Link', (-0.15, 0.15), 'Each shell stands on the plate with its own two screws. ' + OURS + ': 0.15 is what the screws can still close, a step above it stays')
def _(s, v):
    d = LB.SHOULDER[0][1] - S.LEDGE_Z
    for h, g in (('front', 1), ('back', -1)):
        s.flat(f'{h} shell, ledge to shoulder screw', d, h, g).face(f'{h} ledge', g)
    s.add('Post in its socket, ribs', 0, E(-0.05, 0.05, 'three crush ribs hold the post, 0.05 each side'))


@stack('F4R', 'Foot', 'Ledges of front and rear shell at one height, OLGA Rail', (-0.15, 0.15), 'The same')
def _(s, v):
    d = sum(z for _, z in RB.PINS) / 2 - S.LEDGE_Z
    for h, g in (('front', 1), ('rear', -1)):
        s.flat(f'{h} shell, ledge to the dowels', d, h, g, (-0.071, 0.071, 'normal', 'print_pos, mean of two dowels')).face(f'{h} ledge', g)
    s.add('Dowels in their holes', 0, E(-0.04, 0.04, 'four dowels share the play of drilled holes'))


@stack('F5', 'Foot', 'Foot Strip stands proud of the side of the foot', (-0.35, 0.05), 'It must be flush or a little deep. Proud strips push the camera bracket off and show', ('now', DEEPER))
def _(s, v):
    s.add('Foot Strip, thickness', ST['t'], 'sheet_3')
    s.add('Black layer of the strip, both faces', 0, (0.01, 0.025, 'uniform', 'anod_black_hole, an outside size grows by the same amount'))
    s.add('Film of epoxy', 0, 'glue_film')
    s.add('Pocket, depth', ST['t'] + glue(v), 'print_scale_' + s.mode, -1).face('Outside of the foot', -1).face('Floor of the pocket', 1)


@stack('F6', 'Foot', 'Foot Strips between the outer ends of their two pockets (y), front and rear together', (0.0, None), 'With the plate as gauge the screws say where the strips sit. Their ends must not meet the pockets first. The plate can move in the foot, so front and rear share the air', ('now', DEEPER))
def _(s, v):
    for h in ('front', 'rear'):
        s.flat(f'{h} pocket, parting line to end', S.SIDE_Y[0] + ST['l'] / 2 + (ST['gap'] if v == 'now' else NEW_STRIP['gap']), h, tol='print_height_tuned')
        s.add(f'{h} strip, hole to end', ST['l'] / 2, 'laser_size', -1)
    s.add('Threads in the plate, front to rear', 2 * S.SIDE_Y[0], 'cnc_pos_default', -1)


TOGETHER = 'both halves closed on the plate'


@stack('F7', 'Foot', 'Front and rear screw holes of the strips against the threads in the plate (y)', (-0.15, 0.15), OURS + ': a cone does not let a screw move aside. Above 0.15 the side screws pull the parting line open or bend the plastic', ('now', TOGETHER))
def _(s, v):
    if v == 'now':
        for h in ('front', 'rear'):
            s.add(f'{h} shell alone on the plate while gluing', 0, E(-0.1, 0.4, 'nothing sets the shell front to rear. The strip meets the end of its pocket after 0.1, the M4 meets its hole of 4.8 after 0.4', 'uniform'))
    s.add('Parting line, not quite closed or cleaned', 0, E(-0.05, 0.05, 'a chip or a ridge between the halves'))
    s.add('Screw heads settle in the cones', 0, E(-0.03, 0.03, 'light screws while gluing, full torque later'))


@stack('F8', 'Foot', 'Air between front and rear Foot Strip at the parting line, OLGA Rail', (0.0, None), 'If the strips meet, they keep the halves apart')
def _(s, v):
    s.add('Threads in the plate, front to rear', 2 * S.SIDE_Y[0], 'cnc_pos_default')
    for h in ('front', 'rear'):
        s.add(f'{h} strip, hole to end', ST['l'] / 2, 'laser_size', -1)


MARK = 'marks on the drawing'
for _k, _n, _d, _t in (('F9z', 'height', P['t'] - S.SIDE_Z, 'cnc_m_6'), ('F9y', 'front to rear', 2 * S.SIDE_Y[0], 'cnc_pos_default')):
    @stack(_k, 'Foot', f'Hand moves to another robot plate, {_n} of the side threads', (-0.15, 0.15), OURS + ': the strips were set with the first plate. 0.15 is what the screws can still pull', ('now', MARK))
    def _(s, v, d=_d, tl=_t):
        for q, g in (('first', 1), ('second', -1)):
            s.add(f'{q} plate', d, tl if v == 'now' else (-0.05, 0.05, 'normal', 'proposed mark on the drawing'), g)


@stack('R1', 'Foot', 'Centering Ring, air in height between plate and UR Adapter', (0.1, None), 'If the ring is too tall the plate does not lie flat. The recess of CR3 and UR e-series is 2 mm deeper than this one')
def _(s, v):
    s.add('Recess in the Robot Plate', 3.0, 'cnc_m_6').add('Recess in the UR Adapter', S.UR_T - 7.8, 'cnc_m_6')
    s.high('Ring', 6.6, 0, -1)


# ================================================================ screws and threads
SINK = lambda s, head, gain: (s.add('Countersink, width', 0, 'csk_width', gain / 2), s.add('Screw head, width', 0, head, -gain / 2))


@stack('S1', 'Screws', 'Side screw M4 x 10 in the Robot Plate', (4.0, 7.75), '1 x diameter in aluminum at least, full thread is 7.75 deep (drawing)')
def _(s, v):
    s.add('Side of the foot minus head below it', S.FOOT_X - S.SCREW_SINK - S.PLATE['x'], (-0.1, 0.1, 'normal', 'print_pos'), -1)
    s.add('Screw 10', 10, 'screw_length_8_10')
    s.add('Plate, half of 70.4', 0, (-0.05, 0.05, 'normal', 'drawing robot_plate.pdf, note 7'))
    SINK(s, 'csk_head_m3', 1)
    s.add('Strip deeper or prouder', 0, 'sheet_3', -1)


@stack('S2', 'Screws', 'M4 x 16 of the camera bracket in the Robot Plate', (4.0, 7.75), 'At 7.75 the full thread ends. Then the screw stops before the bracket is tight')
def _(s, v):
    s.outside('Leg of the bracket', OC.LEG['x1'] - OC.LEG['x0'], 'bracket', -1)
    s.add('Screw 16', 16, 'screw_length_12_16')
    s.add('Foot side and air beside the leg, minus head', OC.LEG['x0'] - S.SCREW_SINK - S.PLATE['x'], (-0.1, 0.1, 'normal', 'print_pos'), -1)
    s.add('Plate, half of 70.4', 0, (-0.05, 0.05, 'normal', 'drawing robot_plate.pdf, note 7'))
    s.add('Countersink in the print, width', 0, 'print_hole_' + s.mode, 0.5)
    s.add('Screw head, width', 0, 'csk_head_m3', -0.5)


@stack('S3', 'Screws', 'M6 x 10 in the robot flange (CR3, UR e-series)', (5.0, 7.5), 'Thread 8 deep by the makers, 0.5 left for the bottom')
def _(s, v):
    s.add('Screw 10', 10, 'screw_length_8_10')
    s.add('Robot Plate, thickness', P['t'], 'cnc_m_30', -1)
    s.add('Head pocket, depth', P['t'] - S.M6_SEAT, 'cnc_m_6')


@stack('S4', 'Screws', 'M8 x 12 in the UR20 and UR30 flange', (5.0, 7.0), 'The maker allows 7 at most', ('now', 'seat 0.2 higher'))
def _(s, v):
    up = 0 if v == 'now' else 0.2
    s.add('Screw 12', 12, 'screw_length_12_16')
    s.add('UR Adapter, thickness', S.UR_T, 'cnc_m_30', -1)
    s.add('Head pocket, depth', S.UR_T - UR_SEAT - up, 'cnc_m_30')


@stack('S5', 'Screws', 'M3 x 50 in the insert of the shoulder post, OLGA Link', (3.0, 6.0), '1 x diameter at least. The hole behind the insert ends at 6.2')
def _(s, v):
    s.add('Screw 50', 50, 'screw_length_40_50')
    s.high('Back shell, head to parting line', LB.Y0 - LB.YB, 0.1, -1)
    s.high('Front shell, post in front of the parting line', LB.YF - LB.POST_Y, LB.YF - LB.Y0)
    s.add('Countersink in the print, width', 0, 'print_hole_' + s.mode, 0.5)
    s.add('Screw head, width', 0, 'csk_head_m3', -0.5)


@stack('S6', 'Screws', 'M3 x 40 in the insert of the front shell, OLGA Rail', (3.0, 6.0), '1 x diameter at least, the hole behind the insert is long')
def _(s, v):
    s.add('Screw 40', 40, 'screw_length_40_50')
    s.high('Rear shell, head to parting line', RB.YO, 0.1, -1)
    s.add('Countersink in the print, width', 0, 'print_hole_' + s.mode, 0.5)
    s.add('Screw head, width', 0, 'csk_head_m3', -0.5)


@stack('S7', 'Screws', 'M3 x 12 of the motor plate, air at the end of the hole, OLGA Rail (one washer)', (0.1, None), 'If the tip meets the plastic, the plate stays loose', ('now', 'hole 0.4 deeper'))
def _(s, v):
    s.flat('Hole for the tip', MP_TIP + (0 if v == 'now' else 0.4), 'shell')
    s.add('Motor Plate', RD.MP_T, 'sheet_3')
    s.add('Washer', 0.5, 'washer_m3')
    s.add('Screw 12', 12, 'screw_length_12_16', -1)


# ================================================================ shells, door, motor
@stack('J1L', 'Shells', 'Shoulder posts go into their sockets, OLGA Link', (0.0, None), 'Air of the worse post. Ribs of 0.05 press on purpose and are not counted')
def _(s, v):
    x = LB.SHOULDER[0][0]
    for q in ('left', 'right'):
        s.add(f'{q} socket', 2 * LB.POST_R + .3, 'print_hole_' + s.mode).add(f'{q} post', 2 * LB.POST_R, 'print_xy_' + s.mode)
    s.add('Posts, distance from the middle', 0, (-0.05, 0.05, 'normal', 'print_pos, half of the distance'))
    s.add('Sockets, distance from the middle', 0, (-0.05, 0.05, 'normal', 'print_pos, half of the distance'))
    s.add('Front shell, shrinkage', 0, 'print_scale_' + s.mode, length=x).add('Back shell, shrinkage', 0, 'print_scale_' + s.mode, length=x)

    def f(d):
        way = d['Posts, distance from the middle'] - d['Sockets, distance from the middle'] + d['Front shell, shrinkage'] - d['Back shell, shrinkage']
        l, q = ((d[f'{w} socket'] - d[f'{w} post']) / 2 for w in ('left', 'right'))
        return np.where(np.abs(way) * 2 < np.abs(l - q), np.minimum(l, q), (l + q) / 2 - np.abs(way))       # the shell moves sideways until both posts have the same air
    s.chain(f)


def pins(d):
    """four dowels: the shells shift and turn until the worst dowel has the most air. Result = that air. Checked against an exact search (linear programming)"""
    xy = np.array([(q * x, z) for x, z in RB.PINS for q in (1, -1)])
    xy = xy - xy.mean(0)
    n, k = len(xy), 60.0                                    # k: turn is counted as a way 60 mm from the middle, so that all three steps have the same size
    ex = np.stack([d[f'x{i}'] + d['scale'] * xy[i, 0] + d['skew'] * xy[i, 1] for i in range(n)])
    ez = np.stack([d[f'z{i}'] + d['scale'] * xy[i, 1] for i in range(n)])
    air = np.stack([(d[f'front hole {i}'] + d[f'rear hole {i}'] - 2 * d['pin']) / 2 for i in range(n)])
    X, Z = xy[:, 0:1], xy[:, 1:2]
    a = (X * (ez - ez.mean(0)) - Z * (ex - ex.mean(0))).sum(0) / (xy ** 2).sum()
    p = np.stack([-ex.mean(0), -ez.mean(0), -a * k])        # start: best fit of the middles
    best = np.full(ex.shape[1:], -np.inf)
    for step in 0.05 * 0.93 ** np.arange(90):               # then always away from the tightest dowel
        rx, rz = ex + p[0] - p[2] / k * Z, ez + p[1] + p[2] / k * X
        r = np.hypot(rx, rz)
        v = air - r
        j = v.argmin(0)
        best = np.maximum(best, v.min(0))
        pick = lambda q: np.take_along_axis(q, j[None], 0)[0]
        ux, uz = pick(rx / np.maximum(r, 1e-9)), pick(rz / np.maximum(r, 1e-9))
        g = np.stack([ux, uz, (-ux * xy[j, 1] + uz * xy[j, 0]) / k])
        p = p - step * g / np.maximum(np.sqrt((g ** 2).sum(0)), 1e-9)
    return best


UPPER, ALL32, NODRILL = 'upper rear holes 3.2', 'all rear holes 3.2', 'upper rear holes 3.2, not drilled'


@stack('J1R', 'Shells', 'Four dowels go into both shells, OLGA Rail', (-0.05, None), 'Air of the worst dowel when the shells sit as well as they can, holes drilled by hand. ' + OURS + ': 0.05 of press on each side is still a push by hand',
       ('now', UPPER, NODRILL, ALL32, 'one printer, as drawn', 'one printer, ' + UPPER))
def _(s, v):
    s.samples = 20_000
    one = v.startswith('one')
    sc = 0.1 if one else 1.414 * (0.175 if s.mode == 'tuned' else 0.2)
    sk = 0.12 * RADM * (2 if one else 1.414)         # both shells lie the same way on the bed, in the hand they are mirrored: the skew of one printer counts twice
    s.add('scale', 0, (-sc / 100, sc / 100, 'normal', f'{OURS}: same printer, same spool, 0.1 % apart' if one else f'print_scale_{s.mode}, difference of two shells'))
    s.add('skew', 0, (-sk, sk, 'normal', 'print_skew, difference of two shells'))
    s.add('pin', 3.0, 'dowel_m6_3')
    for i in range(4):                               # 0 and 1 are the lower dowels
        wide = v == ALL32 or ((v.endswith(UPPER) or v == NODRILL) and i > 1)
        s.add(f'x{i}', 0, (-0.141, 0.141, 'normal', 'print_pos, two shells')).add(f'z{i}', 0, (-0.141, 0.141, 'normal', 'print_pos, two shells'))
        s.add(f'front hole {i}', 3.0, 'print_hole_drilled').add(f'rear hole {i}', 3.2 if wide else 3.0, 'print_hole_small_' + s.mode if wide and v == NODRILL else 'print_hole_drilled')
    s.chain(pins)


for _k, _n, _x, _l, _j in (('J4L', 'M3 x 50 of OLGA Link', LB.SHOULDER[0][0], 46, 'post in its ribs'), ('J4R', 'M3 x 40 of OLGA Rail', RB.COLS[1][0], 36, 'play of the dowels')):
    @stack(_k, 'Shells', f'Long screw finds its insert, {_n}', (-0.3, None), f'Air of the screw in its hole at the parting line. {OURS}: below 0 it bends, 0.3 over {_l} mm takes about {3 * 205000 * 1.6 * 0.3 / _l ** 3:.0f} N, less than a hand has')
    def _(s, v, x=_x, j=_j):
        s.add('hole', 3.4, 'print_hole_small_' + s.mode).add('screw', 3.0, (-0.1, 0.0, 'normal', OURS + ': outside of an M3 thread'))
        for q in ('front', 'back'):
            s.add(f'place {q}', 0, 'print_pos').add(f'shrinkage {q}', 0, 'print_scale_' + s.mode, length=x)
        s.add('insert', 0, 'insert_pos').add('joint', 0, E(-0.1, 0.1, j))
        s.chain(lambda d: (d['hole'] - d['screw']) / 2 - np.abs(d['place front'] - d['place back'] + d['shrinkage front'] - d['shrinkage back'] + d['insert'] + d['joint']))


def seam(s, x, one, two, joint=0.1):
    s.shrink('Shell 1', x, one).shrink('Shell 2', x, two, -1)
    s.add('Outside face of shell 1', 0, 'print_face_' + s.mode).add('Outside face of shell 2', 0, 'print_face_' + s.mode, -1)
    s.add('Joint', 0, E(-joint, joint, 'play of posts or dowels'))


@stack('J2', 'Shells', 'Step along the seam at the widest place, OLGA Rail', (-0.3, 0.3), 'The chamfer of 0.3 on both edges hides a step up to 0.3', ('now', ALL32))
def _(s, v):
    seam(s, RB.W, 'front', 'rear', 0.1 if v == 'now' else 0.2)


@stack('J3a', 'Shells', 'Air at the end of the lower tab, OLGA Link', (0.0, None), 'The parting line must meet first, not the tab')
def _(s, v):
    s.high('Back shell, room behind the parting line', LB.Y0 - LB.YB, LB.TAB['y'] - LB.TAB['c'] - LB.YB)
    s.high('Front shell, tab behind the parting line', LB.YF - LB.TAB['y'], LB.YF - LB.Y0, -1)


@stack('J3b', 'Shells', 'Air under the shoulder posts, OLGA Link', (0.0, None), 'The same for the posts')
def _(s, v):
    s.high('Back shell, depth of the socket', LB.Y0 - LB.YB, LB.POST_Y - .2 - LB.YB)
    s.high('Front shell, length of the post', LB.YF - LB.POST_Y, LB.YF - LB.Y0, -1)


@stack('J3c', 'Shells', 'Dowel against the bottom of both holes, OLGA Rail', (0.0, None), 'The parting line must meet first')
def _(s, v):
    for h in ('front', 'rear'):
        s.add(f'{h} hole, depth', RB.PIN_DEEP + .3, E(-0.2, 0.2, 'drilled by hand, a mark on the drill'))
    s.add('Dowel 3 x 12', 12, 'pin_length_raw', -1)


DOOR = LB.DOOR_T + 0.1


@stack('M1', 'Motor', 'Motor to the Rear Door, OLGA Link', (0.1, None), 'The door must not press on the rear cover of the motor')
def _(s, v):
    s.high('Back shell, lugs of the motor plate above the seat of the door', LD.YR - LB.YB, DOOR)
    s.add('Step of the motor in its plate', LD.YM - LD.YR, 'motor_small')
    s.add('Motor, length', 45.2, 'motor_length', -1)


@stack('M2', 'Motor', 'Motor in the round opening of the back shell, OLGA Link', (0.2, None), 'Air of 0.2 or more all round, so that the shell does not carry the motor')
def _(s, v):
    s.add('Round opening, 54.4', 2 * (LB.DOOR_R - LB.DOOR_OUT), 'print_hole_' + s.mode, 0.5)
    s.shrink('Round opening', LB.DOOR_R - LB.DOOR_OUT, 'back')
    s.add('Motor, half', 26.5, HALF(-0.15, 0.15, 'motor_od'), -1)
    s.add('Middle of the motor', 0, E(-0.2, 0.2, 'three countersunk screws pull the motor plate onto the inserts: places of inserts, holes and cones, mean of three'))


@stack('M3', 'Motor', 'Highest part of the board under the motor, OLGA Rail', (0.5, None), 'Air for cooling and for the wires')
def _(s, v):
    s.flat('Shell, post of the board to the seat of the motor plate', RD.MP_TOP - S.BOARD_TOP, 'shell')
    s.add('Motor Plate', RD.MP_T, 'sheet_3', -1)
    s.add('Motor, face to rear cover', RD.M_RING - RD.M_REAR, 'motor_length', -1)
    s.add('Highest part on the board', getattr(S.BD, 'HIGHEST', 11.53), E(-0.13, 0.13, 'largest value of the makers is 11.66'), -1)


@stack('D1', 'Shells', 'Rear Door in its opening, both sides together, OLGA Link', (0.1, 1.0), 'It must swing in, and the line must look even')
def _(s, v):
    s.slot('Opening', 2 * (LB.DOOR_X + LB.DOOR_GAP), 'back')
    s.outside('Door', 2 * LB.DOOR_X, 'door', -1)


# ================================================================ board
@stack('B1', 'Board', 'Board between front bar and door, OLGA Link', (0.0, 0.8), 'Below 0 the door does not close. Above 0.8 the USB socket leaves its window')
def _(s, v):
    s.high('Back shell, parting line above the seat of the door', LB.Y0 - LB.YB, DOOR)
    s.high('Door, ribs above its plate', LB.BOARD_Y - 25.1 - LB.YB, LB.DOOR_T, -1)
    s.add('Door sits 0.1 off its seat', 0.1, E(-0.1, 0.1, 'the two side screws have 0.4 of air in the shell', 'uniform'))
    s.add('Board, 50 long', 50.0, 'pcb_outline', -1)


@stack('B2', 'Board', 'Front edge of the board under the cam, OLGA Link', (0.3, None), 'The cam turns there. 0.3 is ' + OURS + ': play and bending of the motor plate under load')
def _(s, v):
    rail = S.BOARD_TOP + 0.1
    s.flat('Back shell, rail over the board to the middle of the motor', LB.MZ - rail, 'back')
    s.add('Cam, half of 89.4', LD.CAM_R, HALF(-0.3, 0.3, 'cnc_m_120'), -1)
    s.add('Middle of the motor', 0, E(-0.2, 0.2, 'three countersunk screws pull the motor plate onto the inserts: places of inserts, holes and cones, mean of three'))
    s.add('Run-out of cam and motor', 0, E(0.0, 0.15, 'motor_runout and cnc_runout, both 0.2 across, half counts'), -1)
    s.add('Board bent in the middle', 0, (-0.53, 0.53, 'normal', '0.75 % of 70, https://jlcpcb.com/blog/prevent-pcb-warping, the same as in link_drive.py'))


@stack('B5', 'Board', 'Cut legs under the board over the metal plate, OLGA Rail', (0.5, None), OURS + ': 0.5 of air, because metal on metal is a short circuit. The legs must be cut to 2.0 as the page of the board says')
def _(s, v):
    s.flat('Shell, ledge to the posts of the board', S.BOARD_TOP - S.LEDGE_Z, 'shell').face('Ledge', -1).face('Post', -1)
    s.add('Board, thickness', S.BOARD['t'], 'pcb_thickness', -1)
    s.add('Legs below the board', S.BD.SOLDER, E(-0.5, 0.5, 'cut by hand'), -1)
    s.add('Board bent in the middle', 0, (-0.53, 0.53, 'normal', '0.75 % of 70, https://jlcpcb.com/blog/prevent-pcb-warping'))


@stack('B3', 'Board', 'Transistor Q1 behind the cam, OLGA Link', (0.3, None), 'The cam turns there. 0.3 is our estimate: play and bending of the motor plate under load', ('now', 'board pushed to the rear'))
def _(s, v):
    s.add('CAD distance', 0.79, E(-0.1, 0.1, 'place of the part on the board'))
    s.add('Board moved to the front', 0, E(-0.1, 0.3, 'air drawn in front of and behind the board', 'uniform') if v == 'now' else E(-0.15, 0.05, 'pushed to the rear by hand', 'uniform'), -1)
    s.add('Back shell, lugs to parting line', 0, 'print_height_own')
    s.add('Motor Plate', 0, 'sheet_3')
    s.add('Cam on the motor', 0, 'cnc_m_30')


def four(d):
    """four screws, the board may shift and turn: largest sideways error that is left, minus the air in the holes"""
    q = np.array(S.BOARD_HOLES, float)
    ex = np.stack([d[f'x{i}'] + d['scale'] * q[i, 0] for i in range(4)])
    ey = np.stack([d[f'y{i}'] + d['height'] * np.sign(q[i, 1]) for i in range(4)])
    ex, ey = ex - ex.mean(0), ey - ey.mean(0)
    a = (q[:, 0:1] * ey - q[:, 1:2] * ex).sum(0) / (q ** 2).sum()
    r = np.hypot(ex + a * q[:, 1:2], ey - a * q[:, 0:1])
    return (d['hole'] - 2.0) / 2 - r.max(0)


@stack('B4', 'Board', 'Four M2 through the board into the posts, OLGA Rail', (-0.1, None), 'Air of the worst screw. ' + OURS + ': a thin M2 in plastic gives 0.1')
def _(s, v):
    s.samples = 50_000
    lo, hi = (-0.4, 0.0) if s.mode == 'raw' else (-0.30, 0.05)
    s.add('scale', 0, (lo / 100, hi / 100, 'skewed', f'print_scale_{s.mode}', -0.0015 if s.mode == 'raw' else -0.0012))
    s.add('height', 0, (-0.1, 0.15, 'normal', 'print_height_tall, posts of the two shells apart'))
    s.add('hole', 2.2, 'pcb_hole')
    for i in range(4):
        s.add(f'x{i}', 0, (-0.125, 0.125, 'normal', 'print_pos and pcb_pos')).add(f'y{i}', 0, (-0.125, 0.125, 'normal', 'print_pos and pcb_pos'))
    s.chain(four)


WIN = S.USB_WIN
PLUG = {'now': 12.35, 'plug 11.5 wide': 11.5}


def usb(s, v, link):
    s.add('Window, half', WIN[0] / 2, HALF(-0.15, 0.10, 'print_height') if link else HALF(-0.15, 0.15, 'print_height_tuned'))
    s.add('Plug body, half', PLUG[v] / 2, E(-0.05, 0.05, 'size of a good cable. 12.35 x 6.5 is the largest body in the USB-C standard, from memory'), -1)
    s.add('Socket on the board', 0, 'usb_c')
    if link:
        s.add('Board moved in its room', 0.0, E(-0.1, 0.3, 'air drawn in front of and behind the board', 'uniform'), -1)
        s.add('Shell, stop of the board to the window', 0, 'print_height_own')
    else:
        s.add('Board on its four screws', 0, play(2.2, 2.0, 'M2 in 2.2'))
        s.add('Posts to the window', 0, 'print_height_own')


@stack('U1L', 'Board', 'USB-C plug through its window, worse side, OLGA Link', (0.0, None), 'The plug must reach the socket without force', tuple(PLUG))
def _(s, v):
    usb(s, v, True)


@stack('U1R', 'Board', 'USB-C plug through its window, worse side, OLGA Rail', (0.0, None), 'The same', tuple(PLUG))
def _(s, v):
    usb(s, v, False)


@stack('U1z', 'Board', 'USB-C plug through its window, height', (0.0, None), 'The same, up and down. Plug body 6.5 high')
def _(s, v):
    s.slot('Window, half', WIN[1] / 2, 'shell')
    s.add('Plug body, half', 3.25, E(-0.05, 0.05, 'size of a good cable'), -1)
    s.flat('Board to the window', S.USB_H, 'shell')
    s.add('Socket above the board', -S.USB_H, 'usb_c')
    s.add('Board thickness', 0, (-0.16, 0.16, 'normal', 'pcb_thickness, 10 % of 1.6'))


@stack('G1', 'Board', 'Cable Grommet, play along the cable', (-0.4, 0.5), 'TPU gives 0.4. More than 0.5 of air rattles')
def _(s, v):
    s.add('Grommet, head to lip', 2.7, 'tpu_all')
    s.high('Rear wall', 2.6, 0, -1)


# ================================================================ whole hand on the robot
TIP = {'link': round(LD.TIP_Z, 1), 'rail': RD.TIP_Z}


def tilt(s, lever, x):
    """sideways error at the tips from everything that is not square. x: along the opening, else front to rear"""
    w = 2 * P['x'] if x else 2 * (P['y'] - 2.0)              # the ledges in front and at the rear meet at the middle of their 3.7, not at the edge of the plate
    s.add('Robot Plate, faces not parallel', 0, (-0.1 * lever / w, 0.1 * lever / w, 'normal', 'cnc_flat 0.1 over the plate, times the lever'))
    if x:
        s.add('Ledges left and right not at one height', 0, (-0.1 * lever / w, 0.1 * lever / w, 'normal', 'print_pos, times the lever'))
        s.add('Right angle of the printer, mean of two shells', 0, (-0.12 * RADM * lever * .707, 0.12 * RADM * lever * .707, 'normal', 'print_skew, two shells, times the lever'))
    else:
        s.add('Shells lean over their height on the bed', 0, (-0.1 * lever / 36 * .707, 0.1 * lever / 36 * .707, 'normal', 'print_square 0.1 on 36, two shells, times the lever'))
        s.add('Front and rear ledge not at one height', 0, (-0.15 * lever / w, 0.15 * lever / w, 'normal', 'need of F4 (a higher ledge is filed before gluing), times the lever'))


for _k, _x, _w in (('TAx', True, 'along the opening'), ('TAy', False, 'front to rear')):
    @stack(_k, 'Tool point', f'Tilt of the hand against the robot flange, {_w}', (-0.3, 0.3), OURS + ': 0.3 degrees is about 1 mm at the tips of OLGA Link')
    def _(s, v, x=_x):
        s.unit = 'deg'
        tilt(s, 1 / RADM, x)


def tool(kind, axis):
    z = TIP[kind]

    def f(s, v):
        if axis == 'z':
            s.add('Robot Plate, thickness', P['t'], 'cnc_m_30')
            s.add('Ledges, layer peaks pressed flat', 0, 'print_settle_wall')
            if kind == 'rail':
                s.flat('Shell, ledge to rail', RD.RAIL_Z - S.LEDGE_Z, 'shell')
                s.add('Rail pushed up in its groove', 0, E(0.0, 0.1, 'groove 9.25 for a rail of 9.0, step 2 says push it up', 'uniform'))
                s.add('Jaw, rail to finger seat', RD.SEAT_Z - RD.RAIL_Z, 'cnc_m_30')
                s.add('Warm hand, 20 to 60 °C', 0, expansion(RD.RAIL_Z - 8, 'PET-CF flat', (0, 40)))
            else:
                s.flat('Shell, ledge to the pivots', LD.A[1] - S.LEDGE_Z, 'shell')
                s.add('Arms, 78 at 12 degrees', LD.SEAT_Z - LD.A[1] - LD.H_SEAT, 'print_pos').shrink('Arms', LD.SEAT_Z - LD.A[1] - LD.H_SEAT, 'arms')
                s.flat('Knuckle, pin to finger seat', LD.H_SEAT, 'arms', tol='print_xy_' + s.mode)
                s.add('Play of the pivots', 0, E(-0.1, 0.1, 'four bearings and pins, see the page of the arms'))
                s.add('Warm hand, 20 to 60 °C', 0, expansion(LD.SEAT_Z - 8, 'PET-CF flat', (0, 40)))
            s.outside('Finger, 62', 62.0, 'finger')
        else:
            tilt(s, z - S.LEDGE_Z, axis == 'x')
            s.add('Foot on the plate', 0, E(-0.15, 0.15, 'strips glued with the plate as gauge, body placed by eye in 0.2 of air'))
            s.add('Pin and hole in flange and plate', 0, 'cnc_pos')
            if axis == 'x':
                if kind == 'rail':
                    s.add('Middle between the fingers to the gear', 0, (-0.39, 0.39, 'normal', 'result of rail_drive.md'))
                    s.add('Motor plate on its screws', 0, (-0.3, 0.3, 'uniform', 'notch 3.6 on M3, as in rail_drive.py'))
                else:
                    s.add('Middle between the pads in the body', 0, (-0.98, 0.98, 'normal', 'result of link_arms.md, closed'))
            else:
                s.add('Rails or bearings front to rear', 0, E(-0.25, 0.25, 'print_height_tall and play of the arms'))
                s.add('Finger on its seat', 0, E(-0.2, 0.2, 'M5 in a hole of 5.5'))
    return f


for _h, _n in (('rail', 'OLGA Rail'), ('link', 'OLGA Link, closed')):
    for _a, _w in (('z', 'length'), ('x', 'along the opening'), ('y', 'front to rear')):
        stack(f'T{_h[0].upper()}{_a}', 'Tool point', f'Tool point, {_w}, {_n}', ((TIP[_h] - 1, TIP[_h] + 1) if _a == 'z' else (-1.0, 1.0)),
              OURS + ': 1 mm is what a normal pick forgives without measuring the tool')(tool(_h, _a))


@stack('TY', 'Tool point', 'Turn of the hand about its axis, plate on the flange', (-0.3, 0.3), OURS + ': 0.3 degrees moves the end of a 100 mm part by 0.5')
def _(s, v):
    s.unit = 'deg'
    s.add('Recess in the plate', 31.6, (0.0, 0.1, 'normal', 'drawing robot_plate.pdf'), unit='mm').add('Recess in the robot, 31.5 H7', 31.5, (0.0, 0.025, 'normal', 'UR and CR3 data sheets'), unit='mm')
    s.add('Ring', 31.4, 'print_xy_' + s.mode, unit='mm').add('Ring, shrinkage', 0, 'print_scale_' + s.mode, length=31.4, unit='mm')
    s.add('Where the ring lies in the robot', 0, E(-1, 1, 'anywhere in its air', 'uniform'), unit='share').add('Where the plate lies on the ring', 0, E(-1, 1, 'anywhere in its air', 'uniform'), unit='share')
    s.add('Strips and side screws', 0, (-0.1, 0.1, 'normal', 'print_pos'), unit='mm')
    s.add('Pin hole to the recess, plate', 0, 'cnc_pos_default', unit='mm').add('Pin hole to the recess, robot', 0, (-0.02, 0.02, 'normal', 'flange_circle: pin of the CR3 at 25 +/-0.01, doubled'), unit='mm')

    def f(d):
        ring = d['Ring'] + d['Ring, shrinkage']
        a, b = np.maximum(d['Recess in the robot, 31.5 H7'] - ring, 0) / 2, np.maximum(d['Recess in the plate'] - ring, 0) / 2
        return ((a * d['Where the ring lies in the robot'] + b * d['Where the plate lies on the ring']) / S.DOWEL_X + (d['Pin hole to the recess, plate'] + d['Pin hole to the recess, robot']) / S.DOWEL_X + d['Strips and side screws'] / 35) / RADM
    s.chain(f)


@stack('TS', 'Tool point', 'Hand off and on again on the same plate, move at the tips, OLGA Link', (-0.3, 0.3), OURS + ': below this nobody has to measure again after a change')
def _(s, v):
    z = TIP['link'] - 8
    s.add('Dirt or layer peaks under one ledge', 0, (-0.03 * z / 58, 0.03 * z / 58, 'normal', OURS + ': 0.03 under one ledge, times the lever'))
    s.add('Cones of the four screws', 0, E(-0.05, 0.05, 'metal cone in metal cone'))


# ================================================================ options
@stack('C2', 'Options', 'Camera Bracket over the foot, both sides together', (-0.3, 0.9), OURS + ': the legs bend 0.15 each. Proud strips are counted', ('now', DEEPER))
def _(s, v):
    s.slot('Bracket, inside', 2 * OC.LEG['x0'], 'bracket', open_=True)
    s.outside('Foot, 80 wide', 2 * S.FOOT_X, 'shell')
    d = glue(v)
    for n in ('left', 'right'):
        s.add(f'{n} strip', 0, 'sheet_3').add(f'{n} strip, glue', 0, 'glue_film').add(f'{n} pocket', d, 'print_pos')

    def f(q):
        out = sum(np.maximum(q[f'{n} strip'] + q[f'{n} strip, glue'] - q[f'{n} pocket'], 0) for n in ('left', 'right'))
        a = q['Bracket, inside'] + q['Bracket, inside, shrinkage'] - q['Foot, 80 wide'] - q['Foot, 80 wide, shrinkage']
        return a - out
    s.chain(f)


def picture_point(kind, p, d):
    """place of world point p in the picture (px, second up), camera with errors. The same math as camera.pixel, for arrays"""
    h, t = OC.AIM[(kind, 62)]
    t = (t + d['tilt'] + d['lens up']) * RADM
    yaw, k = (d['turn'] + d['lens side']) * RADM, math.hypot(*C.SENSOR[:2]) / C.SENSOR[2]
    E0 = OC.eye(h, OC.AIM[(kind, 62)][1])
    o = E0[0]
    x, y, z = p[0] - o[0], p[1] - o[1] - d['place y'], p[2] - o[2] - d['place z']
    x, z = x * np.cos(yaw) - z * np.sin(yaw), x * np.sin(yaw) + z * np.cos(yaw)
    # head_frame: + tilt turns the view from +Z toward -Y
    up, ahead = y * np.cos(t) + z * np.sin(t), -y * np.sin(t) + z * np.cos(t)
    w = np.hypot(x, up)
    a = np.degrees(np.arctan2(w, ahead)) * k * (1 + d['lens angle'] / 100)
    return a * x / np.maximum(w, 1e-9), a * up / np.maximum(w, 1e-9)


def aim(s):
    s.add('tilt', 0, E(-3.0, 3.0, 'set by hand with a phone'), unit='deg')
    s.add('turn', 0, E(-1.0, 1.0, 'slide has 0.2 of air on each side of its 29 long guide'), unit='deg')
    s.add('lens up', 0, E(-1.5, 1.5, 'lens against its board, the maker gives nothing'), unit='deg')
    s.add('lens side', 0, E(-1.5, 1.5, 'the same'), unit='deg')
    s.add('place y', 0, E(-0.5, 0.5, 'prints and height set by hand'), unit='mm').add('place z', 0, E(-1.0, 1.0, 'height set with a ruler'), unit='mm')
    s.add('lens angle', 0, E(-5, 5, '140 degrees is a round figure of the maker'), unit='pct')


for _h, _n in (('rail', 'OLGA Rail'), ('link', 'OLGA Link')):
    def _f(s, v, k=_h):
        aim(s)
        zo = {'rail': TIP['rail'], 'link': LD.seat_z(140.0) + 62.0}[k]

        def m(d):
            out = []
            for o, z in ((0.0, TIP[k]), (140.0, zo)):
                for sg in (1, -1):
                    px, py = picture_point(k, (sg * (o / 2 + 1), F.Y, z - 1.5), d)
                    out += [C.SENSOR[0] / 2 - np.abs(px), C.SENSOR[1] / 2 - np.abs(py)]
            return np.min(np.broadcast_arrays(*out), axis=0)
        s.chain(m)
    stack(f'C1{_h[0].upper()}', 'Options', f'Fingertips inside the camera picture, 0 and 140 mm open, {_n}', (20, None), 'Air to the nearest edge of the picture in pixels. Below 0 a tip is outside')(_f)
    for _m in MODES:
        T[f'C1{_h[0].upper()}', _m, 'now'].unit = 'px'


@stack('C3', 'Options', 'Camera aim at the fingertips, from the parts alone', (-1.0, 1.0), 'Error if the program trusts the drawn place of the camera', )
def _(s, v):
    d = math.dist(OC.eye(*OC.AIM[('link', 62)])[0], (0, 0, TIP['link']))
    for n, a, w in (('Tilt set by hand', 3.0, 'set by hand with a phone'), ('Lens against its board', 1.5, 'the maker gives nothing')):
        s.add(n, 0, E(-a * RADM * d, a * RADM * d, f'{a:g} degrees, {w}, times {d:.0f} mm'))
    s.add('Place of the camera', 0, E(-1.0, 1.0, 'height set with a ruler'))


# ================================================================ fingers
SLOT = 6.05
KW = {'now': F.KEY_W, 'key 5.85': 5.85}


@stack('P1R', 'Fingers', 'Key of the finger in the groove of the metal jaw, OLGA Rail', (0.0, 0.4), 'It must go in by hand and not turn much', tuple(KW))
def _(s, v):
    s.add('Groove in the jaw', SLOT, (0.0, 0.05, 'normal', 'drawing of the jaw'))
    s.add('Key', KW[v], 'print_xy_' + s.mode, -1)


@stack('P1L', 'Fingers', 'Key of the finger in the groove of the printed knuckle, OLGA Link', (0.0, 0.4), 'The same', tuple(KW))
def _(s, v):
    s.add('Groove in the knuckle', SLOT, 'print_slot_raw' if s.mode == 'raw' else 'print_slot_open_tuned')
    s.add('Key', KW[v], 'print_xy_' + s.mode, -1)


G = F.GROOVE


@stack('P2', 'Fingers', 'TPU Pad in its dovetail, play along the finger', (-0.2, 0.7), 'TPU gives 0.2 while it slides in. More than 0.7 of air lets the pad move')
def _(s, v):
    s.add('Play drawn, both sides', 2 * G['play'] * math.sqrt(2), 'print_slot_raw' if s.mode == 'raw' else 'print_slot_open_tuned')
    s.add('Rib of the pad', 0, 'tpu_all', -1)


@stack('P2c', 'Fingers', 'Click bump of the pad behind the edge of its dimple', (0.1, 0.7), 'Less than 0.1 does not hold the pad, more than 0.7 does not go in')
def _(s, v):
    s.add('Bump', 0.40, 'tpu_all')
    s.add('Groove, depth', 0, 'print_pos', -1)


@stack('P3', 'Fingers', 'Soft Finger, squeeze of its toe in the Finger Shell', (0.0, 0.5), 'Below 0 the soft finger rattles, the screw alone holds it', ('now', 'toe 0.1 taller'))
def _(s, v):
    s.add('Toe', F.TOE['z'] + 0.1 + (0 if v == 'now' else 0.1), 'tpu_all')
    s.add('Slot in the shell', F.TOE['z'], 'print_slot_raw' if s.mode == 'raw' else 'print_slot_open_tuned', -1)


# ================================================================ pictures, table, page
NEW = {'F1': 'skirt 0.2 shorter', 'F5': DEEPER, 'F6': DEEPER, 'S4': 'seat 0.2 higher', 'S7': 'hole 0.4 deeper', 'J1R': UPPER,
       'F1d': 'skirt 0.2 shorter', 'F7': TOGETHER, 'F9z': MARK, 'F9y': MARK, 'C2': DEEPER}          # proposed changes of the drawn size or of a step
CHANGE = [('Skirt of both hands and the Rear Door end 0.2 higher', ('F1', 'F1d'), 'The robot flange reaches under the skirt, the UR Adapter also under the door. Now a thin robot plate can let the plastic touch it'),
          ('Pocket of the Foot Strip 0.1 deeper and 0.1 longer', ('F5', 'F6'), 'Room for sheet that is 3.15 thick and for the glue'),
          ('The two upper dowel holes in the rear shell of OLGA Rail 3.2 instead of 3.0', ('J1R',), 'Four tight dowels are too many: two shells never have the same distances. The two lower ones stay tight and hold the place'),
          ('Holes for the tips of the motor plate screws 0.4 deeper, OLGA Rail', ('S7',), 'A long screw meets the plastic and the plate stays loose'),
          ('Head seat in the UR Adapter 0.2 higher', ('S4',), 'UR allows 7 mm of screw in its flange'),
          ('Drawing of the Robot Plate: side threads 3.0 +/-0.05 below the front face, 24.0 +/-0.05 apart', ('F9z', 'F9y'), 'Only for a hand that moves between robots: the strips are set with one plate, the next plate has its threads elsewhere')]


def out(k, m='tuned', v='now'):
    return T[k, m, v].result.outside


def pct(x):
    return 'under 0.01 %' if x < 0.01 else f'{x:.2f} %' if x < 1 else f'{x:.1f} %' if x < 9.95 else f'{x:.0f} %'


def span(r, unit, key='usual', digits=2):
    d = 0 if unit == 'px' else digits
    return ' to '.join(f'{round(q, d) + 0:.{d}f}' for q in getattr(r, key))


def verdict(k):
    """fine | fine with a check while building | change needed. Borders as in README.md"""
    if (k in NEW and out(k) > 0.3 and k not in ('C2', 'F9y', 'F9z')) or k == 'F2':
        return 'change needed'
    r = T[k, 'tuned', 'now'].result
    return 'fine' if r.outside <= 0.3 and (r.fits or k not in CHECK) else 'fine with a check'


CHECK = {'F3x', 'F3y', 'F4L', 'F4R', 'S2', 'J1L', 'J3a', 'J3b', 'J3c', 'M1', 'M2', 'B1', 'B2', 'B3', 'B4', 'U1L', 'U1R', 'TY', 'C3', 'P2c', 'D1', 'F8', 'F9y', 'F9z', 'B5', 'J4L', 'J4R', 'P1L', 'P1R', 'P3', 'TLx', 'TLy', 'TRx'}


def fig(w, h):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    f = Figure(figsize=(w, h), facecolor='white')
    FigureCanvasAgg(f)
    return f


INK, GREY, BLUE, PALE = '#191919', '#666666', '#257de0', '#a8a8a8'


def bare(ax):
    for q in ('left', 'right', 'top'):
        ax.spines[q].set_visible(False)
    ax.spines['bottom'].set_color('#c4c4c4')
    ax.tick_params(colors=GREY, labelsize=10, length=0)


def picture_changes(path):
    rows = [(k, n, out(k), out(k, 'tuned', NEW[k])) for n, ks, _ in CHANGE for k in ks]
    rows.insert(2, ('F7', '', out('F7'), out('F7', 'tuned', TOGETHER)))
    f = fig(9, 5.6)
    ax = f.add_axes([0.42, 0.12, 0.52, 0.68])
    words = {'F1': 'Skirt touches the robot flange', 'F5': 'Foot Strip stands proud', 'F1d': 'Rear Door touches the UR Adapter', 'F7': 'Foot Strips glued with each shell alone', 'F9z': 'Second robot plate, height', 'F9y': 'Second robot plate, front to rear', 'F6': 'Foot Strips meet the ends of their pockets', 'J1R': 'A dowel must be forced, OLGA Rail',
             'S7': 'Screw of the motor plate too long', 'S4': 'M8 deeper than UR allows'}
    for i, (k, n, a, b) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([b, a], [y, y], color='#d8d8d8', lw=2, zorder=1)
        ax.scatter([a], [y], s=70, color=PALE, edgecolor='white', lw=1.5, zorder=3, label='As drawn today' if not i else None)
        ax.scatter([b], [y], s=70, color=BLUE, edgecolor='white', lw=1.5, zorder=4, label='With the change' if not i else None)
        ax.text(a + 1.2, y, pct(a), va='center', fontsize=9, color=INK)
        ax.text(-1.5, y, words[k], ha='right', va='center', fontsize=10, color=INK)
    ax.set_xlim(-0.8, 95)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_yticks([])
    ax.grid(axis='x', color='#eeeeee', zorder=0)
    ax.set_axisbelow(True)
    bare(ax)
    ax.set_xlabel('Hands outside the limit, percent. Calculated, not measured', fontsize=10, color=GREY)
    f.text(0.03, 0.94, 'Small changes take most of the trouble away', fontsize=13, fontweight='bold', color=INK, va='center')
    f.legend(loc='upper left', bbox_to_anchor=(0.02, 0.92), ncol=2, frameon=False, fontsize=10, labelcolor=INK, handletextpad=0.3)
    f.savefig(path, dpi=130)


def picture_tool(path):
    f = fig(9, 3.9)
    ax = f.add_axes([0.24, 0.17, 0.72, 0.62])
    rows = [('TRz', 'OLGA Rail, length'), ('TRx', 'OLGA Rail, along the opening'), ('TRy', 'OLGA Rail, front to rear'), ('TLz', 'OLGA Link, length'), ('TLx', 'OLGA Link, along the opening'), ('TLy', 'OLGA Link, front to rear')]
    for i, (k, n) in enumerate(rows):
        r, y = T[k, 'tuned', 'now'].result, len(rows) - 1 - i
        a, b = (q - r.nominal for q in r.usual)
        c, d = (q - r.nominal for q in r.worst)
        ax.plot([c, d], [y, y], color='#d0d0d0', lw=2, solid_capstyle='round', label='Worst case' if not i else None)
        ax.plot([a, b], [y, y], color=BLUE, lw=8, solid_capstyle='round', label='99.7 % of all hands' if not i else None)
        ax.text(-2.55, y, n, ha='right', va='center', fontsize=10, color=INK)
        ax.text(2.35, y, f'{a:+.1f} to {b:+.1f}', va='center', fontsize=9, color=INK)
    for x in (-1, 1):
        ax.axvline(x, color=INK, lw=1, ls=(0, (4, 3)), zorder=0)
    ax.text(0, 5.6, 'limit, our estimate: 1 mm', fontsize=9, color=GREY, ha='center')
    ax.set_xlim(-2.5, 2.9)
    ax.set_ylim(-0.6, 5.9)
    ax.set_yticks([])
    bare(ax)
    ax.set_xlabel('Fingertip away from the drawn place, mm. Calculated, not measured', fontsize=10, color=GREY)
    f.text(0.03, 0.94, 'How far off the fingertips can be, before anybody measures', fontsize=13, fontweight='bold', color=INK, va='center')
    f.legend(loc='upper left', bbox_to_anchor=(0.02, 0.92), ncol=2, frameon=False, fontsize=10, labelcolor=INK)
    f.savefig(path, dpi=130)


def page():
    R = lambda k, m='tuned', v='now': T[k, m, v].result
    dev = lambda k: max(abs(q - R(k).nominal) for q in R(k).usual)
    L = []
    w = L.append
    w('# Body, foot, robot side, board and options: does it all fit?\n')
    w('> **Status: calculated.** Nothing is built and nothing is measured. The page is written by [body_foot.py](body_foot.py): change a size in the CAD, run it, and all numbers follow. Sizes that this work changed always show both values, before and after ([changed_sizes.py](changed_sizes.py)).\n')
    n_ok = sum(verdict(k) == 'fine' for k in INFO)
    n_ch = sum(verdict(k) == 'change needed' for k in INFO)
    w(f'We checked {len(INFO)} gaps and lengths between parts. {n_ok} are fine, {len(INFO) - n_ok - n_ch} need a look while building, and {n_ch} need a small change of a drawn size or of a build step.\n')
    w('**In short**\n')
    w(f'- **Print the coupon first.** Without it the posts of OLGA Link do not go in by hand in {pct(out("J1L", "raw"))} of all hands, the finger key in {pct(out("P1L", "raw"))}, and the robot plate sticks in {pct(out("F3x", "raw"))}. After the coupon it is {pct(out("J1L"))}, {pct(out("P1L"))} and {pct(out("F3x"))}.')
    w(f'- **Glue the foot strips with the robot plate as a gauge, on both hands.** Without it the side screws lift the body or miss the thread in {pct(out("F2"))} of all hands. With it: {pct(out("F2g"))}. Both halves must be closed on the plate when the last strips are glued: with each half alone, the holes do not match the threads front to rear in {pct(out("F7"))}.')
    w(f'- **Four tight dowels are too many for OLGA Rail.** In {pct(out("J1R"))} of all hands one of them must be forced. With the two upper rear holes at 3.2 it is {pct(out("J1R", "tuned", UPPER))}, and {pct(out("J1R", "tuned", "one printer, " + UPPER))} when both shells come from one printer and one spool.')
    w(f'- **The fingertips are usually within {max(dev(k) for k in ("TRx", "TRy", "TRz", "TLx", "TLy", "TLz")):.1f} mm of the drawing.** Good enough for a first pick, not for a tight fit. Measure the tool point on the robot.\n')
    w('![Share of hands outside the limit, before and after the changes](results/body_foot_changes.png)\n')
    w('## Changes that the numbers ask for\n')
    w('| Change | What goes wrong today | Outside now | Outside then |\n|---|---|---|---|')
    for n, ks, why in CHANGE:
        w(f'| {n} | {why} | {", ".join(pct(out(k)) for k in ks)} | {", ".join(pct(out(k, "tuned", NEW[k])) for k in ks)} |')
    w('| Last pair of strips glued with both halves closed on the plate, both hands | Nothing sets a single shell front to rear, the side screws then pull at the parting line | ' + pct(out('F7')) + ' | ' + pct(out('F7', 'tuned', TOGETHER)) + ' |')
    w('| Foot strips of OLGA Link glued with the robot plate as gauge, as on OLGA Rail | The side screws lift the body or miss the thread | ' + pct(out('F2')) + ' | ' + pct(out('F2g')) + ' |')
    w('\nTwo figures in one line, in this order: skirt over the flange (F1), door over the UR Adapter (F1d). Strip stands proud (F5), strips meet the ends of their pockets (F6). Second plate: height (F9z), front to rear (F9y). Width, depth and height of the hands stay as they are.\n')
    w('The figure for the dowels hangs on one estimate: that 0.05 mm of press on each side is still a push by hand. The coupon shows it. We do not open all four rear holes: then the shells can shift by 0.1 to 0.2 before a dowel carries. The larger holes need a drill too, 3.2 mm. Without it, after the coupon, it is ' + pct(out('J1R', 'tuned', NODRILL)) + '. That drill is not in our parts list yet.\n')
    w('**Not changed on purpose.** The finger key stays 5.90. It is too tight in ' + pct(T['P1L', 'tuned', 'now'].result.below) + ' of the printed knuckles, but a file cures that in a minute. A thinner key would be loose in the milled jaw of OLGA Rail, and nothing cures that. The toe of the Soft Finger stays too: a tall toe can be cut, a loose one gets a layer of tape.\n')
    w('## What the builder has to do\n')
    for x in (
        'Print the coupon, set the hole value, then print the shells. Print both shells of a hand on the same printer and from the same spool.',
        'Foot strips: screw the shell to the robot plate with its M4 x 10 while the epoxy sets (a little grease on the screws and on the edges of the plate, no glue near the parting line), and press the body down on the plate. A sheet of paper must not go in between. Do not shim it. Glue the last pair with both halves closed.',
        f'Before that, stand the closed body dry on the plate. If one ledge does not touch, file the other one. Without this the ledges differ by up to {max(map(abs, R("F4L").usual)):.2f} mm, more than 0.15 in {pct(out("F4L"))} of the hands.',
        'Set the strips with the same robot plate that the hand will sit on. A second plate needs the marks on the drawing.',
        'A strip that stands out: sand it flat before the camera bracket goes on.',
        f'OLGA Link: file the end of a post or of the lower tab when the parting line stays open. This happens in about {pct(out("J3a"))} of all hands at the tab.',
        'OLGA Rail: turn a 3.0 drill through the dowel holes by hand, and a 3.2 drill through the two upper ones of the rear shell. If the halves still do not close by hand, open one of the lower rear holes to 3.2 too.',
        'Finger key too tight: file the key, never the groove.',
        'Bare board: lay it on glass before you solder. If a 0.3 feeler goes under the middle, bend it back or take another one.',
        f'OLGA Link: turn the cam by hand over the whole way with the board in place, and push a 0.3 feeler between board and cam. A bent board can come closer ({pct(out("B2"))}). Push the board to the rear.',
        f'USB cable: take a plug body of 11.5 x 6.5 or less. The largest plug of the standard gets stuck in {pct(out("U1L"))} of all OLGA Link hands, a small one in {pct(out("U1L", "tuned", "plug 11.5 wide"))}.',
        f'Camera bracket: the M4 x 16 goes {R("S2").usual[0]:.1f} to {R("S2").usual[1]:.1f} mm into a thread of 7.75. When the head is tight and the bracket still moves, take 0.5 mm off the screw.',
        'M6 x 10 in the robot flange: fits CR3 and the UR e-series. An older UR5 (CB3) has threads only 6 deep. Grind the four screws to 9.0 for it, as the fit report says.',
        'M8 x 12 of the UR Adapter: measure how far each one stands out of the disc, 6.8 at most.',
        'Tighten the side screws again after one day and after one week. The layer peaks and the plastic under them settle, most of it in the first days.'):
        w('- ' + x)
    w('\n## What the robot program must know\n')
    w('![Error of the fingertips in the three directions](results/body_foot_toolpoint.png)\n')
    w('1. Enter the drawn tool point first. It is in the README of your robot in software/robot.')
    w(f'2. Measure X, Y and Z of the tool point with the 4 point or 6 point method of the robot. Expected errors: OLGA Rail {dev("TRx"):.1f} in X, {dev("TRy"):.1f} in Y, {dev("TRz"):.1f} in Z. OLGA Link {dev("TLx"):.1f}, {dev("TLy"):.1f}, {dev("TLz"):.1f}. The length of OLGA Link also changes with the opening, so measure it at the width of your part. The hand tilts up to {max(max(map(abs, R(k).usual)) for k in ("TAx", "TAy")):.2f} degrees against the flange, the 6 point method finds that too. With the UR Adapter add {S.UR_T:.0f} mm, plus or minus 0.2.')
    w(f'3. Measure the angle about the axis of the flange too. The pin holds the plate at one point and the ring has air, so the hand can stand up to {max(map(abs, R("TY").usual)):.1f} degrees turned. Turn the plate clockwise until it stops, then tighten the four M6. So it comes back to nearly the same angle.')
    w(f'4. Hand off and on again on the same plate: the tips come back within {max(map(abs, R("TS").usual)):.2f} mm. Wipe the ledges. You need not measure again. After the plate itself was off the robot, measure again.')
    w(f'5. Camera: the picture has room, both fingertips stay {min(R("C1R").usual[0], R("C1L").usual[0]):.0f} pixels or more inside at 0 and 140 mm. But from the parts alone the camera points up to {max(map(abs, R("C3").usual)):.0f} mm beside the drawn place at the tips. So the camera must be calibrated against the robot (hand-eye calibration) after every change of height or tilt.\n')
    w('## All results\n')
    w('"Usual" holds 99.7 % of all hands after the coupon. "Outside" is the share of hands that miss the need, first without the coupon, then with it. "Biggest" is the size that makes most of the scatter.\n')
    for area in dict.fromkeys(i['area'] for i in INFO.values()):
        w(f'### {area}\n')
        w('| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |\n|---|---|---|---|---|---|---|---|---|---|')
        for k, i in INFO.items():
            if i['area'] != area:
                continue
            s = T[k, 'tuned', 'now']
            r, u = s.result, s.unit
            nom = f'{r.nominal:.0f}' if u == 'px' else f'{r.nominal:.2f}'
            w(f'| {k} | {i["name"]} | {s.need_text()} {u} | {nom} | {span(r, u)} | {span(r, u, "worst")} | {pct(out(k, "raw"))} | {pct(r.outside)} | {r.sensitivity[0][0]}, {r.sensitivity[0][1]:.0f} % | {verdict(k)} |')
        w('')
    w('### Why these limits\n')
    groups, last = {}, ''
    for k, i in INFO.items():
        last = last if i['why'].startswith('The same') else i['why']
        groups.setdefault(last, []).append(k)
    for why, ks in groups.items():
        w(f'- **{", ".join(ks)}:** {(why[0].upper() + why[1:]).replace('. our', '. Our')}.')
    g = expansion(45.2, ('PET-CF up', 'aluminum'), 40)
    h = expansion(70.4, ('PET-CF flat', 'aluminum'), 40)
    one = pct(out('J1R', 'tuned', 'one printer, ' + UPPER))
    w('\n## Material and printing\n')
    w('- **Layers.** Front to rear is the height of the print in every shell. Heights are whole layers of 0.2 mm, and the calculation counts that. It is why the tab of OLGA Link has 0.20 of air where 0.15 is drawn.')
    w(f'- **Shrinkage.** It makes the shells a little narrower. One shell has one shrinkage, so its holes keep their pattern. Two shells from two printers do not match so well. With one printer and one spool a dowel of OLGA Rail must be forced in {one} of all hands, with two printers in {pct(out("J1R", "tuned", UPPER))} (both with the upper rear holes at 3.2).')
    w(f'- **Heat.** At 60 °C around the motor the shell grows {g:.2f} mm more than the motor along its length, so the gap to the door gets larger. Across the foot plastic and plate grow almost the same ({abs(h):.2f} mm apart).')
    w('- **Creep.** PET-CF gives way slowly under a steady load. The side screws sit in metal strips, so only the thin wall behind them and the ledges can creep. That is why these screws are tightened again.')
    w('- **Glue.** The film of epoxy is 0.02 to 0.10 thick. It fills the deeper pocket and evens out sheet that is thin or thick.\n')
    w('## What we could not look up\n')
    est = sorted({c.tol.source.split(': ', 1)[1] for s in T.values() for c in s.items if not c.tol.id and c.tol.source.startswith(OURS + ': ')})
    w(f'All limits come from [process.json](process.json) or a drawing, except {len(est)} that are our estimate. The estimates with the most weight: how a single shell sits on the plate while gluing, how much press on a dowel is still a push by hand, and the tilt of the camera set by hand. The middle between the fingers comes from the pages of the two drives and the arms. Every estimate stands with its reason in [results/body_foot_sizes.csv](results/body_foot_sizes.csv). All stacks: [results/body_foot.csv](results/body_foot.csv).\n')
    w('How the calculation works: [README.md](README.md#how-the-calculation-works). Limits of the processes: [PROCESS.md](PROCESS.md).')
    return '\n'.join(L) + '\n'


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, sizes = [], []
    for (k, m, v), s in T.items():
        r = s.result
        rows.append(dict(no=k, area=INFO[k]['area'], coupon='yes' if m == 'tuned' else 'no', version=v, **s.summary(), mean=round(r.mean, 4), below_percent=round(r.below, 4), above_percent=round(r.above, 4),
                         result=verdict(k) if v == 'now' and m == 'tuned' else ''))
        sizes += [dict(no=k, coupon='yes' if m == 'tuned' else 'no', version=v, **c) for c in s.csv_rows()]
    write_csv(os.path.join(OUT, 'body_foot.csv'), rows)
    write_csv(os.path.join(OUT, 'body_foot_sizes.csv'), sizes)
    picture_changes(os.path.join(OUT, 'body_foot_changes.png'))
    picture_tool(os.path.join(OUT, 'body_foot_toolpoint.png'))
    with open(os.path.join(HERE, 'body_foot.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(page())
    for q in rows:
        print(f"{q['no']:4} coupon {q['coupon']:3} {q['version'][:26]:26} need {q['need']:16} drawn {q['nominal']:8.3f} worst {q['worst_lo']:8.3f} {q['worst_hi']:8.3f}  mean {q['mean']:8.3f} usual {q['usual_lo']:8.3f} {q['usual_hi']:8.3f} out {q['outside_percent']:8.4f}  {q['biggest'][:44]} {q['biggest_percent']:.0f} %  {q['result']}")


if __name__ == '__main__':
    main()
