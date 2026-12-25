"""Pull a gripped block out of the gripper and compare with the simple friction formula F = 2 x mu x F_pad.

  python first_pullout.py        writes pullout.csv, pullout.json and plots/pullout.png in results/first_design/

The gripper closes on a 40 mm block, the motor switches off, then the pull grows by 40 N/s until the block slides.
The pads touch the block along a line at its upper edge. Three pulls:
  out     straight out of the gripper
  side    sideways, level with that line. Only friction holds, as in the formula
  lever   sideways at the middle of the block, 20 mm below that line. The block also wants to turn, so less is left
The friction values are inputs from tables, so this checks how the gripper passes the force on, not the friction itself."""
import json

import numpy as np

import common
import first_checks as gc
from common import G, MM, ROOT, load
from first_kin import pad_force_spec

RESULTS = common.RESULTS = ROOT / 'results' / 'first_design'

WIDTH, RATE, SLIP, MASS = 40.0, 40.0, .05, .1                      # block width (mm), pull rate (N/s), sliding that counts (mm), block (kg)
THRUST = (60, 110, 160, 200, 253, 300, 342)                        # screw thrust (N)
WAY = {'out': ((0, 0, -1), 0), 'side': ((0, 1, 0), WIDTH / 2), 'lever': ((0, 1, 0), 0)}      # direction (the tips point down in the test, so out is -z),
                                                                   # height of the pull above the middle of the block (mm)


def pull(thrust, mu, way):
    """returns (pad force before the pull, pad force when the block slides, pull that the grip still held then)"""
    r = gc.grip(WIDTH, thrust, mass=MASS, mu=mu)
    f0, b, x0 = r.pad_forces().mean(), r.m.body('block').id, r.d.body('block').xpos.copy()
    k = r.m.jnt_dofadr[r.m.joint('block').id]
    v, up, pads, F = np.array(WAY[way][0], float), WAY[way][1] * MM, lambda: .5 * (r.d.site('pad_r').xpos + r.d.site('pad_l').xpos), 0.0
    p0, last = pads(), []
    while F < 200:
        F += RATE * 1e-3
        r.d.xfrc_applied[b, :3], r.d.xfrc_applied[b, 3:] = v * F, np.cross([0, 0, up], v * F)
        r.step()
        last = [*last[-7:], (r.pad_forces().mean(), F - MASS * float(r.d.qacc[k:k + 3] @ v))]      # the rest of the pull already speeds the block up
        if float(((r.d.body('block').xpos - x0) - (pads() - p0)) @ v) > SLIP * MM:
            return f0, *np.median(last, axis=0)                    # middle value of the last 8 ms
    return f0, f0, float('nan')


def main():
    mats, rows = load('parts')['materials'], []
    for name, q in mats.items():
        for way in WAY:
            for t in THRUST:
                f, f1, p = pull(t, q['mu'], way)
                e = 2 * q['mu'] * f
                rows.append(dict(material=name, mu=q['mu'], pull=way, screw_thrust_N=t, pad_force_N=f, pad_force_equation_N=float(pad_force_spec(t, WIDTH * MM)), pad_force_when_it_slides_N=f1,
                                 pull_out_N=p, formula_N=e, difference_pct=(p / e - 1) * 100, difference_with_force_at_sliding_pct=(p / e * f / f1 - 1) * 100))
        print(name, 'done', flush=True)
    import pandas as pd
    T = pd.DataFrame(rows)
    RESULTS.mkdir(parents=True, exist_ok=True)
    T.to_csv(RESULTS / 'pullout.csv', index=False, float_format='%.4g')
    acc = load('scene')['limits']['tool_acc_mm_s2'] * MM
    used = {}
    for name, q in mats.items():
        f = float(pad_force_spec(q['thrust_N'], WIDTH * MM))
        used[name] = dict(mu=q['mu'], screw_thrust_N=q['thrust_N'], pad_force_N=round(f, 1), pull_out_N=round(2 * q['mu'] * f, 1),
                          largest_part_kg_at_safety_2=round(2 * q['mu'] * f / (2 * (G + acc)), 2))
    span = lambda k: {w: [round(float(x.min()), 1), round(float(x.max()), 1)] for w, x in T.groupby('pull', sort=False)[k]}
    left = [round(100 + x) for x in span('difference_pct')['lever']]
    out = dict(tests=len(T), difference_pct=span('difference_pct'), difference_with_force_at_sliding_pct=span('difference_with_force_at_sliding_pct'), share_left_with_lever_pct=left, used_in_the_runs=used)
    (RESULTS / 'pullout.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print(json.dumps(out, indent=1))
    plot(T, left)
    return out


def plot(T, left):
    from plotstyle import AQUA, BLUE, ORANGE, SOFT, dots, plt, save
    fig, ax = plt.subplots(1, 3, figsize=(12.4, 4.4), sharey=True, gridspec_kw=dict(wspace=.1))
    label = {'metal': 'steel, aluminium', 'plastic': 'hard plastic', 'cardboard': 'cardboard'}
    title = {'out': 'Pulled straight out', 'side': 'Pulled sideways, level with the grip', 'lever': 'Pulled sideways, 20 mm below the grip'}
    for a, way in zip(ax, WAY):
        for (name, g), c in zip(T[T.pull == way].groupby('material', sort=False), (BLUE, ORANGE, AQUA)):
            k = 2 * g.mu.iloc[0]
            a.plot([0, 52], [0, 52 * k], color=c, lw=1.6, alpha=.35 if way == 'lever' else 1, label=f'{label[name]}, friction {g.mu.iloc[0]:.2f}')
            dots(a, g.pad_force_N, g.pull_out_N, c)
        a.set(title=title[way], xlabel='force per pad, N', xlim=(0, 53), ylim=(0, 44))
    ax[0].set_ylabel('pull when it starts to slide, N')
    ax[0].legend(loc='upper left')
    ax[1].annotate('lines: 2 x friction x pad force\ndots: simulation', (.04, .86), xycoords='axes fraction', color=SOFT, fontsize=9)
    ax[2].annotate(f'the block also wants to turn:\n{left[0]} to {left[1]} % of the lines is left', (.04, .86), xycoords='axes fraction', color=SOFT, fontsize=9)
    save(fig, 'pullout.png')


if __name__ == '__main__':
    main()
