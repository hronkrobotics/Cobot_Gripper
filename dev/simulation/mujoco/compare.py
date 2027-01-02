"""One table for all grippers and bins, same seeds, so the same parts fall from the same places.

  python compare.py          reads results/<gripper>/<bin>/, writes results/comparison.json, comparison.csv and comparison.png
"""
import json
import sys

import numpy as np
import pandas as pd

import common
import design
from analyze import rate

HANDS, BINS = ('first_design', 'link', 'rail', 'iris'), ('shallow', 'deep')
PAIRS = (('against_first_design', 'first_design', HANDS), ('against_link', 'link', ('iris',)), ('against_rail', 'rail', ('link', 'iris')))      # name, the other hand, and who is compared with it


def resampled(x, n=4000):
    """95 % interval of a mean, whole runs drawn again and again"""
    rng = np.random.default_rng(0)
    b = np.array([rng.choice(x, len(x)).mean() for _ in range(n)])
    return [round(float(np.percentile(b, 2.5)), 1), round(float(np.percentile(b, 97.5)), 1)]


def main(top='results'):
    rows, data = [], {}
    name = lambda h: h if top == 'results' or h == 'first_design' else f'{h}_quick'      # see run_all.py
    for b in BINS:
        for h in HANDS:
            f = common.folder(name(h), b, top)
            if not (f / 'runs.csv').exists():
                continue
            R, P = pd.read_csv(f / 'runs.csv', keep_default_na=False).set_index('seed'), pd.read_csv(f / 'picks.csv')
            data[h, b] = R
            ok = P[P.result == 'ok']
            D = design.of(f, name(h))
            r = dict(bin=b, gripper=h, title=D['title'], status=D['status'], fingers=D.get('fingers', ''), runs=len(R), seeds=f'{R.index.min()} to {R.index.max()}', parts_moved=rate(R.own_grip.sum(), R.parts.sum()), parts_moved_ci95_runs_resampled=resampled(100 * (R.own_grip / R.parts).to_numpy()),
                     bins_emptied=rate((R.left == 0).sum(), len(R)), grips=rate(len(ok), len(P)), cycle_s=round(float(ok.cycle_s.median()), 2) if len(ok) else None, pushes=int(R.pushes.sum()), arm_stops=int(R.stop.str.startswith('arm stopped').sum()),
                     slip_mm=[round(float(ok.slip_mm.median()), 2), round(float(ok.slip_mm.quantile(.95)), 2)] if len(ok) else None)
            rows.append(r)
    for r in rows:                                                       # paired: the same seeds, this gripper minus the other one
        R = data[r['gripper'], r['bin']]
        for key, other, who in PAIRS:
            Q = data.get((other, r['bin']))
            if Q is None or other == r['gripper'] or r['gripper'] not in who:
                continue
            s = R.index.intersection(Q.index)
            d = (R.own_grip[s] - Q.own_grip[s]).to_numpy(float)
            r[key] = dict(runs=len(s), parts_per_run=round(float(d.mean()), 2), ci95=resampled(d), empty_only_here=int(((R.left[s] == 0) & (Q.left[s] > 0)).sum()), empty_only_there=int(((R.left[s] > 0) & (Q.left[s] == 0)).sum()))
    out = common.ROOT / top
    from olga_checks import room
    (out / 'room.json').write_text(json.dumps({h: room(name(h)) for h in HANDS if any(r['gripper'] == h for r in rows)}, indent=1), encoding='utf-8')
    (out / 'comparison.json').write_text(json.dumps(rows, indent=1), encoding='utf-8')
    pd.json_normalize(rows).to_csv(out / 'comparison.csv', index=False)
    if rows:
        plot(rows, out / 'comparison.png')
    return rows


def plot(rows, path):
    from plotstyle import HAND, INK, SOFT, dots, plt
    fig, ax = plt.subplots(1, 2, figsize=(11, .9 + .5 * len(rows)), sharey=True, gridspec_kw=dict(wspace=.36))
    lab = [f"{common.TITLE[r['gripper']]}, {r['bin']} bin" for r in rows]
    for a, k, t in ((ax[0], 'parts_moved', 'Parts moved, %'), (ax[1], 'bins_emptied', 'Bins emptied, %')):
        for i, r in enumerate(rows):
            v, c = r[k], HAND[r['gripper']]
            lo, hi = r['parts_moved_ci95_runs_resampled'] if k == 'parts_moved' else v['ci95']
            a.plot([lo, hi], [i, i], color=c, lw=2.6, alpha=.45, solid_capstyle='round')
            dots(a, v['pct'], i, c)
            a.annotate(f"{v['good']} of {v['of']}", (1.02, i), xycoords=('axes fraction', 'data'), va='center', color=SOFT, fontsize=9)
        a.set(title=t, xlim=(-2, 102), yticks=range(len(rows)), yticklabels=lab, ylim=(len(rows) - .5, -.5))
        a.tick_params(axis='y', length=0, labelcolor=INK)
        a.grid(axis='y', visible=False)
    n = [r['status'] for r in rows if r['gripper'] != 'first_design']
    fig.text(.01, -.06, f"Same {rows[0]['runs']} seeds in every line, 12 parts each. Bars: 95 % interval, for the parts from drawing whole runs again. OLGA grippers: {', '.join(sorted(set(n)))}. Simulated, nothing was measured.", fontsize=9, color=SOFT)
    fig.savefig(path, bbox_inches='tight', pad_inches=.15)
    plt.close(fig)


if __name__ == '__main__':
    for r in main(sys.argv[1] if len(sys.argv) > 1 else 'results'):
        print(json.dumps(r))
