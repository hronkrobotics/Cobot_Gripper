"""OLGA Iris: every number of the drive and the arms. Outline of body and crown: params_body.py. Pure Python (math only), Fusion reads it too.
World frame, mm: robot flange face z = 0, +Z to the fingertips, +Y front, -Y rear (robot cable).
Three equal arms turn on three pivots. A steel gear on the motor turns three printed toothed sectors, all arms move together, one motor.
Arm frame: the pivot is the Z axis, the finger stands at x = +45, heights are world heights. Opening turns an arm counter-clockwise seen from above."""
import math

# ================================================================ the three arms
R = 45.0                                # the pivots stand on this circle
PIVOTS = (90.0, 210.0, 330.0)           # their directions, one in front
L = 45.0                                # pivot to finger: equal to R, so the fingers meet exactly in the middle
M, ZP, ZS = 1.5, 18, 42                 # module, teeth of the pinion, teeth of a full gear the sector is cut from
RP, RS = M * ZP / 2, M * ZS / 2         # 13.5 and 31.5, together 45
RATIO = ZS / ZP                         # 2.333 turns of the motor for one turn of an arm
FINGER_R = 8.5                          # outside of the soft finger
OPEN_MAX = 150.0                        # largest round part that fits between the fingers
PHI0 = 2 * math.degrees(math.asin(FINGER_R / math.cos(math.radians(30)) / (2 * L)))      # 12.52: arm angle when the three fingers touch each other


def phi(o):
    """arm angle at opening o (diameter of a round part between the three fingers), degrees. 0 = arm points to the middle"""
    return 2 * math.degrees(math.asin((o / 2 + FINGER_R) / (2 * L)))


def opening(ph):
    return 2 * (2 * L * math.sin(math.radians(ph) / 2) - FINGER_R)


CLOSED = opening(PHI0)                  # 2.63: nothing thinner can be held
PHI1 = phi(OPEN_MAX)                    # 136.2


def motor_deg(o):
    """turn of the motor from closed, degrees. 288.5 for 150 mm, less than one turn"""
    return RATIO * (phi(o) - PHI0)


# ================================================================ along Z. Robot plate, board and motor stand as in OLGA Rail, the motor goes in last and from below
M_REAR, M_RING, M_DISC = 26.3, 70.5, 71.5                # motor: rear cover, fixed ring face, turning face
MP_T = 3.0
MP_TOP = M_RING + MP_T                  # 73.5 the Motor Plate lies against the underside of the body's top plate here
SEAM = MP_TOP + 4.5                     # 78.0 body below, crown above
PIN_Z = (78.3, 93.3)                    # pinion, 15 wide
SEC_Z = (SEAM + 0.6, SEAM + 15.6)       # 78.6 to 93.6 sectors, 15 wide, 14.7 of it on the pinion
TOP_BRG = (SEC_Z[1], SEC_Z[1] + 7.0)    # 93.6 to 100.6 upper bearing 6805, 25 x 37 x 7
CROWN_Z = TOP_BRG[1] + 3.1              # 103.7 top of the crown, flat
ARM_Z = (CROWN_Z + 1.0, CROWN_Z + 18.0)                  # 104.7 to 121.7 arms, 17 high
SPR_TOP = SEC_Z[0] + 3.4                # 82.0 the spring stands 3.4 deep in the sector
LOW_BRG = (SPR_TOP - 24.8, SPR_TOP - 19.8)               # 57.2 to 62.2 lower bearing 6802, 15 x 24 x 5. The spring stands on it, 19.8 are enough for the longest one
LEDGE = LOW_BRG[0] - 1.4                # 55.8 the wave washer lies on this ledge, 1.25 to 1.9 high when it works. It must be one that is much higher when free: Smalley SSB-0095, 3.56 free, presses with 57 to 82 N here. McMaster 9714K17, 1.70 free, is loose in every fourth hand
SLEEVE_Z = ARM_Z[1] - 70.6              # 51.1 lower end of the sector, with the countersunk M6 that holds the steel core
PIVOT_Z = SLEEVE_Z + 5.3                # 56.4 lower end of the steel core of the pivot, 60 long
TIP_Z = ARM_Z[1] + 48.4                 # 170.1 end of the soft fingers

# ================================================================ arm: five arcs that run into each other without a corner
HUB_R = 18.0                            # round end at the pivot
TIP_R = 8.1                             # round end at the finger, on the side where the neighbours come close: 0.8 of air when the fingers touch
END_R, END_A = 13.0, -50.0              # bigger round behind the finger, it touches the small one from inside at this angle: 5.6 to 11 of plastic where the grip pushes
BOW_R, HOLLOW_R = 60.0, 18.0            # outer bow, inner hollow
ARM_EDGE = (1.6, 0.8)                   # 45 degree edge: top, underside


def _meet(c1, d1, c2, d2):
    """point at distance d1 from c1 and d2 from c2, to the right of the way from c1 to c2"""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    a = (d1 * d1 - d2 * d2 + d * d) / (2 * d)
    h = -math.sqrt(d1 * d1 - a * a)
    return c1[0] + (a * dx - h * dy) / d, c1[1] + (a * dy + h * dx) / d


def blade(d=0.0):
    """outline of an arm, moved in by d, counter-clockwise, arm frame"""
    H, T = (0.0, 0.0), (L, 0.0)
    a = math.radians(END_A)
    E = (T[0] - (END_R - TIP_R) * math.cos(a), T[1] - (END_R - TIP_R) * math.sin(a))
    O = _meet(H, BOW_R - HUB_R, E, BOW_R - END_R)
    N = _meet(H, HOLLOW_R + HUB_R, T, HOLLOW_R + TIP_R)
    an = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0])
    on = lambda c, r, t: (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
    hr, tr, er, br, nr = HUB_R - d, TIP_R - d, END_R - d, BOW_R - d, HOLLOW_R + d
    t = [(N, nr, an(N, H), an(N, T), -1), (T, tr, an(T, N), a, 1), (E, er, a, an(O, E), 1), (O, br, an(O, E), an(O, H), 1), (H, hr, an(O, H), an(H, N), 1)]
    loop = [('M', on(N, nr, t[0][2]))]
    for c, r, t0, t1, s in t:
        w = (t1 - t0) % (2 * math.pi) if s > 0 else -((t0 - t1) % (2 * math.pi))
        loop.append(('A', on(c, r, t0 + w / 2), on(c, r, t0 + w)))
    return loop


NECK = (14.6, 12.455)                   # round neck of the arm: through the lip of the crown, and through the upper bearing (25.0 inside). 0.09 of air, the M6 clamps it: tolerances/iris_fits.md
NECK_END = SEC_Z[1] + 0.1               # 93.7: the inner ring carries the clamping force, not the neck
KEY = dict(w=5.0, h=2.1, r=(6.6, 12.0), a=(0, 90, 180), play=0.1)         # T of three ribs under the neck, in grooves of the sector: they turn the arm, and it goes in only one way

# ================================================================ steel cores: six equal hexagon standoffs, one in every pivot, one in every finger
CORE = dict(af=10.0, l=60.0, play=0.1, gap=0.4)          # M6 thread at both ends. gap = air at the ends, so that the screws clamp the plastic and not only the steel
M6 = dict(d=6.6, head=12.6, sink=0.1)   # countersunk M6 x 12, nine equal ones
# finger: the core is glued into a hexagon socket, because air there costs most of the strength (dev/simulation/fea/olga/results/iris.md). A soft sleeve is pushed over it
CORE_Z = ARM_Z[0] + 3.4                 # 108.1 floor of the socket
CORE_TURN = 54.0                        # a flat of the core pushes at both ends of the travel. With 24 a corner did, and the printed arm got 1.2 times as much stress wide open
SLEEVE = dict(tight=0.4, top=2.0, edge=2.5)

# ================================================================ sector, arm frame
THIN = 0.30                             # play of the printed teeth along the pitch circle. The springs push every arm to the same side, so nothing rattles. Less than this and one of the three sectors can bind: bearings, seats and motor never stand exactly in the middle
ROOT = 0.46                             # round of the tooth root, times the module. Nearly as big as fits: a printed tooth breaks at its root
STEP = 360.0 / ZS
SEC_FIRST = -PHI0 + STEP                # middle of the first tooth space, -3.95. When the fingers touch, the second space holds a tooth of the pinion
SEC_SPACES = 17                         # the last one at -141.1
SEC_LAST = SEC_FIRST - (SEC_SPACES - 1) * STEP
SEC_HUB = 15.6
SHAFT = (8.4, 7.47, 7.40)               # lower sleeve of the sector: inside the spring, in the lower bearing (15.0 inside, 0.06 of air), and below the bearing: thinner there, so that the sleeve finds its way through the seal and the inner ring
GROOVE = (14.7, 22.7)                   # V ring in the top face, so that only the inner ring of the bearing touches the sector. Both sides 45 degrees: this face lies on the bed
ZERO = dict(phi=14.0, d=3.2, r=22.0)     # build: a 3 mm pin from below, through the top plate of the body, holds a sector at this arm angle after its spring is wound. The hole then looks at the middle

# ================================================================ spring, one on every pivot, right-hand wound: opening winds it up
# Acxess Spring PT076-970-8200-MW-RH-0750-N-IN, music wire: outside 24.64 +/-0.51, wire 1.93, 8.2 coils, legs 19.05 +/-1 from the middle, 3.88 N mm per degree +/-10 %, most 250 degrees
SPRING = dict(od=24.64, d=1.93, coils=8.2, leg=19.05, rate=3.88, preload=80.0, most=250.0)      # 80: waiting fully open needs no more torque than the motor can hold for good, and the wire stays well inside its limit
SPR_ROOM = 13.0                         # bore of the body round the spring, the shop asks for 25.6 at least
LEG_W, LEG_REACH = 2.5, 20.8            # slots for the legs: width, length from the coil
LEG_LOW = -66.0                         # where the lower leg leaves the coil, seen from the pivot, 0 = outward. From there it runs clockwise to the side


def _leg(a, way):
    """point where a leg leaves the coil and the direction it runs to. way +1 counter-clockwise, -1 clockwise"""
    r = (SPRING['od'] - SPRING['d']) / 2
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a))), a + 90 * way


def leg_low():
    """lower leg in a frame at the pivot whose x axis looks outward"""
    return _leg(LEG_LOW, -1)


def leg_up():
    """upper leg in the arm frame"""
    return _leg(LEG_LOW + 360 * SPRING['coils'] + SPRING['preload'] - 180 - PHI0, 1)

# ================================================================ motor side
MOTOR_R, MOTOR_ROOM = 26.5, 29.3        # body of the motor, bore of the room it goes up through
PLUG_DIR = 130.0                        # the motor plug points to the front left, straight above its socket on the board
MOTOR_TURN = PLUG_DIR + 90.0
RING_A = tuple(MOTOR_TURN + a for a in (15, 135, 255))        # three M2.5 on radius 23.75, Motor Plate to motor
DISC_A = tuple(MOTOR_TURN + a for a in (75, 195, 315))        # three M2.5 on radius 13.5, hub to motor disc
RING_R, DISC_R = 23.75, 13.5
MP_BORE, MP_R = 19.2, 27.4              # Motor Plate: bore, outside. It passes the ledges of the foot
MP_EARS = ((30.0, 30.0), (30.0, 150.0), (30.0, 231.0), (30.0, 309.0))                  # four M3 x 6 from below into inserts of the body: radius, direction. Beside the motor, and all of them pass through the foot
MP_EAR_R = 3.4
MP_MARK = (28.6, PLUG_DIR, 1.6)         # half round notch in the edge of the plate: the motor plug goes to this side. Radius, direction, size


def motor_plate_outline(d=0.0):
    """outline of the Motor Plate, d bigger"""
    from shapes2d import hull
    c = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    return hull([(0, 0, MP_R + d)] + [(*c(r, a), MP_EAR_R + d) for r, a in MP_EARS])


def zero_holes():
    """places of the 3 mm pins in the world, one for each sector"""
    return [((R - ZERO['r']) * math.cos(math.radians(p)), (R - ZERO['r']) * math.sin(math.radians(p))) for p in PIVOTS]


HUB_Z = (M_DISC, 73.7, 88.0)            # the hub of OLGA Rail, 4 mm longer: the pinion stands higher here
HUB = dict(boss=(7.47, 69.9), flange=17.0, shoulder=(8.2, 78.3), stem=5.9825, bore=3.0)
HUB_CLOCK = -DISC_A[0] % 20             # 5: turn of the hub against the pinion. Its screws then stand under tooth gaps, there is one every 20 degrees

if __name__ == '__main__':
    print('closed %.2f mm at %.2f deg, open %.1f mm at %.2f deg, motor %.1f deg' % (CLOSED, PHI0, OPEN_MAX, PHI1, motor_deg(OPEN_MAX)))
    for o in (4, 20, 40, 60, 80, 100, 120, 150):
        print('   %5.0f mm: arm %6.2f, motor %6.1f deg' % (o, phi(o), motor_deg(o)))
    print('sector from %.2f to %.2f' % (SEC_LAST, SEC_FIRST))
