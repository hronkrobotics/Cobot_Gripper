"""OLGA Rail, owner RAIL DRIVE: force, springs, play, movement, stress, screws, time, crash, power loss, heat. Everything is calculated, nothing was measured.
    python calc.py          the table
    python calc.py --json   also writes motion.json for firmware, simulation and website (format: ../design/MOTION_JSON.md)
Units mm, N, N m, MPa, degrees, seconds. "maker" = read on a maker page, "assumed" = our own guess, "FE" = finite elements (fem_jaw.py, fem_body.py; run them first)."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DES = os.path.join(os.path.dirname(HERE), 'design')
sys.path[:0] = [HERE, os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import params as P                                   # noqa: E402
_ours = sys.modules.pop('params')                    # the drive study imports its own params.py
sys.path[1:1] = [os.path.join(DES, 'drive_study'), DES]
import common as C                                   # noqa: E402
sys.modules['params'] = _ours

pi, sqrt = math.pi, math.sqrt
R = P.RP                                             # mm
EFF = 0.95                                           # pinion and racks (drive study)
RAIL_DRAG = 1.5                                      # N per jaw, two preloaded blocks with their wipers (assumed, 1 to 2)
BACK = C.AK45['backdrive']                           # 0.1 N m (maker)
OPS = (0, 35, 70, 105, 140)
PAD_Z = P.TIP_Z - 5                                  # grip force acts 5 below the tip
RACK_MID = sum(P.RACK_Z) / 2
SPAN = P.BLK_X[1] - P.BLK_X[0]
DEEP = P.JAW_Y[0] - P.BLK_PROUD + 8 - (P.JAW_Y[1])                     # how far the M3 x 8 goes into the block when no shim lies there
NEAR = dict(mm=5, rpm=30, Nm=2.4, homing_rpm=10)                       # rule for the last millimetres before both stops
FE = {}
for _n in ('fem_jaw_0', 'fem_jaw_140', 'fem_side_140', 'fem_local_open', 'fem_local_closed'):
    _f = os.path.join(HERE, 'shots', _n + '.json')
    if os.path.exists(_f):
        FE[_n] = json.load(open(_f, encoding='utf8'))['cases']


def head(t):
    print('\n' + t)


def line(name, *text):
    print(f'  {name:26s} ' + ' '.join(str(t) for t in text))


# ================================================================ springs
G_ST = 79300.0
SUT = {'K44': 1783 / 1.1938 ** .19, 'K17': 2211 / .889 ** .145}          # tensile strength of the wire, lower of the usual spring steels (textbook formula)


def spring(k):
    """one coil of the pair: rate, forces, stress, life. The free coils sit between the last ridges of the two plugs"""
    q, u = P.SPR[k], P.PLUG
    D, d, a = q['od'] - q['d'], q['d'], q['active']
    rate = G_ST * d ** 4 / (8 * D ** 3 * (a / d))
    held = 2 * u['turns'] * (u['p1'] if k == 'K44' else u['p2']) + (0 if k == 'K44' else 2 * u['l1'])
    F = lambda o: q['fi'] + rate * (P.SPR_L + o / 2 - held - a)
    c = D / d
    w = (4 * c - 1) / (4 * c - 4) + .615 / c
    tau = lambda f: 8 * f * D / (pi * d ** 3) * w
    return dict(k=k, rate=rate, F=F, tau=tau, cut=a + 2 * u['turns'] * d, held=held, a=a, d=d, coils=round((a + 2 * u['turns'] * d) / d), solid=held + a, D=D)


def life(t1, t2, k):
    """Goodman line for a coil that is not shot peened (Zimmerli data): use of the endless limit, and full strokes if it is above 1"""
    su = .67 * SUT[k]
    se = 241 / (1 - 379 / su)
    a, m = (t2 - t1) / 2, (t2 + t1) / 2
    use = a / se + m / su
    if use <= 1:
        return use, None
    rev = a / (1 - m / su)
    b = math.log10(.9 * su / se) / 3
    return use, 1e6 * (se / rev) ** (1 / b)


S = {k: spring(k) for k in ('K44', 'K17')}
F_spr = lambda o: S['K44']['F'](o) + S['K17']['F'](o)
rack = lambda T: C.rack_force(T, R, EFF)
pad = lambda T, o: rack(T) + F_spr(o) - RAIL_DRAG


def springs(out):
    head('SPRINGS, per jaw one 9664K44 outside and one 9664K17 inside (McMaster)')
    for k, q in S.items():
        f = [q['F'](o) for o in (0, 70, 140)]
        t = [q['tau'](x) for x in f]
        use, n = life(t[0], t[2], k)
        line(f'9664{k}', f"cut {q['cut']:.0f} mm = {q['coils']} coils, {q['rate']:.3f} N/mm, {f[0]:.1f} / {f[1]:.1f} / {f[2]:.1f} N closed / half / open, wire {t[0]:.0f} to {t[2]:.0f} MPa,",
             f"{'endless on paper' if n is None else f'{n:.2g} full strokes'} (use of the limit {use:.2f})")
        out['life_' + k] = n or 1e9
        out['use_' + k] = use
        out['cut_' + k] = q['cut']
    a = [F_spr(o) for o in (0, 70, 140)]
    line('both together', f'{a[0]:.1f} / {a[1]:.1f} / {a[2]:.1f} N per jaw')
    s = max(q['solid'] for q in S.values())
    line('mounting', f"the pair is {s:.1f} long without load, {P.SPR_L:.1f} mounted. The M3 x 20 pulls the last {P.SPR_L - s:.1f} mm, starting at {S['K44']['F'](2 * (s - P.SPR_L)):.0f} N.",
         f"In its thread from the first turn: {20 - 4.5 - (P.SPR_L - s):.1f} mm")
    line('one coil more or less', f"on the K44: {abs(P.SPR['K44']['active'] / P.SPR['K44']['d'] * S['K44']['rate'] * (1 / (P.SPR['K44']['active'] / P.SPR['K44']['d'] - 1) - 1 / (P.SPR['K44']['active'] / P.SPR['K44']['d'])) * (P.SPR_L - S['K44']['held'] - S['K44']['a']) + S['K44']['rate'] * S['K44']['d']):.1f} N closed. That is how the force is trimmed")
    for k, q in S.items():
        o = 'K17' if k == 'K44' else 'K44'
        line(f'if the {k} breaks', f"{S[o]['F'](0):.1f} N closed and {S[o]['F'](140):.1f} open are left on that jaw; the broken coil stays on the other spring in the closed channel")
    out['spring_N'] = a


# ================================================================ force
def force(out):
    head('PAD FORCE, N per finger, motor and springs together, rail friction taken off')
    print('  opening mm        ' + ''.join(f'{o:8.0f}' for o in OPS))
    for T, n in ((1.5, 'normal'), (2.43, 'short'), (4.4, '1 second')):
        print(f'  {T:4.2f} N m {n:9s}' + ''.join(f'{pad(T, o):8.0f}' for o in OPS))
        out[f'pad_{T}'] = [pad(T, o) for o in (0, 70, 140)]
    print('  no power          ' + ''.join(f'{F_spr(o):8.1f}' for o in OPS) + '   (what is held stays held)')
    print('  smallest clean    ' + ''.join(f'{1.5 * (BACK * 500 / R + RAIL_DRAG) + .1 * F_spr(o):8.1f}' for o in OPS) + '   (1.5 x friction + 10 % of the spring force that the motor carries)')
    to = [2 * (F_spr(o) + RAIL_DRAG) * R / 1000 / EFF for o in OPS]
    print('  N m to pull open  ' + ''.join(f'{t:8.2f}' for t in to))
    print('  N m to stay there ' + ''.join(f'{max(0, 2 * (F_spr(o) - RAIL_DRAG) * R / 1000 * EFF - BACK):8.2f}' for o in OPS) + '   (friction helps)')
    T70 = (70 - F_spr(0) + RAIL_DRAG) / rack(1)
    line('70 N closed', f'{T70:.2f} N m')
    line('closes by itself', f'{F_spr(0) - RAIL_DRAG - BACK * 500 / R:.1f} N are left at the pads after friction when it closes without power')
    out.update(open_torque=to[-1], T70=T70, floor=1.5 * (BACK * 500 / R + RAIL_DRAG) + .1 * F_spr(0))


# ================================================================ play and movement
def play(out):
    head('PLAY at the fingertip, both ways added (low / typical / high)')
    H = P.TIP_Z - P.RAIL_Z
    cl = (.0, .004, .012)                                                 # clearance of a Z0 block, its own preload takes most of it (assumed)
    grip = [('tilt of the two blocks', *cl, 2 * H / SPAN)]
    drive = [('teeth, shims set as BUILD.md says', .04, .25, .29, 1), ('gearbox of the motor', *[C.rad(a / 60) * R for a in (10, 14, 18)], 1)]
    side = [('roll of the blocks', *cl, 2 * H / 9.0), ('turn about z', *cl, 2 * (P.RAIL_Y - 5) / SPAN)]
    for n, q in (('grip direction, with springs', grip), ('grip direction, no springs', grip + drive), ('sideways', side)):
        w = C.wobble(q)
        line(n, f"{w['p5']:.2f} / {w['p50']:.2f} / {w['p95']:.2f} mm   typical shares {w['typical']}")
        out['play ' + n] = w
    line('springs press the teeth', f'on one side as long as the hand pulls outward with less than {F_spr(0):.0f} N closed, {F_spr(140):.0f} N open. When a grip starts, the motor crosses the play of the teeth, the pad does not move')


# hard finger 62 mm, finite elements of the finger team, common/FINGERS.md: 100 N on the pad moves 0.16 mm, 7.7 MPa along and 3.3 across the layers; 50 N sideways 0.05 mm
FINGER = dict(grip=.16 / 100, side=.05 / 50, along=7.7 / 100, across=3.3 / 100)
F16 = min(16 / FINGER['along'], 8 / FINGER['across'])


def fe(case, key, n='fem_jaw_0'):
    return FE.get(n, {}).get(case, {}).get('stiffness', {}).get(key, {}).get('moves_mm') or 0.0


def moves(out):
    head('MOVEMENT of the fingertip under load, mm (FE where named)')
    f = 50 * FINGER['grip']
    jg = max(fe('grip 100 N', 'pad', n) for n in ('fem_jaw_0', 'fem_jaw_140')) / 2
    js = max(fe('side 100 N, to the rail', 'tip', n) for n in ('fem_jaw_0', 'fem_jaw_140')) / 2
    bs, bg = fe('50 N sideways', 'tip right', 'fem_side_140'), max(fe('grip 100 N', k, 'fem_side_140') for k in ('pad right', 'pad left')) / 2
    gear = 50 / 2 / 9.0 / 14 * 1e-3 * 1.0 + C.rad(1.5 / 60) * R           # teeth 14 N/mm um, gearbox 1.5 arcmin (assumed)
    fs = 50 * FINGER['side']
    line('50 N grip', f'jaw and blocks {jg:.3f} (FE) + body and rails {bg:.3f} (FE) + motor and teeth {gear:.3f} + printed finger {f:.2f} = {jg + bg + gear + f:.2f}')
    out['side_play'] = out['play sideways']['p95']
    line('50 N from the side, open', f'jaw and blocks {js:.3f} (FE) + body and rails {bs:.3f} (FE) + printed finger {fs:.2f} = {js + bs + fs:.2f}, plus up to {out["side_play"]:.1f} of play in the blocks   (limit 1.5)')
    line('10 N from the side, open', f'{(js + bs + fs) / 5:.2f}')
    out.update(flex_grip=jg + bg + gear + f, flex_side=js + bs + fs, flex_jaw_side=js, flex_body_side=bs)


# ================================================================ strength
def worst(n, case, field='von Mises', body='jaw'):
    v = [w['MPa'] for w in FE.get(n, {}).get(case, {}).get('used', {}).get(field, {}).get('free', []) if w['body'].startswith(body)]
    return max(v) if v else 0.0


def strength(out):
    head('STRESS and safety. Jaw: 6061-T6, yields at 276 MPa, we allow 130')
    for c in ('grip 100 N', 'side 100 N, to the rail', 'push 100 N on the tip', 'grip 120 + side 50 N'):
        v = max(worst(n, c) for n in ('fem_jaw_0', 'fem_jaw_140'))
        if v:
            line(c.replace(', to the rail', ''), f'jaw {v:.0f} MPa (FE), safety {276 / v:.1f} against yield')
            out['jaw ' + c] = v
    one = lambda T: T * 1000 * EFF / R
    ze, y = 190 * 2.5, .34                                                # contact and bending factors, steel on steel, 24 teeth against a rack
    for T, n in ((1.5, 'both fingers'), (2.43, 'both fingers')):
        F = rack(T)
        line(f'teeth, {T} N m, {n}', f'{F:.0f} N per mesh, bending {F / 9 / y:.0f} MPa, contact {ze * sqrt(F / 9 / 24):.0f} MPa')
    head('ONE FINGER ALONE takes the whole motor (the other one stands free)')
    # nothing holds the free jaw, so its spring turns the pinion too: the blocked finger gets the motor and BOTH springs. Most of it with the hand wide open
    for T in (1.5, 2.43, 4.4, 7.0):
        F, Fp = one(T) + F_spr(140), one(T) + 2 * F_spr(140)
        s = max(worst(n, 'grip 100 N') * (one(T) + 2 * F_spr(o)) / 100 for n, o in (('fem_jaw_0', 0), ('fem_jaw_140', 140)))
        out[f'one_{T}_jaw'] = s
        M = Fp * (PAD_Z - RACK_MID) / 1000
        line(f'{T} N m, hand open', f'rack {F:.0f} N, pad {Fp:.0f} N (closed {one(T) + 2 * F_spr(0):.0f}), tooth bending {F / 9 / y:.0f} and contact {ze * sqrt(F / 9 / 24):.0f} MPa (hardened, about 300 and 1000 allowed), jaw {s:.0f} MPa, printed finger {FINGER["along"] * Fp:.0f} MPa,',
             f'blocks {M * 1000 / SPAN:.0f} N each of 2550')
        out[f'one_{T}'] = Fp
    line('so', f'the printed finger is the weak part (16 MPa short), then the jaw: at 4.4 N m on one finger only {276 / max(out["one_4.4_jaw"], 1e-9):.1f} against yield, at 2.43 N m {276 / max(out["one_2.43_jaw"], 1e-9):.1f}. So 4.4 is allowed for a second and only when both fingers touch. The firmware moves with 0.8 N m until then')
    head('SCREWS AND JOINTS')
    F1 = one(2.43) + F_spr(140)
    line('rack on the jaw', f'3 x M3 x 12, 5.5 mm in the aluminium. Only {P.JAW_Y[1] - P.RACK_SCREW_Y - 1.5:.2f} mm of metal stand beside the thread, so 0.8 N m and not more: about 1300 N each, friction holds {3 * 1300 * .15:.0f} N, needed {F1:.0f} N at 2.43 N m on one finger. Thread glue 243')
    Ms = 100 * (P.TIP_Z - P.RAIL_Z) / 1000
    line('jaw on the blocks', f'8 x M3 x 8 countersunk, {DEEP - P.SHIM:.1f} mm in the block with one shim, {DEEP:.1f} without, {DEEP + .29:.1f} with the longest allowed screw and no shim (3.0 is the limit of the maker). 100 N sideways: {Ms:.1f} N m, up to {Ms * 1000 / 15 / 2 * .7:.0f} N on one screw (70 % on the near block), preload about 1000 N at 0.8 N m')
    # rail screws: the steel rail (9 x 6.5) twists on the plastic behind it; how far it spreads the roll of one block decides how many screws share it
    GJ = 79000 * 9 * 6.5 ** 3 / 3 * (1 - .63 * 6.5 / 9)
    k_bed = 3500 / 5 * 9 ** 3 / 12                                        # plastic 5 mm deep behind the rail (assumed), per mm of length
    reach = sqrt(GJ / k_bed)
    M_near = Ms * .7 * 1000
    for pitch in (20, 40):
        q = M_near / (2 * reach + 20) * pitch                             # 20 = length on which the block presses
        line(f'rail screws every {pitch} mm', f'the twist of the rail fades over {reach:.0f} mm, one screw answers for {q / 1000:.1f} N m of roll at 100 N sideways; with 700 N preload the rail begins to open at {700 * 9 / 6 / 1000:.2f} and tips at {700 * 4.5 / 1000:.2f} N m')
        out[f'rail_screw_{pitch}'] = q / 1000
    line('blocks', f'100 N sideways: roll {Ms * .7:.1f} N m on the near one of 11.8 static (maker), safety {11.8 / Ms / .7:.1f}. Grip 100 N: {100 * (PAD_Z - RACK_MID) / SPAN:.0f} N on each of 2550')
    line('pinion on the hub', f'retaining compound 638 on 12 x 10 mm: {2430 / 6 / (pi * 12 * 9.5):.1f} MPa at 2.43 N m, {7000 / 6 / (pi * 12 * 9.5):.1f} at 7 N m. On aluminium 638 has about 14 after a day and 17 after three (data sheet of the maker, read by the lead), so after one day it is {14 / (2430 / 6 / (pi * 12 * 9.5)):.0f} and {14 / (7000 / 6 / (pi * 12 * 9.5)):.1f} times enough. No activator, it lowers the end strength')
    f25, f25r = 900, 500                                                  # clamp of M2.5 at 0.45 and 0.25 N m = torque / (0.2 x diameter)
    line('motor on its plate', f'3 x M2.5 x 8 on r {P.RING_R}, head 0.25 proud, tip 4.75 deep. The maker model shows a clear hole for the first 3 mm and 5 mm in all, so only about 1.6 mm of thread: measure it on the motor before the plate is ordered. 0.25 N m and not more (same as OLGA Link, the thread would strip at about 1200 N), about {f25r} N each: friction {3 * f25r * .15 * P.RING_R / 1000:.1f} N m, then the screws themselves')
    line('hub on the motor', f'3 x M2.5 x 8 on r {P.DISC_R}, head 0.1 proud, 5.5 mm in the disc (maker: 6 deep), 0.5 free under the racks: friction {3 * f25 * .15 * P.DISC_R / 1000:.1f} N m, plus the screws in shear: {3 * 3.39 * 300 * P.DISC_R / 1000:.0f} N m')
    line('plate on the shells', f'4 x M3, one on r {math.hypot(*P.MP_SCREWS[1]):.1f}, three on r {math.hypot(*P.MP_SCREW):.1f}, into steel nuts, 0.3 N m, about 500 N each: friction {500 * .2 * sum(math.hypot(*q) for q in P.MP_SCREWS) / 1000:.1f} N m. Under a nut the plastic gets {500 / (.866 * 5.5 ** 2 - pi * 1.8 ** 2):.0f} MPa, that will settle a little: tighten again after a day and after a week. With half of the force left it still holds {250 * .2 * sum(math.hypot(*q) for q in P.MP_SCREWS) / 1000:.1f} N m, the motor gives 2.43 for long and 7 as a peak, then the screw shanks carry too')
    line('nose', f'springs pull with {F_spr(140):.0f} N: two M3, {F_spr(140) * (P.NOSE["y"][1] - P.SPR_Y) / 24:.0f} N extra on them, {F_spr(140) / (P.NOSE_END * 12):.1f} MPa in the end block')
    q = P.PLUG
    line('spring plug', f"outer ridges carry {S['K44']['F'](140):.0f} N on {q['turns']} turns, over about half the way round: {S['K44']['F'](140) / (q['turns'] * pi * 5.15 * .9):.1f} MPa shear across the print layers, 5 allowed for long. Pull every bare plug with its insert once with 80 N, before a spring is on it. Springs: K44 alone 40 N, K17 alone 22 N, the pair 60 N, never more, that would stretch them for good")


# ================================================================ motion
KT = C.AK45['kt']
RPH = (KT / C.AK45['km']) ** 2                       # ohm, from the motor constant (maker)
J = C.AK45['J_rotor'] * 100                          # kg m2 at the output
M_JAW = .213                                         # kg one side from the table (asm.py rail mass): jaw, rack, blocks, nose, screws 158 g, finger 46 g, a third of its springs 9 g


def motion(out):
    head('MOVING')
    m = J / (R / 1000) ** 2 / 2 + M_JAW
    v = 2 * pi * R * 120 / 60
    net_o, net_c = rack(2.43) - F_spr(140) - RAIL_DRAG, rack(2.43) + F_spr(0) - RAIL_DRAG
    to, tc = [C.move_time(70, v, min(5000, a / m * 1000)) for a in (net_o, net_c)]
    line('full stroke', f'{P.motor_deg(140):.1f} degrees of the motor, {v:.0f} mm/s per jaw at 120 rpm, {m:.2f} kg felt at each jaw ({M_JAW} kg of it real): {to:.2f} s open, {tc:.2f} s closed, best case. Plan 0.6 s')
    out.update(time_open=to, time_close=tc, turn=P.motor_deg(140), m_eff=m)
    head('CRASH into the rubber stops, full speed, motor still pushing with 2.43 N m')
    for n, w, area, t in (('open', 150, (P.STOP_OPEN['y'][1] - P.STOP_OPEN['y'][0]) * (P.STOP_OPEN['z'][1] - P.STOP_OPEN['z'][0]), P.STOP_OPEN['x1'] - P.STOP_OPEN_X),
                          ('closed', 150, (P.STOP_CLOSED['y'][1] - P.STOP_CLOSED['y'][0]) * (P.STOP_CLOSED['z'][1] - P.STOP_CLOSED['z'][0]), P.END_IN - P.END_PAD - .1 + P.STOP_CLOSED_X)):      # 0.1 of glue
        vv = 2 * pi * R * w / 60 / 1000
        E = .5 * m * vv ** 2
        x, e, F = 0.0, 0.0, 0.0
        while e < E + (rack(2.43) + (-F_spr(140) if n == 'open' else F_spr(0))) * x / 1000 and x < .8 * t:
            x += .002
            F = 45.0 * area * (x / t) * (1 + 1.5 * x / t)                 # TPU 95A, 45 MPa at small strain, gets stiffer (assumed)
            e += F * .002 / 1000
        line(n, f'{E:.2f} J per jaw at {vv * 1000:.0f} mm/s ({w} rpm, no load speed). {t:.1f} mm of TPU gives {x:.2f} mm, {F:.0f} N, {F / area:.0f} MPa on the wall')
        out['crash_' + n] = (E, F)
    vv = 2 * pi * R * NEAR['rpm'] / 60 / 1000
    E, a = .5 * m * vv ** 2, (P.STOP_OPEN['y'][1] - P.STOP_OPEN['y'][0]) * (P.STOP_OPEN['z'][1] - P.STOP_OPEN['z'][0])
    F0, t = rack(NEAR['Nm']) - F_spr(140), P.STOP_OPEN['x1'] - P.STOP_OPEN_X
    x = e = F = 0.0
    while e < E + F0 * x / 1000 and x < .8 * t:
        x += .002
        F = 45.0 * a * (x / t) * (1 + 1.5 * x / t)
        e += F * .002 / 1000
    line('rule for the firmware', f"in the last {NEAR['mm']} mm before both ends {NEAR['rpm']} rpm and {NEAR['Nm']} N m at most, homing with {NEAR['homing_rpm']} rpm. Then the open stop gets {F:.0f} N instead of {out['crash_open'][1]:.0f}. A full speed hit is more than the peak of the motor (7 N m, 292 N at the rack)")
    out['near_N'] = F
    for n in ('open', 'closed'):
        q = 'fem_local_' + n
        out[f'stop_ok_{n}_N'] = 292 * min(lim / worst(q, '292 N', f, 'shell') for f, lim in (('along layers', 16), ('across layers', 8))) if worst(q, '292 N', 'along layers', 'shell') else float('nan')
    line('plastic behind the stops', f"inside our own limits (16 MPa along, 8 across the layers) up to {out['stop_ok_open_N']:.0f} N at the open stop and {out['stop_ok_closed_N']:.0f} N at the closed one (FE, fem_local.py: one shell alone, cut off. Both shells with the rails take 235 N at the closed stop, simulation/fea/olga), so {F:.0f} N at the open stop are ok")
    line('normal work', 'the firmware slows down before the ends; closed, the pads touch 0.8 mm before the stop')
    head('POWER LOST while wide open, nothing in the way: the springs close the hand')
    for n, volts, ohm in (('motor turns freely', None, None), ('brake resistor works above 26 V', 26.0, 3.3 + RPH), ('motor wires shorted', 0.0, RPH)):
        x, vv, t, dt = 0.0, 0.0, 0.0, 1e-4
        while x < .070 and t < 5:
            w = vv / (R / 1000)
            emf = KT * 10 * w                                             # V, about: torque constant = speed constant
            i = 0.0 if volts is None else max(0.0, (emf - volts) / ohm)
            F = F_spr(140 - 2000 * x) - RAIL_DRAG - (BACK + KT * 10 * i) / (2 * R / 1000)
            vv += F / m * dt
            x += vv * dt
            t += dt
        line(n, f'{t:.2f} s, {vv * 1000:.0f} mm/s at the end, {.5 * m * vv * vv:.2f} J per finger')
        out['loss_' + n] = (t, vv * 1000, .5 * m * vv * vv)
    line('so', 'keep fingers out. The board has a brake for this case, it closes the hand in about 0.8 to 1.2 s (calculated by the board team, electrical/olga_board/README.md and tests/protocols/2_brake_and_size.md). A driver that stops while the 24 V stay on is like the second line: nothing brakes more')


# ================================================================ heat
def heat(out):
    head('HEAT, own small model: motor 262 g x 0.6 J/gK, plate, printed body; room 25 C, limit 60 C at the plastic')
    gap = .0087 * (.027 / .008 + 5.5)                                     # motor skin 87 cm2 to the shell, 8 mm of air plus radiation
    plate = 2 * .30 * .045 * 1.6 + .0044 * (.027 / .006 + 5.5)            # plate through both cheeks (it touches them with its edge and four ears, counted as 45 mm; plastic 0.30 W/mK, shape factor 1.6 assumed) plus its faces to the air
    room = 1 / (1 / (.040 * 10.5) + .0027 / (.30 * .040))                 # 400 of the 550 cm2 of the body, still air and radiation
    cb = 300 * 1.2
    watt = lambda T: C.ak45_hold(T)['watt'] - C.AK45['standby_w'] + .8

    def go(P_of, t_end, T0=(25., 25.), u=1.0, dt=4.0):
        a, b, mx, t = *T0, 0.0, 0.0
        while t < t_end:
            q1, q2 = u * (gap + plate) * (a - b), u * room * (b - 25)
            a += (P_of(t) - q1) / (262 * .6 + 17) * dt
            b += (q1 - q2) / cb * dt
            t += dt
            mx = max(mx, a)
        return a, b, mx
    line('ways out', f'motor to body {gap + plate:.2f} W/K, body to room {room:.2f} W/K (from areas, assumed)')

    def ever(u):
        lo, hi = .4, 2.5
        for _ in range(12):
            q = (lo + hi) / 2
            lo, hi = (q, hi) if go(lambda t: watt(q), 5 * 3600, u=u)[0] < 60 else (lo, q)
        return lo
    for T in (1.0, 1.25, 1.5, 2.43):
        a, b, _ = go(lambda t: watt(T), 5 * 3600)
        tt = next((n for n in range(1, 400) if go(lambda t: watt(T), n * 60)[0] > 60), None)
        line(f'{T} N m for ever', f'{watt(T):.1f} W, motor and plate {a:.0f} C, body {b:.0f} C' + (f', 60 C after {tt} minutes' if tt else ''))
    lo, safe = ever(1.0), ever(.8)
    pulse = go(lambda t: watt(2.43) if t % 1200 < 300 else watt(.3), 6 * 1200)[2]
    warm = go(lambda t: watt(1.0), 5 * 3600, u=.8)[:2]
    s243 = next((n for n in range(5, 3000, 5) if go(lambda t: watt(2.43), n, warm, .8, 1.0)[0] > 60), None)
    line('limit', f'{lo:.2f} N m for ever, {safe:.2f} if the heat finds its way out 20 % worse. 2.43 N m for 5 minutes out of 20 (0.3 between): {pulse:.0f} C at most. 2.43 N m on top of a warm motor: {s243} s')
    # waiting open: the motor carries the springs. Friction may help or not, so it is left out
    wait = max((o for o in range(0, 141) if 2 * F_spr(o) * R / 1000 <= safe), default=0)
    line('waiting open for ever', f'up to {wait} mm (friction not counted). At 140 mm the springs ask for {2 * F_spr(140) * R / 1000:.2f} N m, {max(0, 2 * (F_spr(140) - RAIL_DRAG) * R / 1000 * EFF - BACK):.2f} if friction helps')
    # the picking cycle of the lead: 2.5 s open at 80 to 100 mm, 3 s holding a 40 mm part with 70 N, 1 s moving
    Tw, Tg, Tm = 2 * F_spr(90) * R / 1000, (70 - F_spr(40) + RAIL_DRAG) / rack(1), 1.5
    part = ((2.5, Tw), (3.0, Tg), (1.0, Tm))
    rms = sqrt(sum(t * T * T for t, T in part) / 6.5)
    mean = sum(t * watt(T) for t, T in part) / 6.5
    a, b, _ = go(lambda t: mean, 5 * 3600)
    a2, b2, _ = go(lambda t: mean, 5 * 3600, u=.8)
    line('picking cycle for ever', f'2.5 s open at 90 mm ({Tw:.2f} N m), 3 s holding 40 mm with 70 N ({Tg:.2f}), 1 s moving ({Tm} assumed): {rms:.2f} N m effective, limit {lo:.2f} ({safe:.2f} careful). Motor {a:.0f} C, {a2:.0f} C if the heat gets out 20 % worse')
    o_ok = max((o for o in range(20, 141) if sum(t * T * T for t, T in ((2.5, 2 * F_spr(o) * R / 1000), (3.0, Tg), (1.0, Tm))) / 6.5 <= safe ** 2), default=0)
    line('', f'the same cycle fits the careful limit when the hand waits at {o_ok} mm or less' if o_ok else 'the careful limit is not reached at any opening')
    out.update(wait_mm=wait, cycle_rms=rms, cycle_C=(a, a2), cycle_open_ok=o_ok)
    line('that is', f'{pad(safe, 0):.0f} N closed and {pad(safe, 140):.0f} N open for ever. The motor reports its own temperature: the firmware uses that first')
    out.update(ever=lo, ever_safe=safe, pulse_C=pulse, s243=s243)


def care(out):
    head('SETTING THE GEAR PLAY AND LOOKING AFTER IT')
    line('one shim 0.1 mm', f'moves the rack 0.1 mm toward the pinion and takes {2 * .1 * math.tan(C.rad(20)):.2f} mm of play out of the teeth')
    line('how to set it', 'springs still out, motor unit in: begin with one shim on every block screw. Push the jaw by hand over the whole stroke. Rough or heavy anywhere: take the shims of that jaw out. Rack rattles: add one more on all eight screws')
    n = 100e6 / (2 * 70)
    line('rails', f'a thin film of lithium grease or light oil in the two running grooves. Usual advice of rail makers is every 100 km, that is {n:.1g} full strokes; once a year is simpler. Way in: open the hand, push the deck out sideways')
    line('springs', 'change them after 400,000 full strokes, long before the number above. Keep one spare set')
    line('tighten again', 'after one day and after one week: rail screws 0.3 N m, motor plate 0.3, side M4 1.0 by hand key, spring plugs 0.4. Plastic settles under a screw')
    line('racks and pinion', 'a little grease with a brush when the hand is built and whenever the motor unit is out: then the teeth of both racks are free to see from below')


def need(o, F=100):
    """motor torque for this force on both pads, N m"""
    return (F - F_spr(o) + RAIL_DRAG) / rack(1)


def write_json(out, path=os.path.join(HERE, 'motion.json')):
    n = 57
    o0, o1 = -.5, 140.0
    curve = []
    for i in range(n):
        o = o0 + (o1 - o0) * i / (n - 1)
        curve.append([round(P.motor_deg(o), 3), round(o, 3), round(2 * R, 3), round(F_spr(o), 2), 0.0])
    # one finger alone: the printed finger may see 16 MPa for a short time. It gets the motor and both springs, see strength()
    OPL = (0, 20, 40, 60, 80, 100, 120, 140)
    lim = [[float(o), round(min(2.43, max(.3, (F16 - 2 * F_spr(o)) * R / 1000 / EFF)), 2)] for o in OPL]
    ever = math.floor(out['ever_safe'] * 20) / 20
    long = [[float(o), math.floor(10 * min(80, pad(ever, o))) / 10] for o in OPL]
    d = dict(gripper='rail', name='OLGA Rail', source='mechanical/rail/calc.py', opening=[0.0, 140.0], opening_soft=o0, curve=curve,
             curve_columns=['motor_deg', 'opening_mm', 'opening_mm_per_rad', 'spring_N', 'tip_drop_mm'], park=None,
             stops=dict(closed_deg=round(P.motor_deg(2 * (P.JAW_X[0] - P.STOP_CLOSED_X) * -1), 2), open_deg=round(P.motor_deg(140 + .6), 2)), opens_with_positive_motor=True,
             opens_note='seen from the fingertips the pinion turns clockwise when the hand opens; check the sign of the motor once with the springs out',
             loss=dict(efficiency=EFF, drag_Nm=round(BACK + 2 * RAIL_DRAG * R / 1000, 3)), torque_limit=[[float(o), 2.43] for o in (0, 70, 140)],
             torque_limit_why=f'metal parts, one finger alone included: teeth, jaw, blocks and screws take it, the jaw with a safety of {276 / max(out["one_2.43_jaw"], 1e-9):.1f} against yield; 4.4 N m for a second only when both fingers touch', torque_limit_one_printed_finger=lim,
             torque_limit_one_printed_finger_why=f'one printed finger alone may see about {F16:.0f} N (16 MPa, PET-CF, short). A finger that is blocked alone gets the motor and both springs: the spring of the free jaw pushes on it through pinion and racks. The firmware always uses this limit, it can not know if one finger is alone. 100 N with both fingers need {need(0):.2f} N m closed and {need(140):.2f} open, so a closed hand stops a little below 100 N',
             grip=dict(max_N=100.0, long_N=long, long_why=f'force one finger may hold for hours, the smaller one of two: what the motor holds with {ever:.2f} N m (heat, simple calculated model) and 80 N for the printed finger (common/FINGERS.md)'),
             wait_opening_mm=float(out['wait_mm'] // 5 * 5), wait_opening_why='widest opening the motor may hold against the springs for ever, friction not counted',
             heat=dict(for_ever_Nm=ever, short=[[2.43, float(out['s243'])], [4.4, 1.0]], short_after_Nm=.84, why='plastic at the motor 60 C at 25 C room, simple calculated model. The time for 2.43 N m was calculated from a motor warm from 1.0 N m for ever, 0.84 is the choice of the firmware team'),
             near_the_stops=NEAR | dict(why=f"calculated: at full speed and full torque a jaw hits a rubber stop with {out['crash_open'][1]:.0f} N. The plastic behind it is inside our own limits up to about {out['stop_ok_open_N'] // 5 * 5:.0f} N at the open end and 235 N at the closed end. With this rule the open stop gets {out['near_N']:.0f} N. The closed stop gets up to 280 N, because the springs push along, but only from a hand without fingers and a program that keeps pushing. Our firmware lets go when the hand closes on nothing: 24 to 116 N in the simulation. Your own program for a hand without fingers: 1.8 N m at most, better 1.5 (simulation/experiments/rail)"),
             give_side_50N_mm=round(out['flex_side'], 2), give_side_note=f"hand open, 50 N across, jaw + body + printed finger, calculated; add up to {out['side_play']:.1f} mm of play",
             play_mm=round(out['play grip direction, no springs']['p50'], 2), play_note=f"one fingertip, typical, both ways added, when the springs do not press. With the springs pressing it is {out['play grip direction, with springs']['p50']:.2f}",
             stiffness_N_mm=[[float(o), round(50 / out['flex_grip'], 0)] for o in (0, 140)], stiffness_note='one fingertip against the motor that holds, printed finger included, calculated for 50 N',
             moving_mass_g=dict(each_finger_side=round(M_JAW * 1000)), motor_inertia_note='AK45-10 rotor 157.33 g cm2 (CubeMars data sheet) x 10 x 10', output_inertia_kgm2=round(J, 6),
             tip_height_closed=P.TIP_Z, measured=False)
    if 'mass' in out:
        d.update(mass_g=round(out['mass'][0], 0), centre_of_mass=out['mass'][1])
    s = json.dumps(d, indent=1)
    import re
    s = re.sub(r'\[\s+(-?[\d.]+(?:,\s+-?[\d.]+)*)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)) + ']', s)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(s + '\n')
    print('\nwritten', path)


def main():
    out = {}
    print(f'OLGA RAIL. Pinion pitch radius {R}, motor turn {P.motor_deg(140):.1f} degrees for 140 mm, fingertip at {P.TIP_Z}')
    springs(out); force(out); play(out); moves(out); strength(out); motion(out); heat(out); care(out)
    return out


if __name__ == '__main__':
    o = main()
    if '--json' in sys.argv:
        try:
            import asm
            o['mass'] = asm.Asm('rail').mass(0)['TOTAL']
        except Exception as e:
            print('no mass:', e)
        write_json(o)
