"""Builds the four parts as 3D solids from finger_geometry.json alone and checks that they are sound and fit.
This is also the recipe for the CAD model: every part is an outline pushed out along y plus a few cuts.

  python check_solid.py      -> results/solid_check.csv"""
import json
import os
import pandas as pd
from build123d import Axis, Box, Cylinder, Face, Pos, Solid, Vector, Wire, Align

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, 'finger_geometry.json'), encoding='utf-8'))
ROWS = []


def prism(outline, y, holes=()):
    """outline (x, z) pushed out from y[0] to y[1]"""
    w = [Wire.make_polygon([(x, y[0], z) for x, z in o[:-1]], close=True) for o in (outline, *holes)]
    return Solid.extrude(Face(w[0], w[1:]), Vector(0, y[1] - y[0], 0))


def column(outline_xy, z):
    """outline (x, y) pushed up from z[0] to z[1]"""
    w = Wire.make_polygon([(x, y, z[0]) for x, y in outline_xy], close=True)
    return Solid.extrude(Face(w), Vector(0, 0, z[1] - z[0]))


def block(x, y, z):
    return Pos((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2) * Box(x[1] - x[0], y[1] - y[0], z[1] - z[0])


def bore(h, z=None):
    z = z or h['z']
    return Pos(h['x'], h['y'], z[0]) * Cylinder(h['d'] / 2, z[1] - z[0], align=(Align.CENTER, Align.CENTER, Align.MIN))


def note(what, value, unit, low=None, high=None):
    ok = '' if low is None and high is None else 'pass' if (low is None or value >= low) and (high is None or value <= high) else 'FAIL'
    ROWS.append(dict(check=what, value=round(float(value), 3), unit=unit, low=low, high=high, result=ok))
    print(f'{what:62s} {value:10.3f} {unit:4s} {ok}')


def parts():
    f = G['soft_finger']
    b = f['screw_head_hole']
    soft = prism(f['outline'], f['y'], f['holes']) - bore(b, [b['z'][0] - 0.01, b['z'][1] + 0.01])
    s = G['hard_shell']
    k, n = s['sensor_pocket'], s['wire_notch']
    shell = prism(s['outline'], s['y']) - bore(s['screw_hole']) - prism(k['outline'], k['y']) - block([n['x'][0] - 0.5, n['x'][1]], n['y'], n['z'])
    h = G['hard_finger']
    hard = prism(h['outline'], h['y']) - bore(h['screw_hole']) - bore(h['head_and_key_hole'], [h['head_and_key_hole']['z'][0], 70])
    d = h['pad_slot']
    hard -= column([[2.9, d['outline_xy'][0][1]]] + d['outline_xy'] + [[2.9, d['outline_xy'][3][1]]], [d['z'][0] - 0.1, d['z'][1]])
    p = G['pad']
    pad = block(p['plate']['x'], p['y'], p['plate']['z']) + column(p['rib']['outline_xy'], p['rib']['z'])
    return dict(soft=soft, shell=shell, hard=hard, pad=pad)


def main():
    p = parts()
    rho = dict(soft=1.01, shell=1.31, hard=1.31, pad=1.22)
    for k, s in p.items():
        note(f'{k}: one closed solid (1 = yes)', float(s.is_valid and len(s.solids()) == 1), '', 1)
        note(f'{k}: volume', s.volume / 1000, 'cm3')
        note(f'{k}: mass when printed solid', s.volume / 1000 * rho[k], 'g')
        bb = s.bounding_box()
        note(f'{k}: smallest x', bb.min.X, 'mm', -1e-3)
        note(f'{k}: largest x', bb.max.X, 'mm', None, G['interface']['foot_length_x'] + 1e-3)
        note(f'{k}: size along y', bb.size.Y, 'mm', None, 27.001)
    i = G['interface']
    x, z = i['screw_x'], i['hard_height_under_washer']
    screw = Pos(x, 0, z - 15) * Cylinder(2.5, 16, align=(Align.CENTER, Align.CENTER, Align.MIN)) \
        + Pos(x, 0, z) * Cylinder(5.0, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) \
        + Pos(x, 0, z + 1) * Cylinder(4.25, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    short = Pos(x, 0, z + 3.5) * Cylinder(2.31, 29, align=(Align.CENTER, Align.CENTER, Align.MIN))      # round over the hex corners
    arm = Pos(x, 0, z + 3.5 + 27) * Box(4.62, 74, 4, align=(Align.CENTER, Align.MIN, Align.CENTER))
    key = short + arm
    knuckle = block([0.6, 38], [-19.5, 19.5], [-10, 0]) - block([26.9, 33.1], [-20, 20], [-2.2, 1]) - Pos(x, 0, -11) * Cylinder(3.2, 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
    clash = lambda a, b: (a & b).volume if (a & b) is not None else 0.0
    lip_z = G['hard_shell']['build']['lip']['z'][0]
    squeeze = G['soft_finger']['build']['foot']['toe_squeeze']
    note('toe squeezed by the lip when the screw is tight (wanted)', clash(p['soft'], p['shell']), 'mm3', 1, 30)
    p['soft'] = p['soft'] - block([-1, 40], [-20, 20], [lip_z, lip_z + squeeze])        # leave this wanted overlap out below
    for a, b, na, nb in ((p['soft'], p['shell'], 'soft finger', 'shell'), (p['soft'], screw, 'soft finger', 'screw and washer'),
                         (p['shell'], screw, 'shell', 'screw and washer'), (p['soft'], key, 'soft finger', 'bent hex key, straight ahead'),
                         (p['shell'], knuckle, 'shell', 'knuckle with its key slot'), (p['hard'], screw, 'hard finger', 'screw and washer'),
                         (p['hard'], knuckle, 'hard finger', 'knuckle with its key slot'), (p['hard'], p['pad'], 'hard finger', 'pad')):
        note(f'overlap of {na} and {nb}', clash(a, b), 'mm3', None, 0.5)
    key2 = Pos(x, 0, z + 3.5) * Cylinder(2.31, 90, align=(Align.CENTER, Align.CENTER, Align.MIN))
    note('overlap of hard finger and a straight key from above', clash(p['hard'], key2), 'mm3', None, 0.5)
    for k in ('soft', 'hard', 'pad'):
        other = p[k].rotate(Axis.Z, 180)
        note(f'{k}: overlap of the left and right part at position 0', clash(p[k], other), 'mm3', None, 0.5)
        if k != 'hard':
            note(f'{k}: gap between left and right part at position 0', p[k].distance_to(other), 'mm', None, 1e-3)
    note('soft finger and knuckle: overlap', clash(p['soft'], knuckle), 'mm3', None, 0.5)
    for y in (10, 30, 50):
        note(f'pad on its way up the slot, {y} mm to go: overlap', clash(p['pad'].moved(Pos(0, 0, -y)), p['hard']), 'mm3', None, 0.5)
    side = p['soft'].moved(Pos(0, 27.2, 0))
    note('soft finger slides on sideways: free of the shell next to it', clash(side, p['shell']), 'mm3', None, 0.5)
    for y in (6.75, 13.5, 20.25):
        note(f'soft finger half way on, {y:g} mm to the side: overlap', clash(p['soft'].moved(Pos(0, y, 0)), p['shell']), 'mm3', None, 0.5)
    pd.DataFrame(ROWS).to_csv(os.path.join(HERE, 'results', 'solid_check.csv'), index=False)
    print(sum(r['result'] == 'FAIL' for r in ROWS), 'failed')


if __name__ == '__main__':
    main()
