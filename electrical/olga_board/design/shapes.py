"""Footprints for the OLGA board.

Footprints: millimetres, y up, origin at pin 1, drawn for rotation 0, seen from the component side.
Pins sit on the 2.54 mm hole grid, so a pin is (number, dx, dy) with dx, dy in holes.
Diodes and the LED: pad 1 = cathode (KiCad habit).
height = highest point above the board, mated plug, module or shunt included. under = clear height below a module.
Body sizes come from the makers' drawings; see README.md for the part list.
"""
P = 2.54  # hole pitch, mm


# --------------------------------------------------------------------------- footprints
def line(*pts):
    return ("poly", [tuple(p) for p in pts])


def rect(x0, y0, x1, y1):
    return ("poly", [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])


def circle(x, y, r):
    return ("circle", (x, y), r)


def tri(x, y, s=0.6):
    """Small filled pin 1 marker (triangle pointing up)."""
    return ("fill", [(x - s, y - s), (x + s, y - s), (x, y + s * 0.7)])


def box(x0, y0, x1, y1):
    return (x0, y0, x1, y1)


def _axial(length, dia, pitch, band):
    """Axial part lying flat. Pin 1 at the origin, pin 2 at +x. Band = cathode = pin 1."""
    mid = pitch * P / 2
    a, b, r = mid - length / 2, mid + length / 2, dia / 2
    silk = [rect(a, -r, b, r)]
    if a > 1.25:
        silk += [line((1.25, 0), (a, 0)), line((b, 0), (pitch * P - 1.25, 0))]
    if band:
        silk += [("fill", [(a + 0.65, -r), (a + 1.35, -r), (a + 1.35, r), (a + 0.65, r)])]
    return dict(
        pins=[(1, 0, 0), (2, pitch, 0)],
        body=[box(a, -r, b, r), box(-0.45, -0.45, pitch * P + 0.45, 0.45)],
        silk=silk,
    )


def package(name):
    """Return dict(pins, body, silk, height, title). body = rectangles on the board surface."""
    p = _PACK[name]()
    p["name"] = name
    p.setdefault("square1", True)
    return p


def _res(pitch):
    d = _axial(6.3, 2.5, pitch, False)
    d.update(height=2.6, title="Resistor, axial, 6.3 x 2.5 mm body, %.2f mm pitch" % (pitch * P), square1=False)
    return d


def _res_wire(pitch):
    # Yageo KNP1WS, wirewound: body 9.0 +/- 0.5 x 3.5 +/- 0.3 mm, wire 0.55 mm. It stands 2 mm above the board: cooler, and a 1/8 W resistor beside it fits under its edge.
    # raised = free height below the first rectangle of body
    d = _axial(9.5, 3.8, pitch, False)
    a, b = pitch * P / 2 - 4.5, pitch * P / 2 + 4.5
    d.update(silk=[rect(a, -1.45, b, 1.45), line((1.25, 0), (a, 0)), line((b, 0), (pitch * P - 1.25, 0))], raised=2.0, height=5.8, square1=False,
             title="Wirewound resistor, axial, 9 x 3.5 mm body, 2 mm above the board, %.2f mm pitch" % (pitch * P))
    return d


def _res8(pitch):
    d = _axial(3.6, 1.9, pitch, False)
    d.update(height=2.0, title="Resistor 1/8 W, axial, 3.6 x 1.9 mm body, %.2f mm pitch" % (pitch * P), square1=False)
    return d


def _do41(pitch):
    d = _axial(5.2, 2.7, pitch, True)
    d.update(height=2.8, title="Diode DO-41, %.2f mm pitch, band = cathode = pin 1" % (pitch * P))
    return d


def _do35(pitch):
    d = _axial(4.2, 2.0, pitch, True)
    d.update(height=2.1, title="Diode DO-35, %.2f mm pitch, band = cathode = pin 1" % (pitch * P))
    return d


def _do15(pitch):
    d = _axial(7.6, 3.6, pitch, True)
    d.update(height=3.8, title="Diode DO-15, %.2f mm pitch, band = cathode = pin 1" % (pitch * P))
    return d


def _header(cols, rows, title):
    pins = [(r * cols + c + 1, c, r) for r in range(rows) for c in range(cols)]
    x1, y1 = (cols - 1) * P + 1.25, (rows - 1) * P + 1.25
    return dict(pins=pins, body=[box(-1.25, -1.25, x1, y1)], silk=[rect(-1.33, -1.33, x1 + 0.08, y1 + 0.08)],
                height=8.6, title=title)


def _xh_top(n):
    """JST BnB-XH-A, straight pins, the plug comes from above. Pin 1 on the left at rotation 0, lock side (the two slots) towards +y.
    Drawing eXH pages 2 and 5: width B = 2.5 (n - 1) + 4.9, 5.75 mm deep, pin line 2.35 mm from the lock side and 3.4 mm from the other side,
    7.0 mm high, 9.8 mm with the plug XHP-n in. Seen from the lock side pin 1 is on the right.
    Pins are 2.50 mm apart. On the 2.54 mm grid the end pins sit 0.02 (n - 1) mm off centre."""
    m, w, u, v = (n - 1) * P / 2, (2.5 * (n - 1) + 4.9) / 2, 2.35, -3.4
    silk = [rect(m - w, v, m + w, u)]
    for e, k in ((m - (n - 1) * P / 2, 1), (m + (n - 1) * P / 2, -1)):  # the two slots, just outside the end pins
        silk += [line((e - 0.55 * k, u), (e - 0.55 * k, u - 0.95)), line((e + 0.75 * k, u), (e + 0.75 * k, u - 0.95))]
    return dict(pins=[(i + 1, i, 0) for i in range(n)], body=[box(m - w, v, m + w, u)], silk=silk, height=9.8,
                title="JST XH 2.5 mm, %d pins, upright, plug from above, lock side at the top" % n)


def _xiao():
    # pins 1 to 7 = D0 to D6 on the upper row from right to left, 8 to 14 = D7, D8, D9, D10, 3V3, GND, 5V on the lower row
    pins = [(i + 1, 6 - i, 6) for i in range(7)] + [(i + 8, i, 0) for i in range(7)]
    # module 21.0 x 17.8 mm centred on the pin field, USB shell sticks out about 1.8 mm on the right
    # height: low socket Samtec SLW 4.57 + plastic of the pin strip 2.54 + XIAO up to the top of its USB shell 4.42 (maker's STEP model)
    cx, cy = 3 * P, 3 * P
    m = (cx - 10.5, cy - 8.9, cx + 10.5, cy + 8.9)
    silk = [rect(-1.33, -1.33, 6 * P + 1.33, 1.33), rect(-1.33, 6 * P - 1.33, 6 * P + 1.33, 6 * P + 1.33),
            line((-1.33, 1.33), (-1.33, 6 * P - 1.33)),
            line((6 * P + 1.33, 1.33), (6 * P + 1.33, 6 * P - 1.33))]
    return dict(pins=pins, body=[box(-1.25, -1.25, 6 * P + 1.25, 1.25), box(-1.25, 6 * P - 1.25, 6 * P + 1.25, 6 * P + 1.25)],
                module=[box(*m), box(cx + 10.5, cy - 4.5, cx + 12.3, cy + 4.5)], silk=silk, height=11.6, under=4.57 + 2.54,
                title="XIAO in two low 1 x 7 sockets, USB-C towards the board edge")


def _dip8():
    # rot 0: pin 1 top left, notch at the top
    pins = [(1, 0, 3), (2, 0, 2), (3, 0, 1), (4, 0, 0), (5, 3, 0), (6, 3, 1), (7, 3, 2), (8, 3, 3)]
    x1, y1 = 3 * P, 3 * P
    silk = [line((x1 / 2 - 1, y1 + 1.27), (-1.27, y1 + 1.27), (-1.27, -1.27), (x1 + 1.27, -1.27), (x1 + 1.27, y1 + 1.27), (x1 / 2 + 1, y1 + 1.27)),
            line((x1 / 2 - 1, y1 + 1.27), (x1 / 2 - 0.7, y1 + 0.55), (x1 / 2, y1 + 0.27), (x1 / 2 + 0.7, y1 + 0.55), (x1 / 2 + 1, y1 + 1.27))]
    return dict(pins=pins, body=[box(-1.27, -1.27, x1 + 1.27, y1 + 1.27)], silk=silk, height=8.5,
                title="DIP-8 in a socket, 7.62 mm rows")


def _sip3():
    # Traco TSR 1-2450: 11.7 x 7.5 x 10.1 mm, pin row 2.0 mm from the marked face
    b = box(P - 5.85, -2.0, P + 5.85, 5.5)
    return dict(pins=[(1, 0, 0), (2, 1, 0), (3, 2, 0)], body=[b], silk=[rect(*b)], height=10.2,
                title="SIP-3 switching regulator, 78xx pin order (in, GND, out), marked face towards the pins")


def _ptc_flat():
    # Littelfuse RUEF135: disc 8.9 mm wide, 3.0 mm thick, 13.5 mm over the bent legs. Legs bent 90 degrees, disc on the board.
    b = box(P - 4.5, 1.6, P + 4.5, 14.0)
    return dict(pins=[(1, 2, 0), (2, 0, 0)], body=[b, box(-0.45, -0.45, 0.45, 1.6), box(2 * P - 0.45, -0.45, 2 * P + 0.45, 1.6)],
                silk=[line((0, 1.6), (0, 5.4)), line((2 * P, 1.6), (2 * P, 5.4)), circle(P, 9.5, 4.45)], height=3.6, square1=False,
                title="PTC fuse, radial disc 8.9 x 3.0 mm lying flat, 5.08 mm pitch")


def _cap8_flat():
    # 8 x 11.5 mm can, legs bent 90 degrees and spread from 3.5 to 5.08 mm. Length up to 13 mm with sleeve.
    y0, y1, r = 2.0, 15.0, 4.25
    silk = [rect(P - r, y0, P + r, y1), line((0, 1.3), (0, y0)), line((2 * P, 1.3), (2 * P, y0)), line((P - r, y0 + 1.2), (P + r, y0 + 1.2)),
            ("fill", [(P + r - 1.1, y0 + 2.4), (P + r - 0.4, y0 + 2.4), (P + r - 0.4, y1 - 1), (P + r - 1.1, y1 - 1)])]
    return dict(pins=[(1, 0, 0), (2, 2, 0)], body=[box(P - r, y0, P + r, y1), box(-0.45, -0.45, 0.45, y0), box(2 * P - 0.45, -0.45, 2 * P + 0.45, y0)],
                silk=silk, height=9.0, title="Electrolytic 8 x 11.5 mm lying flat, 5.08 mm between the legs, pin 1 = plus")


def _to220_flat():
    # TO-220 lying on its plastic face, metal tab up (towards the lid), legs bent down. Seen from above pin 1 is on the right.
    y0, y1, w, c = 3.2, 19.1, 5.25, -P
    silk = [rect(c - w, y0, c + w, y0 + 9.2), line((c - w, y0 + 9.2), (c - w, y1), (c + w, y1), (c + w, y0 + 9.2)), circle(c, y1 - 2.8, 1.8)]
    silk += [line((x, 1.3), (x, y0)) for x in (0, -P, -2 * P)]
    return dict(pins=[(1, 0, 0), (2, -1, 0), (3, -2, 0)], body=[box(c - w, y0, c + w, y1), box(-2 * P - 0.7, -0.45, 0.7, y0)], silk=silk, height=5.2,
                title="TO-220 lying flat, metal tab up, legs bent down")


def _cer(pitch):
    m = pitch * P / 2
    b = box(m - 2.0, -1.27, m + 2.0, 1.27)
    silk = [line((m - 2.0, -1.27), (m + 2.0, -1.27)), line((m - 2.0, 1.27), (m + 2.0, 1.27))] if pitch == 1 else [rect(*b)]
    return dict(pins=[(1, 0, 0), (2, pitch, 0)], body=[b, box(-0.45, -0.45, pitch * P + 0.45, 0.45)], silk=silk, height=5.7 + (pitch > 1), square1=False,
                title="Ceramic capacitor, radial, legs at %.2f mm" % (pitch * P))


def _tact():
    # 6 x 6 mm switch, legs 6.5 x 4.5 mm nominal, spread to 7.62 x 5.08 mm. Legs on the same 7.62 mm side are joined inside.
    cx, cy = 1.5 * P, 1.0 * P
    return dict(pins=[(1, 0, 2), (2, 3, 2), (3, 0, 0), (4, 3, 0)], body=[box(cx - 3.1, cy - 3.1, cx + 3.1, cy + 3.1)],
                silk=[line((cx - 2.0, cy + 3.1), (cx + 2.0, cy + 3.1)), line((cx - 2.0, cy - 3.1), (cx + 2.0, cy - 3.1)),
                      line((cx - 3.1, cy - 1.2), (cx - 3.1, cy + 1.2)), line((cx + 3.1, cy - 1.2), (cx + 3.1, cy + 1.2)), circle(cx, cy, 1.75)],
                height=4.6, title="Push button 6 x 6 mm")


def _led3():
    # 3 mm LED standing upright, flange 3.8 mm. Pin 1 = cathode = flat side = short leg.
    r, c = 1.95, P / 2
    return dict(pins=[(1, 0, 0), (2, 1, 0)], body=[box(c - r, -r, c + r, r)], silk=[circle(c, 0, r), line((c - 1.55, -1.18), (c - 1.55, 1.18))],
                height=6.0, title="LED 3 mm, upright, square pad = cathode = short leg")


def _pad():
    return dict(pins=[(1, 0, 0)], body=[box(-0.9, -0.9, 0.9, 0.9)], silk=[], height=0.5, square1=False, title="Spare solder pad")


def _pads(n):
    d = 0.9
    return dict(pins=[(i + 1, i, 0) for i in range(n)], body=[box(-d, -d, (n - 1) * P + d, d)], silk=[rect(-1.33, -1.33, (n - 1) * P + 1.33, 1.33)], height=0.5,
                title="%d solder pads in a row, 2.54 mm, for wires" % n)


def wire(length):
    """Straight insulated wire jumper on the component side."""
    return dict(name="Wire_%dx2.54mm" % length, pins=[(1, 0, 0), (2, length, 0)], body=[], silk=[line((1.25, 0), (length * P - 1.25, 0))], height=1.6, square1=False,
                title="Wire jumper, %.2f mm between holes" % (length * P))


_PACK = {
    "R_Axial_P7.62mm": lambda: _res(3),
    "R_Axial_P10.16mm": lambda: _res(4),
    "R_Axial_P12.70mm": lambda: _res(5),
    "R_Wirewound_P12.70mm": lambda: _res_wire(5),
    "R_Small_P5.08mm": lambda: _res8(2),
    "R_Small_P7.62mm": lambda: _res8(3),
    "R_Small_P10.16mm": lambda: _res8(4),
    "R_Small_P12.70mm": lambda: _res8(5),
    "Pad_1x01": _pad,
    "Pads_1x04": lambda: _pads(4),
    "D_DO-41_P7.62mm": lambda: _do41(3),
    "D_DO-41_P10.16mm": lambda: _do41(4),
    "D_DO-41_P12.70mm": lambda: _do41(5),
    "D_DO-35_P5.08mm": lambda: _do35(2),
    "D_DO-35_P7.62mm": lambda: _do35(3),
    "D_DO-15_P10.16mm": lambda: _do15(4),
    "D_DO-15_P12.70mm": lambda: _do15(5),
    "D_DO-15_P15.24mm": lambda: _do15(6),
    "D_DO-15_P17.78mm": lambda: _do15(7),
    "PinHeader_1x02": lambda: _header(2, 1, "Pin header 1 x 2, 2.54 mm, with shunt"),
    "PinHeader_2x02": lambda: _header(2, 2, "Pin header 2 x 2, 2.54 mm, with two shunts"),
    "JST_XH_B4B-XH-A": lambda: _xh_top(4),
    "JST_XH_B5B-XH-A": lambda: _xh_top(5),
    "JST_XH_B6B-XH-A": lambda: _xh_top(6),
    "XIAO_2x07_LowSocket": _xiao,
    "DIP-8_Socket": _dip8,
    "SIP-3_Converter": _sip3,
    "PTC_Flat_P5.08mm": _ptc_flat,
    "CP_Flat_D8.0mm_P5.08mm": _cap8_flat,
    "TO-220_Flat_TabUp": _to220_flat,
    "C_Radial_P2.54mm": lambda: _cer(1),
    "C_Radial_P5.08mm": lambda: _cer(2),
    "SW_Push_6mm": _tact,
    "LED_D3.0mm": _led3,
}


def rot(k, x, y):
    """Rotate by k quarter turns counter-clockwise (y up)."""
    k %= 4
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k]
