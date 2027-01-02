"""Would a finger that wraps around parts work on our arms? Numbers behind section 8 of docs/decisions.md. Units mm, N, N mm, degrees.
Rigid parts, no friction in joints, right finger. Everything is a calculation, nothing was measured.  Run: python docs/studies/scripts/adaptive_calc.py
python docs/studies/scripts/adaptive_calc.py pull   pulls bars out of the PEBA finger (dev/simulation/finray) with the finger held still and with the grip force held (1 minute)

Signs: th = arm angle, + = open. phi = curl of the finger about pin C, + = fingertip turns inward (wraps).
z = height of the contact above pin C on the pad (seat 19, fingertip 81). F = grip force on that finger.
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import brentq, linprog
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, '../../../mechanical/design')             # common.py and arms.py, the shared formulas of the studies
sys.path[:0] = [HERE, os.path.join(DESIGN, 'drive_study'), os.path.join(DESIGN, 'arm_study')]
import arms  # noqa: E402

rad, deg = math.radians, math.degrees
g = arms.geo()
R, TP, SEAT, TIP = g['R'], g['t_pad'], g['web'], g['h']
POS = (('closed', g['th_c']), ('half', arms.theta(g, 70.0)), ('open', g['th_o']))
A = np.array([g['a'], g['zp']])
OFF = np.array(g['off'])
B = A + OFF


def arm(th):
    return R * np.array([math.sin(rad(th)), math.cos(rad(th))])


def ccw(v, a):
    c, s = math.cos(rad(a)), math.sin(rad(a))
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def D_pin(th, phi):
    return A + arm(th) + ccw(OFF, phi)


# ---- 1. follower that may get longer, motor on the inner arm (today's layout) ----
def follower(th, z, mu, F=100.0):
    """force in the follower rod, + = squeezed. mu > 0: the part drags the pad toward the fingertip"""
    lx = OFF[0] * math.cos(rad(th)) - OFF[1] * math.sin(rad(th))          # distance of the rod line from pin C
    return F * (z + mu * TP) / lx


# ---- 2. five-bar finger: motor on a short crank B-P, coupler P-D, inner arm free ----
class FiveBar:
    def __init__(self, c, beta):
        self.c, self.beta = c, beta                                       # crank length, crank angle outward from the arm direction
        p = c * np.array([math.sin(rad(beta)), math.cos(rad(beta))])      # P seen from B in the frame that turns with the arm
        self.L = math.hypot(p[0], p[1] - R)

    def P(self, th, phi):
        """knee pin, on the outer side of the line B-D"""
        d = D_pin(th, phi) - B
        n = np.hypot(*d)
        k = (n * n + self.c ** 2 - self.L ** 2) / (2 * n)
        h2 = self.c ** 2 - k * k
        if h2 < 0:
            return None
        u = d / n
        return B + k * u + math.sqrt(h2) * np.array([u[1], -u[0]])

    def crank(self, th, phi):
        q = self.P(th, phi) - B
        return deg(math.atan2(q[0], q[1]))

    def m(self, th, phi=0.0, e=1e-3):
        """crank turn (closing) per curl of the finger while the inner arm stands still"""
        return -(self.crank(th, phi + e) - self.crank(th, phi)) / e

    def line(self, th, F=None, Ms=0.0):
        """equilibrium line above pin C: contact above it pinches parallel, below it the finger curls.
        Ms = spring torque that presses the inner arm closed and keeps the stop shut"""
        x = R * math.cos(rad(th)) - (Ms / F if F else 0.0)
        return self.m(th) * x

    def stop_gain(self, th, e=1e-3):
        """tip mm per degree of knee angle while the motor holds the crank"""
        a0 = self.crank(th, 0)
        t1 = brentq(lambda t: self.crank(t, e) - a0, th - 1, th + 1)
        def knee(t, q):
            P = self.P(t, q)
            u, v = B - P, D_pin(t, q) - P
            return deg(math.acos(u @ v / np.hypot(*u) / np.hypot(*v)))
        def tip(t, q):
            return (arm(t) + ccw(np.array([-TP, TIP]), q))[0]
        return abs((tip(t1, e) - tip(th, 0)) / (knee(t1, e) - knee(th, 0)))

    def width(self):
        w = [2 * (max(self.P(t, 0)[0], D_pin(t, 0)[0]) + g['eye']) for _, t in POS]
        return max(w), w[0]

    def spring(self, F=10.0):
        """spring torque at the inner arm that keeps the stop shut when the tip is pushed INWARD with F (our play test)"""
        return max(F * (TIP - self.line(t)) / self.m(t) for _, t in POS)


# ---- 3. energy way for the bending of the driven link ----
def bend(points, F_end, EI):
    """movement at the end of a bent bar, clamped at the last point, from bending alone"""
    U = 0.0
    p0 = points[0]
    for a, b in zip(points[:-1], points[1:]):
        for s in (np.arange(200) + 0.5) / 200:
            q = a + s * (b - a)
            r = q - p0
            U += (r[0] * F_end[1] - r[1] * F_end[0]) ** 2 / (2 * EI) * np.hypot(*(b - a)) / 200
    return 2 * U


# ---- 4. which round parts can be wrapped ----
OURS = dict(R=R, a=g['a'], tp=TP, seat=SEAT, tip=TIP, tc=g['th_c'], to=g['th_o'], half=9.0)
# a ready-made adaptive gripper of 140 mm, scaled off a drawing in its manual. A check of the method, +/- 10 %
KNOWN = dict(R=97.0, a=12.0, tp=7.0, seat=5.0, tip=69.0, tc=-3.0, to=42.0, half=6.0)
# our arms with a thin knuckle: pad only 8 mm inside pin C, pivots moved in by the same 15 mm (same arm angles, same stroke)
THIN = dict(OURS, tp=8.0, a=27.0, seat=5.0, tip=67.0)


def wrap(Dm, palm, k, need_tip=True):
    """bar of diameter Dm lying on the palm (height above the pivots), touched by the inner face of the arm and by the curled pad.
    Returns arm angle, contact height on the arm, curl, contact height on the pad, or None if it cannot be"""
    O = np.array([-k['a'], palm + Dm / 2])                                # centre of the bar seen from pivot A
    r = Dm / 2 + k['half']
    if r > np.hypot(*O):
        return None
    th = deg(math.atan2(O[1], -O[0]) - math.acos(r / np.hypot(*O)))       # arm angle at which its inner face touches the bar
    if not k['tc'] <= th <= k['to']:
        return None
    u = np.array([math.sin(rad(th)), math.cos(rad(th))])
    on_arm = float(O @ u)
    if not 0 < on_arm < k['R']:
        return None
    v = O - k['R'] * u                                                    # centre of the bar seen from pin C
    z2 = v @ v - (k['tp'] + Dm / 2) ** 2
    if z2 < k['seat'] ** 2 or z2 > k['tip'] ** 2:
        return None
    z = math.sqrt(z2)                                                     # contact height on the pad
    phi = (deg(math.atan2(v[1], v[0])) - deg(math.atan2(z, -(k['tp'] + Dm / 2)))) % 360
    phi = phi - 360 if phi > 180 else phi
    tip = k['a'] + k['R'] * u[0] + ccw(np.array([-k['tp'], k['tip']]), phi)[0]
    if phi <= 0 or (need_tip and tip < 0):                                # the two fingertips must not run into each other
        return None
    return th, on_arm, phi, z


def holds(Dm, palm, k, w, mu, c=30.0):
    """does the grip w found by wrap() stay put, or do the curled fingers push the bar off the palm? Balance of the bar (up and down) and of
    both movements of the five-bar (arm angle, curl) with friction up to mu on arm and pad. Crank c, knee square to the arm, motor on the crank"""
    th, on, phi, z = w
    L = math.hypot(c, k['R'])

    def crank(t, q):
        d = k['R'] * np.array([math.sin(rad(t)), math.cos(rad(t))]) - OFF + ccw(OFF, q)
        n = np.hypot(*d)
        x = (n * n + c * c - L * L) / (2 * n)
        if x * x > c * c:
            return math.nan
        P = x * d / n + math.sqrt(c * c - x * x) * np.array([d[1], -d[0]]) / n
        return deg(math.atan2(P[0], P[1]))
    e = 1e-3
    k_arm, k_curl = (crank(th + e, phi) - crank(th, phi)) / e, (crank(th, phi) - crank(th, phi + e)) / e
    if math.isnan(k_arm + k_curl):
        return False
    u = np.array([math.sin(rad(th)), math.cos(rad(th))])
    na, npad = np.array([u[1], -u[0]]), np.array([math.cos(rad(phi)), math.sin(rad(phi))])   # from the middle of the bar to the contacts
    O = np.array([-k['a'], palm + Dm / 2])
    pa, pp = O + Dm / 2 * na, O + Dm / 2 * npad
    f = (-na, u, -npad, np.array([-npad[1], npad[0]]))                    # push and friction of the arm, then of the pad, on the bar
    x2 = lambda p, q: p[0] * q[1] - p[1] * q[0]
    eq = [[x2(p, v) for p, v in zip((pa, pa, pp, pp), f)] + [0], [0, 0] + [x2(pp - k['R'] * u, v) for v in f[2:]] + [0], [v[1] for v in f] + [0.5]]
    ub = [[-mu, 1, 0, 0, 0], [-mu, -1, 0, 0, 0], [0, 0, -mu, 1, 0], [0, 0, -mu, -1, 0]]
    free = (None, None)
    return linprog([0] * 5, A_ub=ub, b_ub=[0] * 4, A_eq=eq, b_eq=[100 * k_arm, 100 * k_curl, 0], bounds=[(0, None), free, (0, None), free, (0, None)]).status == 0


# ---- 6. pulling a bar out of the PEBA finger ----
def pull():
    """finger held still (as in dev/simulation/finray) against a motor that keeps the grip FORCE, which is what a motor in current control does"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'dev', 'simulation', 'finray'))
    from finger import chosen
    from cases import grip, grip_cases, pull_out
    s = chosen()
    print('PEBA finger, friction 0.3, walls clamped (the real foot gives 7 to 13 % less, check_parts.csv). Largest pull per finger, N')
    for nm in ('b20', 'b40', 'b80'):
        for F in (20.0, 40.0):
            c = grip(s, *grip_cases(s)[nm])
            _, p, h = pull_out(c, F)
            f, pr, rows = c['frame'], c['pair'], c['rows']
            i = int(np.flatnonzero(c['F'] >= F)[0])
            w = (F - c['F'][i - 1]) / (c['F'][i] - c['F'][i - 1])
            q = (1 - w) * rows[i - 1]['q'] + w * rows[i]['q']
            pr.obj.c = pr.obj.c + np.array([c['d'][i - 1] + w * (c['d'][i] - c['d'][i - 1]) - rows[-1]['d'], 0.0])
            for t in f.pairs:                                             # drop the friction history as pull_out does
                g = t.forces(f.X, q)
                t.T, t.old, t.was = 0.0 * g[8], g[0] - t.obj.c, g[6]
            q, best, stiff, start = f.newton(q)[1], 0.0, 6.0, pr.obj.c[1]
            while pr.obj.c[1] < f.X[:, 1].max():
                base, dx, last = pr.obj.c.copy(), 0.0, None
                for _ in range(14):                                       # move the finger until the grip force is F again
                    pr.obj.c = base + np.array([dx, 0.4])
                    ok, q2, _ = f.newton(q)
                    if not ok:
                        ok, q2 = f.settle(q)
                    assert ok, 'no convergence'
                    fx, fz = pr.report(f.X, q2)['F'][:2]
                    if abs(fx - F) < 0.2:
                        break
                    if last and abs(dx - last[0]) > 1e-9:
                        stiff = max((fx - last[1]) / (dx - last[0]), 0.5)
                    last = (dx, fx)
                    dx += float(np.clip((F - fx) / stiff, -1.5, 1.5))
                q = q2
                for t in f.pairs:
                    t.commit(f.X, q)
                if abs(fx - F) < 1:
                    best = max(best, fz)
            print(f'   {nm[1:]} mm bar, grip {F:.0f} N: finger held still {p.max():.1f} (grip climbs to {h[p.argmax()]:.0f} N), force held {best:.1f}, flat hard pad {0.3 * F:.0f}')


if __name__ == '__main__':
    if sys.argv[1:] == ['pull']:
        sys.exit(pull())
    print('1. FOLLOWER WITH A SPRING, motor on the inner arm: force in the follower at 100 N, + = squeezed (never opens)')
    for n, t in POS:
        print(f'   {n:6s}', {f'z {z}, mu {mu}': round(follower(t, z, mu)) for z in (SEAT, 50, TIP) for mu in (-0.4, 0, 0.4)})
        assert abs(follower(t, TIP, 0) - arms.loads(g, t, 100)['follower']) < 1e-6
    print('   it would open only below z =', round(0.4 * TP, 1), 'mm with friction 0.4 toward the palm, the pad starts at', SEAT)
    print('   push 10 N inward at the tip (or grip a ring from inside): pulls the follower with', [round(-follower(t, TIP, 0, -10)) for _, t in POS], 'N; per 50 N:', [round(-follower(t, TIP, 0, -50)) for _, t in POS])

    print('\n2. FIVE-BAR FINGER. Crank length, knee angle -> line above the finger seat closed / half / open (pad is 62 tall), width open')
    best = None
    for c in (20, 25, 30, 35, 40, 50):
        for beta in (60, 75, 90, 105):
            f = FiveBar(c, beta)
            z = [f.line(t) - SEAT for _, t in POS]
            w = f.width()
            if beta == 90 or (c == 30):
                print(f'   crank {c} at {beta:3d} deg: line', [round(q) for q in z], ' width open', round(w[0]), 'closed', round(w[1]), ' m', [round(f.m(t), 2) for _, t in POS], ' spring', round(f.spring()), 'N mm')
    f = FiveBar(30, 90)
    assert abs(f.L - math.hypot(30, 84)) < 1e-9
    print('   plain parallelogram: width open', arms.envelope(g)['width_open'], 'closed', arms.envelope(g)['width_closed'], '. A ready-made one of 140 mm, from its manual: line 38 to 48 mm above the foot of the fingertip')
    # independent check of the line: energy balance with a small real step of the crank instead of the formula
    for n, t in POS:
        F, z = 100.0, f.line(t)
        T = F * R * math.cos(rad(t))                                    # crank torque that balances the pinch, N mm
        for zz, want in ((z + 5, False), (z - 5, True)):
            dphi = 1e-3
            work = T * rad(f.crank(t, 0) - f.crank(t, dphi)) - F * zz * rad(dphi)
            assert (work > 0) == want
    Ms = 1.3 * f.spring()
    print(f'   crank 30 at 90 deg with a {Ms:.0f} N mm spring per finger: line above the seat at half stroke for 10, 20, 50, 100 N:', [round(f.line(POS[1][1], F, Ms) - SEAT) for F in (10, 20, 50, 100)])
    print('   extra crank turn for 30 deg of curl', [round(f.crank(t, 0) - f.crank(t, 30), 1) for _, t in POS], '; whole pinch stroke', round(g['th_o'] - g['th_c'], 1))

    print('\n3. PRICE IN PLAY, FLEX AND LOAD')
    o = dict(g)
    o.update(a=B[0], zp=B[1], t_pad=TP + OFF[0], h=TIP - OFF[1], off=(-OFF[0], -OFF[1]))
    for n, t in POS:
        a, b = arms.gains(g, t), arms.gains(o, t)
        # knee pin: movement of D for 1 mm at P with the knee angle held by the stop, worst direction, then through the finger
        print(f'   {n:6s} sum of pivot gains: motor on inner arm {a["pivots"]:.1f}, on outer arm {b["pivots"]:.1f}; knee pin adds up to {b["eC"]:.1f}; per degree {a["per_deg"]:.2f} / {b["per_deg"]:.2f}')
    knee = [arms.gains(o, t)['eC'] for _, t in POS]
    print('   knee play 0.007 / 0.013 mm radial at the tip:', round(0.007 * max(knee), 3), round(0.013 * max(knee), 3), 'if the stop is NOT held shut by the spring; 0.02 mm of dent or dirt at a stop 12 mm from the knee:',
          round(max(f.stop_gain(t) for _, t in POS) * deg(0.02 / 12), 2))
    for n, t in POS:
        F = 100.0
        N = follower(t, TIP, 0, F)                                       # inner arm is now the rod (pulled), same size to within the lever arm
        u = arm(t) / R
        lx = OFF[0] * math.cos(rad(t)) - OFF[1] * math.sin(rad(t))
        D, P = D_pin(t, 0), f.P(t, 0)

        def knee_load(z):
            N = F * (z - OFF[1]) / lx                                    # moment about D
            FD = np.array([F, 0]) - N * u                                # what the finger gives to pin D
            return N, FD, (D - P)[0] * FD[1] - (D - P)[1] * FD[0]
        assert abs(knee_load(f.line(t))[2]) < 5                          # second check: no moment at the knee for a contact on the line
        assert abs((D - B)[0] * knee_load(60)[1][1] - (D - B)[1] * knee_load(60)[1][0]) - F * R * u[1] < 1e-6
        N, FD, MP = knee_load(TIP)
        MP = abs(MP)
        EI = 69000 * 26 * 18 ** 3 / 12
        s0 = bend([D, B], FD, EI) / F
        s1 = bend([D, P, B], FD, EI) / F
        print(f'   {n:6s} 100 N at the tip: inner arm pulled {N:.0f} N, moment at the knee {MP / 1000:.1f} N m = {MP / 12:.0f} N on a stop 12 mm away; bending of the driven link (solid 26 x 18 aluminum), tip mm: straight {s0:.3f}, kneed {s1:.3f}')

    print('\n4. ROUND PARTS THAT CAN BE WRAPPED (lying on the palm, held by both arms and both curled fingers)')
    for name, k, palms in (('ready-made one off its drawing, maker says from 90 mm', KNOWN, (26,)), ('ours', OURS, (0, 10, 22, 54, 77)), ('ours, thin knuckle', THIN, (10, 22, 35, 54, 77))):
        for palm in palms:
            ok = [(d, w) for d, w in ((d, wrap(d, palm, k)) for d in range(20, 221)) if w]
            if ok:
                (d0, w0), (d1, w1) = ok[0], ok[-1]
                stay = {mu: [d for d, w in ok if holds(d, palm, k, w, mu)] for mu in (0, 0.2, 0.4)}
                print(f'   {name}: palm {palm} above the pivots: dia {d0} to {d1} mm; curl {w0[2]:.0f} to {w1[2]:.0f} deg, pad contact {w0[3]:.0f} to {w1[3]:.0f} above pin C; stays put with friction 0 / 0.2 / 0.4:', ' / '.join(f'{v[0]} to {v[-1]}' if v else 'none' for v in stay.values()))
            else:
                print(f'   {name}: palm {palm} above the pivots: nothing')

    for palm in (22, 26, 30, 35):
        r = {c: [d for d in range(20, 221, 2) if (w := wrap(d, palm, THIN)) and holds(d, palm, THIN, w, 0.4, c)] for c in (20, 25, 30, 35, 40, 50)}
        print(f'   thin knuckle, palm {palm}, friction 0.4, bars that stay put for crank length', {c: f'{v[0]} to {v[-1]}' if v else 'none' for c, v in r.items()})

    print('\n5. IS IT NEEDED? Mass held by friction alone, two pads, N per finger -> kg (friction 0.4 / 0.2, 5 m/s2, safety 2)')
    for F in (40, 70, 100):
        print(f'   {F} N:', [round(2 * mu * F / (2 * (9.81 + 5)), 2) for mu in (0.4, 0.2)], '. CR3: 3 kg minus gripper 1.0 to 1.3 kg = 1.7 to 2.0 kg')
