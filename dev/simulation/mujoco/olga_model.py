"""Builds OLGA Link or OLGA Rail as MJCF from config/<gripper>.json and assets/<gripper>/, both written by from_cad.py.

Link: the inner arm, the outer arm and the knuckle with the finger are bodies on real pins. Each side is a closed loop (a connect
constraint at the fourth pin). Rail: each jaw is one slide. The motor is a joint of its own. ak45.py couples it to both sides.
Run it alone to write model/<gripper>.xml:  python olga_model.py link"""
import json
import math
import sys

import numpy as np

import common
from ak45 import ROTOR, Controller, Drive
from common import ASSETS, MM, MODEL, OPTION, fmt, load

LINE_R = 1.5                                                             # radius (mm) of the contact lines on the pads


def names(J):
    """name of every joint: motor, drive_r, drive_l, the others get the name of their body"""
    out = {g: f'j_{g}' for g, b in J['bodies'].items() if b['joint']}
    out[J['motor']] = 'motor'
    return {**out, **{J['drive_joint'][s]: f'drive_{s}' for s in 'rl'}}


def gripper(J, parts=(), line_r=LINE_R):
    """MJCF pieces. line_r: radius (mm) of the contact lines on the pads. parts: (geom name, friction, True if it is a box) of everything the pads may touch"""
    B, name, d = J['bodies'], names(J), J['gripper_name']
    mats, asset, geoms = {}, [], {g: [] for g in B}
    for g, b in B.items():
        for v in b['visual']:
            k = (tuple(v['rgb']), v['look'])
            mats.setdefault(k, f'o_{len(mats)}')
            n = v['file'][:-4]
            asset.append(f'<mesh name="{n}" file="{d}/{v["file"]}" scale=".001 .001 .001" inertia="shell"/>')
            geoms[g].append(f'<geom class="gvis" type="mesh" mesh="{n}" material="{mats[k]}"/>')
        for i, c in enumerate(b['contact']):
            n = c['file'][:-4]
            asset.append(f'<mesh name="{n}" file="{d}/{c["file"]}" scale=".001 .001 .001" inertia="shell"/>')
            side = f'_{b["side"]}' if b['side'] else ''
            geoms[g].append(f'<geom name="{"padc" if c["cls"] == "pad" else c["cls"]}_{g}{i}{side}" class="{"gplan" if c["cls"] == "pad" else "gcol"}" type="mesh" mesh="{n}"/>')
    look = {'metal': (.75, .42), 'plastic': (0, .55), 'soft': (0, .75)}
    for (rgb, l), n in mats.items():
        me, ro = look[l]
        asset.append(f'<material name="{n}" rgba="{fmt(rgb)} 1" roughness="{ro}" metallic="{me if max(rgb) > .4 else me * .4}" specular="{.25 + .4 * me}" shininess="{1 - ro:.2f}"/>')
    # pads: MuJoCo's box against box test jumps between contact points when two faces are nearly parallel, so box shaped parts
    # are touched by five thin upright lines, round parts by one box
    for s, sg in (('r', 1), ('l', -1)):
        p, g = J['pad'][s], J['finger'][s]
        o, x = B[g]['origin'], p['face']
        L = p['lines']
        for i, (y, z0, z1) in enumerate(L):
            geoms[g].append(f'<geom name="line_{s}_{i}" class="gline" type="capsule" fromto="{fmt((np.array([x + sg * line_r, y, z0 + line_r]) - o) * MM, (np.array([x + sg * line_r, y, z1 - line_r]) - o) * MM)}" size="{fmt(line_r * MM)}"/>')
        lo, hi = np.array([min(x, x + sg * p['thick']), p['y'][0] + .25, p['z'][0]]), np.array([max(x, x + sg * p['thick']), p['y'][1] - .25, p['z'][1] - .3])
        geoms[g].append(f'<geom name="pad_{s}" class="gpad" type="box" pos="{fmt(((lo + hi) / 2 - o) * MM)}" size="{fmt((hi - lo) / 2 * MM)}"/>')
        geoms[g].append(f'<site name="pad_{s}" pos="{fmt((np.array([x, 0, (p["z"][0] + p["z"][1]) / 2]) - o) * MM)}" size=".002" group="4"/>')
    for i, c in enumerate(J['cords']):
        for e, (g, x) in zip('ab', c['ends']):
            geoms[g].append(f'<site name="cord_{i}{e}" pos="{fmt((np.array(x) - B[g]["origin"]) * MM)}" size=".001" group="4"/>')
    for i, l in enumerate(J['loops']):
        for e, g in (('a', l['a']), ('b', l['b'])):
            geoms[g].append(f'<site name="loop_{i}{e}" pos="{fmt((np.array(l["point"]) - B[g]["origin"]) * MM)}" size=".002" group="4"/>')

    def joint(g):
        b, n = B[g], name[g]
        j = b['joint']
        u = MM if j['kind'] == 'slide' else math.pi / 180
        c = np.array(j['curve']) * u
        typ = f'type="{"slide" if j["kind"] == "slide" else "hinge"}" axis="{fmt(j["axis"])}"'
        if n == 'motor':
            return f'<joint name="motor" {typ} armature="{ROTOR}" frictionloss="{J["motion"]["drag_Nm"]}" solreffriction=".002 1" solimpfriction=".99 .999 .001" range="{fmt(-.6, c[-1] + .4)}"/>'
        if n.startswith('drive_'):                                       # pads that meet, and the open stop 1 mm after the stroke
            e = c[-1] - float(np.interp(J['opening'][-1] - 1, J['opening'], c))
            r = sorted((c[0], c[-1] + e))
            loss = '.3' if j['kind'] == 'slide' else '.004'
            return f'<joint name="{n}" {typ} damping="{".5" if j["kind"] == "slide" else ".002"}" armature="{".01" if j["kind"] == "slide" else "2e-5"}" frictionloss="{loss}" range="{fmt(*r)}" solreflimit=".004 1" solimplimit=".95 .99 .0005" solreffriction=".002 1" solimpfriction=".99 .999 .001"/>'
        return f'<joint name="{n}" {typ} damping=".002" armature="2e-5" frictionloss=".002" solreffriction=".002 1" solimpfriction=".99 .999 .001"/>'

    def body(g):
        b = B[g]
        o, p = np.array(b['origin']), np.array(B[b['parent']]['origin']) if b['parent'] else np.zeros(3)
        ine = f'<inertial pos="{fmt((np.array(b["com"]) - o) * MM)}" mass="{fmt(b["mass_g"] / 1000)}" fullinertia="{fmt(np.array(b["inertia"]) * 1e-9)}"/>'
        kids = ''.join(body(k) for k, q in B.items() if q['parent'] == g)
        if g == J['fixed']:
            extra = f'<site name="flange" size=".003" group="4"/><site name="tcp" pos="{fmt(0, 0, J["tip_z"] * MM)}" size=".003" group="4"/>'
            return f'\n<body name="grip_base">{ine}{extra}{"".join(geoms[g])}{kids}</body>'
        return f'\n<body name="{g}" pos="{fmt((o - p) * MM)}">{joint(g)}{ine}{"".join(geoms[g])}{kids}</body>'
    default = '''
    <default class="gvis"><geom contype="0" conaffinity="0" group="2" mass="0"/></default>
    <default class="gcol"><geom contype="4" conaffinity="3" group="3" mass="0" friction=".3 .003 .0001" condim="3" rgba=".9 .3 .3 .4"/></default>
    <default class="gplan"><geom contype="0" conaffinity="0" group="3" mass="0" rgba=".3 .3 .9 .4"/></default>
    <default class="gpad"><geom contype="4" conaffinity="1" group="3" mass="0" friction=".3 .003 .0001" rgba=".2 .6 .9 .5"/></default>
    <default class="gline"><geom contype="0" conaffinity="0" group="3" mass="0" rgba=".2 .9 .6 .5"/></default>
    <default class="grip"><pair condim="4" solref=".004 1" solimp=".99 .999 .001"/></default>'''
    n = len(J['pad']['r']['lines'])
    return dict(asset='\n'.join(asset), body=body(J['fixed']), default=default,
                equality=''.join(f'<connect name="loop_{i}" site1="loop_{i}a" site2="loop_{i}b" solref=".004 1" solimp=".99 .999 .001"/>\n' for i in range(len(J['loops']))),
                actuator='<motor name="motor" joint="motor"/>', sensor='<force name="flange_f" site="flange"/><torque name="flange_t" site="flange"/>',
                tendon=''.join(f'<spatial name="cord_{i}" width="{fmt(c["radius"] * MM)}" rgba="{fmt(c["colour"])} 1"><site site="cord_{i}a"/><site site="cord_{i}b"/></spatial>' for i, c in enumerate(J['cords'])),
                contact=''.join(f'<pair name="{a}_{g}" class="grip" geom1="{a}" geom2="{g}" friction="{fmt(mu, mu, mu * .0053, .0001, .0001)}"/>\n'
                                for g, mu, flat in parts for s in 'rl' for a in ([f'line_{s}_{i}' for i in range(n)] if flat else [f'pad_{s}'])))


def standalone(J, block=None, down=True):
    """gripper alone in free space, tips down by default. block: dict(size_mm, mass, mu, z = centre below the flange in m)"""
    g = gripper(J, parts=[('block', block['mu'], True)] if block else ())
    ob = ''
    if block:
        a, b, c = np.array(block['size_mm']) * MM / 2
        ob = (f'<body name="block" pos="0 0 {fmt(-block["z"] if down else block["z"])}"><freejoint name="block"/>'
              f'<geom name="block" type="box" size="{fmt(a, b, c)}" mass="{fmt(block["mass"])}" rgba=".75 .45 .2 1" contype="0" conaffinity="0"/></body>')
    return f'''<mujoco model="{J['title']}">
  <!-- {J['status']}. Written by dev/simulation/mujoco/olga_model.py. The motor is a joint: ak45.py ties it to the fingers, so in the viewer alone the fingers are loose -->
  <compiler angle="radian" meshdir="../assets" autolimits="true"/>
  {OPTION}
  <visual><global offwidth="1600" offheight="1200"/><quality shadowsize="4096"/></visual>
  <default>{g['default']}</default>
  <asset>{g['asset']}</asset>
  <worldbody><light pos=".3 -.6 .8" dir="-.3 .6 -.8" type="directional"/>
    <body name="mount" pos="0 0 0" {'euler="3.14159265358979 0 0"' if down else ''}>{g['body']}</body>
    {ob}
  </worldbody>
  <tendon>{g['tendon']}</tendon>
  <contact>{g['contact']}</contact>
  <equality>{g['equality']}</equality>
  <actuator>{g['actuator']}</actuator>
  <sensor>{g['sensor']}</sensor>
</mujoco>'''


class Hand:
    """what the planner and the state machine need to know about a gripper"""
    PAD_W, W_MAX = .0265, .132                                           # pad width and widest part (m)
    WIDTH_TOL = .0025                                                    # m, how well the measured width must fit the part. Play and bending are in it
    LOW = ('finger_', 'padc_', 'knuckle_')                               # shapes that go down between the parts
    ALL = LOW + ('link_', 'body_')
    PADS = ('padc_',)

    def __init__(self, name):
        J = self.J = load(name)
        J['gripper_name'] = name
        self.name, self.title = name, J['title']
        o = np.array(J['opening'])
        g = np.radians(J['bodies'][J['motor']]['joint']['curve'])
        slope = np.gradient(o, g)
        self.MAX = min(.140, float(o[slope > .4 * slope.max()][-1]) * MM)     # widest opening that the motor still controls well (Link: the cam runs out flat into its parking place)
        self.o, self.rise = o * MM, np.array(J['rise']) * MM
        self.tip = J['tip_z'] * MM
        self.PAD_H = J['pad']['r']['z'][1] * MM - J['pad']['r']['z'][0] * MM - .001
        self.n = names(J)
        self.curve = {n: np.array(J['bodies'][g]['joint']['curve']) * (MM if J['bodies'][g]['joint']['kind'] == 'slide' else math.pi / 180) for g, n in self.n.items()}

    def tip_z(self, w):
        """height of the fingertips above the flange (m) at opening w (m)"""
        return self.tip + float(np.interp(w, self.o, self.rise))

    def dip(self, w, more=.016):
        """how much lower than at w the tips are while the hand closes from w + more (m)"""
        return max(0.0, max(self.tip_z(w + k * more) for k in (.25, .5, .75, 1)) - self.tip_z(w))

    def joints(self, w):
        """{joint name: value} at opening w (m)"""
        return {n: float(np.interp(w, self.o, c)) for n, c in self.curve.items()}

    def mjcf(self, parts):
        r = load('scene').get('tray', {}).get('line_radius_mm') if common.BIN == 'tray' else None
        return gripper(self.J, parts, r or LINE_R)

    def drive(self, m, d):
        dr = Drive(m, d, self.J)
        return dr, Controller(dr)

    @staticmethod
    def force(q):
        return q['pad_N']


def write(name, path=None):
    J = load(name)
    J['gripper_name'] = name
    MODEL.mkdir(exist_ok=True)
    path = path or MODEL / f'{name}.xml'
    path.write_text(standalone(J), encoding='utf-8')
    return path


if __name__ == '__main__':
    import mujoco
    n = sys.argv[1] if len(sys.argv) > 1 else common.GRIPPER
    p = write(n)
    m = mujoco.MjModel.from_xml_path(str(p))
    print('wrote', p, f'| {m.nbody} bodies, {m.nv} dof, {m.ngeom} geoms, {m.nmesh} meshes, {sum(m.body_mass) * 1000:.0f} g')
