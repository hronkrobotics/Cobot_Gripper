"""The parts as they are printed: soft finger with its foot, hard shell, hard finger, pad.

Finger frame, mm: x = distance behind the pad plane, z = height above the seat, y = width.
Every outline is a section in the x-z plane, pushed out along y, so all parts print lying on their side.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from finger import Soft, biggest

W = 27.0
# locked interface, from mechanical/design/DESIGN_SPEC.md
SCREW_X, HEAD_Z, FOOT_X = 13.86, 8.5, 36.0
RIDGE = dict(x=30.0, w=5.9, h=1.9)            # cross key under the foot, the 6.2 x 2.2 mm slot for it is in the knuckle
SCREW = dict(d=5.0, clear=5.5, head_d=8.5, head_h=5.0, length=16.0, washer_d=10.0, washer_t=1.0, socket=2.5)
KEY = dict(af=4.0, short=29.0, long=74.0)     # bent hex key, ISO 2936 sizes
HOLE = 10.8                                   # hole in the soft foot for washer and head

# joint between soft foot and shell
LIP = dict(x0=2.6, stem=9.2, z=4.0, r=0.8)    # the shell reaches over the soft toe: from x0 to the stem, underside at z
FILLET, ROOT = 1.0, 2.0                       # inside corners of the shell: under the lip, at the foot of the back. The soft foot is rounded 0.2 more
TOP = 1.5                                     # outside corners at the top of the shell
SQUEEZE = 0.1                                 # the toe is this much taller than its slot, so the screw clamps it lightly
GAP = 0.2                                     # side play of the soft foot, x direction
TONGUE = dict(z0=11.0, z1=12.6, d=1.5)        # ridge on the shell that keeps the back wall down
WEB = 0.1                                     # gap between back wall and shell

# room for a later sensor board
POCKET = dict(x=4.0, z=30.0, floor=2.5)       # depth, height, closed side wall
NOTCH = dict(z=14.0, w=5.0, d=3.0)            # wire notch in the rear wall, at the open side: bottom, height, depth along y
WALL, CAP = 2.5, 3.0                          # walls in front of and behind the pocket, roof over it


def round_front(x0, x1, z0, z1, r):
    """rectangle with the two corners at x0 rounded"""
    b = box(x0, z0, x1, z1)
    return unary_union([b.buffer(-r).buffer(r, 12), box(x0 + 2 * r, z0, x1, z1)])


def corner(x, z, sx, sz, r):
    """what lies between a sharp corner at (x, z) and its round. sx, sz = direction from the corner to the centre"""
    q = box(min(x, x + sx * r), min(z, z + sz * r), max(x, x + sx * r), max(z, z + sz * r))
    return q.difference(Point(x + sx * r, z + sz * r).buffer(r, 32)).buffer(1e-6)


def soft_part(s):
    """soft finger with its foot. The foot slides sideways onto the shell, the screw head locks it"""
    toe = LIP['z'] + SQUEEZE                                                              # height of the toe
    lip = round_front(LIP['x0'] - GAP, s.wb + 1, toe, HEAD_Z, LIP['r'] - GAP)             # space of the shell lip and plate
    toe_end = LIP['stem'] - GAP
    foot = box(0, 0, s.wb, s.z0).difference(lip)
    foot = foot.difference(box(toe_end, -1, s.wb + 1, toe + 1e-6))
    t = TONGUE
    foot = foot.difference(box(s.wb - t['d'] - GAP, t['z0'] - GAP / 2, s.wb + 1, t['z1'] + GAP / 2))
    top = s.polygon()
    body = unary_union([foot, top, box(0, s.z0 - 0.01, s.tf, s.z0 + 0.01), box(s.wb - s.tb, s.z0 - 0.01, s.wb, s.z0 + 0.01)])
    # round the two inside corners where the walls leave the foot
    cell = box(s.tf, s.z0, s.wb - s.tb, s.z0 + 8).difference(box(s.tf, s.z0, s.wb - s.tb, s.z0 + 8).buffer(-2).buffer(2, 16))
    low = cell.intersection(box(0, s.z0, 99, s.z0 + 2.01))
    body = biggest(unary_union([body, low]).buffer(1e-6).buffer(-1e-6))
    corners = body.difference(body.buffer(-0.8).buffer(0.8, 12)).intersection(box(-1, -1, 20, toe + 0.01))
    body = body.difference(corners)                                                       # small rounds on the toe
    return biggest(body.difference(corner(s.wb, HEAD_Z, -1, 1, ROOT + 0.2)).difference(corner(toe_end, toe, -1, -1, FILLET + 0.2)).buffer(0))


def shell_top(s):
    """x of the front and rear face at the top of the shell, before the corners are rounded"""
    x0 = s.wb + WEB
    if s.hs <= s.zk:
        return x0, FOOT_X
    xt = x0 - (s.hs - s.zk) * math.tan(s.tilt)
    return xt, min(FOOT_X, xt + 6.0 / math.cos(s.tilt)) if s.hs - s.zk > 3 else FOOT_X


def shell_part(s, web=WALL, cap=CAP):
    """hard shell: plate under the screw head, lip over the soft toe, box-shaped back with a pocket.
    Returns the outline and the pocket rectangle (the pocket is closed on one side)"""
    x0 = s.wb + WEB
    x1 = x0 + 2 * web + POCKET['x']
    assert x1 <= FOOT_X + 1e-6, x1
    x1 = FOOT_X
    plate = unary_union([box(LIP['stem'], 0, x1, HEAD_Z), round_front(LIP['x0'], x1, LIP['z'], HEAD_Z, LIP['r'])])
    # the back follows the finger: upright to the knee, then along the slope
    top, (xt, rear) = max(s.hs, 0), shell_top(s)
    back = box(x0, 0, x1, top) if top <= s.zk else Polygon([(x0, 0), (x0, s.zk), (xt, top), (rear, top), (x1, s.zk), (x1, 0)])
    back = back.buffer(-TOP).buffer(TOP, 32)                                              # rounds the outside corners
    t = TONGUE
    tongue = Polygon([(x0 + 0.5, t['z0'] - 0.5), (x0, t['z0']), (x0 - t['d'] - WEB, t['z0'] + 0.3), (x0 - t['d'] - WEB, t['z1'] - 0.3), (x0, t['z1']), (x0 + 0.5, t['z1'] + 0.5)])
    body = unary_union([plate, back, tongue, corner(x0, HEAD_Z, -1, 1, ROOT), corner(LIP['stem'], LIP['z'], -1, -1, FILLET)])
    body = body.union(box(RIDGE['x'] - RIDGE['w'] / 2, -RIDGE['h'], RIDGE['x'] + RIDGE['w'] / 2, 0.01))
    zp1 = min(top, s.zk) - cap
    pocket = box(x0 + web, zp1 - POCKET['z'], x0 + web + POCKET['x'], zp1).buffer(-1.0).buffer(1.0, 8)
    return biggest(body.buffer(0)), pocket


def key_swing(s, z=(36.5, 41.5)):
    """degrees the bent hex key can turn before its long arm touches a wall at the open side of the finger"""
    zz = np.linspace(*z, 11)
    front = float(np.max(s.front_x(zz, s.tf)))
    rear = float(np.min(s.back_x(zz))) - s.tb / 2
    half = KEY['af'] / 2 / math.cos(math.radians(30))
    out = []
    for room in (SCREW_X - front, rear - SCREW_X):
        a = np.radians(np.linspace(0, 80, 8001))
        ok = W / 2 * np.tan(a) + half / np.cos(a) <= room
        out.append(math.degrees(a[ok].max()) if ok.any() else 0.0)
    return out[0] + out[1], out


def screw_stack():
    """heights of the bolted joint: washer top, head top, top of the inserted key, top of the key while it goes in"""
    w = HEAD_Z + SCREW['washer_t']
    head = w + SCREW['head_h']
    seat = head - SCREW['socket']
    return dict(washer_top=w, head_top=head, key_top=seat + KEY['short'], key_top_going_in=head + KEY['short'],
                key_arm_low=seat + KEY['short'] - KEY['af'], thread_in_insert=SCREW['length'] - w)
