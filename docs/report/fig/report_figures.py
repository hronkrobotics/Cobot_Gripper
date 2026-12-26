"""Charts and numbers of the final report. Reads the result files of the repository, types nothing in by hand.

    python docs/report/fig/report_figures.py

Writes report_*.pdf and report_numbers.tex beside itself. Needs matplotlib.
"""
import csv
import json
import os
import re
import sys

import matplotlib
matplotlib.use('pdf')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LINK, RAIL, INK, GRID, SOFT = '#B8410F', '#1C62B8', '#222222', '#DDDDDD', '#9A9A9A'
plt.rcParams.update({'font.family': ['Arial', 'DejaVu Sans'], 'font.size': 7.5, 'axes.edgecolor': '#777777', 'axes.linewidth': .6,
                     'xtick.color': INK, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'pdf.fonttype': 42,
                     'xtick.major.width': .6, 'ytick.major.width': .6})


def path(p):
    return os.path.join(ROOT, *p.split('/'))


def data(p):
    with open(path(p), encoding='utf8') as f:
        return json.load(f)


def text(p):
    with open(path(p), encoding='utf8') as f:
        return re.sub(r'<!--.*?-->', '', f.read(), flags=re.S)


def save(fig, name):
    fig.savefig(os.path.join(HERE, name), bbox_inches='tight', pad_inches=.02, metadata={'CreationDate': None, 'Author': 'Haroon Khalid, HRONK Robotics'})
    plt.close(fig)


N = data('dev/tools/numbers.json')


def num(key):
    return N[key]['value']


# ---------------------------------------------------------------- grip over the opening
def grip():
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.2), sharey=True)
    for ax, hand, color, title in ((axes[0], 'link', LINK, 'OLGA Link'), (axes[1], 'rail', RAIL, 'OLGA Rail')):
        m = data(f'mechanical/{hand}/motion.json')
        wide = num(f'{hand}.grip_wide_mm')
        c = m['curve_columns']
        o, s = c.index('opening_mm'), c.index('spring_N')
        curve = [r for r in m['curve'] if 0 <= r[o] <= 140]
        at = [0, 40, 70, 100, 140]
        short = [(x, y) for x, y in zip(at, num(f'{hand}.grip_short_curve_N')) if x <= wide]
        if wide < 140:
            short.append((wide, num(f'{hand}.grip_short_wide_N')))
        long = [p for p in m['grip']['long_N'] if p[0] <= wide]
        ax.plot(*zip(*short), color=color, lw=1.1, ls=(0, (4, 2)))
        ax.plot(*zip(*long), color=color, lw=2)
        ax.plot([r[o] for r in curve], [r[s] for r in curve], color=SOFT, lw=1.3)
        ax.text(4, 100.5 if hand == 'rail' else 90.5, 'short grip', color=color)
        ax.text(4, long[0][1] + (3.2 if hand == 'link' else -9.5), 'motor, for hours', color=color, weight='bold')
        ax.text(4, 14, 'springs alone, no power', color='#666666')
        if hand == 'link':
            held = [(0, num('fea.link_grip_held_max_0_N')), (70, num('fea.link_grip_held_max_70_N')), (100, num('fea.link_grip_held_max_100_N')), (134, num('fea.link_grip_held_max_134_N'))]
            ax.plot(*zip(*held), color=INK, lw=1.1, marker='o', ms=2.6)
            ax.text(56, 55.5, 'limit of the plastic, for hours', color=INK, fontsize=7, va='bottom')
            ax.axvline(wide, color='#BBBBBB', lw=.7, ls=':')
        ax.set_title(title, loc='left', fontsize=9, weight='bold', color=color)
        ax.set_xlim(0, 141)
        ax.set_ylim(0, 112)
        ax.set_xticks([0, 20, 40, 60, 80, 100, 120, 140])
        ax.set_xlabel('opening, mm')
        ax.grid(axis='y', color=GRID, lw=.5)
        ax.set_axisbelow(True)
    axes[0].set_ylabel('force of each finger, N')
    fig.subplots_adjust(wspace=.08)
    save(fig, 'report_grip.pdf')


# ---------------------------------------------------------------- stress before and after the last change of OLGA Link
def strength():
    name = {'grip_70N_held': '70 N for hours', 'springs_held': 'springs, always', 'one_finger_100N': '100 N, one finger', 'side_50N': '50 N from the side'}
    rows = []
    part = text('dev/simulation/fea/olga/results/link.md').split('## Before and after')[1].split('\n## ')[0]
    for line in part.splitlines():
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) == 8 and c[0] in name:
            rows.append((name[c[0]], c[1], {'along': 'L', 'across': 'X'}[c[2].split()[0]], 100 * float(c[3]) / float(c[7]), 100 * float(c[4]) / float(c[7])))
    rows = [r for r in rows if max(r[3], r[4]) > 100]                    # every place that was or is over the limit
    rows.sort(key=lambda r: -r[3])
    fig, ax = plt.subplots(figsize=(3.05, 0.2 * len(rows) + .55))
    for i, (load, piece, way, a, b) in enumerate(rows):
        y = len(rows) - i
        ax.plot([a, b], [y, y], color='#BBBBBB', lw=1.2, zorder=1)
        ax.scatter([a], [y], s=16, facecolor='white', edgecolor=LINK, lw=1.1, zorder=2)
        ax.scatter([b], [y], s=18, color=LINK if b <= 100 else INK, zorder=3)
    ax.axvline(100, color=INK, lw=.8)
    ax.set_yticks(range(1, len(rows) + 1), [f'{p} {w[0].upper()}, {l}' for l, p, w, a, b in rows][::-1], fontsize=6.6)
    ax.set_xlim(0, 165)
    ax.set_xlabel('highest stress, % of our limit')
    ax.grid(axis='x', color=GRID, lw=.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', length=0)
    save(fig, 'report_strength.pdf')
    return dict(rows=len(rows), over_before=sum(r[3] > 100 for r in rows), over_after=sum(r[4] > 100 for r in rows))


# ---------------------------------------------------------------- how many hands miss a fit, as drawn and at the end
def share(cell):
    cell = cell.replace('under', '').strip()
    m = re.match(r'([\d.]+) %', cell)
    return float(m.group(1))


def tolerance():
    page = text('mechanical/tolerances/README.md')
    rows = []
    for hand, head in (('Link', '### OLGA Link'), ('Rail', '### OLGA Rail'), ('both', '### Both hands')):
        for line in page.split(head)[1].split('\n### ')[0].split('\n## ')[0].splitlines():
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            if len(c) == 8 and re.match(r'[\d.]+ %', c[2]):
                rows.append((hand, c[0].split(' (')[0].split(', closed')[0], share(c[2]), share(c[5])))
    top = [r for r in rows if r[2] >= 30]
    top.sort(key=lambda r: -r[2])
    short = {'Fingertips at the same height': 'Fingertips at one height', 'Turn of the hand on the robot flange': 'Turn on the robot flange'}
    fig, ax = plt.subplots(figsize=(3.05, 0.2 * len(top) + .55))
    for i, (hand, what, a, b) in enumerate(top):
        y, color = len(top) - i, {'Link': LINK, 'Rail': RAIL, 'both': '#555555'}[hand]
        ax.plot([a, b], [y, y], color='#BBBBBB', lw=1.2, zorder=1)
        ax.scatter([a], [y], s=16, facecolor='white', edgecolor=color, lw=1.1, zorder=2)
        ax.scatter([b], [y], s=18, color=color, zorder=3)
    ax.set_yticks(range(1, len(top) + 1), [short.get(w, w) for h, w, a, b in top][::-1], fontsize=6.6)
    for t, r in zip(ax.get_yticklabels(), top[::-1]):
        t.set_color({'Link': LINK, 'Rail': RAIL, 'both': '#333333'}[r[0]])
    ax.set_xlim(-2, 100)
    ax.set_xlabel('share outside what the joint needs, %')
    ax.grid(axis='x', color=GRID, lw=.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', length=0)
    save(fig, 'report_tolerance.pdf')
    return dict(rows=len(rows), shown=len(top))


# ---------------------------------------------------------------- bin picking
def picking():
    hands = (('first_design', 'First design', '#8A8A8A'), ('link', 'OLGA Link', LINK), ('rail', 'OLGA Rail', RAIL))
    fig, ax = plt.subplots(figsize=(3.05, 1.9))
    out = {}
    for b, (folder, label) in enumerate((('shallow', 'bin 55 mm high'), ('deep', 'bin 120 mm high'))):
        for i, (key, title, color) in enumerate(hands):
            d = data(f'dev/simulation/mujoco/results/{key}/{folder}/summary.json')
            v = d['parts_moved']['pct']
            lo, hi = d['parts_moved_ci95_whole_runs_resampled']
            x = b * 3.9 + i
            ax.bar(x, v, width=.84, color=color)
            ax.errorbar(x, v, yerr=[[max(0, v - lo)], [max(0, hi - v)]], color=INK, lw=.8, capsize=2)
            ax.text(x, hi + 3, f'{v:.0f}' if v >= 10 else f'{v:.1f}', ha='center', fontsize=8)
            if b:
                ax.text(3.3, 98 - 13 * i, title, ha='left', va='center', color=color, fontsize=8.5, weight='bold')
            out[f'pick.{key}_{folder}'] = v
    ax.set_xticks([1, 4.9], ['bin 55 mm high', 'bin 120 mm high'])
    ax.tick_params(axis='x', length=0)
    ax.set_ylim(0, 112)
    ax.set_ylabel('parts moved, %')
    ax.grid(axis='y', color=GRID, lw=.5)
    ax.set_axisbelow(True)
    save(fig, 'report_picking.pdf')
    # the short trial with the leaning hand, 62 mm fingers only
    for r in data('dev/simulation/mujoco/results/trial_leaning/summary.json')['lines']:
        if r['finger_mm'] == 62:
            out[f"trial.{r['hand']}_{r['container']}_{r['lean']}"] = f"{r['pct']:.0f}"
            assert r['runs'] == 16
    return out


# ---------------------------------------------------------------- numbers for the text
def states(x, c):
    if isinstance(x, dict):
        if 'state' in x:
            c[x['state']] = c.get(x['state'], 0) + 1
        for v in x.values():
            states(v, c)
    elif isinstance(x, list):
        for v in x:
            states(v, c)
    return c


def joints():
    """every joint of the three fit lists once, counted like dev/tools/results/play_and_tolerances.py"""
    L = {}
    for n in ('link', 'rail', 'electronics'):
        with open(path(f'bom/fit/{n}.csv'), encoding='utf-8-sig', newline='') as f:
            L[n] = list(csv.DictReader(f))
    there = {r['joint'] for r in L['electronics']}
    twice = {'M6 x 10 low head into an older UR5 (CB3) (4)': 'M6 x 10 in the flange, UR5 CB3'}      # one joint, two names
    return [r for n in L for r in L[n] if 'from electronics.csv' not in str(r.get('source A')) and twice.get(r['joint']) not in there]


def numbers(extra):
    out = {}
    for k, v in N.items():
        w = v['value']
        if isinstance(w, list):
            continue
        out[k] = v.get('words') or f"{w:,.{v['digits']}f}"
    c = states(data('docs/results/records.json'), {})
    out['records.all'], out['records.final'] = str(sum(c.values())), str(c.get('final', 0))
    out['records.open'] = str(sum(c.values()) - c.get('final', 0))
    J = joints()
    for word, key in (('', ''), ('fits', '_good'), ('tight', '_tight'), ('wrong', '_wrong')):
        out['fit.all' + key] = str(sum(r['verdict'] == word or not word for r in J))
    ball = re.search(r'At 100 N one of its balls carries about (\d+) N by our estimate, its rating is (\d+) N', text('dev/simulation/fea/olga/results/link.md'))
    out['strength.ball_N'], out['strength.ball_rating_N'] = ball.groups()
    soft = data('dev/tests/software_tests.json')['software']
    out['software.passed'], out['software.failed'] = str(soft['passed']), str(soft['failed'])
    for k, v in extra.items():
        out[k] = f'{v:.1f}' if isinstance(v, float) else str(v)
    with open(os.path.join(HERE, 'report_numbers.tex'), 'w', encoding='utf8', newline='\n') as f:
        f.write('% written by docs/report/fig/report_figures.py from dev/tools/numbers.json and the result files, do not edit\n')
        for k in sorted(out):
            f.write('\\expandafter\\def\\csname olga@%s\\endcsname{%s}\n' % (k, out[k]))
    return out


if __name__ == '__main__':
    grip()
    s, t = strength(), tolerance()
    x = picking()
    x.update({f'strength.{k}': v for k, v in s.items()})
    x.update({f'tolerance.{k}': v for k, v in t.items()})
    o = numbers(x)
    for k in sorted(o):
        if k.split('.')[0] in ('records', 'fit', 'strength', 'tolerance', 'software') or k.startswith('pick.first') or k.startswith('pick.link_') or k.startswith('pick.rail_'):
            print(k, o[k])
    sys.exit(0)
