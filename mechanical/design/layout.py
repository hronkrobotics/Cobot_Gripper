"""Where every part of the gripper sits. Pure Python, no CAD needed.

Nine rigid groups move against each other. groups(theta) gives each group frame in the robot flange frame,
CHILDREN lists every part inside its group. A frame is (origin, x axis, y axis, z axis), lengths in mm.
Bought parts use simple frames: screws start at the seat under the head with +Z toward the tip, nuts and
inserts start on their flat face, bearings and the collar are centred.
"""
import math
import params as p

I = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def frame(o, z=(0, 0, 1), x=None):
    if x is None:
        x = (1, 0, 0) if abs(z[0]) < 0.9 else (0, 1, 0)
    y = cross(z, x)
    return (tuple(map(float, o)), tuple(map(float, x)), tuple(map(float, y)), tuple(map(float, z)))


def at(x=0, y=0, z=0):
    return frame((x, y, z))


def apply(f, v, vector=False):
    o, x, y, z = f
    b = (0, 0, 0) if vector else o
    return tuple(b[i] + x[i] * v[0] + y[i] * v[1] + z[i] * v[2] for i in range(3))


def mul(a, b):
    """frame b given inside frame a"""
    return (apply(a, b[0]), apply(a, b[1], True), apply(a, b[2], True), apply(a, b[3], True))


def rot_y(deg, o):
    """local +Z leans toward +X by deg"""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (o, (c, 0.0, -s), (0.0, 1.0, 0.0), (s, 0.0, c))


def rot_z(deg, o=(0, 0, 0)):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (tuple(map(float, o)), (c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0))


FLIP = rot_z(180)


def groups(th=None):
    """group frames at link angle th (default: closed)"""
    th = p.TH_C if th is None else th
    A, B, C, D = p.pins(th)
    s = p.rack_z(th)
    dr = rot_y(th, (A[0], 0.0, A[1]))
    fo = rot_y(th, (B[0], 0.0, B[1]))
    fi = at(C[0] - p.T_PAD, 0, C[1] + p.WEB_TOP)
    return {'Base': I, 'Screw': rot_z(-360.0 * s / p.SCREW['lead']), 'Rack': at(0, 0, s),
            'Driver R': dr, 'Driver L': mul(FLIP, dr), 'Follower R': fo, 'Follower L': mul(FLIP, fo),
            'Finger R': fi, 'Finger L': mul(FLIP, fi)}


YP, YM, ZP_, ZM, XP, XM = (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)
CH = []            # (group, part, frame in group, assembly step)


def add(group, part, f=I, step=0):
    CH.append((group, part, f, step))


def joint(group, x, z, step):
    """M5 x 45 from the back, locknut at the front"""
    add(group, 'm5x45', frame((x, -p.Y_JOINT, z), YP), step)
    add(group, 'm5_nyloc', frame((x, p.Y_JOINT, z), YP), step)


S4 = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
q = 25 * math.cos(math.radians(45))
# ---- robot side
add('Base', 'Adapter Plate ISO50', I, 1)
add('Base', 'Centring Ring', I, 1)
add('Base', 'dowel6x12', at(25.0, 0, 0), 1)
for sx, sy in S4:
    add('Base', 'm6x12_low', frame((sx * q, sy * q, 5.0), ZM), 1)
    add('Base', 'm5_insert', frame((sx * 33.3, sy * 16.0, 19.0), (-sx, 0, 0)), 1)
    add('Base', 'm5_washer', frame((sx * p.CASE_X, sy * 16.0, 19.0), (sx, 0, 0)), 9)
    add('Base', 'm5x16', frame((sx * (p.CASE_X + 1.0), sy * 16.0, 19.0), (-sx, 0, 0)), 9)
# ---- drive cartridge
add('Base', 'motor', at(0, 0, p.Z_MOTOR_FACE), 2)
add('Base', 'Motor Plate', I, 2)
for sx, sy in S4:
    h = p.MOTOR['pcd'] / 2
    add('Base', 'm3x8', frame((sx * h, sy * h, p.Z_MOTOR_FACE + 3.8), ZM), 2)
PH = lambda dz: 360.0 * dz / p.SCREW['lead']                       # a right-hand thread shifted by dz looks like this turn
SCREW_TURN = -PH(p.NUT_FL_LO - p.NUT['long'] - 2.0 - p.Z_SCREW0)     # lines the screw thread up with the nut thread
add('Screw', 'coupler', at(0, 0, p.Z_SHAFT_END), 3)
add('Screw', 'lead_screw', rot_z(SCREW_TURN, (0, 0, p.Z_SCREW0)), 3)
add('Rack', 'Rack Block', I, 3)
add('Rack', 'flange_nut', at(0, 0, p.NUT_FL_LO), 3)
for k in range(4):                                                  # the rack is drawn with its screw holes at 45 degrees
    a = math.radians(45 + 90 * k)
    r = p.NUT['pcd'] / 2
    add('Rack', 'm3x8', frame((r * math.cos(a), r * math.sin(a), p.NUT_FL_LO + p.NUT['fl_t']), ZM), 3)
add('Screw', 'collar', at(0, 0, (p.Z_COLLAR0 + p.Z_COLLAR1) / 2), 4)
add('Screw', 'Release Wheel', I, 4)
add('Screw', 'Spacer Ring', I, 4)
add('Screw', 'Spacer Ring', at(0, 0, p.Z_HUB0 - p.Z_BRG0), 4)
add('Screw', 'Magnet Hub', I, 4)
add('Screw', 'magnet', at(0, 0, p.Z_MAG1 - p.MAGNET['h']), 4)
add('Base', 'b608', at(0, 0, (p.Z_BRG0 + p.Z_BRG1) / 2), 4)
add('Base', 'Bearing Cap', I, 4)
add('Base', 'Bearing Retainer', I, 4)
for sx, sy in S4:
    add('Base', 'm3x8', frame((sx * p.RET_SCREW[0], sy * p.RET_SCREW[1], p.Z_RET0), ZP_), 4)
# ---- case
TOWER = [(sx * 28.3, z) for sx in (1, -1) for z in (36.5, 52.0)]
CAM = [(sx * 13.0, z) for sx in (1, -1) for z in (28.0, 52.0)]
BOX_SCREW = [(sx * 30.0, 72.0) for sx in (1, -1)]
PALM_SCREW = [(9.5, 17.5), (-9.5, -17.5)]
add('Base', 'Case Back', I, 5)
add('Base', 'Case Front', I, 7)
for x, z in TOWER:
    add('Base', 'm3_insert', frame((x, 19.3, z), YM), 5)
    add('Base', 'm3x8', frame((x, 23.2, z), YM), 7)
for x, z in CAM:
    add('Base', 'm3_insert', frame((x, p.CASE_OUT, z), YM), 5)
for x, z in BOX_SCREW:
    add('Base', 'm3_insert', frame((x, -p.CASE_OUT, z), YP), 5)
for x, y in PALM_SCREW:
    add('Base', 'm3_insert', frame((x, y, p.Z_PAD_TOP), ZM), 5)
    add('Base', 'm3x8', frame((x, y, p.Z_PAD_TOP + 2.9), ZM), 8)
for sx in (1, -1):
    for (x, z) in (p.pins(p.TH_C)[0], p.pins(p.TH_C)[1], (p.X_COL_BOLT, p.Z_COL_BOLT)):
        joint('Base', sx * x, z, 5 if (x, z) != (p.X_COL_BOLT, p.Z_COL_BOLT) else 7)
add('Base', 'Palm Cover', I, 8)
# ---- links and knuckles
yb = p.W / 2 - p.BRG['B'] / 2
for s in 'RL':
    for g, part in (('Driver ', 'Driver Link'), ('Follower ', 'Follower Link')):
        add(g + s, part, I, 6)
        for z in (0, p.R):
            for y in (yb, -yb):
                add(g + s, 'b625', frame((0, y, z), YP), 6)
    add('Finger ' + s, 'Knuckle', I, 6)
    add('Finger ' + s, 'm5_insert', frame((p.M5_X, 0, 0), ZM), 6)
    joint('Finger ' + s, p.T_PAD, -p.WEB_TOP, 6)
    joint('Finger ' + s, p.T_PAD + p.OFF[0], -p.WEB_TOP + p.OFF[1], 6)
CHILDREN = CH


def world(th=None):
    g = groups(th)
    return [(grp, part, mul(g[grp], f), step) for grp, part, f, step in CHILDREN]


# ---- supplier CAD used in the private Fusion assembly: our part frame, written in the coordinates of the maker's file
def _down(seat):                                                    # head up in the file, seat at z = seat
    return ((0, 0, seat), (1, 0, 0), (0, -1, 0), (0, 0, -1))


SUPPLIER = {
    'm5x45': ('91290A260', _down(20.0)), 'm5x16': ('91290A232', _down(5.5)), 'm3x8': ('91290A400', _down(2.5)),
    'm6x12_low': ('93070A143', _down(4.0)), 'm5_nyloc': ('90576A104', at(0, 0, -2.5)),
    'm3_insert': ('94459A130', ((0, 2.15, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))),
    'm5_insert': ('94459A775', ((0, 3.94, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))),
    'collar': ('6056N16', ((0, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1))),
    'dowel6x12': ('91595A440', I),
}


def inverse(f):
    o, x, y, z = f
    r = ((x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2]))   # transposed rotation, as new axes
    n = lambda v: (sum(v[i] * x[i] for i in range(3)), sum(v[i] * y[i] for i in range(3)), sum(v[i] * z[i] for i in range(3)))
    return (tuple(-c for c in n(o)), r[0], r[1], r[2])


if __name__ == '__main__':
    from collections import Counter
    for k, v in sorted(Counter(c[1] for c in CHILDREN).items()):
        print(f'{v:3d} x {k}')
    print(len(CHILDREN), 'parts')
