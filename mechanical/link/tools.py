"""Printed bench tools for OLGA Link. They are NOT parts of the hand. Designed, not built. All PET-CF, own frames, bed at the bottom.
Print plates: python ../cadkit/printing.py <this folder>/bench        (bench/table.py lists them)

    Cam Trial      the cam as a print, groove 13.3 instead of 13.1. Only without springs and with 0.3 N m at most. Printed with supports under the disc
    Spring Block   82 x 20 x 14. 82 between the knuckles: the springs can be turned from LOCK to WORK and back. 14: the rollers find their grooves. 20: gauge for the middle
    Arm Jig        both arms of one side lie on it while the glue sets: rear pins at the right depth, all tip bearings at the same distance
    Pin Gauge      how far the three kinds of pins stand out: 5.85, 0.3 and 1.0"""
from fx import *
import params as P
import parts_drive

BLOCK = (82.0, 20.0, 14.0)
PIN_OUT, REAR_OUT, FRONT_OUT = 34.55 + P.ARM_B, P.LEV_Y[0] - 22.9, 28.2 - P.LEV_Y[1]     # 8 x 24 over the rear face of the arm, 8 x 12 behind the lever plate, 5 x 10 in front of it
SIDE = 10.5                                                              # the two arms lie back to back, this far from the middle


def cam_trial():
    """front face up, supports under the disc"""
    return parts_drive.cam_disc('Cam Trial', P.TRIAL_W)


def spring_block():
    """goes between the two knuckles, fingers not yet on. The marks on the springs: one line = WORK, two lines = LOCK"""
    p = Part('Spring Block')
    x, y, z = BLOCK
    p.ext('xy', rect(-x / 2, -y / 2, x / 2, y / 2, 1.5), 0, z, NEW, name='Block')
    for q in (0, z):
        p.chamfer(p.rim('z', q), .5, 'Soft edge', must=False)
    p.text('xy', [('WORK  I', -19, 0), ('LOCK  II', 19, 0)], z, .5, 1, 5.5, 'The marks of the springs')
    p.text('xz', [('82 springs', -20, z / 2), ('14 rollers', 20, z / 2)], -y / 2, .5, -1, 4.5, 'What it is for')
    return p.done()


def arm_jig():
    """The arms lie on their rear faces, back to back, right pair or left pair. Rear pins 8 x 24 stand in the two low holes, they end at the right depth.
    A 5 mm rod or the shank of a 5 mm drill goes from above through both tip bearings into each high hole"""
    p = Part('Arm Jig')
    s, r, low = SIDE, P.R, 9.0
    high = low + (-P.TIP_Y - P.ARM_B)                                    # the arm is slimmer at the tip
    p.ext('xy', hull([(-s, 0, 9.5), (s, 0, 9.5), (-s, r, 6.5), (s, r, 6.5)]), 0, 5.0, NEW, name='Base')
    p.ext('xy', hull([(-s, 0, 9.5), (s, 0, 9.5)]), 0, low, JOIN, name='Bed of the hubs')
    p.ext('xy', [circle(k * s, r, 6.5) for k in (1, -1)], 0, high, JOIN, name='Beds of the tips')
    p.cut('xy', [circle(k * s, 0, 4.05) for k in (1, -1)], low - PIN_OUT, low + 1, name='Rear pins 8, the floor sets their depth')
    p.cut('xy', [circle(k * s, 0, 5.8) for k in (1, -1)], low - 1.0, low + 1, name='Room for the collars')
    p.cut('xy', [circle(k * s, r, 2.52) for k in (1, -1)], 1.0, high + 1, name='Rods 5')
    p.cut('xy', hull([(0, 22, 5.0), (0, 58, 4.0)]), -1, 6, name='Light hole')
    p.chamfer(p.rim('z', 0), .4, 'Bed edge', must=False)
    return p.done()


def pin_gauge():
    """hold a notch over the end of the pin: the two feet stand on the metal or on the arm, the pin just touches the floor of the notch"""
    p = Part('Pin Gauge')
    w, h = 21.0, 15.0
    notch = lambda half, d: (half, d)
    a, b, c = notch(6.0, PIN_OUT), notch(4.4, REAR_OUT), notch(3.0, FRONT_OUT)
    out = [(-w, -h, 1.5), (-10 - b[0], -h), (-10 - b[0], -h + b[1]), (-10 + b[0], -h + b[1]), (-10 + b[0], -h),
           (11 - c[0], -h), (11 - c[0], -h + c[1]), (11 + c[0], -h + c[1]), (11 + c[0], -h), (w, -h, 1.5),
           (w, h, 1.5), (a[0], h), (a[0], h - a[1]), (-a[0], h - a[1]), (-a[0], h), (-w, h, 1.5)]
    p.ext('xy', rounded(out), 0, 4.0, NEW, name='Plate')
    p.text('xy', [('8x24', 0, 4.4), ('8x12', -10, -9), ('5x10', 11, -9)], 4.0, .5, 1, 4.0, 'Which pin')
    return p.done()
