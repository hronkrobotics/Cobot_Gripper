"""Schematic: where the symbols of board.py sit on the sheet, and the .kicad_sch writer.

Sheet units are 1.27 mm (u), y down. All symbols are placed at rotation 0.
Nets come from board.py. check.py reads the written file back and compares its netlist with board.py.
"""
import board as B
import shapes
from sexpr import Q, uid
from symbols import SYMBOLS

U = 1.27
ROOT = uid("root")
PAPER = "A4"
GLOBAL = {"GND", "3V3", "5V", "24V"}  # drawn with power symbols, always global


class Sheet:
    def __init__(self):
        self.syms, self.wires, self.labels, self.glabels, self.nc, self.texts, self.frames, self.power = [], [], [], [], [], [], [], []
        self.placed = {}
        self._used = {}

    # -- placing
    def sym(self, ref, lib, x, y):
        self.syms.append((ref, lib, x, y))
        self.placed[ref] = (lib, x, y)

    def pin(self, name):
        """'U1.3' -> sheet position in u"""
        ref, num = name.split(".")
        lib, x, y = self.placed[ref]
        for p in SYMBOLS[lib]["pins"]:
            if p[0] == num:
                return x + round(p[2] / U), y - round(p[3] / U)
        raise KeyError(name)

    def pwr(self, kind, x, y):
        self.power.append((kind, x, y))

    def wire(self, *pts):
        """Points are 'U1.3' or (x, y). Corners are added: first along x, then along y."""
        q = [self.pin(p) if isinstance(p, str) else p for p in pts]
        out = [q[0]]
        for p in q[1:]:
            a = out[-1]
            if a[0] != p[0] and a[1] != p[1]:
                out.append((p[0], a[1]))
            out.append(p)
        for a, b in zip(out, out[1:]):
            if a != b:
                self.wires.append((a, b))

    def end(self, net, x, y):
        """Power symbol for a supply, plain label for any other net."""
        self.pwr(net, x, y) if net in GLOBAL else self.label(net, x, y)

    def label(self, net, x, y, back=False):
        """The text runs to the right of (x, y), or to the left with back=True."""
        self.labels.append((net, x, y, back))

    def glabel(self, net, x, y, side):
        self.glabels.append((net, x, y, side))

    def tag(self, pin, side, n=3):
        """Short wire from a pin to a global label."""
        x, y = self.pin(pin)
        x2 = x + n if side == "right" else x - n
        self.wire((x, y), (x2, y))
        self.glabel(netof(pin), x2, y, side)

    def frame(self, title, x0, y0, x1, y1):
        self.frames.append((title, x0, y0, x1, y1))

    def text(self, s, x, y, size=1.27):
        self.texts.append((s, x, y, size))


def netof(pin):
    ref, num = pin.split(".")
    return B.PARTS[ref]["nets"].get(int(num))


def netname(net):
    """The name KiCad gives a net: local labels on the root sheet get a slash in front."""
    s = sheet()
    if net in GLOBAL or any(g[0] == net for g in s.glabels):
        return net
    return "/" + net


_sheet = None


def sheet():
    global _sheet
    if _sheet is None:
        _sheet = _layout()
    return _sheet


def _layout():
    s = Sheet()
    # ------------------------------------------------ power input
    s.frame("Robot connector and protection", 8, 10, 110, 40)
    s.sym("J1", "Conn_Robot", 16, 20)
    s.sym("F1", "Polyfuse", 38, 20)
    s.sym("D1", "D_Schottky", 56, 20)
    s.sym("D2", "D_TVS", 68, 27)
    s.sym("C1", "C_Polarized", 82, 27)
    s.wire("J1.1", "F1.1")
    s.label("24V_IN", 23, 20)
    s.wire("F1.2", "D1.2")
    s.label("24V_F", 43, 20)
    s.wire("D1.1", (98, 20))
    s.pwr("24V", 98, 20)
    s.wire("D2.1", (68, 20))
    s.wire("C1.1", (82, 20))
    s.pwr("PWR_FLAG", 91, 20)
    s.wire("D2.2", (68, 32))
    s.pwr("GND", 68, 32)
    s.wire("C1.2", (82, 32))
    s.pwr("GND", 82, 32)
    s.wire("J1.2", (46, 22), (46, 32))
    s.pwr("GND", 46, 32)
    s.wire((46, 29), (54, 29))
    s.pwr("PWR_FLAG", 54, 29)
    s.tag("J1.3", "right", 3)
    s.tag("J1.4", "right", 3)
    s.text("J1 pins to the robot cable: 1 grey (+24 V), 2 RED (GND), 3 white (A), 4 brown (B)", 10, 37.5)
    # ------------------------------------------------ 5 V
    s.frame("5 V supply", 112, 10, 164, 40)
    s.sym("U3", "Regulator_SIP3", 132, 22)
    s.sym("D3", "D_Schottky", 149, 22)
    s.wire("U3.1", (120, 22))
    s.pwr("24V", 120, 22)
    s.wire("U3.2", (132, 30))
    s.pwr("GND", 132, 30)
    s.wire("U3.3", "D3.2")
    s.label("5V_REG", 140, 22)
    s.wire("D3.1", (160, 22))
    s.pwr("5V", 160, 22)
    s.pwr("PWR_FLAG", 155, 22)
    s.text("D3 stops USB power from\nfeeding the converter", 138, 33)
    # ------------------------------------------------ supply voltage sense
    s.frame("Supply voltage sense", 166, 10, 222, 40)
    s.sym("R1", "R", 178, 20)
    s.sym("R2", "R", 178, 29)
    s.sym("C2", "C", 192, 29)
    s.end(netof("R1.1"), *s.pin("R1.1"))
    s.wire("R1.2", "R2.1")
    s.wire((178, 25), (192, 25), "C2.1")
    s.wire((192, 25), (203, 25))
    s.glabel("VSENSE", 203, 25, "right")
    s.pwr("GND", *s.pin("R2.2"))
    s.pwr("GND", *s.pin("C2.2"))
    s.text("24 V reads 2.18 V", 203, 31)
    # ------------------------------------------------ controller
    s.frame("Controller", 8, 42, 68, 96)
    s.sym("U1", "XIAO_ESP32", 38, 64)
    for p in range(1, 8):
        s.tag("U1.%d" % p, "left")
    for p in range(8, 15):
        s.tag("U1.%d" % p, "right")
    s.text("Made for XIAO ESP32-S3, S3 Sense\n(camera board removed) and ESP32-C3.\n\nUse USB only with the robot cable unplugged.", 10, 84)
    # ------------------------------------------------ driver
    s.frame("Stepper driver", 70, 42, 222, 96)
    for i, ref in enumerate(["R9", "R10", "R11", "R4"]):
        x = 78 + 11 * i
        s.sym(ref, "R", x, 54)
        s.wire(ref + ".1", (x, 49))
        s.wire(ref + ".2", (x, 60), (x + 2, 60))
        n = netof(ref + ".2")
        if n in ("EN_N", "DIR"):
            s.glabel(n, x + 2, 60, "right")
        else:
            s.wire((x + 2, 60), (x + 6, 60))
            s.label(n, x + 6, 60, True)
    s.wire((78, 49), (111, 49))
    s.pwr("3V3", 78, 49)
    s.sym("JP3", "Jumper_3", 106, 72)
    s.sym("R12", "R_H", 91, 68)
    s.sym("R7", "R_H", 91, 76)
    s.wire("R12.1", (85, 68))
    s.pwr("3V3", 85, 68)
    s.wire("R12.2", "JP3.1")
    s.label("MS3_PU", 95, 68)
    s.wire("R7.2", "JP3.3")
    s.label("UART_R", 95, 76)
    s.tag("R7.1", "left", 1)
    s.wire("JP3.2", (117, 72))
    s.label("MS3", 117, 72, True)
    s.text("JP3\n1-2: A4988, DRV8825\n2-3: TMC2209", 112, 76)
    first, second = ("R5", "JP4") if netof("R5.1") == "3V3" else ("JP4", "R5")
    for ref, x in ((first, 91), (second, 106)):
        s.sym(ref, "R_H" if ref == "R5" else "Jumper_2", x, 87)
    s.wire(first + ".1", (85, 87))
    s.pwr("3V3", 85, 87)
    s.wire(first + ".2", second + ".1")
    s.label("RST_PU", 95.5, 87)
    s.wire(second + ".2", (118, 87))
    s.label("SLP_RST", 118, 87, True)
    s.text("JP4\non: A4988, DRV8825\noff: TMC2209", 112, 90)
    s.sym("U2", "StepStick", 162, 70)
    s.sym("J2", "Conn_Motor", 210, 67)
    for p in range(1, 9):
        n = netof("U2.%d" % p)
        if n in ("EN_N", "STEP", "DIR"):
            s.tag("U2.%d" % p, "left", 8)
        else:
            x, y = s.pin("U2.%d" % p)
            s.wire((x, y), (x - 7, y))
            s.label(n, x - 7, y)
    x, y = s.pin("U2.9")
    s.wire((x, y), (x + 6, y))
    s.pwr("24V", x + 6, y)
    s.tag("U2.10", "right", 2)
    for a, b in (("U2.11", "J2.4"), ("U2.12", "J2.3"), ("U2.13", "J2.2"), ("U2.14", "J2.1")):
        s.wire(a, b)
        x, y = s.pin(a)
        s.label(netof(a), x + 10, y)
    s.tag("U2.15", "right", 2)
    s.tag("U2.16", "right", 2)
    s.text("Current limit to start: 1.2 A peak", 143, 85)
    # ------------------------------------------------ RS485
    s.frame("RS485", 8, 98, 110, 128)
    s.sym("U4", "SN75HVD12", 42, 115)
    s.sym("R3", "R", 22, 119)
    s.sym("C3", "C", 56, 107)
    s.sym("JP1", "Jumper_Swap", 78, 116)
    first, second = ("R8", "JP2") if netof("R8.1") == "A" else ("JP2", "R8")
    for ref, x in ((first, 66), (second, 81)):
        s.sym(ref, "R_H" if ref == "R8" else "Jumper_2", x, 125)
    s.tag("U4.1", "left", 2)
    s.wire("U4.2", (31, 114), (31, 116), "U4.3")
    s.wire((31, 116), (18, 116))
    s.glabel("DE", 18, 116, "left")
    s.wire("R3.1", (22, 116))
    s.pwr("GND", *s.pin("R3.2"))
    s.tag("U4.4", "left", 2)
    s.wire("U4.8", (42, 104))
    s.pwr("3V3", 42, 104)
    s.wire((42, 104), "C3.1")
    s.pwr("GND", *s.pin("C3.2"))
    s.pwr("GND", *s.pin("U4.5"))
    swap = {net: "JP1.%d" % n for n, net in B.PARTS["JP1"]["nets"].items()}
    assert {(swap["A"][-1], swap["A_BUS"][-1]), (swap["B"][-1], swap["B_BUS"][-1])} <= {("1", "2"), ("2", "1"), ("3", "4"), ("4", "3")}, "JP1: shunts 1-2 and 3-4 must be the normal setting"
    s.wire("U4.6", swap["A"])
    s.label("A", 64, 114)
    x, y = s.pin("U4.7")
    s.wire((x, y), (66, y), (66, 118), swap["B"])
    s.label("B", 60, 116)
    s.tag(swap["A_BUS"], "right", 2)
    s.tag(swap["B_BUS"], "right", 2)
    s.text("JP1 shunts 1-2 and 3-4: normal\nshunts 1-3 and 2-4: A and B swapped", 66, 104)
    s.wire(first + ".1", (58, 125))
    s.label("A", 58, 125)
    s.wire(first + ".2", second + ".1")
    s.label("TERM", 70.5, 125)
    s.wire(second + ".2", (90, 125))
    s.label("B", 90, 125, True)
    s.text("JP2 on: 120 ohm,\nonly at the end\nof a long bus", 92, 122)
    # ------------------------------------------------ encoder
    s.frame("Encoder connector", 112, 98, 146, 128)
    s.sym("J3", "Conn_Encoder", 122, 110)
    for p in range(1, 5):
        s.tag("J3.%d" % p, "right", 2)
    s.text("AS5600 board on 3.3 V,\nits DIR pin to GND", 114, 122)
    # ------------------------------------------------ button and LED
    s.frame("Button and LED", 148, 98, 222, 128)
    up = "R6" if netof("R6.1") == "3V3" else "LED1"
    s.sym("R6", "R", 172, 107 if up == "R6" else 115)
    s.sym("LED1", "LED", 172, 115 if up == "R6" else 107)
    s.sym("SW1", "SW_Push", 186, 121)
    s.pwr("3V3", *s.pin("R6.1" if up == "R6" else "LED1.2"))
    s.wire(*(("R6.2", "LED1.2") if up == "R6" else ("LED1.1", "R6.1")))
    s.wire((172, 111), (170, 111))
    s.label("LED_R", 170, 111, True)
    s.wire("LED1.1" if up == "R6" else "R6.2", (172, 121))
    s.glabel("BTN_LED", 166, 121, "left")
    if netof("SW1.1"):  # legs 1-2 and 3-4 are joined inside the button, so one leg of each pair is enough
        s.wire((166, 121), "SW1.1")
    if netof("SW1.2"):
        s.wire((166, 121), (179, 121))
        s.wire((179, 121), (179, 123), "SW1.2")
    gy = 123 if netof("SW1.4") else 121
    s.pwr("GND", 195, gy)
    for p in (3, 4):
        if netof("SW1.%d" % p):
            s.wire("SW1.%d" % p, (195, s.pin("SW1.%d" % p)[1]), (195, gy))
    for p in (1, 2, 3, 4):
        if netof("SW1.%d" % p) is None:
            s.nc.append(s.pin("SW1.%d" % p))
    s.text("Button and LED share pin D9.\nHeld at power-up it puts an\nESP32-C3 in download mode.", 197, 104)
    # ------------------------------------------------ wire jumpers
    n = len(B.JUMPERS)
    rows = (n + 3) // 4
    s.frame("Wire jumpers on the component side" if not B.PRINT_JUMPERS else "Links printed on the top layer", 8, 130, 135, 135 + 6 * rows)
    for i, (ref, net, a, b) in enumerate(B.JUMPERS):
        x, y = 24 + 32 * (i % 4), 137 + 6 * (i // 4)
        s.sym(ref, "Wire_Jumper", x, y)
        for p, side in (("1", "left"), ("2", "right")):
            q = s.pin(ref + "." + p)
            d = 1 if side == "right" else -1
            if net in GLOBAL or net in _INTER:
                s.wire(q, (q[0] + d, q[1]))
                s.glabel(net, q[0] + d, q[1], side)
            else:
                w = len(net) + 1
                s.wire(q, (q[0] + d * w, q[1]))
                s.label(net, q[0] + d * w, q[1], side == "right")
    return s


_INTER = {"EN_N", "VSENSE", "DE", "STEP", "SDA", "SCL", "TX", "RX", "DIR", "BTN_LED", "DRV_UART", "A_BUS", "B_BUS"}


# --------------------------------------------------------------------------- writer
def _eff(size=1.27, justify=None, hide=False):
    e = ["effects", ["font", ["size", size, size]]]
    if justify:
        e.append(["justify"] + justify.split())
    if hide:
        e.append(["hide", "yes"])
    return e


def _prop(k, v, x, y, size=1.27, justify=None, hide=False):
    return ["property", Q(k), Q(v), ["at", x, y, 0], _eff(size, justify if justify != "center" else None, hide)]


def _graphics(g):
    out = []
    for p in g:
        fill = ["fill", ["type", "background" if p[-1] is True else "none"]]
        st = ["stroke", ["width", 0.254 if p[0] in ("rect",) else 0.2], ["type", "default"]]
        if p[0] == "rect":
            out.append(["rectangle", ["start", p[1], p[2]], ["end", p[3], p[4]], st, fill])
        elif p[0] == "poly":
            out.append(["polyline", ["pts"] + [["xy", x, y] for x, y in p[1]], st, fill])
        elif p[0] == "circle":
            out.append(["circle", ["center", p[1], p[2]], ["radius", p[3]], st, fill])
        elif p[0] == "arc":
            out.append(["arc", ["start", *p[1]], ["mid", *p[2]], ["end", *p[3]], st, ["fill", ["type", "none"]]])
    return out


def lib_symbol(name, prefix="gripper:"):
    d = SYMBOLS[name]
    power = d.get("power")
    ref = "#PWR" if power and name != "PWR_FLAG" else "#FLG" if power else {"R": "R", "R_H": "R", "C": "C", "C_Polarized": "C", "Polyfuse": "F", "LED": "LED", "SW_Push": "SW",
                                                                        "Wire_Jumper": "W"}.get(name) or ("D" if name[:2] == "D_" else "J" if name[:4] == "Conn" else "JP" if name[:6] == "Jumper" else "U")
    out = ["symbol", Q(prefix + name)]
    if power:
        out.append(["power"])
    if not d["numbers"]:
        out.append(["pin_numbers", "hide"])
    out.append(["pin_names", ["offset", 0.5]] + ([] if d["names"] else ["hide"]))
    out += [["exclude_from_sim", "no"], ["in_bom", "no" if power else "yes"], ["on_board", "yes"]]
    rx, ry, rj = d["ref"]
    vx, vy, vj = d["val"]
    out += [_prop("Reference", ref, rx, ry, justify=rj, hide=bool(power)), _prop("Value", name, vx, vy, justify=vj),
            _prop("Footprint", "", 0, 0, hide=True), _prop("Datasheet", "", 0, 0, hide=True), _prop("Description", "", 0, 0, hide=True)]
    out.append(["symbol", Q(name + "_0_1")] + _graphics(d["g"]))
    pins = []
    for num, nm, x, y, a, ln, typ in d["pins"]:
        pins.append(["pin", typ, "line", ["at", x, y, a], ["length", ln], ["name", Q(nm), _eff()], ["number", Q(num), _eff()]])
    out.append(["symbol", Q(name + "_1_1")] + pins)
    return out


def library():
    return ["kicad_symbol_lib", ["version", 20231120], ["generator", Q("kicad_symbol_editor")], ["generator_version", Q("8.0")]] + [lib_symbol(n, "") for n in SYMBOLS]


def value_of(ref):
    if ref in B.PARTS:
        return B.PARTS[ref]["value"]
    return "wire"


def junctions(s):
    """Dots where three or more wire ends, pins or labels' wires meet."""
    from collections import Counter
    cnt = Counter()
    for a, b in s.wires:
        cnt[a] += 1
        cnt[b] += 1
    for ref, lib, x, y in s.syms:
        for p in SYMBOLS[lib]["pins"]:
            cnt[(x + round(p[2] / U), y - round(p[3] / U))] += 1
    for _, x, y in s.power:
        cnt[(x, y)] += 1
    out = set(k for k, v in cnt.items() if v >= 3)
    for q in list(cnt):  # an end that lands in the middle of another wire
        for a, b in s.wires:
            if q not in (a, b) and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1]):
                out.add(q)
    return sorted(out)


def write(path, project):
    s = sheet()
    m = lambda v: round(v * U, 3)
    mx = lambda v: round((v + 2) * U, 3)  # 2 to the right: the left and right edge then sit inside the page border
    used = sorted(set(l for _, l, _, _ in s.syms) | set(k for k, _, _ in s.power))
    out = ["kicad_sch", ["version", 20231120], ["generator", Q("eeschema")], ["generator_version", Q("8.0")], ["uuid", ROOT], ["paper", Q(PAPER)],
           ["title_block", ["title", Q(B.TITLE)], ["date", Q(B.DATE)], ["rev", Q(B.REV)], ["comment", 1, Q("Designed, not built. Written by electrical/stepper_board/design/make.py from board.py")]],
           ["lib_symbols"] + [lib_symbol(n) for n in used]]
    for i, (x, y) in enumerate(junctions(s)):
        out.append(["junction", ["at", mx(x), m(y)], ["diameter", 0], ["color", 0, 0, 0, 0], ["uuid", uid("junction", i)]])
    for x, y in s.nc:
        out.append(["no_connect", ["at", mx(x), m(y)], ["uuid", uid("nc", x, y)]])
    for i, (a, b) in enumerate(s.wires):
        out.append(["wire", ["pts", ["xy", mx(a[0]), m(a[1])], ["xy", mx(b[0]), m(b[1])]], ["stroke", ["width", 0], ["type", "default"]], ["uuid", uid("wire", i)]])
    for i, (t, x0, y0, x1, y1) in enumerate(s.frames):
        out.append(["rectangle", ["start", mx(x0), m(y0)], ["end", mx(x1), m(y1)], ["stroke", ["width", 0.15], ["type", "dash"], ["color", 120, 120, 120, 1]], ["fill", ["type", "none"]],
                    ["uuid", uid("frame", i)]])
        out.append(["text", Q(t), ["exclude_from_sim", "no"], ["at", mx(x0 + 1.5), m(y0 + 2.6), 0], ["effects", ["font", ["size", 1.8, 1.8], ["bold", "yes"]], ["justify", "left", "bottom"]],
                    ["uuid", uid("title", i)]])
    for i, (t, x, y, size) in enumerate(s.texts):
        out.append(["text", Q(t), ["exclude_from_sim", "no"], ["at", mx(x), m(y), 0], ["effects", ["font", ["size", size, size]], ["justify", "left", "top"]], ["uuid", uid("text", i)]])
    for i, (n, x, y, back) in enumerate(s.labels):
        out.append(["label", Q(n), ["at", mx(x), m(y), 180 if back else 0], ["fields_autoplaced", "yes"], ["effects", ["font", ["size", U, U]], ["justify", "right" if back else "left", "bottom"]],
                    ["uuid", uid("label", i)]])
    for i, (n, x, y, side) in enumerate(s.glabels):
        out.append(["global_label", Q(n), ["shape", "passive"], ["at", mx(x), m(y), 0 if side == "right" else 180], ["fields_autoplaced", "yes"],
                    ["effects", ["font", ["size", U, U]], ["justify", "left" if side == "right" else "right"]], ["uuid", uid("glabel", i)],
                    ["property", Q("Intersheetrefs"), Q("${INTERSHEET_REFS}"), ["at", mx(x), m(y), 0], _eff(1.27, None, True)]])
    for i, (ref, lib, x, y) in enumerate(s.syms + [("#%s%02d" % ("FLG" if k == "PWR_FLAG" else "PWR", i + 1), k, x, y) for i, (k, x, y) in enumerate(s.power)]):
        d = SYMBOLS[lib]
        pw = bool(d.get("power"))
        part = B.PARTS.get(ref, {})
        rx, ry, rj = d["ref"]
        vx, vy, vj = d["val"]
        fp = "gripper:" + (part["package"] if part else footprint_of(ref)) if not pw else ""
        node = ["symbol", ["lib_id", Q("gripper:" + lib)], ["at", mx(x), m(y), 0], ["unit", 1], ["exclude_from_sim", "no"], ["in_bom", "no" if pw else "yes"], ["on_board", "yes"], ["dnp", "no"],
                ["uuid", uid("symbol", ref)],
                _prop("Reference", ref, mx(x) + rx, m(y) - ry, justify=rj, hide=pw), _prop("Value", lib if pw else value_of(ref), mx(x) + vx, m(y) - vy, justify=vj, hide=lib == "PWR_FLAG"),
                _prop("Footprint", fp, mx(x), m(y), hide=True), _prop("Datasheet", part.get("dk", ""), mx(x), m(y), hide=True), _prop("Description", part.get("what", ""), mx(x), m(y), hide=True)]
        if part.get("mpn"):
            node += [_prop("Manufacturer", part["maker"], mx(x), m(y), hide=True), _prop("MPN", part["mpn"], mx(x), m(y), hide=True)]
        node += [["pin", Q(p[0]), ["uuid", uid("pin", ref, p[0])]] for p in d["pins"]]
        node.append(["instances", ["project", Q(project), ["path", Q("/" + ROOT), ["reference", Q(ref)], ["unit", 1]]]])
        out.append(node)
    out.append(["sheet_instances", ["path", Q("/"), ["page", Q("1")]]])
    from sexpr import dump
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(dump(out) + "\n")


def footprint_of(ref):
    import geom
    _, _, a, b = [w for w in geom.wires() if w[0] == ref][0]
    (ca, ra), (cb, rb) = geom.hole_rc(a), geom.hole_rc(b)
    return shapes.wire(abs(ca - cb) + abs(ra - rb))["name"]
