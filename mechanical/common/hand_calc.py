"""Formulas that the calculations of both hands share: the motor, free play, a rack drive and the parallelogram arms.

Used by mechanical/link/calc.py, mechanical/rail/calc.py and dev/tests/expected_calc.py. Everything is a calculation, nothing was measured.
Units: mm, N, N m, W, A, degrees.  Run: python hand_calc.py   prints a check of the main functions.

The functions are copies of those in ../design/drive_study/common.py and ../design/arm_study/arms.py, where the studies of the first design still use them.
"""
import math
import numpy as np

rad, deg = math.radians, math.degrees
STROKE = 140.0                                       # pad to pad
SUPPLY_V = 24.0


# ---- free play at one fingertip ------------------------------------------
def wobble(parts, n=200000, seed=1):
    """parts = [(name, low, typical, high, gain)], play in mm (full movement side to side) and its gain at the fingertip.
    Returns the 5, 50 and 95 % points of the sum (triangular spread) and the typical share of each part."""
    g = np.random.default_rng(seed)
    t = np.zeros(n)
    for _, lo, ty, hi, k in parts:
        t += abs(k) * (g.triangular(lo, ty, hi, n) if hi > lo else np.full(n, float(ty)))
    a, b, c = np.percentile(t, (5, 50, 95))
    return dict(p5=round(float(a), 3), p50=round(float(b), 3), p95=round(float(c), 3),
                typical={nm: round(abs(k) * ty, 3) for nm, _, ty, _, k in parts})


# ---- the motor, CubeMars AK45-10 ------------------------------------------
AK45 = dict(rated=2.5, peak=7.0, rated_rpm=120.0, noload_rpm=150.0, km=0.0858, kt=0.127, ratio=10.0, backlash_arcmin=18.0,
            backdrive=0.1, J_rotor=157.33e-7, mass=262.0, D=53.0, L=45.2, price=155.90, standby_w=1.5)     # maker page; standby is assumed
HOT, DRV = 1.236, 0.95                                     # copper at 80 C, efficiency of the motor driver


def ak45_hold(T, eff_gear=0.9, standby=AK45['standby_w']):
    """supply power and current to hold T N m still at the output. eff_gear < 1 means the motor carries more than T / 10"""
    tm = T / AK45['ratio'] / eff_gear
    cu = (tm / AK45['km']) ** 2 * HOT
    w = cu / DRV + standby
    return dict(copper_w=round(cu, 2), watt=round(w, 2), amp=round(w / SUPPLY_V, 3))


def ak45_speed(T):
    """output rpm at torque T, straight line between the no-load and the rated point of the maker"""
    return max(0.0, AK45['noload_rpm'] - (AK45['noload_rpm'] - AK45['rated_rpm']) * T / AK45['rated'])


# ---- drive ---------------------------------------------------------------
def move_time(dist, v, a):
    """time for a move of dist mm with top speed v mm/s and acceleration a mm/s2, start and end at rest"""
    return dist / v + v / a if dist > v * v / a else 2 * math.sqrt(dist / a)


def rack_force(T, r, eff=0.95):
    """one pinion of pitch radius r drives two opposed racks or belt runs: force per jaw"""
    return T * 1000 * eff / (2 * r)


# ---- parallelogram arms, right finger seen from the front: X = opening direction, Z = toward the fingertips --------
#    A driver pivot (a, zp)          B follower pivot = A + d (cos b, -sin b)
#    C driver tip pin = A + R (sin th, cos th)      D follower tip pin = B + R (sin th, cos th)
#    th = link angle from +Z, + = open.  The finger is fixed to C and D, so it stays parallel.
#    The pad plane sits t_pad inside pin C, the fingertip h above the pins C. Rigid parts, forces in N.
FIRST = dict(R=84.0, a=42.0, d=23.0, b=None, t_pad=23.0, h=81.0, zp=95.9, eye=10.9, web=19.0)      # the first design, used where geo() gets no value


def geo(**k):
    g = dict(FIRST)
    g.update(k)
    g['th_c'] = deg(math.asin((g['t_pad'] - g['a']) / g['R']))
    g['th_o'] = deg(math.asin((STROKE / 2 + g['t_pad'] - g['a']) / g['R']))
    g['th_m'] = (g['th_c'] + g['th_o']) / 2
    if g['b'] is None:
        g['b'] = g['th_m']                    # follower offset square to the link in mid stroke
    g['off'] = (g['d'] * math.cos(rad(g['b'])), -g['d'] * math.sin(rad(g['b'])))
    return g


def pins(g, th):
    s, c = math.sin(rad(th)), math.cos(rad(th))
    A = (g['a'], g['zp'])
    B = (A[0] + g['off'][0], A[1] + g['off'][1])
    return A, B, (A[0] + g['R'] * s, A[1] + g['R'] * c), (B[0] + g['R'] * s, B[1] + g['R'] * c)


def loads(g, th, F):
    """forces of one finger when the object pushes its tip outward with F (grip force F). Bearings, not links alone:
    torque N m on the driver link, follower rod force, force at driver tip pin C, reaction at pivot A without the lever force"""
    s, c = math.sin(rad(th)), math.cos(rad(th))
    A, B, C, D = pins(g, th)
    off = g['off']
    # moment about C of the tip force (+F, 0) at (-t_pad, h) and of the follower force N (s, c) at off, in the sense x1 z2 - z1 x2
    N = (g['h'] * F) / (off[0] * c - off[1] * s)              # + = the follower pushes its end toward the tip
    Cx, Cz = F + N * s, N * c                                  # what the finger gives to the driver tip pin
    T = g['R'] * (Cx * c - Cz * s) / 1000                      # opening torque on the driver, equals F R cos(th)
    return dict(torque=T, follower=N, pin_C=math.hypot(Cx, Cz), along_driver=Cx * s + Cz * c)


def tip_x(g, th, dth=0.0, eA=(0, 0), eB=(0, 0), eC=(0, 0), eD=(0, 0)):
    """x of the fingertip with a driver angle error dth (degrees) and joint errors in mm"""
    A, B, _, _ = pins(g, th)
    t = rad(th + dth)
    C = (A[0] + eA[0] + g['R'] * math.sin(t) + eC[0], A[1] + eA[1] + g['R'] * math.cos(t) + eC[1])
    P = (B[0] + eB[0], B[1] + eB[1])
    ox, oz = g['off']
    f = 0.0
    for _ in range(40):
        def gap(q):
            c, s = math.cos(q), math.sin(q)
            D = (C[0] + ox * c + oz * s + eD[0], C[1] - ox * s + oz * c + eD[1])
            return math.hypot(D[0] - P[0], D[1] - P[1]) - g['R']
        v = gap(f)
        f -= v / ((gap(f + 1e-6) - v) / 1e-6)
    return C[0] - g['t_pad'] * math.cos(f) + g['h'] * math.sin(f)


def gains(g, th):
    """fingertip mm per mm of radial play at each pivot, and mm per degree of driver angle play"""
    e = 1e-4
    x0 = tip_x(g, th)
    out = {'per_deg': (tip_x(g, th, dth=e) - x0) / e}
    for j in ('eA', 'eB', 'eC', 'eD'):
        out[j] = math.hypot(*[(tip_x(g, th, **{j: v}) - x0) / e for v in ((e, 0), (0, e))])
    out['pivots'] = sum(out[j] for j in ('eA', 'eB', 'eC', 'eD'))
    return out


if __name__ == '__main__':
    for T in (0.5, 1.0, 1.5, 2.5):
        print(f'motor holding {T} N m:', ak45_hold(T), 'rpm', round(ak45_speed(T)))
    g = geo()
    for th in (g['th_c'], g['th_m'], g['th_o']):
        q = loads(g, th, 100)
        assert abs(q['torque'] - 0.1 * g['R'] * math.cos(rad(th))) < 1e-9
        print(f'arm at {th:.1f} deg, 100 N on the pad: {q["torque"]:.2f} N m, follower {q["follower"]:.0f} N, play gains', {k: round(v, 3) for k, v in gains(g, th).items()})
