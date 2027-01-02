"""Runs a gripper model of this folder in MuJoCo: move, squeeze with a force, read the pads, cut the power.

    from gripper_sim import load, Gripper
    m, info = load('rail', block=dict(size_mm=(50, 24, 40), mass=0.2))          OLGA Iris gets a round part, 50 mm across and 40 high
    d = mujoco.MjData(m); g = Gripper(m, d, info)
    g.move(0.0, force=60)                    close with 60 N on every pad (metres and newton)
    while g.obj == 0: g.step()               0 moves, 1 stopped while opening, 2 stopped while closing (holds a part), 3 is there
    g.pad_forces(), g.opening(), g.power(False)

pieces(name) gives the parts of the MJCF as text, with the same keys as gripper() in dev/simulation/mujoco/gripper_model.py,
so that a scene can put the gripper on a robot arm.  dev/simulation/mujoco/ak45.py has the newer model with the real motor and springs.  Look at a model:  python gripper_sim.py rail
"""
import csv
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
mujoco.set_mju_user_warning(lambda msg: print('MuJoCo:', msg, file=sys.stderr))


def folder(name):
    """'rail' = the folder next to this file, anything with a / = a path"""
    p = Path(name)
    f = p.resolve() if len(p.parts) > 1 else HERE / name
    if not (f / f'{f.name}.json').is_file():
        sys.exit(f'no model in {f}. Make it with: python mechanical/cadkit/export_robot.py {f.name}')
    return f


def info(name):
    """the json of a gripper, with the curves as arrays"""
    f = folder(name)
    J = json.loads((f / f'{f.name}.json').read_text(encoding='utf8'))
    with open(f / f'{f.name}_curves.csv', encoding='utf8') as h:
        r = list(csv.reader(h))
    J['curves'] = dict(zip(r[0], np.array(r[1:], float).T))
    return J


def spec(name, block=None, look=False):
    """MjSpec of the gripper, tips up. block: dict(size_mm, mass) stands between the pads. Between round fingers it is a round part with size_mm[0] as its diameter"""
    f = folder(name)
    s, J = mujoco.MjSpec.from_file(str(f / f'{f.name}.xml')), info(name)
    if block:
        a = np.array(block['size_mm']) / 2000
        z = np.interp(block['size_mm'][0], J['curves']['opening_mm'], J['curves']['tip_height_m']) - 0.02
        b = s.worldbody.add_body(name='block', pos=[0, 0, z])
        b.add_freejoint(name='block')
        shape = dict(type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[a[0], a[2], 0]) if 'pad_radius_mm' in J else dict(type=mujoco.mjtGeom.mjGEOM_BOX, size=a)
        b.add_geom(name='block', mass=block['mass'], contype=2, conaffinity=3, rgba=[.75, .45, .2, 1], **shape)
    if look:
        s.worldbody.add_light(pos=[.4, .8, .9], dir=[-.4, -.8, -.6], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL)
        s.worldbody.add_light(pos=[-.4, -.8, .5], dir=[.4, .8, -.3], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL)
        s.add_texture(name='sky', type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, rgb1=[.94, .95, .96], rgb2=[.94, .95, .96], width=64, height=64)
    return s, J


def load(name, **k):
    s, J = spec(name, **k)
    return s.compile(), J


def pieces(name, prefix=''):
    """dict(asset, body, default, contact, equality, actuator, sensor) as MJCF text. prefix: put in front of the mesh file names of the asset part"""
    f = folder(name)
    t = ET.parse(f / f'{f.name}.xml').getroot()
    for m in t.find('asset'):
        m.set('file', (f / 'meshes' / m.get('file')).as_posix())
        if prefix:
            m.set('name', prefix + m.get('name'))
    if prefix:
        for g in t.iter('geom'):
            if g.get('mesh'):
                g.set('mesh', prefix + g.get('mesh'))
    out = {'body' if k == 'worldbody' else k: ''.join(ET.tostring(e, encoding='unicode') for e in t.find(k)) if t.find(k) is not None else ''
           for k in ('asset', 'worldbody', 'default', 'contact', 'equality', 'actuator', 'sensor')}
    return out


class Gripper:
    def __init__(self, m, d, J):
        self.m, self.d, self.J, self.C = m, d, J, J['curves']
        mo = J['motor']
        self.act = m.actuator(mo['actuator']).id
        j = m.joint(mo['joint'])
        self.q, self.v = j.qposadr[0], j.dofadr[0]
        self.ang = self.C[mo['joint'] + '_rad'] if mo['joint'] + '_rad' in self.C else self.C[mo['joint'] + '_m']
        self.o = self.C['opening_mm'] / 1000
        self.up = 1 if self.ang[-1] > self.ang[0] else -1              # sign of the motor angle that opens
        self.kp = m.actuator_gainprm[self.act, 0]
        self.gain0, self.bias0 = m.actuator_gainprm[self.act].copy(), m.actuator_biasprm[self.act].copy()
        self.names = J.get('pads', ['r', 'l']) if J['fingers'] else []
        self.pads = [m.geom(f'pad_{n}').id for n in self.names]
        self.cap = np.array(J['torque_limit_one_finger_mm_Nm']).T if 'torque_limit_one_finger_mm_Nm' in J else None      # N m over the opening. The firmware cannot see how many fingers touch, so it always keeps the limit for one
        self.goal = self.set = self.o[0]
        self.speed, self.obj, self.on, self.brake, self.volts, self.still = 0.0, 3, True, False, 0.0, 0.0
        self.force = None                                              # limit on every pad (N) of the last closing move
        if J['fingers']:
            self.lever = np.abs(self.C['opening_m_per_motor_rad'])
            self.arm = self.lever * len(self.pads) / 2                 # N m of the motor for 1 N on every pad: with three fingers 1.5 times the way of the opening
            w = np.zeros_like(self.o)
            for s in J['slides']:
                w += J['drag_N'] * np.abs(np.gradient(self.C[s + '_m'], self.o))
            self.drag = w                                              # rail friction seen at one pad
            s = np.zeros_like(self.o)                                  # the spring as the model has it: a straight line on a joint, a little off the wanted curve 'spring_N'
            for k in J['springs']:
                q = self.C.get(k['joint'] + '_rad', self.C.get(k['joint'] + '_m'))
                s += np.abs(k['stiffness'] * (q - k['ref']) * np.gradient(q, self.o))
            self.spring = s * 2 / len(self.pads) if J['springs'] else self.C['spring_N']

    # ---- where it is
    def angle_of(self, w):
        return float(np.interp(w, self.o, self.ang))

    def opening(self):
        """pad to pad distance (m) from the motor angle, like the real one knows it"""
        x = self.ang if self.up > 0 else -self.ang
        return float(np.interp(self.up * self.d.qpos[self.q], x, self.o))

    def set_opening(self, w):
        """puts every joint at opening w (m) without simulating the way"""
        for n in [*self.J['joints'], *self.J.get('helpers', ())]:
            c = self.C[n + '_m'] if n + '_m' in self.C else self.C[n + '_rad']
            self.d.qpos[self.m.joint(n).qposadr[0]] = np.interp(w, self.o, c)
        self.d.qvel[:] = 0
        self.goal = self.set = w
        self.obj = 3
        self.d.ctrl[self.act] = self.angle_of(w)
        mujoco.mj_forward(self.m, self.d)

    # ---- commands
    def torque_for(self, force, w):
        """torque (N m) of the model motor, + closes, for a force (N) on every pad at opening w (m). The spring helps.
        Dry friction is left out: it can add or take band(w) newton, and in the model it fades away once everything stands still.
        The real one needs about 1 / efficiency more, because losses in rack, pins and bearings are not in the model"""
        i = lambda c: float(np.interp(w, self.o, c))
        return (force - i(self.spring)) * i(self.arm)

    def force_for(self, T, w):
        i = lambda c: float(np.interp(w, self.o, c))
        return T / i(self.arm) + i(self.spring)

    def most(self, w):
        """highest closing torque at opening w (m): what the robot plug can feed for ever, or less where the strength of the parts says so"""
        h = self.J['motor']['hold']
        return h if self.cap is None else min(h, float(np.interp(w * 1000, *self.cap)))

    def band(self, w):
        """N on a pad that friction of motor and rails can hide, up or down"""
        i = lambda c: float(np.interp(w, self.o, c))
        return self.J['motor']['friction'] / i(self.arm) + i(self.drag)

    def move(self, w, speed=0.15, force=None):
        """go to opening w (m, cut to the travel) with speed (m/s, both fingers together). force: limit on every pad (N), only for closing"""
        self.goal, self.speed, self.force, self.obj, self.still = float(np.clip(w, self.o[0], self.o[-1])), speed, force, 0, 0.0
        self.set = self.opening()
        self._limit()

    def _limit(self):
        h = self.J['motor']['hold']
        lo, hi = self.most(self.opening()), h                          # lo: strongest closing torque, hi: strongest opening torque
        if self.force is not None and self.goal < self.opening() + 1e-4:
            lo = float(np.clip(self.torque_for(self.force, self.opening()), -h, lo))
        a, b = sorted((-self.up * lo, self.up * hi))
        self.m.actuator_forcerange[self.act] = a, max(b, a + 1e-6)

    def power(self, on, brake=True, volts=0.0):
        """False: the motor has no power. brake: the brake of the board works, the turning motor then feeds it.
        volts: what the robot still gives. 0 = plug pulled, 24 = only the motor driver is dead. The brake then waits until the motor makes more than these 24 V, so the hand snaps shut"""
        self.on, self.brake, self.volts = on, brake and not on, volts
        self.m.actuator_gainprm[self.act] = self.gain0 if on else 0
        self.m.actuator_biasprm[self.act] = self.bias0 if on else 0
        self.d.qfrc_applied[self.v] = 0

    def step(self, n=1):
        dt = self.m.opt.timestep
        for _ in range(n):
            if self.on and self.obj == 0:
                e = self.goal - self.set
                self.set = self.goal if abs(e) <= self.speed * dt else self.set + math.copysign(self.speed * dt, e)
                v = abs(self.d.qvel[self.v]) * (self.lever.max() if self.pads else 1)       # the motor must stand: near a parking place the fingers hardly move while it turns
                self.still = self.still + dt if v < 0.002 else 0.0
                if self.still > 0.05 and abs(self.set - self.opening()) > 0.001:       # commanded on, but it stands
                    self.obj = 2 if self.goal < self.opening() else 1
                elif self.set == self.goal and self.still > 0.05:
                    self.obj = 3
            if self.on and self.force is not None and self.obj in (0, 2):
                self._limit()                                          # the torque for a force changes with the opening
            if self.on:
                over = 0.03 * (1 if self.obj in (0, 2) and self.force is not None and self.goal < self.opening() else 0)     # push a little past the goal, the limit sets the force
                w = self.set if self.obj != 2 else self.goal
                ff = float(np.interp(w, self.o, self.spring * self.arm)) / self.kp if self.pads else 0.0         # carries the spring, so the angle is right
                self.d.ctrl[self.act] = self.angle_of(w) + self.up * (ff - over)
            elif self.brake:
                mo, w = self.J['motor'], self.d.qvel[self.v]
                i = max(mo['kt_out'] * abs(w) - mo['brake_volt'] - self.volts, 0) / mo['brake_ohm']
                self.d.qfrc_applied[self.v] = -math.copysign(mo['kt_out'] * i, w)
            mujoco.mj_step(self.m, self.d)

    # ---- what the pads feel (simulated truth)
    def pad_forces(self):
        f, out = np.zeros(6), np.zeros(len(self.pads))
        for i in range(self.d.ncon):
            c = self.d.contact[i]
            for k, p in enumerate(self.pads):
                if p in (c.geom1, c.geom2):
                    mujoco.mj_contactForce(self.m, self.d, i, f)
                    out[k] += f[0]
        return out

    def true_opening(self):
        if 'pad_radius_mm' in self.J:                                  # round fingers: the round part that fits between them
            return float(2 * (np.mean([np.hypot(*self.d.site(f'pad_{n}').xpos[:2]) for n in self.names]) - self.J['pad_radius_mm'] / 1000))
        return float(self.d.site('pad_r').xpos[0] - self.d.site('pad_l').xpos[0])


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    import mujoco.viewer
    m, J = load(sys.argv[1], look=True)
    mujoco.viewer.launch(m)
