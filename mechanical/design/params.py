"""Single source of truth for the gripper geometry. Lengths in mm, angles in degrees.

Frame: origin at the centre of the robot flange face, +Z toward the fingertips,
X = opening direction, Y = depth (+Y = front, camera side; -Y = back, electronics side).
The right finger is on +X. Every other script (Fusion build, clearance check, sizing,
simulation, firmware constants) imports this file, so change numbers here only.
"""
import math

# ---- stroke and linkage -------------------------------------------------
STROKE = 140.0          # pad to pad, fully open
R = 84.0                # link length, pin to pin
T_PAD = 23.0            # pad plane to driver tip pin
M, Z_T = 2.0, 26        # gear module, full-circle tooth count of the sector
PA = 20.0               # pressure angle
RP = M * Z_T / 2        # sector pitch radius
RACK_PITCH_X = 16.0     # rack pitch line from the screw axis
AI = RACK_PITCH_X + RP  # driver pivot x
D_OFF = 23.0            # driver to follower pin distance

TH_C = math.degrees(math.asin((T_PAD - AI) / R))               # link angle closed, from +Z, + = open
TH_O = math.degrees(math.asin((STROKE / 2 + T_PAD - AI) / R))  # link angle open
TH_M = (TH_C + TH_O) / 2
TRAVEL = RP * math.radians(TH_O - TH_C)                        # rack travel over the full stroke
OFF = (D_OFF * math.cos(math.radians(TH_M)), -D_OFF * math.sin(math.radians(TH_M)))

# ---- bought parts (maker drawings) --------------------------------------
BRG = dict(d=5.0, D=16.0, B=5.0)            # 625-2Z, inner-ring shoulder 7.4 to 8.3 mm (SKF)
BRG_S = dict(d=8.0, D=22.0, B=7.0)          # 608-2Z, inner-ring shoulder 10 to 12 mm (SKF)
MOTOR = dict(face=42.3, pcd=31.0, boss_d=22.0, boss_h=2.0, shaft_d=5.0, shaft_l=23.0, len_max=48.0, tap=4.5)
COUPLER = dict(D=19.0, L=25.0)              # Adafruit 1176 is 18 x 25, common D19L25 is 19 x 25
SCREW = dict(d=8.0, lead=2.0, d2=7.0)       # Tr8x2, single start
NUT = dict(fl_d=22.0, fl_t=3.5, body_d=10.2, long=10.0, short=1.5, pcd=16.0, hole=3.5)
COLLAR = dict(d=8.0, D=16.0, B=8.0)         # McMaster 6056N16, M4 set screw
MAGNET = dict(d=6.0, h=2.5)                 # Radial Magnets 8995, diametric

# ---- print fits (coupon-checked by the builder) --------------------------
FIT = dict(brg625=16.10, brg608=22.10, m3_insert=4.0, m5_insert=6.4, m3_clear=3.5, m5_clear=5.5, m5_joint=5.2,
           m6_clear=6.6, m3_tap=2.7, m2_tap=1.7, slide=0.4, backlash=0.20)

# ---- stack along the tool axis -----------------------------------------
Z_PLATE_TOP = 10.0
Z_MOTOR_FACE = 60.0
T_MPLATE = 6.0
Z_MPLATE_TOP = Z_MOTOR_FACE + T_MPLATE
Z_SHAFT_END = Z_MOTOR_FACE + MOTOR['shaft_l']
Z_COUP0 = Z_SHAFT_END - COUPLER['L'] / 2
Z_COUP1 = Z_COUP0 + COUPLER['L']
Z_SCREW0 = Z_SHAFT_END + 0.5
RACK_HALF = TRAVEL / 2 + 6.0                                   # half length of the toothed zone
ZP = round(Z_MPLATE_TOP + 1.0 + RACK_HALF + TRAVEL / 2, 1)     # driver pivot height
# nut and rack block, rack at its lowest (closed)
NUT_BOT_LO = Z_COUP1 + 1.0
NUT_FL_LO = NUT_BOT_LO + NUT['long']                           # ledge the flange sits on
RACK_BOT_LO = Z_MPLATE_TOP + 1.0
RACK_TOP_LO = NUT_FL_LO + NUT['fl_t'] + 3.5                    # 3.5 clears the M3 heads
RACK_TOP_HI = RACK_TOP_LO + TRAVEL
Z_STOP = RACK_TOP_HI + 0.6                                     # rack head height when the open stop is hit
# screw bearing group
Z_WHEEL0 = Z_STOP + 1.0
Z_COLLAR0 = Z_WHEEL0 + 0.3
Z_COLLAR1 = Z_COLLAR0 + COLLAR['B']
SPACER_T = 1.0
Z_BRG0 = Z_COLLAR1 + SPACER_T
Z_BRG1 = Z_BRG0 + BRG_S['B']
RET_T = 3.5                                                    # plate screwed under the bearing cap, also the open hard stop
Z_RET0 = Z_BRG0 - RET_T
PILLAR_H = Z_RET0 - Z_STOP                                     # rack pillars that touch the plate at the open stop
PILLAR_X = (13.7, 17.0)
PILLAR_Y = 6.3
RET_SCREW = (13.8, 9.8)                                        # 4 x M3 x 8 up into the cap
Z_WHEEL1 = Z_RET0 - 0.6
WHEEL_D = 26.0
Z_HUB0 = Z_BRG1 + SPACER_T
HUB_THREAD, HUB_FLOOR = 6.0, 2.0
Z_SCREW1 = Z_HUB0 + HUB_THREAD
Z_MAG1 = Z_SCREW1 + HUB_FLOOR + MAGNET['h']
MAG_GAP = 1.3
CHIP_H = 1.46                                                  # AS5600 package above its board
Z_ENC0 = Z_MAG1 + MAG_GAP + CHIP_H                             # lower face of the encoder board
Z_ENC1 = Z_ENC0 + 1.6
Z_CASE_TOP = round(Z_ENC1 - 0.3, 1)
Z_PALM = Z_CASE_TOP + 3.1                                      # top of the palm cover
Z_PAD_TOP = Z_CASE_TOP - 3.0                                    # cheeks stop here, the palm cover fills the rest
Z_COL_BOLT = Z_BRG1 + 5.0                                      # two M5 bolts that carry the screw thrust
X_COL_BOLT = 12.5

# ---- widths (Y) and joints ----------------------------------------------
W = 26.0                # link, rack and bearing-cap width
EYE = BRG['D'] / 2 + 2.9
BEAM = EYE - 1.9        # half width of a link between the eyes
Y_JOINT = 19.5          # bolt head and nut seats of every M5 x 45 joint
T_CHEEK_K = 6.0         # knuckle cheek, from W/2 + 0.5 to Y_JOINT
BOSS_TIP = 8.0          # only this ring touches the bearing inner ring
BOSS_D = 16.0
CASE_IN, CASE_OUT = 22.5, 26.5
CASE_X = 37.5           # half width of the lower body
WALL = 3.0

# ---- knuckle and finger seat --------------------------------------------
WEB_TOP = 19.0          # finger seat above the driver tip pin
M5_X = 13.86            # finger screw behind the pad plane (same as common two-finger fingertips)
KEY_X, KEY_W, KEY_H = 30.0, 6.0, 2.0   # cross key that stops the finger turning
FINGER_L = 62.0         # hard finger length above its seat
FINGER_W = 27.0

# ---- electronics box (PCB frame: x = -X_gripper + 35, y = Z - 13.5) -------
PCB = dict(L=70.0, H=50.0, T=1.6, z0=13.5, hole_x=66.0, hole_y=46.4, stand=3.5, tall=20.0)
BOX_X = 37.5
BOX_Z = (11.0, 66.0)
BOX_Y_IN = -CASE_OUT - 26.0
Y_PCB_TOP = BOX_Y_IN + PCB['stand'] + PCB['T']


def pins(th):
    """driver and follower pins of the right finger: base_d, base_f, tip_d, tip_f (x, z)"""
    s, c = math.sin(math.radians(th)), math.cos(math.radians(th))
    A = (AI, ZP)
    B = (AI + OFF[0], ZP + OFF[1])
    return A, B, (A[0] + R * s, A[1] + R * c), (B[0] + R * s, B[1] + R * c)


def opening(th):
    """pad to pad distance"""
    return 2 * (AI + R * math.sin(math.radians(th)) - T_PAD)


def theta(open_mm):
    return math.degrees(math.asin((open_mm / 2 + T_PAD - AI) / R))


def rack_z(th):
    """rack lift above fully closed"""
    return RP * math.radians(th - TH_C)


def seat_z(th):
    """height of the finger seat above the robot flange"""
    return ZP + R * math.cos(math.radians(th)) + WEB_TOP


if __name__ == '__main__':
    for k, v in sorted(globals().items()):
        if k[0].isupper() and not callable(v):
            print(f'{k:12s}', round(v, 3) if isinstance(v, float) else v)
    print('tip height closed', round(seat_z(TH_C) + FINGER_L, 1), 'open', round(seat_z(TH_O) + FINGER_L, 1),
          'lowest mid-travel max', round(ZP + R + WEB_TOP + FINGER_L, 1))
    print('screw length', round(Z_SCREW1 - Z_SCREW0, 1), 'turns', round(TRAVEL / SCREW['lead'], 2))
