"""Printed bench tools for OLGA Link. They are NOT parts of the hand. Designed, not built. All PET-CF, own frames, bed at the bottom.
Print plates: python ../cadkit/printing.py <this folder>/bench        (bench/table.py lists them)

    Cam Trial      the cam as a print, groove 13.3 instead of 13.1. Only without springs and with 0.3 N m at most. Printed with supports under the disc
    Spring Block   wedge with a handle, 79 wide, 12 thick, 198 long. Holds the hand 78 mm open: the springs can be turned from LOCK to WORK and back
    Hold Block     54 x 27 x 14. Stays between the knuckles while the springs are locked, 50 mm opening. There the rollers find their grooves
    Arm Jig        both arms of one side lie on it while the glue sets: rear pins at the right depth, all tip bearings at the same distance
    Pin Gauge      how far the three kinds of pins stand out: 5.85, 0.3 and 4.6"""
from fx import *
import params as P
import parts_drive

BLOCK = (79.0, 12.0)                                                     # Spring Block: width of the straight part, thickness
HOLD = (54.0, 27.0, 14.0)                                                # Hold Block: the knuckles are the opening + 4 apart
PIN_OUT, REAR_OUT, ROLL_OUT = 34.55 + P.ARM_B, P.LEV_Y[0] - 22.9, P.LEV_Y[0] - 18.6     # 8 x 24 over the rear face of the arm, 8 x 12 and 5 x 10 behind the lever plate
SIDE = 10.5                                                              # the two arms lie back to back, this far from the middle


def cam_trial():
    """front face up, supports under the disc"""
    return parts_drive.cam_disc('Cam Trial', P.TRIAL_W)


def spring_block():
    """T-shaped wedge with a handle, no hand comes between the knuckles. It goes in from the front, right below the finger seats, nose first. The nose is 50 wide, the straight part 79: it lies between the edges of the
    inner arms and holds the hand 78 mm open, there the springs can be turned from LOCK to WORK and back. The wide stop touches the arms when it is in all the way. No step in the sides, so it also comes out easily under the full force of the springs"""
    p = Part('Spring Block')
    x, z = BLOCK
    x /= 2
    out = [(25, -66, 3), (31, -54, 10), (x, -22, 20), (x, 22), (46, 22, 1.5), (46, 30, 4), (10, 34, 6), (10, 110, 6), (20, 116, 5), (20, 132, 6)]
    p.ext('xy', rounded(out + [(-q[0], *q[1:]) for q in out[::-1]]), 0, z, NEW, name='Wedge, stop and handle')
    for q in (0, z):
        p.chamfer(p.rim('z', q), .5, 'Soft edge', must=False)
    p.cut('xy', rounded([(-16, -52, 3), (16, -52, 3), (28, -4, 4), (-28, -4, 4)]), -1, z + 1, name='Window, saves plastic')
    p.text('xy', [('78 OPEN', 0, 10)], z, .5, 1, 7, 'What it is for')
    return p.done()


def hold_block():
    """stays between the knuckles while the springs are locked: the hand stands 50 mm open, the springs cannot fall off their seats, and the rollers find their grooves"""
    p = Part('Hold Block')
    x, y, z = HOLD
    p.ext('xy', rect(-x / 2, -y / 2, x / 2, y / 2, 1.5), 0, z, NEW, name='Block')
    for q in (0, z):
        p.chamfer(p.rim('z', q), .5, 'Soft edge', must=False)
    p.text('xy', [('HOLD 54', 0, 0)], z, .5, 1, 7, 'What it is for')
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
    a, b, c = notch(6.0, PIN_OUT), notch(4.4, REAR_OUT), notch(3.0, ROLL_OUT)
    out = [(-w, -h, 1.5), (-10 - b[0], -h), (-10 - b[0], -h + b[1]), (-10 + b[0], -h + b[1]), (-10 + b[0], -h),
           (11 - c[0], -h), (11 - c[0], -h + c[1]), (11 + c[0], -h + c[1]), (11 + c[0], -h), (w, -h, 1.5),
           (w, h, 1.5), (a[0], h), (a[0], h - a[1]), (-a[0], h - a[1]), (-a[0], h), (-w, h, 1.5)]
    p.ext('xy', rounded(out), 0, 4.0, NEW, name='Plate')
    p.text('xy', [('8x24', 0, 4.4), ('8x12', -10, -9), ('5x10', 11, -7)], 4.0, .5, 1, 4.0, 'Which pin')
    return p.done()
