"""What happens with the first design when one thing is different: 20 runs each, on the first 20 seeds of its published results.

  python first_studies.py                          all studies, about 45 minutes, writes side_studies.csv and side_studies_runs.csv in results/first_design/
  python first_studies.py --only thin              one study again, the other lines of the table stay

The published runs with the same seeds are the line to compare with.
"""
import argparse
import json
import math
import os
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import batch
import common

HERE = Path(__file__).resolve().parent
OLD, OLD_SEEDS = HERE / 'results' / 'first_design', '280-319'
# config: changes in the config files. off: error of the part positions in mm and of the part angle in degrees. pushes: how many are allowed
STUDIES = {
    'more_pushes': dict(text='30 pushes allowed instead of 12', pushes=30),
    'thin': dict(text='fingertip 5.5 mm thick instead of 7.5 mm', config={'first_design': {'finger': {'from_finger_study': False, 'back_face_mm': [[36, 0], [36, 8.5], [19, 8.5], [7.5, 42], [5.5, 62]]}}}),
    'thick': dict(text='thicker finger like the one in mechanical/common/fingers.py: 8 mm at the tip, 12.6 mm 17 mm higher up, instead of 7.5 and 9.2 mm', config={'first_design': {'finger': {'from_finger_study': False, 'back_face_mm': [[36, 0], [36, 8.5], [28, 8.5], [12.6, 45], [8, 62]]}}}),
    'lean20': dict(text='bin walls lean out by 20 degrees instead of 12, same size at the rim', config={'scene': {'bin': {'draft_deg': 20}}}),
    'straight': dict(text='bin with straight walls and square corners, 200 x 150 mm', config={'scene': {'bin': {'outer': [200, 150], 'draft_deg': 0, 'corner_cut': 2}}}),
    'error2': dict(text='part positions wrong by 2 mm, angle by 2 degrees', off=2),
    'error4': dict(text='part positions wrong by 4 mm, angle by 4 degrees', off=4),
}


def wrong_poses(seed, off):
    """the planner sees every part shifted by off mm in a random level direction, off / 2 up or down, and turned by off degrees.
    Each part keeps its own error for the whole run"""
    import mujoco
    import numpy as np

    import grasping
    r, true = np.random.default_rng(10_000 + seed), grasping.World.sync
    a, up, turn = r.uniform(0, 2 * math.pi, 99), r.choice([-1, 1], 99), r.choice([-1, 1], 99)

    def sync(self, d):
        true(self, d)
        for i, k in enumerate(self.adr):
            self.d.qpos[k:k + 3] += np.array([off * math.cos(a[i]), off * math.sin(a[i]), off / 2 * up[i]]) / 1000
            q, half = np.empty(4), math.radians(off) * turn[i] / 2
            mujoco.mju_mulQuat(q, np.array([math.cos(half), 0, 0, math.sin(half)]), self.d.qpos[k + 3:k + 7].copy())
            self.d.qpos[k + 3:k + 7] = q
    grasping.World.sync = sync


def own_finger(folder):
    """take the finger meshes from the folder of the study"""
    import first_model
    make = first_model.gripper

    def gripper(*a, **k):
        g = make(*a, **k)
        return {**g, 'asset': g['asset'].replace('file="gripper/', f'file="{Path(folder).as_posix()}/gripper/')}
    first_model.gripper = gripper


def write_finger(folder):
    """finger meshes for the changed config, in a process of its own"""
    os.environ['PICK_CONFIG'] = folder
    import first_model
    from common import load
    first_model.ASSETS = Path(folder)
    (Path(folder) / 'gripper').mkdir()
    first_model.write_meshes(load('first_design'))


def one(name, seed, folder):
    os.environ['PICK_CONFIG'] = folder                                 # must be set before the other modules are loaded
    s = STUDIES[name]
    if 'first_design' in s.get('config', {}):
        own_finger(folder)
    if 'off' in s:
        wrong_poses(seed, s['off'])
    if 'pushes' in s:
        import pick_place
        pick_place.Picker.PUSHES = s['pushes']
    return name, *batch.one(seed, folder, False, 0)


COLS = ['study', 'seed', 'parts', 'own_grip', 'attempts', 'good', 'pushes', 'stop', 'left_parts']


def line(name, text, runs, picks, base):
    """one line of the table. base: the runs of the results. fewer, more: in how many runs the bin was emptied only there, only here"""
    ok, no = picks[picks.result == 'ok'], picks[picks.result != 'ok']
    here, there = (x.set_index('seed').stop.eq('bin empty') for x in (runs, base))
    there = there[here.index]
    return dict(study=name, what=text, runs=len(runs), parts=int(runs.parts.sum()), moved=int(runs.own_grip.sum()), grips=int(runs.attempts.sum()), good=int(runs.good.sum()),
                bins_empty=int(here.sum()), fewer=int((there & ~here).sum()), more=int((here & ~there).sum()), arm_stops=int(runs.stop.str.contains('arm stopped').sum()), pushes=int(runs.pushes.sum()), cycle_s=round(ok.cycle_s.median(), 2),
                slip_mm=round(ok.slip_mm.median(), 2), slip_mm_95=round(ok.slip_mm.quantile(.95), 2), causes=', '.join(f'{k} {v}' for k, v in no.cause.value_counts().items()))


def main(only=None, seeds=None, jobs=4, out=OLD):
    import pandas as pd
    common.select('first_design', 'shallow')
    Path(out).mkdir(parents=True, exist_ok=True)
    first = batch.seeds(OLD_SEEDS)
    S, t, runs, picks, names = batch.seeds(seeds) if seeds else first[:20], time.time(), [], [], only or list(STUDIES)
    if json.loads((OLD / 'inputs.json').read_text(encoding='utf-8')) != batch.inputs():
        print('CAREFUL: the planner was changed since the published runs. New lines cannot be compared with the old ones, so run all studies again, and the line without a change, too.')
    base, P = pd.read_csv(OLD / 'runs.csv', keep_default_na=False), pd.read_csv(OLD / 'picks.csv')
    base = base[base.seed.isin(S)]
    rows = [line('results', 'nothing, the same runs from the results', base, P[P.seed.isin(S)], base)]
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(min(jobs, 4), max_tasks_per_child=1) as ex:
        for name in names:
            folder, change = Path(tmp) / name, STUDIES[name].get('config', {})
            folder.mkdir()
            for f in (HERE / 'config').glob('*.json'):
                c = json.loads(f.read_text(encoding='utf-8'))
                for k, v in change.get(f.stem, {}).items():
                    c[k].update(v)
                (folder / f.name).write_text(json.dumps(c), encoding='utf-8')
            if 'first_design' in change:
                ex.submit(write_finger, str(folder)).result()
        for f in as_completed([ex.submit(one, name, s, str(Path(tmp) / name)) for name in names for s in S]):
            name, s, p = f.result()
            print(f"{time.time() - t:5.0f} s  {name:11s} seed {s['seed']:3d}: " + (s['error'] if 'error' in s else f"{s['own_grip']}/{s['parts']} parts, {s['good']}/{s['attempts']} grips, {s['pushes']} pushes, {s['stop']} {s['left_parts']}"), flush=True)
            runs.append(dict(study=name, **s))
            picks += [dict(study=name, **x) for x in p]
    R, P = pd.DataFrame(runs), pd.DataFrame(picks)
    if 'error' in R:
        R = R[R.error.isna()]
    new = {n: line(n, STUDIES[n]['text'], R[R.study == n], P[P.study == n], base) for n in names if (R.study == n).any()}
    f, info = Path(out) / 'side_studies.csv', dict(seeds=f'{min(S)} to {max(S)}', inputs=batch.inputs())
    g, R = f.with_name('side_studies_runs.csv'), R[COLS]
    if f.exists() and g.exists() and json.loads(f.with_suffix('.json').read_text(encoding='utf-8')) == info:      # same seeds and same model: keep the other lines
        new = {**{r['study']: r for r in pd.read_csv(f, keep_default_na=False).to_dict('records')}, **new}
        old = pd.read_csv(g, keep_default_na=False)
        R = pd.concat([old[~old.study.isin(names)], R])
    T = pd.DataFrame(rows + [new[n] for n in STUDIES if n in new])
    T.to_csv(f, index=False)
    R.sort_values(['study', 'seed'], key=lambda c: c.map({n: k for k, n in enumerate(STUDIES)}) if c.name == 'study' else c).to_csv(g, index=False)
    f.with_suffix('.json').write_text(json.dumps(info, indent=1), encoding='utf-8')
    print(T.to_string(index=False), f'\n{time.time() - t:.0f} s')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--only', nargs='*', choices=list(STUDIES))
    a.add_argument('--seeds')
    a.add_argument('--jobs', type=int, default=4)
    a.add_argument('--out', default=str(OLD))
    a = a.parse_args()
    main(a.only, a.seeds, a.jobs, a.out)
