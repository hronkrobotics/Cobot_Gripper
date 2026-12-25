"""Schematic symbols for the OLGA board, in KiCad library units (mm, y up).

Every symbol is placed at rotation 0, so parts that are drawn both ways have two versions (R and R_H).
pin = (number, name, x, y, angle, length, type)
      (x, y) is the end the wire connects to, angle points from there into the body: 0 right, 90 up, 180 left, 270 down.
graphic = ("rect", x0, y0, x1, y1, filled) | ("poly", [(x, y)...], filled) | ("circle", x, y, r, filled) | ("arc", start, mid, end)
        | ("text", string, x, y, size)
ref / val = where the reference and the value are printed, with justification.
"""
import board as B

G = 2.54
U = 1.27


def _two_v(g, half, n1="1", n2="2", ref=(2.0, 1.0, "left"), val=(2.0, -1.4, "left")):
    """Two-pin part drawn vertically, first pin at the top."""
    n = 3.81 - half
    return dict(pins=[(n1, "~", 0, 3.81, 270, n, "passive"), (n2, "~", 0, -3.81, 90, n, "passive")], g=g, names=False, numbers=False, ref=ref, val=val)


def _two_h(g, half, n1="1", n2="2", reach=3.81, ref=(0, 2.0, "center"), val=(0, -2.2, "center")):
    """Two-pin part drawn horizontally, first pin on the left."""
    n = reach - half
    return dict(pins=[(n1, "~", -reach, 0, 0, n, "passive"), (n2, "~", reach, 0, 180, n, "passive")], g=g, names=False, numbers=False, ref=ref, val=val)


def _r():
    return _two_v([("rect", -1.016, -2.54, 1.016, 2.54, False)], 2.54)


def _r_h():
    return _two_h([("rect", -2.54, -1.016, 2.54, 1.016, False)], 2.54)


def _c():
    return _two_v([("poly", [(-2.032, 0.762), (2.032, 0.762)], False), ("poly", [(-2.032, -0.762), (2.032, -0.762)], False)], 0.762,
                  ref=(2.8, 1.2, "left"), val=(2.8, -1.2, "left"))


def _c_pol():
    return _two_v([("rect", -2.286, 0.508, 2.286, 1.016, False), ("rect", -2.286, -1.016, 2.286, -0.508, True),
                   ("poly", [(-1.778, 2.286), (-0.762, 2.286)], False), ("poly", [(-1.27, 2.794), (-1.27, 1.778)], False)], 1.0,
                  ref=(2.8, 1.2, "left"), val=(2.8, -1.2, "left"))


_TRI_H = [("poly", [(-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)], False), ("poly", [(-1.27, 0), (1.27, 0)], False)]


def _d_schottky():
    """Anode (pin 2) left, cathode (pin 1) right."""
    g = _TRI_H + [("poly", [(1.905, 0.635), (1.905, 1.27), (1.27, 1.27), (1.27, -1.27), (0.635, -1.27), (0.635, -0.635)], False)]
    return _two_h(g, 1.27, "2", "1", val=(0, -2.6, "center"), ref=(0, 2.4, "center"))


def _d_tvs():
    """Cathode (pin 1) at the top, anode (pin 2) at the bottom."""
    g = [("poly", [(-1.27, -1.27), (1.27, -1.27), (0, 1.27), (-1.27, -1.27)], False), ("poly", [(0, -1.27), (0, 1.27)], False),
         ("poly", [(-1.27, 0.762), (-1.27, 1.27), (1.27, 1.27)], False)]
    return _two_v(g, 1.27, "1", "2")


def _led():
    """Anode (pin 2) at the top, cathode (pin 1) at the bottom."""
    g = [("poly", [(-1.27, 1.27), (1.27, 1.27), (0, -1.27), (-1.27, 1.27)], False), ("poly", [(-1.27, -1.27), (1.27, -1.27)], False), ("poly", [(0, 1.27), (0, -1.27)], False),
         ("poly", [(-1.6, 0.5), (-2.9, -0.8), (-2.3, -0.8), (-2.9, -0.8), (-2.9, -0.2)], False), ("poly", [(-1.6, -0.7), (-2.9, -2.0), (-2.3, -2.0), (-2.9, -2.0), (-2.9, -1.4)], False)]
    return _two_v(g, 1.27, "2", "1")


def _fuse():
    g = [("rect", -2.54, -0.95, 2.54, 0.95, False), ("poly", [(-2.54, 0), (2.54, 0)], False), ("poly", [(-2.8, -1.7), (-1.7, -1.7), (1.9, 1.7)], False)]
    return _two_h(g, 2.54, reach=5.08, ref=(0, 4.7, "center"), val=(0, 2.8, "center"))


def _conn(names, left=False, reverse=False):
    """Connector with the pins on the right (or left) side, pin 1 at the top unless reversed."""
    n = len(names)
    items = [(str(i + 1), nm) for i, nm in enumerate(names)]
    if reverse:
        items.reverse()
    x, a = (-7.62, 0) if left else (7.62, 180)
    pins = [(num, nm, x, -i * G, a, 2.54, "passive") for i, (num, nm) in enumerate(items)]
    return dict(pins=pins, g=[("rect", -5.08, G, 5.08, -(n - 1) * G - G, True)], names=True, numbers=True,
                ref=(-5.08, G + 1.4, "left"), val=(-5.08, -(n - 1) * G - G - 1.6, "left"))


def _jumper2():
    g = [("rect", -2.54, -1.27, 2.54, 1.27, True), ("circle", -1.4, 0, 0.45, False), ("circle", 1.4, 0, 0.45, False), ("poly", [(-0.95, 0), (0.95, 0)], False)]
    d = _two_h(g, 2.54, reach=5.08)
    d.update(numbers=True, ref=(0, 2.4, "center"), val=(0, -2.6, "center"))
    return d


def _swap():
    """2 x 2 jumper block. Left = transceiver side (A, B), right = cable side. Pin numbers as laid out in board.py."""
    n = {net: str(k) for k, net in B.PARTS["JP1"]["nets"].items()}
    pins = [(n["A"], "~", -5.08, 2.54, 0, 2.54, "passive"), (n["A_BUS"], "~", 5.08, 2.54, 180, 2.54, "passive"),
            (n["B"], "~", -5.08, -2.54, 0, 2.54, "passive"), (n["B_BUS"], "~", 5.08, -2.54, 180, 2.54, "passive")]
    g = [("rect", -2.54, 4.44, 2.54, -4.44, True)]
    g += [("circle", x, y, 0.45, False) for x in (-1.5, 1.5) for y in (2.54, -2.54)]
    g += [("poly", [(-1.05, 2.54), (1.05, 2.54)], False), ("poly", [(-1.05, -2.54), (1.05, -2.54)], False)]
    return dict(pins=pins, g=g, names=False, numbers=True, ref=(0, 5.7, "center"), val=(0, -5.9, "center"))


def _box(left, right, w, top=(), bottom=()):
    """IC box. left / right: lists of (number, name, type) or None for a gap, from the top."""
    n = max(len(left), len(right))
    y0 = round((n + 1) * G / 2 / U) * U
    pins = []
    for side, x, a in ((left, -w / 2 - G, 0), (right, w / 2 + G, 180)):
        for i, p in enumerate(side):
            if p:
                pins.append((p[0], p[1], x, y0 - (i + 1) * G, a, G, p[2]))
    pins += [(p[0], p[1], p[3], y0 + G, 270, G, p[2]) for p in top]
    pins += [(p[0], p[1], p[3], y0 - (n + 1) * G - G, 90, G, p[2]) for p in bottom]
    return dict(pins=pins, g=[("rect", -w / 2, y0, w / 2, y0 - (n + 1) * G, True)], names=True, numbers=True,
                ref=(-w / 2, y0 + 1.4, "left"), val=(-w / 2, y0 - (n + 1) * G - 1.6, "left"))


def _xiao():
    t = "bidirectional"
    left = [("1", "D0", t), ("2", "D1", t), ("3", "D2", t), ("4", "D3", t), ("5", "D4", t), ("6", "D5", t), ("7", "D6", t)]
    right = [("14", "5V", "passive"), ("13", "GND", "passive"), ("12", "3V3", "power_out"), ("11", "D10", t), ("10", "D9", t), ("9", "D8", t), ("8", "D7", t)]
    return _box(left, right, 25.4)


def _can():
    p = "passive"
    d = _box([None, ("1", "TXD", p), ("4", "RXD", p), ("8", "STBY", p)], [None, ("6", "CANL", p), ("7", "CANH", p), None], 15.24,
             top=[("3", "VDD", p, -2.54), ("5", "VIO", p, 5.08)], bottom=[("2", "VSS", p, 0)])
    d["val"] = (1.4, -7.95, "left")
    return d


def _pmos():
    """Gate (1) left, source (3) at the top, drain (2) at the bottom."""
    pins = [("1", "~", -5.08, 0, 0, 2.54, "passive"), ("3", "~", 0, 5.08, 270, 2.54, "passive"), ("2", "~", 0, -5.08, 90, 2.54, "passive")]
    g = [("poly", [(-2.54, 0), (-2.0, 0)], False), ("poly", [(-2.0, 1.9), (-2.0, -1.9)], False)]
    g += [("poly", [(-1.4, y + 0.55), (-1.4, y - 0.55)], False) for y in (1.6, 0, -1.6)]
    g += [("poly", [(-1.4, 1.6), (0, 1.6), (0, 2.54)], False), ("poly", [(-1.4, -1.6), (0, -1.6), (0, -2.54)], False), ("poly", [(-1.4, 0), (0, 0), (0, 1.6)], False),
          ("poly", [(-0.2, 0), (-0.9, 0.4), (-0.9, -0.4), (-0.2, 0)], True), ("circle", -0.6, 0, 3.1, False)]
    return dict(pins=pins, g=g, names=False, numbers=True, ref=(3.2, 1.0, "left"), val=(3.2, -1.4, "left"))


def _zener():
    """Cathode (pin 1) at the top, anode (pin 2) at the bottom."""
    g = [("poly", [(-1.27, -1.27), (1.27, -1.27), (0, 1.27), (-1.27, -1.27)], False), ("poly", [(0, -1.27), (0, 1.27)], False),
         ("poly", [(-1.9, 0.762), (-1.27, 1.27), (1.27, 1.27), (1.9, 1.778)], False)]
    return _two_v(g, 1.27, "1", "2", ref=(2.4, 1.0, "left"), val=(2.4, -1.4, "left"))


def _pad():
    return dict(pins=[("1", "~", -2.54, 0, 0, 1.78, "passive")], g=[("circle", 0, 0, 0.76, False)], names=False, numbers=False, ref=(1.6, 0.9, "left"), val=(1.6, -1.1, "left"))


def _rs485():
    p = "passive"
    d = _box([("1", "R", p), ("2", "/RE", p), ("3", "DE", p), ("4", "D", p)], [None, ("6", "A", p), ("7", "B", p), None], 15.24,
             top=[("8", "VCC", p, 0)], bottom=[("5", "GND", p, 0)])
    d["val"] = (1.4, -7.95, "left")
    return d


def _reg():
    d = _box([("1", "IN", "passive")], [("3", "OUT", "passive")], 15.24, bottom=[("2", "GND", "passive", 0)])
    d["val"] = (1.4, -4.14, "left")
    return d


def _switch():
    # legs 1 and 2 are joined inside the part, and so are 3 and 4
    pins = [("1", "~", -6.35, 0, 0, 3.81, "passive"), ("2", "~", -6.35, -2.54, 0, 3.81, "passive"),
            ("3", "~", 6.35, 0, 180, 3.81, "passive"), ("4", "~", 6.35, -2.54, 180, 3.81, "passive")]
    g = [("poly", [(-2.54, 0), (-2.54, -2.54)], False), ("poly", [(2.54, 0), (2.54, -2.54)], False),
         ("circle", -1.6, 0, 0.45, False), ("circle", 1.6, 0, 0.45, False), ("poly", [(-2.54, 0), (-2.05, 0)], False), ("poly", [(2.54, 0), (2.05, 0)], False),
         ("poly", [(-1.9, 1.3), (1.9, 1.3)], False), ("poly", [(0, 1.3), (0, 2.3)], False), ("poly", [(-0.8, 2.3), (0.8, 2.3)], False)]
    return dict(pins=pins, g=g, names=False, numbers=True, ref=(0, 3.6, "center"), val=(0, -4.4, "center"))


def _wire():
    return dict(pins=[("1", "~", -3.81, 0, 0, 1.27, "passive"), ("2", "~", 3.81, 0, 180, 1.27, "passive")],
                g=[("circle", -2.2, 0, 0.35, False), ("circle", 2.2, 0, 0.35, False), ("arc", (-2.2, 0.35), (0, 1.35), (2.2, 0.35))],
                names=False, numbers=False, ref=(0, 2.7, "center"), val=(0, -1.8, "center"))


def _power(kind):
    d = dict(names=False, numbers=False, power=True)
    if kind == "GND":
        d.update(pins=[("1", "GND", 0, 0, 270, 0, "power_in")], g=[("poly", [(0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27)], False)],
                 ref=(0, -6.35, "center"), val=(0, -3.6, "center"))
    elif kind == "PWR_FLAG":
        d.update(pins=[("1", "pwr", 0, 0, 90, 0, "power_out")], g=[("poly", [(0, 0), (0, 1.27), (-1.016, 1.905), (0, 2.54), (1.016, 1.905), (0, 1.27)], False)],
                 ref=(0, 1.905, "center"), val=(0, 3.6, "center"))
    else:
        d.update(pins=[("1", kind, 0, 0, 90, 0, "power_in")], g=[("poly", [(-0.762, 1.27), (0, 2.54), (0.762, 1.27)], False), ("poly", [(0, 0), (0, 2.54)], False)],
                 ref=(0, -3.81, "center"), val=(0, 3.6, "center"))
    return d


SYMBOLS = {
    "R": _r(), "R_H": _r_h(), "C": _c(), "C_Polarized": _c_pol(), "D_Schottky": _d_schottky(), "D_TVS": _d_tvs(), "LED": _led(), "Polyfuse": _fuse(),
    "Conn_Robot": _conn(["24V", "GND", "A", "B"]), "Conn_Motor": _conn(["CANH", "CANL", "GND", "GND", "24V", "24V"], left=True, reverse=True), "Conn_Sensor": _conn(["3V3", "SCL", "SDA", "GND"]),
    "Jumper_2": _jumper2(), "Jumper_Swap": _swap(), "XIAO_ESP32": _xiao(), "MCP2562": _can(), "Q_PMOS": _pmos(), "D_Zener": _zener(), "SparePad": _pad(),
    "SN75HVD12": _rs485(), "Regulator_SIP3": _reg(), "SW_Push": _switch(), "Wire_Jumper": _wire(),
    "GND": _power("GND"), "3V3": _power("3V3"), "5V": _power("5V"), "24V": _power("24V"), "PWR_FLAG": _power("PWR_FLAG"),
}
