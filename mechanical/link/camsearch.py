"""OLGA Link: search for the arm geometry and the two cam grooves (numpy, scipy).  python camsearch.py [rounds]
Units mm, N, rad. World x, z relative to the motor axis. The numbers that were chosen are in params.py, calc.py checks them again with its own formulas.

The law of the cam is written backwards from the parking place:
    parking: PARK degrees with constant radius (nothing moves), then a soft ramp of RAMP degrees, then the main part. In the main part 1.5 N m gives
    the wanted grip together with the spring, and can also open against the spring with a reserve. After the parking the groove goes on (constant radius) and
    ends with a rubber strip. At the closed end it goes on by OVER mm of opening, also with rubber at the end.
"""
import sys

import numpy as np

STROKE, TP, EFF, K, FREE = 140.0, 10.4, .93, 2.802, 101.6
CAPS = 4.4                                                       # the two flanges between spring and seats, together
OFF = (20.0, -3.2)
GROOVE, RR, B_ROLL, RIM = 13.1, 6.5, 3.6, 1.9
OVER, PARK, END, RAMP = 4.0, 5.0, 9.3, 43.9                  # groove beyond closed (mm of opening, 2.5 to use), parking (degrees), groove behind it, ramp
GRIP_MAX, GRIP_TO = 102.0, 134.0                              # firmware limit of the grip; above this opening only the spring grips
ES = 1 / ((1 - .3 ** 2) / 205000 + (1 - .33 ** 2) / 71000)
STEP = lambda t: t ** 3 * (10 - 15 * t + 6 * t * t)
_t = np.linspace(0, 1, 400)
_I = np.r_[0, np.cumsum((STEP(_t[1:]) + STEP(_t[:-1])) / 2 * (_t[1] - _t[0]))]        # area under the ramp, ends at 0.5
Og = np.linspace(-OVER, STROKE, 400)


def model(p, n=420, full=False, park=PARK + END, over=OVER, tl=1.5, ts=2.43):
    Ax, dz, R, L, G, aim, mar, L0, ramp = p[:9]
    LAT = p[9] if len(p) > 9 else 19.0                           # sideways distance of the two seats of the spring
    th_ = lambda o: np.arcsin((o / 2 + TP - Ax) / R)
    if abs((STROKE / 2 + TP - Ax) / R) > .97 or abs((-over / 2 + TP - Ax) / R) > .97:
        return None

    def spring(o):
        th = th_(o)
        perp, sh = OFF[0] * np.cos(th) - OFF[1] * np.sin(th), OFF[0] * np.sin(th) + OFF[1] * np.cos(th)
        lat = perp - LAT                                       # the cartridge can rock on its round ends
        d = np.hypot(lat, L0 - sh)
        F = K * (FREE - (d - CAPS))                            # CAPS: the two end pieces of the cartridge between spring and arms
        dd = (lat * -(OFF[0] * np.sin(th) + OFF[1] * np.cos(th)) + (L0 - sh) * -perp) / d          # change of its length per rad of the arm
        return F * -dd / (R * np.cos(th)), d, F
    fs_, _, _ = spring(Og)
    q = ((np.maximum(aim - fs_, 1) ** 14 + (mar * fs_) ** 14) ** (1 / 14)) / (tl * 1000 * EFF)       # rad per mm of opening, soft maximum
    P_ = np.r_[0, np.cumsum((q[1:] + q[:-1])[::-1] / 2 * (Og[1] - Og[0]))][::-1]                     # angle from o to the end, without ramp
    D = np.radians(ramp)
    main = P_[0] + D / 2
    psi = np.linspace(main, 0, n)                              # distance to the parking place
    g = np.where(psi < D, STEP(np.clip(psi / D, 0, 1)), 1.0)
    Gi = np.where(psi < D, D * np.interp(psi / D, _t, _I), psi - D / 2)
    o = np.interp(Gi, P_[::-1], Og[::-1])
    pm = 1 / np.interp(o, Og, q)
    v = pm * g                                                 # mm of opening per rad of the cam
    ph = main - psi
    ph = ph - np.interp(0.0, o, ph)
    # parking and the little step behind it
    np_ = 24
    pk = np.radians(park)
    o = np.r_[o, np.full(np_, STROKE)]; v = np.r_[v, np.zeros(np_)]; ph = np.r_[ph, ph[-1] + pk * np.arange(1, np_ + 1) / np_]
    th = th_(o); gg = np.radians(G)
    fs, ln, FS = spring(o)
    a = th - gg
    X, Z = Ax - L * np.sin(a), dz - L * np.cos(a)
    dth = v / 2 / (R * np.cos(th))
    vx, vz = -L * np.cos(a) * dth, L * np.sin(a) * dth
    T = lambda t: np.where(v > 1e-6, t * 1000 * EFF / np.maximum(v, 1e-6), 1e9)                       # pad force of the motor alone
    use = (o >= -1e-9)
    fl, hz, pr, gr, rho, one, am = [], [], [], [], [], [], []
    for sd in (1, -1):
        x, wx = sd * X, sd * vx
        tx, tz = wx - Z, vz + x                                # roller seen from the cam, cam turns +phi about Y: (z, -x)
        l = np.hypot(tx, tz); nx, nz = -tz / l, tx / l
        arm = abs((x - sd * Ax) * nz - (Z - dz) * nx)
        F = np.where(o <= GRIP_TO, np.maximum(np.minimum(T(ts), np.maximum(GRIP_MAX - fs, 0)), 0), 0) * R * np.cos(th) / arm     # closing
        Fs = fs * R * np.cos(th) / arm                                                             # the spring alone, on the other wall
        c, s = np.cos(ph), np.sin(ph)
        k = np.c_[x * c - Z * s, x * s + Z * c]
        gr.append(k)
        d1 = np.gradient(k, ph, axis=0); d2 = np.gradient(d1, ph, axis=0)
        kap = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / (d1 ** 2).sum(1) ** 1.5
        cen = np.sign(d1[:, 0] * -k[:, 1] - d1[:, 1] * -k[:, 0])                                     # side on which the motor axis lies
        kap = kap * cen                                                                            # + = the path bends round the motor axis
        kap[:3], kap[-3:] = kap[3], kap[-4]
        rho.append(1 / np.abs(kap).max())
        r_in, r_out = 1 / kap - GROOVE / 2, 1 / kap + GROOVE / 2
        q_in = 1 / RR + np.where(kap > 0, 1 / np.maximum(r_in, .3), -1 / (np.abs(r_in)))
        q_out = 1 / RR + np.where(kap > 0, -1 / r_out, 1 / np.maximum(np.abs(r_out), .3))
        one.append((2 * T(tl) + fs) * R * np.cos(th) / arm); am.append(arm)                         # ONE finger takes the whole motor, the other one only pushes with its spring
        fl.append(np.maximum(F, Fs)); pr.append(np.degrees(np.arccos(np.clip(arm / L, 0, 1))))
        hz.append(np.maximum(np.sqrt(F * ES * q_in / (np.pi * B_ROLL)), np.sqrt(Fs * ES * np.maximum(q_out, 0) / (np.pi * B_ROLL))))
    r = np.hypot(X, Z)
    A_, B_ = gr[0][::3], gr[1][::3]
    d = np.hypot(A_[:, None, 0] - B_[None, :, 0], A_[:, None, 1] - B_[None, :, 1]).min()
    same = 9e9
    s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(A_, axis=0).T))]
    for k in (A_, B_):
        DD = np.hypot(k[:, None, 0] - k[None, :, 0], k[:, None, 1] - k[None, :, 1])
        i, j = np.indices(DD.shape)
        same = min(same, DD[abs(ph[::3][i] - ph[::3][j]) > 2.4].min())
    m = use & (v > 1e-6)
    grip = lambda t: (T(t) + fs)[m].min()
    out = dict(turn=np.degrees(ph[-1]) - END - np.degrees(np.interp(-2.5, o, ph)), ends=np.degrees(ph[-1] - ph[0]), main=np.degrees(np.interp(STROKE - 1e-6, o, ph)), spring=(fs[use][0], fs.max(), FS[0], FS.max()), length=(ln[0], np.interp(0, o, ln), ln.min()),
               rise=(R * np.cos(th[use])).max() - (R * np.cos(th[use])).min(), height=dz + R * np.cos(th_(0.0)), roller=max(f[use].max() for f in fl), at=float(o[use][np.argmax(np.max(fl, axis=0)[use])]),
               hertz=max(h[use].max() for h in hz), hz_at=float(o[use][np.argmax(np.max(hz, axis=0)[use])]), press=max(k[use].max() for k in pr), rho=min(rho), camR=r.max() + GROOVE / 2 + RIM, rmin=r.min(), wall=min(d, same) - GROOVE,
               grip15=grip(tl), grip24=grip(ts), one=max(q[use & (o <= GRIP_TO)].max() for q in one), one_at=float(o[use & (o <= GRIP_TO)][np.argmax(np.max(one, axis=0)[use & (o <= GRIP_TO)])]), arm=min(q[use].min() for q in am),
               cap430=min(((430 * q / (R * np.cos(th)) + fs) / 2)[use & (o <= GRIP_TO)].min() for q in am), cap540=min(((540 * q / (R * np.cos(th)) + fs) / 2)[use & (o <= GRIP_TO)].min() for q in am), hold=(fs * v / (1000 * EFF))[use].max(), A=np.hypot(Ax, dz), wide=2 * (Ax + OFF[0] + 12.7), th=(np.degrees(th[0]), np.degrees(th[-1])))
    if full:
        out.update(o=o, ph=ph, v=v, fs=fs, fl=fl, hz=hz, ones=one, arms=am, pr=pr, gr=gr)
    return out



NOW = (26.7, 22.9, 78.0, 26.85, 7.1, 76, .909, 57.9, 43.9, 17.7)     # params.py


def show(p, t):
    m = model(p)
    print(t, 'Ax %.2f dz %.2f R %.2f lever %.2f lean %.2f aim %.1f reserve %.3f seat %.2f ramp %.1f' % tuple(p[:9]))
    print('   ', {k: (round(float(v), 2) if not isinstance(v, tuple) else tuple(round(float(q), 1) for q in v)) for k, v in m.items()})


def cost(p, w):
    m = model(p, 210)
    if m is None:
        return 1e6
    pen = 0
    for v, lim, s in ((m["camR"], 44.7, 150), (35.5, m['A'], 60), (w['rmin'], m['rmin'], 40), (w.get('wall', 1.8), m['wall'], 200), (w['grip'], m['grip15'], 8), (100.5, m['grip24'], 8), (w.get('smin', 28.0), m['spring'][0], 20), (m['spring'][1], w['smax'], 10),
                      (m['wide'], w['wide'], 20), (m['turn'], 328, 5), (m['height'], w['height'], 20), (41.5 + CAPS, m['length'][2], 40), (w.get('rho', 10.0), m['rho'], 40)):
        if v > lim:
            pen += s * (v - lim)
    return m['roller'] * w.get('roller', .3) + m['one'] * w.get('one', .4) - w.get('cap', 3) * m['cap430'] + m['hertz'] * w.get('hertz', .3) + m['rise'] * 4 + m['hold'] * w.get('hold', 60) + pen


BOX = [(26, 34), (12, 32), (70, 82), (24, 36), (-20, 25), (74, 90), (0.88, 1.5), (50, 68), (24, 90)]

if __name__ == '__main__':
    from scipy.optimize import differential_evolution
    it = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    show(NOW, 'chosen, as in params.py')
    for nm, w in (('same width and height', dict(wide=123.4, height=95.5, rmin=8.0, grip=76, smax=50)), ('less spring', dict(wide=123.4, height=95.5, rmin=8.0, grip=76, smax=44))):
        r = differential_evolution(cost, BOX, args=(w,), seed=3, popsize=12, maxiter=it, tol=1e-6, polish=False)
        show(r.x, nm)
