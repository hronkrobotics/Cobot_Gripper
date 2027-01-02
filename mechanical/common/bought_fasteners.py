"""Bought fasteners, our own models drawn from the tables of the standards and from maker drawings. Writes step/<name>.step. Lengths in mm.
    python bought_fasteners.py list                    prints the catalog
    python bought_fasteners.py all                     writes the standard set
    python bought_fasteners.py m5x60_cap m3_nyloc      writes these; any length works, for example m4x14_cap
    python bought_fasteners.py grip                    plain shank and thread length of the standard M5 cap screws
In code:  import bought_fasteners as bf;  bf.make('m4x14_cap') gives a list of solids, bf.info('m4x14_cap') the catalog entry.

Names
    mDxL_cap  ISO 4762     mDxL_csk  ISO 10642, head as sold (DIN 7991 size)     mDxL_low  DIN 7984 (McMaster 93070A)     mDxL_btn  ISO 7380-1     mDxL_set  ISO 4026, flat tip
    mD_nyloc  DIN 985      mD_nut    ISO 4032      mD_washer ISO 7089     shim_dxDxT     tube_dxDxL     standoff_mD_L     dowel_DxL
    insert_mD heat-set insert, McMaster 94459A, insert_mD_long the long one     disc_spring_625 (free) and disc_spring_625_work (pressed to its working height)
Frames
    screws        axis Z, origin on the bearing surface under the head, head toward -Z, shank 0..L toward +Z
                  countersunk: origin on the flat top of the head, all of it toward +Z.  Set screw: origin on the socket end, tip at +L
    other parts   axis Z, from z = 0 upward.  Nyloc: hex face at z = 0, nylon end up.  Insert: flush face at z = 0, goes into the hole toward +Z
                  Disc spring: large edge at z = 0, small edge up
    dowels        axis Z, centred on the origin, chamfered end at +Z (goes in first), plain rounded end at -Z
Threads are smooth: major diameter on screws, tapping diameter (d - pitch) in nuts. A screw in its nut or insert therefore overlaps, on purpose.
"""
import math
import os
import re
import sys

from build123d import Axis, Color, Compound, Edge, Face, Pos, RegularPolygon, SkipClean, Solid, Vector, Wire, export_step, extrude, revolve

HERE = os.path.dirname(os.path.abspath(__file__))
DATE = '2026-12-25'
STEEL, ZINC, BLACK, BRASS, ALU = Color(.60, .61, .63), Color(.74, .75, .77), Color(.13, .13, .14), Color(.80, .65, .30), Color(.80, .81, .83)
NYLON, INOX, SPRING = Color(.20, .38, .75), Color(.68, .69, .71), Color(.30, .31, .34)
RHO = {'steel': 7.85e-3, 'stainless': 7.9e-3, '6061': 2.70e-3, 'brass': 8.5e-3, 'pom': 1.41e-3}
FE = 'https://www.fasteners.eu/standards/'
MC = 'https://www.mcmaster.com/'

# ---------------------------------------------------------------- tables of the standards (pages opened 2026-12-25, links in SRC)
PITCH = {2: .4, 2.5: .45, 3: .5, 4: .7, 5: .8, 6: 1.0, 8: 1.25}
#        dk     k    s    t    r    v    b          ISO 4762: head, height, key, socket depth min, radius under the head min, top edge max, thread length
CAP = {2: (3.8, 2.0, 1.5, 1.0, .1, .2, 16), 2.5: (4.5, 2.5, 2.0, 1.1, .1, .25, 17), 3: (5.5, 3.0, 2.5, 1.3, .1, .3, 18), 4: (7.0, 4.0, 3.0, 2.0, .2, .4, 20),
       5: (8.5, 5.0, 4.0, 2.5, .2, .5, 22), 6: (10.0, 6.0, 5.0, 3.0, .25, .6, 24), 8: (13.0, 8.0, 6.0, 4.0, .4, .8, 28)}
#        dk    k    s    t    r    b                 DIN 7984: same head as McMaster 93070A143 (drawing opened)
LOW = {3: (5.5, 2.0, 2.0, 1.38, .1, 12), 4: (7.0, 2.8, 2.5, 2.18, .2, 14), 5: (8.5, 3.5, 3.0, 2.58, .2, 16), 6: (10.0, 4.0, 4.0, 2.88, .25, 18), 8: (13.0, 5.0, 5.0, 3.62, .4, 22)}
#        dk    k    s    t     b                     head as sold by McMaster 91294A (made to DIN 7991 and ISO 10642): real edge diameter and height, not the larger theoretical ISO cone
#                                                    b = thread length of ISO 10642. M2.5: head and key from the drawing of 91294A035, socket depth is our estimate
CSK = {2.5: (5.0, 1.5, 1.5, .9, 17), 3: (6.0, 1.7, 2.0, 1.1, 18), 4: (8.0, 2.3, 2.5, 1.5, 20), 5: (10.0, 2.8, 3.0, 2.05, 22), 6: (12.0, 3.3, 4.0, 2.25, 24), 8: (16.0, 4.4, 5.0, 3.2, 28)}
#        dk    k     s    t     dome  flat r         ISO 7380-1
BTN = {3: (5.7, 1.65, 2.0, 1.04, 3.7, 2.6, .1), 4: (7.6, 2.2, 2.5, 1.3, 4.6, 3.8, .2), 5: (9.5, 2.75, 3.0, 1.56, 5.75, 5.0, .2), 6: (10.5, 3.3, 4.0, 2.08, 6.15, 6.0, .25),
       8: (14.0, 4.4, 5.0, 2.6, 7.95, 7.7, .4)}
#        s    t    dp                                ISO 4026 / DIN 913
SET = {2: (.9, .8, 1.0), 2.5: (1.3, 1.2, 1.5), 3: (1.5, 1.2, 2.0), 4: (2.0, 1.5, 2.5), 5: (2.5, 2.0, 3.5), 6: (3.0, 2.0, 4.0), 8: (4.0, 3.0, 5.5)}
NYLOC = {3: (5.5, 4.0), 4: (7.0, 5.0), 5: (8.0, 5.0), 6: (10.0, 6.0), 8: (13.0, 8.0)}                                                              # DIN 985: s, h
NUT = {2: (4.0, 1.6, 2.3), 2.5: (5.0, 2.0, 2.9), 3: (5.5, 2.4, 3.45), 4: (7.0, 3.2, 4.6), 5: (8.0, 4.7, 5.75), 6: (10.0, 5.2, 6.75), 8: (13.0, 6.8, 8.75)}   # ISO 4032: s, m, da
WASHER = {2: (2.2, 5.0, .3), 2.5: (2.7, 6.0, .5), 3: (3.2, 7.0, .5), 4: (4.3, 9.0, .8), 5: (5.3, 10.0, 1.0), 6: (6.4, 12.0, 1.6), 8: (8.4, 16.0, 1.6)}      # ISO 7089: d1, d2, h
DOWEL_END = (.13, .195, .15)     # share of the diameter: dome of the chamfered end, 15 degree chamfer, dome of the plain end. From the maker model and drawings (McMaster 91595A440, 91595A104)
STANDOFF = {2.5: 5.0, 3: 5.5, 4: 7.0, 5: 8.0, 6: 10.0}            # across flats. M2.5 and M3: Wurth WA-SSTII as named by RS. M4 and up: usual sizes, check the part you buy
CLEAR = {2: (2.2, 2.4), 2.5: (2.7, 2.9), 3: (3.2, 3.4), 4: (4.3, 4.5), 5: (5.3, 5.5), 6: (6.4, 6.6), 8: (8.4, 9.0)}                                # ISO 273 close, normal
# heat-set inserts: outside d, length, hole max, least plastic thickness, then outline by height: top band end, neck end, second band end, neck end; radii: neck 1, band 2, neck 2, pilot
INSERT = {2.5: (4.72, 3.99, 3.99, 4.75, (.98, 1.44, 2.50, 3.18), (1.94, 2.23, 1.82, 1.955), '94459A768'),
          3: (4.70, 4.30, 4.0, 5.1, (1.35, 1.80, 3.38, 3.80), (1.853, 2.35, 1.853, 1.95), '94459A130'),
          4: (6.30, 4.70, 5.6, 5.5, (1.42, 2.07, 3.63, 4.13), (2.61, 3.15, 2.61, 2.75), '94459A150'),
          5: (7.11, 7.87, 6.4, 8.64, (1.93, 2.92, 5.51, 6.40), (3.023, 3.378, 2.933, 3.162), '94459A775')}
INSERT_LONG = {4: (6.30, 8.20, 5.6, 9.0, (2.48, 3.61, 6.33, 7.20), (2.61, 3.15, 2.61, 2.75), '94459A170')}        # hole, length and price from the table of the shop; the bands are those of the short one, stretched
SPRING_625 = dict(D=15.8, d=8.2, t=.25, h=.55, work=.32, load=22.2)

SRC = {'cap': FE + 'ISO/4762/', 'csk': FE + 'ISO/10642/', 'low': FE + 'DIN/7984/', 'btn': FE + 'ISO/7380/', 'set': FE + 'ISO/4026/', 'nyloc': FE + 'DIN/985/', 'nut': FE + 'ISO/4032/',
       'washer': FE + 'ISO/7089/', 'dowel': FE + 'ISO/8734/', 'shim': 'https://www.aliexpress.com/item/1005002301164770.html', 'tube': MC + '94669A058/', 'insert': MC,
       'disc': MC + '94065K34/', 'standoff': 'not opened, across flats of M2.5 and M3 read in RS listing titles (Wurth WA-SSTII)'}


# ---------------------------------------------------------------- small helpers
def tag(s, name, color):
    s.label, s.color = name, color
    return s


def num(x):
    return f'{x:g}'


def one(s):
    q = s.solids()
    if len(q) != 1:
        raise RuntimeError(f'expected one solid, got {len(q)}')
    return q[0]


def turned(points):
    """solid turned about Z from a closed outline of (r, z). An item ('arc', (r, z) on the arc, (r, z) end) draws an arc from the last point"""
    v = lambda p: Vector(p[0], 0, p[1])
    edges, last = [], points[0]
    for q in list(points[1:]) + [points[0]]:
        if q[0] == 'arc':
            edges.append(Edge.make_three_point_arc(v(last), v(q[1]), v(q[2])))
            last = q[2]
        elif math.dist(last, q) > 1e-6:
            edges.append(Edge.make_line(v(last), v(q)))
            last = q
    return one(revolve(Face(Wire(edges)), Axis.Z, 360, clean=False))


def fillet_arc(c, r, a0, a1):
    """arc item around c from angle a0 to a1 (degrees in the r-z plane)"""
    p = lambda a: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
    return ('arc', p((a0 + a1) / 2), p(a1))


def hexagon(s, z0, h):
    return Pos(0, 0, z0) * extrude(RegularPolygon(s / math.sqrt(3), 6), h)


def socket(s, t, z=0.0):
    """tool for a hex socket, mouth at z, going toward +Z: hex t deep, drill point 120 degrees, small lead-in cone"""
    e, eps = s / math.sqrt(3), .5
    cone = turned([(0, z + t - .01), (s / 2 * .98, z + t - .01), (s / 2 * .98, z + t), (0, z + t + s / 2 * .98 * math.tan(math.radians(30)))])
    mouth = turned([(0, z - eps), (e + .06, z - eps), (e + .06, z), (0, z + (e + .06) * math.tan(math.radians(30)))])
    return one(hexagon(s, z - eps, t + eps) + cone + mouth)


def shank(d, L, z0, full=None):
    """outline points of the outside of a shank from z0 to the tip; an extra edge marks where the thread starts"""
    c = min(.61343 * PITCH[d], L / 4)
    out = [(d / 2, z0)]
    if full is not None and full > z0:
        out.append((d / 2, full))
    return out + [(d / 2, L - c), (d / 2 - c, L), (0, L)]


def grip(d, L, kind='cap'):
    """(plain shank for sure, thread certainly complete from here on) under the head of a bolt; (0, 0) when threaded to the head"""
    b = {'cap': CAP, 'low': LOW, 'csk': CSK}[kind][d][{'cap': 6, 'low': 5, 'csk': 4}[kind]]
    lg = L - b
    ls = lg - 5 * PITCH[d]
    return (round(ls, 2), round(lg, 2)) if ls >= 2 else (0.0, 0.0)


# ---------------------------------------------------------------- screws
def _head_screw(d, L, dk, k, s, t, r, v, full, name, color):
    rr = dk / 2
    pts = [(0, -k), (rr - v, -k), fillet_arc((rr - v, -k + v), v, -90, 0), (rr, -.15), (rr - .15, 0), (d / 2 + r, 0), fillet_arc((d / 2 + r, r), r, -90, -180)]
    with SkipClean():                                                      # keeps the edge that marks the start of the thread
        b = one(turned(pts + shank(d, L, r, full)) - socket(s, t, -k))
    return [tag(b, name, color)]


def cap(d, L):
    dk, k, s, t, r, v, b = CAP[d]
    return _head_screw(d, L, dk, k, s, t, r, v, grip(d, L)[1] or None, f'M{num(d)} x {num(L)} socket head', BLACK)


def low(d, L):
    dk, k, s, t, r, b = LOW[d]
    return _head_screw(d, L, dk, k, s, t, r, .05 * d, grip(d, L, 'low')[1] or None, f'M{num(d)} x {num(L)} low head', BLACK)


def csk(d, L):
    dk, k, s, t, b = CSK[d]
    land = k - (dk - d) / 2
    pts = [(0, 0), (dk / 2, 0), (dk / 2, land)] + shank(d, L, k, grip(d, L, 'csk')[1] or None)
    return [tag(one(turned(pts) - socket(s, t)), f'M{num(d)} x {num(L)} countersunk', BLACK)]


def btn(d, L):
    dk, k, s, t, R, flat, r = BTN[d]
    a, b = (flat / 2, -k), (dk / 2, 0)                                     # dome of radius R through the rim of the flat and the edge of the head
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    h = math.dist(a, b)
    n = ((b[1] - a[1]) / h, -(b[0] - a[0]) / h)                            # outward normal (+r, -z)
    f = R - math.sqrt(R * R - h * h / 4)
    pts = [(0, -k), a, ('arc', (m[0] + n[0] * f, m[1] + n[1] * f), b), (d / 2 + r, 0), fillet_arc((d / 2 + r, r), r, -90, -180)] + shank(d, L, r)
    return [tag(one(turned(pts) - socket(s, t, -k)), f'M{num(d)} x {num(L)} button head', BLACK)]


def set_screw(d, L):
    s, t, dp = SET[d]
    c, e = (d - dp) / 2, .61343 * PITCH[d]
    pts = [(0, 0), (d / 2 - e, 0), (d / 2, e), (d / 2, L - c), (dp / 2, L), (0, L)]
    return [tag(one(turned(pts) - socket(s, min(t, L * .55))), f'M{num(d)} x {num(L)} set screw', BLACK)]


# ---------------------------------------------------------------- nuts, washers, tubes
def _hex_body(s, h, both=True):
    """hexagon with 30 degree corner chamfers at the bottom, and at the top when both"""
    e, q = s / math.sqrt(3) + .01, math.tan(math.radians(30))
    c, f = s / 2 * .97, 0
    z = (e - c) * q
    env = [(0, 0), (c, 0), (e, z)] + ([(e, h - z), (c, h)] if both else [(e, h)]) + [(0, h)]
    return hexagon(s, 0, h) & turned(env)


def _bore(d, h, da, top=True):
    r = (d - PITCH[d]) / 2
    c = da / 2 - r
    out = [(0, -1), (da / 2, -1), (da / 2, 0), (r, c)]
    return turned(out + ([(r, h - c), (da / 2, h), (da / 2, h + 1), (0, h + 1)] if top else [(r, h + 1), (0, h + 1)]))


def nut(d):
    s, m, da = NUT[d]
    return [tag(one(_hex_body(s, m) - _bore(d, m, da)), f'M{num(d)} nut', ZINC)]


def flange_nut(d):
    """DIN 6923 / ISO 4161, flange at the bottom. M5 as McMaster 90374A111: 8 across flats, 5 high, flange 11.8. Rim 1.0 thick (least of the standard), then a cone up to the hexagon"""
    s, m, dc, c, z = {5: (8.0, 5.0, 11.8, 1.0, 2.5)}[d]
    r = .35                                                                # soft edge under the flange: it lies flat on a ring of about 11.1
    rim = turned([(0, 0), (dc / 2 - r, 0), (dc / 2, r), (dc / 2, c), (s / 2, z), (0, z)])
    return [tag(one(_hex_body(s, m) + rim - _bore(d, m, 5.75)), f'M{num(d)} flange nut', ZINC)]


def nyloc(d):
    """hex part and collar in the proportions of the maker model of the M5 nut (McMaster 90576A104): hex 0.834 of the height, round collar above"""
    s, h = NYLOC[d]
    hw = round(.834 * h, 2)
    R, w = h - hw, s / 2 - d / 2                                           # collar radius, wall
    ro, rg = d / 2 + .07, d / 2 + .53 * w                                  # opening, outside of the nylon ring
    z0, z1 = h - .27 * h, h - .07 * h                                      # nylon ring from, to
    collar = turned([(0, hw - .2), (s / 2 - .02, hw - .2), (s / 2 - .02, hw), fillet_arc((s / 2 - .02 - R, hw), R, 0, 90), (0, h)])
    room = turned([(0, z0), (rg, z0), (rg, z1), (ro, z1), (ro, h + 1), (0, h + 1)])
    body = one(one(_hex_body(s, hw) + collar) - _bore(d, h, NUT[d][2], False) - room)
    ring = turned([(d / 2 * .92, z0), (rg, z0), (rg, z1), (d / 2 * .92, z1)])
    return [tag(body, f'M{num(d)} locknut', ZINC), tag(ring, 'Nylon ring', NYLON)]


def ring(d1, d2, h, name, color, c=0.0):
    a, b = d1 / 2, d2 / 2
    pts = [(a, 0), (b, 0), (b, h), (a, h)] if not c else [(a + c, 0), (b - c, 0), (b, c), (b, h - c), (b - c, h), (a + c, h), (a, h - c), (a, c)]
    return [tag(turned(pts), name, color)]


def washer(d):
    return ring(*WASHER[d], f'M{num(d)} washer', ZINC)


def standoff(d, L):
    s, r, da = STANDOFF[d], (d - PITCH[d]) / 2, d / 2 + .15
    c, deep = da - r, 2.5 * d
    b = _hex_body(s, L)
    if L <= 2 * deep + 2:
        b -= _bore(d, L, 2 * da)
    else:
        tip = r * math.tan(math.radians(31))
        lo = turned([(0, -1), (da, -1), (da, 0), (r, c), (r, deep), (0, deep + tip)])
        hi = turned([(0, L - deep - tip), (r, L - deep), (r, L - c), (da, L), (da, L + 1), (0, L + 1)])
        b = b - lo - hi
    return [tag(one(b), f'M{num(d)} x {num(L)} standoff', ZINC)]


def dowel(D, L):
    """real ends of a hardened pin (ISO 8734): chamfer and dome at +Z, dome only at -Z. The length goes over the domes"""
    r, h = D / 2, L / 2
    a, c, b = (q * D for q in DOWEL_END)
    x = r - c * math.tan(math.radians(15))

    def dome(rb, zb, zt):                                                  # arc item from the edge (rb, zb) to the centre (0, zt)
        t = abs(zt - zb)
        R = (rb * rb + t * t) / (2 * t)
        up, m = (1 if zt > zb else -1), rb / 2
        return ('arc', (m, zt - up * (R - math.sqrt(R * R - m * m))), (0, zt))
    pts = [(0, -h), ('arc', dome(r, -h + b, -h)[1], (r, -h + b)), (r, h - a - c), (x, h - a), dome(x, h - a, h)]
    return [tag(turned(pts), f'Dowel {num(D)} x {num(L)}', STEEL)]


# ---------------------------------------------------------------- insert and disc spring
def _knurl(r, z0, z1, turn, depth, width, teeth=12):
    """band with slanted V grooves, a light stand-in for the real knurl: outside size is exact. width: share of the rim taken by the grooves"""
    h, w = z1 - z0, math.pi / teeth * width
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        pts += [(r * 1.03 * math.cos(a - w), r * 1.03 * math.sin(a - w)), ((r - depth) * math.cos(a), (r - depth) * math.sin(a)), (r * 1.03 * math.cos(a + w), r * 1.03 * math.sin(a + w))]
    f = Face(Wire.make_polygon([Vector(*q) for q in pts], close=True))
    star = Pos(0, 0, z0) * Solid.extrude_linear_with_rotation(f, Vector(0, 0, 0), Vector(0, 0, h), turn)
    c = .1
    return star & turned([(0, z0), (r - c, z0), (r, z0 + c), (r, z1 - c), (r - c, z1), (0, z1)])


def insert(d, long=False):
    D, L, hole, thick, z, q, pn = (INSERT_LONG if long else INSERT)[d]
    r, da = (d - PITCH[d]) / 2, d / 2 + .25
    turn = lambda R, h: math.degrees(math.tan(math.radians(30)) * h / R)
    b = turned([(0, 0), (q[0], 0), (q[0], z[1]), (q[2], z[1]), (q[2], z[3]), (q[3], z[3]), (q[3], L - .1), (q[3] - .1, L), (0, L)])
    coarse = d in (3, 4)                                                    # deep teeth on these two, fine knurl on M2.5 and M5 (seen on the maker drawings)
    g = lambda R: (.92 * (R - q[0]), .9) if coarse else (.11 * R, .55)
    b = b + _knurl(D / 2, 0, z[0], turn(D / 2, z[0]), *g(D / 2)) + _knurl(q[1], z[1], z[2], -turn(q[1], z[2] - z[1]), *g(q[1]))
    b = one(b) - _bore(d, L, 2 * da)
    return [tag(one(b), f'M{num(d)} heat-set insert', BRASS)]


def disc_spring(height):
    p = SPRING_625
    rise, a, b = height - p['t'], p['D'] / 2, p['d'] / 2
    return [tag(turned([(a, 0), (a, p['t']), (b, rise + p['t']), (b, rise)]), 'Disc spring for 625', SPRING)]


# ---------------------------------------------------------------- names
_N = r'(\d+(?:\.\d+)?)'
_SCREW = re.compile(f'^m{_N}x{_N}_(cap|csk|low|btn|set)$')
_SIMPLE = re.compile(f'^m{_N}_(nyloc|nut|washer)$')
_RING = re.compile(f'^(shim|tube)_{_N}x{_N}x{_N}$')
_FN = {'cap': cap, 'csk': csk, 'low': low, 'btn': btn, 'set': set_screw, 'nyloc': nyloc, 'nut': nut, 'washer': washer}
_TAB = {'cap': CAP, 'csk': CSK, 'low': LOW, 'btn': BTN, 'set': SET, 'nyloc': NYLOC, 'nut': NUT, 'washer': WASHER}


def parse(name):
    """(kind, sizes) or an error that says what is possible"""
    n = lambda x: int(float(x)) if float(x) == int(float(x)) else float(x)
    kind, a = None, None
    if m := _SCREW.match(name):
        kind, a = m[3], (n(m[1]), n(m[2]))
        if a[1] < 2 * PITCH.get(a[0], 0) + (CSK[a[0]][1] if kind == 'csk' and a[0] in CSK else 0):
            raise ValueError(f'{name}: too short')
    elif m := _SIMPLE.match(name):
        kind, a = m[2], (n(m[1]),)
    elif m := _RING.match(name):
        kind, a = m[1], (n(m[2]), n(m[3]), n(m[4]))
        if a[0] >= a[1]:
            raise ValueError(f'{name}: inside diameter comes first')
    elif m := re.match(f'^standoff_m{_N}_{_N}$', name):
        kind, a = 'standoff', (n(m[1]), n(m[2]))
    elif m := re.match(f'^dowel_{_N}x{_N}$', name):
        kind, a = 'dowel', (n(m[1]), n(m[2]))
    elif m := re.match(f'^insert_m{_N}$', name):
        kind, a = 'insert', (n(m[1]),)
    elif m := re.match(f'^insert_m{_N}_long$', name):
        kind, a = 'insert', (n(m[1]), True)
    elif name in ('disc_spring_625', 'disc_spring_625_work'):
        kind, a = 'disc', (SPRING_625['work' if name.endswith('work') else 'h'],)
    if kind is None:
        raise ValueError(f'{name}: unknown name, see the top of bought_fasteners.py')
    t = {**_TAB, 'standoff': STANDOFF, 'insert': INSERT_LONG if a[1:] else INSERT}.get(kind)
    if t is not None and a[0] not in t:
        raise ValueError(f'{name}: {kind} exists for M' + ', M'.join(num(q) for q in t))
    return kind, a


def make(name):
    """list of solids with label and colour"""
    kind, a = parse(name)
    if kind in _FN:
        return _FN[kind](*a)
    if kind == 'shim':
        return ring(*a, f'Shim {num(a[0])} x {num(a[1])} x {num(a[2])}', INOX)
    if kind == 'tube':
        return ring(*a, f'Tube {num(a[0])} x {num(a[1])} x {num(a[2])}', ALU, .15)
    return {'standoff': standoff, 'dowel': dowel, 'insert': insert, 'disc': disc_spring}[kind](*a)


# ---------------------------------------------------------------- catalog
def _mc(pn, price, pack, stock='In stock'):
    return dict(supplier='McMaster-Carr', part_number=pn, link=MC + pn + '/', price=price, currency='USD', pack=pack, stock=stock, date=DATE)


def _dk(pn, mpn, link, price, pack, stock):
    return dict(supplier='DigiKey.ca', part_number=pn, maker_part=mpn, link='https://www.digikey.ca/en/products/detail/bfirst-industrial/' + link, price=price, currency='CAD', pack=pack,
                stock=stock, date=DATE)


ALI_SHIP = {'1005006427526156': 'C$12.45', '1005012433785334': 'free over C$10.00', '1005002301164770': 'free over C$10.00', '1005005909005201': 'C$4.79, free over C$12.72',
            '1005003729421711': 'C$3.99, free over C$13.19'}                # shipping to Canada as shown on the page, per order


def _ali(item, option, price, pack, stock):
    return dict(supplier='AliExpress', part_number=item, option=option, link=f'https://www.aliexpress.com/item/{item}.html', price=price, currency='CAD', pack=pack, stock=stock,
                shipping=ALI_SHIP.get(item, 'not seen'), date=DATE)


def _s88(option, price, pack, stock):                                     # class 8.8 cap screws, threaded to the head
    return _ali('1005012433785334', option + ', class 8.8', price, pack, stock)


def _pin(option, price, pack, stock):                                     # soft 304 stainless, not hardened
    return _ali('1005003729421711', option + ', 304 stainless, not hardened', price, pack, stock)


BUY = {
    'm2.5x6_cap': [_mc('91290A101', 11.81, 50)],
    'm2.5x8_cap': [_mc('91290A102', 12.30, 50)],                             # not 91290A006 and A007: page and drawing show a 1.5 mm key, not the 2 mm of ISO 4762
    'm2.5x10_cap': [_mc('91290A103', 11.58, 50)],
    'm2.5x8_csk': [_mc('91294A035', 8.05, 25)],
    'm3x6_cap': [_mc('91290A111', 11.59, 100), _s88('M3 40pcs, 6mm', 3.18, 40, '7985 available')],
    'm3x8_cap': [_mc('91290A400', 6.48, 100), _s88('M3 40pcs, 8mm', 3.25, 40, '7985 available')],
    'm3x10_cap': [_mc('91290A115', 13.23, 100), _s88('M3 40pcs, 10mm', 3.39, 40, '7990 available')],
    'm3x12_cap': [_mc('91290A500', 5.87, 100), _s88('M3 40pcs, 12mm', 3.72, 40, '7995 available')],
    'm3x16_cap': [_mc('91290A120', 12.22, 100), _s88('M3 40pcs, 16mm', 4.05, 40, '7999 available')],
    'm3x20_cap': [_mc('91290A123', 14.47, 100), _s88('M3 40pcs, 20mm', 4.43, 40, '7996 available')],
    'm3x8_csk': [_mc('91294A128', 5.82, 100)],
    'm3x10_csk': [_mc('91294A130', 6.36, 100)],
    'm4x8_cap': [_mc('91290A140', 13.24, 100), _s88('M4 20pcs, 8mm', 3.01, 20, '7996 available')],
    'm4x10_cap': [_mc('91290A144', 13.55, 100), _s88('M4 20pcs, 10mm', 3.59, 20, '7992 available')],
    'm4x12_cap': [_mc('91290A148', 12.30, 100), _s88('M4 20pcs, 12mm', 3.59, 20, '7989 available')],
    'm4x16_cap': [_mc('91290A154', 13.72, 100), _s88('M4 20pcs, 16mm', 3.89, 20, '7998 available')],
    'm4x20_cap': [_mc('91290A168', 14.47, 100), _s88('M4 20pcs, 20mm', 4.15, 20, '7994 available')],
    'm4x10_csk': [_mc('91294A190', 6.38, 100)],
    'm4x12_csk': [_mc('91294A192', 6.38, 100)],
    'm5x12_cap': [_mc('91290A228', 16.36, 100), _s88('M5 10pcs, 12mm', 3.49, 10, '7990 available')],
    'm5x16_cap': [_mc('91290A232', 17.27, 100), _s88('M5 10pcs, 16mm', 3.89, 10, '7994 available')],
    'm5x20_cap': [_mc('91290A242', 17.51, 100), _s88('M5 10pcs, 20mm', 3.91, 10, '7992 available')],
    'm5x35_cap': [_mc('91290A661', 7.44, 50), _ali('1005006427526156', '20Pieces M5x35 Half, class 12.9', 3.00, 20, '995 available')],
    'm5x45_cap': [_mc('91290A260', 17.01, 50), _ali('1005006427526156', '20Pieces M5x45 Half, class 12.9', 3.29, 20, '976 available')],
    'm5x60_cap': [_mc('91290A268', 7.86, 25), _ali('1005006427526156', '10Pieces 5x60 Half, class 12.9', 2.85, 10, '993 available')],
    'm6x12_low': [_mc('93070A143', 15.56, 50)],
    'm3_nyloc': [_mc('90576A102', 4.88, 100), _ali('1005005909005201', 'M3 (25pcs)(Custom), black carbon steel, class not stated', 1.17, 25, 'stock count not seen')],
    'm4_nyloc': [_mc('90576A103', 5.88, 100), _ali('1005005909005201', 'M4 (25pcs)(Custom), black carbon steel, class not stated', 2.09, 25, 'stock count not seen')],
    'm5_nyloc': [_mc('90576A104', 4.04, 100), _ali('1005005909005201', 'M5 (25pcs)(Custom), black carbon steel, class not stated', 2.49, 25, 'stock count not seen')],
    'm3_washer': [_dk('H767-ND', 'MFWZ 003', 'MFWZ-003/274978', 3.10, 100, 'In-Stock: 36,621')],
    'm4_washer': [_dk('H768-ND', 'MFWZ 004', 'MFWZ-004/274979', 2.17, 100, 'In-Stock: 1,263')],
    'm5_washer': [_dk('H769-ND', 'MFWZ 005', 'MFWZ-005/274980', 1.65, 100, 'In-Stock: 677')],
    'shim_5x8x0.5': [_ali('1005002301164770', 'M5x8xThick 50pcs, 0.5mm thick', 4.73, 50, 'can be ordered, count not seen')],
    'shim_5x8x0.3': [_ali('1005002301164770', 'M5x8xThick 50pcs, 0.3mm thick', 4.24, 50, 'can be ordered, count not seen')],
    'tube_5.3x8x16': [_mc('94669A058', 2.55, 1)],
    'dowel_3x8': [_mc('91595A104', 18.73, 100), _pin('M3 x10pcs, 8mm', 1.68, 10, '9545 available')],
    'dowel_3x12': [_mc('91595A112', 11.34, 50), _pin('M3 x10pcs, 12mm', 1.84, 10, '9625 available')],
    'dowel_4x12': [_mc('91595A155', 13.49, 50), _pin('M4 x10pcs, 12mm', 2.24, 10, '9838 available')],
    'dowel_5x20': [_mc('91595A356', 10.88, 25), _pin('M5 x5pcs, 20mm', 2.37, 5, '9641 available')],
    'dowel_6x12': [_mc('91595A440', 12.37, 25), _pin('M6 x5pcs, 12mm', 2.17, 5, '9924 available')],
    'insert_m2.5': [_mc('94459A768', 8.18, 25, 'Delivers in up to 7 weeks')],
    'insert_m3': [_mc('94459A130', 10.91, 50)],
    'insert_m4': [_mc('94459A150', 10.82, 50)],
    'insert_m4_long': [_mc('94459A170', 12.09, 50)],
    'insert_m5': [_mc('94459A775', 6.82, 25)],
    'disc_spring_625': [_mc('94065K34', 5.63, 10)],
    'disc_spring_625_work': [_mc('94065K34', 5.63, 10)],
}
STANDARD = [n for n in BUY if n != 'insert_m2.5']


def _mass(kind, a, solids):
    """grams from the volume. Threaded lengths are counted at the pitch diameter, because the model draws them at the major diameter"""
    v = sum(s.volume for s in solids)
    if kind in ('nyloc', 'nut', 'insert'):                                 # thread counted at the pitch diameter here too
        d, h = a[0], {'nyloc': lambda: .73 * NYLOC[a[0]][1], 'nut': lambda: NUT[a[0]][1], 'insert': lambda: (INSERT_LONG if a[1:] else INSERT)[a[0]][1]}[kind]()
        cut = h * math.pi / 4 * ((d - .64952 * PITCH[d]) ** 2 - (d - PITCH[d]) ** 2)
        if kind != 'nyloc':
            return (v - cut) * RHO['brass' if kind == 'insert' else 'steel']
        return (solids[0].volume - cut) * RHO['steel'] + solids[1].volume * 1.14e-3
    if kind in ('cap', 'csk', 'low', 'btn', 'set'):
        d, L = a
        full = grip(d, L, kind)[1] if kind in ('cap', 'low', 'csk') else 0
        start = full or (CSK[d][1] if kind == 'csk' else 0)
        d2 = d - .64952 * PITCH[d]
        v -= (L - start) * math.pi / 4 * (d * d - d2 * d2)
    return v * RHO[{'tube': '6061', 'insert': 'brass', 'shim': 'stainless'}.get(kind, 'steel')]


def info(name, solids=None):
    """catalog entry of any name; buying lines exist for the standard set only"""
    kind, a = parse(name)
    e = dict(mat={'tube': '6061', 'insert': 'brass', 'shim': 'stainless'}.get(kind, 'steel'), source=SRC[kind], buy=BUY.get(name, []))
    M = f'M{num(a[0])}'
    if kind in ('cap', 'csk', 'low', 'btn', 'set'):
        d, L = a
        std = {'cap': 'ISO 4762 socket head cap screw', 'csk': 'ISO 10642 countersunk socket screw, head of DIN 7991 size', 'low': 'DIN 7984 low socket head screw', 'btn': 'ISO 7380-1 button head screw',
               'set': 'ISO 4026 set screw, flat tip'}[kind]
        cls = {'cap': ', class 12.9', 'csk': ', class 10.9', 'low': ', class 8.8'}.get(kind, '')
        e['what'] = f'{M} x {num(L)} {std}{cls}'
        if kind == 'set':
            e['dims'] = f'length {num(L)}, {num(SET[d][0])} mm key, tip {num(SET[d][2])}'
        else:
            t = _TAB[kind][d]
            e['dims'] = f'head {num(t[0])} x {num(t[1])}, {num(t[2])} mm key, length {num(L)}' + (' over all' if kind == 'csk' else ' under the head')
        if kind in ('cap', 'low'):
            ls, lg = grip(d, L, kind)
            e['grip'] = dict(plain_for_sure=ls, thread_from=lg)
            e['dims'] += f', plain shank at least {num(ls)}, full thread from {num(lg)} to the tip' if lg else ', threaded to the head'
        if kind == 'csk':
            e['source'] += ', head size from ' + (BUY[name][0]['link'] if name in BUY else MC + '91294A192/ and its family')
        if name == 'm2.5x8_csk':
            e['source'] = MC + '91294A035/ (drawing: 5 x 1.5 head, 1.5 mm key, 90 degrees). Socket depth is an estimate'
        if name == 'm6x12_low':
            e['source'] += ' and ' + MC + '93070A143/'
    elif kind == 'nyloc':
        e.update(what=f'{M} nylon insert locknut, DIN 985, class 8, zinc', dims=f'{num(NYLOC[a[0]][0])} across flats, {num(NYLOC[a[0]][1])} high')
        e['source'] += ', collar shape from ' + MC + '90576A104/'
    elif kind == 'nut':
        e.update(what=f'{M} hex nut, ISO 4032', dims=f'{num(NUT[a[0]][0])} across flats, {num(NUT[a[0]][1])} high')
    elif kind == 'washer':
        w = WASHER[a[0]]
        e.update(what=f'{M} washer, ISO 7089, zinc', dims=f'{num(w[0])} inside, {num(w[1])} outside, {num(w[2])} thick')
    elif kind in ('shim', 'tube'):
        e.update(what=('Shim washer, 304 stainless' if kind == 'shim' else 'Aluminium spacer tube'), dims=f'{num(a[0])} inside, {num(a[1])} outside, {num(a[2])} ' + ('thick' if kind == 'shim' else 'long'))
        if name == 'tube_5.3x8x16':
            e['dims'] += ', outside and length +/-0.13, inside +0.3 (from the datasheet)'
    elif kind == 'standoff':
        e.update(what=f'{M} hex standoff, female both ends', dims=f'{num(STANDOFF[a[0]])} across flats, {num(a[1])} long')
    elif kind == 'dowel':
        e['source'] += ', shape of the ends from ' + MC + '91595A440/'
        e.update(what='Hardened dowel pin, ISO 8734, m6', dims=f'{num(a[0])} x {num(a[1])} over the domes, full diameter over {num(round(a[1] - sum(DOWEL_END) * a[0], 2))}, chamfered end at +Z, drawn at nominal diameter' + ({3: ', real +0.002 to +0.008', 4: ', real +0.004 to +0.012', 5: ', real +0.004 to +0.012', 6: ', real +0.004 to +0.012'}.get(a[0], '')))
    elif kind == 'insert':
        D, L, hole, thick, _, _, pn = (INSERT_LONG if a[1:] else INSERT)[a[0]]
        e.update(what=f'{M} heat-set insert, brass', dims=f'{num(D)} outside, {num(L)} long, hole {num(hole)} at most, plastic at least {num(thick)} thick', source=MC + pn + '/ (drawing)')
    elif kind == 'disc':
        p = SPRING_625
        e.update(what='Disc spring for a 625 bearing' + (', drawn pressed to its working height' if name.endswith('work') else ', free'),
                 dims=f"{num(p['d'])} inside, {num(p['D'])} outside, {num(p['t'])} thick, {num(a[0])} high. Free {num(p['h'])}, {num(p['load'])} N (5 lb) at {num(p['work'])}")
    e['g'] = round(_mass(kind, a, solids or make(name)), 3)
    e['g_from'] = 'calculated, volume times density'
    return e


class _Catalog(dict):
    """entries are worked out when they are first read; names outside the standard set work too"""
    def __missing__(self, name):
        self[name] = info(name)
        return self[name]

    def __contains__(self, name):
        return name in BUY or dict.__contains__(self, name)

    def __iter__(self):
        return iter(list(BUY) + [k for k in dict.keys(self) if k not in BUY])

    def __len__(self):
        return len(list(iter(self)))

    def get(self, name, default=None):
        return self[name] if name in self else default

    def keys(self):
        return list(iter(self))

    def items(self):
        return [(k, self[k]) for k in self]

    def values(self):
        return [self[k] for k in self]


CATALOG = _Catalog()


def write(name):
    c = Compound(label=name, children=make(name))
    d = os.path.join(HERE, 'step')
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, name + '.step')
    export_step(c, f)
    bb, so = c.bounding_box(), c.solids()
    print(f'{name:22s} solids {len(so)}  faces {len(c.faces()):3d}  valid {all(s.is_valid for s in so)}  vol {sum(s.volume for s in so):8.2f}  box',
          [round(v, 3) for v in (*bb.min, *bb.max)], flush=True)
    return f


def main(args):
    if not args:
        print(__doc__)
    elif args == ['list']:
        for n, e in CATALOG.items():
            print(f"{n}: {e['what']}. {e['dims']}. {e['g']} g ({e['g_from']}), {e['mat']}. {e['source']}")
            for b in e['buy']:
                print(f"    {b['supplier']} {b['part_number']}  {b.get('option', '')}  {b['price']:.2f} {b['currency']} per {b['pack']}  {b['stock']}" + (f"  shipping {b['shipping']}" if 'shipping' in b else '') + f"  {b['link']}  {b['date']}")
    elif args == ['grip']:
        for n in STANDARD:
            if n.startswith('m5x') and n.endswith('_cap'):
                ls, lg = grip(*parse(n)[1])
                print(f'{n:10s} ' + (f'plain shank at least {ls:g}, full thread from {lg:g} (nut must seat at or past it), thread {parse(n)[1][1] - lg:g} long' if lg else 'threaded to the head'))
    else:
        for n in (STANDARD if args == ['all'] else args):
            write(n)


if __name__ == '__main__':
    main(sys.argv[1:])
