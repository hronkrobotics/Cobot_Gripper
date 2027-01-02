"""made_parts.py: every own part of the three hands on its own, feature by feature, against the way it is made.

    python made_parts.py            writes made_parts.csv, results/made_parts*.csv, three pictures and made_parts.md
Dimensions are read from the CAD scripts when the program runs, with file and line. Limits: process.json. No CAD program is needed.
Sizes that changed because of this work count twice: with the value before (changed_sizes.py, for OLGA Iris `changed` below) and with the one that the CAD has now.
Everything is calculated, nothing is measured yet. An error is real size minus drawn size."""
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.environ.get('OLGA_CAD', os.path.dirname(HERE))                    # another copy of mechanical/ for trials
sys.path.insert(0, HERE)
from stack import Stack, write_csv, process                                # noqa: E402
from changed_sizes import before                                           # noqa: E402

OUT = os.path.join(HERE, 'results')
N = 100_000
OURS = 'our estimate: '
LINE = .42                                                                 # line width, print_settings/process


# ================================================================ dimensions out of the CAD scripts
_text, MISSING = {}, []


def cad(file, pattern, old, k=1.0, add=0.0):
    """(k * number + add, 'file:line'). The number is group 1 of the pattern. old = the number of today, only used when the line is gone"""
    if file not in _text:
        with open(os.path.join(CAD, file), encoding='utf8') as f:
            _text[file] = f.read()
    m = re.search(pattern, _text[file])
    if not m:
        MISSING.append(f'{file}: {pattern}')
        return k * old + add, f'{file}, line not found, size of the first run'
    v = before(file, float(m[1]), old)                                          # the pages compare the size before the change with the one after it
    return round(k * v + add, 4), f'{file}:{_text[file].count(chr(10), 0, m.start(1)) + 1}'


def changed(file, pattern, old, k=1.0, add=0.0):
    """a size of OLGA Iris that was changed on 2 January 2027: (value before, 'file:line') and the value in the CAD now"""
    now, where = cad(file, pattern, old, k, add)
    return (round(k * old + add, 4), where), now


def layers(h, step=.2):
    """height above the bed -> height that the slicer prints: a layer is printed when its middle lies in the part.
    Checked with the g-code of our own slicer and settings. Exactly in the middle it goes up, only the rear door went down
    (the slicer adds up 0.2 in floating point, so half a layer can fall either way)"""
    return round(np.floor(h / step + .5 + 1e-6) * step, 3)


# ================================================================ features
F = []
PAIR = {k: (f'print_{k}_raw', f'print_{k}_tuned') for k in ('xy', 'face', 'hole', 'hole_small', 'slot', 'scale', 'flat_150')}
PAIR['slot_open'] = ('print_slot_raw', 'print_slot_open_tuned')
PAIR['height'] = ('print_height_tuned',) * 2
PAIR['tall'] = ('print_height_tall',) * 2
PAIR['own'] = ('print_height_own',) * 2
PAIR['lying'] = ('print_hole_lying',) * 2
PAIR['drill'] = ('print_hole_lying', 'print_hole_drilled')
PAIR['drill_up'] = ('print_hole_raw', 'print_hole_drilled')


def t(x):
    return PAIR.get(x, x) if isinstance(x, str) else x


def row(hand, part, name, size, made, tol=None, other=(), need=(None, None), why='', more=(), sign=1, real=None, new=None, level='', do='', change='', states=('as printed', 'after coupon'), wall=False, pieces=1, first=None, make=None):
    """size = (drawn number, where) of the feature. tol = key of PAIR, or id, or (raw, tuned). more = other errors of the same part [(name, tol, options)].
    other = the partner [(name, nominal, tol, gain)]. sign = +1 when a larger feature makes the gap larger. real = drawn size after rounding to layers.
    new = (new nominal, new tol or None). first = drawn size in state 1, if another one counts there. pieces = how often it is in one hand"""
    F.append(dict(hand=hand, part=part, name=name, size=size[0], where=size[1], made=made, tol=t(tol), other=other, need=need, why=why, more=more, sign=sign,
                  real=size[0] if real is None else real, new=new, level=level, do=do, change=change, states=states, wall=wall, pieces=pieces, first=first, make=make))


def pick(x, i):
    return x[i] if isinstance(x, tuple) and len(x) == 2 and all(isinstance(q, (str, tuple)) for q in x) else x


def stack(f, i, new=False, gap=True):
    """i = 0 raw, 1 tuned. gap False = only the real size of the feature"""
    s = Stack(f['part'] + ': ' + f['name'], need=f['need'] if gap else (None, None), samples=N)
    if f['make']:                                                         # chains that are more than a sum
        f['make'](s, i, new, gap)
        return s
    nom, tol = f['real'], pick(f['tol'], i)
    if i == 0 and f['first'] is not None:
        nom = f['first']
    if new:
        nom, tol = f['new'][0], f['new'][1] or tol
    g = f['sign'] if gap else 1
    if isinstance(tol, str) and 'scale' in tol:
        tol = process(tol)
    s.add(f['name'], nom, tol, gain=g)
    for name, q, o in f['more']:
        q = pick(t(q), i)
        if q:
            o = dict(o)
            s.add(name, 0, q, gain=g * o.pop('gain', 1), **o)
    if gap:
        for name, nominal, q, gain in f['other']:
            q = pick(t(q), i)
            if isinstance(q, str) and ('scale' in q or 'water' in q):     # shrinkage or swelling of a length that stands in another line
                s.add(name, 0, q, gain=gain, length=nominal)
            else:
                s.add(name, nominal, q, gain=gain)
    return s


def lying(half, up, partner, size, new_size=None, slanted=True, flat=None):
    """a pocket that lies in the print. half = middle of the pocket over the bed. Its floor and its roof are whole layers, the roof sags (print_hole_lying).
    The other sides are walls of the layers (print_slot) and do not sag. The tightest direction counts. flat = middle to the flat roof, when it is not half of the size"""
    def make(s, i, new, gap):
        d = new_size if new else size
        z = lambda v: float(layers(v))
        s.add('floor to roof, whole layers', round(z(half + (flat or d / 2)) - z(half - d / 2), 3), 'print_hole_lying')
        for q in 'ab' if slanted else 'a':
            s.add(f'side walls {q}', 0, ('print_slot_raw', 'print_slot_open_tuned')[i])
            if slanted:
                s.add(f'height of a slanted side {q}', 0, 'print_height_own')
                s.add(f'steps of the layers {q}', 0, (-.10, -.02, 'uniform', OURS + 'bead edges stand 0.01 to 0.05 out of a side of 60 degrees'))
        if gap:
            s.add(*partner)
        p = partner[0]

        def f(x):
            g = [x['floor to roof, whole layers']]
            for q in 'ab' if slanted else 'a':
                g.append(d + .87 * x[f'side walls {q}'] + .5 * x[f'height of a slanted side {q}'] + x[f'steps of the layers {q}'] if slanted else d + x['side walls a'])
            return np.minimum.reduce(g) - (x[p] if gap else 0)
        s.chain(f)
    return make


def pattern(points, own, partner, common=0.0, screw=None, center=None, shrinkage=False):
    """holes of one part over the holes of another one. The part may move and turn until the screws sit as well as they can (least squares, 2D).
    own, partner = error of one hole in one direction (two states or one). common = all holes of the partner circle together too far out or in.
    screw = play of the thread to each side, it helps. center = play of the boss or ring to each side, more the part can not move"""
    P = np.array(points, float)
    P = P - P.mean(0)

    def make(s, i, new, gap):
        if not gap:
            s.add('one hole, one direction', 0, pick(own, i))
            return
        for k in range(len(P)):
            for ax in 'xy':
                s.add(f'hole {k + 1} {ax}', 0, pick(own, i))
                s.add(f'partner {k + 1} {ax}', 0, pick(partner, i))
        if common:
            s.add('radius of the partner circle', 0, (-common, common, 'normal', 'half of motor_circle or flange_circle'))
        if shrinkage:
            s.add('shrinkage of the shell', 0, ('print_scale_raw', 'print_scale_tuned')[i], length=1.0)
        if screw:
            s.add('play of the thread', 0, screw)
        if center:
            s.add('play of boss or ring, each side', *center)

        def f(d):
            r = np.hypot(*P.T)
            grow = (d['radius of the partner circle'] / r.mean() if common else 0) + (d['shrinkage of the shell'] if shrinkage else 0)
            ex = np.stack([d[f'hole {k + 1} x'] - d[f'partner {k + 1} x'] - P[k, 0] * grow for k in range(len(P))])
            ey = np.stack([d[f'hole {k + 1} y'] - d[f'partner {k + 1} y'] - P[k, 1] * grow for k in range(len(P))])
            mx, my = ex.mean(0), ey.mean(0)
            q = 1.0
            if center:
                q = np.minimum(1, np.maximum(d['play of boss or ring, each side'], 0) / np.maximum(np.hypot(mx, my), 1e-9))
            w = (P[:, :1] * ey - P[:, 1:] * ex).sum(0) / (P ** 2).sum()
            ex, ey = ex - q * mx + w * P[:, 1:], ey - q * my - w * P[:, :1]
            return np.hypot(ex, ey).max(0) - (d['play of the thread'] if screw else 0)
        s.chain(f)
    return make


ring_of = lambda r, *angles: [(r * np.cos(np.radians(a)), r * np.sin(np.radians(a))) for a in angles]
THREAD = (.010, .097, 'uniform', 'ISO 965, 6H and 6g, M3, from memory, the same as in rail_guides.py')
CONE = 'a cone holds the screw in the middle: only the thread gives way, and the head may stand 0.1 higher on one side'
shrink = lambda length: ('shrinkage', 'scale', dict(length=length))
L, R, B, I = 'Link', 'Rail', 'both', 'Iris'                                # both = a part that hands share
AF, KN, FL = 'link/params.py', 'link/parts_arm.py', 'common/olga_shared.py'
LB, LP, RB, RP, RD = 'link/parts_body.py', 'link/params_body.py', 'rail/params_body.py', 'rail/params.py', 'rail/parts_drive.py'
IP, IB, IC = 'iris/params.py', 'iris/params_body.py', 'iris/parts_body.py'
INSERT = [('insert, outside 4.70', 4.70, (-.05, .05, 'normal', OURS + 'no limits on the maker page'), 1)]
MELT = 'plastic that melts away, 0.5 to 0.9 (bom/fit)'

# ---- printed, arms of OLGA Link
P8 = [('pin 8 g6', 8.0, 'pin_g6_8', -1)]
P5 = [('pin 5 g6', 5.0, 'pin_g6_5', -1)]
row(L, 'Inner and Outer Arm', 'hole for the 8 mm pins', (8.0, cad(AF, r'PIN_D, TIP_D = [\d.]+, ([\d.]+)', 8.15)[1]), 'lying hole, drawn 8.15, then an 8.0 drill by hand', 'drill', P8, (.02, .15), 'film of epoxy', pieces=6,
    states=('not drilled', 'drilled with 8.0'), first=cad(AF, r'PIN_D, TIP_D = [\d.]+, ([\d.]+)', 8.15)[0], do='Turn the 8 mm drill through front and rear hole in one pass, twice. The pin must slide in by hand.')
TIP = cad(AF, r'PIN_D, TIP_D = [\d.]+, [\d.]+, ([\d.]+)', 13.2)
row(L, 'Inner and Outer Arm', 'seat of the 695 bearing', TIP, 'lying hole with a flat roof 6.75 over its middle: floor to roof is 13.4 in whole layers', need=(.02, .20), why='film of epoxy, tightest direction', pieces=8,
    make=lying(9.0, 1, ('bearing 695, outside', 13.0, 'bearing_od'), TIP[0], slanted=False, flat=cad(KN, r'max\(up \* 3, up \* ([\d.]+)\)', 6.75)[0]),
    do='Try a bearing in every seat before the glue. If it is tight, sand the roof (the side that was up in the print) with 120 paper round a 12 mm rod. A little loose is fine, the epoxy fills it.')
SLV = cad(AF, r'SLEEVE_AF, PIN_D, TIP_D = ([\d.]+)', 7.25)
row(L, 'Inner Arm', 'six-sided pocket for the M4 sleeve', SLV, 'lying pocket, two flats parallel to the bed: floor to roof is 7.4 in whole layers', need=(.0, .50), why='the sleeve goes in by hand, the epoxy fills the rest, tightest direction',
    make=lying(9.0 + cad(AF, r'LEV_X, LEV_S = (-?[\d.]+)', -.9)[0], 1, ('sleeve, 7 across flats', 7.0, 'hex_sleeve'), SLV[0], 7.35),
    pieces=6, new=(7.35, None), level='should', change='pocket 7.35 across flats', do='Try all six sleeves. If one does not slide in, file the slanted sides first, then the roof of the pocket.')
row(L, 'Inner Arm', 'depth of the sleeve pocket', cad(KN, r'a - ([\d.]+), a \+ 1, name=.M4 steel', 8.05), 'in the plane of the bed', 'xy', [('sleeve, 8.0 long', 8.0, 'hex_sleeve', -1)], (-.05, .40), 'the plate lies on the plastic, not on a sleeve', pieces=6,
    do='Lay the lever plate on its bed. If it rocks, file the sleeve that stands out.')
row(L, 'Inner Arm', 'bed of the lever plate, wall beside the shank', cad(KN, r'rounded\(\[\(-([\d.]+), -30\), \(20, -30\)', 7.25), 'height above the bed', 'own', [('shank of the lever plate, 7.1 from the pin', 7.1, 'cnc_m_30', -1), ('pin in its hole', 0, (-.05, .05, 'uniform', OURS + 'half of the glue gap'), 1),
     ('middle of the pin hole, its roof sags', 0, (-.10, .04, 'normal', OURS + 'a quarter of print_hole_lying, the drill follows the hole'), 1)], (0, None), 'the plate goes in by hand',
    real=9 - layers(9 - cad(KN, r'rounded\(\[\(-([\d.]+), -30\), \(20, -30\)', 7.25)[0]), pieces=2, new=(7.4, None), level='should', change='wall at 7.40 = 8 full layers from the bed', do='Try the plate dry before the sleeves are glued. Sand the bed, not the plate.')
row(L, 'Knuckle Seat', 'height, between the bearings of an arm tip', (round(cad(AF, r'KN_Y = ([\d.]+)', 13.5)[0] + cad(AF, r'KN_BED = ([\d.]+)', 13.0)[0], 3), cad(AF, r'KN_BED = ([\d.]+)', 13.0)[1]), 'height above the bed, 132.5 layers', 'tall',
    [('floors of the two bearing seats', 35.2, 'slot', 1), ('shrinkage of the arm', 35.2, 'scale', 1), ('bearing front, 4.0 wide', 4.0, 'bearing_width', -1), ('bearing rear, 4.0 wide', 4.0, 'bearing_width', -1),
     ('glue under the two bearings', 0, (0, .05, 'uniform', OURS + 'pressed home by hand'), -1), ('shim 0.5', .5, 'shim_0_5', -1),
     ('inner rings move apart, play along the axis', 0, 'bearing_play_axial', 1), ('water, knuckle', 26.5, 'print_water_up', -1), ('water, arm', 35.2, 'print_water_flat', 1),
     ('heat, 10 to 50 °C', 0, (-.030, .014, 'uniform', 'growth of the stand-in in stack.py: 70 up, 24 flat, steel 11.7 ppm/°C'), 1)], (.02, .60), 'the knuckle turns freely and does not rattle much', sign=-1, pieces=4,
    real=layers(round(cad(AF, r'KN_Y = ([\d.]+)', 13.5)[0] + cad(AF, r'KN_BED = ([\d.]+)', 13.0)[0], 3)), new=(26.4, None), level='must', change='height 26.4 = 132 full layers', do='Try every knuckle with its shim dry between the bearings. Tight: sand the flat side. More than 0.6 of air: a ring of paper beside the shim. The parts list has no 5 x 7 x 0.1 shim.')
row(L, 'Knuckle Seat', 'holes for the 5 mm pins', (5.0, cad(KN, r'circle\(\*c, ([\d.]+)\)', 2.52)[1]), 'upright hole, drawn 5.04, then a 5.0 drill by hand', 'drill_up', P5, (.01, .15), 'film of epoxy', pieces=4,
    states=('not drilled', 'drilled with 5.0'), first=cad(KN, r'circle\(\*c, ([\d.]+)\)', 2.52, 2)[0], do='Turn the 5.0 drill through by hand, both holes in one go.')
row(L, 'Knuckle Seat', 'slot for the M5 flange nut', cad('link/params.py', r'KN_NUT = dict\(.*? w=([\d.]+)', 8.2), 'open slot', 'slot_open', [('nut, 7.78 to 8.00', 7.89, (-.11, .11, 'normal', 'DIN 6923, McMaster 90374A111'), -1)], (.05, .60), 'goes in, can not turn (8.8 over the points)', pieces=2,
    do='Tight: file the sides of the slot. The nut must lie flat with its flange against the plastic.')
row(L, 'Knuckle Seat', 'slot for the key of the finger', cad(KN, r'30 \+ (3\.\d+), 20\), -2\.2', 3.025, 2), 'open slot', 'slot_open', [('key 5.90, printed', 5.9, 'xy', -1)], (0, .20), 'goes in by hand, the tip must not turn', pieces=2,
    do='Cut the ridge of the first layer out of the slot with a knife. Then file the key until it goes in without force. Never file the slot.')
row(L, 'Lever Cover', 'skin, upright wall', (round(28.7 - 27.3, 3), cad(AF, r'COVER_Y = \(([\d.]+)', 27.3)[1]), 'upright wall, 3.3 lines wide', 'xy', (), (1.2, None), 'stiff enough, it carries nothing', wall=True, pieces=2)
row(L, 'Spring Post', 'lower face of the lugs, over the bed', (37.5, cad(KN, r'LUG = \(4\.0, ([\d.]+)', 4.5)[1]), 'under side in the air, 187.5 layers', 'tall', (), (37.2, 38.0), 'the lock and the slots of the tube have 0.5 to spare', real=layers(37.5), pieces=2)
row(L, 'Spring Tube', 'bore for the post 13.5', (14.2, KN), 'upright hole, two halves', 'hole', [('post 13.5, printed', 13.5, 'xy', -1)], (.15, 1.0), 'slides freely', pieces=2)
row(L, 'Spring Tube', 'outside, in the spring', (19.1, KN), 'upright cylinder', 'xy', [('spring inside, 24.77 less two wires', 19.89, 'spring_od', 1)], (.05, None), 'the spring slides over it', sign=-1, pieces=2,
    do='Try the spring on the tube before the first use. Sand the tube if it sticks.')
row(L, 'Pin Cap', 'disc in the pocket 8.0 of the arm', (8.0, cad(KN, r"circle\(0, 0, (4\.0)\), 0, 1\.05", 4.0)[1]), 'TPU, flat', 'tpu_all', [('pocket 8.0', 8.0, 'lying', 1)], (-.60, .30), 'soft press, one drop of glue', sign=-1, pieces=4, do='Trim it with a knife if it is too large.')

# ---- printed, shells of OLGA Link
row(L, 'Front and Back Shell', 'seat of the 688 bearing', cad(LP, r'BRG_R = ([\d.]+)', 8.05, 2), 'upright hole', 'hole', [('bearing 688, outside', 16.0, 'bearing_od', -1)], (.02, .15), 'film of epoxy', pieces=8,
    do='Tune the slicer with the ring row of the coupon until the bearing drops into 16.10 with a push of the thumbs. Then try all eight seats before the glue and sand the tight ones.')
row(L, 'Front and Back Shell', 'depth of the 688 seat', cad(LP, r'BRG_D = ([\d.]+)', 5.05), 'two heights above the bed', 'own', [('bearing 5.0 wide', 5.0, 'bearing_width', -1)], (-.25, .50), 'the bearing may stand out a little, only the collar of the arm comes near', real=layers(6.5) - layers(1.45), pieces=8,
    new=(layers(6.5) - layers(1.6), None), level='should', change='seat 4.90: its floor lies on a full layer, the arms get less end play (link_arms.md)')
row(L, 'Front Shell', 'skin in front of the inner pins', (round(36 - 29.5 - 5.05 - .75, 3), cad(LB, r'into, 9\.0, ([\d.]+)', .75)[1]), 'first layers on the bed, 3.5 layers', 'print_first_layer_z', (), (.55, None), 'closed and stiff', real=layers(.70), pieces=2,
    new=(.80, None), level='could', change='skin 0.85, comes with the seats 4.90. It still prints 0.80', wall=True)
row(L, 'Front Shell', 'shoulder post in the ribs of its socket', (8.6, cad(LP, r'POST_R = ([\d.]+)', 4.3)[1]), 'upright cylinder', 'xy', [('three ribs in the Back Shell, inside 8.50', 8.5, 'slot', 1)], (-.35, .03), 'the ribs give way, no play', sign=-1, pieces=2, do='Scrape the ribs if the shells do not close by hand.')
row(L, 'Front Shell', 'lip along the parting line, room for it', cad(LP, r'y=1\.6, c=([\d.]+)', .25), 'upright walls, two parts', 'face', [('groove in the Back Shell', 0, ('print_face_raw', 'print_face_tuned'), -1)], (0, .6), 'goes in by hand', sign=1)
row(L, 'Front Shell', 'lip, upright wall', (.95, cad(LP, r'TONGUE = dict\(d=\(([\d.]+)', 1.55)[1]), 'upright wall, 2.3 lines wide', 'xy', (), (.70, None), 'closed wall', wall=True, do='Look at the first print: the lip must have no gap between its lines.')
row(L, 'Back Shell', 'three holes for the inserts of the motor plate', (4.0, LB), 'upright hole', 'hole_small', INSERT, (.5, .95), MELT, sign=-1, pieces=3)
row(L, 'Rear Door', 'width in its opening', (70.5, cad(LP, r'DOOR_X, DOOR_R = ([\d.]+)', 35.25)[1]), 'outside, flat', 'xy', [('opening in the Back Shell', 71.0, 'slot', 1), ('shrinkage of the shell', 71.0, 'scale', 1)], (.05, .9), 'drops in', more=[shrink(70.5)], sign=-1, do='Sand the edge of the door, never pull it in with the screws.')
row(L, 'Rear Door', 'lug, hole for the M3 insert', cad(LB, r"'-x' if s > 0 else '\+x', (4\.\d), x1 - x0", 4.0), 'lying hole in a lug 7.6 high', 'lying', INSERT, (.5, .9), MELT, sign=-1, pieces=2, new=(4.1, None), level='should', change='hole 4.1, like the Nose of OLGA Rail',
    do='Slowly, 250 °C at most. Sand off a bulge.')
row(L, 'Rim Guard', 'height between the two shells', (9.55, cad(LP, r'GUARD_Y = \(([\d.]+)', 14.45)[1]), 'TPU, height, 47.75 layers', 'tpu_all', [('room between the crown halves', 10.0, 'xy', 1)], (0, None), 'goes in, the lips hold it', real=layers(9.55), sign=-1)

# ---- printed, both hands
row(B, 'Shells', 'pocket of the foot for the Robot Plate, long side', (70.8, cad(FL, r'PLAY = ([\d.]+)', .2)[1]), 'pocket in the plane', 'slot', [('Robot Plate 70.4', 70.4, (-.1, .1, 'normal', 'drawing robot_plate.pdf'), -1)], (0, .60), 'slides on by hand', more=[shrink(70.8)], do='Try the plate before the shells are glued or screwed. Sand the pocket if it sticks.')
row(B, 'Shells', 'Foot Strip, how much it stands out', (3.05, cad(FL, r'glue=([\d.]+)', .05)[1]), 'depth of a pocket in the plane', 'face', [('Foot Strip, 3.0 sheet', 3.0, 'sheet_3', 1), ('film of glue', 0, 'glue_film', 1)], (-.40, 0), 'flush or a little below, no edge to feel', sign=-1,
    new=(3.15, None), level='should', change='pocket 3.15 deep (body_foot.md also makes it 0.1 longer)', do='Measure the strips. Put the thickest where they are not seen, file what stands out.')
row(B, 'Shells', 'USB window, room for the soft plug', (13.0, cad(FL, r'USB_WIN = \(([\d.]+)', 13.0)[1]), 'slot, lying', 'lying', [('plug of the USB Flap, TPU', 12.9, 'tpu_all', -1)], (-.60, .50), 'soft press', do='Trim the soft part with a knife.')
row(B, 'Shells', 'hole for the anchor of the USB Flap', cad(FL, r'\(0, 0\), \(([\d.]+), 0\), \(1\.7, 1\.6\)', 1.7, 2), 'lying hole, 3.4', 'lying', [('neck 3.0, TPU', 3.0, 'tpu_all', -1)], (-.30, 1.0), 'the head 4.8 can be pressed through', do='Open it to 3.6 with a drill if the head does not go through.')
row(B, 'Shells', 'room for the board between ribs and rails', (1.6, FL), 'slot, lying, drawn with 0.1 of press on the ribs', 'slot', [('board 1.6', 1.6, 'pcb_thickness', -1)], (-.25, .20), 'light press on the thin ribs, no rattle', do='File the ribs until the bare board goes in with a push of the thumb.')
row(B, 'Centring Ring', 'outside, in the robot recess 31.5 H7', (31.4, 'common/olga_shared_parts.py'), 'upright cylinder', 'xy', [('recess 31.5 H7', 31.5, (0, .025, 'normal', 'ISO 286, 31.5 H7'), 1)], (0, .35), 'slides in, it only helps to find the middle', more=[shrink(31.4)], sign=-1, do='Sand it until it goes into the robot by hand. Never press it in.')
row(B, 'Centring Ring 80 (UR20, UR30)', 'outside, in the robot recess 50', (49.9, 'common/olga_shared_parts.py'), 'upright cylinder', 'xy', [('recess 50 H7', 50.0, (0, .025, 'normal', 'ISO 286, 50 H7'), 1)], (0, .40), 'slides in', more=[shrink(49.9)], sign=-1, do='Sand it until it goes in by hand.')
row(B, 'Cable Grommet', 'disc in the counterbore 12.2', (12.0, cad(FL, r'neck=9\.0, out=([\d.]+)', 12.0)[1]), 'TPU, flat', 'tpu_all', [('counterbore 12.2', 12.2, 'hole', 1)], (-.40, .60), 'soft part', sign=-1)
row(B, 'TPU Pad 62', 'ribs in the grooves of the finger', (3.0, cad('common/fingers.py', r'play=([\d.]+)', .12)[1]), 'TPU, ribs lie along the bed', 'tpu_all', [('groove, 0.24 wider', 3.24, 'slot', 1)], (-.10, .55), 'slides in with a push, does not fall out', sign=-1, pieces=4,
    do='Tight: a drop of soap water. Loose: a thin drop of super glue at the lower end.')
row(B, 'Hard Finger 62', 'key in the milled groove of the Jaw (Rail)', (5.9, cad('common/fingers.py', r'KEY_W, KEY_H = D\.SEAT_KEY_X, ([\d.]+)', 5.9)[1]), 'outside, flat', 'xy', [('groove 6.05 +0.05/0', 6.075, (-.025, .025, 'normal', 'drawing jaw.pdf'), 1)], (0, .25), 'goes in by hand, the tip must not turn', sign=-1, pieces=2,
    do='Tight: file the key. Loose: one strip of thin tape on one side of the key.')

# ---- printed, OLGA Rail
row(R, 'Front and Back Shell', 'flatness of the rail seat', (0, cad(RB, r'YO, TOP_Z = 80\.0, ([\d.]+)', 36)[1]), 'face 29 layers above the bed, 150 long', 'flat_150', (), (None, .035), 'the rail wants 0.035 (HIWIN)', pieces=2, states=('as printed', 'sanded, foil under it'),
    do='Steel ruler on edge, sand the high spots, foil 0.015 under the low ones, then the block test.')
row(R, 'Front and Back Shell', 'groove for the rail 9.0', cad(RB, r'RAIL_W = ([\d.]+)', 9.25), 'closed pocket', 'slot', [('rail 9.0', 9.0, (-.05, .05, 'normal', OURS + 'the maker gives none for the width'), -1)], (.02, .35), 'rail goes in without force', pieces=2, do='Push the rail against the wall toward the fingertips.')
row(R, 'Front and Back Shell', 'holes for the rail inserts', (4.0, 'rail/parts_body.py'), 'upright hole', 'hole_small', INSERT, (.5, .95), MELT, sign=-1, pieces=16)
row(R, 'Front and Back Shell', 'depth of the holes for the rail inserts', cad(RB, r'INSERT = ([\d.]+)', 4.4), 'two heights above the bed', 'own', [('insert, 4.30 long', 4.3, (-.1, .1, 'normal', OURS + 'no limits on the maker page'), -1)], (0, .35), 'the insert is never proud', real=layers(5.8) - layers(1.4), pieces=16, do='Push the last 0.2 with a cold bar, check with a steel ruler.')
row(R, 'Front and Back Shell', 'plastic behind the rail inserts', (1.4, cad(RB, r'INSERT = ([\d.]+)', 4.4)[1]), '7 full layers on the bed', 'print_first_layer_z', (), (1.2, None), 'no bump outside', pieces=16, wall=True)
row(R, 'Front and Back Shell', 'holes for the dowels 3 m6', (3.0, cad(RB, r'PIN_R, PIN_BOSS, PIN_DEEP = ([\d.]+)', 1.5)[1]), 'upright hole, then a 3.0 drill by hand', ('print_hole_small_raw', 'print_hole_drilled'), [('dowel 3 m6', 3.0, 'dowel_m6_3', -1)], (-.08, .12), 'goes in with the thumb, holds the two shells in line', pieces=8,
    states=('not drilled', 'drilled with 3.0'), do='Turn a 3.0 drill in by hand, 6 deep. Without it the press is too hard and the wall can crack.')
row(R, 'Front and Back Shell', 'slot for the M3 nut', cad(RB, r'MP_SLOT = dict\(w=([\d.]+)', 5.75), 'pocket', 'slot', [('nut, 5.32 to 5.50', 5.41, (-.09, .09, 'normal', 'ISO 4032, DIN 934'), -1)], (.05, .60), 'goes in, can not turn (6.01 over the points)', pieces=4)
row(R, 'Front and Back Shell', 'holes for the M2 screws of the board', cad(FL, r"BOARD_TOP\), '\+z', ([\d.]+), 6\.2", 1.7), 'lying hole, then a 1.7 drill by hand', 'drill', (), (1.60, 1.85), 'thread forming M2: 1.6 or more, else the post splits', pieces=4, states=('not drilled', 'drilled with 1.7'),
    do='Turn a 1.7 drill through by hand, 6 deep, before the first screw.')
row(R, 'Nose', 'holes for the two inserts', cad(RD, r"'-y', (4\.\d), 4\.6", 4.1), 'lying hole', 'lying', INSERT, (.4, .9), MELT, sign=-1, pieces=4, do='Slowly, 240 °C. Print one spare Nose.')
row(R, 'Spring Plug', 'hole for the insert, open on the bed', cad(RD, r"'\+z', (4\.0), 4\.7, name='M3 insert'", 4.0), 'upright hole, the first layer is squeezed inward', 'hole_small', INSERT, (.5, .95), MELT, sign=-1, pieces=4, do='Cut the ring of the first layer out with a knife.')
row(R, 'Spring Plug', 'thick core in the spring', (10.3, cad(RP, r'r1=([\d.]+)', 5.15)[1]), 'upright cylinder', 'xy', [('spring inside, 12.70 less two wires', 10.31, 'spring_ext_od', 1)], (-.30, .40), 'the coil opens a little and grips', sign=-1, pieces=4, do='Clean the ridge with a file until the spring turns on by hand.')
row(R, 'Spring Plug', 'thin core in the spring', (6.2, cad(RP, r'r2=([\d.]+)', 3.1)[1]), 'upright cylinder', 'xy', [('spring inside, 7.95 less two wires', 6.17, 'spring_ext_od', 1)], (-.30, .40), 'the coil opens a little and grips', sign=-1, pieces=4, do='The same.')
_rub = round(cad(RP, r'END_IN = ([\d.]+)', 75.5)[0] - cad(RP, r'END_PAD = ([\d.]+)', 2.2)[0] - .1 + cad(RP, r'JAW_X = \((-[\d.]+)', -70.4)[0] - .8, 3)                            # wall, 0.1 of glue, then 0.8 of air to the closed jaw
row(R, 'Stop Closed', 'thickness', (_rub, cad(RP, r'END_PAD = ([\d.]+)', 2.2)[1]), f'TPU, height, {_rub / .2:.0f} layers', 'print_height_tuned', (), (_rub - .15, _rub + .15), 'the pads must meet before the jaw meets the rubber: 0.8 of air when they touch', real=layers(_rub), pieces=1, do='Measure it. If the closed pads do not hold a strip of paper, sand it, not below 1.9.')
row(R, 'Stop Open', 'thickness', (1.5575, cad(RP, r'STROKE / 2 \+ (0\.3)', .3)[1]), 'TPU, height, 7.8 layers', 'print_height_tuned', (), (1.3, 1.9), 'the firmware learns the real end', real=layers(1.5575))

# ---- printed, OLGA Iris. Sums over several parts and how often one hand needs work: iris_drive.py, iris_fits.py
RING25, RING15 = (-.010, 0, 'normal', 'JTEKT table 7-3, class 0, 18 to 30'), (-.008, 0, 'normal', 'JTEKT table 7-3, class 0, 10 to 18')
RING37, RING24 = (-.011, 0, 'normal', 'JTEKT table 7-3, class 0, 30 to 50'), (-.009, 0, 'normal', 'JTEKT table 7-3, class 0, 18 to 30')
HEX10 = ('steel core, 10 across flats', 10.0, (-.22, 0, 'normal', 'ISO 4032, class A: 9.78 to 10.00'), -1)
WAS, NOW = changed(IP, r'NECK = \([\d.]+, ([\d.]+)\)', 12.475, 2)
row(I, 'Arm', 'neck in the 6805 bearing', WAS, 'upright cylinder', 'xy', [('bearing 6805, inside 25', 25.0, RING25, 1)], (0, .15), 'goes into the bearing by hand and does not rattle', sign=-1, pieces=3,
    new=(NOW, None), level='should', change=f'neck {NOW:.2f}', do='Sand the neck until it slides into its bearing by hand.')
row(I, 'Arm', 'ribs in the grooves of the sector', cad(IP, r'KEY = dict\(w=([\d.]+)', 5.0), 'upright walls, 2 high', 'xy', [('groove of the sector, 5.2', 5.2, 'slot_open', 1)], (.02, .35), 'goes in by hand and hardly turns', sign=-1, pieces=3,
    do='Scrape the sides of the ribs until the arm drops onto its sector.')
row(I, 'Arm and Sector', 'hexagon pocket for the steel core of a pivot', cad(IP, r'CORE = dict\(af=([\d.]+)', 10.0, 1, .1), 'upright pocket', 'slot', [HEX10], (0, .35), 'goes in by hand and does not rattle', pieces=6, do='File the flats of the pocket if the steel does not go in.')
row(I, 'Arm', 'socket for the steel core of a finger', cad(IP, r'CORE = dict\(af=([\d.]+)', 10.0, 1, .1), 'upright pocket', 'slot', [HEX10], (0, .50), 'goes in by hand, the epoxy fills the rest, as for the M4 sleeves of OLGA Link', pieces=3, do='Try the steel dry. File the flats of the socket until it goes in by hand, with room for the glue.')
WAS, NOW = changed(IP, r'SHAFT = \([\d.]+, ([\d.]+)', 7.49, 2)
row(I, 'Sector', 'lower end in the 6802 bearing', WAS, 'upright cylinder', 'xy', [('bearing 6802, inside 15', 15.0, RING15, 1)], (0, .15), 'goes into the bearing by hand and does not rattle', sign=-1, pieces=3,
    new=(NOW, None), level='should', change=f'lower end {NOW:.2f}', do='Sand the end until the bearing slides on without force.')
row(I, 'Sector', 'groove for the upper leg of the spring', cad(IP, r'LEG_W, LEG_REACH = ([\d.]+)', 2.5), 'open slot', 'slot_open', [('wire 1.93', 1.93, (-.03, .03, 'normal', OURS + 'the shop gives none'), -1)], (.10, .90), 'the leg drops in', pieces=3)
row(I, 'Sector and Body', 'hole for the drill that holds a wound spring', cad(IP, r'ZERO = dict\(phi=[\d.]+, d=([\d.]+)', 3.2), 'upright hole, then a 3.2 drill by hand', 'drill_up', [('drill 3.0', 3.0, (-.014, 0, 'normal', 'DIN 338, h8'), -1)], (.05, .60), 'goes in by hand, also under the load of the spring', pieces=6,
    states=('not drilled', 'drilled with 3.2'), do='Turn a 3.2 drill through by hand, in the body and in each sector.')
WAS, NOW = changed(IB, r'HOUSING_R, TOP_SEAT = [\d.]+, ([\d.]+)', 18.55, 2)
row(I, 'Crown', 'seat of the 6805 bearing', WAS, 'upright hole', 'hole', [('bearing 6805, outside 37', 37.0, RING37, -1)], (.02, .15), 'film of epoxy', pieces=3,
    new=(NOW, None), level='should', change=f'seat {NOW:.2f}', do='Try each bearing dry before the glue. Sand the seat if it sticks.')
WAS, NOW = changed(IB, r'LOW_SEAT = ([\d.]+)', 12.05, 2)
row(I, 'Body', 'seat of the 6802 bearing', WAS, 'upright hole', 'hole', [('bearing 6802, outside 24', 24.0, RING24, -1)], (.02, .20), 'the wave washer must push the bearing up, and more air is play at the fingertip', pieces=3,
    new=(NOW, None), level='should', change=f'seat {NOW:.2f}', do='The bearing must spring back when it is pushed down. Sand the seat if it sticks.')
row(I, 'Body', 'holes for the three long M4 inserts', cad(IC, r'\(2\.8, zi - zl - \.6\), \(([\d.]+), zi\)', 2.8, 2), 'upright hole', 'hole', [('insert, outside 6.30', 6.30, (-.05, .05, 'normal', OURS + 'no limits on the maker page'), 1)], (.5, .95), MELT, sign=-1, pieces=3)
row(I, 'Body', 'holes for the four M3 inserts of the motor plate', cad(IC, r'circle\(\*_polar\(r, a\), ([\d.]+)\) for r, a in D\.MP_EARS', 2.0, 2), 'upright hole', 'hole_small', INSERT, (.5, .95), MELT, sign=-1, pieces=4)
row(I, 'Body', 'holes for the M2 screws of the board', cad(IC, r"BOARD_HOLES\], '\+z', ([\d.]+), 6\.2", 1.7), 'upright hole, then a 1.7 drill by hand', 'drill_up', (), (1.60, 1.85), 'thread forming M2: 1.6 or more, else the post splits', pieces=4, states=('not drilled', 'drilled with 1.7'),
    do='Turn a 1.7 drill through by hand, 6 deep, before the first screw.')
row(I, 'Stop Pad', 'neck in the slot of the crown', cad(IB, r'stem=\(([\d.]+)', 2.4), 'TPU, upright', 'tpu_all', [('slot 2.6', 2.6, 'slot', 1)], (-.30, .70), 'slides in, soft part', sign=-1, pieces=3, do='Trim it with a knife if it is too thick.')
WAS, NOW = changed(IP, r'SLEEVE = dict\(tight=([\d.]+)', .2, -1, 10.0)
row(I, 'Finger Sleeve', 'hexagon hole on the steel core, stretched by', WAS, 'TPU, upright', 'tpu_all', [('steel core, 10 across flats', 10.0, HEX10[2], 1)], (.05, .60), 'below 0.05 the sleeve comes off with the part, above 0.60 nobody can push it on', sign=-1, pieces=3,
    new=(NOW, None), level='should', change=f'hole {NOW:.1f} across flats', do='Pull at each sleeve. One that turns or comes off by hand is printed again with a smaller hole.')

# ---- bench tools
row(L, 'Cam Trial (tool)', 'boss in the motor recess 15.0', (14.9, cad('link/parts_drive.py', r'circle\(0, P\.MZ, (7\.\d+)\)', 7.45)[1]), 'upright cylinder', 'xy', [('recess of the motor', 15.0, ('motor_recess_raw', 'motor_recess_tuned'), 1)], (0, .25), 'drops in', sign=-1, do='Sand the boss until it drops in without force.')
row(L, 'Cam Trial (tool)', 'groove for the roller', cad(AF, r'TRIAL_W = ([\d.]+)', 13.3), 'closed pocket', 'slot', [('roller 695', 13.0, 'bearing_od', -1)], (.05, .45), 'the roller runs through', do='Sand the walls where the roller sticks.')
row(L, 'Arm Jig (tool)', 'depth of the holes for the rear pins', (5.85, 'link/tools.py'), 'two heights above the bed', 'own', (), (5.70, 6.0), 'sets how far the pins stand out', real=9.0 - layers(3.15), do='Measure the two holes with the depth rod of a caliper, they should be 5.85. Too deep: foil into the hole. Too shallow: foil under the arm.')
row(L, 'Pin Gauge (tool)', 'notch 0.30', (.30, 'link/tools.py'), 'step in the plane', ('print_xy_raw', 'print_xy_tuned'), (), (.20, .40), 'it shall find an error of 0.1', do='Do not trust the print: measure the three notches with a caliper and write the real numbers on it. Or use the depth rod of the caliper alone.')
row(R, 'Rack Gauge (tool)', 'thickness', cad(RP, r'(2\.95) packing', 2.95), 'height', 'print_height_tuned', (), (2.92, 2.98), 'height of the rack, 2.95', real=layers(2.95), states=('as printed', 'as printed, tuned'), do='Sand it to 2.95 with a caliper beside you, as step 3 says.')
row(L, 'Spring Block (tool)', 'width', (79.0, cad('link/tools.py', r'BLOCK = \(([\d.]+)', 79.0)[1]), 'outside, flat', 'xy', (), (76.5, 87.0), 'the lock turns between 74 and 88', more=[shrink(79.0)])

# ---- metal
SHOP = ('as drawn today', 'with the mark proposed')
MOTOR = (-.05, .05, 'normal', OURS + 'place of one hole on its circle, the maker gives none')
LASER = 'laser_pos'
BOSS = dict(Cam=(.05, (-.025, .05, 'normal', OURS + 'half of recess 15.0 less boss 14.90')), Hub=(.03, (-.025, .035, 'normal', OURS + 'half of recess 15.0 less boss 14.94')))
for hand, part, ang in ((L, 'Cam Disc', (54, 174, 294)), (R, 'Hub', (55, 175, 295))):
    row(hand, part, 'three countersunk holes 2.8 on circle 27, place', (0, 'drawing, no mark for the place'), 'milled, worst of the three screws after the part has moved and turned', need=(None, .10), why=CONE, states=SHOP,
        make=pattern(ring_of(13.5, *ang), ('cnc_pos_default', 'cnc_pos'), MOTOR, .1, THREAD, BOSS[part.split()[0]]), do='Start all three screws by hand before one is tight.', change='position dia 0.1 to the boss')
for hand in (L, R, I):
    row(hand, 'Motor Plate', 'three countersunk M2.5 on circle 47.5', (0, 'drawing'), 'laser cut, worst of the three screws', need=(None, .10), why=CONE, states=('as cut', 'as cut, tightened in turns'),
        make=pattern(ring_of(23.75, 15, 135, 255), LASER, MOTOR, .15, THREAD), do='Put all three M2.5 in loose, then tighten them in turns. Cut the countersinks no deeper than drawn.')
row(L, 'Motor Plate', 'three countersunk M3 over the inserts of the Back Shell', (0, AF), 'laser cut over inserts in a print, worst of the three screws', need=(None, .20), why='the cone, and an insert in plastic gives way about 0.1 (our estimate)',
    make=pattern([(40.2, 46.0), (-40.2, 46.0), (0, 96.5)], LASER, (-.18, .18, 'normal', 'print_pos and insert_pos together'), 0, THREAD, shrinkage=True), do='Put all three M3 in loose, then tighten them in turns. Melt the inserts in upright.')
row(L, 'Cam Disc', 'boss in the motor recess', (14.9, cad('link/parts_drive.py', r'circle\(0, P\.MZ, (7\.\d+)\)', 7.45)[1]), 'turned or milled 0/-0.05, then the hard layer', ((-.025, .075, 'normal', 'drawing 0/-0.05, then the layer adds 0.025 to 0.075 when the shop reads the size BEFORE the layer'), (-.05, 0, 'normal', 'drawing, size AFTER the layer')),
    [('recess, measured', 15.0, 'motor_recess_tuned', 1)], (.03, .20), 'drops in, stays in the middle', sign=-1, states=('size before the layer', 'size after the layer'), do='Measure the recess of the motor before the order.', change='say that 14.90 counts AFTER anodising')
row(L, 'Cam Disc', 'finished groove', cad(AF, r'ROLL_R, GROOVE_W = [\d.]+, ([\d.]+)', 13.1), 'milled 13.10 +0.05/0, then the hard layer', 'cam_groove_milled', [('hard layer on both walls', 0, ('anod_hard_groove_raw', 'anod_hard_groove'), 1), ('roller 695', 13.0, 'bearing_od', -1)], (.01, .13), 'the roller never jams', states=('layer not specified', 'layer 0.05 as ordered'), do='Roll a bearing through both grooves when the part arrives.')
LEV = ('drawing +0.01/+0.03. JLCCNC promises +/-0.02 at best, that is a band of 0.04', 'drawing +0.01/+0.05')
row(L, 'Lever Plate', 'hole for the 8 mm pin', (8.0, cad('link/table.py', r"tol=\{8\.0: '\+([\d.]+)/", .01)[1]), 'milled, reamed or masked', ((0, .04, 'normal', LEV[0]), (.01, .05, 'normal', LEV[1])), P8, (.01, .10), 'Loctite 638', pieces=2, states=SHOP, change='+0.01/+0.05', do='Clean the hole with an 8 H7 reamer or fine paper if the pin does not slide in.')
row(L, 'Lever Plate', 'hole for the 5 mm pin', (5.0, 'link/table.py'), 'milled, reamed or masked', ((0, .04, 'normal', LEV[0]), (.01, .05, 'normal', LEV[1])), P5, (.01, .10), 'Loctite 638', pieces=2, states=SHOP, change='+0.01/+0.05')
row(R, 'Hub', 'stem in the bore of the gear 12 H7', (cad('rail/params.py', r'stem=([\d.]+)', 5.9825, 2)[0], cad('rail/params.py', r'stem=([\d.]+)', 5.9825)[1]), 'turned', ((-.025, .015, 'normal', 'drawing 11.95 to 11.98 is a band of 0.03. JLCCNC promises +/-0.02 at best'), (-.025, .015, 'normal', 'drawing 11.94 to 11.98')), [('bore 12 H7', 12.0, 'hole_h7_12', 1)], (.01, .12), 'Loctite 638', sign=-1, states=SHOP, change='11.96 +/-0.02')
row(R, 'Hub', 'boss in the motor recess', (14.94, cad('rail/params.py', r'boss=\(([\d.]+)', 7.47)[1]), 'turned, no coating', 'cnc_best', [('recess 15.0', 15.0, ('motor_recess_raw', 'motor_recess_tuned'), 1)], (.01, .12), 'drops in, true to the axis', sign=-1, states=('recess not measured', 'recess measured'), do='Measure the recess first, then order the boss 0.06 smaller.')
AS = ('as drawn', 'as drawn')
row(I, 'Hub', 'three countersunk holes 2.8 on circle 27, place', (0, 'iris/gdt_metal.py, position 0.1'), 'milled, worst of the three screws after the part has moved and turned', need=(None, .10), why=CONE, states=AS,
    make=pattern(ring_of(13.5, 55, 175, 295), 'cnc_pos', MOTOR, .1, THREAD, BOSS['Hub']), do='Start all three screws by hand before one is tight.')
row(I, 'Hub', 'stem in the bore of the gear 12 H7', cad(IP, r'stem=([\d.]+)', 5.9825, 2), 'turned', (-.02, .02, 'normal', 'drawing 11.965 +/-0.02'), [('bore 12 H7', 12.0, 'hole_h7_12', 1)], (.01, .12), 'Loctite 638', sign=-1, states=AS)
row(I, 'Hub', 'boss in the motor recess', cad(IP, r'HUB = dict\(boss=\(([\d.]+)', 7.47, 2), 'turned, no coating', 'cnc_best', [('recess 15.0', 15.0, ('motor_recess_raw', 'motor_recess_tuned'), 1)], (.01, .12), 'drops in, true to the axis', sign=-1, states=('recess not measured', 'recess measured'),
    do='Measure the recess first, then order the boss 0.06 smaller.')
row(I, 'Motor Plate', 'four holes 3.4 over the inserts of the Body', (0, IP), 'laser cut over inserts in a print, worst of the four screws', need=(None, .23), why='M3 in 3.4: 0.23 to each side', states=('as cut', 'as cut, all four loose at first'),
    make=pattern(ring_of(30.0, 30, 150, 231, 309), LASER, (-.18, .18, 'normal', 'print_pos and insert_pos together')), do='Put all four M3 in loose, open and close the hand five times, then tighten them in turns.')
PAIR02 = (-.141, .141, 'normal', 'cnc_pos_default: +/-0.2 between two holes is 0.141 for one')
row(R, 'Jaw', 'four countersinks of a block, place', (0, 'rail/table.py, no mark for the place'), 'milled, worst of the four screws', need=(None, .10), why=CONE, pieces=4, states=SHOP,
    make=pattern([(5, 7.5), (5, -7.5), (-5, 7.5), (-5, -7.5)], (PAIR02, 'cnc_pos'), (-.05, .05, 'normal', OURS + 'the maker gives none'), 0, THREAD), do='Put all eight screws in loose, then tighten.', change='position dia 0.1 inside each group of four')
row(R, 'Jaw', 'three threads for the rack, place', (0, 'rail/table.py, no mark for the place'), 'milled, 64 over all, worst of the three screws', need=(None, .25), why='M3 in 3.5: 0.25 to each side', pieces=2, states=SHOP,
    make=pattern([(-32, 0), (0, 0), (32, 0)], ((-.21, .21, 'normal', 'cnc_m_120: +/-0.3 between two holes is 0.21 for one'), 'cnc_pos'), (-.1, .1, 'normal', OURS + 'the maker gives none')), do='Start all three by hand.')
row(B, 'Robot Plate', 'four holes 6.6 for the M6', (0, FL), 'milled, worst of the four screws', need=(None, .30), why='M6 in 6.6: 0.30 to each side', states=SHOP,
    make=pattern(ring_of(25, 45, 135, 225, 315), ('cnc_pos_default', 'cnc_pos'), (-.02, .02, 'normal', OURS + 'one hole of the robot'), .05, None, (.15, (-.05, .05, 'normal', 'half of the play of the ring'))))
row(B, 'UR Adapter', 'six holes 9.0 for the M8', (0, FL), 'milled, worst of the six screws', need=(None, .50), why='M8 in 9.0: 0.50 to each side', states=SHOP,
    make=pattern(ring_of(40, 30, 90, 150, 210, 270, 330), ((-.3, .3, 'normal', 'cnc_m_120'), 'cnc_pos'), (-.05, .05, 'normal', OURS + 'one hole of the robot'), .05, None, (.10, (-.05, .05, 'normal', 'half of the play of the ring'))))
row(B, 'UR Adapter', 'slot 8.08 for the 8 mm dowel', (8.08, FL), 'milled +0.05/0', (0, .05, 'normal', 'drawing ur_adapter.pdf'), [('dowel 8 m6 of the robot', 8.0, (.006, .015, 'normal', 'ISO 286, m6'), -1)], (.03, .15), 'slides on, hardly turns', states=SHOP)
row(B, 'Robot Plate', 'dowel hole, distance from the middle 25.0', (0, cad(FL, r'DOWEL_X = ([\d.]+)', 25)[1]), 'milled', ('cnc_pos_default', 'cnc_pos'), [('dowel hole of the robot, 25.0', 0, (-.05, .05, 'normal', 'half of flange_circle, UR drawing'), -1)], (-.15, .15), 'the ring has 0.15 of play to each side, more would press the pin', states=SHOP, change='25.00 +/-0.05 from the middle of 31.6', do='Try plate, ring and pin on the robot without screws.')
row(B, 'Robot Plate', 'dowel hole 6 H7', (6.0, cad(FL, r'tol=\{(6\.0): .H7., 31\.6: .\+0\.1/0., 11\.0: ', 6.0)[1]), 'reamed', 'hole_h7_6', [('dowel 6 m6', 6.0, 'dowel_m6_6', -1)], (-.016, .01), 'light press, the pin stays in the plate', do='Published: JLCCNC names no H7. When the pin is loose, one drop of Loctite 638.')
row(L, 'Motor Plate', 'flat', (0, 'link/table.py'), 'laser cut sheet 3.0', ('sheet_flat_90_raw', 'sheet_flat_90_tuned'), (), (None, .11), 'flat on the ring of the motor', states=('as cut', 'pressed flat by hand'), do='Lay it on glass, a strip of paper (0.1) must not go under. Bend it flat in a vise with wood.')
row(R, 'Motor Plate', 'flat', (0, 'rail/table.py'), 'laser cut sheet 3.0', ('sheet_flat_90_raw', 'sheet_flat_90_tuned'), (), (None, .11), 'flat on the ring of the motor', states=('as cut', 'pressed flat by hand'), do='The same.')
row(I, 'Motor Plate', 'flat', (0, 'iris/table.py'), 'laser cut sheet 3.0', ('sheet_flat_90_raw', 'sheet_flat_90_tuned'), (), (None, .11), 'flat on the ring of the motor', states=('as cut', 'pressed flat by hand'), do='The same.')
row(R, 'Deck', 'flat', (0, 'rail/table.py'), 'laser cut sheet 1.5, 156 long', ('sheet_flat_156', (0, .3, 'uniform', OURS + 'bent by hand until a ruler shows less than 0.3')), (), (None, .35), '0.5 of air over the springs', states=('as cut', 'bent by hand'), do='Bend it by hand until a ruler shows less than 0.3.')


# ================================================================ results
def share(p):
    return f'under {300 / N:.1g}' if p == 0 else f'{p:.2f}' if p < 1 else f'{p:.0f}' if p >= 9.5 else f'{p:.1f}'


def verdict(f, r):
    if f['level'] in ('must', 'should'):
        return 'changed in the CAD'
    metal = f['states'] == SHOP
    if r[1].outside <= .3 and (metal or r[0].outside <= .3 or not f['do']):
        return 'mark on the drawing' if metal and f['change'] and r[0].outside > .3 else 'fine'
    return 'fine with a check while building'


def hand_share(p, n):
    return 100 * (1 - (1 - p / 100) ** n)


def calculate():
    out = []
    for f in F:
        r = [stack(f, i).result for i in (0, 1)]
        z = [stack(f, i, gap=False).result for i in (0, 1)]
        k = stack(f, 1, new=True).result if f['new'] else None
        k0 = stack(f, 0, new=True).result if f['new'] else None
        out.append((f, r, z, k, k0))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    A = calculate()
    rng = lambda q, d=2: f'{q[0]:.{d}f} to {q[1]:.{d}f}'
    table, full, parts = [], [], []
    for f, r, z, k, k0 in A:
        v = verdict(f, r)
        big = ', '.join(f'{n} {p:.0f} %' for n, p, _ in r[1].sensitivity[:2] if p >= 5)
        lines = f' ({f["real"] / LINE:.1f} lines)' if f['wall'] and 'upright' in f['made'] else ''
        d = 3 if f['made'].startswith(('turned', 'reamed', 'milled 13', 'milled, reamed')) else 2
        table.append(dict(hand=f['hand'], part=f['part'], feature=f['name'], nominal=f['size'], where=f['where'], process=f['made'] + lines,
                          printed_height=f['real'] if f['real'] != f['size'] else '', state_1=f['states'][0], real_size_1=rng(z[0].usual, d), state_2=f['states'][1], real_size_2=rng(z[1].usual, d),
                          must_be=stack(f, 1).need_text() + ' mm, ' + f['why'], outside_1_percent=share(r[0].outside), outside_2_percent=share(r[1].outside), verdict=v,
                          change=(f['change'] + (f' ({f["level"]})' if f['level'] else '')) if f['change'] else '', outside_after_change_percent=share(k.outside) if k else '', builder=f['do']))
        for i in (0, 1):
            q = dict(hand=f['hand'], stack=f['part'] + ': ' + f['name'], state=f['states'][i], need=stack(f, i).need_text(), nominal=round(r[i].nominal, 3), worst_lo=round(r[i].worst[0], 3), worst_hi=round(r[i].worst[1], 3),
                                                         mean=round(r[i].mean, 3), usual_lo=round(r[i].usual[0], 3), usual_hi=round(r[i].usual[1], 3), below_percent=round(r[i].below, 3), above_percent=round(r[i].above, 3), outside_percent=round(r[i].outside, 3),
                                                         pieces_per_hand=f['pieces'], one_hand_has_one_outside_percent=round(hand_share(r[i].outside, f['pieces']), 2), biggest=', '.join(f'{n} {p:.0f} %' for n, p, _ in r[i].sensitivity[:3] if p >= 5))
            full.append(q)
        if k:
            full.append(dict(full[-1], state='after the change: ' + f['change'], nominal=round(k.nominal, 3), worst_lo=round(k.worst[0], 3), worst_hi=round(k.worst[1], 3), mean=round(k.mean, 3), usual_lo=round(k.usual[0], 3), usual_hi=round(k.usual[1], 3),
                             below_percent=round(k.below, 3), above_percent=round(k.above, 3), outside_percent=round(k.outside, 3), one_hand_has_one_outside_percent=round(hand_share(k.outside, f['pieces']), 2)))
        for i in (0, 1):
            parts += [dict(q, state=f['states'][i]) for q in stack(f, i).csv_rows()]
    write_csv(os.path.join(HERE, 'made_parts.csv'), table)
    write_csv(os.path.join(OUT, 'made_parts.csv'), full)
    write_csv(os.path.join(OUT, 'made_parts_sizes.csv'), parts)
    pictures(A)
    page(A, table)
    for q in MISSING:
        print('NOT FOUND in the CAD, old size used:', q)
    print(f'{len(F)} features,', sum(x['verdict'] == 'changed in the CAD' for x in table), 'sizes were changed in the CAD')
    return A


# ================================================================ pictures
def pictures(A):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    INK, MUTED, GRID, C1, C2, BAND = '#1f1f1e', '#6b6a66', '#e4e3df', '#eb6834', '#2a78d6', '#eef1f4'
    plt.rcParams.update({'font.size': 9, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.edgecolor': GRID, 'axes.labelcolor': MUTED, 'xtick.color': MUTED, 'ytick.color': INK, 'svg.fonttype': 'none'})
    # 1: how many pieces of 100 miss their need, two bars for each size as the CAD has it now, the worst ones after the coupon on top
    q = sorted(((f, r) for f, r in ((f, (k0, k) if k else r) for f, r, z, k, k0 in A) if r[1].outside > 5), key=lambda x: -x[1][1].outside)
    hi = .52 * len(q) + 1.75
    fig = plt.figure(figsize=(9, hi), facecolor='white')
    fig.text(.03, 1 - .30 / hi, f'{len(A) - len(q)} of {len(A)} sizes come out right after the print coupon, these {len(q)} often do not', fontsize=14, fontweight='bold', va='center')
    fig.text(.03, 1 - .60 / hi, 'Of 100 pieces so many miss the size that their fit needs (shown from 5 up). They need sandpaper or a file.', fontsize=11, color=MUTED, va='center')
    fig.text(.03, 1 - .84 / hi, 'With the sizes that are in the CAD now. Calculated, nothing is measured.', fontsize=11, color=MUTED, va='center')
    for x, t, c in ((.47, 'straight from the printer', '#c4c4c4'), (.74, 'after the print coupon', C2)):
        fig.text(x, 1 - 1.22 / hi, '\u25a0', fontsize=13, color=c, va='center')
        fig.text(x + .022, 1 - 1.22 / hi, t, fontsize=11, va='center')
    ax = fig.add_axes([.47, .10 / hi, .50, 1 - 1.50 / hi])
    for i, (f, r) in enumerate(q):
        for j, c in enumerate(('#c4c4c4', C2)):
            v, y = r[j].outside, -i + .18 - .36 * j
            ax.barh(y, v, .32, color=c)
            ax.text(v + 1.2, y, share(v), va='center', fontsize=10)
        ax.text(-2.5, -i + .17, f['name'].split(',')[0] if len(f['name']) > 40 else f['name'], ha='right', va='center', fontsize=10.5)
        ax.text(-2.5, -i - .19, ('OLGA ' + f['hand'] if f['hand'] != B else 'shared') + ', ' + f['part'], ha='right', va='center', fontsize=9, color=MUTED)
    ax.set_xlim(0, 112), ax.set_ylim(-len(q) + .45, .55)
    ax.axis('off')
    fig.savefig(os.path.join(OUT, 'made_parts_share.png'), dpi=130); plt.close(fig)
    # 2: the changes, before and after
    ch = [(f, r, k) for f, r, z, k, k0 in A if k and f['level'] in ('must', 'should')]
    fig, axs = plt.subplots((len(ch) + 1) // 2, 2, figsize=(10, 2.9 * ((len(ch) + 1) // 2)))
    for ax, (f, r, k) in zip(axs.flat, ch):
        lo, hi = min(r[1].usual[0], k.usual[0]), max(r[1].usual[1], k.usual[1])
        w = hi - lo
        b = np.linspace(lo - .12 * w, hi + .12 * w, 90)
        a0, a1 = max(-9 if f['need'][0] is None else f['need'][0], b[0]), min(9 if f['need'][1] is None else f['need'][1], b[-1])
        ax.axvspan(a0, a1, color=BAND, zorder=0)
        for res, c, n in ((r[1], C1, 'old size'), (k, C2, 'new size')):
            h, _ = np.histogram(res.values, b)
            h = 100 * h / res.samples
            ax.plot((b[1:] + b[:-1]) / 2, h, color=c, lw=2, label=f'{n}: {share(res.outside)} % outside')
        ax.set_title(f"{f['part']}: {f['name']}", fontsize=9, loc='left', color=INK)
        ax.set_yticks([]); ax.set_xlabel('mm, the need is the gray field')
        ax.set_ylim(0, 1.32 * ax.get_ylim()[1]); ax.legend(frameon=False, fontsize=8, loc='upper left')
        for s in ('top', 'right', 'left'):
            ax.spines[s].set_visible(False)
    for ax in list(axs.flat)[len(ch):]:
        ax.axis('off')
    fig.tight_layout(); fig.savefig(os.path.join(OUT, 'made_parts_changes.png'), dpi=130); plt.close(fig)


# ================================================================ page
def page(A, table):
    find = lambda part, name: next(x for x in A if x[0]['part'].startswith(part) and name in x[0]['name'])
    T = []
    w = T.append
    w('# Every made part on its own\n')
    w('> **Status: CAD and design complete, initial prototyping underway.** Everything on this page is calculated, nothing here is measured on our parts.\n')
    w('This page looks at each part that we print or order, feature by feature. Can the way it is made give the size that the fit needs? The limits come from [process.json](process.json), the dimensions from the CAD scripts. '
      'The page is written by [made_parts.py](made_parts.py), so every number in it comes from that calculation. The table with all sizes is [made_parts.csv](made_parts.csv). What we decided from all pages: [README.md](README.md).\n')
    n = {v: sum(x['verdict'] == v for x in table) for v in ('fine', 'fine with a check while building', 'mark on the drawing', 'changed in the CAD')}
    w(f'{len(table)} features: {n["fine"]} are fine, {n["fine with a check while building"]} are fine with a check while building, {n["mark on the drawing"]} need the mark on their metal drawing, and {n["changed in the CAD"]} got a new size because of this page. The CAD has all the new sizes. The tables show both: state 1 and state 2 are calculated with the old size, and the last column says what the new one gives.\n')
    w('## What matters most\n')
    f, r, z, k, _ = find('Knuckle', 'height')
    w(f'1. The Knuckle Seat was 26.5 high, that is 132.5 layers. Our slicer goes up: a test with our own settings gave {f["real"]:.1f}. Then {share(r[1].outside)} of 100 places (four in a hand) are too tight. With 26.4, 132 full layers, it is {share(k.outside)}. Another slicer may round down, 26.4 is right for both.')
    f, r, z, k, _ = find('Inner Arm', 'six-sided')
    w(f'2. The pockets for the steel sleeves of OLGA Link print lying down, no slicer setting corrects that. Floor and roof are whole layers, 7.4 apart, the slanted sides were only 7.25 apart and have steps. {share(r[1].outside)} of 100 sleeves did not go in, up to {share(hand_share(r[1].outside, 6))} of 100 hands needed a file. With 7.35 it is {share(k.outside)} of 100 sleeves. That makes only the slanted sides wider: floor and roof stay where they are, we looked at the machine file of both.')
    f, r, z, k, _ = find('Shells', 'Foot Strip')
    w(f'3. The sheet of the Foot Strips may be 0.15 thicker than drawn, and the pocket left 0.05 for that and the glue. {share(r[1].outside)} of 100 strips stood out. With a pocket 3.15 deep it is {share(k.outside)}. All four strips come from one sheet, so usually all four are too thick or none. [body_foot.md](body_foot.md) allows 0.05 to stand out and has the same change.')
    f, r, z, k, _ = find('Rear Door', 'lug')
    w(f'4. The insert holes in the lugs of the rear door lie in the print, but were drawn 4.0 like upright ones. {share(r[1].outside)} of 100 melted more plastic than the thin lug should take. With 4.1 it is {share(k.outside)}.')
    f, r, z, k, _ = find('Inner Arm', 'bed of the lever')
    w(f'5. The lever plate touched the side wall of its bed in {share(r[1].outside)} of 100 arms. With the wall 0.15 lower, on a full layer, it is {share(k.outside)}.')
    f, r, *_ = find('Cam Disc', 'three countersunk')
    h = find('Hub', 'three countersunk')[1]
    w(f'6. Cam Disc and Hub have a mark of dia 0.1 on their drawings for the place of their three motor screws. Without it the general rule of the shop counts, and {share(r[0].outside)} of 100 cams and {share(h[0].outside)} of 100 hubs have a screw that does not sit right. With the mark it is {share(r[1].outside)} and {share(h[1].outside)}. So send the drawing with the 3D file. Protolabs, another shop, publishes +/-0.05 for holes cut from one side. JLCCNC publishes no figure for the place, so ask before you pay.')
    f, r, *_ = find('Jaw', 'four countersinks')
    w(f'7. The countersinks of the Jaw for the rail blocks have the same mark. Without it {share(r[0].outside)} of 100 groups are too far off, with it {share(r[1].outside)}.')
    f, r, z, k, _ = find('Sector', 'lower end')
    w(f'8. The lower end of the sector of OLGA Iris was only 0.02 thinner than the ring of its bearing. {share(r[1].outside)} of 100 did not fit, nearly all of them were too thick, and up to {share(hand_share(r[1].outside, 3))} of 100 hands needed sandpaper. With {f["new"][0]:.2f} it is {share(k.outside)} of 100 ends and up to {share(hand_share(k.outside, 3))} of 100 hands.')
    f, r, z, k, _ = find('Finger Sleeve', 'hexagon hole')
    w(f'9. The soft sleeve of OLGA Iris sits on a steel core that is up to 0.22 thinner than its name, and TPU comes out up to 0.3 off. The sleeve was stretched by 0.2 only, so {share(r[1].outside)} of 100 sat loose, and nobody can correct that by hand. With a hole of {f["new"][0]:.1f} it is {share(k.outside)}.')
    o = [find(a, b) for a, b in (('Crown', 'seat'), ('Body', 'seat of the 6802'), ('Arm', 'neck in'))]
    old, new = [x[1][1].outside for x in o], [x[3].outside for x in o]
    w(f'10. The two bearing seats and the neck of the arm of OLGA Iris got 0.02 to 0.04 more air. {share(min(old))} to {share(max(old))} of 100 missed their need after the coupon, now it is {share(min(new))} to {share(max(new))}. Sandpaper corrects the rest, see [iris_fits.md](iris_fits.md).\n')
    w('![Share of the pieces outside, for the worst features](results/made_parts_share.png)\n')
    w('The next picture shows the sizes that were changed, with the old and the new size.\n')
    w('![The changes, before and after](results/made_parts_changes.png)\n')
    w('## How the prints lie\n')
    w('- **Heights are whole layers of 0.2.** We sliced eight parts with our own settings and read the heights in the machine file. A height exactly in the middle of a layer went up (Knuckle 26.5 to 26.6, cheek of the shells 6.5 to 6.6), only the Rear Door went down (2.7 to 2.6). So avoid such heights where a fit depends on them.')
    w('- **Upright holes** come out about 0.2 too small. The coupon and the slicer repair that. Do not add it in the CAD as well.')
    w('- **Lying holes** come out between 0.40 smaller and 0.16 larger, the roof sags. No setting repairs that. The figure comes from round holes. A flat roof lies on a whole layer, its side walls are as good as other walls. The lying holes are those of the arms, the lugs of the rear door, the USB side and the board posts of OLGA Rail. Drill, file or sand them.')
    w('- **Elephant foot.** Three fits open on the bed: the insert hole of the Spring Plug (the insert melts the edge away), and the pin holes and the key slot of the Knuckle Seat. Drill the pin holes and cut the ridge of the first layer out of the slot with a knife. Ring, door and shells have a chamfer there.')
    w('- **Thin walls.** The slicer changes the width of its lines, so walls that are not a multiple of 0.42 are closed. The thinnest we looked at are the lip of the front shell (0.95) and the cover of the levers (1.4). They carry nothing.')
    w('- **TPU parts** are 0.3 off at most. All of them are soft and can be trimmed, no change.\n')
    for hand, title in ((L, 'OLGA Link'), (R, 'OLGA Rail'), (I, 'OLGA Iris'), (B, 'parts that hands share')):
        w(f'## All features: {title}\n')
        w('Gap in mm unless the text says otherwise, minus = press. "Usual" holds 99.73 of 100 pieces. State 1 is as printed or as drawn, state 2 after the coupon, the drill or the new mark (see the csv). For groups of screws the number is how far the worst screw is off, minus means that the thread still has play.\n')
        w('| Part | Feature | Need | Drawn | Worst case, state 2 | Usual, state 1 | Usual, state 2 | Outside 1, % | Outside 2, % | Mostly from | Verdict |')
        w('|---|---|---|---|---|---|---|---|---|---|---|')
        for (f, r, z, k, _), x in zip(A, table):
            if f['hand'] != hand:
                continue
            g = lambda q: f'{q[0]:.2f} to {q[1]:.2f}'
            v = x['verdict'] + (f': {f["change"]}, then {share(k.outside)} %' if k and x['verdict'] == 'changed in the CAD' else f': {f["change"]}' if x['verdict'] == 'mark on the drawing' else '')
            w(f"| {f['part']} | {f['name']} | {stack(f, 1).need_text()} | {r[1].nominal:.2f} | {g(r[1].worst)} | {g(r[0].usual)} | {g(r[1].usual)} | {share(r[0].outside)} | {share(r[1].outside)} | {r[1].sensitivity[0][0]} {r[1].sensitivity[0][1]:.0f} % | {v} |")
        w('')
    w('## What the builder has to do\n')
    seen = set()
    for f, r, *_ in A:
        if f['do'] and f['do'] != 'The same.' and f['do'] not in seen:
            seen.add(f['do'])
            w(f"- {f['part']}, {f['name']}. {f['do']}")
    w('')
    w('## What this page leaves out\n')
    w('Sums over several parts are in the pages of the drives, the guides and the foot. The needs are taken from the fit reports in `bom/fit` where there is one, the others are our estimate. '
      'Not looked at one by one: the optional camera mount, the Soft Finger and the 80 mm fingers. [body_foot.md](body_foot.md) has their main fits. Bending and wear are not in it, heat and water only at the knuckle. Shares "per hand" count every place on its own. One printer makes the same error again and again, so it can also be all or none. The limits for printed holes come from other printers and other carbon filaments, so the coupon has the last word.')
    with open(os.path.join(HERE, 'made_parts.md'), 'w', encoding='utf8', newline='\n') as h:
        h.write('\n'.join(T) + '\n')


if __name__ == '__main__':
    main()
