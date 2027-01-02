"""Tests the MuJoCo model and the URDF of a gripper against its table.
    python test_robot.py <folder with the models> <folder with table.py>       export_robot.py calls this by itself
Writes results/<gripper>_tests.csv, _frames.csv, _force.csv, _plots.png, _look.png next to the model folder. Exit code 1 when a test fails.
All numbers are simulated. Nothing was measured on hardware."""
import csv
import importlib.util
import math
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / 'mechanical' / 'cadkit')]
import joints as jt                                                    # noqa: E402
from asm import Asm                                                    # noqa: E402
from frames import matrix4                                             # noqa: E402
from gripper_sim import Gripper, folder, info, load                    # noqa: E402

G = 9.81
ROWS = []


def note(test, value, unit, limit, ok):
    """one line of the result table. ok None: only information"""
    ROWS.append([test, f'{value:.5g}' if isinstance(value, float) else value, unit, limit, '' if ok is None else 'ok' if ok else 'FAIL'])
    print(f'   {"" if ok is None else "ok  " if ok else "FAIL"} {test}: {ROWS[-1][1]} {unit}' + (f'  (limit {limit})' if limit != '' else ''))


def diff(d, m, bodies, want, offset=None, skip=()):
    """largest (mm, degrees) of all bodies against the table, relative to the fixed group"""
    b0 = next(iter(bodies))
    inv = np.linalg.inv(want[b0])

    def pose(g):
        T = np.eye(4)
        b = d.body(bodies[g])
        T[:3, :3], T[:3, 3] = b.xmat.reshape(3, 3), b.xpos * 1000
        if offset:
            T[:3, 3] += T[:3, :3] @ np.array(offset[bodies[g]])
        return T
    P0 = np.linalg.inv(pose(b0))
    out = {}
    for g in bodies:
        if bodies[g] in skip:
            continue
        A, B = P0 @ pose(g), inv @ want[g]
        R = A[:3, :3].T @ B[:3, :3]
        s = np.linalg.norm([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
        out[g] = np.linalg.norm(A[:3, 3] - B[:3, 3]), math.degrees(math.atan2(s, np.trace(R) - 1))
    return max(v[0] for v in out.values()), max(v[1] for v in out.values())


def frames(name, J, T, m, d, g):
    """1. joints placed by the curves  2. the motor drives, everything follows  3. URDF, mimic joints from the file, the others from the curves"""
    want = lambda o: {k: np.array(matrix4(f)) for k, f in T.groups(o).items()}
    lo, hi = J['openings_mm']
    f = folder(name)
    text = (f / f'{f.name}.urdf').read_text(encoding='utf8')
    u = text.replace('<link name="flange"/>', f'<mujoco><compiler meshdir="{f.as_posix()}/meshes" strippath="true" balanceinertia="false" discardvisual="true" fusestatic="false"/></mujoco><link name="flange"/>', 1)
    mu = mujoco.MjModel.from_xml_string(u)
    du = mujoco.MjData(mu)
    mimic, lead = {}, next(k for k, v in J['joints'].items() if v['lead'])
    for j in ET.fromstring(text).iter('joint'):
        if j.find('mimic') is not None:
            q = j.find('mimic')
            mimic[j.get('name')] = q.get('joint'), float(q.get('multiplier')), float(q.get('offset'))
    cur = lambda n, o: np.interp(o, J['curves']['opening_mm'], J['curves'].get(n + '_m', J['curves'].get(n + '_rad')))
    rows, x = [], np.linspace(lo, hi, 21)
    for o in x:
        g.set_opening(o / 1000)
        a = diff(d, m, J['bodies'], want(o), None, J['stretched'])
        for n in J['joints']:
            v = mimic[n][1] * cur(lead, o) + mimic[n][2] if n in mimic else cur(n, o)
            du.qpos[mu.joint(n).qposadr[0]] = v
        mujoco.mj_forward(mu, du)
        rows.append([o, *a, 0, 0, *diff(du, mu, J['bodies'], want(o), J['link_offset_mm'], J['stretched'])])
    m.opt.gravity[:] = 0, 0, 9.81                                      # tips down, seen from the gripper
    g.set_opening(lo / 1000)
    for i, o in enumerate(np.clip(x, lo + 1, hi - 1)):                 # the ends themselves rest against pads and stops
        g.move(o / 1000, speed=0.1)
        for _ in range(3000):
            g.step()
            if g.obj:
                break
        g.step(200)
        now = g.opening() * 1000                                       # compare at the angle the motor really has
        rows[i][3:5] = diff(d, m, J['bodies'], want(now), None, J['stretched'])
    R = np.array(rows)
    save(name, 'frames', 'opening_mm,model_mm,model_deg,driven_mm,driven_deg,urdf_mm,urdf_deg', R)
    e = R.max(0)
    note('MuJoCo frames, joints on their curves, 21 openings', e[1], 'mm', 0.02, e[1] < .02)
    note('  same, angle', e[2], 'deg', 0.02, e[2] < .02)
    note('MuJoCo frames, driven by the motor alone, tips down, springs on', e[3], 'mm', 0.2, e[3] < .2)
    note('  same, angle', e[4], 'deg', 0.2, e[4] < .2)
    note('URDF frames, 21 openings', e[5], 'mm', 0.02, e[5] < .02)
    note('  same, angle', e[6], 'deg', 0.02, e[6] < .02)
    note('URDF joints besides the leading one: with mimic / published by the driver', f'{len(mimic)} / {len(J["joints"]) - len(mimic) - 1}', '', '', None)
    w = J['mass_table_kg']
    note('mass of the MuJoCo model', float(m.body_mass.sum()) * 1000, 'g', f'{w * 1000:.1f} in the table', abs(m.body_mass.sum() - w) < 1e-4)
    ur = sum(float(q.get('value')) for q in ET.fromstring(text).iter('mass'))
    note('mass of the URDF', ur * 1000, 'g', f'{w * 1000:.1f} in the table', abs(ur - w) < 1e-4)
    ros = (f / f'{f.name}_ros.urdf').read_text(encoding='utf8')
    miss = [q for q in set(re.findall(r'filename="package://\w+/([^"]+)"', ros)) if not (f.parent / q).exists()]
    note('meshes missing for the ROS paths', len(miss), '', 0, not miss)
    big = max(q.stat().st_size for q in (f / 'meshes').glob('*.stl')) / 1000
    note('biggest mesh file', big, 'kB', 300, big < 300)
    whole = sum(q.stat().st_size for q in (f / 'meshes').glob('*.stl')) / 1000
    note('all mesh files of this hand, they are in the repository', whole, 'kB', 2000, whole < 2000)
    return R


def grip(name, width, force, mass=0.2, dt=0.001, zmax=40):
    """closes on a block without weight, between round fingers on a round part, returns the running simulation after it has settled"""
    m, J = load(name, block=dict(size_mm=(width, 24, zmax), mass=mass))
    m.opt.timestep = dt
    m.opt.gravity[:] = 0
    d = mujoco.MjData(m)
    g = Gripper(m, d, J)
    g.set_opening(min((width + 8) / 1000, J['openings_mm'][1] / 1000))
    g.move(0.0, speed=0.05, force=force)
    for _ in range(int(2 / dt)):
        g.step()
        if g.obj:
            break
    g.step(int(.4 / dt))
    return g


def finger_names(J):
    """names of the pads in the order of Gripper.pad_forces(). Three round fingers: seen from the camera side of the hand"""
    return ['front', 'left', 'right'] if len(J.get('pads', 'rl')) == 3 else ['right', 'left']


def what(J):
    """what the hand holds in these tests"""
    return 'round part' if 'pads' in J else 'block'


def forces(name, J):
    rows, who = [], finger_names(J)
    three, n = len(who) == 3, 3 + len(who)
    part = what(J)
    for w in (10, 50, 100, 130):
        for F in (10, 15, 20, 25) if three else (15, 30, 60, 90):      # three fingers share one motor, each gets less
            g = grip(name, w, F)
            f = np.mean([(g.step(), g.pad_forces())[1] for _ in range(100)], 0)
            T = g.torque_for(F, w / 1000)
            cap = min(F, g.force_for(g.most(w / 1000), w / 1000))
            rows.append([w, F, cap, *f, T, g.opening() * 1000, g.obj])
    R = np.array(rows, float)
    save(name, 'force', 'block_mm,commanded_N,possible_N,' + ','.join(f'{q}_pad_N' for q in who) + ',motor_torque_model_Nm,opening_mm,object_flag', R)
    a = R[R[:, 0] == 50]
    for r in a:
        note(f'pad force on a 50 mm {part}, {r[1]:.0f} N commanded', r[3:n].sum() / len(who), 'N', f'{r[2]:.1f} +/- 10 % or 2 N', abs(r[3:n].sum() / len(who) - r[2]) < max(2, .1 * r[2]))
    e = np.abs(R[:, 3:n].mean(1) - R[:, 2])
    note(f'largest difference to the command, {part}s 10 to 130 mm', float(e.max()), 'N', 5, e.max() < 5)
    e = np.ptp(R[:, 3:n], axis=1).max()
    note('largest difference between the three fingers' if three else 'largest difference right to left', float(e), 'N', 5, e < 5)
    note('part seen in the jaws (flag 2)', f'{int((R[:, n + 2] == 2).sum())} of {len(R)}', '', 'all', bool((R[:, n + 2] == 2).all()))
    note('  dry friction could shift the real force by, at 50 mm', g.band(.05), 'N', '+ or -', None)
    h = g.most(.05)
    if three:                                                          # ask for more than the torque limit allows
        g = grip(name, 50, 45)
        f = float(np.mean([(g.step(), g.pad_forces())[1] for _ in range(100)]))
        note('pad force on a 50 mm round part, 45 N commanded, more than the torque limit allows', f, 'N', f'{g.force_for(h, .05):.1f} +/- 10 %', abs(f / g.force_for(h, .05) - 1) < .1)
    note('strongest grip of the model at 50 mm, motor torque ' + f'{h:.4g} N m', g.force_for(h, .05), 'N', '', None)
    note(f"  same with {100 - 100 * J['motor']['efficiency']:.0f} % lost between motor and pads", g.force_for(h * J['motor']['efficiency'], .05), 'N', '', None)
    return R


def shake(name, J):
    """1 kg block, tips down, 1 g side shake at 5 Hz along x, y, z, 2 s each"""
    out, n = [], len(finger_names(J))
    tries = (60, 45, 30) if n == 2 else (28, 24, 20)                   # 28 N is the most that three fingers get at 50 mm
    for F in tries:                                                    # commanded grip
        g = grip(name, 50, F, mass=1.0, zmax=50)
        b = g.d.body('block')
        hist = []
        for i in range(7000):
            t = i * 1e-3
            a = np.zeros(3)
            if 1 <= t:
                a[int((t - 1) // 2)] = G * math.sin(2 * math.pi * 5 * t)
            g.m.opt.gravity[:] = a + [0, 0, G * min(1, t * 5)]
            g.step()
            if i == 990:
                p0 = b.xpos.copy()
            if i % 10 == 0:
                hist.append([t, *g.pad_forces(), *b.xpos * 1000])
        slip = float(np.linalg.norm(b.xpos - p0) * 1000)
        H = np.array(hist)
        out.append((F, slip, H))
        need = 2 * G / (n * .35)
        note(f'1 kg {what(J)}, {F} N on every pad, shaken with 1 g for 6 s: moved', slip, 'mm', 1 if F == tries[0] else '', slip < 1 if F == tries[0] else None)
    note('  grip that simple friction asks for at 1 g up and down (0.35)', need, 'N', '', None)
    low = 24 // n
    g = grip(name, 50, low, mass=1.0, zmax=50)                         # a test that must slip, else the friction in the model is wrong
    z = g.d.body('block').xpos[2]
    g.m.opt.gravity[:] = 0, 0, G
    g.step(1000)
    slip = float(g.d.body('block').xpos[2] - z) * 1000
    note(f'1 kg {what(J)} hangs still at {low} N, simple friction asks for {need / 2:.1f} N: slides in 1 s', slip, 'mm', 'over 2', slip > 2)
    return out


def brake_times(name, wide):
    """seconds until an open and empty hand is closed, with the full model of the brake: (plug pulled, its switch begins at 3 V; 24 V stay on and only the motor driver is dead)"""
    root = HERE.parents[2]
    f = root / 'mechanical' / name / 'calc.py'
    if 'def snap(' in f.read_text(encoding='utf8'):                    # OLGA Iris has three fingers, its own calculation knows that
        q = importlib.util.module_from_spec(importlib.util.spec_from_file_location('calc_' + name, f))
        q.__spec__.loader.exec_module(q)
        return q.snap(wide)[0], q.snap(wide, robot=24.0)[0]
    sys.path.append(str(root / 'dev' / 'tests'))
    import expected_calc as E
    h = E.Hand(name)
    return h.close(wide)[0], h.close(wide, robot=24.0)[0]


def power(name, J):
    F = 60 if len(finger_names(J)) == 2 else 28
    g = grip(name, 50, F, mass=1.0, zmax=50)
    b = g.d.body('block')
    g.m.opt.gravity[:] = 0, 0, G
    g.step(300)
    f0, z0 = g.pad_forces().mean(), b.xpos[2]
    g.power(False)
    A = []
    for i in range(2000):
        g.step()
        if i % 5 == 0:
            A.append([i * 1e-3, g.pad_forces().mean(), (b.xpos[2] - z0) * 1000])
    A = np.array(A)
    want = float(np.interp(50, J['curves']['opening_mm'], J['curves']['spring_N']))
    note(f'power cut with 1 kg at {F} N: force left after 2 s', A[-1, 1], 'N', f'{want:.1f} from the spring, friction left out', A[-1, 1] > want * .95)
    note(f'  the {what(J)} moved', float(A[-1, 2]), 'mm', 1, abs(A[-1, 2]) < 1)
    B = {}
    o, lever = J['curves']['opening_mm'], np.abs(J['curves']['opening_m_per_motor_rad'])
    wide = float(o[lever > .3 * lever.max()][-1])                      # a cam can have a parking place at the end, where the springs cannot turn the motor
    if wide < o[-1]:
        m, _ = load(name)
        m.opt.gravity[:] = 0, 0, G
        g = Gripper(m, mujoco.MjData(m), J)
        g.set_opening(o[-1] / 1000)
        g.step(200)
        g.power(False, brake=False)
        g.step(4000)
        note(f'power cut when parked at {o[-1]:.0f} mm: opening after 4 s', g.true_opening() * 1000, 'mm', f'stays over {o[-1] - 1:.0f}', g.true_opening() * 1000 > o[-1] - 1)
    wide = min(wide, 10 * (wide // 10))                                # Link: 130 mm, as in dev/tests/expected_calc.py
    slow, dead = brake_times(folder(name).name, wide)
    for event, k, full in (('brake works', {}, slow), ('24 V stay on, only the motor driver is dead', dict(volts=24.0), dead), ('no brake at all, the dead motor does not feed its plug', dict(brake=False), None)):       # empty and as wide open as the springs can close
        m, _ = load(name)
        m.opt.gravity[:] = 0, 0, G
        d = mujoco.MjData(m)
        g = Gripper(m, d, J)
        g.set_opening(wide / 1000)
        g.step(200)
        g.power(False, **k)
        h = []
        for i in range(4000):
            g.step()
            h.append([i * 1e-3, g.true_opening() * 1000])
            if h[-1][1] < o[0] + .5:
                break
        h = np.array(h)
        v = float(np.abs(np.gradient(h[:, 1], 1e-3)).max() / 2)
        B[event] = h
        t, head = float(h[-1, 0]), f'power cut at {wide:.0f} mm, empty, {event}: closed after'
        if full:                                                       # one time for one event: the full model gives it, here is only how far this simple one is off
            note(f'{head} {full:.2f} s in the full calculation, this model differs by', round(abs(t - full), 3), 's', .05, abs(t - full) < .05)
        else:
            note(head, round(t, 2), 's', '', None)
        note('  top speed of one finger', v, 'mm/s', '', None)
    return A, B


def rest(name, J):
    """stands still at 70 mm, and holds a block: how much do the fingers tremble"""
    for dt in (.001, .002):
        m, _ = load(name)
        m.opt.timestep = dt
        m.opt.gravity[:] = 0, 0, G
        d = mujoco.MjData(m)
        g = Gripper(m, d, J)
        mid = sum(J['openings_mm']) / 2
        g.set_opening(mid / 1000)
        g.step(int(.6 / dt))
        three = 'pads' in J
        at = lambda d: d.site('pad_1').xpos[1] if three else d.site('pad_r').xpos[0]         # the front finger moves along y
        x = np.array([(g.step(), at(d) if J['fingers'] else d.qpos[g.q])[1] for _ in range(int(1 / dt))]) * 1000
        who, unit = ('finger moves', 'um') if J['fingers'] else ('motor joint moves', 'um or urad')
        note(f'at rest, open {mid:.0f} mm, step {dt * 1000:.0f} ms: {who}', float(np.ptp(x)) * 1000, unit, 1, np.ptp(x) < 1e-3)
        if J['fingers']:
            F = 28 if three else 60
            g = grip(name, 50, F, dt=dt)
            g.m.opt.gravity[:] = 0, 0, G
            g.step(int(.6 / dt))
            q = np.array([(g.step(), [at(g.d) * 1000, g.pad_forces()[0]])[1] for _ in range(int(1 / dt))])
            note(f'holds a {what(J)} with {F} N, step {dt * 1000:.0f} ms: finger moves', float(np.ptp(q[:, 0])) * 1000, 'um', 2, np.ptp(q[:, 0]) < 2e-3)
            note('  force changes by', float(np.ptp(q[:, 1])), 'N', .5, np.ptp(q[:, 1]) < .5)


def speed(name, J):
    if J['fingers']:
        g = grip(name, 50, 28 if 'pads' in J else 60)
        g.m.opt.gravity[:] = 0, 0, G
        m, d, how = g.m, g.d, f'holding a {what(J)}'
    else:
        m, _ = load(name)
        d, how = mujoco.MjData(m), 'alone'
    t = time.perf_counter()
    for _ in range(4000):
        mujoco.mj_step(m, d)
    r = 4000 * m.opt.timestep / (time.perf_counter() - t)
    note(f'run time, {how}, 1 ms step: times faster than real', r, 'x', 'over 1', r > 1)


# ---- results
def save(name, what, head, R):
    p = folder(name).parent / 'results'
    p.mkdir(exist_ok=True)
    np.savetxt(p / f'{folder(name).name}_{what}.csv', R, delimiter=',', fmt='%.5g', header=head, comments='')


def plots(name, J, R, F, S, P):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    BLUE, ORANGE, AQUA, INK, SOFT = '#257de0', '#f47230', '#00b894', '#191919', '#666666'       # the look of dev/simulation/mujoco/plotstyle.py
    plt.rcParams.update({'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'axes.edgecolor': '#b8b8b8', 'axes.titlesize': 11, 'axes.titlelocation': 'left', 'xtick.color': SOFT,
                         'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#e8e8e8', 'axes.axisbelow': True, 'legend.frameon': False, 'legend.fontsize': 9})
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.8), gridspec_kw=dict(hspace=.42, wspace=.24))
    part, top = what(J), 30 if 'pads' in J else 100
    a, worst = ax[0, 0], 1000 * R[:, [1, 3, 5]].max()
    a.set(title='Largest error of the model against the CAD')
    if worst < .5:                                                     # three lines on 0 show nothing
        a.set_axis_off()
        a.text(0, .9, f'Under {max(.1, math.ceil(worst * 10) / 10):g} micrometers at every opening, in the\nMuJoCo model and in the URDF. So there is no curve to show.', transform=a.transAxes, va='top', color=SOFT)
    else:
        a.plot(R[:, 0], R[:, 1] * 1000, color=BLUE, lw=2, label='joints on their curves')
        a.plot(R[:, 0], R[:, 3] * 1000, color=ORANGE, lw=2, label='driven by the motor')
        a.plot(R[:, 0], R[:, 5] * 1000, color=AQUA, lw=2, ls=(0, (4, 2)), label='URDF')
        a.set(xlabel='opening, mm', ylabel='micrometers', ylim=(0, 1.05 * worst))
        a.legend(loc='upper left')
    a = ax[0, 1]
    a.plot([0, top], [0, top], color=SOFT, lw=1.2, ls=(0, (6, 4)))
    for w, c, k in ((10, BLUE, 'o'), (50, ORANGE, 's'), (130, AQUA, '^')):
        q = F[F[:, 0] == w]
        a.scatter(q[:, 1], q[:, 3:-3].mean(1), s=60, color=c, marker=k, edgecolor='white', linewidth=1.4, zorder=4, label=f'{w} mm {part}')
    a.set(title='Force on each pad', xlabel='commanded, N', ylabel='simulated, N', xlim=(0, top), ylim=(0, top))
    a.legend(loc='upper left')
    a = ax[1, 0]
    for (f, _, H), c in zip(S, (BLUE, ORANGE, AQUA)):
        a.plot(H[:, 0], np.linalg.norm(H[:, -3:] - H[99, -3:], axis=1), color=c, lw=1.8, label=f'{f} N on every pad')
    a.set(title=f'1 kg {part} shaken with 1 g at 5 Hz: along x, y, then z', xlabel='time, s', ylabel='moved from its place, mm', xlim=(1, 7), ylim=(0, None))
    a.set_ylim(0, min(a.get_ylim()[1], 10))
    a.legend(loc='upper left')
    a = ax[1, 1]
    for (n, h), c in zip(P[1].items(), (BLUE, ORANGE, AQUA)):
        a.plot(h[:, 0], h[:, 1], color=c, lw=2, label=n.replace(', ', ',\n'))
    wide = max(h[:, 1].max() for h in P[1].values())
    a.set(title='Power cut while open and empty: the springs close it', xlabel='time, s', ylabel='opening, mm', ylim=(0, 1.75 * wide), xlim=(0, None), yticks=range(0, int(wide) + 1, 20))      # room for the names above the curves
    a.legend(loc='upper left')
    fig.suptitle(f"{J['title']}: simulated, nothing measured", x=.125, ha='left', fontsize=12)
    p = folder(name).parent / 'results'
    fig.savefig(p / f'{folder(name).name}_plots.png', dpi=130, bbox_inches='tight')
    plt.close(fig)


def look(name, J):
    """closed, half open, open, and the contact shapes"""
    from PIL import Image
    m, _ = load(name, look=True)
    d = mujoco.MjData(m)
    g = Gripper(m, d, J)
    m.vis.global_.offwidth, m.vis.global_.offheight, m.vis.global_.fovy = 1600, 1200, 30
    r = mujoco.Renderer(m, 700, 640)
    c = mujoco.MjvCamera()
    c.lookat[:] = 0, 0, (J['tcp_mm'] or 120) / 2000
    c.distance, c.azimuth, c.elevation = .62, 235, -18
    im = []
    lo, hi = J['openings_mm']
    for o, contact in ((lo, 0), ((lo + hi) / 2, 0), (hi, 0), ((lo + hi) / 2, 1)):
        g.set_opening(o / 1000)
        v = mujoco.MjvOption()
        v.geomgroup[:] = 0
        v.geomgroup[3 if contact else 2] = 1
        r.update_scene(d, c, v)
        im.append(r.render())
    r.close()
    Image.fromarray(np.hstack(im)).save(folder(name).parent / 'results' / f'{folder(name).name}_look.png')


def main(a):
    name, tab = a[0], a[1]
    J, T = info(name), Asm(tab).T
    print(f'testing {folder(name).name}: {J["title"]}')
    m, _ = load(name)
    d = mujoco.MjData(m)
    R = frames(name, J, T, m, d, Gripper(m, d, J))
    rest(name, J)
    speed(name, J)
    if J['fingers']:
        F, S, P = forces(name, J), shake(name, J), power(name, J)
        plots(name, J, R, F, S, P)
    else:
        print('   no fingers in this table: no grip tests')
    look(name, J)
    p = folder(name).parent / 'results' / f'{folder(name).name}_tests.csv'
    with open(p, 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['test (simulated)', 'value', 'unit', 'limit', 'result'])
        w.writerows(ROWS)
    bad = sum(r[4] == 'FAIL' for r in ROWS)
    print(f'{bad} failed. Results: {p.parent}')
    return 1 if bad else 0


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
