"""Pictures for electrical/stepper_board/docs.

schematic.svg / .png            drawn from the written .kicad_sch
board_top.png, board_bottom.png drawn from the written Gerber and drill files
perfboard_top.png, perfboard_bottom.png drawn from board.py
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon as MPoly, Rectangle
from matplotlib.path import Path
import matplotlib.patheffects as pe

from shapely.geometry import LineString

import board as B
import geom
import readback
from sexpr import find, findall, text_strokes, text_width

L, H = B.BOARD
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["svg.hashsalt"] = "gripper"


# --------------------------------------------------------------------------- schematic
WIRE, BODY, TEXT, LABEL, GLOB, NOTE = "#007a33", "#8b1a1a", "#1b4f8a", "#111111", "#8b1a1a", "#1b4f8a"


def schematic(sch, folder):
    d = readback.schematic(sch)
    t = d["tree"]
    lines = {}   # (colour, width) -> polylines
    fills = []
    boxes = []   # text boxes, used by check.py to look for overlaps

    def add(pts, col, w):
        lines.setdefault((col, w), []).append(pts)

    def text(s, x, y, size, col, just="center", bold=False, up=0.0, rot=0, kind="text"):
        """(x, y) on the sheet, y down; up lifts the middle of the letters above y"""
        for st in text_strokes(s, x, -(y - up), size, rot, just):
            add([(u, -v) for u, v in st], col, (0.3 if bold else 0.17) * size / 1.27)
        w = text_width(s, size)
        if rot:
            boxes.append((kind, s, x - size * 0.6, y - w / 2, x + size * 0.6, y + w / 2))
        else:
            x0 = x - {"left": 0, "center": w / 2, "right": w}[just]
            boxes.append((kind, s, x0, y - up - size * 0.55, x0 + w, y - up + size * 0.55))

    def prims(node, x, y):
        for u in findall(node, "symbol"):
            for g in u[2:]:
                if not isinstance(g, list):
                    continue
                f = find(g, "fill")
                filled = f is not None and str(find(f, "type")[1]) == "background"
                if g[0] == "rectangle":
                    (x0, y0), (x1, y1) = [[float(v) for v in find(g, k)[1:3]] for k in ("start", "end")]
                    q = [(x + x0, y - y0), (x + x1, y - y0), (x + x1, y - y1), (x + x0, y - y1), (x + x0, y - y0)]
                    if filled:
                        fills.append(q)
                    add(q, BODY, 0.25)
                elif g[0] == "polyline":
                    add([(x + float(p[1]), y - float(p[2])) for p in findall(find(g, "pts"), "xy")], BODY, 0.2)
                elif g[0] == "circle":
                    cx, cy = [float(v) for v in find(g, "center")[1:3]]
                    r = float(find(g, "radius")[1])
                    add([(x + cx + r * math.cos(a), y - cy - r * math.sin(a)) for a in [math.pi * i / 12 for i in range(25)]], BODY, 0.2)
                elif g[0] == "arc":
                    a, m, b = [[float(v) for v in find(g, k)[1:3]] for k in ("start", "mid", "end")]
                    pts = []
                    for i in range(17):  # good enough for the small arcs used here
                        s = i / 16
                        pts.append((x + (1 - s) ** 2 * a[0] + 2 * s * (1 - s) * (2 * m[0] - (a[0] + b[0]) / 2) + s * s * b[0],
                                    y - ((1 - s) ** 2 * a[1] + 2 * s * (1 - s) * (2 * m[1] - (a[1] + b[1]) / 2) + s * s * b[1])))
                    add(pts, BODY, 0.2)

    def just(node):
        j = find(find(node, "effects"), "justify")
        j = [str(v) for v in j[1:]] if j else []
        return "left" if "left" in j else "right" if "right" in j else "center", "bottom" in j, "top" in j

    for r in findall(t, "rectangle"):
        (x0, y0), (x1, y1) = [[float(v) for v in find(r, k)[1:3]] for k in ("start", "end")]
        add([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], "#9a9a9a", 0.18)
        boxes.append(("frame", "", x0, y0, x1, y1))
    for w in d["wires"]:
        add([w[0], w[1]], WIRE, 0.2)
        boxes.append(("wire", "", min(w[0][0], w[1][0]), min(w[0][1], w[1][1]), max(w[0][0], w[1][0]), max(w[0][1], w[1][1])))
    for tx in findall(t, "text"):
        x, y = [float(v) for v in find(tx, "at")[1:3]]
        font = find(find(tx, "effects"), "font")
        size = float(find(font, "size")[1])
        j, bottom, top = just(tx)
        for i, s in enumerate(str(tx[1]).split("\n")):
            yy = y + i * 1.6 * size + (size * 0.55 if top else -size * 0.55 if bottom else 0)
            text(s, x, yy, size, "#222222" if find(font, "bold") else NOTE, j, bold=bool(find(font, "bold")), kind="note")
    for l in findall(t, "label"):
        x, y = [float(v) for v in find(l, "at")[1:3]]
        text(str(l[1]), x, y, 1.27, LABEL, just(l)[0], up=1.05, kind="label")
    for l in findall(t, "global_label"):
        x, y, a = [float(v) for v in find(l, "at")[1:4]]
        w, h, s = text_width(str(l[1]), 1.27) + 1.2, 1.05, (1 if a == 0 else -1)
        add([(x, y), (x + s * h, y - h), (x + s * (h + w), y - h), (x + s * (h + w), y + h), (x + s * h, y + h), (x, y)], GLOB, 0.17)
        text(str(l[1]), x + s * (h + 0.4), y, 1.27, GLOB, "left" if s > 0 else "right", kind="glabel")
        boxes.append(("flag", str(l[1]), min(x, x + s * (h + w)), y - h, max(x, x + s * (h + w)), y + h))
    for x, y in d["dots"]:
        fills.append([(x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), WIRE) for a in [math.pi * i / 10 for i in range(20)]])
    for x, y in d["no_connect"]:
        add([(x - 0.7, y - 0.7), (x + 0.7, y + 0.7)], "#2030c0", 0.2)
        add([(x - 0.7, y + 0.7), (x + 0.7, y - 0.7)], "#2030c0", 0.2)
    for s in findall(t, "symbol"):
        x, y = [float(v) for v in find(s, "at")[1:3]]
        node = d["lib"][str(find(s, "lib_id")[1])]["node"]
        prims(node, x, y)
        power = bool(find(node, "power"))
        for p in findall(s, "property"):
            if p[1] not in ("Reference", "Value") or str(p[2]) == "":
                continue
            e = find(p, "effects")
            if find(e, "hide"):
                continue
            px, py = [float(v) for v in find(p, "at")[1:3]]
            text(str(p[2]), px, py, 1.27, BODY if power else TEXT, just(p)[0], bold=p[1] == "Reference" and not power, kind="prop")
        hide_num, names = find(node, "pin_numbers"), find(node, "pin_names")
        for u in findall(node, "symbol"):
            for q in findall(u, "pin"):
                px, py, a = [float(v) for v in find(q, "at")[1:4]]
                ln = float(find(q, "length")[1])
                if ln == 0:
                    continue
                dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
                p0, p1 = (x + px, y - py), (x + px + ln * dx, y - py - ln * dy)
                add([p0, p1], BODY, 0.2)
                if not (hide_num and "hide" in hide_num):
                    n = str(find(q, "number")[1])
                    if abs(dx) > 0.5:
                        text(n, (p0[0] + p1[0]) / 2, p0[1], 1.27, BODY, up=1.0, kind="num")
                    else:
                        text(n, p0[0] - 0.95, (p0[1] + p1[1]) / 2, 1.27, BODY, kind="num")
                if not (names and "hide" in names):
                    n = str(find(q, "name")[1])
                    if abs(dx) > 0.5:
                        text(n, p1[0] + 0.6 * dx, p1[1], 1.27, "#0a6a6a", "left" if dx > 0 else "right", kind="name")
                    else:
                        text(n, p1[0], p1[1] + (1.3 if dy < 0 else -1.3), 1.27, "#0a6a6a", kind="name")
    xs = [p[0] for v in lines.values() for l_ in v for p in l_]
    ys = [p[1] for v in lines.values() for l_ in v for p in l_]
    x0, x1, y0, y1 = min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3
    title = "%s, rev %s, %s. Designed, not built." % (B.TITLE, B.REV, B.DATE)
    fig = plt.figure(figsize=((x1 - x0) / 25.4, (y1 - y0) / 25.4), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.axis("off")
    k = 72 / 25.4
    for q in fills:
        if len(q[0]) == 3:
            ax.add_patch(MPoly([p[:2] for p in q], facecolor=WIRE, edgecolor="none", zorder=3))
        else:
            ax.add_patch(MPoly(q, facecolor="#fffbe6", edgecolor="none", zorder=0))
    for (col, w), v in lines.items():
        ax.add_collection(LineCollection(v, colors=col, linewidths=w * k, capstyle="round", joinstyle="round", zorder=2))
    ax.text(x1 - 4, y1 - 2.2, title, ha="right", va="bottom", fontsize=1.9 * k, color="#333333")
    fig.savefig(os.path.join(folder, "schematic.svg"), metadata={"Date": None})
    fig.savefig(os.path.join(folder, "schematic.png"), dpi=3200 / ((x1 - x0) / 25.4))
    plt.close(fig)
    return boxes


# --------------------------------------------------------------------------- bare board from the Gerbers
def _poly(ax, shapes, **kw):
    from shapely.geometry import box
    from shapely.ops import unary_union
    g = unary_union(shapes) if isinstance(shapes, list) else shapes
    for p in getattr(g, "geoms", [g]):
        if p.is_empty:
            continue
        vs, cs = [], []
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            vs += c
            cs += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(vs, cs), **kw))


def _axes(wmm, hmm, px, mirror, pad=(2, 2, 2, 2)):
    """Axes in board millimetres. pad = left, right, bottom, top margins."""
    w, h = wmm + pad[0] + pad[1], hmm + pad[2] + pad[3]
    fig = plt.figure(figsize=(px / 200, px / 200 * h / w), dpi=200, facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim((wmm + pad[0], -pad[1]) if mirror else (-pad[0], wmm + pad[1]))
    ax.set_ylim(-pad[2], hmm + pad[3])
    ax.axis("off")
    return fig, ax, 72 * (px / 200) / w  # points per mm


def bare_board(gerbers, folder):
    g = readback.gerber_folder(gerbers)
    from shapely.geometry import Point
    from shapely.ops import unary_union
    holes = unary_union([Point(x, y).buffer(d / 2, 24) for x, y, d in g["pth"] + g["npth"]])
    for name, side, mirror in (("board_top.png", "top", False), ("board_bottom.png", "bottom", True)):
        cu = unary_union([s for _, s in g[side]])
        opening = unary_union([s for _, s in g["mask_" + side]])
        silk = unary_union([s for _, s in g["silk_" + side]])
        fig, ax, k = _axes(L, H, 2000, mirror, (2, 2, 2, 5))
        ax.add_patch(Rectangle((0, 0), L, H, facecolor="#0b5d3b", edgecolor="#073d27", lw=0.3 * k))
        _poly(ax, cu, facecolor="#2f9a5d", edgecolor="none")
        _poly(ax, cu.intersection(opening), facecolor="#d9d9d2", edgecolor="none")
        _poly(ax, silk, facecolor="white", edgecolor="none")
        _poly(ax, holes, facecolor="white", edgecolor="#777777", lw=0.05 * k)
        ax.text(L / 2, H + 1.2, ("Component side" if side == "top" else "Solder side, mirrored as seen from below") + ". Drawn from the Gerber files. Designed, not built.",
                ha="center", va="bottom", fontsize=1.45 * k, color="#222222")
        fig.savefig(os.path.join(folder, name))
        plt.close(fig)


# --------------------------------------------------------------------------- perfboard
FILL = {"U": "#cfe0f5", "J": "#f7f3e8", "F": "#ffe08a", "D": "#d9d9d9", "C": "#ffd9b0", "R": "#f3dcc0", "JP": "#d5c9ef", "SW": "#dddddd", "LED": "#ff9d9d"}
GROUP = {"24V_IN": "#d62728", "24V_F": "#d62728", "24V": "#d62728", "GND": "#222222", "5V_REG": "#e07b00", "5V": "#e07b00", "3V3": "#b0179c"}
CYCLE = ["#1f77b4", "#2c8f3c", "#8c564b", "#0f9d9d", "#7a4fc0", "#5a7d00", "#c2185b", "#3b5bdb"]


def net_colour(net):
    if net in GROUP:
        return GROUP[net]
    rest = [n for n in B.NETS if n not in GROUP]
    return CYCLE[rest.index(net) % len(CYCLE)]


def _perf_base(ax, k, labels_at=-1.0):
    ax.add_patch(FancyBboxPatch((0, 0), L, H, boxstyle="round,pad=0,rounding_size=1.5", facecolor="#eef3ea", edgecolor="#6b7a63", lw=0.25 * k, zorder=0))
    for c in range(len(B.COLS)):
        for r in range(B.ROWS):
            x, y = geom.hole_xy((c, r))
            ax.add_patch(Circle((x, y), 0.85, facecolor="#e2cf9a", edgecolor="#b59f62", lw=0.05 * k, zorder=1))
            ax.add_patch(Circle((x, y), 0.45, facecolor="white", edgecolor="#8f8f8f", lw=0.05 * k, zorder=1.1))
    for x, y in B.HOLES:
        ax.add_patch(Circle((x, y), B.HOLE_D / 2, facecolor="white", edgecolor="#555555", lw=0.15 * k, zorder=1))
    for c, n in enumerate(B.COLS):
        x = geom.hole_xy((c, 0))[0]
        for y in (-1.7, H + 1.7):
            ax.text(x, y, n, ha="center", va="center", fontsize=1.7 * k, color="#333333", fontweight="bold")
    for r in range(B.ROWS):
        y = geom.hole_xy((0, r))[1]
        for x in (-1.9, L + 1.9):
            ax.text(x, y, str(r + 1), ha="center", va="center", fontsize=1.7 * k, color="#333333", fontweight="bold")


def _halo(k, w=0.35, col="white"):
    return [pe.withStroke(linewidth=w * k * 2, foreground=col)]


def _kind(ref):
    a = ref.rstrip("0123456789")
    return a if a in FILL else a[0]


def _size(text, size, bold=True):
    """Width and height of a text in mm"""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    b = TextPath((0, 0), text, size=size, prop=FontProperties(family="DejaVu Sans", weight="bold" if bold else "normal")).get_extents()
    return b.width + 0.25, max(b.height, 0.73 * size) + 0.25


def _free_text(ax, k, taken, text, x, y, size, cands, must=True, **kw):
    """Put a text at the first candidate (dx, dy, rotated[, size]) whose box is free. Returns False if there is no room."""
    bold = kw.get("fontweight") == "bold"
    pick = None
    for c in cands:
        z = c[3] if len(c) > 3 else size
        w, h = _size(text, z, bold)
        if c[2]:
            w, h = h, w
        b = (x + c[0] - w / 2, y + c[1] - h / 2, x + c[0] + w / 2, y + c[1] + h / 2)
        if pick is None:
            pick = (c, z, b)
        if b[0] > -0.2 and b[2] < L + 1.5 and b[1] > 0.1 and b[3] < H - 0.1 and all(b[2] <= t[0] or b[0] >= t[2] or b[3] <= t[1] or b[1] >= t[3] for t in taken):
            pick = (c, z, b)
            break
    else:
        if not must:
            return False
        crowded.append(text)
    c, z, b = pick
    taken.append(b)
    ax.text(x + c[0], y + c[1], text, ha="center", va="center", fontsize=z * k, rotation=90 if c[2] else 0, zorder=20, **kw)
    return True


crowded = []  # texts that found no free place


def _span(path):
    hs = path.split()
    return sum(math.dist(geom.hole_xy(a), geom.hole_xy(b)) for a, b in zip(hs, hs[1:]))


def perf_top(folder):
    fig, ax, k = _axes(L, H, 2200, False, (4, 4, 3.4, 7.4))
    _perf_base(ax, k)
    ax.text(L / 2, H + 5.6, "Perfboard, component side. Column A is on the left", ha="center", va="center", fontsize=2.0 * k, fontweight="bold")
    ax.text(L / 2, H + 3.6, "W1 to W%d are insulated wires on this side. Square pad = pin 1, band of a diode or plus" % len(B.JUMPERS), ha="center", va="center", fontsize=1.25 * k, color="#333333")
    taken = []
    for ref in B.PARTS:
        for m in geom.rects(ref, "module"):
            ax.add_patch(Rectangle((m[0], m[1]), m[2] - m[0], m[3] - m[1], facecolor="none", edgecolor="#3b6ea8", lw=0.18 * k, ls=(0, (4, 3)), zorder=9))
    for ref in B.PARTS:
        col = FILL[_kind(ref)]
        from shapely.geometry import box
        from shapely.ops import unary_union
        prims = geom.silk_prims(ref)
        can = [p for p in prims if p[0] == "circle" and p[2] > 4]
        if can:  # a round part
            ax.add_patch(Circle(can[0][1], can[0][2], facecolor=col, edgecolor="#444444", lw=0.12 * k, zorder=5, alpha=0.93))
        else:
            _poly(ax, unary_union([box(*b) for b in geom.bodies(ref)]), facecolor=col, edgecolor="#444444", lw=0.12 * k, zorder=5, alpha=0.93)
        for p in prims:
            if p[0] == "fill":
                ax.add_patch(MPoly(p[1], facecolor="#333333", edgecolor="none", zorder=6))
            elif p[0] == "poly" and (ref[0] in "JSL" and ref[:2] != "JP" or ref == "U4"):  # slots, notch, button, LED
                ax.plot([q[0] for q in p[1]], [q[1] for q in p[1]], color="#444444", lw=0.18 * k, solid_capstyle="round", zorder=6)
    for ref, net, a, b in geom.wires():
        (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
        c = net_colour(net)
        ax.plot([x0, x1], [y0, y1], color=c, lw=0.75 * k, solid_capstyle="round", zorder=7)
        ax.plot([x0, x1], [y0, y1], color="white", lw=0.2 * k, solid_capstyle="round", zorder=7.1)
        for q in ((x0, y0), (x1, y1)):
            ax.add_patch(Circle(q, 0.62, facecolor=c, edgecolor="white", lw=0.1 * k, zorder=7.2))
    for ref in B.PARTS:
        sq = geom.pkg(ref)["square1"]
        for n, (h, net) in geom.pins(ref).items():
            x, y = geom.hole_xy(h)
            if sq and n == 1:
                ax.add_patch(Rectangle((x - 0.62, y - 0.62), 1.24, 1.24, facecolor="#ffffff", edgecolor="#111111", lw=0.16 * k, zorder=8))
            else:
                ax.add_patch(Circle((x, y), 0.55, facecolor="#ffffff", edgecolor="#111111", lw=0.12 * k, zorder=8))
            e = 0.72 if sq and n == 1 else 0.62
            taken.append((x - e, y - e, x + e, y + e))
    def spots(big, small=None, start=0.0, far=4.2):
        """offsets around a point, closest first, then the same with a smaller letter size"""
        out = []
        for z in (big, small or big):
            d = start
            while d <= far:
                n = 16 if d else 1
                out += [(d * math.cos(2 * math.pi * i / n), d * math.sin(2 * math.pi * i / n), r, z) for i in range(n) for r in (0, 1)]
                d += 0.3
        return out

    for ref, pin, text in B.PIN_TEXTS:
        x, y = geom.hole_xy(geom.pins(ref)[pin][0])
        first = [(0.75 + _size(text, 1.0)[0] / 2, 0, 0, 1.0)] if ref == "J1" else [(0, -1.4, 0, 0.95)] if ref[0] == "J" else []
        _free_text(ax, k, taken, text, x, y, 1.1, first + spots(1.1, 0.95, 1.2, 2.6), color="#7a1f1f", fontweight="bold", path_effects=_halo(k, 0.12))
    for ref, net, a, b in geom.wires():
        (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
        v = x0 == x1
        c = [(0 if v else s, s if v else 0, int(v)) for s in (0, 1.27, -1.27, 2.54, -2.54, 3.81, -3.81)] + spots(1.2)
        _free_text(ax, k, taken, ref, (x0 + x1) / 2, (y0 + y1) / 2, 1.3, c, color="white", fontweight="bold", path_effects=_halo(k, 0.4, net_colour(net)))
        w = LineString([(x0, y0), (x1, y1)]).buffer(0.4).bounds
        taken.append(w)
    x, y = geom.hole_xy(geom.pins("C1")[1][0])
    dx, dy = [(1.45, 0), (0, 1.45), (-1.45, 0), (0, -1.45)][(B.PARTS["C1"].get("rot", 0) + 2) % 4]  # on the outer side of the pin
    _free_text(ax, k, taken, "+", x + dx, y + dy, 1.8, [(0, 0, 0)], color="#b00000", fontweight="bold", path_effects=_halo(k, 0.12))
    m = geom.rects("U1", "module")[-1]
    ax.text((m[0] + m[2]) / 2, (m[1] + m[3]) / 2, "USB", ha="center", va="center", rotation=90, fontsize=1.1 * k, color="#3b6ea8", fontweight="bold", zorder=20)
    modules = [r for r in B.PARTS if geom.rects(r, "module")]
    for ref in [r for r in B.PARTS if r not in modules] + modules:
        x, y = geom.centre(ref)
        v = "" if ref == "LED1" else B.PARTS[ref].get("print") or ""
        b = geom.bodies(ref)[0]
        flat = b[2] - b[0] > 5.5 and b[3] - b[1] < 2.7  # a lying resistor: name and value side by side
        dx, dy = (0.0, 0.0) if not v else (1.5, 0.0) if flat else (0.0, 0.85) if b[3] - b[1] > 3.4 else (0.0, 0.0)
        if ref in modules:  # the module is drawn as a dashed outline, so its name goes where no part or wire is
            m = geom.rects(ref, "module")[0]
            x, y = (m[0] + m[2]) / 2, (m[1] + m[3]) / 2
            busy = [q for r in B.PARTS if r != ref for q in geom.bodies(r)] + geom.bodies(ref)
            busy += [LineString([geom.hole_xy(a), geom.hole_xy(c)]).buffer(0.7).bounds for _, _, a, c in geom.wires()] + taken
            full = "%s %s" % (ref, v.lower() if ref == "U2" else v)
            if _free_text(ax, k, busy, full, x, y, 1.5, [c for c in spots(1.5, 1.2, 0.0, 8.0) if not c[2]], must=False, color="#0d2b52", fontweight="bold", path_effects=_halo(k, 0.2)):
                taken.append(busy[-1])
                continue
        side = []  # small capacitors and the fuse: name and value next to the pins, not over them
        if ref in ("C2", "C3"):
            dx, dy = 0.0, 0.0
            side = [[(b[2] - x + 0.15 + _size(t, z, bold)[0] / 2, up, 0, z)] for t, z, bold, up in ((ref, 1.4, True, 0.8), (v, 1.1, False, -0.8))]
        elif ref == "F1":
            side = [[], [(b[2] - x - 0.15 - _size(v, 1.0, False)[0] / 2, 0, 0, 1.0)]]
        _free_text(ax, k, taken, ref, x - dx, y + dy, 1.4 if flat else 1.5, (side[0] if side else []) + spots(1.4 if flat else 1.5, 1.2), color="#0d2b52", fontweight="bold", path_effects=_halo(k, 0.2))
        if v:
            _free_text(ax, k, taken, v, x + 1.15 * dx, y - dy, 1.1, (side[1] if side else []) + spots(1.1, 0.95), color="#222222", path_effects=_halo(k, 0.15))
    fig.savefig(os.path.join(folder, "perfboard_top.png"))
    plt.close(fig)


def perf_bottom(folder):
    fig, ax, k = _axes(L, H, 2200, True, (4, 4, 3.4, 7.4))
    _perf_base(ax, k)
    ax.text(L / 2, H + 5.6, "Perfboard, solder side, seen from below. Column A is on the right", ha="center", va="center", fontsize=2.0 * k, fontweight="bold")
    ax.text(L / 2, H + 3.6, "White line in a run: use insulated wire, the next hole has 24 V", ha="center", va="center", fontsize=1.25 * k, color="#333333")
    taken = []
    for net, a, b in geom.segments():
        (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
        ax.plot([x0, x1], [y0, y1], color=net_colour(net), lw=geom.width(net) * k, solid_capstyle="round", zorder=3, alpha=0.9)
        if geom.beside_24v(net, a, b):
            ax.plot([x0, x1], [y0, y1], color="white", lw=0.2 * k, solid_capstyle="round", zorder=3.1)
    owner = {}
    for ref, n, h, net, sq in geom.all_pads():
        x, y = geom.hole_xy(h)
        c = net_colour(net) if net else "#999999"
        if sq:
            ax.add_patch(Rectangle((x - 0.8, y - 0.8), 1.6, 1.6, facecolor="white", edgecolor=c, lw=0.28 * k, zorder=5))
        else:
            ax.add_patch(Circle((x, y), 0.8, facecolor="white", edgecolor=c, lw=0.28 * k, zorder=5))
        owner[h] = ref + ("" if ref[0] == "W" else ".%d" % n)
        taken.append((x - 0.75, y - 0.75, x + 0.75, y + 0.75))
    for h, name in owner.items():
        x, y = geom.hole_xy(h)
        ax.text(x, y, name, ha="center", va="center", fontsize=(0.62 if len(name) <= 4 else 0.46 if len(name) == 5 else 0.39) * k, color="#111111", zorder=8, fontweight="bold")
    runs = [LineString([geom.hole_xy(a), geom.hole_xy(b)]).buffer(geom.width(net) / 2).bounds for net, a, b in geom.segments()]
    for net, paths in B.TRACKS.items():
        col, first = net_colour(net), True
        for path in sorted(paths, key=lambda q: -_span(q)):
            hs = path.split()
            if not first and _span(path) < 7:
                continue
            legs = sorted(zip(hs, hs[1:]), key=lambda q: -math.dist(geom.hole_xy(q[0]), geom.hole_xy(q[1])))
            on, beside = [], []
            for a, b in legs:
                (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
                n = max(1, int(round(math.dist((x0, y0), (x1, y1)) / B.P)))
                v = x0 == x1
                for m in sorted([i / 8 for i in range(8 * n + 1)], key=lambda q: abs(q - n / 2)):
                    x, y = x0 + (x1 - x0) * m / n, y0 + (y1 - y0) * m / n
                    for z in (1.0, 0.85):
                        if min(m, n - m) * B.P >= _size(net, z)[0] / 2:  # the name ends before the run does
                            on.append((x, y, int(v), z))
                    for z in (0.9, 0.75, 0.65):
                        for side in (1.27, -1.27):
                            beside.append((x + (side if v else 0), y + (0 if v else side), int(v), z))
            on.sort(key=lambda q: -q[3])
            beside.sort(key=lambda q: -q[3])
            if _free_text(ax, k, taken, net, 0, 0, 1.0, on, must=False, color="white", fontweight="bold", path_effects=_halo(k, 0.2, col)):
                first = False
            elif first:
                busy = taken + runs
                _free_text(ax, k, busy, net, 0, 0, 1.0, beside, color=col, fontweight="bold", path_effects=_halo(k, 0.14))
                taken.append(busy[-1])
                first = False
    fig.savefig(os.path.join(folder, "perfboard_bottom.png"))
    plt.close(fig)


def write_all(root, project):
    docs = os.path.join(root, "docs")
    os.makedirs(docs, exist_ok=True)
    schematic(os.path.join(root, "kicad", project + ".kicad_sch"), docs)
    bare_board(os.path.join(root, "jlcpcb", "gerbers"), docs)
    crowded.clear()
    perf_top(docs)
    perf_bottom(docs)
    if crowded:
        print("pictures: no free place for", ", ".join(crowded))
