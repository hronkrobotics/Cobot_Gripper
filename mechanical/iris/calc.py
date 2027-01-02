"""OLGA Iris: force, springs, teeth, bearings, play, movement, screws, time, stops, power loss, heat. Everything is calculated, nothing was measured.
    python calc.py          the table
    python calc.py --json   also writes motion.json for firmware, simulation and website (format: ../MOTION_JSON.md)
Units mm, N, N m, MPa, degrees, seconds. "maker" = read on a maker page, "assumed" = our own guess, "FE" = finite elements (fem_arm.py, fem_tooth.py, fem_crown.py)."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit'), os.path.join(HERE, '../../electrical/olga_board/design')]
import params as P                                   # noqa: E402
import params_body as B                              # noqa: E402
import hand_calc as C                                # noqa: E402
import brake_sim as BR                               # noqa: E402  the brake on our board: Q1 with R11

pi, sqrt, rad, deg = math.pi, math.sqrt, math.radians, math.degrees
EFF = 0.95                                           # steel pinion on printed teeth with a little grease (assumed)
DRAG = 15.0                                          # N mm per arm, seals of its two bearings (assumed, 10 to 25)
BACK = C.AK45['backdrive']                           # 0.1 N m (maker)
OPS = (4, 40, 80, 120, 150)
PAD_Z = P.TIP_Z - 5                                  # grip force acts 5 below the tip
TOOTH_Z = (P.SEC_Z[0] + min(P.SEC_Z[1], P.PIN_Z[1])) / 2
UP, LOW = sum(P.TOP_BRG) / 2, sum(P.LOW_BRG) / 2
WIDTH = min(P.SEC_Z[1], P.PIN_Z[1]) - P.SEC_Z[0]
NEAR = dict(mm=6, rpm=30, Nm=1.2, max_Nm_open=1.5, homing_rpm=10)      # rule for the last millimetres before both stops. Opening needs more: there the motor pulls against all three springs
TOP_RPM, PLAN_RPM = 60, 48                           # speed limit that is set in the motor itself, for the case that a program is wrong. And what a program may plan with, so that the motor can follow
FREE = 10                                            # mm wider than the part, so far a program opens before it grips: what is left of the way limits the blow when the driver stops
POLES, LIMIT_A = 14, 1.4                             # pole pairs of the motor (its maker, firmware/ak45_can.cpp): the tool of the maker counts 60 rpm as 60 x 10 x 14. Phase current, second limit in the motor
# Finite elements, MPa and mm for 100 N at one finger, largest value outside the socket of the finger core (fem_arm.py at 4, 80 and 150 mm, fem_tooth.py). Limits of the family: 16 along the layers and 8 across them for short loads, 10 and 5 held
ARM = dict(along=(11.9, 12.3, 11.5), across=(5.2, 5.1, 5.3), tip=(.53, .48, .40))
TOOTH, TOOTH_TIP = 16.7, 23.1                        # MPa at the root for 100 N on one tooth alone: where a good gear puts it, and at the very tip
HOUSE = (.038, .043)                                 # mm at the upper and at the lower bearing seat for 100 N on each finger (crown 0.023 and body 0.015 under it, body alone)
TIP_K = 50                                           # N/mm of one fingertip when all three grip. FE of the whole hand with the steel core glued into the arm: 0.97 mm at 50 N on every finger (dev/simulation/fea/olga/results/iris.md). The arm alone has about 130
HOURS = ((2.6, 32), (40, 35), (80, 39), (120, 43), (150, 46))      # opening, N on a finger that crown and printed arm may hold for hours: 10 MPa along, 5 across the layers, with a fine mesh in the socket of the finger core (dev/simulation/fea/olga/results/iris.md). At 150 mm the arm would take 48, but the springs alone press 46, so the motor adds nothing there
# When the fingers hit something the whole hand gives way: arm, sector, crown, body and foot. Opening, N/mm at a fingertip (the stiffest finger, the same force on all three), MPa in the arm beside the steel core of the finger for 100 N on each finger, at 150 N (dev/simulation/fea/olga)
BLOW = ((2.6, 58, 26.7), (40, 60, 28.4), (80, 64, 27.7), (120, 72, 24.2), (150, 81, 21.5))
SHORT, HELD, YIELD = 16.0, 10.0, 40.0


def between(rows, o, i=1):
    """column i at the opening o, between the rows of a table that begin with an opening"""
    for p, q in zip(rows, rows[1:]):
        if o <= q[0]:
            return p[i] + (q[i] - p[i]) * max(0, o - p[0]) / (q[0] - p[0])
    return rows[-1][i]


hours = lambda o: between(HOURS, o)                  # N on a finger that crown and printed arm may hold for hours


def head(t):
    print('\n' + t)


def line(name, *text):
    print(f'  {name:28s} ' + ' '.join(str(t) for t in text))


# ================================================================ geometry and springs
lever = lambda o: P.L * math.cos(rad(P.phi(o) / 2))                      # from the pivot to the line on which the grip force acts
S = P.SPRING
spring_T = lambda o: S['rate'] * (S['preload'] + P.phi(o) - P.PHI0)      # N mm on one arm, closes the hand
F_spr = lambda o: (spring_T(o) - DRAG) / lever(o)


def pad(T, o):
    """force of each finger on a round part when all three touch, motor and springs together"""
    return (T * 1000 * EFF * P.RATIO / 3 + spring_T(o) - DRAG) / lever(o)


def inside(T, o):
    """force of each finger outward, against its spring (part held from inside)"""
    return max(0.0, (T * 1000 * EFF * P.RATIO / 3 - spring_T(o) - DRAG) / lever(o))


def alone(T, o):
    """force when one finger alone is stopped: it gets the whole motor and all three springs"""
    return (T * 1000 * EFF * P.RATIO + 3 * (spring_T(o) - DRAG)) / lever(o)


def tooth(T, o, one=True):
    """force along the pitch circle of one sector"""
    return T * 1000 * EFF / P.RP + 2 * spring_T(o) / P.RS if one else T * 1000 * EFF / P.RP / 3


def springs(out):
    head('SPRINGS, one on every pivot, Acxess PT076-970-8200-MW-RH-0750-N-IN')
    d, D = S['d'], S['od'] - S['d']
    c = D / d
    k = (4 * c * c - c - 1) / (4 * c * (c - 1))
    sig = lambda M: k * 32 * M / (pi * d ** 3)
    sut = 2211 / d ** .145                                               # music wire, textbook formula
    a, b = sig(spring_T(P.CLOSED)), sig(spring_T(150))
    amp, mean = (b - a) / 2, (b + a) / 2
    rev = amp / (1 - (mean / sut) ** 2)                                  # Gerber line
    half = .5 * sut / 2
    end6 = half / (1 - (half / sut) ** 2)                                # a million strokes, wire that is not shot peened
    line('torque on one arm', ' / '.join(f'{spring_T(o):.0f}' for o in OPS), 'N mm at', ' / '.join(str(o) for o in OPS), 'mm')
    line('finger force, no power', ' / '.join(f'{F_spr(o):.0f}' for o in OPS), 'N. What is held stays held')
    line('wound', f"{S['preload']:.0f} degrees closed, {S['preload'] + P.PHI1 - P.PHI0:.0f} open, {S['preload'] + P.PHI1 - P.PHI0 + B.OVER:.0f} at the stop, the shop allows {S['most']:.0f} +/-25")
    line('wire', f'{a:.0f} to {b:.0f} MPa, {b / sut:.2f} of its strength. Against the line for a million strokes: {rev / end6:.2f} (1.0 = just reached). Plan: new springs after 200,000 full strokes')
    line('spring tolerance', f'+/-10 %: {.9 * F_spr(80):.0f} to {1.1 * F_spr(80):.0f} N at 80 mm')
    out.update(spring_N=[F_spr(o) for o in OPS], wire=b, wire_use=b / sut, life6=rev / end6)


# ================================================================ force
def force(out):
    head('FORCE OF EACH FINGER on a round part, N, motor and springs together')
    print('  opening mm                   ' + ''.join(f'{o:8.0f}' for o in OPS))
    for T, n in ((1.05, 'for good'), (1.5, ''), (2.43, 'short')):
        print(f'  {T:4.2f} N m {n:20s}' + ''.join(f'{pad(T, o):8.0f}' for o in OPS))
        out[f'pad_{T}'] = [pad(T, o) for o in OPS]
    print('  no power                     ' + ''.join(f'{F_spr(o):8.1f}' for o in OPS))
    for T in (1.05, NEAR['max_Nm_open']):
        print(f'  from inside, {T:4.2f} N m         ' + ''.join(f'{inside(T, o):8.1f}' for o in OPS))
        out[f'in_{T}'] = [inside(T, o) for o in OPS]
    hold = [3 * spring_T(o) / P.RATIO / 1000 for o in OPS]
    print('  N m to stay open             ' + ''.join(f'{t:8.2f}' for t in hold) + '   (friction not counted)')
    print('  N m to pull open             ' + ''.join(f'{3 * (spring_T(o) + DRAG) / P.RATIO / 1000 / EFF + BACK:8.2f}' for o in OPS))
    small = [1.5 * (BACK * 1000 * P.RATIO / 3 + DRAG) / lever(o) + .1 * F_spr(o) for o in OPS]
    print('  smallest clean force         ' + ''.join(f'{f:8.1f}' for f in small) + '   (1.5 x friction + 10 % of the spring force that the motor carries)')
    out.update(open_torque=hold[-1], floor=small)


# ================================================================ strength
def strength(out):
    head('ONE FINGER ALONE is stopped, the other two stand free: it gets the whole motor and all three springs')
    f16 = 100 * min(SHORT / max(ARM['along']), SHORT / 2 / max(ARM['across']))
    f30 = 100 * .75 * YIELD / max(ARM['along'])
    print('  opening mm                   ' + ''.join(f'{o:8.0f}' for o in OPS))
    for T in (0.0, 1.05, 2.43):
        print(f'  {T:4.2f} N m, N at the finger    ' + ''.join(f'{alone(T, o):8.0f}' for o in OPS))
        print('          MPa in the arm       ' + ''.join(f'{alone(T, o) * max(ARM["along"]) / 100:8.0f}' for o in OPS))
        print('          MPa in the tooth     ' + ''.join(f'{tooth(T, o) * TOOTH / 100:8.0f}' for o in OPS))

    def most(o, mpa):
        arm = (100 * mpa / max(ARM['along']) * lever(o) - 3 * spring_T(o)) / (1000 * EFF * P.RATIO)
        tip = (100 * mpa / TOOTH - 2 * spring_T(o) / P.RS) * P.RP / 1000 / EFF
        return max(.3, min(2.43, arm, tip))
    out['one'] = lambda o: math.floor(20 * most(o, SHORT)) / 20
    out['limit'] = lambda o: math.floor(20 * most(o, .75 * YIELD)) / 20
    print('  N m until all three touch    ' + ''.join(f'{out["one"](o):8.2f}' for o in OPS) + '   (16 MPa)')
    print('  N m never more               ' + ''.join(f'{out["limit"](o):8.2f}' for o in OPS) + f'   (30 MPa, {.75:.2f} of the yield point)')
    line('so', f'an arm alone stands about {f16:.0f} N for a short time and {100 * HELD / max(ARM["along"]):.0f} N for hours, in the whole hand {hours(4):.0f} to {hours(150):.0f} N for hours. Wide open the springs alone already give one blocked finger {alone(0, 150):.0f} N')
    print('  WHAT THE FIRMWARE GIVES: it cannot see if one finger touches or three, so it stays below the 16 MPa row all the time')
    print('  N, each of three fingers     ' + ''.join(f'{pad(out["one"](o), o):8.0f}' for o in OPS))
    print('  N, if only one finger meets  ' + ''.join(f'{alone(out["one"](o), o):8.0f}' for o in OPS))
    out.update(f16=f16, f30=f30)
    head('NORMAL GRIP, all three touch')
    for T, n in ((out['one'](80), 'the most the firmware gives'), (2.43, 'the most of the motor')):
        f = tooth(T, 80, False)
        line(f'{T} N m {n}', f'{f:.0f} N on each sector, {f * TOOTH / 100:.1f} MPa in the tooth root ({f * TOOTH_TIP / 100:.1f} if it only touches at the tip), arm {pad(T, 80) * max(ARM["along"]) / 100:.1f} MPa at 80 mm')
    head('BEARINGS, N for 100 N at the finger (teeth counted, legs of the spring not)')
    for o in OPS:
        u, l = bearings(o, 100.0)
        line(f'{o} mm', f'upper 6805 {math.hypot(*u):.0f} N, lower 6802 {math.hypot(*l):.0f} N')
    u = max(math.hypot(*bearings(o, 100.0)[0]) for o in OPS)
    line('upper seat', f'{u / (37 * 7):.1f} MPa on the plastic. The static load rating of a 6805 is about 4,500 N, of a 6802 about 1,300 N (usual catalogue values)')
    out['upper'] = u / 100
    head('SCREWS AND JOINTS')
    clamp = 1000 / (.2 * 6) * .5                                         # N at 0.5 N m. More torque presses the plastic over its limit for years
    M1 = alone(1.05, 80) * lever(80) / 1000
    grip_r = (14.6 ** 3 - 12.5 ** 3) / (14.6 ** 2 - 12.5 ** 2) * 2 / 3
    line('M6 on the arm, 0.5 N m', f'about {clamp:.0f} N, {clamp / (pi * (6.3 ** 2 - 3.3 ** 2)):.0f} MPa under the head. Friction alone turns the arm with {.2 * clamp * grip_r / 1000:.1f} N m (from the neck to the bearing, and from there to the sector, one after the other)')
    k = P.KEY
    rib = (k['h'] - .1) * (k['r'][1] - k['r'][0]), sum(k['r']) / 2
    line('three ribs under the arm', f'one finger alone with 1.05 N m turns with {M1:.1f} N m. Without any friction that is {M1 * 1000 / 3 / rib[1] / rib[0]:.0f} MPa on their sides, a normal grip at 80 mm {pad(1.05, 80) * lever(80) / 3 / rib[1] / rib[0]:.0f}')
    lift = clamp * P.CORE['af'] / 2 / (PAD_Z - P.CORE_Z)
    line('finger in its socket', f'epoxy holds the steel core in the arm. The M6 with its 0.5 N m alone would let it begin to tilt at about {lift:.0f} N. Without glue and screw: 23 MPa for 100 N at the rim of the socket (FE, a sharp edge), 10 beside it')
    w = 2 * 8.0 * (P.TIP_R - P.CORE['af'] / 2)
    line('pull from inside', f'the thin side of the socket is {P.TIP_R - P.CORE["af"] / 2 - .05:.1f} thick. Our limit: 50 N per finger, the motor reaches {inside(NEAR["max_Nm_open"], 80):.0f} N at 80 mm')
    Tc = .5                                                              # N m on the three crown screws
    m4 = Tc * 1000 / (.2 * 4)
    hold = lambda l: pi * 5.6 * l * 4.43                                  # N an insert holds for good: plastic round it, 4.43 MPa across the layers (our estimate, half of it for what the iron spoils)
    ring = pi * (B.COL_R ** 2 - (B.SPIGOT[0] + B.SPIGOT_PLAY) ** 2)
    twist = lambda T, o: 3 * P.R * abs(bearings(o, pad(T, o))[0][1]) / 1000                  # the three upper bearings turn the crown about its middle
    line('crown on the body', f'3 x M4 x 35 at {Tc} N m, about {m4:.0f} N each. Nothing lies on the inserts, so the screws pull them out the way they went in: {B.INSERT_L} mm of insert hold about {hold(B.INSERT_L):.0f} N for good, 4.7 mm only {hold(4.7):.0f}. Each column presses on the body with {m4 / ring:.1f} MPa')
    line('', f'one finger alone with 100 N pushes the crown sideways with {u:.0f} N: friction holds {3 * m4 * .2:.0f} N, then the three round noses')
    line('crown against turning', f'three fingers turn it with {twist(1.05, 80):.1f} N m at 80 mm and {twist(1.05, 150):.1f} at 150 mm (1.05 N m), at most {max(twist(2.43, o) for o in OPS):.1f} (2.43 N m). Friction of the three screws holds about {3 * m4 * .2 * B.SCREW_R / 1000:.0f} N m')
    line('body on the robot plate', '4 x M4 in steel inserts, as in the other two hands')
    line('pinion on the hub', f'retaining compound 638 on 12 x {P.HUB_Z[2] - P.PIN_Z[0]:.1f} mm: {2430 / 6 / (pi * 12 * (P.HUB_Z[2] - P.PIN_Z[0] - .6)):.1f} MPa at 2.43 N m, it holds about 14 after a day (maker)')
    line('motor and hub screws', 'three M2.5 x 8 each at 0.25 and 0.45 N m, same parts and same depth as in OLGA Rail')
    line('push down on the tips', f'the wave washer lifts every arm with about 76 N (Smalley SSB-0095 pressed to {P.LOW_BRG[0] - P.LEDGE:.1f} mm, 57 to 82 N with our tolerances), the glue of the upper bearing helps. More than that moves the arm down by at most {P.SEC_Z[0] - B.SEAM:.1f} mm, then the sector lies on the body')
    out['lift'] = lift


def bearings(o, F):
    """forces (x, y) of the arm on the upper and on the lower bearing. Frame: pivot = Z axis, middle of the hand at +x. F = grip force that pushes the finger away from the middle"""
    a = rad(P.phi(o))
    p = (P.L * math.cos(a), P.L * math.sin(a))
    n = math.hypot(p[0] - P.R, p[1])
    f = (F * (p[0] - P.R) / n, F * p[1] / n)
    t = (spring_T(o) - F * lever(o)) / P.RS                              # + = the pinion pushes the sector along +y
    g = (-abs(t) * math.tan(rad(20)), t)
    up = [(f[i] * (PAD_Z - LOW) + g[i] * (TOOTH_Z - LOW)) / (UP - LOW) for i in (0, 1)]
    return tuple(up), tuple(f[i] + g[i] - up[i] for i in (0, 1))


# ================================================================ play and movement
def play(out):
    head('PLAY at one fingertip, both ways added (low / typical / high)')
    g = (PAD_Z - UP) / (UP - LOW)
    brg = [('upper bearing 6805', .005, .012, .020, 1 + g), ('lower bearing 6802', .003, .010, .018, g), ('lower bearing in its printed bore', 0, .07, .19, g), ('sector in the lower bearing', 0, .05, .14, g)]
    dry = [('upper bearing in its printed bore, not glued', 0, .05, .17, 1 + g)]                 # printed sizes after the coupon, tolerances/process.json. All stacks: tolerances/iris_drive.md
    r = lambda o: lever(o) / P.RS
    drive = [('teeth', .10, P.THIN, .35, r(40)), ('gearbox of the motor', *[rad(a / 60) * P.RP for a in (10, 14, 18)], r(40))]
    for n, q in (('springs press', brg), ('no springs', brg + drive), ('springs, 6805 not glued', brg + dry)):
        w = C.wobble(q)
        line(n, f"{w['p5']:.2f} / {w['p50']:.2f} / {w['p95']:.2f} mm   typical shares {w['typical']}")
        out['play ' + n] = w
    line('springs press the teeth', f'on one side as long as the hand pulls outward with less than {F_spr(4):.0f} N closed and {F_spr(150):.0f} N open')


def moves(out):
    head('MOVEMENT of one fingertip when it presses with 50 N')
    q = []
    for o, t in zip((4, 80, 150), ARM['tip']):
        motor = rad(1.5 / 60) / P.RATIO * lever(o)                       # gearbox 1.5 arc minutes (assumed)
        g = (PAD_Z - UP) / (UP - LOW)
        seats = (HOUSE[0] + g * sum(HOUSE)) / 2                          # both seats in the worst direction, they tilt the whole arm
        q.append(t / 2 + motor + seats)
        line(f'{o} mm', f'arm, sector and finger {t / 2:.2f} (FE) + motor {motor:.3f} + crown and body {seats:.2f} (FE, worst directions) = {q[-1]:.2f} mm')
    out['flex'] = q


# ================================================================ motion
KT = C.AK45['kt']
RPH = (KT / C.AK45['km']) ** 2                       # ohm, from the motor constant (maker)
J_ARM = 3 * (.066 * .045 ** 2 + .058 * .012 ** 2 + .027 * .018 ** 2) / P.RATIO ** 2      # finger with its steel core and screw 46 g and a share of the arm, rest of the arm, sector
J = C.AK45['J_rotor'] * 100 + J_ARM                  # kg m2 at the output of the motor
PAD_A, PAD_R = (B.PAD['r'][1] - B.PAD['r'][0]) * (B.PAD['z'][1] - B.PAD['z'][0]), sum(B.PAD['r']) / 2


def hit(E, T, t=B.PAD['t']):
    """force on each of the three rubber stops when E joule arrive and the motor still pushes with T"""
    x = e = F = 0.0
    while e < E / 3 + T * 1000 * P.RATIO / 3 / PAD_R * x / 1000 and x < .8 * t:
        x += .002
        F = 45.0 * PAD_A * (x / t) * (1 + 1.5 * x / t)                   # TPU 95A, 45 MPa at small strain, gets stiffer (assumed)
        e += F * .002 / 1000
    return x, F, F * PAD_R / P.RS * TOOTH / 100


def meet(E, o=P.CLOSED):
    """the three fingers hit each other, or a round part of the size o, with E joule in all: force of each, MPa in the teeth, MPa in the arm beside the steel core of its finger.
    The hand gives way as a spring (BLOW), the soft sleeves a little more (1600 N/mm, assumed)"""
    k = 1 / (1 / between(BLOW, o) + 1 / 1600)
    F = sqrt(2 * k * E / 3 * 1000)
    return F, F * lever(o) / P.RS * TOOTH / 100, F * between(BLOW, o, 2) / 100


def stroke(open_, torque, rpm=PLAN_RPM, dt=2e-4):
    """seconds for the full way with the planned speed, slow near both stops, start and end at rest. torque = what the motor spends on speed"""
    full, slow = (2 * pi * n / 60 for n in (rpm, NEAR['rpm']))
    a, v, s, end, acc = 0.0, 0.0, 0.0, rad(P.motor_deg(150)), torque / J
    while a < end - 1e-4 and s < 5:
        o = P.opening(P.PHI0 + deg(a if open_ else end - a) / P.RATIO)
        near = o > 150 - NEAR['mm'] if open_ else o < P.CLOSED + NEAR['mm']
        top = min(slow if near else full, sqrt(2 * acc * max(end - a, 1e-6)))
        v = max(min(v + acc * dt, top), .05)
        a += v * dt
        s += dt
    return s


def snap(start, robot=0.0, threshold=3.0, dt=1e-4, end=0.0, lead=True):
    """Dead motor, hand open: how the springs close it. The motor feeds its own plug through the six diodes of its driver (assumed), behind them sits the brake of the board.
    robot = volts that are still on the plug, threshold = volts at which the switch Q1 begins to conduct (2 to 4), end = round part between the fingers, lead = False: the motor lead is not in the board, nothing brakes.
    Seconds and the last speed of a fingertip in mm/s. Same model as dev/tests/expected_calc.py"""
    a, v, s, last = rad(P.motor_deg(start)), 0.0, 0.0, rad(P.motor_deg(end)) if end > P.CLOSED else 0.0
    while a > last and s < 5:
        e, i = BR.KT * v - BR.DIODES, 0.0
        if e > 0 and lead:
            lo, hi = 0.0, e / BR.RM
            for _ in range(18):
                i = (lo + hi) / 2
                u = e - i * BR.RM
                takes = BR.fet(min(u - robot, 15) - threshold, u, 1.0) + max(0.0, (u - 30) / .6)
                lo, hi = (i, hi) if i < takes else (lo, i)
        o = P.opening(P.PHI0 + deg(a) / P.RATIO)
        v = max(0.0, v + (3 * (spring_T(o) - DRAG) * EFF / P.RATIO / 1000 - BACK - BR.KT * i) / J * dt)
        a -= v * dt
        s += dt
    return s, lever(max(end, P.CLOSED)) * v / P.RATIO


def motion(out):
    head('MOVING')
    to, tc = stroke(True, 1.5 - out['open_torque'] - BACK), stroke(False, 1.0)
    line('full stroke', f'{P.motor_deg(150):.1f} degrees of the motor, {J * 1e6:.0f} kg mm2 at its output ({J_ARM / J * 100:.0f} % from the arms): {to:.1f} s open, {tc:.1f} s closed with {PLAN_RPM} rpm, and {NEAR["rpm"]} near the ends')
    out.update(time_open=to, time_close=tc, turn=P.motor_deg(150))
    head('INTO THE RUBBER STOPS when the hand opens, three pads, one for every arm. The springs pull back')
    for rpm, T, n in ((138, 2.43, 'full speed of the motor'), (TOP_RPM, 2.43, 'limit set in the motor'), (NEAR['rpm'], NEAR['max_Nm_open'], 'rule for the last mm')):
        E = .5 * J * (2 * pi * rpm / 60) ** 2
        x, F, t = hit(E, max(0.0, T - out['open_torque']))
        line(n, f'{rpm} rpm, {E:.3f} J, {T} N m: {x:.2f} of {B.PAD["t"]:.0f} mm, {F:.0f} N on each pad, {t:.0f} MPa in the teeth' + ('. Teeth can break, a new sector is a 30 g print' if t > YIELD else ''))
        out[f'crash_{rpm}'] = (E, F, t)
    line('so', f'set {TOP_RPM} rpm as the speed limit in the motor itself, in the tool of its maker that is {TOP_RPM * 10 * POLES} ERPM. And {NEAR["rpm"]} rpm with {NEAR["max_Nm_open"]} N m opening and {NEAR["Nm"]} closing for the last {NEAR["mm"]} mm in the firmware')
    head('POWER LOST while open, nothing between the fingers: the springs close the hand')
    for n, start, k in (*((f'plug pulled, Q1 from {v} V', 150, dict(threshold=v)) for v in (2, 3, 4)), *((f'driver stops, 24 V on, {o} mm', o, dict(robot=24.0)) for o in (150, 100, 60)), *((f'motor lead not in the board, {o} mm', o, dict(lead=False)) for o in (150, 80))):
        s, tip = snap(start, **k)
        E = .5 * J * (tip / lever(P.CLOSED) * P.RATIO) ** 2
        F, q, arm = meet(E)
        line(n, f'{s:.2f} s, at the end a fingertip moves with {tip:.0f} mm/s, {E / 3:.2f} J per finger. The fingers meet with {F:.0f} N, {q:.0f} MPa in the teeth and {arm:.0f} in the arms')
        out['loss_' + n] = (s, tip, E / 3, F, q, arm)
    line('so', 'keep fingers out. The motor lead stays in the board whenever an arm can move with its spring: without the brake the hand shuts twice as hard. Look at all teeth and at the arms around the steel cores after every snap')
    head('DRIVER STOPS beside a round part, 24 V on. N on each finger, MPa in the teeth, MPa in the arms')
    parts = (4, 40, 80, 120, 140)
    print('  part, mm                     ' + ''.join(f'{o:14.0f}' for o in parts))
    for way in (FREE, 20, 0):                        # 0 = from wide open
        q = [meet(.5 * J * (snap(min(o + way, 150) if way else 150, 24.0, end=o)[1] / lever(o) * P.RATIO) ** 2, o) for o in parts]
        print('  ' + (f'opened {way} mm wider' if way else 'wide open').ljust(29) + ''.join(f'{f:6.0f} {t:3.0f} {a:3.0f}' for f, t, a in q))
        out[f'free_{way}'] = q


# ================================================================ heat
SHORT_AFTER = .88                                    # N m: a motor that holds this for hours still has a third of its heat left for a short hard grip, as on the two other hands


def heat(out):
    head('HEAT, own small model: motor 262 g x 0.6 J/gK, plate, printed body; room 25 C, limit 60 C at the plastic')
    gap = .0087 * (.027 / .004 + 5.5)                                     # motor skin 87 cm2 to the room around it, 3 to 5 mm of air plus radiation
    plate = .05 + .0030 * (.027 / .006 + 5.5)                             # plate that lies on the top plate of the body (flat, 12 cm2 on 4.5 mm of plastic, and its four ears; assumed like OLGA Rail) plus its free face to the air
    room = 1 / (1 / (.041 * 10.5) + .0030 / (.30 * .041))                 # 410 of the 560 cm2 of the housing, still air and radiation
    cb = 340 * 1.2
    watt = lambda T: C.ak45_hold(T)['watt'] - C.AK45['standby_w'] + .8

    def go(P_of, t_end, T0=(25., 25.), u=1.0, dt=4.0):
        a, b, t = *T0, 0.0
        while t < t_end:
            q1, q2 = u * (gap + plate) * (a - b), u * room * (b - 25)
            a += (P_of(t) - q1) / (262 * .6 + 17) * dt
            b += (q1 - q2) / cb * dt
            t += dt
        return a, b
    line('ways out', f'motor to housing {gap + plate:.2f} W/K, housing to room {room:.2f} W/K (from areas, assumed)')

    def ever(u):
        lo, hi = .4, 2.5
        for _ in range(12):
            q = (lo + hi) / 2
            lo, hi = (q, hi) if go(lambda t: watt(q), 5 * 3600, u=u)[0] < 60 else (lo, q)
        return lo
    for T in (1.0, 1.25, 1.5, 2.43):
        a, b = go(lambda t: watt(T), 5 * 3600)
        tt = next((n for n in range(1, 400) if go(lambda t: watt(T), n * 60)[0] > 60), None)
        line(f'{T} N m for ever', f'{watt(T):.1f} W, motor and plate {a:.0f} C, housing {b:.0f} C' + (f', 60 C after {tt} minutes' if tt else ''))
    lo, safe = ever(1.0), ever(.8)
    warm = go(lambda t: watt(SHORT_AFTER), 5 * 3600, u=.8)
    s243 = next((n for n in range(5, 3000, 5) if go(lambda t: watt(2.43), n, warm, .8, 1.0)[0] > 60), None)
    line('limit', f'{lo:.2f} N m for ever, {safe:.2f} if the heat finds its way out 20 % worse. 2.43 N m on top of a warm motor: {s243} s')
    wait = max((o for o in range(4, 151) if 3 * spring_T(o) / P.RATIO / 1000 <= safe), default=0)
    line('waiting open for ever', f'up to {wait} mm (friction not counted, it helps). At 150 mm the springs ask for {out["open_torque"]:.2f} N m')
    line('that is', f'{pad(safe, 4):.0f} N per finger closed, {pad(safe, 80):.0f} at 80 mm, {pad(safe, 150):.0f} at 150 mm for ever')
    out.update(ever=lo, ever_safe=safe, s243=s243, wait_mm=wait)


def write_json(out, path=os.path.join(HERE, 'motion.json')):
    n = 57
    o0, o1 = math.ceil(10 * P.opening(P.PHI0 - 2.0)) / 10, P.OPEN_MAX
    m0, m1 = P.motor_deg(o0), P.motor_deg(o1)
    curve = []
    for i in range(n):
        m = m0 + (m1 - m0) * i / (n - 1)
        o = P.opening(P.PHI0 + m / P.RATIO)
        curve.append([round(m, 3), round(o, 3), round(2 * lever(o) / P.RATIO, 3), round(spring_T(o) / lever(o), 2), 0.0])
    OPL = (4, 20, 40, 60, 80, 100, 120, 135, 150)
    ever = math.floor(out['ever_safe'] * 20) / 20
    gives = lambda o: pad(min(ever, out['one'](o)), o)                                          # for hours: heat, and never more than one finger alone may take
    d = dict(gripper='iris', name='OLGA Iris', source='mechanical/iris/calc.py', fingers=3, opening=[round(P.CLOSED, 1), P.OPEN_MAX], opening_note='diameter of a round part between the three fingers; at the smallest one the fingers touch each other',
             opening_soft=o0, curve=curve, curve_columns=['motor_deg', 'opening_mm', 'opening_mm_per_rad', 'spring_N', 'tip_drop_mm'], park=None,
             stops=dict(closed_deg=round(-2.5 * P.RATIO, 2), open_deg=round(P.motor_deg(150) + B.OVER * P.RATIO, 2)), opens_clockwise=True,
             opens_note='as you look at the turning face of the motor, from the fingertips, as in OLGA Rail. Which way the angle of a real motor counts is another question: its board learns that once, command direction',
             loss=dict(efficiency=EFF, drag_Nm=round(BACK + 3 * DRAG / P.RATIO / 1000, 3)),
             torque_limit=[[float(o), out['limit'](o)] for o in OPL], torque_limit_why='for three fingers that all press on the part, and never more: the printed arms are then at about our limit of 16 MPa. One finger alone would get up to 52 MPa beside its steel core, and the arm yields at 40. So the firmware always keeps torque_limit_one_printed_finger. Do the same in your own program',
             torque_limit_one_printed_finger=[[float(o), out['one'](o)] for o in OPL], torque_limit_one_printed_finger_why='as long as one finger may be blocked alone: its arm then stays inside our own limit of 16 MPa, and wide open the springs alone reach it. Only right beside its steel core the arm gets more, 18 MPa closed to 39 at 150 mm. It yields at 40',
             grip=dict(max_N=float(math.floor(max(pad(out['one'](o), o) for o in OPL) / 5) * 5), long_N=[[float(o), math.floor(10 * min(hours(o), gives(o))) / 10] for o in OPL], long_why=f'force of each finger for hours, the smallest of three: what the motor holds with {ever:.2f} N m (heat, simple calculated model), torque_limit_one_printed_finger, and {hours(4):.0f} N closed to {hours(150):.0f} N at 150 mm for crown and printed arm (strength run, 10 MPa held)'),
             wait_opening_mm=float(out['wait_mm'] // 5 * 5), wait_opening_why='widest opening the motor may hold against the springs for ever, friction not counted. Only for the heat',
             wait_above_part_mm=float(FREE), wait_above_part_why=f"open only so much wider than the part. If the motor driver stops, the springs shut the hand on the part, and the printed arms take the blow: {out[f'free_{FREE}'][2][2]:.0f} MPa with a part of 80 mm, {max(q[2] for q in out[f'free_{FREE}']):.0f} with one of 140. From wide open it is {min(q[2] for q in out['free_0']):.0f} to {max(q[2] for q in out['free_0']):.0f} with every part, and at about {YIELD:.0f} the plastic bends for good",
             heat=dict(for_ever_Nm=ever, short=[[2.43, float(out['s243'])]], short_after_Nm=SHORT_AFTER, why='plastic at the motor 60 C at 25 C room, simple calculated model'),
             near_the_stops=NEAR | dict(why=f"calculated: at full speed and full torque the stops would put {out['crash_138'][2]:.0f} MPa on the printed teeth, they can break. With the speed limit in the motor it is {out['crash_' + str(TOP_RPM)][2]:.0f} MPa, with this rule {out['crash_' + str(NEAR['rpm'])][2]:.0f}"),
             torque_limit_opening=[[4.0, NEAR['max_Nm_open']], [P.OPEN_MAX, NEAR['max_Nm_open']]], torque_limit_opening_why=f"pulling the hand fully open takes {3 * (spring_T(150) + DRAG) / P.RATIO / 1000 / EFF + BACK:.2f} N m, with springs that are 10 % stronger {3 * (1.1 * spring_T(150) + DRAG) / P.RATIO / 1000 / EFF + BACK:.2f}",
             speed_limit=dict(motor_rpm=TOP_RPM, motor_erpm=TOP_RPM * 10 * POLES, plan_rpm=PLAN_RPM, phase_current_A=LIMIT_A, why=f"motor_erpm and phase_current_A are set in the motor itself with the tool of its maker (fields Motor ERPM limit and phase current). They are for a wrong command: {TOP_RPM} rpm into the open stop puts {out['crash_' + str(TOP_RPM)][2]:.0f} MPa on the printed teeth, full speed {out['crash_138'][2]:.0f}. The maker does not say if the speed limit also works in force control mode, bench test T02 has to show it. plan_rpm is the most a program may plan with, so that the motor can follow"),
             time_s=dict(open=round(out['time_open'], 1), close=round(out['time_close'], 1)),
             power_loss=dict(plug_pulled_s=[round(out[f'loss_plug pulled, Q1 from {v} V'][0], 2) for v in (4, 2)], plug_pulled_mm_s=[round(out[f'loss_plug pulled, Q1 from {v} V'][1]) for v in (2, 4)], driver_stops_s=round(out['loss_driver stops, 24 V on, 150 mm'][0], 2), driver_stops_mm_s=round(out['loss_driver stops, 24 V on, 150 mm'][1]), driver_stops_MPa=round(out['loss_driver stops, 24 V on, 150 mm'][4]), driver_stops_arm_MPa=round(out['loss_driver stops, 24 V on, 150 mm'][5]), lead_open_s=round(out['loss_motor lead not in the board, 150 mm'][0], 2), lead_open_mm_s=round(out['loss_motor lead not in the board, 150 mm'][1]), lead_open_MPa=round(out['loss_motor lead not in the board, 150 mm'][4]), lead_open_arm_MPa=round(out['loss_motor lead not in the board, 150 mm'][5]), why='from 150 mm, nothing between the fingers. MPa in the teeth and in the arms. Brake of our board with a switch that begins to conduct at 2 to 4 V, as in dev/tests/expected_calc.py'),
             play_mm=round(out['play no springs']['p50'], 2), play_note=f"one fingertip, typical, both ways added, when the springs do not press. With the springs pressing it is {out['play springs press']['p50']:.2f} mm",
             stiffness_N_mm=[[float(o), round(50 / q, 0)] for o, q in zip((4, 80, 150), out['flex'])], stiffness_note='one fingertip against a motor that holds, calculated for 50 N',
             moving_mass_g=dict(each_finger_side=151, in_output_inertia=True), finger_with_pad_N_mm=TIP_K, motor_inertia_note='AK45-10 rotor 157.33 g cm2 (CubeMars data sheet) x 10 x 10', output_inertia_kgm2=round(J, 6), tip_height_closed=P.TIP_Z, measured=False)
    if 'mass' in out:
        d.update(mass_g=round(out['mass'][0], 0), centre_of_mass=out['mass'][1])
    import re
    s = re.sub(r'\[\s+(-?[\d.]+(?:,\s+-?[\d.]+)*)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)) + ']', json.dumps(d, indent=1))
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(s + '\n')
    print('\nwritten', path)


def main():
    out = {}
    print(f'OLGA IRIS. Pinion {P.ZP} and sector {P.ZS} teeth, module {P.M}, {WIDTH:.1f} wide. Motor turn {P.motor_deg(150):.1f} degrees from {P.CLOSED:.1f} to 150 mm, fingertip at {P.TIP_Z:.1f}')
    springs(out); force(out); strength(out); play(out); moves(out); motion(out); heat(out)
    return out


if __name__ == '__main__':
    o = main()
    if '--json' in sys.argv:
        try:
            import asm
            o['mass'] = asm.Asm('iris').mass(P.CLOSED + .4)['TOTAL']
        except Exception as e:
            print('no mass:', e)
        write_json(o)
