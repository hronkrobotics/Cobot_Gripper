"""Figures of the soft and hard finger studies. Reads results/*.csv, writes figures/*.png

  python plots.py            all figures
  python plots.py effects    one of them (function name below)"""
import os
import sys
import numpy as np
import pandas as pd
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from style import *
from doe_soft import derive, FACTORS, LIMIT
from finger import Current, chosen as pick
import cases

HERE = os.path.dirname(os.path.abspath(__file__))
RES, FIG = os.path.join(HERE, 'results'), os.path.join(HERE, 'figures')
NAMES = dict(tf='front wall, mm', tb='back wall, mm', tr='rib, mm', n='rib count', ang='rib angle, deg', wb='base width, mm',
             wt='tip width, mm', L='length, mm', hs='shell height, mm', scoop='hollow depth, mm', z1='first rib above, mm',
             zk='knee of the back, mm', zc='start of the hollow, mm', ht='solid tip, mm')


def read(name):
    return pd.read_csv(os.path.join(RES, name))


def scan_table():
    """scan with the designs that fold up counted, so a weak design is not simply left out"""
    d = derive(read('soft_scan.csv'))
    cur, d = d[d.id == -1].iloc[0], d[(d.id >= 0) & d.tip_limit.notna()].copy()
    d['hold'] = d[['b20_pull', 'b40_pull', 'b80_pull']].min(axis=1, skipna=False).fillna(0).clip(lower=0)
    d['tip_d20'] = d.tip_d20.fillna(25.0)
    return d, cur


def effects():
    """main effects: mean of all designs in six bands of each factor, with one standard error.
    Rank correlations (-1 to 1) of every factor and response go to results/soft_effects.csv"""
    d, cur = scan_table()
    Y = [('wrap', 'wrap angle at 20 N\ndeg'), ('hold', 'pull-out, worst bar\nN'), ('tip_d20', 'tip deflection at 20 N\nmm'),
         ('limit', 'folds at, N\n(test ends near 80)'), ('strain40', 'peak strain at 40 N\n%'), ('side', 'sideways stiffness\nN/mm'), ('volume', 'plastic above foot\ncm3')]
    X = list(FACTORS)
    rank = d[X + [y for y, _ in Y] + [k for k in ('arc', 'mid_d20', 'press', 'minutes') if k in d]].corr('spearman')
    rank.loc[X, [c for c in rank.columns if c not in X]].round(2).to_csv(os.path.join(RES, 'soft_effects.csv'), index_label='factor')
    fig, ax = plt.subplots(len(Y), len(X), figsize=(19, 13), sharey='row', sharex='col')
    for i, (y, lab) in enumerate(Y):
        v = d[y] * (100 if y == 'strain40' else 1)
        for j, x in enumerate(X):
            a = ax[i, j]
            if x == 'n':
                g = [(k, v[d.n == k].dropna()) for k in range(8)]
            else:
                e = np.linspace(*FACTORS[x], 7)
                g = [((p + q) / 2, v[(d[x] >= p) & (d[x] < q)].dropna()) for p, q in zip(e[:-1], e[1:])]
            c = np.array([k for k, s in g if len(s) > 5])
            m = np.array([s.mean() for k, s in g if len(s) > 5])
            se = np.array([s.std() / np.sqrt(len(s)) for k, s in g if len(s) > 5])
            a.fill_between(c, m - se, m + se, color=BLUE, alpha=0.15, lw=0)
            a.plot(c, m, color=BLUE)
            a.margins(x=0.08)
            a.tick_params(labelsize=9)
            if j == 0:
                a.set_ylabel(lab, fontsize=9.5)
            if x == 'n':
                a.set_xticks([0, 2, 4, 6])
            if i == len(Y) - 1:
                a.set_xlabel(NAMES[x], fontsize=10)
    fig.suptitle(f'Main effects of ten factors, {len(d)} random soft finger designs (line = mean, band = one standard error). Simulated.', x=0.01, ha='left', fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    save(fig, os.path.join(FIG, 'soft_main_effects.png'))


def front(x, y):
    """index of designs that no other design beats in both x (small is good) and y (large is good)"""
    o, best, keep = np.argsort(x), -np.inf, []
    for i in o:
        if y[i] > best:
            keep.append(i)
            best = y[i]
    return keep


def pareto():
    d, cur = scan_table()
    z = derive(read('soft_zoom.csv'))
    z = z[z.tip_limit.notna()].copy()
    z['hold'] = z.hold.fillna(0).clip(lower=0)
    p = z[z.pick == 1].iloc[0] if 'pick' in z and (z.pick == 1).any() else z.sort_values('score').iloc[-1]
    fig, ax = plt.subplots(1, 2, figsize=(13, 6.2))
    for a, x, y, xl, yl, xm in ((ax[0], 'tip_d20', 'wrap', 'tip deflection at 20 N, mm (smaller is stiffer)', 'wrap angle at 20 N, mean of 20, 40 and 80 mm bars, deg', 12),
                                (ax[1], 'volume', 'hold', 'plastic above the foot, cm3', 'pull-out force, 20 N grip, gripper held still, worst of three bars, N', 16)):
        ok, no = d[d.limit >= LIMIT], d[d.limit < LIMIT]
        a.plot(no[x], no[y], 'o', ms=4, color='#cfcfcf', mec='white', mew=0.4, label=f'random design, folds below {LIMIT:.0f} N')
        a.plot(ok[x], ok[y], 'o', ms=5, color=BLUE, mec='white', mew=0.5, alpha=0.75, label=f'random design, carries {LIMIT:.0f} N')
        zz = z[z.limit >= LIMIT]
        a.plot(zz[x], zz[y], 'o', ms=5, color=AQUA, mec='white', mew=0.5, alpha=0.75, label='search on printable sizes')
        both = pd.concat([ok, zz])
        both = both[both[y].notna() & both[x].notna()]
        k = front(both[x].to_numpy(), both[y].to_numpy())
        a.plot(both[x].to_numpy()[k], both[y].to_numpy()[k], color=INK, lw=1.2, drawstyle='steps-post', label='best possible trade')
        a.plot(p[x], p[y], 'D', ms=11, color=ORANGE, mec='white', mew=1.5, zorder=6)
        a.annotate('chosen', (p[x], p[y]), (10, 9), textcoords='offset points', fontsize=11)
        if cur[x] < xm:
            a.plot(cur[x], cur[y], 's', ms=10, color=INK, mec='white', mew=1.5, zorder=6)
            a.annotate('current finger', (cur[x], cur[y]), (9, -14), textcoords='offset points', fontsize=11)
        else:
            a.annotate(f"current finger: {cur[x]:.0f} cm3, {cur[y]:.0f} N", (0.02, 0.95), xycoords='axes fraction', fontsize=10)
        a.set_xlim(0, xm)
        a.set_xlabel(xl)
        a.set_ylabel(yl)
    ax[0].set_ylim(0, 45)
    ax[1].set_xlim(5, 16)
    ax[1].set_ylim(-0.7, 27)
    ax[0].set_title('Wrap against tip stiffness. Simulated.')
    ax[1].set_title('Hold against plastic. Simulated.')
    fig.legend(*ax[0].get_legend_handles_labels(), loc='lower center', ncol=4, fontsize=10, handletextpad=0.4)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, os.path.join(FIG, 'soft_pareto.png'))


def bent(f, q, poly):
    """the true section carried along by the beam model: every outline point follows the nearest beam"""
    U = q.reshape(-1, 3)
    i, j = np.array(f.el).T
    P, D = f.X[i], f.X[j] - f.X[i]

    def move(ring):
        g = np.array(LineString(ring.coords).segmentize(0.4).coords)
        w = np.clip(((g[:, None] - P) * D).sum(2) / (D ** 2).sum(1), 0, 1)
        r = g[:, None] - P - w[..., None] * D
        k = (np.hypot(r[..., 0], r[..., 1]) - 0.5 * np.asarray(f.t)).argmin(1)
        m = np.arange(len(g))
        w, r = w[m, k], r[m, k]
        v = (1 - w)[:, None] * U[i[k]] + w[:, None] * U[j[k]]
        c, s = np.cos(v[:, 2]), np.sin(v[:, 2])
        return g - r + v[:, :2] + np.column_stack([c * r[:, 0] - s * r[:, 1], s * r[:, 0] + c * r[:, 1]])
    return Polygon(move(poly.exterior), [move(h) for h in poly.interiors]).buffer(0)


def outline_of(shape):
    """polygon of a round bar, block or edge at its present place"""
    if shape.a == 0:
        return Point(shape.c).buffer(shape.r, 64)
    b = box(-shape.a, -shape.b, shape.a, shape.b).buffer(shape.r, 16)
    return translate(rotate(b, np.degrees(shape.phi), origin=(0, 0)), *shape.c)


def shapes(F=20.0):
    """both fingers closed on five objects at the same force"""
    from parts import soft_part, shell_part
    fig, ax = plt.subplots(2, 5, figsize=(17, 13.4), gridspec_kw=dict(height_ratios=(100, 178)), layout='constrained')
    names = dict(b20='20 mm bar', b40='40 mm bar', b80='80 mm bar', flat='flat block', edge='corner of a square bar')
    for row, s in enumerate((pick(), Current())):
        for a, (nm, lab) in zip(ax[row], names.items()):
            sh, z = cases.grip_cases(s)[nm]
            c = cases.grip(s, sh, z, fmax=F)
            r = c['rows'][-1]
            patch(a, outline_of(sh), '#f2f2f2', ec=SOFT_INK, lw=0.8, z=1)
            if row == 0:
                shell, pocket = shell_part(s)
                patch(a, shell.difference(pocket), HARD_FILL, lw=0.7)
            patch(a, bent(c['frame'], r['q'], soft_part(s) if row == 0 else s.polygon(z_low=5.0)), SOFT_FILL, lw=0.7, z=3)
            rep = r['rep'][0]
            on = np.flatnonzero(rep['act'])
            a.plot(rep['p'][on, 0], rep['p'][on, 1], 'o', ms=4, color=ORANGE, zorder=6)
            a.set_aspect('equal')
            a.axis('off')
            a.set_xlim(-46, 44)
            a.set_ylim(-20, 80 if row == 0 else 158)
            a.set_title(lab, fontsize=12, loc='center')
            w = cases.at_force(c, 'wrap', F)
            t = f'closed by {cases.at_force(c, "d", F):.1f} mm' + (f', wrap {w:.0f} deg' if nm[0] == 'b' else f', {cases.at_force(c, "arc", F):.0f} mm in contact')
            a.text(-1, -18, t, fontsize=10.5, va='bottom', ha='center')
    ax[0, 0].text(-0.04, 0.55, 'chosen finger', rotation=90, transform=ax[0, 0].transAxes, fontsize=12, va='center')
    ax[1, 0].text(-0.04, 0.5, "current finger (its hard shell is not drawn)", rotation=90, transform=ax[1, 0].transAxes, fontsize=12, va='center')
    fig.suptitle(f'Both soft fingers at {F:.0f} N per finger, same scale. Orange dots = contact. Simulated.', x=0.01, ha='left', fontsize=13)
    save(fig, os.path.join(FIG, 'soft_shapes.png'))


def bars(a, groups, series, fmt='{:.0f}', w=0.36):
    """grouped bars with the value on top. series = [(label, values, colour)]"""
    x = np.arange(len(groups))
    k = len(series)
    for i, (lab, v, col) in enumerate(series):
        p = x + (i - (k - 1) / 2) * (w + 0.03)
        a.bar(p, v, w, color=col, label=lab)
        for q, u in zip(p, v):
            if u == u:
                a.annotate(fmt.format(u), (q, max(u, 0)), (0, 3), textcoords='offset points', ha='center', fontsize=9.5)
    a.set_xticks(x, groups)
    a.set_ylim(0, 1.1 * max(np.nanmax(v) for _, v, _ in series))
    a.grid(axis='x', visible=False)
    a.tick_params(axis='x', length=0)


def compare():
    """chosen finger against the current finger"""
    m = read('soft_material.csv')
    m = m[m.name == 'PEBA 90A, E 75'].set_index('finger')
    new, old = m.loc['chosen'], m.loc['current']
    lab = ('chosen finger', 'current finger')
    B = ('b20', 'b40', 'b80')
    fig, ax = plt.subplots(2, 4, figsize=(17.5, 8.4))
    ax = ax.ravel()
    bn = ['20 mm bar', '40 mm bar', '80 mm bar']
    pair = lambda k, f=1.0: [(lab[0], [new[b + k] * f for b in B], BLUE), (lab[1], [old[b + k] * f for b in B], ORANGE)]
    bars(ax[0], bn, pair('_wrap20'))
    ax[0].set_title('Wrap angle at 20 N, deg')
    bars(ax[1], bn, pair('_arc20'), '{:.1f}')
    ax[1].set_title('Length of wall in contact at 20 N, mm')
    bars(ax[2], bn, pair('_kept'))
    ax[2].axhline(20 * cases.MU, color=INK, lw=1.0, ls=(0, (4, 3)))
    ax[2].annotate('friction\nalone', (2.52, 20 * cases.MU), (0, 3), textcoords='offset points', fontsize=9.5)
    ax[2].set_xlim(right=3.05)
    ax[2].set_title('Largest pull, grip force kept at 20 N, N per finger')
    F = [0, 10, 20, 40]
    for r, l, col in ((new, 'chosen', BLUE), (old, 'current', ORANGE)):
        for nm, ls, t in (('tip', '-', 'bar at the tip'), ('mid', (0, (4, 2)), 'bar in the middle')):
            v = [0] + [r[f'{nm}_d{k}'] for k in F[1:]]
            ax[3].plot(v, F, color=col, ls=ls, marker='o', ms=5, label=f'{l}, {t}')
    ax[3].set_xlabel('travel of a 20 mm bar into the finger, mm')
    ax[3].set_ylabel('force per finger, N')
    ax[3].set_title('Stiffness')
    ax[3].legend(fontsize=9, loc='upper center', bbox_to_anchor=(0.5, -0.16), ncol=2, handlelength=3.2, columnspacing=1.0)
    ax[3].set_xlim(0)
    ax[3].set_ylim(0, 42)
    parts = read('print_parts.csv').set_index('part')
    soft, own = parts.loc['soft finger'], parts.loc['current soft finger']
    for a, u, v, t, fmt in ((ax[4], 100 * new.strain40, 100 * old.strain40, 'Peak strain at 40 N, %', '{:.1f}'),
                            (ax[5], new.side, old.side, 'Sideways stiffness at the tip, N/mm', '{:.1f}'),
                            (ax[6], soft.grams, own.grams, 'Soft plastic, whole part, g', '{:.0f}'),
                            (ax[7], soft.minutes, own.minutes, 'Print time of the soft part, min', '{:.0f}')):
        a.bar([0, 1], [u, v], 0.5, color=[BLUE, ORANGE])
        for x, q in ((0, u), (1, v)):
            a.annotate(fmt.format(q), (x, q), (0, 3), textcoords='offset points', ha='center', fontsize=9.5)
        a.set_xticks([0, 1], lab)
        a.set_xlim(-0.6, 1.6)
        a.set_ylim(0, 1.1 * max(u, v))
        a.grid(axis='x', visible=False)
        a.tick_params(axis='x', length=0)
        a.set_title(t)
    fig.legend(*ax[0].get_legend_handles_labels(), loc='upper right', ncol=2, fontsize=11, bbox_to_anchor=(0.99, 1.0))
    fig.suptitle('Chosen soft finger against the current one. Simulated, PEBA 90A, friction 0.3.', x=0.01, ha='left', fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save(fig, os.path.join(FIG, 'soft_compare.png'))


def families():
    """best design of every rib count"""
    from parts import soft_part
    z = derive(read('soft_zoom.csv')).sort_values('score', ascending=False)
    n = sorted(z.n.unique())
    fig, ax = plt.subplots(1, len(n), figsize=(2.7 * len(n), 7.4), sharey=True, layout='constrained')
    from print_time import soft_from
    for a, k in zip(ax, n):
        r = z[z.n == k].iloc[0]
        g = soft_from(r)
        patch(a, g, SOFT_FILL)
        a.plot([27, 27], [8.5, r.hs], color=SOFT_INK, lw=4, solid_capstyle='butt')
        a.set_aspect('equal')
        a.axis('off')
        a.set_xlim(-3, 32)
        a.set_ylim(-36, 82)
        a.set_title(f'{int(k)} ribs' if k != 1 else '1 rib', loc='center', fontsize=12)
        a.text(14, -4, f'score {r.score:.2f}\nwrap {r.wrap:.0f} deg\npull-out {r.b20_pull:.0f} / {r.b40_pull:.0f} / {r.b80_pull:.0f} N\ntip {r.tip_d20:.1f} mm at 20 N\n'
               f'folds at {">80" if r.limit > 79 else f"{r.limit:.0f}"} N\nsideways {r.side:.1f} N/mm\npress {r.press:.0f} N\n{r.volume:.1f} cm3', ha='center', va='top', fontsize=9.5)
    fig.suptitle('Best design found for every rib count. Grey bar = height of the hard shell. Simulated.', x=0.02, ha='left', fontsize=13)
    save(fig, os.path.join(FIG, 'soft_rib_counts.png'))


def sweep():
    """one factor at a time around the chosen finger, in two figures"""
    d = read('soft_sweep.csv')
    p = pick().p
    Y = [('wrap', 'wrap at 20 N\ndeg'), ('hold', 'pull-out, worst bar\nN'), ('tip_d20', 'tip travel at 20 N\nmm'), ('limit', 'folds at, N\n(test ends near 80)'),
         ('side', 'sideways\nN/mm'), ('minutes', 'print time\nmin')]
    X = [x for x in list(FACTORS) + ['z1', 'zk', 'zc', 'ht'] if (d.factor == x).any()]
    top = {y: 1.08 * d[y].max() for y, _ in Y}
    for part, xs in enumerate((X[:7], X[7:]), 1):
        fig, ax = plt.subplots(len(Y), len(xs), figsize=(15, 1.9 * len(Y)), sharey='row', sharex='col')
        for i, (y, lab) in enumerate(Y):
            for j, x in enumerate(xs):
                a, q = ax[i, j], d[d.factor == x].sort_values('value')
                a.plot(q.value, q[y], color=BLUE, marker='o', ms=4)
                here = q[np.isclose(q.value, p[x])]
                a.plot(here.value, here[y], 'D', ms=8, color=ORANGE, mec='white', mew=1.2, zorder=5)
                a.margins(x=0.1)
                a.set_ylim(0, top[y])
                a.tick_params(labelsize=9)
                if x == 'n':
                    a.set_xticks(sorted(q.value.unique()))
                if j == 0:
                    a.set_ylabel(lab, fontsize=9.5)
                if i == len(Y) - 1:
                    a.set_xlabel(NAMES[x], fontsize=10)
        fig.suptitle('One factor at a time around the chosen finger (orange). No point = that finger cannot be built. Simulated.', x=0.01, ha='left', fontsize=13)
        fig.tight_layout(rect=(0, 0, 1, 0.98))
        save(fig, os.path.join(FIG, f'soft_sweep_{part}.png'))


def material():
    """how much the answer moves with stiffness, material law and friction"""
    m = read('soft_material.csv')
    names = list(dict.fromkeys(m.name))
    fig, ax = plt.subplots(1, 4, figsize=(17, 4.6), sharey=True)
    y = np.arange(len(names))[::-1]
    for a, (k, t) in zip(ax, (('wrap', 'wrap angle at 20 N, deg'), ('hold', 'pull-out at 20 N, worst bar, N'), ('tip_d40', 'tip travel at 40 N, mm'), ('strain40', 'peak strain at 40 N, %'))):
        for finger, col, lab in (('current', ORANGE, 'current finger'), ('chosen', BLUE, 'chosen finger')):
            v = m[m.finger == finger].set_index('name')[k].reindex(names) * (100 if k == 'strain40' else 1)
            a.plot(v, y, 'o', ms=9, color=col, mec='white', mew=1.2, label=lab)
        a.set_yticks(y, names)
        a.set_title(t)
        a.set_xlim(left=0)
        a.margins(x=0.1)
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h[::-1], l[::-1], loc='upper right', ncol=2, fontsize=11)
    fig.suptitle('Other materials and friction. Simulated.', x=0.01, ha='left', fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    save(fig, os.path.join(FIG, 'soft_material.png'))


def place():
    """pull-out: force while the bar slides out, the largest force and the force at the first slide when the bar sits deeper in the hand"""
    c, d = read('soft_pull_curves.csv'), read('soft_place.csv')
    MODE = (('still', 'pull', '-', 'gripper held still'), ('gives way', 'kept', (0, (3, 1.6)), 'grip force kept at 20 N'))
    fig, ax = plt.subplots(3, 3, figsize=(15, 13.2), sharey='row')
    for j, bar in enumerate((20, 40, 80)):
        far = []
        for f, col in (('chosen', BLUE), ('current', ORANGE)):
            for g, k, ls, lab in MODE:
                q, r = c[(c.finger == f) & (c.bar_mm == bar) & (c.gripper == g)], d[(d.finger == f) & (d.bar_mm == bar)]
                ax[0, j].plot(q.slid_mm, q.pull_N, color=col, ls=ls, label=f'{f} finger, {lab}')
                ax[1, j].plot(r.below_tip_mm, r[k], color=col, ls=ls, marker='o', ms=4)
                if g == 'still':
                    far.append(f'{q.grip_N.max():.0f} N ({f})')
                    ax[2, j].plot(r.below_tip_mm, r.slide, color=col, marker='o', ms=4)
        for a in ax[:, j]:
            a.axhline(20 * cases.MU, color=INK, lw=1.0, ls=(0, (1, 2)), label='friction alone')
        ax[0, j].set_title(f'{bar} mm bar, 2 mm of finger below it. Held still,\nthe grip force climbs to {far[0]}, {far[1]}')
        ax[0, j].set_xlabel('bar has slid toward the tip, mm')
        ax[1, j].set_title(f'{bar} mm bar at other heights, largest pull')
        ax[2, j].set_title(f'{bar} mm bar at other heights, pull when it has slid 1 mm')
        ax[2, j].axhline(0, color=RULE, lw=1.0)
        for a in ax[1:, j]:
            a.set_xlabel('bar centre below the fingertip, mm')
    ax[0, 0].set_ylabel('pull per finger, N')
    ax[1, 0].set_ylabel('largest pull per finger, N')
    ax[2, 0].set_ylabel('pull at the first slide, N\n(below 0 = pushed on by the finger)')
    ax[0, 0].set_ylim(0)
    ax[1, 0].set_ylim(0)
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc='lower center', ncol=5, fontsize=10, handlelength=3.0)
    fig.suptitle('Bar gripped with 20 N per finger, then pulled out toward the tip. Simulated, friction 0.3.', x=0.01, ha='left', fontsize=13)
    fig.tight_layout(rect=(0, 0.03, 1, 0.985))
    save(fig, os.path.join(FIG, 'soft_pull_out.png'))


def sizes():
    """pull per finger against the size of the bar, chosen and current finger"""
    d, z = read('soft_sizes.csv'), read('soft_zoom.csv')
    d, new = d[d.grip_N == 20], int(z.id[z.pick == 1].iloc[0])
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.4), sharey=True)
    for a, k, t in zip(ax, ('slide', 'kept', 'below50'), ('Pull when the bar has slid 1 mm', 'Largest pull, grip force kept at 20 N\n(motor that can be pushed back)',
                                                          'Largest pull, gripper held still (self-locking screw),\nbefore the grip force has climbed to 50 N')):
        for i, col, lab in ((new, BLUE, 'chosen finger'), (-1, ORANGE, 'current finger')):
            q = d[d.design == i].sort_values('bar_mm')
            a.plot(q.bar_mm, q[k], color=col, marker='o', ms=6, mec='white', label=lab)
        a.axhline(20 * cases.MU, color=INK, lw=1.0, ls=(0, (1, 2)), label='friction alone')
        a.set_title(t)
        a.set_xlabel('bar diameter, mm')
    ax[0].set_ylabel('pull per finger, N')
    ax[0].set_ylim(0)
    fig.legend(*ax[0].get_legend_handles_labels(), loc='upper right', ncol=3, fontsize=11, bbox_to_anchor=(0.99, 1.0))
    fig.suptitle('Bars of 10 to 80 mm, 20 N per finger, 2 mm of finger below the bar. Simulated.', x=0.01, ha='left', fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    save(fig, os.path.join(FIG, 'soft_bar_size.png'))


def verification():
    """beam code against the exact elastica and against the solid-element code"""
    e, c = read('verify_elastica.csv'), read('verify_solid_curves.csv')
    fig, ax = plt.subplots(1, 3, figsize=(17, 5.8))
    q = e[e.elements == 40]
    k = np.r_[0, q.PL2_EI]
    for col, lab, cc in (('y_L', 'end rise / length', BLUE), ('angle', 'end angle, rad', ORANGE)):
        ax[0].plot(k, np.r_[0, q[col + '_exact']], color=cc, lw=1.6, label=lab + ', exact')
        ax[0].plot(q.PL2_EI, q[col], 'o', ms=7, color=cc, mec='white', label=lab + ', 40 beams')
    ax[0].set_xlabel('load, P L2 / EI')
    ax[0].set_title('Cantilever with a large end load')
    under = dict(fontsize=9, loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=2, columnspacing=1.2)
    ax[0].legend(**under)
    col = dict(tip=BLUE, mid=ORANGE, b40=AQUA)
    names = dict(tip='20 mm bar at the tip', mid='20 mm bar at mid height', b40='40 mm bar')
    for a, f, t in ((ax[1], 'chosen', 'Chosen finger'), (ax[2], 'current', 'Current finger')):
        for nm in ('tip', 'mid', 'b40'):
            d = c[(c.finger == f) & (c.case == nm)]
            if len(d):
                a.plot(np.r_[0, d.travel_mm], np.r_[0, d.F_beam], color=col[nm], lw=1.8, label=names[nm] + ', beams')
                a.plot(d.travel_mm, d.F_solid, 'o', ms=6, color=col[nm], mec='white', label=names[nm] + ', solid')
        a.set_xlabel('travel of the bar into the finger, mm')
        a.set_ylabel('force per finger, N')
        a.set_title(t + ': beams against solid elements')
        a.set_xlim(0)
        a.set_ylim(0)
        a.legend(**under)
    fig.tight_layout()
    save(fig, os.path.join(FIG, 'verification.png'))


def hard():
    """thickness taper of the hard finger"""
    import doe_hard as H
    d = read('hard_scan.csv')
    p = H.PICK
    fig, ax = plt.subplots(1, 3, figsize=(17, 5.2))
    tm = np.linspace(4, 12, 65)
    for tt, col in ((4.0, BLUE), (5.0, ORANGE), (6.0, AQUA)):
        r = [H.beam(t_tip=tt, t_mid=float(max(t, tt)), hg=p['hg'], depth=p['depth']) if t >= tt else None for t in tm]
        ax[0].plot(tm, [b['tip'] if b else np.nan for b in r], color=col, label=f'tip {tt:g} mm thick')
        ax[1].plot(tm, [max(b['front'], b['rear']) if b else np.nan for b in r], color=col, label=f'tip {tt:g} mm thick')
    b = H.beam(**p)
    ax[0].plot(p['t_mid'], b['tip'], 'D', ms=10, color=INK, mec='white', mew=1.4, zorder=6, label='chosen')
    ax[1].plot(p['t_mid'], max(b['front'], b['rear']), 'D', ms=10, color=INK, mec='white', mew=1.4, zorder=6)
    ax[1].axhline(H.HELD, color=INK, lw=1.0, ls=(0, (4, 3)))
    ax[1].annotate('allowed for a long hold', (12, H.HELD), (0, 4), textcoords='offset points', ha='right', fontsize=9.5)
    ax[1].axhline(H.SHORT, color=INK, lw=1.0, ls=(0, (1, 2)))
    ax[1].annotate('allowed for a short load', (12, H.SHORT), (0, 4), textcoords='offset points', ha='right', fontsize=9.5)
    for a, t in ((ax[0], 'Tip deflection, 50 N 5 mm below the tip, mm'), (ax[1], 'Largest stress at 50 N, MPa')):
        a.set_xlabel(f'thickness at the top of the gusset (z = {p["hg"]:g}), mm')
        a.set_title(t)
        a.set_ylim(0)
    ax[1].set_ylim(0, 20)
    ax[0].legend(fontsize=9.5)
    cad, d = d.iloc[0], d.iloc[1:]
    ok, no = d[d.stress_MPa <= H.HELD], d[d.stress_MPa > H.HELD]
    ax[2].plot(no.mass_g, no.tip_mm, 'o', ms=3.5, color='#cfcfcf', mec='none', label='above 10 MPa')
    ax[2].plot(ok.mass_g, ok.tip_mm, 'o', ms=4, color=BLUE, mec='none', alpha=0.6, label='10 MPa or less')
    v = H.volume(**p) * H.RHO * 1000
    ax[2].plot(v, b['tip'], 'D', ms=10, color=INK, mec='white', mew=1.4, zorder=6, label='chosen')
    ax[2].plot(cad.mass_g, cad.tip_mm, 's', ms=9, color=ORANGE, mec='white', mew=1.4, zorder=6, label='first draft in the CAD model')
    ax[2].set_xlabel('mass of the PET-CF part, g')
    ax[2].set_title(f'All {len(d)} profiles: tip deflection at 50 N, mm')
    ax[2].set_ylim(0, 1.2)
    ax[2].legend(fontsize=9.5)
    fig.tight_layout()
    save(fig, os.path.join(FIG, 'hard_taper.png'))


if __name__ == '__main__':
    os.makedirs(FIG, exist_ok=True)
    todo = sys.argv[1:] or ['effects', 'pareto', 'families', 'sweep', 'material', 'compare', 'shapes', 'place', 'sizes', 'verification', 'hard']
    for f in todo:
        globals()[f]()
        print('figure', f)
