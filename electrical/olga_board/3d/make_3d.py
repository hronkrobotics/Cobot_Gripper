"""Makes the 3D model of the finished OLGA board from the data in ../design. Designed, not built.

    python make_3d.py            writes olga_board_light.step and olga_board_light.glb (own simple shapes), olga_board.step and olga_board.glb
                                 (with the model of the maker of the XIAO, so git ignores these two), and for the gripper CAD
                                 mechanical/common/step/olga_board.step (the light one) and mechanical/common/olga_board_dims.py
    python make_3d.py check      overlaps, gaps, seats, plugs, light model against full model, reads the written files back
    python make_3d.py views      writes the pictures into img/, two of them exactly from above and from below
Options: --board FOLDER   another board folder, for example a copy with changes (its files then go into FOLDER/3d, and nothing goes to mechanical/ unless you add --cad-files)
         --cad FOLDER     folder with the maker's STEP model of the XIAO (default _media_in/cad in the repository), see README.md

Every part is read from the PARTS table when the script runs, so run it again after a change of the board.
Frame: millimetres, origin in the middle of the board outline, upper face of the board z = 0, component side +z, x along the 70 mm side (USB at +x).
The method, the reader and writer of the files and half of the shapes come from the stepper board, ../../stepper_board/3d.
Needs Python 3.12 and: pip install build123d numpy scipy shapely pillow manifold3d vtk gerbonara
"""
import importlib.util
import json
import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OWN = "--board" not in sys.argv
if OWN:
    ROOT = os.path.dirname(HERE)
else:
    i = sys.argv.index("--board")
    ROOT = os.path.abspath(sys.argv[i + 1])
    del sys.argv[i:i + 2]                                    # the first board has an option with the same name
sys.path[:0] = [os.path.join(ROOT, "design"), HERE]
for name in ("board", "shapes", "geom", "sexpr"):            # the data of THIS board, before the script of the first board looks for its own
    importlib.import_module(name)
sys.path.insert(0, os.path.join(REPO, "electrical", "stepper_board", "3d"))
first = importlib.util.spec_from_file_location("first_board_3d", os.path.join(REPO, "electrical", "stepper_board", "3d", "make_3d.py"))
M = importlib.util.module_from_spec(first)
first.loader.exec_module(M)

import numpy as np                                           # noqa: E402
import board as B                                            # noqa: E402
import cadio                                                 # noqa: E402
import geom                                                  # noqa: E402
import olga_parts as Q                                       # noqa: E402
import parts as K                                            # noqa: E402

L, W, T = M.L, M.W, M.T
OUT = os.path.join(ROOT, "3d")
FILE = lambda n: os.path.join(OUT, n)
COMMON = os.path.join(REPO, "mechanical", "common")
TITLE = "olga_board_rev_" + B.REV
r2 = M.r2

# shunts as fitted for normal use (table "Jumpers" in ../README.md). JP2, the RS485 end resistor, stays open
SHUNTS = {"JP1": [(1, 2), (3, 4)], "JP3": [(1, 2)]}
# What the build steps in ../README.md ask for. Used only while the part sits in this hole
SLIDE = {}                                                   # small resistor: (hole, body pushed this far toward pin 2, mm)
BEND = {}                                                    # wire: (first hole, push, + = to the left of the way, columns beside which it is pushed)
PUSHED = {"U2": ("P4", (0, -.1)), "U4": ("P9", (0, .1)), "C3": ("V6", (0, -.1))}      # the two sockets make room for C2, C3 leans away from the XIAO, mm



def xy(h):
    x, y = geom.hole_xy(h)
    return x - L / 2, y - W / 2


# --------------------------------------------------------------------------- the board with everything on it
def footprint(ref, made):
    """bodies of a part in the frame of its footprint"""
    p = B.PARTS[ref]
    key = (p["package"], p["value"])
    if ref in SLIDE and p["at"] == SLIDE[ref][0] and p["package"].startswith("R_Small"):
        return Q.res_small(geom.pkg(ref)["pins"][1][1], p["value"], SLIDE[ref][1])
    if key not in made:
        made[key] = Q.shape(p["package"], p["value"], {"xiao": M._xiao}) or M.placeholder(ref, geom.pkg(ref))
    out = list(made[key])
    at = {n: (x * B.P, y * B.P) for n, x, y in geom.pkg(ref)["pins"]}
    for a, b in SHUNTS.get(ref, []) if p["package"].startswith("PinHeader") else []:
        out += K.moved(K.shunt("shunt on pins %d and %d" % (a, b)), *min(at[a], at[b]), 0, 0 if at[a][1] == at[b][1] else 90)
    return out


def pushed(s, xa, long):
    """from where to where a wire is pushed aside, along its way"""
    c = lambda q: xy(q + "1")[0] - xa
    lo, hi = (c(s[2]) - 3.6, c(s[3]) + 3.6) if s[2] else (long * .62, long - 2.2)
    return max(lo, 1.4), hi


def wire(ref, net, a, b):
    (xa, ya), (xb, yb) = xy(a), xy(b)
    n = round((abs(xa - xb) + abs(ya - yb)) / B.P)
    turn = 0 if xb > xa else 180 if xb < xa else 90 if yb > ya else 270
    others = [q for q in B.NETS if q not in M.WIRE]
    colour = M.WIRE.get(net) or M.CYCLE[others.index(net) % len(M.CYCLE)]
    s = BEND.get(ref)
    if s and s[0] == a:
        return K.moved(Q.wire_bent(n, colour, s[1], *pushed(s, xa, n * B.P)), xa, ya, 0, turn)
    return K.moved(K.wire(n, colour), xa, ya, 0, turn)


def build(largest=False, light=False):
    """{reference: [Body, ...]}"""
    K.use(largest)
    pads = {}
    for ref, n, h, _, _ in geom.all_pads():
        pads.setdefault(ref, []).append((n, *xy(h)))
    screws = [K.cyl(x - L / 2, y - W / 2, -T - 1, 1, B.HOLE_D / 2) for x, y in B.HOLES]
    holes = [] if light else [K.cyl(x, y, -T - 1, 1, B.DRILL / 2) for x, y in sorted({q[1:] for v in pads.values() for q in v})]
    edge = lambda c: min(abs(abs(c.X) - L / 2), abs(abs(c.Y) - W / 2)) < 1e-3
    pcb = K.cut(K.box(-L / 2, L / 2, -W / 2, W / 2, -T, 0), *holes, *screws)
    out = {"PCB": [K.Body("circuit board", pcb, M.MASK, [(lambda c: -T + .01 < c.Z < -.01, M.PAD), (edge, M.FR4)])]}
    made = {}
    for ref, p in B.PARTS.items():
        bodies = footprint(ref, made)
        if light:
            bodies = Q.light(p["package"], bodies, [(x * B.P, y * B.P) for _, x, y in geom.pkg(ref)["pins"]])
        (x, y), (hole, push) = xy(p["at"]), PUSHED.get(ref, (None, None))
        if hole == p["at"]:
            x, y = x + push[0], y + push[1]
        out[ref] = K.moved(bodies, x, y, 0, 90 * p.get("rot", 0))
    for w in geom.wires():
        out[w[0]] = wire(*w)
        if light:
            out[w[0]] = light_wire(*w)
    if light:                                                # one plain peg for each joint: pad size, as long as the leg
        out["Solder"] = [K.Body("solder side", K.cyl(x, y, -T - peg(ref), -T, .95), K.SOLDER) for ref, v in pads.items() for _, x, y in v]
        return out
    cone, solder = K.joint(), []
    for ref, v in pads.items():
        legs = [(b.solid, b.solid.bounding_box()) for b in out[ref] if b.faces is None]
        for n, x, y in v:
            c = K.move(cone, x, y)
            near = [s for s, q in legs if q.min.Z < -T - .01 and q.min.X < x + 1 and q.max.X > x - 1 and q.min.Y < y + 1 and q.max.Y > y - 1]
            solder.append(K.Body("solder %s.%s" % (ref, n), K.cut(c, *near) if near else c, K.SOLDER))
    out["Solder"] = solder
    return out


def peg(ref):
    if ref in B.PARTS:
        k = B.PARTS[ref]["package"]
        if k.startswith("Pad"):
            return K.JOINT[2]
        for a, d in (("JST", 1.8), ("SW_", 1.9), ("DIP", 1.4), ("XIAO", 1.32), ("PinH", 1.45)):
            if k.startswith(a):
                return d
    return Q.LEGS


def light_wire(ref, net, a, b):
    """a box along the wire, three where it is pushed aside"""
    full = [q for q in wire(ref, net, a, b) if q.name == "insulation"][0]
    (xa, ya), (xb, yb) = xy(a), xy(b)
    n, r, z = abs(xa - xb) + abs(ya - yb), 1.47 / 2, full.solid.bounding_box().max.Z
    turn = 0 if xb > xa else 180 if xb < xa else 90 if yb > ya else 270
    s = BEND.get(ref)
    if s and s[0] == a:
        lo, hi = pushed(s, xa, n)
        cuts = [(0, lo - Q.RAMP / 2, 0), (lo - Q.RAMP / 2, hi + Q.RAMP / 2, s[1]), (hi + Q.RAMP / 2, n, 0)]
    else:
        cuts = [(0, n, 0)]
    return K.moved([K.Body("wire", K.box(u, v, w - (r if v - u > 1.5 else .33), w + (r if v - u > 1.5 else .33), 0, z), full.colour) for u, v, w in cuts], xa, ya, 0, turn)


# --------------------------------------------------------------------------- numbers for the gripper CAD
WHAT = {"J1": "robot cable: 24 V, GND, RS485 A and B", "J2": "motor lead: CAN, GND, 24 V", "J3": "sensor wires, soldered in, not fitted by default: 3.3 V, SCL, SDA, GND"}
PULL = 5.0                                                   # the plug slides 4.95 out of its header (JST drawing)
WIRE_TOP = 12.0                                              # top of the room for the wires of J3 (estimated), they are soldered and bend aside
USB_LONG = 24.4                                              # length of the plug body with its strain relief (Amphenol 191-PLC-932)


def plug_at(ref):
    p = B.PARTS[ref]
    s = Q.plug(p["package"])
    return s and K.move(s, *xy(p["at"]), 0, 90 * p.get("rot", 0))


def usb_plug(u):
    x = u["face_x"] + M.USB_PLUG["gap"]
    a, c = M.USB_PLUG["w"] / 2, M.USB_PLUG["h"] / 2
    return [x, u["centre_y"] - a, u["centre_z"] - c, x + USB_LONG, u["centre_y"] + a, u["centre_z"] + c]


def weights(parts):
    """{reference: grams}. Volume times density. Densities are typical values for the material, the solid makers' models have air inside, so this is an estimate of about 15 %"""
    rho = [("circuit board", 1.95), ("leg", 8.0), ("pin strip", 1.4), ("pin", 8.5), ("socket contact", 8.5), ("wire 22", 8.9), ("insulation", 1.4), ("solder", 8.5), ("metal tab", 8.9), ("transistor", 1.9), ("DIP-8 chip", 1.9), ("steel cover", 7.8),
           ("capacitor 100uF", 1.6), ("capacitor 100 nF", 3.5), ("resistor", 2.6), ("wirewound", 2.6), ("diode", 2.2), ("zener", 2.5), ("resettable", 2.6), ("24 V to 5 V converter", 2.1), ("XIAO board", 1.9), ("XIAO radio shield", 3.0),
           ("XIAO USB-C shell", 7.8), ("XIAO", 3.0), ("shunt", 1.6)]
    return {r: sum(b.solid.volume * next((q for k, q in rho if b.name.startswith(k)), 1.4) for b in v) / 1000 for r, v in parts.items()}


def numbers(parts, big):
    size = lambda p, ref: r2(np.hstack(M.span(p[ref])))
    env = {r: size(parts, r) for r in parts if r != "Solder"}
    top = {r: size(big, r)[5] for r in env}
    d = dict(parts=env, top_largest=top, usb=M.usb(parts), plugs={})
    d["mass"] = r2(sum(weights(parts).values()))
    d["highest"] = max((e[5], r) for r, e in env.items())
    d["below"] = max((r2(-T - e[2]), r) for r, e in env.items())
    names = {(r, n): t for r, n, t in B.PIN_TEXTS}
    for ref in WHAT:
        s, e = plug_at(ref), env[ref]
        q = s.bounding_box() if s else None
        a, c = ([q.min.X, q.min.Y, q.min.Z], [q.max.X, q.max.Y, q.max.Z]) if s else (e[:3], e[3:])
        both = np.r_[np.minimum(e[:3], a), np.maximum(e[3:], c)]
        both[2] = 0.0
        if s:                                                # contacts of the header, 2.50 apart
            at = sorted(((b.solid.bounding_box().center().X, b.solid.bounding_box().center().Y) for b in parts[ref] if b.name.startswith("pin")), key=lambda v: v[1])
        else:
            at = [xy(h) for h, _ in geom.pins(ref).values()]
        at = np.array(at)
        r = 1.25 if s else .8
        room = [*(at.min(0) - r), c[2], *(at.max(0) + r), B.PLUG_WIRES if s else WIRE_TOP]
        nets = geom.pins(ref)
        d["plugs"][ref] = dict(what=WHAT[ref], plug="XHP-%d" % len(at) if s else None, pins=len(at), dir="+z", header=e[:2] + [0.0] + e[3:], with_plug=r2(both), exit=r2([*at.mean(0), c[2]]),
                               cable_room=r2(room), wires=[(*r2(q), names.get((ref, n), nets[n][1]), nets[n][1]) for q, n in zip(at, sorted(nets))])
    return d


def dims_text(d):
    u, plug = d["usb"], r2(usb_plug(d["usb"]))
    led = next((r for r, p in B.PARTS.items() if p["package"].startswith("LED")), None)
    sw = next((r for r, p in B.PARTS.items() if p["package"].startswith("SW_")), None)
    mid = lambda r: r2([(d["parts"][r][0] + d["parts"][r][3]) / 2, (d["parts"][r][1] + d["parts"][r][4]) / 2])
    t = ['"""Numbers of the OLGA board, revision %s, that the bodies need. olga_shared.py reads this file by itself.' % B.REV,
         "Written by electrical/olga_board/3d/make_3d.py from the 3D model: do not edit, run the script again. Calculated, designed, not built.",
         "",
         "Millimetres. Origin: middle of the board outline, upper face = 0, component side up (+z), +x = the edge with the USB socket, +y = row 18, the edge under the cam of OLGA Link.",
         "Same frame as common/step/olga_board.step. Boxes are (x0, y0, z0, x1, y1, z1)."]
    t += ['"""', 'REV = "%s"' % B.REV,
          "SIZE = (%s, %s, %s)" % (L, W, T),
          "HOLES = %s      # M2, holes %.1f wide" % ([tuple(r2([x - L / 2, y - W / 2])) for x, y in B.HOLES], B.HOLE_D),
          "HEIGHT = 12.5            # room to keep free above the upper face. The electronics keep to %.1f" % B.MAX_HEIGHT,
          "HIGHEST = %.2f           # highest part of the model: %s. Second number of PARTS: with every part at its largest size" % d["highest"],
          "SOLDER = %.2f            # longest leg below the lower face: %s, when the legs are cut as README.md says" % d["below"],
          "",
          "# USB-C socket of the XIAO",
          "USB_SIDE = 1             # it looks to +x",
          "USB_V = %.2f             # middle of the opening along y" % u["centre_y"],
          "USB_H = %.2f             # middle of the opening above the upper face" % u["centre_z"],
          "USB_X = %.2f            # front face of the socket, %.2f inside the board edge. The datasheet of the XIAO allows up to 0.4 further out" % (u["face_x"], L / 2 - u["face_x"]),
          "USB_OPENING = (%.2f, %.2f)      # along y and z" % tuple(u["opening"]),
          "USB_SHELL = (%.2f, %.2f)        # outside of the metal shell" % (u["shell_y"][1] - u["shell_y"][0], u["shell_z"][1] - u["shell_z"][0]),
          "USB_PLUG = (%.1f, %.1f)          # largest body of a cable plug, along y and z" % (M.USB_PLUG["w"], M.USB_PLUG["h"]),
          "USB_PLUG_BOX = %s      # that plug pushed in, body and strain relief. It is higher than HEIGHT: give it its own opening" % (tuple(plug),),
          "",
          "# Plugs and wire pads. dir = the way the plug comes out and the wires leave: straight up. header = the part on the board, with_plug = header and plug from the board up,",
          "# exit = middle of the upper face of the plug, where the wires come out. wires = one line for each pin, pin 1 first: x, y, print, net.",
          "# cable_room = keep this free for the wires, from the plug up to %.0f mm above the board. The plug needs %.0f mm of lift to come out (JST drawing), better 6." % (B.PLUG_WIRES, PULL),
          "# J1 and J2: the side with the two locking slots looks to -x. J3 has no plug (plug=None): four pads, its wires are soldered in from above.",
          "PLUGS = {"]
    for r, q in d["plugs"].items():
        t.append('    "%s": dict(what="%s", plug=%s, pins=%d, dir="%s",\n               header=%s,\n               with_plug=%s,\n               exit=%s,\n               cable_room=%s,\n               wires=[%s]),'
                 % (r, q["what"], '"%s"' % q["plug"] if q["plug"] else None, q["pins"], q["dir"], tuple(q["header"]), tuple(q["with_plug"]), tuple(q["exit"]), tuple(q["cable_room"]),
                    ", ".join('(%.2f, %.2f, "%s", "%s")' % w for w in q["wires"])))
    t += ["}"]
    if sw:
        t.append("BUTTON = (%.2f, %.2f, %.2f)      # %s: middle x, y and top" % (*mid(sw), d["parts"][sw][5], sw))
    if led:
        t.append("LED = (%.2f, %.2f, %.2f)         # %s: middle x, y and top" % (*mid(led), d["parts"][led][5], led))
    t += ["", "MASS = %.1f              # g, calculated: volume of the drawn parts times density, without the two cable plugs" % d["mass"]]
    t += ["", "# reference: (box with legs, top at the largest size the maker allows), highest first", "PARTS = {"]
    for r, e in sorted(d["parts"].items(), key=lambda q: -q[1][5]):
        if r != "PCB":
            t.append('    "%s": (%s, %.2f),' % (r, tuple(e), d["top_largest"][r]))
    return "\n".join(t + ["}", ""])


def for_cad():
    return (OWN or "--cad-files" in sys.argv) and "--no-cad-files" not in sys.argv


# --------------------------------------------------------------------------- files
def write_glb(path, parts, light=False):
    g = cadio.Glb(TITLE + ("_light" if light else ""), "Designed, not built. " + ("Simple shapes, sizes from datasheets." if light else "XIAO model by Seeed Studio, the rest drawn from datasheets."))
    g.j["asset"]["generator"] = "electrical/olga_board/3d/make_3d.py"
    names = {}
    flat = M.prims({r: v for r, v in parts.items() if r != "Solder"})
    v, n = M.cones()
    flat["Solder"] = {K.SOLDER: (v - [L / 2, W / 2, 0], n)}
    for ref, by in flat.items():
        ps = []
        for key, (v, n) in by.items():
            if key in ("top", "bottom"):
                ps.append((g.material("board " + key, M.MASK, False, M.board_picture(key == "bottom")), v, n, M.uv(v + [L / 2, W / 2, 0])))
            else:
                metal = key in K.METAL or ref == "U1" and .6 < min(key) and max(key) - min(key) < .12
                ps.append((g.material(names.setdefault(key, "colour %d" % (len(names) + 1)), key, metal), v, n, None))
        p = B.PARTS.get(ref, {})
        w = next((w for w in geom.wires() if w[0] == ref), None)
        g.add(ref, ps, {k: v for k, v in dict(ref=ref, name=p.get("name", "").replace("**", "") or ("Wire, net %s, %s to %s" % w[1:] if w else None), value=p.get("value"), what=p.get("what")).items() if v})
    g.save(path)
    return g.tris


def nodes(parts):
    return [(r, [(b.name, b.solid.wrapped, b.colour, M.painted(b)) for b in v]) for r, v in parts.items()]


# --------------------------------------------------------------------------- checks
def mesh(s):
    import manifold3d as m3
    v, t, _ = cadio.closed_mesh(s.wrapped, .02, .3)
    return m3.Manifold(m3.Mesh64(v, t.astype(np.uint64)))


def check():
    t0, fails = time.time(), 0

    def say(ok, text):
        nonlocal fails
        fails += not ok
        print(("PASS  " if ok else "FAIL  ") + text)
    big = build(True)
    sol2, _ = M.solids_of(big)
    parts = build()
    missing = sorted({r for r in parts for b in parts[r] if b.name.startswith("PLACEHOLDER")})
    say(not missing, "every package has a drawn shape" if not missing else "drawn as plain blocks: " + ", ".join(missing))
    sol, bad = M.solids_of(parts)
    say(not bad, "%d solids, all closed" % len(sol) if not bad else "not closed, checked with their hull: %s" % bad)
    hit, gap = M.clashes(sol, .5)
    say(not hit, "no overlap between any two solids, middle sizes" if not hit else "%d overlaps, middle sizes" % len(hit))
    for h in hit[:20]:
        print("        %.3f mm3  %s (%s) and %s (%s), %s mm" % h)
    print("      small gaps between parts, middle sizes: " + "; ".join("%s to %s %.2f" % (a, b, g) for g, a, b, _, _ in gap if g < .3 and "Solder" not in (a, b)))
    hit2, _ = M.clashes([s for s in sol2 if s[0] != "Solder"])
    hit2 = [h for h in hit2 if h[1] != h[3]]
    print("      with every part at its largest size, " + ("nothing overlaps" if not hit2 else "these overlap by: " + "; ".join("%s and %s %.2f" % (h[1], h[3], min(h[5])) for h in hit2)))
    # places against the electronics data: every pad must have a leg in its hole, every body must stand on its print
    legs = {}
    for r, n, m, lo, hi, maker in sol:
        if r in B.PARTS and lo[2] < -T - .1:
            for q in m.slice(-T - .5).to_polygons():
                legs.setdefault(r, []).append((np.min(q, 0) + np.max(q, 0)) / 2)
    worst = 0
    for ref, n, h, _, _ in geom.all_pads():
        if ref in legs:
            worst = max(worst, min(np.hypot(*(q - xy(h))) for q in legs[ref]))
    say(worst < .15, "every part has a leg in each of its holes, %.2f mm beside the middle at most (JST pins are 2.50 apart, the holes 2.54)" % worst)
    off = []
    for ref in B.PARTS:
        pad = [np.r_[xy(h), xy(h)] + [L / 2 - 1, W / 2 - 1, L / 2 + 1, W / 2 + 1] for h, _ in geom.pins(ref).values()]
        a = np.array(geom.bodies(ref) + geom.rects(ref, "module") + pad) - [L / 2, W / 2, L / 2, W / 2]
        e = M.span(parts[ref])
        over = max(a[:, 0].min() - e[0][0], a[:, 1].min() - e[0][1], e[1][0] - a[:, 2].max(), e[1][1] - a[:, 3].max())
        if over > .3:
            off.append("%s %.2f" % (ref, over))
    say(not off, "no part reaches more than 0.3 mm over the outline and the pads that board.py gives it" if not off else "reach over their outline in board.py: " + ", ".join(off))
    # seat of the XIAO
    z = K.size("low")["h"]
    pads = np.array([xy(h) for r, _, h, _, _ in geom.all_pads() if r == "U1"])
    seen = []
    for at, board in ((z - .6, False), (z + Q.STRIP + .7, True)):
        d = np.full(len(pads), 9.0)
        for r, n, m, *_ in sol:
            if r == "U1" and "socket" not in n and ("board" in n) == board:
                for q in m.slice(at).to_polygons():
                    a, b = np.min(q, 0), np.max(q, 0)
                    if max(b - a) < 1.3:
                        d = np.minimum(d, np.hypot(*((a + b) / 2 - pads).T))
        seen.append(d)
    say(max(q.max() for q in seen) < .05, "U1: %d pins in the low sockets and %d holes of the XIAO right over the pads, %.3f mm off at most" % (*[int((q < .05).sum()) for q in seen], max(q.max() for q in seen)))
    # plugs
    d = numbers(parts, big)
    K.use(False)
    plugs = {r: mesh(plug_at(r)) for r, e in d["plugs"].items() if e["plug"]}
    q = usb_plug(d["usb"])
    plugs["USB cable plug"] = mesh(K.box(q[0], q[3], q[1], q[4], q[2], q[5]))
    for r, e in d["plugs"].items():
        q = e["cable_room"]
        plugs["wires of " + r] = mesh(K.box(q[0], q[3], q[1], q[4], q[2], q[5]))
        if e["plug"]:                                        # the way of the plug when it is pulled
            q = e["with_plug"]
            plugs["way of " + r] = mesh(K.box(q[0], q[3], q[1], q[4], 7.1, q[5] + PULL))
    touch = [(n, s[0], s[1], round((m ^ s[2]).volume(), 3)) for n, m in plugs.items() for s in sol if (m ^ s[2]).volume() > 2e-3]
    touch += [(n, k, "", round((plugs[n] ^ plugs[k]).volume(), 3)) for n in ("J1", "way of J1") for k in ("J2", "way of J2") if (plugs[n] ^ plugs[k]).volume() > 2e-3]
    say(not touch, "the plugs of J1 and J2, the way they come out, the room for the wires of J1 to J3 and a USB cable plug: nothing in their way" if not touch else "in the way of a plug: %s" % touch)
    # heights
    for ref in B.PARTS:
        k, e = geom.pkg(ref)["height"], d["parts"][ref][5]
        if abs(e - k) > .25 and not B.PARTS[ref]["package"].startswith("JST"):
            print("      note: %s is %.2f high here (%.2f at the largest size), %.2f in shapes.py" % (ref, e, d["top_largest"][ref], k))
    say(max(d["top_largest"].values()) <= B.MAX_HEIGHT, "highest part %.2f mm (%s), %.2f at the largest size, limit %.1f" % (*d["highest"], max(d["top_largest"].values()), B.MAX_HEIGHT))
    say(d["below"][0] <= B.SOLDER_SIDE, "longest leg %.2f mm below the board (%s), limit %.1f" % (*d["below"], B.SOLDER_SIDE))
    w = weights(parts)
    print("      mass %.1f g (calculated): %s" % (sum(w.values()), ", ".join("%s %.1f" % (r, g) for r, g in sorted(w.items(), key=lambda q: -q[1])[:12])))
    # light model
    small = build(light=True)
    K.use(False)
    sl, bad = M.solids_of(small)
    import manifold3d as m3
    out, wide = [], []
    for r in parts:
        a, b = M.span(parts[r]), M.span(small[r])
        if r != "Solder":
            off = max(np.abs(a[0][:2] - b[0][:2]).max(), np.abs(a[1] - b[1]).max())
            if off > .35:
                wide.append("%s %.2f" % (r, off))
        near = [s[2].hull() if s[1] == "XIAO USB-C shell" else s[2] for s in sl if s[0] in (r, "Solder", "PCB")]      # hull: the mouth of the USB socket counts as closed
        cover = m3.Manifold.batch_boolean([m.minkowski_sum(m3.Manifold.cube([.7] * 3, True)) for m in near], m3.OpType.Add)
        rest = [(round((s[2] - cover).volume(), 2), s[1]) for s in sol if s[0] == r and (s[2] - cover).volume() > .02]
        if rest:
            out.append("%s: %s" % (r, rest[:5]))
    say(not bad and not wide, "light model: boxes of all parts agree with the full model within 0.35 mm" if not wide else "light model, boxes differ: " + ", ".join(wide))
    say(not out, "light model: nothing of any part stands out of it by more than 0.35 mm" if not out else "stands out of the light model by more than 0.35 mm: " + "; ".join(out))
    hl, _ = M.clashes([s for s in sl], 0, .05)
    print("      overlaps inside the light model: " + ("none" if not hl else "; ".join("%s and %s %.2f mm3" % (h[1], h[3], h[0]) for h in hl[:12])))
    # files
    for name, model in (("olga_board.step", parts), ("olga_board_light.step", small)):
        back = cadio.read_step(FILE(name))
        refs = {}
        for path, s, c, _ in back:
            refs.setdefault(path[-2], []).append((path[-1], s, c))
        same = set(refs) == set(model) and all(len(refs[r]) == len(model[r]) for r in model)
        worst = max((max(abs(M.Solid(s).volume - b.solid.volume), (M.Solid(s).center() - b.solid.center()).length) for r in model for (_, s, _), b in zip(refs.get(r, []), model[r])), default=9)
        named = all((n or len(v) == 1) and c for v in refs.values() for n, _, c in v)
        faces = sum(len(cadio.faces(b.solid.wrapped)) for v in model.values() for b in v)
        say(same and worst < 1e-3 and named, "%s read back: %d solids in %d named parts, all with a colour, %d faces, %.2f MB, volumes and centres within %.5f" % (name, len(back), len(refs), faces, os.path.getsize(FILE(name)) / 1e6, worst))
    raw = open(FILE("olga_board.glb"), "rb").read()
    j = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    kids, off = [j["nodes"][i] for i in j["nodes"][0]["children"]], 0
    for q in kids:
        a = [j["accessors"][p["attributes"]["POSITION"]] for p in j["meshes"][q["mesh"]]["primitives"]]
        ends = np.r_[np.min([k["min"] for k in a], 0), np.max([k["max"] for k in a], 0)] * q["scale"][0]
        off = max(off, np.abs(ends - d["parts"].get(q["name"], ends)).max())
    say([q["name"] for q in kids] == list(parts) and off < .1, "GLB read back: %d parts, %.2f MB, size and place of every part within %.2f mm of the model" % (len(kids), len(raw) / 1e6, off))
    if for_cad():
        a, b = open(FILE("olga_board_light.step"), "rb").read(), open(os.path.join(COMMON, "step", "olga_board.step"), "rb").read()
        say(a == b, "mechanical/common/step/olga_board.step is the light model")
        space = {}
        exec(open(os.path.join(COMMON, "olga_board_dims.py"), encoding="utf-8").read(), space)
        say(open(os.path.join(COMMON, "olga_board_dims.py"), encoding="utf-8").read() == dims_text(d), "mechanical/common/olga_board_dims.py is up to date, rev " + space["REV"])
    print("%s, %.0f s" % ("all passed" if not fails else "%d FAILED" % fails, time.time() - t0))
    return 1 if fails else 0


# --------------------------------------------------------------------------- pictures


VIEWS = {"front_right": ((.75, -1, .95), (0, 0, 1)), "back_left": ((-.8, 1, .9), (0, 0, 1)), "below": ((-.4, .8, -1.3), (0, 0, 1)), "above": ((0, 0, 1), (0, 1, 0)), "under": ((0, 0, -1), (0, 1, 0))}


def main():
    what = next((a for a in sys.argv[1:] if a in ("check", "views")), "build")
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    if what == "check":
        return check()
    t0 = time.time()
    if what == "views":
        light = "light" in sys.argv
        parts = {r: K.moved(v, L / 2, W / 2) for r, v in build(light=light).items()}
        for n, (v, up) in VIEWS.items():
            if not light or n in ("front_right", "below"):
                print(M.picture(parts, os.path.join(OUT, "img", ("light_" if light else "") + n + ".jpg"), v, up))
        return 0
    big = build(True)
    d = numbers(build(), big)
    parts = build()
    cadio.write_step(FILE("olga_board.step"), TITLE, nodes(parts))
    n = write_glb(FILE("olga_board.glb"), parts)
    small = build(light=True)
    cadio.write_step(FILE("olga_board_light.step"), TITLE + "_light", nodes(small))
    write_glb(FILE("olga_board_light.glb"), small, light=True)
    if for_cad():
        with open(os.path.join(COMMON, "step", "olga_board.step"), "wb") as f:
            f.write(open(FILE("olga_board_light.step"), "rb").read())
        with open(os.path.join(COMMON, "olga_board_dims.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write(dims_text(d))
    mb = lambda f: os.path.getsize(FILE(f)) / 1e6
    print("%d parts, %d solids. STEP %.1f MB, light STEP %.2f MB with %d solids, GLB %.2f MB with %d triangles, %.0f s"
          % (len(parts), sum(map(len, parts.values())), mb("olga_board.step"), mb("olga_board_light.step"), sum(map(len, small.values())), mb("olga_board.glb"), n, time.time() - t0))
    print("highest %.2f %s, below the board %.2f %s, mass %.1f g, USB %s" % (*d["highest"], *d["below"], d["mass"], d["usb"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
