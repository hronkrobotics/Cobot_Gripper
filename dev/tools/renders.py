"""The big pictures of the website and of the report, made from the CAD.

    python dev/tools/renders.py                              all of them
    python dev/tools/renders.py render_link_exploded         only these
    python dev/tools/renders.py render_link_exploded quick=1 small and fast, into the work folder only, to look at the places of the parts

render_link, render_rail, render_iris     three quarter view, half open (70 mm)
render_link_exploded and so on            every part moved away along the axis it goes in, seen without perspective, with the names of the parts (NAMES below).
                                          Of the three equal arms of OLGA Iris only one is shown
Written to dev/site/img/<name>.webp on a light background. The exploded views go to docs/report/fig/<name>.png and, smaller, to docs/img/<hand>_parts.jpg:
the website shows them as a 3D view.
The pictures with a robot, a bin or a tray come from the simulation: dev/tools/hero_film.py stills
Needs the Python of the CAD kit, Pillow and BPY_PYTHON (see mechanical/cadkit/photo.py)."""
import fnmatch
import json
import math
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIT = os.path.join(ROOT, 'mechanical', 'cadkit')
SITE, FIG = os.path.join(ROOT, 'dev', 'site', 'img'), os.path.join(ROOT, 'docs', 'report', 'fig')
LIGHT = (0xEE, 0xF0, 0xF3)

# ---- where the parts go in the exploded views (mm). First line that fits counts ---------------------------------------
# (group, part, where: 'y<0' and so on for the middle of the part, x away from the middle, y, z away from the middle plane or None: like the line before)
# x is counted outward on both sides, y and z as in the CAD: y to the front, z to the fingertips
ARM, KNU, FIN = 112, 162, 190
LINK = [
    # body, front to back along y
    ('body', 'Rear Door', '', 0, -215, 0), ('body', 'Back Shell', '', 0, -125, 0), ('body', 'Front Shell', '', 0, 235, 0), ('body', 'Rim Guard', '', 0, 205, 0),
    ('body', 'b688*', 'y<0', 0, -82, 0), ('body', 'b688*', 'y>0', 0, 192, 0), ('body', 'm3x50*', '', 0, -178, 0),
    ('body', 'insert_m3', 'y<-15', 22, -215, 0), ('body', 'm3x8_csk', 'y<-15', 42, -215, 0), ('body', 'insert_m3', 'z>60 x>20', 0, 204, 0), ('body', 'insert_m3', 'z>60 x<-20', 0, 204, 0), ('body', 'insert_m3', '', 0, -72, 0),
    ('body', 'olga_robot_cable', '', 62, -125, 0), ('body', 'Cable Grommet', '', 40, -125, 0), ('body', 'olga_cable_tie', '', None, None, None), ('body', 'USB Flap', '', 42, -125, 0),
    ('body', 'plug_link', '', None, None, None), ('body', 'ak45_10', '', 0, -20, 0), ('body', 'Motor Plate', '', 0, 30, 0), ('body', 'm2.5x8_csk', '', 0, 52, 0), ('body', 'm3x8_csk', '', 0, 52, 0),
    ('cam', 'Cam Disc', '', 0, 82, 0), ('cam', 'm2.5x8_csk', '', 0, 50, 0), ('cam', 'Stop Strip', '', 0, 100, 0),
    # foot, down
    ('body', 'Board', '', 0, 0, -48), ('body', 'm6x10_low', '', 0, 0, -66), ('body', 'Robot Plate', '', 0, 0, -102), ('body', 'dowel_6x12', '', 0, 0, -118), ('body', 'Centring Ring', '', 0, 0, -124),
    ('body', 'Foot Strip', '', 28, 0, -102), ('body', 'm4x10_csk', '', 52, 0, -102),
    # arms, up and to the side
    ('in?', 'Inner Arm*', '', 12, 0, ARM), ('out?', 'Outer Arm*', '', 92, 0, ARM), ('spr?', '*', '', 48, 0, ARM), ('sprB?', '*', '', 66, 0, ARM - 34), ('sprA?', '*', '', 34, 0, ARM + 34),
    ('in?', 'dowel_8x24', '', 12, -34, ARM), ('out?', 'dowel_8x24', 'y<0', 92, -34, ARM), ('out?', 'dowel_8x24', 'y>0', 92, 34, ARM),
    ('in?', 'standoff*', '', 12, 26, ARM), ('in?', 'Lever Plate*', '', 12, 50, ARM), ('in?', 'm4x10_csk', '', 12, 72, ARM), ('in?', 'Lever Cover*', '', 12, 98, ARM), ('in?', 'm2.5x5_csk', '', 12, 112, ARM),
    ('in?', 'dowel_8x12', '', 12, 70, ARM), ('in?', 'dowel_5x10', '', 12, 64, ARM), ('in?', 'b695zz', '', 12, 30, ARM), ('in?', 'shim*', '', None, None, None),
    ('in?', 'b695_2rs', 'y<0', 12, -22, ARM), ('in?', 'b695_2rs', 'y>0', 12, 22, ARM), ('out?', 'b695_2rs', 'y<0', 92, -22, ARM), ('out?', 'b695_2rs', 'y>0', 92, 22, ARM),
    ('in?', 'Pin Cap', '', 12, -40, ARM), ('out?', 'Pin Cap', '', 92, -40, ARM),
    # fingers
    ('fin?', 'Knuckle Seat', '', 50, 0, KNU), ('finR', 'dowel_5x36', '', 50, -48, KNU), ('finL', 'dowel_5x36', '', 50, 48, KNU), ('fin?', 'shim*', '', None, None, None), ('finR', 'nut_m5*', '', 50, 34, KNU), ('finL', 'nut_m5*', '', 50, -44, KNU),      # the nut goes into the open side of the knuckle
    ('fin?', 'Hard Finger*', '', 50, 0, FIN), ('fin?', 'TPU Pad*', '', 14, 0, FIN), ('fin?', 'm5_washer', '', 50, 0, FIN + 62), ('fin?', 'm5x16*', '', 50, 0, FIN + 66),
]
JAW, DECK = 132, 188
RAIL = [
    ('body', 'Front Shell', '', 0, 175, 0), ('body', 'Back Shell', '', 0, -175, 0),
    ('body', 'insert_m3', 'z>92 y>0', 0, 138, 0), ('body', 'insert_m3', 'z>92 y<0', 0, -138, 0), ('body', 'insert_m3', 'z<70', 0, 146, 0), ('body', 'm3x40*', '', 0, -232, 0), ('body', 'dowel_3x12', '', 0, -150, 0),
    ('body', 'nut_m3', '', 0, 0, 44), ('body', 'plug_rail', '', None, None, None), ('body', 'olga_robot_cable', '', 0, -205, 0), ('body', 'Cable Grommet', '', 0, -218, 0), ('body', 'tie_*', '', None, None, None), ('body', 'USB Flap', '', 48, -175, 0),
    # motor and pinion, one above the other along z
    ('body', 'ak45_10', '', 0, 0, -28), ('body', 'Motor Plate', '', 0, 0, 14), ('body', 'm2.5x8_csk', '', 0, 0, 32), ('pinion', 'Hub', '', 0, 0, 44), ('pinion', 'pinion*', '', 0, 0, 62), ('pinion', 'm2.5x8_csk', '', 0, 0, 24),
    ('body', 'm3_washer', '', None, None, None), ('body', 'm3x12_cap', '', 0, 0, -2),
    # foot, down
    ('body', 'Board', '', 0, 0, -62), ('body', 'm2x6*', '', 0, 0, -76), ('body', 'm6x10_low', '', 0, 0, -84), ('body', 'Robot Plate', '', 0, 0, -118), ('body', 'dowel_6x12', '', 0, 0, -134), ('body', 'Centring Ring', '', 0, 0, -140),
    ('body', 'Foot Strip', '', 28, 0, -118), ('body', 'm4x10_csk', '', 52, 0, -118),
    # rails and jaws. The jaw of the right finger runs on the front rail
    ('body', 'mgn9_rail*', 'y>0', 0, 92, JAW), ('body', 'mgn9_rail*', 'y<0', 0, -92, JAW), ('body', 'm3x6_cap', 'y>0', 0, 74, JAW), ('body', 'm3x6_cap', 'y<0', 0, -74, JAW),
    ('jawR', 'mgn9c', '', 0, 52, JAW), ('jawL', 'mgn9c', '', 0, -52, JAW), ('jaw?', 'shim*', '', None, None, None),
    ('jawR', 'm3x8_csk', '', 0, 6, JAW), ('jawL', 'm3x8_csk', '', 0, -6, JAW), ('jawR', 'Jaw', '', 0, 26, JAW), ('jawL', 'Jaw', '', 0, -26, JAW),
    ('jawR', 'rack*', '', 0, 26, JAW - 26), ('jawL', 'rack*', '', 0, -26, JAW - 26), ('jawR', 'm3x12_cap', '', 0, 26, JAW - 44), ('jawL', 'm3x12_cap', '', 0, -26, JAW - 44),
    ('jawR', 'Nose', '', 22, 0, JAW), ('jawL', 'Nose', '', 22, 0, JAW), ('jaw?', 'insert_m3', '', None, None, None), ('jawR', 'm3x12_csk', 'y>11', 22, 44, JAW), ('jawL', 'm3x12_csk', 'y<-11', 22, -44, JAW), ('jaw?', 'm3x12_csk', '', None, None, None),
    ('jaw?', 'Spring Plug', '', None, None, None), ('body', 'Spring Plug', '', 34, 0, JAW + 36), ('body', 'insert_m3', '', None, None, None), ('body', 'm3x20*', '', 62, 0, JAW + 36),
    ('spr??', '*', '', None, None, None), ('spr?', '*', '', 0, 0, JAW + 36), ('body', 'Stop*', '', None, None, None), ('body', 'Deck', '', 0, 0, DECK),
    ('fin?', 'Hard Finger*', '', 30, 0, DECK + 20), ('fin?', 'TPU Pad*', '', -2, 0, DECK + 20), ('fin?', 'm5_washer', '', 30, 0, DECK + 80), ('fin?', 'm5x16*', '', 30, 0, DECK + 84),
]
UP = 118                                                                # how far the three arms stand away from the middle
IRIS = [                                                                # here: x = out from the middle axis, y = to the left and right side
    ('body', 'Body', '', 0, 0, 0), ('body', 'insert_m3', '', 0, 0, 20), ('body', 'insert_m4_long', '', 0, 0, 24), ('body', 'Crown', '', 0, 0, 96), ('body', 'm4x35_csk', '', 0, 0, 136), ('body', 'Stop Pad', '', 26, 0, 96),
    # motor unit and foot, down
    ('pinion', 'pinion*', '', 0, 0, -100), ('pinion', 'Hub', '', 0, 0, -118), ('pinion', 'm2.5x8_csk', '', 0, 0, -128), ('body', 'm2.5x8_csk', '', 0, 0, -124), ('body', 'Motor Plate', '', 0, 0, -136), ('body', 'm3x6_cap', '', 0, 0, -150),
    ('body', 'ak45_10', '', 0, 0, -150), ('body', 'plug_iris', '', 34, 0, -150), ('body', 'Board', '', 0, 0, -184), ('body', 'm2x6*', '', 0, 0, -202), ('body', 'm6x10_low', '', 0, 0, -192), ('body', 'Robot Plate', '', 0, 0, -216),
    ('body', 'dowel_6x12', '', 0, 0, -240), ('body', 'Centring Ring', '', 0, 0, -240), ('body', 'USB Flap', '', 0, 46, 0), ('body', 'Foot Strip', '', 0, 42, 0), ('body', 'm4x10_csk', '', 0, 68, 0),
    ('body', 'olga_robot_cable', '', None, None, None), ('body', 'Cable Grommet', '', None, None, None), ('body', 'olga_cable_tie', '', None, None, None),
    # one arm from below to above, three times
    ('arm?', 'm6x12_csk', 'z<80', UP, 0, -76), ('body', 'wave_washer_24', '', UP, 0, -52), ('body', 'b6802', '', UP, 0, -38), ('*', 'spring_*', '', UP, 0, -6), ('arm?', 'Sector', '', UP, 0, 46), ('arm?', 'standoff*', 'z<100', UP, 0, 72), ('body', 'b6805', '', UP, 0, 78),
    ('arm?', 'Arm', '', UP, 0, 104), ('arm?', 'm6x12_csk', 'z>113', UP, 0, 130), ('arm?', 'm6x12_csk', '', UP, 0, 84), ('arm?', 'standoff*', '', UP, 0, 128), ('arm?', 'Finger Sleeve', '', UP, 0, 176),
]
# ---- names in the exploded views: (group, part, words) and, where the line would cross other parts, the side on which the name has to stand.
# The line below a name, how many and where they come from, is made from table.py
NAMES = {
    'link': [('fin?', 'm5x16*', 'Finger screw M5 x 16'), ('fin?', 'Hard Finger*', 'Finger'), ('fin?', 'TPU Pad*', 'Pad'), ('fin?', 'Knuckle Seat', 'Knuckle'), ('fin?', 'dowel_5x36', 'Pin 5 x 36'), ('out?', 'Outer Arm*', 'Outer arm'), ('in?', 'Inner Arm*', 'Inner arm'),
             ('spr?', 'spring*', 'Closing spring'), ('sprA?', '*', 'Spring post'), ('*', 'dowel_8x24', 'Pin 8 x 24'), ('in?', 'Lever Plate*', 'Lever plate'), ('in?', 'Lever Cover*', 'Lever cover'), ('in?', 'b695zz', 'Roller'), ('cam', 'Cam Disc', 'Cam disc'),
             ('body', 'Motor Plate', 'Motor plate'), ('body', 'ak45_10', 'Motor'), ('body', 'Front Shell', 'Front shell'), ('body', 'Back Shell', 'Back shell'), ('body', 'Rear Door', 'Rear door'), ('body', 'Rim Guard', 'Rim guard'), ('body', 'Board', 'OLGA board'),
             ('body', 'Foot Strip', 'Foot strip'), ('body', 'Robot Plate', 'Robot plate'), ('body', 'Centring Ring', 'Centering ring'), ('body', 'olga_robot_cable', 'Robot cable')],
    'rail': [('fin?', 'm5x16*', 'Finger screw M5 x 16'), ('fin?', 'Hard Finger*', 'Finger'), ('fin?', 'TPU Pad*', 'Pad'), ('body', 'Deck', 'Deck'), ('spr?', 'spring_k44', 'Closing springs, thin in thick'), ('body', 'Spring Plug', 'Spring plug'), ('body', 'mgn9_rail*', 'Rail'),
             ('jaw?', 'mgn9c', 'Ball bearing block'), ('jaw?', 'Jaw', 'Jaw'), ('jaw?', 'rack*', 'Toothed rack'), ('jaw?', 'Nose', 'Nose'), ('pinion', 'pinion*', 'Gear, 24 teeth'), ('pinion', 'Hub', 'Hub'), ('body', 'Motor Plate', 'Motor plate'), ('body', 'ak45_10', 'Motor'),
             ('body', 'Front Shell', 'Front shell'), ('body', 'Back Shell', 'Back shell'), ('body', 'm3x40*', 'Screw M3 x 40'), ('body', 'olga_robot_cable', 'Robot cable'), ('body', 'USB Flap', 'USB flap'), ('body', 'Board', 'OLGA board'), ('body', 'Foot Strip', 'Foot strip'),
             ('body', 'Robot Plate', 'Robot plate'), ('body', 'Centring Ring', 'Centering ring')],
    'iris': [('arm?', 'Finger Sleeve', 'Finger, a soft sleeve'), ('arm?', 'standoff*', 'Steel core'), ('arm?', 'm6x12_csk', 'Screw M6 x 12'), ('arm?', 'Arm', 'Arm'), ('body', 'b6805', 'Ball bearing 6805'), ('arm?', 'Sector', 'Toothed sector'), ('*', 'spring_low', 'Closing spring'),
             ('body', 'b6802', 'Ball bearing 6802'), ('body', 'wave_washer_24', 'Wave washer'), ('body', 'm4x35_csk', 'Screw M4 x 35'), ('body', 'Crown', 'Crown', 'right'), ('body', 'Stop Pad', 'Soft stop'), ('body', 'Body', 'Body'), ('body', 'USB Flap', 'USB flap'),
             ('body', 'Foot Strip', 'Foot strip'), ('pinion', 'pinion*', 'Gear, 18 teeth'), ('pinion', 'Hub', 'Hub'), ('body', 'Motor Plate', 'Motor plate'), ('body', 'ak45_10', 'Motor'), ('body', 'Board', 'OLGA board'), ('body', 'Robot Plate', 'Robot plate'), ('body', 'Centring Ring', 'Centering ring')],
}
KIND = {'bought': 'bought', 'printed': 'printed'}                      # everything else is a metal part that a shop makes
PICTURES = {
    'render_link': dict(g='link', open=70), 'render_rail': dict(g='rail', open=70), 'render_iris': dict(g='iris', open=100),
    'render_link_exploded': dict(g='link', open=40, rules=LINK, view=(-1.05, 1, .50)), 'render_rail_exploded': dict(g='rail', open=60, rules=RAIL, view=(1.05, -1, .50)),
    'render_iris_exploded': dict(g='iris', open=70, rules=IRIS, view=(.93, -.37, .45), w=1300),
}


def outward(g, c):
    """everything on one pivot of OLGA Iris goes out the same way, so that it stays in one line. The pivots stand at 90, 210 and 330 degrees"""
    a = math.degrees(math.atan2(c[1], c[0]))
    near = 120 * round((a + 30) / 120) - 30
    return math.radians(120 * int(g[3:]) - 30 if g.startswith('arm') else near if abs(a - near) < 10 else a)


def rule(rules, g, part, c):
    for G, p, where, x, y, z in rules:
        if fnmatch.fnmatchcase(g, G) and fnmatch.fnmatchcase(part, p) and all(eval(q, {}, dict(x=c[0], y=c[1], z=c[2])) for q in where.split()):
            if x is None:
                return None
            if rules is IRIS:
                a = outward(g, c)
                return x * math.cos(a) + y * (1 if c[0] > 0 else -1), x * math.sin(a), z
            return x * (1 if c[0] > 0 else -1), y, z
    raise SystemExit(f'no line for {g} {part}')


def collect(A, folder, name, p):
    """the parts of one picture in one file. Parts with None in the list (thin shims, ties, plugs) are left out"""
    import numpy as np
    arr, items = {}, []
    for i, g, part, f, step in A.place(float(p['open'])):
        v, t = A.world_mesh(part, f)
        if p.get('rules') is IRIS and (g in ('arm1', 'arm3') or g == 'body' and re.match('b68|spring|wave', part) and not (f[0][0] < -20)):      # the two other arms
            continue
        if 'rules' in p:
            s = rule(p['rules'], g, part, (v.min(0) + v.max(0)) / 2)
            if s is None:
                continue
            v = v + np.array(s, float)
        q = A.T.PARTS[part]
        arr[f'v{len(items)}'], arr[f't{len(items)}'] = v.astype(np.float32), t.astype(np.int32)
        items.append(dict(name=part, mat=q.get('mat') or '', col=A.colour(part), own='col' in q, group=g, kind=q.get('kind')))
    npz = os.path.join(folder, name + '.npz')
    np.savez(npz, **arr)
    return dict(npz=npz, items=items, path=os.path.join(folder, name + '.png'), view=p.get('view'), ortho='rules' in p)


def look(job):
    """for every part the place in the picture, 0 to 1 from the left and from the top, where a name can point at it: the middle of its largest visible spot"""
    import numpy as np
    from scipy import ndimage
    z, W = np.load(job['npz']), 700
    d = np.array(job['view'], float); d /= np.linalg.norm(d)
    x = np.cross((0, 0, 1), d); x /= np.linalg.norm(x)
    r = np.column_stack([x, np.cross(d, x), d])                        # right, up, to the camera
    V = [z[f'v{i}'] for i in range(len(job['items']))]
    p = np.vstack([v[::max(1, len(v) // 300)] for v in V]) @ r         # the same frame as in draw()
    lo, hi = p.min(0), p.max(0)
    w, h = (hi - lo)[:2] * 1.06
    H, mid = round(W * h / w), (lo + hi) / 2
    who, deep, rng = np.full((H, W), -1), np.full((H, W), -1e9), np.random.default_rng(0)
    for i, v in enumerate(V):
        t = v[z[f't{i}']] @ r
        a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
        n = int(min(4e5, 2000 + 6 * a.sum() * (W / w) ** 2))           # dots that cover every pixel of the part several times
        k, q = rng.choice(len(t), n, p=a / a.sum()), rng.random((n, 2))
        q = np.where(q.sum(1, keepdims=True) > 1, 1 - q, q)
        s = t[k, 0] + q[:, :1] * (t[k, 1] - t[k, 0]) + q[:, 1:] * (t[k, 2] - t[k, 0])
        X, Y = ((s[:, 0] - mid[0]) / w * W + W / 2).astype(int).clip(0, W - 1), (H / 2 - (s[:, 1] - mid[1]) / w * W).astype(int).clip(0, H - 1)
        o = np.argsort(s[:, 2])
        X, Y, Z = X[o], Y[o], s[o, 2]
        m = Z > deep[Y, X]
        deep[Y[m], X[m]], who[Y[m], X[m]] = Z[m], i
    out = []
    for i in range(len(V)):
        m = ndimage.binary_closing(who == i)
        if m.sum() < 12:
            out.append(None)
            continue
        e = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
        y, x_ = np.unravel_index(e.argmax(), e.shape)
        out.append((x_ / W, y / H, int(m.sum())))
    return out


def apart(y, step, height):
    """the same order, pushed apart until no name touches another"""
    for _ in range(4000):
        for i in range(1, len(y)):
            gap = step - (y[i] - y[i - 1])
            if gap > 0:
                y[i - 1] -= gap / 2; y[i] += gap / 2
        y = [min(max(v, 70 + i * step), height - 70 - (len(y) - 1 - i) * step) for i, v in enumerate(y)]
    return y


def crosses(a, b, c, d):
    side = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def name_it(A, g, job, im):
    """the picture with a margin on both sides and the names of the parts in it"""
    from matplotlib import font_manager
    from PIL import Image, ImageDraw, ImageFont
    font = lambda size, bold=False: ImageFont.truetype(font_manager.findfont(font_manager.FontProperties(family=['Arial', 'DejaVu Sans'], weight='bold' if bold else 'normal')), size)
    spots, side, big, small, step = look(job), 860, font(62), font(50), 138
    count = {}
    for _, _, part, _, _ in A.place(float(PICTURES[job['name']]['open'])):
        count[part] = count.get(part, 0) + 1
    L = []
    for G, pattern, words, *wish in NAMES[g]:
        hit = [(spots[i], q) for i, q in enumerate(job['items']) if spots[i] and fnmatch.fnmatchcase(q['group'], G) and fnmatch.fnmatchcase(q['name'], pattern)]
        if not hit:
            print(f'NOT VISIBLE in {job["name"]}: {words}')
            continue
        (x, y, _), q = max(hit, key=lambda k: abs(k[0][0] - .5) + k[0][2] / 2e4)      # the one that stands nearest to a margin, and not a hidden one
        n = count[q['name']] if '?' not in G else sum(v for k, v in count.items() if fnmatch.fnmatchcase(k, pattern) and pattern != '*') or count[q['name']]
        made = 'ordered or soldered by hand' if q['name'] == 'Board' else 'printed, soft' if q['kind'] == 'printed' and q['mat'].startswith('tpu') else KIND.get(q['kind'], 'metal, made to order')
        L.append([words, f'{n} x, ' * (n > 1) + made, x * im.width + side, y * im.height, *wish])
    half = len(L) / 2
    L.sort(key=lambda q: q[2])
    left, right = L[:math.ceil(half)], L[math.ceil(half):]
    for col, other, word in ((left, right, 'right'), (right, left, 'left')):
        for q in [q for q in col if q[4:] == [word]]:
            col.remove(q)
            other.append(q)
    out = Image.new('RGB', (im.width + 2 * side, im.height), (255, 255, 255))
    out.paste(im, (side, 0))
    d = ImageDraw.Draw(out)
    for col, lhs in ((left, True), (right, False)):
        col.sort(key=lambda q: q[3])
        edge = side - 78 if lhs else out.width - side + 78
        for _ in range(60):                                            # two lines that cross: the two names change places
            y = apart([q[3] for q in col], step, im.height)
            cross = [(i, k) for i in range(len(col)) for k in range(i + 1, len(col)) if crosses((edge, y[i]), col[i][2:4], (edge, y[k]), col[k][2:4])]
            if not cross:
                break
            i, k = cross[0]
            col[i], col[k] = col[k], col[i]
        for (words, line, px, py, *_), v in zip(col, y):
            x = side - 60 if lhs else out.width - side + 60
            d.text((x, v - 2), words, font=big, fill=(25, 27, 30), anchor='rs' if lhs else 'ls')
            d.text((x, v + 54), line, font=small, fill=(105, 110, 118), anchor='rs' if lhs else 'ls')
            d.line([(x + (18 if lhs else -18), v - 6), (px, py)], fill=(120, 125, 133), width=5)
            d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=(25, 27, 30), outline=(255, 255, 255), width=4)
    return out


def main(argv):
    from PIL import Image
    k = dict(q.split('=', 1) for q in argv if '=' in q)
    names = [q for q in argv if '=' not in q] or list(PICTURES)
    quick = 'quick' in k
    work = k.get('work') or tempfile.mkdtemp(prefix='olga_renders_')
    os.makedirs(work, exist_ok=True)
    bpy = os.environ.get('BPY_PYTHON') or sys.exit('Set BPY_PYTHON to the Python that has bpy (see mechanical/cadkit/photo.py).')
    if '--one' not in argv and len({PICTURES[n]['g'] for n in names}) > 1:      # table.py of two hands have the same name: one process each
        return max(subprocess.call([sys.executable, os.path.abspath(__file__), *[n for n in names if PICTURES[n]['g'] == g], *[q for q in argv if '=' in q]]) for g in ('link', 'rail', 'iris'))
    sys.path.insert(0, KIT)
    import asm
    A = asm.Asm(PICTURES[names[0]]['g'])
    jobs = [collect(A, work, n, PICTURES[n]) | dict(w=900 if quick else PICTURES[n].get('w', 2400) if 'rules' in PICTURES[n] else 1600, samples=24 if quick else 160) for n in names]
    f = os.path.join(work, 'jobs.json')
    json.dump(jobs, open(f, 'w', encoding='utf8'))
    r = subprocess.run([bpy, os.path.abspath(__file__), '--blender', f], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace')
    print('\n'.join(q for q in r.stdout.splitlines() if q.startswith('PICTURE')))
    if r.returncode:
        print(r.stdout[-800:], r.stderr[-3000:])
        return r.returncode
    for n, j in zip(names, jobs):
        im = Image.open(j['path']).convert('RGBA')
        if quick:
            Image.alpha_composite(Image.new('RGBA', im.size, (*LIGHT, 255)), im).convert('RGB').save(os.path.join(work, n + '.jpg'), quality=90)
            continue
        if 'rules' in PICTURES[n]:
            os.makedirs(FIG, exist_ok=True)
            im = name_it(A, PICTURES[n]['g'], dict(j, name=n), Image.alpha_composite(Image.new('RGBA', im.size, (255, 255, 255, 255)), im).convert('RGB'))
            im.save(os.path.join(FIG, n + '.png'), optimize=True)
            im.resize((1800, round(im.height * 1800 / im.width)), Image.LANCZOS).save(os.path.join(ROOT, 'docs', 'img', PICTURES[n]['g'] + '_parts.jpg'), quality=88, optimize=True)
            continue
        webp(Image.alpha_composite(Image.new('RGBA', im.size, (*LIGHT, 255)), im).convert('RGB'), n)
    return 0


def webp(im, name, limit=245_000):
    """dev/site/img/<name>.webp, best quality that stays under the limit"""
    f = os.path.join(SITE, name + '.webp')
    for q in range(90, 40, -5):
        im.save(f, quality=q, method=6)
        if os.path.getsize(f) < limit:
            break
    print(f'{name}.webp {im.width} x {im.height}, {os.path.getsize(f) / 1000:.0f} kB, quality {q}')


# ---- inside Blender ------------------------------------------------------------------------------------------------
def draw(jobfile):
    import bpy
    import numpy as np
    from mathutils import Vector
    J = json.load(open(jobfile, encoding='utf8'))
    none = jobfile + '.none'
    open(none, 'w').write('[]')
    sys.argv[1:] = [none]                                              # photo_blender.py draws a list of jobs when it is loaded: an empty one
    sys.path.insert(0, KIT)
    import photo_blender as pb
    for job in J:
        if not job['ortho']:                                           # the same picture as in the documents
            pb.scene(dict(job, view='iso', h=round(job['w'] * .75), ground=1, zoom=1.0))
            print('PICTURE', job['path'], flush=True)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        z = np.load(job['npz'])
        P = []
        for i, it in enumerate(job['items']):
            v, t = z[f'v{i}'], z[f't{i}']
            me = bpy.data.meshes.new(it['name'])
            me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
            me.loops.add(3 * len(t)); me.loops.foreach_set('vertex_index', t.ravel())
            me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(t), 3, dtype=np.int32))
            me.update(calc_edges=True)
            me.materials.append(pb.material(it['mat'], tuple(it['col']), it['own']))
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(28))
            sc.collection.objects.link(bpy.data.objects.new(it['name'], me))
            P.append(v[::max(1, len(v) // 300)])
        P = np.vstack(P)
        d = Vector(job['view']).normalized()
        q = (-d).to_track_quat('-Z', 'Y')
        r = np.array(q.to_matrix())
        p = P @ r
        lo, hi = p.min(0), p.max(0)
        size = float(np.linalg.norm(P.max(0) - P.min(0)))
        cam = bpy.data.cameras.new('cam')
        w, h = (hi - lo)[:2] * 1.06
        cam.type, cam.sensor_fit, cam.ortho_scale, cam.clip_end = 'ORTHO', 'HORIZONTAL', w, 1e5
        o = bpy.data.objects.new('cam', cam)
        o.rotation_euler = q.to_euler()
        c = Vector((r @ ((lo + hi) / 2)).tolist())
        o.location = c + d * size * 2
        sc.collection.objects.link(o)
        sc.camera = o
        sc.render.resolution_x, sc.render.resolution_y = job['w'], round(job['w'] * h / w)
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
        bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND')
        bg.inputs[0].default_value = (.88, .90, .94, 1); bg.inputs[1].default_value = 1.0
        right, u, k = d.cross(Vector((0, 0, 1))).normalized(), Vector((0, 0, 1)), size * size
        pb.area('key', c + (d * 1.0 - right * 1.5 + u * 1.7) * size, c, size * 1.1, 15 * k)
        pb.area('rim', c + (-d * 1.3 + right * 1.3 + u * 1.2) * size, c, size, 18 * k, (.92, .96, 1))
        pb.area('fill', c + (d * 1.4 + right * 1.6 + u * .35) * size, c, size * 1.6, 7 * k, (1, .97, .93))
        sc.render.engine = 'CYCLES'
        cy = sc.cycles
        cy.samples, cy.use_denoising, cy.max_bounces = job['samples'], True, 6
        pr = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA'):
            try:
                pr.compute_device_type = t
                pr.get_devices()
                if any(x.type == t for x in pr.devices):
                    for x in pr.devices:
                        x.use = x.type == t
                    cy.device = 'GPU'
                    if t == 'OPTIX':
                        cy.denoiser = 'OPTIX'
                    break
            except Exception:
                pass
        sc.view_settings.view_transform = 'AgX'
        try:
            sc.view_settings.look = 'AgX - Medium High Contrast'
        except Exception:
            pass
        sc.view_settings.exposure = .3
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = 'RGBA'
        sc.render.filepath = job['path']
        bpy.ops.render.render(write_still=True)
        print('PICTURE', job['path'], len(job['items']), 'parts', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--blender':
        draw(sys.argv[2])
    else:
        sys.exit(main(sys.argv[1:]))
