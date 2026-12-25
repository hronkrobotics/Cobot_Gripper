"""Checks the written files against board.py. Exit code 0 = all passed, 1 = something failed.

python check.py              reads kicad/, jlcpcb/, the wiring table and the README tables back and checks them
python check.py --selftest   damages copies of the files in many ways and makes sure each fault is found

These are checks of files and of calculated numbers. Nothing here was measured on a real board.
"""
import csv
import glob
import io
import math
import os
import re
import shutil
import sys
import tempfile
import zipfile

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

import board as B
import docs
import geom
import readback
import schematic
from sexpr import find, findall

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L, H = B.BOARD


class Report:
    def __init__(self, quiet=False):
        self.rows, self.quiet = [], quiet

    def add(self, group, name, bad, info=""):
        """bad = list of problems (empty = passed)"""
        bad = [str(b) for b in bad]
        self.rows.append((group, name, bad, info))
        if not self.quiet:
            print("%-4s %-10s %s%s" % ("FAIL" if bad else "ok", group, name, "  [" + info + "]" if info else ""))
            for b in bad[:8]:
                print("       - " + b)
            if len(bad) > 8:
                print("       ... and %d more" % (len(bad) - 8))

    @property
    def failed(self):
        return [r for r in self.rows if r[2]]


# --------------------------------------------------------------------------- connectivity
class Islands:
    """Copper islands from shapes on two layers, joined by plated holes and by wires."""

    def __init__(self, bottom, top, holes, wires=()):
        self.shapes = [(0, s) for s in bottom] + [(1, s) for s in top]
        self.parent = list(range(len(self.shapes)))
        self.tree = {}
        for layer in (0, 1):
            idx = [i for i, (l, _) in enumerate(self.shapes) if l == layer]
            self.tree[layer] = (idx, STRtree([self.shapes[i][1] for i in idx])) if idx else ([], None)
        for layer in (0, 1):
            idx, t = self.tree[layer]
            if not idx:
                continue
            a, b = t.query([self.shapes[i][1] for i in idx], predicate="intersects")
            for i, j in zip(a, b):
                self.join(idx[i], idx[j])
        self.holes = holes
        self.bare = []
        for x, y, d in holes:
            hits = [self.at(x, y, layer) for layer in (0, 1)]
            if None in hits:
                self.bare.append((round(x, 2), round(y, 2)))
            else:
                self.join(*hits)
        for a, b in wires:
            i, j = self.at(*a, 0), self.at(*b, 0)
            if i is not None and j is not None:
                self.join(i, j)

    def root(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def join(self, i, j):
        self.parent[self.root(i)] = self.root(j)

    def at(self, x, y, layer=0):
        idx, t = self.tree[layer]
        if not idx:
            return None
        q = t.query(Point(x, y), predicate="intersects")
        return idx[q[0]] if len(q) else None

    def island(self, x, y):
        i = self.at(x, y, 0)
        return None if i is None else self.root(i)


def netlist_check(isl):
    """Design netlist against copper islands. Returns (problems, {root: net})"""
    bad, owner, where = [], {}, {}
    for ref, pin, h, net, _ in geom.all_pads():
        x, y = geom.hole_xy(h)
        r = isl.island(x, y)
        if r is None:
            bad.append("%s.%s at %s has no copper" % (ref, pin, h))
            continue
        name = net or "(%s.%s open)" % (ref, pin)
        if r in owner and owner[r] != name:
            bad.append("short: %s touches %s at %s.%s (%s)" % (name, owner[r], ref, pin, h))
        owner.setdefault(r, name)
        where.setdefault(name, {}).setdefault(r, []).append("%s.%s" % (ref, pin))
    for net, parts in where.items():
        if len(parts) > 1:
            bad.append("open: %s is in %d pieces: %s" % (net, len(parts), " | ".join(",".join(v[:4]) for v in parts.values())))
    for i in range(len(isl.shapes)):
        if isl.root(i) not in owner:
            c = isl.shapes[i][1].centroid
            bad.append("copper without a part at (%.1f, %.1f)" % (c.x, c.y))
    return bad, owner


def wire_ends():
    return [(geom.hole_xy(a), geom.hole_xy(b)) for _, _, a, b in geom.wires()]


# --------------------------------------------------------------------------- the checks
def check_gerbers(rep, folder):
    g = readback.gerber_folder(os.path.join(folder, "gerbers"))
    bottom, top = [s for _, s in g["bottom"]], [s for _, s in g["top"]]
    wires = [] if B.PRINT_JUMPERS else wire_ends()
    isl = Islands(bottom, top, g["pth"], wires)
    bad, owner = netlist_check(isl)
    nets = len(set(n for n in owner.values() if n in B.NETS))
    rep.add("gerber", "every net joined, no shorts (wires fitted)", bad + ["net %s not found" % n for n in geom.netlist() if n not in owner.values()], "%d of %d nets" % (nets, len(geom.netlist())))
    if wires:
        alone = Islands(bottom, top, g["pth"])
        pieces = {}
        for ref, pin, h, net, _ in geom.all_pads():
            pieces.setdefault(net or ref + str(pin), set()).add(alone.island(*geom.hole_xy(h)))
        n = sum(len(v) - 1 for v in pieces.values())
        rep.add("gerber", "each wire W1 to W%d is needed, none is missing" % len(wires), [] if n == len(wires) else ["%d gaps in the copper but %d wires" % (n, len(wires))], "%d gaps, %d wires" % (n, len(wires)))
    rep.add("gerber", "every plated hole has a pad on both sides", ["hole at %s" % (h,) for h in isl.bare], "%d holes" % len(g["pth"]))
    want = sorted(set(geom.hole_xy(h) for _, _, h, _, _ in geom.all_pads()))
    got = sorted((round(x, 3), round(y, 3)) for x, y, _ in g["pth"])
    bad = ["missing or moved hole near %s" % (w,) for w in want if not any(math.dist(w, q) < 0.02 for q in got)] + ["extra hole %s" % (q,) for q in got if not any(math.dist(w, q) < 0.02 for w in want)]
    bad += ["hole %s is off the perfboard grid" % (q,) for q in got if abs((q[0] - B.X0) / B.P - round((q[0] - B.X0) / B.P)) > 0.01 or abs((q[1] - B.Y0) / B.P - round((q[1] - B.Y0) / B.P)) > 0.01]
    rep.add("drill", "part holes match board.py and sit on the 2.54 mm grid", bad, "%d holes, grid offset %.2f / %.2f mm" % (len(got), B.X0, B.Y0))
    np = sorted((round(x, 2), round(y, 2), round(d, 2)) for x, y, d in g["npth"])
    rep.add("drill", "four M2 holes", [] if np == sorted((x, y, B.HOLE_D) for x, y in B.HOLES) else [np], "%.1f mm at %s" % (B.HOLE_D, ", ".join("%g/%g" % q for q in B.HOLES)))
    # design rules on the real shapes
    net_of = {i: owner.get(isl.root(i)) for i in range(len(isl.shapes))}
    gap, bad, gap24 = 9e9, [], 9e9
    hot = {n for n, v in B.NETS.items() if v["volts"] > 20}
    supply = {"24V_IN", "24V_F", "24V"}
    logic = {n for n, v in B.NETS.items() if n != "GND" and v["volts"] <= 20}
    near, close = 9e9, []
    for layer in (0, 1):
        idx, t = isl.tree[layer]
        if not idx:
            continue
        a, b = t.query([isl.shapes[i][1] for i in idx], predicate="dwithin", distance=1.5)
        for i, j in zip(a, b):
            i, j = idx[i], idx[j]
            if i < j and net_of[i] != net_of[j]:
                d = isl.shapes[i][1].distance(isl.shapes[j][1])
                gap = min(gap, d)
                if (net_of[i] in hot) != (net_of[j] in hot):
                    gap24 = min(gap24, d)
                c = isl.shapes[i][1].centroid
                say = "%.2f mm between %s and %s near (%.1f, %.1f)" % (d, net_of[i], net_of[j], c.x, c.y)
                if d < B.CLEAR - 1e-3:
                    bad.append(say)
                if net_of[i] in supply and net_of[j] in logic or net_of[j] in supply and net_of[i] in logic:
                    near = min(near, d)
                    if d < B.CLEAR_24V - 1e-3:
                        close.append(say)
    rep.add("rules", "copper gap at least %.2f mm" % B.CLEAR, bad, "smallest %.2f mm, 24 V nets to others %.2f mm" % (gap, gap24))
    rep.add("rules", "24 V supply at least %.1f mm from logic copper, so never in the next hole" % B.CLEAR_24V, close, "smallest %.2f mm" % near)
    pads = [s for k, s in g["bottom"] if k == "pad"]
    ring, bad = 9e9, []
    for side in ("bottom", "top"):
        ps = [s for k, s in g[side] if k == "pad"]
        t = STRtree(ps)
        for x, y, d in g["pth"]:
            q = t.query(Point(x, y), predicate="intersects")
            if len(q):
                r = ps[q[0]].exterior.distance(Point(x, y)) - d / 2
                ring = min(ring, r)
                if r < 0.25:
                    bad.append("ring %.2f mm at (%.1f, %.1f)" % (r, x, y))
    rep.add("rules", "copper ring at least 0.25 mm", bad, "smallest %.2f mm" % ring)
    sizes = sorted(set(round(d, 2) for _, _, d in g["pth"]))
    rep.add("rules", "part holes are %.1f mm" % B.DRILL, [s for s in sizes if s != B.DRILL], "%s mm" % sizes)
    widths, bad = {}, []
    for i, (l, s) in enumerate(isl.shapes):
        kind = (g["bottom"] + g["top"])[i][0]
        if kind == "line":
            x0, y0, x1, y1 = s.bounds
            w = min(x1 - x0, y1 - y0)
            n = net_of[i]
            need = B.WIDTH[B.NETS[n]["cls"]] if n in B.NETS else 0.8
            widths[round(w, 2)] = widths.get(round(w, 2), 0) + 1
            if w < need - 0.01:
                bad.append("%s track %.2f mm, needs %.2f" % (n, w, need))
    rep.add("rules", "track width per net class", bad, ", ".join("%g mm x %d" % q for q in sorted(widths.items())))
    edge = unary_union([s for _, s in g["edge"]]).bounds
    e = (round(edge[0] + 0.05, 2), round(edge[1] + 0.05, 2), round(edge[2] - 0.05, 2), round(edge[3] - 0.05, 2))
    rep.add("rules", "outline is %g x %g mm" % (L, H), [] if e == (0, 0, L, H) else [e], "%g x %g mm" % (e[2] - e[0], e[3] - e[1]))
    cu = unary_union(bottom + top)
    d = box(0, 0, L, H).exterior.distance(cu)
    rep.add("rules", "copper to board edge at least 0.5 mm", [] if d >= 0.5 and box(0, 0, L, H).contains(cu) else ["%.2f mm" % d], "smallest %.2f mm" % d)
    d = min(cu.distance(Point(q)) for q in B.HOLES)
    rep.add("rules", "copper clear of the %g mm screw heads" % B.HEAD, [] if d >= B.HEAD / 2 + 0.2 else ["%.2f mm from the centre" % d], "closest copper %.2f mm from a screw centre" % d)
    ph = g["pth"] + g["npth"]
    d = min(math.dist(a[:2], b[:2]) - a[2] / 2 - b[2] / 2 for i, a in enumerate(ph) for b in ph[:i])
    rep.add("rules", "hole to hole at least 0.5 mm", [] if d >= 0.5 else ["%.2f mm" % d], "smallest %.2f mm" % d)
    # solder mask and silkscreen
    bad = []
    for side in ("top", "bottom"):
        op = unary_union([s for _, s in g["mask_" + side]])
        t = [s for k, s in g[side] if k == "pad"]
        for s in t:
            if not op.buffer(1e-3).contains(s):
                bad.append("pad covered by mask at (%.1f, %.1f)" % (s.centroid.x, s.centroid.y))
        stray = op.difference(unary_union(t).buffer(B.MASK + 0.01)).difference(unary_union([Point(q).buffer(B.HOLE_D / 2 + 0.1) for q in B.HOLES]))
        if stray.area > 0.01:
            bad.append("mask opening without a pad on the " + side)
        tr = unary_union([s for k, s in g[side] if k == "line"]) if any(k == "line" for k, _ in g[side]) else None
        if tr is not None and tr.difference(unary_union(t).buffer(0.06)).intersection(op).area > 0.01:
            bad.append("bare track on the " + side)
    rep.add("rules", "solder mask open on pads only", bad)
    bad, low = [], 9e9
    for side in ("top", "bottom"):
        si = [s for _, s in g["silk_" + side]]
        t = STRtree(pads)
        for s in si:
            q = t.query_nearest(s)
            d = min(s.distance(pads[k]) for k in q)
            low = min(low, d)
            if d < 0.12:
                bad.append("print %.2f mm from a pad at (%.1f, %.1f)" % (d, s.centroid.x, s.centroid.y))
            if not box(0, 0, L, H).contains(s):
                bad.append("print over the board edge at (%.1f, %.1f)" % (s.centroid.x, s.centroid.y))
    rep.add("rules", "silkscreen clear of pads and inside the board", bad, "closest %.2f mm" % low)
    return g, isl, owner


def check_kicad_pcb(rep, folder, gerbers=None):
    p = readback.pcb(os.path.join(folder, B.PROJECT + ".kicad_pcb"))
    nn = schematic.netname
    want = {(ref, str(pin)): (geom.hole_xy(h), nn(net) if net else None, sq) for ref, pin, h, net, sq in geom.all_pads()}
    got = {(q["ref"], q["pin"]): q for q in p["pads"]}
    bad = ["%s.%s missing" % k for k in want if k not in got] + ["%s.%s extra" % k for k in got if k not in want]
    for k, (xy, net, sq) in want.items():
        q = got.get(k)
        if q and (math.dist(xy, (q["x"], q["y"])) > 0.01 or q["net"] != net or q["square"] != sq):
            bad.append("%s.%s: at (%.2f, %.2f) net %s, expected %s net %s" % (k + (q["x"], q["y"], q["net"], xy, net)))
    rep.add("kicad_pcb", "pads: position and net match board.py", bad, "%d pads" % len(got))
    pads = [readback.pad_shape(q) for q in p["pads"]]
    bot = [readback.seg_shape(s) for s in p["segments"] if s["layer"] == "B.Cu"]
    top = [readback.seg_shape(s) for s in p["segments"] if s["layer"] == "F.Cu"]
    isl = Islands(pads + bot, pads + top, [(q["x"], q["y"], q["drill"]) for q in p["pads"]], [] if B.PRINT_JUMPERS else wire_ends())
    bad, owner = netlist_check(isl)
    rep.add("kicad_pcb", "every net joined, no shorts (wires fitted)", bad, "%d nets" % len(set(n for n in owner.values() if n in B.NETS)))
    order = [None] * len(pads) + [s for s in p["segments"] if s["layer"] == "B.Cu"] + [None] * len(pads) + [s for s in p["segments"] if s["layer"] == "F.Cu"]
    bad = ["track of %s carries net %s" % (owner.get(isl.root(i)), s["net"]) for i, s in enumerate(order) if s and nn(owner.get(isl.root(i), "?")) != s["net"]]
    rep.add("kicad_pcb", "track nets match the copper they touch", bad, "%d tracks" % len(p["segments"]))
    bad = [] if p["edge"] == (0.0, 0.0, L, H) else [p["edge"]]
    if sorted(p["holes"]) != sorted((x, y, B.HOLE_D) for x, y in B.HOLES):
        bad.append("mounting holes differ")
    rep.add("kicad_pcb", "outline and mounting holes", bad)
    if gerbers:
        bad = []
        for side, extra in (("bottom", bot), ("top", top)):
            a, b = unary_union(pads + extra), unary_union([s for _, s in gerbers[side]])
            d = a.symmetric_difference(b).area
            if d > 0.05:
                bad.append("%s copper differs by %.2f mm2" % (side, d))
        rep.add("kicad_pcb", "same copper as the Gerbers", bad, "%.0f mm2 on the bottom" % unary_union(pads + bot).area)
    return p


def check_schematic(rep, folder, pcb):
    s = readback.schematic(os.path.join(folder, B.PROJECT + ".kicad_sch"))
    want = {schematic.netname(n): {(r, str(q)) for r, q in v} for n, v in geom.netlist().items()}
    for ref, net, _, _ in geom.wires():
        want[schematic.netname(net)] |= {(ref, "1"), (ref, "2")}
    bad = []
    for n in sorted(set(want) | set(s["nets"])):
        a, b = want.get(n, set()), s["nets"].get(n, set())
        if a - b:
            bad.append("%s: missing %s" % (n, sorted(a - b)))
        if b - a:
            bad.append("%s: extra %s" % (n, sorted(b - a)))
    rep.add("kicad_sch", "netlist matches board.py", bad + ["pins without a name: %s" % (u,) for u in s["unnamed"]], "%d nets, %d pins" % (len(s["nets"]), sum(len(v) for v in s["nets"].values())))
    rep.add("kicad_sch", "no loose wires, labels or missing junctions", s["loose"], "%d wires" % len(s["wires"]))
    parts = {r: v for r, v in s["symbols"].items() if not v["power"]}
    fps = {r: (v, f) for r, v, f in pcb["footprints"] if not re.match(r"H\d", r)}
    bad = ["%s only in the schematic" % r for r in parts if r not in fps] + ["%s only on the board" % r for r in fps if r not in parts]
    bad += ["%s: %s against %s" % (r, (v["value"], v["footprint"]), fps[r]) for r, v in parts.items() if r in fps and (v["value"], v["footprint"]) != fps[r]]
    uu = {}
    for q in findall(s["tree"], "symbol"):
        ref = [str(z[2]) for z in findall(q, "property") if z[1] == "Reference"][0]
        uu[ref] = str(find(q, "uuid")[1])
    for f in findall(pcb["tree"], "footprint"):
        ref = [str(z[2]) for z in findall(f, "property") if z[1] == "Reference"][0]
        path = find(f, "path")
        if path and str(path[1]) != "/" + uu.get(ref, "?"):
            bad.append("%s: board and schematic are not linked" % ref)
    rep.add("kicad_sch", "same parts, values and footprints as the board, and linked", bad, "%d symbols" % len(parts))
    lib = set(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(folder, "gripper.pretty", "*.kicad_mod")))
    rep.add("kicad_sch", "every footprint is in gripper.pretty", sorted(set(v["footprint"].split(":")[1] for v in parts.values()) - lib), "%d footprints" % len(lib))
    # text over text, or text over a part
    sys.path.insert(0, os.path.dirname(__file__))
    import draw
    with tempfile.TemporaryDirectory() as t:
        boxes = draw.schematic(os.path.join(folder, B.PROJECT + ".kicad_sch"), t)
    texts = [b for b in boxes if b[0] not in ("frame", "wire", "flag")]
    bad = []
    for i, a in enumerate(texts):
        for b in texts[:i]:
            w, h = min(a[4], b[4]) - max(a[2], b[2]), min(a[5], b[5]) - max(a[3], b[3])
            if w > 0.15 and h > 0.15:
                bad.append("'%s' over '%s'" % (a[1], b[1]))
        for b in boxes:
            if b[0] == "wire" and a[0] not in ("name", "num", "glabel"):
                w, h = min(a[4], b[4]) - max(a[2], b[2]), min(a[5], b[5]) - max(a[3], b[3])
                if w > 0.15 and h > -1e-6 or h > 0.15 and w > -1e-6:
                    bad.append("'%s' over a wire" % a[1])
    x1 = max(b[4] for b in boxes)
    y1 = max(b[5] for b in boxes)
    x0, y0 = min(b[2] for b in boxes), min(b[3] for b in boxes)
    if x0 < 12 or y0 < 12 or x1 > 285 or y1 > 198:
        bad.append("drawing leaves the A4 page border: %.1f to %.1f and %.1f to %.1f mm" % (x0, x1, y0, y1))
    title = [b for b in boxes if b[4] > 177 and b[5] > 164]
    bad += ["%s in the title block" % (b[1],) for b in title]
    rep.add("kicad_sch", "no text over text or wires, fits A4", bad, "%d texts" % len(texts))
    return s


def check_parts(rep):
    """Part outlines, height, leads and wires, from the maker's sizes in shapes.py."""
    body = {r: [box(*q) for q in geom.bodies(r)] for r in B.PARTS}
    mod = {r: [box(*q) for q in geom.rects(r, "module")] for r in B.PARTS if geom.rects(r, "module")}
    bad = []
    refs = list(B.PARTS)
    for i, a in enumerate(refs):
        for b in refs[:i]:
            s = max(min(p.intersection(q).bounds[2] - p.intersection(q).bounds[0], p.intersection(q).bounds[3] - p.intersection(q).bounds[1]) if p.intersects(q) else 0 for p in body[a] for q in body[b])
            if s > 0.05:
                bad.append("%s and %s overlap by %.2f mm" % (a, b, s))
    for m, ms in mod.items():
        for r in refs:
            if r != m and geom.pkg(r)["height"] > B.UNDER_MODULE and any(p.intersects(q) for p in ms for q in body[r]):
                bad.append("%s (%.1f mm tall) is under %s" % (r, geom.pkg(r)["height"], m))
    rep.add("parts", "outlines do not overlap, only low parts under modules", bad, "%d parts" % len(refs))
    bad = []
    for r in refs:
        for q in B.HOLES:
            if any(p.distance(Point(q)) < B.HEAD / 2 for p in body[r]):
                bad.append("%s is under a screw head" % r)
        u = unary_union(body[r]).bounds
        if not box(0, 0, L, H).contains(box(*u)) and r not in ("LED1",):
            bad.append("%s hangs over the edge" % r)
    rep.add("parts", "clear of screw heads and inside the board (LED may look over)", bad)
    bad = []
    for r in refs:
        for k in geom.rects(r, "keepout"):
            for r2 in refs:
                if r2 != r and any(box(*k).intersects(p) for p in body[r2]):
                    bad.append("%s is in the INDEX/DIAG zone of %s" % (r2, r))
            for w, _, a, b in geom.wires():
                if LineString([geom.hole_xy(a), geom.hole_xy(b)]).buffer(0.8).intersects(box(*k)):
                    bad.append("%s is in the INDEX/DIAG zone of %s" % (w, r))
    rep.add("parts", "free space next to EN for TMC2209 INDEX and DIAG pins", bad)
    tall = sorted(((geom.pkg(r)["height"], r) for r in refs), reverse=True)
    rep.add("parts", "nothing taller than %g mm" % B.MAX_HEIGHT, ["%s %.1f mm" % (r, h) for h, r in tall if h > B.MAX_HEIGHT], ", ".join("%s %.1f" % (r, h) for h, r in tall[:5]))
    lead = sorted(((p["lead"], r) for r, p in B.PARTS.items()), reverse=True)
    rep.add("parts", "every lead fits a %.1f mm hole" % B.DRILL, ["%s %.2f mm" % (r, d) for d, r in lead if d > B.DRILL - 0.08], "thickest %.2f mm (%s)" % lead[0])
    lines = {w: LineString([geom.hole_xy(a), geom.hole_xy(b)]) for w, _, a, b in geom.wires()}
    bad, under = [], []
    for w, _, a, b in geom.wires():
        (ca, ra), (cb, rb) = geom.hole_rc(a), geom.hole_rc(b)
        if ca != cb and ra != rb:
            bad.append("%s is not straight" % w)
        for r in refs:
            if any(lines[w].buffer(0.5).intersects(p) for p in body[r]):
                (under if geom.pkg(r).get("module") else bad).append("%s runs under %s" % (w, r))
        for v in lines:
            if v < w and lines[w].intersects(lines[v]):
                bad.append("%s crosses %s" % (w, v))
        for p in geom.all_pads():
            if p[0] != w and lines[w].distance(Point(geom.hole_xy(p[2]))) < 0.9:
                bad.append("%s runs over %s.%s" % (w, p[0], p[1]))
    rep.add("parts", "wires are straight, cross nothing and run under no part body", bad + under, "%d wires, %d pass between the socket rows of a module" % (len(lines), sum(any(lines[w].intersects(q) for ms in mod.values() for q in ms) for w in lines)))


def check_factory(rep, folder):
    z = os.path.join(folder, B.PROJECT + "_gerbers.zip")
    names = sorted(os.listdir(os.path.join(folder, "gerbers")))
    bad = []
    with zipfile.ZipFile(z) as f:
        if sorted(f.namelist()) != names:
            bad.append("zip holds %s" % f.namelist())
        else:
            for n in names:
                with open(os.path.join(folder, "gerbers", n), "rb") as q:
                    if f.read(n) != q.read():
                        bad.append(n + " differs from the folder")
    rep.add("jlcpcb", "zip holds the nine files of the folder", bad + ([] if len(names) == 9 else ["%d files" % len(names)]), "%.0f kB" % (os.path.getsize(z) / 1000))
    with open(os.path.join(folder, B.PROJECT + "_bom.csv"), encoding="utf8") as f:
        bom = list(csv.DictReader(f))
    with open(os.path.join(folder, B.PROJECT + "_positions.csv"), encoding="utf8") as f:
        pos = {r["Designator"]: r for r in csv.DictReader(f)}
    refs = [r for b in bom for r in b["Designator"].split(",")]
    bad = sorted(set(B.PARTS) ^ set(refs)) + sorted(set(B.PARTS) ^ set(pos))
    if len(refs) != len(set(refs)):
        bad.append("a part is listed twice")
    for r, q in pos.items():
        x, y = float(q["Mid X"][:-2]), float(q["Mid Y"][:-2])
        if not (0 < x < L and 0 < y < H):
            bad.append("%s is off the board" % r)
    rep.add("jlcpcb", "BOM and position files list every part once", bad, "%d lines, %d parts" % (len(bom), len(refs)))


def check_docs(rep, root):
    """Follow docs/wiring_table.csv hole by hole, as a builder does, and compare the result with the netlist. Then the README tables."""
    with open(os.path.join(root, "docs", "wiring_table.csv"), encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    up, used, bad, runs = {}, {}, [], set()

    def top(h):
        while up.setdefault(h, h) != h:
            h = up[h]
        return h

    for r in rows:
        a, b, net, solder = r["from hole"], r["to hole"], r["net"], r["side"].startswith("solder")
        if a[0] != b[0] and a[1:] != b[1:]:
            bad.append("step %s is not straight" % r["step"])
            continue
        hs = geom.run_holes(a, b) if solder else [a, b]
        if solder:
            runs |= {frozenset(q) for q in zip(hs, hs[1:])}
            told = [re.sub(r"\(.*", "", w) for w in r["holes passed on the way (solder the pins in brackets too)"].split()]
            if told != hs[1:-1]:
                bad.append("step %s names other holes than it passes" % r["step"])
            if (docs.COVERED == r["wire type"]) != geom.beside_24v(net, a, b):
                bad.append("step %s: wrong wire type next to 24 V" % r["step"])
        for h in hs:
            if used.setdefault(h, net) != net:
                bad.append("hole %s is used by %s and %s" % (h, used[h], net))
            up[top(h)] = top(a)
    owner = {}
    for net, pins in geom.netlist().items():
        tops = {top(geom.pins(ref)[n][0]) for ref, n in pins}
        if len(tops) > 1:
            bad.append("%s stays in %d pieces" % (net, len(tops)))
        for q in tops:
            if owner.setdefault(q, net) != net:
                bad.append("%s and %s are joined" % (net, owner[q]))
    want = {frozenset(q) for _, a, b in geom.segments() for hs in [geom.run_holes(a, b)] for q in zip(hs, hs[1:])}
    if runs != want:
        bad.append("%d pieces between neighbour holes differ from the board" % len(runs ^ want))
    rep.add("docs", "the wiring table alone gives the same netlist as the board", bad, "%d steps, %d pieces between neighbour holes" % (len(rows), len(runs)))
    with open(os.path.join(root, "README.md"), encoding="utf8") as f:
        t = f.read()
    bad = []
    for name, body in docs.blocks().items():
        m = re.search(r"<!-- %s -->\n(.*?)\n<!-- /%s -->" % (name, name), t, re.S)
        if not m or m.group(1) != body:
            bad.append("table '%s' is not what board.py gives, run make.py" % name)
    rep.add("docs", "tables in README.md are up to date", bad, "%d tables" % len(docs.blocks()))


def check_electrical(rep):
    """Calculated limits. Copper 35 um, IPC-2221 outer layer, 10 C rise."""
    def cap(w):
        return 0.048 * 10 ** 0.44 * (w / 0.0254 * 35 / 25.4) ** 0.725
    bad, info = [], []
    for n, v in B.NETS.items():
        c = cap(B.WIDTH[v["cls"]])
        if v["amps"] > 0.7 * c:
            bad.append("%s: %.2f A in a track good for %.1f A" % (n, v["amps"], c))
    rep.add("electric", "track current below 70 % of the 10 C limit", bad, "1.5 mm: %.1f A, 0.8 mm: %.1f A" % (cap(1.5), cap(0.8)))
    k = 10e3 / 110e3
    v24, vmax = 24 * k, 28.8 * k
    lo, hi = 24 * 9.5e3 / (9.5e3 + 105e3), 24 * 10.5e3 / (10.5e3 + 95e3)
    rep.add("electric", "24 V reads below 3.1 V and a 20 % high supply still fits", [] if vmax < 3.1 and hi < 3.1 else ["%.2f V" % vmax],
            "24 V gives %.2f V (%.2f to %.2f with 5 %% parts), 28.8 V gives %.2f V, filter %.2f ms" % (v24, lo, hi, vmax, 1e3 * 100e-9 * 10e3 * 100e3 / 110e3))
    de = 30e-6 * 10e3 * 1.05
    rep.add("electric", "RS485 driver stays off at boot", [] if de < 0.8 else ["%.2f V" % de], "DE at most %.2f V with 30 uA leakage, the chip needs over 2 V to send and calls below 0.8 V low" % de)
    led = (3.3 - 1.9) / 1e3
    rep.add("electric", "LED current inside the pin limit", [] if led < 5e-3 else [led], "%.1f mA" % (led * 1e3))
    path = {}
    for n, a, b in geom.segments():
        path[n] = path.get(n, 0) + math.dist(geom.hole_xy(a), geom.hole_xy(b))
    r = {n: 1.72e-8 * path[n] * 1e-3 / (B.WIDTH[B.NETS[n]["cls"]] * 1e-3 * 35e-6) for n in path}
    drop = sum(r.get(n, 0) * 0.6 for n in ("24V_IN", "24V_F", "24V"))
    rep.add("electric", "24 V drop in the copper below 0.1 V at 0.6 A", [] if drop < 0.1 else ["%.3f V" % drop], "%.0f mV over all %.0f mm of 24 V track" % (1e3 * drop, sum(path.get(n, 0) for n in ("24V_IN", "24V_F", "24V"))))


def run(root, quiet=False, only=None):
    rep = Report(quiet)
    steps = only or ("gerber", "pcb", "sch", "parts", "jlc", "docs", "electric")
    g = pcb = None
    try:
        if "gerber" in steps:
            g, _, _ = check_gerbers(rep, os.path.join(root, "jlcpcb"))
        if "pcb" in steps or "sch" in steps:
            pcb = check_kicad_pcb(rep, os.path.join(root, "kicad"), g)
        if "sch" in steps:
            check_schematic(rep, os.path.join(root, "kicad"), pcb)
        if "parts" in steps:
            check_parts(rep)
        if "jlc" in steps:
            check_factory(rep, os.path.join(root, "jlcpcb"))
        if "docs" in steps:
            check_docs(rep, root)
        if "electric" in steps:
            check_electrical(rep)
    except Exception as e:  # a file that cannot be read is a failure, not a crash
        rep.add("read", "files can be read", ["%s: %s" % (type(e).__name__, e)])
        if not quiet:
            import traceback
            traceback.print_exc()
    return rep


# --------------------------------------------------------------------------- does the checker notice faults?
def selftest():
    """Each fault is put in a copy of the files. The check must fail."""
    gbl = "jlcpcb/gerbers/%s-B_Cu.gbl" % B.PROJECT
    pth = "jlcpcb/gerbers/%s-PTH.drl" % B.PROJECT
    kpcb, ksch = "kicad/%s.kicad_pcb" % B.PROJECT, "kicad/%s.kicad_sch" % B.PROJECT
    table = "docs/wiring_table.csv"
    segs = geom.segments()
    sig = [s for s in segs if geom.width(s[0]) < 1]

    def cut_track(t):  # drop the last stroke
        i = t.rindex("D01*")
        a = t.rindex("\n", 0, i)
        return t[:a] + t[i + 4:]

    def add_line(h1, h2):
        (x0, y0), (x1, y1) = geom.hole_xy(h1), geom.hole_xy(h2)
        return lambda t: t.replace("M02*", "X%dY%dD02*\nX%dY%dD01*\nM02*" % tuple(round(v * 1e6) for v in (x0, y0, x1, y1)))

    def seg_text(t, n):
        i = [m.start() for m in re.finditer(r"\n\t\(segment", t)][n]
        return i, t.index("\n\t)", i) + 3
    j1 = geom.pins("J1")
    faults = [
        ("a bottom track is missing in the Gerber", gbl, cut_track, ("gerber",)),
        ("24V_IN shorted to GND in the Gerber", gbl, add_line(j1[1][0], j1[2][0]), ("gerber",)),
        ("a hole is missing in the drill file", pth, lambda t: re.sub(r"\nX[^\n]*", "", t, count=1), ("gerber",)),
        ("a hole moved by 0.5 mm", pth, lambda t: re.sub(r"\nX([\d.]+)Y", lambda m: "\nX%.3fY" % (float(m.group(1)) + 0.5), t, count=1), ("gerber",)),
        ("holes of 1.8 mm", pth, lambda t: t.replace("T1C1.000", "T1C1.800"), ("gerber",)),
        ("signal tracks of 0.3 mm", gbl, lambda t: t.replace("C,0.800000*", "C,0.300000*"), ("gerber",)),
        ("fat signal tracks, gap too small", gbl, lambda t: t.replace("C,0.800000*", "C,2.300000*"), ("gerber",)),
        ("a logic track 0.55 mm from a 24 V pad", gbl, lambda t: t.replace("C,0.800000*", "C,1.980000*"), ("gerber",)),
        ("a track is missing in the KiCad board", kpcb, lambda t: t[:seg_text(t, 3)[0]] + t[seg_text(t, 3)[1]:], ("pcb",)),
        ("a pad has the wrong net in the KiCad board", kpcb, lambda t: re.sub(r'\(net (\d+) "([^"]+)"\)\n\t\t\t\(pintype', lambda m: '(net 4 "GND")\n\t\t\t(pintype' if m.group(2) != "GND" else m.group(0), t, count=1), ("pcb",)),
        ("a wire is missing in the schematic", ksch, lambda t: t[:t.index("\n\t(wire")] + t[t.index("\n\t)", t.index("\n\t(wire")) + 3:], ("sch",)),
        ("a label is spelled wrong in the schematic", ksch, lambda t: re.sub(r'\(global_label "STEP"', '(global_label "STPE"', t, count=1), ("sch",)),
        ("a junction is missing in the schematic", ksch, lambda t: t[:t.index("\n\t(junction")] + t[t.index("\n\t)", t.index("\n\t(junction")) + 3:], ("sch",)),
        ("the zip is old", gbl, lambda t: t + "\n", ("jlc",)),
        ("a run is missing in the wiring table", table, lambda t: "\n".join(q for i, q in enumerate(t.split("\n")) if i != 40), ("docs",)),
        ("a wire ends one hole off in the wiring table", table, lambda t: t.replace(",%s,%s," % B.JUMPERS[0][2:], ",%s,%s," % (B.JUMPERS[0][2], "O5"), 1), ("docs",)),
        ("a README table is old", "README.md", lambda t: t.replace("| W1 | ", "| W1 | A1, was ", 1), ("docs",)),
    ]
    def problems(rep):
        return [(r[1], b) for r in rep.failed for b in r[2]]

    out, base = [], {}  # base: what fails without any added fault does not count
    with tempfile.TemporaryDirectory() as tmp:
        for name, path, fn, steps in faults:
            work = os.path.join(tmp, "w")
            shutil.rmtree(work, ignore_errors=True)
            for d in ("kicad", "jlcpcb"):
                shutil.copytree(os.path.join(ROOT, d), os.path.join(work, d))
            os.makedirs(os.path.join(work, "docs"))
            for q in (table, "README.md"):
                shutil.copy(os.path.join(ROOT, q), os.path.join(work, q))
            f = os.path.join(work, path)
            with open(f, encoding="utf8", newline="") as h:
                t = h.read()
            t2 = fn(t)
            if t2 == t:
                out.append((name, False, "the fault could not be made"))
                continue
            with open(f, "w", encoding="utf8", newline="") as h:
                h.write(t2)
            if steps not in base:
                base[steps] = problems(run(ROOT, True, steps))
            new = [n for n, b in problems(run(work, True, steps)) if (n, b) not in base[steps]]
            out.append((name, bool(new), new[0] if new else "nothing noticed"))
    # faults in the design data itself
    def parts_fail():
        rep = Report(True)
        check_parts(rep)
        return problems(rep)

    before = parts_fail()
    keep, wires, limit = dict(B.PARTS["R1"]), list(B.JUMPERS), B.MAX_HEIGHT
    w = wires[0]

    def same_place():
        B.PARTS["R1"].update({k: B.PARTS["R2"][k] for k in ("at", "rot", "package")})

    def wire_on_pin():
        B.JUMPERS[:] = [(w[0], w[1], geom.pins("U1")[1][0], geom.pins("U1")[7][0])] + wires[1:]

    def low_box():
        B.MAX_HEIGHT = 15
    for name, change in (("two resistors in the same place", same_place), ("a wire runs over the pins of a socket", wire_on_pin), ("a part is taller than the box allows", low_box)):
        change()
        try:
            new = [n for n, b in parts_fail() if (n, b) not in before]
        except ValueError as e:
            new = [str(e)]
        out.append((name, bool(new), new[0] if new else "nothing noticed"))
        B.PARTS["R1"].update(keep)
        B.JUMPERS[:], B.MAX_HEIGHT = wires, limit
    ok = True
    for name, found, info in out:
        ok &= found
        print("%-6s %-48s %s" % ("found" if found else "MISSED", name, "by: " + info))
    print("%d of %d faults found" % (sum(f for _, f, _ in out), len(out)))
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    r = run(ROOT)
    print("\n%d checks, %d failed" % (len(r.rows), len(r.failed)))
    sys.exit(1 if r.failed else 0)
