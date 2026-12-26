"""Keep the grip when the power fails, rail gripper and arm gripper. Prints every number used in ../hold.md.
Run: python docs/studies/scripts/hold_calc.py        Units mm, N, N m, MPa, degrees. All calculated from catalogue data seen 2026-12-25; nothing was measured."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, '../../../mechanical/design')             # common.py and arms.py, the shared formulas of the studies
sys.path[:0] = [HERE, os.path.join(DESIGN, 'drive_study'), os.path.join(DESIGN, 'arm_study')]
from common import ak45_hold, AK45, SUPPLY_V      # noqa: E402
import arms                                      # noqa: E402

IN, LB, LBIN = 25.4, 4.44822, 0.175127
R_PIN, TRAVEL, F_NEED = 12.0, 70.0, 25.0
G_ST, E_ST = 79300.0, 203000.0
SSA, SSM = 241.0, 379.0                          # Zimmerli, not shot peened, endless life (amesweb.info)


# ---- springs ---------------------------------------------------------------
def uts(d, grade):
    """tensile strength MPa from wire size, the usual textbook fits. music = ASTM A228, hard = hard drawn A227 (the weaker guess)"""
    A, m = dict(music=(2211, 0.145), hard=(1783, 0.190))[grade]
    return A / d ** m


def shear(F, D, d):
    C = D / d
    return ((4 * C - 1) / (4 * C - 4) + 0.615 / C) * 8 * F * D / (math.pi * d ** 3)


def fatigue(F1, F2, D, d, grade):
    """highest shear stress, its share of the tensile strength, and the Goodman safety against endless life"""
    t1, t2, S = shear(F1, D, d), shear(F2, D, d), uts(d, grade)
    a, m, Ssu = (t2 - t1) / 2, (t2 + t1) / 2, 0.67 * S
    return t2, t2 / S, 1 / (a * (1 - SSM / Ssu) / SSA + m / Ssu)


def comp(name, free, od, wire, L_max, F_max, rate, need, stroke, n=1, grade='music', cut=None):
    """catalogue spring in inch / lb. need = force of ONE spring at its longest. cut = shorter length in mm for cut-to-length stock"""
    k, L0, Lm = rate * LBIN, free * IN, L_max * IN
    if cut:
        k, Lm, L0 = k * L0 / cut, Lm * cut / L0, cut
    d, D = wire * IN, (od - wire) * IN
    x1 = need / k
    F2 = need + k * stroke
    t2, share, nf = fatigue(need, F2, D, d, grade)
    return dict(name=name, n=n, k=k, F1=need, F2=F2, Fmax=F_max * LB, L1=L0 - x1, L2=L0 - x1 - stroke, Lmin=Lm, od=od * IN, id=(od - 2 * wire) * IN,
                tau=t2, share=share, nf=nf, ok=F2 <= F_max * LB and L0 - x1 - stroke >= Lm)


def line(r):
    print(f"  {r['name']:26s} x{r['n']}  k {r['k']:.3f}  F {r['F1']:5.1f} -> {r['F2']:5.1f} (max {r['Fmax']:5.1f})  L {r['L1']:5.1f} -> {r['L2']:5.1f} (min {r['Lmin']:5.1f})"
          f"  OD {r['od']:.1f} ID {r['id']:.1f}  shear {r['tau']:.0f} MPa = {100 * r['share']:.0f} % UTS  Goodman {r['nf']:.2f}  {'fits' if r['ok'] else 'OVER RATING'}")


def torque_pin(F):
    return 2 * F * R_PIN / 1000


print('=== A. RAIL GRIPPER: 25 N per jaw =', torque_pin(F_NEED), 'N m on the pinion, turn', round(math.degrees(TRAVEL / R_PIN)), 'deg')
print('energy that must be stored per opening, both jaws at 25 N:', round(2 * F_NEED * TRAVEL / 1000, 2), 'J')


def ext(gap, od=15.875, d=1.6, rate_len=0.22 * LB / IN * 914.4, Fi=2.32 * LB, grade='hard', need=F_NEED, stroke=TRAVEL):
    """extension spring cut from stock, no hooks: a threaded plug holds three coils at each end. gap = coil start to coil start with the jaws closed.
    default McMaster 9664K27: OD 0.625, wire 0.063 in, 36 in long, 0.22 lbf/in, starts to open at 2.32 lbf"""
    act = gap - 6 * d
    Lc = act / (1 + (need - Fi) / rate_len)
    k = rate_len / Lc
    t2, share, nf = fatigue(need, need + k * stroke, od - d, d, grade)
    return dict(gap=gap, cut=Lc + 6 * d, k=k, F1=need, F2=need + k * stroke, tau=t2, share=share, nf=nf)


print('\nA0. RAIL PICK: extension spring stock McMaster 9664K27, one per jaw, threaded plugs instead of hooks (steel grade not named, weaker wire assumed)')
for gap in (85, 100, 115, 130):
    e = ext(gap)
    print(f"  anchors {gap} -> {gap + 70:.0f} mm apart: cut {e['cut']:.0f} mm, k {e['k']:.3f}, F {e['F1']:.1f} -> {e['F2']:.1f} N, shear {e['tau']:.0f} MPa = {100 * e['share']:.0f} % UTS, Goodman {e['nf']:.2f}"
          f" (music wire {ext(gap, grade='music')['nf']:.2f}), holds open with {torque_pin(e['F2']):.2f} N m, {ak45_hold(torque_pin(e['F2']))['copper_w']} W copper")
A0 = ext(115)
print('  room in the layout of the study: two dia 17 channels (gap 115) fit at y 29 = 75.2 mm deep; two dia 21 channels for the compression springs need 83 mm (covers not counted)')

print('\nA1. SECOND CHOICE, if the body may be 83 mm deep. Long compression springs on a guide tube, one per jaw (McMaster 11 in cut-to-length stock, steel grade not named, so the weaker wire is assumed)')
STOCK = [('9637K82', .48, .047, 4.99, 6.2, 1.1), ('9637K34', .6, .062, 5.64, 12, 2.3), ('9637K84', .6, .054, 4.82, 8.4, 1.4), ('9637K32', .72, .062, 4.86, 10, 1.7),
         ('9637K31', .781, .062, 3.58, 9.6, 1.3), ('9637K25', .969, .08, 6.45, 15, 3.5), ('9637K24', 1.219, .08, 3.33, 12, 1.7)]
for nm, od, w, Lm, Fm, k in STOCK:
    line(comp(nm, 11, od, w, Lm, Fm, k, F_NEED, TRAVEL, 2, 'hard'))
A1 = comp('9637K31 PICK', 11, .781, .062, 3.58, 9.6, 1.3, F_NEED, TRAVEL, 2, 'hard')
line(comp('9637K31 cut to 260', 11, .781, .062, 3.58, 9.6, 1.3, F_NEED, TRAVEL, 2, 'hard', cut=260))
n_act = G_ST * (.062 * IN) ** 4 / (8 * (.719 * IN) ** 3 * 1.3 * LBIN)
m_sp = n_act * math.pi * .719 * IN * math.pi * (.062 * IN) ** 2 / 4 * 7.85e-3
print(f'  pick: about {n_act:.0f} coils, {m_sp:.0f} g each. If the rate is 10 % low / high at the same set length: {0.9 * F_NEED:.1f} / {1.1 * F_NEED:.1f} N closed, {1.1 * A1["F2"]:.1f} N open at most')
for s in (0, 14, 35, 70):
    F = F_NEED + A1['k'] * s
    print(f'   opening {2 * s:3d} mm: {F:.1f} N per jaw, holds {2 * 0.4 * F / 9.81:.1f} kg at friction 0.4 (still arm), pinion {torque_pin(F):.2f} N m')
To = torque_pin(A1['F2'])
h = ak45_hold(To)
print(f"  holding the jaws fully open: {To:.2f} N m, {h['copper_w']} W copper, {h['amp']} A incl. 1.5 W electronics; without springs {1.5 / SUPPLY_V:.2f} A")
print('  time to 25 N open: spring helps closing. Peak motor torque left for speeding up while opening:', round(7 - To, 1), 'of 7 N m')
for F in (5, 10, 25, 50, 70, 100):                       # with the pick
    lo, hi = torque_pin(F - A0['F2']), torque_pin(F - A0['F1'])
    a, b, c = ak45_hold(abs(lo)), ak45_hold(abs(hi)), ak45_hold(torque_pin(F))
    print(f'   grip {F:3d} N: motor {hi:+.2f} N m (closed) to {lo:+.2f} (open), copper {b["copper_w"]:.2f} / {a["copper_w"]:.2f} W; without springs {torque_pin(F):.2f} N m, {c["copper_w"]:.2f} W')
fric = 0.1 * 1000 / (2 * R_PIN)
print(f'  lowest clean force = 1.5 x (gearbox {fric:.1f} N per jaw + rail 1.5 + tube rub 5 % (compression only) + 10 % of the force the motor pulls back through the gearbox at a 10 N grip)')
for nm, a, b, rub in (('pick, extension', A0['F1'], A0['F2'], 0), ('second, compression', A1['F1'], A1['F2'], .05), ('no springs', 0, 0, 0)):
    print(f'    {nm}: ' + ' / '.join(f'{1.5 * (fric + 1.5 + rub * x + 0.1 * abs(x - 10)):.0f}' for x in (a, (a + b) / 2, b)) + ' N closed / half / open')
print(f'  force left at power-off, gearbox and rail friction: {F_NEED - fric - 1.5:.1f} N after a lighter grip, {F_NEED + fric + 1.5:.1f} N after a firmer one; a grip between these two values stays as it was')
print(f'  opening by hand: {F_NEED + fric + 1.5:.0f} to {A0["F2"] + fric + 1.5:.0f} N per jaw (compression springs {A1["F2"] + fric + 1.5:.0f})')

print('\nA2. Extension springs, jaw to far end wall. Real part McMaster 5108N642: 0.75 OD, 0.063 wire, 3 in, 2.6 lb/in, 1.2 to 12.8 lb, 7.35 in long at most')
k, Fi, Fm, Lm = 2.6 * LBIN, 1.2 * LB, 12.8 * LB, 7.35 * IN
x1 = (F_NEED - Fi) / k
F2 = F_NEED + k * TRAVEL
d, D = .063 * IN, .687 * IN
C = D / d
bend = 16 * F2 * D / math.pi / d ** 3 * (4 * C * C - C - 1) / (4 * C * (C - 1)) + 4 * F2 / math.pi / d ** 2
print(f'  {F_NEED} -> {F2:.1f} N (max {Fm:.1f}), length {3 * IN + x1:.0f} -> {3 * IN + x1 + TRAVEL:.0f} (max {Lm:.0f}); bending in the hook {bend:.0f} MPa = {100 * bend / uts(d, "music"):.0f} % of music wire tensile')

print('\nA3. Constant-force strip springs, 25 N or more per jaw')
for nm, F, w, od, cyc, usd in (('McMaster 9293K349', 6.88, .75, 1.5, 3000, 5.94), ('McMaster 9293K905', 7.24, 1.5, 3.875, 25000, 13.50), ('McMaster 9293K32', 1.31, .75, 2.4, 50000, 10.43)):
    q = math.ceil(F_NEED / (F * LB))
    print(f'  {nm}: {F * LB:.1f} N each, {w * IN:.0f} wide, coil {od * IN:.0f}, rated {cyc} cycles; {q} per jaw, US${2 * q * usd:.2f} for two jaws')
print('  Vulcan design guide, 100,000 cycles: 25.27 N needs a strip 0.46 x 76 mm and a coil 101 mm inside. No row for 200,000')

print('\nA4. Springs on the pinion')
Tm = 42.86 * 0.112985
for nm, T in (('9271K955, 0.985 OD, 1.025 long', 8.2), ('9271K971, 1.066 OD, 1.255 long', 12.0), ('9271K136, 1.755 OD, 2.025 long', 42.86)):
    Tn = T * 0.112985
    a1 = 0.6 / Tn * 360
    print(f'  torsion spring {nm}: {Tn:.2f} N m at 360 deg. 0.6 N m needs {a1:.0f} deg, plus 334 = {a1 + 334:.0f} deg ({"over" if a1 + 334 > 360 else "inside"} the 360 deg rating), {Tn * (a1 + 334) / 360:.2f} N m open')
print('  McMaster rotor (clock) springs: strongest 1842N11 8.3 lb in =', round(8.3 * 0.112985, 2), 'N m at most, 76 mm OD, US$136.42, no cycle life given')
for b, t in ((15, .6), (30, .5)):
    T1, T2 = 0.6, 0.95
    th = math.radians(334) * T2 / (T2 - T1)
    L = E_ST * b * t ** 3 * th / (12 * T2 * 1000)
    print(f'  custom spiral {b} x {t}: {T1} to {T2} N m, {math.degrees(th) / 360:.1f} turns, strip {L:.0f} mm, bending {6 * T2 * 1000 / b / t ** 2:.0f} MPa, coil about {math.sqrt(4 * L * t / 0.45 / math.pi + 15 ** 2):.0f} OD at 45 % fill (guess)')

print('\nA5. Gas spring ACE GS-8, stroke 80, 10 to 100 N, about 10 000 m life:', round(10000 / 0.14), 'full cycles; 192 mm long out, 112 in')

print('\nA6. Power-off brakes (steadywin STW, AliExpress), static torque')
BR = [('STW-S020', .19, 37.79, 50, None), ('STW-S035', .80, 45.18, 110, '48 x 14.1'), ('STW-S040', 2.15, 52.99, 160, '55 x 14.3'), ('STW-S050', 3.2, 82.99, 190, None)]
for nm, T, cad, m, size in BR:
    print(f'  {nm}: {T} N m = {T * 1000 / 2 / R_PIN:.0f} N per jaw on the pinion; on a ball screw lead 5 (back-drive 0.9) {T * 2 * math.pi / .005 / .9:.0f} N; {m} g, size {size}, US${cad / 1.4339:.2f}')
print(f'  1 deg rotor play = {math.radians(1) * R_PIN:.2f} mm per jaw; at 20 N/mm finger stiffness that costs {math.radians(1) * R_PIN * 20:.1f} N')
for T in (0.6, 1.5):
    e = ak45_hold(T)['watt'] * 0.05
    print(f'  keeping {T} N m alive for 50 ms while the brake falls in: {e:.2f} J = {2 * e / (24 ** 2 - 18 ** 2) * 1e6:.0f} uF from 24 to 18 V')

print('\nA7. Friction only: AK45-10 back-drive 0.1 N m =', round(fric, 1), 'N per jaw; AK45-36 0.8 N m =', round(0.8e3 / 2 / R_PIN, 1), 'N per jaw')
c = 0.74
print(f'    shorted phases: {c} N m s/rad, so at 0.6 N m the jaws creep {0.6 / c * R_PIN:.1f} mm/s each. A brake on speed, not a hold')
for z in (24, 60):
    print(f'    ratchet with {z} teeth on the pinion: {2 * math.pi * R_PIN / z:.2f} mm of jaw per tooth, up to {2 * math.pi * R_PIN / z * 20:.0f} N of grip lost at 20 N/mm')

print('\n=== B. ARM GRIPPER')
g = arms.geo()
tab = arms.crosshead_table(g, F=1.0, n=29)
z0 = tab[0]['z']
S = abs(tab[-1]['z'] - z0)
ratio = lambda s: min(tab, key=lambda r: abs(r['z'] - z0 - s))['carriage_force']
print(f'first design: crosshead moves {S:.2f} mm, force per N of finger {tab[0]["carriage_force"]:.2f} closed, {tab[-1]["carriage_force"]:.2f} open')
need = F_NEED * tab[0]['carriage_force']
print(f'25 N per finger needs {need:.0f} N closed (worst, the springs are longest there) and {F_NEED * tab[-1]["carriage_force"]:.0f} N open')
B = [('9657K517 PICK', 4, .975, .096, 1.383, 41, 16, 2, 'music'), ('9657K536 low stress', 4, 1.225, .105, 1.119, 43, 15, 2, 'music'), ('9657K462 slim', 4, .72, .085, 1.982, 42, 21, 2, 'music'),
     ('9657K515 round the screw', 4, .975, .105, 1.561, 53, 22, 1, 'music'), ('9657K465 round the screw', 4, .97, .125, 2.263, 80, 46, 1, 'music')]
for nm, L, od, w, Lm, Fm, k, n, gr in B:
    r = comp(nm, L, od, w, Lm, Fm, k, need / n, S, n, gr)
    line(r)
    if 'PICK' in nm:
        P = r
for s in (0, S / 4, S / 2, 3 * S / 4, S):
    F = 2 * (P['F1'] + P['k'] * s)
    print(f'   crosshead {s:4.1f} mm: springs {F:.0f} N, {F / ratio(s):.1f} N per finger')
for stroke in (23.0, 25.0):
    r = comp('pick at stroke %.0f' % stroke, 4, .975, .096, 1.383, 41, 16, need / 2, stroke, 2)
    line(r)
print('  die spring ISO 10243 green 20 x 127 (HPC R203420, 9.5 N/mm, EUR 10.86): one spring', f'{need:.0f} -> {need + 9.5 * S:.0f} N, squeezed {100 * (need / 9.5 + S) / 127:.0f} % of its length (maker: 30 % = long life, 35 % = most)')
print('  die spring ISO 10243 green 20 x 152 (HPC R203424, 7.5 N/mm, EUR 12.09): one spring', f'{need:.0f} -> {need + 7.5 * S:.0f} N, squeezed {100 * (need / 7.5 + S) / 152:.0f} %')
F2 = 2 * P['F2']
for lead in (5, 10, 16):
    T = F2 * lead / 2 / math.pi / .88 / 1000
    print(f'  ball screw lead {lead}: holding open against {F2:.0f} N takes {T:.2f} N m at the motor ({ak45_hold(T)["copper_w"]} W); motor friction 0.1 N m alone resists {0.1e3 * 2 * math.pi / lead / .88:.0f} N on the crosshead = {0.1e3 * 2 * math.pi / lead / .88 / tab[0]["carriage_force"]:.0f} N per finger, so only {F_NEED - 0.1e3 * 2 * math.pi / lead / .88 / tab[0]["carriage_force"]:.0f} N is left closed after a light grip')

print('\n=== C. FREE FALL SHUT after power loss from fully open, nothing between the pads, motor not braking (worst case, no rail or screw losses)')
J = AK45['J_rotor'] * AK45['ratio'] ** 2                    # rotor seen at the output, kg m2
MJ, K_F = 0.25, 20.0                                        # kg per jaw or finger (guess), finger stiffness N/mm (assumed)


def shut(E_spring, m_finger, name):
    v = math.sqrt(2 * E_spring / (2 * m_finger))
    print(f'  {name}: {E_spring:.1f} J left after motor friction, {m_finger:.1f} kg felt per finger, finger speed up to {v * 1000:.0f} mm/s, knock about {F_NEED + math.sqrt(F_NEED ** 2 + K_F * 1000 * m_finger * v * v):.0f} N (spring push included) at {K_F:.0f} N/mm')


for nm, q in (('rail pick, extension', A0), ('rail second, compression', A1)):
    shut(2 * (F_NEED + q['F2']) / 2 * TRAVEL / 1000 - 0.1 * TRAVEL / R_PIN, J / (2 * (R_PIN / 1000) ** 2) + MJ, nm)
for lead in (5, 10, 16):
    turn = 2 * math.pi * S / lead
    e = 2 * (P['F1'] + P['F2']) / 2 * S / 1000 * 0.88 - 0.1 * turn
    shut(e, J * turn ** 2 / 2 / (TRAVEL / 1000) ** 2 + MJ, f'arm gripper, ball screw lead {lead}')
print(f"  AK45-10 no-load speed at 24 V is {AK45['noload_rpm'] / 60 * 2 * math.pi * R_PIN:.0f} mm/s per jaw: faster than that the motor pumps current back into the 24 V side")


print('\n=== C2. FREE FALL WITH A RESISTOR: a changeover relay drops out and puts 3.3 ohm across the motor supply; the motor feeds it through the diodes of its own driver')
KT, RLL = AK45['kt'], (AK45['kt'] / AK45['km']) ** 2         # motor constants of the maker, winding line to line; KV 75


def fall(RL, delay, F1, F2, x0, vd=1.4):
    """time s, top and last speed mm/s of one jaw. Simple DC model of motor and diodes, delay = relay still in"""
    m, x, v, t, top, dt = J / (2 * (R_PIN / 1000) ** 2) + MJ, x0 / 1000, 0.0, 0.0, 0.0, 2e-5
    while x > 0 and t < 20:
        F = F1 + (F2 - F1) * x * 1000 / TRAVEL - 0.1e3 / (2 * R_PIN)
        if t > delay:
            volt = v / R_PIN * 1000 * 10 * 60 / 2 / math.pi / 75
            F -= max(volt - vd, 0) / (RLL + RL) * KT * 10e3 / (2 * R_PIN)
        v += F / m * dt
        x, t, top = x - v * dt, t + dt, max(top, v)
    return t, top * 1000, v * 1000, F1 + math.sqrt(F1 ** 2 + K_F * 1000 * m * v * v)


worst = 0
for RL, delay, x0 in ((3.3, 0, 70), (3.3, .03, 70), (3.3, .06, 70), (3.3, .03, 5), (3.3, .03, 2), (10, .03, 70)):
    t, top, v, kn = fall(RL, delay, A0['F1'], A0['F2'], x0)
    worst = max(worst, kn)
    print(f'  rail pick, {RL} ohm, relay {1000 * delay:.0f} ms late, from {x0} mm: {t:.1f} s, top {top:.0f} mm/s, at the end {v:.0f} mm/s, knock {kn:.0f} N')

print('\n=== C3. NORMAL CLOSING pumps the spring energy into the 24 V side. With a series diode it cannot leave')


def pump(T1, T2, turn, time, cap):
    """J left over for the capacitor and the voltage it reaches: spring work - gearbox friction - copper - 1.5 W electronics. T = spring torque at the motor output"""
    w, E, pk = turn / time, 0.0, 0.0
    for i in range(200):
        T = T2 + (T1 - T2) * (i + .5) / 200 - 0.1
        P = T * w - (T / 10 / AK45['km']) ** 2 * 1.236 - 1.5
        E, pk = E + P * time / 200, max(pk, P)
    return E, pk, math.sqrt(24 ** 2 + 2 * max(E, 0) / cap)


for nm, T1, T2, turn, time in (('rail pick, 0.56 s', torque_pin(A0['F1']), torque_pin(A0['F2']), TRAVEL / R_PIN, .56), ('rail pick, 1.5 s', torque_pin(A0['F1']), torque_pin(A0['F2']), TRAVEL / R_PIN, 1.5),
                               ('rail second, 0.56 s', torque_pin(A1['F1']), torque_pin(A1['F2']), TRAVEL / R_PIN, .56),
                               ('arm, lead 10, 1.1 s', 2 * P['F1'] * .01 / 2 / math.pi * .88, 2 * P['F2'] * .01 / 2 / math.pi * .88, 2 * math.pi * S / 10, 1.1)):
    E, pk, V = pump(T1, T2, turn, time, 2200e-6)
    print(f'  {nm}: {E:+.1f} J, peak {pk:.0f} W, 2,200 uF alone would go from 24 to {V:.0f} V (treat 28 V as the ceiling); 47 ohm at 26.5 V burns {26.5 ** 2 / 47:.0f} W')

print('\n=== D. MORE PRELOAD, if 25 N is also wanted when the drive friction works against the spring')
line(comp('rail 9637K24 at 31 N', 11, 1.219, .08, 3.33, 12, 1.7, 31, TRAVEL, 2, 'hard'))
for nm, od, w, Lm, Fm, k in (('arm 9657K517 at 30 N', .975, .096, 1.383, 41, 16), ('arm 9657K536 at 35 N', 1.225, .105, 1.119, 43, 15)):
    f = float(nm.split()[-2])
    line(comp(nm, 4, od, w, Lm, Fm, k, f * tab[0]['carriage_force'] / 2, S, 2))

assert A1['ok'] and P['ok'] and A0['nf'] > 1.1 and A1['nf'] > 1.2 and P['nf'] > 1.1 and worst < 100
print('\nPASS: both picks stay inside the maker rating and above endless-life stress limits')
