"""Pictures and tables of the two build pages, BUILD_PCB.md and BUILD_PERFBOARD.md, from the same layout data as the board (board.py).

    python step_pictures.py              draws docs/pcb_step_N.png and docs/perf_step_N.png and writes the tables of both pages
    python step_pictures.py pcb 3        only this picture
    python step_pictures.py fuse         only the two pictures of the thermal fuse, docs/fuse_lead.png and docs/fuse_on_r11.png
    python step_pictures.py tables       only the tables
    python step_pictures.py check        changes nothing: are the tables up to date, and is every meter reading in them right?

It does not write any file of the board itself. Run it after make.py and check.py when the board has changed.
The meter readings are worked out from the netlist: the script joins the tracks, wires and resistors that are there after a step and compares.
Order numbers come from bom/olga.json, the tests from "First power-on, step by step" in README.md.
Needs: numpy, scipy, shapely, matplotlib, gerbonara, pillow
"""
import json
import os
import re
import sys

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Polygon as MPoly, Rectangle
from shapely.geometry import LineString, box
from shapely.ops import unary_union

import board as B
import docs as D
import draw as W
import geom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOM = os.path.join(ROOT, "..", "..", "bom", "olga.json")
PAGES = {"pcb": "BUILD_PCB.md", "perf": "BUILD_PERFBOARD.md"}
WIRES = [w[0] for w in B.JUMPERS]

# ------------------------------------------------------------------ the steps, lowest parts first
PARTS = [
    ("Wires on the parts side", WIRES),
    ("Resistors", ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11"]),
    ("Diodes and fuse", ["Z1", "D3", "D1", "D2", "F1"]),
    ("Button, brake transistor, small capacitors, LED", ["SW1", "Q1", "C2", "C3", "LED1"]),
    ("Sockets, pin strips and plugs", ["U2", "U4", "U1", "JP1", "JP2", "JP3", "J1", "J2"]),
    ("Converter and large capacitor", ["U3", "C1"]),
]
RUNS = [
    ("24 V", ["24V_IN", "24V_F", "24V"]),
    ("Ground", ["GND"]),
    ("Brake and voltage reading", ["BRK", "BRK_GATE", "BRK_SENSE", "VSENSE"]),
    ("5 V and 3.3 V", ["5V_REG", "5V", "3V3"]),
    ("Motor data (CAN)", ["CANH", "CANL", "CTERM", "CAN_TX", "CAN_RX"]),
    ("Robot data (RS485)", ["A_BUS", "B_BUS", "A", "B", "TERM", "TX", "RX", "DE"]),
    ("Sensor, button and light", ["SDA", "SCL", "BTN_LED", "LED_R", "D3_FREE"]),
]
MODULES = ("XIAO and the two chips", ["U1", "U2", "U4"])

# what the first hole of a part means, for parts that can be turned the wrong way. The hole gets a red ring
TURN = {"Z1": "band", "D1": "band", "D2": "band", "D3": "band", "C1": "+", "LED1": "short leg", "Q1": "left leg", "U2": "pin 1", "U4": "pin 1", "U3": "pin 1", "J1": "pin 1", "J2": "pin 1"}
OHM = {"10k": 10000.0, "4k7": 4700.0, "470R": 470.0, "1k": 1000.0, "120R": 120.0, "1R 1W": 1.0}
SAY = {10000.0: "10 k", 4700.0: "4.7 k", 470.0: "470 ohm", 1000.0: "1 k", 120.0: "120 ohm", 1.0: "about 1 ohm"}

# A wire is proved by a beep between two holes that nothing else joins: (wire, hole, hole)
PROOF = [("W1", "C3", "T18"), ("W2", "A6", "A12"), ("W3", "A10", "M2"), ("W4", "A11", "M3"), ("W5", "G6", "M8"), ("W6", "F10", "P3"), ("W7", "S7", "P1"), ("W8", "M4", "V7")]


def steps(kind):
    """[(title, parts, nets)]"""
    out = [(t, p, []) for t, p in PARTS]
    if kind == "perf":
        out += [("Runs: " + t, [], n) for t, n in RUNS]
    return out + [(MODULES[0], [], [])]


# ------------------------------------------------------------------ electric check: what is joined after a step
def holes_of(ref):
    if ref in WIRES:
        return [q[2:] for q in B.JUMPERS if q[0] == ref][0]
    return [h for h, _ in geom.pins(ref).values()]


def network(kind, n, leave_out=()):
    """{hole: node}, [(node, node, ohm)] with everything that is on the board after step n"""
    up = {}

    def root(h):
        up.setdefault(h, h)
        while up[h] != h:
            h = up[h]
        return h

    done = steps(kind)[:n]
    parts = [r for _, p, _ in done for r in p if r not in leave_out]
    nets = list(B.NETS) if kind == "pcb" else [q for _, _, k in done for q in k]
    for net, a, b in geom.segments():
        if net in nets:
            hs = geom.run_holes(a, b)
            for h in hs:
                up[root(h)] = root(hs[0])
    for r in parts:
        if r in WIRES or r == "F1":
            a, b = holes_of(r)
            up[root(a)] = root(b)
    res = [(root(holes_of(r)[0]), root(holes_of(r)[1]), OHM[B.PARTS[r]["value"]]) for r in parts if r[0] == "R"]
    return root, res


def ohms(kind, n, a, b, leave_out=()):
    """Resistance between two holes after step n, diodes and chips left out"""
    root, res = network(kind, n, leave_out)
    a, b = root(a), root(b)
    if a == b:
        return 0.0
    names = {a, b}
    while True:  # only what hangs together with a
        more = names | {q for x, y, _ in res if x in names or y in names for q in (x, y)}
        if more == names:
            break
        names = more
    names = sorted(names)
    g = np.zeros((len(names), len(names)))
    for x, y, r in res:
        if x in names and x != y:
            i, j = names.index(x), names.index(y)
            g[i, i] += 1 / r
            g[j, j] += 1 / r
            g[i, j] -= 1 / r
            g[j, i] -= 1 / r
    for i in range(len(names)):
        g[i, i] += 1e-12
    cur = np.zeros(len(names))
    cur[names.index(a)], cur[names.index(b)] = 1, -1
    v = np.linalg.solve(g, cur)
    r = float(v[names.index(a)] - v[names.index(b)])
    return r if r < 1e8 else float("inf")


# ------------------------------------------------------------------ tables
def _part(ref):
    return B.PARTS[ref]["value"]


def _own(ref):
    hs = holes_of(ref)
    return " and ".join(hs) if len(hs) == 2 else ", ".join(hs)


HOW = {
    "R11": "body 2 mm above the board, solder it last",
    "Z1": "band at {0}. The smallest diode, glass, print 5245B", "D3": "band at {0}. Black, print 1N5819", "D1": "band at {0}. Thick, print SB260", "D2": "band at {0}. Thick, print P6KE30A",
    "F1": "no direction. Bend the legs by 90 degrees, disc flat, towards column X",
    "SW1": "fits only this way round or turned by 180 degrees",
    "Q1": "**metal side up**, body towards column A. Left leg in {0}, middle leg in {1}, right leg in {2}",
    "C2": "no direction. Upright, in the middle of the gap between U2 and U4", "C3": "no direction. Lean it 0.1 mm towards the button",
    "LED1": "short leg in {0}, stands upright",
    "U2": "socket, notch towards row 1", "U4": "socket, notch towards row 1", "U1": "two low strips, holes R7 to X7 and R13 to X13",
    "JP1": "block of 2 x 2 pins, short ends down", "JP2": "2 pins, short ends down", "JP3": "2 pins, short ends down",
    "J1": "4 pins, side with the two slots towards column A. Pin 1 is {0}", "J2": "6 pins, side with the two slots towards column A. Pin 1 is {0}",
    "U3": "marked face towards column A, pin 1 in {0}", "C1": "long leg (plus) in {0}, short leg in {1}. Bend the legs by 90 degrees, can flat, towards column X",
}
DIODE = {"D1": "0.1 to 0.4 V", "D3": "0.1 to 0.4 V", "D2": "0.4 to 0.8 V", "Z1": "0.5 to 0.8 V"}  # what a meter usually shows, not a datasheet value


def _meter(ref):
    h = holes_of(ref)
    if ref in DIODE:
        return "diode test, red on %s, black on %s: %s. Swapped: nothing" % (h[1], h[0], DIODE[ref])
    if ref[0] == "R":
        return "%s to %s: %s" % (h[0], h[1], SAY[OHM[_part(ref)]])
    return {
        "F1": "C1 to C3: beep",
        "SW1": "T5 to T3: beep only while you press",
        "Q1": "diode test, red on O16, black on O15: 0.4 to 0.8 V. O17 to O16 and O17 to O15: no beep",
        "C2": "O5 to N5: no beep", "C3": "V6 to W6: no beep",
        "LED1": "diode test, red on U2, black on T2: it glows a little",
    }.get(ref, "")


def step_table(kind, n):
    title, parts, nets = steps(kind)[n - 1]
    if nets:
        return run_table(kind, n)
    if parts == WIRES:
        out = ["| Wire | From | To | Length | " + ("Beep between |" if kind == "pcb" else "Beep between |"), "|---|---|---|---|---|"]
        for ref, net, a, b in geom.wires():
            p, q = [x[1:] for x in PROOF if x[0] == ref][0] if kind == "pcb" else (a, b)
            out.append("| %s | %s | %s | %.0f mm | %s and %s |" % (ref, a, b, B.P * (len(geom.run_holes(a, b)) - 1), p, q))
        return "\n".join(out)
    meter = any(_meter(r) for r in parts)
    out = ["| Part | Value | Holes | How it goes in |" + (" Meter |" if meter else ""), "|---|---|---|---|" + ("---|" if meter else "")]
    for r in parts:
        hs = holes_of(r)
        own = "R7 to X7, R13 to X13" if r == "U1" else "%s to %s" % (hs[0], hs[-1]) if r[0] == "J" and r[1] != "P" else _own(r)
        how = HOW.get(r, "flat, no direction").format(*hs)
        out.append("| %s | %s | %s | %s |" % (r, _part(r), own, how) + (" %s |" % _meter(r) if meter else ""))
    return "\n".join(out)


def beeps(kind, n, net):
    """[[hole, ...]] pins of a net that are joined after step n, and groups that are still apart"""
    root, _ = network(kind, n)
    groups = {}
    for ref, p, h, k, _ in geom.all_pads():
        if k == net:
            groups.setdefault(root(h), {})[h] = "%s.%s" % (ref, p) if ref not in WIRES else ref
    return list(groups.values())


def run_table(kind, n):
    out = ["| Net | Run, from hole to hole | Wire | Then these must beep together |", "|---|---|---|---|"]
    for net in steps(kind)[n - 1][2]:
        rows = B.TRACKS[net]
        joined = beeps(kind, n, net)
        assert len(joined) == 1, (net, joined)
        say = ", ".join("%s (%s)" % (h, r.replace(".", " pin ")) if r not in WIRES else "%s (%s)" % (h, r) for h, r in joined[0].items())
        for i, path in enumerate(rows):
            hs = path.split()
            cov = [(a, b) for a, b in zip(hs, hs[1:]) if geom.beside_24v(net, a, b)]
            wire = "thick" if geom.width(net) > 1 else "thin"
            if cov:
                wire = "thin, **insulated from %s to %s**" % (cov[0][0], cov[-1][1])
            out.append("| %s | %s | %s | %s |" % (net if not i else "", " - ".join(hs), wire, say if not i else ""))
    return "\n".join(out)


BUY = ["E01", "E03", "E04", "E05", "E06", "E07", "E08", "E09", "E10", "E12", "E13", "E15", "E16", "E17", "E18", "E19", "E20", "E21", "E22", "E23", "E24", "E25", "E26", "E27", "E28", "E29", "E30", "E31", "E32", "E33", "E34", "E40"]


def parts_table(kind):
    items = {x["id"]: x for x in json.load(open(BOM, encoding="utf8"))["items"]}
    out = ["| List no. | Part | For one board | Order number |", "|---|---|---|---|"]
    for i in BUY:
        if i == ("E04" if kind == "pcb" else "E03"):
            continue
        x = items[i]
        p = x["primary"]
        q = x["qty_link"] or 1
        name = x["name"] if ":" in x["name"] or i in ("E01", "E03", "E04", "E40") else x["name"]
        amount = "1, sold as 5" if i == "E03" else "1, sold as 3" if i == "E04" else "1 roll" if i == "E40" else str(q)
        buy = "[JLCPCB](%s), see [below](#order-the-bare-board)" % p["link"] if i == "E03" else "[%s %s](%s), %s" % (p["supplier"].replace(".ca", ""), p["part_number"], p["link"], p["description"].split(",")[0])
        out.append("| %s | %s | %s | %s |" % (i, name, amount, buy))
    return "\n".join(out)


def readme_tests():
    """{number: text} of the steps of 'First power-on, step by step' in README.md"""
    t = open(os.path.join(ROOT, "README.md"), encoding="utf8").read()
    t = t.split("## First power-on, step by step", 1)[1].split("\n## ", 1)[0]
    p = re.split(r"\*\*Step (\d), ", t)
    return {int(a): b.strip() for a, b in zip(p[1::2], p[2::2])}


def test_block(n):
    title, rest = readme_tests()[n].split("**", 1)
    title = title.rstrip(".")
    return "### Test %d: %s\n\n%s" % (n, title, rest.strip().replace("the number of step 2", "the number of test 2"))


def blocks(kind):
    out = {"parts": parts_table(kind)}
    for n, (_, parts, nets) in enumerate(steps(kind), 1):
        if parts or nets:
            out["step %d" % n] = step_table(kind, n)
    for n in (1, 3, 4, 5):
        out["test %d" % n] = test_block(n)
    return out


def fill(kind, write=True):
    path = os.path.join(ROOT, PAGES[kind])
    t = old = open(path, encoding="utf8").read()
    for name, body in blocks(kind).items():
        t, n = re.subn(r"<!-- %s -->.*?<!-- /%s -->" % (name, name), lambda m: "<!-- %s -->\n%s\n<!-- /%s -->" % (name, body, name), t, flags=re.S)
        if n != 1:
            raise SystemExit("%s has no block '%s'" % (PAGES[kind], name))
    if write and t != old:
        with open(path, "w", encoding="utf8", newline="\n") as f:
            f.write(t)
    return t == old


def check():
    bad = []

    def want(ok, what):
        if not ok:
            bad.append(what)

    placed = [r for _, p in PARTS for r in p]
    want(sorted(placed) == sorted(WIRES + [r for r in B.PARTS if B.PARTS[r].get("bom") is not False]), "a part is in no step or in two")
    want(sorted(q for _, n in RUNS for q in n) == sorted(B.TRACKS), "a net is in no step or in two")
    for w, a, b in PROOF:
        want(ohms("pcb", 1, a, b) == 0, "%s: %s to %s does not beep" % (w, a, b))
        want(ohms("pcb", 1, a, b, (w,)) > 1000, "%s: %s to %s beeps without the wire too" % (w, a, b))
    for kind in PAGES:
        for r in PARTS[1][1]:
            a, b = holes_of(r)
            v = ohms(kind, 2, a, b)
            want(abs(v / OHM[_part(r)] - 1) < 0.01, "%s step 2: %s reads %.0f" % (kind, r, v))
        # the numbers of test 1 in README.md, all parts and runs in. (hole, hole, least, most)
        last = len(steps(kind))
        for a, b, lo, hi in [("A5", "A6", 3000, 6000), ("X13", "A6", 9900, 10100), ("V13", "A6", 9900, 10100), ("W13", "A6", 430, 500), ("T13", "V7", 4650, 4750), ("S13", "V7", 4650, 4750), ("O16", "A6", 0.9, 1.1)]:
            v = ohms(kind, last, a, b)
            want(lo <= v <= hi, "%s test 1: %s to %s reads %.0f" % (kind, a, b, v))
        # J2 pin 1 to pin 2 with a shunt on JP3 = CAN H to one side of JP3, and the other side of JP3 to CAN L
        want(abs(ohms(kind, last, "A10", "J6") - 120) < 1 and ohms(kind, last, "J5", "A11") == 0, kind + " test 1: the CAN end resistor")
        # neighbour pins of U1, U2 and U4: only pins 2 and 3 of U4 beep
        rows = [[holes_of(u)[i] for i in q] for u, q in (("U1", range(7)), ("U1", range(7, 14)), ("U2", range(4)), ("U2", range(4, 8)), ("U4", range(4)), ("U4", range(4, 8)))]
        close = [(a, b) for row in rows for a, b in zip(row, row[1:]) if ohms(kind, last, a, b) < 100]
        want(close == [("P7", "P8")], "%s: neighbour pins that beep: %s" % (kind, close))
        # nets that beep with each other although they are different nets: only the fuse and R11
        pads = {}
        for _, _, h, net, _ in geom.all_pads():
            if net:
                pads.setdefault(net, h)
        names = sorted(pads)
        low = {(p, q) for i, p in enumerate(names) for q in names[i + 1:] if ohms(kind, last, pads[p], pads[q]) < 100}
        want(low == {("24V_F", "24V_IN"), ("BRK", "GND")}, "%s: these nets beep together: %s" % (kind, sorted(low)))
        want(fill(kind, write=False), "%s is not up to date, run step_pictures.py" % PAGES[kind])
        text = open(os.path.join(ROOT, PAGES[kind]), encoding="utf8").read()
        for n in range(1, last + 1):
            f = "docs/%s_step_%d.png" % (kind, n)
            want(os.path.exists(os.path.join(ROOT, f)), f + " is missing")
            want("](%s)" % f in text, f + " is not used in " + PAGES[kind])
    print("\n".join("FAIL " + q for q in bad) if bad else "ok: every part and run is in one step, %d wire proofs, resistor readings, test 1 and all tables agree with board.py" % len(PROOF))
    return bool(bad)


# ------------------------------------------------------------------ drawing
NEW, OLD, OLD_EDGE, RED = "#ffb347", "#d3d5d6", "#a3a8ab", "#d0021b"
L, H = B.BOARD


def base(ax, k, kind, faint_tracks=False):
    face, edge = ("#e4f1e8", "#5f8f73") if kind == "pcb" else ("#f3f1e6", "#8d8767")
    ax.add_patch(FancyBboxPatch((0, 0), L, H, boxstyle="round,pad=0,rounding_size=1.5", facecolor=face, edgecolor=edge, lw=0.25 * k, zorder=0))
    used = {h for _, _, h, _, _ in geom.all_pads()}
    if faint_tracks:
        for net, a, b in geom.segments():
            (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
            ax.plot([x0, x1], [y0, y1], color="#b5dcc3", lw=geom.width(net) * k, solid_capstyle="round", zorder=0.5)
    for c in range(len(B.COLS)):
        for r in range(B.ROWS):
            h = geom.hole_name(c, r)
            if kind == "pcb" and h not in used:
                continue
            x, y = geom.hole_xy((c, r))
            ax.add_patch(Circle((x, y), 0.85, facecolor="#dcdcd4" if kind == "pcb" else "#e9dcb6", edgecolor="#b8b8ac" if kind == "pcb" else "#cbb983", lw=0.05 * k, zorder=1))
            ax.add_patch(Circle((x, y), 0.45, facecolor="white", edgecolor="#9a9a9a", lw=0.05 * k, zorder=1.1))
    for x, y in B.HOLES:
        ax.add_patch(Circle((x, y), B.HOLE_D / 2, facecolor="white", edgecolor="#555555", lw=0.15 * k, zorder=1))


def rim(ax, k, size):
    for c, n in enumerate(B.COLS):
        for y in (-2.0, H + 2.0):
            ax.text(geom.hole_xy((c, 0))[0], y, n, ha="center", va="center", fontsize=size * k, color="#222222", fontweight="bold")
    for r in range(B.ROWS):
        for x in (-2.2, L + 2.2):
            ax.text(x, geom.hole_xy((0, r))[1], str(r + 1), ha="center", va="center", fontsize=size * k, color="#222222", fontweight="bold")


def around(size, small, start=0.0, far=6.0, turn=True):
    out = []
    for z in (size, small):
        d = start
        while d <= far:
            m = 24 if d else 1
            out += [(d * np.cos(2 * np.pi * i / m), d * np.sin(2 * np.pi * i / m), r, z) for i in range(m) for r in ((0, 1) if turn else (0,))]
            d += 0.3
    return out


def draw_part(ax, k, ref, new):
    face = NEW if new else OLD
    edge = "#5a3a00" if new else OLD_EDGE
    W._poly(ax, unary_union([box(*b) for b in geom.bodies(ref)]), facecolor=face, edgecolor=edge, lw=(0.2 if new else 0.1) * k, zorder=5 if new else 3, alpha=0.95)
    for p in geom.silk_prims(ref):
        col = "#222222" if new else OLD_EDGE
        if p[0] == "fill":
            ax.add_patch(MPoly(p[1], facecolor=col, edgecolor="none", zorder=6 if new else 3.1))
        elif p[0] == "poly" and (ref[0] == "J" and ref[1] != "P" or ref in ("U2", "U4", "Q1", "SW1")):
            ax.plot([q[0] for q in p[1]], [q[1] for q in p[1]], color=col, lw=0.18 * k, zorder=6 if new else 3.1)
        elif p[0] == "circle" and ref in ("Q1", "SW1", "LED1", "F1"):
            ax.add_patch(Circle(p[1], p[2], facecolor="none", edgecolor=col, lw=0.18 * k, zorder=6 if new else 3.1))


def draw_wire(ax, k, w, new):
    ref, net, a, b = w
    (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
    c = W.net_colour(net) if new else OLD_EDGE
    ax.plot([x0, x1], [y0, y1], color=c, lw=(1.1 if new else 0.8) * k, solid_capstyle="round", zorder=4 if new else 2.5)


def parts_panel(ax, k, kind, n, big):
    title, parts, _ = steps(kind)[n - 1]
    old = [r for _, p, _ in steps(kind)[:n - 1] for r in p]
    base(ax, k, kind)
    rim(ax, k, 2.0)
    taken = []
    for w in geom.wires():
        if w[0] in old or w[0] in parts:
            draw_wire(ax, k, w, w[0] in parts)
    for r in old:
        if r not in WIRES:
            draw_part(ax, k, r, False)
    for r in parts:
        if r not in WIRES:
            draw_part(ax, k, r, True)
    for ref, p, h, _, sq in geom.all_pads():
        if ref in parts or ref in old:
            x, y = geom.hole_xy(h)
            new = ref in parts
            ax.add_patch(Circle((x, y), 0.62 if new else 0.5, facecolor="white", edgecolor="#111111" if new else OLD_EDGE, lw=0.16 * k, zorder=8 if new else 3.5))
            if new:
                taken.append((x - 0.7, y - 0.7, x + 0.7, y + 0.7))
            if new and ref in TURN and p == 1:
                ax.add_patch(Circle((x, y), 1.15, facecolor="none", edgecolor=RED, lw=0.42 * k, zorder=9))
                taken[-1] = (x - 1.3, y - 1.3, x + 1.3, y + 1.3)
    hard = list(taken)
    for ref in parts:
        if ref in TURN:
            x, y = geom.hole_xy(holes_of(ref)[0])
            busy = hard + [q for r in parts if r not in WIRES for q in geom.bodies(r)[:1]] + taken
            W._free_text(ax, k, busy, TURN[ref], x, y, 1.7, around(1.7, 1.4, 1.8, 5.0), color=RED, fontweight="bold", path_effects=W._halo(k, 0.3))
            taken.append(busy[-1])
    for ref in parts:
        if ref in WIRES:
            _, net, a, b = [w for w in geom.wires() if w[0] == ref][0]
            (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
            busy = taken + [LineString([geom.hole_xy(w[2]), geom.hole_xy(w[3])]).buffer(0.6).bounds for w in geom.wires()]
            W._free_text(ax, k, busy, ref, (x0 + x1) / 2, (y0 + y1) / 2, 2.2, around(2.2, 1.8, 1.8, 8.0, False), color=W.net_colour(net), fontweight="bold", path_effects=W._halo(k, 0.3))
            taken.append(busy[-1])
            for h in (a, b):
                x, y = geom.hole_xy(h)
                busy = taken + [LineString([geom.hole_xy(w[2]), geom.hole_xy(w[3])]).buffer(0.5).bounds for w in geom.wires()]
                W._free_text(ax, k, busy, h, x, y, 1.6, around(1.6, 1.4, 1.2, 5.0, False), color="#333333", path_effects=W._halo(k, 0.3))
                taken.append(busy[-1])
            continue
        b = geom.bodies(ref)[0]
        x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if ref == "U1":
            m = geom.rects(ref, "module")[0]
            x, y = (m[0] + m[2]) / 2, (m[1] + m[3]) / 2
        small = b[2] - b[0] < 4.4 and b[3] - b[1] < 4.4 or min(b[2] - b[0], b[3] - b[1]) < 2.1
        z = 2.0
        text = [ref] if small else [ref, _part(ref)]
        if ref[0] == "R":
            text = ["%s  %s" % (ref, _part(ref))]
        if ref in ("U2", "U4"):
            text = [ref, "socket"]
        if ref == "U1":
            text = ["U1", "2 low strips"]
        if ref == "Q1":
            text = ["Q1", "metal side up"]
        if ref[0] in "JS":
            text = [ref]
        for i, s in enumerate(text):
            dy = (0.5 - i) * 2.2 if len(text) == 2 else 0
            lies = int(b[3] - b[1] > b[2] - b[0])  # the text runs along the part when there is room
            cands = [(0, 0, lies, q) for q in (2.0, 1.75, 1.55, 1.35, 1.2, 1.05, 0.95)] + [(0, 0, 1 - lies, q) for q in (2.0, 1.75)] + around(1.8, 1.45, 0.3, 9.0, False)
            busy = taken if ref[0] != "R" and not small else taken + [c for r in parts if r != ref and r not in WIRES for c in geom.bodies(r)[:1]]
            W._free_text(ax, k, busy, s, x, y + dy, z if not i else 1.5, cands if not i else [(0, 0, 0, 1.5), (0, 0, 1, 1.5)] + around(1.5, 1.3, 0.3, 4.0), color="#14202b", fontweight="bold" if not i else "normal", path_effects=W._halo(k, 0.25, "white"))
            if busy is not taken:
                taken.append(busy[-1])
    return title


def solder_panel(ax, k, kind, n):
    """Seen from below: which joints belong to this step"""
    _, parts, _ = steps(kind)[n - 1]
    old = [r for _, p, _ in steps(kind)[:n - 1] for r in p]
    base(ax, k, kind, faint_tracks=kind == "pcb")
    rim(ax, k, 2.3)
    for ref, p, h, _, sq in geom.all_pads():
        x, y = geom.hole_xy(h)
        if ref in parts:
            ax.add_patch(Circle((x, y), 1.0, facecolor=NEW, edgecolor="#5a3a00", lw=0.2 * k, zorder=5))
        elif ref in old:
            ax.add_patch(Circle((x, y), 0.8, facecolor="#b5babd", edgecolor="#8b9194", lw=0.1 * k, zorder=4))
    return sum(1 for q in geom.all_pads() if q[0] in parts)


def save(fig, path):
    """PNG with 128 colours: a fifth of the size, no visible difference"""
    from io import BytesIO
    from PIL import Image
    big = BytesIO()
    fig.savefig(big, format="png")
    W.plt.close(fig)
    Image.open(big).convert("RGB").quantize(128, dither=Image.Dither.NONE).save(path, optimize=True)


def picture_parts(kind, n, path):
    px, wl, wr = 2400, 78.0, 78.0
    a, b, gap = 1.42, 1.0, 3.0  # scale of the two panels
    total = (wl * a + gap + wr * b)
    top, low, mid = 9.0, 5.5, H + 7.0
    hh = top + mid * a + low
    fig = W.plt.figure(figsize=(px / 200, px / 200 * hh / total), dpi=200, facecolor="white")
    k0 = 72 * (px / 200) / total

    def panel(x0, scale, mirror):
        y0 = low + (mid * a - mid * scale)
        ax = fig.add_axes([x0 / total, y0 / hh, wl * scale / total, mid * scale / hh])
        ax.set_xlim((L + 4, -4) if mirror else (-4, L + 4))
        ax.set_ylim(-3.5, H + 3.5)
        ax.axis("off")
        return ax, k0 * scale

    ax, k = panel(0, a, False)
    title = parts_panel(ax, k, kind, n, True)
    ax2, k2 = panel(wl * a + gap, b, True)
    joints = solder_panel(ax2, k2, kind, n)
    fig.text(0.012, 1 - 3.0 / hh, "Step %d. %s" % (n, title), fontsize=3.6 * k0, fontweight="bold", va="center")
    fig.text(wl * a / 2 / total, 1 - 7.4 / hh, "Parts side. Column A on the left", fontsize=2.6 * k0, ha="center", va="center", color="#333333")
    yb = (low + (mid * a - mid * b) - 3) / hh
    fig.text((wl * a + gap + wr / 2) / total, 1 - 7.4 / hh, "Solder side, seen from below: %d joints" % joints, fontsize=2.6 * k0, ha="center", va="center", color="#333333")
    legend(fig, k0, hh, total, [(NEW, "this step")] + ([(OLD, "already there")] if n > 1 else []) + ([(None, "the marked leg or side goes here")] if any(r in TURN for r in steps(kind)[n - 1][1]) else []), x=(wl * a + gap) / total + 0.02, y=yb - 0.03)
    save(fig, path)


def legend(fig, k0, hh, total, rows, x, y):
    for i, (c, t) in enumerate(rows):
        yy = y - i * 4.2 / hh
        ax = fig.add_axes([x, yy - 1.4 / hh, 2.8 / total, 2.8 / hh])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        if c:
            ax.add_patch(Rectangle((0.03, 0.03), 0.94, 0.94, facecolor=c, edgecolor="#555555", lw=0.2 * k0))
        else:
            ax.add_patch(Circle((0.5, 0.5), 0.38, facecolor="white", edgecolor=RED, lw=0.5 * k0))
        fig.text(x + 4.2 / total, yy, t, fontsize=2.4 * k0, va="center", color="#333333")


def picture_runs(kind, n, path):
    title, _, nets = steps(kind)[n - 1]
    old = [q for _, _, m in steps(kind)[:n - 1] for q in m]
    fig, ax, k = W._axes(L, H, 2200, True, (4, 4, 6.4, 9.4))
    base(ax, k, kind)
    rim(ax, k, 1.9)
    ax.text(L + 3.4, H + 7.4, "Step %d. %s" % (n, title), ha="left", va="center", fontsize=2.5 * k, fontweight="bold")
    ax.text(L + 3.4, H + 4.6, "Solder side, seen from below. Column A on the right", ha="left", va="center", fontsize=1.8 * k, color="#333333")
    covered = any(geom.beside_24v(q, a, b) for q, a, b in geom.segments() if q in nets)
    ax.text(L + 3.4, -4.9, "Color: this step. Grey: already there." + (" White line: insulated wire" if covered else ""), ha="left", va="center", fontsize=1.7 * k, color="#333333")
    taken, runs, ends = [], [], {}
    for net, a, b in geom.segments():
        (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
        if net in old:
            ax.plot([x0, x1], [y0, y1], color="#bcc0c2", lw=geom.width(net) * k, solid_capstyle="round", zorder=2)
        elif net in nets:
            ax.plot([x0, x1], [y0, y1], color=W.net_colour(net), lw=geom.width(net) * k, solid_capstyle="round", zorder=3)
            runs.append(LineString([(x0, y0), (x1, y1)]).buffer(geom.width(net) / 2).bounds)
            if geom.beside_24v(net, a, b):
                ax.plot([x0, x1], [y0, y1], color="white", lw=0.25 * k, solid_capstyle="round", zorder=3.1)
            ends[a] = ends[b] = net
    pins = {}
    for ref, p, h, net, _ in geom.all_pads():
        pins[h] = net
        x, y = geom.hole_xy(h)
        if net in nets:
            ends[h] = net
        elif not (ref in B.PARTS and B.PARTS[ref].get("bom") is False):
            ax.add_patch(Circle((x, y), 0.75, facecolor="#aeb4b7" if net in old else "#d9dcdd", edgecolor="#8b9194", lw=0.1 * k, zorder=4))
    for h, net in ends.items():
        x, y = geom.hole_xy(h)
        c = W.net_colour(net)
        pin = pins.get(h) == net
        ax.add_patch(Circle((x, y), 1.12, facecolor="white" if pin else c, edgecolor=c, lw=0.26 * k, zorder=5))
        ax.text(x, y, h, ha="center", va="center", fontsize=(1.05 if len(h) == 2 else 0.88) * k, color="#111111" if pin else "white", fontweight="bold", zorder=8)
        taken.append((x - 1.15, y - 1.15, x + 1.15, y + 1.15))
    for net in nets:
        c = W.net_colour(net)
        legs = sorted(((a, b) for q, a, b in geom.segments() if q == net), key=lambda q: -len(geom.run_holes(*q)))
        on, beside = [], []
        for a, b in legs:
            (x0, y0), (x1, y1) = geom.hole_xy(a), geom.hole_xy(b)
            v = x0 == x1
            for m in sorted(np.linspace(0.05, 0.95, 37), key=lambda q: abs(q - 0.5)):
                x, y = x0 + (x1 - x0) * m, y0 + (y1 - y0) * m
                if abs(x1 - x0) + abs(y1 - y0) > W._size(net, 1.6)[0]:
                    on.append((x, y, int(v), 1.6))
                for off in (1.7, -1.7, 2.6, -2.6, 4.2, -4.2):
                    beside.append((x + (off if v else 0), y + (0 if v else off), int(v), 1.5))
        (x0, y0), (x1, y1) = [geom.hole_xy(q) for q in legs[0]]
        for off in (2.1, 2.6, -2.1, -2.6, 3.4):  # past the end of the run
            beside.append((x0, (max(y0, y1) if off > 0 else min(y0, y1)) + off, 0, 1.5))
        if not W._free_text(ax, k, taken, net, 0, 0, 1.6, on, must=False, color="white", fontweight="bold", path_effects=W._halo(k, 0.3, c)):
            busy = taken + runs
            W._free_text(ax, k, busy, net, 0, 0, 1.5, beside, color=c, fontweight="bold", path_effects=W._halo(k, 0.3))
            taken.append(busy[-1])
    save(fig, path)


def picture_modules(kind, n, path):
    fig, ax, k = W._axes(L, H, 1700, False, (4, 4, 3.4, 6.8))
    base(ax, k, kind)
    rim(ax, k, 1.9)
    ax.text(-3.4, H + 5.0, "Step %d. %s: which way round" % (n, MODULES[0]), ha="left", va="center", fontsize=2.4 * k, fontweight="bold")
    for w in geom.wires():
        draw_wire(ax, k, w, False)
    for r in B.PARTS:
        if B.PARTS[r].get("bom") is not False:
            draw_part(ax, k, r, r in ("U2", "U4"))
    m, usb = geom.rects("U1", "module")
    ax.add_patch(FancyBboxPatch((m[0], m[1]), m[2] - m[0], m[3] - m[1], boxstyle="round,pad=0,rounding_size=1.2", facecolor=NEW, edgecolor="#5a3a00", lw=0.25 * k, zorder=7))
    ax.add_patch(Rectangle((usb[0] - 5.5, usb[1]), usb[2] - usb[0] + 5.5, usb[3] - usb[1], facecolor="#cfd4d8", edgecolor="#333333", lw=0.25 * k, zorder=8))
    ax.text((usb[0] + usb[2] - 5.5) / 2, (usb[1] + usb[3]) / 2, "USB", ha="center", va="center", fontsize=2.0 * k, fontweight="bold", zorder=9)
    names = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "3V3", "GND", "5V"]
    for p, (h, _) in geom.pins("U1").items():
        x, y = geom.hole_xy(h)
        ax.add_patch(Circle((x, y), 0.6, facecolor="white", edgecolor="#111111", lw=0.15 * k, zorder=9))
        ax.text(x, y + (-1.6 if p <= 7 else 1.6), names[p - 1], ha="center", va="center", fontsize=1.15 * k, zorder=9, fontweight="bold")
    ax.text(m[0] + 5.6, (m[1] + m[3]) / 2, "XIAO", ha="center", va="center", fontsize=2.4 * k, fontweight="bold", zorder=9)
    for h, t, dy in (("X13", "D0 = X13", 3.2), ("X7", "5V = X7", -3.2)):
        x, y = geom.hole_xy(h)
        ax.add_patch(Circle((x, y), 1.1, facecolor="none", edgecolor=RED, lw=0.42 * k, zorder=10))
        ax.text(x - 2.2, y + dy, t, ha="center", va="center", fontsize=1.8 * k, color=RED, fontweight="bold", zorder=11, path_effects=W._halo(k, 0.3))
    for r, t in (("U2", "MCP2562\nCAN"), ("U4", "75HVD12\nRS485")):
        b = geom.bodies(r)[0]
        ax.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, "%s\n%s" % (r, t), ha="center", va="center", fontsize=1.7 * k, fontweight="bold", zorder=9)
        x, y = geom.hole_xy(holes_of(r)[0])
        ax.add_patch(Circle((x, y), 0.6, facecolor="white", edgecolor="#111111", lw=0.15 * k, zorder=9))
        ax.add_patch(Circle((x, y), 1.1, facecolor="none", edgecolor=RED, lw=0.42 * k, zorder=10))
        ax.text(x + 2.4, y - 0.2, "pin 1\n%s" % holes_of(r)[0], ha="left", va="center", fontsize=1.6 * k, color=RED, fontweight="bold", zorder=11, path_effects=W._halo(k, 0.3))
    save(fig, path)


# ------------------------------------------------------------------ the two pictures of docs/THERMAL_FUSE.md
WIRE, TAPE, CERAMIC = "#8b93a0", "#f0a83c", "#fbf7ea"


def _wire(ax, k, pts, width=1.5, z=14):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color="#1c2433", lw=(width + 0.35) * k, solid_capstyle="round", solid_joinstyle="round", zorder=z)
    ax.plot(xs, ys, color=WIRE, lw=width * k, solid_capstyle="round", solid_joinstyle="round", zorder=z + 0.1)


def picture_fuse_lead(path):
    """The fuse with its two leads, drawn to scale. Lengths from "Make the lead" in docs/THERMAL_FUSE.md. x in mm, the fold is at 0"""
    fig, ax, k = W._axes(119, 39, 1700, False, (1.5, 0.5, -4, 3.5))
    INK, LEAD = "#1c2433", "#c3c8cf"
    say = lambda x, y, t, size=1.75, **kw: ax.text(x, y, t, fontsize=size * k, color=kw.pop("color", INK), ha=kw.pop("ha", "center"), va=kw.pop("va", "center"), zorder=30, **kw)

    def lead(pts):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=INK, lw=0.95 * k, solid_capstyle="butt", zorder=10)
        ax.plot(xs, ys, color=LEAD, lw=0.65 * k, solid_capstyle="butt", zorder=10.1)

    def length(x0, x1, y, t, edge):
        for x in (x0, x1):
            ax.plot([x, x], [y - 0.9, edge], color=INK, lw=0.09 * k, zorder=5)
        ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.16 * k, color=INK, shrinkA=0, shrinkB=0), zorder=5)
        ax.text((x0 + x1) / 2, y, t, fontsize=1.75 * k, fontweight="bold", color=INK, ha="center", va="center", zorder=6, bbox=dict(facecolor="white", edgecolor="none", pad=0.25 * k))

    top, low = 27.0, 22.4                                   # the straight lead lies above, the folded one below
    body = (4.0, 20.0)
    ax.add_patch(FancyBboxPatch((3.2, 20.9), 18.6, 8.6, boxstyle="round,pad=0,rounding_size=1.6", facecolor=TAPE, edgecolor="#8a5a10", lw=0.2 * k, alpha=0.45, zorder=8))
    ax.add_patch(FancyBboxPatch((0.0, 20.9), 5.0, 8.6, boxstyle="round,pad=0,rounding_size=1.6", facecolor=TAPE, edgecolor="#8a5a10", lw=0.2 * k, alpha=0.45, zorder=8))
    lead([(body[1], top), (50, top)])
    t = np.linspace(-np.pi / 2, np.pi / 2, 30)
    lead([(body[0], top), (2.6, top)] + [(2.6 - 1.9 * np.cos(q), (top + low) / 2 + (top - low) / 2 * np.sin(q)) for q in t[::-1]] + [(2.6, low), (27, low)])
    ax.add_patch(FancyBboxPatch((body[0], top - 1.9), 16, 3.8, boxstyle="round,pad=0,rounding_size=0.9", facecolor=CERAMIC, edgecolor=INK, lw=0.24 * k, zorder=12))
    say(12, top, "Thermal fuse", 1.6, fontweight="bold")
    _wire(ax, k, [(50, top), (90, top)])
    _wire(ax, k, [(27, low), (107, low)])
    for x, y in ((50, top), (27, low)):
        ax.add_patch(Circle((x, y), 1.3, facecolor="#dfe3e8", edgecolor=RED, lw=0.42 * k, zorder=16))
    ax.add_patch(FancyBboxPatch((90, top - 3.2), 11, 6.4, boxstyle="round,pad=0,rounding_size=0.7", facecolor="white", edgecolor=INK, lw=0.26 * k, zorder=15))
    say(95.5, top, "J1\npin 1", 1.6, fontweight="bold")
    length(20, 50, 34.5, "30 mm", top + 1)
    length(50, 90, 34.5, "40 mm", top + 1)
    length(27, 107, 13.5, "80 mm", low - 1)
    length(0, 4, 34.5, "", top + 3)
    say(-0.2, 38.0, "Fold: 4 mm\nat most", 1.6, ha="left")
    say(0, 17.4, "One layer of\npolyimide tape over\nbody, folded lead\nand fold", 1.6, ha="left", va="top")
    say(107.8, low, "to the gray\nrobot wire", 1.6, ha="left")
    say(67, 39.6, "Red rings: the two solder joints, 3 seconds at most each. Pliers on the bare lead take the heat away.", 1.6, color=RED)
    say(67, 7.6, "A shrink sleeve goes over each joint, up to the tape. No bare metal may show.", 1.6)
    save(fig, path)


def picture_fuse_place(path):
    """The fuse tied onto R11, seen from above. The fold ends under the middle of row 18"""
    fig, ax, k = W._axes(L, H, 1700, False, (19, 4, 3.4, 9.8))
    base(ax, k, "pcb")
    rim(ax, k, 1.9)
    ax.text(-18, H + 8.0, "The thermal fuse on R11, seen from above", ha="left", va="center", fontsize=2.3 * k, fontweight="bold")
    for w in geom.wires():
        draw_wire(ax, k, w, False)
    for r in B.PARTS:
        if B.PARTS[r].get("bom") is not False:
            draw_part(ax, k, r, r == "R11")
    m, usb = geom.rects("U1", "module")
    ax.add_patch(FancyBboxPatch((m[0], m[1]), m[2] - m[0], m[3] - m[1], boxstyle="round,pad=0,rounding_size=1.2", facecolor=OLD, edgecolor=OLD_EDGE, lw=0.2 * k, zorder=7))
    at = geom.hole_xy
    x, y18 = at("P12")[0], at("A18")[1]
    top = y18 - 0.5
    ax.plot([-1, L + 1], [y18, y18], color=RED, lw=0.2 * k, ls=(0, (5, 3)), zorder=20)
    ax.add_patch(FancyBboxPatch((x - 2.4, top - 20.2), 4.8, 20.2, boxstyle="round,pad=0,rounding_size=1.2", facecolor=TAPE, edgecolor="#8a5a10", lw=0.18 * k, alpha=0.95, zorder=15))
    ax.add_patch(FancyBboxPatch((x - 1.9, top - 20), 3.8, 16, boxstyle="round,pad=0,rounding_size=0.9", facecolor=CERAMIC, edgecolor="#1c2433", lw=0.22 * k, zorder=16))
    ax.text(x, top - 12, "fuse", rotation=90, ha="center", va="center", fontsize=1.7 * k, fontweight="bold", zorder=19)
    y0 = (at("P13")[1] + at("P14")[1]) / 2
    ax.add_patch(Rectangle((x - 3.0, y0 - 2.5), 6.0, 5.0, facecolor=TAPE, edgecolor="#8a5a10", lw=0.18 * k, alpha=0.8, zorder=17))
    end, jp, j1 = top - 20, at("H7"), at("A5")
    _wire(ax, k, [(x - 0.9, end), (x - 2.2, at("A8")[1] + 0.4), (x - 6, at("A7")[1] + 1.0), (jp[0], at("A7")[1] + 1.0), (j1[0] + 7, at("A6")[1] - 0.4), (j1[0], j1[1])])
    _wire(ax, k, [(x + 0.9, end), (x - 1.2, at("A7")[1] + 0.2), (x - 6, at("A6")[1] + 1.2), (jp[0], at("A6")[1] + 1.2), (j1[0] + 8, at("A4")[1] + 0.6), (j1[0] - 2, at("A3")[1] + 0.6), (-15, at("A3")[1] + 0.6)])
    ax.add_patch(Circle(j1, 1.1, facecolor="white", edgecolor=RED, lw=0.42 * k, zorder=21))
    halo = dict(path_effects=W._halo(k, 0.35), zorder=25)
    for px, py, t, ha, col in ((L / 2 + 2, H + 4.7, "The fold must not reach the red line, the middle of row 18", "center", RED), (x + 4.0, y0 + 0.4, "two strips of\npolyimide tape", "left", "#1c2433"), (at("K1")[0], at("A3")[1] - 0.6, "Both wires flat over U4 and JP1\nto the plug J1, away from Q1", "center", "#1c2433"),
                                 (-18, at("A5")[1] + 0.9, "short wire:\nJ1 pin 1", "left", "#1c2433"), (-18, at("A1")[1] + 0.9, "long wire:\ngray robot\nwire", "left", "#1c2433")):
        ax.text(px, py, t, ha=ha, va="center", fontsize=1.65 * k, color=col, fontweight="bold", **halo)
    for r, t in (("U4", "U4"), ("Q1", "Q1"), ("J1", "J1")):
        b = geom.bodies(r)[0]
        ax.text((b[0] + b[2]) / 2 + (0 if r != "J1" else 0), b[3] - 1.4, t, ha="center", va="center", fontsize=1.5 * k, color="#5a6067", fontweight="bold", zorder=13)
    ax.text((m[0] + m[2]) / 2, (m[1] + m[3]) / 2, "XIAO", ha="center", va="center", fontsize=1.9 * k, color="#5a6067", fontweight="bold", zorder=13)
    save(fig, path)


FUSE = {"fuse_lead": picture_fuse_lead, "fuse_on_r11": picture_fuse_place}


def main(args):
    if args[:1] == ["check"]:
        return check()
    if "fuse" in args or not args:
        for name, draw in FUSE.items():
            draw(os.path.join(ROOT, "docs", name + ".png"))
            print(name + ".png")
        if args:
            return 0
    kinds = [a for a in args if a in PAGES] or list(PAGES)
    only = [int(a) for a in args if a.isdigit()]
    if "tables" not in args:
        for kind in kinds:
            for n, (_, parts, nets) in enumerate(steps(kind), 1):
                if only and n not in only:
                    continue
                path = os.path.join(ROOT, "docs", "%s_step_%d.png" % (kind, n))
                W.crowded.clear()
                (picture_runs if nets else picture_parts if parts else picture_modules)(kind, n, path)
                print(os.path.basename(path), "no free place for: " + ", ".join(W.crowded) if W.crowded else "")
    if not only:
        for kind in kinds:
            fill(kind)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
