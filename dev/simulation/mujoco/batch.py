"""Many full runs, one process per run, at most 4 at a time.

  python batch.py --gripper link --bin deep                     the result seeds into results/link/deep/
  python batch.py --gripper rail --bin shallow --seeds 0-15 --out X     other seeds, other folder

Seed history: 0 to 15, 100 to 116 and 200 to 279 were looked at while the planner and the first model were improved, 280 to 319 are the
published runs of the first design. None of them may count as a result of the OLGA grippers. 320 to 399 were the runs of 25 December 2026,
400 to 415 the short trial of a program that leans the hand. 420 to 459 were kept aside for the final parts, nobody had looked at them
before the runs of 2 January 2027.
"""
import argparse
import hashlib
import json
import os
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(k, '1')
import common                                                          # noqa: E402

HERE = Path(__file__).resolve().parent
RESULT_SEEDS = '420-459'


def seeds(text):
    """'100-139' or '3,5,8' to a list"""
    out = []
    for t in str(text).split(','):
        a, _, b = t.partition('-')
        out += list(range(int(a), int(b or a) + 1))
    return out


def one(seed, out, logs, record_hz):
    import pick_place
    try:
        return pick_place.run(seed, save=Path(out) / 'logs' if logs else None, record_hz=record_hz)
    except Exception:
        return dict(seed=seed, error=traceback.format_exc()), []


def inputs():
    """fingerprints of the files that decide the result"""
    repo = HERE.parents[2]
    code = ['arm_model', 'common', 'grasping', 'hands', 'motion', 'pick_place', 'scene_model']
    conf, extra, files = ['scene', 'tray' if common.BIN == 'tray' else 'parts'], {}, []
    if common.GRIPPER == 'first_design':
        from first_model import finger_shape
        used = json.dumps({k: v for k, v in finger_shape(common.load('first_design')).items() if k[0] != '_'}, sort_keys=True)
        extra = {'hard finger': hashlib.md5(used.encode()).hexdigest()[:12]}      # of the finger study only the values used here count
        code += ['first_drive', 'first_kin', 'first_model']
        files.append(repo / 'mechanical/design/params.py')
        conf.append('first_design')
    else:
        code += ['ak45', 'olga_model', 'first_drive', 'first_kin', 'first_model']      # the pile of parts is made with the model of the first design
        conf += [common.GRIPPER, 'first_design']
        h = hashlib.md5()
        for f in sorted((HERE / 'assets' / common.GRIPPER).glob('c_*.stl')):
            h.update(f.read_bytes())
        extra = {'contact shapes': h.hexdigest()[:12], 'CAD': common.load(common.GRIPPER)['source_sha1']}
    files += [*(HERE / f'config/{k}.json' for k in conf), *(HERE / f'{k}.py' for k in code)]
    out = {f.relative_to(repo).as_posix(): hashlib.md5(f.read_bytes().replace(b'\r\n', b'\n')).hexdigest()[:12] for f in files if f.exists()}
    return {**out, **extra}


def main(which=RESULT_SEEDS, out=None, jobs=4, logs=True, record=()):
    """runs all seeds with common.GRIPPER and common.BIN. Writes runs.csv, picks.csv, inputs.json and one log per run. Returns the two tables"""
    import pandas as pd
    common.select()                                                   # so that the child processes know the gripper and the bin
    todo, runs, picks, t = seeds(which), [], [], time.time()
    before = inputs()
    out = Path(out or common.RESULTS)
    out.mkdir(parents=True, exist_ok=True)
    print(f'{common.GRIPPER}, {common.BIN} bin, {len(todo)} runs into {out}', flush=True)
    if logs:
        (out / 'logs').mkdir(exist_ok=True)
        for f in [*(out / 'logs').glob('log_seed*.csv.gz'), *(out / 'logs').glob('replay_seed*.npz')]:      # no mix of old and new runs
            f.unlink()
    with ProcessPoolExecutor(min(jobs, 4)) as ex:
        F = [ex.submit(one, s, str(out), logs, 50 if s in record else 0) for s in todo]
        for n, f in enumerate(as_completed(F), 1):
            S, p = f.result()
            runs.append(S)
            picks += p
            if 'error' in S:
                print(f"{n:3d}/{len(todo)} seed {S['seed']} ERROR\n{S['error']}", flush=True)
            else:
                print(f"{n:3d}/{len(todo)} seed {S['seed']:3d}: {S['own_grip']}/{S['parts']} parts, {S['good']}/{S['attempts']} picks good, {S['pushes']} pushes, "
                      f"{S['time_s']:.0f} s simulated, {S['wall_s']:.0f} s computer time, {S['stop']} {S['left_parts']}{' | came along: ' + S['came_along'] if S['came_along'] else ''}", flush=True)
    runs, picks = pd.DataFrame(runs).sort_values('seed'), (pd.DataFrame(picks) if picks else pd.DataFrame(columns=['seed', 'pick', 'part', 'attempt', 'result', 'cause'])).sort_values(['seed', 'pick'])
    num = picks.select_dtypes('number').columns
    picks[num] = picks[num].astype(float).round(4)
    runs.to_csv(out / 'runs.csv', index=False)
    picks.to_csv(out / 'picks.csv', index=False, float_format='%.5g')
    (out / 'inputs.json').write_text(json.dumps(before, indent=1), encoding='utf-8')
    import design
    design.save(out, common.GRIPPER)
    changed = [k for k, v in inputs().items() if before.get(k) != v]
    if changed:
        print('CAREFUL, these files changed while the runs were going, run again:', ', '.join(changed))
    if 'error' in runs:
        print('CAREFUL,', int(runs.error.notna().sum()), 'runs ended with a program error')
    print(f'{len(runs)} runs in {time.time() - t:.0f} s')
    return runs, picks


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--gripper', default=common.GRIPPER)
    a.add_argument('--bin', default=common.BIN, choices=('shallow', 'deep', 'tray'))
    a.add_argument('--seeds', default=RESULT_SEEDS)
    a.add_argument('--out')
    a.add_argument('--jobs', type=int, default=4)
    a.add_argument('--no-logs', action='store_true')
    a = a.parse_args()
    common.select(a.gripper, a.bin)
    main(a.seeds, a.out, a.jobs, not a.no_logs)
