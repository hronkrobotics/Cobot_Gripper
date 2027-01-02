"""Charts and numbers of the final report. Reads the result files of the repository, types nothing in by hand.

    python docs/report/fig/report_figures.py

Writes report_*.pdf and report_numbers.tex beside itself. Needs matplotlib.
"""
import csv
import json
import math
import os
import re
import sys

import matplotlib
matplotlib.use('pdf')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LINK, RAIL, IRIS, INK, GRID, SOFT = '#B8410F', '#1C62B8', '#842375', '#222222', '#DDDDDD', '#9A9A9A'
plt.rcParams.update({'font.family': ['Arial', 'DejaVu Sans'], 'font.size': 8, 'axes.edgecolor': '#777777', 'axes.linewidth': .6,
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
    fig.savefig(os.path.join(HERE, name), bbox_inches='tight', pad_inches=.02, metadata={'CreationDate': None, 'Author': 'Haroon Khalid'})
    plt.close(fig)


N = data('dev/tools/numbers.json')
HANDS = ('link', 'rail', 'iris')
NAME = {'link': 'OLGA Link', 'rail': 'OLGA Rail', 'iris': 'OLGA Iris', 'first_design': 'First design'}
COLOR = {'link': LINK, 'rail': RAIL, 'iris': IRIS, 'first_design': '#8A8A8A'}
WIDE = 7.2                                                             # inches, the width of the text. Every figure is drawn in its final size, so 8 points stay 8 points


def num(key):
    return N[key]['value']


def pale(color, t=.38):
    """the same color with white in it, for "before" beside "after" """
    return tuple(1 - t * (1 - int(color[i:i + 2], 16) / 255) for i in (1, 3, 5))


def plain(ax, way='y'):
    ax.grid(axis=way, color=GRID, lw=.5)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- grip over the opening
def grip():
    fig, axes = plt.subplots(1, 3, figsize=(WIDE, 2.35), sharey=True)
    sys.path.insert(0, path('dev/tools'))
    from results.grip_and_motion import Drive, lasts
    for ax, hand in zip(axes, HANDS):
        m, color = data(f'mechanical/{hand}/motion.json'), COLOR[hand]
        wide = num(f'{hand}.grip_wide_mm')
        c = m['curve_columns']
        o, s = c.index('opening_mm'), c.index('spring_N')
        curve = [r for r in m['curve'] if max(0, m['opening'][0]) <= r[o] <= m['opening'][1]]
        long = [(q, lasts(hand, Drive(m), q)) for q in range(math.ceil(max(0, m['opening'][0])), int(wide) + 1, 2)]      # the same sums as docs/results/grip_and_motion.md
        short = [(x, y) for x, y in zip((0, 40, 70, 100, 140), num(f'{hand}.grip_short_curve_N')) if x <= wide]
        if hand == 'iris':                                             # no stronger short grip, so there is no second line
            short = []
        elif wide < 140:
            short.append((wide, num(f'{hand}.grip_short_wide_N')))
        ax.plot([r[o] for r in curve], [r[s] for r in curve], color=SOFT, lw=1.3)
        if short:
            ax.plot(*zip(*short), color=color, lw=1.2, ls=(0, (4, 2)))
            ax.text(4, 103, 'for a few minutes', color=INK, fontsize=8)
        ax.plot(*zip(*long), color=color, lw=2.2)
        y = {'link': 62, 'rail': 52, 'iris': 32}[hand]
        ax.text(4, y, 'for hours', color=INK, fontsize=8, weight='bold')
        ax.text(*{'link': (64, 25), 'rail': (64, 25), 'iris': (42, 3)}[hand], 'springs, no power', color='#555555', fontsize=8)
        ax.set_title(f"{NAME[hand]}, {'three' if hand == 'iris' else 'two'} fingers", loc='left', fontsize=9, weight='bold', color=color)
        ax.set_xlim(0, 151)
        ax.set_ylim(0, 112)
        ax.set_xticks([0, 50, 100, 150])
        ax.set_xlabel('size of the part, mm')
        plain(ax)
    axes[0].set_ylabel('force of each finger, N')
    fig.subplots_adjust(wspace=.13)
    save(fig, 'report_grip.pdf')


# ---------------------------------------------------------------- the printed parts of OLGA Link before and after the last change
def two_bars(ax, rows, limit=None, last=''):
    """rows = [(name, before, after, color)] from top to bottom, a pale bar over a full one, the value at its end"""
    n = len(rows)
    for i, (name, a, b, color) in enumerate(rows):
        y = n - i
        ax.barh(y + .19, max(a, .25), height=.33, color=pale(color))
        ax.barh(y - .19, max(b, .25), height=.33, color=color)
        for v, dy in ((a, .19), (b, -.19)):
            x = limit if limit and .82 * limit < v < limit else v      # a number never stands on the line of the limit
            ax.text(x + 1.5 * ax.get_xlim()[1] / 100, y + dy, 'under 0.1 %' if v < .1 else f'{v:.0f} %' if v >= 10 else f'{v:.1f} %', va='center', fontsize=7.5, color=INK)
    ax.set_yticks(range(1, n + 1), [r[0] for r in rows][::-1], fontsize=8)
    ax.tick_params(axis='y', length=0)
    ax.set_ylim(.45, n + .55)
    if limit:
        ax.axvline(limit, color=INK, lw=.9)
        ax.text(limit, n + .6, last, ha='center', va='bottom', fontsize=7.5, color=INK)
    plain(ax, 'x')


def strength():
    load = {'grip_70N_held': '70 N grip for hours', 'springs_held': 'springs, for hours', 'one_finger_100N': '100 N on one finger', 'side_50N': '50 N from the side'}
    worst, rows = {}, []
    part = text('dev/simulation/fea/olga/results/link.md').split('## Before and after')[1].split('\n## ')[0]
    for line in part.splitlines():
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) == 8 and c[0] in load:
            a, b = 100 * float(c[3]) / float(c[7]), 100 * float(c[4]) / float(c[7])
            rows.append((a, b))
            w = worst.setdefault(c[1], [(0, ''), (0, '')])
            w[0], w[1] = max(w[0], (a, load[c[0]])), max(w[1], (b, load[c[0]]))
    fig, ax = plt.subplots(figsize=(4.0, 2.25))
    ax.set_xlim(0, 185)
    order = sorted(worst, key=lambda p: -worst[p][0][0])
    two_bars(ax, [(p.capitalize(), worst[p][0][0], worst[p][1][0], LINK) for p in order], limit=100, last='our limit')
    ax.set_xlabel('highest stress in the part, in percent of our limit')
    ax.legend(handles=[Patch(color=pale(LINK), label='before'), Patch(color=LINK, label='after')], loc='lower right', frameon=False, fontsize=8, handlelength=1.1)
    save(fig, 'report_strength.pdf')
    return dict(rows=len(rows), over_before=sum(a > 100 for a, b in rows), over_after=sum(b > 100 for a, b in rows))


# ---------------------------------------------------------------- how many hands miss a fit, as drawn and at the end
def stress(name='link_7_hours_outer_arm', views=((170, 95, 500, 690), (785, 92, 1291, 655)), bar=(67, 593, 734)):
    """the weakest place of OLGA Link: the picture of the strength calculation with a scale that can be read in the paper.
    views = part of the picture for the whole part and for the close-up, bar = where its color scale lies, in pixels"""
    im = plt.imread(path(f'dev/simulation/fea/olga/results/{name}.jpg'))
    shape = [(x1 - x0) / (y1 - y0) for x0, y0, x1, y1 in views]
    fig = plt.figure(figsize=(3.3, 2.15))
    g = fig.add_gridspec(2, 2, width_ratios=shape, height_ratios=(1, .055), wspace=.06, hspace=.07)
    for n, ((x0, y0, x1, y1), t) in enumerate(zip(views, ('whole arm', 'its lower corner'))):
        a = fig.add_subplot(g[0, n])
        a.imshow(im[y0:y1, x0:x1], interpolation='lanczos', aspect='auto')
        a.set_title(t, fontsize=8, pad=3)
        a.set(xticks=[], yticks=[])
        for s in a.spines.values():
            s.set_visible(False)
    a = fig.add_subplot(g[1, :])
    a.imshow(im[bar[2]:bar[2] + 1, bar[0]:bar[1]], aspect='auto', extent=(0, 100, 0, 1))
    a.set(yticks=[], xticks=range(0, 101, 25), xticklabels=[f'{x} %' for x in range(0, 101, 25)])
    a.tick_params(length=2)
    a.set_xlabel('stress, in percent of our limit. Orange: over the limit', labelpad=2)
    for s in a.spines.values():
        s.set_visible(True)
    save(fig, 'report_stress.pdf')


def share(cell):
    cell = cell.replace('under', '').strip()
    m = re.match(r'([\d.]+) %', cell)
    return float(m.group(1)) * (.1 if 'under' in cell else 1)


# lines of mechanical/tolerances/README.md, three of each hand, and the fault in plain words
FIT = [('link', 'End play of an outer arm', 'Outer arm rattles or binds'),
       ('link', 'Pin 5 x 10 free of the groove floor', 'Roller pin scrapes in its groove'),
       ('link', 'Pin 8 x 12 free of the cam', 'Arm pin touches the cam disc'),
       ('rail', 'Gear runs true', 'Gear runs out by over 0.1 mm'),
       ('rail', 'Opens 140 or more', 'Hand opens less than 140 mm'),
       ('rail', 'Teeth never press on each other', 'Teeth press on each other'),
       ('iris', 'Play of a fingertip, pulled outward', 'Finger moves over 0.6 mm when pulled'),
       ('iris', 'Force of a finger without power, closed (N)', 'Springs alone press under 5 N, closed'),
       ('iris', 'Lower end of a sector in its bearing', 'Sector needs sanding to fit its bearing')]


def tolerance():
    page = text('mechanical/tolerances/README.md')
    found, rows = {}, 0
    for hand, head in (('link', '### OLGA Link'), ('rail', '### OLGA Rail'), ('iris', '### OLGA Iris'), ('both', '### Parts that hands share')):
        for line in page.split(head)[1].split('\n### ')[0].split('\n## ')[0].splitlines():
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            if len(c) == 8 and re.match(r'(under )?[\d.]+ %', c[2]):
                found[hand, c[0]] = (share(c[2]), share(c[5]))
                rows += 1
    fig, axes = plt.subplots(3, 1, figsize=(4.4, 4.1), sharex=True)
    for ax, hand in zip(axes, HANDS):
        ax.set_xlim(0, 112)
        two_bars(ax, [(words, *found[hand, key], COLOR[hand]) for h, key, words in FIT if h == hand])
        ax.set_title(NAME[hand], loc='left', fontsize=9, weight='bold', color=COLOR[hand], pad=3)
        ax.set_xticks([0, 25, 50, 75, 100])
    axes[-1].set_xlabel('share of 200,000 random hands with this fault, %')
    axes[0].legend(handles=[Patch(color=pale('#555555'), label='as first drawn'), Patch(color='#555555', label='now, by the guide')], loc='lower right', frameon=False, fontsize=8, handlelength=1.1, borderaxespad=0, bbox_to_anchor=(1, .98), ncol=2, columnspacing=1.2)
    fig.subplots_adjust(hspace=.34)
    save(fig, 'report_tolerance.pdf')
    return dict(rows=rows, shown=sum(a >= 30 for a, b in found.values()))


# ---------------------------------------------------------------- bin picking
def picking():
    fig, ax = plt.subplots(figsize=(4.3, 2.35))
    out, x, ticks = {}, 0, []
    for folder, label, hands in (('shallow', 'bin, 55 mm high', ('first_design', *HANDS)), ('deep', 'bin, 120 mm high', ('first_design', *HANDS)), ('tray', 'flat tray, small parts', ('rail', 'iris'))):
        start = x
        for key in hands:
            f = f'dev/simulation/mujoco/results/{key}/{folder}/summary.json'
            if not os.path.exists(path(f)):
                continue
            d = data(f)
            v = d['parts_moved']['pct']
            lo, hi = d['parts_moved_ci95_whole_runs_resampled']
            ax.bar(x, v, width=.86, color=COLOR[key])
            ax.errorbar(x, v, yerr=[[max(0, v - lo)], [max(0, hi - v)]], color=INK, lw=.8, capsize=2)
            ax.text(x, hi + 2.5, f'{v:.0f}' if v >= 10 else f'{v:.1f}', ha='center', fontsize=8)
            out[f'pick.{key}_{folder}'] = v
            x += 1
        ticks.append(((start + x - 1) / 2, label))
        x += .9
    ax.set_xticks([t for t, _ in ticks], [w for _, w in ticks], fontsize=8)
    ax.tick_params(axis='x', length=0)
    ax.set_ylim(0, 112)
    ax.set_ylabel('parts moved, %')
    ax.legend(handles=[Patch(color=COLOR[k], label=NAME[k]) for k in ('first_design', *HANDS)], loc='lower left', bbox_to_anchor=(-.02, 1.0), ncol=4, frameon=False, fontsize=8, handlelength=1.0, columnspacing=1.1, borderaxespad=0)
    plain(ax)
    save(fig, 'report_picking.pdf')
    return out


# ---------------------------------------------------------------- tubes that stand upright
def one(rows, **k):
    q = [r for r in rows if all(r[a] == b for a, b in k.items())]
    assert len(q) == 1, k
    return q[0]


def tubes(S):
    # where the tubes stood at the end, seen from above
    fig, axes = plt.subplots(1, 3, figsize=(WIDE, 2.62))
    for ax, hand in zip(axes, HANDS):
        t = one(S['table'], hand=hand, gap=25, sees=6, twice=0, mu=.4)
        ax.add_patch(plt.Circle((0, 0), 3, fc='#F4F1EC', ec=INK, lw=.9, ls=(0, (4, 3))))
        ax.plot([p[0] for p in t['places']], [p[1] for p in t['places']], 'o', ms=3.6, mfc=COLOR[hand], mec='white', mew=.4)
        ax.plot([0], [0], '+', color=INK, ms=7, mew=1)
        ax.set_xlim(-6.4, 6.4), ax.set_ylim(-6.4, 6.4)
        ax.set_aspect('equal')
        ax.set_xticks([-6, -3, 0, 3, 6]), ax.set_yticks([-6, -3, 0, 3, 6])
        ax.set_title(NAME[hand], loc='left', fontsize=9, weight='bold', color=COLOR[hand])
        ax.set_xlabel(f"{t['near']} of {t['tubes']} tubes inside the ring", fontsize=8.5)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(True)
    axes[0].set_ylabel('mm beside the mark')
    fig.subplots_adjust(wspace=.16)
    save(fig, 'report_tubes_marks.pdf')

    # the share near the mark over the gap
    fig, ax = plt.subplots(figsize=(4.5, 2.1))
    gaps = sorted({t['gap'] for t in S['table']})
    for i, g in enumerate(gaps):
        for j, hand in enumerate(HANDS):
            t = one(S['table'], hand=hand, gap=g, sees=6, twice=0, mu=.4)
            v, lo, hi = (100 * q for q in t['share'])
            x = i * 3.8 + j
            ax.bar(x, v, width=.86, color=COLOR[hand])
            ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], color=INK, lw=.8, capsize=2)
            ax.text(x, hi + 2.5, f'{v:.0f}', ha='center', fontsize=8)
    ax.set_xticks([i * 3.8 + 1 for i in range(len(gaps))], [f'{g:g} mm' for g in gaps], fontsize=8)
    ax.tick_params(axis='x', length=0)
    ax.set_xlabel('free space between neighboring tubes')
    ax.set_ylabel('within 3 mm of the mark, %')
    ax.set_ylim(0, 112)
    ax.legend(handles=[Patch(color=COLOR[k], label=NAME[k]) for k in HANDS], loc='lower left', bbox_to_anchor=(-.02, 1.0), ncol=3, frameon=False, fontsize=8, handlelength=1.0, columnspacing=1.3, borderaxespad=0)
    plain(ax)
    save(fig, 'report_tubes_gap.pdf')

    # one grip, the tube stands off the middle
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 2.3), gridspec_kw=dict(width_ratios=[1, 1.12], wspace=.24))
    for hand, lw in (('link', 5.0), ('rail', 1.6), ('iris', 2.0)):       # Link and Rail give the same line: a wide one below, a thin one above
        r = [dict(e=0, worst_held=0)] + one(S['off'], hand=hand, D=40, mu=.4, twice=0)['rows']
        a.plot([p['e'] for p in r], [p['worst_held'] for p in r], color=COLOR[hand], lw=lw, solid_capstyle='round', zorder=3 if hand == 'link' else 4)
    a.annotate('OLGA Link (wide) and\nOLGA Rail (thin)', (6.6, 6.7), xytext=(.5, 9.6), fontsize=8, arrowprops=dict(arrowstyle='-', color='#777777', lw=.7, shrinkB=3, relpos=(1, 0)))
    lost = next(p for p in one(S['off'], hand='iris', D=40, mu=.4, twice=0)['rows'] if p['e'] == 8)
    a.annotate(f"OLGA Iris. At 8 mm\n{lost['lost']} of {lost['of']} tubes fell" if lost['lost'] else 'OLGA Iris', (8, lost['worst_held']), xytext=(7.5, 2.3), fontsize=8, arrowprops=dict(arrowstyle='-', color='#777777', lw=.7, shrinkB=3, relpos=(.3, 1)))
    a.set_xlim(0, 12.3), a.set_ylim(0, 12.6)
    a.set_xticks(range(0, 13, 2)), a.set_yticks(range(0, 13, 2))
    a.set_xlabel('tube off the middle before the grip, mm')
    a.set_ylabel('after the grip, worst side, mm')
    a.set_title('a   One grip on a 40 mm tube', loc='left', fontsize=9, weight='bold')
    a.grid(color=GRID, lw=.5)
    a.set_axisbelow(True)
    D = (20, 40, 60, 80, 100)
    for mu, t in ((.2, 1.0), (.3, .78), (.4, .56), (.6, .34)):
        v = [one(S['off'], hand='iris', D=d, mu=mu, twice=0)['always_centred_up_to'] for d in D]
        b.plot(D, v, color=pale(IRIS, t), lw=2, marker='o', ms=4, mec='white', mew=.6)
        b.text(102.5, v[-1] + {.2: .55, .3: -.55, .4: -.75, .6: 0}[mu], f'friction {mu:g}', fontsize=8, va='center')
    b.set_xlim(16, 127), b.set_ylim(-.6, 13.2)
    b.set_xticks(D), b.set_yticks(range(0, 13, 2))
    b.set_xlabel('diameter of the tube, mm')
    b.set_ylabel('may stand off the middle, mm')
    b.set_title('b   How far off OLGA Iris still centers a tube', loc='left', fontsize=9, weight='bold')
    plain(b)
    save(fig, 'report_tubes_centre.pdf')

    # pull until it slips, from the weakest to the strongest direction
    fig, ax = plt.subplots(figsize=(4.5, 1.95))
    y, ticks = 0, []
    for way, words in (('middle', 'at the height\nof the fingers'), ('end', 'at the lower end\nof the tube')):
        top = y
        for hand in HANDS:
            q = one(S['pull'], hand=hand, D=40, way=way, mu=.4)
            lo, hi = q['weakest'], q['strongest']
            ax.barh(-y, hi - lo, left=lo, height=.62, color=COLOR[hand])
            ax.text(lo - 1, -y, f'{lo:.0f}', ha='right', va='center', fontsize=8)
            ax.text(hi + 1, -y, f'{hi:.0f} N   {NAME[hand]}', ha='left', va='center', fontsize=8)
            y += 1
        ticks.append((-(top + y - 1) / 2, words))
        y += .7
    ax.set_yticks([t for t, _ in ticks], [w for _, w in ticks], fontsize=8)
    ax.tick_params(axis='y', length=0)
    ax.set_xlim(0, 104)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_xlabel('sideways pull at which a 40 mm tube slips, N')
    plain(ax, 'x')
    save(fig, 'report_tubes_pull.pdf')


# ---------------------------------------------------------------- pictures that are only cut out, with words on them
def photo(source, name, box, wide, words=()):
    """box: left, top, right, bottom in the pixels of the source. words: x, y, text, in the same pixels"""
    from PIL import Image
    im = Image.open(path(source)).convert('RGB').crop(box)
    fig = plt.figure(figsize=(wide, wide * im.height / im.width))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.imshow(im, interpolation='lanczos')
    ax.axis('off')
    for x, y, w in words:
        ax.text(x - box[0], y - box[1], w, color='white', fontsize=9.5, ha='center', va='center', linespacing=1.25)
    fig.savefig(os.path.join(HERE, name), dpi=300, metadata={'CreationDate': None, 'Author': 'Haroon Khalid'})
    plt.close(fig)


def photos():
    photo('docs/studies/img/block_layout.jpg', 'report_old_layout.pdf', (15, 15, 690, 502), 2.9, ((123, 240, 'motor'), (453, 290, 'box with\nthe board')))      # the left one of three views
    photo('docs/report/fig/pick_grip.jpg', 'report_pick_photo.pdf', (470, 110, 1370, 980), 2.6)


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
    out['software.day_runs'], out['software.day_checks'] = str(soft['day']['runs']), f"{soft['day']['checks']:,}"
    assert soft['day']['result'] == 'Everything agrees.', 'the paper says that the simulated day found no difference'
    for k, v in extra.items():
        out[k] = f'{v:.1f}' if isinstance(v, float) else str(v)
    with open(os.path.join(HERE, 'report_numbers.tex'), 'w', encoding='utf8', newline='\n') as f:
        f.write('% written by docs/report/fig/report_figures.py from dev/tools/numbers.json and the result files, do not edit\n')
        for k in sorted(out):
            f.write('\\expandafter\\def\\csname olga@%s\\endcsname{%s}\n' % (k, out[k]))
    return out


if __name__ == '__main__':
    grip()
    photos()
    stress()
    s, t = strength(), tolerance()
    x = picking()
    tubes(data('dev/simulation/mujoco/results/tubes/summary.json'))
    x.update({f'strength.{k}': v for k, v in s.items()})
    x.update({f'tolerance.{k}': v for k, v in t.items()})
    o = numbers(x)
    for k in sorted(o):
        if k.split('.')[0] in ('records', 'fit', 'strength', 'tolerance', 'software') or k.startswith('pick.first') or k.startswith('pick.link_') or k.startswith('pick.rail_'):
            print(k, o[k])
    sys.exit(0)
