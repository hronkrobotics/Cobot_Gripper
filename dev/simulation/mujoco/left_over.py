"""What was in the way of the parts that stayed in the source bin?

  python left_over.py --gripper link          runs every seed again that left parts behind, writes results/link/shallow/left_over.csv

At the end of such a run the planner is asked again for each part that is left: once as it is, once with the other parts
taken away, once with the bin walls taken away. Whatever has to go before a grip is found was in the way.
The new log must be the same as the saved one, so this is also a test that the runs can be repeated.
"""
import argparse
import gzip
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import batch                                                               # first: it sets one thread per process
import mujoco
import numpy as np
import pandas as pd

import common

WAY = {(1, 1): 'a wall on one side, a part on the other. One of them gone would be enough', (1, 0): 'other parts', (0, 1): 'the bin wall', (0, 0): 'a wall and other parts, both must go'}
NO_WAY = 'nothing at the part itself: no way in, no free place, or given up'


def grip_found(w, i, near, gone=''):
    """True if the planner finds a grip for part i. gone: 'parts' or 'walls' are taken away before"""
    keep = w.env, w.bins, w.others, w.inside
    if gone == 'parts':
        w.others = lambda k: w.env
    if gone == 'walls':
        w.bins = np.array([g for g in w.bins if 'floor' in w.m.geom(int(g)).name])
        w.env, w.inside = np.r_[w.bins, w.fixed], lambda x: True
    try:
        from grasping import frame
        for room in w.box.get('finger_gap_mm', w.info['limits']['finger_gap_mm']):
            for g in sorted(w.grips(i, near), key=lambda g: g['cost']):
                if w.check({**g, 'R': frame(g['u'], g['a'])}, near, room * common.MM) is not None:
                    return True
        return False
    finally:
        w.env, w.bins, w.others, w.inside = keep


def one(seed, folder):
    """run a seed again and ask for every part that is left. Returns the lines of the table and if the log is the same"""
    import grasping
    import pick_place
    from scene_model import compile_scene
    with tempfile.TemporaryDirectory() as t:
        S, _ = pick_place.run(seed, save=Path(t), record_hz=50)
        z = np.load(Path(t) / f'replay_seed{seed:03d}.npz')
        end = z['qpos'][-1].astype(float)
        z.close()
        read = lambda f: gzip.open(f / f'log_seed{seed:03d}.csv.gz').read()
        same = read(Path(t)) == read(Path(folder) / 'logs')
    m, info = compile_scene(seed)
    d = mujoco.MjData(m)
    d.qpos[:] = end
    w, rows = grasping.World(m, info), []
    near = end[:6].copy()
    for i, q in enumerate(info['parts']):
        x, (a, b) = w.d.qpos, np.array(info['box']['source']['outer']) / 2 * common.MM
        w.sync(d)
        p, c = x[w.adr[i]:w.adr[i] + 3], info['bins']['source']
        if abs(p[0] - c[0]) > a or abs(p[1] - c[1]) > b or p[2] < c[2] - .005:
            continue
        top, found = w.on_top(i), []
        for gone in ('', 'parts', 'walls'):
            w.sync(d)
            found.append(int(grip_found(w, i, near, gone)))
        rows.append(dict(seed=seed, part=q['name'], in_the_way=NO_WAY if found[0] else WAY[tuple(found[1:])], another_part_on_top=bool(top)))
    return S, rows, same


def main(folder=None, jobs=4):
    folder = Path(folder or common.RESULTS)
    runs = pd.read_csv(folder / 'runs.csv', keep_default_na=False)
    todo, rows, bad = runs.seed[runs.left > 0].tolist(), [], []
    with ProcessPoolExecutor(min(jobs, 4)) as ex:
        for S, r, same in ex.map(one, todo, [str(folder)] * len(todo)):
            rows += r
            bad += [] if same else [S['seed']]
            print(f"seed {S['seed']}: {len(r)} parts left, log {'the same as the saved one' if same else 'NOT THE SAME as the saved one'}", flush=True)
    T = pd.DataFrame(rows, columns=['seed', 'part', 'in_the_way', 'another_part_on_top'])
    T.to_csv(folder / 'left_over.csv', index=False)
    print(T.in_the_way.value_counts().to_string() if len(T) else 'no part was left')
    if bad:
        print('CAREFUL, these runs did not repeat:', bad)
    return T


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--gripper', default=common.GRIPPER)
    a.add_argument('--bin', default=common.BIN)
    a.add_argument('--jobs', type=int, default=4)
    a = a.parse_args()
    common.select(a.gripper, a.bin)
    main(jobs=a.jobs)
