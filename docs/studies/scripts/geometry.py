"""Search for the best parallelogram and crosshead linkage of the arm gripper. Units mm, N, degrees. Calculations only, nothing measured.

python docs/studies/scripts/geometry.py          search, pick, collision check, draws ../img/geometry_*.jpg. Takes many minutes
python docs/studies/scripts/geometry.py FILE.npz the same, keeps the search in this file: the next run is short
python docs/studies/scripts/geometry.py test     compares the fast maths here with arms.py

Names as in arms.py. Extra: ratio = pad mm per crosshead mm. spacing = distance between the two links measured square to them.
"""
import math
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, '../../../mechanical/design')             # common.py and arms.py, the shared formulas of the studies
sys.path[:0] = [HERE, os.path.join(DESIGN, 'drive_study'), os.path.join(DESIGN, 'arm_study')]
import arms                                            # noqa: E402

IMG = os.path.join(HERE, '../img')
FINGER, FINGER_T, FOOT, FOOT_H = 62.0, 14.0, 36.0, 8.5   # finger on the seat: height, thickness, foot
M5X = 13.86                                            # finger screw behind the pad plane
EYE_E = 7.5                                            # eye of the lever and bar pins (10 mm bearing or bush)
DRIVE_TOP = 77.0     # the lever eye may come down to this height. First design: 77.7. AK45-10 ends at 54.2, so 23 mm for hub and screw bearing
UNDER = 1.5          # room under the lever eye. Closing 2 mm past zero per finger (worn or missing pads, drive give) lowers it by 0.6 to 0.9 mm; 0.5 was too little
CROSS_H = 8.0        # half height of the crosshead
MIN_X = 18.0         # smallest x of pins E and F: 7.5 eye + 10 half rail block (nut of 24 mm passes too) + 0.5
EYES = (10.9, 10.0, 9.0)   # 625 with the wall of the printed link, 625 in aluminum (wall 2.0), 695 in aluminum (wall 2.5)
USE = {10.9: 380.0, 10.0: 380.0, 9.0: 245.0}   # N per bearing, two per pivot. 695: scaled with C0 430 / 670, its ball size 2.38 is an estimate
PIV = (0.002, 0.007, 0.013)                            # assumptions.md, two bearings, clamped
NUT, FIX, YAW = (0, 0.02, 0.07), (0, 0, 0.005), (0.003, 0.008, 0.015)
NUT_GOOD, YAW_GOOD = (0, 0.005, 0.02), (0, 0.002, 0.004)   # better drive: ball nut with confirmed preload (assumption), rail block class Z0
BOX = tuple(math.radians(m / 60) * 10 / (2 * math.pi) for m in (10, 14, 18))   # AK45-10 gearbox on a screw with 10 mm lead (reference drive)
L1 = 29.9                                              # MGN9H steel length. MGN9C (18.9) is too weak when one finger takes the load, see 'tilt'


def tri(p):
    lo, ty, hi = p
    return (lo + ty + hi) / 3, (lo * lo + ty * ty + hi * hi - lo * ty - lo * hi - ty * hi) / 18


def web_needed(eye, t_pad, d, b):
    """seat height over pin C: 1 mm gap over the link eye, then 8 mm of metal at the M5 thread, 5 mm elsewhere. Pin D may stand higher when b < 0"""
    dx = np.maximum(np.abs(t_pad - M5X) - 3.5, 0)
    local = np.sqrt(np.maximum(eye ** 2 - dx ** 2, 0))
    up = np.maximum(-d * np.sin(np.radians(b)), 0)
    return np.ceil(2 * np.maximum.reduce([local + 9, eye + 6 + 0 * dx, up + eye + 6])) / 2


def evaluate(R, a, d, b, t_pad, eye, r, L, g, n=11, web=None, zp=None, xf=None, F=100.0):
    """all arrays of the same length. Returns a dict of arrays, worst value over the stroke unless the name says otherwise"""
    R, a, d, b, t_pad, eye, r, L, g = [np.atleast_1d(np.asarray(v, float))[:, None] for v in np.broadcast_arrays(R, a, d, b, t_pad, eye, r, L, g)]
    o = {}
    web = web_needed(eye, t_pad, d, b) if web is None else np.full_like(R, web)
    h = web + FINGER
    sc, so = (t_pad - a) / R, (70 + t_pad - a) / R
    tc, to = np.arcsin(np.clip(sc, -1, 1)), np.arcsin(np.clip(so, -1, 1))
    th = tc + (to - tc) * np.linspace(0, 1, n)[None, :]
    s, c = np.sin(th), np.cos(th)
    br, gr = np.radians(b), np.radians(g)
    dp = d * np.cos(th - br)
    k = h / dp
    sp = dp.min(1, keepdims=True)
    bw = np.minimum(9.0, sp - eye - 1.0)                                      # half width of the links: the eye of one passes the other
    gA = np.sqrt(1 + 2 * k * s + k * k)
    piv = 2 * (gA + k)
    # crosshead
    q = th + gr
    Ex, Ez = r * np.sin(q), r * np.cos(q)                                     # from pivot A
    xs = a + Ex
    if xf is None:
        xf = np.maximum((xs.min(1, keepdims=True) + xs.max(1, keepdims=True)) / 2, MIN_X)
    dx = xf - xs
    v = np.sqrt(np.maximum(L * L - dx * dx, 1e-6))
    Fz = Ez + v
    dz = -r * np.sin(q) + dx * r * np.cos(q) / v                              # mm of crosshead per radian
    ratio = R * c / dz
    T = F * R * c
    bar_z = T / dz                                                            # push down of one bar
    bar = bar_z * L / v
    side = bar * np.abs(dx) / L
    # pivot forces: driver link gets (F + N s, N c) at C and the bar force at E. Bar pushes E down: (-dx, -v)/L x bar
    N = F * k
    Cx, Cz = F + N * s, N * c
    Bx, Bz = -bar * dx / L, -bar_z
    QC, QA = np.hypot(Cx, Cz), np.hypot(Cx + Bx, Cz + Bz)
    # play of pivot A when the crosshead holds the lever: the bar keeps E, so the link also turns
    ax = (1 + k * s) - R * c / dz * dx / v
    az = k * c - ratio
    gA2 = np.hypot(ax, az)
    # play, 95 % point = mean + 1.645 sigma (checked against common.wobble for the picks)
    m, var = 0, 0
    # both bars of a side share the pins. A clearance e at a pin is e along the bar
    for p, G in [(PIV, gA), (PIV, k), (PIV, gA), (PIV, k), (PIV, ratio), (PIV, ratio), (NUT, ratio), (FIX, ratio), (BOX, ratio), (YAW, ratio * 2 * xf / L1)]:
        mu, va = tri(p)
        m, var = m + mu * G, var + va * G * G
    play = m + 1.645 * np.sqrt(var)
    mg, vg = 0, 0                                                             # the same with a better drive
    for p, G in [(PIV, gA), (PIV, k), (PIV, gA), (PIV, k), (PIV, ratio), (PIV, ratio), (NUT_GOOD, ratio), (FIX, ratio), (BOX, ratio), (YAW_GOOD, ratio * 2 * xf / L1)]:
        mu, va = tri(p)
        mg, vg = mg + mu * G, vg + va * G * G
    good = mg + 1.645 * np.sqrt(vg)
    mu, va = tri(PIV)
    play2 = m + mu * (gA2 - gA) + 1.645 * np.sqrt(np.maximum(var + va * (gA2 ** 2 - gA ** 2), 0))
    # springy movement at 50 N, drive rigid, aluminum links 26 deep: energy method, movement = sum of (load / tip force) x give
    f = 50.0 / F
    Dw = np.where(eye > 9.5, 2.778, 2.38)
    give = lambda Q: 4.36e-4 * ((5 * Q / 2 / 8) ** 2 / Dw) ** (1 / 3)
    E, I, A = 69000.0, 26 * (2 * bw) ** 3 / 12 * 0.8, 26 * 2 * bw * 0.6
    flex = sum(Q / F * give(Q * f) for Q in (QA, QC, N, N)) + 50 * c * c * R ** 3 / (3 * E * I) + 50 * k * k * R / (E * A) * 2
    # heights
    Fcz = Fz[:, :1]
    if zp is None:
        zp = DRIVE_TOP + UNDER + EYE_E - Ez.min(1, keepdims=True)
    seat = zp + R * c + web
    # room between the driver links for the crosshead (half width), worst over the stroke, and at closed over the top of its travel
    room = np.full(th.shape, 1e9)
    for hh in np.linspace(-CROSS_H, CROSS_H, 5):
        z = Fz + hh
        beam = a + z * np.tan(th) - bw / c
        beam = np.where(z < 0, 1e9, beam)
        e = np.where(np.abs(z) < eye, a - np.sqrt(np.maximum(eye ** 2 - z ** 2, 0)), 1e9)
        room = np.minimum(room, np.minimum(beam, e))
    ztop = Fz.max(1, keepdims=True) + CROSS_H + 12
    top = a + ztop * np.tan(tc) - bw / np.cos(tc)
    # lean against a wall: largest angle (from the tool axis) between the outer tip corner and the outline of knuckle and body
    off = d * np.cos(br), -d * np.sin(br)
    lean = np.full(th.shape, math.degrees(math.atan2(FOOT - FINGER_T, FINGER - FOOT_H)))
    ztip = zp + R * c + h
    xtip = a + R * s - t_pad + FINGER_T
    for X, Z, rho in ((a + R * s + off[0], zp + R * c + off[1], eye + 1.1), (a + off[0] + 0 * s, zp + off[1] + 0 * s, eye + 3)):
        X, Z = X - xtip, ztip - Z
        lean = np.maximum(lean, np.degrees(np.arctan2(X, Z) + np.arcsin(np.minimum(rho / np.hypot(X, Z), 1))))
    tilt = np.abs(bar_z) * xf / 1000                                            # N m on the rail when only one finger is loaded with F
    o.update(R=R, a=a, d=d, b=b, t_pad=t_pad, eye=eye, r=r, L=L, g=g, xf=xf, web=web, h=h, zp=zp, bw=bw, th_c=np.degrees(tc), th_o=np.degrees(to),
             spacing=sp, pivots=piv.max(1), gA_real=gA2.max(1), per_deg=(R * c).max(1) * math.pi / 180, ratio=ratio.max(1), ratio_min=ratio.min(1), flat=ratio.max(1) / ratio.min(1),
             play=play.max(1), play_good=good.max(1), play_real=play2.max(1), play_pivots=(mu * piv + 1.645 * np.sqrt(va * 2 * (gA ** 2 + k ** 2))).max(1), flex=flex.max(1),
             follower=N.max(1), pin_C=QC.max(1), pin_A=QA.max(1), bar=bar.max(1), side=side.max(1), cross_force=2 * np.abs(bar_z).max(1), travel=np.abs(Fz[:, -1] - Fz[:, 0]),
             closed=2 * (a + off[0] + eye), open=2 * (70 + t_pad + off[0] + eye), seat=seat[:, 0], seat_max=seat.max(1), seat_open=seat[:, -1], rise=seat.max(1) - seat.min(1),
             room=room.min(1), room_top=top, lean=lean.max(1), x_pins=np.minimum(xs.min(1, keepdims=True), xf), cross_closed=zp + Fcz, B_low=zp + off[1] - eye,
             legal_dz=dz.min(1), tilt=tilt.max(1), sc=sc, so=so, bar_tilt=np.degrees(np.arcsin(np.minimum(np.abs(dx) / L, 1))).max(1), use=np.maximum.reduce([QA, QC, N]).max(1) / 2)
    return {kk: np.asarray(vv).reshape(len(R), -1)[:, 0] for kk, vv in o.items()}


def possible(o):
    """hard rules. Anything that breaks one is not buildable as drawn"""
    lim = np.where(o['eye'] > 9.5, 380.0, 245.0)
    return ((np.abs(o['sc']) < 0.75) & (np.abs(o['so']) < 0.75) & (o['bw'] >= 6.5) & (o['d'] >= 2 * o['eye'] + 1.0) & (o['t_pad'] >= o['eye'] + 1.6)
            & (o['x_pins'] >= MIN_X - 0.01) & (o['L'] >= CROSS_H + EYE_E + 1) & (o['legal_dz'] > 0) & (o['room'] >= 20.5) & (o['room_top'] >= 14.0)
            & (o['a'] - o['eye'] >= 27.5) & (o['use'] <= lim) & (o['bar_tilt'] < 20) & (o['B_low'] > 30) & (o['lean'] < 45))


def join(L):
    return {k: np.concatenate([o[k] for o in L]) for k in L[0]}


def take(o, m):
    return {k: v[m] for k, v in o.items()}


VARS = ('R', 'a', 'd', 'b', 't_pad', 'eye', 'r', 'L', 'g')
LO = np.array([70, 34, 23, -25, 10.6, 0, 14, 16.5, -120.0])
HI = np.array([95, 52, 38, 60, 32, 0, 34, 34, -60.0])


def search(n=600000, seed=1, rounds=14):
    """random start over the whole box, then rounds of small changes around everything on the trade-off surface"""
    rng = np.random.default_rng(seed)
    tried, keep = 0, []
    def run(X):
        nonlocal tried
        X = X[(X[:, 1] - 18 >= X[:, 6] - 6)]
        tried += len(X)
        out = []
        for i in range(0, len(X), 50000):
            o = evaluate(*X[i:i + 50000].T)
            out.append(take(o, possible(o)))
        return join(out)
    for _ in range(4):
        X = rng.uniform(LO, HI, (n // 4, 9))
        X[:, 5] = rng.choice(EYES, len(X))
        keep.append(run(X))
    pool = join(keep)
    first = len(pool['R'])
    for k in range(rounds):
        f = front(pool)
        P = np.stack([take(pool, f)[v] for v in VARS], 1)
        X = np.repeat(P, max(1, 40000 // len(P)), 0)
        X[:, [0, 1, 2, 3, 4, 6, 7, 8]] += rng.normal(0, 1, (len(X), 8)) * np.array([3, 2, 1.5, 6, 1.5, 2, 2, 6]) * 0.85 ** k * (rng.random((len(X), 8)) < 0.4)
        fix = np.array([0, 1, 2, 3, 4, 6, 7, 8])
        X[:, fix] = np.clip(X[:, fix], LO[fix], HI[fix])
        pool = join([pool, run(X)])
    return pool, tried, first


def front(o):
    """everything that is best for at least one mix of the goals: play, widths, seat height, rise and fall, evenness of the force"""
    rng = np.random.default_rng(7)
    M = np.stack([o['play'] / 0.05, o['open'] / 12, o['closed'] / 12, o['seat'] / 6, o['rise'] / 5, o['flat'] / 0.1, o['flex'] / 0.03, o['pivots'] / 3], 1)
    W = rng.dirichlet(np.full(8, 0.5), 1500)
    idx = set()
    for i in range(0, len(W), 250):
        idx.update(np.argmin(M @ W[i:i + 250].T, 0).tolist())
    return np.array(sorted(idx))


def one(p, **k):
    o = evaluate(*[p[v] for v in VARS], n=57, web=p.get('web'), zp=p.get('zp'), xf=p.get('xf'), **k)
    return {a: float(b[0]) for a, b in o.items()}


def best(pool, goal='play', eye=10.0, fixed=None, gens=160, size=160, seed=3, **caps):
    """smallest goal under caps such as open=245, by differential evolution. fixed = {'R': 84}"""
    rng = np.random.default_rng(seed)
    fixed = fixed or {}
    pool = take(pool, np.abs(pool['eye'] - eye) < 0.01)
    def cost(X):
        o = evaluate(*X.T, n=9)
        bad = sum(np.maximum(o[k] / v - 1, 0) for k, v in caps.items())
        return o[goal] + 5 * bad + 3 * (bad > 1e-9) + np.where(possible(o), 0, 10)
    P = np.stack([pool[v] for v in VARS], 1)
    f = sum(np.maximum(pool[k] / v - 1, 0) for k, v in caps.items()) * 5 + pool[goal] + sum(abs(pool[k] - v) / 20 for k, v in fixed.items())
    X = P[np.argsort(f)[:size]].copy()
    def pin(X):
        X[:, 5] = eye
        for k, v in fixed.items():
            X[:, VARS.index(k)] = v
        m = np.arange(9) != 5
        X[:, m] = np.clip(X[:, m], LO[m], HI[m])
        return X
    X = pin(X)
    c = cost(X)
    for _ in range(gens):
        i, j, l = (rng.permutation(size) for _ in range(3))
        lead = X[np.argsort(c)[rng.integers(0, size // 5, size)]]
        Y = X + 0.6 * (lead - X) + 0.6 * (X[i] - X[j])
        Y = pin(np.where(rng.random(X.shape) < 0.8, Y, X))
        e = cost(Y)
        m = e < c
        X[m], c[m] = Y[m], e[m]
    b = int(np.argmin(c))
    return None if c[b] > 3 else one(dict(zip(VARS, X[b])))


# ---- the picks (rounded by hand from the optimiser results printed by main) ------------------------
FIRST = dict(R=84, a=42, d=23, b=12.155, t_pad=23, eye=10.9, r=25, L=20, g=-102.155, web=19, zp=95.9, xf=18.17)   # first shape on the new drive, for comparison
PICKS = dict(
    KEEP=dict(R=84, a=42, d=26, b=8, t_pad=20, eye=10, r=24, L=20, g=-97),
    BALANCED=dict(R=84, a=48, d=26, b=6, t_pad=13, eye=10, r=30, L=20, g=-94),
    STIFF=dict(R=74, a=52, d=33, b=8, t_pad=18, eye=10, r=34, L=20, g=-96))
# the arms of BALANCED on a slim bearing neck (30 mm wide) that stands BETWEEN the levers, not under them. 16 mm lower, shorter lever.
# Room over the crosshead is under the 14 mm rule: screw end and cap must stay below z 150
LOW = dict(R=84, a=48, d=26, b=6, t_pad=15, eye=10, r=25, L=38, g=-94, web=19, zp=85.0, xf=24.5)
CAPS = dict(KEEP=dict(fixed=dict(R=84, a=42), open=253, closed=156, side=25), BALANCED=dict(fixed=dict(R=84), open=239, closed=168, rise=10, flat=1.08, side=27),
            STIFF=dict(open=262, closed=190, flat=1.12, side=31))
LOOK = dict(
    LOW='Arms and fingers of BALANCED, whole head 16 mm lower on the body. The palm is closer to the knuckles when closed.',
    KEEP='Looks like the first design. Same 84 mm arms and same pivots. Pins of a finger 3 mm further apart, so the pair of links shows a wider gap; arm eyes 2 mm smaller; finger seat 2 to 3 mm lower.',
    BALANCED='Same 84 mm arms, same finger seats. The shoulders are 6 mm further out on each side, so closed the arms lean in more, like an A, and they open as far out as they lean in. Open it is narrower than the first design.',
    STIFF='Arms 10 mm shorter and 10 mm further out at the shoulder, links clearly spread (33 mm). Reads as a squat, broad gripper, no longer as the slim first design.')
SHOW = ('play', 'play_good', 'play_real', 'play_pivots', 'pivots', 'gA_real', 'per_deg', 'ratio', 'ratio_min', 'flat', 'flex', 'follower', 'pin_A', 'pin_C', 'bar', 'side', 'tilt', 'cross_force',
        'travel', 'closed', 'open', 'seat', 'seat_max', 'seat_open', 'rise', 'room', 'room_top', 'lean', 'spacing', 'bw', 'web', 'h', 'zp', 'cross_closed', 'th_c', 'th_o', 'use')


def extra(m):
    """what the search did not look at: room behind the pad, height against the 245 mm limit, stroke time, load per bar bearing, lever bending, give of the drive"""
    import common
    v = 135 / 60 * 10                                                          # AK45-10 at 135 rpm on a 10 mm lead
    I = 2 * 4.5 * 12 ** 3 / 12                                                 # two lever plates 4.5 x 12
    at = lambda q: m['zp'] + m['r'] * math.cos(math.asin((q + m['t_pad'] - m['a']) / m['R']) + math.radians(m['g']))
    return dict(behind_pad=(m['open'] - 140) / 2, tip_closed=m['seat'] + FINGER, tip_highest=m['seat_max'] + FINGER, stroke_s_lead10=common.move_time(m['travel'], v, v / 0.08),
                lead_for_1s=m['travel'] / (135 / 60 * 0.92), torque_100N_lead10=m['cross_force'] * 10 / (2 * math.pi * 0.9) / 1000,
                torque_100N_at_1s=m['cross_force'] * m['travel'] / (135 / 60 * 0.92) / (2 * math.pi * 0.9) / 1000,
                bar_bearing_100N=m['bar'] / 2, lever_bending_50N=m['bar'] / 2 * m['r'] ** 3 / (3 * 69000 * I) * m['ratio'],
                drive_give_50N_at_30kN_per_mm=m['cross_force'] / 2 / 30000 * m['ratio'], lever_drop_2mm_past_closed=at(0) - at(-2))


def layout(m, low=False):
    """stand-in parts for the collision check: motor, screw, nut, crosshead 40 wide on a rail, forked lever, bars front and rear, links, knuckle, finger"""
    e, w, zp, F0, C = m['eye'], m['bw'], m['zp'], m['cross_closed'], m['zp'] + m['R'] * math.cos(math.radians(m['th_c']))
    top = F0 + m['travel']
    seat = C + m['web']
    L = [dict(n='adapter plate', k='machined', box=[-37.5, 37.5, -26.5, 26.5, 0, 9]),
         dict(n='AK45-10', k='bought', cyl=['z', 0, 0, 26.5, 9, 54.2]),
         dict(n='screw bearing', k='machined', box=[-24, 24, -20, 20, 57, 77], touch=['screw', 'rail plate']),
         dict(n='screw', k='bought', cyl=['z', 0, 0, 6, 57, top + 20], touch=['nut', 'crosshead', 'nut bore']),
         dict(n='nut', g='cross', k='bought', cyl=['z', 0, 0, 12, F0 - 21, F0 + 17], touch=['crosshead']),
         dict(n='crosshead', g='cross', k='machined', box=[-20, 20, -13, 13, F0 - 8, F0 + 8], touch=['rail block']),
         dict(n='rail plate', k='machined', box=[-14, 14, 21.5, 26.5, 57, top + 21], touch=['rail']),
         dict(n='rail', k='bought', box=[-4.5, 4.5, 15, 21.5, F0 - 21, top + 21], touch=['rail block']),
         dict(n='rail block', g='cross', k='bought', box=[-10, 10, 13, 21.4, F0 - 20, F0 + 20]),
         dict(n='driver link R', g='driver', k='machined', beam=['A', 'C', w, e, -13, 13]),
         dict(n='follower link R', g='follower', k='machined', beam=['B', 'D', w, e, -13, 13]),
         dict(n='knuckle bridge R', g='finger', k='machined', box=[0.3, 36, -13, 13, C + e + 1, seat], touch=['knuckle front R', 'knuckle rear R', 'finger R'])]
    if low:
        L = [i for i in L if i['n'] != 'screw bearing'] + [dict(n='bearing base', k='machined', box=[-27, 27, -13.5, 13.5, 54.5, 62], touch=['screw', 'rail plate', 'bearing neck']),
                                                         dict(n='bearing neck', k='machined', cyl=['z', 0, 0, 15, 62, 88], touch=['screw', 'bearing base'])]
    for n, y0, y1 in (('front', -13, -8.5), ('rear', 8.5, 13)):
        L.append(dict(n=f'lever {n} R', g='driver', k='machined', beam=['A', 'E', 6, EYE_E, y0, y1], touch=['driver link R']))
    for n, y0, y1 in (('front', -18.5, -13.5), ('rear', 13.5, 18.5)):
        L.append(dict(n=f'bar {n} R', g='bar', k='machined', beam=['E', 'F', 5, EYE_E, y0, y1]))
        L.append(dict(n=f'pivot plate {n} R', k='printed', sym='mirror', beam=['A', 'B', 8, e, y0 - 1 if y0 < 0 else y0, y1 if y0 < 0 else y1 + 1]))
        L.append(dict(n=f'knuckle {n} R', g='finger', k='machined', beam=['C', 'D', 9, e + 1.1, y0 - 1 if y0 < 0 else y0, y1 if y0 < 0 else y1 + 1]))
    L.append(dict(n='finger R', g='finger', k='printed', poly=[[[0.2, seat], [36, seat], [36, seat + 8.5], [14, seat + 14], [14, seat + 62], [0.2, seat + 62]], -13.5, 13.5]))
    return L


def concept(name, m):
    G = {k: round(m[k], 3) for k in ('R', 'a', 'd', 'b', 't_pad', 'h', 'zp', 'eye', 'web')}
    B = dict(r=round(m['r'], 3), L=round(m['L'], 3), g=round(m['g'], 3), xf=round(m['xf'], 2), up=True)
    return dict(id=name, name='geometry only, stand-in drive', geo=G, bar=B, layout=layout(m, name == 'LOW'))


def true_wobble(m, good=False):
    """play_free with common.wobble and the gains of arms.py: worst of closed, half, open"""
    import common
    q = concept('x', m)
    g, b = arms.geo(**q['geo']), dict(arms.FIRST_BAR, **q['bar'])
    out = []
    for o in (0.0, 70.0, 139.999):
        th = arms.theta(g, o)
        G = arms.gains(g, th)
        t = arms.crosshead_table(g, b)
        k = np.interp(o, [r['opening'] for r in t], [r['pad_per_carriage'] for r in t])
        P = [(j, *PIV, G[j]) for j in ('eA', 'eB', 'eC', 'eD')] + [('E', *PIV, k), ('F', *PIV, k), ('nut', *(NUT_GOOD if good else NUT), k), ('fixed end', *FIX, k), ('gearbox', *BOX, k),
                                                                 ('rail block', *(YAW_GOOD if good else YAW), k * 2 * m['xf'] / L1)]
        out.append(common.wobble(P, n=60000))
    return max(out, key=lambda v: v['p95'])


def test():
    rng = np.random.default_rng(2)
    worst = 0
    for i in range(40):
        X = rng.uniform(LO, HI)
        X[5] = 10
        p = dict(zip(VARS, X))
        m = one(p) if i else one(FIRST)
        if not (0 < m['legal_dz'] and m['bar_tilt'] < 60 and abs(m['sc']) < .9 and abs(m['so']) < .9):
            continue
        q = concept('t', m)
        g, b = arms.geo(**{k: m[k] for k in q['geo']}), dict(r=m['r'], L=m['L'], g=m['g'], xf=m['xf'], up=True)
        ths = np.linspace(g['th_c'], g['th_o'], 57)
        G = [arms.gains(g, t) for t in ths[::7]]
        Q = [arms.loads(g, t, 100) for t in ths]
        t, e = arms.crosshead_table(g, b, n=57), arms.envelope(g)
        for x, y in ((m['pivots'], max(v['pivots'] for v in G)), (m['follower'], max(v['follower'] for v in Q)), (m['pin_C'], max(v['pin_C'] for v in Q)), (m['ratio'], max(r['pad_per_carriage'] for r in t)),
                     (m['bar'], max(r['bar'] for r in t)), (m['side'], max(r['side'] for r in t)), (m['travel'], abs(t[-1]['z'] - t[0]['z'])), (m['closed'], e['width_closed']), (m['open'], e['width_open']),
                     (m['seat'], e['seat_closed']), (m['rise'], e['tip_rise_and_fall'])):
            worst = max(worst, abs(x - y) / max(abs(y), 10))
    print('largest difference to arms.py, relative:', round(worst, 4))
    # force balance of pivot A and its real gain must agree by energy: a load P along e moves the tip by gain x e
    m = one(FIRST)
    print('pin A force / tip force', round(m['pin_A'] / 100, 3), 'gain of pivot A with the crosshead holding', round(m['gA_real'], 3))
    assert worst < 0.01 and abs(m['pin_A'] / 100 - m['gA_real']) < 0.01
    print('PASS')


INK, SOFT, GRID = '#191919', '#666666', '#e6e6e6'
COL = {'first': '#8a8a8a', 'KEEP': '#257de0', 'BALANCED': '#f47230', 'STIFF': '#00b894'}


def style(plt):
    plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK, 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'axes.axisbelow': True, 'figure.dpi': 110, 'axes.titlesize': 10.5, 'axes.titlelocation': 'left'})


def fig_tradeoff(pool, curves, M):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    style(plt)
    fig, ax = plt.subplots(1, 3, figsize=(16, 5.2), gridspec_kw=dict(width_ratios=(1.25, 1.1, 1)))
    a = ax[0]
    i = np.random.default_rng(0).choice(len(pool['play']), 6000, False)
    a.scatter(pool['closed'][i], pool['play'][i], s=3, color='#d5d5d5', lw=0, rasterized=True)
    for (w, pts), c in zip(curves['closed'].items(), ('#0d3f7a', '#257de0', '#86b9f2')):
        x, y = [p[0] for p in pts], [p[1] for p in pts]
        a.plot(x, y, color=c, lw=2)
        a.annotate(f'open up to {w} mm', (x[-1], y[-1]), xytext=(4, 0), textcoords='offset points', fontsize=8.5, color=SOFT, va='center')
    for n, (dx, dy) in dict(first=(6, 6), KEEP=(8, -13), BALANCED=(7, 6), STIFF=(-10, 9)).items():
        a.scatter(M[n]['closed'], M[n]['play'], s=70, color=COL[n], ec='white', lw=1.5, zorder=5)
        a.annotate(n, (M[n]['closed'], M[n]['play']), xytext=(dx, dy), textcoords='offset points', weight='bold', zorder=6)
    a.set(xlim=(142, 214), ylim=(0.25, 0.60), xlabel='width closed over the link eyes, mm', ylabel='free play at one fingertip, mm (95 % value, plain drive)', title='A wider shoulder allows a longer lever: less play\nlines = best possible, grey = tried geometries')
    a = ax[1]
    for (h, pts), c in zip(curves['open'].items(), ('#0d3f7a', '#86b9f2')):
        x, y = [p[0] for p in pts], [p[1] for p in pts]
        a.plot(x, y, color=c, lw=2)
        a.annotate(f'closed up to {h} mm', (x[-1], y[-1]), xytext=(4, 0), textcoords='offset points', fontsize=8.5, color=SOFT, va='center')
    for n, (dx, dy) in dict(first=(7, 5), KEEP=(7, 5), BALANCED=(-66, -14), STIFF=(7, 2)).items():
        a.scatter(M[n]['open'], M[n]['play_pivots'], s=70, color=COL[n], ec='white', lw=1.5, zorder=5)
        a.annotate(n, (M[n]['open'], M[n]['play_pivots']), xytext=(dx, dy), textcoords='offset points', weight='bold', zorder=6)
    a.set(xlim=(208, 302), xlabel='width open over the link eyes, mm', ylabel='play from the four pivots alone, mm (95 %)', title='Pins further apart: less pivot play, wider when open\nlines = best possible')
    a = ax[2]
    names = list(M)
    for j, (k, lab, c) in enumerate((('play_pivots', 'pivots alone', '#86b9f2'), ('play_good', 'all, better nut and rail block', '#257de0'), ('play', 'all, plain ball nut and rail block', '#0d3f7a'))):
        v = [M[n][k] for n in names]
        a.bar(np.arange(4) + (j - 1) * 0.27, v, 0.25, color=c, label=lab)
        for q, u in enumerate(v):
            a.text(q + (j - 1) * 0.27, u + 0.005, f'{u:.2f}', ha='center', fontsize=8.5, color=SOFT)
    a.axhline(0.3, color=INK, lw=1, ls='--'); a.text(-0.55, 0.303, 'must', va='bottom', fontsize=8.5)
    a.axhline(0.2, color=INK, lw=1, ls=':'); a.text(-0.55, 0.203, 'goal', va='bottom', fontsize=8.5)
    a.set_xticks(range(4), names); a.set(xlim=(-0.6, 3.5), ylim=(0, 0.56), ylabel='free play at one fingertip, mm (95 %)', title='Without springs the drive matters more than the pivots\nclosing springs leave only the light blue part'); a.legend(frameon=False, fontsize=8.5, loc='upper right'); a.grid(axis='x', visible=False)
    fig.text(0.005, 0.005, 'Calculated for rigid parts with clearances from assumptions.md. Nothing was measured.', fontsize=8, color=SOFT)
    fig.tight_layout(rect=(0, 0.025, 1, 1)); fig.savefig(os.path.join(IMG, 'geometry_tradeoff.jpg')); plt.close(fig)


def fig_stroke(M):
    import matplotlib.pyplot as plt
    style(plt)
    fig, ax = plt.subplots(1, 4, figsize=(17, 4.6))
    for n, m in M.items():
        q = concept(n, m)
        g, b = arms.geo(**q['geo']), dict(arms.FIRST_BAR, **q['bar'])
        t = arms.crosshead_table(g, b, n=57)
        o = [r['opening'] for r in t]
        z = np.array([g['R'] * math.cos(math.radians(r['th'])) for r in t])
        kw = dict(color=COL[n], lw=2, ls='--' if n == 'first' else '-', label=n)
        ax[0].plot(o, z - z[0], **kw)
        ax[1].plot(o, [1000 / r['carriage_force'] * 100 for r in t], **kw)
        ax[2].plot(o, [arms.gains(g, r['th'])['pivots'] for r in t], **kw)
        ax[3].plot(o, [r['side'] for r in t], **kw)
    for a, t, y in zip(ax, ('Fingertip rises and falls while it opens', 'Pad force for 1000 N on the crosshead', 'Sum of the four pivot gains', 'Sideways push of one bar at 100 N grip'),
                       ('height against closed, mm', 'N per finger', 'mm at the tip per mm in every pivot', 'N')):
        a.set(title=t, ylabel=y, xlabel='opening, mm', xlim=(0, 140))
    ax[1].set_ylim(0, 260); ax[2].set_ylim(0, 19); ax[3].set_ylim(0, 40)
    ax[0].legend(frameon=False, fontsize=9, loc='lower left')
    fig.text(0.005, 0.005, 'Calculated, no friction. "first" = shape of the first design on the same crosshead drive.', fontsize=8, color=SOFT)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(IMG, 'geometry_stroke.jpg')); plt.close(fig)


def fig_look(done, M):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    from shapely.ops import unary_union
    style(plt)
    fig, ax = plt.subplots(2, 4, figsize=(18, 10.5), sharex=True, sharey=True)
    for c, (n, (parts, posed)) in enumerate(done.items()):
        for row, o in enumerate((0, 140)):
            a = ax[row, c]
            for p, ps in sorted(zip(parts, posed[o]), key=lambda t: min(y for _, y, _ in t[1]) * -1):
                gr = p[1]['g']
                col = COL[n] if gr in ('driver', 'follower') else ('#c9c9c9' if gr == 'body' else '#9fb0bf' if gr in ('cross', 'bar') else '#e9d9a8')
                u = unary_union([s for s, _, _ in ps])
                for s in getattr(u, 'geoms', [u]):
                    a.add_patch(MP(list(s.exterior.coords), fc=col, ec=INK, lw=0.6, alpha=0.75 if gr != 'body' else 0.5))
            m = M[n]
            a.set_title(f"{n}, {'closed' if not o else 'open'}: {m['closed'] if not o else m['open']:.0f} wide, seat at {m['seat'] if not o else m['seat_open']:.0f}", weight='bold' if not o else 'normal')
            a.set_aspect('equal'); a.set_xlim(-138, 138); a.set_ylim(-3, 266)
    fig.text(0.005, 0.004, 'Colored = driver and follower links. Grey drive parts are stand-ins for the space check, not a design. mm.', fontsize=9, color=SOFT)
    fig.tight_layout(rect=(0, 0.015, 1, 1)); fig.savefig(os.path.join(IMG, 'geometry_look.jpg'), dpi=80); plt.close(fig)


def main():
    import fit_arm
    cache = sys.argv[1] if len(sys.argv) > 1 else None
    if cache and os.path.exists(cache):
        z = np.load(cache); pool = {k: z[k] for k in z.files if k not in ('tried', 'first')}; tried, first = int(z['tried']), int(z['first'])
    else:
        pool, tried, first = search()
        if cache:
            np.savez(cache, tried=tried, first=first, **pool)
    print(f'{tried} geometries tried, {len(pool["R"])} pass all hard rules')
    pr = lambda n, m: print(n, ' '.join(f'{k} {m[k]:.4g}' for k in VARS + SHOW))
    M = {'first': one(FIRST)}
    for n, p in PICKS.items():
        m = one(p)
        p = dict(p, zp=round(m['zp'], 1), xf=round(m['xf'], 1))
        M[n] = one(p)
        assert possible({k: np.array([v]) for k, v in M[n].items()})[0], n
        c = dict(CAPS[n]); fx = c.pop('fixed', None)
        b = best(pool, fixed=fx, **c)
        pr(n + ' OPTIMUM', b)
        M[n]['best_play'] = b['play']
    M['LOW'] = one(LOW)
    for n, m in M.items():
        pr(n, m); print('   ', {k: round(v, 3) for k, v in extra(m).items()})
    print('\nchecks with common.wobble (p95 plain / better drive) and fit_arm.check')
    done, notes = {}, {}
    for n, m in M.items():
        w, wg = true_wobble(m), true_wobble(m, True)
        g, b, parts, posed, hits, near, env, *_ = fit_arm.check(concept(n, m))
        done[n] = (parts, posed)
        notes[n] = dict(wobble_p50=w['p50'], wobble_p95=w['p95'], wobble_p95_better_drive=wg['p95'], collisions=[f'{k[0]} / {k[1]}' for k in hits], closer_than_1mm={f'{k[0]} / {k[1]}': float(v[0]) for k, v in near.items() if not k[0].endswith(' L')})
        print(n, notes[n], w['typical'])
    print('\none change at a time, from BALANCED: play plain, play better drive, pivots, flex, closed, open, seat, rise, travel, flat')
    P0 = PICKS['BALANCED']
    row = lambda m: [round(m[k], 3) for k in ('play', 'play_good', 'play_pivots', 'flex', 'closed', 'open', 'seat', 'rise', 'travel', 'flat')]
    print('BALANCED', row(one(P0)))
    for t, ch in (('shoulder +4, lever +4', dict(a=52, r=34)), ('shoulder +4 only', dict(a=52)), ('pin distance +4', dict(d=30)), ('link -8', dict(R=76)), ('pads +5 back', dict(t_pad=18)), ('eye 10.9', dict(eye=10.9)),
                  ('eye 9, 695', dict(eye=9)), ('lever angle -8', dict(g=-102)), ('lever angle +8', dict(g=-86)), ('bar 28', dict(L=28)), ('pin angle 20', dict(b=20)), ('pin angle -10', dict(b=-10)), ('web +4', dict(web=23))):
        m = one(dict(P0, **ch)); print(f'{t:22s}', row(m), 'ok' if possible({k: np.array([v]) for k, v in m.items()})[0] else 'breaks a rule')
    curves = dict(closed={}, open={})
    for w in (235, 253, 270):
        pts = [(c, best(pool, closed=c, open=w)) for c in range(150, 193, 3)]
        curves['closed'][w] = [(c, q['play']) for c, q in pts if q]
    for h in (156, 190):
        pts = [(w, best(pool, goal='play_pivots', closed=h, open=w)) for w in range(225, 283, 4)]
        curves['open'][h] = [(w, q['play_pivots']) for w, q in pts if q]
    for k, v in curves.items():
        for h, pts in v.items():
            print('curve', k, h, [(x, round(y, 3)) for x, y in pts])
    F4 = {n: m for n, m in M.items() if n != 'LOW'}                           # LOW is only in the numbers
    fig_tradeoff(pool, curves, F4); fig_stroke(F4); fig_look({n: done[n] for n in F4}, F4)


if __name__ == '__main__':
    test() if sys.argv[1:] == ['test'] else main()
