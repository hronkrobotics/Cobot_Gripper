"""Puts the scene together: cell, arm, gripper, two bins and the parts of one run.
World frame = cell frame (floor z = 0, x right, y back), metres.   python scene_model.py  writes model/scene.xml"""
import math

import numpy as np

import arm_model
import common
import hands
from common import ASSETS, MM, MODEL, OPTION, RAD, fmt, load, quat, rot

COL = {  # colour, metallic, roughness: same looks as the web model of the cell
    'alu': ('b4b9bf', .75, .42), 'plate': ('c2c7cc', .7, .38), 'die': ('9ea3a8', .7, .5), 'steel': ('c4c8cc', .75, .35), 'screw': ('2b2d30', .6, .4),
    'black': ('1d1e20', 0, .5), 'rubber': ('232425', 0, .8), 'frame': ('4a4e53', .5, .5), 'nylon': ('e4e0d4', 0, .5), 'orange': ('e8622a', 0, .5),
    'web': ('d9551f', 0, .8), 'yellow': ('f0bf14', 0, .4), 'red': ('c4181b', 0, .4), 'paint': ('dcdfe1', 0, .45), 'concrete': ('a8a69f', 0, .95),
    'laptop': ('7d8289', .5, .45), 'screen': ('0c1016', 0, .2), 'pbar': ('e6e6e2', 0, .5), 'ply': ('dcc094', 0, .75), 'ply_edge': ('b48f62', 0, .85),
    'floor': ('b9b8b4', 0, .9), 'bin_a': ('3f6fa8', 0, .55), 'bin_b': ('4b8f63', 0, .55),
    'p_alu': ('c3c8ce', .8, .35), 'p_steel': ('8d9299', .9, .3), 'p_blue': ('2d6fb8', 0, .4), 'p_orange': ('e8772a', 0, .5), 'p_white': ('eef0f0', 0, .4),
    'p_red': ('c23a32', 0, .4), 'p_grey': ('9aa0a6', 0, .5), 'p_brass': ('c9a04a', .85, .3), 'p_teal': ('2f9c95', 0, .3), 'p_card': ('b98d5a', 0, .9),
    'p_tape': ('d9c08f', 0, .5), 'p_cap': ('f2f2ee', 0, .4)}


def materials():
    out = []
    for k, (h, me, ro) in COL.items():
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        out.append(f'<material name="{k}" rgba="{fmt(c)} 1" metallic="{me}" roughness="{ro}" specular="{.25 + .5 * me:.2f}" shininess="{1 - ro:.2f}"/>')
    return '\n'.join(out)


def revolve(name, prof, n=48):
    """mesh asset (inline) from a closed profile of (radius, z) in mm turned about z"""
    a = np.arange(n) * 2 * math.pi / n
    V = np.array([(r * math.cos(t), r * math.sin(t), z) for r, z in prof for t in a]) * MM
    F, k = [], len(prof)
    for i in range(k):
        for j in range(n):
            p, q, u, w = i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + j, ((i + 1) % k) * n + (j + 1) % n
            F += [(p, q, w), (p, w, u)]
    T = V[np.array(F)]
    keep = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-12
    return f'<mesh name="{name}" inertia="shell" vertex="{" ".join(f"{v:.5f}" for v in V.ravel())}" face="{" ".join(map(str, np.array(F)[keep].ravel()))}"/>'


# ---- parts --------------------------------------------------------------------------------------
def make_parts(seed):
    """the parts of one run, sizes (m), masses and friction changed a little by the seed"""
    c, rng = load('tray' if common.BIN == 'tray' else 'parts'), np.random.default_rng(1000 + seed)
    s, out = c['spread'], []
    for p in c['parts']:
        mat = c['materials'][p['material']]
        k = 1 + rng.uniform(-1, 1, 3) * s['size']
        size = np.array(p['size'], float) * MM
        size = size * (k[:len(size)] if p['shape'] != 'tube' else [k[0], k[0], k[1]])
        q = dict(p, size=size, mass=p['mass_g'] / 1000 * (1 + rng.uniform(-1, 1) * s['mass']), mu=mat['mu'] * (1 + rng.uniform(-1, 1) * s['mu']),
                 mu_plan=mat['mu'], thrust=mat['thrust_N'], pad_N=mat['pad_N'], lying=p['name'] in c.get('lying', ()))
        if p['shape'] == 'box':
            q['half'] = size / 2
        elif p['shape'] == 'bottle':                       # body, then neck and cap along +z
            q['r'], h = size[0] / 2, size[1]
            q['body_h'], q['neck_r'] = .70 * h, .28 * size[0]
            q['z0'], q['z1'] = -.42 * h, .28 * h           # body from z0 to z1, centre of mass at 0
            q['top'] = .58 * h
            q['half'] = np.array([q['r'], q['r'], h / 2])
        else:
            q['r'], q['z1'] = size[0] / 2, size[-1] / 2
            q['z0'] = -q['z1']
            q['half'] = np.array([q['r'], q['r'], q['z1']])
        out.append(q)
    return out


def part_xml(q):
    """body, extra mesh assets and collision geom names of one part"""
    n, h, asset = q['name'], q['half'], ''
    col = lambda name, typ, size, pos='0 0 0': f'<geom name="{name}" class="part" type="{typ}" size="{fmt(size)}" pos="{pos}"/>'
    vis = lambda typ, size, mat, pos='0 0 0': f'<geom class="pvis" type="{typ}" size="{fmt(size)}" pos="{pos}" material="{mat}"/>'
    m, names = q['mass'], [n]
    if q['shape'] == 'box':
        g = col(n, 'box', h) + vis('box', h, q['color'])
        I = m / 3 * np.array([h[1] ** 2 + h[2] ** 2, h[0] ** 2 + h[2] ** 2, h[0] ** 2 + h[1] ** 2])
        if q['material'] == 'cardboard':
            g += vis('box', (h[0] + 3e-4, .007, h[2] + 3e-4), 'p_tape')
    else:
        r, L = q['r'], q['z1'] - q['z0']
        I = m * np.array([r * r / 4 + L * L / 12, r * r / 4 + L * L / 12, r * r / 2])
        g = col(n, 'cylinder', (r, L / 2), fmt(0, 0, (q['z0'] + q['z1']) / 2))
        R, Z = r / MM, q['z1'] / MM
        if q['shape'] == 'tube':
            ri = q['size'][1] / 2 / MM
            I = m * np.array([(r * r + (ri * MM) ** 2) / 4 + L * L / 12] * 2 + [(r * r + (ri * MM) ** 2) / 2])
            asset = revolve(f'v_{n}', [(ri, -Z), (R - .6, -Z), (R, -Z + .6), (R, Z - .6), (R - .6, Z), (ri, Z)])
        elif q['shape'] == 'cyl':
            asset = revolve(f'v_{n}', [(0, -Z), (R - 1, -Z), (R, -Z + 1), (R, Z - 1), (R - 1, Z), (0, Z)])
        else:
            z0, rn, t = q['z0'] / MM, q['neck_r'] / MM, q['top'] / MM
            asset = revolve(f'v_{n}', [(0, z0), (R - 2.5, z0), (R, z0 + 2.5), (R, Z - 2), (R - 1.5, Z + 1), (rn - 1, Z + 7), (rn - 1, t - 4), (0, t - 4)])
            asset += revolve(f'v_{n}_cap', [(0, t - 13), (rn + .4, t - 13), (rn + .4, t - .8), (rn - .4, t), (0, t)])
            c, e = (q['z1'] + q['top']) / 2, (q['top'] - q['z1']) / 2
            g += col(f'{n}_neck', 'cylinder', (q['neck_r'] + .0004, e), fmt(0, 0, c)) + f'<geom class="pvis" type="mesh" mesh="v_{n}_cap" material="p_cap"/>'
            names.append(f'{n}_neck')
        g += f'<geom class="pvis" type="mesh" mesh="v_{n}" material="{q["color"]}"/>'
    # a little spin damping stands in for rolling resistance
    return (f'<body name="{n}" pos="0 0 -1"><freejoint name="{n}"/>'
            f'<inertial pos="0 0 0" mass="{fmt(m)}" diaginertia="{fmt(I)}"/>{g}</body>'), asset, names, float(I.min() / .35)


# ---- fixed things ---------------------------------------------------------------------------------
def bin_xml(name, c, pos, mat, mesh):
    """octagon bin with walls that lean out by draft_deg. Every wall is one box in its own tilted plane"""
    (x, y), h, w, f, k, mu = np.array(c['outer']) * MM, c['height'] * MM, c['wall'] * MM, c['floor'] * MM, c['corner_cut'] * MM, c['mu']
    t = c.get('draft_deg', 0) * RAD
    lean = h * math.tan(t)                                           # how far the rim stands out over the floor
    a, b, d = x / 2, y / 2, math.sqrt(.5)
    fric = f'friction="{mu} .003 .0001"'
    out = [f'<geom name="{name}_floor" class="fix" type="box" size="{fmt(a - lean, b - lean, f / 2)}" pos="{fmt(0, 0, f / 2)}" {fric}/>']
    walls = [('e', (1, 0), (a, 0), b - k), ('w', (-1, 0), (-a, 0), b - k), ('n', (0, 1), (0, b), a - k), ('s', (0, -1), (0, -b), a - k)]
    walls += [(f'c{i}', (sx * d, sy * d), (sx * (a - k / 2), sy * (b - k / 2)), k * d) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))]
    for i, (nx, ny), mid, half in walls:                             # n: outward, mid: middle of the wall outside at the rim, half: half length
        R = np.column_stack([(ny, -nx, 0), (nx * math.cos(t), ny * math.cos(t), -math.sin(t)), (nx * math.sin(t), ny * math.sin(t), math.cos(t))])
        out.append(f'<geom name="{name}_{i}" class="fix" type="box" size="{fmt(half, w / 2, h / 2 / math.cos(t))}" '
                   f'pos="{fmt(np.array([*mid, h / 2]) - np.array([nx, ny, 0]) * lean / 2 - R[:, 1] * w / 2)}" quat="{fmt(quat(R))}" {fric}/>')
    return f'<body name="{name}" pos="{fmt(pos)}"><geom class="cvis" type="mesh" mesh="{mesh}" material="{mat}"/>{"".join(out)}</body>'


def cell_boxes(board):
    """simple boxes for the things the arm could touch, limits in mm: x, y, z"""
    B = {'bed': ((0, 900), (0, 600), (600, 750)), 'robot_plate': ((0, 220), (0, 230), (750, 760)), 'cable_deck': ((0, 220), (232, 600), (750, 759)),
         'board': (board['x'], board['y'], (750, board['top_z'])), 'mast': ((880, 900), (600, 620), (750, 1600)), 'boom': ((380, 880), (600, 620), (1540, 1560)),
         'cell_camera': ((385, 475), (529, 600), (1506, 1540)), 'laptop': ((909, 1229), (210, 590), (728, 975)), 'stop_button': ((920, 980), (-20, 40), (690, 779))}
    out = ''
    for k, lim in B.items():
        lim = np.array(lim) * MM
        out += f'<geom name="{k}" class="fix" type="box" pos="{fmt(lim.mean(1))}" size="{fmt((lim[:, 1] - lim[:, 0]) / 2)}"/>\n'
    return out


def bins_of(sc):
    """name of the mesh and measures of the source and of the target bin. Only the source bin changes, see common.BIN"""
    source = {'shallow': 'bin', 'deep': 'deep_bin', 'tray': 'tray'}[common.BIN]
    return {'source': (source, sc[source]), 'target': ('bin', sc['bin'])}


def scene(seed=0, parts=None, look='', extra='', gripper_cfg=None, table=None):
    """returns the MJCF text and a dict with what the run needs to know. table: no bins, the parts stand on the board. dict(source=(x, y), target=(x, y), box=measures of the two fields, mm)"""
    sc = load('scene')
    parts = make_parts(seed) if parts is None else parts
    px = [part_xml(q) for q in parts]
    pairs = [(g, q['mu'], 'stand' if q.get('stand') else q['shape'] == 'box') for q, x in zip(parts, px) for g in x[2]]
    hand, box = hands.hand(), bins_of(sc) if table is None else {k: (None, table['box']) for k in ('source', 'target')}
    if gripper_cfg:
        hand.cfg = gripper_cfg
    grip = hand.mjcf(pairs)
    r = sc['robot']
    base = np.array([*r['axis_xy'], r['mount_z']]) * MM
    Rb = rot('z', r['yaw_deg'] * RAD)
    arm = arm_model.arm(base, Rb, grip['body'], r['scale_link_mass_to_16.5kg'])
    top = sc['task_board']['top_z'] * MM
    bins = {k: np.array([*np.array(sc[k + '_bin']['center'] if table is None else table[k]) * MM, top]) for k in ('source', 'target')}
    mats = sorted(p.stem for p in (ASSETS / 'cell').glob('*.stl'))
    asset = '\n'.join(f'<mesh name="cell_{k}" file="cell/{k}.stl" scale=".001 .001 .001" inertia="shell"/>' for k in mats)
    asset += ''.join(f'<mesh name="{k}" file="parts/{k}.stl" scale=".001 .001 .001" inertia="shell"/>' for k in sorted({b[0] for b in box.values() if b[0]})) + ''.join(x[1] for x in px)
    c = box['source'][1]
    fz = c['height'] * MM + .150                                     # a wall in the air above the rim, only while the bin is filled
    a, b = np.array(c['outer']) / 2 * MM
    fence = ''.join(f'<geom name="fence_{i}" class="fix" contype="0" conaffinity="2" type="box" group="4" size="{fmt(s)}" pos="{fmt(bins["source"] + p)}" rgba="1 0 0 .2"/>' for i, (s, p) in enumerate((
        ((.01, b + .02, .15), (a + .0076, 0, fz)), ((.01, b + .02, .15), (-a - .0076, 0, fz)), ((a + .02, .01, .15), (0, b + .0076, fz)), ((a + .02, .01, .15), (0, -b - .0076, fz)))) if table is None)
    xml = f'''<mujoco model="cobot gripper picking">
  <compiler angle="radian" meshdir="../assets" autolimits="true"/>
  {OPTION}
  <statistic center=".45 .3 .85" extent="1.2"/>
  <visual><global offwidth="1920" offheight="1200"/><quality shadowsize="8192"/><map znear=".02" zfar="20"/></visual>
  <default>{grip['default']}{arm['default']}
    <default class="cvis"><geom contype="0" conaffinity="0" group="1" mass="0"/></default>
    <default class="pvis"><geom contype="0" conaffinity="0" group="1" mass="0"/></default>
    <default class="fix"><geom contype="1" conaffinity="2" group="3" friction=".35 .003 .0001" solref=".005 1" rgba=".5 .5 .5 .3"/></default>
    <default class="part"><geom contype="2" conaffinity="3" group="3" mass="0" friction=".3 .003 .0001" solref=".005 1" solimp=".95 .99 .001" rgba=".9 .7 .2 .5"/></default>
  </default>
  <asset>{asset}{grip['asset']}{arm['asset']}{materials()}</asset>
  <worldbody>{look}
    <geom name="ground" type="plane" size="6 6 .1" material="floor" contype="1" conaffinity="2" group="1"/>
    {''.join(f'<geom class="cvis" type="mesh" mesh="cell_{k}" material="{k}"/>' for k in mats)}
    {cell_boxes(sc['task_board'])}{fence}
    {''.join(bin_xml(k, box[k][1], bins[k], mat, box[k][0]) for k, mat in (('source', 'bin_a'), ('target', 'bin_b')) if box[k][0])}
    {arm['body']}
    {''.join(x[0] for x in px)}
  </worldbody>
  <tendon>{grip.get('tendon', '')}</tendon>
  <contact>{grip['contact']}</contact>
  <equality>{grip['equality']}</equality>
  <actuator>{arm['actuator']}{grip['actuator']}</actuator>
  <sensor>{grip['sensor']}{arm['sensor']}</sensor>{extra}
</mujoco>'''
    Tb = np.eye(4)
    Tb[:3, :3], Tb[:3, 3] = Rb, base + [0, 0, arm_model.BASE_LIFT]
    return xml, dict(parts=parts, geoms=[x[2] for x in px], damping=[x[3] for x in px], bins=bins, box={k: b[1] for k, b in box.items()}, base=Tb, limits=sc['limits'], seed=seed, hand=hand)


def compile_scene(seed=0, **k):
    """MjModel and info of one run"""
    import mujoco
    xml, info = scene(seed, **k)
    m = mujoco.MjModel.from_xml_string(xml.replace('meshdir="../assets"', f'meshdir="{ASSETS.as_posix()}"'))
    for q, c in zip(info['parts'], info['damping']):
        v = m.jnt_dofadr[m.joint(q['name']).id]
        m.dof_damping[v + 3:v + 6] = c
    return m, info


def write(seed=0):
    """model/scene.xml, for a look in the MuJoCo viewer"""
    MODEL.mkdir(exist_ok=True)
    (MODEL / 'scene.xml').write_text(scene(seed)[0], encoding='utf-8')
    m, _ = compile_scene(seed)
    print('wrote', MODEL / 'scene.xml', f'| {m.nbody} bodies, {m.nv} dof, {m.ngeom} geoms, {m.nmesh} meshes')


if __name__ == '__main__':
    write()
