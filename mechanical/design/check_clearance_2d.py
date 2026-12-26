"""Sweeps the linkage through its stroke in the XZ plane and reports the smallest gaps.
Run: python check_clearance_2d.py   (needs numpy and shapely)"""
import math
import numpy as np
import params as p
import gears
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union


def circ(c, r):
    return Point(c).buffer(r, 64)


def link(a, b):
    return unary_union([LineString([a, b]).buffer(p.BEAM), circ(a, p.EYE), circ(b, p.EYE)])


def sector(th):
    pts = gears.sector_outline(rot=-(th - p.TH_M), n=14)
    return Polygon([(x + p.AI, z + p.ZP) for x, z in pts]).buffer(0)


def rack(th):
    zc = p.ZP + p.rack_z(th) - p.TRAVEL / 2
    pts = [(x, z + zc) for x, z in gears.rack_teeth()]
    lo, hi = p.RACK_BOT_LO + p.rack_z(th), p.RACK_TOP_LO + p.rack_z(th)
    head = hi - 9.0
    xr = p.RACK_PITCH_X - 1.25 * p.M
    return Polygon([(0, lo), (xr, lo)] + pts + [(xr, head - 1.5), (18, head), (18, hi), (0, hi)]).buffer(0)


def knuckle(th):
    A, B, C, D = p.pins(th)
    x0 = C[0] - p.T_PAD
    top = C[1] + p.WEB_TOP
    cheek = unary_union([circ(C, 9), circ(D, 9), Polygon([(x0 + 0.6, top), (x0 + 38, top), (D[0] + 9, D[1] + 2), (D[0], D[1] - 9), (C[0], C[1] - 9), (x0 + 6, C[1] + 2), (x0 + 0.6, C[1] + 9)])])
    web = Polygon([(x0 + 0.6, C[1] + 7.5), (x0 + 0.6, top), (x0 + 38, top), (D[0] + 9, D[1] + 9), (D[0] + 9, D[1] + 5)]).difference(circ(C, p.EYE + 0.8)).difference(circ(D, p.EYE + 0.8))
    return cheek, web


CAP = [(17, p.Z_BRG0), (17, p.Z_COL_BOLT), (15.6, 165), (15.1, p.Z_PAD_TOP)]
PALM = [(15.0, p.Z_PAD_TOP), (13.6, 170.5), (10.8, p.Z_PALM)]
sym = lambda q: Polygon(q + [(-x, z) for x, z in reversed(q)])
fixed13 = {   # things inside the link width |y| < 13
    'release wheel': box(-p.WHEEL_D / 2, p.Z_WHEEL0, p.WHEEL_D / 2, p.Z_WHEEL1),
    'bearing retainer': box(-17, p.Z_RET0, 17, p.Z_BRG0),
    'bearing cap': sym(CAP),
    'palm cover': sym(PALM),
    'motor plate': box(-40.75, p.Z_MOTOR_FACE, 40.75, p.Z_MPLATE_TOP),
}


def pillar(th):
    z = p.RACK_TOP_LO + p.rack_z(th)
    return box(p.PILLAR_X[0], z, p.PILLAR_X[1], z + p.PILLAR_H)


res = {}


def upd(k, d, th):
    if k not in res or d < res[k][0]:
        res[k] = (round(d, 2), round(th, 1))


for th in np.linspace(p.TH_C, p.TH_O, 61):
    A, B, C, D = p.pins(th)
    dl, fl, se, rk = link(A, C), link(B, D), sector(th), rack(th)
    drv = unary_union([dl, se])
    upd('driver to follower', dl.distance(fl), th)
    upd('sector to follower', se.distance(fl), th)
    upd('MESH overlap area (want 0)', -se.intersection(rk).area, th)
    upd('sector to rack gap', se.distance(rk), th)
    upd('driver body to rack', dl.distance(rk), th)
    upd('driver to rack pillar', drv.distance(pillar(th)), th)
    upd('pillar to wheel', pillar(th).distance(fixed13['release wheel']), th)
    upd('pillar to retainer (stop margin)', p.Z_RET0 - pillar(th).bounds[3], th)
    upd('rack head to wheel', p.Z_WHEEL0 - rk.bounds[3], th)
    for k, v in fixed13.items():
        upd('driver to ' + k, drv.distance(v), th)
        upd('follower to ' + k, fl.distance(v), th)
    ck, web = knuckle(th)
    upd('knuckle web to links', web.distance(unary_union([dl, fl])), th)
    upd('knuckle cheek to palm cover', ck.distance(fixed13['palm cover']), th)
    upd('knuckle cheek to column pads', ck.distance(Polygon([(0, 140), (20.5, 140), (20.5, 161), (15.2, p.Z_PAD_TOP), (0, p.Z_PAD_TOP)])), th)
    upd('knuckle to centre plane', ck.bounds[0], th)
    upd('sector lowest point z', se.bounds[1] - p.Z_MPLATE_TOP, th)
if __name__ == '__main__':
    for k, (d, th) in sorted(res.items(), key=lambda t: t[1][0]):
        print(f'{k:34s} {d:7.2f} mm   at link angle {th:6.1f}')
