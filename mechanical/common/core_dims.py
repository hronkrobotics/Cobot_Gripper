"""Locked dimensions of the parts both grippers share. Text version with reasons: mechanical/design/SHARED_CORE.md

Frame: origin at the robot flange face, +Z to the fingertips, X = opening, +Y = front (camera), -Y = rear (motor, electronics).
Outlines on the 'xz' plane are (x, z) points, on the 'xy' plane (x, y) points, like everywhere in cadkit.
"""

# depth planes
Y_BASE_REAR, Y_BASE = -27.5, -19.5                 # base plate, 8 mm
Y_MOTOR = -32.5                                    # front face of the motor = rear face of the motor plate
Y_MOTOR_END = -76.7
Y_FRONT, Y_FRONT_OUT = 21.5, 26.5                  # front plate of Link / feet of the Rail cover; camera bracket sits on Y_FRONT_OUT

# robot plate
RP_T = 10.0
RP_X, RP_TONGUE = 48.0, 24.5                       # half widths: full plate, tongue
RP_M6 = [(sx * 17.68, sy * 17.68) for sx in (1, -1) for sy in (1, -1)]
RP_EDGE_X, RP_EDGE_Z = (31.0, 42.0, -31.0, -42.0), 5.0          # M5 threads in the rear and the front edge
RP_EDGE_DEPTH = 14.0
FOOT_X = (25.0, 48.0)                              # feet of base plate and front plate, |x|
FOOT_Z0, NOTCH_Z = 1.0, 10.4

# motor cartridge, (x, z) relative to the motor axis
MP_SIDE, MP_T, MP_BORE = 54.0, 5.0, 38.4
MP_SCREWS = [(sx * 21.0, sz * 21.0) for sx in (1, -1) for sz in (1, -1)]      # M3, from the rear
MP_DOWELS = [(21.0, 0.0), (-21.0, 0.0)]                                       # 3 mm
BORE_BASE = 28.0                                   # hole in the base plate, the pinion passes
M3_DEPTH, DOWEL_DEPTH = 6.0, 5.0                   # from the rear face of the base plate
MOTOR_R, MOTOR_PCD_FRONT, MOTOR_PCD_OUT = 26.5, 47.5, 27.0
HUB_FLANGE_R, HUB_FLANGE_T, HUB_STEM_D = 16.5, 3.6, 12.0
PINION = dict(m=1.0, z=24, b=10.0, bore=12.0, r=12.0, ra=13.0)
RACK = dict(m=1.0, L=82.0, b=10.0, h=12.0, h_pitch=11.0, threads=(6.0, 41.0, 75.0), thread='M3')

# electronics box, relative to its centre, u along the long side
BOX_U, BOX_V, BOX_D = 76.0, 56.0, 34.0             # outside size, depth from the base plate to the rear
BOX_SCREWS = [(su * 28.0, sv * 7.0) for su in (1, -1) for sv in (1, -1)]      # M3 threads in the base plate
BOARD = dict(u=70.0, v=50.0, t=1.6, holes=(66.0, 46.4), top=25.0, bottom=3.5)

# finger seat, right finger; mirror x for the left one
SEAT_X, SEAT_Y = (0.4, 36.0), 13.5
SEAT_M5_X, SEAT_KEY_X, SEAT_KEY_W, SEAT_KEY_D = 13.86, 30.0, 6.05, 2.2
FINGER_LENGTHS = (62.0, 80.0)


def cartridge_points(x, z):
    """M3 threads, dowel holes in world (x, z) for a motor axis at (x, z)"""
    return [(x + a, z + b) for a, b in MP_SCREWS], [(x + a, z + b) for a, b in MP_DOWELS]


def box_points(x, z, upright):
    """M3 threads for a box centred at (x, z). upright: long side along Z (Link), else along X (Rail)"""
    return [(x - v, z + u) if upright else (x + u, z + v) for u, v in BOX_SCREWS]


def robot_plate_outline():
    """(x, y) points, z 0 to RP_T"""
    a, t = RP_X, RP_TONGUE
    return [(-a, Y_BASE), (-t, Y_BASE), (-t, Y_BASE_REAR), (t, Y_BASE_REAR), (t, Y_BASE), (a, Y_BASE),
            (a, Y_FRONT), (t, Y_FRONT), (t, Y_FRONT_OUT), (-t, Y_FRONT_OUT), (-t, Y_FRONT), (-a, Y_FRONT)]


def foot_outline():
    """(x, z) points of the lower edge of base plate and front plate, from the left foot over the notch to the right foot.
    Continue the outline upward from (48, 19) and come back down to (-48, 19)"""
    a, b = FOOT_X
    return [(-b, FOOT_Z0), (-a, FOOT_Z0), (-a, NOTCH_Z), (a, NOTCH_Z), (a, FOOT_Z0), (b, FOOT_Z0)]


FOOT_HOLES = [(x, RP_EDGE_Z) for x in RP_EDGE_X]                              # 5.5 mm holes in the feet
