"""Search for the 62 mm soft finger of the final set, always with the 6 mm key hole.  -> results/compare_final_search.csv

  python search_62.py random 7 60       60 random designs, seed 7. New: the face may lean forward to the tip (hook) instead of being hollow (scoop)
  python search_62.py near 8 60         60 neighbours of the best designs so far
  python search_62.py show              the best ones
New rows are added to the file. 60 designs take about 2 minutes on 5 cores."""
import math
import os
import random
import sys
import time
from compare_final import Holed, OUT                                  # sets the thread numbers first
import numpy as np
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cases import at_force, bar, grip, limit, press_down, pull_kept, pull_out, side_stiffness, slide, slide_to

PATH = os.path.join(OUT, 'compare_final_search.csv')
T = 0.42                                                              # one line of a 0.4 mm nozzle
GRIPS = [(10, 7), (20, 12), (20, 20), (20, 28), (20, 36), (40, 22), (40, 30), (40, 38), (80, 42)]       # bar, depth of its centre below the tip
GRID = dict(tf=[k * T for k in range(3, 8)], tb=[k * T for k in range(5, 10)], tr=[2 * T, 3 * T, 4 * T], n=[0, 1, 2, 3], ang=[-30., -20., -10., 0., 10., 20., 30., 40.],
            hs=[16., 20., 24., 28., 32., 36., 40., 44., 48.], hook=[2., 3., 4., 5., 6., 7.], zk=[20., 24., 28., 32., 36.], zc=[13., 17., 21., 25., 29.],
            z1=[26., 30., 34., 38., 42., 46.], wt=[7., 8., 9.])
FIXED = dict(wb=26.5, L=62.0, ht=4.0, z0=13.0, rf=1.0, hole=6.0)


def room(s):
    """lowest point of the first fin above the screw. The screw (21 mm long) goes in from the side, above the 13 mm high foot"""
    if not s.ribs:
        return 99.0
    a, b = s.ribs[0]
    t = (b[1] - a[1]) / (b[0] - a[0])
    return min(a[1] + (x - a[0]) * t for x in (9.6, 18.2)) - s.tr / 2 / math.cos(math.atan(t))


def usable(p):
    try:
        s = Holed(**p)
        return s.valid and room(s) >= 34.2
    except Exception:
        return False


def ev(p):
    r = dict(p)
    try:
        s = Holed(**p)
        for nm, (d, z) in dict(tip=(20, s.L - 10), mid=(20, s.zmid()), b40=(40, s.L - 22)).items():
            c = grip(s, bar(d), z, fmax=70.0)
            r[nm + '_d20'], r[nm + '_d40'], r[nm + '_strain'] = at_force(c, 'd', 20.0), at_force(c, 'd', 40.0), at_force(c, 'strain', 40.0)
            F, snapped = limit(c)
            r[nm + '_fold'] = F if snapped else 99.0
            if nm == 'b40':
                r['wrap40'], r['arc40'] = at_force(c, 'wrap', 20.0), at_force(c, 'arc', 20.0)
        r['fold'], r['strain'] = min(r[k + '_fold'] for k in ('tip', 'mid', 'b40')), max(r[k + '_strain'] for k in ('tip', 'mid', 'b40'))
        for d, below in GRIPS:
            c = grip(s, bar(d), s.L - below, fmax=24.0)
            x, pull, _ = pull_out(c)
            u, kept, _ = pull_kept(c)
            r[f's{d}_{below}'], r[f'k{d}_{below}'], r[f'm{d}_{below}'] = slide(x, pull), kept.max(), slide_to(u, kept)
        r['side'], r['press'], r['cm3'] = side_stiffness(s), press_down(s)[1].max(), s.polygon().area * 0.027
    except Exception as e:
        r['bad'] = repr(e)[:80]
    return r


def score(d):
    """N: pull when a bar starts to slide (all depths and near the tip), largest pull with the grip force kept, a little for wrap, minus marks for
    a middle that gives less than 2.5 mm or a tip that gives more than 2.6 mm at 20 N, sideways under 5 N/mm, push on the tip under 60 N, folding, strain over 12 %"""
    s = [f's{a}_{b}' for a, b in GRIPS]
    d['all_depths'] = d[s].clip(-3, 14).mean(axis=1)
    d['near_tip'] = d[['s10_7', 's20_12', 's20_20', 's40_22']].clip(-3, 15).mean(axis=1)
    low = lambda v, a: (v - a).clip(None, 0)
    d['score'] = (0.5 * d.all_depths + 0.5 * d.near_tip + 0.2 * d[['k' + k[1:] for k in s]].mean(axis=1) + 0.1 * d.wrap40.clip(0, 25) + 2 * low(d.mid_d20, 2.5) - 2 * (d.tip_d20 - 2.6).clip(0, None)
                  + 2 * low(d.side, 5) + 0.1 * low(d.press, 60) + 0.5 * low(d.fold, 60) - 300 * (d.strain - 0.12).clip(0, None))
    return d.sort_values('score', ascending=False)


def random_design(R):
    while True:
        hook = R.random() < 0.75
        p = dict(FIXED, **{k: R.choice(v) for k, v in GRID.items()})
        p.update(dict(scoop=0.0) if hook else dict(hook=0.0, scoop=R.choice((1.0, 2.0, 3.0))))
        if usable(p):
            return p


def near(R, d, m):
    key = lambda p: tuple(round(float(p[k]), 2) for k in GRID)
    best, done, out = d[d.hook > 0].head(8).to_dict('records'), {key(r) for r in d.to_dict('records')}, []
    for _ in range(5000):
        p = {k: float(v) for k, v in R.choice(best).items() if k in GRID}
        for k in R.sample(list(GRID), R.choice((1, 1, 2))):
            g = GRID[k]
            i = min(range(len(g)), key=lambda j: abs(g[j] - p[k])) + R.choice((-1, 1))
            p[k] = float(g[max(0, min(len(g) - 1, i))])
        p = dict(FIXED, scoop=0.0, **dict(p, n=int(p['n'])))
        if key(p) not in done and usable(p):
            done.add(key(p))
            out.append(p)
            if len(out) == m:
                break
    return out


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'show'
    d = pd.read_csv(PATH) if os.path.exists(PATH) else None
    if what != 'show':
        R, m, t = random.Random(int(sys.argv[2])), int(sys.argv[3]), time.time()
        jobs = [random_design(R) for _ in range(m)] if what == 'random' else near(R, score(d), m)
        with ProcessPoolExecutor(5) as pool:
            d = pd.concat([d, pd.DataFrame(pool.map(ev, jobs, chunksize=2))], ignore_index=True)
        d.round(4).to_csv(PATH, index=False)
        print(f'{len(jobs)} designs, {time.time() - t:.0f} s')
    d = score(d)
    print(len(d), 'designs')
    print(d[list(GRID) + ['scoop', 'tip_d20', 'mid_d20', 'wrap40', 'side', 'press', 'strain', 'near_tip', 'all_depths', 'score']].head(12).round(2).to_string())
