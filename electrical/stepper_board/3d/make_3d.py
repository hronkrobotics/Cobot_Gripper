"""Makes the 3D model of the finished controller board from the data in ../design. Designed, not built.

    python make_3d.py                 writes controller_board.step, controller_board.glb and controller_board.json (about a minute)
    python make_3d.py check           overlaps and gaps between all parts, seats of the modules, plugs, and reads the written files back
    python make_3d.py views           writes three pictures into img/
Options: --board NAME   other data file in ../design, for example my_board (then my_shapes.py is used when it is there)
         --cad FOLDER   folder with the makers' STEP models (default ../../../_media_in/cad), see README.md

Every part is read from the PARTS table when the script runs, so run it again after a change of the board.
Frame: millimetres, origin at the lower left corner of the board on the component side, x right, y up, z out of the component side.
Needs Python 3.12 and: pip install build123d numpy scipy shapely pillow manifold3d vtk gerbonara
"""
import importlib
import io
import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, "..", "design")
sys.path[:0] = [HERE, DESIGN]


def option(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


BOARD = option("--board", "board")
if BOARD != "board":                                         # geom.py then works with the other board
    sys.modules["board"] = importlib.import_module(BOARD)
    other = BOARD.replace("board", "shapes")
    if os.path.exists(os.path.join(DESIGN, other + ".py")):
        sys.modules["shapes"] = importlib.import_module(other)

import numpy as np                                           # noqa: E402
import board as B                                            # noqa: E402
import geom                                                  # noqa: E402
import cadio                                                 # noqa: E402
import parts as K                                            # noqa: E402
from build123d import Face, Location, Solid                  # noqa: E402

CAD = option("--cad", os.path.join(HERE, "..", "..", "..", "_media_in", "cad"))
OUT = lambda ext: os.path.join(HERE, "controller_board." + ext)
TITLE = "controller_board_rev_" + B.REV
L, W = B.BOARD
T = B.THICK

# shunts as fitted for a DRV8825 driver (table in ../README.md). JP2, the bus end resistor, stays open
SHUNTS = {"JP1": [(1, 2), (3, 4)], "JP3": [(1, 2)], "JP4": [(1, 2)]}
# These lie against a socket, so they have to be pushed aside in their holes. Used only while the part sits in this hole
PUSHED = {"R1": ("N6", (0.18, 0.0)), "C3": ("H17", (0.0, 0.10))}
MASK, COPPER, PAD, PRINT, FR4 = (.043, .365, .231), (.184, .604, .365), (.85, .85, .82), (1, 1, 1), (.62, .60, .36)      # same colours as docs/board_top.png
WIRE = {"24V_IN": (.84, .15, .16), "24V_F": (.84, .15, .16), "24V": (.84, .15, .16), "GND": (.13, .13, .13), "5V_REG": (.88, .48, 0), "5V": (.88, .48, 0), "3V3": (.69, .09, .61)}
CYCLE = [(.12, .47, .71), (.17, .55, .24), (.55, .34, .29), (.06, .62, .62), (.48, .31, .75), (.35, .49, 0), (.76, .09, .36), (.23, .36, .86)]      # same colours as the perfboard picture


# --------------------------------------------------------------------------- the makers' models, underside of their boards at z = 0, frame of the footprint
def _maker(file, at):
    f = os.path.join(CAD, file)
    if not os.path.exists(f):
        raise SystemExit("The maker's model is missing: %s\nREADME.md says where to get it." % f)
    out = []
    for path, s, colour, paint in cadio.read_step(f):
        out.append(K.Body(next(n for n in reversed(path) if n), Solid(s).moved(at), colour or (.6, .6, .6), (), paint))
    return out


def _xiao(cache=[]):
    if not cache:
        big = {"SOLID": "XIAO board", "Shield": "XIAO radio shield", "CHAMFER9": "XIAO USB-C shell", "MIRROR2": "XIAO USB-C tongue", "CUT-EXTRUDE5": "XIAO USB-C insert", "U.FL-R-SMT-1_10_ v1": "XIAO antenna socket"}
        cache += _maker("seeed_xiao_esp32s3/x/XIAO-ESP32S3 v2.step", Location((5.879, 1.509, .25), (90, 0, 0)))
        for i, b in enumerate(cache):
            b.name = big.get(b.name, "XIAO detail %d" % (i + 1))
    return cache


def _driver(cache=[]):
    if not cache:
        cache += _maker("pololu_drv8825/drv8825.step", Location((-1.27, -1.27, 0)))
        for b in cache:
            q = b.solid.center()
            b.name = "DRV8825 driver board" if q.Z > 0 else "DRV8825 pin strip, pins " + ("1 to 8" if q.X < 5 else "9 to 16")
    return cache


# --------------------------------------------------------------------------- the board with everything on it
def placeholder(ref, k):
    print("NO 3D SHAPE YET for %s, package %s: drawn as a plain block" % (ref, k["name"]))
    return [K.Body("PLACEHOLDER %s" % k["name"], K.box(a[0], a[2], a[1], a[3], .02, k["height"]), (.95, .35, .75)) for a in k["body"][:1]]


def build(largest=False, push=True):
    """{reference: [Body, ...]} in the board frame"""
    K.use(largest)
    pads = {}
    for ref, n, h, _, _ in geom.all_pads():
        pads.setdefault(ref, []).append((n, *geom.hole_xy(h)))
    holes = [K.cyl(x, y, -T - 1, 1, B.DRILL / 2) for x, y in sorted({q[1:] for v in pads.values() for q in v})] + [K.cyl(x, y, -T - 1, 1, B.HOLE_D / 2) for x, y in B.HOLES]
    edge = lambda c: min(abs(c.X), abs(c.X - L), abs(c.Y), abs(c.Y - W)) < 1e-3
    out = {"PCB": [K.Body("circuit board", K.cut(K.box(0, L, 0, W, -T, 0), *holes), MASK, [(lambda c: -T + .01 < c.Z < -.01, PAD), (edge, FR4)])]}
    made, cad = {}, {"xiao": _xiao, "driver": _driver}
    for ref, p in B.PARTS.items():
        key = (p["package"], p["value"])
        if key not in made:
            made[key] = K.shape(p["package"], p["value"], cad) or placeholder(ref, geom.pkg(ref))
        bodies = list(made[key])
        at = {n: (x * B.P, y * B.P) for n, x, y in geom.pkg(ref)["pins"]}
        for a, b in SHUNTS.get(ref, []) if p["package"].startswith("PinHeader") else []:
            if a not in at or b not in at:
                raise SystemExit("SHUNTS in make_3d.py does not fit %s on this board, please correct it" % ref)
            turn = 0 if at[a][1] == at[b][1] else 90
            bodies += K.moved(K.shunt("shunt on pins %d and %d" % (a, b)), *min(at[a], at[b]), 0, turn)
        x, y = geom.hole_xy(p["at"])
        hole, (dx, dy) = PUSHED.get(ref, (None, (0, 0))) if push else (None, (0, 0))
        if hole == p["at"]:
            x, y = x + dx, y + dy
        out[ref] = K.moved(bodies, x, y, 0, 90 * p.get("rot", 0))
    others = [n for n in B.NETS if n not in WIRE]
    for ref, net, a, b in geom.wires():
        (xa, ya), (xb, yb) = geom.hole_xy(a), geom.hole_xy(b)
        n = round((abs(xa - xb) + abs(ya - yb)) / B.P)
        turn = 0 if xb > xa else 180 if xb < xa else 90 if yb > ya else 270
        out[ref] = K.moved(K.wire(n, WIRE.get(net) or CYCLE[others.index(net) % len(CYCLE)]), xa, ya, 0, turn)
    cone, solder = K.joint(), []
    for ref, v in pads.items():
        legs = [(b.solid, b.solid.bounding_box()) for b in out[ref] if b.faces is None]       # the makers' modules end inside their sockets
        for n, x, y in v:
            c = K.move(cone, x, y)
            near = [s for s, q in legs if q.min.Z < -T and q.min.X < x + 1 and q.max.X > x - 1 and q.min.Y < y + 1 and q.max.Y > y - 1]
            solder.append(K.Body("solder %s.%s" % (ref, n), K.cut(c, *near) if near else c, K.SOLDER))
    out["Solder"] = solder
    return out


def painted(b):
    """{face index: colour} of a body"""
    if b.faces is not None or not b.paint:
        return b.faces or {}
    out = {}
    for i, f in enumerate(cadio.faces(b.solid.wrapped)):
        c = Face(f).center()
        for test, colour in b.paint:
            if test(c):
                out[i] = colour
    return out


# --------------------------------------------------------------------------- numbers for the box
def span(bodies):
    """((x0, y0, z0), (x1, y1, z1))"""
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for b in bodies:
        if b.faces is not None:                                # maker's model: measured on the triangles, much faster
            v = np.vstack([v for _, v, _ in cadio.triangles(b.solid.wrapped, .02, .3)])
            a, c = v.min(0), v.max(0)
        else:
            q = b.solid.bounding_box()
            a, c = np.array([q.min.X, q.min.Y, q.min.Z]), np.array([q.max.X, q.max.Y, q.max.Z])
        lo, hi = np.minimum(lo, a), np.maximum(hi, c)
    return lo, hi


def r2(v):
    return [round(float(q) + 0.0, 2) for q in v] if np.ndim(v) else round(float(v) + 0.0, 2)


def plug_box(ref):
    s = K.jst_xh_plug(len(geom.pkg(ref)["pins"]))
    x, y = geom.hole_xy(B.PARTS[ref]["at"])
    return K.move(s, x, y, 0, 90 * B.PARTS[ref].get("rot", 0))


def usb(parts):
    """front face and opening of the USB-C shell, measured on the maker's model in its place"""
    shell = next(b for b in parts["U1"] if b.name == "XIAO USB-C shell").solid
    lo, hi = span([b for b in parts["U1"] if b.name == "XIAO USB-C shell"])
    rim = max((f for f in shell.faces() if abs(f.center().X - hi[0]) < 1e-3), key=lambda f: f.outer_wire().bounding_box().size.Y)
    q = max((w.bounding_box() for w in rim.inner_wires()), key=lambda q: q.size.Y)
    return dict(face_x=r2(hi[0]), centre_y=r2(q.center().Y), centre_z=r2(q.center().Z), opening=r2([q.size.Y, q.size.Z]),
                shell_y=r2([rim.bounding_box().min.Y, rim.bounding_box().max.Y]), shell_z=r2([rim.bounding_box().min.Z, rim.bounding_box().max.Z]))


# body of the largest USB-C cable plug (Amphenol 191-PLC-932, 12.5 x 6.6 mm). It stays 0.45 mm or more in front of the socket
USB_PLUG = dict(w=12.5, h=6.6, gap=.45, length=24.4)


def numbers(parts, big):
    size = lambda p, ref: r2(np.hstack(span(p[ref])))
    env = {ref: size(parts, ref) for ref in parts if ref != "Solder"}
    env_big = {ref: size(big, ref) for ref in big if ref != "Solder"}
    tall = sorted(((env[r][5], env_big[r][5], r) for r in env if r != "PCB"), reverse=True)
    out = dict(about="Written by make_3d.py, do not edit. Calculated from the 3D model, designed, not built. mm, origin at the lower left corner of the board on the component side, x right, y up, z out of the component side.",
               board=dict(rev=B.REV, size=[L, W, T], holes=[list(h) for h in B.HOLES], hole_d=B.HOLE_D, pads=len({h for _, _, h, _, _ in geom.all_pads()})),
               tallest=[dict(ref=r, top=a, top_largest=b) for a, b, r in tall[:6]],
               below_board=dict(deepest=r2(-T - min(e[2] for e in env.values())), ref=min(env, key=lambda r: env[r][2]),
                                per_part={r: r2(-T - e[2]) for r, e in sorted(env.items(), key=lambda q: q[1][2]) if e[2] < -T}))
    if B.PARTS.get("U1", {}).get("package") == "XIAO_2x07_Socket":
        u = usb(parts)
        x = u["face_x"] + USB_PLUG["gap"]
        u["behind_board_edge"] = r2(L - u["face_x"])
        u["cable_plug_body"] = r2([x, u["centre_y"] - USB_PLUG["w"] / 2, u["centre_z"] - USB_PLUG["h"] / 2, x + USB_PLUG["length"], u["centre_y"] + USB_PLUG["w"] / 2, u["centre_z"] + USB_PLUG["h"] / 2])
        out["usb"] = u
    for ref, p in B.PARTS.items():
        if p["package"].startswith("LED"):
            lens = [b for b in parts[ref] if not b.name.startswith("leg")]
            tip = max((f.center() for f in lens[0].solid.faces()), key=lambda c: c.X)
            out["led"] = dict(ref=ref, tip_x=r2(tip.X), tip_x_largest=r2(span([b for b in big[ref] if not b.name.startswith("leg")])[1][0]), axis_y=r2(tip.Y), axis_z=r2(tip.Z), lens_diameter=K.SIZES["led"][0]["D"], body=r2(np.hstack(span(lens))))
        if p["package"].startswith("SW_Push"):
            lo, hi = span([b for b in parts[ref] if b.name == "plunger"])
            out["button"] = dict(ref=ref, centre=r2([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]), top=r2(hi[2]), plunger_diameter=r2(hi[0] - lo[0]))
    out["cable_headers"] = {}
    for ref, p in B.PARTS.items():
        if p["package"].startswith("JST_XH"):
            q = plug_box(ref).bounding_box()
            a = np.minimum(env[ref][:3], [q.min.X, q.min.Y, q.min.Z])
            c = np.maximum(env[ref][3:], [q.max.X, q.max.Y, q.max.Z])
            turn = B.PARTS[ref].get("rot", 0) % 4
            out["cable_headers"][ref] = dict(header=env[ref][:2] + [0.0] + env[ref][3:], with_plug=r2([a[0], a[1], 0, c[0], c[1], c[2]]), slotted_side=("+y", "-x", "-y", "+x")[turn], wires="leave upwards from the plug")
    out["parts"] = {r: dict(box=e, top_largest=env_big[r][5]) for r, e in env.items()}
    return out


def save_json(path, d):
    def line(v):
        return json.dumps(v, ensure_ascii=False)
    rows = []
    for k, v in d.items():
        if k in ("parts", "cable_headers"):
            rows.append(' %s: {\n%s\n }' % (line(k), ",\n".join("  %s: %s" % (line(a), line(b)) for a, b in v.items())))
        else:
            rows.append(" %s: %s" % (line(k), line(v)))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(rows) + "\n}\n")


# --------------------------------------------------------------------------- pictures of the bare board for the GLB, and triangles by colour
def board_picture(bottom, k=22):
    """PNG of one side in board coordinates, seen from the component side, k pixels per mm"""
    from PIL import Image, ImageDraw
    from shapely.ops import unary_union
    from sexpr import text_strokes
    s = 2 * k
    im = Image.new("RGB", (round(L * s), round(W * s)), tuple(round(c * 255) for c in MASK))
    d = ImageDraw.Draw(im)
    rgb = lambda c: tuple(round(q * 255) for q in c)
    xy = lambda pts: [(x * s, (W - y) * s) for x, y in pts]

    def fill(g, colour):
        for q in getattr(g, "geoms", [g]):
            if not q.is_empty and q.geom_type == "Polygon":
                d.polygon(xy(q.exterior.coords), fill=rgb(colour))

    def stroke(pts, w, colour):
        d.line(xy(pts), fill=rgb(colour), width=round(w * s), joint="curve")
        for x, y in (pts[0], pts[-1]):
            d.ellipse([(x - w / 2) * s, (W - y - w / 2) * s, (x + w / 2) * s, (W - y + w / 2) * s], fill=rgb(colour))
    if bottom or B.PRINT_JUMPERS:
        runs = geom.segments() if bottom else [(n, a, b) for _, n, a, b in geom.wires()]
        for net, a, b in runs:
            stroke([geom.hole_xy(a), geom.hole_xy(b)], geom.width(net), COPPER)
    fill(unary_union([geom.pads_union()]), PAD)
    if not bottom:
        for ref in geom.refs():
            for p in geom.silk_trimmed(ref):
                if p[0] == "fill":
                    d.polygon(xy(p[1]), fill=rgb(PRINT))
                else:
                    stroke(geom.arc_points(p[1], p[2], 0, 360, 72) if p[0] == "circle" else p[1], geom.SILK_W, PRINT)
    for t in geom.labels():
        if (t["side"] == "B") == bottom:
            for q in text_strokes(t["text"], t["x"], t["y"], t["size"], t["rot"] if not bottom else -t["rot"], mirror=bottom, wide=t.get("wide", 1.0)):
                stroke(q, geom.SILK_W, PRINT)
    im = im.resize((round(L * k), round(W * k)), Image.LANCZOS).quantize(24, dither=Image.Dither.NONE)
    f = io.BytesIO()
    im.save(f, "PNG", optimize=True)
    return f.getvalue()


def prims(parts, own=(.04, .5, .3), legs=(.04, .8, .22), holes=(.05, .8, .36), maker=(.06, .8, .22)):
    """{reference: {colour or 'top' or 'bottom': (corners, normals)}}, three corners in a row are a triangle, triangles of one colour joined.
    own, legs, holes (and solder), maker = (distance to the true shape, angle between facets, shortest edge)"""
    out = {}
    for ref, bodies in parts.items():
        got = {}
        for b in bodies:
            paint = painted(b)
            fine = maker if b.faces is not None else holes if ref in ("PCB", "Solder") else legs if "leg" in b.name or "pin" in b.name else own
            v, t, f = cadio.closed_mesh(b.solid.wrapped, *fine)
            n, corners = cadio.shade(v, t), v[t.reshape(-1)]
            for i in np.unique(f):
                pick = np.repeat(f == i, 3)
                p, q = corners[pick], n[pick]
                key = paint.get(int(i), b.colour)
                if key == MASK:
                    key = "top" if p[0, 2] > -.1 else "bottom"
                got.setdefault(key, []).append((p, q))
        out[ref] = {key: (np.vstack([q[0] for q in v]), np.vstack([q[1] for q in v])) for key, v in got.items()}
    return out


def uv(v):
    return np.column_stack([v[:, 0] / L, 1 - v[:, 1] / W])


def cones(n=10):
    """(corners, normals) of all solder joints as plain cones with n sides, much lighter than the true ones with the legs cut out"""
    a = 2 * np.pi * np.arange(n + 1) / n
    ring = lambda r, z: np.column_stack([r * np.cos(a), r * np.sin(a), np.full(n + 1, z)])
    up, low = ring(K.JOINT[0], -T), ring(K.JOINT[1], -T - K.JOINT[2])
    side = np.column_stack([np.cos(a), np.sin(a), np.full(n + 1, (K.JOINT[1] - K.JOINT[0]) / K.JOINT[2])])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    v = [q for i in range(n) for q in (up[i], low[i], low[i + 1], up[i], low[i + 1], up[i + 1])] + [low[k] for i in range(1, n - 1) for k in (0, i + 1, i)]
    m = [side[k] for i in range(n) for k in (i, i, i + 1, i, i + 1, i + 1)] + [(0, 0, -1)] * (3 * (n - 2))
    pads = np.array([(*geom.hole_xy(h), 0) for _, _, h, _, _ in geom.all_pads()])
    return (np.array(v)[None] + pads[:, None]).reshape(-1, 3), np.tile(np.array(m), (len(pads), 1))


def write_glb(path, parts):
    g = cadio.Glb(TITLE, "Designed, not built. XIAO model by Seeed Studio, driver model by Pololu, the rest drawn from datasheets.")
    names = {}
    flat = prims({r: v for r, v in parts.items() if r != "Solder"})
    flat["Solder"] = {K.SOLDER: cones()}
    for ref, by in flat.items():
        ps = []
        for key, (v, n) in by.items():
            if key in ("top", "bottom"):
                ps.append((g.material("board " + key, MASK, False, board_picture(key == "bottom")), v, n, uv(v)))
            else:
                metal = key in K.METAL or ref in ("U1", "U2") and .6 < min(key) and max(key) - min(key) < .12        # shells and solder on the modules
                ps.append((g.material(names.setdefault(key, "colour %d" % (len(names) + 1)), key, metal), v, n, None))
        p = B.PARTS.get(ref, {})
        wire = next((w for w in geom.wires() if w[0] == ref), None)
        g.add(ref, ps, {k: v for k, v in dict(ref=ref, name=p.get("name") or ("Wire, net %s, %s to %s" % wire[1:] if wire else None), value=p.get("value"), what=p.get("what")).items() if v})
    g.save(path)
    return g.tris


# --------------------------------------------------------------------------- checks
def solids_of(parts):
    """[(reference, body name, manifold, low corner, high corner, maker's model?)]"""
    import manifold3d as m3
    out, bad = [], []
    for ref, bodies in parts.items():
        for b in bodies:
            v, t, _ = cadio.closed_mesh(b.solid.wrapped, .01, .2)
            m = m3.Manifold(m3.Mesh64(v.astype(np.float64), t.astype(np.uint64)))
            if m.status() != m3.Error.NoError or m.volume() <= 0:
                bad.append((ref, b.name, str(m.status())))
                m = m3.Manifold.hull_points(v)
            out.append((ref, b.name, m, v.min(0), v.max(0), b.faces is not None))
    return out, bad


def clashes(sol, near=0.0, least=2e-3):
    """overlaps in mm3 and, up to 'near' mm, the gaps between different parts"""
    lo, hi = np.array([s[3] for s in sol]), np.array([s[4] for s in sol])
    hit, gap = [], {}
    for i in range(len(sol)):
        for j in i + 1 + np.nonzero(((lo[i + 1:] - near < hi[i]) & (hi[i + 1:] + near > lo[i])).all(1))[0]:
            a, b = sol[i], sol[j]
            if a[5] and b[5] and a[0] == b[0]:
                continue                                                          # both inside one maker's model
            v = (a[2] ^ b[2]).volume() if ((lo[j] < hi[i]) & (hi[j] > lo[i])).all() else 0
            if v > least:
                q = (a[2] ^ b[2]).bounding_box()
                hit.append((v, a[0], a[1], b[0], b[1], [round(q[k + 3] - q[k], 2) for k in range(3)]))
            elif near and a[0] != b[0] and "PCB" not in (a[0], b[0]):
                g = a[2].min_gap(b[2], near)
                if g < near:
                    k = (a[0], b[0])
                    gap[k] = min(gap.get(k, (9,)), (g, a[1], b[1]))
    return sorted(hit, reverse=True), sorted((g, *k, n, m) for k, (g, n, m) in gap.items())


def seats(sol, ref):
    """(number of pads, pads with a pin of the module over them, cut inside the socket, pads with a hole of the module board over them, largest distance between the middles)"""
    pads = np.array([geom.hole_xy(h) for r, _, h, _, _ in geom.all_pads() if r == ref])
    z, found, worst = K.size("socket")["h"], [], 0
    for at in (z - 1.5, z + 3.2):
        d = np.full(len(pads), 9.0)
        for s in sol:
            if s[0] == ref and not s[1].startswith("socket") and ("board" in s[1]) == (at > z):
                for q in s[2].slice(at).to_polygons():
                    a, b = np.min(q, 0), np.max(q, 0)
                    if max(b - a) < 1.3:                                      # a pin or a hole, not a board
                        d = np.minimum(d, np.hypot(*((a + b) / 2 - pads).T))
        found.append(int((d < .3).sum()))
        worst = max(worst, d.max())
    return len(pads), *found, worst


def check():
    t0, fails = time.time(), 0

    def say(ok, text):
        nonlocal fails
        fails += not ok
        print(("PASS  " if ok else "FAIL  ") + text)
    parts, big = build(), build(True)
    missing = [r for r in parts for b in parts[r] if b.name.startswith("PLACEHOLDER")]
    say(not missing, "every package has a drawn shape" if not missing else "drawn as plain blocks: " + ", ".join(sorted(set(missing))))
    sol, bad = solids_of(parts)
    say(not bad, "%d solids, all closed" % len(sol) if not bad else "not closed, checked with their hull: %s" % bad)
    hit, gap = clashes(sol, .5)
    say(not hit, "no overlap between any two solids, middle sizes" if not hit else "%d overlaps, middle sizes" % len(hit))
    for h in hit[:20]:
        print("        %.3f mm3  %s (%s) and %s (%s), %s mm" % h)
    print("      small gaps between parts, middle sizes: " + "; ".join("%s to %s %.2f" % (a, b, g) for g, a, b, _, _ in gap if g < .3 and "Solder" not in (a, b)))
    sol2, _ = solids_of(big)
    hit2, _ = clashes([s for s in sol2 if s[0] != "Solder"])
    hit2 = [h for h in hit2 if h[1] != h[3]]
    print("      if every part has its largest size, " + ("nothing overlaps" if not hit2 else "these need a push by: " + "; ".join("%s from %s %.2f" % (h[3], h[1], min(h[5])) for h in hit2)))
    K.use(False)
    for ref, p in B.PARTS.items():
        if p["package"] in ("XIAO_2x07_Socket", "StepStick_2x08_Socket"):
            n, a, b, worst = seats(sol, ref)
            say(a == b == n and worst < .05, "%s: %d pads, %d module pins in the sockets and %d holes of the module board right over them, %.3f mm off at most" % (ref, n, a, b, worst))
    # plugs
    import manifold3d as m3
    def solid(s):
        v, t, _ = cadio.closed_mesh(s.wrapped, .02, .3)
        return m3.Manifold(m3.Mesh64(v, t.astype(np.uint64)))
    plugs = {r: solid(plug_box(r)) for r, p in B.PARTS.items() if p["package"].startswith("JST_XH")}
    d = numbers(parts, big)
    if "usb" in d:
        q = d["usb"]["cable_plug_body"]
        plugs["USB cable plug"] = solid(K.box(q[0], q[3], q[1], q[4], q[2], q[5]))
    touch = [(n, s[0], s[1], round((m ^ s[2]).volume(), 3)) for n, m in plugs.items() for s in sol if (m ^ s[2]).volume() > 2e-3]
    say(not touch, "cable plugs %s fit, nothing in their way" % ", ".join(plugs) if not touch else "in the way of a plug: %s" % touch)
    # against the electronics data
    for ref, p in B.PARTS.items():
        k = geom.pkg(ref)
        e = d["parts"][ref]["box"]
        if e[5] > k["height"] + .05 and not p["package"].startswith("JST"):
            print("      note: %s is %.2f high here, %.2f in shapes.py" % (ref, e[5], k["height"]))
    top = max(e["box"][5] for e in d["parts"].values())
    say(top <= B.MAX_HEIGHT, "tallest part %.2f mm, limit in board.py %.1f mm" % (top, B.MAX_HEIGHT))
    # files
    for ext in ("step", "glb", "json"):
        if not os.path.exists(OUT(ext)):
            say(False, "controller_board.%s is missing, run make_3d.py first" % ext)
            return 1
    back = cadio.read_step(OUT("step"))
    refs = {}
    for path, s, c, _ in back:
        refs.setdefault(path[-2], []).append((path[-1], s, c))
    say(set(refs) == set(parts) and all(len(refs[r]) == len(parts[r]) for r in parts), "STEP read back: %d solids in %d named parts, %.1f MB" % (len(back), len(refs), os.path.getsize(OUT("step")) / 1e6))
    bare = sorted({"%s %s" % (r, n) for r, v in refs.items() for n, _, c in v if not (n or len(v) == 1) or not c})
    say(not bare, "every solid in the STEP file has a name and a colour" if not bare else "without name or colour: %s" % bare)
    worst = 0
    for r in parts:
        for (n, s, _), b in zip(refs.get(r, []), parts[r]):
            worst = max(worst, abs(Solid(s).volume - b.solid.volume), (Solid(s).center() - b.solid.center()).length)
    say(worst < 1e-3, "volumes and centres of the STEP file agree with the model within %.5f" % worst)
    raw = open(OUT("glb"), "rb").read()
    n = int.from_bytes(raw[12:16], "little")
    j = json.loads(raw[20:20 + n])
    kids, off = [j["nodes"][i] for i in j["nodes"][0]["children"]], 0
    for q in kids:
        a = [j["accessors"][p["attributes"]["POSITION"]] for p in j["meshes"][q["mesh"]]["primitives"]]
        ends = np.r_[np.min([k["min"] for k in a], 0), np.max([k["max"] for k in a], 0)] * q["scale"][0]
        off = max(off, abs(ends - d["parts"].get(q["name"], dict(box=ends))["box"]).max())
    say([q["name"] for q in kids] == list(parts) and off < .1, "GLB read back: %d parts, %.2f MB, size and place of every part within %.2f mm of the model" % (len(kids), len(raw) / 1e6, off))
    now = json.dumps(json.loads(json.dumps(d)), sort_keys=True) == json.dumps(json.load(open(OUT("json"), encoding="utf-8")), sort_keys=True)
    say(now, "controller_board.json is up to date with the board data")
    print("%s, %.0f s" % ("all passed" if not fails else "%d FAILED" % fails, time.time() - t0))
    return 1 if fails else 0


# --------------------------------------------------------------------------- pictures
def picture(parts, path, view, up=(0, 0, 1), width=1500, look=None, zoom=1.0):
    """view = direction from the board to the eye. look = point in the middle of a close-up, zoom for that"""
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    for ref, by in prims(parts, (.015, .25), (.015, .3), (.02, .3), (.03, .4)).items():
        for key, (v, n) in by.items():
            t = np.arange(len(v)).reshape(-1, 3)
            poly, pts, cells = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray()
            pts.SetData(numpy_to_vtk(v.astype(np.float32), deep=1))
            cells.ImportLegacyFormat(numpy_to_vtkIdTypeArray(np.hstack([np.full((len(t), 1), 3), t]).astype(np.int64).ravel(), deep=1))
            poly.SetPoints(pts)
            poly.SetPolys(cells)
            poly.GetPointData().SetNormals(numpy_to_vtk(n.astype(np.float32), deep=1))
            mp = vtk.vtkPolyDataMapper()
            mp.SetInputData(poly)
            a = vtk.vtkActor()
            a.SetMapper(mp)
            pr = a.GetProperty()
            pr.SetInterpolationToPhong()
            metal = key in K.METAL
            pr.SetAmbient(.30), pr.SetDiffuse(.70), pr.SetSpecular(.45 if metal else .12), pr.SetSpecularPower(30)
            if isinstance(key, str):
                w = v.copy()
                tc = np.column_stack([w[:, 0] / L, w[:, 1] / W]).astype(np.float32)
                q = numpy_to_vtk(tc, deep=1)
                q.SetName("t")
                poly.GetPointData().SetTCoords(q)
                f = os.path.join(tempfile.gettempdir(), "board_%s_%d.png" % (key, os.getpid()))
                open(f, "wb").write(board_picture(key == "bottom", 30))
                rd, tx = vtk.vtkPNGReader(), vtk.vtkTexture()
                rd.SetFileName(f)
                rd.Update()
                tx.SetInputConnection(rd.GetOutputPort())
                tx.InterpolateOn(), tx.MipmapOn()
                a.SetTexture(tx)
                pr.SetColor(1, 1, 1)
                os.remove(f)
            else:
                pr.SetColor(*key)
            ren.AddActor(a)
            e = vtk.vtkFeatureEdges()
            weld = vtk.vtkCleanPolyData()
            weld.SetInputData(poly)
            e.SetInputConnection(weld.GetOutputPort())
            e.SetFeatureAngle(35), e.BoundaryEdgesOff(), e.NonManifoldEdgesOff(), e.ColoringOff()
            em = vtk.vtkPolyDataMapper()
            em.SetInputConnection(e.GetOutputPort())
            em.ScalarVisibilityOff()
            em.SetResolveCoincidentTopologyToPolygonOffset()
            ea = vtk.vtkActor()
            ea.SetMapper(em)
            ea.GetProperty().SetColor(.12, .12, .14), ea.GetProperty().SetLineWidth(1.0), ea.GetProperty().LightingOff(), ea.GetProperty().SetOpacity(.55)
            if len(t) < 60000:
                ren.AddActor(ea)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1), win.SetMultiSamples(8), win.SetSize(2400, 1700), win.AddRenderer(ren)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(0, 0, 0), cam.SetPosition(*view), cam.SetViewUp(*up)
    cam.SetViewAngle(18)
    ren.ResetCamera()
    if look:
        move = np.array(look) - np.array(cam.GetFocalPoint())
        cam.SetFocalPoint(*look), cam.SetPosition(*(np.array(cam.GetPosition()) + move))
    cam.Zoom(zoom)
    ren.ResetCameraClippingRange()
    lk = vtk.vtkLightKit()
    lk.SetKeyLightWarmth(.5), lk.SetFillLightWarmth(.5), lk.SetBackLightWarmth(.5), lk.SetHeadLightWarmth(.5)
    lk.AddLightsToRenderer(ren)
    win.Render()
    g = vtk.vtkWindowToImageFilter()
    g.SetInput(win), g.ReadFrontBufferOff(), g.Update()
    from PIL import Image, ImageChops
    from vtk.util.numpy_support import vtk_to_numpy
    q = g.GetOutput()
    w, h, _ = q.GetDimensions()
    im = Image.fromarray(vtk_to_numpy(q.GetPointData().GetScalars()).reshape(h, w, -1)[::-1, :, :3].copy())
    win.Finalize()
    if not look:                                               # cut away the empty border
        a, b, c, d = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
        im = im.crop((max(a - 40, 0), max(b - 40, 0), min(c + 40, w), min(d + 40, h)))
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(path, quality=90)
    return path


VIEWS = {"front_right": ((.75, -1, .95), (0, 0, 1)), "back_left": ((-.8, 1, .9), (0, 0, 1)), "below": ((-.4, .8, -1.3), (0, 0, 1))}


def main():
    what = next((a for a in sys.argv[1:] if a in ("check", "views")), "build")
    if what == "check":
        return check()
    t0 = time.time()
    parts = build()
    if what == "views":
        os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
        for n, (v, up) in VIEWS.items():
            print(picture(parts, os.path.join(HERE, "img", n + ".jpg"), v, up))
        return 0
    d = numbers(parts, build(True))
    save_json(OUT("json"), d)
    cadio.write_step(OUT("step"), TITLE, [(r, [(b.name, b.solid.wrapped, b.colour, painted(b)) for b in v]) for r, v in parts.items()])
    n = write_glb(OUT("glb"), parts)
    print("%d parts, %d solids, STEP %.1f MB, GLB %.2f MB with %d triangles, %.0f s" % (len(parts), sum(map(len, parts.values())), os.path.getsize(OUT("step")) / 1e6, os.path.getsize(OUT("glb")) / 1e6, n, time.time() - t0))
    print("tallest: " + ", ".join("%(ref)s %(top).2f" % q for q in d["tallest"][:3]))
    for k in ("usb", "led", "button"):
        print(k, d.get(k))
    return 0


if __name__ == "__main__":
    sys.exit(main())
