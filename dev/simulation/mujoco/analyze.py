"""Turns the runs of one gripper and one bin into tables, plots and one file with all key numbers.

  python analyze.py --gripper link --bin deep     reads results/link/deep/runs.csv, picks.csv and logs/, writes summary.json, by_part.csv, failures.csv and plots/
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

import common
import design
from common import G, MM, load

RATED_KG, RATED_Z, RATED_R = 3.0, 80.0, 60.0                        # CR3 manual: 3 kg, centre of mass 80 mm ahead of and 60 mm beside the flange centre
FEET = np.array([[56, 39], [844, 39], [844, 561], [56, 561]]) * MM  # middle of the four levelling feet, from the cell CAD
WORK = ['APPROACH', 'CLOSE', 'CARRY', 'RELEASE', 'RETRY', 'PUSH']


def wilson(k, n, z=1.96):
    """95 % interval for a success rate, in %"""
    if n == 0:
        return 0.0, 100.0
    p, a = k / n, z * z / n
    m, h = (p + a / 2) / (1 + a), z * math.sqrt(p * (1 - p) / n + a / (4 * n)) / (1 + a)
    return 100 * max(0, m - h), 100 * min(1, m + h)


def rate(k, n):
    lo, hi = wilson(k, n)
    return dict(good=int(k), of=int(n), pct=round(100 * k / max(n, 1), 1), ci95=[round(lo, 1), round(hi, 1)])


def read(folder):
    runs, picks = pd.read_csv(folder / 'runs.csv', keep_default_na=False), pd.read_csv(folder / 'picks.csv')
    logs = [pd.read_csv(f).assign(seed=int(f.name[8:11])) for f in sorted((folder / 'logs').glob('log_seed*.csv.gz'))]
    return runs, picks, pd.concat(logs, ignore_index=True)


def failures(runs, picks):
    """every pick that failed and every part that was not moved by a grip of its own"""
    bad = picks[picks.result != 'ok']
    rows = [dict(seed=r.seed, pick=r.pick, part=r.part, what='pick failed', cause=r.cause) for r in bad.itertuples()]
    for r in runs.itertuples():
        for part in str(r.left_parts).split():
            why = r.stop if r.left and r.stop != 'bin empty' else 'not in the target bin at the end'
            rows.append(dict(seed=r.seed, pick='', part=part, what='part not moved', cause=why))
        for part in str(r.came_along).split():
            rows.append(dict(seed=r.seed, pick='', part=part, what='double pick', cause='came along with another part'))
    return pd.DataFrame(rows, columns=['seed', 'pick', 'part', 'what', 'cause'])


def from_logs(logs, picks):
    """three values per pick that need the logs.
    grip_safety: friction force of both pads / (weight and inertia of the part), lowest value while the part hangs free above the bins
    force_left: lowest pad force on the way up, as a share of the force right after the grip. First design: up to the second squeeze, the motor is off then
    over_s: how long the bending moment at the flange was above the limit of the robot (s)"""
    from scene_model import bins_of
    rows, top, limit = [], (load('scene')['task_board']['top_z'] + max(b[1]['height'] for b in bins_of(load('scene')).values()) + 15), RATED_KG * G * RATED_Z * MM
    work = logs[logs.state.isin(['CLOSE', 'CARRY', 'RELEASE', 'RETRY'])]
    for (seed, pick), g in work.groupby(['seed', 'pick']):
        q = picks[(picks.seed == seed) & (picks['pick'] == pick)]
        if not len(q):
            continue
        dt = float(np.median(np.diff(g.t_s))) if len(g) > 1 else .04
        c, safe = g[(g.state == 'CARRY') & (g.part_z_mm > top)], float('nan')
        if len(c) > 5:
            a = np.diff(c[['part_x_mm', 'part_y_mm', 'part_z_mm']].to_numpy() * MM, 2, axis=0) / dt ** 2
            safe = float(((pads(c).sum(axis=1) * q.mu.iloc[0]).to_numpy()[1:-1] / (np.linalg.norm(a + [0, 0, G], axis=1) * q.mass_g.iloc[0] / 1000)).min())
        c = g[g.state == 'CARRY']
        n, z = pads(c).mean(axis=1).to_numpy(), c.part_z_mm.to_numpy()
        k = int(np.argmax(z > z[0] + 37)) if len(z) and z.max() > z[0] + 37 else 0      # the second squeeze comes 40 mm up
        left = float(n[:k].min() / q.pad_N.iloc[0]) if k else float('nan')
        rows.append(dict(seed=seed, pick=pick, grip_safety=safe, force_left=left, over_s=float((np.hypot(g.flange_tx_Nm, g.flange_ty_Nm) > limit).sum() * dt)))
    return pd.DataFrame(rows, columns=['seed', 'pick', 'grip_safety', 'force_left', 'over_s'])


def pads(log):
    """the normal force of every finger, one column each: two fingers are called r and l, three fingers 1 2 3"""
    return log.filter(regex=r'^pad_._N$')


def gripper_mass(opening_mm):
    """mass (kg) and centre of mass (mm, flange frame) of the gripper model at an opening"""
    import mujoco
    if common.GRIPPER == 'first_design':
        import first_checks
        r = first_checks.Rig(cfg=load('first_design'))
        r.set_opening(opening_mm * MM)
    else:
        import olga_checks
        r = olga_checks.Rig(common.GRIPPER)
        r.set(opening_mm * MM)
    b = r.m.body('grip_base').id
    mujoco.mj_comPos(r.m, r.d)
    c = r.d.xmat[b].reshape(3, 3).T @ (r.d.subtree_com[b] - r.d.xpos[b]) / MM
    return float(r.m.body_subtreemass[b]), c


def tipping(logs, cell):
    """moment that holds the cell down over each edge of the feet, with the logged load of the arm on its base plate.
    Returns the smallest share of the moment at rest and the margin (holding / tipping moment), like the table of the cell"""
    sc = load('scene')['robot']
    a = math.radians(sc['yaw_deg'])
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    f = -logs[['base_fx_N', 'base_fy_N', 'base_fz_N']].to_numpy() @ R.T          # load of the arm on the cell, cell frame
    t = -logs[['base_mx_Nm', 'base_my_Nm', 'base_mz_Nm']].to_numpy() @ R.T
    p = np.array([*sc['axis_xy'], sc['mount_z']]) * MM
    mid, out = FEET.mean(0), {}
    for k, name in enumerate(('front', 'right', 'back', 'left')):
        q0, q1 = FEET[k], FEET[(k + 1) % 4]
        e = (q1 - q0) / np.linalg.norm(q1 - q0)
        n = np.array([-e[1], e[0], 0])
        n *= np.sign(n[:2] @ (mid - q0))                             # points into the cell
        axis = np.cross(n, [0, 0, 1])                                # turning this way tips the cell over the edge
        r = p - np.array([*q0, 0])
        hold_arm = -(np.cross(r, f) + t) @ axis
        hold_cell = cell['mass_kg'] * G * float((np.array([*cell['com_mm']]) * MM - [*q0, 0]) @ n)
        rest = hold_cell + np.median(hold_arm)
        out[name] = dict(holding_at_rest_Nm=round(rest, 1), lowest_holding_Nm=round(hold_cell + hold_arm.min(), 1), margin=round(rest / max(rest - hold_cell - hold_arm.min(), 1e-6), 1))
    return out


def head(folder, runs, picks, fails, good):
    """the first lines of summary.json"""
    J = design.of(folder, common.GRIPPER)
    rng, share = np.random.default_rng(0), (runs.own_grip / runs.parts).to_numpy()
    boot = np.array([rng.choice(share, len(share)).mean() for _ in range(4000)]) * 100
    once = picks[picks.attempt == 1]
    return dict(
        gripper=J['title'], status=J['status'], bin=common.BIN,
        runs=len(runs), seeds=f'{runs.seed.min()} to {runs.seed.max()}', parts=int(runs.parts.sum()), simulated_minutes=round(runs.time_s.sum() / 60, 1),
        parts_moved=rate(runs.own_grip.sum(), runs.parts.sum()), parts_moved_ci95_whole_runs_resampled=[round(np.percentile(boot, 2.5), 1), round(np.percentile(boot, 97.5), 1)],
        pick_attempts=rate(good, len(picks)), first_attempts=rate((once.result == 'ok').sum(), len(once)), bins_emptied=rate((runs.left == 0).sum(), len(runs)),
        came_along=int((runs.moved - runs.own_grip).sum()), left_in_the_bin=int(runs.left.sum()), outside=int(runs.outside.sum()),
        arm_stops=int((runs.stop.str.startswith('arm stopped')).sum()), pushes=dict(total=int(runs.pushes.sum()), runs_with_pushes=int((runs.pushes > 0).sum()), per_run=round(runs.pushes.mean(), 1)),
        failed_picks=fails[fails.what == 'pick failed'].cause.value_counts().to_dict(), parts_not_moved=fails[fails.what != 'pick failed'].cause.value_counts().to_dict())


def nothing(folder, runs, picks, fails):
    """tables of a batch in which not one part was moved"""
    names = [q['name'] for q in load('tray' if common.BIN == 'tray' else 'parts')['parts']]
    pd.DataFrame([dict(part=k, attempts=int((picks.part == k).sum()), good=0, not_moved=int((fails[fails.what != 'pick failed'].part == k).sum())) for k in names]).to_csv(folder / 'by_part.csv', index=False)
    out = {**head(folder, runs, picks, fails, 0), 'cycle_s': None}
    (folder / 'summary.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    return out


def main(folder=None):
    folder = Path(folder or common.RESULTS)
    first, tray = common.GRIPPER == 'first_design', common.BIN == 'tray'
    runs, picks, logs = read(folder)
    fails = failures(runs, picks)
    fails.to_csv(folder / 'failures.csv', index=False)
    if not (picks.result == 'ok').any():
        return nothing(folder, runs, picks, fails)
    picks = picks.merge(from_logs(logs, picks), on=['seed', 'pick'], how='left')
    ok = picks[picks.result == 'ok']
    n = int(runs.parts.sum())

    # ---- table by part ----
    rows = []
    for name in [q['name'] for q in load('tray' if tray else 'parts')['parts']]:
        a, g = picks[picks.part == name], ok[ok.part == name]
        lo, hi = wilson(len(g), len(a))
        if not len(a):
            rows.append(dict(part=name, attempts=0, good=0, not_moved=int((fails[fails.what != 'pick failed'].part == name).sum())))
            continue
        rows.append(dict(part=name, mass_g=round(a.mass_g.mean(), 1 if tray else None), grip_width_mm=f'{a.width_mm.min():.0f} to {a.width_mm.max():.0f}', attempts=len(a), good=len(g), good_pct=round(100 * len(g) / max(len(a), 1), 1),
                         ci95_low=round(lo, 1), ci95_high=round(hi, 1), not_moved=int((fails[fails.what != 'pick failed'].part == name).sum()), cycle_s_median=round(g.cycle_s.median(), 2), pad_N=round(g.pad_N.mean(), 1),
                         slip_mm_median=round(g.slip_mm.median(), 2), slip_mm_95=round(g.slip_mm.quantile(.95), 2), slip_mm_max=round(g.slip_mm.max(), 2), grip_safety_median=round(g.grip_safety.median(), 1), grip_safety_lowest=round(g.grip_safety.min(), 1),
                         peak_flange_N=round(g.peak_flange_N.max(), 1), peak_bend_Nm=round(g.peak_bend_Nm.max(), 2)))
    T = pd.DataFrame(rows)
    T.to_csv(folder / 'by_part.csv', index=False)

    # ---- load on the robot ----
    m0, c0 = gripper_mass(40)
    L = ok.dropna(subset=['held_z_mm']).copy()
    L['total_kg'] = m0 + L.mass_g / 1000
    L['com_z'] = (m0 * c0[2] + L.mass_g / 1000 * L.held_z_mm) / L.total_kg
    L['com_r'] = np.hypot(m0 * c0[0] + L.mass_g / 1000 * L.held_x_mm, m0 * c0[1] + L.mass_g / 1000 * L.held_y_mm) / L.total_kg
    L['level_Nm'] = L.total_kg * G * np.hypot(L.com_z, L.com_r) * MM            # bending moment if the tool were held level
    bend0, twist0 = RATED_KG * G * RATED_Z * MM, RATED_KG * G * RATED_R * MM
    heavy = L.loc[L.total_kg.idxmax()]
    z_part = L.held_z_mm.median()
    free_g = (bend0 / G / MM - m0 * c0[2]) / z_part * 1000
    load_ = dict(gripper_kg=round(m0, 3), gripper_com_z_mm=round(float(c0[2]), 1), gripper_com_side_mm=round(float(np.hypot(c0[0], c0[1])), 1), rated_kg=RATED_KG, rated_com_mm=[RATED_Z, RATED_R],
                 rated_bending_Nm=round(bend0, 2), rated_twist_Nm=round(twist0, 2), gripper_alone_level_Nm=round(m0 * G * float(np.hypot(c0[2], np.hypot(c0[0], c0[1]))) * MM, 2), heaviest_total_kg=round(heavy.total_kg, 2), heaviest_com_z_mm=round(heavy.com_z, 1),
                 heaviest_com_side_mm=round(heavy.com_r, 1), heaviest_level_Nm=round(heavy.level_Nm, 2), part_mass_g_that_reaches_rated_bending_when_level=round(free_g),
                 peak_bending_Nm=dict(median=round(ok.peak_bend_Nm.median(), 2), p95=round(ok.peak_bend_Nm.quantile(.95), 2), max=round(ok.peak_bend_Nm.max(), 2), picks_over_rated=int((ok.peak_bend_Nm > bend0).sum()), longest_time_over_s=round(ok.over_s.max(), 2)),
                 peak_twist_Nm=dict(median=round(ok.peak_twist_Nm.median(), 3), max=round(ok.peak_twist_Nm.max(), 2), picks_over_rated=int((ok.peak_twist_Nm > twist0).sum())),
                 peak_flange_force_N=dict(median=round(ok.peak_flange_N.median(), 1), p95=round(ok.peak_flange_N.quantile(.95), 1), max=round(ok.peak_flange_N.max(), 1)), rated_weight_N=round(RATED_KG * G, 1))

    # ---- time ----
    dt = logs.groupby('seed').t_s.diff().median()
    phase = logs[logs.state.isin(WORK)].groupby('state').size().reindex(WORK, fill_value=0) * dt / len(runs)
    rest = runs.time_s.mean() - phase.sum()
    joints = {f'j{i}': dict(top_speed_deg_s=round(logs[f'dq{i}_deg_s'].abs().max(), 1), top_torque_Nm=round(logs[f'tau{i}_Nm'].abs().max(), 1), torque_at_ready_pose_Nm=round(logs[logs.state == 'DONE'][f'tau{i}_Nm'].abs().median(), 1)) for i in range(1, 7)}
    out = dict(
        **head(folder, runs, picks, fails, len(ok)),
        cycle_s=dict(median=round(ok.cycle_s.median(), 2), p10=round(ok.cycle_s.quantile(.1), 2), p90=round(ok.cycle_s.quantile(.9), 2), p95=round(ok.cycle_s.quantile(.95), 2), max=round(ok.cycle_s.max(), 1)), run_time_s=dict(median=round(runs.time_s.median(), 1), max=round(runs.time_s.max(), 1)),
        parts_per_minute=round(runs.own_grip.sum() / runs.time_s.sum() * 60, 1), seconds_per_run_by_state={**{k.lower(): round(v, 1) for k, v in phase.items()}, 'other': round(rest, 1)},
        slip_mm=dict(median=round(ok.slip_mm.median(), 2), p95=round(ok.slip_mm.quantile(.95), 2), max=round(ok.slip_mm.max(), 1)), place_error_mm=dict(median=round(ok.place_error_mm.median(), 1), p95=round(ok.place_error_mm.quantile(.95), 1)),
        turned_over_3_deg=int((ok.turn_deg > 3).sum()), largest_turn_deg=round(ok.turn_deg.max()), grip_safety=dict(lowest=round(ok.grip_safety.min(), 1), p5=round(ok.grip_safety.quantile(.05), 1), median=round(ok.grip_safety.median(), 1)),
        force_left_on_the_way_up=dict(picks_below_90_pct=int((ok.force_left < .9).sum()), lowest_pct=round(100 * ok.force_left.min())), peak_pad_N=round(ok.peak_pad_N.max(), 1), asked_pad_N={k: v['pad_N'] for k, v in load('tray' if tray else 'parts')['materials'].items()} if not first else None, runs_with_program_error=int(runs.error.notna().sum()) if 'error' in runs else 0,
        top_joint_speed_deg_s=float(runs.top_joint_speed_deg_s.max()), joint_speed_cap_deg_s=180 * load('scene')['limits']['speed_fraction'],
        top_joint_acc_deg_s2=int(runs.top_joint_acc_deg_s2.max()), joint_acc_limit_deg_s2=load('scene')['limits']['joint_acc_deg_s2'], top_stop_acc_deg_s2=int(runs.top_stop_acc_deg_s2.max()), joints=joints, load_on_robot=load_)
    try:
        cell = load('cell_mass')
        hit = logs.seed.isin(runs.seed[runs.stop.str.startswith('arm stopped')])      # runs in which the arm hit something hard count apart
        out['tipping'] = dict(cell_mass_kg=cell['mass_kg'], cell_com_mm=cell['com_mm'], edges=tipping(logs[~hit], cell), edges_in_runs_with_an_arm_stop=tipping(logs[hit], cell) if hit.any() else None)
    except FileNotFoundError:
        pass
    (folder / 'summary.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    if len(ok) > 5:
        plots(runs, picks, ok, logs, T[T.attempts > 0].reset_index(drop=True), L, out, phase, rest)
    return out


def plots(runs, picks, ok, logs, T, L, out, phase, rest):
    from matplotlib.patches import Rectangle
    from plotstyle import AQUA, BLUE, INK, ORANGE, SOFT, dots, limit, plt, save

    # ---- success ----
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.9), gridspec_kw=dict(width_ratios=[1, 1.25], wspace=.42))
    rows = [('first try', 'first_attempts'), ('any try', 'pick_attempts'), ('parts moved', 'parts_moved'), ('bins emptied', 'bins_emptied')]
    for ax, data in ((a, [(k, out[v]['pct'], *out[v]['ci95'], f"{out[v]['good']} of {out[v]['of']}") for k, v in rows]),
                     (b, [(r.part, r.good_pct, r.ci95_low, r.ci95_high, f'{r.good} of {r.attempts}') for r in T.itertuples()])):
        for i, (name, p, lo, hi, txt) in enumerate(data):
            ax.plot([lo, hi], [i, i], color=BLUE, lw=2.4, alpha=.45, solid_capstyle='round')
            dots(ax, p, i, BLUE)
            ax.annotate(txt, (1.02, i), xycoords=('axes fraction', 'data'), va='center', color=SOFT, fontsize=9)
        ax.set(yticks=range(len(data)), yticklabels=[d[0] for d in data], ylim=(len(data) - .5, -.5), xlabel='%')
        ax.tick_params(axis='y', length=0, labelcolor=INK)
        ax.grid(axis='y', visible=False)
        lo = min(d[2] for d in data)
        ax.set_xlim(math.floor(lo / 10) * 10 - .5, 100.8)
    a.set_title('All runs, with 95 % interval')
    b.set_title('Grips that worked, by part')
    save(fig, 'success.png')

    # ---- time ----
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 5.4), gridspec_kw=dict(height_ratios=[2.6, 1], hspace=.62))
    x = ok.cycle_s
    a.hist(x, bins=np.arange(math.floor(x.min() * 4) / 4, x.max() + .25, .25), color=BLUE, rwidth=.86)
    a.set(title='Time for one pick and place, from plan to release', xlabel='seconds', ylabel='picks')
    a.grid(axis='x', visible=False)
    a.set_ylim(0, a.get_ylim()[1] * 1.12)
    limit(a, x.median(), f'median {x.median():.1f} s', axis='x', ha='left')
    names = {'APPROACH': 'move to the part', 'CLOSE': 'grip', 'CARRY': 'carry', 'RELEASE': 'let go', 'PUSH': 'push a part free', 'RETRY': 'failed grips'}
    cols, left, bars = [BLUE, ORANGE, AQUA, '#f2a600', '#ee7fac', '#008a17'], 0, [(names[k], v) for k, v in phase.items() if v > .25] + [('drive home, wait', rest)]
    for (k, v), c in zip(bars, cols + ['#6a4ce2']):
        b.barh(0, v - .35, left=left, height=.5, color=c, label=k)
        if v > 4:
            b.annotate(f'{v:.0f} s', (left + v / 2, 0), ha='center', va='center', color='white' if c not in ('#f2a600', '#ee7fac', AQUA) else INK, fontsize=9)
        left += v
    b.set(title=f'Where the time of an average run goes ({runs.time_s.mean():.0f} s for 12 parts)', yticks=[], xlim=(0, left), xlabel='seconds')
    b.spines['left'].set_visible(False)
    b.grid(visible=False)
    b.legend(ncols=4, loc='upper center', bbox_to_anchor=(.5, -.75), handlelength=1, handleheight=1, columnspacing=1.6)
    save(fig, 'time.png')

    # ---- load on the robot flange ----
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw=dict(wspace=.25))
    lo = out['load_on_robot']
    a.add_patch(Rectangle((0, 0), RATED_KG, RATED_Z, color=AQUA, alpha=.12, lw=0))
    m = np.linspace(.5, 3.2, 80)
    a.plot(m, lo['rated_bending_Nm'] / (m * G) / MM, color=SOFT, lw=1.2, ls=(0, (6, 4)))
    a.annotate(f"same bending moment\nas 3 kg at 80 mm ({lo['rated_bending_Nm']:.2f} N m)", (1.02, lo['rated_bending_Nm'] / (1.02 * G) / MM), xytext=(10, 0), textcoords='offset points', color=SOFT, fontsize=9, va='center')
    dots(a, L.total_kg, L.com_z, BLUE, s=34)
    dots(a, lo['gripper_kg'], lo['gripper_com_z_mm'], ORANGE, s=70)
    a.annotate('gripper alone', (lo['gripper_kg'], lo['gripper_com_z_mm']), xytext=(-8, -12), textcoords='offset points', ha='right', color=SOFT, fontsize=9)
    a.set_title('Mass and center of mass at the flange')
    a.annotate('with a part', (L.total_kg.max(), L.com_z.max()), xytext=(8, 0), textcoords='offset points', va='center', color=SOFT, fontsize=9)
    a.annotate('stated window of the CR3: 3 kg, 80 mm', (.06, 6), color=SOFT, fontsize=9)
    a.set(title='Mass and center of mass at the flange', xlabel='gripper and part, kg', ylabel='center of mass ahead of the flange, mm', xlim=(0, 3.2), ylim=(0, 260))
    dots(b, ok.mass_g, ok.peak_bend_Nm, BLUE, s=34)
    limit(b, lo['rated_bending_Nm'], f"3 kg at 80 mm: {lo['rated_bending_Nm']:.2f} N m", ha='left', at=float(ok.mass_g.max()) * .4)
    b.set(title='Highest bending moment in each pick, tool pointing down', xlabel='part, g', ylabel='N m', ylim=(0, None), xlim=(0, None))
    save(fig, 'flange_load.png')

    # ---- grip safety and movement in the hand ----
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 7.2), sharex=True, gridspec_kw=dict(hspace=.3))
    rng = np.random.default_rng(0)
    order = list(T.sort_values('mass_g').part)
    for i, name in enumerate(order):
        g = ok[ok.part == name]
        x = i + rng.uniform(-.17, .17, len(g))
        a.scatter(x, g.grip_safety, s=16, color=BLUE, alpha=.55, lw=0)
        b.scatter(x, g.slip_mm, s=16, color=BLUE, alpha=.55, lw=0)
    limit(a, 1, 'part falls out')
    a.set(title='Friction force of the pads divided by weight and inertia of the part, lowest value of each pick', ylabel='times', yscale='log', ylim=(.8, max(150, 2 * ok.grip_safety.max())), yticks=[1, 2, 5, 10, 20, 50, 100, 1000], yticklabels=['1', '2', '5', '10', '20', '50', '100', '1000'])
    b.set(title='Movement of the part in the hand, from grip to release', ylabel='mm', yscale='log', ylim=(.008, 40), yticks=[.01, .1, 1, 10], yticklabels=['0.01', '0.1', '1', '10'], xticks=range(len(order)),
          xticklabels=[f'{k}\n{T.set_index("part").mass_g[k]:g} g' for k in order], xlim=(-.6, len(order) - .4))
    for x in (a, b):
        x.minorticks_off()
        x.grid(axis='x', visible=False)
        x.tick_params(axis='x', length=0, labelcolor=INK)
    save(fig, 'grip_safety.png')

    # ---- joints ----
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.5, 3.6), gridspec_kw=dict(wspace=.28))
    J = out['joints']
    for ax, key, t in ((a, 'top_speed_deg_s', 'Highest joint speed, deg/s'), (b, 'top_torque_Nm', 'Highest joint torque, N m')):
        v = [J[f'j{i}'][key] for i in range(1, 7)]
        ax.bar(range(6), v, width=.5, color=BLUE)
        for i, k in enumerate(v):
            ax.annotate(f'{k:.0f}', (i, k), xytext=(0, -4), textcoords='offset points', ha='center', va='top', color='white', fontsize=9)
        ax.set(title=t, xticks=range(6), xticklabels=[f'J{i}' for i in range(1, 7)])
        ax.grid(axis='x', visible=False)
    limit(a, out['joint_speed_cap_deg_s'], f"cap {out['joint_speed_cap_deg_s']:.0f} (50 %)", ha='left', at=-.45)
    a.set_ylim(0, 108)
    save(fig, 'joints.png')

    # ---- one pick over time ----
    big = ok[ok.mass_g > .85 * ok.mass_g.max()]
    pk = big.sort_values('slip_mm').iloc[0]
    first = common.GRIPPER == 'first_design'
    g = logs[(logs.seed == pk.seed) & (logs['pick'] == pk['pick'])]
    g = g[(g.t_s >= pk.t_start) & (g.t_s <= pk.t_end)]
    t = g.t_s - pk.t_start
    fig, ax = plt.subplots(5, 1, figsize=(9.5, 9.2), sharex=True, gridspec_kw=dict(hspace=.42))
    top = lambda i, v, title, c=BLUE, **k: (ax[i].plot(t, v, color=c, lw=1.8, **k), ax[i].set_title(title, fontsize=10, pad=4))
    top(0, g.part_z_mm - 750, 'Height of the part above the worktop, mm')
    top(1, g.opening_mm, 'Opening, mm')
    top(2, g.drive_N if first else g.motor_Nm, 'Load on the screw, N' if first else 'Torque of the motor, N m (minus = closing). The springs close too')
    top(3, pads(g).mean(axis=1), 'Force of each finger, N')
    top(4, np.hypot(np.hypot(g.flange_fx_N, g.flange_fy_N), g.flange_fz_N), 'Force at the robot flange, N')
    for s, name in (('APPROACH', 'move to the part'), ('CLOSE', 'grip'), ('CARRY', 'carry'), ('RELEASE', 'let go')):
        q = t[g.state == s]
        for a in ax:
            a.axvline(q.min(), color='#d8d8d8', lw=1, zorder=1)
        ax[0].annotate(name, (q.mean(), 1.30), xycoords=('data', 'axes fraction'), ha='center', color=SOFT, fontsize=9)
    ax[-1].set_xlabel('seconds')
    for a in ax:
        a.set_ylim(0 if a is not ax[4] and (first or a is not ax[2]) else None)
        a.set_xlim(0, t.max())
    fig.suptitle(f'One pick: {pk.part}, {pk.mass_g:.0f} g (run {int(pk.seed)}, pick {int(pk["pick"])})', x=.125, ha='left', fontsize=11.5, y=.955)
    save(fig, 'one_pick.png')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--gripper', default=common.GRIPPER)
    a.add_argument('--bin', default=common.BIN, choices=('shallow', 'deep', 'tray'))
    a.add_argument('--results')
    a = a.parse_args()
    common.select(a.gripper, a.bin)
    r = main(a.results)
    print(json.dumps(r, indent=1))
