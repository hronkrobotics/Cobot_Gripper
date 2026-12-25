"""Design study of the hard finger (PET-CF blade with a gusset, 3 mm TPU pad in a dovetail slot).

  python doe_hard.py scan     beam theory over a full grid of profiles   -> results/hard_scan.csv

The chosen profile is checked with solid elements by check_parts.py hard.
Finger frame, mm: x behind the pad plane, z above the seat. Load: 50 N on the pad, 5 mm below the tip."""
import itertools
import os
import sys
import time
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(k, '1')
import numpy as np
import pandas as pd
from shapely.geometry import Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results')
W, L = 27.0, 62.0                       # width (Y), height above the seat
PAD = 3.0                               # pad thickness, the blade starts behind it
FOOT_T, FOOT_X = 8.5, 36.0              # foot height under the screw head, foot length
SCREW_X, BORE, HOLE = 13.86, 5.5, 10.8  # screw axis, screw hole, hole for washer, head and a straight 4 mm key
KEY = dict(x=30.0, w=5.9, h=1.9)        # cross key under the foot, it sits in the slot of the knuckle
DOVE = dict(face=6.0, d=2.0, top=58.5)  # pad slot along z: half width at the face, depth (45 deg sides), closed end
PAD_Z0, PLAY = 0.4, 0.15                # lower end of the pad, play of its rib in the slot
E, NU, RHO = 3500.0, 0.35, 1.31e-3      # PET-CF in the print plane, g/mm3
SHORT, HELD = 16.0, 10.0                # allowed stress in the print plane, MPa
LOAD, Z_LOAD = 50.0, L - 5.0
PICK = dict(t_tip=4.5, t_mid=6.5, hg=42.0, depth=16.0)
CAD0 = dict(pts=((7.5, 36.0), (14.0, 23.0), (34.0, 11.8), (62.0, 8.0)))    # first draft in the CAD model


def back(z, t_tip=0, t_mid=0, hg=0, depth=0, pts=None):
    """x of the back face: a straight gusset from the foot to height hg, then the tapered blade"""
    if pts:
        return np.interp(z, *zip(*pts))
    return PAD + np.interp(z, [FOOT_T, hg, L], [depth, t_mid, t_tip])


def cut(x, z):
    """width taken away in the middle of the finger by the screw hole and the pad slot"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    r = np.where(z > FOOT_T, HOLE, BORE) / 2
    hole = 2 * np.sqrt(np.maximum(r * r - (x - SCREW_X) ** 2, 0.0))
    t = x - PAD
    slot = np.where((t < DOVE['d']) & (z < DOVE['top']), 2 * (DOVE['face'] + np.maximum(t, 0)), 0.0)
    return np.maximum(hole, slot)


def sections(z, n=120, **p):
    """cuts at the heights z: x of the strips, their thickness and their solid width, back edge"""
    z = np.asarray(z, float)
    x1 = np.where(z < FOOT_T, FOOT_X, back(z, **p))
    u = (np.arange(n) + 0.5) / n
    x = PAD + (x1 - PAD)[:, None] * u
    return x, (x1 - PAD)[:, None] / n, W - cut(x, z[:, None]), x1


def beam(load=LOAD, z_load=Z_LOAD, E_=E, n=120, **p):
    """tip deflection (at the load), largest stress and where, by beam theory with shear. The foot is held"""
    z = np.linspace(FOOT_T + 1e-3, z_load, n)
    M = load * (z_load - z)
    x, dx, w, x1 = sections(z, **p)
    A = (w * dx).sum(1)
    c = (w * dx * x).sum(1) / A
    I = (w * dx * (x - c[:, None]) ** 2 + w * dx ** 3 / 12).sum(1)
    G = E_ / (2 * (1 + NU))
    d = np.trapezoid(M * (z_load - z) / (E_ * I) + 1.2 * load / (G * A), z)
    front, rear = M * (c - PAD) / I, M * (x1 - c) / I
    i, j = front.argmax(), rear.argmax()
    return dict(tip=d, front=front[i], z_front=z[i], rear=rear[j], z_rear=z[j])


def beam_side(load=20.0, **p):
    """sideways (y) deflection at the tip for a 20 N side push, with softer values across the layers"""
    z = np.linspace(FOOT_T + 1e-3, Z_LOAD, 60)
    x, dx, w, _ = sections(z, 80, **p)
    I, A = ((W ** 3 - (W - w) ** 3) / 12 * dx).sum(1), (w * dx).sum(1)
    return float(np.trapezoid(load * (Z_LOAD - z) ** 2 / (2000.0 * I) + 1.2 * load / (700.0 * A), z))


def volume(**p):
    """cm3 of the plastic part"""
    z = (np.arange(620) + 0.5) * L / 620
    x, dx, w, _ = sections(z, **p)
    return ((w * dx).sum() * L / 620 + KEY['w'] * KEY['h'] * W) / 1000


def outline(r=4.0, **p):
    """section of the finger with fillets and the cross key. The pad slot and the screw hole are cut later"""
    zs = np.array([q[0] for q in p['pts']]) if 'pts' in p else np.r_[FOOT_T, p['hg'], L]
    pts = [(PAD, 0), (PAD, L)] + [(float(back(z, **p)), z) for z in zs[::-1]] + [(FOOT_X, zs[0]), (FOOT_X, 0)]
    s = Polygon(pts).buffer(0)
    s = s.buffer(r, 24).buffer(-r, 24).intersection(box(PAD, 0, FOOT_X, L))          # round the inside corners
    tip = s.difference(s.buffer(-1.5, 16).buffer(1.5, 16)).intersection(box(0, L - 5, 60, L + 1))
    s = s.difference(tip)
    return s.union(box(KEY['x'] - KEY['w'] / 2, -KEY['h'], KEY['x'] + KEY['w'] / 2, 0.01)).buffer(0)


def slot_profile(play=0.0):
    """dovetail in the x-y plane: slot for play 0, rib of the pad for play > 0"""
    f, d = DOVE['face'], DOVE['d']
    return [(PAD, -(f - play)), (PAD + d - play, -(f + d - 2 * play)), (PAD + d - play, f + d - 2 * play), (PAD, f - play)]


def pad_outline():
    """TPU pad seen from the side: plate and the rib in its slot"""
    return box(0, PAD_Z0, PAD, L).union(box(PAD - 1e-6, PAD_Z0, PAD + DOVE['d'] - PLAY, DOVE['top'] - 0.4))


def hole_top(**p):
    """height where the head and key hole leaves the sloping back"""
    z = np.linspace(FOOT_T, L, 2000)
    i = np.flatnonzero(back(z, **p) > SCREW_X - HOLE / 2)
    return z[i[-1]] if len(i) else FOOT_T


def row(**p):
    b = beam(**p)
    return dict(tip_mm=b['tip'], tip_held_mm=2 * b['tip'], front_MPa=b['front'], z_front=b['z_front'], rear_MPa=b['rear'],
                z_rear=b['z_rear'], stress_MPa=max(b['front'], b['rear']), side_mm=beam_side(**p), mass_g=volume(**p) * RHO * 1000)


def scan():
    rows = [dict(t_tip=np.nan, t_mid=np.nan, hg=np.nan, depth=np.nan, **row(**CAD0))]           # first line: draft in the CAD model
    for t_tip, t_mid, hg, depth in itertools.product(np.arange(4.0, 7.01, 0.5), np.arange(5, 13.1, 0.5), np.arange(18, 47, 4.0), np.arange(12, 29, 4.0)):
        if depth < t_mid or t_mid < t_tip:
            continue
        p = dict(t_tip=t_tip, t_mid=t_mid, hg=hg, depth=depth)
        rows.append(dict(p, **row(**p)))
    d = pd.DataFrame(rows)
    d.round(4).to_csv(os.path.join(OUT, 'hard_scan.csv'), index=False)
    return d


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    t = time.time()
    if (sys.argv[1] if len(sys.argv) > 1 else 'scan') == 'scan':
        d = scan()
        print(len(d), 'profiles, %.0f s' % (time.time() - t))
