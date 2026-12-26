"""OLGA Link, owner DRIVE: all sizes and the kinematics of the drive. Pure Python (math only). Body-only sizes: params_body.py (owner BODY).
World frame, closed hand: robot flange face z = 0, +Z to the fingertips, X opening, +Y front (cam side), -Y rear (motor, robot cable).

One flat cam disc sits on the motor (axis along Y). It has two spiral grooves. A small ball bearing on a short steel lever of each inner arm runs in one
groove. Turning the disc by phi(o) opens both arms to the opening o, mirrored, because each groove is calculated for its own side.
Opening o in mm between the pads:  0 to 140 = work.  -2.5 to 0 = reserve for soft or worn pads.  140 + d = parked: arms stay at 140, the disc turns d degrees more (d up to PARK).
Numbers found with camsearch.py, checked with calc.py."""
import math

rad, deg = math.radians, math.degrees
STROKE = 140.0

# ---- depth planes (y)
YM = 12.4                               # turning face of the motor; fixed ring at YM - 1, rear cover at YM - 45.2
YR = YM - 1.0                           # rear face of the motor plate
MP_T = 3.0                              # motor plate 6061
CAM_Y = (15.6, 22.2)                    # cam disc (the boss reaches back to YM)
GROOVE_Y = 17.5                         # floor of the grooves
ROLL_Y = 20.2                           # middle of the roller, 0.7 above the floor, level with the front face
LEV_Y = (23.2, 27.2)                    # lever plate, 7075-T6, 4 thick
COVER_Y = (27.3, 28.7)                  # printed cover over it, flush with the arm
CHEEK_F, CHEEK_B = 29.5, -29.5          # inside faces of the two cheeks of the body
BRG_F, BRG_B = 32.1, -32.1              # centres of the 688 bearings in the cheeks
COLLAR = 0.7                            # the arms stand this much toward each inner ring. Drawn it just touches, whole layers and thin bearings leave about 0.4 of end play (tolerances/link_arms.md): a bearing must never be pressed from both sides
ARM_F, ARM_B = 28.7, -28.7              # outside faces of the arms at the base
TIP_Y = 20.9                            # outside faces of the arms at the tip
TIP_IN = 14.3                           # inside faces of the arms at the tip
KN_Y = 13.5                             # half depth of the knuckle
KN_BED = 12.9                           # its flat side that lies on the bed, a shim 0.5 goes there. 13.5 + 12.9 = 26.4 = 132 full layers, 26.5 prints 26.6

# ---- robot plate, board, motor (z)
RP_T = 8.0
MZ = 58.8                               # motor axis

# ---- arms
R = 78.0                                # link length
A = (26.7, 81.7)                        # inner pivot, the driven arm
OFF = (20.0, -3.2)                      # outer pivot minus inner pivot
B = (A[0] + OFF[0], A[1] + OFF[1])
T_PAD = 10.4                            # pad plane to the inner tip pin
H_SEAT = 10.8                           # tip pins to the finger seat
EYE, EYE_IN = 9.0, 8.4                  # radius of the eyes; the tip eye of the inner arm is smaller, so two worn pads can come 2.5 mm closer
SEAT_X0 = 2.0                           # the knuckles start here, not at 0.4: room for the over-travel
KN_NUT = dict(x=13.86, z=-2.2, deep=5.2, w=8.2, bump=.18, screw=5.6, steps=((1.5, 6.05), (2.9, 5.5)))
#        slot for the steel flange nut M5 of the finger (DIN 6923: 5 high, 8 across flats, flange 11.8), open to the front. 2.2 of plastic lie between nut and finger. Width for the hexagon with two small ribs behind it,
#        hole of the screw, half width of the slot round the flange down to 1.5 and 2.9 below its top
LEV_R, LEV_G = 26.85, 7.1               # roller lever: length, lean (0 = straight down when the arm is upright, + leans to +x at the roller)
ROLL_R, GROOVE_W = 6.5, 13.1            # 695 bearing as roller. Order 13.10 +0.05/0 before anodising. Both walls grow 0.025, so the finished groove is 13.05 to 13.10
TRIAL_W = 13.3                          # groove of the printed trial cam: printed grooves come out narrow
RIM = 1.9                               # wall outside the grooves


def theta(o):
    """angle of the arms from upright, degrees, + = open"""
    return deg(math.asin((min(o, STROKE) / 2 + T_PAD - A[0]) / R))


TH_C, TH_O = theta(0.0), theta(STROKE)


def dirs(th):
    """across and along a right arm, unit vectors (x, z)"""
    c, s = math.cos(rad(th)), math.sin(rad(th))
    return (c, -s), (s, c)


def pt(th, lat, s, o=A):
    """world (x, z) of a point of a right arm: lat across, s along, o = its pivot"""
    u, v = dirs(th)
    return (o[0] + lat * u[0] + s * v[0], o[1] + lat * u[1] + s * v[1])


def perp(th):
    """distance of the two arms, square to them"""
    return OFF[0] * math.cos(rad(th)) - OFF[1] * math.sin(rad(th))


def shift(th):
    """how far the outer arm is pushed along the link against the inner arm"""
    return OFF[0] * math.sin(rad(th)) + OFF[1] * math.cos(rad(th))


def tip_pin(o):
    return pt(theta(o), 0, R)


def seat_z(o):
    return tip_pin(o)[1] + H_SEAT


SEAT_Z = seat_z(0)
TIP_Z = SEAT_Z + 62.0


def roller(th):
    a = rad(th - LEV_G)
    return (A[0] - LEV_R * math.sin(a), A[1] - LEV_R * math.cos(a))


# ---- spring cartridge between the arms, McMaster 9657K517. Its two flat ends roll on round seats of the arms
SPR = dict(od=24.77, wire=2.44, free=101.6, k=2.802, fmax=182.0, step_len=70.2, g=33.7)
FLANGE = 3.0                            # flange of the spring post and of the spring tube, between spring and seat. 2.2 was too thin: the seats touch it only in a line
CAPS = 2 * FLANGE
SPR_IN = (10.1, 62.6)                   # seat on the inner arm: across, along the link. The knuckle swings 0.8 above this shelf
SPR_OUT = (-7.6, 3.9)                   # seat on the outer arm, between its two pivot pins
CROWN, CROWN_IN, CROWN_OUT = 30.0, 7.0, -7.6   # both seats are round about the Y axis (radius, x of the highest line), the flat flanges of post and tube roll on them.
#                                         On the inner arm the line sits between the walls (3.1 from the middle of the spring), not in front of them: less peeling of the layers


def spring_line(th):
    """vector from the seat on the outer arm to the seat on the inner arm in the frame of the arms, and its length"""
    a, b = SPR_IN[0] - perp(th) - SPR_OUT[0], SPR_IN[1] - SPR_OUT[1] - shift(th)
    return a, b, math.hypot(a, b)


def spring_len(th):
    return spring_line(th)[2] - CAPS


def spring_force(th):
    return SPR['k'] * (SPR['free'] - spring_len(th))


def spring_pad(o):
    """push of the spring at the pad, closing, N"""
    th, e = theta(o), 1e-3
    dl = (spring_line(th + e)[2] - spring_line(th - e)[2]) / rad(2 * e)
    return -spring_force(th) * dl / (R * math.cos(rad(th)))


# ---- cam law: written backwards from the parking place
T_LONG, T_MIN = 1.5, 2.43               # N m the motor can hold for ever, and for a minute
EFF = 0.93                              # rollers, pivots, motor bearing (assumed)
F_AIM, OPEN_MARGIN = 76.0, 0.909        # grip wanted with T_LONG; T_LONG x EFF against the spring when it opens
OVER, OVER_USE = 4.0, 2.5               # groove beyond closed, mm of opening; what may be used of it
PARK, END, RAMP = 5.0, 9.3, 43.9        # degrees: constant radius to use, groove behind it (0.3 mm play + rubber strip), soft ramp before it
RUBBER = 1.6                            # rubber strip in both ends of the grooves, the stops if the motor ever runs too far
N = 600
_DO = (STROKE + OVER) / (N - 1)


def _tables():
    q = []
    for i in range(N):
        fs = spring_pad(-OVER + _DO * i)
        a, b = max(F_AIM - fs, 1.0), OPEN_MARGIN * fs
        q.append((a ** 14 + b ** 14) ** (1 / 14) / (T_LONG * 1000 * EFF))      # rad per mm of opening. 2 F dx = T dphi, dx = do / 2
    s = [0.0]
    for i in range(N - 1, 0, -1):
        s.append(s[-1] + (q[i] + q[i - 1]) / 2 * _DO)
    return q, s[::-1]                                                          # s: angle from here to 140 without the ramp


_Q, _S = _tables()


def _at(tab, o):
    t = min(max((o + OVER) / _DO, 0.0), N - 1.0)
    i = min(int(t), N - 2)
    return tab[i] + (t - i) * (tab[i + 1] - tab[i])


def _psi(o):
    """rad from the opening o to the parking place"""
    g, d = _at(_S, o), rad(RAMP)
    if g >= d / 2:
        return g + d / 2
    lo, hi = 0.0, 1.0
    for _ in range(50):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if d * t ** 4 * (2.5 - 3 * t + t * t) < g else (lo, t)
    return lo * d


PHI = deg(_psi(0.0))                    # closed to wide open


def phi(o):
    """turn of the cam in degrees, 0 = closed"""
    return PHI + (o - STROKE) if o > STROKE else PHI - deg(_psi(o))


def rate(o):
    """mm of opening per rad of the cam"""
    t = _psi(o) / rad(RAMP)
    return (1.0 if t >= 1 else t ** 3 * (10 - 15 * t + 6 * t * t)) / _at(_Q, o)


def opening(ph):
    """opening for a turn of the cam in degrees"""
    if ph >= PHI:
        return STROKE
    lo, hi = -OVER, STROKE
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if phi(m) < ph else (lo, m)
    return lo


def pad_force(o, T, eff=EFF):
    """grip at one pad, motor plus spring, both fingers touch"""
    return T * 1000 * eff / max(rate(o), 1e-6) + spring_pad(o)


PHI_MIN, PHI_MAX = phi(-OVER), PHI + PARK + END


def groove(side, n=91):
    """centre line of a groove in the frame of the cam (closed position), (x, z) from the motor axis. The cam turns by +phi (rot_y) when it opens"""
    out = []
    for i in range(n):
        f = PHI_MIN + (PHI_MAX - PHI_MIN) * i / (n - 1)
        x, z = roller(theta(opening(f)))
        x, z = side * x, z - MZ
        c, s = math.cos(rad(f)), math.sin(rad(f))
        out.append((x * c - z * s, x * s + z * c))       # inverse of rot_y(f)
    return out


CAM_R = 44.7

# ---- screws and small places (x, z)
LEV_X, LEV_S = -0.9, (27.0, 39.5, 52.0)  # three M4 of the lever plate in the frame of the arm: across, along
SLEEVE_AF, PIN_D, TIP_D = 7.35, 8.15, 13.2   # holes that print lying down come out small: sleeve pockets, pins 8 in the arms, seats of the 695 bearings
LEV_END, COVER_END = 58.0, 58.6         # upper ends of the lever plate and of its cover, along the link
COVER_SCREW = 13.0                      # M2.5 of the cover, along the link
WEB_IN, WEB_OUT = -4.0, 6.6             # inside of the backs of inner and outer arm
FACE_IN, FACE_OUT = 7.0, -7.2           # the edges of the two arms that look at each other
RESISTOR = (-29.7, 43.0)                # spare M3 thread in the left ear of the motor plate, for a brake resistor if the brake of the board is not enough
LUGS = [(40.2, 46.0), (-40.2, 46.0), (0.0, 96.5)]                               # motor plate to back shell, M3 x 8 countersunk
PLUG_DIR = -20.0                        # degrees from +x, the motor plug looks to the lower right
MOTOR_X = (math.sin(rad(PLUG_DIR)), 0.0, -math.cos(rad(PLUG_DIR)))              # x axis of the motor frame, puts the plug at PLUG_DIR
HUB_A = 54.0                            # three M2.5 countersunk in the floor of the grooves, turned until they are clear of the groove walls
RING_A = 118.0                          # ONE hole for the three motor screws: turn the cam and the hole comes to each of them


def motor_holes(r, angles):
    """(x, z) of holes in the motor face, angles in the frame of the motor"""
    x = MOTOR_X
    y = (x[2], 0.0, -x[0])                                                      # z cross x with z = +Y
    return [(r * (math.cos(rad(a)) * x[0] + math.sin(rad(a)) * y[0]), MZ + r * (math.cos(rad(a)) * x[2] + math.sin(rad(a)) * y[2])) for a in angles]


def round3(r, a):
    """(x, z) of three holes of the cam on radius r, first at angle a"""
    return [(r * math.cos(rad(a + 120 * k)), MZ + r * math.sin(rad(a + 120 * k))) for k in range(3)]


if __name__ == '__main__':
    print(f'arms {TH_C:.1f} to {TH_O:.1f} deg, seat {SEAT_Z:.1f}, tip {TIP_Z:.1f}, tip highest {A[1] + R + H_SEAT + 62:.1f}, pivots {A} {B}, cam turn {PHI:.1f}, with reserve and parking {PHI + PARK - phi(-OVER_USE):.1f}, whole groove {PHI_MAX - PHI_MIN:.1f}')
    for o in (-4, -2.5, 0, 35, 70, 105, 130, 134, 138, 140, 143):
        th = theta(o)
        r = roller(th)
        print(f'o {o:5.1f} th {th:6.1f} phi {phi(o):6.1f} rate {rate(o):5.1f} mm/rad roller {r[0]:6.2f},{r[1] - MZ:6.2f} perp {perp(th):5.2f} spring {spring_len(th):5.1f} mm {spring_force(th):5.0f} N, at the pad {spring_pad(o):5.1f} N, '
              f'grip 1.5 Nm {pad_force(o, 1.5):7.1f}, 2.43 Nm {pad_force(o, 2.43):7.1f}')
    a, b = groove(1, 200), groove(-1, 200)
    print('closest centre lines', round(min(math.dist(p, q) for p in a for q in b), 2), 'wall', round(min(math.dist(p, q) for p in a for q in b) - GROOVE_W, 2), 'rim', round(CAM_R - GROOVE_W / 2 - max(math.hypot(*q) for q in a + b), 2), 'smallest radius', round(min(math.hypot(*q) for q in a), 2))
