"""OLGA Rail, owner RAIL DRIVE: every number of the layout that both halves need. Outline and shell-only sizes: params_body.py (owner RAIL BODY).
World frame of ONE_SHAPE.md, CLOSED gripper, mm: robot flange face z = 0, +Z to the fingertips, X opening, +Y front (camera), -Y rear (robot cable).
The gripper is its own twin. Everything here is the front half (y > 0) with the RIGHT jaw; the rear half with the left jaw is the same thing turned half a turn about Z.
Designed, not built."""
import math

STROKE, OVER = 140.0, 0.5               # work range of the opening; reserve at both ends (soft pads, rubber)

# ================================================================ along Z
RP_T = 8.0                              # robot plate (shared)
BOARD_TOP = 13.2                        # board, upper face (shared), parts up to 25.7
M_REAR = 26.3                           # rear cover of the motor
M_RING = 70.5                           # fixed ring face of the motor = lower face of the Motor Plate
M_DISC = 71.5                           # turning face of the motor
MP_T = 3.0
MP_TOP = M_RING + MP_T                  # 73.5  the shell sits on the Motor Plate here
HUB_Z = (M_DISC, 73.7, 84.0)            # flange of the hub, end of its stem
RACK_Z = (74.3, 84.3)                   # pinion and racks
SPR_Z = 91.15                           # axis of the springs
DECK_Z = (98.0, 99.5)                   # 0.5 over the coils, 0.5 under the tip of the M5 finger screw
SEAT_Z = 106.5                          # finger seat. The whole jaw is flat on top at this height
SEAT_T = 6.0
TIP_Z = SEAT_Z + 62.0                   # 168.5
JAW_Z = (RACK_Z[1], SEAT_Z)             # 84.3 to 106.5, the jaw plate
RAIL_Z = 95.4                           # middle of rail and blocks (OLGA_SPEC says 95; 0.4 more gives both rows of block screws the same edge)
LIP_Z = 107.3                           # lower face of the shell lip: 0.8 above the jaw

# ================================================================ along Y, front half
RP = 12.0                               # pitch radius, module 1, 24 teeth
SHIM = 0.1                              # one shim washer 3 x 6 x 0.1 per block screw is drawn; 0 to 2 are possible, with 3 the teeth jam as drawn (measured on the CAD: 0.23, 0.16, 0.08 of play with 0, 1, 2)
RACK_Y = 12.05                          # pitch line of the rack with one shim (12.15 without a shim)
RACK_BACK = RACK_Y + 11.0               # 23.05 back of the rack
RACK_SCREW_Y = RACK_BACK - 5.5          # 17.55 counterbored holes for M3 cap screws through the rack, from below (JLCMC option ZD)
CHEEK_Y = 24.0                          # the shell is solid from here outward, z 74 to CHEEK_TOP
CHEEK_TOP = 84.4                        # 1.0 under the blocks
RAIL_Y = 30.2                           # bottom face of the rail = inside of the shell behind it. 5.8 above the print bed, a full layer
BLOCK_Y = RAIL_Y - 10.0                 # 20.2 face of the blocks
RAIL_FRONT = RAIL_Y - 6.5               # 23.7
JAW_Y = (14.9, BLOCK_Y - SHIM)          # the plate of the jaw, 5.2 thick
BLK_PROUD = 0.2                         # the M3 x 8 heads stand proud by this much on the inside, 0.6 beside the springs, nobody sees them. So the screws go 2.5 into the block with one shim, 2.6 without, 2.9 with the longest allowed screw (3.0 is the limit of the maker)
NECK_Y1 = RACK_BACK                     # back of the neck, in one plane with the back of the rack: both lie on one glass plate when the rack is screwed on. 0.65 in front of the rail
RACK_GAUGE = NECK_Y1 - (BLOCK_Y - SHIM)      # 2.95 packing under the far end of the jaw plate then, see tools.py
SPR_Y = 7.75                            # axis of the springs
SEAT_Y = 13.5                           # half depth of the finger seat
DECK_Y = 14.3                           # half width of the deck
SLOT_Y = 14.4                           # half width of the slot between the two lips of the shell

# ================================================================ along X, right jaw closed
HALF_W = 80.0                           # half width of the head
END_IN = 75.5                           # inside face of the end walls (RAIL BODY)
END_PAD = 2.2                           # above the racks the closed end wall is thicker by this much, with a pocket for plug and springs: they pull on it all the time
BLK_X = (-56.0, -16.0)                  # blocks, 40 apart
BLK_HOLE = (5.0, 7.5)                   # M3 of the block, +/- x and z from its middle
RAIL_L, RAIL_HOLES = 150.0, tuple(-70.0 + 20 * k for k in range(8))   # standard rail, not cut, x -75 to 75
JAW_X = (-70.4, 36.0)                   # whole jaw
JAW_CUT = 4.0                           # far upper corner cut 4 x 45 degrees, the shoulder of the shell is there
SEAT_X0 = 1.5                           # the metal starts here (finger 0.4): the pads and rubber stops always touch first
NECK_X0 = 2.0                           # neck starts beside block 2, its root is round (2.9) and ends 0.6 before the block
M5_X, GROOVE_X = 13.86, 30.0            # finger screw, cross groove
RACK_L = 78.0
RACK_X = -11 * math.pi                  # -34.56 middle of the rack; a tooth stands at x = 0. Ends -73.56 and 4.44
RACK_HOLES = (RACK_X - 32, RACK_X, RACK_X + 32)                       # -66.56, -34.56, -2.56: order code L78 A7 B32 C32, JLCMC takes whole millimetres only
JAW_POCKET = dict(x=6.0, z=97.0, w=8.0, floor=1.0)          # one long pocket between the two blocks, 3.3 g less in both jaws together: half length between the centres of its round ends, middle, width, floor left on the rail side
JAW_R = dict(neck=4.0, edge=0.3, end=3.0, seat=1.5, corner=4.5, root=2.9)      # rounds: neck outside above; small 45 degree edge at the end and below, so that both nose screw heads lie fully in metal; corner of the finger seat; under the seat; beside the seat; where the neck starts
WIRE = dict(w=3.0, d=2.2, x=34.4, y=19.3, y0=7.4)                     # groove for four thin wires in the top face: from the back of the finger to the neck, out above block 2

# ================================================================ motor side
MOTOR_R = 26.5
PLUG_DIR = 130.0                        # degrees from +x toward +y: the motor plug points to the front LEFT corner, straight above its socket at the left edge of the board
MOTOR_TURN = PLUG_DIR + 90.0            # turn of the motor model about Z (its plug sits at -Y)
RING_A = tuple(MOTOR_TURN + a for a in (15, 135, 255))        # three M2.5 on radius 23.75, Motor Plate to motor
DISC_A = tuple(MOTOR_TURN + a for a in (75, 195, 315))        # three M2.5 on radius 13.5, hub to motor disc
RING_R, DISC_R = 23.75, 13.5
MP_SCREW = (23.0, 28.1)                 # M3 x 12 cap screws from below in open notches of the plate edge, see MP_SCREWS
MP_SCREWS = (MP_SCREW, (-8.8, 29.55), (23.0, -28.1), (-23.0, -28.1))    # the front left one stands nearer to the middle: at x -23 the motor plug would be in the way of the hex key
MP_NUT = dict(z=77.0, h=2.4, w=5.5)     # their M3 nuts sit in slots of the shells, 3.5 of plastic under them: lower face, height, across flats
MP_MARK = (-21.5, 1.6)                  # half round notch in the front edge of the plate: the motor plug goes to this side. x, radius
MP_NOTCH = 1.8
MP_MAX = dict(y=24.5, x_far=30.0, x_mid=35.0, y_mid=14.0)     # limits of the plate: on its way out it must pass the ledges of the foot (y 25.3) and the four board posts
MP_EAR = (3.2, 29.4)                    # ears round the four M3: half width, reach in y. They pass the 8 wide pockets that the ledges have for the screws
MP_BUMP = (4.2, 26.9, 12.0)             # a little more plate in the middle of front and rear for the motor screws: half width, reach, half width at its foot. Passes the round hole r 27.3 of the ledges
RESISTOR = (-31.9, 8.0)                 # spare 2.5 hole for a brake resistor on the lower face. Not used today: the brake on the board is enough by calculation, not proven yet

MP_BORE = 19.2                          # hole of the Motor Plate round the turning disc (r 18.5)
HUB = dict(boss=(7.47, 69.9), flange=17.0, shoulder=(8.2, 74.3), stem=5.9825, bore=3.0)   # radii and heights. Boss 14.94 +/-0.02 in the 15.0 recess of the motor, stem 12 -0.02/-0.05 in the bore of the gear, glued
HUB_CLOCK = 7.5 - (DISC_A[0] + 7.5) % 15                # turn of the hub against the pinion, so that its screws stand under tooth gaps (one every 15 degrees)

# ================================================================ springs, one pair per jaw on one axis
SPR_FIX_X = -END_IN + 0.1               # face of the fixed Spring Plug, on the inside of the end wall
NOSE_END = 7.0                          # solid end of the nose
NOSE = dict(x=(8.0, 36.0), y=(-0.2, 14.9), z=(83.4, 97.4), step=(14.3, 84.9), side=87.3, end=(1.5, 2.0))     # printed nose on the jaw. end = edge of the end face that one sees: 45 degrees off the bed, then round. Its lower face is at step[1] for x < step[0] (pinion)
NOSE_SCREW = (32.5, (87.7, 94.1))       # x and z of the two M3 from the back of the neck
SPR_MOV_X = NOSE["x"][1] - NOSE_END - 0.1                # 28.9 face of the moving Spring Plug
SPR_L = SPR_MOV_X - SPR_FIX_X           # 104.3 between the two plugs, closed
# Spring Plug: outer coil on three valleys from its face, then the inner coil on three smaller valleys
PLUG = dict(p1=1.55, r1=5.15, h1=0.7, l1=5.1, p2=1.25, r2=3.1, h2=0.5, l2=4.2, turns=3)
SPR = dict(K44=dict(od=12.7, d=1.1938, fi=1.19 * 4.44822, active=57.0), K17=dict(od=7.95, d=0.889, fi=0.96 * 4.44822, active=78.0))      # active = close wound length of the free coils
# opening of the RIGHT end wall for the jaw, 0.8 clear all round
WINDOW = dict(y=(-1.0, 23.85), z=(82.6, LIP_Z), low=(-1.0, 23.85, 82.6), y_above=-14.4)       # below the deck y -1 to 23.85; above the deck from -14.4

# ================================================================ deck: 1.5 aluminium, slides in from the side, a spring tongue at each end clicks into a notch of the closed end wall and holds it in all directions
DECK_X = 77.7
DECK_CLICK = dict(x=76.7, y=-13.8, r=1.2, arm=32.0, t=2.0, slit=1.5)  # round bump on the tongue, right end rear and left end front: it stands out to 15.0. Notch in the closed end walls: circle r 1.5 round the same point, z of the deck + 0.1

# ================================================================ stops (rubber)
STOP_CLOSED_X = JAW_X[0] - 0.80         # -71.20: face of the rubber on the LEFT end wall, meets the end of the jaw plate at opening -1.6. What counts is this distance. The rubber fills the rest up to the thicker wall (END_PAD) and 0.1 of glue: 2.0 thick, 10 full layers. The pads must meet first, in 99 of 100 hands they do when the shells have the right length (bom/fit/rail.md)
STOP_OPEN_X = RACK_X + RACK_L / 2 + STROKE / 2 + 0.3      # 74.74: face of the rubber on the RIGHT end wall, meets the end of the rack at opening 140.6
STOP_CLOSED = dict(y=(16.2, 19.6), z=(87.0, 99.0))         # size of the rubber blocks
STOP_OPEN = dict(y=(12.4, 22.4), z=(74.4, 79.0), x1=76.3)  # it lies in a pocket low in the end wall, close to the solid floor: higher up the wall bends and gets twice the stress


def jaw_x(o):
    """x of the right jaw group at opening o (left: minus this)"""
    return o / 2


def motor_deg(o):
    """turn of the motor from closed, degrees. 334.2 for 140 mm"""
    return math.degrees(o / 2 / RP)


def opening(deg):
    return 2 * RP * math.radians(deg)


def spring_len(o):
    return SPR_L + o / 2
