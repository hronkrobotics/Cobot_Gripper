"""Printed helpers for the tests. Drawn with the CAD kit, millimeters.

Indicator holder    Indicator Post, Indicator Arm: hold a dial indicator beside a fingertip. Drawn in the world frame of the gripper. The foot of the post lies between
                    the robot plate and the bench stand, on the four M6 screws of the robot flange (ISO 9409-1-50-4-M6). It uses nothing else of the gripper,
                    so it fits every gripper that stays behind y = 44 and has its fingertips between 165 and 250 mm (or 61 and 145 mm).
Force block         Force Base, Force Lever, Spacer 35, Spacer 80: turn the squeeze of the pads into a push on a kitchen scale, 3 to 1. Frame: z = 0 is the table,
                    the lever turns about the Y axis through x = 0, z = PIVOT_Z, the pads push along X at z = PAD_Z.
Round halves        Round Half 50, Round Half 80: for OLGA Iris. They hang over the wall of the Force Base like a spacer. Fingers 2 and 3 press on the round half, finger 1 presses
                    straight on the nose of the lever, so the scale reads the force of one finger, 3 to 1 again. The middle of the round block lies half a block behind the nose.
Tubes               Tube 20 to Tube 100: stand upright in T25, 80 mm tall like the tubes of dev/simulation/mujoco/TUBES.md
Torque Lever        100 mm lever for the motor alone. Origin on the motor axis, z = 0 on the output flange.
Samples             Bending Bar, Insert Block, Bearing Coupon

Print directions (no supports):
    Indicator Post   front face (y = 43.5) on the bed         Indicator Arm   front face on the bed, the clamp stands up
    Force Base       foot on the bed                          Force Lever     lying on its side
    Spacers          lying on their side                      Torque Lever    flat, screw heads up
    Round Half       upside down, the hook plate on the bed   Tubes           standing
    Bending Bar      half of them flat, half standing upright on the short end. Insert Block, Bearing Coupon   flat
Material PET-CF, printed solid (samples: the settings of the real parts). The samples must come from the same spool, the same printer and the same day as the real parts.
"""
import math

from fx import *
import core_dims as D

# ---------------------------------------------------------------- indicator holder
FOOT_T = 8.0                                                           # between stand and robot plate: M6 x 40 = 3.7 robot plate under the screw head + 8 foot + 18 plywood + washer + nut
STEM_D = 8.0                                                           # clamp stem of the indicator: 8 mm, imperial ones 9.53
STEM_Y = 8.0                                                           # middle of the stem, a little in front of the middle of the finger
POST_Y0 = 45.0                                                         # rear face of the column. The gripper must stay behind it
POST_Y1 = POST_Y0 + 12.0
ARM_Y1 = POST_Y1 + 8.0
SLOT_Z = (108.0, 193.0)                                                # height of the clamp screw
ARM_UP = 52.0                                                          # the stem sits this much above (or below) the clamp screw
ARM_SLOT = (30.0, 118.0)                                               # distance from the stem clamp to the clamp screw


def indicator_post():
    p = Part('Indicator Post')
    r = POST_Y1
    p.ext('xz', rounded([(-32, -FOOT_T, 2), (32, -FOOT_T, 2), (32, 8, 6), (20, 30, 12), (20, 200, 4), (-20, 200, 4), (-20, 30, 12), (-32, 8, 6)]), POST_Y0, r, NEW, name='Column')
    p.ext('xy', rect(-32, -28, 32, r - 2, 4), -FOOT_T, 0, JOIN, name='Foot, under the robot plate')
    p.cut('xy', [circle(x, y, 3.3) for x, y in D.RP_M6], -FOOT_T - 1, 1, name='M6 holes of the robot flange')
    p.cut('xy', [circle(0, 0, 16.3), circle(25, 0, 3.4), circle(0, 25, 3.4)], -FOOT_T - 1, 1, name='Room for centring ring and dowel')
    p.cut('xz', slot(0, SLOT_Z[0], 0, SLOT_Z[1], 5.5), POST_Y0 - 1, r + 1, name='Slot for the clamp screw')
    p.cut('xz', rect(-4.15, SLOT_Z[0] - 5, 4.15, SLOT_Z[1] + 3), POST_Y0 - 1, r - 5, name='Slot that holds the nut')
    p.chamfer(p.rim('y', r), 0.6, 'First layer edge', must=False)
    return p.done()


def indicator_arm():
    """drawn with the stem at x = 0, z = 0. The stylus points to -x, the two slots run to -x, one 52 below and one 52 above the stem.
    High fingertips use the lower slot, low ones the upper slot. Turned by half a turn it serves the left finger"""
    p = Part('Indicator Arm')
    x0, h, b = -ARM_SLOT[1] - 10, 14.0, 10.0
    p.ext('xz', rounded([(x0, -ARM_UP - b, 3), (10, -ARM_UP - b, 3), (10, ARM_UP + b, 3), (x0, ARM_UP + b, 3), (x0, ARM_UP - b, 3), (-12, ARM_UP - b, 6), (-12, -ARM_UP + b, 6), (x0, -ARM_UP + b, 3)]), POST_Y1, ARM_Y1, NEW, name='Frame with two bars')
    p.cut('xz', [slot(-ARM_SLOT[1], z, -ARM_SLOT[0], z, 5.5) for z in (-ARM_UP, ARM_UP)], POST_Y1 - 1, ARM_Y1 + 1, name='Slots for the clamp screw')
    y0 = STEM_Y - STEM_D / 2 - 14
    p.ext('xz', rect(-8, -h, 8, h, 2), y0, POST_Y1 + 1, JOIN, name='Clamp tower')
    p.cut('yz', circle(STEM_Y, 0, STEM_D / 2 + 0.08), -9, 9, name='Hole for the stem')
    p.cut('yz', rect(y0 - 1, -0.8, STEM_Y, 0.8), -9, 9, name='Slit')
    yb = y0 + 6
    p.cut('xy', circle(0, yb, 1.7), -h - 1, h + 1, name='Hole for M3 x 20')
    p.cut('xy', circle(0, yb, 3.2), h - 4, h + 1, name='Room for the screw head')
    p.cut('xy', hexagon(0, yb, 5.7), -h - 1, -h + 4.5, name='Nut trap M3 nyloc')
    p.chamfer(p.rim('y', ARM_Y1), 0.6, 'First layer edge', must=False)
    return p.done()


# ---------------------------------------------------------------- force block
PIVOT_Z, PAD_Z = 56.0, 96.0                                            # lever 40 mm for the pads
FOOT_X = -120.0                                                        # lever 120 mm for the scale, so 3 to 1
FACE_X = -40.0                                                         # the left pad pushes here, so the block alone is 40 mm wide
LEVER_Y, GAP = 8.0, 0.6                                                # half width of the lever, gap filled by one M5 shim or washer edge
CHEEK = 10.0
STRING_Z = PIVOT_Z + 30.0                                              # a level pull at the test string counts 120 / 30 = 4 to 1


def force_base():
    p = Part('Force Base')
    yi, yo = LEVER_Y + GAP, LEVER_Y + GAP + CHEEK
    p.ext('xy', rect(FACE_X, -36, 62, 36, 5), 0, 8, NEW, name='Foot plate')
    side = rounded([(FACE_X, 0), (44, 0), (14, 52, 14), (12, 68, 8), (-12, 76, 10), (-27, 98, 6), (-27, 110, 2), (FACE_X, 110, 2)])
    p.ext('xz', side, -yo, yo, JOIN, name='Cheeks')
    p.cut('yz', rect(-yi, 8, yi, 111), -28, 63, name='Room for the lever')
    p.cut('yz', rounded([(-yi, 8), (yi, 8), (yi, 68), (0, 68 + yi), (-yi, 68)]), FACE_X - 1, -27, name='Window for the long arm, 45 degree roof')
    p.ext('xz', circle(0, PIVOT_Z, 3.9), -yi, -LEVER_Y - 0.1, JOIN, name='Boss for the inner ring, rear')
    p.ext('xz', circle(0, PIVOT_Z, 3.9), LEVER_Y + 0.1, yi, JOIN, name='Boss for the inner ring, front')
    p.cut('xz', circle(0, PIVOT_Z, 2.6), -yo - 1, yo + 1, name='Axle hole M5')
    p.cut('yz', circle(0, STRING_Z, 2.5), FACE_X - 1, -26, name='Hole for the test string')
    p.cut('xy', [circle(x, y, 2.75) for x in (-32, 52) for y in (-28, 28)], -1, 9, name='Holes for wood screws or clamps')
    return p.done()


def force_lever():
    p = Part('Force Lever')
    w, z = LEVER_Y, PIVOT_Z
    arm = hull([(0, z, 13), (FOOT_X, z, 6), (FOOT_X - 6, z, 6)])
    p.ext('xz', arm, -w, w, NEW, name='Long arm')
    p.ext('xz', hull([(0, z, 13), (-10, z + 16, 7.5)]), -w, w, JOIN, name='Short arm, lower end')
    p.ext('xz', hull([(-10, z + 16, 7.5), (-10, PAD_Z - 5, 7.5)]), -w, w, JOIN, name='Short arm, 2.5 mm behind the nose: the fingertips hang 20 mm below it and must not touch')
    p.ext('xz', hull([(-6, PAD_Z, 6), (-12, PAD_Z - 4, 5), (-10, PAD_Z + 3, 3)]), -w, w, JOIN, name='Round nose')
    p.cut('xz', circle(0, z, 7.0), -w - 1, w + 1, name='Room for the axle')
    for s, n in ((-1, 'rear'), (1, 'front')):
        p.cut('xz', circle(0, z, 8.05), s * (w - 5), s * (w + 1), name='Seat for a 625 bearing, ' + n)
    p.cut('xy', circle(FOOT_X, 0, 2.75), z - 8, z + 8, name='Hole for the foot screw M5')
    p.cut('xy', rect(FOOT_X - 13, -w - 1, FOOT_X + 9, w + 1), z - 8, z - 5, name='Flat for the lower nut')
    p.cut('xy', rect(FOOT_X - 13, -w - 1, FOOT_X + 9, w + 1), z + 5, z + 8, name='Flat for the upper nut')
    p.cut('yz', circle(0, STRING_Z, 1.5), -30, 15, name='Hole for the test string')
    return p.done()


def _spacer(s):
    """hangs over the wall of the Force Base, so the block is s mm wider"""
    p = Part(f'Spacer {s}')
    a = FACE_X - 0.2
    p.ext('xz', rounded([(a - s + 0.2, 80, 2), (a, 80, 1), (a, 110.3), (-26.7, 110.3), (-26.7, 100, 0.5), (-22, 100, 1), (-22, 116, 2), (a - s + 0.2, 116, 2)]), -16, 16, NEW, name='Body with hook')
    if s > 50:
        p.cut('xz', rect(a - s + 8, 88, a - 8, 108, 4), -17, 17, name='Hollow')
    return p.done()


def spacer_35():
    return _spacer(35)


def spacer_80():
    return _spacer(80)


def _round_half(d):
    """half of a round block of d mm. Everything below the hook plate is open to the printer's top, so nothing hangs"""
    p = Part(f'Round Half {d}')
    r, end, side = d / 2, -22.0, LEVER_Y + GAP + CHEEK + 0.25
    p.ext('xy', circle(-r, 0, r), 80, 116, NEW, name='Round block')
    p.cut('xy', rect(end, -r - 1, 1, r + 1), 79, 117, name='Room for the lever')
    p.cut('xy', rect(FACE_X - 0.2, -side, -26.7, side), 79, 110.3, name='Room for the wall of the Force Base')
    p.cut('xy', rect(-27, -side, end + 1, side), 79, 100, name='Room behind the wall, a lip stays')
    if d > 60:                                                         # 4 mm walls, and a rib of 5 mm behind each finger. Fingers 2 and 3 press 120 degrees to the left and right of the nose, straight towards the middle
        far, t, front, shell = r - 4, 2.5, FACE_X - 4.2, side + 4
        u, v = math.cos(math.radians(60)), math.sin(math.radians(60))
        on = lambda k, n: (-r - k * u + n * t * v, k * v + n * t * u)  # point k mm along the rib, n = -1 and 1 are its two faces
        reach = math.sqrt(far * far - t * t)
        at_front = lambda n: on((-r - front + n * t * v) / u, n)       # where a face of the rib meets the wall
        a, b = at_front(-1), on(reach, -1)
        p.cut('xy', [('M', (a[0], -a[1])), ('L', a), ('L', b), ('A', (-r - far, 0), (b[0], -b[1])), ('L', (a[0], -a[1]))], 79, 110.3, name='Hollow between the ribs')
        a, b, c = at_front(1), on(reach, 1), (end - 4, math.sqrt(far * far - (end - 4 + r) ** 2))
        m = math.radians((math.degrees(math.atan2(b[1], b[0] + r)) + math.degrees(math.atan2(c[1], c[0] + r))) / 2)
        m = (-r + far * math.cos(m), far * math.sin(m))
        for s in (1, -1):
            f = lambda q: (q[0], s * q[1])
            p.cut('xy', [('M', f((end - 4, shell))), ('L', f((front, shell))), ('L', f(a)), ('L', f(b)), ('A', f(m), f(c)), ('L', f((end - 4, shell)))], 79, 110.3, name='Hollow beside a rib')
    p.chamfer(p.rim('z', 116), 0.6, 'First layer edge', must=False)
    return p.done()


def round_half_50():
    return _round_half(50)


def round_half_80():
    return _round_half(80)


# ---------------------------------------------------------------- tubes for T25
TUBE_H, TUBE_GRIP = 80.0, 42.0                                         # as tall as in the simulation, and the fingers reach 42 mm down over them
BOARD_T = 38.0                                                         # board under the tube in T25, a piece of 2 x 6. The fingertips hang 76 mm over the table, so the fingers reach 42 mm down over the tube


def _tube(d):
    """stands on its closed end. Two holes across take the string of the luggage scale, they sit where the middle of the fingers presses"""
    p = Part(f'Tube {d}')
    wall = 3.0 if d <= 60 else 4.0
    p.ext('xy', circle(0, 0, d / 2), 0, TUBE_H, NEW, name='Tube')
    p.cut('xy', circle(0, 0, d / 2 - wall), 3, TUBE_H + 1, name='Inside')
    if d == 40:
        p.cut('xz', circle(0, TUBE_H - TUBE_GRIP / 2, 1.5), -d, d, name='Holes for the string')
    p.chamfer(p.rim('z', 0), 0.4, 'First layer edge', must=False)
    return p.done()


def tube_20():
    return _tube(20)


def tube_25():
    return _tube(25)


def tube_40():
    return _tube(40)


def tube_55():
    return _tube(55)


def tube_60():
    return _tube(60)


def tube_80():
    return _tube(80)


def tube_100():
    return _tube(100)


# ---------------------------------------------------------------- motor lever
def torque_lever():
    p = Part('Torque Lever')
    p.ext('xy', hull([(0, 0, 21), (100, 0, 8)]), 0, 8, NEW, name='Lever')
    r = D.MOTOR_PCD_OUT / 2
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (0, 120, 240)]
    p.cut('xy', [circle(x, y, 1.45) for x, y in pts], -1, 9, name='Holes for M2.5 x 10')
    p.cut('xy', [circle(x, y, 2.6) for x, y in pts], 5, 9, name='Room for the screw heads')
    p.cut('xy', circle(0, 0, 6), -1, 9, name='Middle hole')
    p.cut('xy', circle(100, 0, 2.0), -1, 9, name='Hole for a string')
    return p.done()


# ---------------------------------------------------------------- samples
def bending_bar():
    p = Part('Bending Bar')
    p.ext('xy', rect(-40, -5, 40, 5), 0, 4, NEW, name='Bar 80 x 10 x 4')
    return p.done()


def insert_block():
    p = Part('Insert Block')
    p.ext('xy', rect(-25, -10, 25, 10, 3), 0, 10, NEW, name='Block')
    p.cut('xy', circle(0, 0, 2.0), 3, 11, name='Hole 4.0 for the M3 insert')
    p.cut('xy', [circle(x, 0, 2.75) for x in (-18, 18)], -1, 11, name='Holes for the hold-down screws')
    return p.done()


def bearing_coupon():
    p = Part('Bearing Coupon')
    d = (16.00, 16.05, 16.10, 16.15, 16.20)
    xs = [(i - 2) * 23.0 for i in range(5)]
    p.ext('xy', rect(-58, -13, 58, 16, 3), 0, 8, NEW, name='Block')
    p.cut('xy', [circle(x, 0, 7.0) for x in xs], -1, 9, name='Holes behind the bearings')
    for x, q in zip(xs, d):
        p.cut('xy', circle(x, 0, q / 2), 3, 9, name=f'Seat {q:.2f}')
    p.text('xy', [(f'{q:.2f}'[3:], x - 3, 10.5) for x, q in zip(xs, d)], 8, 0.5, 1, 3.5, name='Sizes after the point')
    return p.done()


# ---------------------------------------------------------------- stand-ins, only for the pictures and the overlap check
def round_finger():
    """the end of a finger of OLGA Iris, 17 mm thick, origin at its tip, going up. Not a part to make"""
    p = Part('Round Finger')
    p.ext('xy', circle(0, 0, 8.5), 0, 48.4, NEW, name='Finger')
    return p.done()


def sliding_board():
    """a piece of 2 x 6, 38 mm thick. The middle of the card lies over the origin, z = 0 is the table"""
    p = Part('Sliding Board')
    p.ext('xy', rect(-70, -100, 70, 100, 2), 0, BOARD_T, NEW, name='Board')
    return p.done()


def corner_strips():
    """two strips on the table. The board always goes into their corner, at the back left"""
    p = Part('Corner Strips')
    p.ext('xy', rect(-90.3, -100, -70.3, 120.3, 1), 0, 18, NEW, name='Strip on the left')
    p.ext('xy', rect(-70.3, 100.3, 110, 120.3, 1), 0, 18, JOIN, name='Strip at the back')
    return p.done()


def paper_card():
    p = Part('Paper Card')
    p.ext('xy', rect(-32.5, -32.5, 32.5, 32.5), BOARD_T, BOARD_T + .3, NEW, name='Card of the 40 mm tube')
    return p.done()


def dial_indicator():
    """58 mm dial indicator, stem 8 mm. Origin in the middle of the stem, stylus to -x. Not a part to make"""
    p = Part('Dial Indicator')
    p.ext('yz', circle(0, 0, 4.0), -10, 12, NEW, name='Stem')
    p.ext('yz', circle(0, 0, 2.2), -26, -9, JOIN, name='Spindle')
    p.ext('yz', circle(0, 0, 1.0), -30, -25, JOIN, name='Tip')
    p.ext('xz', circle(40, 0, 29), -8, 14, JOIN, name='Case')
    return p.done()
