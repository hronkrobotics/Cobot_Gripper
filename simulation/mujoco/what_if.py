"""The same gripper with one thing drawn differently, on the same seeds as its results.

  python what_if.py --gripper link --fingers fingers_v2            shallow bin, 40 runs, writes results/link/what_if_fingers_v2_shallow.csv and .json
  python what_if.py --gripper rail --fingers fingers_v2 --bin deep

The CAD folder is the one the results were made from. Run run_all.py --gripper ... first, then this, then run_all.py --report.
"""
import argparse
import json
import subprocess
import sys

import batch                                                               # first: it sets one thread per process
import numpy as np
import pandas as pd

import common
import design
from analyze import rate
from compare import resampled


def main(g, fingers, bin_='shallow', seeds=batch.RESULT_SEEDS, jobs=4, cad=True):
    J, name = design.of(common.folder(g, bin_), g), f'{g}_{fingers}'
    if cad:
        subprocess.run([sys.executable, '-B', str(common.ROOT / 'from_cad.py'), g, '--folder', str(common.REPO / J['folder']), '--fingers', fingers, '--save-as', name], check=True, stdin=subprocess.DEVNULL)
    V = common.load(name)
    if V['source_sha1'] == J['cad']:
        print('CAREFUL: the changed gripper has the same fingerprint as the one of the results')
    out = common.select(name, bin_)
    R, P = batch.main(seeds, out, jobs, logs=False)
    Q = pd.read_csv(common.folder(g, bin_) / 'runs.csv', keep_default_na=False).set_index('seed')
    P0 = pd.read_csv(common.folder(g, bin_) / 'picks.csv')
    R = R.set_index('seed')
    s = R.index.intersection(Q.index)
    R, Q, P0, P = R.loc[s], Q.loc[s], P0[P0.seed.isin(s)], P[P.seed.isin(s)]
    d = (R.own_grip - Q.own_grip).to_numpy(float)
    line = lambda r, p: dict(parts_moved=rate(r.own_grip.sum(), r.parts.sum()), parts_moved_ci95_runs_resampled=resampled(100 * (r.own_grip / r.parts).to_numpy(float)), bins_emptied=rate((r.left == 0).sum(), len(r)),
                             grips=rate((p.result == 'ok').sum(), len(p)), pushes=int(r.pushes.sum()), arm_stops=int(r.stop.str.startswith('arm stopped').sum()))
    res = dict(gripper=g, before_fingers=J['fingers'], fingers=fingers, bin=bin_, status=J['status'], runs=len(s), seeds=f'{s.min()} to {s.max()}', before=line(Q, P0), after=line(R, P),
               parts_per_run=round(float(np.mean(d)), 2), ci95=resampled(d), empty_only_after=int(((R.left == 0) & (Q.left > 0)).sum()), empty_only_before=int(((R.left > 0) & (Q.left == 0)).sum()))
    f = common.ROOT / 'results' / g / f'what_if_{fingers}_{bin_}'
    f.with_suffix('.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    R.to_csv(f.with_suffix('.csv'))
    print(json.dumps(res, indent=1))
    return res


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--gripper', default='link', choices=('link', 'rail'))
    a.add_argument('--fingers', default='fingers_v2', help='file in mechanical/common')
    a.add_argument('--bin', default='shallow', choices=('shallow', 'deep', 'tray'))
    a.add_argument('--seeds', default=batch.RESULT_SEEDS)
    a.add_argument('--jobs', type=int, default=4)
    a.add_argument('--no-cad', action='store_true')
    a = a.parse_args()
    main(a.gripper, a.fingers, a.bin, a.seeds, a.jobs, not a.no_cad)
