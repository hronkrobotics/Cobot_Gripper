"""One command for one gripper: reads the CAD, builds and checks the model, does all runs, tables, plots, pictures and film.

  python run_all.py --gripper link                       the design in mechanical/link as it is now
  python run_all.py --gripper rail --folder PATH         another folder with table.py, params.py and calc.py
  python run_all.py --gripper link --quick               4 runs per bin into results_quick/, no film, about 5 minutes
  python run_all.py --gripper first_design               the first design on the same seeds, for the comparison
  python run_all.py --report                             only the comparison and the README, from the results that are there

A full run of an OLGA gripper took about an hour on the busy laptop, 4 processes.
"""
import argparse
import json
import subprocess
import sys
import time

import batch                                                           # first: it sets one thread per process
import common


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--gripper', choices=('link', 'rail', 'iris', 'first_design'))
    a.add_argument('--folder', help='folder of the CAD tables')
    a.add_argument('--fingers', help='file in mechanical/common that replaces fingers.py, for example fingers_v2')
    a.add_argument('--quick', action='store_true')
    a.add_argument('--seeds')
    a.add_argument('--bins', help='for example shallow,deep')
    a.add_argument('--jobs', type=int, default=4)
    a.add_argument('--no-cad', action='store_true', help='keep config/<gripper>.json and assets/<gripper>/ as they are')
    a.add_argument('--no-runs', action='store_true', help='keep the runs, make tables, plots and pictures again')
    a.add_argument('--no-media', action='store_true')
    a.add_argument('--report', action='store_true')
    a = a.parse_args()
    t = time.time()
    step = lambda s: print(f'\n== {s}  ({time.time() - t:.0f} s)', flush=True)
    import compare
    import report
    if a.report or not a.gripper:
        compare.main()
        report.main()
        return
    g, top = a.gripper, 'results_quick' if a.quick else 'results'
    olga = g != 'first_design'
    bins = a.bins.split(',') if a.bins else ['shallow', 'deep'] + (['tray'] if g in ('rail', 'iris') else [])                # the fingertips of OLGA Link go up and down while it closes, so it does not pick from a flat tray
    seeds = a.seeds or ('0-3' if a.quick else batch.RESULT_SEEDS)
    name = f'{g}_quick' if a.quick and olga else g                       # a quick test must not replace the model that belongs to the results
    common.select(name, bins[0], top)
    failed = []
    if olga:
        if not a.no_cad:
            step('from the CAD: masses, joints, contact shapes')
            cmd = [sys.executable, '-B', str(common.ROOT / 'from_cad.py'), g]                       # a process of its own: the CAD folders have files with the same names as ours
            cmd += ['--folder', a.folder] if a.folder else []
            cmd += ['--fingers', a.fingers] if a.fingers else []
            cmd += ['--save-as', name] if name != g else []
            subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)
        import olga_checks
        import olga_model
        step('model and checks of the gripper')
        print('wrote', olga_model.write(name))
        C = olga_checks.main(name)
        failed = [k for k, v in C['pass'].items() if not v]
        print('gripper checks:', f'FAILED: {failed}' if failed else 'all passed')
    else:
        import first_checks
        import first_model
        step('model and checks of the gripper')
        first_model.write_meshes(common.load('first_design'))
        print('wrote', first_model.write_standalone())
        failed = [k for k, v in first_checks.main()['pass'].items() if not v]
    import analyze
    import arm_model
    import motion
    import scene_model
    scene_model.write()
    print('arm:', arm_model.self_test(), '\nmotion:', motion.self_test())
    for b in bins:
        out = common.select(name, b, top)
        if not a.no_runs:
            step(f'runs, {b}')
            batch.main(seeds, out, a.jobs)
        if not (out / 'runs.csv').exists():
            print(f'{b}: no runs yet, so no tables')
            continue
        step(f'tables and plots, {b}')
        S = analyze.main(out)
        print(json.dumps({k: S[k] for k in ('parts_moved', 'pick_attempts', 'bins_emptied', 'cycle_s', 'failed_picks', 'parts_not_moved')}, indent=1))
        if b == 'shallow' and not a.quick and not a.no_runs:
            import left_over
            step('what was in the way of the parts that stayed')
            left_over.main(out, a.jobs)
    if olga and not (a.quick or a.no_media):
        import make_media
        step('pictures and film')
        make_media.main(bins)
    step('comparison and README')
    compare.main(top)
    if not a.quick:
        report.main()
    print('done, results in', common.ROOT / top / name, f'| GRIPPER CHECKS THAT FAILED: {failed}' if failed else '')


if __name__ == '__main__':
    main()
