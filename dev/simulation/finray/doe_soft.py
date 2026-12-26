"""Design study of the soft finger.

  python doe_soft.py scan 1024     random (Sobol) designs over all ten factors  -> results/soft_scan.csv
  python doe_soft.py zoom          printable designs near the good region       -> results/soft_zoom.csv
  python doe_soft.py robust        best designs with other materials, friction  -> results/soft_robust.csv
  python doe_soft.py sizes         the same designs with bars of 10 to 80 mm    -> results/soft_sizes.csv
  python doe_soft.py heights       the same designs with bars at all heights    -> results/soft_heights.csv
  python doe_soft.py sweep         one factor at a time around the pick         -> results/soft_sweep.csv
  python doe_soft.py material      pick and current finger, other E, friction   -> results/soft_material.csv
  python doe_soft.py place         bars nearer to and farther from the tip     -> results/soft_place.csv, soft_pull_curves.csv

Uses 4 processes. All forces are per finger."""
import os
import sys
import time
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(k, '1')
import numpy as np
import pandas as pd
from multiprocessing import Pool
from finger import Soft, Current, chosen, WIDE
from cases import responses

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results')
E = 75.0                                        # MPa, PEBA 90A
NAMES = ('tip', 'mid', 'b20', 'b40', 'b80', 'flat', 'edge')
FACTORS = dict(tf=(1.26, 2.94), tb=(1.26, 3.36), tr=(0.84, 1.68), n=(-0.49, 7.49), ang=(-35, 35), wb=(18, 28),
               wt=(5, 12), L=(70, 100), hs=(20, 80), scoop=(0, 5))


def run(job):
    """one design: dict of factors, optional _E, _eps0, _mu, _current"""
    r = {k: v for k, v in job.items()}
    kw = {k: v for k, v in job.items() if k in FACTORS or k in ('zk', 'zc', 'z1', 'ht', 'hook')}
    t = time.time()
    try:
        s = Current() if job.get('_current') else Soft(**kw)
        if not s.valid:
            r['bad'] = 'geometry'
            return r
        r['volume'] = s.polygon().area * s.width / 1000          # cm3 above the foot
        r['perimeter'] = s.polygon().length                      # mm, outside plus all holes
        r.update(responses(s, job.get('_E', E), 1.0, job.get('_eps0'), job.get('_mu', 0.3), **(dict(names=NAMES, more=True) if '_all' in job else {})))
    except Exception as e:
        r['bad'] = repr(e)[:80]
    r['sec'] = time.time() - t
    return r


def go(jobs, name):
    os.makedirs(OUT, exist_ok=True)
    t, out = time.time(), []
    path = os.path.join(OUT, name)
    with Pool(4) as p:
        for i, r in enumerate(p.imap_unordered(run, jobs, chunksize=2)):
            out.append(r)
            if i % 100 == 99:
                print(i + 1, 'of', len(jobs), '%.0f s' % (time.time() - t), flush=True)
    d = pd.DataFrame(out).sort_values('id').round(5)
    d.to_csv(path, index=False)
    print(name, len(d), 'designs,', int((~d['tip_limit'].isna()).sum()), 'solved, %.0f s' % (time.time() - t), flush=True)
    return d


def scan(n):
    from scipy.stats import qmc
    U = qmc.Sobol(len(FACTORS), seed=7).random(n)
    jobs = []
    for i, u in enumerate(U):
        j = dict(id=i, **{k: float(a + (b - a) * v) for (k, (a, b)), v in zip(FACTORS.items(), u)})
        j['n'] = int(round(j['n']))
        jobs.append(dict(j, zk=44.0, zc=44.0, z1=44.0))
    jobs.append(dict(id=-1, _current=True))
    return go(jobs, 'soft_scan.csv')


# ---- scoring --------------------------------------------------------------
# response: (value worth nothing, value worth full marks). All at 20 N grip unless the name says 40
GOALS = dict(wrap=(5, 20), arc=(2, 8), hold=(5, 20), tip_d20=(8, 2), mid_d20=(0.3, 3.0), strain40=(0.15, 0.05),
             side=(2, 5), press=(30, 80), volume=(14, 8))
LIMIT = 50.0                                    # N, no wall may buckle below this (pad force is 49 N at most)


def derive(d):
    """adds the responses used for the choice and the score (geometric mean of the nine marks)"""
    d = d.copy()
    three = lambda k: d[['b20_' + k, 'b40_' + k, 'b80_' + k]]
    d['wrap'] = three('wrap20').mean(axis=1, skipna=False)                    # deg, mean of the three bars
    d['arc'] = three('arc20').mean(axis=1, skipna=False)                      # mm of wall in contact
    d['hold'] = three('pull').min(axis=1, skipna=False)                       # N, the worst of the three bars
    d['limit'] = d[['tip_limit', 'mid_limit']].min(axis=1)
    d['strain40'] = d[['tip_strain40', 'mid_strain40', 'b40_strain40']].max(axis=1, skipna=False)
    mark = lambda v, k: ((v - GOALS[k][0]) / (GOALS[k][1] - GOALS[k][0])).clip(0.02, 1.0).fillna(0.02)
    logs = [np.log(mark(d[k], k)) for k in GOALS if k != 'hold']
    logs.append(sum(np.log(mark(d[b + '_pull'], 'hold')) for b in ('b20', 'b40', 'b80')) / 3)
    d['score'] = np.exp(sum(logs) / len(logs)) * (d.limit >= LIMIT)
    return d


# ---- search on printable sizes ------------------------------------------------
T = 0.42                                        # mm, one line of a 0.4 mm nozzle
GRID = dict(tf=[k * T for k in range(3, 9)], tb=[k * T for k in range(4, 10)], tr=[2 * T, 3 * T, 4 * T, 5 * T],
            ang=list(range(-30, 31, 5)), wt=[6, 7, 8, 9, 10, 11], L=[70, 75, 80, 85, 90, 95, 100],
            hs=list(range(20, 81, 5)), scoop=[0, 1, 2, 3, 4, 5], z1=[44, 49, 54, 59])
FIXED = dict(wb=26.0, zk=44.0, zc=44.0)               # set by the 36 mm foot and by the hex key
RIB = ('tr', 'ang', 'z1')                             # factors without meaning when there is no rib
FAMILIES = (0, 1, 2, 3, 4, 5)                         # rib counts, each gets its own search


def snap(row):
    k = {f: float(min(g, key=lambda v: abs(v - row.get(f, g[0])))) for f, g in GRID.items()}
    return {**k, 'n': int(row['n'])}


def zoom():
    """for every rib count: from the best scan designs to better neighbours, one step in one factor at a time"""
    d = derive(pd.read_csv(os.path.join(OUT, 'soft_scan.csv')).query('id >= 0'))
    free = lambda n: [f for f in GRID if n or f not in RIB]
    key = lambda k: (int(k['n']),) + tuple(round(float(k[f]), 3) for f in free(int(k['n'])))
    done, t = {}, time.time()

    def solve(pool, designs):
        new = {key(k): k for k in designs if key(k) not in done}
        jobs = [dict(id=len(done) + i, **k, **FIXED) for i, k in enumerate(new.values())]
        for k, r in zip(new, pool.map(run, jobs, chunksize=2)):
            done[k] = r

    def around(k):
        out = []
        for f in free(k['n']):
            g = GRID[f]
            i = min(range(len(g)), key=lambda j: abs(g[j] - k[f]))
            out += [{**k, f: float(g[j])} for j in (i - 1, i + 1) if 0 <= j < len(g)]
        return out
    plain = lambda r: {**{f: float(r[f]) for f in GRID}, 'n': int(r['n'])}

    with Pool(4) as pool:
        for n in FAMILIES:
            pre = d[d.n == n].sort_values('score', ascending=False).head(10)
            solve(pool, [snap(r) for _, r in pre.iterrows()])
            seen = set()
            for step in range(12):
                table = derive(pd.DataFrame([r for k, r in done.items() if k[0] == n]))
                todo = [r for _, r in table.sort_values('score', ascending=False).head(8).iterrows() if key(r) not in seen][:2]
                if not todo:
                    break
                for r in todo:
                    seen.add(key(r))
                    solve(pool, around(plain(r)))
            print('%d ribs: %d designs so far, best score %.3f, %.0f s' % (n, len(done), table.score.max(), time.time() - t), flush=True)
    table = derive(pd.DataFrame(done.values()))
    look = {key(r): r.score for _, r in table.iterrows()}              # printed parts are never exact, so the
    near = []                                                          # neighbours of a good pick must be good too
    for _, r in table.iterrows():
        v = [look[key(k)] for k in around(plain(r)) if key(k) in look]
        near.append(np.mean(v) if len(v) >= 10 else np.nan)
    table['score_near'] = near
    table.sort_values('score', ascending=False).round(5).to_csv(os.path.join(OUT, 'soft_zoom.csv'), index=False)
    print('zoom', len(table), 'designs, %.0f s' % (time.time() - t))


# ---- around the pick --------------------------------------------------------
STEPS = dict(tf=[k * T for k in range(3, 9)], tb=[k * T for k in range(4, 11)], tr=[k * T for k in range(2, 8)], n=list(range(6)),
             ang=[-30, -20, -10, 0, 10, 20, 30], wb=[20, 22, 24, 26.9, 28], wt=[7, 8, 9, 10, 11], L=[70, 75, 80, 85, 90, 95, 100],
             hs=[20, 30, 35, 40, 45, 50, 55, 60], scoop=[0, 1, 2, 3, 4, 5], z1=[44, 49, 54, 59], zk=[36, 40, 44, 48, 52, 56],
             zc=[36, 40, 44, 48, 52], ht=[3, 4, 5, 6, 8])


def mark():
    """column pick = 1 for the chosen design in soft_zoom.csv (there with the 26.0 mm base of the search)"""
    p, path = chosen().p, os.path.join(OUT, 'soft_zoom.csv')
    z = pd.read_csv(path)
    same = z.n == p['n']
    for f in GRID if p['n'] else [f for f in GRID if f not in RIB]:
        same &= (z[f] - p[f]).abs() < 1e-3
    z['pick'] = same.astype(int)
    z.to_csv(path, index=False)
    print('pick is design', z.id[same].tolist(), 'of the search')


def sweep():
    """changes one factor of the chosen finger at a time"""
    mark()
    p = chosen().p
    jobs = []
    for f, vals in STEPS.items():
        if p['n'] or f not in RIB:
            jobs += [dict(p, **{f: v}, factor=f, value=v) for v in vals]
    for i, j in enumerate(jobs):
        j['id'] = i
    d = derive(go(jobs, 'soft_sweep.csv'))
    d.round(5).to_csv(os.path.join(OUT, 'soft_sweep.csv'), index=False)


# name: E in MPa, strain where the material turns soft (None = straight line), friction
CASES = {'PEBA 90A, E 75': (75, None, 0.3), 'PEBA 90A soft end, E 50': (50, None, 0.3), 'PEBA 90A stiff end, E 110': (110, None, 0.3),
         'PEBA 90A, bent curve': (75, 0.163, 0.3), 'TPU 95A, bent curve, E 67': (67, 0.175, 0.3),
         'friction 0.2': (75, None, 0.2), 'friction 0.4': (75, None, 0.4)}


def base_width(p):
    """smallest base width from 26.0 mm up, in 0.1 mm steps, that lets the bent hex key turn 60 deg"""
    from parts import key_swing
    for wb in np.arange(26.0, 27.01, 0.1):
        if key_swing(Soft(**{**p, 'wb': float(wb)}))[0] >= 60:
            return round(float(wb), 1)
    return np.nan


def robust(each=4):
    """runs the best printable designs of every rib count again with other stiffness, material law and friction
    and ranks them by the mean score. Only designs with room for the sensor pocket and without folding"""
    z = pd.read_csv(os.path.join(OUT, 'soft_zoom.csv'))
    z = z[(z.limit >= LIMIT) & (z.hs >= 40)]
    z['rank'] = z.score + z.score_near.fillna(z.score - 0.25)
    jobs = []
    for n, g in z.groupby('n'):
        for r in g.sort_values('rank', ascending=False).head(each).to_dict('records'):
            base = {**{f: float(r[f]) for f in list(GRID) + list(FIXED)}, 'n': int(n)}
            base['wb'] = base_width(base)
            if base['wb'] <= 26.9:                      # leaves 4 mm for the pocket
                jobs += [dict(base, design=int(r['id']), name=name, _E=float(e), _eps0=eps0, _mu=mu) for name, (e, eps0, mu) in CASES.items()]
    for i, j in enumerate(jobs):
        j['id'] = i
    d = derive(go(jobs, 'soft_robust.csv'))
    g = d.groupby('design').score
    d['mean_score'], d['worst_score'] = d.design.map(g.mean()), d.design.map(g.min())
    d.sort_values(['mean_score', 'design', 'id'], ascending=[False, True, True]).round(5).to_csv(os.path.join(OUT, 'soft_robust.csv'), index=False)


SIZES = (10, 20, 30, 40, 50, 60, 70, 80)               # mm, bars with 2 mm of finger below them


def _sizes(job):
    from cases import bar, grip, pull_out, pull_kept, pull_below, slide, slide_to
    s, out = Current() if job['n'] < 0 else Soft(**{k: v for k, v in job.items() if k in FACTORS or k in ('zk', 'zc', 'z1')}), []
    for d in SIZES:
        c = grip(s, bar(d), s.L - d / 2 - 2)
        for F in (20.0, 40.0):
            r = dict(design=job['design'], n=job['n'], grip_N=F, bar_mm=d)
            if c['F'].max() > F:
                x, pull, held = pull_out(c, F)
                u, kept, _ = pull_kept(c, F)
                r.update(slide=slide(x, pull), kept=kept.max(), mm_to_10N=slide_to(u, kept), below50=pull_below(pull, held), pull=pull.max(), force=held.max())
            out.append(r)
    return out


def sizes():
    """the score only sees three bars and gives no credit above 20 N. Here the finalists of robust, and the current
    finger (design -1), hold eight bars with 20 and 40 N. Pull per finger: slide = when the bar has slid 1 mm, kept = largest
    with the grip force kept, below50 = largest with the gripper held still until the grip force has climbed to 50 N,
    pull = largest with the gripper held still. force = grip force reached in that last case. mm_to_10N = how far the bar
    slides before the finger holds 10 N, grip force kept"""
    d = pd.read_csv(os.path.join(OUT, 'soft_robust.csv')).drop_duplicates('design').set_index('design', drop=False)
    jobs = [dict(design=-1, n=-1)] + [{**{f: float(r[f]) for f in list(GRID) + list(FIXED)}, 'n': int(r['n']), 'design': int(r['design'])} for r in d.to_dict('records')]
    with Pool(4) as p:
        o = pd.DataFrame([r for k in p.map(_sizes, jobs, chunksize=1) for r in k])
    o.round(4).to_csv(os.path.join(OUT, 'soft_sizes.csv'), index=False)
    for F, g in o.groupby('grip_N'):
        t = g.groupby('design')[['kept', 'below50', 'pull']].mean()
        t['force'], t['slide_to_40'], t['slide_above'] = g.groupby('design').force.max(), g[g.bar_mm <= 40].groupby('design').slide.mean(), g[g.bar_mm > 40].groupby('design').slide.mean()
        print(f'grip {F:.0f} N, mean of the bars (force: highest)')
        print(d[['n', 'hs', 'mean_score', 'worst_score']].join(t, how='right').sort_values('mean_score', ascending=False).round(2).to_string())


def _heights(job):
    from cases import bar, grip, pull_out, pull_kept, slide, slide_to
    s, out = Current() if job['n'] < 0 else Soft(**{k: v for k, v in job.items() if k in FACTORS or k in ('zk', 'zc', 'z1')}), []
    for d, end in ((20, 46), (40, 48), (80, 50)):
        for below in np.arange(d / 2 + 2, end + 0.1, 4.0):
            r = dict(design=job['design'], n=job['n'], scoop=job.get('scoop', np.nan), bar_mm=d, below_tip_mm=below)
            try:
                c = grip(s, bar(d), s.L - below, fmax=24.0)
                x, pull, _ = pull_out(c)
                u, kept, _ = pull_kept(c)
                r.update(slide=slide(x, pull), pull=pull.max(), kept=kept.max(), mm_to_10N=slide_to(u, kept))
            except Exception as e:
                r['bad'] = repr(e)[:80]
            out.append(r)
    return out


def heights():
    """the finalists, the current finger (design -1) and the pick with a hollow of 0, 1 and 2 mm (designs -10, -11, -12)
    hold bars at all heights with 20 N. slide = pull when the bar has moved 1 mm, below zero = the finger pushes the bar on by itself"""
    d = pd.read_csv(os.path.join(OUT, 'soft_robust.csv')).drop_duplicates('design')
    jobs = [dict(design=-1, n=-1)] + [{**chosen().p, 'scoop': float(h), 'design': -10 - h} for h in (0, 1, 2)]
    jobs += [{**{f: float(r[f]) for f in list(GRID) + list(FIXED)}, 'n': int(r['n']), 'design': int(r['design'])} for r in d.to_dict('records')]
    t = time.time()
    with Pool(4) as p:
        o = pd.DataFrame([r for k in p.map(_heights, jobs, chunksize=1) for r in k])
    o.round(4).to_csv(os.path.join(OUT, 'soft_heights.csv'), index=False)
    print('soft_heights.csv', len(o), 'grips, %.0f s' % (time.time() - t))


def material():
    """chosen finger and the current finger with other stiffness, a bent stress curve and other friction"""
    jobs = []
    more = {'width factor 1.15 of the 3D check': (75 * 1.15 / WIDE, None, 0.3)}
    for finger, base in (('chosen', chosen().p), ('current', dict(_current=True))):
        for name, (e, eps0, mu) in {**CASES, **more}.items():
            jobs.append(dict(base, finger=finger, name=name, _E=float(e), _eps0=eps0, _mu=mu, _all=True, id=len(jobs)))
    d = derive(go(jobs, 'soft_material.csv'))
    d.round(5).to_csv(os.path.join(OUT, 'soft_material.csv'), index=False)


def _place(job):
    from cases import bar, grip, at_force, pull_out, pull_kept, slide
    finger, d, below = job
    s = chosen() if finger == 'chosen' else Current()
    r = dict(finger=finger, bar_mm=d, below_tip_mm=below)
    c = grip(s, bar(d), s.L - below, fmax=24.0)
    x, pull, held = pull_out(c)
    u, kept, _ = pull_kept(c)
    r.update(travel20=at_force(c, 'd', 20), wrap20=at_force(c, 'wrap', 20), arc20=at_force(c, 'arc', 20),
             slide=slide(x, pull), pull=pull.max(), force=held.max(), kept=kept.max(), slid_mm=x[pull.argmax()], free_mm=x[-1])
    if below != d / 2 + 2:
        return r, []
    return r, [dict(finger=finger, bar_mm=d, gripper=g, slid_mm=a, pull_N=b, grip_N=w) for g, *k in (('still', x, pull, held), ('gives way', u, kept, 0 * u + 20)) for a, b, w in zip(*k)]


def place():
    """the study holds every bar with 2 mm of finger below it. Here the bars also sit deeper in the hand"""
    jobs = [(f, d, float(b)) for f in ('chosen', 'current') for d, end in ((20, 46), (40, 48), (80, 50)) for b in np.arange(d / 2 + 2, end + 0.1, 2.0)]
    with Pool(4) as p:
        out = p.map(_place, jobs, chunksize=2)
    pd.DataFrame([r for r, _ in out]).round(4).to_csv(os.path.join(OUT, 'soft_place.csv'), index=False)
    pd.DataFrame([q for _, k in out for q in k]).round(4).to_csv(os.path.join(OUT, 'soft_pull_curves.csv'), index=False)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'scan'
    if what == 'scan':
        scan(int(sys.argv[2]) if len(sys.argv) > 2 else 1024)
    else:
        globals()[what]()
