"""Involute sector gear and matching rack as plain point lists (mm)."""
import math
import params as p


def _inv(a):
    return math.tan(a) - a


def tooth_flank(n=9, backlash=None):
    """one flank of a gear tooth in polar form [(r, half-angle)], tooth centred on angle 0"""
    bl = p.FIT['backlash'] if backlash is None else backlash
    rb = p.RP * math.cos(math.radians(p.PA))
    ra, rf = p.RP + p.M, p.RP - 1.25 * p.M
    half_p = (math.pi * p.M / 2 - bl / 2) / (2 * p.RP)
    a0 = _inv(math.radians(p.PA))
    r0 = max(rb, rf)
    out = []
    for i in range(n):
        r = r0 + (ra - r0) * i / (n - 1)
        a = math.acos(min(1.0, rb / r))
        out.append((r, half_p + a0 - _inv(a)))
    return rf, out


def sector_teeth():
    """tooth centre angles (deg, from the gear centre, 180 = toward the rack) at mid travel"""
    pitch = 360.0 / p.Z_T
    half = (p.TH_O - p.TH_C) / 2 + 14.0
    k, out = 0.5, []
    while k * pitch <= half + pitch / 2:
        out += [180 - k * pitch, 180 + k * pitch]
        k += 1
    return sorted(out)


def sector_outline(rot=0.0, n=9, backlash=None):
    """closed outline of the toothed sector around (0, 0), link at mid travel, turned by rot (deg, ccw)"""
    rf, fl = tooth_flank(n, backlash)
    cs = sector_teeth()
    pitch = 360.0 / p.Z_T
    pts = [(0.0, 0.0)]
    a0, a1 = cs[0] - pitch / 2, cs[-1] + pitch / 2
    def P(r, a):
        a = math.radians(a + rot)
        pts.append((r * math.cos(a), r * math.sin(a)))
    P(rf, a0)
    for c in cs:
        first = fl[0][1]
        P(rf, c - math.degrees(first))
        for r, h in fl:
            P(r, c - math.degrees(h))
        for r, h in reversed(fl):
            P(r, c + math.degrees(h))
        P(rf, c + math.degrees(first))
    P(rf, a1)
    return pts


def rack_teeth(backlash=None):
    """right-hand rack flank as (x, z) points, z relative to the rack centre (level with the pivot at mid travel)"""
    bl = p.FIT['backlash'] if backlash is None else backlash
    t = math.tan(math.radians(p.PA))
    pitch = math.pi * p.M
    hp = pitch / 4 - bl / 4
    xr, xt = p.RACK_PITCH_X - 1.25 * p.M, p.RACK_PITCH_X + p.M
    n = int(p.RACK_HALF // pitch)
    pts = []
    for k in range(-n, n + 1):
        c = k * pitch
        pts += [(xr, c - hp - 1.25 * p.M * t), (xt, c - hp + p.M * t), (xt, c + hp - p.M * t), (xr, c + hp + 1.25 * p.M * t)]
    return pts
