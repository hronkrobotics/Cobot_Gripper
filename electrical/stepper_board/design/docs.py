"""Text outputs: wiring table, tables inside README.md, and the JLCPCB order sheet."""
import csv
import math
import os
import re

import board as B
import geom

TINNED = "bare tinned wire 22 AWG under solder"
BARE = "bare wire 26 AWG or solder bridge"
COVERED = "insulated wire, solder only its ends and the pins, 24 V in the next hole"
INSUL = "insulated solid wire 22 AWG"


def _at(h):
    """parts whose pin sits in a hole"""
    return " ".join("%s.%s" % (r, p) for r, p, q, _, _ in geom.all_pads() if q == h)


def wiring_table(path):
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "side", "from hole", "to hole", "net", "wire type", "length mm", "part pin at from", "part pin at to", "holes passed on the way (solder the pins in brackets too)"])
        n = 0
        for ref, net, a, b in geom.wires():
            n += 1
            w.writerow([n, "component side (%s)" % ref, a, b, net, INSUL, "%.1f" % math.dist(geom.hole_xy(a), geom.hole_xy(b)), ref, ref, ""])
        for net in B.NETS:
            for path_ in B.TRACKS.get(net, []):
                hs = path_.split()
                for a, b in zip(hs, hs[1:]):
                    n += 1
                    mid = geom.run_holes(a, b)[1:-1]
                    w.writerow([n, "solder side", a, b, net, TINNED if geom.width(net) > 1 else COVERED if geom.beside_24v(net, a, b) else BARE, "%.1f" % math.dist(geom.hole_xy(a), geom.hole_xy(b)), _at(a), _at(b), " ".join(h + ("(%s)" % _at(h) if _at(h) else "") for h in mid)])


def _refs(rs):
    return ", ".join(sorted(rs, key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r)))))


def parts_table():
    rows = {}
    for ref, p in B.PARTS.items():
        rows.setdefault((p["mpn"], p["name"]), []).append(ref)
    out = ["| Ref | Part | Maker part (DigiKey link) | Qty | USD each | Other source |", "|---|---|---|---|---|---|"]
    total = 0.0
    for (mpn, name), refs in rows.items():
        p = B.PARTS[refs[0]]
        if p.get("qty", 1) == 0:
            continue  # cut from the pin strip in EXTRA
        q = p.get("qty", 1) * len(refs)
        total += q * p["usd"]
        out.append("| %s | %s | [%s %s](%s) | %d | %.2f | %s |" % (_refs(refs), re.sub(r"(\d) C\b", "\\1 °C", name), p["maker"], mpn, p["dk"], q, p["usd"], _link(p["alt"])))
    for name, q, mpn, dk, usd, alt in B.EXTRA:
        total += q * usd
        out.append("| | %s | [%s](%s) | %d | %.2f | %s |" % (name, mpn, dk, q, usd, _link(alt)))
    out.append("| | **Total for one board without the bare board** | | | **%.2f** | |" % total)
    return "\n".join(out), total


def _link(s):
    return re.sub(r"(https://\S+)", lambda m: "[link](%s)" % m.group(1), s)


def connector_table():
    color = {"24V_IN": "5, gray wire", "GND": "8, **red** wire", "A_BUS": "1, white wire", "B_BUS": "2, brown wire"}
    job = {"M1B": "coil 1", "M1A": "coil 1", "M2A": "coil 2", "M2B": "coil 2"}
    out = ["| Connector | Pin | Print | Hole | Net | Goes to |", "|---|---|---|---|---|---|"]
    text = {(r, p): t for r, p, t in B.PIN_TEXTS}
    for ref, what in (("J1", "robot cable"), ("J2", "motor"), ("J3", "encoder")):
        for n, (h, net) in geom.pins(ref).items():
            to = "robot cable, M8 pin %s" % color[net] if ref == "J1" else "motor %s" % job[net] if ref == "J2" else "encoder board %s" % {"3V3": "VCC (3.3 V)", "GND": "GND and DIR", "SDA": "SDA", "SCL": "SCL"}[net]
            out.append("| %s | %d%s | %s | %s | %s | %s |" % ("%s, %s" % (ref, what) if n == 1 else "", n, " (square pad)" if n == 1 else "", text[(ref, n)], h, net, to))
    return "\n".join(out)


def wires_table():
    out = ["| Wire | From | To | Net | Length |", "|---|---|---|---|---|"]
    for ref, net, a, b in geom.wires():
        out.append("| %s | %s | %s | %s | %.0f mm |" % (ref, a, b, net, math.dist(geom.hole_xy(a), geom.hole_xy(b))))
    return "\n".join(out)


def _looks(ref, turn=0):
    """Which board edge the +y side of a footprint looks at, in hole names"""
    return ("row 18", "column A", "row 1", "column X")[(B.PARTS[ref].get("rot", 0) + turn) % 4]


def _hole(ref, pin):
    return geom.pins(ref)[pin][0]


def _pair(ref, a, b):
    """'1-2 (J11-K11)'"""
    return "%d-%d (%s-%s)" % (a, b, _hole(ref, a), _hole(ref, b))


def driver_table():
    off, on = "**removed**", "fitted (%s-%s)" % (_hole("JP4", 1), _hole("JP4", 2))
    rows = [("DRV8825", _pair("JP3", 1, 2), on, "32"), ("A4988", _pair("JP3", 1, 2), on, "16"), ("TMC2209 (BTT V1.3)", _pair("JP3", 2, 3), off, "16, UART address 3")]
    return "\n".join(["| Driver in U2 | JP3 | JP4 | Steps per full step at power-up |", "|---|---|---|---|"] + ["| %s | %s | %s | %s |" % r for r in rows])


def bus_table():
    rows = [("JP1", "%s and %s" % (_pair("JP1", 1, 2), _pair("JP1", 3, 4)), "normal, A to A and B to B"),
            ("JP1", "%s and %s" % (_pair("JP1", 1, 3), _pair("JP1", 2, 4)), "A and B swapped, for a port that has them the other way around"),
            ("JP2", "off", "normal, short cable to the robot"),
            ("JP2", "on (%s-%s)" % (_hole("JP2", 1), _hole("JP2", 2)), "adds 120 ohm. Only when the gripper is the last device on a long bus")]
    return "\n".join(["| Jumper | Setting | When |", "|---|---|---|"] + ["| %s | %s | %s |" % r for r in rows])


def places_table():
    out = ["| Ref | Value | First pin in hole | Other pins | Mind |", "|---|---|---|---|---|"]
    mind = {"D1": "band at the first hole", "D2": "band at the first hole, lies under the driver", "D3": "band at the first hole", "C1": "plus (long leg) at the first hole", "LED1": "short leg at the first hole, bend the legs so that it looks out of the board",
            "U4": "notch at the first pin", "U3": "marked face looks to %s, pin 1 = input" % _looks("U3", 2), "U1": "sockets for the XIAO, USB to the right. D0 is %s, 5V is %s" % (_hole("U1", 1), _hole("U1", 14)),
            "U2": "sockets for the driver. EN is %s, VM is %s" % (_hole("U2", 1), _hole("U2", 9)),
            "JP3": "pin 1 at the first hole", "JP1": "pins 1 to 4 in this order"}
    mind.update({j: "slots look to %s" % _looks(j) for j in ("J1", "J2", "J3")})
    for ref, p in B.PARTS.items():
        ps = geom.pins(ref)
        hs = [h for h, _ in ps.values()]
        rest = hs[1:]
        if len(rest) > 7:
            rest = [hs[6 if ref == "U1" else 7], hs[7 if ref == "U1" else 8], hs[-1]]
            txt = "row to %s, second row %s to %s" % tuple(rest)
        else:
            txt = " ".join(rest)
        out.append("| %s | %s | %s | %s | %s |" % (ref, p["value"], hs[0], txt, mind.get(ref, "")))
    return "\n".join(out)


def fill(path, blocks):
    """Replace the text between <!-- name --> and <!-- /name --> in README.md"""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf8") as f:
        t = f.read()
    for name, body in blocks.items():
        t, n = re.subn(r"<!-- %s -->.*?<!-- /%s -->" % (name, name), lambda m: "<!-- %s -->\n%s\n<!-- /%s -->" % (name, body, name), t, flags=re.S)
        if n != 1:
            raise SystemExit("README.md has no block " + name)
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(t)


ORDER = """# How to order this board at JLCPCB

Designed, not built. Prices are in USD and were read on 2026-12-25 without signing in. They can change, and tax and duty are not shown.

## Steps

1. Open https://cart.jlcpcb.com/quote and add the file `{zip}` from this folder.
2. Check that the page reads **70 x 50 mm** and **2 layers**, and that the preview looks like `../docs/board_top.png`.
3. Set these options. Leave all the others as they are.

| Option | Pick | Why |
|---|---|---|
| Base material | FR-4 | |
| Layers | **2** | same price as 1 layer, and the holes are plated, so joints hold much better |
| Dimensions | 70 x 50 mm | |
| PCB quantity | 5 | the smallest order |
| Different design | 1 | |
| Delivery format | Single PCB | |
| PCB thickness | 1.6 mm | |
| PCB color | Green | cheapest and fastest |
| Silkscreen | White | |
| Surface finish | **HASL (with lead)** | the form may start on another finish, so set it by hand. Lead-free HASL costs about 1.20 more |
| Outer copper weight | 1 oz | |
| Via covering | Tented | there are no vias |
| Remove order number | leave the default | |
| PCB Assembly | **off** | all parts are soldered by hand. Assembly would add about 46 USD |

## Cost for 5 boards

| Item | USD |
|---|---|
| 5 boards, 2 layers, 70 x 50 mm, leaded HASL | 2.00 (list price 4.00) |
| Shipping to Canada, Global Standard Direct Line, 8 to 12 business days | 1.50 (offer, list price 6.69) |
| **Total** | **about 3.50** before tax |

Express shipping was about 25 USD.

{jumpers}

## Files

| File | What it is |
|---|---|
| `{zip}` | upload this: 7 Gerber files and 2 drill files |
| `gerbers/` | the same files, unpacked |
| `{bom}` | part list in JLCPCB format, only needed for assembly |
| `{cpl}` | part positions in JLCPCB format, only needed for assembly |

The copper is on the bottom side only. The top side has pads and print. `python ../design/check.py` reads these files back and checks them.
"""


def order(path):
    n = len(B.JUMPERS)
    j = ("## The %d wires\n\nThe board has one copper layer, so %d short wires (W1 to W%d) go on the component side, the same as on the perfboard. "
         "If you order the 2-layer board you can have these wires printed as copper for no extra money: set `PRINT_JUMPERS = True` in `../design/board.py`, run `python make.py` and `python check.py`, and upload the new zip. "
         "Then there are no wires to solder." % (n, n, n)) if not B.PRINT_JUMPERS else "## Wires\n\nThe %d wires of the perfboard are printed as copper on the top layer here. There are no wires to solder." % n
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(ORDER.format(zip=B.PROJECT + "_gerbers.zip", bom=B.PROJECT + "_bom.csv", cpl=B.PROJECT + "_positions.csv", jumpers=j))


def blocks():
    """The tables inside README.md, written by make.py"""
    return {"parts": parts_table()[0], "drivers": driver_table(), "bus": bus_table(), "connectors": connector_table(), "wires": wires_table(), "places": places_table()}


def write_all(root):
    wiring_table(os.path.join(root, "docs", "wiring_table.csv"))
    order(os.path.join(root, "jlcpcb", "ORDER.md"))
    fill(os.path.join(root, "README.md"), blocks())
