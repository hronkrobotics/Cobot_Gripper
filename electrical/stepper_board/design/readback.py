"""Reads the written files back. Used by check.py and by the pictures. Nothing here looks at board.py.

Gerbers and drills are read with gerbonara. The KiCad files are read with the small parser in sexpr.py.
All results are in the board frame: millimetres, origin lower left corner, y up, component side view.
"""
import glob
import math
import os
import warnings

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from sexpr import find, findall, parse

ARC = 24


# --------------------------------------------------------------------------- Gerber
def _shape(p):
    n = type(p).__name__
    if n == "Circle":
        return Point(p.x, p.y).buffer(p.r, ARC)
    if n == "Line":
        a, b = (p.x1, p.y1), (p.x2, p.y2)
        return (Point(a) if a == b else LineString([a, b])).buffer(p.width / 2, ARC)
    if n == "Rectangle":
        c, s = math.cos(p.rotation), math.sin(p.rotation)
        q = [(-p.w / 2, -p.h / 2), (p.w / 2, -p.h / 2), (p.w / 2, p.h / 2), (-p.w / 2, p.h / 2)]
        return Polygon([(p.x + u * c - v * s, p.y + u * s + v * c) for u, v in q])
    if n == "ArcPoly":
        return Polygon(p.outline).buffer(0)
    raise ValueError("shape not handled: " + n)


def gerber(path):
    """[(kind, shapely shape)] with kind = 'pad' for flashes, 'line' for strokes, 'area' for filled shapes"""
    from gerbonara import GerberFile
    from gerbonara.utils import MM
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        g = GerberFile.open(path)
        out = []
        for o in g.objects:
            kind = {"Flash": "pad", "Line": "line", "Arc": "line", "Region": "area"}[type(o).__name__]
            for p in o.to_primitives(MM):
                if not p.polarity_dark:
                    raise ValueError("clear polarity is not used on this board")
                out.append((kind, _shape(p)))
    return out


def drill(path):
    """[(x, y, diameter)]"""
    from gerbonara import ExcellonFile
    from gerbonara.utils import MM
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        e = ExcellonFile.open(path)
        out = []
        for o in e.objects:
            for p in o.to_primitives(MM):
                out.append((p.x, p.y, 2 * p.r))
    return out


def gerber_folder(folder):
    """{layer key: shapes} for the nine files"""
    out = {}
    for key, pat in dict(top="*-F_Cu.gtl", bottom="*-B_Cu.gbl", mask_top="*-F_Mask.gts", mask_bottom="*-B_Mask.gbs", silk_top="*-F_Silkscreen.gto", silk_bottom="*-B_Silkscreen.gbo",
                         edge="*-Edge_Cuts.gm1").items():
        f = glob.glob(os.path.join(folder, pat))
        if len(f) != 1:
            raise ValueError("expected one file " + pat)
        out[key] = gerber(f[0])
    for key, pat in dict(pth="*-PTH.drl", npth="*-NPTH.drl").items():
        out[key] = drill([f for f in glob.glob(os.path.join(folder, pat)) if ("NPTH" in os.path.basename(f)) == (key == "npth")][0])
    return out


# --------------------------------------------------------------------------- KiCad board
def pcb(path, ox=100.0, oy=60.0, height=50.0):
    """dict(pads, segments, holes, nets, edge, silk) read from a .kicad_pcb file"""
    with open(path, encoding="utf8") as f:
        t = parse(f.read())
    tf = lambda x, y: (round(float(x) - ox, 4), round(oy + height - float(y), 4))
    names = {n[1]: str(n[2]) for n in findall(t, "net")}
    pads, holes, fps = [], [], []
    for fp in findall(t, "footprint"):
        at = [float(v) for v in find(fp, "at")[1:]]
        a = math.radians(at[2] if len(at) > 2 else 0)
        ref = [str(p[2]) for p in findall(fp, "property") if p[1] == "Reference"][0]
        value = [str(p[2]) for p in findall(fp, "property") if p[1] == "Value"][0]
        fps.append((ref, value, str(fp[1])))
        for p in findall(fp, "pad"):
            lx, ly = [float(v) for v in find(p, "at")[1:3]]
            x, y = tf(at[0] + lx * math.cos(a) + ly * math.sin(a), at[1] - lx * math.sin(a) + ly * math.cos(a))
            size, dr = float(find(p, "size")[1]), float(find(p, "drill")[1])
            if p[2] == "np_thru_hole":
                holes.append((x, y, dr))
                continue
            net = find(p, "net")
            if net and names[net[1]] != str(net[2]):
                raise ValueError("net number and name do not agree on %s" % ref)
            pads.append(dict(ref=ref, pin=str(p[1]), x=x, y=y, size=size, drill=dr, square=p[3] == "rect", net=str(net[2]) if net else None))
    segs = []
    for s in findall(t, "segment"):
        segs.append(dict(a=tf(*find(s, "start")[1:3]), b=tf(*find(s, "end")[1:3]), width=float(find(s, "width")[1]), layer=str(find(s, "layer")[1]), net=names[find(s, "net")[1]]))
    r = [g for g in findall(t, "gr_rect") if find(g, "layer")[1] == "Edge.Cuts"][0]
    (x0, y0), (x1, y1) = tf(*find(r, "start")[1:3]), tf(*find(r, "end")[1:3])
    return dict(pads=pads, segments=segs, holes=holes, nets=sorted(n for n in names.values() if n), edge=(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), footprints=fps, tree=t)


def pad_shape(p):
    s = p["size"] / 2
    return box(p["x"] - s, p["y"] - s, p["x"] + s, p["y"] + s) if p["square"] else Point(p["x"], p["y"]).buffer(s, ARC)


def seg_shape(s):
    return LineString([s["a"], s["b"]]).buffer(s["width"] / 2, ARC)


# --------------------------------------------------------------------------- KiCad schematic
def schematic(path):
    """dict(nets {name: set((ref, pin))}, symbols {ref: dict}, loose [text]) from a .kicad_sch file.

    Wires join at ends, at junctions, and where a pin or a label sits on a wire. Labels with the same name join.
    """
    with open(path, encoding="utf8") as f:
        t = parse(f.read())
    pt = lambda n: (round(float(n[1]), 3), round(float(n[2]), 3))
    lib = {}
    for s in findall(find(t, "lib_symbols"), "symbol"):
        pins = []
        for u in findall(s, "symbol"):
            for p in findall(u, "pin"):
                at = find(p, "at")
                pins.append((str(find(p, "number")[1]), float(at[1]), float(at[2]), str(p[1]), str(find(p, "name")[1])))
        lib[str(s[1])] = dict(pins=pins, power=bool(find(s, "power")), node=s)
    parent = {}

    def root(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def join(a, b):
        parent[root(a)] = root(b)

    wires = []
    for w in findall(t, "wire"):
        p = [pt(q) for q in findall(find(w, "pts"), "xy")]
        wires.append((p[0], p[1]))
        join(("p", p[0]), ("p", p[1]))
    dots = [pt(find(j, "at")) for j in findall(t, "junction")]
    on = lambda q, w: min(w[0][0], w[1][0]) - 1e-6 <= q[0] <= max(w[0][0], w[1][0]) + 1e-6 and min(w[0][1], w[1][1]) - 1e-6 <= q[1] <= max(w[0][1], w[1][1]) + 1e-6 and \
        abs((w[1][0] - w[0][0]) * (q[1] - w[0][1]) - (w[1][1] - w[0][1]) * (q[0] - w[0][0])) < 1e-6
    for q in dots:
        for w in wires:
            if on(q, w):
                join(("p", q), ("p", w[0]))
    symbols, pins, power, flags = {}, [], [], []
    for s in findall(t, "symbol"):
        x, y, a = [float(v) for v in find(s, "at")[1:4]]
        if a or find(s, "mirror"):
            raise ValueError("rotated symbols are not used in this file")
        prop = {str(p[1]): str(p[2]) for p in findall(s, "property")}
        d = lib[str(find(s, "lib_id")[1])]
        ref = prop["Reference"]
        if ref in symbols:
            raise ValueError("reference used twice: " + ref)
        symbols[ref] = dict(value=prop["Value"], footprint=prop["Footprint"], power=d["power"], lib=str(find(s, "lib_id")[1]), x=x, y=y, prop=prop)
        for num, px, py, typ, name in d["pins"]:
            q = (round(x + px, 3), round(y - py, 3))
            if d["power"]:
                (flags if prop["Value"] == "PWR_FLAG" else power).append((prop["Value"], q))
            else:
                pins.append((ref, num, q, typ))
            join(("p", q), ("p", q))
    names = []
    for tag in ("label", "global_label"):
        for l in findall(t, tag):
            names.append((tag, str(l[1]), pt(find(l, "at"))))
    # a pin or label on the middle of a wire: labels join, a bare pin does not (KiCad needs a junction or a wire end)
    ends = set(e for w in wires for e in w)
    loose = []
    for tag, n, q in names:
        hit = [w for w in wires if on(q, w)]
        if not hit and not any(q == p[2] for p in pins):
            loose.append("%s %s is not on a wire" % (tag, n))
        for w in hit:
            join(("p", q), ("p", w[0]))
        join(("p", q), ("n", ("" if tag == "global_label" else "/") + n))
    for n, q in power:
        join(("p", q), ("n", n))
        if q not in ends and not any(q == p[2] for p in pins):
            loose.append("power symbol %s is not connected" % n)
    nc = set(pt(find(n, "at")) for n in findall(t, "no_connect"))
    groups = {}
    for ref, num, q, typ in pins:
        groups.setdefault(root(("p", q)), []).append((ref, num, q))
    label_of = {}
    for tag, n, q in names:
        label_of.setdefault(root(("p", q)), set()).add(("" if tag == "global_label" else "/") + n)
    for n, q in power:
        label_of.setdefault(root(("p", q)), set()).add(n)
    nets, unnamed = {}, []
    for r, ps in groups.items():
        lab = label_of.get(r, set())
        if len(lab) > 1:
            loose.append("two names on one net: " + ", ".join(sorted(lab)))
        if not lab:
            if len(ps) == 1 and ps[0][2] in nc:
                continue
            unnamed.append(ps)
            continue
        nets.setdefault(sorted(lab)[0], set()).update((a, b) for a, b, _ in ps)
    for q in ends:
        n = sum(e == q for w in wires for e in w) + sum(p[2] == q for p in pins) + sum(l[2] == q for l in names) + sum(p[1] == q for p in power + flags) + (q in dots)
        if n < 2 and not any(on(q, w) and q not in w for w in wires):
            loose.append("wire end at %s goes nowhere" % (q,))
    # wire end touching the middle of another wire without a dot
    for q in ends:
        if q not in dots and any(on(q, w) and q not in w for w in wires):
            loose.append("missing junction at %s" % (q,))
    return dict(nets=nets, unnamed=unnamed, loose=loose, symbols=symbols, lib=lib, wires=wires, dots=dots, labels=names, tree=t, no_connect=nc)
