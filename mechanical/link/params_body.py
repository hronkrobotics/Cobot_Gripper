"""OLGA Link, owner BODY: all sizes of the printed body. Pure Python (math only). World frame, closed hand: flange face z = 0, +Z tips, X opening, +Y front.
The drive and the pivots come from params.py (owner DRIVE), the foot, board, cable and USB window from common/olga_shared.py (owner SHARED)."""
import math

import params as D

# ---- depth planes (y)
YB, YF = -36.0, 36.0                    # outside of the body, front and rear
Y0 = 18.4                               # parting line of the two shells, one plane
CF, CB = D.CHEEK_F, D.CHEEK_B           # inside faces of the two cheeks, +-29.5
WALL = 2.6                              # side walls above the foot
SKIN = 2.6                              # thin places of the front and the rear wall
MZ = D.MZ                               # motor axis

# ---- outline in the front view: corner points (x, z, radius), right half from below. Foot 80 wide, shoulders 119, as wide as the closed arms
TOP_Z = 107.0                           # flat top between the arms
SH_X = 59.5
FLARE = 42.6                            # degrees off vertical, like the body of OLGA Rail
FLARE_R = (20.0, 30.0)                  # lower and upper round of the flare. The lower one cannot be bigger, the cam is behind it
FOOT_X, FOOT_Z = 40.0, 28.0             # the narrow sides are flat up to here
_t = math.tan(math.radians(FLARE / 2))
_z1 = FOOT_Z + FLARE_R[0] * _t
_z2 = _z1 + (SH_X - FOOT_X) / math.tan(math.radians(FLARE))
HALF = [(FOOT_X, _z1, FLARE_R[0]), (SH_X, _z2, FLARE_R[1]), (SH_X, 93.0, 19.0), (13.5, TOP_Z, 46.0)]
EDGE = (4.5, 8.2, 3.2)                  # soft edge of the front, about 8 round: 45 degrees off the print bed, round to the side, small round to the face
EDGE_REAR = (1.8, 4.0, 2.0)             # rear edge, about 4 round: the board is 70 wide, so the side walls of the foot need all the width they can get on the print bed

def _nrm(a, b):
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    return -(b[1] - a[1]) / l, (b[0] - a[0]) / l


def offset(pts, d):
    """counter-clockwise outline [(x, z, r)] moved inward by d, the radii follow"""
    out, n = [], len(pts)
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        n0, n1 = _nrm(a, b), _nrm(b, c)
        det = n0[0] * n1[1] - n0[1] * n1[0]
        c0, c1 = n0[0] * b[0] + n0[1] * b[1] + d, n1[0] * b[0] + n1[1] * b[1] + d
        p = (b[0] + n0[0] * d, b[1] + n0[1] * d) if abs(det) < 1e-9 else ((c0 * n1[1] - c1 * n0[1]) / det, (n0[0] * c1 - n1[0] * c0) / det)
        r = b[2] if len(b) > 2 else 0
        out.append((p[0], p[1], max(0.0, r - d if det > 0 else r + d) if r else 0.0))
    return out


def outline(d=0.0, z0=-30.0):
    """outside of the body, moved in by d. It runs on below the flange (z0), the foot is cut flat there"""
    q = [(FOOT_X, z0, 0.0)] + HALF
    q = q + [(-x, z, r) for x, z, r in q[::-1]]
    return offset(q, d)


# ---- inside
IN_X = 35.4                             # half width of the room in the foot: board and robot plate
SILL = 74.0                             # upper edge of the side walls, the arms leave above it
CAM_ROOM = D.CAM_R + 0.8                # radius of the room for the cam
CAM_Y0, CAM_Y1 = 14.4, 24.3             # its depth


def cavity():
    """(x, z, r) inside of the side walls: straight in the foot, then parallel to the outside"""
    q = offset([(FOOT_X, -30, 0.0)] + HALF, WALL)
    lo, hi = q[1], q[2]
    k = (hi[0] - lo[0]) / (hi[1] - lo[1])
    half = [(IN_X, 8.0, 0.0), (IN_X, lo[1] - (lo[0] - IN_X) / k, 12.0), (hi[0], hi[1], hi[2]), (hi[0], 130.0, 0.0)]
    return half + [(-x, z, r) for x, z, r in half[::-1]]


# ---- pivots
BRG_R = 8.05                            # seat of a 688 bearing (16 x 5), bonded
BRG_D = 4.9                             # its depth. The floor then lies 1.6 over the print bed = 8 full layers. With 5.05 it printed 0.05 too deep in both shells and the arms had about 0.8 end play (tolerances/link_arms.md)
BRG_FREE = 6.0                          # behind the inner ring
PIV = [(s * q[0], q[1]) for s in (1, -1) for q in (D.A, D.B)]

# ---- crown between the arms
OVER = -4.0                             # smallest opening the arms may reach (soft or worn pads)
GAP = 0.8
_th = D.theta(OVER)


def crown_edge(z, gap=GAP):
    """x of the crown at height z: the inner edge of the closed inner arm minus the gap"""
    a = D.pt(_th, -(9.0 + gap), 0.0)
    v = D.dirs(_th)[1]
    return a[0] + v[0] * (z - a[1]) / v[1]


CROWN_Z0 = 81.6                         # lower corners of the crown, beside the hub of the inner arm
CROWN_R = 28.4                          # it clears the motor by this radius
CROWN_YB, CROWN_YF = 14.4, 24.4         # between them: the rim guard over the cam
GUARD_R = (D.CAM_R + 0.8, D.CAM_R + 2.4)
GUARD_A = 55.0                          # degrees to both sides: seen from above it hides the whole cam, also in the open hand
GUARD_Y = (14.45, 22.1, 24.0)            # rear, front beside the crown (the lever plates pass there), front between the crown halves
LIP = 0.35                              # small lips of the shells that hold the soft guard down

# ---- joint of the two shells
SHOULDER = [(49.4, 64.6), (-49.4, 64.6)]                # M3 x 50 countersunk from the rear, through a tube, into the post of the front shell
POST_R = 4.3
POST_Y = 9.6                            # the posts of the front shell end here, their insert sits in this face. They also centre the two shells
HUB_FREE = 9.85                         # room round the hub of the outer arm, Back Shell
HUB_FRONT = 8.5                         # the same in the Front Shell, there it follows the arm closer: the root of the shoulder post needs the material
TAB = dict(y=0.0, z=15.0, r=3.0, r_in=10.0, c=0.15)      # the two lower ends of the front shell run back beside the robot plate to this y, full wall 4.6 thick, and carry the FRONT pair of the M4 side screws.
#                                         So every side screw has the same thick wall under its head, and each shell stands on the robot plate with its own screws. r_in: round inside corner, the load turns there
TONGUE = dict(d=(1.55, 2.5), y=1.6, c=0.25, z=(18.6, 72.0))         # lip along the parting line, keeps light and dirt out. 0.95 thick, 0.25 play
TOP_R = 1.0                             # round of the upper inside edges of cheeks and crown
SEAM = 0.3                              # small chamfer on both sides of every line that one sees: parting line, door

# ---- motor plate, door, cable, board
LUGS = D.LUGS                           # motor plate, M3 x 10 countersunk, inserts at y = YR
RESISTOR = D.RESISTOR                   # spare M3 thread in the motor plate, nothing sits there
DOOR_T, DOOR_GAP = 2.7, 0.25
DOOR_X, DOOR_R = 35.25, 28.4            # half width between the side walls of the foot, radius round the motor
DOOR_OUT = 1.2                          # the opening is this much smaller than the door, all round: 1.35 ledge, prints without support. Leaves 27.2 round the motor (it has 26.5)
DOOR_SCREWS = [(1, -23.6, 29.0), (-1, -23.6, 29.0)]     # side, y, z: M3 x 8 countersunk from the narrow sides into the lugs of the door
HOOK, HOOK_GAP = dict(x=9.0, z=88.6), 0.3   # tongue at the top of the door: half width, top edge, step behind the plate (the shell in front of it is 0.1 lower than the plate: 0.2 of air)
LUG_X = (29.0, 35.2)                    # the lugs of the door, behind the side walls
CABLE = (-37.5, 48.5)                   # rear wall, beside the door: 3 mm from grommet to door
WIRES = dict(x=29.5, y=-5.6, z=(29.8, 36.2))                            # wedge at the right wall with a slot for a cable tie: holds the motor wires away from the cam
BOARD_Y = -6.9                          # the front edge of the board stops 0.3 before the parting line, the front shell carries the bar in front of it
WORD_Z, WORD_H = 62.0, 11.0             # OLGA on the front: middle and height of the letters, the same height on OLGA Rail
NAME_H = 9.0                            # LINK on the rear door, as high as RAIL on the other hand


def door(g=0.0):
    """outline of the rear door, g = gap all round: straight over the foot, round over the motor"""
    r = DOOR_R + g
    h = [(DOOR_X + g, -30.0, 0.0), (DOOR_X + g, 37.5 + .48 * g, 5.0 + g), (r, 43.0 + .48 * g, 8.0 - g), (r, MZ + r, r - 0.01)]
    return h + [(-x, z, q) for x, z, q in h[::-1]]


if __name__ == '__main__':
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cadkit'))
    from shapes2d import points, rounded
    P = points(rounded(outline()))
    print('body', round(2 * max(p[0] for p in P), 1), 'wide, top', round(max(p[1] for p in P), 2))
    for z in (28, 34, 40, 46, 50, 58.8, 64.6, 70):
        x = max((p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1])) for p, q in zip(P, P[1:] + P[:1]) if (p[1] - z) * (q[1] - z) <= 0 and p[1] != q[1])
        c = math.sqrt(max(CAM_ROOM ** 2 - (z - MZ) ** 2, 0))
        print(f'   z {z:5.1f}: half width {x:5.2f}, room of the cam {c:5.2f}, wall {x - c:5.2f}')
    d = min(math.hypot(p[0], p[1] - MZ) for p in P) - CAM_ROOM
    print('thinnest wall at the cam', round(d, 2))
    print('crown half width at 107, 95, 83:', [round(crown_edge(z), 2) for z in (107, 95, 83)])
