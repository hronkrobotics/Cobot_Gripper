"""Fingers for both grippers. Designed, not built. Text version: FINGERS.md

    from fingers import finger_parts
    PARTS, CH, FITS = finger_parts('hard', 62)            'hard' 62 or 80, 'soft' 62
Groups: 'finR' and 'finL'. The frame of a group is the finger seat: origin on the seat plane, x = 0 pad plane when closed, axes like the world.
So a gripper gives groups(o) = {'finR': at(+o/2, 0, seat height), 'finL': at(-o/2, 0, seat height), ...}. 'body' stays empty here.

Part frame = RIGHT finger: x = distance behind the pad plane, z = height above the seat, y = width. The left finger is the same part turned 180 degrees about z.
Print directions (no supports, checked with cadkit/printing.py):
    Hard Finger, Finger Shell    lying on the side, y = -13.5 on the bed. PET-CF, solid
    TPU Pad                      grip face (x = 0) on the bed. TPU 95A, solid
    Soft Finger                  lying on the side, y = -13.5 on the bed. PEBA 90A, solid, walls are whole lines of 0.42 mm
Strength: dev/simulation/finray/hard_final.py (hard finger, shell, screw) and compare_final.py (soft finger).
Screw: 0.55 N m, more is too much for the plastic under the washer. In the soft finger it goes in from the side (y), the key from the tip.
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
PAD_T = 2.0                                   # pad thickness. With the body the tip is TIP_X thick
TIP_X = 7.0
NOSE = (4.0, 2.5)                             # corners cut off at the tip: along y, along z
# back of the blade (x, z, radius): one line from the foot to the slim blade, without a step that could hang on a bin wall. Slimmer than this goes under safety factor 2 at 100 N
BACK = {62: [(23.0, 28.0, 10.0), (9.1, 43.5, 12.0), (8.2, 53.0, 30.0)],
        80: [(25.5, 38.0, 14.0), (9.1, 61.5, 12.0), (8.2, 71.0, 30.0)]}
# the pad hangs in dovetail grooves that run across the finger (along y). It slides in from the open side, y = +13.5
GROOVE = dict(w=3.0, d=1.3, r=0.4, floor=-11.0, play=0.12, z={62: (14.5, 56.0), 80: (14.5, 74.0)})   # the upper one sits where the bending is small
CLICK = dict(r=1.5, h=0.45)                   # bump on the pad, dimple in the finger, so the pad cannot slide out


def _fx():
    import fx
    return fx


def _groove(z, off=0.0):
    """dovetail in the x-z plane, 45 degree sides. off = smaller by this much all round"""
    w, d = GROOVE['w'] / 2, GROOVE['d'] - off
    s = off * math.sqrt(2)                                            # sideways shift that gives a gap of off on a 45 degree side
    return [(PAD_T - 0.6, z - w + 0.6 + s), (PAD_T + d, z - w - d + s, GROOVE['r']), (PAD_T + d, z + w + d - s, GROOVE['r']), (PAD_T - 0.6, z + w - 0.6 - s)]


def _nose(fx, L):
    """the two corners at the fingertip, plane yz"""
    a, b = NOSE
    return [fx.rounded([(s * (Y - a), L), (s * (Y - a), L + 1), (s * (Y + 1), L + 1), (s * (Y + 1), L - b), (s * Y, L - b)]) for s in (1, -1)]


def _channel(fx, r=HEAD / 2 - 0.1):
    """room for washer, head and key. Eight sides, so the roof prints with a bridge of a few mm when the finger lies on its side. The corners toward the
    pad are rounder: where the channel leaves the back they carry the highest stress"""
    k = r * math.tan(math.pi / 8)
    return fx.rounded([(SX + r, -k, 2.0), (SX + r, k, 2.0), (SX + k, r, 2.0), (SX - k, r, 4.0), (SX - r, k, 2.0), (SX - r, -k, 2.0), (SX - k, -r, 4.0), (SX + k, -r, 2.0)])


def _hard(L):
    fx = _fx()
    p = fx.Part(f'Hard Finger {L}')
    k = KEY_X
    pts = [(PAD_T, 0, 0.6), (k - KEY_W / 2, 0), (k - KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, 0), (FOOT_X, 0, 1.0), (FOOT_X, 10.0, 4.0)]
    pts += BACK[L] + [(TIP_X, L, 1.6), (PAD_T, L)]
    p.ext('xz', fx.rounded(pts), -Y, Y, fx.NEW, name='Finger')
    p.cut('yz', _nose(fx, L), 0, 40, name='Slim corners at the tip')
    for y, n in ((-Y, 'bed side'), (Y, 'top side')):
        p.chamfer(p.edges(lambda e, b, y=y: abs(b[1] - y) < 1e-3 and abs(b[4] - y) < 1e-3 and b[0] > PAD_T + 0.5 and b[5] > 1.1), 0.8, 'Edges ' + n)
    p.cut('xy', fx.circle(SX, 0, 2.75), -1, FOOT_T + 1, name='M5 hole')
    p.cut('xy', _channel(fx), FOOT_T, L + 1, name='Channel for washer, head and key')
    g = GROOVE
    p.cut('xz', [fx.rounded(_groove(z)) for z in g['z'][L]], g['floor'], Y + 1, name='Grooves for the pad')
    p.cut('yz', [fx.circle(0, z, CLICK['r'] + 0.2) for z in g['z'][L]], PAD_T + g['d'] - 0.5, PAD_T + g['d'] + CLICK['h'], name='Dimples, the pad clicks in')
    return p.done()


def hard_finger_62():
    return _hard(62)


def hard_finger_80():
    return _hard(80)


def _pad(L):
    fx = _fx()
    p = fx.Part(f'TPU Pad {L}')
    a, b = NOSE
    p.ext('yz', fx.rounded([(-Y, 0.4, 1.0), (Y, 0.4, 1.0), (Y, L - b, 1.0), (Y - a, L, 1.0), (-Y + a, L, 1.0), (-Y, L - b, 1.0)]), 0, PAD_T, fx.NEW, name='Pad')
    g = GROOVE
    p.ext('xz', [fx.rounded(_groove(z, g['play'])) for z in g['z'][L]], g['floor'] + 0.3, Y - 1.0, fx.JOIN, name='Dovetail ribs')          # end 1 mm inside the finger, so no orange squares show on its side
    p.ext('yz', [fx.circle(0, z, CLICK['r']) for z in g['z'][L]], PAD_T + 0.5, PAD_T + g['d'] + CLICK['h'] - 0.05, fx.JOIN, name='Click bumps')
    n = int((L - 14) // 4)
    q = lambda z: fx.rounded([(-1, z - 1.2), (0.7, z - 0.35), (0.7, z + 0.35), (-1, z + 1.2)])
    p.cut('xz', [q(5.0 + 4.0 * k) for k in range(n + 1)], -Y - 1, Y + 1, name='Grip grooves')
    p.cut('xy', fx.rounded([(-1, -2.4), (1.1, -0.3), (1.1, 0.3), (-1, 2.4)]), -1, L - 8.0, name='V groove for upright round parts')
    return p.done()


def tpu_pad_62():
    return _pad(62)


def tpu_pad_80():
    return _pad(80)


# ---------------------------------------------------------------- soft finger: PEBA body with three fins, hard shell behind and under it
# from dev/simulation/finray/compare_final.py, candidate "C62 fins, key hole". Same names: tf tb tr = front wall, back wall, fins (whole lines of 0.42 mm)
S = dict(L=62.0, tf=2.52, tb=2.52, tr=1.26, n=3, ang=20.0, wb=26.5, wt=8.0, lean=6.0, zk=32.0, zc=21.0, z1=38.0, ht=4.0, z0=13.0)
HEEL = 0.6                                    # the foot starts this far behind the pad plane, so the two tips meet first. Bars over about 60 mm rest on it
TOE = dict(x0=3.2, stem=9.2, z=4.0)           # the shell reaches over the soft toe
PLAY = 0.2
BUMP = dict(z0=10.0, z1=12.0, d=1.5)          # ridge on the shell that keeps the back wall down
SHELL = dict(x=26.6, top=34.0, back=31.4)     # front face, height, rear face at the top
KEY_HOLE = 6.0                                # hole for a straight 4 mm key through the fins and the back wall


def soft_lines():
    """lines of the soft finger: front face and back face as functions x(z, distance behind the face), lean of the back, top of the last cell, fins (a, t): z = a + t x"""
    ze = S['L'] - S['ht']
    c, h = ze - S['zc'], S['lean']
    R = (c * c + h * h) / (2 * h)

    def front(z, off=0.0):
        if z >= ze:
            return off
        return h + off if z <= S['zc'] else h - R + math.sqrt((R + off) ** 2 - (z - S['zc']) ** 2)
    lean = math.atan2(S['wb'] - S['wt'], S['L'] - S['zk'])

    def back(z, off=0.0):
        x = S['wb'] - off
        return x if z <= S['zk'] else min(x, S['wb'] - (z - S['zk']) * math.tan(lean) - off / math.cos(lean))
    t = math.tan(math.radians(S['ang']))
    first = S['z1'] + S['tr'] / 2 / math.cos(math.radians(S['ang'])) - 4.0 * t
    pitch = (ze - first) / S['n']
    return front, back, lean, ze, [(first + i * pitch, t) for i in range(S['n'])]


def _cross(line, wall, off):
    """x, z where the line z = a + t x meets a wall"""
    a, t = line
    lo, hi = -3.0, 40.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if wall(a + m * t, off) > m else (lo, m)
    return lo, a + lo * t


def _bow(loop, z_lo, z_hi, wall):
    """turns the straight side of a loop that runs along the front wall between two heights into an arc"""
    for i in range(1, len(loop)):
        g, a = loop[i], loop[i - 1][-1]
        if g[0] != 'L':
            continue
        lo, hi = sorted((a[1], g[1][1]))
        m = (lo + hi) / 2
        if hi - lo > 2.0 and lo >= z_lo - 0.01 and hi <= z_hi + 0.01 and max(abs(q[0] - wall(q[1])) for q in (a, g[1])) < 0.4:
            loop[i] = ('A', (wall(m), m), g[1])
            return loop
    raise ValueError('no side along the front wall found')


def soft_finger_62():
    fx = _fx()
    front, back, lean, ze, ribs = soft_lines()
    L, wb, z0, tf, tb, zc = S['L'], S['wb'], S['z0'], S['tf'], S['tb'], S['zc']
    p = fx.Part('Soft Finger 62')
    toe, b, h = TOE['z'] + 0.1, BUMP, S['lean']
    out = fx.rounded([(HEEL, 0, 0.8), (HEEL, 8.0, 3.0), (h, 8.0 + (h - HEEL) * 1.2, 3.0), (h, zc), (0, ze), (0, L, 1.6), (S['wt'], L, 2.0), (wb, S['zk'], 3.0), (wb, b['z1'] + 0.1), (wb - b['d'] - PLAY, b['z1'] + 0.1),
                      (wb - b['d'] - PLAY, b['z0'] - 0.1), (wb, b['z0'] - 0.1), (wb, FOOT_T, 1.2), (TOE['x0'] - PLAY, FOOT_T, 0.6), (TOE['x0'] - PLAY, toe, 0.6),
                      (TOE['stem'] - PLAY, toe, 1.2), (TOE['stem'] - PLAY, 0, 0.8)])
    _bow(out, zc, ze, front)
    # cells between the walls and the fins
    half, xb, cells = S['tr'] / 2 / math.cos(math.radians(S['ang'])), wb - tb, []
    for i in range(S['n'] + 1):
        if i == 0:
            low = [(h + tf, zc), (h + tf, z0, 2.0), (xb, z0, 2.0), (xb, S['zk'] + (tb / math.cos(lean) - tb) / -math.tan(lean), 2.0)]
        else:
            q = (ribs[i - 1][0] + half, ribs[i - 1][1])
            low = [_cross(q, front, tf) + (1.0,), _cross(q, back, tb) + (1.0,)]
        if i < S['n']:
            q = (ribs[i][0] - half, ribs[i][1])
            up = [_cross(q, back, tb) + (1.0,), _cross(q, front, tf) + (1.0,)]
        else:
            up = [(back(ze, tb), ze, 0.8), (front(ze - 1e-6, tf), ze, 0.8)]
        c = fx.rounded(low + up)
        cells.append(_bow(c, zc, ze, lambda z: front(z, tf)))
    p.ext('xz', out, -Y, Y, fx.NEW, holes=cells, name='Finger with fins')
    p.cut('yz', _nose(fx, L), -1, 40, name='Slim corners at the tip')
    p.cut('xy', fx.circle(SX, 0, HEAD / 2), FOOT_T - 1, z0 + 1, name='Room for washer and head')
    p.cut('xy', fx.circle(SX, 0, KEY_HOLE / 2), z0 + 15, L + 1, name='Hole for the 4 mm key')
    return p.done()


def finger_shell():
    fx = _fx()
    p = fx.Part('Finger Shell')
    s, b, t, k = SHELL, BUMP, TOE, KEY_X
    front, back, lean, *_ = soft_lines()
    zk, top = S['zk'], s['top']
    x = lambda z: s['x'] - max(0.0, z - zk) * math.tan(lean)                       # 0.1 behind the back wall, also on the slope
    pts = [(t['stem'], 0), (k - KEY_W / 2, 0), (k - KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, -KEY_H, 0.5), (k + KEY_W / 2, 0), (FOOT_X, 0, 1.0),
           (FOOT_X, FOOT_T + 1.0, 6.0), (33.4, 20.0, 40.0), (s['back'], top, 2.0), (x(top), top, 0.8), (s['x'], zk, 2.0), (s['x'], b['z1']), (s['x'] - b['d'], b['z1'] - 0.3),
           (s['x'] - b['d'], b['z0'] + 0.3), (s['x'], b['z0']), (s['x'], FOOT_T, 1.0), (t['x0'], FOOT_T, 0.8), (t['x0'], t['z'], 0.8), (t['stem'], t['z'], 1.0)]
    p.ext('xz', fx.rounded(pts), -Y, Y, fx.NEW, name='Shell')
    for y, n in ((-Y, 'bed side'), (Y, 'top side')):               # outside edges only
        p.chamfer(p.edges(lambda e, b, y=y: abs(b[1] - y) < 1e-3 and abs(b[4] - y) < 1e-3 and b[5] > 1.1 and b[0] > s['x'] + 1.5), 0.6, 'Edges ' + n)
    p.cut('xy', fx.circle(SX, 0, 2.75), -1, FOOT_T + 1, name='M5 hole')
    return p.done()


# ---------------------------------------------------------------- table
SETS = {('hard', 62): [('Hard Finger 62', 'fingers.hard_finger_62', 'petcf'), ('TPU Pad 62', 'fingers.tpu_pad_62', 'tpu')],
        ('hard', 80): [('Hard Finger 80', 'fingers.hard_finger_80', 'petcf'), ('TPU Pad 80', 'fingers.tpu_pad_80', 'tpu')],
        ('soft', 62): [('Soft Finger 62', 'fingers.soft_finger_62', 'peba'), ('Finger Shell', 'fingers.finger_shell', 'petcf')]}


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
        FITS += [('Soft Finger 62', 'Finger Shell', 'toe is 0.1 mm taller than its slot, the screw clamps it')]
    return PARTS, CH, FITS
