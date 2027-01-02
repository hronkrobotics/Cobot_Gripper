"""OLGA Iris: outline and walls of the two printed housings. Pure Python (math only). World frame, mm.
Body   z 0.4 to 78.0, printed upside down on the seam: square foot of the family, grows into a rounded triangle
Crown  z 78.0 to 100.7, printed with its flat top on the bed. Same outline as the body at the seam
Foot, board and USB window: common/olga_shared.py. Drive and arms: params.py"""
import math

import olga_shared as S
import params as D
from shapes2d import hull, smooth

# ---- outside
HEAD_C, HEAD_R = 30.0, 47.6             # rounded triangle: three circles of this radius, their middles on this radius, in the directions of the pivots
FOOT_X, FOOT_Y, FOOT_R = 40.0, 36.0, 7.0                 # the foot of the family, 80 x 72
FOOT_Z = 0.4
SEAM, TOP = D.SEAM, D.CROWN_Z
EDGE_C, EDGE_R, EDGE_r = 4.5, 8.2, 3.2  # soft top edge, the same as OLGA Link and Rail
SEAM_C = 0.4                            # tiny edge on both sides of the seam

SKIN = 3.2                              # body wall, measured level: 2.3 thick where it leans 45 degrees
WALL = 2.6                              # crown wall
STEEP = 0.91                            # the body never leans more than this (tangent, 42 degrees), so it prints without support

_COS = lambda a: math.cos(math.radians(a))
_SIN = lambda a: math.sin(math.radians(a))
polar = lambda r, a: (r * _COS(a), r * _SIN(a))


def head(d=0.0):
    """outline of the crown, moved in by d"""
    return hull([(*polar(HEAD_C, a), HEAD_R - d) for a in D.PIVOTS])


def _far(a, c, r):
    """distance from the middle to the far side of a circle in the direction a, None when it misses"""
    p = c[0] * _COS(a) + c[1] * _SIN(a)
    q = r * r - (c[0] ** 2 + c[1] ** 2 - p * p)
    return p + math.sqrt(q) if q >= 0 else None


def head_r(a):
    """radius of the rounded triangle in the direction a"""
    k = min(D.PIVOTS, key=lambda p: abs((a - p + 180) % 360 - 180))            # nearest corner
    w = abs((a - k + 180) % 360 - 180)
    flat = HEAD_C * .5 + HEAD_R                                                # distance of the flat sides
    if flat * math.tan(math.radians(60 - w)) < HEAD_C * _SIN(60):              # the ray meets the flat side between the ends of the arcs
        return flat / _COS(60 - w)
    return _far(w, (HEAD_C, 0.0), HEAD_R)


def foot_r(a):
    """radius of the foot, a rounded rectangle"""
    c, s = abs(_COS(a)), abs(_SIN(a))
    x, y = FOOT_X - FOOT_R, FOOT_Y - FOOT_R
    if c > 1e-9 and FOOT_X * s / c <= y:
        return FOOT_X / c
    if s > 1e-9 and FOOT_Y * c / s <= x:
        return FOOT_Y / s
    p = x * c + y * s
    return p + math.sqrt(FOOT_R ** 2 - (x * x + y * y - p * p))


def start(a):
    """height where the wall leaves the straight foot: early in front (spring pocket), later at the sides (USB window), last behind (cable)"""
    s = _SIN(a)
    return 26.0 - 8.0 * s * s if s > 0 else 26.0 + 12.0 * s * s


KNEE = 18.0                             # the lowest of these heights: straight below, one smooth surface above


def radius(a, z):
    """outside of the body in the direction a at height z: straight, soft bend, slope, soft bend, straight"""
    r0, r1, z0 = foot_r(a), head_r(a), start(a)
    full, t = SEAM - z0, z - z0
    d = r1 - r0
    if t <= 0 or d <= 0:
        return r0
    if t >= full:
        return r1
    h = min(full / 2, max(2.0, full - d / STEEP))
    m = d / (full - h)
    if t < h:
        return r0 + m * t * t / (2 * h)
    return r0 + m * (t - h / 2) if t < full - h else r1 - m * (full - t) ** 2 / (2 * h)


def _angles():
    """directions of the outline points, closer together at the corners of the foot. The first one lies where nothing else is"""
    out, a = [], 300.0
    c0, c1 = math.degrees(math.atan2(FOOT_Y - FOOT_R, FOOT_X)), math.degrees(math.atan2(FOOT_Y, FOOT_X - FOOT_R))
    tight = [(c0, c1), (180 - c1, 180 - c0), (180 + c0, 180 + c1), (360 - c1, 360 - c0)]
    while a < 659.9:
        out.append(a % 360)
        a += 1.6 if any(l - 2.2 <= a % 360 <= h + 1.0 for l, h in tight) else 4.0
    return out


ANGLES = _angles()
LEVELS = tuple(KNEE + (SEAM - KNEE) * i / 16 for i in range(17))         # evenly spaced, or the surface waves


def section(z, d=0.0):
    """points of the body outline at height z, moved in by d (level)"""
    p = [polar(radius(a, z), a) for a in ANGLES]
    if not d:
        return p
    out, n = [], len(p)
    for i in range(n):
        (x0, y0), (x1, y1) = p[i - 1], p[(i + 1) % n]
        l = math.hypot(x1 - x0, y1 - y0)
        out.append((p[i][0] - (y1 - y0) / l * d, p[i][1] + (x1 - x0) / l * d))
    return out


def foot(d=0.0):
    """outline of the straight foot, the lowest section of shell()"""
    return smooth(section(KNEE, d))


def shell(d=0.0, z1=SEAM):
    """sections for the loft above the foot"""
    return [(z, smooth(section(z, d))) for z in LEVELS if z < z1 - .5] + [(z1, smooth(section(z1, d)))]


# ---- body, inside
PLATE_T = SEAM - D.MP_TOP               # 4.5 its top plate, z 73.5 to 78.0
ROOM = (S.LEDGE_Z, SEAM - PLATE_T)
TUBE_R, TUBE_Z = 15.4, D.LEDGE - 3.2             # the three spring pockets: outside, lower end
LOW_SEAT = 12.06                        # bore for the lower bearing (24.0)
LEDGE_R, LEDGE_FLAT = 8.2, 11.0         # ledge of the wave washer: 1 mm flat, then a 45 degree cone down to this bore. Prints without support
HEAD_ROOM = D.SLEEVE_Z - 0.7            # free from here up for the lower end of the sector, 1.2 narrower at the very end
RIB = dict(a=(30.0, 150.0, 270.0), t=3.0, r=34.5, z=48.0)                     # upright ribs under the top plate, between the pockets: directions, thickness, inner end, lower end
SCREW_R, SCREW_A = 50.0, (30.0, 150.0, 270.0)            # M4 x 35 countersunk, crown to body, from above
SCREW_BOSS, SPIGOT = (5.4, 61.5), (4.45, 1.5)            # boss in the body: radius, lower end; round nose of the crown (radius, length) that centres it
SPIGOT_PLAY = 0.15
INSERT_Z = SEAM - SPIGOT[1] - (SPIGOT[0] + SPIGOT_PLAY - 2.8)                     # 74.7: upper face of the M4 inserts, a 45 degree cone leads down to them
INSERT_L = 8.2                          # long inserts: the screws pull them out the same way they went in, nothing lies on them. 0.5 N m, not more
LEG = dict(wall=3.0, reach=20.8, z=D.LOW_BRG[1] - 3.0)                 # block with the slot for the lower leg of the spring, slot open to the top: wall round it, length of the slot, lower end of the block

PINION_ROOM = 17.6                      # opening in the top plate, pinion and hub come through from below
MOTOR_WAY = 0.5                         # play round the Motor Plate on its way up through the foot
PLUG_WAY = (-30.3, -12.0, 33.2, 27.0)   # notch in the front ledge for the motor plug: x from, x to, y to, up to z. So the motor unit goes in only one way
PLUG_GROOVE = (-24.0, -18.2, 34.1, 27.0)                 # shallow groove in the front wall for the corner of the plug: 1.9 of wall stay

# ---- foot. The body is printed upside down, so every ledge in here has a 45 degree roof
BOARD_Y = 0.0
IN = 38.5                               # ledges and posts reach out to here, the skin cuts them
STRIP_WALL = (35.6, 15.0)               # the wall behind the metal strips is thicker: inside face, up to this z
POST = dict(x=30.4, y=2.8, h=8.0)       # posts of the board: inner end, half width, height

# ---- robot cable, rear wall. Saddle above the cable, it grows out of the spring pocket over it
CABLE = (-28.0, 31.0)                   # 1 mm higher than in OLGA Rail: the plug J1 on the board stands right below it
SADDLE = dict(w=8.0, l=19.0)            # width, length from the wall

# ---- crown, inside
CROWN_T = 3.0                           # its flat top
HOUSING_R, TOP_SEAT = 21.7, 18.56       # round wall of the upper bearing, its bore (37.0)
LIP_R = 16.3                            # opening for the neck of the arm
COL_R = 6.5                             # columns of the M4. They stand on the body with a ring of 1.9 round the hole for the nose
COL_ROOT, WEB_ROOT = 4.5, 1.5           # round root of a column under the flat top (with 2.0 it was over our limit at 50 N from the side); its web is wider by this on each side where it leaves the column
OVER = 1.5                              # the arms hit the stop this many degrees after 150 mm
STOP_A = D.PHI1 + 180 + D.SEC_FIRST - 360 + OVER         # direction of the end face of the sector then, seen from the pivot, 0 = outward: -46.2
REST_A = D.PHI0 + 180 + D.SEC_LAST - 2.5                 # the other end: a sector without a finger comes to rest here, 2.5 degrees after closed
PAD = dict(t=3.0, r=(18.6, 28.6), z=(SEAM + 0.9, D.SEC_Z[1] - 0.5), stem=(2.4, 2.4), foot=(5.6, 2.2), play=.1)    # rubber stop: thickness, from and to (distance from the pivot), height, T on its back: neck (width, length), foot (width, thickness)
STOP_T, REST_T = 9.0, 3.4               # thickness of the two walls
STOP_R = 19.2                           # they begin this far from the pivot. The upper bearing, radius 18.5, goes in from below and must pass them
STOP_Z = SEAM + 0.7                     # and end here
RIBS = dict(t=2.4, z=D.SEC_Z[1] + 1.0)              # ribs under the top: thickness, lower edge, 1.0 above the sectors

WORD = dict(h=9.5, z=SEAM + 10.0, r=HEAD_C * .5 + HEAD_R)      # OLGA on the front left side, IRIS on the front right side
