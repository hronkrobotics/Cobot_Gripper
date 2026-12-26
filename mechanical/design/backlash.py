"""How much can a fingertip wobble, where does it come from, and what do the fixes buy?

Everything here is a calculation from the drawing geometry plus assumed tolerance ranges. Nothing was measured
on a real gripper yet. Lengths in mm, "play" means the full free movement from one side to the other.
Run: python backlash.py   (needs numpy and shapely), writes backlash.json next to this file.
"""
import json
import math
import os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import params as p
import gears

TIP = p.WEB_TOP + p.FINGER_L                 # fingertip height above the link tip pins
rad, deg = math.radians, math.degrees

# ---- assumed free play of every part, (low, typical, high) ---------------
SRC = dict(
    mesh=(0.10, 0.20, 0.35),                 # at the pitch line. 0.20 is drawn in, the rest is print error and rack side play
    nut=(0.02, 0.10, 0.30),                  # Tr8x2 brass nut, axial. Low end: thread tolerance, high end: seller claim
    brg608=(0.035, 0.065, 0.09),             # one 608, axial, from 2 to 13 um radial clearance (formula in axial_play)
    brg625=(0.002, 0.007, 0.013),            # 625 radial clearance, normal class
    pivot=(0.02, 0.10, 0.25),                # M5 bolt loose in the bearing bore and the plastic hole, only if not clamped solid
)


def axial_play(radial, ball=3.969, conf=0.52):
    """axial play of a deep groove bearing from its radial clearance"""
    a = (2 * conf - 1) * ball
    c = 1 - radial / (2 * a)
    return 2 * a * math.sqrt(1 - c * c)


# ---- linkage with small errors in every joint ----------------------------
def tip(th, ds=0.0, eA=(0, 0), eB=(0, 0), eC=(0, 0), eD=(0, 0), h=TIP):
    """x of the fingertip when the drive is off by ds (along the pitch line) and the joints are off by e*"""
    A, B, _, _ = p.pins(th)
    ta = rad(th) + (ds - eA[1]) / p.RP        # pivot A moving up rolls the sector back on the rack
    C = (A[0] + eA[0] + p.R * math.sin(ta) + eC[0], A[1] + eA[1] + p.R * math.cos(ta) + eC[1])
    G = (B[0] + eB[0], B[1] + eB[1])
    f = 0.0                                   # knuckle turn, + = tip toward +x
    for _ in range(30):
        def gap(q):
            c, s = math.cos(q), math.sin(q)
            D = (C[0] + p.OFF[0] * c + p.OFF[1] * s + eD[0], C[1] - p.OFF[0] * s + p.OFF[1] * c + eD[1])
            return math.hypot(D[0] - G[0], D[1] - G[1]) - p.R
        g = gap(f)
        f -= g / ((gap(f + 1e-6) - g) / 1e-6)
    return C[0] - p.T_PAD * math.cos(f) + h * math.sin(f)


def gains(th, h=TIP):
    """mm of fingertip movement per mm of play in each place"""
    d, x0 = 1e-4, tip(th, h=h)
    out = {'drive': (tip(th, ds=d, h=h) - x0) / d}
    for j in ('eA', 'eB', 'eC', 'eD'):
        g = [(tip(th, h=h, **{j: v}) - x0) / d for v in ((d, 0), (0, d))]
        out[j] = math.hypot(*g)
    return out


# ---- gear play measured on the drawn teeth -------------------------------
def mesh_play(th):
    """turns the drawn sector against the drawn rack until the teeth touch, both ways. Returns play at the pitch line"""
    zc = p.ZP + p.rack_z(th) - p.TRAVEL / 2
    pts = [(x, z + zc) for x, z in gears.rack_teeth()]
    lo, hi = pts[0][1] - 3, pts[-1][1] + 3
    rk = Polygon([(0, lo), (pts[0][0], lo)] + pts + [(pts[-1][0], hi), (0, hi)]).buffer(0)

    def hit(d):
        q = gears.sector_outline(rot=-(th - p.TH_M) + d, n=60)
        return Polygon([(x + p.AI, z + p.ZP) for x, z in q]).buffer(0).intersection(rk).area > 1e-5
    ang = []
    for sgn in (1, -1):
        a, b = 0.0, 2.0
        for _ in range(30):
            m = (a + b) / 2
            a, b = (a, m) if hit(sgn * m) else (m, b)
        ang.append(a)
    return rad(sum(ang)) * p.RP


# ---- option: link bars instead of gear teeth -----------------------------
BAR = dict(r=25.0, L=20.0, eye=10.4, y0=8.0, y1=13.0)     # lever length, bar length, eye radius, bar depth range |y|


def bars(th, b=BAR):
    """lever pin E and carriage pin F of the right finger"""
    E = (p.AI - b['r'] * math.cos(rad(th - p.TH_M)), p.ZP + b['r'] * math.sin(rad(th - p.TH_M)))
    xE = [p.AI - b['r'], p.AI - b['r'] * math.cos(rad(p.TH_O - p.TH_M))]
    xF = sum(xE) / 2
    F = (xF, E[1] + math.sqrt(b['L'] ** 2 - (E[0] - xF) ** 2))
    return E, F


def bar_ratio(th):
    """carriage travel per radian of link angle"""
    d = 1e-3
    return (bars(th + d)[1][1] - bars(th - d)[1][1]) / rad(2 * d)


def bar_clearance(b=BAR):
    """smallest gaps of the bars to everything near them inside |y| 8 to 13, over the stroke"""
    y = b['y0']
    half = lambda r: math.sqrt(max(r * r - y * y, 0.0))        # half width of a round part at the inner face of the bar
    res = {}
    for th in np.linspace(p.TH_C, p.TH_O, 61):
        E, F = bars(th, b)
        bar = unary_union([Point(E).buffer(b['eye'], 64), Point(F).buffer(b['eye'], 64), LineString([E, F]).buffer(b['eye'] - 1.5)])
        A, B, C, D = p.pins(th)
        driver = unary_union([LineString([A, C]).buffer(p.BEAM), Point(A).buffer(p.EYE, 64)])
        things = {
            'coupler': box(-half(p.COUPLER['D'] / 2), p.Z_COUP0, half(p.COUPLER['D'] / 2), p.Z_COUP1),
            'motor plate': box(-41, p.Z_MOTOR_FACE, 41, p.Z_MPLATE_TOP),
            'release wheel': box(-half(p.WHEEL_D / 2), p.Z_WHEEL0, half(p.WHEEL_D / 2), p.Z_WHEEL1),
            'own link': driver,
            'other bar': Polygon([(-x, z) for x, z in bar.exterior.coords]),
        }
        for k, v in things.items():
            d = bar.distance(v)
            if k not in res or d < res[k]:
                res[k] = round(float(d), 2)
    return res


# ---- totals --------------------------------------------------------------
def spread(parts, n=200000, seed=1):
    """parts = [(range, gain)]. Triangular spread, returns the 5, 50 and 95 % points of the sum"""
    g = np.random.default_rng(seed)
    t = np.zeros(n)
    for (lo, ty, hi), k in parts:
        t += k * g.triangular(lo, ty, hi, n)
    return [round(float(v), 2) for v in np.percentile(t, (5, 50, 95))]


def table(th):
    g = gains(th)
    J = [g[k] for k in ('eA', 'eB', 'eC', 'eD')]
    kb = p.RP / bar_ratio(th)                     # play along the carriage counts a little more with the bars
    typ = lambda k: SRC[k][1]
    rows = {
        'gear teeth': SRC['mesh'][1] * g['drive'],
        'screw nut': typ('nut') * g['drive'],
        'screw bearing (one 608)': typ('brg608') * g['drive'],
        'link bearings (625)': typ('brg625') * sum(J),
        'pivot bolts not clamped solid': typ('pivot') * sum(J),
    }
    bar_extra = 2 * typ('brg625') * g['drive'] * kb
    base = [(SRC['nut'], g['drive']), (SRC['brg608'], g['drive'])]
    link = [(SRC['brg625'], j) for j in J]
    piv = [(SRC['pivot'], j) for j in J]
    mesh = [(SRC['mesh'], g['drive'])]
    barj = [(SRC['brg625'], g['drive'] * kb)] * 2
    base_b = [(r, k * kb) for r, k in base]
    return dict(gain={k: round(v, 3) for k, v in g.items()}, typical={k: round(v, 3) for k, v in rows.items()}, bar_joints=round(bar_extra, 3),
                now=spread(mesh + base + link + piv), now_clamped=spread(mesh + base + link),
                bars=spread(base_b + link + barj), bars_sprung=spread(link + barj))


if __name__ == '__main__':
    out = dict(assumed_play_mm=SRC, tip_height_above_pins=TIP)
    print('608 axial play from 2, 7, 13 um radial:', [round(axial_play(v), 3) for v in (0.002, 0.007, 0.013)])
    m = [round(mesh_play(t), 3) for t in np.linspace(p.TH_C + 0.5, p.TH_O - 0.5, 9)]
    print('gear play measured on the drawn teeth, 9 poses:', m)
    out['mesh_play_measured'] = m
    for n, th in (('closed', p.TH_C), ('half open', p.theta(70)), ('open', p.TH_O)):
        t = table(th)
        out[n] = t
        print(f'\n{n} (opening {p.opening(th):.0f} mm)')
        for k, v in t.items():
            print('  ', k, v)
    # coupler twist, already seen by the encoder, shown at the finger anyway
    g = gains(p.TH_C)['drive']
    for tw, why in ((2.27 * 0.25, '0.25 N m, 2.27 deg per N m (Ruland PCMR19-5-4-A)'), (10.0, 'a very soft coupler')):
        print(f'\ncoupler twist {tw:.2f} deg ({why}): rack {tw / 360 * 2:.4f} mm, finger {tw / 360 * 2 * g:.3f} mm')
    print('\nlink bar option')
    zs = [bars(t)[1][1] for t in (p.TH_C, p.TH_O)]
    print('  carriage pin z', [round(z, 1) for z in zs], 'travel', round(zs[1] - zs[0], 2), 'gear travel', round(p.TRAVEL, 2))
    print('  gaps', bar_clearance())
    f0 = 0.9 * 253
    for n, th in (('closed', p.TH_C), ('half open', p.theta(70)), ('open', p.TH_O)):
        a = f0 * p.RP / (2 * p.R * math.cos(rad(th)))
        b = f0 * bar_ratio(th) / (2 * p.R * math.cos(rad(th)))
        print(f'  pad force {n:10s} gears {a:5.1f} N   bars {b:5.1f} N')
    # strength: tooth against bar, per finger, at 253 and 354 N screw thrust
    for T in (253.0, 354.0):
        Ft = T / 2
        lewis = Ft / (p.W * p.M * 0.346)          # Lewis form factor for 26 teeth, load at the tip
        bar_area = 2 * 2 * (BAR['eye'] - 8.05) * 5.0   # two bars, two walls beside the 16.1 pocket, 5 thick
        lever = Ft * BAR['r'] / (15.0 * 14.0 ** 2 / 6)  # lever root 15 wide (between the bars), 14 high
        print(f'  thrust {T:.0f} N: tooth root {lewis:.1f} MPa (even contact), {2 * lewis:.1f} MPa (half the width); bar eye {Ft / bar_area:.1f} MPa; lever root {lever:.1f} MPa')
    out['bar_gaps'] = bar_clearance()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backlash.json'), 'w') as f:
        json.dump(out, f, indent=1)
