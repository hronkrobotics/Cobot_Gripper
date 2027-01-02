"""Checks of an OLGA gripper alone, before it goes to the bins.  python olga_checks.py link|rail|iris
Writes results/<gripper>/checks.json and results/<gripper>/checks.png"""
import json
import math
import sys

import mujoco
import numpy as np

import common
import olga_model as om
from ak45 import GRIPPING, Controller, Drive
from common import ASSETS, G, MM, load

SLOT = {('link', 'finR'): 2.6, ('link', 'finL'): 2.6}                   # mm a contact piece may stand off the CAD there, 2 elsewhere: it closes the mouth of the slot for the M5 nut, and nothing can get in
RATED_KG, RATED_Z, RATED_R = 3.0, 80.0, 60.0                            # CR3 manual: 3 kg, centre of mass 80 mm ahead of and 60 mm beside the flange
HEAVY = 0.7                                                             # kg, the slug, the heaviest part of the bins


class Rig:
    """gripper alone, tips down, optional block between the pads. xml: another scene around the same gripper"""
    def __init__(self, name, block=None, play=None, xml=None):
        self.J = load(name)
        self.J['gripper_name'] = name
        self.hand = om.Hand(name)
        self.m = mujoco.MjModel.from_xml_string((xml or om.standalone(self.J, block)).replace('../assets', ASSETS.as_posix()))
        self.d = mujoco.MjData(self.m)
        self.set(0.0)
        self.keys = list(self.J['finger'])
        side = lambda n: next((k for k, s in enumerate(self.keys) if n.startswith((f'pad_{s}', f'line_{s}', f'end_{s}'))), -1)
        self.pad_of = np.array([side(self.m.geom(i).name) for i in range(self.m.ngeom)])
        self.dr = Drive(self.m, self.d, self.J, play)
        self.fw = Controller(self.dr)

    def set(self, w):
        """put the hand at opening w (m) without simulating the way there"""
        for n, v in self.hand.joints(w).items():
            self.d.qpos[self.m.jnt_qposadr[self.m.joint(n).id]] = v
        self.d.qvel[:] = 0
        mujoco.mj_forward(self.m, self.d)

    def start(self, w):
        self.set(w)
        self.fw = Controller(self.dr)

    def step(self, n=1, torque=None):
        for _ in range(n):
            if torque is None:
                self.fw.step()
            else:
                self.dr.set(torque)
            self.dr.update()
            mujoco.mj_step(self.m, self.d)

    def pads(self):
        """normal force (N) on each pad"""
        f, out = np.zeros(6), np.zeros(len(self.keys))
        side = self.pad_of[self.d.contact.geom[:self.d.ncon]].reshape(-1, 2).max(1)
        for i in np.flatnonzero(side >= 0):
            mujoco.mj_contactForce(self.m, self.d, i, f)
            out[side[i]] += f[0]
        return out

    def look(self):
        """opening (mm), middle between the fingers away from the middle of the hand (mm), tilt (deg), loop gap (mm), way down of the tips (mm)"""
        d, J = self.d, self.J
        if len(self.keys) == 3:                                             # circle through the middles of the three fingers
            P = np.array([d.site(f'pad_{s}').xpos for s in self.keys])
            (x, y), *_ = np.linalg.lstsq(2 * (P[1:, :2] - P[0, :2]), (P[1:, :2] ** 2).sum(1) - (P[0, :2] ** 2).sum(), rcond=None)
            z = J['pad']['1']['z']
            return 2 * (math.hypot(*(P[0, :2] - (x, y))) / MM - J['pad']['1']['r']), math.hypot(x, y) / MM, 0.0, 0.0, sum(z) / 2 + P[:, 2].mean() / MM
        r, l = d.site('pad_r').xpos, d.site('pad_l').xpos
        tilt = max(math.degrees(math.acos(np.clip((np.trace(d.body(J['finger'][s] if J['finger'][s] != J['fixed'] else 'grip_base').xmat.reshape(3, 3) @ np.diag([1, -1, -1.0])) - 1) / 2, -1, 1))) for s in 'rl')
        gap = max([np.linalg.norm(d.site(f'loop_{i}a').xpos - d.site(f'loop_{i}b').xpos) for i in range(len(J['loops']))], default=0.0)
        mid = (J['pad']['r']['z'][0] + J['pad']['r']['z'][1]) / 2
        return (r[0] - l[0]) / MM, (r[0] + l[0]) / MM, tilt, gap / MM, mid + (r[2] + l[2]) / 2 / MM


def stroke(name):
    """open and close over the whole stroke with the controller, compare with the CAD"""
    r = Rig(name)
    J = r.J
    r.start(.002)
    r.step(200)                                                         # the motor takes up the play against the springs, as before every real move
    r.fw.go(r.hand.MAX / MM, 60, 30)
    R, t_open = [], None
    for phase in (0, 1):
        for i in range(6000):
            r.step()
            if i % 5 == 0:
                w, off, tilt, gap, down = r.look()
                a = math.degrees(r.d.qpos[r.dr.q])
                R.append([a, w, r.fw.g.table(math.radians(a)), off, tilt, gap, down, -float(np.interp(w, J['opening'], J['rise'])), phase, r.dr.torque, r.fw.amps_now])
            if r.fw.obj:
                break
        r.step(200)
        if phase == 0:
            top = r.look()[0]
            r.fw.go(0, 60, 30)
    R = np.array(R)
    # as fast as the controller allows
    r.start(.0005)
    r.step(200)
    t0 = r.d.time
    r.fw.go(r.hand.MAX / MM, 125, 30)
    while r.fw.obj == 0 and r.d.time - t0 < 6:
        r.step()
    t_open = r.d.time - t0
    r.step(200)
    t0 = r.d.time
    r.fw.go(0, 125, 100)
    while r.fw.obj == 0 and r.d.time - t0 < 6:
        r.step()
    t_close = r.d.time - t0
    e = J['motion']['expect']
    out = dict(stroke_mm=[round(R[:, 1].min(), 2), round(top, 2)], opening_error_mm=round(float(np.abs(R[:, 1] - R[:, 2]).max()), 3), left_right_mm=round(float(np.abs(R[:, 3]).max()), 3),
               pad_tilt_deg=round(float(R[:, 4].max()), 4), loop_gap_mm=round(float(R[:, 5].max()), 4), tip_height_error_mm=round(float(np.abs(R[:, 6] - R[:, 7]).max()), 3), tip_goes_mm=[round(-R[:, 6].max(), 1), round(-R[:, 6].min(), 1)],
               motor_turn_deg=round(J['bodies'][J['motor']]['joint']['curve'][-1], 1), open_s=round(t_open, 2), close_s=round(t_close, 2))
    if e.get('curve'):                                                  # motion.json says the same as the table?
        C = np.array(e['curve'])
        if J['opening'][0] > 0:                                          # OLGA Iris: its CAD table starts at 3 mm, motion.json counts the motor angle from where the fingers touch each other
            C[:, 0] -= np.interp(J['opening'][0], C[:, 1], C[:, 0])
        C = C[C[:, 1] >= J['opening'][0]]
        out['motion_json_opening_error_mm'] = round(float(np.abs(np.interp(C[:, 0], J['bodies'][J['motor']]['joint']['curve'], J['opening']) - C[:, 1]).max()), 3)
        out['motion_json_tip_error_mm'] = round(float(np.abs(-np.interp(C[:, 1], J['opening'], J['rise']) - C[:, 3]).max()), 3)
    return R, out


def on_block(name, w, force, mass=.2, mu=.4, known=True, speed=50, play=None):
    """close on a block of width w (mm) with the controller, on a round one with three fingers. Returns the rig, the peak and the settled force"""
    J = load(name)
    tip = J['tip_z'] + float(np.interp(w, J['opening'], J['rise']))
    r = Rig(name, dict(size_mm=(w, 27, 40) if len(J['finger']) == 2 else (w, 40), mass=mass, mu=mu, z=(tip - 20) * MM), play)
    r.m.opt.gravity[:] = 0
    r.start(min(r.hand.MAX / MM, w + 14) * MM)
    r.step(200)                                                         # the motor holds the springs, as before every real grip
    r.fw.go(0, speed, force, w if known else None)
    r.peak, t0 = 0.0, r.d.time
    for i in range(3000):
        r.step()
        r.peak = max(r.peak, float(r.pads().max()))
        if r.fw.obj and i > 20:
            break
    r.t = r.d.time - t0
    for i in range(600):
        r.step()
        r.peak = max(r.peak, float(r.pads().max()))
    return r


def asked(name):
    """forces to try, N for each finger. OLGA Iris: as far as the limit for one printed finger alone lets it go"""
    return (10, 30, 50, 70) if len(load(name)['finger']) == 2 else (8, 15, 20, 25)


# 15 % is allowed for the force: friction holds what the first touch pressed, and the torque constant of the motor alone can be 10 to 14 % off (CONTROL.md)
def forces(name):
    """pad force that the controller reaches, and pad force for a given motor torque against the CAD numbers"""
    A, B = [], []
    for w in (5, 40, 80, 120):
        for F in asked(name):
            r = on_block(name, w, F)
            p = r.pads()
            A.append([w, F, p.mean(), np.ptp(p), r.peak, r.t, r.dr.torque, r.fw.amps_now, r.fw.width() / MM, 1.0 if r.fw.contact == 2 else 0.0])
    J = load(name)
    e = J['motion']['expect'].get('pad_force')
    for w in (5, 40, 80, 120):
        r = on_block(name, w, 30)
        r.m.dof_frictionloss[:] = 0                                      # no friction, so that force and torque can be compared directly
        r.dr.drag, r.dr.eta = 0.0, 1.0
        r.m.dof_damping[r.dr.v] = .05                                    # lets the rotor settle, does nothing at rest
        for T in (0.0, .5, 1.0, 1.5):
            for i in range(300):
                r.step(1, torque=-(T - .5 * max(0.0, 1 - i / 200)) if T else 0.0)
            r.step(200, torque=-T)
            f = r.pads().mean() - r.dr.g.springs(2000 * r.dr.side[0][2](r.d.qpos[r.dr.side[0][0]]))
            if not T:
                bare = f                                                 # springs alone, must be 0
                continue
            slope = r.fw.g.table.both(math.radians(float(np.interp(w, J['opening'], J['bodies'][J['motor']]['joint']['curve']))))[1]
            want = 1000 * T / slope / r.fw.pairs
            ref = float(np.interp(w, [q[0] for q in e], [q[2] for q in e])) * T / 1.5 if e else float('nan')
            if J['motion']['expect'].get('curve'):
                C = np.array(J['motion']['expect']['curve'])
                ref = 1000 * T / float(np.interp(w, C[:, 1], C[:, 2])) / r.fw.pairs
            B.append([w, T, f, want, ref, bare])
    return np.array(A), np.array(B)


ROBOT_G = .25                                                           # g, the hardest acceleration of the tool in the robot programs (scene.json: 2500 mm/s2)


def motor_off(name):
    """grip with 30 N, cut the power, then shake along all three axes for 4 s. Heaviest part of the bins, friction 0.4.
    Shaken with the hardest acceleration of the robot and with 1 g (reported) and with twice the robot (must hold)"""
    out = []
    for w in (5, 45, 60, 130):
        q = dict(width_mm=w)
        for g, tag in ((ROBOT_G, '_robot'), (2 * ROBOT_G, ''), (1.0, '_1g')):
            r = on_block(name, w, 30, mass=HEAVY)
            f0 = r.pads().mean()
            r.fw.power = False
            r.m.opt.gravity[2] = -G
            r.step(300)
            x0, still = r.d.body('block').xpos.copy(), r.pads().mean()
            lo, far = 1e9, 0.0
            for i in range(4000):
                t = i * 1e-3
                a = g * G * math.sin(2 * math.pi * 5 * t) * min(1, t)
                r.m.opt.gravity[:] = (a if t < 2 else 0, a if t >= 2 else 0, -G)
                r.step()
                if i % 10 == 0:
                    lo, far = min(lo, r.pads().min()), max(far, float(np.linalg.norm(r.d.body('block').xpos - x0)) / MM)
            q |= {'force_before_N': round(float(f0), 1), 'force_after_N': round(float(still), 1), 'spring_N': round(float(r.dr.g.springs(w)), 1),
                  'lowest_while_shaking_N' + tag: round(float(lo), 1), 'part_moved_mm' + tag: round(far, 2)}
        out.append(q)
    return out


def flange(name):
    """static load on the robot flange: gripper alone, and with the heaviest part"""
    J = load(name)
    m, c = J['mass_g'] / 1000, np.array(J['com'])
    tip = J['tip_z'] - 22
    M = m + HEAVY
    cc = (m * c + HEAVY * np.array([0, 0, tip])) / M
    out = {}
    for k, (q, x) in dict(empty=(m, c), with_700_g=(M, cc)).items():
        out[k] = dict(kg=round(q, 3), ahead_mm=round(float(x[2]), 1), beside_mm=round(float(np.hypot(x[0], x[1])), 1), bending_Nm=round(q * G * float(np.linalg.norm(x)) * MM, 2), allowed_Nm=round(RATED_KG * G * RATED_Z * MM, 2))
    room = RATED_KG * G * RATED_Z * MM / G / MM - m * float(np.linalg.norm(c))      # g mm left / 1000
    out['heaviest_part_at_the_fingertip_kg'] = round(min(RATED_KG - m, room / tip), 2)
    return out


ROOM_AT = (10, 25, 50, 75, 100, 125)                                    # mm over the fingertips


def room(name, w=40, open_=10):
    """how much free room the hand needs around a part of width w (mm) that it is about to grip, by height over the fingertips:
    beside the part along the closing direction, and to each side across it. From the contact shapes, opened by open_ (mm)"""
    from hands import hand
    if name == 'first_design':
        import first_model
        m = mujoco.MjModel.from_xml_string(first_model.standalone().replace('../assets', ASSETS.as_posix()))
        d = mujoco.MjData(m)
        for n, v in hand(name).joints((w + open_) * MM).items():
            d.qpos[m.jnt_qposadr[m.joint(n).id]] = v
        mujoco.mj_forward(m, d)
    else:
        r = Rig(name)
        r.set((w + open_) * MM)
        m, d = r.m, r.d
    H, G = [], mujoco.mjtGeom
    for i in range(m.ngeom):
        if m.geom(i).name.startswith(hand(name).ALL) and m.geom_type[i] in (G.mjGEOM_MESH, G.mjGEOM_BOX):
            k = m.geom_dataid[i]
            V = m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]] if m.geom_type[i] == G.mjGEOM_MESH else np.array([[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]) * m.geom_size[i]
            H.append((V @ d.geom_xmat[i].reshape(3, 3).T + d.geom_xpos[i]) / MM)
    tip = min(v[:, 2].min() for v in H)                                  # tips down
    out = []
    for h in ROOM_AT:
        x = y = 0.0
        for v in H:                                                      # biggest size of every piece below this height
            up = v[:, 2] - tip
            if up.min() < h:
                from scipy.spatial import ConvexHull
                E = v[ConvexHull(v).simplices][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2, 3)
                u = E[:, :, 2] - tip
                cut = (u[:, 0] - h) * (u[:, 1] - h) < 0
                t = ((h - u[cut, 0]) / (u[cut, 1] - u[cut, 0]))[:, None]
                P = np.vstack([v[up <= h], E[cut, 0] + t * (E[cut, 1] - E[cut, 0])])
                x, y = max(x, np.abs(P[:, 0]).max()), max(y, np.abs(P[:, 1]).max())
        out.append([h, round(float(x - w / 2), 1), round(float(y), 1)])
    return out


def hand_max(name):
    return om.Hand(name).MAX / MM


def main(name=None):
    name = name or common.GRIPPER
    J = load(name)
    S, s = stroke(name)
    A, B = forces(name)
    hits, two = [], len(J['finger']) == 2
    for F, v in ((10, 25), (10, 50), (30, 50), (30, 100), (70, 50), (70, 100)) if two else ((8, 25), (8, 50), (20, 50), (20, 100)):      # like the table in CONTROL.md: nobody tells the width, no slow part
        keep, Controller.PEAK_PER_SPEED = Controller.PEAK_PER_SPEED, 1e-3
        r = on_block(name, 40, F, known=False, speed=v)
        Controller.PEAK_PER_SPEED = keep
        hits.append(dict(asked_N=F, finger_speed_mm_s=v, peak_N=round(r.peak, 1), settled_N=round(float(r.pads().mean()), 1)))
    H, L = motor_off(name), flange(name)
    err = A[:, 2] - A[:, 1]
    bend = lambda w: J['motion']['play_mm'] + 2 * float(np.interp(w, *np.array(J['motion']['spring'], float).T)) / float(np.interp(w, *np.array(J['motion']['stiffness'], float).T))
    s['play_and_spring_bend_mm'] = [round(bend(0), 2), round(bend(140), 2)]                    # so much the pads stand closer than the motor angle says
    ref = np.where(np.isfinite(B[:, 4]), B[:, 4], B[:, 3])
    res = dict(gripper=J['title'], status=J['status'], cad=J['source_sha1'], stroke=s,
               force=dict(controller_error_N=[round(float(err.min()), 2), round(float(err.max()), 2)], left_right_N=round(float(A[:, 3].max()), 2), width_error_mm=round(float(np.abs(A[:, 8] - A[:, 0]).max()), 2),
                          per_torque_error_pct=round(float(np.abs(B[:, 2] / ref - 1).max() * 100), 2), compared_with=J['motion']['expect'].get('from_', 'slope of the CAD table'),
                          per_Nm_N=[[int(w), round(float(B[(B[:, 0] == w) & (B[:, 1] == 1)][0, 2]), 1)] for w in (5, 40, 80, 120)]),
               first_hit=hits, motor_off=H, flange=L, room_beside_a_40_mm_part=[['height over the fingertips', 'beside the part', 'to each side'], *room(name)], contact_shapes=J['contact_check']['groups'])
    near = [g['near_tip']['extra_max_mm'] for g in J['contact_check']['groups'].values() if 'near_tip' in g]
    rest = [g['rest']['extra_max_mm'] <= SLOT.get((J['gripper'], k), 2.0) for k, g in J['contact_check']['groups'].items() if 'rest' in g]
    ok = dict(stroke=s['stroke_mm'][1] > hand_max(name) - bend(140) - .3 and s['stroke_mm'][0] < J['opening'][0] + .3, opening=s['opening_error_mm'] < bend(140) + .3, tip_height=s['tip_height_error_mm'] < .3, loop=s['loop_gap_mm'] < .05, tilt=s['pad_tilt_deg'] < .1,
              motion_json=max(s.get('motion_json_opening_error_mm', 0), s.get('motion_json_tip_error_mm', 0)) < .1, one_turn=s['motor_turn_deg'] < 360, force=bool((np.abs(err) < np.maximum(2, .15 * A[:, 1])).all()), force_per_torque=res['force']['per_torque_error_pct'] < 2,
              found_part=bool(A[:, 9].all()), holds_without_power=all(h['part_moved_mm' if two else 'part_moved_mm_robot'] < 1 and      # the springs of OLGA Iris are weaker: no reserve above what the robot does
                                     h['force_after_N'] > .9 * min(h['spring_N'], 30) for h in H),
              flange=all(q['kg'] <= RATED_KG and q['ahead_mm'] * q['kg'] <= RATED_KG * RATED_Z and q['beside_mm'] <= RATED_R for q in L.values() if isinstance(q, dict)), shapes=max(near) <= .55 and all(rest))
    res['pass'] = {k: bool(v) for k, v in ok.items()}
    out = common.ROOT / ('results' if common.RESULTS.is_relative_to(common.ROOT / 'results') else common.RESULTS.relative_to(common.ROOT).parts[0]) / name
    out.mkdir(parents=True, exist_ok=True)
    (out / 'checks.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if k != 'contact_shapes'}, indent=1))
    plot(out / 'checks.png', J, S, A, H)
    return res


def plot(path, J, S, A, H):
    from plotstyle import AQUA, BLUE, ORANGE, SOFT, dots, plt
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.6), gridspec_kw=dict(hspace=.42, wspace=.24))
    a, up = ax[0, 0], S[:, 8] == 0
    a.plot(S[up, 0], S[up, 1], color=BLUE)
    a.plot(np.array(J['bodies'][J['motor']]['joint']['curve'])[::14], np.array(J['opening'])[::14], 'o', color=ORANGE, ms=5, mec='white')
    a.set(title='Opening against motor angle: simulation (line), CAD (dots)', xlabel='motor, degrees', ylabel='opening, mm')
    a = ax[0, 1]
    a.plot(S[up, 1], -S[up, 6], color=BLUE)
    a.plot(np.array(J['opening'])[::14], np.array(J['rise'])[::14], 'o', color=ORANGE, ms=5, mec='white')
    a.set(title='Height of the fingertips against closed', xlabel='opening, mm', ylabel='further out than closed, mm', ylim=(-22, 6))
    a = ax[1, 0]
    for F, c in zip(asked(common.GRIPPER), (SOFT, AQUA, ORANGE, BLUE)):
        k = A[:, 1] == F
        a.axhline(F, color=c, lw=1, ls=(0, (6, 4)))
        dots(a, A[k, 0], A[k, 2], c)
        dots(a, A[k, 0], A[k, 4], c, s=16)
    a.set(title='Force of each finger: asked (dashed), reached (dots), peak (small dots)', xlabel='part width, mm', ylabel='N', ylim=(0, 95))
    a = ax[1, 1]
    o, f = np.array(J['motion']['spring']).T
    a.plot(o, f, color=BLUE)
    dots(a, [h['width_mm'] for h in H], [h['force_after_N'] for h in H], ORANGE)
    a.set(title='Power off after a 30 N grip: springs (line), force left (dots)', xlabel='part width, mm', ylabel='force of each finger, N', ylim=(0, max(f) * 1.15))
    fig.text(.01, .005, f"{J['title']}, {J['status']}. Everything is calculated, nothing was measured.", fontsize=9, color=SOFT)
    fig.savefig(path, bbox_inches='tight', pad_inches=.15)
    plt.close(fig)


if __name__ == '__main__':
    n = sys.argv[1] if len(sys.argv) > 1 else common.GRIPPER
    common.select(n)
    R = main(n)
    print('PASS' if all(R['pass'].values()) else f"FAILED: {[k for k, v in R['pass'].items() if not v]}")
