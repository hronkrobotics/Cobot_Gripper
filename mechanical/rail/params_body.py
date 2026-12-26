"""OLGA Rail, owner RAIL BODY: all sizes of the two printed shells. Pure Python (math only). World frame, closed hand: flange face z = 0, +Z tips, X opening, +Y front.
Both shells are the same thing: the front one (y > 0) holds the right jaw, the back one (y < 0) is the front one turned half a turn about Z. "Local" below means: as in the front shell.
Drive, jaws, springs and deck come from params.py (owner RAIL DRIVE), foot, board, cable and USB window from common/olga_shared.py (owner SHARED)."""
import math

import params as D

# ---- outside
W, YO, TOP_Z = 80.0, 36.0, 109.5        # half width, half depth (a full number of 0.2 layers), top of the body
FOOT_X, FOOT_Z = 40.0, 28.0             # the narrow sides are flat up to here, the same foot as OLGA Link
FLARE = 50.0                            # degrees off vertical
FLARE_R = (20.0, 24.0)                  # lower and upper round of the flare. Upper one not larger: behind the open stop the wall is only 2.4 thick at the lower edge of the rubber and 3.5 at its upper edge (measured)
SH_R = 16.0                             # shoulders (18 would let the far end of the jaw through the skin)
_t = math.tan(math.radians(FLARE / 2))
_z1 = FOOT_Z + FLARE_R[0] * _t
_z2 = _z1 + (W - FOOT_X) / math.tan(math.radians(FLARE))
HALF = [(FOOT_X, _z1, FLARE_R[0]), (W, _z2, FLARE_R[1]), (W, TOP_Z, SH_R)]
EDGE_C, EDGE_R, EDGE_r = 4.5, 8.2, 3.2  # soft edge, about 8 round, the same as OLGA Link: 45 degrees off the print bed, round to the side, small round to the face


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
    """outside of the body in the front view, moved in by d. It runs on below the flange (z0), the foot is cut flat there"""
    q = [(FOOT_X, z0, 0.0)] + HALF
    return offset(q + [(-x, z, r) for x, z, r in q[::-1]], d)


# ---- walls
SKIN = 2.4                              # front and rear wall
WALL = 2.4                              # side walls of foot and flare
Y_IN = YO - SKIN                        # inside of the front wall
TUBE = (37.2, 39.6)                     # the narrow side walls of the foot go straight up to the floor: inside, outside of this wall
GUSSET = dict(x=(44.6, 50.4, 64.0), t=2.4, y=(6.0, 9.0, 18.0), z=46.0)            # ribs under the floor: x, thickness, where they start at the floor, lower end at the front wall
FLOOR = (70.7, 73.5)                    # floor under the racks beside the motor plate
FLOOR_Z = FLOOR[1]                      # = upper face of the motor plate, it lies against the cheeks here
FOOT_RIB = dict(x=((5.0, 13.5, -3.6, -13.9), (5.0, 13.5, -5.0, -13.5)), t=2.4, y=27.9, z=68.0, y2=29.5)          # ribs from the front ledge up the wall into the cheek: x (front shell, rear shell), thickness, inner edge up to z, inner edge beside the motor plate
PAD = dict(x=35.6, y=(8.5, 6.5), z=44.0)                               # right wall of the foot, thicker on both sides of the USB window: inside, from this y on (front, rear), up to this z
CORNER_RIB = dict(x=32.6, t=2.4, y=19.5, z=(48.0, 60.0))                # deep ribs beside the motor, they stiffen the corner between wall and cheek: x, thickness, inner edge at the top, lower end at the wall, where the slope ends

# ---- room of the drive (local)
XI = D.END_IN                           # inside of the end walls
CORNER_X = (-72.8, 71.0)                # beside the blocks the end walls are thicker, up to here (blocks reach -71.5 and 69.3 with overtravel, clones of 29.9 length -72.0 and 69.8)
RAIL_END = XI + 0.8                     # the groove of the rail runs this far into the end wall with the window. Rails up to 150.5 with the first hole 4.0 to 5.5 from the end fit, their longer end goes there
CHEEK_Y = D.CHEEK_Y                     # behind the racks: solid from here to the outside
CHEEK_Z = D.CHEEK_TOP                   # upper edge of the solid cheek, the blocks run 1.0 above it
ROOM_Y = 28.6                           # wall beside the rail, 0.4 behind the blocks. Less than 0.8 is allowed here: the rail that guides the block sits on the same wall, 1.6 deeper
LIP_Z = D.LIP_Z                         # under side of the lip
HAUNCH = dict(c=174.9, y=(14.5, 19.2), d=2.0)        # closed end: the corner above the far end of the jaw is filled up to the line z = x + c (left end; 0.8 beside the corner cut of the jaw with 0.9 overtravel), over this y, in steps toward the block
BUTTRESS = dict(y=10.0, low=(70.0, 65.5))  # end wall below the window, it takes the hit of the rack on the open stop: wedge behind it from this y (1.0 beside the teeth) to y 0 at 45 degrees; low = solid corner under the floor, from this x, down to this z
LIP_ROOT = (23.9, 106.05)               # outside this y the lip is thicker, its under side comes down to this z (0.8 above the blocks)
LIP_Y = D.SLOT_Y + 0.15                 # half width of the slot on top, the deck (14.4) lies in it

CHEEK_POCKETS = dict(mid=[(-17, -7), (-4.6, 4.6), (7, 17), (29.2, 37.0), (-37.0, -29.2)], out=[(40.6, 49.2), (51.6, 62.8), (65.2, 71.5)], z=(76.3, 82.0), y=28.4)   # pockets in the cheek behind the racks, only to save weight. The wall behind them runs on straight up
# no pockets above the rail: with them the root of the lip got 27 MPa along and 18 across from 50 N of a thumb on its edge, now 11 and 9 (fem_local.py lip)

# ---- rail (local)
RAIL_Y, RAIL_Z = D.RAIL_Y, D.RAIL_Z     # bottom of the rail, middle of the rail
RAIL_X = list(D.RAIL_HOLES)
RAIL_W = 9.25                           # width of the groove, rail 9.0: it sets the height
INSERT = 4.4                            # hole of the rail inserts (4.3 long): 1.4 of plastic stay behind them, seven full layers
MOUTH = (2.8, 0.4)                      # shallow ring at the mouth: the melted plastic goes there and not under the rail: radius, depth

# ---- end walls (local): the jaw comes out at +x, the spring hangs at -x
WIN_Y, WIN_Z, WIN_R = D.WINDOW['y'][1], D.WINDOW['z'][0], 2.5     # window for the jaw: from y = 0 to here, from this height up, open on top, round of the lower corner
LIP_END = (69.5, 4.0, 4.0)              # beside the window the lip ends square at this x, else it would run out into a knife edge; rounds of its two corners
END_WALL = 1.65                         # least wall round the far end of the jaw, in the shoulder
WIN_IN = 1.0                            # and it reaches 1 mm into the other shell
STOP = dict(x=D.STOP_OPEN['x1'], y=(D.STOP_OPEN['y'][0] - .1, D.STOP_OPEN['y'][1] + .1), z=(D.STOP_OPEN['z'][0] - .1, D.STOP_OPEN['z'][1] + .1), r=.8)     # pocket for the rubber stop behind the rack
DECK = dict(z=D.DECK_Z, c=0.1)          # deck of RAIL DRIVE, it lies on the closed end walls
CLICK = (D.DECK_CLICK['x'], abs(D.DECK_CLICK['y']), D.DECK_CLICK['r'] + .3)      # notch for the tongue of the deck in the closed end wall: x, distance from the middle, radius
SPRING = (D.SPR_Y, D.SPR_Z)             # y, z of the countersunk M3 that holds the springs
PAD_Z, PAD_Y, PAD_ROOM = 85.0, 23.2, 6.9             # thicker closed end wall: from this height up, 0.7 above the racks; up to this y, 0.5 before the rail; room round the springs (they are 6.35), open to the parting line

# ---- the two shells are held together by four M3 x 40 from the rear, two of them near the ends of the head. At 100 N sideways they have to carry about 85 N together (calculated), the dowels carry the shear
COLS = [(43.6, 57.0), (57.0, 67.6)]
COL_R = (4.4, 4.0)                      # tubes round the screws: front shell (insert), rear shell
COL_BORE = 2.8                          # front: the tube is hollow behind the insert
COL_SEAT = 4.8                          # rear: thicker ring under the head
PINS = [(41.0, 42.8), (67.0, 71.2)]     # steel dowels 3 x 12 across the parting line, not visible: they centre the shells and carry the shear along the seam
PIN_R, PIN_BOSS, PIN_DEEP = 1.5, 3.8, 6.0                   # half of the pin in each shell

# ---- motor plate (local, both x)
MP_IN = (D.MP_SCREWS[:2], [(-x, -y) for x, y in D.MP_SCREWS[2:]])       # screws of the motor plate: front shell, rear shell (seen in the frame of the front shell)
MP_SLOT = dict(w=5.75, z=(D.MP_NUT['z'], D.MP_NUT['z'] + 2.7), deep=3.4, bump=.18)        # slot for the M3 nut, open to the room of the racks: width, height, how far behind the screw it ends, small ribs at the mouth that hold the nut
MP_TIP = 9.3                            # hole for the tips of these screws, enough for M3 x 12
MOTOR_OUT = 27.8                        # radius of the way out for the motor
_q = 1 if math.cos(math.radians(D.PLUG_DIR)) > 0 else -1
PLUG_WAY = (_q * 12.0, _q * 30.3, 33.2)                     # notch in the front ledge for the motor plug: x from, x to, y to. So the motor unit goes in only one way

# ---- foot, board, cable, name
BOARD_Y = 0.0
PLUG_GROOVE = (_q * 18.2, _q * 24.0, Y_IN + .5, 50.0)      # shallow groove in the front wall for the corner of the plug on its way in: x from, x to, bottom, up to z. 1.9 of skin stay
CABLE = (-28.0, 31.0)                   # x, z of the robot cable in the rear wall
SADDLE = dict(x=(-34.6, -27.2), l=8.2, tie=4.7, stop=10.0)              # short saddle above the cable, so that the motor unit still passes it: x, length from the wall, places of the two cable ties from the wall
WORD_Z, WORD_H = 62.0, 11.0             # OLGA on the front, the same place as on OLGA Link
MODEL_H = 9.0                           # RAIL on the rear, the same height as LINK. Smaller letters have loose dots on the print bed

# ---- the metal strips round the side screws of the foot are shared parts, olga_shared.STRIP. Without them the plastic at these holes gets 30 MPa across the layers when a fingertip is pushed sideways with 100 N
STRIP_WALL = (35.6, 24.0, 15.0)         # the wall behind the strips is thicker: inside face, up to this y, up to this z


if __name__ == '__main__':
    from shapes2d import points, rounded
    Q = points(rounded(outline()))

    def half(z):
        return max((p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1])) for p, q in zip(Q, Q[1:] + Q[:1]) if (p[1] - z) * (q[1] - z) <= 0 and p[1] != q[1])
    print('flare corners', round(_z1, 2), round(_z2, 2))
    for z in (28, 31, 35, 40, 50, 60, 65, 70, 73.5, 74.3, 77, 80, 84, 91, 95, 98.2, 99.7, 105, 108):
        print(f'   z {z:5.1f}: half width {half(z):5.2f}')
