"""link_arms.py: tolerance stacks of the arms and fingertips of OLGA Link (loop body, pins 8, arms, bearings 695, knuckle, finger, pad, both sides).

    python link_arms.py             writes results/link_arms.csv, results/link_arms_sizes.csv, two pictures and link_arms.md
Dimensions: ../link/params.py, ../link/params_body.py by import (another copy: set OLGA_LINK). Limits: process.json. Everything is calculated, nothing is built or measured.
The drive (cam, motor, lever plates) has its own page, link_drive.md. Here it is one common shift and one angle for each arm.
World frame like params.py: x = opening, y = front, z = to the fingertips. An error is real minus drawn."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LINK = os.environ.get('OLGA_LINK', os.path.join(os.path.dirname(HERE), 'link'))
sys.path[:0] = [HERE, LINK]
import params as P                                                        # noqa: E402
import params_body as B                                                   # noqa: E402
from stack import MATERIALS, Stack, expansion, layer_steps, write_csv                           # noqa: E402

OUT = os.path.join(HERE, 'results')
OURS = 'our estimate: '
SIDES = (('R', 1), ('L', -1))
GLUE = 0.04                                                               # least gap (diameter) in a place that was sanded until the part goes in
PIN8, PIN5 = 7.9905, 4.992                                                # g6, middle of the limits (pin_g6_8, pin_g6_5)
L_PAD = 61.6                                                              # length of the pad along z, common/fingers.py
SEAT_L = 34.0                                                             # the foot of the finger stands on x 2 to 36, common/fingers.py FOOT_X, PAD_T
W_PAD = 27.0                                                              # width of the pad, common/fingers.py W
JIG8, JIG5 = 8.10, 5.04                                                   # holes of the arm jig, link/tools.py
D_BASE, D_TIP = 2 * P.BRG_F, 2 * 15.55                                    # distance of the bearings along y: 688 and 695 (table_drive.py)
FOIL = 0.1                                                                # aluminum foil, one sheet
# bed = KN_BED, seat = BRG_D, door = room behind the inner rear bearings (parts_body.py), front = CAM_Y[1] (its change is in link_drive.md): as this page found them, and the proposal
NOW, NEW = dict(bed=13.0, seat=5.05, door=.2, front=22.4), dict(bed=12.9, seat=4.9, door=.55, front=22.2)
up = lambda h: round(.2 * math.floor(h / .2 + .5 + 1e-9), 3)              # our slicer rounds a half layer UP: 26.5 became 133 layers = 26.6, 26.4 became 132 (sliced with our settings)

DISC = (-1, 1, 'uniform', 'place of a pin or ring in its glue gap, anywhere')
HOLE = (-.0707, .0707, 'normal', 'print_pos: the DISTANCE of two holes is +/-0.10, so each hole counts 0.10 / 1.41')
FOOT = (-.06, .06, 'normal', OURS + 'print_flat_60, half of 0.2, on 34 of 60 mm')


class Quick(Stack):
    """the same as Stack. The search for the worst case of a chain is shorter: start at the corner that the slopes give, then walk uphill"""

    def _search(self, groups, sign, start):
        n, rng = len(groups), np.random.default_rng([self.seed, len(groups)])
        pool = np.vstack([start[None], np.full((1, n), .5), rng.integers(0, 2, (400, n)).astype(float)])

        def val(t):
            v = sign * self._value(self._box(t, groups))
            return np.where(np.isfinite(v), v, -np.inf)
        v = val(pool)
        best = (-np.inf, None)
        for i in np.argsort(-v)[:2]:
            t, b = pool[i].copy(), v[i]
            for _ in range(60):
                w = np.repeat(t[None], 3 * n, 0)
                for k in range(n):
                    w[3 * k:3 * k + 3, k] = 0, 1, .5
                q = val(w)
                j = int(np.argmax(q))
                if q[j] <= b + 1e-9:
                    break
                t, b = w[j], q[j]
            if b > best[0]:
                best = (b, t)
        return float(sign * best[0]), best[1]


# ================================================================ all errors of the loop
def errors(state, printers='two', knuckles='two'):
    """[(name, limits, options, what it is for)]. state = 'raw' or 'tuned'. printers = 'two' (plan: right and left arms, back and front shell, the two fingers from different printers),
    'one', or 'crossed' (inner and outer arm of one side from different printers). for: w = angle in the front view, t = turn about z, z = height, x = place along x"""
    q = '_' + state
    one = printers == 'one'
    e = []
    a = lambda n, t, use, **k: e.append((n, t, k, use))
    xz = lambda n, t, use: [a(f'{n} {c}', t, use) for c in 'xz']
    a('Shrinkage back shell', 'print_scale' + q, 'wxzt', length=1.0, share='scale all' if one else None)
    a('Shrinkage front shell', 'print_scale' + q, 'wxzt', length=1.0, share='scale all' if one else None)
    a('Skew back shell', 'print_skew', 'xzt', length=1.0, share='skew all' if one else None)
    a('Skew front shell', 'print_skew', 'xzt', length=1.0, share='-skew all' if one else None)
    a('Shrinkage arm jig', 'print_scale' + q, 'xzw', length=1.0, share='scale all' if one else None)
    for i in (1, 2):
        a(f'Arm jig, hole distance {i}', 'print_pos', 'wz')
    for i in 'RL':
        xz('Shoulder post in its socket ' + i, (-.10, .10, 'normal', 'print_pos, post and socket'), 'wxzt')
    a('Hole of a 688 seat, size', 'print_hole' + q, 'wxzt')
    for S, s in SIDES:
        for w in ('rear', 'front'):
            for j in ('inner', 'outer'):
                n = f'{w} {j} {S}'
                xz(f'Seat 688 {n}', HOLE, 'wxzt')
                xz(f'688 in its glue {n}', DISC, 'wxzt')
        for j in ('inner', 'outer'):
            n = f'{j} {S}'
            sc = 'scale all' if one else (f'scale arms {S}' if printers == 'two' else None)
            a('Shrinkage arm ' + n, 'print_scale' + q, 'wxz', length=1.0, share=sc)
            a('Arm, hole distance ' + n, 'print_pos', 'wxz')
            a('Pin 8 in the jig ' + n, (-1, 1, 'uniform', 'anywhere in the play of the jig hole'), 'wxz')
            a('Front pin 8 in its glue ' + n, (-1, 1, 'uniform', 'anywhere in its glue gap'), 'wxz')
            a('Hole 8 in the arm, drilled ' + n, 'print_hole_drilled', 'wxz')
            a('Hole for the 695 in the arm, lying ' + n, 'print_hole_lying', 'wxz')
            a('688 play ' + n, 'bearing_shift', 'wxz')
            a('695 play ' + n, 'bearing_shift', 'wxz')
            a('Arm, pin 8 not square ' + n, (-.12, .12, 'normal', 'print_height_own, front against rear hole, 40 apart'), 't')
            a('Arm, front 695 higher than the rear ' + n, 'print_height_own', 't')
        a('Knuckle, distance of the pin holes x ' + S, 'print_pos', 'w')
        a('Knuckle, distance of the pin holes z ' + S, 'print_pos', 'w')
        a('Shrinkage knuckle ' + S, 'print_scale' + q, 'wxz', length=1.0, share='scale all' if one else None)     # without it the shells shrink alone and every hand seems to lean at 140 mm
        for j in ('inner', 'outer'):
            xz(f'Pin 5 in its glue {j} {S}', DISC, 'wxz')
        a('Knuckle, pin holes not square ' + S, (-.10, .10, 'uniform', 'print_square, both ways'), 't')
        a('Knuckle, seat face not flat ' + S, FOOT, 'w')
        a('Finger, foot not flat ' + S, FOOT, 'w')
        a('Skew of the finger ' + S, 'print_skew', 'w', length=1.0, share='skew all' if one else None)
        a('Pad thicker at one end ' + S, (-.06, .06, 'normal', OURS + 'bed level and dovetail over 62 mm'), 'w')
        a('Knuckle, height of the seat ' + S, 'print_face' + q, 'z')
        a('Finger, length ' + S, 'print_xy' + q, 'z')
        a('Shrinkage finger ' + S, 'print_scale' + q, 'z', length=62.0, share='scale all' if one else None)
        a('Knuckle, pin hole to key slot ' + S, 'print_xy' + q, 'x')
        a('Key in its slot ' + S, (-.075, .075, 'uniform', 'key 5.90 in 6.05, half of the play'), 'x')
        a('Key turned in its slot ' + S, (-.15, .15, 'uniform', 'key 5.90 in 6.05, over the 27 mm of its length'), 'k')
        a('Finger, key to pad face ' + S, 'print_xy' + q, 'x')
        a('Pad thickness ' + S, 'tpu_all', 'x')
    a('Pins 8, hole size in the jig', 'print_hole_drilled', 'wz')
    a('Rods 5, hole size in the jig', 'print_hole_drilled', 'wz')
    a('Holes 5 in the knuckles, drilled', 'print_hole_drilled', 'wz')
    c, r = (1.02, .57) if state == 'raw' else (.86, .55)                  # link_drive.py finger(): all errors between motor plate and roller, 3 sigma, at 0 mm. At 140 mm 0.08 less. The seats of the pivots are NOT in it, finger() below counts them
    a('Drive, both arms to one side', (-c, c, 'normal', 'link_drive.py: motor, plate, cam, lever plates; mm at the pad'), 'xzd')
    a('Drive, opening', (-r, r, 'normal', 'link_drive.py: motor, plate, cam, lever plates; mm at the pads'), 'xzd')
    return e


def lengths(d, S, jig=True):
    """distance pin to pin of the inner and the outer arm of side S after gluing. The jig pulls the arm to its own length, but only as far as the glue gaps allow"""
    out = []
    for k, j in enumerate(('inner', 'outer')):
        n = f'{j} {S}'
        g = lambda x: d.get(x, 0.0)
        c8 = np.maximum(8.0 + g('Hole 8 in the arm, drilled ' + n) - PIN8, GLUE) / 2
        c13 = np.maximum(P.TIP_D + g('Hole for the 695 in the arm, lying ' + n) - 12.996, GLUE) / 2
        raw = g('Arm, hole distance ' + n) + P.R * g('Shrinkage arm ' + n)
        if jig:
            col = 1 + (k if S == 'R' else 1 - k)                          # the right pair and the left pair lie mirrored on the jig: the arms change places
            play = np.maximum(JIG8 + g('Pins 8, hole size in the jig') - .1 - PIN8, .01) / 2 + np.maximum(JIG5 + g('Rods 5, hole size in the jig') - .04 - 5.0, .01) / 2
            aim = g(f'Arm jig, hole distance {col}') + P.R * g('Shrinkage arm jig') + play * g('Pin 8 in the jig ' + n)
            raw = raw + np.clip(aim - raw, -(c8 + c13), c8 + c13)
        else:
            raw = raw + c8 * g('Pin 8 in the jig ' + n)
        out.append(P.R + raw + .5 * c8 * g('Front pin 8 in its glue ' + n))
    return out


def pivot(d, S, s, j):
    """(x outward, z) error of the middle of a pivot, the error front minus rear along x outward, and (x outward, z) in the plane of the roller"""
    g = lambda x: d.get(x, 0.0)
    x0, z0 = (P.A if j == 'inner' else P.B)
    x0 = s * x0
    c = np.maximum(2 * B.BRG_R + g('Hole of a 688 seat, size') - 15.996, GLUE) / 2
    ebx, ebz = g('Shrinkage back shell') * x0 + g('Skew back shell') * (z0 - 64.6), g('Shrinkage back shell') * (z0 - 64.6)
    pR, pL = 'Shoulder post in its socket R ', 'Shoulder post in its socket L '
    rot = (g(pR + 'z') - g(pL + 'z')) / 98.8
    efx = g('Shrinkage front shell') * x0 + g('Skew front shell') * (z0 - 64.6) + .5 * (g(pR + 'x') + g(pL + 'x')) - rot * (z0 - 64.6)
    efz = g('Shrinkage front shell') * (z0 - 64.6) + .5 * (g(pR + 'z') + g(pL + 'z')) + rot * x0
    out = {}
    for w, ex, ez in (('rear', ebx, ebz), ('front', efx, efz)):
        n = f'{w} {j} {S}'
        u, v = g(f'688 in its glue {n} x'), g(f'688 in its glue {n} z')
        k = c / np.maximum(1.0, np.hypot(u, v))
        out[w] = (ex + g(f'Seat 688 {n} x') + k * u, ez + g(f'Seat 688 {n} z') + k * v)
    return s * .5 * (out['rear'][0] + out['front'][0]), .5 * (out['rear'][1] + out['front'][1]), s * (out['front'][0] - out['rear'][0]), tuple(k * ((1 - W_ROLL) * out['rear'][i] + W_ROLL * out['front'][i]) for i, k in ((0, s), (1, 1)))


W_ROLL = .5 + P.ROLL_Y / (2 * P.BRG_F)                                    # the roller runs in front of the middle: the front seat counts more


def held(o, s=1, G={}):
    """the groove holds the roller. So a pivot that sits beside its place also TURNS the arm: rad per mm of shift (x outward, z).
    Right and left differ a little: the cam turns the same way under both"""
    if (o, s) not in G:
        q, e = min(o, P.STROKE - .02), .01
        f = math.radians(P.phi(q))

        def spot(p):                                                      # the groove under the roller at the opening p, seen in the world while the cam stands at q
            x, z = P.roller(P.theta(p))
            a = s * (f - math.radians(P.phi(p)))
            return x * math.cos(a) + (z - P.MZ) * math.sin(a), -x * math.sin(a) + (z - P.MZ) * math.cos(a)
        (x0, z0), (x1, z1) = spot(q - e), spot(q + e)
        n = (z1 - z0, x0 - x1)                                            # square to the groove
        t = P.theta(q)
        (x0, z0), (x1, z1) = P.roller(t - .01), P.roller(t + .01)
        w = n[0] * (x1 - x0) + n[1] * (z1 - z0)
        G[o, s] = tuple(-k * math.radians(.02) / w for k in n)
    return G[o, s]


def finger(d, S, s, o, jig=True):
    """the four-bar of one side, exact. Returns the lean of the pad (rad, + = fingertip outside), x of the pad at half height and z of the tip, all outward"""
    g = lambda x: d.get(x, 0.0)
    ax, az, _, roll = pivot(d, S, s, 'inner')
    bx, bz, _, _ = pivot(d, S, s, 'outer')
    li, lo = lengths(d, S, jig)
    th0 = math.radians(P.theta(o))
    dx = s * g('Drive, both arms to one side') + .5 * g('Drive, opening')
    h = held(o, s)
    th = th0 + dx / (P.R * math.cos(th0)) + h[0] * roll[0] + h[1] * roll[1]
    v = (math.sin(th0), math.cos(th0))
    li = li + g('688 play inner ' + S) + g('695 play inner ' + S)         # play along the arm: only this part turns the knuckle
    lo = lo + g('688 play outer ' + S) + g('695 play outer ' + S)
    p1 = (P.A[0] + ax + li * np.sin(th), P.A[1] + az + li * np.cos(th))
    b = (P.B[0] + bx, P.B[1] + bz)
    c = np.maximum(5.0 + g('Holes 5 in the knuckles, drilled') - PIN5, .01) / 2
    pin = {}
    for j in ('inner', 'outer'):
        u, w = g(f'Pin 5 in its glue {j} {S} x'), g(f'Pin 5 in its glue {j} {S} z')
        k = c / np.maximum(1.0, np.hypot(u, w))
        pin[j] = (k * u, k * w)
    sk = 1 + g('Shrinkage knuckle ' + S)
    kx = P.OFF[0] * sk + g('Knuckle, distance of the pin holes x ' + S) + pin['outer'][0] - pin['inner'][0]
    kz = P.OFF[1] * sk + g('Knuckle, distance of the pin holes z ' + S) + pin['outer'][1] - pin['inner'][1]
    k2 = kx * kx + kz * kz
    # the outer tip pin: distance k from p1, distance lo from b
    ex, ez = b[0] - p1[0], b[1] - p1[1]
    e2 = ex * ex + ez * ez
    e = np.sqrt(e2)
    m = (k2 - lo * lo + e2) / (2 * e)
    h = np.sqrt(k2 - m * m)
    px, pz = (m * ex - h * ez) / e, (m * ez + h * ex) / e
    lean = np.arctan2(kz, kx) - np.arctan2(pz, px)
    knuckle = lean
    lean = lean + (g('Knuckle, seat face not flat ' + S) + g('Finger, foot not flat ' + S)) / SEAT_L + g('Skew of the finger ' + S) + g('Pad thicker at one end ' + S) / L_PAD
    H = P.H_SEAT + g('Knuckle, height of the seat ' + S)
    x = p1[0] - P.T_PAD + pin['inner'][0] + (H + 31.0) * np.sin(lean) - g('Knuckle, pin hole to key slot ' + S) - g('Key in its slot ' + S) - g('Finger, key to pad face ' + S) - g('Pad thickness ' + S)
    z = p1[1] + P.T_PAD * np.sin(knuckle) + H + 62.0 + g('Finger, length ' + S) + g('Shrinkage finger ' + S)
    return lean, x, z


def turn(d, S, s):
    """turn of the pad about z, mm between front and rear edge (27 apart), + = front edge outside. Both arms count half"""
    g = lambda x: d.get(x, 0.0)
    t = 0.0
    for j in ('inner', 'outer'):
        t = t + .5 * (pivot(d, S, s, j)[2] / D_BASE + g(f'Arm, pin 8 not square {j} {S}') / 40 + g(f'Arm, front 695 higher than the rear {j} {S}') / D_TIP)
    return (t + g('Knuckle, pin holes not square ' + S) / 26.4) * W_PAD + g('Key turned in its slot ' + S)


F_ = {'wedge': lambda d, o, j: (finger(d, 'R', 1, o, j)[0] + finger(d, 'L', -1, o, j)[0]) * L_PAD,
      'wedge80': lambda d, o, j: F_['wedge'](d, o, j) * (L_PAD + 18) / L_PAD,       # the finger of 80 mm: the same angles over 79.6
      'drift': lambda d, o, j: F_['wedge'](d, o, j) - F_['wedge'](d, 0, j),
      'lean': lambda d, o, j: finger(d, 'R', 1, o, j)[0] * L_PAD,
      'turn': lambda d, o, j: turn(d, 'R', 1) + turn(d, 'L', -1),
      'height': lambda d, o, j: finger(d, 'R', 1, o, j)[2] - finger(d, 'L', -1, o, j)[2],
      'tip': lambda d, o, j: .5 * (finger(d, 'R', 1, o, j)[2] + finger(d, 'L', -1, o, j)[2]),
      'opening': lambda d, o, j: finger(d, 'R', 1, o, j)[1] + finger(d, 'L', -1, o, j)[1] - .24,      # -0.24: the springs hold the rollers at the closing wall, link_drive.py
      'middle': lambda d, o, j: .5 * (finger(d, 'R', 1, o, j)[1] - finger(d, 'L', -1, o, j)[1])}
USE = dict(wedge='w', wedge80='w', drift='wd', lean='w', turn='t', height='zw', tip='zw', opening='xw', middle='xw')


def loop(kind, name, need, o, state, printers='two', jig=True, key=True, drive=True, extra=None, samples=60_000):
    """one stack of the mechanism"""
    st = Quick(name, need=need, samples=samples)
    f = F_[kind]
    for n, t, k, use in errors(state, printers):
        if not (set(use) & set(USE[kind]) or (kind == 'turn' and key and use == 'k')):
            continue
        if kind == 'lean' and (n.endswith(' L') or ' L ' in n and 'Shoulder' not in n):
            continue
        if not drive and 'd' in use:
            continue
        if not jig and 'jig' in n and not n.startswith('Pin 8'):
            continue
        st.add(n, 0.0, t, **k)
    for n, t in (extra or {}).items():
        st.add(n, 0.0, t)
    st.chain(lambda d: f(d, o, jig) + sum((d[n] for n in (extra or {})), 0.0) + 0.0)
    st.state, st.group = state, kind
    return st


# ================================================================ what a wedge means: which part of the pads touches
E_PAD, LAND = 67.0, .52                                                   # N/mm2 for TPU 95A (dev/simulation/finray/compare_final.py), share of the face that is not grip groove (common/fingers.py)
K_PAD = E_PAD * LAND / 4.0 * W_PAD                                        # N per mm of press and mm of height, two pads of 2.0 in line
C_TURN = 2 * (2 * (2 / 40e3 + 1 / 18e3 + 6e-5) / P.perp(P.TH_C) ** 2 + 5.8e-7)       # rad per N mm, both fingers. Bearing seats 20 kN/mm and balls: link/calc.py. Arm 400 mm2 x 3500 N/mm2 / 78. Finger 0.16 mm at 100 N


def touch(W, F):
    """length of the pads that touches (mm) and the middle of the force over the seat, for a wedge W (mm over the pad, + = tips apart) and a grip F, both fingers against each other"""
    z = np.linspace(.4, 62.0, 309)
    dz = z[1] - z[0]
    W = np.atleast_1d(np.asarray(W, float))

    def press(psi):
        gap = psi[:, None] * z[None]
        gap = gap - gap.min(1, keepdims=True)
        lo, hi = np.zeros(W.shape), np.full(W.shape, 5.0)
        for _ in range(40):
            m = (lo + hi) / 2
            q = K_PAD * np.clip(m[:, None] - gap, 0, None).sum(1) * dz
            lo, hi = np.where(q < F, m, lo), np.where(q < F, hi, m)
        p = np.clip(hi[:, None] - gap, 0, None)
        return p, (p * z).sum(1) / p.sum(1)
    a, b = np.full(W.shape, -.2), np.full(W.shape, .2)                    # the angle under load: more angle, lower force, less bending, so there is one solution
    for _ in range(45):
        m = (a + b) / 2
        up = W / L_PAD + C_TURN * F * (P.H_SEAT + press(m)[1]) > m
        a, b = np.where(up, m, a), np.where(up, b, m)
    p, zc = press((a + b) / 2)
    return (p > 0).sum(1) * dz, zc


# ================================================================ chains without the mechanism
floor_of = lambda v: up(B.CB - v['seat'] - B.YB)                            # floor of a 688 seat over the bed, both shells: 1.45 is printed 1.4, 1.6 is printed 1.6


def play_y(name, need, state, arm='outer', v=NOW):
    """end play of an arm between the front and the rear 688"""
    s = Stack(name, need=need)
    collar, floor = P.COLLAR, floor_of(v)
    s.add('Back shell, seat floor to the parting line', B.Y0 - B.YB - floor, 'print_height_tall')
    s.add('Front shell, seat floor to the parting line', B.YF - B.Y0 - floor, 'print_height_tall')
    s.add('Parting faces do not lie flat on each other', 0, (0, .1, 'uniform', OURS + 'half of print_flat_60'))
    for w in ('rear', 'front'):
        s.add(f'688 {w}, width', 5.0, 'bearing_width', gain=-1)
        s.add(f'688 {w}, not fully home', 0, (0, .05, 'uniform', OURS + 'glue or a chip under the ring'), gain=-1)
    s.add('688, play along the axis, both', 0, (.05, .166, 'uniform', 'bearing_play_axial, the row of the 695, two bearings'))
    q = '_' + state
    if arm == 'outer':
        w = P.ARM_F - P.ARM_B + 2 * collar
        s.add('Outer arm over both collars', w, 'print_xy' + q, gain=-1)
        s.add('Outer arm, shrinkage', 0, 'print_scale' + q, length=w, gain=-1)
    else:
        w = P.LEV_Y[0] - (P.ARM_B - collar)
        s.add('Inner arm, rear collar to the bed of the lever plate', w, 'print_xy' + q, gain=-1)
        s.add('Inner arm, shrinkage', 0, 'print_scale' + q, length=w, gain=-1)
        s.add('Lever plate, thickness', 4.0, 'cnc_m_6', gain=-1)
        s.add('Lever cover, skin and collar over the plate', P.ARM_F + collar - P.LEV_Y[1], 'print_xy' + q, gain=-1)
    s.state, s.group = state, 'y'
    return s


def knuckle_y(name, need, state, high, other=False):
    """play of a knuckle with its shim between the two 695 of one arm tip. high = printed height of the knuckle"""
    s = Stack(name, need=need)
    q = '_' + state
    s.add('Arm, distance of the two bearing floors', 2 * 17.6, 'print_xy' + q)
    s.add('Arm, shrinkage', 0, 'print_scale' + q, length=35.2)
    for w in ('rear', 'front'):
        s.add(f'695 {w}, width', 4.0, 'bearing_width', gain=-1)
        s.add(f'695 {w}, not fully home', 0, (0, .05, 'uniform', OURS + 'glue or a chip under the ring'), gain=-1)
    s.add('695, play along the axis, both', 0, (.05, .166, 'uniform', 'bearing_play_axial, two bearings'))
    s.add('Knuckle, height', high, 'print_height_tall', gain=-1)
    s.add('Shim 0.5', .5, 'shim_0_5', gain=-1)
    s.state, s.group = state, 'y'
    return s


def both_knuckles(name, state, high):
    """smallest play of the FOUR places (2 knuckles x 2 arms): one knuckle in two arms"""
    s = Quick(name, need=(0, None), samples=60_000)
    q = '_' + state
    for S, _ in SIDES:
        s.add(f'Knuckle {S}', high, 'print_height_tall')
        for j in ('inner', 'outer'):
            n = f'{j} {S}'
            s.add(f'Bearing floors {n}', 35.2, 'print_xy' + q)
            s.add(f'Shrinkage {n}', 0, 'print_scale' + q, length=35.2)
            for w in 'ab':
                s.add(f'695 {w} {n}', 4.0, 'bearing_width')
                s.add(f'695 not home {w} {n}', 0, (0, .05, 'uniform', OURS + 'glue or a chip under the ring'))
            s.add(f'695 play {n}', 0, (.05, .166, 'uniform', 'bearing_play_axial, two bearings'))
            s.add(f'Shim {n}', .5, 'shim_0_5')
    s.chain(lambda d: np.minimum.reduce([d[f'Bearing floors {j} {S}'] + d[f'Shrinkage {j} {S}'] + d[f'695 play {j} {S}'] - d[f'Shim {j} {S}'] - d[f'Knuckle {S}']
                                         - sum(d[f'695 {w} {j} {S}'] + d[f'695 not home {w} {j} {S}'] for w in 'ab') for S in 'RL' for j in ('inner', 'outer')]))
    s.state, s.group = state, 'y'
    return s


def side_offset(name, need, state, printers='two', v=NOW):
    """fingertip right against fingertip left along y. The arms may stand anywhere in their end play"""
    s = Quick(name, need=need, samples=60_000)
    y = {j: play_y('x', (None, None), state, j, v=v).result for j in ('outer',)}['outer']
    k = knuckle_y('x', (None, None), state, up(P.KN_Y + v['bed'])).result
    for S, i in SIDES:
        s.add('Arms in their end play ' + S, 0, (-1, 1, 'uniform', 'anywhere in the end play'))
        s.add('Knuckle in its play ' + S, 0, (-1, 1, 'uniform', 'anywhere in its play'))
        s.add('End play ' + S, y.mean, (min(y.usual[0] - y.mean, -.01), y.usual[1] - y.mean, 'normal', 'the stack "End play of an outer arm"'))
        s.add('Play of the knuckle ' + S, k.mean, (k.usual[0] - k.mean, k.usual[1] - k.mean, 'normal', 'the stack "Knuckle and shim between the bearings"'))
        s.add('Skew of the arms ' + S, 0, 'print_skew', length=P.R, share=('skew all' if i > 0 else '-skew all') if printers == 'one' else None)
        s.add('Pins 5 lean along y ' + S, 0, (-.12, .12, 'normal', OURS + '0.12 on 31 (print_height_own) gives 0.3 at the fingertip'), )
        s.add('Finger, width and foot ' + S, 0, 'print_height_tuned')
    f = lambda d, S: .5 * np.maximum(d['End play ' + S], 0) * d['Arms in their end play ' + S] + .5 * np.maximum(d['Play of the knuckle ' + S], 0) * d['Knuckle in its play ' + S] + d['Skew of the arms ' + S] + 72.8 / D_TIP * d['Pins 5 lean along y ' + S] + d['Finger, width and foot ' + S]
    s.chain(lambda d: f(d, 'R') - f(d, 'L'))
    s.state, s.group = state, 'y'
    return s


def play_tip(name, need, o):
    """movement of one fingertip from the play of the eight bearings alone (roller and gear: link_drive.md)"""
    s = Stack(name, need=need)
    h, th = P.H_SEAT + 62.0, math.radians(P.theta(o))
    p = P.perp(P.theta(o))
    for j in ('inner', 'outer'):
        for b in ('688', '695'):
            along = h * 1.0 / p                                           # play along the arm turns the knuckle
            s.add(f'{b} of the {j} arm', 0, 'bearing_play', gain=along + (math.sin(th) if j == 'inner' else 0))
    s.state, s.group = 'tuned', 'play'
    return s


def seat688(name, state, d=2 * B.BRG_R):
    s = Stack(name, need=(.02, .15))
    s.add('Seat in the shell, diameter', d, 'print_hole_' + state)
    s.add('688 outside', 16.0, 'bearing_od', gain=-1)
    s.state, s.group = state, 'seat'
    return s


# ---- smallest gaps. Points measured in the CAD (closest points of the two solids, right side), n = unit vector from the second part to the first one
def gap(name, need, o, nominal, n, pt1, piv1, pt2, piv2, state, parts):
    """pt = (across, along) in the frame of the arm, piv = its pivot in the shell. piv2 = None: the second point stands in the shell"""
    s = Stack(name, need=need)
    s.add('Gap in the CAD', nominal, (0, 1e-6, 'uniform', 'measured in the CAD'))
    th = P.theta(o)
    d = lambda q, piv: tuple((a - b) / math.radians(1e-3) for a, b in zip(P.pt(th + 5e-4, *q, o=piv), P.pt(th - 5e-4, *q, o=piv)))
    v1 = d(pt1, piv1)
    v2 = d(pt2, piv2) if piv2 else (0, 0)
    s.add('Angle of the arms', 0, (-.9, .9, 'normal', 'link_drive.csv, error of the opening at 140 mm, for one arm'), unit='deg', gain=math.radians(1) * (n[0] * (v1[0] - v2[0]) + n[1] * (v1[1] - v2[1])))
    for c, k in zip('xz', n):
        s.add(f'Shell, distance of the two places {c}', 0, 'print_pos', gain=k)
    for q, t in parts:
        s.add(q, 0, t)
    s.state, s.group = state, 'gap'
    return s


RING = (-.06, .06, 'uniform', '688 in its glue, half of the gap of a tuned seat')
PIN = (-.05, .05, 'uniform', 'pin 8 in its glue, half of the gap of a drilled hole')
BIG = (-.10, .10, 'uniform', '695 in its glue, half of the gap of a lying hole')


def gaps(state, v=NOW):
    f = 'print_face_' + state
    arm = lambda n: [(f'{n}: face against its pin hole', 'print_height_own'), (f'{n}: pin in its glue', PIN), (f'{n}: bearing in its glue', RING), (f'{n}: play of the 688', 'bearing_shift')]
    out = [gap('Inner arm to outer arm, hubs, 140 mm', (.1, None), 140, .51, (-.83, .55), (7.3, 10.3), P.A, (-8.9, -1.1), P.B, state, arm('Inner arm') + arm('Outer arm')),
           gap('Outer arm to the shoulder of the back shell, 140 mm', (.1, None), 140, .60, (-.49, .87), (8.8, -2.7), P.B, None, None, state, arm('Outer arm') + [('Shoulder block of the back shell', f)]),
           gap('Lever plate to the crown of the front shell, 140 mm', (.1, None), 140, .52, (.86, -.50), (-7.6, -6.8), P.A, None, None, state,
               [('Lever plate, outline', (-.1, .1, 'normal', 'cnc_m_30, one side')), ('Pin 8 in the plate', (-.02, .02, 'uniform', 'g6 in +0.01/+0.03')), ('Front 688 in its glue', RING), ('Play of the 688', 'bearing_shift'), ('Crown of the front shell', f)])]
    s = Stack('Knuckle to the back of the outer arm, closed', need=(.1, None))
    s.add('Gap in the CAD', .48, (0, 1e-6, 'uniform', 'measured in the CAD'))
    s.add('Closed 2.5 mm further, worn pads', 0, (-.04, 0, 'uniform', 'the knuckle turns 1.9 degrees in the arm, 1 mm over the pin'))
    s.add('Outer arm: back against the seats of the 695', 0, 'print_height_own')
    s.add('695 in its glue', 0, BIG)
    s.add('695 play', 0, 'bearing_shift')
    s.add('Knuckle: pin hole to its outside', 0, f, gain=-1)
    s.add('Knuckle: place of the pin hole', 0, 'print_pos', gain=-1)
    s.add('Pin 5 in its glue', 0, (-.05, .05, 'uniform', 'half of the gap of a drilled hole'))
    s.state, s.group = state, 'gap'
    out.append(s)
    s = Stack('Knuckle to the side wall of an arm, collar on the bearing', need=(.1, None))
    s.add('Arm, wall to the floor of the bearing', 17.6 - P.TIP_IN, 'print_xy_' + state, gain=-1)
    s.add('695, width', 4.0, 'bearing_width')
    s.add('695 not fully home, play along the axis', 0, (-.08, .05, 'uniform', 'bearing_play_axial, glue'))
    s.state, s.group = state, 'gap'
    out.append(s)
    s = Stack('Arm to the cheek of the shell, collar on the bearing', need=(.1, None))
    s.add('Collar of the arm', P.COLLAR, 'print_face_' + state)
    s.add('Arm face', 0, 'print_face_' + state, gain=-1)
    s.add('Cheek over the floor of the seat', up(B.CB - B.YB) - floor_of(v), 'print_height_own', gain=-1)      # 6.5 over the bed prints 6.6
    s.add('688, width', 5.0, 'bearing_width')
    s.add('688, play along the axis', 0, (-.083, 0, 'uniform', 'bearing_play_axial'))
    s.state, s.group = state, 'gap'
    out.append(s)
    return out


def end_of_pin(name, state, which, v=NOW, pin='pin_length_raw'):
    """air between the end of a pin 8 and the part behind it, when the arm is pushed that way until its collar lies on the inner ring"""
    s = Stack(name, need=(0, None))
    floor = floor_of(v)
    if which == 'door':
        s.add('Back shell, floor of the seat over the bed', floor, 'print_height_tuned')
        s.add('Rear door, skin behind the bearing', up(B.CB - v['seat'] - v['door'] - B.YB), 'print_height_tuned', gain=-1)
        s.add('Door stands in or out', 0, (-.15, .15, 'uniform', OURS + 'two countersunk screws hold it, 0.2 of air to its ledge'))
    else:
        s.add('Shell, floor of the seat over the skin', floor - up(B.CB - v['seat'] - (.75 if which == 'plate' else .45) - B.YB), 'print_height_own')
    s.add('688, width', 5.0, 'bearing_width')
    s.add('688, not fully home', 0, (0, .05, 'uniform', OURS + 'glue or a chip under the ring'))
    s.add('688, play along the axis', 0, (.0125, .0415, 'uniform', 'bearing_play_axial, half'), gain=-1)
    if which == 'plate':                                                  # pin 8 x 12: the gauge sets its rear end, the length goes to the front
        s.add('Lever cover, collar over the plate', P.ARM_F + P.COLLAR - P.LEV_Y[1], 'print_xy_' + state)
        s.add('Lever plate, thickness', 4.0, 'cnc_m_6')
        s.add('Pin 8 x 12 stands out at the rear', .3, 'print_xy_tuned')
        s.add('Pin 8 x 12, length', 12.0, pin, gain=-1)
    else:                                                                 # pin 8 x 24: jig or gauge set its outer end
        s.add('Collar of the arm', P.COLLAR, 'print_face_' + state)
        s.add('Pin 8 x 24 stands out of the arm', 5.85, 'print_xy_tuned', gain=-1)
    s.state, s.group = state, 'pin'
    return s


def pin_cam(name, state, v=NOW):
    """rear end of the pin 8 x 12 over the front face of the cam, arm at the rear. The pin stands 35 mm beside the motor axis, over the disc"""
    s = Quick(name, need=(0, None), samples=60_000)
    lug, arm, q = up(P.YR - B.YB), P.LEV_Y[0] - P.ARM_B + P.COLLAR, '_' + state
    r0 = math.hypot(P.A[0], P.A[1] - P.MZ) / 18.0                         # the wobble is measured at the edge of the turning face, radius 18
    s.add('Lugs of the motor plate over the seats', lug - floor_of(v), 'print_height_tall')
    s.add('Motor plate not flat', 0, (-.1, .1, 'uniform', 'drawing: flat within 0.1 (sheet_flat_90_tuned)'))
    s.add('Turning face over the fixed ring', P.YM - P.YR, 'motor_small')
    s.add('Cam, front face over the boss', v['front'] - P.YM, 'cnc_m_30')
    s.add('Hard layer', 0, (.04, .06, 'uniform', 'anod_hard_groove, two faces'))
    s.add('Warm shell grows (0 to 35 °C more)', 0, expansion(lug - floor_of(v), 'PET-CF up', (0, 35)))
    s.add('Moisture, shell', 0, 'print_water_up', length=lug - floor_of(v), share='water')
    s.add('Wobble of the turning face', 0, (0, .1, 'uniform', 'motor_runout, half of 0.2'))
    s.add('Wobble, direction', 0, (0, 2 * math.pi, 'uniform', 'any'))
    s.add('Pin 8 x 12 stands out at the rear', .3, 'print_xy_tuned')
    s.add('688, play along the axis', 0, (.0125, .0415, 'uniform', 'bearing_play_axial, half'))
    minus = [c.name for c in s.items if not c.name.startswith('Wobble')]
    s.add('688, width', 5.0, 'bearing_width')
    s.add('688, not fully home', 0, (0, .05, 'uniform', OURS + 'glue or a chip under the ring'))
    s.add('Inner arm, rear collar to the bed of the lever plate', arm, 'print_xy' + q)
    s.add('Inner arm, shrinkage', 0, 'print_scale' + q, length=arm)
    s.add('Moisture, arm', 0, 'print_water_flat', length=arm, share='water')
    plus = [c.name for c in s.items if c.name not in minus and not c.name.startswith('Wobble')]
    turn_ = np.radians(np.linspace(0, P.PHI + P.PARK, 13))
    s.chain(lambda d: sum(d[n] for n in plus) - sum(d[n] for n in minus) - r0 * d['Wobble of the turning face'] * np.max([np.cos(d['Wobble, direction'] - f) for f in turn_], axis=0))
    s.state, s.group = state, 'pin'
    return s


def tip_pins(state):
    s = Stack('Pin 5 x 36 to the front wall of the arm, set 2.9 mm deep', need=(.1, None))
    s.add('Bore of the arm, rear face to its closed end', P.TIP_Y + 19.0, 'print_xy_' + state)
    s.add('Depth of the rear end, by caliper', 2.9, (-.2, .2, 'normal', OURS + 'depth rod of the caliper, glue wet'), gain=-1)
    s.add('Pin 5 x 36, length', 36.0, 'pin_length_raw', gain=-1)
    s.add('Knuckle moves in its play', 0, (-.3, .3, 'uniform', 'half of the stack "Knuckle and shim", largest'))
    s.state, s.group = state, 'pin'
    t = Quick('M5 screw in the hole of the finger, key in its slot: air left', need=(0, None), samples=60_000)
    t.add('Hole 5.5 in the finger', 5.5, 'print_hole_' + state)
    t.add('Screw M5', 4.9, (-.1, .1, 'uniform', OURS + 'thread 4.8 to 5.0 outside'))
    t.add('Key free in its slot, each way', .075, (-.05, .05, 'normal', 'key 5.90 in 6.05, filed until it goes in'))
    for c in 'xy':
        t.add('Slot of the M5 nut ' + c, 0, 'print_pos')
        t.add('Hole of the finger beside its key ' + c, 0, 'print_pos')
    t.add('Knuckle, key slot to nut slot', 0, 'print_pos')
    t.add('M5 nut free in its slot, each way', .15, (.05, .22, 'uniform', 'nut 7.78 to 8.00 in 8.20'))
    t.chain(lambda d: (d['Hole 5.5 in the finger'] - d['Screw M5']) / 2 - np.hypot(np.maximum(np.abs(d['Slot of the M5 nut x'] + d['Hole of the finger beside its key x'] + d['Knuckle, key slot to nut slot']) - np.maximum(d['Key free in its slot, each way'], 0) - d['M5 nut free in its slot, each way'], 0), np.maximum(np.abs(d['Slot of the M5 nut y'] + d['Hole of the finger beside its key y']) - d['M5 nut free in its slot, each way'], 0)))
    t.state, t.group = state, 'pin'
    return [s, t]


# ================================================================ all stacks
STEP = FOIL * L_PAD / SEAT_L                                              # what one sheet of foil under one end of the foot does to the tip
AFTER = {'Foil, whole sheets only': (-STEP / 2, STEP / 2, 'uniform', 'half of one sheet, on one of the two fingers'), 'Feeler gauge': (-.05, .05, 'uniform', OURS + 'blades in steps of 0.05, soft pads'),
         'The feet settle after the last tightening': (-.05, .05, 'normal', OURS + 'plastic and foil give a little at 0.55 N m')}


def foil(name, o, state='tuned'):
    """what is left of the wedge when the pads were set with foil in the closed hand"""
    if o:
        return loop('drift', name, (-.5, .5), o, state, extra=AFTER)
    s = Stack(name, need=(-.5, .5))
    for n, t in AFTER.items():
        s.add(n, 0, t)
    s.state, s.group = state, 'foil'
    return s


def all_stacks(state):
    t = state == 'tuned'
    hk = lambda v: up(P.KN_Y + v['bed'])
    L = [loop('wedge', 'Pads parallel, closed: tips against lower ends', (-.5, .5), 0, state),
         loop('wedge', 'Pads parallel, closed, all parts from ONE printer', (-.5, .5), 0, state, 'one'),
         loop('wedge', 'Pads parallel, 140 mm open', (-.5, .5), 140, state),
         loop('wedge', 'Pads parallel, closed, arms glued without the jig', (-.5, .5), 0, state, jig=False),
         loop('wedge', 'Pads parallel, closed, no jig, inner and outer arm from different printers', (-.5, .5), 0, state, 'crossed', jig=False),
         loop('lean', 'Lean of one pad over its length', (-.5, .5), 0, state)]
    L.append(loop('wedge80', 'Pads parallel, closed, long fingers of 80 mm', (-.5, .5), 0, state))
    if t:
        L += [foil('Pads parallel, closed, set with foil', 0), foil('Pads parallel, 140 mm open, set with foil while closed', 140)]
    L += [loop('turn', 'Pads turned: front edge against rear edge', (-.5, .5), 0, state),
          loop('turn', 'Pads turned, screws tightened with the pads pressed together', (-.5, .5), 0, state, key=False),
          loop('height', 'Right fingertip higher than the left, closed', (-.5, .5), 0, state),
          loop('height', 'Right fingertip higher than the left, closed, ONE printer', (-.5, .5), 0, state, 'one'),
          loop('height', 'Right fingertip higher than the left, 140 mm open', (-.5, .5), 140, state),
          loop('tip', 'Fingertips over the flange, closed', (None, None), 0, state),
          side_offset('Right fingertip beside the left (y), as drawn', (-1, 1), state),
          side_offset('Right fingertip beside the left (y), with the changes', (-1, 1), state, v=NEW),
          loop('middle', 'Middle of the pads against the middle of the hand, closed', (-1, 1), 0, state),
          loop('middle', 'Middle of the pads against the middle of the hand, 140 mm open', (-1, 1), 140, state),
          loop('middle', 'Middle of the pads, closed, arms and fingers alone', (-1, 1), 0, state, drive=False),
          loop('opening', 'Opening fully open', (139, 142), 140, state),
          loop('opening', 'Opening fully open, by hand with the printed trial cam (step 9)', (138, 142), 140, state, extra={'Trial cam: play of the roller, hand pushed open or shut': (.24 - .75, .24 + .75, 'uniform', 'link_drive.csv: play 0.15 to 0.36, middle 0.26, times 2.9 for each side, no springs')}),
          loop('opening', 'Opening closed: how far the pads miss or press', (-2.5, 2.5), 0, state),
          seat688('688 bearing in the shell, gap for the glue', state)]
    for tag, v in (('as drawn', NOW), ('with the change', NEW)):
        L += [play_y('End play of an outer arm, ' + tag, (.1, .6), state, v=v),
              play_y('End play of an inner arm, ' + tag, (.1, .6), state, 'inner', v=v),
              knuckle_y('Knuckle and shim between the bearings of one arm, ' + tag, (.02, None), state, hk(v)),
              both_knuckles('Tightest of the four knuckle places of a hand, ' + tag, state, hk(v))]
    L += tip_pins(state)
    for tag, v in (('as drawn', NOW), ('with the change', NEW)):
        L += [end_of_pin('Front pin of the inner arm to the front shell, ' + tag, state, 'plate', v), end_of_pin('Pins of the outer arm to the shells, ' + tag, state, 'shell', v),
              end_of_pin('Rear pin of the inner arm to the ' + ('back shell, ' if v is NEW else 'rear door, ') + tag, state, 'shell' if v is NEW else 'door', v), pin_cam('Pin 8 x 12 over the front face of the cam, ' + tag, state, v)]
    L += gaps(state)
    L[-1].name += ', as drawn'
    s = gaps(state, NEW)[-1]
    s.name += ', with the change'
    L.append(s)
    if t:
        L += [play_tip(f'Play of one fingertip from the bearings alone, {o} mm', (None, .6), o) for o in (0, 70, 140)]
    return L


# ================================================================ pictures and page
BLUE, RED, GREY, INK, GREEN = '#257de0', '#dc3c3d', '#8a8f98', '#191919', '#2f9e6e'


def fig(w, h, n=1):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    f = Figure(figsize=(w, h), layout='constrained')
    FigureCanvasAgg(f)
    a = f.subplots(1, n, squeeze=False)[0]
    for x in a:
        x.spines[['top', 'right']].set_visible(False)
        x.tick_params(colors=INK, labelsize=9)
    return f, a


def wedge_picture(D, path):
    f, a = fig(10.5, 4.2, 2)
    b = np.linspace(-1.9, 1.9, 77)
    a[0].hist(D['Pads parallel, closed: tips against lower ends'].result.values, b, color=GREY, label='without foil')
    a[0].hist(D['Pads parallel, closed, set with foil'].result.values, b, color=BLUE, alpha=.75, weights=np.full(len(D['Pads parallel, closed, set with foil'].result.values), .1), label='with foil\n(height x 0.1)')
    for x in (-.5, .5):
        a[0].axvline(x, color=RED, lw=1.2)
    a[0].set(xlabel='tips apart (+) or lower ends apart (-), mm', yticks=[], title='Wedge between the closed pads')
    s = D['Pads parallel, closed: tips against lower ends'].result
    g = [(k, v) for k, v in grouped(s)][:7][::-1]
    a[1].barh([k for k, _ in g], [v for _, v in g], color=BLUE)
    a[1].set(xlabel='share of the scatter, %', title='Where the wedge comes from')
    a[0].legend(frameon=False, fontsize=8, loc='upper left')
    a[0].set_ylim(0, a[0].get_ylim()[1] * 1.25)
    f.savefig(path, dpi=120)


def play_picture(D, path):
    f, a = fig(10.5, 3.8, 2)
    for x, n, need, b, t in ((a[0], 'End play of an outer arm, ', (.1, .6), np.linspace(-.2, 1.5, 69), 'End play of an arm'), (a[1], 'Tightest of the four knuckle places of a hand, ', (0,), np.linspace(-.4, .8, 61), 'Play of the tightest knuckle')):
        x.hist(D[n + 'as drawn'].result.values, b, color=GREY, label='as drawn')
        x.hist(D[n + 'with the change'].result.values, b, color=BLUE, alpha=.65, label='with the change')
        for q in need:
            x.axvline(q, color=RED, lw=1.2)
        x.set(xlabel='mm', yticks=[], title=t)
        x.legend(frameon=False, fontsize=8)
    f.savefig(path, dpi=120)


def family(k):
    for a, b in (('Arm, distance', 'arm, distance of the bearing floors'), ('Arm, wall', 'arm, wall to the bearing floor'), ('Arm, shrinkage', 'shrinkage of the arm'), ('Shoulder block', 'shoulder of the back shell'), ('Bearing floors', 'arms, distance of the bearing floors'), ('Knuckle L', 'height of the knuckles'), ('Knuckle R', 'height of the knuckles'),
                 ('Pins 5 lean', 'pins 5 not square'), ('Shim', 'shims'), ('Slot of the M5 nut', 'slot of the M5 nut'), ('M5 nut free', 'slot of the M5 nut'), ('Knuckle, key slot', 'slot of the M5 nut'), ('Hole of the finger', 'finger, key to hole'), ('Knuckle, distance of the pin holes', 'pin holes of the knuckle'), ('Pin 5 in its glue', 'pins 5 in their glue'), ('Pin 8 in the jig', 'play of the pins in the arm jig'), ('Arm jig, hole', 'holes of the arm jig'), ('Pins 8, hole size', 'play of the pins in the arm jig'),
                 ('Rods 5', 'play of the pins in the arm jig'), ('Arm, hole distance', 'hole distance of the arms'), ('Shrinkage arm', 'shrinkage of the arms'), ('scale', 'shrinkage'), ('688 in its glue', '688 bearings in their glue'), ('Hole of a 688', '688 bearings in their glue'),
                 ('Seat 688', 'places of the 688 seats'), ('Knuckle, seat', 'faces of knuckle and foot'), ('Finger, foot', 'faces of knuckle and foot'), ('Skew of the finger', 'finger or pad not square'), ('skew', 'printer not square'), ('Pad thicker', 'finger or pad not square'), ('Front pin 8', 'pins 8 in their glue'),
                 ('Hole 8', 'pins 8 in their glue'), ('Hole for the 695', '695 in their glue'), ('688 play', 'play of the bearings'), ('695 play', 'play of the bearings'), ('Drive', 'drive: motor, cam, lever plates'), ('Finger, length', 'length of the fingers'), ('Shrinkage finger', 'length of the fingers'),
                 ('Knuckle, height of', 'seat of the knuckle'), ('Shrinkage', 'shrinkage of shells and jig'), ('Skew', 'printer not square'), ('Shoulder', 'shoulder posts'), ('Pad thickness', 'thickness of the pads'), ('Key turned', 'play of the finger key'), ('Knuckle, pin holes not', 'pin holes of the knuckle not square'),
                 ('Finger, key', 'finger, key to pad'), ('Knuckle, pin hole', 'knuckle, pin hole to key slot'), ('Arm, ', 'pins and bearings of the arm not square'), ('Holes 5', 'pins 5 in their glue'), ('Arms in', 'place of the arms in their end play'), ('Knuckle in', 'place of the knuckles in their play')):
        if k.startswith(a):
            return b
    return k[0].lower() + k[1:] if not k[:1].isdigit() else k


def grouped(r):
    g = {}
    for k, p, _ in r.sensitivity:
        g[family(k)] = g.get(family(k), 0) + p
    return sorted(g.items(), key=lambda q: -q[1])


def pc(p):
    return 'under 0.01 %' if p < .01 else f'{p:.2g} %' if p < 10 else f'{p:.0f} %'


CHECK = ('fits', 'fits, with a check while building', 'change')
VERDICT = {'Pads parallel, closed: tips against lower ends': 1, 'Pads parallel, closed, all parts from ONE printer': 1, 'Pads parallel, 140 mm open': 1, 'Pads parallel, closed, arms glued without the jig': 1, 'Lean of one pad over its length': 1,
           'Pads parallel, closed, no jig, inner and outer arm from different printers': 1, 'Pads parallel, 140 mm open, set with foil while closed': 1,
           'Pads turned: front edge against rear edge': 1, 'Right fingertip higher than the left, closed': 1, 'Right fingertip higher than the left, closed, ONE printer': 1, 'Right fingertip higher than the left, 140 mm open': 1,
           'Right fingertip beside the left (y), as drawn': 1, 'Middle of the pads against the middle of the hand, closed': 1, 'Middle of the pads against the middle of the hand, 140 mm open': 1, 'Opening fully open': 1,
           '688 bearing in the shell, gap for the glue': 1, 'End play of an outer arm, as drawn': 2, 'End play of an inner arm, as drawn': 2, 'End play of an outer arm, with the change': 1, 'End play of an inner arm, with the change': 1,
           'Pads parallel, closed, long fingers of 80 mm': 1, 'Opening fully open, by hand with the printed trial cam (step 9)': 1, 'Pin 5 x 36 to the front wall of the arm, set 2.9 mm deep': 1,
           'Front pin of the inner arm to the front shell, as drawn': 2, 'Front pin of the inner arm to the front shell, with the change': 1, 'Pins of the outer arm to the shells, as drawn': 1, 'Pins of the outer arm to the shells, with the change': 1,
           'Rear pin of the inner arm to the rear door, as drawn': 2, 'Pin 8 x 12 over the front face of the cam, as drawn': 2, 'Pin 8 x 12 over the front face of the cam, with the change': 1,
           'Knuckle and shim between the bearings of one arm, as drawn': 2, 'Tightest of the four knuckle places of a hand, as drawn': 2}


def facts(D, R):
    """numbers of the page that are not a stack"""
    q = {}
    grid = np.linspace(-1.6, 1.6, 129)
    w, set_ = D['Pads parallel, closed: tips against lower ends'].result.values, D['Pads parallel, closed, set with foil'].result.values
    for F in (20, 50):
        c = touch(grid, F)[0]
        q[f'aim{F}'] = float(np.mean(grid[c > c.max() - .5]))
        q[f'before{F}'] = float(np.median(np.interp(w, grid, c)))
        q[f'after{F}'] = float(np.median(np.interp(set_ + q[f'aim{F}'], grid, c)))
    W = np.abs(D['Pads parallel, closed: tips against lower ends'].result.values)
    q['sheets'], q['sheets_most'] = float(np.median(W) / STEP), math.ceil(np.percentile(W, 99.73) / STEP)
    a = 35 * max(MATERIALS['PET-CF flat']) * 1e-6                         # shell 35 degrees warmer than the arms
    hot = {'Shrinkage back shell': a, 'Shrinkage front shell': a}
    q['hot_wedge'], q['hot_open'] = float(F_['wedge'](hot, 0, True)), float(F_['opening'](hot, 140, True) - F_['opening']({}, 140, True))
    q['ld'] = end_of_pin('x', 'tuned', 'plate', NEW, 'pin_length_ld').result.outside
    q['raw_tight'] = R['End play of an inner arm, with the change'].result.below
    q['small_seat'] = D['688 bearing in the shell, gap for the glue'].result.below
    return q


def page(data, path):
    D = {s.name: s for s in data['tuned']}
    R = {s.name: s for s in data['raw']}
    r = lambda n: D[n].result
    pm = lambda n: f'{max(abs(r(n).usual[0]), abs(r(n).usual[1])):.1f}'
    q = facts(D, R)
    W, LEAN, SET, SET140 = 'Pads parallel, closed: tips against lower ends', 'Lean of one pad over its length', 'Pads parallel, closed, set with foil', 'Pads parallel, 140 mm open, set with foil while closed'
    E, K = 'End play of an outer arm, ', 'Tightest of the four knuckle places of a hand, '
    top = grouped(r(W))
    L = ['# OLGA Link, arms and fingertips: do the pads meet?', '', '> **Status: calculated.** Nothing is built and nothing is measured yet. Written by [link_arms.py](link_arms.py), do not edit by hand.', '',
         'This page adds up the errors of all parts from the shell to the pads: shells, bearings, pins, arms, knuckles, fingers, pads, left and right. The drive (motor, cam, rollers) has its own page, [link_drive.md](link_drive.md). How it works: [README.md](README.md#how-the-calculation-works). Limits and sources: [PROCESS.md](PROCESS.md).', '',
         f'**Result:** the arms swing freely between the shells. Four things need care:', '',
         f'1. **The pads do not come out parallel by themselves.** Closed, one end can stand {pm(W)} mm apart while the other end touches. {pc(r(W).outside)} of the hands miss the 0.5 mm. Foil under a finger foot repairs it: then {pm(SET)} mm.',
         f'2. **The knuckle is half a layer too high.** It prints 26.6 mm, and in {pc(r(K + "as drawn").outside)} of the hands one of the four places jams. With 26.4 mm: {pc(r(K + "with the change").outside)}.',
         f'3. **The arms have too much play to front and rear.** {pc(r(E + "as drawn").outside)} of them need paper rings. With bearing seats 0.15 mm less deep it is {pc(r(E + "with the change").above)}.',
         f'4. **The ends of the axle pins have no room.** When an arm is pushed fully to the rear or to the front, a pin can touch the rear door ({pc(r("Rear pin of the inner arm to the rear door, as drawn").outside)} of the arms), the cam ({pc(r("Pin 8 x 12 over the front face of the cam, as drawn").outside)}) or the front shell ({pc(r("Front pin of the inner arm to the front shell, as drawn").outside)}). With the changes: {pc(r("Rear pin of the inner arm to the back shell, with the change").outside)}, {pc(r("Pin 8 x 12 over the front face of the cam, with the change").outside)} and {pc(r("Front pin of the inner arm to the front shell, with the change").outside)}.', '',
         '## All gaps', '', 'Usual = 99.7 % of all hands, with parts tuned on the coupon. "Outside" = share of hands that miss the need. Lengths in mm.', '',
         '| What | Need | As drawn | Usual | Worst case | Outside, printed without tuning | Outside, after the coupon | Verdict |', '|---|---|---|---|---|---|---|---|']
    for s in data['tuned']:
        z = s.result
        o = pc(R[s.name].result.outside) if s.name in R else ''
        free = s.need == (-math.inf, math.inf)
        L.append(f"| {s.name} | {s.need_text()} | {z.nominal:.2f} | {z.usual[0]:.2f} to {z.usual[1]:.2f} | {z.worst[0]:.2f} to {z.worst[1]:.2f} | {'' if free else o} | {'' if free else pc(z.outside)} | {CHECK[VERDICT.get(s.name, 0)]} |")
    L += ['', f'The worst case has every error at its limit at the same time. For the fingertips that is up to {len(D[W].items)} errors in one chain, so no real hand gets near it. The needs of 0.5 mm come from the fit list, 1 mm and 139 to 142 mm from the build guide. The need for "beside" (y) is our estimate: 1 mm, like the middle.', '',
          '"As drawn" counts whole print layers. So it can differ from the CAD by some tenths.', '',
          '## What matters most', '', '### 1. The pads against each other', '',
          f'The four-bar turns small errors into a lean of the finger: the two pins of the knuckle stand only {P.perp(P.TH_C):.0f} mm apart, the pad is {L_PAD:.0f} mm long. So 0.1 mm at a pin is {.1 * L_PAD / P.perp(P.TH_C):.1f} mm at the pad.', '',
          '![Wedge between the pads](results/link_arms_wedge.png)', '',
          f'- **Biggest causes:** {", ".join(f"{k} ({v:.0f} %)" for k, v in top[:4])}. No single drawing size makes the wedge, so a tighter drawing does not help.',
          f'- **One printer or two:** all parts from one printer give {pm("Pads parallel, closed, all parts from ONE printer")} mm, two printers {pm(W)} mm. Shrinkage cancels as long as inner and outer arm shrink the same.',
          f'- **Inner and outer arm of one side must come from the same printer.** Without the jig, two printers here give {pm("Pads parallel, closed, no jig, inner and outer arm from different printers")} mm, and {pc(r("Pads parallel, closed, no jig, inner and outer arm from different printers").outside)} miss the need. The plates are planned right.',
          f'- **How much of the pad touches** (simple model, our estimate, the pads are hard and only 2 mm thick): half of the hands touch over less than {q["before50"]:.0f} of {L_PAD:.0f} mm at 50 N. Set with foil: {q["after50"]:.0f} mm.',
          f'- **Let the tips touch first.** The grip bends the tips open a little. So a small gap at the lower end is good when the pads touch lightly: about {-q["aim20"]:.1f} mm for a grip of 20 N, {-q["aim50"]:.1f} mm for 50 N.',
          f'- **Over the way:** a hand that was set closed is off by up to {pm(SET140)} mm at 140 mm ({pc(r(SET140).outside)} over 0.5). The foil cannot change this. Do you always grip the same width? Then set the pads there, on a straight block.',
          f'- **Longer fingers:** with the fingers of 80 mm the same angles make up to {pm("Pads parallel, closed, long fingers of 80 mm")} mm.',
          f'- **On a part:** each pad leans up to {pm(LEAN)} mm over its length before the foil.', '',
          '### 2. Knuckle and arms, play to front and rear', '', '![Play](results/link_arms_play.png)', '',
          '| Size in `link/params.py` | Now | New |', '|---|---|---|', f"| `KN_BED`, flat side of the knuckle | {NOW['bed']} | {NEW['bed']} |", f"| Height of the knuckle | {P.KN_Y + NOW['bed']:.1f}, prints {up(P.KN_Y + NOW['bed']):.1f} | {P.KN_Y + NEW['bed']:.1f}, prints {up(P.KN_Y + NEW['bed']):.1f} |",
          f"| `BRG_D` (in `params_body.py`), depth of the 688 seats | {NOW['seat']} | {NEW['seat']} |", f"| Floor of the seats over the bed | {B.CB - NOW['seat'] - B.YB:.2f}, prints {floor_of(NOW):.1f} | {B.CB - NEW['seat'] - B.YB:.2f}, prints {floor_of(NEW):.1f} |",
          f"| Skin of the rear door behind the two inner bearings (`parts_body.py`) | {B.CB - NOW['seat'] - NOW['door'] - B.YB:.2f}, prints {up(B.CB - NOW['seat'] - NOW['door'] - B.YB):.1f} | {B.CB - NEW['seat'] - NEW['door'] - B.YB:.2f}, prints {up(B.CB - NEW['seat'] - NEW['door'] - B.YB):.1f} |", '',
          f"`python changed_sizes.py` shows which of the two values the CAD holds now. The front face of the cam (22.4 to 22.2) is a change of [link_drive.md](link_drive.md) and counts here for the pins.", '',
          f'- **Knuckle:** 26.5 mm is 132.5 layers. Our slicer goes up to 133, checked with our own settings. 26.4 mm is 132 full layers.',
          f'- **Bearing seats:** the floors of the bearing seats lie 1.45 mm over the bed and print 1.4 mm, on both sides. This and the play inside the bearings add up to {r(E + "as drawn").mean:.2f} mm on average instead of {r(E + "as drawn").nominal - .1:.1f} mm.',
          f'- With the change {pc(r(E + "with the change").above)} of the arms still need paper, and {pc(r(E + "with the change").below)} have less than 0.1 mm. Then sand the collars a little. Without the coupon {pc(q["raw_tight"])} of the inner arms would be too tight, so tune the printer first.',
          '- **Why the seats and not the collars:** higher collars do the same, but they need new holes, a deeper jig and new numbers in the build guide. The seats are one number, and the thin skins of the shells get thicker.',
          f'- Less play also holds the fingertips better beside each other: {pm("Right fingertip beside the left (y), as drawn")} mm before, {pm("Right fingertip beside the left (y), with the changes")} mm after.', '',
          '### 3. The ends of the pins', '',
          '- **Pin 8 x 12:** it stands 0.3 mm out behind the lever plate, right in front of the cam, and the front shell has only 0.8 mm of plastic before its other end. There are only 0.5 mm of air on each side in the CAD, and the arm uses most of it.',
          f'- **Its length** is the biggest unknown (ISO 8734 allows 0.5 mm up or down, the maker of our pin states nothing). Measure the two pins. 12.1 or less is good. With the length option LD of the maker (0.03 mm) {pc(q["ld"])} would touch the front shell.',
          f'- **Rear door:** the skin behind the two inner bearings gets thinner, 1.0 mm. The shells already have places with 0.8 mm.',
          f'- **Pin 5 x 36:** the bore in the arm ends 1.0 mm behind the pin. "Home" has no stop, so a pin that is pushed to the end rubs on the arm. Set its rear end 2.9 mm deep: then {r("Pin 5 x 36 to the front wall of the arm, set 2.9 mm deep").usual[0]:.1f} mm of air or more stay in practice.', '',
          '### 4. Height and middle', '',
          f'- **Closed**, one fingertip stands up to {pm("Right fingertip higher than the left, closed")} mm higher than the other.',
          f'- **Wide open** it can be {pm("Right fingertip higher than the left, 140 mm open")} mm. The fingers move on a circle: if the cam sits a little to one side, one arm lies lower. This only matters when both tips must touch a table.',
          f'- **Middle:** up to {pm("Middle of the pads against the middle of the hand, 140 mm open")} mm, but only {pm("Middle of the pads, closed, arms and fingers alone")} mm of it come from arms and fingers. The rest is the drive. A pivot that sits 0.1 mm beside its place also turns the arm, because the groove holds the roller: 0.4 mm at the pad.',
          f'- **Fully open** the hand measures {r("Opening fully open").usual[0]:.1f} to {r("Opening fully open").usual[1]:.1f} mm. {pc(r("Opening fully open").outside)} of the hands are below 139 mm, but {pc(100 * float((r("Opening fully open").values < 138).mean()))} below 138 mm. In step 9 the printed trial cam is still in and has more play: {r("Opening fully open, by hand with the printed trial cam (step 9)").usual[0]:.1f} to {r("Opening fully open, by hand with the printed trial cam (step 9)").usual[1]:.1f} mm. So 138 to 142 mm is the better check in the build guide.', '',
          '### 5. Moving gaps', '',
          f'The smallest gap between inner and outer arm is {r("Inner arm to outer arm, hubs, 140 mm").usual[0]:.2f} mm or more in practice, arm to shell {r("Outer arm to the shoulder of the back shell, 140 mm").usual[0]:.2f} mm, lever plate to front shell {r("Lever plate to the crown of the front shell, 140 mm").usual[0]:.2f} mm, knuckle to arm {r("Knuckle to the back of the outer arm, closed").usual[0]:.2f} mm. One blob of glue or a brim that was not cut can still close them.', '',
          '## What the builder has to do', '',
          '1. **Print** both arms of one side in one job on one printer.',
          f'2. **688 seats:** try every bearing dry. {pc(q["small_seat"])} of the seats leave less than 0.02 mm for the glue. Sand until the bearing drops in by its own weight, not more: a loose seat makes the pads lean.',
          '3. **Pin holes of the knuckle:** drill with the 5 mm drill held upright, by hand. Do not make them wider.',
          '4. **Knuckle pins:** push each pin 5 x 36 in until its rear end lies 2.9 mm deep in the arm. Measure with the depth rod of the caliper.',
          '5. **Lever pins:** measure the two pins 8 x 12. Longer than 12.1 mm: take another one. Step 7, arm to the rear: with less than 0.4 mm between lever plate and cam the pin can touch the cam. Then lay one paper ring for each 0.1 mm over the rear pin, between arm and bearing. Step 8, arm to the front: the pin must not touch the shell.',
          '6. **Arm jig:** use it for all four arms. Push the pins of all arms to the same side of their jig holes while the glue sets.',
          '7. **Finger screws:** close the hand, press the pads together, and only then tighten the M5 screws. The play of the key turns the pad otherwise.',
          f'8. **Foil:** close the hand until the pads touch lightly. Measure the gap at the end that is open. One sheet of aluminum foil (0.1 mm) under one end of a finger foot moves its tip by {STEP:.2f} mm. Tips apart: foil under the outer end of the foot. Lower ends apart: under the inner end. Half of the hands need {math.ceil(q["sheets"])} sheets or fewer, the worst about {q["sheets_most"]}, then split them on both fingers. Measure again after one day, when the screws are tightened again.', '',
          '## What is not in the numbers', '',
          f'- **Heat:** a shell 35 °C warmer than the arms changes the wedge by {abs(q["hot_wedge"]):.2f} mm and the opening by {abs(q["hot_open"]):.2f} mm. That is small.',
          '- **Creep:** the foot of the finger settles under its screw. So tighten again after one day.',
          '- **Bending under load** is in the design page. Wear of pads and bearings is not counted.', '']
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write('\n'.join(L))
    return q


def main():
    os.makedirs(OUT, exist_ok=True)
    data = {k: all_stacks(k) for k in ('raw', 'tuned')}
    rows, sizes = [], []
    for k, ss in data.items():
        tag = 'as printed' if k == 'raw' else 'after the coupon'
        for s in ss:
            r = s.result
            rows.append(dict(state=tag) | s.summary() | dict(mean=round(float(r.mean), 4), below_percent=round(r.below, 3), above_percent=round(r.above, 3), contributors='; '.join(f'{n} {p:.0f} %' for n, p in grouped(r)[:4])))
            sizes += [dict(state=tag) | c for c in s.csv_rows()]
    write_csv(os.path.join(OUT, 'link_arms.csv'), rows)
    write_csv(os.path.join(OUT, 'link_arms_sizes.csv'), sizes)
    D = {s.name: s for s in data['tuned']}
    wedge_picture(D, os.path.join(OUT, 'link_arms_wedge.png'))
    play_picture(D, os.path.join(OUT, 'link_arms_play.png'))
    q = page(data, os.path.join(HERE, 'link_arms.md'))
    for r in rows:
        print(f"{r['state'][:8]:8} | {r['stack'][:78]:78} | {r['need']:>12} | {r['nominal']:.2f} | worst {r['worst_lo']:.2f} {r['worst_hi']:.2f} | mean {r['mean']:.2f} | usual {r['usual_lo']:.2f} {r['usual_hi']:.2f} | out {r['outside_percent']:.2f} (b {r['below_percent']:.2f} a {r['above_percent']:.2f}) | {r['contributors']}")
    print({k: round(v, 3) for k, v in q.items() if k != 'curve'})


if __name__ == '__main__':
    main()
