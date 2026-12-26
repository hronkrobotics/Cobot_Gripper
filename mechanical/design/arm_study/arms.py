"""Maths for a two-finger gripper with parallelogram arms, for ANY geometry. Units mm, N, N mm unless noted, degrees.

Right finger, seen from the front: X = opening direction, Z = toward the fingertips.
    A driver pivot (a, zp)          B follower pivot = A + d (cos b, -sin b)
    C driver tip pin = A + R (sin th, cos th)      D follower tip pin = B + R (sin th, cos th)
    th = link angle from +Z, + = open.  The finger is fixed to C and D, so it stays parallel.
    The pad plane sits t_pad inside pin C, the fingertip h above the pins C.
A crosshead ("carriage") may slide on the centre line. Link bars go from its pins F to levers on the driver links (pin E).

Everything is a calculation for rigid parts. Nothing was measured. Run: python arms.py
"""
import math
import numpy as np

rad, deg = math.radians, math.degrees
STROKE = 140.0

# the first design of this gripper
FIRST = dict(R=84.0, a=42.0, d=23.0, b=None, t_pad=23.0, h=81.0, zp=95.9, eye=10.9, web=19.0)
# crosshead linkage of the first design: lever r at angle g from the link, bar length L, carriage pin at xf (None = middle of the lever travel)
FIRST_BAR = dict(r=25.0, L=20.0, g=None, xf=None, up=True)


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


def theta(g, opening):
    return deg(math.asin((opening / 2 + g['t_pad'] - g['a']) / g['R']))


def pins(g, th):
    s, c = math.sin(rad(th)), math.cos(rad(th))
    A = (g['a'], g['zp'])
    B = (A[0] + g['off'][0], A[1] + g['off'][1])
    return A, B, (A[0] + g['R'] * s, A[1] + g['R'] * c), (B[0] + g['R'] * s, B[1] + g['R'] * c)


def envelope(g):
    """overall widths over the link eyes, finger seat heights and how much the fingertip rises and falls"""
    def w(th):
        return 2 * (max(q[0] for q in pins(g, th)) + g['eye'])
    seat = lambda th: g['zp'] + g['R'] * math.cos(rad(th)) + g['web']
    ths = np.linspace(g['th_c'], g['th_o'], 101)
    zs = [seat(t) for t in ths]
    return dict(width_closed=round(w(g['th_c']), 1), width_open=round(w(g['th_o']), 1), seat_closed=round(seat(g['th_c']), 1), seat_open=round(seat(g['th_o']), 1),
                tip_rise_and_fall=round(max(zs) - min(zs), 1), link_angles=(round(g['th_c'], 2), round(g['th_o'], 2)))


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


# ---- crosshead on a rail, bars, levers ------------------------------------
def lever_angle(g, b):
    """angle of the lever from the driver link direction. Default as in the first design: lever level at mid stroke, pointing to the centre"""
    return -90.0 - g['th_m'] if b['g'] is None else b['g']


def crosshead(g, th, b=FIRST_BAR):
    """lever pin E and carriage pin F of the right finger; b['up'] = bar goes up from the lever to the carriage"""
    A = (g['a'], g['zp'])
    q = rad(th + lever_angle(g, b))
    E = (A[0] + b['r'] * math.sin(q), A[1] + b['r'] * math.cos(q))
    if b['xf'] is None:
        xs = [A[0] + b['r'] * math.sin(rad(t + lever_angle(g, b))) for t in np.linspace(g['th_c'], g['th_o'], 41)]
        xf = (min(xs) + max(xs)) / 2
    else:
        xf = b['xf']
    v = b['L'] ** 2 - (E[0] - xf) ** 2
    if v <= 0:
        return E, None
    return E, (xf, E[1] + (math.sqrt(v) if b['up'] else -math.sqrt(v)))


def crosshead_table(g, b=FIRST_BAR, F=100.0, n=29):
    """carriage height, travel per degree, carriage force for a pad force F on BOTH fingers, bar force and its sideways part"""
    rows = []
    for th in np.linspace(g['th_c'], g['th_o'], n):
        E, Fp = crosshead(g, th, b)
        if Fp is None:
            return None
        z1 = crosshead(g, th + 1e-3, b)[1]
        z0 = crosshead(g, th - 1e-3, b)[1]
        if z1 is None or z0 is None:
            return None
        k = (z1[1] - z0[1]) / rad(2e-3)                        # mm of carriage per radian of link
        T = loads(g, th, F)['torque'] * 1000
        Fc = 2 * T / k                                         # both arms
        ux, uz = (Fp[0] - E[0]) / b['L'], (Fp[1] - E[1]) / b['L']
        Fb = (Fc / 2) / abs(uz)
        rows.append(dict(th=th, opening=2 * (g['a'] + g['R'] * math.sin(rad(th)) - g['t_pad']), z=Fp[1], k=k, carriage_force=Fc, bar=Fb, side=Fb * abs(ux),
                         pad_per_carriage=g['R'] * math.cos(rad(th)) / k))
    return rows


def crosshead_summary(g, b=FIRST_BAR, F=100.0):
    t = crosshead_table(g, b, F)
    if t is None:
        return None
    f = [abs(r['carriage_force']) for r in t]
    return dict(travel=round(abs(t[-1]['z'] - t[0]['z']), 2), carriage_force=(round(min(f)), round(max(f))), bar_max=round(max(abs(r['bar']) for r in t)),
                side_max=round(max(r['side'] for r in t)), pad_per_carriage=(round(min(abs(r['pad_per_carriage']) for r in t), 2), round(max(abs(r['pad_per_carriage']) for r in t), 2)))


# ---- what the motor has to do ----------------------------------------------
def turn_needed(F, T_motor):
    """motor turn in degrees over the whole stroke that lets a torque T (N m) hold F on both pads everywhere, if the mechanism were lossless
    and its leverage constant. A real mechanism needs more turn or gives less force at its worst point."""
    return deg(2 * F * STROKE / 2 / 1000 / T_motor)


def screw_torque(Fc, lead, eff):
    return Fc * lead / (2 * math.pi * eff) / 1000             # N m


if __name__ == '__main__':
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import backlash as old, params as p
    g = geo()
    print('first design', envelope(g))
    bad = 0
    for n, th in (('closed', g['th_c']), ('half', theta(g, 70)), ('open', g['th_o'])):
        q, r = gains(g, th), old.gains(th)
        L = loads(g, th, 100)
        # the older script moves the sector on the rack: 1 mm at r 26 = 2.2037 deg; pivot A errors are read differently there
        d = abs(q['per_deg'] * deg(1 / p.RP) - r['drive']) + sum(abs(q[j] - r[j]) for j in ('eB', 'eC', 'eD'))
        bad += d > 0.02
        print(f'{n:7s} gains {({k: round(v, 3) for k, v in q.items()})} old script differs by {d:.4f}; 100 N on the pad: torque {L["torque"]:.2f} N m per arm, follower {L["follower"]:.0f} N, pin C {L["pin_C"]:.0f} N')
        assert abs(L['torque'] - 0.1 * g['R'] * math.cos(rad(th))) < 1e-9
    print('crosshead of the first design', crosshead_summary(g), 'old travel 21.31')
    print('turn needed for 100 N: AK45-10 at 2.4 N m', round(turn_needed(100, 2.4)), 'deg; AK45-36 at 8 N m', round(turn_needed(100, 8.0)), 'deg')
    fc = crosshead_summary(g)['carriage_force'][1]
    for lead, eff in ((2, .85), (4, .88), (5, .88), (10, .9), (16, .9), (20, .9)):
        T = screw_torque(fc, lead, eff)
        print(f'ball screw lead {lead}: {T:.2f} N m for 100 N on the pads, {21.31 / lead:.2f} turns, AK45-10 time {21.31 / lead / (135 / 60):.2f} s, NEMA 17 at 600 rpm {21.31 / lead / 10:.2f} s')
    for d in (23, 28, 33, 38):
        q = geo(d=d)
        print('pin distance', d, 'pivots gain', [round(gains(q, t)['pivots'], 1) for t in (q['th_c'], theta(q, 70), q['th_o'])], 'follower N at 100 N', [round(loads(q, t, 100)['follower']) for t in (q['th_c'], q['th_o'])], 'width', envelope(q)['width_open'])
    print('PASS' if not bad else 'FAIL')
