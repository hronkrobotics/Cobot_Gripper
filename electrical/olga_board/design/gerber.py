"""Gerber (RS-274X with X2 attributes), Excellon, BOM and position file writers. Board frame, y up, millimetres."""
import csv
import os
import zipfile

import board as B
import geom
from sexpr import text_strokes

L, H = B.BOARD


class Gerber:
    def __init__(self, func, polarity="Positive"):
        self.head = ["%TF.GenerationSoftware,olga,make.py,1*%", "%TF.CreationDate," + B.DATE + "T00:00:00+00:00*%", "%TF.ProjectId," + B.PROJECT + ",,rev" + B.REV + "*%",
                     "%TF.SameCoordinates,Original*%", "%TF.FileFunction," + func + "*%", "%TF.FilePolarity," + polarity + "*%", "%FSLAX46Y46*%", "%MOMM*%", "%LPD*%", "G01*"]
        self.ap, self.defs, self.body, self.cur = {}, [], [], None

    def aperture(self, kind, size, func):
        key = (kind, size, func)
        if key not in self.ap:
            d = 10 + len(self.ap)
            self.ap[key] = d
            self.defs += ["%TA.AperFunction," + func + "*%", "%ADD" + "%d%s," % (d, kind) + ("%.6f" % size if kind == "C" else "%.6fX%.6f" % (size, size)) + "*%", "%TD*%"]
        d = self.ap[key]
        if d != self.cur:
            self.body.append("D%d*" % d)
            self.cur = d

    @staticmethod
    def xy(x, y):
        return "X%dY%d" % (round(x * 1e6), round(y * 1e6))

    def flash(self, x, y):
        self.body.append(self.xy(x, y) + "D03*")

    def line(self, pts):
        self.body.append(self.xy(*pts[0]) + "D02*")
        for p in pts[1:]:
            self.body.append(self.xy(*p) + "D01*")

    def region(self, pts):
        self.body += ["G36*", self.xy(*pts[0]) + "D02*"] + [self.xy(*p) + "D01*" for p in list(pts[1:]) + ([pts[0]] if pts[0] != pts[-1] else [])] + ["G37*"]

    def save(self, path):
        with open(path, "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(self.head + self.defs + self.body + ["M02*"]) + "\n")


def _pads(g, extra=0.0, func="ComponentPad"):
    for _, _, h, _, sq in geom.all_pads():
        x, y = geom.hole_xy(h)
        g.aperture("R" if sq else "C", B.PAD + 2 * extra, func)
        g.flash(x, y)


def copper(path, bottom):
    g = Gerber("Copper,L2,Bot" if bottom else "Copper,L1,Top")
    _pads(g)
    runs = geom.segments() if bottom else [(n, a, b) for _, n, a, b in geom.wires()] if B.PRINT_JUMPERS else []
    for net, a, b in runs:
        g.aperture("C", geom.width(net), "Conductor")
        g.line([geom.hole_xy(a), geom.hole_xy(b)])
    g.save(path)


def mask(path, bottom):
    g = Gerber("Soldermask," + ("Bot" if bottom else "Top"), "Negative")
    _pads(g, B.MASK, "Material")
    for x, y in B.HOLES:
        g.aperture("C", B.HOLE_D + 2 * B.MASK, "Material")
        g.flash(x, y)
    g.save(path)


def silk(path, bottom):
    g = Gerber("Legend," + ("Bot" if bottom else "Top"))
    if not bottom:
        for ref in geom.refs():
            for p in geom.silk_trimmed(ref):
                if p[0] == "fill":
                    g.region(p[1])
                    continue
                g.aperture("C", geom.SILK_W, "Material")
                if p[0] == "circle":
                    g.line(geom.arc_points(p[1], p[2], 0, 360, 72))
                else:
                    g.line(p[1])
    g.aperture("C", geom.SILK_W, "Material")
    for t in geom.labels():
        if (t["side"] == "B") == bottom:
            for st in text_strokes(t["text"], t["x"], t["y"], t["size"], t["rot"] if not bottom else -t["rot"], mirror=bottom, wide=t.get("wide", 1.0)):
                g.line(st)
    g.save(path)


def outline(path):
    g = Gerber("Profile,NP")
    g.aperture("C", 0.1, "Profile")
    g.line([(0, 0), (L, 0), (L, H), (0, H), (0, 0)])
    g.save(path)


def drill(path, plated):
    pts = sorted(set(geom.hole_xy(h) for _, _, h, _, _ in geom.all_pads())) if plated else list(B.HOLES)
    dia = B.DRILL if plated else B.HOLE_D
    k = ("Plated", "PTH") if plated else ("NonPlated", "NPTH")
    out = ["M48", "; DRILL file, metric, absolute, decimal", "; #@! TF.FileFunction,%s,1,2,%s" % k, "FMAT,2", "METRIC", "; #@! TA.AperFunction,%s,%s,ComponentDrill" % k, "T1C%.3f" % dia, "%", "G90", "G05", "T1"]
    out += ["X%.3fY%.3f" % p for p in pts] + ["M30"]
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(out) + "\n")


def write_all(folder, project):
    g = os.path.join(folder, "gerbers")
    os.makedirs(g, exist_ok=True)
    for f in os.listdir(g):
        os.remove(os.path.join(g, f))
    p = lambda s: os.path.join(g, project + "-" + s)
    copper(p("F_Cu.gtl"), False)
    copper(p("B_Cu.gbl"), True)
    mask(p("F_Mask.gts"), False)
    mask(p("B_Mask.gbs"), True)
    silk(p("F_Silkscreen.gto"), False)
    silk(p("B_Silkscreen.gbo"), True)
    outline(p("Edge_Cuts.gm1"))
    drill(p("PTH.drl"), True)
    drill(p("NPTH.drl"), False)
    z = os.path.join(folder, project + "_gerbers.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for n in sorted(os.listdir(g)):
            i = zipfile.ZipInfo(n, (2026, 12, 25, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED
            with open(os.path.join(g, n), "rb") as src:
                f.writestr(i, src.read())
    bom(os.path.join(folder, project + "_bom.csv"))
    cpl(os.path.join(folder, project + "_positions.csv"))


def bom(path):
    rows = {}
    for ref, p in B.PARTS.items():
        if p.get("bom") is False:
            continue
        key = (p["value"], p["package"], p.get("lcsc", ""))
        rows.setdefault(key, []).append(ref)
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (v, fp, lcsc), refs in rows.items():
            w.writerow([v, ",".join(refs), fp, lcsc])


def cpl(path):
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref, p in B.PARTS.items():
            if p.get("bom") is False:
                continue
            xs = [geom.hole_xy(h) for h, _ in geom.pins(ref).values()]
            x = (min(a for a, _ in xs) + max(a for a, _ in xs)) / 2
            y = (min(b for _, b in xs) + max(b for _, b in xs)) / 2
            w.writerow([ref, "%.3fmm" % x, "%.3fmm" % y, "Top", 90 * p.get("rot", 0)])
