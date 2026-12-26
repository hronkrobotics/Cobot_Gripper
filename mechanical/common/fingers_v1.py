"""OLDER VERSION 1, kept only for comparison runs. The final fingers are in fingers.py.

Fingers for both grippers. Designed, not built. Text version: FINGERS.md

    from fingers import finger_parts
    PARTS, CH, FITS = finger_parts('hard', 62)            'hard' 62 or 80, 'soft' 62
Groups: 'finR' and 'finL'. The frame of a group is the finger seat: origin on the seat plane, x = 0 pad plane when closed, axes like the world.
So a gripper gives groups(o) = {'finR': at(+o/2, 0, seat height), 'finL': at(-o/2, 0, seat height), ...}. 'body' stays empty here.

Part frame = RIGHT finger: x = distance behind the pad plane, z = height above the seat, y = width. The left finger is the same part turned 180 degrees about z.
Print directions (no supports):
    Hard Finger, Finger Shell    lying on the side, y = -13.5 on the bed. PET-CF, solid
    TPU Pad                      grip face (x = 0) on the bed. TPU 95A, solid
    Soft Finger                  lying on the side, y = -13.5 on the bed. PEBA 90A, solid, walls are whole lines of 0.42 mm
    Sensor Cap                   flat face (y = +13.5) on the bed. TPU 95A
Run  python fingers.py  for the bending calculation of the hard fingers.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in (HERE, os.path.join(os.path.dirname(HERE), 'cadkit')):
    if _d not in sys.path:
        sys.path.append(_d)
import core_dims as D                                     # noqa: E402
from frames import I, ZM, at, frame, mul                  # noqa: E402

W = 27.0
Y = W / 2
SX = D.SEAT_M5_X
FOOT_X, FOOT_T = D.SEAT_X[1], 8.5             # foot length, height under the washer
KEY_X, KEY_W, KEY_H = D.SEAT_KEY_X, 5.9, 1.9  # cross key: 0.15 play in the 6.05 slot, 0.3 above its floor
HEAD = 10.8                                   # channel for washer, screw head and key
FLIP = ((0.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0))

# ---------------------------------------------------------------- hard finger
PAD_T = 3.0
DOVE = dict(w=6.0, d=2.0, end=3.5)            # dovetail: half width at the face, depth, closed end below the tip
# back of the blade (x, z, radius). It ends 8 mm behind the pad plane at the tip
BACK = {62: [(28.0, 9.0, 6.0), (20.5, 27.0, 40.0), (12.6, 45.0, 60.0)],
        80: [(30.0, 9.0, 6.0), (24.5, 30.0, 60.0), (14.6, 60.0, 80.0)]}
TIP_X = 8.0


def _fx():
    import fx
    return fx


def _hard(L):
    fx = _fx()
    p = fx.Part(f'Hard Finger {L}')
    k = KEY_X
    pts = [(PAD_T, 0), (k - KEY_W / 2, 0), (k - KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, 0), (FOOT_X, 0, 1.0), (FOOT_X, FOOT_T, 3.0)]
    pts += BACK[L] + [(TIP_X, L, 2.0), (PAD_T, L)]
    p.ext('xz', fx.rounded(pts), -Y, Y, fx.NEW, name='Finger')
    for y, n in ((-Y, 'bed side'), (Y, 'top side')):
        p.chamfer(p.edges(lambda e, b, y=y: abs(b[1] - y) < 1e-3 and abs(b[4] - y) < 1e-3 and b[5] > 1.1), 0.8, 'Edges ' + n)
    p.cut('xy', fx.circle(SX, 0, 2.75), -1, FOOT_T + 1, name='M5 hole')
    p.cut('xy', fx.octagon(SX, 0, HEAD), FOOT_T, L + 1, name='Channel for washer, head and key')
    w, d = DOVE['w'], DOVE['d']
    p.cut('xy', fx.rounded([(PAD_T - 1, -w + 1), (PAD_T + d, -w - d), (PAD_T + d, w + d), (PAD_T - 1, w - 1)]), -3, L - DOVE['end'], name='Dovetail slot for the pad')
    p.cut('yz', fx.slot(-6, 4.2, 6, 4.2, 3.0), FOOT_X - 0.8, FOOT_X + 1, name='Thumb grip')
    return p.done()


def hard_finger_62():
    return _hard(62)


def hard_finger_80():
    return _hard(80)


def _pad(L):
    fx = _fx()
    p = fx.Part(f'TPU Pad {L}')
    p.ext('yz', fx.rounded([(-Y, 0.4, 1.0), (Y, 0.4, 1.0), (Y, L, 2.5), (-Y, L, 2.5)]), 0, PAD_T, fx.NEW, name='Pad')
    w, d, c = DOVE['w'], DOVE['d'], 0.15
    p.ext('xy', fx.rounded([(PAD_T - 0.5, -w + 0.5 + c), (PAD_T + d - c, -w - d + 2 * c), (PAD_T + d - c, w + d - 2 * c), (PAD_T - 0.5, w - 0.5 - c)]),
          0.4, L - DOVE['end'] - 0.4, fx.JOIN, name='Dovetail rib')
    n = int((L - 16) // 5)
    g = lambda z: fx.rounded([(-1, z - 1.3), (0.8, z - 0.4), (0.8, z + 0.4), (-1, z + 1.3)])
    p.cut('xz', [g(6.0 + 5.0 * k) for k in range(n + 1)], -Y - 1, Y + 1, name='Grip grooves')
    p.cut('xy', fx.rounded([(-1, -2.6), (1.2, -0.4), (1.2, 0.4), (-1, 2.6)]), -1, L - 8.0, name='V groove for upright round parts')
    p.chamfer(p.edges(lambda e, b: abs(b[2] - L) < 0.01 and abs(b[5] - L) < 0.01 and b[3] < 0.01), 0.5, 'Tip edge', must=False)
    return p.done()


def tpu_pad_62():
    return _pad(62)


def tpu_pad_80():
    return _pad(80)


# ---------------------------------------------------------------- soft finger, a fin-ray body in a hard shell
# chosen with the beam model of dev/simulation/finray (300 designs, 62 mm tall, see FINGERS.md)
S = dict(L=62.0, tf=1.68, tb=2.94, tr=1.26, ang=30.0, wb=26.5, wt=8.0, scoop=3.0, zk=28.0, zc=24.0, z1=34.0, ht=4.0, z0=13.0)
TOE = dict(x0=2.6, stem=9.2, z=4.0)           # the shell reaches over the soft toe
PLAY = 0.2
BUMP = dict(z0=10.0, z1=12.0, d=1.5)          # ridge on the shell that keeps the back wall down
SHELL = dict(x=26.6, top=42.0, wall=2.5)
KEY_HOLE = 6.0                                # hole for a straight 4 mm key through rib and back wall
POCKET = dict(z0=13.0, z1=38.5, y0=-11.0)     # room for a 20 x 25 mm sensor board, 4.4 deep
MAG = dict(z=33.0, d=3.1, t=2.1, deep=3.3)    # pocket for a 3 x 2 mm magnet on each side of the back wall


def soft_lines():
    """inside lines of the soft finger: functions for the front face, the back face and the two ribs, all in (x, z)"""
    ze = S['L'] - S['ht']
    c, h = ze - S['zc'], S['scoop']
    R = (c * c / 4 + h * h) / (2 * h)
    xc, zc = h - R, S['zc'] + c / 2

    def front(z, off=0.0):
        if z <= S['zc'] or z >= ze:
            return off
        return xc + math.sqrt((R + off) ** 2 - (z - zc) ** 2)
    lean = math.atan2(S['wb'] - S['wt'], S['L'] - S['zk'])

    def back(z, off=0.0):
        x = S['wb'] - off
        return x if z <= S['zk'] else min(x, S['wb'] - (z - S['zk']) * math.tan(lean) - off / math.cos(lean))
    t = math.tan(math.radians(S['ang']))
    first = S['z1'] + S['tr'] / 2 / math.cos(math.radians(S['ang'])) - 4.0 * t
    pitch = (ze - first) / 2
    return front, back, lean, ze, [(first + i * pitch, t) for i in range(2)]


def _cross(line, wall, off):
    """x, z where the line z = a + t x meets a wall"""
    a, t = line
    lo, hi = -3.0, 40.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if wall(a + m * t, off) > m else (lo, m)
    return lo, a + lo * t


def soft_finger_62():
    fx = _fx()
    front, back, lean, ze, ribs = soft_lines()
    L, wb, z0 = S['L'], S['wb'], S['z0']
    p = fx.Part('Soft Finger 62')
    toe, b = TOE['z'] + 0.1, BUMP
    out = fx.rounded([(0, 0, 0.8), (0, S['zc']), (0, ze), (0, L, 1.6), (S['wt'], L, 2.0), (wb, S['zk'], 3.0), (wb, b['z1'] + 0.1), (wb - b['d'] - PLAY, b['z1'] + 0.1),
                      (wb - b['d'] - PLAY, b['z0'] - 0.1), (wb, b['z0'] - 0.1), (wb, FOOT_T, 1.2), (TOE['x0'] - PLAY, FOOT_T, 0.6), (TOE['x0'] - PLAY, toe, 0.6),
                      (TOE['stem'] - PLAY, toe, 1.2), (TOE['stem'] - PLAY, 0, 0.8)])
    for i, g in enumerate(out):                                # the hollow of the front face is an arc
        if g[0] == 'L' and abs(g[1][0]) < 1e-6 and abs(g[1][1] - ze) < 1e-6:
            out[i] = ('A', (S['scoop'], (S['zc'] + ze) / 2), g[1])
    # three cells between the walls and the ribs
    half = S['tr'] / 2 / math.cos(math.radians(S['ang']))
    cells = []
    for i in range(3):
        lo = [(S['tf'], z0, 2.0), (wb - S['tb'], z0, 2.0)] if i == 0 else None
        if lo is None:
            q = (ribs[i - 1][0] + half, ribs[i - 1][1])
            a, c = _cross(q, front, S['tf']), _cross(q, back, S['tb'])
            lo = [a + (1.0,), c + (1.0,)]
        if i < 2:
            q = (ribs[i][0] - half, ribs[i][1])
            a, c = _cross(q, front, S['tf']), _cross(q, back, S['tb'])
        else:
            a, c = (front(ze - 1e-6, S['tf']), ze), (back(ze, S['tb']), ze)
        up = [c + (1.0,), a + (1.0,)]
        knee = [(wb - S['tb'], S['zk'] + (S['tb'] / math.cos(lean) - S['tb']) / -math.tan(lean), 2.0)] if i == 0 else []
        z_lo, z_hi = lo[0][1], a[1]
        n = max(2, int((z_hi - z_lo) / 3.5))
        side = [z_hi + (z_lo - z_hi) * k / n for k in range(1, n)]
        side = [z for z in side if z_hi - z > 2.0 and z - z_lo > 2.0 and z > S['zc'] + 1.5]
        cells.append(fx.rounded(lo + knee + up + [(front(z, S['tf']), z) for z in side] + ([(S['tf'], S['zc'])] if i == 0 else [])))
    p.ext('xz', out, -Y, Y, fx.NEW, holes=cells, name='Finger')
    # magnet pockets: a small boss on the back wall at both sides, slot 3 x 2 mm open to the side
    xm = back(MAG['z'])
    turn = math.degrees(lean)
    boss = fx.move(fx.rect(-4.4, -2.6, -0.4, 2.6, 0.8), xm, MAG['z'], turn)
    slot = fx.move(fx.rect(-3.1, -MAG['d'] / 2, -3.1 + MAG['t'], MAG['d'] / 2, 0.2), xm, MAG['z'], turn)
    for s, n in ((1, 'top side'), (-1, 'bed side')):
        p.ext('xz', boss, s * Y, s * (Y - MAG['deep'] - 0.8), fx.JOIN, name='Magnet boss, ' + n)
        p.cut('xz', slot, s * (Y + 1), s * (Y - MAG['deep']), name='Magnet pocket 3 x 2, ' + n)
    p.cut('xy', fx.circle(SX, 0, HEAD / 2), FOOT_T - 1, z0 + 1, name='Room for washer and head')
    p.cut('xy', fx.circle(SX, 0, KEY_HOLE / 2), z0 + 15, L + 1, name='Hole for the 4 mm key')
    return p.done()


def finger_shell():
    fx = _fx()
    p = fx.Part('Finger Shell')
    s, b, t, k = SHELL, BUMP, TOE, KEY_X
    pts = [(t['stem'], 0), (k - KEY_W / 2, 0), (k - KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, 0), (FOOT_X, 0, 1.0),
           (FOOT_X, 26.0, 30.0), (33.0, s['top'], 3.0), (s['x'] + 1.2, s['top'], 1.6), (s['x'], s['top'] - 12.0), (s['x'], b['z1']), (s['x'] - b['d'], b['z1'] - 0.3),
           (s['x'] - b['d'], b['z0'] + 0.3), (s['x'], b['z0']), (s['x'], FOOT_T, 1.0), (t['x0'], FOOT_T, 0.8), (t['x0'], t['z'], 0.8), (t['stem'], t['z'], 1.0)]
    p.ext('xz', fx.rounded(pts), -Y, Y, fx.NEW, name='Shell')
    for y, n in ((-Y, 'bed side'), (Y, 'top side')):               # outside edges only
        p.chamfer(p.edges(lambda e, b, y=y: abs(b[1] - y) < 1e-3 and abs(b[4] - y) < 1e-3 and b[5] > 1.1 and b[3] > s['x'] + 0.1), 0.6, 'Edges ' + n)
    p.cut('xy', fx.circle(SX, 0, 2.75), -1, FOOT_T + 1, name='M5 hole')
    q = POCKET
    x0 = s['x'] + s['wall']
    p.cut('xz', fx.rounded([(x0, q['z0'], 1.0), (x0 + 4.4, q['z0'], 1.0), (x0 + 4.4, 27.0, 20.0), (x0 + 3.0, q['z1'], 1.0), (x0, q['z1'], 1.0)]), q['y0'], Y + 1, name='Pocket for a sensor board')
    p.cut('xz', fx.rect(x0 + 3.4, q['z0'] + 1.0, FOOT_X + 1, q['z0'] + 4.0, 0.4), 7.4, 10.6, name='Wire hole')
    p.cut('xy', fx.rect(FOOT_X - 1.4, 7.4, FOOT_X + 1, 10.6, 0.5), -1, q['z0'] + 3.0, name='Wire groove down the back')
    return p.done()


def sensor_cap():
    """TPU plug that closes the pocket, flush with the side of the shell"""
    fx = _fx()
    p = fx.Part('Sensor Cap')
    q, x0, c = POCKET, SHELL['x'] + SHELL['wall'], 0.02
    ring = lambda g: fx.rounded([(x0 + g, q['z0'] + g, max(0.3, 1.0 - g)), (x0 + 4.4 - g, q['z0'] + g, max(0.3, 1.0 - g)), (x0 + 4.4 - g, 27.0, 18.0), (x0 + 3.0 - g, q['z1'] - g, max(0.3, 1.0 - g)), (x0 + g, q['z1'] - g, max(0.3, 1.0 - g))])
    p.ext('xz', ring(c), Y - 3.0, Y, fx.NEW, name='Plug')
    p.cut('xz', ring(1.1), Y - 4.0, Y - 1.2, name='Hollow, so it can give')
    return p.done()


# ---------------------------------------------------------------- table
SETS = {('hard', 62): [('Hard Finger 62', 'fingers.hard_finger_62', 'petcf'), ('TPU Pad 62', 'fingers.tpu_pad_62', 'tpu')],
        ('hard', 80): [('Hard Finger 80', 'fingers.hard_finger_80', 'petcf'), ('TPU Pad 80', 'fingers.tpu_pad_80', 'tpu')],
        ('soft', 62): [('Soft Finger 62', 'fingers.soft_finger_62', 'peba'), ('Finger Shell', 'fingers.finger_shell', 'petcf'), ('Sensor Cap', 'fingers.sensor_cap', 'tpu')]}


def finger_parts(kind='hard', length=62, step=20):
    """(PARTS, CH, FITS) of one pair of fingers with their screws. step = first assembly step number"""
    if kind in ('compliant', 'finray'):
        kind = 'soft'
    own = SETS.get((kind, int(length)))
    if own is None:
        raise ValueError(f'no finger {kind} {length}, there are {sorted(SETS)}')
    PARTS = {n: dict(make=m, kind='printed', mat=q) for n, m, q in own}
    PARTS['m5x16_cap'] = dict(step='m5x16_cap.step', kind='bought', mat='steel', bom='m5x16_cap')
    PARTS['m5_washer'] = dict(step='m5_washer.step', kind='bought', mat='steel', bom='m5_washer')
    CH = []
    for g, f in (('finR', I), ('finL', FLIP)):
        CH += [(g, n, f, step) for n, _, _ in own]
        CH += [(g, 'm5_washer', mul(f, at(SX, 0, FOOT_T)), step + 1), (g, 'm5x16_cap', mul(f, frame((SX, 0, FOOT_T + 1.0), ZM)), step + 1)]
    FITS = [('m5_washer', 'm5x16_cap', 'screw through its washer'), ('m5x16_cap', '*Seat*', 'M5 thread in the seat')]
    if kind == 'soft':
        FITS += [('Soft Finger 62', 'Finger Shell', 'toe is 0.1 mm taller than its slot, the screw clamps it'), ('Sensor Cap', 'Finger Shell', 'soft plug, press fit')]
    return PARTS, CH, FITS


# ---------------------------------------------------------------- calculation
def bend(L, F=100.0, below=5.0, E=3500.0, n=500):
    """beam theory with shear, foot held: movement at the load in mm, largest stress at front and back in MPa. The pad is not counted"""
    back = sorted([(z, x) for x, z, *_ in BACK[L]] + [(L, TIP_X)])

    def xb(z):
        if z <= back[0][0]:
            return back[0][1]
        for (z0, x0), (z1, x1) in zip(back[:-1], back[1:]):
            if z <= z1:
                return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
        return back[-1][1]
    d, dz, worst, za = 0.0, (L - below - FOOT_T) / n, [0, 0], L - below
    for i in range(n):
        z = FOOT_T + (i + 0.5) * dz
        m, x1 = 300, xb(z)
        dx = (x1 - PAD_T) / m
        A = Q = J = 0.0
        for k in range(m):
            x = PAD_T + (k + 0.5) * dx
            w = W - 1.6 * (k < 1)
            r = HEAD / 2
            if abs(x - SX) < r:
                w -= 2 * min(r, r * math.sqrt(2) - abs(x - SX))              # octagon
            if x - PAD_T < DOVE['d'] and z < L - DOVE['end']:
                w -= 2 * (DOVE['w'] + x - PAD_T)
            A += w * dx; Q += w * dx * x; J += w * dx * x * x
        c = Q / A
        Iy = J - A * c * c
        M = F * (za - z)
        d += (M * (za - z) / (E * Iy) + 1.2 * F / (E / 2.7 * A)) * dz
        worst = [max(worst[0], M * (c - PAD_T) / Iy), max(worst[1], M * (x1 - c) / Iy)]
    return round(d, 3), round(worst[0], 1), round(worst[1], 1)


if __name__ == '__main__':
    for L in (62, 80):
        for F in (50, 100):
            d, a, b = bend(L, F)
            print(f'Hard Finger {L}: {F} N, 5 mm below the tip: moves {d} mm, stress {a} MPa front, {b} MPa back (allowed 16 short, 10 held)')
