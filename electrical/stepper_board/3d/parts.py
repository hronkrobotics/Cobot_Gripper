"""True-size shapes of the parts on the controller board, drawn from the makers' drawings (links in README.md).

A builder returns a list of bodies in the footprint frame of ../design/shapes.py: millimetres, pin 1 at the origin, y up,
z = 0 on the component side of the board. shape(package, value) picks the builder, use(1) switches to the largest sizes
the makers allow (only for the second clearance check). Soldered wire legs are cut 1.5 mm below the board.
"""
import math
import re

from build123d import Axis, Edge, Face, Plane, Solid, Vector, Wire

P = 2.54             # hole pitch
T = 1.6              # board thickness
CUT = -T - 1.5       # end of a hand-cut leg
LIFT = 0.05          # air under parts that lie on the board

BLACK, WHITE, CREAM, STEEL = (.09, .09, .10), (.95, .95, .93), (.92, .90, .81), (.70, .71, .73)
TIN, SOLDER, GOLD, BRASS = (.80, .81, .82), (.74, .75, .77), (.86, .71, .36), (.79, .63, .30)
METAL = (STEEL, TIN, SOLDER, GOLD, BRASS)
TAN, OCHRE, YELLOW, RED, RUBBER, SLEEVE = (.85, .74, .56), (.78, .52, .16), (.90, .70, .18), (.80, .07, .07), (.13, .13, .13), (.17, .13, .12)
CODE = [(.05, .05, .05), (.40, .22, .10), (.78, .08, .08), (.93, .45, .08), (.95, .83, .10), (.10, .52, .20), (.10, .25, .70), (.48, .20, .60), (.50, .50, .50), (.96, .96, .96)]

# part: (middle of the maker's range, largest size), mm
SIZES = {
    "socket": (dict(h=8.50, over=0.50), dict(h=8.75, over=0.85)),                             # length = 2.54 n + over
    "R":      (dict(L=6.0, D=2.3, d=.55), dict(L=6.3, D=2.6, d=.63)),
    "DO-41":  (dict(L=4.7, D=2.35, d=.78), dict(L=5.2, D=2.7, d=.86)),
    "DO-15":  (dict(L=6.7, D=3.1, d=.78), dict(L=7.6, D=3.6, d=.86)),
    "cap":    (dict(D=10.0, H=16.0, d=.60), dict(D=10.5, H=17.5, d=.65)),
    "dip":    (dict(L=9.6, W=6.35, top=8.31), dict(L=10.16, W=6.60, top=9.58)),
    "dipsock": (dict(L=10.16,), dict(L=10.36,)),
    "sip":    (dict(g=0.0), dict(g=0.25)),                                                    # grows this much on every side
    "switch": (dict(W=6.0, h=3.4, top=4.3), dict(W=6.2, h=3.6, top=4.5)),
    "led":    (dict(F=3.2, D=2.9, L=4.4), dict(F=3.35, D=3.05, L=4.7)),
}
_which = 0


def use(largest):
    global _which
    _which = 1 if largest else 0


def size(kind):
    return SIZES[kind][_which]


class Body:
    """one solid: name, solid, colour, paint = [(test on the middle of a face, colour)] for printed faces,
    faces = {face index: colour} instead of paint when the solid comes from a maker's model"""
    def __init__(self, name, solid, colour, paint=(), faces=None):
        self.name, self.solid, self.colour, self.paint, self.faces = name, solid, colour, list(paint), faces


# --------------------------------------------------------------------------- tools
def one(s):
    s = s if isinstance(s, Solid) else s.solids()
    if not isinstance(s, Solid):
        if len(s) != 1:
            raise ValueError("%d solids where one was expected" % len(s))
        s = s[0]
    return s if s.volume > 0 else Solid(s.wrapped.Reversed())


def cut(a, *tools):
    return one(a.cut(*tools))


def fuse(a, *more):
    return one(a.fuse(*more))


def both(a, b):
    return one(a.intersect(b))


def box(x0, x1, y0, y1, z0, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0, Plane((x0, y0, z0)))


def cyl(x, y, z0, z1, r):
    return Solid.make_cylinder(r, z1 - z0, Plane((x, y, z0)))


def slab(plane, pts, a, b):
    """polygon drawn on 'xy', 'xz' or 'yz', reaching from a to b along the third axis"""
    at = {"xy": lambda u, v: (u, v, a), "xz": lambda u, v: (u, a, v), "yz": lambda u, v: (a, u, v)}[plane]
    d = {"xy": (0, 0, b - a), "xz": (0, b - a, 0), "yz": (b - a, 0, 0)}[plane]
    return one(Solid.extrude(Face(Wire.make_polygon([at(*p) for p in pts])), Vector(*d)))


def turn(profile, at, axis=(1, 0, 0)):
    """solid of revolution, profile = [(radius, way along the axis), ...]. A point on a straight line splits the face, for colour bands"""
    pl = Plane(origin=at, z_dir=axis)
    f = Face(Wire.make_polygon([pl.from_local_coords((r, 0, h)) for r, h in profile]))
    return one(Solid.revolve(f, 360, Axis(at, axis)))


def bent(pts, r):
    """line through the points with corners rounded to radius r"""
    p, out = [Vector(*q) for q in pts], []
    a = p[0]
    for i in range(1, len(p) - 1):
        u, v = (p[i - 1] - p[i]).normalized(), (p[i + 1] - p[i]).normalized()
        half = math.radians(u.get_angle(v)) / 2
        s, e = p[i] + u * (r / math.tan(half)), p[i] + v * (r / math.tan(half))
        m = p[i] + (u + v).normalized() * (r / math.sin(half) - r)
        if (s - a).length > 1e-6:
            out.append(Edge.make_line(a, s))
        out.append(Edge.make_three_point_arc(s, m, e))
        a = e
    return Wire(out + [Edge.make_line(a, p[-1])])


def rod(pts, r, d):
    """round wire of diameter d, bent along the points"""
    w = Vector(*pts[1]) - Vector(*pts[0])
    return one(Solid.sweep(Face(Wire.make_circle(d / 2, Plane(origin=pts[0], z_dir=w))), bent(pts, r)))


def strip(pts, r, w, t, side):
    """flat lead bent along the points: w wide along 'side', t thick"""
    d = Vector(*pts[1]) - Vector(*pts[0])
    return one(Solid.sweep(Face.make_rect(w, t, Plane(origin=pts[0], x_dir=side, z_dir=d)), bent(pts, r)))


def pin(x, y, z0, z1, w=.64, tip=.5, end=.34):
    """square pin with pointed ends"""
    def side(c):
        h, e = w / 2, end / 2
        return [(c - e, z0), (c + e, z0), (c + h, z0 + tip), (c + h, z1 - tip), (c + e, z1), (c - e, z1), (c - h, z1 - tip), (c - h, z0 + tip)]
    return both(slab("xz", side(x), y - w / 2, y + w / 2), slab("yz", side(y), x - w / 2, x + w / 2))


def funnel(x, y, z0, z1, a, b):
    """square hole that opens from a (at z0) to b (at z1)"""
    def side(c):
        return [(c - a / 2, z0), (c + a / 2, z0), (c + b / 2, z1), (c - b / 2, z1)]
    return both(slab("xz", side(x), y - b, y + b), slab("yz", side(y), x - b, x + b))


def move(s, x=0, y=0, z=0, turn_z=0):
    from build123d import Location
    return s.moved(Location((x, y, z), (0, 0, turn_z)))


def moved(bodies, x=0, y=0, z=0, turn_z=0, name=None):
    return [Body(name(b.name) if name else b.name, move(b.solid, x, y, z, turn_z), b.colour,
                 [(lambda c, t=t: t(_back(c, x, y, z, turn_z)), k) for t, k in b.paint], b.faces) for b in bodies]


def _back(c, x, y, z, a):
    a = -math.radians(a)
    u, v = c.X - x, c.Y - y
    return Vector(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), c.Z - z)


# --------------------------------------------------------------------------- sockets and headers
def socket(n, first=1, step=1):
    """Sullins PPTC female header with n contacts along +x"""
    s = size("socket")
    L, h, c = P * n + s["over"], s["h"], (n - 1) * P / 2
    tails = [slab("xz", [(x - .375, 2.0), (x - .375, -2.6), (x - .225, -3.2), (x + .225, -3.2), (x + .375, -2.6), (x + .375, 2.0)], -.2, .2) for x in (i * P for i in range(n))]
    tools = tails + [box(i * P - .375, i * P + .375, -.375, .375, 2.0, h - .5) for i in range(n)] + [funnel(i * P, 0, h - .5, h, .75, 1.57) for i in range(n)]
    return [Body("socket 1 x %d" % n, cut(box(c - L / 2, c + L / 2, -1.25, 1.25, 0, h), *tools), BLACK)] + \
           [Body("socket contact %d" % (first + i * step), t, TIN) for i, t in enumerate(tails)]


def pin_strip(n, z0, up, down, first=1, step=1, neck=None):
    """Sullins PREC male header, n pins along +x, plastic from z0 to z0 + 2.5. neck = (z, z, diameter): round there, to pass a small hole"""
    c, h = .35, P / 2
    top = [(-h, h - c)]
    for i in range(n):
        top += [(i * P - h + c, h), (i * P + h - c, h), (i * P + h, h - c)]
    pins = []
    for i in range(n):
        q = pin(i * P, 0, z0 - down, z0 + 2.5 + up)
        if neck:
            a, b, d = neck
            q = cut(q, cut(box(i * P - 1, i * P + 1, -1, 1, a, b), cyl(i * P, 0, a, b, d / 2)))
        pins.append(q)
    body = cut(slab("xy", top + [(x, -y) for x, y in reversed(top)], z0, z0 + 2.5), *pins)
    return [Body("pin strip 1 x %d" % n, body, BLACK)] + [Body("pin %d" % (first + i * step), q, TIN) for i, q in enumerate(pins)]


def shunt(name):
    """Sullins QPC02SXGN jumper on two pins along +x. It rests on the pin tips, 0.38 mm above the plastic of the strip"""
    c, z0, z1 = P / 2, 2.88, 8.85
    ring = cut(box(c - 3, c + 3, -2, 2, z1 - 1.42, z1 - .71), box(c - 2.34, c + 2.34, -1.075, 1.075, z1 - 1.5, z1 - .6))
    slot = fuse(box(c - .7, c + .7, -2, 2, z1 - 1.84, z1 + 1), Solid.make_cylinder(.7, 4, Plane((c, 2, z1 - 1.84), z_dir=(0, -1, 0))))
    body = cut(box(c - 2.49, c + 2.49, -1.225, 1.225, z0, z1), box(c - 1.98, c + 1.98, -.5, .5, z0 - 1, z1 - .51), slot, ring)
    a, b = z1 - 1.03, z1 - .63
    spring = fuse(box(c - .82, c + .82, -.49, .49, a, b), box(c - 1.87, c + 1.87, .33, .49, z0 + .4, a), box(c - 1.87, c + 1.87, -.49, -.33, z0 + .4, a))
    return [Body(name, body, BLACK), Body(name + ", contact", spring, GOLD)]


def header(cols, rows):
    out = []
    for r in range(rows):
        out += moved(pin_strip(cols, 0, 5.84, 3.05, r * cols + 1), 0, r * P)
    return out


def jst_xh(n=4):
    """JST B4B-XH-A, slotted wall at y = +2.35. Its pins are 2.50 mm apart, so they sit a little off the middle of the holes"""
    c, half = (n - 1) * P / 2, (n - 1) * 1.25
    xs = [c - half + 2.5 * i for i in range(n)]
    x0, x1 = xs[0] - 2.45, xs[-1] + 2.45
    pins = [pin(x, 0, -3.4, 6.84) for x in xs]
    tools = [box(x0 + .8, x1 - .8, -2.6, 1.55, 2.0, 8)]
    for a, b in ((xs[0] - .41, xs[0] + .95), (xs[-1] - .95, xs[-1] + .41)):
        tools.append(box(a, b, 1.5, 3, 3.3, 8))
    tools += [box(x0 - 1, x0 + .9, .53, 1.55, 3.9, 8), box(x1 - .9, x1 + 1, .53, 1.55, 3.9, 8)]
    tools += [box(x - .8, x + .8, -4, 3, -1, .65) for x in xs]
    return [Body("JST XH header, %d pins" % n, cut(box(x0, x1, -3.4, 2.35, 0, 7.0), *tools, *pins), CREAM)] + [Body("pin %d" % (i + 1), q, TIN) for i, q in enumerate(pins)]


def jst_xh_plug(n=4):
    """JST XHP-4 cable plug, pushed in. Only for the clearance check, not in the files"""
    c, half = (n - 1) * P / 2, (n - 1) * 1.25
    xs = [c - half + 2.5 * i for i in range(n)]
    s = fuse(box(xs[0] - 1.6, xs[-1] + 1.6, -2.575, 1.525, 2.05, 9.1), box(xs[0] - 2.4, xs[-1] + 2.4, -3.4, 2.3, 9.0, 9.8))
    return cut(s, *[box(x - .5, x + .5, -.5, .5, 1, 9.9) for x in xs])


# --------------------------------------------------------------------------- chips and converter
def dip8():
    """TI 8-pin DIP in a TE 1-2199298-2 socket, pin 1 at the top left like the footprint at rotation 0"""
    s, L = size("dip"), size("dipsock")["L"]
    q = 1.5 * P                                                                    # drawn round the middle, moved at the end
    rows = [(i - 1.5) * P for i in range(4)]
    body = fuse(box(-5, 5, -L / 2, L / 2, .30, 4.30), box(-5, -4.5, -L / 2, L / 2, 4.30, 5.10), box(4.5, 5, -L / 2, L / 2, 4.30, 5.10))
    body = one(body.fillet(.5, [e for e in body.edges() if abs(e.center().Z - .30) < 1e-6 and abs(abs(e.center().X) - 5) < 1e-6]))
    body = fuse(body, *[box(min(a, b), max(a, b), min(u, v), max(u, v), 0, .30) for a, b in ((2, 3), (-2, -3)) for u, v in ((3.68, 4.38), (-3.68, -4.38))])
    u = [(4.125, 1.16), (4.125, 4.30), (3.955, 4.30), (3.955, 1.32), (3.12, 1.32), (3.682, 3.55), (3.42, 4.30), (3.25, 4.30), (3.50, 3.55), (2.95, 1.32), (2.95, 1.16)]
    tail = slab("yz", [(-.3, 1.16), (-.3, -2.4), (-.1, -3.0), (.1, -3.0), (.3, -2.4), (.3, 1.16)], 3.725, 3.895)
    spring = fuse(slab("xz", u, -.6, .6), tail)
    tools = [box(-1.25, 1.25, -2.38, 2.38, 0, 6), cyl(0, L / 2, 0, 6, .65)]
    for y in rows:
        for a, b, c, d in ((2.10, 4.48, 3.725, 3.895), (-4.48, -2.10, -3.895, -3.725)):
            tools += [box(a, b, y - .77, y + .77, 1.16, 6), box(c, d, y - .3, y + .3, 0, 1.2)]
    top, seat = s["top"], 4.50
    mid = (5.01 + top) / 2
    def drafted(h):
        k = .16 * (top - 5.01) / 2
        return [(-h + k, 5.01), (h - k, 5.01), (h, mid), (h - k, top), (-h + k, top), (-h, mid)]
    chip = both(slab("xz", drafted(s["W"] / 2), -6, 6), slab("yz", drafted(s["L"] / 2), -6, 6))
    dot = (-s["W"] / 2 + 1.2, s["L"] / 2 - 1.2)
    chip = cut(chip, cyl(dot[0], dot[1], top - .08, top + 1, .55))
    w = s["W"] / 2 - .02
    lead = strip([(w, 0, mid), (3.81, 0, mid), (3.81, 0, 1.32)], .3, 3, .25, (0, 1, 0))
    lead = both(lead, slab("yz", [(-.76, 9), (-.76, seat), (-.23, seat - .35), (-.23, 1.75), (-.13, 1.32), (.13, 1.32), (.23, 1.75), (.23, seat - .35), (.76, seat), (.76, 9)], 0, 5))
    chip = cut(chip, *[box(a, b, y - .76, y + .76, mid - .125, mid + .125) for y in rows for a, b in ((w, w + 1), (-w - 1, -w))])
    out = [Body("DIP-8 socket", cut(body, *tools), BLACK)]
    for i in range(8):
        a, y, side = i < 4, rows[3 - i] if i < 4 else rows[i - 4], 180 if i < 4 else 0
        out.append(Body("socket contact %d" % (i + 1), move(spring, 0, y, 0, side), TIN))
    out.append(Body("DIP-8 chip", chip, BLACK, [(lambda c: abs(c.Z - top + .08) < 1e-3 and math.dist((c.X, c.Y), dot) < .1, (.55, .55, .55))]))
    for i in range(8):
        out.append(Body("chip pin %d" % (i + 1), move(lead, 0, rows[3 - i] if i < 4 else rows[i - 4], 0, 180 if i < 4 else 0), TIN))
    return moved(out, q, q)


def sip3():
    """Traco TSR 1-2450 converter, marked face at y = -2.0"""
    g = size("sip")["g"]
    x0, x1, y0, y1, z1 = P - 5.85 - g, P + 5.85 + g, -2.0 - g, 5.5 + g, 10.1 + 2 * g
    b = box(x0, x1, y0, y1, 0, z1)
    b = one(b.fillet(.35, [e for e in b.edges() if e.center().Z > .01]))
    b = cut(b, box(x0 + .5, x1 - .5, y0 - 1, y1 + 1, -1, .5))
    dot = Solid.make_cylinder(.45, .05, Plane((x0 + 1.3, y0 + .05, z1 - 1.4), z_dir=(0, -1, 0)))
    out = [Body("24 V to 5 V converter", cut(b, dot), BLACK), Body("pin 1 dot", dot, WHITE)]
    return out + [Body("pin %d" % (i + 1), box(i * P - .25, i * P + .25, -.125, .125, -4.1, .5), TIN) for i in range(3)]


# --------------------------------------------------------------------------- resistors, diodes, capacitors, fuse
def bands(value):
    """'4k7' -> colours of the four rings, last one gold (5 %)"""
    m = re.fullmatch(r"(\d+)([RkM]?)(\d*)", value.strip())
    ohm = float(m[1] + "." + (m[3] or "0")) * {"": 1, "R": 1, "k": 1e3, "M": 1e6}[m[2]]
    e = math.floor(math.log10(ohm) + 1e-9) - 1
    n = round(ohm / 10 ** e)
    return [CODE[n // 10], CODE[n % 10], CODE[e] if e >= 0 else GOLD, GOLD]


def axial(pitch, s, profile, name, colour, paint=()):
    """part lying flat with two bent legs. profile = [(radius, way from pin 1 side), ...]"""
    mid, z = pitch * P / 2, s["D"] / 2 + LIFT
    a, b, far = mid - s["L"] / 2, mid + s["L"] / 2, pitch * P
    r = min(1.0, a - .08)
    if r < .3:
        raise ValueError("%s is too long for %.2f mm between its holes" % (name, far))
    legs = [rod([(a, 0, z), (0, 0, z), (0, 0, CUT)], r, s["d"]), rod([(b, 0, z), (far, 0, z), (far, 0, CUT)], r, s["d"])]
    return [Body(name, turn([(0, 0)] + profile + [(0, s["L"])], (a, 0, z)), colour, [(lambda c, u=u, v=v: a + u < c.X < a + v and abs(c.Y) < 9, k) for u, v, k in paint])] + \
           [Body("leg %d" % (i + 1), q, TIN) for i, q in enumerate(legs)]


def resistor(pitch, value):
    s = size("R")
    L, R = s["L"], s["D"] / 2
    n, k = R * .87, bands(value)
    pro = [(R * .6, 0), (R * .95, .12 * L / 6), (R, .35)]
    at = [(.75, 1.25), (2.05, 2.5), (2.95, 3.4), (4.75, 5.25)]
    pts = [(R, at[0][0]), (R, at[0][1]), (R, 1.45), (n, 1.75), (n, at[1][0]), (n, at[1][1]), (n, at[2][0]), (n, at[2][1]), (n, 4.25), (R, 4.55), (R, at[3][0]), (R, at[3][1])]
    q = L / 6.0
    pro += [(r, h * q) for r, h in pts] + [(R, L - .35), (R * .95, L - .12 * q), (R * .6, L)]
    return axial(pitch, s, pro, "resistor " + value, TAN, [(u * q, v * q, c) for (u, v), c in zip(at, k)])


def diode(kind, pitch, value):
    s = size(kind)
    L, R = s["L"], s["D"] / 2
    pro = [(R - .2, 0), (R, .25), (R, .7), (R, 1.6), (R, L - .25), (R - .2, L)]
    return axial(pitch, s, pro, "diode " + value, BLACK, [(.7, 1.6, (.80, .80, .80))])


def electrolytic(pitch):
    """radial can 10 x 16 mm, minus stripe on the side of pin 2"""
    s = size("cap")
    c, R, zb, r = pitch * P / 2, s["D"] / 2, .1, s["d"] / 2
    z1, z2 = zb + .75, zb + s["H"]
    can = cyl(c, 0, z1, z2, R)
    can = one(can.fillet(.9, [e for e in can.edges() if abs(e.center().Z - z2) < 1e-6]))
    can = one(can.fillet(.4, [e for e in can.edges() if abs(e.center().Z - z1) < 1e-6]))
    vent = [move(box(-2.7, 2.7, -.12, .12, z2 - .3, z2 + 1), c, 0, 0, a) for a in (0, 90)]
    can = cut(can, Solid.make_torus(R + .15, .6, Plane((c, 0, z1 + 4.1))), cyl(c, 0, z2 - .15, z2 + 1, R - 1.3), *vent)
    ring = cut(cyl(c, 0, z1 + 5.0, z2 - .9, R + 1), cyl(c, 0, z1 + 4, z2, R - .1))
    a = math.radians(20)
    sector = both(ring, slab("xy", [(c, 0), (c + 9, -9 * math.tan(a)), (c + 9, 9 * math.tan(a))], 0, 30))
    legs = [cyl(x, 0, CUT, zb, r) for x in (0, pitch * P)]
    return [Body("capacitor 220 uF 50 V", cut(can, sector), SLEEVE, [(lambda q: z2 - .35 < q.Z < z2 - .1 and math.dist((q.X, q.Y), (c, 0)) < R - 1.35, (.80, .81, .82))]),
            Body("minus stripe", both(can, sector), (.85, .80, .62)), Body("rubber seal", turn([(0, 0), (R - 1.1, 0), (R - .9, .75), (0, .75)], (c, 0, zb), (0, 0, 1)), RUBBER)] + \
           [Body("leg %s" % n, q, TIN) for n, q in zip(("plus", "minus"), legs)]


def ceramic(pitch):
    c = pitch * P / 2
    b = box(c - 2.0, c + 2.0, -1.3, 1.3, 1.6, 5.6)
    b = one(b.fillet(1.1, b.edges()))
    legs = [cyl(x, 0, CUT, 2.6, .25) for x in (0, pitch * P)]
    return [Body("capacitor 100 nF", cut(b, *legs), OCHRE)] + [Body("leg %d" % (i + 1), q, TIN) for i, q in enumerate(legs)]


def ptc(pitch):
    """Littelfuse RXEF110 at its largest size (the maker gives no other): 12.8 wide, 17.5 high, 3.0 thick, legs on opposite faces"""
    c, far, zb, top = pitch * P / 2, pitch * P, .1, 17.6
    disc = Solid.make_cylinder(6.4, 2.0, Plane((c, 1.0, top - 6.4), z_dir=(0, -1, 0)))
    disc = one(disc.fillet(.8, disc.edges().filter_by(lambda e: e.length > 30)))
    legs = []
    for x, s in ((0, 1), (far, -1)):
        up = (x + s * .8, s * .72, 10.5)
        legs += [rod([(x, 0, zb), (x, 0, 1.4), (x, s * .72, 4.3), up], 1.0, 1.56), Solid.make_sphere(.78, Plane(up))]
    return [Body("resettable fuse", fuse(disc, *legs), YELLOW)] + [Body("leg %d" % (i + 1), cyl(x, 0, CUT, zb, .405), TIN) for i, x in enumerate((0, far))]


# --------------------------------------------------------------------------- button, LED, wire
def button():
    """Omron B3F-1000, legs spread from 6.5 x 4.5 to the 7.62 x 5.08 mm of the grid"""
    s = size("switch")
    cx, cy, h, z, top = 1.5 * P, P, s["W"] / 2, s["h"], s["top"]
    pegs = [(cx + a * 2.2, cy + b * 2.2) for a in (1, -1) for b in (1, -1)]
    cover = cut(box(cx - h, cx + h, cy - h, cy + h, z - .3, z), cyl(cx, cy, z - 1, z + 1, 1.85), *[cyl(x, y, z - 1, z + 1, .5) for x, y in pegs])
    base = fuse(box(cx - h, cx + h, cy - h, cy + h, 0, z - .3), *[cyl(x, y, z - .4, z + .1, .5) for x, y in pegs])
    out = [Body("push button", base, BLACK), Body("steel cover", cover, STEEL), Body("plunger", cyl(cx, cy, z - .3, top, 1.75), CREAM)]
    leg = strip([(cx - h, 0, 1.0), (0, 0, 1.0), (0, 0, -1.9), (.45, 0, -2.6), (.45, 0, -3.5)], .2, .7, .3, (0, 1, 0))
    leg = both(leg, slab("yz", [(-.35, 2), (-.35, -3.0), (-.15, -3.5), (.15, -3.5), (.35, -3.0), (.35, 2)], -1, 4))
    return out + [Body("leg %d" % n, move(leg, x, y, 0, a), TIN) for n, x, y, a in ((1, 0, 0, 0), (2, 3 * P, 0, 180), (3, 0, 2 * P, 0), (4, 3 * P, 2 * P, 180))]


def led(cathode_up):
    """Vishay TLLR4400, 3 mm, lying flat, dome to +x, 1.45 mm from the holes to the flange like the print on the board"""
    s = size("led")
    x0, y, z = 1.45, P / 2, s["F"] / 2 + LIFT
    along = lambda a, r, L: Solid.make_cylinder(r, L, Plane((a, y, z), z_dir=(1, 0, 0)))
    side = 1 if cathode_up else -1
    flat = box(x0 - 1, x0 + 2, *sorted((y + side * s["D"] / 2, y + side * 3)), z - 3, z + 3)
    lens = along(x0, s["D"] / 2, s["L"])
    lens = one(lens.fillet(1.4, [e for e in lens.edges() if abs(e.center().X - x0 - s["L"]) < 1e-6]))
    out = [Body("LED, red 3 mm", fuse(cut(along(x0, s["F"] / 2, 1.0), flat), lens), RED)]
    for n, v in (("cathode", P if cathode_up else 0), ("anode", 0 if cathode_up else P)):
        out.append(Body("leg, " + n, strip([(x0, v, z), (0, v, z), (0, v, CUT)], .7, .5, .4, (0, 1, 0)), TIN))
    return out


def wire(length, colour):
    """22 AWG solid wire on the component side, along +x, insulation up to 1.2 mm from the holes"""
    z, L = 1.47 / 2 + .02, length * P
    core = rod([(0, 0, CUT), (0, 0, z), (L, 0, z), (L, 0, CUT)], .6, .643)
    skin = cut(Solid.make_cylinder(1.47 / 2, L - 2.4, Plane((1.2, 0, z), z_dir=(1, 0, 0))), Solid.make_cylinder(.643 / 2 + .02, L, Plane((0, 0, z), z_dir=(1, 0, 0))))
    return [Body("insulation", skin, colour), Body("wire 22 AWG", core, TIN)]


JOINT = (.95, .55, 1.0)      # radius on the pad, radius at the leg, height


def joint():
    """solder cone round a leg on the solder side"""
    a, b, h = JOINT
    return turn([(0, 0), (a, 0), (b, h), (0, h)], (0, 0, -T), (0, 0, -1))


# --------------------------------------------------------------------------- modules on their sockets
def xiao(cad):
    """two sockets, the pin strips soldered to the XIAO, and the maker's model of the XIAO. Needs cad() -> its bodies"""
    h, out = size("socket")["h"], []
    for y, first, step in ((0, 8, 1), (6 * P, 7, -1)):
        out += moved(socket(7, first, step), 0, y)
        # long ends down into the socket. The holes in the maker's model are only 0.75 mm, so the pins are round inside that board
        out += moved(pin_strip(7, h, 3.05, 5.84, first, step, (h + 2.5, h + 3.75, .73)), 0, y)
    return out + moved(cad(), 0, 0, h + 2.5)


def stepstick(cad):
    """two sockets and the maker's model of the driver with its own pins, EN at the top left"""
    h, out = size("socket")["h"], []
    for x, first, step in ((0, 8, -1), (5 * P, 16, -1)):
        out += [Body(b.name, move(b.solid, x, 0, 0, 90), b.colour) for b in socket(8, first, step)]
    return out + moved(cad(), 0, 0, h + 2.5)


def shape(package, value, cad):
    """bodies of a package, or None when nobody has drawn it yet. cad = {'xiao': function, 'driver': function}"""
    m = re.search(r"_P([\d.]+)mm", package)
    n = round(float(m[1]) / P) if m else 0
    if package.startswith("R_Axial"):
        return resistor(n, value)
    if package.startswith("D_DO-"):
        return diode(re.search(r"DO-\d+", package)[0], n, value)
    if package.startswith("CP_Radial_D10"):
        return electrolytic(n)
    if package.startswith("C_Radial"):
        return ceramic(n)
    if package.startswith("PTC_Radial"):
        return ptc(n)
    m = re.fullmatch(r"PinHeader_(\d)x(\d+)", package)
    if m:
        return header(int(m[2]), int(m[1]))
    if package.startswith("JST_XH_B"):
        return jst_xh(int(re.search(r"XH_B(\d+)B", package)[1]))
    if package.startswith("LED_D3.0mm_Horizontal"):
        return led(package.endswith("_Rev"))
    return {"DIP-8_Socket": dip8, "SIP-3_Converter": sip3, "SW_Push_6mm": button, "XIAO_2x07_Socket": lambda: xiao(cad["xiao"]),
            "StepStick_2x08_Socket": lambda: stepstick(cad["driver"])}.get(package, lambda: None)()
