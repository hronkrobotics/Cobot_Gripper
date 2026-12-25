"""Writes the final geometry: finger_geometry.json, clearance checks (results/clearance.csv) and dimensioned drawings.

  python make_geometry.py"""
import json
import math
import os
import numpy as np
import pandas as pd
from shapely.affinity import scale as mirror
from shapely.geometry import box
import doe_hard as H
import parts as P
from finger import Soft

HERE = os.path.dirname(os.path.abspath(__file__))
# chosen with doe_soft.py zoom, robust and sizes. Walls are whole lines of a 0.4 mm nozzle, 0.42 mm each.
# n = 0: no ribs. tr, ang and z1 only matter when doe_soft.py sweep adds ribs to it
SOFT = dict(tf=2.52, tb=3.36, tr=1.68, n=0, ang=20.0, wb=26.9, wt=8.0, L=75.0, hs=55.0, scoop=3.0, hook=0.0,
            zk=44.0, zc=44.0, ht=4.0, z0=13.0, z1=44.0, rf=1.0)


def ring(g):
    return [[round(float(x), 3), round(float(z), 3)] for x, z in g.coords]


def area_outline(p):
    p = p.simplify(0.002)                                   # drops double points and points on straight lines
    return dict(outline=ring(p.exterior), holes=[ring(r) for r in p.interiors])


def r3(v):
    return round(float(v), 3)


def build():
    s = Soft(**SOFT)
    soft, (shell, pocket) = P.soft_part(s), P.shell_part(s)
    hp = H.PICK
    hard, pad = H.outline(**hp), H.pad_outline()
    y0, y1 = -P.W / 2, P.W / 2
    t = P.TONGUE
    face = [dict(line=[[0, 0], [0, s.zc]]),
            dict(arc=dict(start=[0, s.zc], through=[s.scoop, r3((s.zc + s.ze) / 2)], end=[0, s.ze], centre=[r3(s.arc[0]), r3(s.arc[1])], radius=r3(s.R))),
            dict(line=[[0, s.ze], [0, s.L]])] if s.R else [dict(line=[[0, 0], [0, s.L]])]
    g = dict(
        units='mm', status='designed, not built. Stiffness and stress values are simulated',
        frame='x = distance behind the pad plane, z = height above the seat, y = width, 0 at the finger centre line',
        same_part_left_and_right='yes. The left finger is the right one turned 180 deg about z',
        pre_touch='gripper position 0 for both types: soft front face and hard pad face lie on x = 0. The soft fingers meet on the '
                  'flat lower part and on the last 4 mm of the tip, the hollow between them stays open until something fills it',
        interface=dict(seat='z = 0, faces +z', screw='one M5 x 16 socket head cap screw along z', screw_x=P.SCREW_X, screw_y=0.0,
                       washer='M5, 10 mm outside, 1 mm thick', hard_height_under_washer=P.HEAD_Z, thread_in_insert=r3(P.screw_stack()['thread_in_insert']),
                       cross_key=dict(on='finger foot, points down into the slot of the knuckle', centre_x=P.RIDGE['x'], width=P.RIDGE['w'], height=P.RIDGE['h'], along='y, full width'),
                       foot_length_x=P.FOOT_X, width_y=P.W),
        soft_finger=dict(
            material='PEBA 90A (first choice) or TPU 95A', print='on its side, 0.4 mm nozzle, no supports, solid walls',
            y=[y0, y1], parameters=SOFT, **area_outline(soft),
            build=dict(
                front_face=face, back_face=[[s.wb, 0], [s.wb, s.zk], [s.wt, s.L]], back_lean_deg=r3(math.degrees(s.tilt)),
                front_wall=s.tf, back_wall=s.tb, tip_block_height=s.ht, tip_corner_radius=2.0, rib_fillet=s.rf, foot_fillet=2.0,
                foot=dict(top_z=s.z0, toe=[[0, 0], [r3(P.LIP['stem'] - P.GAP), r3(P.LIP['z'] + P.SQUEEZE)]], toe_squeeze=P.SQUEEZE, slot_for_shell_lip_starts_x=r3(P.LIP['x0'] - P.GAP),
                          groove=dict(x=[r3(s.wb - t['d'] - P.GAP), s.wb], z=[t['z0'] - P.GAP / 2, t['z1'] + P.GAP / 2]))),
            ribs_note='none on purpose, the hard shell behind the back wall does their job. The parameters tr, ang and z1 only matter with ribs' if not s.ribs else '',
            ribs=[dict(start=[r3(a[0]), r3(a[1])], end=[r3(b[0]), r3(b[1])], thickness=s.tr, angle_deg=s.ang) for a, b in s.ribs],
            screw_head_hole=dict(x=P.SCREW_X, y=0.0, d=P.HOLE, z=[P.HEAD_Z, s.z0])),
        hard_shell=dict(
            material='PET-CF, or PETG as the cheap option', print='on its side with the closed pocket wall (y = -13.5) on the bed, no supports',
            y=[y0, y1], **area_outline(shell),
            screw_hole=dict(x=P.SCREW_X, y=0.0, d=P.SCREW['clear'], z=[0, P.HEAD_Z]),
            sensor_pocket=dict(**area_outline(pocket), y=[y0 + P.POCKET['floor'], y1], note='room for a later 20 x 29 mm board, 29 mm along z, 20 mm along y. Closed at y = -13.5 to -11'),
            wire_notch=dict(x=[r3(pocket.bounds[2]), P.FOOT_X], z=[P.NOTCH['z'], P.NOTCH['z'] + P.NOTCH['w']], y=[y1 - P.NOTCH['d'], y1]),
            build=dict(lip=dict(x=[P.LIP['x0'], P.LIP['stem']], z=[P.LIP['z'], P.HEAD_Z]), plate=dict(x=[P.LIP['stem'], P.FOOT_X], z=[0, P.HEAD_Z]),
                       tongue=dict(x=[r3(s.wb - t['d']), r3(s.wb + P.WEB)], z=[t['z0'], t['z1']]), back_starts_x=r3(s.wb + P.WEB),
                       front_face=[[r3(s.wb + P.WEB), P.HEAD_Z], [r3(s.wb + P.WEB), s.zk], [r3(P.shell_top(s)[0]), s.hs]],
                       rear_face=[[P.FOOT_X, 0], [P.FOOT_X, s.zk], [r3(P.shell_top(s)[1]), s.hs]],
                       top_z=s.hs, walls=P.WALL, roof=P.CAP, outside_corner_radius=P.TOP, inside_corner_radius=dict(under_lip=P.FILLET, foot_of_the_back=P.ROOT))),
        hard_finger=dict(
            material='PET-CF, 0.6 mm nozzle, solid', print='on its side, no supports',
            y=[y0, y1], parameters=dict(**hp, length=H.L, pad=H.PAD), **area_outline(hard),
            build=dict(front_face_x=H.PAD, back_face=[[H.FOOT_X, 0], [H.FOOT_X, H.FOOT_T], [H.PAD + hp['depth'], H.FOOT_T], [H.PAD + hp['t_mid'], hp['hg']], [H.PAD + hp['t_tip'], H.L]],
                       inside_corner_radius=4.0, tip_corner_radius=1.5),
            screw_hole=dict(x=P.SCREW_X, y=0.0, d=P.SCREW['clear'], z=[0, H.FOOT_T]),
            head_and_key_hole=dict(x=P.SCREW_X, y=0.0, d=H.HOLE, z=[H.FOOT_T, r3(H.hole_top(**hp))], note='open at the top, a straight 4 mm key comes in from the fingertip side'),
            pad_slot=dict(kind='dovetail along z, open at the seat, closed near the tip. The knuckle keeps the pad in', z=[0, H.DOVE['top']],
                          outline_xy=[[r3(x), r3(y)] for x, y in H.slot_profile()])),
        pad=dict(material='TPU 95A, solid', print='flat, grip face on the bed, rib up, no supports', y=[y0, y1], thickness=H.PAD,
                 plate=dict(x=[0, H.PAD], z=[H.PAD_Z0, H.L]), rib=dict(z=[H.PAD_Z0, r3(H.DOVE['top'] - 0.4)], outline_xy=[[r3(x), r3(y)] for x, y in H.slot_profile(H.PLAY)]),
                 note='slides up the slot from the seat end before the finger is screwed on'),
        assembly=['slide the soft finger sideways onto the shell until the holes line up', 'set the M5 washer and M5 x 16 screw through the big hole',
                  'put the finger on the seat, cross key in the slot of the knuckle', 'tighten with a bent 4 mm hex key from the side, about 0.5 N m'])
    return s, soft, shell, pocket, hard, pad, g


def checks(s, soft, shell, hard, pad):
    """distances of all parts to screw head, key and pad plane"""
    st, rows = P.screw_stack(), []

    def add(what, value, need, unit='mm', least=True):
        ok = value >= need - 1e-9 if least else value <= need + 1e-9
        rows.append(dict(check=what, value=round(float(value), 3), need=('>= ' if least else '<= ') + str(need), unit=unit, result='pass' if ok else 'FAIL'))
    x = P.SCREW_X
    head = box(x - P.SCREW['head_d'] / 2, st['washer_top'], x + P.SCREW['head_d'] / 2, st['head_top'])
    walls = soft.difference(box(x - P.HOLE / 2, P.HEAD_Z - 1, x + P.HOLE / 2, s.z0 + 0.01))
    add('soft finger: gap around the screw head', head.distance(walls), 0.5)
    add('soft finger: gap around the washer', (P.HOLE - P.SCREW['washer_d']) / 2, 0.3)
    arm = P.KEY['af'] / 2 / math.cos(math.radians(30))
    first = min(min(a[1], b[1]) for a, b in s.ribs) if s.ribs else s.L - s.ht
    short = box(x - arm, st['head_top'] - 2.5, x + arm, st['key_top'])
    add('soft finger: gap around the short arm of the key', short.distance(walls), 1.0)
    lift = box(x - arm, st['head_top'], x + arm, st['key_top_going_in'])
    add('soft finger: key goes in from the side, gap to the finger above it', lift.distance(soft.intersection(box(-9, 30, 99, 99))), 0.2)
    swing, (a, b) = P.key_swing(s)
    add('soft finger: free swing of the bent key', swing, 60.0, 'deg')
    add('soft finger: M5 x 16 screw (21 mm) fits upright above the foot, room left', first - s.z0 - 21.0, 1.0)
    band = box(-1, P.LIP['z'] - 1e-6, 99, P.LIP['z'] + P.SQUEEZE + 1e-6)
    add('soft finger and shell do not overlap (apart from the 0.1 mm toe squeeze)', soft.difference(band).intersection(shell).area, 0.05, 'mm2', False)
    add('soft finger: smallest x (nothing crosses the pad plane)', soft.bounds[0], 0.0)
    add('soft finger: front face on the pad plane at the foot and tip', max(float(s.front_x(20.0, 0.0)), float(s.front_x(s.L, 0.0))), 0.001, 'mm', False)
    add('shell: smallest x (stays behind the front wall)', shell.bounds[0], s.tf)
    add('shell: largest x', shell.bounds[2], P.FOOT_X, 'mm', False)
    add('shell: thread in the insert', st['thread_in_insert'], 6.0)
    top = min(H.L, H.hole_top(**H.PICK))
    hw = hard.difference(box(x - H.HOLE / 2, H.FOOT_T - 0.01, x + H.HOLE / 2, H.L + 1))
    add('hard finger: gap around the screw head', head.distance(hw), 0.5)
    key = box(x - arm, st['head_top'] - 2.5, x + arm, H.L + 30)
    add('hard finger: gap around a straight 4 mm key from above', key.distance(hard.difference(box(x - H.HOLE / 2, H.FOOT_T, x + H.HOLE / 2, top + 1))), 1.0)
    add('hard finger with pad: smallest x', min(hard.bounds[0], pad.bounds[0]), 0.0)
    add('hard finger with pad: face on the pad plane', pad.bounds[0], 0.001, 'mm', False)
    for nm, p in (('soft finger', soft), ('shell', shell), ('hard finger', hard), ('pad', pad)):
        add(f'{nm}: outline is closed and valid (1 = yes)', float(p.is_valid and p.geom_type == 'Polygon'), 1.0, '')
    other = mirror(soft, -1, 1, origin=(0, 0))
    add('two soft fingers at position 0: overlap', soft.intersection(other).area, 0.01, 'mm2', False)
    return pd.DataFrame(rows)


if __name__ == '__main__':
    s, soft, shell, pocket, hard, pad, g = build()
    json.dump(g, open(os.path.join(HERE, 'finger_geometry.json'), 'w', encoding='utf-8'), indent=1)
    c = checks(s, soft, shell, hard, pad)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    c.to_csv(os.path.join(HERE, 'results', 'clearance.csv'), index=False)
    print(c.to_string())
    import drawings
    drawings.all_drawings(s, soft, shell, pocket, hard, pad)
