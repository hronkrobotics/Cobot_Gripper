"""Builds the first gripper design as MJCF from mechanical/design/params.py.

Real linkage: one rack slide, two sector-gear driver links, two follower links, two knuckles.
Both gears are tied to the same rack, and each parallelogram is closed by a connect constraint.
Run it alone to write model/first_design.xml:  python first_model.py
"""
import json
import math

import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from common import ASSETS, CONFIG, MM, MODEL, OPTION, RAD, REPO, fmt, load, quat, rot, write_stl
from first_kin import P, gears, torque_of_thrust

SREF = P.RP * (0 - P.TH_C) * RAD        # rack lift (mm) with the links straight up, the model's rest pose
LINES, LINE_R = 5, 1.5                  # contact lines on each pad for box shaped parts, their radius in mm
TWO_PI_L = 2 * math.pi / (P.SCREW['lead'] * MM)     # screw rad per metre of rack


def finger_shape(cfg):
    """hard finger: back face outline (distance behind the pad plane, height above the seat) and pad, in mm.
    Comes from the finger study (dev/simulation/finray/finger_geometry.json) if that is there, else from the config"""
    f, p = dict(cfg['finger']), REPO / 'dev' / 'simulation' / 'finray' / 'finger_geometry.json'
    if f.get('from_finger_study') and p.exists():
        try:
            g = json.loads(p.read_text(encoding='utf-8'))
            f.update(back_face_mm=g['hard_finger']['build']['back_face'], pad_thickness_mm=g['pad']['thickness'], pad_from_mm=g['pad']['plate']['z'][0])
        except (KeyError, ValueError, TypeError):
            print('finger_geometry.json has another layout now, using config/first_design.json')
    return f


# ---- clean shapes from the parameters ---------------------------------------------------------
def extrude(poly, y0, y1):
    """polygon in (x, z) pushed along y from y0 to y1, returns vertices and faces"""
    V, F = [], []
    for g in getattr(poly, 'geoms', [poly]):
        g = orient(g.simplify(0.02), 1.0)
        for t in constrained_delaunay_triangles(g).geoms:
            c = list(orient(t, 1.0).exterior.coords)[:3]
            for y, flip in ((y0, False), (y1, True)):          # x-z plane seen from -y is counter-clockwise
                k = len(V)
                V += [(x, y, z) for x, z in c]
                F.append((k, k + 2, k + 1) if flip else (k, k + 1, k + 2))
        for ring in [g.exterior, *g.interiors]:
            c = list(ring.coords)
            for (x0, z0), (x1, z1) in zip(c[:-1], c[1:]):
                k = len(V)
                V += [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)]
                F += [(k, k + 2, k + 1), (k, k + 3, k + 2)]
    return np.array(V, float), np.array(F, int)


def join(*parts):
    V, F, n = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + n)
        n += len(v)
    return np.vstack(V), np.vstack(F)


def mirror(vf):
    v, f = vf
    return v * [-1, 1, 1], f[:, ::-1]


def circ(x, z, r):
    return Point(x, z).buffer(r, 24)


def outlines(cfg):
    """2D outlines (x, z) in mm, each in its own body frame"""
    f = finger_shape(cfg)
    o = {}
    link = unary_union([LineString([(0, 0), (0, P.R)]).buffer(P.BEAM), circ(0, 0, P.EYE), circ(0, P.R, P.EYE)])
    sector = Polygon(gears.sector_outline(rot=P.TH_M, n=7)).buffer(0)
    holes = unary_union([circ(0, 0, 4), circ(0, P.R, 4)])
    pocket = LineString([(0, 24), (0, P.R - 24)]).buffer(4.5)
    o['driver'] = unary_union([link, sector]).difference(holes)
    o['follower'] = link.difference(holes).difference(pocket)
    xr, lo, hi = P.RACK_PITCH_X - 1.25 * P.M, P.RACK_BOT_LO, P.RACK_TOP_LO
    zc = P.ZP - P.TRAVEL / 2
    right = Polygon([(0, lo), (xr, lo)] + [(x, z + zc) for x, z in gears.rack_teeth()] + [(xr, hi - 10.5), (18, hi - 9), (18, hi), (0, hi)]).buffer(0)
    left = Polygon([(-x, z) for x, z in right.exterior.coords])
    o['rack'] = unary_union([right, left]).buffer(0)
    dx, dz = P.OFF
    x0, top = -P.T_PAD, P.WEB_TOP
    o['cheek'] = unary_union([circ(0, 0, 9), circ(dx, dz, 9), Polygon(
        [(x0 + .6, top), (x0 + 38, top), (dx + 9, dz + 2), (dx, dz - 9), (0, -9), (x0 + 6, 2), (x0 + .6, 9)])])
    o['web'] = Polygon([(x0 + .6, 7.5), (x0 + .6, top), (x0 + 38, top), (dx + 9, dz + 9), (dx + 9, dz + 5)]).difference(
        circ(0, 0, P.EYE + .8)).difference(circ(dx, dz, P.EYE + .8))
    t, L, z0, back = f['pad_thickness_mm'], P.FINGER_L, f['pad_from_mm'], [tuple(v) for v in f['back_face_mm']]
    whole = Polygon([(t, 0), *back, (t, L)])
    o['finger'] = whole.buffer(4, 16).buffer(-5.5, 16).buffer(1.5, 16).union(box(t, 0, t + 3, L - 3)).union(box(t, 0, 36, 4)).intersection(whole)
    o['pad'] = box(0, z0, t, L).difference(unary_union([Polygon([(-1, z - 1.4), (.9, z - .35), (.9, z + .35), (-1, z + 1.4)]) for z in np.arange(6, L - 4, 5)]))
    bend = [v for v in back if v[1] >= 8.5][1:]                    # collision shape: one convex block per straight stretch of the back
    for name, (x0, za), (x1, zb) in zip(('blade', 'tip'), bend[:-1], bend[1:]):
        o[f'c_{name}'] = Polygon([(t, za), (x0, za), (x1, zb), (t, zb)])
    ex, ez = P.AI + dx, P.ZP + dz
    ear = unary_union([box(-P.CASE_X, P.Z_MPLATE_TOP, P.CASE_X, P.ZP + 8), circ(P.AI, P.ZP, 12.5), circ(ex, ez, 12.5), circ(-P.AI, P.ZP, 12.5),
                       circ(-ex, ez, 12.5)]).buffer(6).buffer(-6)
    col = Polygon([(-20.5, P.ZP), (20.5, P.ZP), (20.5, 161), (15, P.Z_CASE_TOP), (-15, P.Z_CASE_TOP), (-20.5, 161)])
    lower = box(-P.CASE_X, P.Z_PLATE_TOP, P.CASE_X, P.Z_MPLATE_TOP)
    vent = unary_union([LineString([(x, 20), (x, 50)]).buffer(2.2) for x in (-20, -10, 0, 10, 20)])
    o['case'] = unary_union([lower, ear, col]).buffer(2).buffer(-4).buffer(2)
    o['case_vent'] = o['case'].difference(vent)
    o['core'] = Polygon([(-16, P.Z_BRG0), (16, P.Z_BRG0), (16, 160), (13.9, P.Z_CASE_TOP), (-13.9, P.Z_CASE_TOP), (-16, 160)])
    o['palm'] = Polygon([(-15, P.Z_CASE_TOP), (15, P.Z_CASE_TOP), (12.5, P.Z_PALM), (-12.5, P.Z_PALM)])
    return o


def write_meshes(cfg):
    """STL files in millimetres, in assets/gripper"""
    o, h, d = outlines(cfg), P.W / 2, ASSETS / 'gripper'
    tk = P.T_CHEEK_K
    M = {
        'driver': extrude(o['driver'], -h, h),
        'follower': extrude(o['follower'], -h, h),
        'rack': extrude(o['rack'], -h, h),
        'knuckle': join(extrude(o['cheek'], h + .5, h + .5 + tk), extrude(o['cheek'], -h - .5 - tk, -h - .5), extrude(o['web'], -h - .5, h + .5)),
        'finger': extrude(o['finger'], -P.FINGER_W / 2, P.FINGER_W / 2),
        'pad': extrude(o['pad'], -P.FINGER_W / 2 + .5, P.FINGER_W / 2 - .5),
        'case': join(extrude(o['case_vent'], P.CASE_IN, P.CASE_OUT), extrude(o['case'], -P.CASE_OUT, -P.CASE_IN), extrude(o['core'], -P.CASE_IN, P.CASE_IN)),
        'c_blade': extrude(o['c_blade'], -P.FINGER_W / 2, P.FINGER_W / 2), 'c_tip': extrude(o['c_tip'], -P.FINGER_W / 2, P.FINGER_W / 2),
        'palm': extrude(o['palm'], -P.CASE_OUT + 1.5, P.CASE_OUT - 1.5),
    }
    for k, (v, f) in M.items():
        write_stl(d / f'{k}_r.stl', v, f)
        if k in ('driver', 'follower', 'knuckle', 'finger', 'pad', 'c_blade', 'c_tip'):
            write_stl(d / f'{k}_l.stl', *mirror((v, f)))


# ---- MJCF -------------------------------------------------------------------------------------
def inertial(m, size, com):
    """solid box with the outer size (mm) as the inertia guess"""
    g, a, b, c = m['mass_g'] / 1000, *(np.array(size) * MM)
    return (f'<inertial pos="{fmt(np.array(m.get("com_mm", com)) * MM)}" mass="{fmt(g)}" '
            f'diaginertia="{fmt(g / 12 * np.array([b * b + c * c, a * a + c * c, a * a + b * b]))}"/>')


def bx(name, x, y, z, cls, extra=''):
    """box geom from its limits in mm"""
    lim = np.array([sorted(x), sorted(y), sorted(z)]) * MM
    n = f'name="{name}" ' if name else ''
    return f'<geom {n}class="{cls}" type="box" pos="{fmt(lim.mean(1))}" size="{fmt((lim[:, 1] - lim[:, 0]) / 2)}" {extra}/>'


def cyl(p0, p1, r, mat):
    return f'<geom class="gvis" type="cylinder" fromto="{fmt(np.array([*p0, *p1]) * MM)}" size="{fmt(r * MM)}" material="{mat}"/>'


def user_meshes():
    """config/mesh_map.json swaps the clean shapes for the real CAD parts, see the README"""
    f = CONFIG / 'mesh_map.json'
    if not f.exists():
        return None
    m = json.loads(f.read_text(encoding='utf-8'))
    ok = [p for p in m['parts'] if (REPO / p['stl']).exists()]
    miss = [p['stl'] for p in m['parts'] if p not in ok]
    if miss:
        print('mesh_map.json: not found, skipped:', ', '.join(miss))
    m['parts'] = ok
    return m if ok else None


def body_pose(name, w):
    """position (mm) and rotation of a gripper body in the gripper frame at opening w (mm)"""
    th = P.theta(w)
    A, B, C, _ = P.pins(th)
    s = -1 if name.endswith('_l') else 1
    k = name[:-2] if name[-2:] in ('_l', '_r') else name
    tilt = rot('y', s * th * RAD)
    if k == 'rack':
        return np.array([0, 0, P.rack_z(th)]), np.eye(3)
    if k == 'driver':
        return np.array([s * A[0], 0, A[1]]), tilt
    if k == 'follower':
        return np.array([s * B[0], 0, B[1]]), tilt
    if k == 'knuckle':
        return np.array([s * C[0], 0, C[1]]), np.eye(3)
    if k == 'finger':
        return np.array([s * (C[0] - P.T_PAD), 0, C[1] + P.WEB_TOP]), np.eye(3)
    return np.zeros(3), np.eye(3)


def swapped(mm):
    """geoms and mesh assets for the parts listed in mesh_map.json"""
    geoms, assets = {}, []
    unit = {'mm': MM, 'm': 1.0, 'cm': 0.01}[mm.get('units', 'mm')]
    for i, p in enumerate(mm['parts']):
        R0 = rot('x', p.get('euler_deg', [0, 0, 0])[0] * RAD)
        R0 = rot('z', p.get('euler_deg', [0, 0, 0])[2] * RAD) @ rot('y', p.get('euler_deg', [0, 0, 0])[1] * RAD) @ R0
        t0 = np.array(p.get('pos_mm', [0, 0, 0]), float)
        if p.get('frame', 'gripper') == 'gripper':             # modelled in place, at a known opening
            bp, bR = body_pose(p['body'], p.get('opening_mm', mm.get('opening_mm', 0)))
            t0, R0 = bR.T @ (t0 - bp), bR.T @ R0
        n = f'cad{i}'
        assets.append(f'<mesh name="{n}" file="{(REPO / p["stl"]).as_posix()}" scale="{fmt([unit] * 3)}" inertia="shell"/>')
        look = f'material="{p["material"]}"' if 'material' in p else f'rgba="{fmt(p.get("rgba", [.2, .2, .22, 1]))}"'
        geoms.setdefault(p['body'], []).append(f'<geom class="gvis" type="mesh" mesh="{n}" pos="{fmt(t0 * MM)}" quat="{fmt(quat(R0))}" {look}/>')
    return geoms, assets


def gripper(cfg=None, parts=(), flex=True):
    """MJCF pieces of the gripper. parts: (geom name, friction, True if it is a box) of everything the pads may touch"""
    cfg = cfg or load('first_design')
    ms, dr, fi = cfg['masses'], cfg['drive'], finger_shape(cfg)
    mm = user_meshes()
    cad, cad_assets = swapped(mm) if mm else ({}, [])
    vis = lambda body, *g: '\n'.join(cad[body] if body in cad else ([] if mm and mm.get('hide_default') else g))
    mesh = lambda n, mat: f'<geom class="gvis" type="mesh" mesh="g_{n}" material="{mat}"/>'
    names = ['rack_r', 'case_r', 'palm_r'] + [f'{k}_{s}' for k in ('driver', 'follower', 'knuckle', 'finger', 'pad', 'c_blade', 'c_tip') for s in 'rl']
    asset = [f'<mesh name="g_{n}" file="gripper/{n}.stl" scale=".001 .001 .001" inertia="shell"/>' for n in names] + cad_assets

    F_motor = torque_of_thrust(dr['thrust_limit_N'], dr['screw_friction']) * TWO_PI_L
    arm = dr['rotor_inertia_kgm2'] * TWO_PI_L ** 2                              # rotor seen at the rack, kg
    kp = 1.2e7
    kv = 2 * 0.9 * math.sqrt(kp * arm)
    k_f, m_f = cfg['flex']['pad_stiffness_N_mm'] * 1000, 0.25
    c_f = 2 * 0.3 * math.sqrt(k_f * m_f)

    y = P.Y_JOINT + 1
    sides = ''
    for s, n in ((1, 'r'), (-1, 'l')):
        X = lambda a, b: (s * a, s * b)
        blade = ''.join(f'<geom name="{k}_{n}" class="gcol" type="mesh" mesh="g_c_{k}_{n}"/>' for k in ('blade', 'tip'))
        bolts = lambda x, z: cyl((s * x, -y - 2.5, z), (s * x, y + 2.5, z), 4.2, 'g_steel')
        # MuJoCo's box against box test jumps between four contact points and one when two faces are nearly parallel. So the
        # pads touch box shaped parts with thin upright lines, which keep their contact points
        r, z0, z1 = LINE_R, fi['pad_from_mm'] + LINE_R, P.FINGER_L - .3 - LINE_R
        lines = ''.join(f'<geom name="line_{n}_{i}" class="gline" type="capsule" fromto="{fmt(s * r * MM, y1 * MM, z0 * MM, s * r * MM, y1 * MM, z1 * MM)}" size="{fmt(r * MM)}"/>'
                        for i, y1 in enumerate(np.linspace(-13.25 + r, 13.25 - r, LINES)))
        finger = f'''
          <body name="finger_{n}" pos="{fmt(-s * P.T_PAD * MM, 0, P.WEB_TOP * MM)}">
            <joint name="flex_{n}" type="slide" axis="{s} 0 0" stiffness="{fmt(k_f if flex else 1e6)}" damping="{fmt(c_f)}" armature="{m_f}" range="-.004 .004"/>
            {inertial(ms['finger'], (20, 27, 62), (10, 0, 22))}
            {vis(f'finger_{n}', mesh(f'finger_{n}', 'g_print'), mesh(f'pad_{n}', 'g_pad'))}
            {bx(f'foot_{n}', X(fi['pad_thickness_mm'], fi['back_face_mm'][0][0]), (-13.5, 13.5), (0, 8.5), 'gcol')}
            {blade}
            {bx(f'pad_{n}', X(0, fi['pad_thickness_mm'] + 4), (-13.25, 13.25), (fi['pad_from_mm'], P.FINGER_L - .3), 'gpad')}
            {lines}
            <site name="pad_{n}" pos="{fmt(0, 0, (P.FINGER_L + fi['pad_from_mm']) / 2 * MM)}" size=".002" group="4"/>
          </body>'''
        sides += f'''
      <body name="driver_{n}" pos="{fmt(s * P.AI * MM, 0, P.ZP * MM)}">
        <joint name="driver_{n}" class="pin" axis="0 {s} 0"/>
        {inertial(ms['driver'], (22, 26, 105), (0, 0, 40)) if s > 0 else inertial({**ms['driver'], 'com_mm': np.array(ms['driver']['com_mm']) * [-1, 1, 1]}, (22, 26, 105), None)}
        {vis(f'driver_{n}', mesh(f'driver_{n}', 'g_link'))}
        <geom name="link_{n}" class="gcol" type="capsule" fromto="{fmt(0, 0, 0, 0, 0, P.R * MM)}" size=".0105"/>
        <body name="knuckle_{n}" pos="{fmt(0, 0, P.R * MM)}">
          <joint name="knuckle_{n}" class="pin" axis="0 {s} 0"/>
          {inertial({**ms['knuckle'], 'com_mm': np.array(ms['knuckle']['com_mm']) * [s, 1, 1]}, (52, 39, 30), None)}
          {vis(f'knuckle_{n}', mesh(f'knuckle_{n}', 'g_print'), bolts(0, 0), bolts(*P.OFF))}
          {bx(f'knuckle_{n}', X(-P.T_PAD + .6, P.OFF[0] + 9), (-19.5, 19.5), (P.OFF[1] - 9, P.WEB_TOP), 'gcol')}
          <site name="loop_k_{n}" pos="{fmt(s * P.OFF[0] * MM, 0, P.OFF[1] * MM)}" size=".002" group="4"/>{finger.replace('{com}', '')}
        </body>
      </body>
      <body name="follower_{n}" pos="{fmt(s * (P.AI + P.OFF[0]) * MM, 0, (P.ZP + P.OFF[1]) * MM)}">
        <joint name="follower_{n}" class="pin" axis="0 {s} 0"/>
        {inertial(ms['follower'], (20, 26, 105), (0, 0, 42))}
        {vis(f'follower_{n}', mesh(f'follower_{n}', 'g_link'))}
        <geom name="flink_{n}" class="gcol" type="capsule" fromto="{fmt(0, 0, 0, 0, 0, P.R * MM)}" size=".0105"/>
        <site name="loop_f_{n}" pos="{fmt(0, 0, P.R * MM)}" size=".002" group="4"/>
      </body>'''
    # mirrored centre of mass of the left finger
    f = np.array(ms['finger']['com_mm'], float) * MM
    left = sides.index('<body name="finger_l"')
    sides = sides[:left] + sides[left:].replace(f'<inertial pos="{fmt(f)}"', f'<inertial pos="{fmt(f * [-1, 1, 1])}"', 1)

    be, bs = P.BOX_Y_IN - 2.2, -P.CASE_OUT
    tilt = 24.4
    motor = [bx('', (-21.1, 21.1), (-21.1, 21.1), (20, 28), 'gvis', 'material="g_steel"'), bx('', (-20.6, 20.6), (-20.6, 20.6), (28, 52), 'gvis', 'material="g_black"'),
             bx('', (-21.1, 21.1), (-21.1, 21.1), (52, 60), 'gvis', 'material="g_steel"'), bx('', (-36.5, 36.5), (-22.5, 22.5), (60, 66), 'gvis', 'material="g_alu"'),
             cyl((0, 0, 70.5), (0, 0, 95.5), 9, 'g_alu'), cyl((0, 0, 95), (0, 0, 150), 4, 'g_steel'), cyl((0, 0, P.Z_WHEEL0), (0, 0, P.Z_WHEEL1), P.WHEEL_D / 2, 'g_accent')]
    pins = [cyl((sx * x, -29, z), (sx * x, 29, z), 4.2, 'g_steel') for sx in (1, -1) for x, z in ((P.AI, P.ZP), (P.AI + P.OFF[0], P.ZP + P.OFF[1]))]
    shell = [cyl((0, 0, 0), (0, 0, 10), 37.4, 'g_print'), mesh('case_r', 'g_print'), mesh('palm_r', 'g_print'),
             bx('', (-37.5, 37.5), (be, bs), (11, 66), 'gvis', 'material="g_box"'), bx('', (-31, 31), (be - .4, be), (18, 59), 'gvis', 'material="g_print"'),
             cyl((-37.5, -40, 22), (-52, -40, 22), 5.5, 'g_black'), bx('', (-38.1, -37.4), (-46, -36), (44, 50), 'gvis', 'material="g_accent"')]
    Rt = rot('x', tilt * RAD)
    at = np.array([0, 100, 40.0])
    q = fmt(quat(Rt))
    loc = lambda v: fmt((at + Rt @ np.array(v, float)) * MM)
    cam = [f'<geom class="gvis" type="box" pos="{loc((0, 0, -10))}" quat="{q}" size=".019 .019 .0012" material="g_pcb"/>',
           f'<geom class="gvis" type="cylinder" pos="{loc((0, 0, -2))}" quat="{q}" size=".0075 .0085" material="g_black"/>',
           f'<geom class="gvis" type="cylinder" pos="{loc((0, 0, 5))}" quat="{q}" size=".0062 .002" material="g_glass"/>',
           f'<geom class="gvis" type="box" pos="{loc((0, 0, -14))}" quat="{q}" size=".021 .021 .002" material="g_print"/>',
           bx('', (-9, 9), (26.5, 32), (12, 40), 'gvis', 'material="g_print"'),
           f'<geom class="gvis" type="box" pos="{fmt(0, .0615, .0265)}" euler="{fmt(-.13, 0, 0)}" size=".008 .0325 .0028" material="g_print"/>']
    body = f'''
    <body name="grip_base">
      {inertial(ms['base'], (75, 53, 165), (0, 0, 70))}
      <site name="flange" size=".003" group="4"/>
      <site name="tcp" pos="{fmt(0, 0, P.ZP * MM + (P.R + P.WEB_TOP + P.FINGER_L) * MM)}" size=".003" group="4"/>
      {vis('grip_base', *motor, *pins, *shell)}
      {bx('body_low', (-37.5, 37.5), (-26.5, 26.5), (1, 66), 'gcol')}
      {bx('body_ears', (-77, 77), (-29, 29), (78, 109), 'gcol')}
      {bx('body_col', (-20.5, 20.5), (-26.5, 26.5), (109, P.Z_PALM), 'gcol')}
      <body name="ebox">{inertial(ms['ebox'], (75, 28, 55), (0, -40, 38))}
        {bx('body_box', (-37.5, 37.5), (be, bs), (11, 66), 'gcol')}</body>
      <body name="camera">{inertial(ms['camera'], (38, 60, 25), (0, 82, 42))}
        {vis('camera', *cam)}
        <geom name="body_cam" class="gcol" type="box" pos="{loc((0, 0, -5))}" quat="{q}" size=".021 .021 .013"/>
        {bx('body_camarm', (-9, 9), (26.5, 92), (22, 32), 'gcol')}
        <camera name="wrist" pos="{loc((0, 0, 8))}" quat="{fmt(quat(Rt @ rot('x', math.pi)))}" fovy="55"/></body>
      <body name="rack" pos="{fmt(0, 0, SREF * MM)}">
        <joint name="rack" type="slide" axis="0 0 1" ref="{fmt(SREF * MM)}" range="{fmt(-.0004, P.TRAVEL * MM + .0004)}" armature="{fmt(arm)}"
          frictionloss="10" solreffriction=".002 1" solimpfriction=".9999 .9999 .001"/>
        {inertial({**ms['rack'], 'com_mm': [0, 0, (P.RACK_BOT_LO + P.RACK_TOP_LO) / 2]}, (36, 26, 46), None)}
        {vis('rack', mesh('rack_r', 'g_accent'))}
      </body>{sides}
    </body>'''
    default = f'''
    <default class="pin"><joint type="hinge" damping=".002" armature="2e-5" frictionloss=".002" solreffriction=".002 1" solimpfriction=".99 .999 .001"/></default>
    <default class="gvis"><geom contype="0" conaffinity="0" group="2" mass="0"/></default>
    <default class="gcol"><geom contype="4" conaffinity="3" group="3" mass="0" friction=".3 .003 .0001" condim="3" rgba=".9 .3 .3 .4"/></default>
    <default class="gpad"><geom contype="4" conaffinity="1" group="3" mass="0" friction=".3 .003 .0001" rgba=".2 .6 .9 .5"/></default>
    <default class="gline"><geom contype="0" conaffinity="0" group="3" mass="0" rgba=".2 .9 .6 .5"/></default>
    <default class="grip"><pair condim="4" solref=".004 1" solimp=".99 .999 .001"/></default>'''
    eq = ''.join(f'<joint name="gear_{n}" joint1="driver_{n}" joint2="rack" polycoef="0 {fmt(1 / (P.RP * MM))} 0 0 0" solref=".003 1" solimp=".99 .999 .001"/>\n' for n in 'rl')
    eq += ''.join(f'<connect name="loop_{n}" site1="loop_k_{n}" site2="loop_f_{n}" solref=".004 1" solimp=".99 .999 .001"/>\n' for n in 'rl')
    eq += '<joint name="screw_lock" joint1="rack" active="false" solref=".003 1" solimp=".999 .9999 .001"/>\n'
    act = (f'<position name="screw" joint="rack" kp="{fmt(kp)}" kv="{fmt(kv)}" ctrlrange="{fmt(-.001, P.TRAVEL * MM + .001)}" '
           f'forcerange="{fmt(-F_motor, F_motor)}"/>')
    sensor = '<force name="flange_f" site="flange"/><torque name="flange_t" site="flange"/>'
    # contact patch about 8 mm in radius: spin friction arm = 2/3 of that
    pair = ''.join(f'<pair name="{a}_{g}" class="grip" geom1="{a}" geom2="{g}" friction="{fmt(mu, mu, mu * .0053, .0001, .0001)}"/>\n'
                   for g, mu, flat in parts for n in 'rl' for a in ([f'line_{n}_{i}' for i in range(LINES)] if flat else [f'pad_{n}']))
    mats = '''
    <material name="g_print" rgba=".115 .12 .13 1" roughness=".62" metallic="0" specular=".25" shininess=".2"/>
    <material name="g_box" rgba=".17 .18 .195 1" roughness=".55" metallic="0" specular=".25" shininess=".2"/>
    <material name="g_link" rgba=".80 .81 .82 1" roughness=".5" metallic="0" specular=".3" shininess=".3"/>
    <material name="g_accent" rgba=".90 .36 .10 1" roughness=".45" metallic="0" specular=".3" shininess=".3"/>
    <material name="g_pad" rgba=".15 .45 .75 1" roughness=".7" metallic="0" specular=".2" shininess=".1"/>
    <material name="g_steel" rgba=".72 .73 .75 1" roughness=".32" metallic=".9" specular=".7" shininess=".6"/>
    <material name="g_alu" rgba=".78 .79 .81 1" roughness=".42" metallic=".85" specular=".6" shininess=".5"/>
    <material name="g_black" rgba=".045 .045 .05 1" roughness=".5" metallic="0" specular=".3" shininess=".3"/>
    <material name="g_glass" rgba=".02 .03 .06 1" roughness=".08" metallic="0" specular=".9" shininess=".9"/>
    <material name="g_pcb" rgba=".03 .22 .13 1" roughness=".5" metallic="0" specular=".3" shininess=".3"/>'''
    return dict(asset='\n'.join(asset) + mats, body=body, default=default, equality=eq, actuator=act, sensor=sensor, contact=pair)


def pad_sides(m):
    """for every shape of a compiled model: 0 = right pad, 1 = left pad, -1 = something else"""
    return np.array([next((k for k, s in enumerate('rl') if m.geom(i).name.startswith((f'pad_{s}', f'line_{s}'))), -1) for i in range(m.ngeom)])


def standalone(cfg=None, block=None, down=True, flex=True):
    """gripper alone in free space, tips down by default. block: dict(size_mm, mass, mu, pos z of the centre below the flange)"""
    g = gripper(cfg, parts=[('block', block['mu'], True)] if block else (), flex=flex)
    ob = ''
    if block:
        a, b, c = np.array(block['size_mm']) * MM / 2
        ob = (f'<body name="block" pos="0 0 {fmt(-block["z"] if down else block["z"])}"><freejoint name="block"/>'
              f'<geom name="block" type="box" size="{fmt(a, b, c)}" mass="{fmt(block["mass"])}" rgba=".75 .45 .2 1" contype="0" conaffinity="0"/></body>')
    return f'''<mujoco model="gripper">
  <compiler angle="radian" meshdir="../assets" autolimits="true"/>
  {OPTION}
  <visual><global offwidth="1600" offheight="1200"/><quality shadowsize="4096"/></visual>
  <default>{g['default']}</default>
  <asset>{g['asset']}</asset>
  <worldbody><light pos=".3 -.6 .8" dir="-.3 .6 -.8" type="directional"/>
    <body name="mount" pos="0 0 0" {'euler="3.14159265358979 0 0"' if down else ''}>{g['body']}</body>
    {ob}
  </worldbody>
  <contact>{g['contact']}</contact>
  <equality>{g['equality']}</equality>
  <actuator>{g['actuator']}</actuator>
  <sensor>{g['sensor']}</sensor>
</mujoco>'''


def write_standalone(path=MODEL / 'first_design.xml', **k):
    path.parent.mkdir(exist_ok=True)
    path.write_text(standalone(**k), encoding='utf-8')
    return path


if __name__ == '__main__':
    write_meshes(load('first_design'))
    print('wrote', write_standalone())
