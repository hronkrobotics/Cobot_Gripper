"""Builds OLGA Link, OLGA Rail or OLGA Iris as MJCF from config/<gripper>.json and assets/<gripper>/, both written by from_cad.py.

Link: the inner arm, the outer arm and the knuckle with the finger are bodies on real pins. Each side is a closed loop (a connect
constraint at the fourth pin). Rail: each jaw is one slide. Iris: each arm is one hinge, its finger is an upright round post. The motor is
a joint of its own. ak45.py couples it to all fingers.
Run it alone to write model/<gripper>.xml:  python olga_model.py link"""
import json
import math
import sys

import numpy as np

import common
from ak45 import ROTOR, Controller, Drive
from common import ASSETS, MM, MODEL, OPTION, fmt, load, rot
from hands import Two

LINE_R = 1.5                                                             # radius (mm) of the contact lines on the pads
POST_PIECE = 8.0                                                         # longest piece (mm) of a round finger of OLGA Iris. One long capsule has a single contact point, which would jump up and down along a standing tube
GROOVE = 1.4, 8.0                                                       # mm: half width of the V groove in the pads of OLGA Link and OLGA Rail, and how far from the tip it ends (mechanical/common/fingers.py)
TWIST = .0053, .0020                                                     # m, torsion friction of one contact = friction x this length. Flat pad, round finger (a small spot)


def names(J):
    """name of every joint: motor, drive_r, drive_l, the others get the name of their body"""
    out = {g: f'j_{g}' for g, b in J['bodies'].items() if b['joint']}
    out[J['motor']] = 'motor'
    return {**out, **{J['drive_joint'][s]: f'drive_{s}' for s in J['finger']}}


def gripper(J, parts=(), line_r=LINE_R):
    """MJCF pieces. line_r: radius (mm) of the contact lines on the pads. parts: (geom name, friction, kind) of everything the pads may touch.
    kind: True for a box, False for a round part, 'stand' for a round part that stands upright between the fingers"""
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
    three = len(J['finger']) == 3
    pieces = len(post_pieces(J)) if three else len(J['pad']['r']['lines'])
    for s in J['finger'] if three else ():                               # a round finger: capsules end to end, together one even cylinder, and below them a cylinder with a flat end
        p, g = J['pad'][s], J['finger'][s]
        o, (x, y), r = np.array(B[g]['origin']), p['post'], p['r']
        for i, (z0, z1) in enumerate(post_pieces(J)):
            geoms[g].append(f'<geom name="line_{s}_{i}" class="gline" type="capsule" fromto="{fmt((np.array([x, y, z0]) - o) * MM, (np.array([x, y, z1]) - o) * MM)}" size="{fmt(r * MM)}"/>')
        z0, z1 = p['z']
        geoms[g].append(f'<geom name="pad_{s}" class="gpad" type="cylinder" pos="{fmt((np.array([x, y, (z0 + z1) / 2]) - o) * MM)}" size="{fmt(r * MM, (z1 - z0) / 2 * MM)}"/>')
        geoms[g].append(f'<geom name="end_{s}" class="gline" type="cylinder" pos="{fmt((np.array([x, y, z1 - r / 2 - .1]) - o) * MM)}" size="{fmt(r * MM, (r / 2 + .1) * MM)}"/>')
        geoms[g].append(f'<site name="pad_{s}" pos="{fmt((np.array([x, y, (z0 + z1) / 2]) - o) * MM)}" size=".002" group="4"/>')
    for s, sg in () if three else (('r', 1), ('l', -1)):
        p, g = J['pad'][s], J['finger'][s]
        o, x = B[g]['origin'], p['face']
        L = p['lines']
        for i, (y, z0, z1) in enumerate(L):
            geoms[g].append(f'<geom name="line_{s}_{i}" class="gline" type="capsule" fromto="{fmt((np.array([x + sg * line_r, y, z0 + line_r]) - o) * MM, (np.array([x + sg * line_r, y, z1 - line_r]) - o) * MM)}" size="{fmt(line_r * MM)}"/>')
        lo, hi = np.array([min(x, x + sg * p['thick']), p['y'][0] + .25, p['z'][0]]), np.array([max(x, x + sg * p['thick']), p['y'][1] - .25, p['z'][1] - .3])
        geoms[g].append(f'<geom name="pad_{s}" class="gpad" type="box" pos="{fmt(((lo + hi) / 2 - o) * MM)}" size="{fmt((hi - lo) / 2 * MM)}"/>')
        geoms[g].append(f'<site name="pad_{s}" pos="{fmt((np.array([x, 0, (p["z"][0] + p["z"][1]) / 2]) - o) * MM)}" size=".002" group="4"/>')
    stand = not three and any(flat == 'stand' for _, _, flat in parts)
    for s, sg in (('r', 1), ('l', -1)) if stand else ():
        g = J['finger'][s]
        for i, (lo, hi) in enumerate(pad_pieces(J, s, sg)):
            geoms[g].append(f'<geom name="pad_{s}_{i}" class="gline" type="box" pos="{fmt(((lo + hi) / 2 - B[g]["origin"]) * MM)}" size="{fmt((hi - lo) / 2 * MM)}"/>')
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
    <default class="grip"><pair condim="4" solref=".004 1" solimp=".99 .999 .001"/></default>
    <default class="stand"><pair condim="4" solref=".004 1" solimp=".9 .95 .001"/></default>'''      # softer, so that the force spreads along the line where a standing part touches
    # what touches a part. Two fingers: the lines for flat parts, the box for round ones, the stack of boxes for round ones that stand. Three fingers: every piece of the post
    touch = lambda s, flat: [*(f'line_{s}_{i}' for i in range(pieces)), f'end_{s}'] if three else [f'pad_{s}_{i}' for i in range(len(pad_pieces(J, s, 1)))] if flat == 'stand' else \
        [f'line_{s}_{i}' for i in range(pieces)] if flat else [f'pad_{s}']
    spin = lambda flat: TWIST[1 if three or flat == 'stand' else 0]      # a stack of pieces makes up the line by itself, each piece is a small spot
    return dict(asset='\n'.join(asset), body=body(J['fixed']), default=default,
                equality=''.join(f'<connect name="loop_{i}" site1="loop_{i}a" site2="loop_{i}b" solref=".004 1" solimp=".99 .999 .001"/>\n' for i in range(len(J['loops']))),
                actuator='<motor name="motor" joint="motor"/>', sensor='<force name="flange_f" site="flange"/><torque name="flange_t" site="flange"/>',
                tendon=''.join(f'<spatial name="cord_{i}" width="{fmt(c["radius"] * MM)}" rgba="{fmt(c["colour"])} 1"><site site="cord_{i}a"/><site site="cord_{i}b"/></spatial>' for i, c in enumerate(J['cords'])),
                contact=''.join(f'<pair name="{a}_{g}" class="{'stand' if flat == 'stand' else 'grip'}" geom1="{a}" geom2="{g}" friction="{fmt(mu, mu, mu * spin(flat), .0001, .0001)}"/>\n'
                                for g, mu, flat in parts for s in J['finger'] for a in touch(s, flat)))


def pad_pieces(J, s, sg):
    """lowest and highest corner (mm) of the boxes that a flat pad is made of for an upright round part. It touches the pad along a line, and one box gives
    only one or two points of that line. So the pad is a stack of pieces, as high as those of a round finger. The V groove is the gap between two halves"""
    p = J['pad'][s]
    (z0, z1), (y0, y1), x = p['z'], p['y'], sorted((p['face'], p['face'] + sg * p['thick']))
    n = math.ceil((z1 - GROOVE[1] - z0) / POST_PIECE)
    z = [*np.linspace(z0, z1 - GROOVE[1], n + 1), z1 - .3]
    return [np.array([[x[0], a, lo], [x[1], b, hi]]) for lo, hi in zip(z[:-2], z[1:-1]) for a, b in ((y0 + .25, -GROOVE[0]), (GROOVE[0], y1 - .25))] + [np.array([[x[0], y0 + .25, z[-2]], [x[1], y1 - .25, z[-1]]])]


def post_pieces(J):
    """(from, to) in mm along a round finger: the pieces that are capsules. The last one ends one radius before the tip, the flat end does the rest"""
    p = next(iter(J['pad'].values()))
    z0, z1 = p['z'][0], p['z'][1] - p['r']
    n = math.ceil((z1 - z0) / POST_PIECE)
    return [(z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n) for i in range(n)]


def standalone(J, block=None, down=True):
    """gripper alone in free space, tips down by default. block: dict(size_mm, mass, mu, z = centre below the flange in m).
    size_mm: x, y, z of a box, or diameter and length of an upright round part, which is what three fingers need"""
    round_ = bool(block) and len(block['size_mm']) == 2
    g = gripper(J, parts=[('block', block['mu'], not round_)] if block else ())
    ob = ''
    if block:
        a, b, c = np.array(block['size_mm']) * MM / 2 if not round_ else (*np.array(block['size_mm']) * MM / 2, 0)
        ob = (f'<body name="block" pos="0 0 {fmt(-block["z"] if down else block["z"])}"><freejoint name="block"/>'
              f'<geom name="block" type="{"cylinder" if round_ else "box"}" size="{fmt(a, b) if round_ else fmt(a, b, c)}" mass="{fmt(block["mass"])}" rgba=".75 .45 .2 1" contype="0" conaffinity="0"/></body>')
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


class Hand(Two):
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
        p = next(iter(J['pad'].values()))
        self.PAD_H = p['z'][1] * MM - p['z'][0] * MM - .001
        self.KEYS = ''.join(J['finger'])
        self.COUNT = len(self.KEYS)
        if self.COUNT == 3:
            self.r, self.PAD_W = p['r'] * MM, 2 * p['r'] * MM              # radius of a finger
            self.MAX = float(J['opening'][-1]) * MM - .002
            self.W_MAX = self.MAX - .008
            x = np.array([self._way(g, p['post']) for g, p in zip(J['finger'].values(), J['pad'].values())])      # middle of every finger over the opening
            self.turn = np.unwrap(np.arctan2(x[0, :, 1], x[0, :, 0]))      # the three fingers turn round the middle of the hand while they close
            e = self.r + .0015 + np.hypot(*x[0, 0])                        # closed hand that pushes something: one finger ahead, or two
            self.PUSH = ((0, e), (1, np.hypot(*x[0, 0]) / 2 + self.r + .0015))
        self.n = names(J)
        self.curve = {n: np.array(J['bodies'][g]['joint']['curve']) * (MM if J['bodies'][g]['joint']['kind'] == 'slide' else math.pi / 180) for g, n in self.n.items()}

    def _way(self, g, at):
        """where a point at (x, y) mm of the closed arm g is at every opening, m"""
        b = self.J['bodies'][g]
        o, a = np.array(b['origin'][:2]), np.radians(b['joint']['curve']) * b['joint']['axis'][2]
        v, c, s = np.array(at) - o, np.cos(a), np.sin(a)
        return np.column_stack([o[0] + c * v[0] - s * v[1], o[1] + s * v[0] + c * v[1]]) * MM

    def dirs(self, w):
        if self.COUNT == 2:
            return super().dirs(w)
        a = float(np.interp(w, self.o, self.turn)) + np.arange(3) * 2 * math.pi / 3
        return np.column_stack([np.cos(a), np.sin(a)])

    def grip_frame(self, w):
        return np.eye(3) if self.COUNT == 2 else rot('z', float(np.interp(w, self.o, self.turn)))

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

    def force(self, q):
        """N for each finger. All fingers together press the same on every hand: 2 x 30 N or 3 x 20 N"""
        return q['pad_N'] * 2 / self.COUNT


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
