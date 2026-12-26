"""Drive half of the table of OLGA Link: motor, motor plate, cam, arms, levers, springs, knuckles, pins, roller and tip bearings. Joined in table.py"""
import math

import params as P
from frames import FLIP, XM, XP, YM, YP, ZM, ZP, at, frame, mul, rot_y
from helpers import groove_ends, lever_end

R3 = lambda v: tuple(round(q, 9) for q in v)


def _line(s, o):
    """places of spring, post and tube: post = seat on the inner arm, tube = seat on the outer arm, spring drawn at 70.2 and squeezed to its length"""
    th = P.theta(o)
    u, v = P.dirs(th)
    a, b, l = P.spring_line(th)
    d = ((a * u[0] + b * v[0]) / l, (a * u[1] + b * v[1]) / l)              # from the outer to the inner seat, right side
    lo = P.pt(th, *P.SPR_OUT, o=P.B)
    hi = (lo[0] + l * d[0], lo[1] + l * d[1])
    ax = (s * d[0], 0.0, d[1])
    side = (d[1], 0.0, -s * d[0])                                          # square to it, in the plane of the arms
    k, m = P.spring_len(th) / P.SPR['step_len'], P.CAPS / 2
    q = (lo[0] + m * d[0], lo[1] + m * d[1])
    tube = ((s * lo[0], 0.0, lo[1]), side, (0.0, 1.0, 0.0), ax)
    post = ((s * hi[0], 0.0, hi[1]), side, (0.0, -1.0, 0.0), (-ax[0], 0.0, -ax[2]))
    spr = ((s * q[0], 0.0, q[1]), side, (0.0, 1.0, 0.0), (ax[0] * k, 0.0, ax[2] * k))
    return post, tube, spr


def groups(o):
    """frames at the opening o. o over 140 = parked, the cam is o - 140 degrees further"""
    h, th, z = min(o, P.STROKE) / 2, P.theta(o), P.seat_z(o)
    g = {'body': at(), 'cam': rot_y(P.phi(o), (0, 0, P.MZ)), 'finR': at(h, 0, z), 'finL': at(-h, 0, z)}
    for s, n in ((1, 'R'), (-1, 'L')):
        g['in' + n] = rot_y(s * th, (s * P.A[0], 0, P.A[1]))
        g['out' + n] = rot_y(s * th, (s * P.B[0], 0, P.B[1]))
        g['sprA' + n], g['sprB' + n], g['spr' + n] = _line(s, o)
    return g


own = lambda f, mat='petcf', **k: dict(make='parts_arm.' + f, kind='printed', mat=mat, bom='print it: ' + mat.upper(), **k)
mil = lambda f, mat, bom, **k: dict(make='parts_drive.' + f, kind='machined', mat=mat, bom=bom, **k)
buy = lambda f, mat='steel', bom='', **k: dict(step=f + '.step', kind='bought', mat=mat, bom=bom or f, **k)
BLACK, STEEL, ANO = (.12, .12, .13), (.62, .64, .67), (.10, .105, .115)
TURN = mul(at(0, P.LEV_Y[0] + P.LEV_Y[1], 0), FLIP)                       # the lever plate turned over: the left one

PARTS = {
    'Cam Disc': mil('cam_disc', '6061', 'JLCCNC 7075-T6, milled from two sides, hard anodised black', col=ANO),
    'Motor Plate': mil('motor_plate', '6061', 'laser cut 6061, 3 mm'),
    'Lever Plate Right': mil('lever_plate_right', '6061', 'JLCCNC 7075-T6, 4 mm, anodised black, countersinks finished', col=ANO),
    'Lever Plate Left': mil('lever_plate_left', '6061', 'JLCCNC 7075-T6, 4 mm, anodised black, countersinks finished', col=ANO),
    'Stop Strip': dict(make='parts_drive.stop_strip', kind='bought', mat='tpu', bom='McMaster 1376N13, neoprene 60A, 1/16 inch (1.6), self adhesive: cut 4.4 x 7', col=(.05, .05, .05)),
    'Inner Arm Right': own('inner_arm_right', up='x'), 'Inner Arm Left': own('inner_arm_left', up='-x'),
    'Outer Arm Right': own('outer_arm_right', up='-x'), 'Outer Arm Left': own('outer_arm_left', up='x'),
    'Lever Cover Right': own('lever_cover_right', up='-x'), 'Lever Cover Left': own('lever_cover_left', up='x'),
    'Knuckle Seat': own('knuckle', up='y'), 'Spring Post': own('spring_post', up='z'), 'Spring Tube': own('spring_tube', up='z'),
    'Pin Cap': own('pin_cap', 'tpu', up='y', col=(.10, .10, .11)),
    'ak45_10': buy('ak45_10', bom='CubeMars AK45-10', g=262, col=(.23, .24, .26)),
    'b695_2rs': buy('b695', bom='AliExpress 1005008537901204, option 695-2RS, pack of 10 (8 are used, in the arms)', g=2.5, col=BLACK),
    'b695zz': buy('b695', bom='AliExpress 32819517870, 695ZZ, pack of 10 (2 are used, the rollers. Metal shields turn easier than seals)', g=2.5), 'spring_9657k517': buy('spring_9657k517', bom='McMaster 9657K517', g=33.7, col=(.17, .17, .18)),
    'nut_m5_flange': buy('nut_m5_flange', bom='McMaster 90374A111, flange nut DIN 6923, steel, zinc plated', col=STEEL),
}
for _n, _b in {'dowel_8x24': 'JLCMC BACA-M1G1-D8-L24, shaft 8 g6, hardened', 'dowel_8x12': 'JLCMC BACA-M1G1-D8-L12, shaft 8 g6, hardened', 'dowel_5x36': 'JLCMC BACA-M1G1-D5-L36, shaft 5 g6, hardened', 'dowel_5x10': 'JLCMC BACA-M1G1-D5-L10, shaft 5 g6, hardened',
               'shim_5x7x0.5': 'AliExpress 1005001878233881, M5 x 7 x 0.5 (or 1005002301164770)', 'standoff_m4_8': 'Wuerth 970080471, steel, 7 across flats (DigiKey 732-10534-ND)'}.items():
    PARTS[_n] = buy(_n, col=STEEL, bom=_b)
for _n, _b in {'m2.5x5_csk': 'McMaster 91294A012', 'm2.5x8_csk': 'McMaster 91294A035', 'm3x8_csk': 'McMaster 91294A128', 'm4x10_csk': 'McMaster 91294A190'}.items():
    PARTS[_n] = buy(_n, col=BLACK, bom=_b + ', black')

CH = []
SC = 0.1                                                                 # flat of a countersunk head below the face
B = lambda n, f, st: CH.append(('body', n, f, st))
C = lambda n, f, st: CH.append(('cam', n, f, st))
# 3 motor and plate into the back shell
B('Motor Plate', at(), 3)
B('ak45_10', frame((0, P.YM, P.MZ), YP, P.MOTOR_X), 3)
for x, z in P.motor_holes(23.75, (15, 135, 255)):
    B('m2.5x8_csk', frame((x, P.YR + P.MP_T + .35, z), YM), 3)
for x, z in P.LUGS:
    B('m3x8_csk', frame((x, P.YR + P.MP_T - SC, z), YM), 3)
# 6 cam
C('Cam Disc', at(0, 0, -P.MZ), 6)
for x, z in P.round3(13.5, P.HUB_A):
    C('m2.5x8_csk', frame((x, 17.0 - SC, z - P.MZ), YM), 6)
for s in (1, -1):
    for x, z, d in groove_ends(s):
        a = math.radians(d)
        C('Stop Strip', ((x, (P.GROOVE_Y + P.CAM_Y[1]) / 2, z), (math.cos(a), 0.0, math.sin(a)), (0.0, 1.0, 0.0), (-math.sin(a), 0.0, math.cos(a))), 6)
# 4 arms, 5 into the shell (table.py), 7 levers and covers
ROLL = lever_end()
for s, n in ((1, 'R'), (-1, 'L')):
    side = 'Right' if s > 0 else 'Left'
    I = lambda q, f, st: CH.append(('in' + n, q, f, st))
    O = lambda q, f, st: CH.append(('out' + n, q, f, st))
    I('Inner Arm ' + side, at(), 4)
    for q in P.LEV_S:
        I('standoff_m4_8', frame((s * P.LEV_X, P.LEV_Y[0], q), YM, ZP), 4)
        I('m4x10_csk', frame((s * P.LEV_X, P.LEV_Y[1] - SC, q), YM), 7)
    I('dowel_8x24', frame((0, -22.55, 0), YM), 4)
    I('Lever Plate ' + side, at() if s > 0 else TURN, 7)
    I('dowel_8x12', frame((0, 28.9, 0), YP), 7)
    I('dowel_5x10', frame((s * ROLL[0], 23.6, ROLL[1]), YP), 7)
    I('b695zz', frame((s * ROLL[0], P.ROLL_Y, ROLL[1]), YP), 7)
    for y in (22.2, 22.7):
        I('shim_5x7x0.5', frame((s * ROLL[0], y, ROLL[1]), YP), 7)
    I('Lever Cover ' + side, at(), 7)
    I('m2.5x5_csk', frame((0, P.COVER_Y[1] - SC, P.COVER_SCREW), YM), 7)
    O('Outer Arm ' + side, at(), 4)
    O('dowel_8x24', frame((0, -22.55, 0), YM), 4)
    O('dowel_8x24', frame((0, 22.55, 0), YP), 4)
    for G in (I, O):
        for y in (15.55, -15.55):
            G('b695_2rs', frame((0, y, P.R), YP), 4)
        G('Pin Cap', at(0, -P.TIP_Y + .05, P.R), 4)
    CH += [('spr' + n, 'spring_9657k517', at(), 4), ('sprA' + n, 'Spring Post', at(), 4), ('sprB' + n, 'Spring Tube', at(), 4)]
    f, fl = 'fin' + n, at() if s > 0 else FLIP
    CH.append((f, 'Knuckle Seat', fl, 5))
    CH.append((f, 'nut_m5_flange', mul(fl, frame((P.KN_NUT['x'], 0, P.KN_NUT['z']), ZM, YP)), 5))
    for x, z in ((P.T_PAD, -P.H_SEAT), (P.T_PAD + P.OFF[0], -P.H_SEAT + P.OFF[1])):
        CH.append((f, 'dowel_5x36', mul(fl, frame((x, 0, z), YP)), 5))
        CH.append((f, 'shim_5x7x0.5', mul(fl, frame((x, -P.KN_Y, z), YP)), 5))

FITS = [
    ('m3x8_csk', 'insert_m3', 'thread'), ('m4x10_csk', 'standoff_m4_8', 'thread'), ('m2.5x*', 'ak45_10', 'thread in the motor'), ('m2.5x5_csk', 'Lever Plate *', 'M2.5 thread in the plate'),
    ('m5x16_cap', 'nut_m5_flange', 'thread'), ('nut_m5_flange', 'Knuckle Seat', 'nut pressed past two small ribs'),
    ('dowel_*', 'b6*', 'pin in the bearing bore'), ('dowel_8x24', '* Arm *', 'pin bonded in the arm'), ('dowel_*', 'Lever Plate *', 'pin bonded in the plate'), ('dowel_5x36', 'Knuckle Seat', 'pin bonded in the knuckle'),
    ('dowel_5x*', 'shim_5x7x0.5', 'pin through the shims'), ('shim_5x7x0.5', 'Knuckle Seat', 'shim on the flat side of the knuckle'), ('b695*', 'shim_5x7x0.5', 'shim on the inner ring'), ('b695_2rs', '* Arm *', 'bearing bonded in its seat'), ('b695_2rs', 'Knuckle Seat', 'the inner ring touches the knuckle'),
    ('b695zz', 'Cam Disc', 'roller runs in its groove, 0.04 play per side'), ('b688_2rs', '* Arm *', 'the collar touches the inner ring'), ('b688_2rs', 'Lever Cover *', 'the collar touches the inner ring'),
    ('ak45_10', 'Cam Disc', 'the cam is screwed to the turning disc of the motor'), ('ak45_10', 'Motor Plate', 'the motor is screwed to the plate'), ('Stop Strip', 'Cam Disc', 'glued into the end of the groove'),
    ('standoff_m4_8', 'Inner Arm *', 'steel sleeve bonded in the arm'), ('standoff_m4_8', 'Lever Plate *', 'the screw pulls plate and sleeve together'), ('spring_9657k517', 'Spring *', 'the spring presses on the flange'),
    ('Spring Post', 'Inner Arm *', 'flange on its seat, it rocks'), ('Spring Tube', 'Outer Arm *', 'flange on its seat, it rocks'), ('Pin Cap', '* Arm *', 'soft plug'), ('Lever Cover *', 'Inner Arm *', 'the cover hooks under the skin of the arm'),
    ('dowel_8x12', 'Lever Cover *', 'the cover sits on the pin'),
]
DRAW = {}
PARTS_D, CH_D, FITS_D = PARTS, CH, FITS                                  # table.py joins both halves by these names
