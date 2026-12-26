"""Pivots and links of the arm gripper: loads, bearings, clamp, stiffness and play at the fingertip, mass, cost, fit check.

Units mm, N, N mm, MPa, g, US$. Calculations only, nothing was measured. Machining prices are estimates, no quote was made.
Run: python docs/studies/scripts/pivots_calc.py     prints everything and checks the fit with fit_arm.py. Text and parts list: ../pivots.md
"""
import math
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, '../../../mechanical/design')             # common.py and arms.py, the shared formulas of the studies
sys.path[:0] = [HERE, os.path.join(DESIGN, 'drive_study'), os.path.join(DESIGN, 'arm_study')]
from common import wobble, E_AL, E_ST      # noqa: E402
from shapely.geometry import LineString, Point, Polygon      # noqa: E402
from shapely.ops import unary_union      # noqa: E402
import arms      # noqa: E402
import fit_arm      # noqa: E402

CAD = 1.4339
RHO = dict(al=2.70e-3, steel=7.85e-3, petcf=1.31e-3)
E_PLA = 3500.0                       # PET-CF in plane, short load (assumptions.md)
G = arms.geo()                       # R 84, a 42, d 23: the shape of the first design
BAR = dict(arms.FIRST_BAR)           # lever 25, bar 20
POSE = dict(closed=G['th_c'], half=arms.theta(G, 70.0), open=G['th_o'])

# ---- axle stack, identical for A, B, C, D and E ------------------------------
B_BRG, D_BRG, W_BLOCK, SHIM, T_PL, WASH, H_NUT, H_HEAD = 5.0, 16.0, 26.0, 0.5, 5.0, 1.0, 5.0, 5.0
TUBE = W_BLOCK - 2 * B_BRG           # 16
Y_PL = W_BLOCK / 2 + SHIM            # inner face of a link plate, 13.5
LAND = 15.62                         # between the two pocket floors: 0.38 mm for the disc spring (free height 0.55, 22 N at 0.32, flat 0.25)
D_FLOOR, D_SPRING, L_SPRING = 13.0, 8.8, 3.0      # hole through the block: 13 behind the glued bearing, 8.8 for the last 3 mm so that the INNER edge of the cone (8.2) has a seat
GRIP = 2 * (WASH + T_PL + SHIM) + W_BLOCK
CROSS_EAR = 15.4                     # crosshead thickness at pin F

# bearing: bore, OD, width, balls, ball dia (chosen so that balls x dia^2 x 12.5 = C0r), C0 (JIS style), lowest C0 found
BRG = {'625': (5, 16, 5, 7, 2.778, 670, 380), '626': (6, 19, 6, 7, 3.175, 885, 885), '688': (8, 16, 5, 10, 2.381, 710, 710), '698': (8, 19, 6, 7, 3.175, 910, 910)}


def ball_shift(P, name='625', n=2):
    """radial shift of an axle on n bearings under P (Palmgren, no preload counted, so on the safe side)"""
    _, _, _, z, d, _, _ = BRG[name]
    q = 5 * (P / n) / z
    return 4.36e-4 * (q * q / d) ** (1 / 3)


def pin_shift(P, d=5.0, tube=(8.0, 5.3, E_AL), over=5.5, L=2 * (Y_PL + T_PL / 2), clamped=True):
    """bending of the axle at the bearings, plates as simple supports, two loads P/2. Clamped: screw and tube bend together"""
    EI = E_ST * math.pi * d ** 4 / 64 + (tube[2] * math.pi * (tube[0] ** 4 - tube[1] ** 4) / 64 if clamped else 0)
    return (P / 2) * over ** 2 * (3 * L - 4 * over) / (6 * EI)


def spring_height(hole, od=15.8, bore=8.2, t=0.25, free=0.55):
    """free height of the disc spring between a flat ring at its outer edge and a land with a hole of this size"""
    return t + (free - t) * (od - max(hole, bore)) / (od - bore)


def lean(shank, th, hole=5.0, bore=4.997):
    """finger lean in degrees if A, B, C, D are all pushed to one side of their clearance before the nuts are tightened"""
    e = (hole - shank) / 2 + (bore - shank) / 2
    return math.degrees(4 * e / (G['d'] * math.cos(math.radians(th - G['b']))))


def forces(th, F=100.0):
    """force on each axle of one finger (vector sums), plus the axial and cross parts in the driver link"""
    q = arms.loads(G, th, F)
    s, c = math.sin(math.radians(th)), math.cos(math.radians(th))
    N = q['follower']
    C = (F + N * s, N * c)
    E, Fp = arms.crosshead(G, th, BAR)
    A = (G['a'], G['zp'])
    u = ((Fp[0] - E[0]) / BAR['L'], (Fp[1] - E[1]) / BAR['L'])
    r = (E[0] - A[0], E[1] - A[1])
    mC = (G['R'] * c) * C[0] - (G['R'] * s) * C[1]               # z*Fx - x*Fz about A
    k = r[1] * u[0] - r[0] * u[1]
    fb = -mC / k                                                  # force of the bar on the lever, along u
    Ra = (-(C[0] + fb * u[0]), -(C[1] + fb * u[1]))
    return dict(A=math.hypot(*Ra), B=N, C=math.hypot(*C), D=N, E=abs(fb), F=abs(fb), T=abs(mC), axial=C[0] * s + C[1] * c, lever=abs(k))


# ---- four builds --------------------------------------------------------------
def plate(t, b, slot=0.0, E=E_AL):
    """two plates of thickness t and depth b with a lightening slot along the middle"""
    return dict(EI=2 * E * t * (b ** 3 - slot ** 3) / 12, EA=2 * E * t * (b - slot))


def ibeam(w, h, f, web, E):
    return dict(EI=E * (w * h ** 3 - (w - web) * (h - 2 * f) ** 3) / 12, EA=E * (2 * w * f + web * (h - 2 * f)))


BUILDS = {
    'plates + machined blocks': dict(drv=plate(5, 20, 10), lev=plate(5, 17), fol=plate(5, 16, 7), seatE=E_AL, blockE=E_AL, web=8.0, over=5.5),
    'plates + printed blocks': dict(drv=plate(5, 20, 10), lev=plate(5, 17), fol=plate(5, 16, 7), seatE=E_PLA, blockE=E_PLA, web=26.0, over=5.5),
    'one-piece machined links': dict(drv=ibeam(26, 18, 3, 6, E_AL), lev=ibeam(16, 16, 3, 6, E_AL), fol=ibeam(26, 17, 3, 6, E_AL), seatE=E_AL, blockE=E_AL, web=12.0, over=6.0),
    'printed links': dict(drv=dict(EI=E_PLA * 26 * 18 ** 3 / 12, EA=E_PLA * 26 * 18), lev=dict(EI=E_PLA * 16 * 18 ** 3 / 12, EA=E_PLA * 16 * 18),
                          fol=dict(EI=E_PLA * 26 * 17 ** 3 / 12, EA=E_PLA * 26 * 17), seatE=E_PLA, blockE=E_AL, web=12.0, over=6.0),
}


def flex(b, th, F=50.0, brg='625', clamped=True):
    """fingertip movement at pad force F with the crosshead held still, by energy: sum of (force x its own shift) / F.
    Without: the finger itself, the body plate, crosshead, screw or gearbox"""
    p = forces(th, F)
    d, D, B = BRG[brg][:3]
    out = dict(balls=0.0, axles=0.0, seats=0.0)
    tube = (d + 3.0, d + 0.3, E_AL)
    for j in 'ABCD':
        out['balls'] += p[j] * ball_shift(p[j], brg) / F
        out['axles'] += p[j] * pin_shift(p[j], d, tube, b['over'], clamped=clamped) / F
        out['seats'] += p[j] * 1.5 * (p[j] / 2) / ((b.get('seatE_knuckle', b['seatE']) if j in 'CD' else b['seatE']) * B) / F        # local give of the seat, estimate: 1.5 x load / (E x width)
    out['link bar and E, F'] = 2 * p['E'] * ball_shift(p['E'], '625') / F + p['E'] * pin_shift(p['E'], 5, over=5.5, clamped=clamped) / F + p['E'] ** 2 * BAR['L'] / plate(5, 21)['EA'] / F
    out['driver and lever'] = (p['T'] ** 2 * G['R'] / (3 * b['drv']['EI']) + p['T'] ** 2 * BAR['r'] / (3 * b['lev']['EI']) + p['axial'] ** 2 * G['R'] / b['drv']['EA']) / F
    out['follower'] = p['B'] ** 2 * G['R'] / b['fol']['EA'] / F
    out['knuckle'] = (F * (G['h'] - 9)) ** 2 * 19 / (b['blockE'] * b['web'] * 34 ** 3 / 12) / F     # 19 mm of block between pins and seat, 34 mm wide
    base = F * (G['h'] + G['R'] * math.cos(math.radians(th)) + 12) - p['E'] * 35                     # the bar force takes part of the tip moment
    out['body block'] = base ** 2 * 20 / (b['blockE'] * b['web'] * 42 ** 3 / 12) / F
    out['total'] = sum(out.values())
    return out


# plastic blocks: the first row is the new state, creep or a 20 K colder block can use up the 13 um of preload, then the second row is the limit
PLAY = {'spring and bonded rings, screw clamped': (0, 0, 0.002), '625 CN, clamped, no preload': (0.002, 0.007, 0.013),
        '625 on a screw that is not clamped': (0.022, 0.107, 0.263), 'brass or igus bushing on a ground pin': (0.020, 0.048, 0.075)}


def play(v, bars=None):
    """5, 50, 95 % fingertip play, worst of the three poses, pivots A to D and bar pins E, F of one finger"""
    best = None
    for n, th in POSE.items():
        g, lev = arms.gains(G, th), forces(th)['lever']
        k = g['per_deg'] * math.degrees(1 / lev)
        w = wobble([(j, *v, g['e' + j]) for j in 'ABCD'] + [(j, *(bars or v), k) for j in 'EF'])
        if best is None or w['p95'] > best[1]['p95']:
            best = (n, w)
    return best


def side_give(F=20.0, t=5.0):
    """sideways (Y) movement of the tip: four plates bend as a portal frame, plus the couple on the bearing pairs. Rough"""
    I = (10 + 9) * 2 * t ** 3 / 12                              # plate width left beside the slots
    portal = F * G['R'] ** 3 / (12 * E_AL * I)
    span = W_BLOCK - B_BRG
    P = F * (G['h'] + G['R'] / 2) / span / 2                      # couple shared by driver and follower axles
    return portal + 2 * 2 * ball_shift(P, n=1) / span * (G['h'] + G['R'] / 2)


# ---- outlines and mass --------------------------------------------------------
P0 = fit_arm.points(G, BAR, G['th_c'])
A, B, C, D, E, Fp = (P0[k] for k in 'ABCDEF')


def eye(p, r):
    return Point(p).buffer(r, 48)


def rod(p, q, w):
    return LineString([p, q]).buffer(w, 32)


def at(p, *xz):
    return [(p[0] + x, p[1] + z) for x, z in xz]


R5 = [eye(q, 2.5) for q in (A, B, C, D, E)]
driver = unary_union([eye(A, 10), eye(C, 8.5), eye(E, 8.5), rod(A, C, 0.01).buffer(10, cap_style='flat').intersection(rod(A, C, 10)), rod(A, E, 8.5)]).buffer(4).buffer(-4)
mid = lambda p, q, t: (p[0] + (q[0] - p[0]) * t / 84, p[1] + (q[1] - p[1]) * t / 84)
slot_d, slot_f = rod(mid(A, C, 21), mid(A, C, 66), 5.0), rod(mid(B, D, 18.5), mid(B, D, 65.5), 3.5)      # 10 x 55 and 7 x 54 overall
driver = driver.difference(unary_union([eye(q, 2.5) for q in (A, C, E)] + [slot_d]))
follower = unary_union([eye(B, 8.5), eye(D, 8.5), rod(B, D, 8)]).difference(unary_union([eye(B, 2.5), eye(D, 2.5), slot_f]))
barp = rod(E, Fp, 10.5)
seat = Polygon(at(C, (-22.5, 19), (14, 19), (32, 5), (22, -10), (-6, -8), (-10.5, 4), (-22.5, 11)))
knuckle = unary_union([seat, eye(C, 10.5), eye(D, 10.5)])
Z_FOOT = 71.0
foot = unary_union([eye(A, 10.5), eye(B, 10.5), Polygon([(33, Z_FOOT), (75, Z_FOOT), (75, B[1]), (B[0], B[1] + 10.4), (A[0], A[1] + 10.4), (33, A[1] - 5)])])


full_k = unary_union([eye(C, 10.5), eye(D, 10.5), Polygon(at(C, (-23, 10.5), (15, 10.5), (15, 19), (-23, 19)))])
full_b = unary_union([eye(A, 10.5), eye(B, 10.5), Polygon([(33, Z_FOOT), (75, Z_FOOT), (75, Z_FOOT + 9), (33, Z_FOOT + 9)])])


def block_mass(o, rho, full=None, web=8.0):
    """26 mm deep block: two pockets dia 16 x 5 and 5.38 deep and a stepped hole 13 / 8.8 at each axle. With 'full' only that
    area stays 26 deep (eyes, seat, foot), the rest is milled from both sides to a web in the middle"""
    a = math.pi / 4
    v = o.area * W_BLOCK if full is None else o.intersection(full).area * W_BLOCK + o.difference(full).area * web
    return (v - 2 * a * (16 ** 2 * (W_BLOCK - LAND) + D_FLOOR ** 2 * (LAND - L_SPRING) + D_SPRING ** 2 * L_SPRING)) * rho


def masses():
    m = {}
    al, pc = RHO['al'], RHO['petcf']
    m['driver plate'] = driver.area * T_PL * al
    m['follower plate'] = follower.area * T_PL * al
    m['bar plate'] = (barp.area - 2 * math.pi * 64) * T_PL * al
    m['knuckle block al'], m['knuckle block printed'] = block_mass(knuckle, al, full_k), block_mass(knuckle, pc)
    m['body block al'], m['body block printed'] = block_mass(foot, al, full_b), block_mass(foot, pc)
    screw = (math.pi / 4 * 25 * 46 + math.pi / 4 * 8.5 ** 2 * 5) * RHO['steel']
    m['axle set'] = screw + 1.2 + 2 * 0.45 + 16 * math.pi / 4 * (64 - 28.1) * al + 2 * 0.12 + 0.3    # screw cut to 46, nut, washers, tube, shims, spring
    m['bearing 625'] = 5.0
    m['F pin set'] = (math.pi / 4 * 25 * 35 + math.pi / 4 * 8.5 ** 2 * 5) * RHO['steel'] + 1.2 + 4 * 0.12 + 0.6
    m['E ring'] = 15.4 * math.pi / 4 * (15 ** 2 - 8.6 ** 2) * pc
    common = 10 * m['axle set'] + 24 * m['bearing 625'] + 2 * m['F pin set'] + 4 * m['bar plate'] + 2 * m['E ring']
    links = 4 * m['driver plate'] + 4 * m['follower plate']
    tot = {'plates + machined blocks': common + links + 2 * m['knuckle block al'] + 2 * m['body block al'],
           'plates + printed blocks': common + links + 2 * m['knuckle block printed'] + 2 * m['body block printed']}
    # 26 mm deep links with eyes dia 21.8, I-section between them; fork knuckle and body plates 6 mm. Same axles
    eyes = 2 * (math.pi / 4 * (21.8 ** 2 * 26 - 16 ** 2 * 10.3 - 13 ** 2 * LAND))
    lever = 16 * 16 * 18
    beam_i = (2 * 26 * 3 + 6 * 12) * (84 - 21)
    fork = (2 * 1500 * 6 + 36 * 27 * 8) * 0.8                          # 20 % milled away, estimate
    cheeks = 2 * (130 * 42 - 8 * 20) * 6 * 0.8
    tot['one-piece machined links'] = common + (4 * (eyes + beam_i) + 2 * lever + 2 * fork + cheeks) * al
    tot['printed links'] = common + (4 * (eyes + 26 * 18 * 63) + 2 * lever) * pc + 2 * fork * al + cheeks * al
    return m, tot


# ---- parts and money ----------------------------------------------------------
JLC = 'https://jlccnc.com/cnc-machining'
# id, part, qty used, packs bought, price per pack US$, supplier, part number, link, stock, dims / note, price kind
BOUGHT = [
    ('J01', 'Ball bearing 625-2Z', 24, 24, 1.30 / CAD, 'DigiKey.ca', 'Olimex BEARING-625ZZ', 'https://www.digikey.ca/en/products/detail/olimex-ltd/BEARING-625ZZ/21662104', '111 in stock', '5 x 16 x 5. 16 in blocks, 8 in bar plates. C$1.30 each', 'page read'),
    ('J02', 'M5 x 60 cap screw, 12.9, 22 mm thread', 10, 1, 7.86, 'McMaster-Carr', '91290A268', 'https://www.mcmaster.com/91290A268/', 'In stock', 'pack of 25. Cut to 46 mm, so both bearings sit on the plain shank', 'page read'),
    ('J03', 'M5 x 35 cap screw, 12.9, partly threaded', 2, 1, 7.44, 'McMaster-Carr', '91290A661', 'https://www.mcmaster.com/products/socket-head-screws/thread-size~m5/length~35-mm/', 'table only, stock not seen', 'pack of 50. Pin F', 'table read'),
    ('J04', 'M5 nyloc nut DIN 985', 12, 1, 4.04, 'McMaster-Carr', '90576A104', 'https://www.mcmaster.com/90576A104/', 'In stock', 'pack of 100, 5 mm high', 'page read'),
    ('J05', 'M5 washer 10 mm OD', 20, 1, 1.65 / CAD, 'DigiKey.ca', 'B&F MFWZ 005', 'https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980', '677 in stock (project BOM)', 'pack of 100', 'project BOM'),
    ('J06', 'Tube 8 x 5.3 x 16, aluminum', 10, 12, 2.55, 'McMaster-Carr', '94669A058', 'https://www.mcmaster.com/94669A058/', 'In stock', 'length +/-0.13: buy 12, measure, use 15.95 to 16.08', 'page read'),
    ('J07', 'Shim 5 x 8 x 0.5', 24, 1, 2.48 / CAD, 'AliExpress', 'item 1005002301164770, M5x8, 0.5 mm', 'https://www.aliexpress.com/item/1005002301164770.html', 'on sale', '50 pieces. 20 on axles, 4 outside the F bearings. Price shown for another size', 'price of another option'),
    ('J08', 'Shim 5 x 8 x 0.3', 4, 1, 2.48 / CAD, 'AliExpress', 'item 1005002301164770, M5x8, 0.3 mm', 'https://www.aliexpress.com/item/1005002301164770.html', 'on sale', '50 pieces. Between crosshead and F bearings', 'price of another option'),
    ('J09', 'Bearing preload disc spring', 16, 2, 5.63, 'McMaster-Carr', '94065K34', 'https://www.mcmaster.com/94065K34/', 'In stock', 'pack of 10. 8.2 x 15.8 x 0.25, 22 N at 0.32 mm height. 8 in blocks, 4 at E, 4 at F. Solid cone, free height 0.55: needs a seat under its inner edge', 'page read, reviewed'),
    ('J10', 'Loctite 641, 10 ml', 1, 1, 33.78, 'McMaster-Carr', '91458A520', 'https://www.mcmaster.com/products/loctite-641/', 'stock not shown', 'enough for several grippers, fills up to 0.2 mm. For the outer rings and for the screws in bores and plate holes', 'table read, reviewed'),
    ('J12', 'Loctite 7649 primer, 1.75 fl oz', 1, 1, 25.95, 'McMaster-Carr', '7614A16', 'https://www.mcmaster.com/products/loctite-7649/', 'stock not shown', 'aluminum cures 641 slowly without it', 'table read'),
    ('J13', 'M5 foot screws for the body blocks, about 16 long', 8, 1, 6.0, 'any', '', '', '', 'length depends on the body plate, not designed here', 'estimate'),
]
EPOXY = ('J10b', 'Slow two-part epoxy instead of Loctite', 1, 1, 8.0, 'any hardware shop', '', '', '', 'for bearings in printed seats', 'estimate')
M45 = ('J02b', 'M5 x 45 cap screw, class 12.9', 10, 1, 17.01, 'McMaster-Carr', '91290A260', 'https://www.mcmaster.com/91290A260/', 'In stock', 'pack of 50, no cutting. The second bearing sits on thread: fine only while the joint is clamped. NOT the 18-8 screw 91292A195 (70,000 psi): 4 kN would stretch it', 'page read')
REAMER = ('J14', 'Reamer 5 H7', 1, 1, 6.41 / CAD, 'AliExpress', '', 'https://www.aliexpress.com/item/1005010644386261.html', 'not checked', 'to ream the stacked laser-cut plates', 'search list')
INSERT = ('J11', 'M5 heat-set insert, brass', 10, 1, 6.82, 'McMaster-Carr', '94459A775', 'https://www.mcmaster.com/94459A775/', 'In stock (project BOM F04)', 'pack of 25. Threads in the printed blocks: 1 finger screw per knuckle, 4 per body block', 'project BOM')
MADE = {   # low, likely, high US$ each, before shipping and tax. Estimates, no quote
    'driver plate, milled 5 mm 6061, holes to 0.02': (4, 8, 19, 42), 'follower plate, milled': (4, 5, 11, 27), 'bar plate, milled, two dia 16 bores': (4, 5, 11, 27),
    'knuckle block 6061': (2, 15, 36, 80), 'body block 6061': (2, 15, 36, 80),
    'driver plate, laser cut, holes reamed by you': (4, 4, 8, 16), 'follower plate, laser cut': (4, 3, 6, 12), 'bar plate, laser cut, bores bonded': (4, 3, 6, 12),
    'knuckle block printed, both': (2, 0.5, 1.5, 3), 'body block printed, both': (2, 0.5, 1.5, 3),
    'driver link 6061 one piece': (2, 15, 40, 85), 'follower link 6061 one piece': (2, 12, 28, 60), 'fork knuckle 6061': (2, 15, 36, 80), 'body cheek plate 6061': (2, 12, 28, 65),
    'printed link': (4, 0.5, 1.5, 3),
}
RECIPE = {
    'plates + machined blocks': (['driver plate, milled 5 mm 6061, holes to 0.02', 'follower plate, milled', 'bar plate, milled, two dia 16 bores', 'knuckle block 6061', 'body block 6061'], BOUGHT),
    'plates + printed blocks': (['driver plate, laser cut, holes reamed by you', 'follower plate, laser cut', 'bar plate, laser cut, bores bonded', 'knuckle block printed, both', 'body block printed, both'],
                                [M45 if q[0] == 'J02' else EPOXY if q[0] == 'J10' else q for q in BOUGHT if q[0] != 'J12'] + [INSERT, REAMER]),
    'one-piece machined links': (['driver link 6061 one piece', 'follower link 6061 one piece', 'fork knuckle 6061', 'body cheek plate 6061', 'bar plate, milled, two dia 16 bores'], BOUGHT),
    'printed links': (['printed link', 'fork knuckle 6061', 'body cheek plate 6061', 'bar plate, laser cut, bores bonded'], [EPOXY if q[0] == 'J10' else q for q in BOUGHT if q[0] != 'J12']),
}


def cost(name):
    made, bought = RECIPE[name]
    lo, li, hi = (sum(MADE[k][0] * MADE[k][i] for k in made) for i in (1, 2, 3))
    b = sum(q[3] * q[4] for q in bought)
    return dict(bought=round(b), made=(round(lo), round(li), round(hi)), total=(round(b + lo), round(b + li), round(b + hi)))


# ---- layout for fit_arm.py ----------------------------------------------------
def pts(o):
    return [[round(x, 3), round(z, 3)] for x, z in o.simplify(0.02).exterior.coords]


def layout():
    L = []
    for s, y in (('front', (Y_PL, Y_PL + T_PL)), ('rear', (-Y_PL - T_PL, -Y_PL))):
        L.append(dict(n=f'driver plate {s} R', g='driver', k='machined', poly=[pts(Polygon(driver.exterior)), *y], mat='al', touch=['axle A R', 'axle C R', 'axle E R']))
        L.append(dict(n=f'follower plate {s} R', g='follower', k='machined', poly=[pts(Polygon(follower.exterior)), *y], mat='al', touch=['axle B R', 'axle D R']))
        z = (8.0, 13.0) if s == 'front' else (-13.0, -8.0)
        L.append(dict(n=f'bar plate {s} R', g='bar', k='machined', poly=[pts(barp), *z], mat='al', touch=['axle E R', 'pin F']))
    L.append(dict(n='knuckle block R', g='finger', k='machined', poly=[pts(knuckle), -13, 13], mat='al', touch=['axle C R', 'axle D R']))
    L.append(dict(n='body block', k='machined', sym='mirror', poly=[pts(foot), -13, 13], mat='al', touch=['axle A R', 'axle B R']))
    for n, g, q in (('A', 'driver', A), ('E', 'driver', E), ('C', 'driver', C), ('B', 'follower', B), ('D', 'follower', D)):
        t = [f'{a} {s} R' for a in ('driver plate', 'follower plate', 'bar plate') for s in ('front', 'rear')] + ['knuckle block R', 'body block']
        L.append(dict(n=f'axle {n} R', g=g, k='bought', cyl=['y', q[0], q[1], 4.0, -20, 20], m=11, touch=t))
        L.append(dict(n=f'head {n} R', g=g, k='bought', cyl=['y', q[0], q[1], 5.0, 18.5, 24.5], m=2, touch=[f'axle {n} R']))
        L.append(dict(n=f'nut {n} R', g=g, k='bought', cyl=['y', q[0], q[1], 5.0, -26.5, -18.5], m=2, touch=[f'axle {n} R']))
    L.append(dict(n='pin F', g='cross', k='bought', sym='mirror', cyl=['y', Fp[0], Fp[1], 4.8, -21.5, 18.5], m=13, touch=['crosshead', 'bar plate front R', 'bar plate rear R']))
    L.append(dict(n='crosshead', g='cross', k='space', box=[-24, 24, -7.7, 7.7, Fp[1] - 7, Fp[1] + 7]))
    L.append(dict(n='finger R', g='finger', k='printed', box=[0.2, 36, -13.5, 13.5, C[1] + 19, C[1] + 81], m=45))
    return L


def r3(x):
    return round(x, 3)


if __name__ == '__main__':
    print('force on each axle at 100 N on the pad, N')
    worst = {}
    for n, th in POSE.items():
        f = forces(th)
        print(f'  {n:7s}', {k: round(v) for k, v in f.items() if k in 'ABCDEF'}, 'torque N m', round(f['T'] / 1000, 2), 'lever arm of the bar', round(f['lever'], 1))
        for k in 'ABCDEF':
            worst[k] = max(worst.get(k, 0), f[k])
        assert abs(f['T'] / 1000 - arms.loads(G, th, 100)['torque']) < 1e-6
    tab = arms.crosshead_table(G, BAR)
    assert abs(max(abs(r['bar']) for r in tab) - worst['E']) < 3
    pmax = max(worst.values()) / 2
    print('largest load on one bearing', round(pmax), 'N at 100 N. Pad force at which the static rating is reached:')
    for n, b in BRG.items():
        print(f'  {n}: C0 {b[5]} N gives {b[5] / pmax * 100:.0f} N; lowest rating found {b[6]} N gives {b[6] / pmax * 100:.0f} N;',
              'tip flex at 50 N, open:', {k: r3(v) for k, v in flex(dict(BUILDS['plates + machined blocks']), POSE['open'], brg=n).items() if k in ('balls', 'axles', 'total')})
    print('not clamped axle, 625:', {k: r3(v) for k, v in flex(BUILDS['plates + machined blocks'], POSE['open'], clamped=False).items() if k in ('axles', 'total')})

    clamp = 4.0 / (0.2 * 0.005)
    area = math.pi / 4 * (64 - 28.1)
    print(f'\nclamp: 4 N m on a dry M5 gives about {clamp:.0f} N (scatter 30 %), {clamp / area:.0f} MPa in the tube and under the shims, {clamp / 14.2:.0f} MPa in the screw; the shim face slips at',
          round(0.12 * clamp * 0.7), 'N in the bad case (friction under the screw head only leads into the loose screw, so it is not counted), it carries', round(pmax))
    slip = 0.12 * clamp * 0.7 / pmax * 100
    print('  pad force at which a joint may slip in the bad case', round(slip), 'N')
    print('disc spring free height over a dia 13 hole', r3(spring_height(13)), 'over dia 8.8', r3(spring_height(D_SPRING)), 'gap', r3(TUBE - LAND), 'to be filled')
    print('finger lean if the tips are pushed apart while tightening, shank 4.82 / 4.91 / 4.98:', [round(lean(q, G['th_c']), 2) for q in (4.82, 4.91, 4.98)], 'degrees per finger')
    print(f'grip {GRIP} mm, second bearing ends {WASH + T_PL + SHIM + W_BLOCK} mm below the head (shank 34 minimum), thread run-out 38, screw cut to 46; outside faces at y +24.5 / -26.5')

    print('\nfingertip flex in mm at 50 N, crosshead held, without finger and body plate')
    res = {}
    for n, b in BUILDS.items():
        q = {k: flex(b, th) for k, th in POSE.items()}
        w = max(q, key=lambda k: q[k]['total'])
        q100 = max(flex(b, th, 100)['total'] for th in POSE.values())
        res[n] = dict(flex50=r3(q[w]['total']), flex100=r3(q100), worst=w, parts={k: r3(v) for k, v in q[w].items() if k != 'total'})
        print(f'  {n:26s} {q[w]["total"]:.3f} ({w}), at 100 N {q100:.3f}', res[n]['parts'])
    for t in (4.0, 6.0):
        b = dict(BUILDS['plates + machined blocks'], drv=plate(t, 20, 10), lev=plate(t, 17), fol=plate(t, 16, 7))
        print(f'  plates {t} mm thick instead of 5: {max(flex(b, th)["total"] for th in POSE.values()):.3f}')
    b = dict(BUILDS['plates + printed blocks'], seatE_knuckle=E_AL)
    print(f'  printed body blocks but machined knuckles: {max(flex(b, th)["total"] for th in POSE.values()):.3f}')
    print('  sideways: 20 N across at the tip moves it about', round(side_give(), 2), 'mm (rough)')

    print('\nfree play at one fingertip, pivots A to D and bar pins E, F, mm (5, 50, 95 %)')
    pl = {}
    for n, v in PLAY.items():
        o, w = play(v)
        pl[n] = [w['p5'], w['p50'], w['p95']]
        print(f'  {n:40s}', pl[n], o)
    print('  only the bar pins with 625 CN, no preload  ', [play((0, 0, 0), (0.002, 0.007, 0.013))[1][k] for k in ('p5', 'p50', 'p95')])

    m, tot = masses()
    print('\nmass g:', {k: round(v, 1) for k, v in m.items()})
    for n in RECIPE:
        res[n].update(mass=round(tot[n]), cost=cost(n))
        print(f'  {n:26s} {tot[n]:.0f} g', res[n]['cost'])

    lay = layout()
    q = dict(id='pivots', name='pivots and links only', geo={}, bar=dict(r=25, L=20), layout=lay)
    _, _, parts, posed, hits, near, env, mass, unknown, twice = fit_arm.check(q)
    print('\nfit check, 9 openings:', 'no collision' if not hits else hits)
    print('closer than 1 mm:', near or 'none')
    print('envelope', {o: env[o] for o in (0, 70, 140)})

    # room left for the drive around the bars and lever plates, over the whole stroke
    bx, ex, over = 99, 99, {10: 99}
    for i in range(41):
        P1 = fit_arm.points(G, BAR, G['th_c'] + (G['th_o'] - G['th_c']) * i / 40)
        dp = fit_arm.mover(dict(g='driver'), P0, P1, '')(driver)
        bx = min(bx, fit_arm.mover(dict(g='bar'), P0, P1, '')(barp).bounds[0])
        ex = min(ex, dp.bounds[0], P1['E'][0] - 7.5)
        for w in over:
            c = dp.intersection(Polygon([(0, 0), (w, 0), (w, 300), (0, 300)]))
            if not c.is_empty:
                over[w] = min(over[w], P1['F'][1] - c.bounds[3])
    room = dict(bars='|y| 8 to 13, |x| above ' + str(round(bx, 1)), levers='|y| 13.5 to 18.5, |x| above ' + str(round(ex, 1)), ring_and_tube_at_E='|y| under 8, |x| above 9.5',
                rail_block=f'a rail block up to 20 mm wide may sit at |y| 13.5 to 18.5 if its lower edge stays higher than pin F minus {over[10]:.1f} mm. A 27 mm block (MGN12) does not fit between the plates: put it behind y -27')
    print('room for the drive:', room)

    print('\nPASS' if not hits else '\nFAIL')
