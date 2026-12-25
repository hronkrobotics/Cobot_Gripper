"""Numeric checks of the gripper model against the design equations.  python gripper_checks.py
Writes results/first_design/gripper_checks.json and results/first_design/plots/gripper_checks.png"""
import json
import math

import mujoco
import numpy as np

import common
import first_model as gm
from common import G, MM, RAD, ROOT, load
from first_kin import P, TRAVEL, opening_of_rack, pad_force_spec, screw_factors, theta_of_rack, thrust_of_torque
from first_drive import Firmware, ScrewDrive


class Rig:
    """gripper alone, tips down, optional block between the pads"""
    def __init__(self, block=None, cfg=None, mu=None, flex=True, eta=None):
        self.cfg = cfg or load('first_design')
        if eta is not None:
            self.cfg['drive']['gear_and_joint_efficiency'] = eta
        self.m = mujoco.MjModel.from_xml_string(gm.standalone(self.cfg, block, flex=flex).replace('../assets', str(gm.ASSETS.as_posix())))
        self.d = mujoco.MjData(self.m)
        mujoco.mj_forward(self.m, self.d)
        self.dr = ScrewDrive(self.m, self.d, self.cfg, mu)
        self.fw = Firmware(self.dr, self.cfg)
        self.fw.dr.set_torque(0)
        self.pad_of = gm.pad_sides(self.m)

    def set_opening(self, w):
        """put the linkage at opening w (m) without simulating the way there"""
        s = P.rack_z(P.theta(w / MM)) * MM
        th = theta_of_rack(s)
        for n in 'rl':
            for j, v in ((f'driver_{n}', th), (f'follower_{n}', th), (f'knuckle_{n}', -th), (f'flex_{n}', 0)):
                self.d.qpos[self.m.jnt_qposadr[self.m.joint(j).id]] = v
        self.d.qpos[self.dr.q] = s
        self.d.qvel[:] = 0
        self.fw.pos = self.fw.goal = s
        self.d.ctrl[self.dr.a] = s
        mujoco.mj_forward(self.m, self.d)

    def step(self, n=1, fw=True):
        for _ in range(n):
            if fw:
                self.fw.step()
            self.dr.update()
            mujoco.mj_step(self.m, self.d)

    def pad_forces(self):
        """normal force (N) on each pad"""
        f, out = np.zeros(6), np.zeros(2)
        side = self.pad_of[self.d.contact.geom[:self.d.ncon]].reshape(-1, 2).max(1)
        for i in np.flatnonzero(side >= 0):
            mujoco.mj_contactForce(self.m, self.d, i, f)
            out[side[i]] += f[0]
        return out

    def measure(self):
        """opening, tilt (deg), loop gap (mm), height of the pads"""
        d = self.d
        r, l = d.site('pad_r').xpos, d.site('pad_l').xpos
        tilt = max(abs(math.degrees(math.asin(np.clip(d.body(f'finger_{n}').xmat[6], -1, 1)))) for n in 'rl')
        gap = max(np.linalg.norm(d.site(f'loop_k_{n}').xpos - d.site(f'loop_f_{n}').xpos) for n in 'rl') / MM
        return abs(r[0] - l[0]), tilt, gap, -(r[2] + l[2]) / 2


def stroke_check():
    """drive the screw over the whole stroke and compare with the opening equation"""
    r = Rig()
    r.set_opening(0.0)
    r.fw.move(P.STROKE * MM, speed=10)
    rows = []
    z_pad = (P.FINGER_L + gm.finger_shape(r.cfg)['pad_from_mm']) / 2
    for i in range(2600):
        r.step()
        if i % 5 == 0:
            s = r.d.qpos[r.dr.q]
            w, tilt, gap, h = r.measure()
            th = theta_of_rack(s) / RAD
            rows.append([s / MM, w / MM, P.opening(th), tilt, gap, h / MM - (P.seat_z(th) + z_pad), r.dr.motor_torque()])
    R = np.array(rows)
    return R, dict(stroke_mm=[round(R[:, 1].min(), 3), round(R[:, 1].max(), 3)], opening_error_mm=float(np.abs(R[:, 1] - R[:, 2]).max()),
                   loop_gap_mm=float(R[:, 4].max()), pad_tilt_deg=float(R[:, 3].max()), height_error_mm=float(np.abs(R[:, 5]).max()),
                   time_s=float(np.argmax(R[:, 0] > R[:, 0].max() - .01) * 5e-3), peak_torque_Nm=float(np.abs(R[:, 6]).max()))


def grip(w, thrust, mass=.2, mu=.4, speed=None, **k):
    """close on a block of width w (mm), return the rig once the firmware has stopped"""
    r = Rig(dict(size_mm=(w, 27, 40), mass=mass, mu=mu, z=(P.seat_z(P.theta(w)) + P.FINGER_L - 20) * MM), **k)
    r.m.opt.gravity[:] = 0
    r.set_opening((w + 6) * MM)
    r.fw.move(0, speed=speed or r.cfg['drive']['squeeze_mm_s'], thrust=thrust)
    for _ in range(6000):
        r.step()
        if r.fw.obj:
            break
    r.t_stop = r.d.time
    r.stop_force = r.pad_forces()
    r.step(250)
    return r


def force_check():
    """pad force in the model against F_pad = 0.9 F_s x 26 / (2 x 84 cos theta)"""
    rows = []
    for w in (10, 40, 70, 100, 130):
        for Fs in (100, 200, 342):
            r = grip(w, Fs)
            f = r.pad_forces()
            rows.append([w, Fs, f.mean(), abs(f[0] - f[1]), pad_force_spec(Fs, w * MM), r.dr.thrust, r.fw.opening() / MM, r.fw.obj])
    R = np.array(rows, float)
    err = (R[:, 2] / R[:, 4] - 1) * 100
    return R, dict(pad_force_error_pct=[round(err.min(), 2), round(err.max(), 2)], pad_force_error_N=round(float(np.abs(R[:, 2] - R[:, 4]).max()), 2), left_right_difference_N=float(R[:, 3].max()),
                   pad_force_at_342N=[round(R[R[:, 1] == 342][0, 2], 1), round(R[R[:, 1] == 342][-1, 2], 1)],
                   object_flag_ok=bool((R[:, 7] == 2).all()))


def hold_check(seconds=20.0):
    """motor off, 0.7 kg part, gravity plus a 1 g side shake at 5 Hz along and across the pads"""
    r = grip(40, 253, mass=.7)
    f0, s0 = r.pad_forces().mean(), r.d.qpos[r.dr.q]
    z0 = r.d.body('block').xpos.copy()
    rows = []
    n = int(seconds * 1000)
    for i in range(n):
        t = i * 1e-3
        a = G * math.sin(2 * math.pi * 5 * t) * min(1, t)
        r.m.opt.gravity[:] = (a if t % 4 < 2 else 0, a if t % 4 >= 2 else 0, -G)
        r.step()
        if i % 20 == 0:
            rows.append([t, *r.pad_forces(), (r.d.qpos[r.dr.q] - s0) / MM * 1000, np.linalg.norm(r.d.body('block').xpos - z0) / MM, r.dr.motor_torque()])
    R = np.array(rows)
    f, x = R[R[:, 0] > .3, 1:3].mean(1), R[:, 4]
    r.m.opt.gravity[:] = 0
    r.step(500)
    return R, dict(seconds=seconds, motor_torque_Nm=float(np.abs(R[5:, 5]).max()), force_start_N=float(f0), force_end_N=float(r.pad_forces().mean()),
                   force_shaking_N=[float(f.min()), float(f.max())],
                   rack_creep_um=float((r.d.qpos[r.dr.q] - s0) / MM * 1000), part_moved_mm=float(np.linalg.norm(r.d.body('block').xpos - z0) / MM), part_moved_most_mm=float(x.max()))


def lock_limit():
    """lowest screw friction that still holds with the motor off: model against theory"""
    out = []
    for mu in (.04, .06, .08, .085, .09, .10, .14, .18):
        r = grip(40, 253, mu=.4)
        f0 = r.pad_forces().mean()
        r2 = r.dr
        r2.mu = mu
        tl, up, down = screw_factors(mu)
        r2.k_up, r2.k_down = up * gm.TWO_PI_L - 1, 1 + down * gm.TWO_PI_L
        r2.base_rack = 0.0
        r.step(1500)
        out.append([mu, r.pad_forces().mean() / f0])
    lim = math.tan(math.atan(screw_factors(.1)[0])) * math.cos(15 * RAD)
    return np.array(out), lim


def main():
    S, s = stroke_check()
    F, f = force_check()
    H, h = hold_check()
    L, lim = lock_limit()
    held = L[L[:, 1] > .9][:, 0].min()
    lost = L[L[:, 1] <= .9][:, 0].max()
    res = dict(stroke=s, pad_force=f, hold_motor_off=h, self_lock=dict(theory_min_friction=round(lim, 4), model_holds_from=float(held), model_slips_at=float(lost)))
    ok = dict(opening=s['opening_error_mm'] < .1, loop=s['loop_gap_mm'] < .05, force=f['pad_force_error_N'] < 1.0,
              hold=h['force_end_N'] > .97 * h['force_start_N'] and h['part_moved_most_mm'] < .5, lock=lost <= lim <= held + .005)
    res['pass'] = {k: bool(v) for k, v in ok.items()}
    keep, common.RESULTS = common.RESULTS, ROOT / 'results' / 'first_design'
    RESULTS = common.RESULTS
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / 'plots').mkdir(exist_ok=True)
    (RESULTS / 'gripper_checks.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    np.savetxt(RESULTS / 'gripper_checks_force.csv', F, delimiter=',', fmt='%.3f', comments='',
               header='width_mm,screw_thrust_N,pad_force_model_N,left_right_diff_N,pad_force_equation_N,thrust_model_N,opening_from_encoder_mm,object_flag')
    print(json.dumps(res, indent=1))
    plot(S, F, H, L, lim)
    common.RESULTS = keep
    return res


def plot(S, F, H, L, lim):
    from plotstyle import AQUA, BLUE, ORANGE, SOFT, dots, limit, plt, save
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.6), gridspec_kw=dict(hspace=.42, wspace=.24))
    a = ax[0, 0]
    a.plot(S[:, 0], S[:, 1], color=BLUE)
    a.set(title='Opening over the rack stroke', xlabel='rack lift, mm', ylabel='opening, mm')
    a.annotate(f'largest difference from the\nopening equation {np.abs(S[:, 1] - S[:, 2]).max():.3f} mm', (.05, .84), xycoords='axes fraction', color=SOFT, fontsize=9, va='center')
    a = ax[0, 1]
    w = np.linspace(0, 140, 60)
    for Fs, c in ((342, BLUE), (200, ORANGE), (100, AQUA)):
        a.plot(w, [pad_force_spec(Fs, x * MM) for x in w], color=c, lw=1.6)
        k = F[:, 1] == Fs
        dots(a, F[k, 0], F[k, 2], c)
        a.annotate(f'{Fs} N on the screw', (3, pad_force_spec(Fs, 3 * MM)), xytext=(0, 9), textcoords='offset points', color=SOFT, fontsize=9)
    a.set(title='Pad force: equation (lines), model (dots)', xlabel='part width, mm', ylabel='force per pad, N', ylim=(0, 68), xlim=(0, 142))
    a = ax[1, 0]
    a.plot(H[:, 0], H[:, 1:3].mean(1), color=BLUE, lw=1.2)
    a.set(title='Motor off, 700 g part, shaken with 1 g', xlabel='time, s', ylabel='force per pad, N', ylim=(0, 45), xlim=(0, H[-1, 0]))
    a.annotate(f'the part moved {H[:, 4].max():.2f} mm at most, the motor made 0 N m', (.05, .12), xycoords='axes fraction', color=SOFT, fontsize=9)
    a = ax[1, 1]
    a.plot(L[:, 0], L[:, 1] * 100, color=BLUE)
    dots(a, L[:, 0], L[:, 1] * 100, BLUE)
    limit(a, lim, f'theory: holds above {lim:.3f}', axis='x', at=60, ha='left')
    a.set(title='Force left after 1.5 s with the motor off', xlabel='friction in the screw thread', ylabel='% of the grip force', ylim=(-4, 108))
    save(fig, 'gripper_checks.png')


if __name__ == '__main__':
    main()
