"""True-size shapes of the parts that only the OLGA board has: lying parts, low XIAO sockets, wire pads. The others come from ../../stepper_board/3d/parts.py.

Same rules as there: a builder returns a list of bodies in the footprint frame of ../design/shapes.py: millimetres, pin 1 at the origin, y up,
z = 0 on the component side. shape() is the full model, light() the same outside with few faces, plug() the cable plug pushed in.
"""
import re

from build123d import Location, Solid

import parts as K
from parts import BLACK, CREAM, GOLD, LIFT, P, RED, RUBBER, SLEEVE, STEEL, T, TIN, YELLOW, Body, both, box, cut, cyl, fuse, move, moved, one, rod, size, slab, strip, turn

LEGS = 2.0                       # legs cut this far below the board (README.md of the board, step "Build it")
K.CUT = CUT = -T - LEGS
GREY, WHITE = (.45, .47, .50), (.95, .95, .93)

# part: (middle of the maker's range, largest size), mm. Sources in README.md
K.SIZES.update({
    "R8":   (dict(L=3.3, D=1.7, d=.45), dict(L=3.6, D=1.9, d=.50)),
    "RW":   (dict(L=9.0, D=3.5, d=.55), dict(L=9.5, D=3.8, d=.60)),
    "DO-35": (dict(L=3.8, D=1.75, d=.50), dict(L=4.2, D=2.0, d=.56)),
    "cap8": (dict(D=8.0, L=11.5, d=.60), dict(D=8.5, L=13.0, d=.65)),
    "to220": (dict(W=10.0, L=15.9, H=4.5, lift=.05), dict(W=10.4, L=16.1, H=4.7, lift=.20)),
    "low":  (dict(h=4.57, over=0.0), dict(h=4.70, over=0.2)),
})
RAISED = 2.0                     # air under the wirewound resistor R11
PTC = dict(D=8.9, H=3.0)         # Littelfuse gives only the largest size
STRIP = 2.5                      # plastic of the pin strip under the XIAO
XIAO_PIN = 2.85                  # length of the short pins after trimming, the low socket takes 2.2 to 2.9


# --------------------------------------------------------------------------- upright plugs
def plug(package):
    """JST XHP-n pushed into its header, or None. Only for the checks and the numbers, not in the files"""
    m = re.fullmatch(r"JST_XH_B(\d+)B-XH-A", package)
    return K.jst_xh_plug(int(m[1])) if m else None


# --------------------------------------------------------------------------- lying parts
def res_small(pitch, value, shift=0.0):
    """1/8 W resistor. shift = the body is pushed this far away from the middle, toward pin 2"""
    s = size("R8")
    L, R, a = s["L"], s["D"] / 2, pitch * P / 2 - s["L"] / 2 + shift
    k, z, far = K.bands(value), R + LIFT, pitch * P
    at = [(.45, .75), (1.1, 1.4), (1.75, 2.05), (2.5, 2.8)]
    n = R * .88
    pts = [(0, 0), (R * .6, 0), (R, .25), (R, .45), (R, .75), (R, .85), (n, 1.0), (n, 1.1), (n, 1.4), (n, 1.75), (n, 2.05), (n, 2.3), (R, 2.45), (R, 2.5), (R, 2.8), (R, 3.05), (R * .6, 3.3), (0, 3.3)]
    q = L / 3.3
    r = min(1.0, a - .08, far - a - L - .08)
    body = turn([(u, v * q) for u, v in pts], (a, 0, z))
    legs = [rod([(a, 0, z), (0, 0, z), (0, 0, CUT)], r, s["d"]), rod([(a + L, 0, z), (far, 0, z), (far, 0, CUT)], r, s["d"])]
    return [Body("resistor " + value, body, K.TAN, [(lambda c, u=u, v=v: a + u * q < c.X < a + v * q and abs(c.Y) < 9, c_) for (u, v), c_ in zip(at, k)])] + \
           [Body("leg %d" % (i + 1), w, TIN) for i, w in enumerate(legs)]


def res_wirewound(pitch, value):
    """Yageo KNP1WS, body 2 mm above the board"""
    s = size("RW")
    far, R, L = pitch * P, s["D"] / 2, s["L"]
    a, z = far / 2 - L / 2, RAISED + R
    r = min(1.0, a - .08)
    pts = [(0, 0), (R * .75, 0), (R, .5), (R, 1.3), (R, 2.0), (R, 3.0), (R, 3.7), (R, 4.7), (R, 5.4), (R, L - 1.9), (R, L - 1.2), (R, L - .5), (R * .75, L), (0, L)]
    ring = [(1.3, 2.0, K.CODE[1]), (3.0, 3.7, K.CODE[0]), (4.7, 5.4, GOLD), (L - 1.9, L - 1.2, GOLD)]                         # brown, black, gold, gold = 1 ohm 5 %
    legs = [rod([(a, 0, z), (0, 0, z), (0, 0, CUT)], r, s["d"]), rod([(a + L, 0, z), (far, 0, z), (far, 0, CUT)], r, s["d"])]
    return [Body("wirewound resistor " + value, turn(pts, (a, 0, z)), (.42, .55, .50), [(lambda c, u=u, v=v: a + u < c.X < a + v and abs(c.Y) < 9, k) for u, v, k in ring])] + \
           [Body("leg %d" % (i + 1), q, TIN) for i, q in enumerate(legs)]


def zener(pitch, value):
    """DO-35, glass, band at pin 1"""
    s = size("DO-35")
    L, R, a = s["L"], s["D"] / 2, pitch * P / 2 - s["L"] / 2
    pro = [(R - .3, 0), (R, .3), (R, .5), (R, 1.0), (R, L - .3), (R - .3, L)]
    return K.axial(pitch, s, pro, "zener diode " + value, (.80, .42, .20), [(.5, 1.0, (.08, .08, .10))])


def ptc_flat():
    """Littelfuse RUEF135 lying on the board, legs on opposite faces, bent down"""
    c, y, R, z, far = P, 9.5, PTC["D"] / 2, LIFT + PTC["H"] / 2, 2 * P
    disc = Solid.make_cylinder(R, 1.8, K.Plane((c, y, z - .9)))
    disc = one(disc.fillet(.7, disc.edges().filter_by(lambda e: e.length > 20)))
    skin, legs = [], []
    for i, (x, s) in enumerate(((0, 1), (far, -1))):
        up = z + s * .8
        inside = (x + (c - x) * .35, y - 1.0, up)
        skin += [rod([(x, 2.6, up), (x, 4.0, up), inside], .8, 1.4), Solid.make_sphere(.7, K.Plane(inside))]
        legs.append(Body("leg %d" % (i + 1), rod([(x, 2.6, up), (x, 0, up), (x, 0, CUT)], .8, .51), TIN))
    return [Body("resettable fuse", fuse(disc, *skin), YELLOW)] + legs


def cap_flat(value):
    """Panasonic FR 8 x 11.5 lying flat, legs spread from 3.5 to 5.08 mm. Pin 1 = plus, minus stripe on the side of pin 2"""
    s = size("cap8")
    R, L, c, y0 = s["D"] / 2, s["L"], P, 2.0
    z, r = R + LIFT, s["d"] / 2
    along = lambda a, b, q: Solid.make_cylinder(q, b - a, K.Plane((c, a, z), z_dir=(0, 1, 0)))
    y1 = y0 + L
    can = along(y0 + .5, y1, R)
    can = one(can.fillet(.7, [e for e in can.edges() if abs(e.center().Y - y1) < 1e-6]))
    can = one(can.fillet(.3, [e for e in can.edges() if abs(e.center().Y - y0 - .5) < 1e-6]))
    vent = [box(c - 2.2, c + 2.2, y1 - .3, y1 + 1, z - .1, z + .1), box(c - .1, c + .1, y1 - .3, y1 + 1, z - 2.2, z + 2.2)]
    can = cut(can, Solid.make_torus(R + .15, .5, K.Plane((c, y0 + 3.2, z), z_dir=(0, 1, 0))), along(y1 - .15, y1 + 1, R - 1.1), *vent)
    ring = cut(along(y0 + 4.2, y1 - .8, R + 1), along(y0 + 3, y1, R - .1))
    sector = both(ring, slab("xz", [(c, z), (c + 9, z - .6), (c + 9, z + 5.2)], y0, y1 + 1))
    legs = [rod([(c + q * 1.75, y0, z), (c + q * 1.75, y0 - .5, z), (c + q * P, .45, z), (c + q * P, 0, z), (c + q * P, 0, CUT)], .2, s["d"]) for q in (-1, 1)]
    seal = turn([(0, 0), (R - 1.0, 0), (R - .8, .5), (0, .5)], (c, y0, z), (0, 1, 0))
    return [Body("capacitor " + value, cut(can, sector), SLEEVE, [(lambda q: y1 - .35 < q.Y < y1 - .1 and abs(q.X - c) < R - 1.2, (.80, .81, .82))]),
            Body("minus stripe", both(can, sector), (.85, .80, .62)), Body("rubber seal", seal, RUBBER)] + [Body("leg " + n, q, TIN) for n, q in zip(("plus", "minus"), legs)]


def to220_flat(value):
    """TO-220 on its plastic face, metal tab up, legs bent down. Seen from above pin 1 is the right one"""
    s = size("to220")
    c, y0, w, z0 = -P, 3.2, s["W"] / 2, s["lift"]
    top = z0 + s["H"]
    t0, lead, y1 = top - 1.3, top - 2.4, y0 + s["L"]
    tab = cut(box(c - w, c + w, y0 + .4, y1, t0, top), cyl(c, y1 - 2.8, 0, 9, 1.8))
    body = slab("yz", [(y0, z0 + .5), (y0 + .3, z0), (y0 + 8.9, z0), (y0 + 9.2, z0 + .5), (y0 + 9.2, t0), (y0, t0)], c - w, c + w)
    skirt = box(c - w, c + w, y0, y0 + .4, t0, top - .4)
    legs = []
    for i in range(3):
        x = -i * P
        q = strip([(x, y0, lead), (x, 0, lead), (x, 0, CUT)], .8, .80, .50, (1, 0, 0))
        legs.append(fuse(q, box(x - .65, x + .65, y0 - 1.4, y0, lead - .25, lead + .25)))
    return [Body("transistor " + value, fuse(body, skirt), BLACK), Body("metal tab", tab, STEEL)] + [Body("leg %d" % (i + 1), q, TIN) for i, q in enumerate(legs)]


def led_upright():
    """Vishay TLLR4400 standing 0.3 above the board, pin 1 = cathode = flat side"""
    s, x, z0 = size("led"), P / 2, .3
    lens = cyl(x, 0, z0, z0 + s["L"], s["D"] / 2)
    lens = one(lens.fillet(1.4, [e for e in lens.edges() if abs(e.center().Z - z0 - s["L"]) < 1e-6]))
    rim = cut(cyl(x, 0, z0, z0 + 1.0, s["F"] / 2), box(x - 3, x - s["D"] / 2, -3, 3, 0, 3))
    return [Body("LED, red 3 mm", fuse(rim, lens), RED)] + [Body("leg, " + n, box(q - .25, q + .25, -.2, .2, CUT, z0), TIN) for n, q in (("cathode", 0), ("anode", P))]


def pads(n):
    """n pads in a row, filled with solder"""
    s = turn([(0, 0), (.53, 0), (.53, T), (.95, T), (.55, T + .4), (0, T + .4)], (0, 0, -T), (0, 0, 1))
    return [Body("solder" if n == 1 else "solder %d" % (i + 1), move(s, i * P), K.SOLDER) for i in range(n)]


def sip3():
    out = K.sip3()                                             # its pins are 4.1 long and have to be cut
    return [Body(b.name, both(b.solid, box(-9, 20, -9, 9, CUT, 20)), b.colour) if b.name.startswith("pin ") and "dot" not in b.name else b for b in out]


def low_socket(n, first, step):
    """Samtec SLW-1nn-01-T-S, tails 2.92 below its foot, not cut"""
    s = size("low")
    L, h, c = P * n + s["over"], s["h"], (n - 1) * P / 2
    tails = [box(i * P - .23, i * P + .23, -.23, .23, -2.92, 1.5) for i in range(n)]
    body = cut(box(c - L / 2, c + L / 2, -1.27, 1.27, 0, h), *tails, *[box(i * P - .4, i * P + .4, -.4, .4, 1.5, h - .4) for i in range(n)], *[K.funnel(i * P, 0, h - .4, h, .8, 1.5) for i in range(n)])
    return [Body("low socket 1 x %d" % n, body, BLACK)] + [Body("socket contact %d" % (first + i * step), t, TIN) for i, t in enumerate(tails)]


def xiao_low(cad):
    """two low sockets, pin strips with the short pins down, long pins cut flush above the XIAO, the maker's model"""
    h, out = size("low")["h"], []
    for y, first, step in ((0, 8, 1), (6 * P, 7, -1)):
        out += moved(low_socket(7, first, step), 0, y)
        strip_ = K.pin_strip(7, h, 1.55, XIAO_PIN, first, step, (h + STRIP, h + STRIP + 1.25, .73))
        out += moved(strip_, 0, y)
    return out + moved(cad(), 0, 0, h + STRIP)


RAMP = .75


def wire_bent(length, colour, push, a, b):
    """insulated wire along +x that is pushed 'push' mm to the left between a and b, to pass a part. Bends of RAMP mm before a and after b"""
    z, L, q = 1.47 / 2 + .02, length * P, RAMP
    way = [(a - q, 0, z), (a, push, z), (b, push, z), (b + q, 0, z)]
    core = rod([(0, 0, CUT), (0, 0, z)] + way + [(L, 0, z), (L, 0, CUT)], .3, .643)
    head, inner = ([(1.2, 0, z)] + way, [(.6, 0, z)] + way) if a > 2.2 else ([(a, push, z)] + way[2:], [(a - .3, push, z)] + way[2:])      # a part right beside the hole: insulation starts behind the bend
    skin = rod(head + [(L - 1.2, 0, z)], .3, 1.47)
    return [Body("insulation", cut(skin, rod(inner + [(L - .6, 0, z)], .3, .683)), colour), Body("wire 22 AWG", core, TIN)]


_first = K.shape                 # the builder of the stepper board


def shape(package, value, cad):
    """bodies of a package. cad = {'xiao': function that gives the maker's model}"""
    m = re.search(r"_P([\d.]+)mm", package)
    n, value = round(float(m[1]) / P) if m else 0, value.split(" ")[0] if package.startswith("R_") else value
    if package.startswith("R_Small"):
        return res_small(n, value)
    if package.startswith("R_Wirewound"):
        return res_wirewound(n, value)
    if package.startswith("D_DO-35"):
        return zener(n, value)
    m = re.fullmatch(r"JST_XH_B(\d+)B-XH-A", package)
    if m:
        return K.jst_xh(int(m[1]))
    m = re.fullmatch(r"Pads?_1x(\d+)", package)
    if m:
        return pads(int(m[1]))
    own = {"XIAO_2x07_LowSocket": lambda: xiao_low(cad["xiao"]), "PTC_Flat_P5.08mm": ptc_flat, "CP_Flat_D8.0mm_P5.08mm": lambda: cap_flat(value), "TO-220_Flat_TabUp": lambda: to220_flat(value),
           "LED_D3.0mm": led_upright, "SIP-3_Converter": sip3}
    return own[package]() if package in own else _first(package, value, cad)


# --------------------------------------------------------------------------- the light model
def light(package, bodies, pins):
    """few simple solids with the same outside. bodies = the full shape in the footprint frame, pins = [(x, y)]"""
    def span(names=lambda n: True):
        q = [b.solid.bounding_box() for b in bodies if names(b.name)]
        return [min(b.min.X for b in q), max(b.max.X for b in q), min(b.min.Y for b in q), max(b.max.Y for b in q), max(0.0, min(b.min.Z for b in q)), max(b.max.Z for b in q)]
    def block(name, colour, q):
        return Body(name, box(*q), colour)
    main = bodies[0]
    e = span(lambda n: n == main.name)
    out = []
    if package.startswith(("R_", "D_DO")):
        z, r, far = (e[4] + e[5]) / 2, (e[3] - e[2]) / 2, pins[1][0]
        z = e[5] - r
        out = [Body(main.name, Solid.make_cylinder(r, e[1] - e[0], K.Plane((e[0], 0, z), z_dir=(1, 0, 0))), main.colour)]
        h = .3
        out += [block("leg 1", TIN, (-h, e[0], -h, h, 0, z + h)), block("leg 2", TIN, (e[1], far + h, -h, h, 0, z + h))]
    elif package.startswith("JST_XH_B"):                      # open at the top, so that a plug can be put in
        x0, x1 = e[0], e[1]
        out = [Body(main.name, cut(box(x0, x1, e[2], e[3], 0, e[5]), box(x0 + .8, x1 - .8, -2.6, 1.55, 2.0, 8)), main.colour)]
        out += [block("pin %d" % (i + 1), TIN, (c.min.X, c.max.X, c.min.Y, c.max.Y, 2.0, c.max.Z)) for i, c in enumerate(b.solid.bounding_box() for b in bodies[1:])]
    elif package == "XIAO_2x07_LowSocket":
        top = size("low")["h"] + STRIP
        out = [block("socket and pin strip, D7 to 5V", BLACK, (-P / 2, 6.5 * P, -P / 2, P / 2, 0, top)), block("socket and pin strip, D0 to D6", BLACK, (-P / 2, 6.5 * P, 5.5 * P, 6.5 * P, 0, top))]
        for name, colour in (("XIAO board", (.10, .10, .11)), ("XIAO radio shield", (.62, .63, .65)), ("XIAO USB-C shell", (.70, .71, .73))):
            s = [b for b in bodies if b.name == name][0]
            q = span(lambda n: n == name)
            if name == "XIAO board":
                q[4], q[5] = top, max(b.solid.bounding_box().max.Z for b in bodies if b.name.startswith("XIAO board"))
                floor = q[5]
            elif "shield" in name:
                q[4] = floor
            else:
                rim = max((f for f in s.solid.faces() if abs(f.center().X - q[1]) < 1e-3), key=lambda f: f.outer_wire().bounding_box().size.Y).outer_wire().bounding_box()
                y0, y1, z0, z1, d = rim.min.Y, rim.max.Y, rim.min.Z, rim.max.Z, 1.4
                b = box(q[0], q[1], y0, y1, z0, z1)
                b = one(b.fillet(d, [k for k in b.edges() if abs(k.bounding_box().size.X - (q[1] - q[0])) < 1e-6]))
                h = box(q[1] - 5, q[1] + 1, y0 + .3, y1 - .3, z0 + .32, z1 - .32)
                b = cut(b, one(h.fillet(d - .2, [k for k in h.edges() if abs(k.bounding_box().size.X - 6) < 1e-6])))
                g = span(lambda n: n == "XIAO USB-C tongue")
                g[0] = q[1] - 5
                out += [Body(name, cut(b, box(-20, 40, -20, 40, 0, floor)), colour), block("XIAO USB-C tongue", BLACK, g)]
                continue
            out.append(block(name, colour, q))
        rest = [b for b in bodies if b.name.startswith("XIAO") and b.name not in ("XIAO board", "XIAO radio shield", "XIAO USB-C shell")]
        q = [b.solid.bounding_box() for b in rest if b.solid.bounding_box().max.Z > floor + .4]
        for i, b in enumerate(q):
            if not any(o.solid.bounding_box().min.X - .05 <= b.min.X and o.solid.bounding_box().max.X + .05 >= b.max.X and o.solid.bounding_box().min.Y - .05 <= b.min.Y and o.solid.bounding_box().max.Y + .05 >= b.max.Y
                       and o.solid.bounding_box().max.Z >= b.max.Z for o in out):
                out.append(block("small part %d on the XIAO" % (i + 1), GREY, (b.min.X, b.max.X, b.min.Y, b.max.Y, floor, b.max.Z)))
    elif package == "DIP-8_Socket":
        s = span(lambda n: "socket" in n)
        out = [block("DIP-8 socket", BLACK, (s[0], s[1], s[2], s[3], 0, 5.1))]
        q = span(lambda n: n.startswith("chip pin"))
        c = span(lambda n: n == "DIP-8 chip")
        out += [block("chip pins", TIN, (max(q[0], s[0]), min(q[1], s[1]), q[2], q[3], 5.1, q[5])), block("DIP-8 chip", BLACK, (c[0], c[1], c[2], c[3], 5.1, c[5]))]
        out = [out[0]] + [block("chip pins", TIN, w) for w in ((max(q[0], s[0]), c[0], q[2], q[3], 5.1, q[5]), (c[1], min(q[1], s[1]), q[2], q[3], 5.1, q[5]))] + [out[2]]
    elif package.startswith("PTC_Flat"):
        z0, z1 = e[4], e[5]
        out = [Body(main.name, fuse(cyl(P, 9.5, z0, z1, PTC["D"] / 2), box(-.7, 2 * P + .7, 1.9, 9.5, z0, z1)), main.colour)]
        out += [block("leg %d" % (i + 1), TIN, (x - .3, x + .3, -.3, 1.9, 0, z1 - .4)) for i, (x, _) in enumerate(pins)]
    elif package.startswith("CP_Flat"):
        r = (e[1] - e[0]) / 2
        s = span(lambda n: not n.startswith("leg"))
        out = [Body(main.name, Solid.make_cylinder(r, s[3] - s[2], K.Plane(((e[0] + e[1]) / 2, s[2], e[5] - r), z_dir=(0, 1, 0))), main.colour), block("legs", TIN, (-.35, 2 * P + .35, -.35, s[2], 0, e[5] - r + .35))]
    elif package.startswith("TO-220"):
        t = span(lambda n: n == "metal tab")
        q = span(lambda n: n.startswith("leg"))
        out = [block(main.name, BLACK, e), Body("metal tab", cut(box(t[0], t[1], e[3], t[3], t[4], t[5]), cyl(-P, t[3] - 2.8, 0, 9, 1.8)), STEEL)]
        out[0] = block(main.name, BLACK, (e[0], e[1], e[2], e[3], e[4], t[4]))
        out[1] = Body("metal tab", cut(box(t[0], t[1], e[2], t[3], t[4], t[5]), cyl(-P, t[3] - 2.8, 0, 9, 1.8)), STEEL)
        out += [block("leg %d" % (i + 1), TIN, (x - .65, x + .65, -.4, e[2], 0, q[5])) for i, (x, _) in enumerate(pins)]
    elif package.startswith("LED"):
        out = [Body(main.name, cyl((e[0] + e[1]) / 2 if e[1] - e[0] > 3.1 else P / 2, 0, 0, e[5], max(e[3] - e[2], e[1] - e[0]) / 2), RED)]
    elif package.startswith("SW_"):
        s = span(lambda n: n != "plunger" and not n.startswith("leg"))
        g = span(lambda n: n == "plunger")
        q = span(lambda n: n.startswith("leg"))
        out = [block("push button", BLACK, s), Body("plunger", cyl((g[0] + g[1]) / 2, (g[2] + g[3]) / 2, s[5], g[5], (g[1] - g[0]) / 2), CREAM)]
        out += [block("legs", TIN, (q[0], s[0], q[2], q[3], 0, 1.2)), block("legs", TIN, (s[1], q[1], q[2], q[3], 0, 1.2))]
    elif package.startswith("PinHeader"):
        low = span(lambda n: n.startswith("pin strip"))
        out = [block("pin strip", BLACK, low)]
        done = []
        for b in bodies:
            if b.name.startswith("shunt") and "contact" not in b.name:
                q = b.solid.bounding_box()
                done.append(q)
                out.append(block(b.name, BLACK, (q.min.X, q.max.X, q.min.Y, q.max.Y, low[5], q.max.Z)))
        for x, y in pins:
            if not any(q.min.X < x < q.max.X and q.min.Y < y < q.max.Y for q in done):
                out.append(block("pin", TIN, (x - .32, x + .32, y - .32, y + .32, low[5], span(lambda n: re.fullmatch(r"pin \d+", n))[5])))
    elif package.startswith("Pad"):
        out = [Body(b.name, cyl(x, y, 0, e[5], .95), K.SOLDER) for b, (x, y) in zip(bodies, pins)]
    else:                                                     # ceramic capacitors, converter: a block round the body, legs down to the board
        s = span(lambda n: not n.startswith(("leg", "pin")))
        out = [block(main.name, main.colour, s)]
        if s[4] > .4:
            out += [block("leg %d" % (i + 1), TIN, (x - .3, x + .3, y - .3, y + .3, 0, s[4])) for i, (x, y) in enumerate(pins)]
    return out
