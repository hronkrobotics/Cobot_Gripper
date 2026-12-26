"""OLGA Link, owner DRIVE: force, play, flex, springs, heat, crash, power loss, stress. Everything is calculated, nothing was measured.
    python calc.py          the tables
    python calc.py --json   also writes motion.json for firmware, simulation and website (format: ../design/MOTION_JSON.md)
Units mm, N, N m, MPa, degrees, seconds. Named values come from maker pages; "assumed" marks our own guess."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DES = os.path.join(os.path.dirname(HERE), 'design')
sys.path[:0] = [HERE]
import params as P                                   # noqa: E402
_ours = sys.modules.pop('params')                    # the older studies import their own params.py
sys.path[1:1] = [os.path.join(DES, 'drive_study'), os.path.join(DES, 'arm_study'), DES]
import common as C                                   # noqa: E402
import arms                                          # noqa: E402
sys.modules['params'] = _ours

rad, deg, cos, sin, pi = math.radians, math.degrees, math.cos, math.sin, math.pi
TIP = P.H_SEAT + 62.0                                # fingertip above the tip pins
G = arms.geo(R=P.R, a=P.A[0], d=math.hypot(*P.OFF), b=deg(math.atan2(-P.OFF[1], P.OFF[0])), t_pad=P.T_PAD, h=TIP, zp=P.A[1], eye=P.EYE, web=P.H_SEAT)
OPS = (0, 20, 35, 50, 70, 90, 105, 120, 130, 134)
GRIP_LONG, GRIP_LONG_WIDE = 70.0, (110.0, 65.0)       # N per finger for hours. By our strict limit the plastic round the glued pins of the outer arms would take only 64 N closed to 38 N at 134 mm (simulation/fea/olga/results/link.md). We keep these values: a crack there should stop, see DESIGN.md
GRIP_MAX, GRIP_TO = 100.0, 134.0                     # firmware: highest grip; wider open than this only the spring grips
C0_695, C0_688 = 400.0, 710.0                        # static load ratings, N. 695 (13 x 5 x 4): McMaster 7804K108, stainless, 400; chrome steel is about 430 in maker catalogues, we take the lower one. 688 (16 x 8 x 5): catalogue value
S0 = 0.8                                             # static safety for the rare case that one finger carries the whole motor. Bearing makers allow 0.5 for ball bearings that hardly turn
GROOVE = 13.075                                     # finished groove: ordered 13.10 +0.05/0, the hard anodising grows 0.025 on BOTH walls, so 13.05 to 13.10
ONE_N = 100.0                                        # highest force at ONE fingertip while the other finger touches nothing: PET-CF limits of shells, arms and fingers
DRAG = 0.10                                          # N m, back-drive torque of the AK45-10 (CubeMars page)
E_ST, E_AL, E_P = 205000.0, 71000.0, 3500.0          # steel, 7075-T6, PET-CF (printed, assumed)
ES = 1 / ((1 - .3 ** 2) / E_ST + (1 - .33 ** 2) / E_AL)
B_ROLL = 3.6                                         # width of the roller that touches (4 minus its round edges)
row = lambda *c: print('  ' + ' | '.join(str(q).rjust(w) for q, w in c))


# ================================================================ cam and roller
def groove(o, side):
    """lever arm of the groove about the pivot, pressure angle, direction of the push on the roller, curvature radius of its path (+ = round the motor)"""
    q = lambda f: ((lambda x, z: (side * x, z - P.MZ))(*P.roller(P.theta(P.opening(f)))))
    f0, e = P.phi(o), .05
    a, b, c = q(f0 - e), q(f0), q(f0 + e)
    v = ((c[0] - a[0]) / rad(2 * e), (c[1] - a[1]) / rad(2 * e))
    t = (v[0] - b[1], v[1] + b[0])                   # roller against the cam; the cam moves (z, -x) per rad
    l = math.hypot(*t)
    n = (-t[1] / l, t[0] / l)
    ax, az = b[0] - side * P.A[0], b[1] + P.MZ - P.A[1]
    arm = abs(ax * n[1] - az * n[0])
    k = [((lambda x, z, w: (x * cos(w) - z * sin(w), x * sin(w) + z * cos(w)))(*q(f0 + d), rad(f0 + d))) for d in (-.6, 0, .6)]
    d1 = ((k[2][0] - k[0][0]) / 2, (k[2][1] - k[0][1]) / 2)
    d2 = (k[2][0] - 2 * k[1][0] + k[0][0], k[2][1] - 2 * k[1][1] + k[0][1])
    kap = (d1[0] * d2[1] - d1[1] * d2[0]) / math.hypot(*d1) ** 3
    kap *= math.copysign(1, d1[1] * k[1][0] - d1[0] * k[1][1])
    # unit push of the groove on the roller that closes the arm
    s = 1 if (ax * n[1] - az * n[0]) * side > 0 else -1
    return dict(arm=arm, press=deg(math.acos(min(1, arm / P.LEV_R))), n=(s * n[0], s * n[1]), rho=1 / kap if abs(kap) > 1e-9 else 1e9, r=math.hypot(*b))


def roller_load(o, side, F_motor):
    """force on the roller when the motor adds F_motor at this pad"""
    return F_motor * P.R * cos(rad(P.theta(o))) / groove(o, side)['arm']


def hertz(F, rho, inner):
    """line contact roller on groove wall, N/mm2. inner = the wall nearer to the motor axis"""
    rw = abs(rho) + (-1 if inner else 1) * GROOVE / 2 * (1 if rho > 0 else -1)
    q = 1 / P.ROLL_R + (1 if inner == (rho > 0) else -1) / max(rw, .3)
    return math.sqrt(max(F, 0) * ES * max(q, 1e-4) / (pi * B_ROLL))


def motor_share(o, T):
    return min(P.pad_force(o, T), GRIP_MAX) - P.spring_pad(o)


def one_finger(o, T, side):
    """ONE finger carries the whole motor (the other one is free): force at its pad and on its roller"""
    F = 2 * T * 1000 * P.EFF / P.rate(o) + P.spring_pad(o)       # the free finger pushes with its spring through the cam
    return F + P.spring_pad(o), roller_load(o, side, F)


def torque_one(o):
    """motor torque that puts ONE_N on one fingertip while the other finger touches nothing. Both springs push on that finger too"""
    return max(0.0, (ONE_N - 2 * P.spring_pad(o)) * P.rate(o) / (2 * 1000 * P.EFF))


def torque_cap(o, limit=C0_695 / S0, opening=False):
    """motor torque that keeps the roller of a finger that is alone at or under the limit. opening: the finger is stopped from outside while the hand opens"""
    a = min(groove(o, s)['arm'] for s in (1, -1))
    F = limit * a / (P.R * cos(rad(P.theta(o))))
    return max(0.0, (F + P.spring_pad(o) * (1 if opening else -1)) * P.rate(o) / (2 * 1000 * P.EFF))


def cam_table(out):
    print('\nCAM AND GRIP (both fingers touch)')
    row(('opening', 7), ('cam deg', 7), ('mm/rad', 6), ('spring N', 8), ('1.5 N m', 8), ('2.43 N m', 8), ('70 N needs', 10), ('roller N', 13), ('Hertz', 5), ('press.', 6), ('side force on motor', 19))
    m = dict(roll=0, hz=0, pr=0, side=0)
    f15, f24, sp = [], [], []
    for o in OPS + (138, 140):
        s0 = P.spring_pad(o)
        a, b = (min(P.pad_force(o, t), 999) for t in (1.5, 2.43))
        Fm = max(min(b, GRIP_MAX) - s0, 0) if o <= GRIP_TO else 0
        g = {s: groove(o, s) for s in (1, -1)}
        rl = {s: max(roller_load(o, s, Fm), roller_load(o, s, s0)) for s in (1, -1)}
        hz = max(max(hertz(roller_load(o, s, Fm), g[s]['rho'], s > 0), hertz(roller_load(o, s, s0), g[s]['rho'], s < 0)) for s in (1, -1))
        fx = [roller_load(o, s, Fm) * g[s]['n'][0] for s in (1, -1)]
        fz = [roller_load(o, s, Fm) * g[s]['n'][1] for s in (1, -1)]
        side = math.hypot(sum(fx), sum(fz))
        t70 = (70 - s0) * P.rate(o) / 1000 / P.EFF
        if o <= 134:
            f15.append(a); f24.append(b); sp.append(s0)
        for k, v in (('roll', max(rl.values())), ('hz', hz), ('pr', max(g[s]['press'] for s in g)), ('side', side)):
            m[k] = max(m[k], v)
        row((o, 7), (f'{P.phi(o):.0f}', 7), (f'{P.rate(o):.1f}', 6), (f'{s0:.1f}', 8), (f'{a:.0f}' if o < 139 else 'parked', 8), (f'{b:.0f}' if o < 139 else 'parked', 8), (f'{t70:.2f} N m' if o < 139 else '-', 10), (' / '.join(f'{v:.0f}' for v in rl.values()), 13), (f'{hz:.0f}', 5), (f'{max(g[s]["press"] for s in g):.0f}', 6), (f'{side:.0f} N, {side * (P.ROLL_Y - P.YM + 4) / 1000:.1f} N m', 19))
    print(f'  smallest grip 1.5 N m {min(f15):.0f} N, 2.43 N m {min(min(f24), GRIP_MAX):.0f} N, without motor {min(sp):.1f} N, minus the drag of the motor {min(P.spring_pad(o) - DRAG * 1000 / max(P.rate(o), 1e-9) for o in range(0, 131, 5)):.1f} N')
    print(f'  roller at most {m["roll"]:.0f} N (695 static {C0_695:.0f}), Hertz {m["hz"]:.0f} MPa (7075-T6 hard anodised: about 900 for short loads, 650 for millions of turns, assumed)')
    hold = max(P.spring_pad(o) * P.rate(o) / 1000 / P.EFF for o in range(0, 141))
    at_rest = max(P.spring_pad(o) * P.rate(o) * P.EFF / 1000 for o in range(0, 141))
    out['hold_open'] = [(o, P.spring_pad(o) * P.rate(o) / 1000) for o in range(0, 141)]
    print(f'  opening against the springs needs up to {hold:.2f} N m, staying at a chosen opening {at_rest:.2f} N m (friction helps then); parked: nothing')
    out.update(grip_15=min(f15), grip_243=min(min(f24), GRIP_MAX), grip_no_power=min(sp), roller_N=m['roll'], hertz_MPa=m['hz'], pressure_angle=m['pr'], motor_side_N=m['side'], open_Nm=hold)


def one_table(out):
    print('\nONE FINGER TAKES THE WHOLE MOTOR (the part stands against one finger only)')
    row(('opening', 7), ('lever arms R / L', 16), ('roller N at 1.5 N m', 19), ('pad N at 1.5', 12), ('torque cap', 10), ('grip then', 9), ('cap to open', 11), ('needed', 6))
    cap, cop, worst = [], [], 0
    for o in (0, 20, 40, 60, 80, 90, 100, 110, 120, 125, 130, 134, 138, 140):
        q = {s: one_finger(o, 1.5, s) for s in (1, -1)} if o < 139 else {1: (0, 0), -1: (0, 0)}
        t = torque_cap(o)
        cap.append((o, min(t, P.T_MIN)))
        u, need = min(torque_cap(o, opening=True), P.T_MIN), P.spring_pad(o) * P.rate(o) / 1000 / P.EFF
        cop.append((o, u))
        if o <= GRIP_TO:
            worst = max(worst, max(v[1] for v in q.values()))
        row((o, 7), (f'{groove(o, 1)["arm"]:.1f} / {groove(o, -1)["arm"]:.1f}', 16), (f'{q[1][1]:.0f} / {q[-1][1]:.0f}', 19), (f'{q[1][0]:.0f}', 12), (f'{min(t, P.T_MIN):.2f} N m', 10), (f'{min(P.pad_force(o, min(t, P.T_MIN)), GRIP_MAX):.0f} N' if o < 139 else '-', 9), (f'{u:.2f} N m', 11), (f'{need:.2f}', 6))
    print(f'  torque cap = the 695 roller of a finger that is alone gets at most {C0_695 / S0:.0f} N = static rating {C0_695:.0f} N / {S0}. Without the cap 1.5 N m would give {worst:.0f} N at the worst place, 2.43 N m {max(one_finger(o, 2.43, s)[1] for o in OPS for s in (1, -1)):.0f} N')
    one = [(o, torque_one(o)) for o in (0, 20, 40, 60, 80, 100, 120, 134)]
    out['torque_one'] = one
    hi = [(o, one_finger(o, min(torque_cap(o), P.T_MIN), 1)[0]) for o in OPS]
    print(f'  THE PLASTIC TAKES LESS THAN THE ROLLER: at this cap one finger alone gets {min(v for _, v in hi):.0f} to {max(v for _, v in hi):.0f} N at its tip, that is at the yield limit of the shells (fem_body.py). So the cap protects the metal and the ball bearings, not the shells.')
    print(f'  Rule for programs: first touch with {30:.0f} N or less per finger, more only when the part stands free between both fingers. Torque for {ONE_N:.0f} N on one finger alone: ' + ', '.join(f'{t:.2f} N m at {o}' for o, t in one))
    print(f'  The two springs alone put {2 * P.spring_pad(0):.0f} N (closed) to {2 * P.spring_pad(134):.0f} N (134 mm) on one finger')
    out['one_finger_uncapped_N'] = worst
    out['torque_cap'] = cap
    out['torque_cap_opening'] = cop
    out['hertz_one'] = max(hertz(C0_695 / S0, groove(o, s)['rho'], s > 0) for o in OPS for s in (1, -1))
    print(f'  contact pressure in that rare case {out["hertz_one"]:.0f} MPa')


# ================================================================ play and give
def play_table(out):
    print('\nFREE PLAY of one fingertip, mm (typical / high). Bonded bearings with C0 to C3 clearance 0.002 to 0.013')
    row(('opening', 7), ('springs push (below)', 22), ('no springs', 14), ('pivots only', 13))
    pl = []
    for o in (0, 70, 130):
        th = P.theta(o)
        g = arms.gains(G, th)
        arm = min(groove(o, s)['arm'] for s in (1, -1))
        per = abs(g['per_deg'])
        piv = [(k, .002, .007, .013, g[k]) for k in ('eA', 'eB', 'eC', 'eD')]
        half = GROOVE - 2 * P.ROLL_R
        drv = [('groove', half - .025, half, half + .033, per * deg(1 / arm)), ('gearbox', rad(10 / 60), rad(14 / 60), rad(18 / 60), P.rate(o) / 2), ('cam on the motor screws', 0, .01, .03, per * deg(1 / arm))]
        a, b = C.wobble(piv + drv), C.wobble(piv)
        c = C.wobble([(n, l * .25, t * .25, h * .5, k) for n, l, t, h, k in piv])
        pl.append((c['p50'], c['p95'], a['p50'], a['p95']))
        row((o, 7), (f'{c["p50"]} / {c["p95"]} ({P.spring_pad(o):.0f} N)', 22), (f'{a["p50"]} / {a["p95"]}', 14), (f'{b["p50"]} / {b["p95"]}', 13))
    print(f'  The roller changes to the other wall when the grip passes the spring force: {P.spring_pad(0):.0f} N closed, {P.spring_pad(134):.0f} N at 134 mm with both fingers on the part, twice that with one finger alone. Then the fingertip gives')
    print('  by the groove and gearbox play once, so stay away from that grip force for fine work. It is no bang: the springs still press, the motor must')
    d = [(o, (GROOVE - 2 * P.ROLL_R) * P.R * cos(rad(P.theta(o))) / min(groove(o, s)['arm'] for s in (1, -1)) + rad(14 / 60) * P.rate(o) / 2) for o in (0, 70, 130)]
    print('  only turn on by the dead place: ' + ', '.join(f'{v:.2f} mm at {o}' for o, v in d) + '. Firmware: raise the torque in 0.1 s steps there, do not trust the position to better than that')
    out['play_typical_high'] = max(p[0] for p in pl), max(p[1] for p in pl)
    out['play_no_springs'] = max(p[2] for p in pl), max(p[3] for p in pl)


# from arm_fem.py (finite elements: inner arm, lever plate, sleeves and pins together), filled in by hand after a run.
# give: mm at the fingertip for 50 N MORE per finger, front and rear edge of the pad, after the bend that the spring alone makes is taken off. stress: highest value in PET-CF in MPa and the limit
FE_GIVE = {0: (.278, .500), 70: (.272, .492), 134: (.224, .361)}
# 50 N sideways (along y) at one fingertip. Arms: N/mm of the inner and of the outer arm (arm_fem.py, line "side push"), they share the push. Shells: with motor plate and foot, from the run of the whole hand (simulation/fea/olga/results/link.json, give, side_50N_rear)
FE_SIDE = {0: (224.6, 144.8, .36), 134: (67.2, 12.4, .27)}
FE_KNUCKLE, FE_FINGER = 1064.0, .05                    # N/mm (arm_fem.py knuckle), mm at 50 N (common/FINGERS.md, hard finger)
FE_FINGER_GRIP = .16 / 2                                # mm at 50 N in the grip direction, hard finger 62 with its pad seat (common/FINGERS.md, 0.16 at 100 N)
def fe_stress():
    """rows (load, place, MPa, limit, note) of the four arms, read from the run of the whole hand. 2 mm away from sharp edges, worst opening"""
    f = os.path.join(HERE, '../../simulation/fea/olga/results/link.json')
    if not os.path.isfile(f):
        return []
    top = {}
    for r in json.load(open(f, encoding='utf8'))['rows']:
        if r['case'] in FE_CASES and r['part'].startswith(('Inner Arm', 'Outer Arm')) and r['two_mm_from_edges_MPa'] and r['allowed_MPa']:
            k = FE_CASES[r['case']], f"{r['part'].lower()}, {r['kind_of_stress']}"
            v = r['two_mm_from_edges_MPa'], r['allowed_MPa'], '' if r['opening_mm'] is None else f"{r['opening_mm']:.0f} mm open"
            top[k] = max(top.get(k, v), v)
    return [(*k, *v) for k, v in top.items()]


FE_CASES = dict(springs_held='springs, held', grip_100N='short 100 N', grip_70N_held='held 70 N', side_50N='side 50 N')
FE_STRESS = fe_stress()

def give_table(out):
    print('\nGIVE of one fingertip at 50 N with the motor holding, mm. Front and rear: inner arm with lever plate, sleeves and pins from finite elements (arm_fem.py), the rest by formula')
    row(('opening', 7), ('arm and lever, front', 20), ('rear', 6), ('roller', 6), ('bearings', 8), ('seats', 6), ('cheeks', 6), ('finger', 6), ('sum, middle', 11), ('front to rear', 13))
    w = twist = 0
    out['give_rows'] = []
    for o, (ff, fr) in FE_GIVE.items():
        th = P.theta(o)
        g, L, F = arms.gains(G, th), arms.loads(G, th, 50.0), 50.0
        a = min(groove(o, s)['arm'] for s in (1, -1))
        k = abs(g['per_deg']) * deg(1 / a)                                 # fingertip mm per mm at the roller
        q = F * P.R * cos(rad(th)) / a
        ball = lambda Q, d, z: 4.4e-4 * ((5 * Q / z) ** 2 / d) ** (1 / 3)   # Palmgren
        rol = ball(q, 2.0, 8) * k
        piv = sum(ball(v / 2, d, z) * g[j] for j, v, d, z in (('eA', L['pin_C'], 2.381, 9), ('eB', L['follower'], 2.381, 9), ('eC', L['pin_C'], 2.0, 8), ('eD', L['follower'], 2.0, 8)))
        seat = sum(v / 2 / 20000 * g[j] for j, v in (('eA', L['pin_C']), ('eB', L['follower']), ('eC', L['pin_C']), ('eD', L['follower'])))
        cheek = L['follower'] / 2 / 25000 * (g['eA'] + g['eB'])
        t = (ff + fr) / 2 + rol + piv + seat + cheek + FE_FINGER_GRIP
        out['give_rows'].append((o, t))
        w, twist = max(w, t), max(twist, abs(ff - fr))
        row((o, 7), *((f'{v:.3f}', n) for v, n in ((ff, 20), (fr, 6), (rol, 6), (piv, 8), (seat, 6), (cheek, 6), (FE_FINGER_GRIP, 6))), (f'{t:.2f}', 11), (f'{fr - ff:.2f}', 13))
    print('  seats: 20 kN/mm for one bearing seat in PET-CF (the reviewers found 14 to 28), cheeks 25 kN/mm (assumed)')
    print(f'  front to rear is {twist:.2f} at most, {twist / (2 * 15.95) * 57.3:.2f} deg turn of the pad: MORE than the goal of 0.2. The outer arm holds against this turn too, that is not counted, so the real one is smaller')
    out['give_50N'], out['give_front_rear_50N'] = w, twist


def side_table(out):
    print('\nGIVE of one fingertip at 50 N SIDEWAYS (along y), mm. Arms, knuckle, finger and shells from finite elements, ball bearings by formula. Play of the bearings comes on top')
    row(('opening', 7), ('two arms', 8), ('knuckle', 7), ('finger', 6), ('shells', 6), ('bearings', 8), ('sum', 5))
    for o, (ki, ka, sh) in FE_SIDE.items():
        x, z = o / 2 - (P.A[0] + P.B[0]) / 2, P.seat_z(o) + 62.0 - (P.A[1] + P.B[1]) / 2
        h, ball = math.hypot(x, z), lambda Q, d, n: 4.4e-4 * ((5 * Q / n) ** 2 / d) ** (1 / 3)      # Palmgren
        q8, q5 = 50 * h / (2 * P.BRG_F) / 2, 50 * (62 + P.H_SEAT) / 30.2 / 2
        brg = 4 * (ball(q8, 2.381, 9) * q8 + ball(q5, 2.0, 8) * q5) / 50
        q = (50 / (ki + ka), 50 / FE_KNUCKLE, FE_FINGER, sh, brg)
        row((o, 7), *((f'{v:.2f}', n) for v, n in zip((*q, sum(q)), (8, 7, 6, 6, 8, 5))))
        out['give_side_50N_closed' if o == 0 else 'give_side_50N'] = sum(q)
    print(f'  wide open the inner arm carries {FE_SIDE[134][0] / sum(FE_SIDE[134][:2]) * 100:.0f} % of the push')


# ================================================================ the ends of the grooves
STOP = dict(rpm=30.0, Nm=dict(closed=1.9, open=0.5), home_rpm=10.0, before_mm=5.0, before_deg=5.0)      # the rule for the programs. Less torque than on OLGA Rail: at the open end the rollers stand only 11 mm from the motor axis
GEAR_PEAK = 7.0                                         # N m, highest torque the maker allows at the output of the AK45-10


def stops(out):
    """The motor runs against the ends of the grooves (wrong command, lost zero). Both rollers hit at the same time, each squeezes a rubber strip 1.6 thick against the end.
    Rubber: neo-Hooke, E 4.45 N/mm2 for hardness 60 (Lindley, Engineering Design with Natural Rubber), stiffer because the piece is flat (shape factor). Energy of rotor, cam and arms + work of the motor = energy in both strips"""
    area, t = 4.0 * 7.0 * .95, P.RUBBER                                  # roller 4 wide, strip 7 long
    sf = area / (2 * t * (4.0 + 7.0))
    E = 4.45 * (1 + 2 * .57 * sf ** 2)
    force = lambda u: E / 3 * area * (1 / (1 - u) ** 2 - (1 - u))          # u = how much of its thickness is squeezed away
    energy = lambda u: E / 6 * area * t * ((1 - u) ** 2 + 2 / (1 - u) - 3) / 1000
    print(f'\nENDS OF THE GROOVES: rubber strip {t} thick in front of the metal, the gear may see {GEAR_PEAK:.0f} N m')
    ends = {}
    for name, o, fe in (('closed', -P.OVER, P.PHI_MIN), ('open', 140.0, P.PHI_MAX)):
        q = P.roller(P.theta(max(o, -P.OVER_USE)))
        r = math.hypot(q[0], q[1] - P.MZ) / 1000
        J = J_ROT + J_CAM + (2 * M_FIN * (P.rate(-P.OVER_USE) / 2000) ** 2 if name == 'closed' else 0)
        ends[name] = (r, J)

    def hit(r, J, rpm, T):
        w = rpm * pi / 30
        a, b = 0.0, .97
        for _ in range(60):
            u = (a + b) / 2
            a, b = (u, b) if 2 * energy(u) < .5 * J * w * w + T * u * t / 1000 / r else (a, u)
        return u, force(u), 2 * force(u) * r
    row(('end', 7), ('speed', 8), ('motor', 9), ('energy', 9), ('squeezed', 9), ('each roller', 11), ('at the gear', 12))
    slow, fast = {}, {}
    for name, (r, J) in ends.items():
        T2 = STOP['Nm'][name]
        for rpm, T in ((STOP['home_rpm'], .3), (STOP['rpm'], T2), (150.0, T2)):
            u, f, m = q = hit(r, J, rpm, T)
            (fast if rpm == 150 else slow)[name] = q
            row((name, 7), (f'{rpm:.0f} rpm', 8), (f'{T:.1f} N m', 9), (f'{.5 * J * (rpm * pi / 30) ** 2 * 1000:.0f} mJ', 9), (f'{u * 100:.0f} %', 9), (f'{f:.0f} N', 11), (f'{m:.1f} N m', 12), ('ok' if m <= GEAR_PEAK and f <= C0_695 else 'TOO HIGH', 8))
    out['stop_slow'], out['stop_fast'] = slow, fast
    out['stop_fast_J'] = .5 * max(J for _, J in ends.values()) * (150 * pi / 30) ** 2
    out['stop_max_rpm'] = {n: max(q for q in range(1, 151) if (lambda k: k[2] <= GEAR_PEAK and k[1] <= C0_695)(hit(r, J, q, STOP['Nm'][n]))) for n, (r, J) in ends.items()}
    print(f'  highest speed for {GEAR_PEAK:.0f} N m at the gear and {C0_695:.0f} N on a 695 roller: ' + ', '.join(f'{n} {v} rpm' for n, v in out['stop_max_rpm'].items()) + '. Rubber numbers are assumed, gear and arms count as stiff')


# ================================================================ strength
def arm_section():
    """inner arm in the middle, from the drawing: back 5 thick, wall 8.9 in front (it holds the lever plate) and 4.2 behind. I about y (mm4), centre, outermost fibre"""
    t, h = P.WEB_IN + 9.0, P.FACE_IN - P.WEB_IN
    b, w = P.LEV_Y[0] - P.ARM_B, (P.LEV_Y[0] - P.TIP_IN) + 4.2
    q = [(t * b, -9 + t / 2, b * t ** 3 / 12), (w * h, P.WEB_IN + h / 2, w * h ** 3 / 12)]
    c = sum(a * x for a, x, _ in q) / sum(a for a, _, _ in q)
    return sum(i + a * (x - c) ** 2 for a, x, i in q), c, max(c + 9, P.FACE_IN - c)


EYE_W = P.EYE_IN - P.TIP_D / 2                         # wall round the tip bearing
SEAT_8, OUT_8 = 18.0, 12.5                           # length of a bonded pin seat 8 in an arm, from its middle to the bearing in the shell


def pin_press(F, d, L, a):
    """highest pressure of a pin with a bar force F at the distance a from the middle of its seat (length L)"""
    return F / (d * L) * (1 + 6 * a / L)


def strength(out):
    print('\nSTRENGTH')
    worst = lambda F, k: max(arms.loads(G, P.theta(o), F)[k] for o in OPS)
    I, _, e = arm_section()
    rows = []
    for F, n, along in ((70.0, 'held 70 N', 10), (100.0, 'short 100 N', 16)):
        C_, B_ = worst(F, 'pin_C'), worst(F, 'follower') + (0 if F else 0)
        spr = max(P.spring_force(P.theta(o)) for o in OPS)
        Bl = max(math.hypot(arms.loads(G, P.theta(o), F)['follower'] + 0, 0) + P.spring_force(P.theta(o)) for o in OPS)
        roll = max(roller_load(o, s, F - P.spring_pad(o)) for o in OPS for s in (1, -1))
        # front pivot of the inner arm: lever plate takes roller and arm
        Af = roll * .9 + C_ / 2
        rows += [(n, 'inner arm, bending beside the lever plate', F * (P.R - 52) * e / I, along), (n, f'tip eye of an arm (wall {EYE_W:.2f} + web)', C_ / 2 / (2 * EYE_W * 5.1 + 8), along),
                 (n, 'pin 5 in the knuckle', max(C_, B_) / (5 * 27), along), (n, 'pin 8 in the outer arm (seat 18)', pin_press(Bl / 2, 8, SEAT_8, OUT_8), along),
                 (n, 'rear pin 8 in the inner arm (seat 18)', pin_press(C_ / 2, 8, SEAT_8, OUT_8), along), (n, '688 bearing in the cheek', max(Bl / 2, Af) / (16 * 5), along),
                 (n, 'steel sleeves of the lever plate in the arm', roll * P.LEV_R / (P.LEV_S[2] - P.LEV_S[0]) / (7 * 8), along),
                 (n, 'front pin 8 in the lever plate, 7075', pin_press(Af, 8, 4.0, 32.1 - 25.2), 330), (n, 'roller pin 5 in the lever plate, 7075', pin_press(roll, 5, 4.0, 25.2 - P.ROLL_Y), 330),
                 (n, 'lever plate, bending beside the pivot hole', roll * P.LEV_R / (4 * (17.6 ** 3 - 8 ** 3) / 12 / 8.8), 250), (n, 'roller pin 5, bending (dowel steel)', roll * (P.LEV_Y[0] - P.ROLL_Y) * 32 / (pi * 125), 600)]
    q1 = C0_695 / S0
    rows += [('one finger, cap', 'front pin 8 in the lever plate, 7075', pin_press(q1 * 1.4, 8, 4.0, 32.1 - 25.2), 330), ('one finger, cap', 'roller pin 5 in the lever plate, 7075', pin_press(q1, 5, 4.0, 25.2 - P.ROLL_Y), 330),
             ('one finger, cap', 'lever plate, bending beside the pivot hole', q1 * P.LEV_R / (4 * (17.6 ** 3 - 8 ** 3) / 12 / 8.8), 250)]
    wall = q1 / (8.0 * 2.0)                                                 # push of the roller on the thinnest wall, spread over 8 mm
    rows += [('one finger, cap', 'cam wall, bending at the groove floor', q1 * (P.ROLL_Y - P.GROOVE_Y) * 6 / (14 * P.RIM ** 2), 330)]
    for n, t, s, lim in rows:
        row((n, 16), (t.ljust(46), 46), (f'{s:.1f} MPa', 9), (f'of {lim}', 7), ('ok' if s <= lim else 'TOO HIGH', 8))
    out['strength_worst'] = max((s / lim, t) for n, t, s, lim in rows)
    if FE_STRESS:
        print('  from finite elements (simulation/fea/olga), highest stress in the printed arms, 2 mm away from sharp edges:')
        for n, t, s, lim, d in FE_STRESS:
            row((n, 16), (t.ljust(56), 56), (f'{s:.1f} MPa', 9), (f'of {lim}', 7), ('ok' if s <= lim else 'TOO HIGH', 8), (d, 1))
    # 688 and tip bearings
    mb = max(max(arms.loads(G, P.theta(o), 100)['pin_C'], arms.loads(G, P.theta(o), 100)['follower']) for o in OPS) / 2
    print(f'  tip bearings 695 at 100 N grip: {mb:.0f} N each of {C0_695:.0f}, safety {C0_695 / mb:.1f}')


# ================================================================ screws at the motor
def screws(out):
    """friction between the faces has to carry the motor torque. Thread strips at half the cylinder of the thread x 0.6 x 310 MPa (6061-T6, the maker does not name the alloy)"""
    print('\nSCREWS AT THE MOTOR, 3 x M2.5 each, clamp = torque / (0.2 x diameter), friction 0.15')
    row(('place', 26), ('thread mm', 9), ('tighten N m', 11), ('clamp N each', 12), ('thread strips at', 16), ('safety', 6), ('friction holds N m', 18), ('over 2.43', 9))
    for n, L, t, r in (('plate on the fixed ring', 1.65, .25, 23.75), ('cam on the turning disc', 3.5, .45, 13.5)):
        F, st = t / .2 / .0025, .5 * pi * 2.5 * L * .6 * 310
        row((n, 26), (f'{L:.2f}', 9), (f'{t:.2f}', 11), (f'{F:.0f}', 12), (f'{st:.0f} N', 16), (f'{st / F:.1f}', 6), (f'{3 * F * .15 * r / 1000:.1f}', 18), (f'{3 * F * .15 * r / 1000 / 2.43:.1f}', 9))
    print('  ring: M2.5 x 8 through the 3 mm plate, head 0.25 proud, tip 4.75 deep; the maker STEP file shows a clear hole for the first 3 mm and 5 mm in all. Measure it on the motor before the plate is ordered')


# ================================================================ spring
def spring(out):
    lo, hi, S = P.spring_force(P.TH_C), P.spring_force(P.TH_O), P.SPR
    D, d = S['od'] - S['wire'], S['wire']
    c = D / d
    kw = (4 * c - 1) / (4 * c - 4) + .615 / c
    tau = lambda F: kw * 8 * F * D / (pi * d ** 3)
    ta, tm = (tau(hi) - tau(lo)) / 2, (tau(hi) + tau(lo)) / 2
    Sut = 2211 / d ** .145                                                  # music wire
    Ssu, Se = .67 * Sut, 241 / (1 - 379 / (.67 * Sut))                      # Zimmerli, not peened
    good = 1 / (ta / Se + tm / Ssu)
    print(f'\nSPRING McMaster {"9657K517"}: {P.spring_len(P.TH_C):.1f} mm closed to {P.spring_len(P.TH_O):.1f} open, {lo:.0f} to {hi:.0f} N (maker limit 182 N at 35 mm), shear {tau(hi):.0f} MPa = {100 * tau(hi) / Sut:.0f} % of tensile, Goodman {good:.2f} (over 1 = no end of life)')
    print(f'  free length / coil diameter {S["free"] / D:.1f}: guided inside by a printed post and tube over the whole length, it cannot buckle')
    # flat flanges roll on the round seats of the arms (radius CROWN about the Y axis)
    tilt = [(o, math.atan2(*P.spring_line(P.theta(o))[:2])) for o in range(0, 141, 2)]
    short = lambda o: 2 * P.CROWN * (1 / math.cos(math.atan2(*P.spring_line(P.theta(o))[:2])) - 1)      # the spring is this much shorter than between flat seats
    dF = max(abs(P.spring_force(P.theta(o)) * (short(o + 1) - short(o - 1))) for o in range(1, 140))      # N at one pad, from the work: 2 mm opening = 1 mm at one pad
    q = hi / (2 * (11.0 - 7.1))                                             # N per mm, tube: bore 7.1, flat to 11.0
    p0 = math.sqrt(q * E_P / (2 * (1 - .35 ** 2)) / (pi * P.CROWN))
    t0, t1 = min(t for _, t in tilt), max(t for _, t in tilt)
    print(f'  seats: the spring leans {deg(t0):.1f} to {deg(t1):+.1f} deg against the arms. The flat flange rolls on the round seat (radius {P.CROWN:.0f}), the line of contact moves {-P.CROWN * math.sin(t1):+.1f} to {-P.CROWN * math.sin(t0):+.1f} mm on it')
    side = hi * abs((P.SPR_IN[0] - P.CROWN_IN) - (P.SPR_OUT[0] - P.CROWN_OUT)) / 45                             # N, the two contact lines are not in one line: the studs hold the spring upright
    print(f'  this changes the push at the pad by {dF:.2f} N at most, so the force line through the middle of the seats is good enough. Contact pressure on the tube seat {p0:.0f} MPa, on a line 7.8 mm long (plastic on plastic, a little grease). The studs hold the spring with {side:.0f} N sideways')
    E = sum((P.spring_force(P.theta(o)) + P.spring_force(P.theta(o + 1))) / 2 * (P.spring_len(P.theta(o)) - P.spring_len(P.theta(o + 1))) for o in range(140)) / 1000
    out.update(spring_N=(lo, hi), spring_goodman=good, spring_J=2 * E)
    return 2 * E


# ================================================================ time, power loss, crash
M_FIN = 0.12                                                                # kg, one finger with knuckle 71 g, and 88.6 + 65.7 + 45 g of arms and spring that swing about the pivots count as about 46 g at the tip pins (asm.py mass)
J_CAM = .5 * .071 * .0447 ** 2
J_ROT = C.AK45['J_rotor'] * C.AK45['ratio'] ** 2


def moving(out, E_spring):
    J = J_ROT + J_CAM
    print(f'\nTIME, POWER LOSS, CRASH: rotor behind the gears {J_ROT * 1e3:.2f} g m2, cam {J_CAM * 1e3:.2f} g m2, one finger side about {M_FIN * 1000:.0f} g')

    nt = 400
    tab = [(lambda f, o: (rad(f), o, P.rate(o) / 1000, P.spring_pad(o)))(f, P.opening(f)) for f in (P.phi(-2) + (P.PHI - P.phi(-2)) * i / nt for i in range(nt + 1))]
    KT, KE, RM = 1.27, 24 / (C.AK45['noload_rpm'] * 2 * pi / 60), (C.AK45['kt'] / C.AK45['km']) ** 2         # N m per A, V per rad/s at the output, ohm

    def at(f):
        t = min(max((f - tab[0][0]) / (tab[-1][0] - tab[0][0]) * nt, 0), nt - 1e-6)
        i, u = int(t), t % 1
        return [a + (b - a) * u for a, b in zip(tab[i], tab[i + 1])]

    def run(o0, o1, T, wmax, volts=None, ohm=0.0, dt=1e-4):
        """volts: the windings feed through the diodes into a bus of that voltage, ohm: resistor behind it"""
        f, f1, w, t = rad(P.phi(o0)), rad(P.phi(o1)), 0.0, 0.0
        s = 1 if o1 > o0 else -1
        while (f1 - f) * s > 0 and t < 9:
            _, o, r, sp = at(f)
            spr = sp * r                                                    # N m toward closed, both springs: 2 F dx, dx = r / 2
            m = T(o) * s if abs(w) < wmax else 0.0
            br = 0.0 if volts is None else max(0.0, KE * abs(w) - volts) / (RM + ohm) * KT
            fr = (DRAG + .07 * spr + br) * (1 if w > 0 else -1 if w < 0 else math.copysign(1, m - spr))
            a = m - spr - fr
            if w == 0 and abs(m - spr) < DRAG:
                return 9.0, 0.0, o
            w += a / (J + 2 * M_FIN * (r / 2) ** 2) * dt
            f += w * dt
            t += dt
        return t, abs(w), o1
    top = lambda T: C.ak45_speed(T) * 2 * pi / 60
    wn = C.AK45['noload_rpm'] * 2 * pi / 60
    t_open = run(0, 139.6, lambda o: min(2.43, torque_cap(o, opening=True)), top(1.6))[0]
    t_close = run(138.5, 0, lambda o: .3, top(.5), 24.0, 0.0)[0]
    print(f'  shortest time: open {t_open:.2f} s, close {t_close:.2f} s (24 V, motor limits only). Plan 0.8 s: about {E_spring / .8 + 4:.0f} W while opening')
    res = {}
    for nm, k in (('windings open (worst case, nothing brakes)', {}), ('motor feeds its own 24 V bus through the diodes', dict(volts=24.0)), ('supply gone, the bus loaded with 3.3 ohm (stands for the brake transistor on the board)', dict(volts=1.5, ohm=3.3))):
        q = []
        for o0 in (20, 70, 130):
            t, w, _ = run(o0, 0.0, lambda o: 0.0, 99, **k)
            v = w * P.rate(0) / 2 / 1000
            q.append((o0, round(t, 2), round(v * 1000), round(.5 * J * w ** 2 / 2 + .5 * M_FIN * v ** 2, 2)))
        res[nm] = q
        print(f'  power lost, {nm}: ' + '; '.join(f'from {o} mm {t} s, {v} mm/s and {e} J per finger' for o, t, v, e in q))
    print('  parked: nothing moves. The board team finds 49 to 78 mm/s and 0.9 to 1.2 s for its brake transistor (their simulation, not tested). If the 24 V stay on and only the driver lets go, the second line counts: the firmware must never switch the motor off with an open hand, it parks first')
    out['power_loss'] = res
    # crash into the rubber strips at full motor speed
    Ek = .5 * J * wn ** 2
    out['crash_J'] = Ek
    for n, q in out['stop_fast'].items():
        out[f'crash_N_{n}'] = q[1]
    print(f'  full speed ({C.AK45["noload_rpm"]:.0f} rpm, {Ek:.2f} J) into the rubber at the ends: see ENDS OF THE GROOVES. In normal work the firmware stops before the ends and finds them once, slowly, with 0.3 N m')


# ================================================================ heat
def heat(out):
    """three bodies: motor, metal plates (motor plate and cam), printed body. All losses go into the motor"""
    cm = (262 * .6, 16 * .9 + 70 * .9, 330 * 1.2)                           # J/K: motor (spec), aluminium, printed body near the motor
    g_mp = 6.0                                                              # W/K motor to plate, metal to metal over a ring of 6 cm2
    g_mb = .0097 * (.027 / .004 + 5.5)                                      # motor skin to the shell: 97 cm2 over about 4 mm of air plus radiation
    g_pb = .0145 * (.027 / .003 + 5.5)                                      # plate and cam to the shell: 145 cm2 over about 3 mm
    g_ba = 1 / (1 / (.036 * 10.5) + .0026 / (.30 * .030))                   # shell wall and outside, 360 cm2, 10.5 W/m2K still air plus radiation
    g_strap = 0.0

    def go(P_of_t, t_end, dt=2.0, T0=(25., 25., 25.), u=1.0):
        a, b, c = T0
        mx = 0
        t = 0
        while t < t_end:
            p = P_of_t(t)
            qmp, qmb, qpb, qba = g_mp * (a - b), u * g_mb * (a - c), u * g_pb * (b - c), u * g_ba * (c - 25)
            a += (p - qmp - qmb) / cm[0] * dt
            b += (qmp - qpb - g_strap * (b - 35)) / cm[1] * dt
            c += (qmb + qpb - qba) / cm[2] * dt
            t += dt
            mx = max(mx, a)
        return a, b, c, mx
    watt = lambda T: C.ak45_hold(T)['watt'] - C.AK45['standby_w'] + .8      # of the 1.5 W standby about half stays in the motor (assumed)
    print(f'\nHEAT, motor 262 g at 0.6 J/gK, conductances motor to shell {g_mb + g_pb:.2f}, shell to room {g_ba:.2f} W/K (assumed from areas), room 25 C, limit 60 C')
    row(('hold torque', 12), ('loss W', 7), ('amps', 5), ('motor C', 8), ('motor plate C', 13), ('shell C', 8), ('minutes to 60 C', 15))
    for T in (.8, 1.0, 1.1, 1.2, 1.3, 1.5, 2.43):
        a, b, c, _ = go(lambda t: watt(T), 5 * 3600)
        tt = next((n for n in range(1, 400) if go(lambda t: watt(T), n * 60, 4.0)[0] > 60), None)
        row((f'{T} N m', 12), (f'{watt(T):.1f}', 7), (C.ak45_hold(T)['amp'], 5), (f'{a:.0f}', 8), (f'{b:.0f}', 13), (f'{c:.0f}', 8), (tt or '-', 15))
    def ever(u):
        lo, hi = .5, 2.5
        for _ in range(12):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if go(lambda t: watt(m), 5 * 3600, 5.0, u=u)[0] < 60 else (lo, m)
        return lo
    lo, safe = ever(1.0), ever(.75)
    pulse = go(lambda t: watt(2.43) if t % 1200 < 300 else watt(.2), 6 * 1200)[3]
    print(f'  for ever at 60 C: {lo:.2f} N m; {safe:.2f} N m if the heat finds its way out 25 % worse than assumed: this goes to the firmware. 2.43 N m for 5 minutes out of 20: peaks at {pulse:.0f} C')
    warm = go(lambda t: watt(1.0), 5 * 3600, 5.0, u=.75)[:3]
    t243 = next((n for n in range(5, 4000, 5) if go(lambda t: watt(2.43), n, 1.0, warm, u=.75)[0] > 60), None)
    # a hold needs less than the rising torque: friction helps
    hold70 = max((70 - P.spring_pad(o)) * P.rate(o) / 1000 for o in OPS)
    print(f'  70 N need {hold70 / P.EFF:.2f} N m while closing and about {hold70 * P.EFF:.2f} N m to stay; 2.43 N m on top of a warm motor (1.0 N m for ever) for {t243} s, also with 25 % reserve. The AK45 reports its own temperature: the firmware should use that first')
    out.update(heat_for_ever_Nm=safe, heat_for_ever_nominal_Nm=lo, heat_pulse_C=pulse, hold_70N_Nm=(hold70 / P.EFF, hold70 * P.EFF), short_243_s=t243)


def geometry(out):
    a, b = P.groove(1, 300), P.groove(-1, 300)
    wall = min(math.dist(p, q) for p in a for q in b) - P.GROOVE_W
    seats = [P.seat_z(o) for o in range(0, 141, 2)]
    print(f'GEOMETRY arms {P.TH_C:.1f} to {P.TH_O:.1f} deg, finger seat {P.SEAT_Z:.1f}, fingertip {P.TIP_Z:.1f} closed; it rises to {max(seats) + 62:.1f} and falls to {min(seats) + 62:.1f}')
    print(f'  cam: {P.PHI:.1f} deg from closed to 140 mm, then {P.PARK:.0f} deg parking (the last 8 deg before it move the jaws only {140 - P.opening(P.PHI - 8):.2f} mm), over-travel {P.OVER_USE} mm = {-P.phi(-P.OVER_USE):.1f} deg; motor turn used {P.PHI + P.PARK - P.phi(-P.OVER_USE):.1f} deg (goal under 330)')
    print(f'  disc dia {2 * P.CAM_R:.1f}, wall between the grooves {wall:.2f}, outer wall {P.CAM_R - P.GROOVE_W / 2 - max(math.hypot(*q) for q in a + b):.2f}, sharpest bend of a path {min(abs(groove(o, s)["rho"]) for o in range(0, 140, 2) for s in (1, -1)):.1f} (roller 6.5, cutter 12 mm fits), groove {P.GROOVE_W} drawn and ordered +0.05/0, 13.05 to 13.10 after hard anodising 0.05')
    out.update(turn_deg=P.PHI + P.PARK - P.phi(-P.OVER_USE), wall_between=wall)


def main():
    out = {}
    geometry(out); cam_table(out); one_table(out); play_table(out); give_table(out); side_table(out); stops(out); strength(out); screws(out)
    E = spring(out)
    moving(out, E); heat(out)
    print('\nPRINTED TRIAL CAM (PET-CF, same file): take the springs out, no more than 0.3 N m, no finger pads on a hard part')
    F = one_finger(60, .3, 1)[1] - roller_load(60, 1, P.spring_pad(60))
    print(f'  one roller then pushes with {F:.0f} N, contact pressure {math.sqrt(F * E_P / .85 / 6.5 / (pi * B_ROLL)):.0f} MPa of about 60 the plastic can take')
    return out


def write_json(out, path=os.path.join(HERE, 'motion.json')):
    n = 53
    f0, f1 = P.phi(-P.OVER_USE), P.PHI
    curve = []
    for i in range(n):
        f = f0 + (f1 - f0) * i / (n - 1)
        o = P.opening(f)
        curve.append([round(f, 2), round(o, 4), round(P.rate(o), 3), round(P.spring_pad(o), 2), round(P.SEAT_Z - P.seat_z(o), 2)])
    t = out['heat_for_ever_Nm']
    wait = max(o for o, v in out['hold_open'][:135] if all(q <= t for p, q in out['hold_open'][:o + 1]))
    long_N = [[float(o), round(math.floor(min(P.pad_force(o, math.floor(t * 20) / 20), GRIP_LONG, GRIP_LONG_WIDE[1] if o >= GRIP_LONG_WIDE[0] else 1e9) * 10) / 10, 1)] for o in (0, 20, 40, 60, 80, 105, 110, 134)]
    long_N += [[float(o), round(math.floor(P.spring_pad(o) * 10) / 10, 1)] for o in (136, 140)]
    d = dict(gripper='link', name='OLGA Link', source='mechanical/link/calc.py', opening=[0.0, 140.0], opening_soft=-P.OVER_USE, curve=curve,
             curve_columns=['motor_deg', 'opening_mm', 'opening_mm_per_rad', 'spring_N', 'tip_drop_mm'],
             park=dict(motor_deg=round(P.PHI + P.PARK * .6, 1), opening_mm=140.0, stays_without_power=True, from_deg=round(P.PHI, 1), to_deg=round(P.PHI + P.PARK, 1)),
             stops=dict(closed_deg=round(P.PHI_MIN + deg(P.RUBBER / 36.0), 1), open_deg=round(P.PHI_MAX - deg(P.RUBBER / math.hypot(P.roller(P.TH_O)[0], P.roller(P.TH_O)[1] - P.MZ)), 1)), opens_with_positive_motor=True,
             loss=dict(efficiency=P.EFF, drag_Nm=DRAG), torque_limit=[[float(o), round(max(math.floor(v * 100) / 100, .3), 2)] for o, v in out['torque_cap']],
             torque_limit_why=f'closing: protects the metal parts. One finger alone may carry the whole motor, its 695 roller then gets {C0_695 / S0:.0f} N (static rating {C0_695:.0f} N / {S0}). It does not protect the printed parts, see torque_100N_on_one_finger. 0.30 N m is the floor, enough to leave the parking place',
             torque_100N_on_one_finger=[[float(o), round(math.floor(v * 100) / 100, 2)] for o, v in out['torque_one']],
             torque_100N_on_one_finger_why='no limit of the firmware (homing and leaving the parking place need more), a number for programs: while only ONE finger touches, this torque puts 100 N on its tip, springs included. The printed parts are inside our limit up to about 85 N, and begin to bend for good at about 270 N. So touch first with 30 N or less, grip harder only when the part stands free between both fingers',
             wait_opening_mm=float(wait // 5 * 5), wait_opening_why='widest opening the motor may hold against the springs all the time, friction not counted. Or wait parked at 140 mm, that needs no torque',
             near_the_stops=dict(before_closed_mm=STOP['before_mm'], before_groove_end_deg=STOP['before_deg'], max_rpm=STOP['rpm'], max_Nm=STOP['Nm']['closed'], max_Nm_open_end=STOP['Nm']['open'], homing_rpm=STOP['home_rpm'],
                                 why=f'a wrong command or a lost zero then only squeezes the rubber strips: at most {max(q[2] for q in out["stop_slow"].values()):.1f} N m at the gear and {max(q[1] for q in out["stop_slow"].values()):.0f} N on a roller. With 150 rpm it would be {out["stop_fast_J"]:.2f} J, {out["stop_fast"]["closed"][2]:.0f} N m at the closed end and {out["stop_fast"]["open"][1]:.0f} N on a roller at the open end. The gear may see {GEAR_PEAK:.0f} N m, the roller {C0_695:.0f} N. torque_limit is lower in some places, then that one counts. The way into the parking place stays as it is'),
             torque_limit_opening=[[float(o), round(max(math.floor(v * 100) / 100, .3), 2)] for o, v in out['torque_cap_opening']],
             grip=dict(max_N=GRIP_MAX, motor_grips_up_to_mm=GRIP_TO, why='wider open the cam ramps down to its parking place, there only the springs grip', long_N=long_N,
                      long_why=f'force one finger may hold for hours, the smallest of three: what the motor can close with at its heat limit of {math.floor(t * 20) / 20:.2f} N m, {GRIP_LONG:.0f} N, and {GRIP_LONG_WIDE[1]:.0f} N from {GRIP_LONG_WIDE[0]:.0f} mm on (plastic creeps). Over our own limit for the plastic round the glued pins of the outer arms: 50 N, or 35 N above 70 mm, would stay inside. Wider than {GRIP_TO:.0f} mm only the springs. A reason to warn, not to let go'),
             heat=dict(for_ever_Nm=round(math.floor(t * 20) / 20, 2), short_after_Nm=1.0, short=[[2.43, float(out['short_243_s'] or 0)]], why='motor skin 60 C at 25 C room, simple calculated model'),
             play_mm=round(out['play_no_springs'][0], 2), play_note='one fingertip, typical, both ways added, when the springs do not press. With the springs pressing it is ' + f'{out["play_typical_high"][0]:.2f}',
             stiffness_N_mm=[[float(o), round(50 / t, 0)] for o, t in out['give_rows']], stiffness_note='one fingertip against the motor that holds, printed finger included, calculated for 50 N',
             moving_mass_g=dict(each_finger_side=M_FIN * 1000), motor_inertia_note='AK45-10 rotor 157.33 g cm2 (CubeMars data sheet) x 10 x 10', output_inertia_kgm2=round(J_ROT + J_CAM, 6),
             tip_height_closed=round(P.TIP_Z, 1), measured=False)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        s = json.dumps(d, indent=1)
        f.write(re_rows(s) + '\n')
    print('written', path)


def re_rows(s):
    """number rows of the lists on one line"""
    import re
    return re.sub(r'\[\s+((?:-?[\d.]+,\s+)*-?[\d.]+)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)) + ']', s)


if __name__ == '__main__':
    r = main()
    if '--json' in sys.argv:
        write_json(r)
