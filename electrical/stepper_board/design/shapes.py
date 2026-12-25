"""Footprint and schematic symbol shapes for the gripper controller board.

Footprints: millimetres, y up, origin at pin 1, drawn for rotation 0, seen from the component side.
Pins sit on the 2.54 mm hole grid, so a pin is (number, dx, dy) with dx, dy in holes.
Diodes and the LED: pad 1 = cathode (KiCad habit).
Symbols: millimetres, y up (as in a KiCad symbol library), pins on a 2.54 mm grid.
Body sizes come from the makers' drawings; see ../README.md for the part list.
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


def _do41(pitch):
    d = _axial(5.2, 2.7, pitch, True)
    d.update(height=2.8, title="Diode DO-41, %.2f mm pitch, band = cathode = pin 1" % (pitch * P))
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


def _xh4():
    # JST B4B-XH-A: 12.4 x 5.75 mm, pin row 2.35 mm from the slotted wall and 3.4 mm from the plain wall.
    # Pins are 2.50 mm apart; on the 2.54 mm grid the end pins are 0.06 mm off centre, which still fits.
    x0, x1, y0, y1 = 3.81 - 6.2, 3.81 + 6.2, -3.4, 2.35
    silk = [rect(x0, y0, x1, y1), line((x0, 1.6), (-0.75, 1.6), (-0.75, y1)), line((0.75, y1), (0.75, 1.6), (6.87, 1.6), (6.87, y1)),
            line((8.37, y1), (8.37, 1.6), (x1, 1.6))]
    return dict(pins=[(i + 1, i, 0) for i in range(4)], body=[box(x0, y0, x1, y1)], silk=silk, height=9.8,
                title="JST XH 2.5 mm, 4 pins, upright. Two slots face the narrow side of the pin row")


def _xiao():
    # pins 1 to 7 = D0 to D6 on the upper row from right to left, 8 to 14 = D7, D8, D9, D10, 3V3, GND, 5V on the lower row
    pins = [(i + 1, 6 - i, 6) for i in range(7)] + [(i + 8, i, 0) for i in range(7)]
    # module 21.0 x 17.8 mm centred on the pin field, USB shell sticks out about 1.8 mm on the right
    # height: female header 8.5 + plastic of the pin strip 2.5 + XIAO up to the top of its USB shell 4.5 (maker's STEP model)
    cx, cy = 3 * P, 3 * P
    m = (cx - 10.5, cy - 8.9, cx + 10.5, cy + 8.9)
    silk = [rect(-1.33, -1.33, 6 * P + 1.33, 1.33), rect(-1.33, 6 * P - 1.33, 6 * P + 1.33, 6 * P + 1.33),
            line((-1.33, 1.33), (-1.33, 6 * P - 1.33)),
            line((6 * P + 1.33, 1.33), (6 * P + 1.33, 6 * P - 1.33))]
    return dict(pins=pins, body=[box(-1.25, -1.25, 6 * P + 1.25, 1.25), box(-1.25, 6 * P - 1.25, 6 * P + 1.25, 6 * P + 1.25)],
                module=[box(*m), box(cx + 10.5, cy - 4.5, cx + 12.3, cy + 4.5)], silk=silk, height=15.5,
                title="XIAO in two 1 x 7 female headers, USB-C towards the board edge")


def _stepstick():
    # rot 0: EN top left, VMOT top right, seen from above, as printed on the driver boards
    pins = [(i + 1, 0, 7 - i) for i in range(8)] + [(i + 9, 5, 7 - i) for i in range(8)]
    x1, y1 = 5 * P, 7 * P
    silk = [rect(-1.33, -1.33, 1.33, y1 + 1.33), rect(x1 - 1.33, -1.33, x1 + 1.33, y1 + 1.33),
            line((1.33, y1 + 1.33), (x1 - 1.33, y1 + 1.33)), line((1.33, -1.33), (x1 - 1.33, -1.33))]
    return dict(pins=pins, body=[box(-1.25, -1.25, 1.25, y1 + 1.25), box(x1 - 1.25, -1.25, x1 + 1.25, y1 + 1.25)],
                module=[box(-1.27, -1.27, x1 + 1.27, y1 + 1.27)],
                keepout=[box(1.4, 5 * P + 1.4, 2 * P + 1.2, y1 + 1.25)],  # TMC2209 INDEX and DIAG pins hang down here
                silk=silk, height=14.6, title="StepStick driver in two 1 x 8 female headers, rows 12.70 mm apart")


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


def _ptc():
    b = box(P - 6.4, -1.5, P + 6.4, 1.5)
    return dict(pins=[(1, 0, 0), (2, 2, 0)], body=[b], silk=[rect(*b)], height=17.6, square1=False,
                title="PTC fuse, radial disc 12.8 x 3.0 mm, 5.08 mm pitch")


def _cap10():
    r = 5.0
    silk = [circle(P, 0, r + 0.08), line((-1.9, 1.7), (-0.9, 1.7)), line((-1.4, 2.2), (-1.4, 1.2))]
    b = [box(P - 5, -1.9, P + 5, 1.9), box(P - 4.63, -3.54, P + 4.63, 3.54), box(P - 3.54, -4.63, P + 3.54, 4.63), box(P - 1.9, -5, P + 1.9, 5)]
    # filled bar on the minus side
    silk += [("fill", [(P + 3.55, -3.2), (P + 4.0, -2.6), (P + 4.0, 2.6), (P + 3.55, 3.2)])]
    return dict(pins=[(1, 0, 0), (2, 2, 0)], body=b, silk=silk, height=17.6,
                title="Electrolytic, radial, 10 mm diameter, 5.08 mm pitch, pin 1 = plus")


def _cer(pitch):
    m = pitch * P / 2
    b = box(m - 2.0, -1.27, m + 2.0, 1.27)
    silk = [line((m - 2.0, -1.27), (m + 2.0, -1.27)), line((m - 2.0, 1.27), (m + 2.0, 1.27))] if pitch == 1 else [rect(*b)]
    return dict(pins=[(1, 0, 0), (2, pitch, 0)], body=[b, box(-0.45, -0.45, pitch * P + 0.45, 0.45)], silk=silk, height=5.7 + (pitch > 1), square1=False,
                title="Ceramic capacitor, radial, legs at %.2f mm" % (pitch * P))


def _tact():
    # 6 x 6 mm switch, legs 6.5 x 4.5 mm nominal, spread to 7.62 x 5.08 mm. Legs on the same 7.62 mm side are joined inside.
    cx, cy = 1.5 * P, 1.0 * P
    return dict(pins=[(1, 0, 0), (2, 3, 0), (3, 0, 2), (4, 3, 2)], body=[box(cx - 3.1, cy - 3.1, cx + 3.1, cy + 3.1)],
                silk=[line((cx - 2.0, cy + 3.1), (cx + 2.0, cy + 3.1)), line((cx - 2.0, cy - 3.1), (cx + 2.0, cy - 3.1)),
                      line((cx - 3.1, cy - 1.2), (cx - 3.1, cy + 1.2)), line((cx + 3.1, cy - 1.2), (cx + 3.1, cy + 1.2)), circle(cx, cy, 1.75)],
                height=4.6, title="Push button 6 x 6 mm")


def _led3h(flip=False):
    # 3 mm LED lying flat, dome to +x. Pins one above the other (pin 1 = cathode at the origin, pin 2 = anode above).
    cy = P / 2
    silk = [rect(1.45, cy - 1.55, 2.25, cy + 1.55), line((2.25, cy - 1.45), (5.0, cy - 1.45)), line((2.25, cy + 1.45), (5.0, cy + 1.45)),
            ("arc", (5.0, cy), 1.45, -90, 90)]
    return dict(pins=[(1, 0, 1), (2, 0, 0)] if flip else [(1, 0, 0), (2, 0, 1)], body=[box(-0.4, cy - 1.7, 6.6, cy + 1.7)], silk=silk, height=3.6,
                title="LED 3 mm, legs bent 90 degrees, facing the board edge, square pad = cathode")


def wire(length):
    """Straight insulated wire jumper on the component side."""
    return dict(name="Wire_%dx2.54mm" % length, pins=[(1, 0, 0), (2, length, 0)], body=[], silk=[line((1.25, 0), (length * P - 1.25, 0))], height=1.6, square1=False,
                title="Wire jumper, %.2f mm between holes" % (length * P))


_PACK = {
    "R_Axial_P7.62mm": lambda: _res(3),
    "R_Axial_P10.16mm": lambda: _res(4),
    "R_Axial_P12.70mm": lambda: _res(5),
    "R_Axial_P15.24mm": lambda: _res(6),
    "R_Axial_P17.78mm": lambda: _res(7),
    "D_DO-41_P7.62mm": lambda: _do41(3),
    "D_DO-41_P10.16mm": lambda: _do41(4),
    "D_DO-41_P12.70mm": lambda: _do41(5),
    "D_DO-41_P15.24mm": lambda: _do41(6),
    "D_DO-41_P17.78mm": lambda: _do41(7),
    "D_DO-15_P10.16mm": lambda: _do15(4),
    "D_DO-15_P12.70mm": lambda: _do15(5),
    "D_DO-15_P15.24mm": lambda: _do15(6),
    "D_DO-15_P17.78mm": lambda: _do15(7),
    "PinHeader_1x02": lambda: _header(2, 1, "Pin header 1 x 2, 2.54 mm, with shunt"),
    "PinHeader_1x03": lambda: _header(3, 1, "Pin header 1 x 3, 2.54 mm, with shunt"),
    "PinHeader_2x02": lambda: _header(2, 2, "Pin header 2 x 2, 2.54 mm, with two shunts"),
    "JST_XH_B4B-XH-A": _xh4,
    "XIAO_2x07_Socket": _xiao,
    "StepStick_2x08_Socket": _stepstick,
    "DIP-8_Socket": _dip8,
    "SIP-3_Converter": _sip3,
    "PTC_Radial_P5.08mm": _ptc,
    "CP_Radial_D10.0mm_P5.08mm": _cap10,
    "C_Radial_P2.54mm": lambda: _cer(1),
    "C_Radial_P5.08mm": lambda: _cer(2),
    "SW_Push_6mm": _tact,
    "LED_D3.0mm_Horizontal": _led3h,
    "LED_D3.0mm_Horizontal_Rev": lambda: _led3h(True),
}


def rot(k, x, y):
    """Rotate by k quarter turns counter-clockwise (y up)."""
    k %= 4
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k]
