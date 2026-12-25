"""Geometry shared by the writers and the pictures: where every pad, outline, track and text of board.py lands.

Everything here is in the board frame: millimetres, origin at the lower left corner, y up, seen from the component side.
"""
import math
from functools import lru_cache

from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

import board as B
import shapes

SILK_W = 0.15        # silkscreen line width, JLCPCB minimum
SILK_GAP = 0.15      # silkscreen stays this far from pads


def hole_rc(h):
    """'C7' -> (col 0..23, row 0..17)"""
    c, r = B.COLS.index(h[0].upper()), int(h[1:]) - 1
    if not 0 <= r < B.ROWS:
        raise ValueError("no such hole: " + h)
    return c, r


def hole_name(c, r):
    return "%s%d" % (B.COLS[c], r + 1)


def hole_xy(h):
    c, r = hole_rc(h) if isinstance(h, str) else h
    return round(B.X0 + B.P * c, 4), round(B.Y0 + B.P * r, 4)


def pkg(ref):
    return shapes.package(B.PARTS[ref]["package"])


def place(ref, x, y):
    """Part frame (mm) -> board frame (mm)."""
    p = B.PARTS[ref]
    ox, oy = hole_xy(p["at"])
    u, v = shapes.rot(p.get("rot", 0), x, y)
    return ox + u, oy + v


def pins(ref):
    """{pin number: (hole name, net or None)}"""
    p = B.PARTS[ref]
    c0, r0 = hole_rc(p["at"])
    out = {}
    for n, dx, dy in pkg(ref)["pins"]:
        u, v = shapes.rot(p.get("rot", 0), dx, dy)
        c, r = c0 + u, r0 + v
        if not (0 <= c < len(B.COLS) and 0 <= r < B.ROWS):
            raise ValueError("%s pin %s is off the grid" % (ref, n))
        out[n] = (hole_name(c, r), p["nets"].get(n))
    return out


def wires():
    """[(ref, net, hole, hole)] top side wire jumpers"""
    return [tuple(j) for j in B.JUMPERS]


def all_pads():
    """[(ref, pin, hole, net, is_square)] for parts and wire jumpers"""
    out = []
    for ref in B.PARTS:
        sq = pkg(ref)["square1"]
        for n, (h, net) in pins(ref).items():
            out.append((ref, n, h, net, sq and n == 1))
    for ref, net, a, b in wires():
        out.append((ref, 1, a, net, False))
        out.append((ref, 2, b, net, False))
    return out


def segments():
    """[(net, hole, hole)] straight bottom side runs, one per leg of a path"""
    out = []
    for net, paths in B.TRACKS.items():
        for path in paths:
            hs = path.split()
            for a, b in zip(hs, hs[1:]):
                out.append((net, a, b))
    return out


def run_holes(a, b):
    """All holes of a straight run, both ends included"""
    (ca, ra), (cb, rb) = hole_rc(a), hole_rc(b)
    k = max(abs(ca - cb), abs(ra - rb))
    return [hole_name(ca + (cb - ca) * i // k, ra + (rb - ra) * i // k) for i in range(k + 1)]


def beside_24v(net, a, b):
    """True if a run of a logic net passes a hole that has 24 V in the hole next to it.
    Pins are left out, the part fixes where they sit. A bridge to GND or BRK only trips the fuse, so these do not count."""
    if net in B.LOW_POWER or B.NETS[net]["volts"] > 20:
        return False
    hot = {h for _, _, h, n, _ in all_pads() if n and B.NETS[n]["volts"] > 20}
    for n, p, q in segments():
        if B.NETS[n]["volts"] > 20:
            hot |= set(run_holes(p, q))
    hot = [hole_rc(h) for h in hot]
    pins_ = {h for _, _, h, _, _ in all_pads()}
    return any(abs(c - i) + abs(r - j) == 1 for h in run_holes(a, b) if h not in pins_ for c, r in [hole_rc(h)] for i, j in hot)


def width(net):
    return B.WIDTH[B.NETS[net]["cls"]]


def bodies(ref):
    """Rectangles (x0, y0, x1, y1) the part covers on the board surface."""
    out = []
    for a in pkg(ref)["body"]:
        x0, y0 = place(ref, a[0], a[1])
        x1, y1 = place(ref, a[2], a[3])
        out.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
    return out


def rects(ref, key):
    out = []
    for a in pkg(ref).get(key, []):
        x0, y0 = place(ref, a[0], a[1])
        x1, y1 = place(ref, a[2], a[3])
        out.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
    return out


def pad_shape(h, square, size=None):
    x, y = hole_xy(h)
    s = (size or B.PAD) / 2
    return sbox(x - s, y - s, x + s, y + s) if square else Point(x, y).buffer(s, 32)


_pads_union = None


def pads_union(grow=0.0):
    global _pads_union
    if _pads_union is None:
        _pads_union = unary_union([pad_shape(h, sq) for _, _, h, _, sq in all_pads()])
    return _pads_union.buffer(grow, 16) if grow else _pads_union


def silk_prims(ref):
    """Outline of a part as (kind, data) in the board frame, before trimming."""
    if ref in B.PARTS:
        prims, tf = pkg(ref)["silk"], lambda x, y: place(ref, x, y)
        k = B.PARTS[ref].get("rot", 0)
    else:
        _, _, a, b = [w for w in wires() if w[0] == ref][0]
        (ca, ra), (cb, rb) = hole_rc(a), hole_rc(b)
        n = abs(ca - cb) + abs(ra - rb)
        k = 0 if cb > ca else 2 if cb < ca else 1 if rb > ra else 3
        ox, oy = hole_xy(a)
        prims = shapes.wire(n)["silk"]

        def tf(x, y):
            u, v = shapes.rot(k, x, y)
            return ox + u, oy + v
    out = []
    for p in prims:
        if p[0] in ("poly", "fill"):
            out.append((p[0], [tf(*q) for q in p[1]]))
        elif p[0] == "circle":
            out.append(("circle", tf(*p[1]), p[2]))
        elif p[0] == "arc":
            out.append(("poly", [tf(*q) for q in arc_points(*p[1:])]))
    return out


def arc_points(c, r, a0, a1, n=24):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


@lru_cache(None)
def silk_trimmed(ref):
    """Same, cut back so that nothing is printed on or near a pad."""
    keep = pads_union(SILK_GAP + SILK_W / 2)
    keep_fill = pads_union(SILK_GAP)
    m = 0.2 + SILK_W / 2
    outside = sbox(-50, -50, B.BOARD[0] + 50, B.BOARD[1] + 50).difference(sbox(m, m, B.BOARD[0] - m, B.BOARD[1] - m))
    keep, keep_fill = keep.union(outside), keep_fill.union(outside)
    out = []
    for p in silk_prims(ref):
        if p[0] == "circle":
            ring = LineString([(p[1][0] + p[2] * math.cos(a), p[1][1] + p[2] * math.sin(a)) for a in [math.pi * i / 60 for i in range(121)]])
            if not ring.intersects(keep):
                out.append(p)
                continue
            g = ring.difference(keep)
        elif p[0] == "fill":
            g = Polygon(p[1]).difference(keep_fill)
            for q in getattr(g, "geoms", [g]):
                if q.area > 0.05:
                    out.append(("fill", [tuple(c) for c in q.exterior.coords]))
            continue
        else:
            g = LineString(p[1])
            if g.intersects(keep):
                g = g.difference(keep)
        for q in getattr(g, "geoms", [g]):
            if q.length > 0.3:
                out.append(("poly", [tuple(c) for c in q.coords]))
    return out


def netlist():
    """{net: [(ref, pin)]} as designed"""
    out = {}
    for ref in B.PARTS:
        for n, (_, net) in pins(ref).items():
            if net:
                out.setdefault(net, []).append((ref, n))
    return out


def refs():
    return list(B.PARTS) + [w[0] for w in wires()]


def centre(ref):
    """Middle of a part on the board."""
    if ref in B.PARTS:
        b = bodies(ref) + rects(ref, "module")
        return (min(r[0] for r in b) + max(r[2] for r in b)) / 2, (min(r[1] for r in b) + max(r[3] for r in b)) / 2
    _, _, a, b = [w for w in wires() if w[0] == ref][0]
    (x0, y0), (x1, y1) = hole_xy(a), hole_xy(b)
    return (x0 + x1) / 2, (y0 + y1) / 2


# --------------------------------------------------------------------------- silkscreen labels
_labels = None
_R = 0.1  # raster, mm
STEP = 1.55  # line spacing of printed notes, in letter heights


def text_box(text, size, wide=1.0):
    from sexpr import text_width
    return text_width(text, size, wide) + 0.2, 1.25 * size + 0.1


def labels():
    """All printed texts: [dict(ref, kind, text, x, y, rot, size, side)]. (x, y) is the middle of the text.

    Each text goes to the free spot closest to its part or pin, clear of pads, outlines, screw heads and other texts.
    """
    global _labels
    if _labels is not None:
        return _labels
    import numpy as np
    from scipy.ndimage import distance_transform_edt
    from sexpr import text_strokes  # noqa: F401  (same font as the box sizes)
    L, H = B.BOARD
    nx, ny = int(round(L / _R)), int(round(H / _R))
    X, Y = np.meshgrid((np.arange(nx) + 0.5) * _R, (np.arange(ny) + 0.5) * _R)

    def win(x0, y0, x1, y1):
        """Index window of the raster around a rectangle"""
        return (slice(max(0, int(y0 / _R) - 1), max(0, int(y1 / _R) + 2)), slice(max(0, int(x0 / _R) - 1), max(0, int(x1 / _R) + 2)))

    def disc(m, x, y, r):
        w = win(x - r, y - r, x + r, y + r)
        m[w] |= (X[w] - x) ** 2 + (Y[w] - y) ** 2 <= r * r

    def rect(m, x0, y0, x1, y1):
        w = win(x0, y0, x1, y1)
        m[w] |= (X[w] >= x0) & (X[w] <= x1) & (Y[w] >= y0) & (Y[w] <= y1)

    def seg(m, a, b, r):
        (x0, y0), (x1, y1) = a, b
        w = win(min(x0, x1) - r, min(y0, y1) - r, max(x0, x1) + r, max(y0, y1) + r)
        xx, yy = X[w], Y[w]
        d2 = (x1 - x0) ** 2 + (y1 - y0) ** 2
        t = np.clip(((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / d2, 0, 1) if d2 > 0 else 0
        m[w] |= (xx - x0 - t * (x1 - x0)) ** 2 + (yy - y0 - t * (y1 - y0)) ** 2 <= r * r

    base = np.zeros((ny, nx), bool)
    e = int(0.5 / _R)
    base[:e] = base[-e:] = True
    base[:, :e] = base[:, -e:] = True
    for x, y in B.HOLES:
        disc(base, x, y, B.HEAD / 2 + 0.2)
    for _, _, h, _, sq in all_pads():
        x, y = hole_xy(h)
        r = B.PAD / 2 + 0.2
        rect(base, x - r, y - r, x + r, y + r) if sq else disc(base, x, y, r)
    occ = {"F": base.copy(), "B": base.copy()}
    for ref in refs():
        for p in silk_trimmed(ref):
            if p[0] == "circle":
                q = [(p[1][0] + p[2] * math.cos(a), p[1][1] + p[2] * math.sin(a)) for a in [math.pi * i / 18 for i in range(37)]]
            else:
                q = p[1]
            for a, b in zip(q, q[1:]):
                seg(occ["F"], a, b, SILK_W / 2 + 0.15)
    cover, own = {}, {}
    for ref in B.PARTS:
        m = np.zeros((ny, nx), bool)
        for r in bodies(ref):
            rect(m, *r)
        cover[ref] = m
        n = m.copy()
        for r in rects(ref, "module"):
            rect(n, *r)
        own[ref] = n
    for ref, _, a, b in wires():
        m = np.zeros((ny, nx), bool)
        seg(m, hole_xy(a), hole_xy(b), 0.8)
        cover[ref] = own[ref] = m
    dist = {ref: distance_transform_edt(~own[ref]) * _R for ref in own}
    out = []

    def fits(mask, w, h):
        """True where a w x h box centred on the cell is free"""
        S = np.pad(np.cumsum(np.cumsum(mask, 0), 1), ((1, 0), (1, 0)))
        bw, bh = int(math.ceil(w / _R)) | 1, int(math.ceil(h / _R)) | 1
        ok = np.zeros(mask.shape, bool)
        tot = S[bh:, bw:] - S[:-bh, bw:] - S[bh:, :-bw] + S[:-bh, :-bw]
        ok[bh // 2:bh // 2 + tot.shape[0], bw // 2:bw // 2 + tot.shape[1]] = tot == 0
        return ok

    def share(mask, w, h):
        S = np.pad(np.cumsum(np.cumsum(mask, 0), 1), ((1, 0), (1, 0)))
        bw, bh = int(math.ceil(w / _R)) | 1, int(math.ceil(h / _R)) | 1
        f = np.ones(mask.shape)
        tot = S[bh:, bw:] - S[:-bh, bw:] - S[bh:, :-bw] + S[:-bh, :-bw]
        f[bh // 2:bh // 2 + tot.shape[0], bw // 2:bw // 2 + tot.shape[1]] = tot / float(bw * bh)
        return f

    total = sum(m.astype(np.int16) for m in cover.values())

    def put(ref, kind, text, side="F", size=1.0, anchor=None, rots=(0, 90), reach=9.0, inside=0.0, need=True, avoid=None, wides=(1.0,), pair=None):
        lines = text.split("\n")
        cx, cy = anchor if anchor is not None else centre(ref)
        span = reach + max(text_box(s, size)[0] for s in lines) / 2 + 1
        if anchor is None and ref in B.PARTS:
            b = bodies(ref) + rects(ref, "module")
            span += max(max(r[2] for r in b) - min(r[0] for r in b), max(r[3] for r in b) - min(r[1] for r in b)) / 2
        elif anchor is None:
            span += max(np.ptp(np.nonzero(own[ref].any(0))[0]), np.ptp(np.nonzero(own[ref].any(1))[0])) * _R / 2
        x0, x1 = max(0, int((cx - span) / _R)), min(nx, int((cx + span) / _R) + 1)
        y0, y1 = max(0, int((cy - span) / _R)), min(ny, int((cy + span) / _R) + 1)
        w_ = (slice(y0, y1), slice(x0, x1))
        XX, YY = X[w_], Y[w_]
        mine = cover[ref][w_] if ref in cover else np.zeros(XX.shape, bool)
        others = (total[w_] - mine) > 0
        best = None
        for rot, wide in [(r, k) for k in wides for r in rots]:
            w = max(text_box(s, size, wide)[0] for s in lines)
            h = text_box(lines[0], size)[1] + STEP * size * (len(lines) - 1)
            if rot == 90:
                w, h = h, w
            ok = fits(occ[side][w_], w, h)
            if anchor is not None:
                c = np.hypot(np.maximum(np.abs(XX - cx) - w / 2, 0), np.maximum(np.abs(YY - cy) - h / 2, 0)) + 0.15 * np.hypot(XX - cx, YY - cy)
            else:
                off = np.hypot(XX - cx, YY - cy)
                if kind == "ref":  # a reference that has to go inside the outline leaves room for the value next to it
                    off = np.where(mine, np.abs(off - 1.8), off)
                c = np.maximum(dist[ref][w_] - min(w, h) / 2, 0) + 0.06 * off
            c = c + (0.6 if rot == 90 else 0) + (0.7 if wide < 1 else 0)
            if side == "F":
                c = c + 5.0 * share(others, w, h) + inside * share(mine, w, h)
                if avoid:  # not under the module
                    c = c + 4.0 * share(own[avoid][w_], w, h)
            c = np.where(ok & (c < reach), c, 1e9)
            i = int(np.argmin(c))
            v = c.flat[i]
            if v < 1e8 and (best is None or v < best[0]):
                best = (v, float(XX.flat[i]), float(YY.flat[i]), rot, w, h, wide)
        if best is None:
            if need:
                missing.append((ref, kind, text))
            return
        _, x, y, rot, w, h, wide = best
        if pair and any(b[0] < x < b[2] and b[1] < y < b[3] for b in bodies(ref)) and side_by_side(ref, text, pair):
            return
        rect(occ[side], x - w / 2 - 0.05, y - h / 2 - 0.05, x + w / 2 + 0.05, y + h / 2 + 0.05)
        for i, s in enumerate(lines):
            out.append(dict(ref=ref, kind=kind, text=s, x=round(x, 2), y=round(y + STEP * size * ((len(lines) - 1) / 2 - i), 2), rot=rot, size=size, side=side, wide=wide))

    missing, paired = [], set()

    def side_by_side(ref, a, b):
        """Name and value next to each other inside the outline of a resistor"""
        x0, y0, x1, y1 = bodies(ref)[0]
        wa, wb = text_box(a, 1.0, 0.8)[0], text_box(b, 1.0, 0.8)[0]
        w, h = wa + wb + 0.15, text_box(a, 1.0)[1]
        up = y1 - y0 > x1 - x0
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        i, j = int(y / _R), int(x / _R)
        if not fits(occ["F"], *((h, w) if up else (w, h)))[i, j]:
            return False
        for k, s, d in (("ref", a, (wa - w) / 2), ("value", b, (w - wb) / 2)):
            out.append(dict(ref=ref, kind=k, text=s, x=round(x + (0 if up else d), 2), y=round(y + (d if up else 0), 2), rot=90 if up else 0, size=1.0, side="F", wide=0.8))
        rect(occ["F"], x0, y0, x1, y1)
        paired.add(ref)
        return True

    def fixed(ref, kind, text, x, y, side, wide=1.0, must=False):
        """Text at a given place, only if that place is free"""
        w, h = text_box(text, 1.0, wide)
        q = win(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        q = (slice(q[0].start + 2, q[0].stop - 2), slice(q[1].start + 2, q[1].stop - 2))
        if occ[side][q].any() or x - w / 2 < 0.2 or x + w / 2 > L - 0.2 or y - h / 2 < 0.2 or y + h / 2 > H - 0.2:
            return False
        g = 0.6 if kind == "mark" else 0.0  # keep other texts away from the hole names
        rect(occ[side], x - w / 2 - g, y - h / 2, x + w / 2 + g, y + h / 2)
        out.append(dict(ref=ref, kind=kind, text=text, x=round(x, 2), y=round(y, 2), rot=0, size=1.0, side=side, wide=wide))
        return True

    done = set()
    line_ = [t for r, _, t in B.PIN_TEXTS if r == "J3"]  # the four pads have no free row above or below: their names stand in one line behind them, in the same order
    w = text_box(" ".join(line_), 1.0, 0.8)[0]
    if fixed("J3", "pin", " ".join(line_), bodies("J3")[0][2] + 0.7 + w / 2, bodies("J3")[0][1] + 0.9, "F", 0.8):
        done |= {("J3", p, "F") for r, p, _ in B.PIN_TEXTS if r == "J3"}
    for ref in ("J1", "J2", "J3"):  # pin names outside the housing, so that they can be read with the plug in
        x0, y0, x1, y1 = bodies(ref)[0]
        for r, pin, text in B.PIN_TEXTS:
            if r == ref:
                px, py = hole_xy(pins(ref)[pin][0])
                w, h = text_box(text, 1.0, 0.8)
                g = B.PAD / 2 + 0.25  # on the back: right next to the pads
                side_on = B.PARTS[ref].get("rot", 0) % 2  # 1: pins stand in a column at the left edge, 0: in a row at the lower edge
                # on the front: beside the housing, on the side of the board edge where nothing else stands
                for side, at in (("F", (x0 - 0.25 - w / 2, py) if side_on else (px, y1 + 0.2 + h / 2)), ("B", (px - g - w / 2, py) if side_on else (px, py - g - h / 2))):
                    if fixed(ref, "pin", text, *at, side, 0.8):
                        done.add((ref, pin, side))
    for t in B.TEXTS:  # texts with a place given in board.py
        w, h = text_box(t["text"], t.get("size", 1.0))
        if t.get("rot", 0) == 90:
            w, h = h, w
        x, y = t["at"]
        rect(occ[t.get("side", "F")], x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        out.append(dict(ref=None, kind="note", text=t["text"], x=x, y=y, rot=t.get("rot", 0), size=t.get("size", 1.0), side=t.get("side", "F")))
    for side in ("F", "B"):  # hole names as printed on the perfboard
        for c in range(len(B.COLS)):
            fixed(None, "mark", B.COLS[c], B.X0 + B.P * c, H - 1.35, side)
        for r in range(1, B.ROWS + 1):
            w = text_box(str(r), 1.0, 0.8)[0]
            if not fixed(None, "mark", str(r), 0.6 + w / 2, B.Y0 + B.P * (r - 1), side, 0.8) and side == "F":
                fixed(None, "mark", str(r), L - 0.6 - w / 2, B.Y0 + B.P * (r - 1), side, 0.8)
    for side in ("F", "B"):
        for ref, pin, text in B.PIN_TEXTS:
            if (ref, pin, side) not in done:
                put(ref, "pin", text, side, anchor=hole_xy(pins(ref)[pin][0]), reach=7.0, inside=1.0, rots=(0, 90), avoid=ref if side == "F" and ref[0] == "U" else None)
    order = sorted(refs(), key=lambda r: (0 if r[0] == "W" else 1 if r[:2] == "JP" else 2 if r[0] in "RCD" else 3))
    for ref in order:
        put(ref, "ref", ref, inside=2.5, reach=8.0, wides=(1.0, 0.8), pair=B.PARTS[ref]["print"] if ref[0] == "R" and B.PARTS[ref].get("print") else None)
    for ref in [r for r in B.PARTS if r not in paired]:
        put(ref, "value", B.PARTS[ref].get("print", B.PARTS[ref]["value"]), inside=-0.8, reach=3.5, need=False, wides=(1.0, 0.8))
    for t in B.NOTES:
        put(None, "note", t["text"], t.get("side", "F"), t.get("size", 1.0), anchor=centre(t["near"]), reach=t.get("reach", 30.0), rots=t.get("rots", (0,)), wides=(1.0, 0.8))
    if missing:
        print("labels without a free spot:", missing)
    _labels = out
    return out
