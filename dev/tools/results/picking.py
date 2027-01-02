"""Picking parts out of a bin with a simulated robot arm.

Two sets of runs. The 40 runs of 2 January 2027, seeds 420 to 459, in results/<hand>/<container>/: all three hands with the parts of that day, straight from above.
And the short trial of a program that may lean the hand, in results/trial_leaning/: state TRIAL, without OLGA Iris. See its README.md.
The runs of 25 December 2026 (seeds 360 to 399) had earlier parts. They are in the history of the repository.
"""
import collections
import hashlib
import math
import os
import re

import numpy as np

from .core import EARLIER, OLDER, TRIAL, Campaign, Chart, HAND, listed, load, path, signed

M = 'dev/simulation/mujoco/'
R = M + 'results/'
SEEDS, RUNS = '420 to 459', 40                                         # the runs that count, runs for each hand and container
OLD_SEEDS = '360 to 399'                                               # the runs of 25 December. Only the comparison with older fingers still uses them
HANDS, TWO = ('link', 'rail', 'iris'), ('link', 'rail')                 # TWO: the trials that were made before OLGA Iris was there
BINS = ('shallow', 'deep')
TRY = ('shallow', 'deep', 'box300', 'box400')                          # containers of the short trial
PLAN = {'box300': ((300, 200, 120), 1), 'box400': ((400, 300, 120), 2)}   # outside size and sets of 12 parts of the two boxes. Only the program of the short trial knows them
SAID = dict(shallow='low bin', deep='deep bin', box300='small box', box400='large box')
SHORT = dict(shallow='low bin', deep='deep bin', box300='300 x 200', box400='400 x 300', tray='tray')


def scene():
    return load(M + 'config/scene.json')


def size(b):
    """outside length, width, height and the sets of parts of a container, from the scene file when it is in there"""
    s = scene().get({'shallow': 'bin', 'deep': 'deep_bin'}.get(b, b))    # the two bins have other names in there
    if not s:
        return PLAN[b]
    f = s.get('flange') or s['outer']
    return (max(f[:2]), min(f[:2]), s['height']), s.get('sets_of_parts', 1)


def name(b):
    (x, y, z), _ = size(b)
    return {'shallow': f'Low bin, {z:g} mm high', 'deep': f'Deep bin, {z:g} mm high'}.get(b, f'Box {x:g} x {y:g} x {z:g} mm')


def low(t):
    return t[0].lower() + t[1:]


def folders(h, bins):
    return [f'{R}{h}/{b}/' for b in bins]


def files(h, names, bins=BINS):
    return [f + n for f in folders(h, bins) for n in ('summary.json', 'inputs.json') + names]


# ================================================================ is it the final run?
def fault(folder):
    """'' when this folder holds the final run, or what is wrong with it"""
    if not os.path.exists(path(folder + 'summary.json')):
        return 'not there yet'
    s = load(folder + 'summary.json')
    if s['seeds'] != SEEDS:
        return f'seeds {s["seeds"]}'
    if s['runs'] != RUNS:
        return f'only {s["runs"]} runs'
    inp = load(folder + 'inputs.json') if os.path.exists(path(folder + 'inputs.json')) else {}
    for f in ('scene.json', 'parts.json', 'tray.json'):                # the simulation writes down with which files it ran
        k = M + 'config/' + f
        if k in inp and hashlib.md5(open(path(k), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()[:12] != inp[k]:
            return f'{f} was changed after the run'
    return ''


def last_run(c, h):
    q = {fault(os.path.dirname(f) + '/') for f in c.data[h] if f.endswith('summary.json')} - {''}
    return (EARLIER, f'Older run, {listed(sorted(q))}. The hands changed after it.', '2026-12-25') if q else ''


COMMON = 'Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most'
STRAIGHT = 'The hand always comes straight from above'
TITLE = 'Picking parts'
INTRO = f"""
Can the hand take parts out of a container? A simulated robot arm (CR3) with the hand picks mixed parts from one container and puts them into another one. Every run has a number, the seed. It decides how the parts fall.

OLGA Iris was made for round parts that stand free. Its own tests are on the page about [round parts](docs/results/round_parts.md). Here it gets the same bins as the other two hands, and you can see where it does not fit.

There are two sets of numbers, and they cannot be compared with each other, because the piles are not the same:

| | Runs of 2 January 2027 | Short trial |
|---|---|---|
| Hands | all three, with the parts of today | OLGA Link and OLGA Rail with earlier parts |
| Picking program | comes straight from above | may also lean the hand by up to 35° |
| Runs | {RUNS} for each hand and bin, seeds {SEEDS} | 16 for each line, seeds 400 to 415. The program was tuned on the first eight |
| Good for | how many parts to expect in the two bins, straight from above | whether leaning helps |

The runs of 25 December had earlier parts and other piles. They gave nearly the same shares: OLGA Link 78 % in the low and 25 % in the deep bin, OLGA Rail 79 and 5 %.

## Not run yet

- The full run with a hand that may lean.
- Any run with the camera on the hand, or with a cable along the arm.

Nothing was picked with a real hand.
"""


# ================================================================ the data
def get(c, h, b, n):
    return c.get(h, c.data[h].index(f'{R}{h}/{b}/{n}'))


def bins_of(c):
    q = [f.split('/')[-2] for f in next(iter(c.data.values())) if f.endswith('summary.json')]
    return list(dict.fromkeys(q))


def pairs(c):
    """[(container, hand)], container after container"""
    return [(b, h) for b in bins_of(c) for h in c.hands() if any(f'/{b}/' in f for f in c.data[h])]


def shares(c, h, b):
    return [100 * r['own_grip'] / r['parts'] for r in get(c, h, b, 'runs.csv')]


def moved(c, h, b):
    s = get(c, h, b, 'summary.json')
    return s['parts_moved'], s['parts_moved_ci95_whole_runs_resampled']


def first_design(b):
    """the hand of the first design, only when it ran with the same seeds"""
    f = f'{R}first_design/{b}/'
    s = load(f + 'summary.json') if os.path.exists(path(f + 'summary.json')) else {}
    return s if s.get('seeds') == SEEDS and s['runs'] == RUNS else None


def kind(part):
    """cube_2 is the second cube of the box with all parts twice"""
    a, _, n = part.rpartition('_')
    return a if n.isdigit() else part


def resampled(x, n=4000):
    """95 % range of a mean: draw whole runs again and again, always the same way. The same method as dev/simulation/mujoco/compare.py"""
    rng, x = np.random.default_rng(0), np.asarray(x, float)
    b = np.array([rng.choice(x, len(x)).mean() for _ in range(n)])
    return np.percentile(b, 2.5), np.percentile(b, 97.5)


def total(c, f):
    return sum(f(c, h, b) for b, h in pairs(c))


# ================================================================ two forms that only this page needs
def lanes(T, title, sub, rows, xmin, xmax, ticks, form='{:g}', limit=None, limit_name='', axis_name=''):
    """one lane per container and hand. rows = [dict(name, right, color, mid, span=(low, high), runs=[values])]. runs become gray dots, equal values one bigger dot"""
    Y, y = [], 0.0
    for r in rows:
        y += 50 if r['name'] else 42
        Y.append(y - 11)
    tall = y + 2
    fig, ax = T.card(title, sub, plot=tall, bottom=62 if axis_name else 40, top=32 if limit_name else 8, left=26, right=26)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(tall, 0)
    ax.grid(False)
    ax.set_yticks([])
    thin = T.grid if T.mode == 'dark' else T.edge
    for r, y in zip(rows, Y):
        T.names(ax, y - 16, r['name'], r['right'], x0=-8 / (T.W - 52))        # flush with the title
        ax.plot([xmin, xmax], [y, y], color=thin, lw=1, zorder=1)
        for t in ticks:
            ax.plot([t, t], [y - 7, y + 7], color=thin, lw=1, zorder=1)
        if limit is not None:
            ax.plot([limit, limit], [y - 9, y + 11], color=T.limit_ink, lw=1.5, ls=(0, (6, 4)), zorder=2)
        for v, n in collections.Counter(min(max(v, xmin), xmax) for v in r.get('runs', ())).items():
            T.dots(ax, [v], [y], T.gray, size=2.5 + 2 * math.sqrt(n), z=3)
        if r.get('span'):
            a, b = (min(max(v, xmin), xmax) for v in r['span'])
            ax.plot([a, b], [y, y], color=T.surface, lw=8, zorder=4)
            ax.plot([a, b], [y, y], color=r['color'], lw=4, zorder=4.5)
        if r.get('mid') is not None:
            T.dots(ax, [min(r['mid'], xmax)], [y], r['color'], size=11, z=5)
    if limit_name:
        right = (limit - xmin) / (xmax - xmin) < .5
        ax.annotate(limit_name, (limit, 1), xycoords=('data', 'axes fraction'), xytext=(0, 10), textcoords='offset points', ha='left' if right else 'right', va='baseline', fontsize=T.SMALL, color=T.ink, annotation_clip=False)
    ax.set_xticks(ticks)
    ax.set_xticklabels([form.format(t).replace('+0', '0').replace('-', '\u2212') for t in ticks])
    if axis_name:
        ax.set_xlabel(axis_name, fontsize=T.SMALL, labelpad=6)
    for s in ('left', 'bottom'):
        ax.spines[s].set_visible(False)
    return fig


def grid_bars(T, title, sub, cols, rows, hands, top, form='{:.0f}%', left=0, track=False):
    """small bars in a grid: rows = [(name, {(column, hand): value})], a third {} with (low, high) gives thin range lines. left = room for the names beside the bars, 0 = names above them. track = show the full length 100 %"""
    n, h = len(hands), 13.0
    step = (0 if left else 24) + n * (h + 3) + (12 if left else 14)
    head = 44 if any(t for _, t in cols) else 26 if n > 1 else 4
    tall = head + step * len(rows)
    fig, ax = T.card(title, sub, plot=tall, top=6)
    w = T.W - 2.0 * T.PAD
    ax.set_xlim(0, w)
    ax.set_ylim(tall, 0)
    ax.axis('off')
    x = 0
    for q in hands if len(hands) > 1 else ():
        T.dots(ax, [x + 6], [9], T.hand[q], size=9)
        ax.text(x + 17, 9, HAND[q], va='center', fontsize=T.SMALL, color=T.ink)
        x += 112
    cw = (w - left) / len(cols)
    room = cw - 14 - (0 if track and len(cols) > 1 else 40 if len(cols) > 1 else 74)
    for j, (_, t) in enumerate(cols):
        ax.text(left + j * cw, 36, t, va='baseline', fontsize=T.SMALL, color=T.soft)
    for i, (t, v, *more) in enumerate(rows):
        y = head + 2 + i * step
        ax.text(0, y + (n * (h + 3) - 3) / 2 if left else y + 14, t, va='center' if left else 'baseline', fontsize=T.TEXT, color=T.ink)
        y += 0 if left else 21
        for j, (b, _) in enumerate(cols):
            x0 = left + j * cw
            for k, q in enumerate(hands):
                z, a = v.get((b, q)), y + k * (h + 3) + h / 2
                if track:
                    T._bar(ax, x0, x0 + room, a, h, 1.0, T.zone)
                if z is None:
                    ax.text(x0, a, '?', va='center', fontsize=T.SMALL, color=T.soft)
                    continue
                if z > 0:
                    T._bar(ax, x0, x0 + max(room * min(z / top, 1), 2), a, h, 1.0, T.hand[q])
                if more:
                    ax.plot([x0 + room * w_ / top for w_ in more[0][b, q]], [a, a], color=T.ink, lw=1.2, zorder=4)
                if not (track and len(cols) > 1):
                    ax.text(x0 + (room if track else room * min(z / top, 1)) + 6, a, form.format(z) if not 0 < z < .5 else '<' + form.format(1), va='center', fontsize=T.SMALL, color=T.ink)
    return fig


# ================================================================ 1 how many parts
def bins_charts(c):
    H, B = c.hands(), bins_of(c)
    rows = []
    for b in B:
        for i, h in enumerate(H):
            m, ci = moved(c, h, b)
            rows.append(dict(name=name(b) if i == 0 else '', right=f'{HAND[h]} {m["pct"]:.0f}%', color=lambda T, h=h: T.hand[h], mid=m['pct'], span=ci, runs=shares(c, h, b)))
        s = first_design(b)
        if s:
            rows.append(dict(name='', right=f'first design {s["parts_moved"]["pct"]:.0f}%', color=lambda T: T.gray, mid=s['parts_moved']['pct'], span=s['parts_moved_ci95_whole_runs_resampled']))
    lohi = lambda h: (min(moved(c, h, b)[0]['pct'] for b in B), max(moved(c, h, b)[0]['pct'] for b in B))
    title = 'Parts moved: ' + ', '.join(f'{HAND[h]} {lohi(h)[0]:.0f} to {lohi(h)[1]:.0f}%' for h in H)
    alt = title + '. ' + '; '.join(f'{name(b)}: ' + ', '.join(f'{HAND[h]} {moved(c, h, b)[0]["pct"]:.0f} percent' for h in H) for b in B) + '.'
    draw = lambda T: lanes(T, title, f'Big dot: all {RUNS} runs. Line: 95% range. Gray dots: single runs, a bigger dot is more runs.', [{**r, 'color': r['color'](T)} for r in rows], 0, 100, [0, 25, 50, 75, 100], '{:g}%')
    return [Chart('picking_moved', alt, draw)]


percent = lambda v: f'{v:.1f}' if 0 < v < 1 else f'{v:.0f}'
say_bin = lambda b: re.sub(r', (\d+ mm high)$', r' (\1)', low(name(b)))          # "low bin (55 mm high)", for the middle of a sentence
two = lambda c: [h for h in c.hands() if h in TWO] or c.hands()          # the hands with two fingers. They fail for other reasons than OLGA Iris


def bins_meaning(c):
    H, B, L = c.hands(), bins_of(c), []
    for b in B:
        L.append(f'Out of the {say_bin(b)} ' + listed([f'{HAND[h]} took {percent(moved(c, h, b)[0]["pct"])} % of the parts' if h == H[0] else f'{HAND[h]} {percent(moved(c, h, b)[0]["pct"])} %' for h in H]) + '.')
    e = {(b, h): get(c, h, b, 'summary.json')['bins_emptied'] for b, h in pairs(c)}
    (b, h), k = max(e.items(), key=lambda q: q[1]['pct'])
    if k['pct'] < 95:
        L.append(f'Plan for the parts that stay behind: even the best pair, {HAND[h]} and the {say_bin(b)}, ended with an empty bin in only {k["good"]} of {k["of"]} runs.')
    if set(TWO) <= set(H):
        apart = [(b, max(TWO, key=lambda h: moved(c, h, b)[0]['pct'])) for b in B if moved(c, 'link', b)[1][0] > moved(c, 'rail', b)[1][1] or moved(c, 'rail', b)[1][0] > moved(c, 'link', b)[1][1]]
        L.append('Between OLGA Link and OLGA Rail the difference is larger than chance here: ' + listed([f'{low(name(b))} ({HAND[h]} is better)' for b, h in apart]) + '.' if apart else 'Between OLGA Link and OLGA Rail there is no difference that is larger than chance.')
    if 'iris' in H and all(moved(c, 'iris', b)[1][1] < moved(c, h, b)[1][0] for b in B for h in H if h != 'iris'):
        L.append('OLGA Iris needs room on three sides of a part. In a bin that room is rarely there, so it is the wrong hand for this work.')
    old = [(b, first_design(b)) for b in B if first_design(b)]
    better = [b for b, s in old if all(s['parts_moved']['pct'] > moved(c, h, b)[0]['pct'] for h in H)]
    if better:
        L.append(f'The hand of our first design, on the same seeds, still moves more parts here: {listed([low(name(b)) for b in better])}.')
    return ' '.join(L)


def bins_table(c):
    rows = []
    for b, h in pairs(c):
        s = get(c, h, b, 'summary.json')
        m, ci = moved(c, h, b)
        rows.append((name(b), HAND[h], f'{m["good"]} of {m["of"]}', f'{m["pct"]:.1f} %', f'{ci[0]:.0f} to {ci[1]:.0f} %', f'{s["bins_emptied"]["good"]} of {s["bins_emptied"]["of"]}', s['pushes']['total'], s['arm_stops']))
    for b in bins_of(c):
        s = first_design(b)
        if s:
            m, ci = s['parts_moved'], s['parts_moved_ci95_whole_runs_resampled']
            rows.append((name(b), 'First design', f'{m["good"]} of {m["of"]}', f'{m["pct"]:.1f} %', f'{ci[0]:.0f} to {ci[1]:.0f} %', f'{s["bins_emptied"]["good"]} of {s["bins_emptied"]["of"]}', s['pushes']['total'], s['arm_stops']))
    return [('All numbers of the chart', ['Container', 'Hand', 'Parts moved', 'Share', '95 % range', 'Empty at the end', 'Pushes to free a part', 'Runs ended by an arm stop'], rows)]


SAME = f'Seeds {SEEDS}, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings'
NO_CAMERA = 'Good for comparing hands and containers, weak for the exact share. The program knows the place of every part exactly. A real camera makes errors, so a real robot will move fewer parts. '
MORE = [('the simulation, its rules and its limits', M + 'README.md')]
SETTINGS = f'Seeds {SEEDS}, the same for all hands. The place, size, mass and friction of the parts change with the seed<br>{COMMON}'


def record(key, question, names, loaded, bins=BINS, hands=HANDS, runs=None, settings=SETTINGS, first=None, **k):
    """first = the files of one container in this order. The website reads the records bin_*: summary.json first, by_part.csv second"""
    return Campaign(key=key, question=question, data={h: [f + n for f in folders(h, bins) for n in first] if first else files(h, names, bins) for h in hands}, loaded=loaded, ready=last_run, settings=f'{settings}. {STRAIGHT}', runs=runs or f'{RUNS} for each hand and each container',
                    command=[f'python {M}run_all.py --gripper {h}' for h in hands], program=f'[run_all.py]({M}run_all.py), physics by MuJoCo', more=MORE, **k)


# ================================================================ 2 one container, kind by kind
PART = dict(print='printed', led='LED')                                           # the simulation calls the printed part "print"


def wilson(k, n, z=1.96):
    """range in percent for k of n. The same formula as in dev/simulation/mujoco/analyze.py"""
    p, d = k / n, 1 + z * z / n
    m, r = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return max(0.0, 100 * (m - r)), min(100.0, 100 * (m + r))


def part_share(c, h, b):
    """{part: (moved, in the container)}"""
    return {r['part']: (int(r['good']), int(r.get('of') or r['good'] + r['not_moved'])) for r in get(c, h, b, 'by_part.csv')}


def part_rows(c):
    """({hand: {part: (moved, of)}}, [(part, mean percent of the hands with two fingers)], hardest first)"""
    b = bins_of(c)[0]
    P = {h: part_share(c, h, b) for h in c.hands()}
    mean = {p: np.mean([100 * P[h][p][0] / P[h][p][1] for h in two(c)]) for p in next(iter(P.values()))}
    return P, sorted(mean.items(), key=lambda q: q[1])


def part_charts(c):
    P, rows = part_rows(c)
    b, H = bins_of(c)[0], c.hands()
    title = ', '.join(f'{HAND[h]} moves {moved(c, h, b)[0]["pct"]:.0f}%' for h in H) + ' of the parts'
    v = [(PART.get(p, p), {(b, h): 100 * P[h][p][0] / P[h][p][1] for h in H}, {(b, h): wilson(*P[h][p]) for h in H}) for p, _ in rows]
    draw = lambda T: grid_bars(T, title, 'Share of each kind, hardest first. A full bar is 100%. Thin line: 95% range.', [(b, '')], v, H, 100, left=66, track=True)
    return [Chart(f'picking_{b}', f'{name(b)}. {title}. ' + '; '.join(f'{p}: ' + ', '.join(f'{HAND[h]} {q[b, h]:.0f} percent' for h in H) for p, q, _ in v) + '.', draw)]


def part_meaning(c):
    P, rows = part_rows(c)
    b, H = bins_of(c)[0], two(c)
    p = [moved(c, h, b)[0]['pct'] for h in H]
    both = ' and '.join(HAND[h] for h in H)
    t = f'With {both} nearly all parts come out of this container.' if min(p) >= 95 else 'This container does not work with these hands: most parts stay in it.' if max(p) < 50 else f'With {both} many parts come out of this container, but not all of them.' if min(p) >= 50 else f'This container works much better with one of the two hands {both}.'
    t += f' The hardest parts are {listed([f"{PART.get(p, p)} ({v:.0f} %)" for p, v in rows[:3]])}, the easiest is {PART.get(rows[-1][0], rows[-1][0])} ({rows[-1][1]:.0f} %), the mean of these two hands.'
    q = sorted(((100 * g / n, k) for k, (g, n) in P.get('iris', {}).items()), reverse=True)
    return t + (f' OLGA Iris moved {listed([f"{PART.get(k, k)} ({v:.0f} %)" for v, k in q[:2]])} most often.' if q and q[1][0] >= 10 else ' OLGA Iris moved next to nothing.' if q else '')


def part_table(c):
    P, rows = part_rows(c)
    D = {q['name']: (' x '.join(f'{x:g}' for x in q['size']), f'{q["mass_g"]:g}', q['material']) for q in load(M + 'config/parts.json')['parts']}
    cell = lambda q: f'{q[0]} of {q[1]} ({wilson(*q)[0]:.0f} to {wilson(*q)[1]:.0f} %)'
    return [('All numbers of the chart, with the 95 % range', ['Part', 'Size, mm', 'Mass, g', 'Material', *(HAND[h] for h in P)], [(PART.get(p, p), *D.get(p, ('', '', '')), *(cell(P[h][p]) for h in P)) for p, _ in rows])]


# ================================================================ 3 why parts stay
WHY = {
    'the bin wall': 'The wall is in the way',
    'a wall on one side, a part on the other. One of them gone would be enough': 'A wall on one side, a part on the other',
    'other parts': 'Other parts are in the way',
    'a wall and other parts, both must go': 'A wall and also other parts',
    'nothing at the part itself: no way in, no free place, or given up': 'A grip fits, but no way in, or given up',
    'came along with another part': 'Moved, but together with another part',
    'not in the target bin at the end': 'Fell beside the target',
}


def reasons(c):
    """{reason: {(container, hand): parts}} for all parts that were not moved by their own grip"""
    out = collections.defaultdict(collections.Counter)
    for b, h in pairs(c):
        for r in get(c, h, b, 'left_over.csv'):
            out[r['in_the_way']][b, h] += 1
        for r in get(c, h, b, 'failures.csv'):
            if r['what'] != 'pick failed' and r['cause'] in list(WHY)[-2:]:
                out[r['cause']][b, h] += 1
    return dict(sorted(out.items(), key=lambda q: -sum(q[1].values())))


IN_SHORT = {'the bin wall': 'The wall is in the way', 'other parts': 'Other parts are in the way', 'a wall and other parts, both must go': 'Both a wall and other parts',
            'a wall on one side, a part on the other. One of them gone would be enough': 'Both a wall and other parts'}


def reasons_in_short(c):
    """the same in four groups, for the charts. The table keeps them all"""
    out = {n: collections.Counter() for n in dict.fromkeys(IN_SHORT.values())}
    for k, v in reasons(c).items():
        out.setdefault(IN_SHORT.get(k, 'Something else'), collections.Counter()).update(v)
    return out


def left_charts(c):
    Q, G = reasons(c), reasons_in_short(c)
    of = {p: sum(v[p] for v in Q.values()) or 1 for p in pairs(c)}
    rows = [(k, {p: 100 * v[p] / of[p] for p in of}) for k, v in G.items()]
    n = sum(sum(v.values()) for v in Q.values())
    k = next(iter(Q), '')
    share = lambda H, word: 100 * sum(x for k, v in Q.items() if word in k for (b, h), x in v.items() if h in H) / max(sum(x for v in Q.values() for (b, h), x in v.items() if h in H), 1)
    title = f'{WHY.get(k, k)}: {100 * sum(Q[k].values()) / n:.0f}% of the parts that stay' if n else 'No part stayed behind'
    if n and len(two(c)) < len(c.hands()):
        title = f'Two fingers: a wall is in the way of {share(two(c), "wall"):.0f}% of the parts that stay. Three fingers: other parts, {share(["iris"], "part"):.0f}%'
    if not n:
        return []
    top = max(max(v.values()) for _, v in rows)
    draw = lambda T: grid_bars(T, title, 'Percent of the parts that this hand left in the container.', [(b, SHORT[b]) for b in bins_of(c)], rows, c.hands(), top)
    return [Chart('picking_left_over', f'{title}. ' + '; '.join(f'{WHY.get(k, k)}: {sum(v.values())} parts' for k, v in Q.items()) + '.', draw)]


def left_meaning(c):
    Q = reasons(c)
    n = sum(sum(v.values()) for v in Q.values())
    if not n:
        return 'No part stayed behind in any run.'
    of = lambda H, *words: sum(x for k, v in Q.items() if all(w in k for w in words) for (b, h), x in v.items() if h in H)
    T, wall = two(c), 0
    wall = of(T, 'wall')
    stop = sum(r['cause'].startswith('arm stopped') for b, h in pairs(c) for r in get(c, h, b, 'failures.csv') if r['what'] == 'part not moved')
    m = of(T)
    t = f'With {" and ".join(HAND[h] for h in T)} a wall of the container is part of the problem in {100 * wall / m:.0f} % of the cases. ' + ('So a wider container, or parts that do not lie at the wall, help more than another grip.' if wall > m / 2 else 'So the parts block each other more than the walls do. Fewer parts at a time help.')
    if 'iris' in c.hands() and len(T) < len(c.hands()):
        t += f' With OLGA Iris other parts are in the way in {100 * of(["iris"], "part") / of(["iris"]):.0f} % of the cases, often a wall as well. Its three fingers close from three sides.'
    return t + (f' {stop} of these parts stayed because the arm had hit something and the run ended there.' if stop else ' No run ended because the arm hit something.')


def left_table(c):
    P = pairs(c)
    return [('All numbers of the chart, in parts', ['Reason', *(f'{SHORT[b]}, {h.title()}' for b, h in P)], [(WHY.get(k, k), *(v[p] for p in P)) for k, v in reasons(c).items()] + [('All parts in the container', *(get(c, h, b, 'summary.json')['parts'] for b, h in P))])]


# ================================================================ 4 grips that worked and failed
def tries(c, h, b):
    return get(c, h, b, 'summary.json')['pick_attempts']


def causes(c):
    q = collections.defaultdict(collections.Counter)
    for b, h in pairs(c):
        for k, n in get(c, h, b, 'summary.json')['failed_picks'].items():
            q[k][h] += n
    return dict(sorted(q.items(), key=lambda q: -sum(q[1].values())))


def grip_charts(c):
    n, bad = total(c, lambda c, h, b: tries(c, h, b)['of']), total(c, lambda c, h, b: tries(c, h, b)['of'] - tries(c, h, b)['good'])
    title = f'{bad} of {n} grips failed' if bad else f'All {n} grips worked'
    T2, T3 = two(c), [h for h in c.hands() if h not in two(c)]
    if T3 and bad:                                                     # two flat fingers and three round ones are two different stories
        q = {k: (sum(tries(c, h, b)['of'] - tries(c, h, b)['good'] for b, h in pairs(c) if h in H), sum(tries(c, h, b)['of'] for b, h in pairs(c) if h in H)) for k, H in (('two', T2), ('three', T3))}
        title = f'With two flat fingers {q["two"][0]} of {q["two"][1]} grips failed, with three round ones {q["three"][0]} of {q["three"][1]}'

    def draw(T):
        P = pairs(c)
        tall = sum(26 if h == c.hands()[0] else 0 for _, h in P) + 26 * len(P)
        fig, ax = T.card(title, f'Color: the part landed in the second container. {"Dark" if T.mode == "light" else "White"} end: failed.', plot=tall, right=142, top=8)
        ax.set_xlim(0, 100)
        ax.set_ylim(tall, 0)
        ax.axis('off')
        per, y = 100 / (T.W - T.PAD - 142), 0
        for b, h in P:
            if h == c.hands()[0]:
                y += 26
                ax.annotate(name(b), (0, y - 7), va='baseline', fontsize=T.TEXT, color=T.ink, annotation_clip=False)
            q = tries(c, h, b)
            if q['of']:
                f = 100 * (q['of'] - q['good']) / q['of']
                f = max(f, 4 * per) if f else 0                        # a single failed grip must stay visible
                T._bar(ax, 0, 100 - f - (2 * per if f else 0), y + 10, 16, per, T.hand[h])
                if f:
                    T._bar(ax, 100 - f, 100, y + 10, 16, per, T.ink)
            ax.annotate(HAND[h].replace('OLGA ', '') + (f' {q["good"]:.0f} of {q["of"]:.0f}' if q['of'] else ' no grip'), (100 if q['of'] else 0, y + 10), xytext=(7, 0), textcoords='offset points', va='center', fontsize=T.SMALL, color=T.ink, annotation_clip=False)
            y += 26
        return fig
    out = [Chart('picking_grips', f'{title}. ' + '; '.join(f'{name(b)}, {HAND[h]}: {tries(c, h, b)["good"]} of {tries(c, h, b)["of"]} worked' for b, h in pairs(c)) + '.', draw)]
    q = causes(c)
    if q:
        k = next(iter(q))
        t = f'Most frequent fault: {k}'
        rows = lambda T: [(a[0].upper() + a[1:] if i == 0 else '', v[h], T.hand[h], f'{HAND[h]} {v[h]}') for a, v in q.items() for i, h in enumerate([h for h in c.hands() if v[h]])]
        out.append(Chart('picking_failed_grips', f'{t}. ' + '; '.join(f'{a}: {sum(v.values())}' for a, v in q.items()) + '.', lambda T: T.bar_rows(t, 'Number of failed grips, all containers together.', rows(T))))
    return out


def grip_meaning(c):
    H = c.hands()
    n = {h: (sum(tries(c, h, b)['good'] for b in bins_of(c)), sum(tries(c, h, b)['of'] for b in bins_of(c))) for h in H}
    q = causes(c)
    good = [h for h in H if 100 * n[h][0] >= 95 * n[h][1]]
    say = lambda H: listed([f'{HAND[h]} {n[h][0]} of {n[h][1]} grips' for h in H])
    t = (f'When the hand can close on a part, it nearly always holds it: {say(good)}.' if good else '') + (f' {"Less sure is" if good else "The grip itself fails too often:"} {say([h for h in H if h not in good])}.' if len(good) < len(H) else '')
    slip = max(((get(c, h, b, 'summary.json').get('slip_mm') or {}).get('max', 0), h, b) for b, h in pairs(c))
    hit = sum(sum(v.values()) for k, v in q.items() if k.startswith('arm stopped'))
    return t + (f' In {hit} failed grips the arm hit something and stopped. Look at these runs before you let a real robot do it.' if hit else '') + f' A grip that worked is not always clean: the worst one let the part slide {slip[0]:.0f} mm in the hand ({HAND[slip[1]]}, {low(name(slip[2]))}).'


def grip_table(c):
    rows = []
    for b, h in pairs(c):
        s = get(c, h, b, 'summary.json')
        z, a = s.get('slip_mm') or {}, tries(c, h, b)
        rows.append((name(b), HAND[h], a['good'], a['of'] - a['good'], f'{a["ci95"][0]:.0f} to {a["ci95"][1]:.0f} %' if a['of'] else '', *(f'{z[k]:g} mm' if k in z else '' for k in ('median', 'p95', 'max')), ', '.join(f'{k}: {n}' for k, n in s['failed_picks'].items())))
    return [('All numbers of the charts', ['Container', 'Hand', 'Worked', 'Failed', 'Worked, 95 % range', 'Slide in the hand, middle', '95 of 100 below', 'Most', 'Faults'], rows)]


# ================================================================ 5 time
def cycles(c):
    return {(b, h): get(c, h, b, 'summary.json')['cycle_s'] for b, h in pairs(c)}


def time_charts(c):
    Q = cycles(c)
    ok = [q for q in Q.values() if q]
    if not ok:
        return []
    a, z = min(q['median'] for q in ok), max(q['median'] for q in ok)
    title = f'One pick takes {a:.1f} to {z:.1f} s' if f'{a:.1f}' != f'{z:.1f}' else f'One pick takes {a:.1f} s'
    top = math.ceil(max(q['max'] for q in ok) / 2) * 2
    rows = [dict(name=name(b) if h == c.hands()[0] else '', right=f'{HAND[h]} {q["median"]:.1f}\u00a0s' if q else f'{HAND[h]} none', h=h, mid=q and q['median'], span=q and (q['p10'], q['p90']), runs=[q['max']] if q else []) for (b, h), q in Q.items()]
    draw = lambda T: lanes(T, title, 'From plan to release. Big dot: middle value. Line: 8 of 10 picks. Gray dot: slowest pick.', [{**r, 'color': T.hand[r['h']]} for r in rows], 0, top, list(range(0, top + 1, 2)), '{:g} s')
    return [Chart('picking_time', f'{title}, middle value. ' + '; '.join(f'{name(b)}, {HAND[h]}: {q["median"]:.1f} s' for (b, h), q in Q.items() if q) + '.', draw)]


def time_meaning(c):
    S = {(b, h): get(c, h, b, 'summary.json') for b, h in pairs(c)}
    v = [s['parts_per_minute'] for s in S.values() if s.get('parts_per_minute') is not None]
    if not v:
        return 'No part was moved, so there is no time.'
    b = bins_of(c)[0]
    return f'In the {say_bin(b)} the robot moves ' + listed([f'{S[b, h]["parts_per_minute"]:g} parts per minute with {HAND[h]}' if h == c.hands()[0] else f'{S[b, h]["parts_per_minute"]:g} with {HAND[h]}' for h in c.hands()]) + '. Pushing and failed tries are counted, the time for the camera is not.'


def time_table(c):
    rows = []
    for (b, h), q in cycles(c).items():
        s = get(c, h, b, 'summary.json')
        if q:
            w = s['seconds_per_run_by_state']
            rows.append((name(b), HAND[h], *(f'{q[k]:g} s' for k in ('p10', 'median', 'p90', 'max')), s['parts_per_minute'], *(f'{w[k]:.0f} s' for k in ('approach', 'close', 'carry', 'release', 'push', 'other'))))
    return [('All numbers of the chart, and where the time of one run goes', ['Container', 'Hand', '1 of 10 is faster', 'Middle', '9 of 10 are faster', 'Slowest', 'Parts per minute', 'Run: down', 'close', 'carry', 'open', 'push', 'other'], rows)]


# ================================================================ 6 load on the flange
def bends(c, h, b):
    return [r['peak_bend_Nm'] for r in get(c, h, b, 'picks.csv') if r['peak_bend_Nm'] not in ('', None)]


def steady(c, h):
    """(hand alone, with the heaviest part, limit) held level, N m"""
    q = [s['load_on_robot'] for b in bins_of(c) if (s := get(c, h, b, 'summary.json')).get('load_on_robot')]
    return q[0]['gripper_alone_level_Nm'], max(x['heaviest_level_Nm'] for x in q), q[0]['rated_bending_Nm'], min(x['part_mass_g_that_reaches_rated_bending_when_level'] for x in q)


def flange_charts(c):
    H = c.hands()
    S = {h: steady(c, h) for h in H}
    lim = S[H[0]][2]
    over = [h for h in H if S[h][1] > lim]
    t1 = f'{listed([HAND[h] for h in over])} with the heaviest part: over the limit' if over else 'Held still, every hand stays inside the limit' if len(H) > 1 else 'Held still, the hand stays inside the limit'
    rows = lambda T: [(n if i == 0 else '', S[h][k], T.hand[h], f'{HAND[h]} {S[h][k]:.2f}') for k, n in ((0, 'Hand alone'), (1, 'With the heaviest part')) for i, h in enumerate(H)]
    out = [Chart('picking_flange_still', f'{t1}. Limit {lim} N m. ' + '; '.join(f'{HAND[h]} alone {S[h][0]:.2f} N m, with the heaviest part {S[h][1]:.2f} N m' for h in H) + '.',
                 lambda T: T.bar_rows(t1, 'Bending moment at the robot flange in N m, hand held level, nothing moves.', rows(T), limit=lim, limit_name=f'limit of the CR3 {lim} N m'))]
    B = {(b, h): bends(c, h, b) for b, h in pairs(c)}
    n, m = sum(len(v) for v in B.values()), sum(x > lim for v in B.values() for x in v)
    t2 = f'{m} of {n} picks go over the limit for a moment' if m else f'All {n} picks stay under the limit'
    big, top = max([max(v) for v in B.values() if v], default=lim), 10
    top = top if big > top else max(math.ceil(big), 3)
    lane = [dict(name=name(b) if h == H[0] else '', right=f'{HAND[h]} {max(v):.1f} N\u00a0m'.replace(' N', '\u00a0N') if v else f'{HAND[h]} none', h=h, mid=max(v) if v else None, span=(np.percentile(v, 5), np.percentile(v, 95)) if v else None, runs=[x for x in v if x > lim]) for (b, h), v in B.items()]
    sub = 'Highest bending in each pick. Big dot: the worst. Line: 9 of 10. Gray: over the limit.' + (f' Edge: over {top} N m.' if big > top else '')
    out.append(Chart('picking_flange_knocks', f'{t2}. The worst pick has {big:.1f} N m. ' + '; '.join(f'{name(b)}, {HAND[h]}: {sum(x > lim for x in v)} of {len(v)} over, highest {max(v):.1f} N m' for (b, h), v in B.items() if v) + '.',
                     lambda T: lanes(T, t2, sub, [{**r, 'color': T.hand[r['h']]} for r in lane], 0, top, list(range(0, top + 1, 2 if top > 5 else 1)), limit=lim, limit_name=f'limit {lim} N m, for a steady load', axis_name='N m')))
    return out


def flange_meaning(c):
    H = c.hands()
    S = {h: steady(c, h) for h in H}
    lim = S[H[0]][2]
    t = ['Held level, ' + listed([f'{HAND[h]} may carry about {int(S[h][3] // 50 * 50)} g' if h == H[0] else f'{HAND[h]} {int(S[h][3] // 50 * 50)} g' for h in H]) + f'. With more than that the robot flange is over its limit of {lim} N m.']
    sec = max((s['load_on_robot']['peak_bending_Nm']['longest_time_over_s'] for b, h in pairs(c) if (s := get(c, h, b, 'summary.json')).get('load_on_robot')), default=0)
    hit = [r['peak_bend_Nm'] for b, h in pairs(c) for r in get(c, h, b, 'picks.csv') if str(r['cause']).startswith('arm stopped') and r['peak_bend_Nm'] not in ('', None)]
    return ' '.join(t) + (f' In the good picks the load is over the limit for {sec:g} s at most. The limit is made for a steady load, and nobody told us if the robot takes such knocks.' if sec else '') + (f' In {len(hit)} grips the arm hit something and stopped. The highest load there was {max(hit):.0f} N m.' if hit else '')


def flange_table(c):
    rows = []
    for b, h in pairs(c):
        v, s = bends(c, h, b), get(c, h, b, 'summary.json').get('load_on_robot')
        if v and s:
            rows.append((name(b), HAND[h], f'{np.median(v):.2f}', f'{np.percentile(v, 95):.2f}', f'{max(v):.2f}', f'{sum(x > s["rated_bending_Nm"] for x in v)} of {len(v)}', f'{s["peak_bending_Nm"]["longest_time_over_s"]:g} s', f'{s["heaviest_level_Nm"]:.2f}', f'{s["peak_twist_Nm"]["max"]:.2f} of {s["rated_twist_Nm"]}'))
    return [('All numbers of the charts, bending in N m', ['Container', 'Hand', 'Middle pick', '95 of 100 below', 'Worst pick', 'Picks over the limit', 'Longest time over it, good picks', 'Heaviest part, held level', 'Highest twist, limit'], rows)]


# ================================================================ 7 tray
def tray_charts(c):
    H = c.hands()
    P = {h: part_share(c, h, 'tray') for h in H}
    rows = sorted(((p, {('tray', h): 100 * P[h][p][0] / P[h][p][1] for h in H}) for p in P[H[0]]), key=lambda q: sum(q[1].values()))
    title = ', '.join(f'{HAND[h]} moves {moved(c, h, "tray")[0]["pct"]:.0f}%' for h in H) + ' of the small parts'
    return [Chart('picking_tray', f'{title}. ' + '; '.join(f'{p}: ' + ', '.join(f'{HAND[h]} {v["tray", h]:.0f} percent' for h in H) for p, v in rows) + '.', lambda T: grid_bars(T, title, 'Share of each kind that was moved, hardest first. A full bar is 100%.', [('tray', '')], rows, H, 100, left=90, track=True))]


def tray_meaning(c):
    a = [q['mass_g'] for q in load(M + 'config/tray.json')['parts']]
    L = [f'The parts weigh {min(a):g} to {max(a):g} g and lie apart from each other.']
    for h in c.hands():
        s = get(c, h, 'tray', 'summary.json')
        P = sorted(((100 * g / n, p) for p, (g, n) in part_share(c, h, 'tray').items() if g < n))
        m = s['parts_moved']['pct']
        L.append(f'{HAND[h]} moved {m:.0f} % of them' + (' and left no kind of part behind.' if not P else ', and the worst were ' + listed([f'{p} ({v:.0f} %)' for v, p in P[:3]]) + '.'))
    if 'iris' in c.hands():
        s = get(c, 'iris', 'tray', 'summary.json')
        bad = collections.Counter(r['part'] for r in get(c, 'iris', 'tray', 'picks.csv') if r['result'] != 'ok')
        L.append(f'OLGA Iris found no free grip for {s["parts_not_moved"].get("no free grip", 0)} of {s["parts"]} parts. The parts lie about 45 mm apart, and three fingers often need more room than that.'
                 + (f' The grips that failed were all on the {" and the ".join(PART.get(k, k) for k, _ in bad.most_common())}.' if 0 < len(bad) < 4 else '') + ' For such trays take two flat fingers.')
    return ' '.join(L) + ' The robot must know the place of the parts exactly, for example from a tray with fixed places.'


def tray_table(c):
    H = c.hands()
    P = {h: part_share(c, h, 'tray') for h in H}
    return [('All numbers of the chart', ['Part', *(HAND[h] for h in H)], [(p, *(f'{P[h][p][0]} of {P[h][p][1]}' for h in H)) for p in P[H[0]]])]


# ================================================================ 8 the short trial: a hand that leans, and longer fingers
T_ = R + 'trial_leaning/'


def line(c, h, b, finger=62, lean='on'):
    return next((q for q in c.get(h)['lines'] if (q['hand'], q['container'], q['finger_mm'], q['lean']) == (h, b, finger, lean)), None)


def per_run(c, h, b, finger=62, lean='on'):
    return {q['seed']: q['own_grip'] for q in c.get(h, 1) if (q['hand'], q['container'], q['finger_mm'], q['lean']) == (h, b, finger, lean)}


def gain(c, h, b, new, old):
    """(mean, 95 % range) of the parts per run, new minus old, seed by seed. new, old = (finger, lean)"""
    a, z = per_run(c, h, b, *old), per_run(c, h, b, *new)
    d = [z[s] - a[s] for s in a if s in z]
    return np.mean(d), resampled(d), len(d)


def verdict(q):
    return 'more' if q[1][0] > 0 else 'fewer' if q[1][1] < 0 else ''


def lean_charts(c):
    H = c.hands()
    v = [(name(b), {('off', h): line(c, h, b, 62, 'off')['pct'] for h in H} | {('on', h): line(c, h, b)['pct'] for h in H}) for b in TRY]
    title = 'A hand that leans takes more parts out'
    return [Chart('picking_lean', f'{title}. ' + '; '.join(f'{n}: ' + ', '.join(f'{HAND[h]} {q["off", h]:.0f} percent straight, {q["on", h]:.0f} percent leaning' for h in H) for n, q in v) + '.',
                  lambda T: grid_bars(T, title, 'Share of the parts that were moved, 16 runs each. Fingers of 62 mm.', [('off', 'straight only'), ('on', 'may lean')], v, H, 100))]


def lean_meaning(c):
    H = c.hands()
    big = max(((b, h) for b in TRY for h in H), key=lambda q: line(c, q[1], q[0])['pct'] - line(c, q[1], q[0], 62, 'off')['pct'])
    a, z = (line(c, big[1], big[0], 62, x) for x in ('off', 'on'))
    none = [f'{HAND[h]}, {low(name(b))}' for b in TRY for h in H if not verdict(gain(c, h, b, (62, 'on'), (62, 'off')))]
    return (f'Leaning the hand helps most where the walls are in the way: {HAND[big[1]]}, {low(name(big[0]))}, went from {a["pct"]:.0f} to {z["pct"]:.0f} % of the parts. '
            f'In the low bin both hands moved {" and ".join(f"""{line(c, h, "shallow")["pct"]:.0f} %""" for h in H)}. '
            + (f'No clear change: {listed(none)}. ' if none else '') + f'OLGA Rail stays weak in the deep bin with {line(c, "rail", "deep")["pct"]:.0f} %. The trial is small, and no camera was in the way.')


def lean_table(c):
    rows = []
    for b in TRY:
        for h in c.hands():
            for x in ('off', 'on'):
                q = line(c, h, b, 62, x)
                rows.append((name(b), HAND[h], 'may lean' if x == 'on' else 'straight', f'{q["moved"]} of {q["of"]}', f'{q["pct"]:.0f} %', *(f'{q[k]["moved"]} of {q[k]["of"]}' for k in ('tuned_seeds', 'later_seeds')), f'{q["emptied"]} of {q["runs"]}', f'{q["median_pick_s"]:.1f} s', f'{q["grips_that_leaned"]} of {q["of_grips"]}'))
    diff = [(name(b), HAND[h], signed(g[0], 1), f'{signed(g[1][0], 1)} to {signed(g[1][1], 1)}') for b in TRY for h in c.hands() for g in [gain(c, h, b, (62, 'on'), (62, 'off'))]]
    return [('All numbers of the chart. The program was tuned on seeds 400 to 407', ['Container', 'Hand', 'Hand comes', 'Parts moved', 'Share', 'Seeds 400 to 407', 'Seeds 408 to 415', 'Empty at the end', 'Middle time of a pick', 'Grips that leaned'], rows),
            ('Parts per run, leaning minus straight, pile by pile', ['Container', 'Hand', 'Parts per run', '95 % range'], diff)]


FAR = ('deep', 'box400')                                               # containers of the trial with 80 mm fingers


def long_charts(c):
    Q = {(b, h): gain(c, h, b, (80, 'on'), (62, 'on')) for b in FAR for h in c.hands()}
    w = [verdict(q) for q in Q.values()]
    title = 'Fingers of 80 mm move more parts' if all(x == 'more' for x in w) else 'Fingers of 80 mm make no clear difference' if not any(w) else 'Fingers of 80 mm help only in some cases' if 'fewer' not in w else 'Fingers of 80 mm help or harm, it depends'
    D = {k: [per_run(c, k[1], k[0], 80)[s] - v for s, v in per_run(c, k[1], k[0]).items()] for k in Q}
    top = max(2, math.ceil(max(abs(x) for d in D.values() for x in d)))
    step = max(1, round(top / 4))
    top = math.ceil(top / step) * step
    rows = [dict(name=name(b) if h == c.hands()[0] else '', right=f'{HAND[h]} {signed(q[0], 1)}', h=h, mid=q[0], span=q[1], runs=D[b, h]) for (b, h), q in Q.items()]
    draw = lambda T: lanes(T, title, 'Parts per run, 80 minus 62 mm, same piles. Big dot: mean. Line: 95% range. Gray: single runs.', [{**r, 'color': T.hand[r['h']]} for r in rows], -top, top, list(range(-top, top + 1, step)), '{:+g}', limit=0, limit_name='0 = the same')
    return [Chart('picking_long_fingers', f'{title}. ' + '; '.join(f'{name(b)}, {HAND[h]}: {signed(q[0], 1)} parts per run' for (b, h), q in Q.items()) + '.', draw)]


def long_meaning(c):
    t = []
    for b in FAR:
        for h in c.hands():
            q = gain(c, h, b, (80, 'on'), (62, 'on'))
            t.append(f'{HAND[h]}, {low(name(b))}: ' + (f'{abs(q[0]):.1f} parts {verdict(q)} per run' if verdict(q) else 'no clear difference'))
    return 'What the longer fingers change: ' + '; '.join(t) + '. The longer finger bends more, see [fingers](docs/results/fingers.md).'


def long_table(c):
    rows = []
    for b in FAR:
        for h in c.hands():
            m, ci, _ = gain(c, h, b, (80, 'on'), (62, 'on'))
            rows.append((name(b), HAND[h], *(f'{line(c, h, b, f)["moved"]} of {line(c, h, b, f)["of"]}, {line(c, h, b, f)["pct"]:.0f} %' for f in (62, 80)), signed(m, 1), f'{signed(ci[0], 1)} to {signed(ci[1], 1)}'))
    return [('All numbers of the chart', ['Container', 'Hand', 'Moved with 62 mm', 'Moved with 80 mm', 'Parts per run, difference', '95 % range'], rows)]


CAMERA = (lambda q: f'In {q["touched"]} of {q["leaned_grips"]} leaned grips a camera at its place would have touched the bin.')(load(T_ + 'summary.json')['camera_check'])


def trial(key, question, **k):
    return Campaign(key=key, question=question, data={h: [T_ + 'summary.json', T_ + 'runs.csv'] for h in TWO}, ready=lambda c, h: (TRIAL, 'Seeds 400 to 415. The program was tuned on 400 to 407 and compared on 408 to 415 after that.', load(T_ + 'summary.json')['date']),
                    settings=f'Seeds 400 to 415, the same piles for both sides of the comparison<br>{COMMON}', runs='16 for each line', program='The picking program that may lean the hand. It is a patch, [improved](dev/simulation/mujoco/improved/README.md), and not part of the main program',
                    command='Put in the patch as [improved](dev/simulation/mujoco/improved/README.md) says. Nobody has repeated the trial with it yet', more=[('the trial and its limits', T_ + 'README.md')], **k)


# ================================================================ 9 the simulated hand
span = lambda q: f'{q[0]:g} to {q[1]:g}'
three = lambda d: d['gripper'] == HAND['iris']                              # its springs are weaker, so nobody asks for more than the robot does
CHECKS = {                                                             # check: (words, what came out)
    'stroke': ('Opens over the whole range', lambda d: f'{span(d["stroke"]["stroke_mm"])} mm'),
    'opening': ('Opening for each motor angle, with play and springs', lambda d: f'{d["stroke"]["opening_error_mm"]:g} mm off at most'),
    'tip_height': ('Height of the fingertips', lambda d: f'{d["stroke"]["tip_height_error_mm"]:g} mm off at most'),
    'loop': ('Pivots stay together', lambda d: f'gap of {d["stroke"]["loop_gap_mm"]:g} mm'),
    'tilt': ('Pads stay parallel', lambda d: f'{d["stroke"]["pad_tilt_deg"]:g}°'),
    'motion_json': ('Same movement as motion.json', lambda d: f'{d["stroke"].get("motion_json_opening_error_mm", 0):g} mm off'),
    'one_turn': ('Less than one turn of the motor', lambda d: f'{d["stroke"]["motor_turn_deg"]:g}°'),
    'force': ('Force that the controller reaches', lambda d: f'{span(d["force"]["controller_error_N"])} N off'),
    'force_per_torque': ('Force for a given motor torque', lambda d: f'{d["force"]["per_torque_error_pct"]:g} % off'),
    'found_part': ('Feels every part', lambda d: ''),
    'holds_without_power': ('Holds 0.7 kg without power while it is shaken', lambda d: f'part moves {max(q["part_moved_mm_robot" if three(d) else "part_moved_mm"] for q in d["motor_off"]):g} mm at most at {"0.25 g, as the robot does" if three(d) else "0.5 g"}'),
    'flange': ('Load on the robot with 0.7 kg, held level', lambda d: f'{d["flange"]["with_700_g"]["bending_Nm"]:g} of {d["flange"]["with_700_g"]["allowed_Nm"]:g} N m'),
    'shapes': ('Contact shapes follow the CAD', lambda d: f'{max(g[k]["extra_max_mm"] for g in d["contact_shapes"].values() for k in ("near_tip", "rest") if k in g):g} mm too big at most'),
}


def hand_checks(c):
    """[(title, data)] for each hand and finger length"""
    return [(HAND[h] + (', 80 mm fingers' if '_80/' in f else ''), c.get(h, i)) for h in c.hands() for i, f in enumerate(c.data[h])]


def check_answer(c):
    return listed([f'{t} {sum(d["pass"].values())} of {len(d["pass"])} checks' for t, d in hand_checks(c)])


def check_meaning(c):
    bad = [(t, [CHECKS.get(k, (k, 0))[0] + (f' ({CHECKS[k][1](d)})' if k in CHECKS else '') for k, v in d['pass'].items() if not v]) for t, d in hand_checks(c)]
    n = sum(len(q) for _, q in bad)
    if not n:
        return 'The simulated hands move and press like the calculated ones. All checks passed.'
    return f'{n} check{"s" if n > 1 else ""} failed. Read {"them" if n > 1 else "it"} before you use the numbers above:\n\n' + '\n'.join(f'- **{t}:** {"; ".join(q)}.' for t, q in bad if q)


def check_table(c):
    Q = hand_checks(c)
    keys = list(dict.fromkeys(k for _, d in Q for k in d['pass']))
    cell = lambda d, k: '' if k not in d['pass'] else ('passed' if d['pass'][k] else '**FAILED**') + (f', {CHECKS[k][1](d)}' if k in CHECKS and CHECKS[k][1](d) else '')
    return [('All checks', ['Check', *(t for t, _ in Q)], [(CHECKS.get(k, (k, 0))[0], *(cell(d, k) for _, d in Q)) for k in keys])]


def checks_of(h):
    return [f'{R}{h}/checks.json'] + [f for f in (f'{R}{h}_80/checks.json',) if os.path.exists(path(f))]


# ================================================================ the records
CAMPAIGNS = [
    record('bins', 'How many parts do the hands take out of a bin?', ('runs.csv',), f'12 mixed parts in two bins: {"; ".join(low(name(b)) for b in BINS)}', charts=bins_charts, meaning=bins_meaning, tables=bins_table,
           answer=lambda c: ', '.join(f'{HAND[h]} {listed([f"""{moved(c, h, b)[0]["pct"]:.0f} % ({SAID[b]})""" for b in BINS])}' for h in c.hands()),
           trust=NO_CAMERA + 'The range in the chart shows only the luck of the seeds. It does not know errors of the model. The robot program was first made with the hand of the first design, and that can favor that hand.',
           pictures=[(f'{R}{h}/media/grip.jpg', f'{HAND[h]} closes on a part, simulated') for h in HANDS]),
    trial('lean_trial', 'Does it help when the hand may lean?', loaded='The same piles twice: once the hand only comes straight from above, once it may lean by up to 35° when no straight grip is left', charts=lean_charts, meaning=lean_meaning, tables=lean_table,
          answer=lambda c: 'yes in most containers: ' + ', '.join(f'{HAND[h]} {line(c, h, "deep", 62, "off")["pct"]:.0f} to {line(c, h, "deep")["pct"]:.0f} % in the deep bin' for h in c.hands()),
          trust='A first look, not a result to build on. The program was tuned on half of these piles, and two faults were found on the other half. There is no camera and only a short piece of cable in the model. ' + CAMERA),
    *(record(f'bin_{b}', f'Which parts come out of the {SAID[b]}?', ('by_part.csv',), f'{12 * size(b)[1]} mixed parts, thrown into the container. {name(b)}', bins=(b,), first=('summary.json', 'by_part.csv', 'inputs.json'), charts=part_charts, meaning=part_meaning, tables=part_table,
             answer=lambda c: ', '.join(f'{HAND[h]} {moved(c, h, bins_of(c)[0])[0]["pct"]:.0f} % of the parts' for h in c.hands()), trust='Good for comparing kinds of parts, weak for the exact share, see above. Each bar comes from few parts, so look at the thin line before you compare two of them.') for b in BINS),
    record('left_over', 'Why do parts stay behind?', settings=SAME, names=('failures.csv', 'left_over.csv'), bins=('shallow',), runs=f'{RUNS} for each hand, low bin only', loaded='Every part that was not moved by its own grip. For parts that were left we took away the walls, then the other parts, and asked the program again if a grip fits', charts=left_charts, meaning=left_meaning, tables=left_table,
           answer=lambda c: (lambda q: f'most often: {low(WHY.get(next(iter(q)), next(iter(q))))}' if q else 'no part stayed')(reasons(c)), trust='The reason is the opinion of our robot program. It looks only at the end of a run. A smarter program can find grips that ours does not see, and the short trial above shows that.',
           pictures=[(f'{R}link/media/left_over.jpg', 'OLGA Link, end of the run that left the most parts behind, simulated')]),
    record('grips', 'How many grips fail, and why?', settings=SAME, names=(), loaded='Every try to grip a part, good and bad', charts=grip_charts, meaning=grip_meaning, tables=grip_table,
           answer=lambda c: ', '.join(f'{HAND[h]} {sum(tries(c, h, b)["good"] for b in BINS)} of {sum(tries(c, h, b)["of"] for b in BINS)} grips worked' for h in c.hands()),
           trust='The friction of the pads comes from a table, not from our pads. Dust, oil or soft cardboard make real grips worse. The simulated pads are hard. Real rubber holds a wider strip of the part, and that helps.'),
    record('pick_time', 'How long does one pick take?', settings=SAME, names=(), loaded='Time from the plan to the release, only picks that worked', charts=time_charts, meaning=time_meaning, tables=time_table,
           answer=lambda c: (lambda q: f'{min(q):.1f} to {max(q):.1f} s for one pick, middle value' if q else 'no pick')([q['median'] for q in cycles(c).values() if q]), trust='The arm speed is our own rule, half of what the robot can do. The time for taking a picture, finding the parts and choosing the next grip is not in it.'),
    record('flange_load', 'Does the hand overload the robot flange?', settings=SAME, names=('picks.csv',), loaded='Bending moment at the robot flange: held still with the heaviest part, and the highest value in every pick', charts=flange_charts, meaning=flange_meaning, tables=flange_table,
           answer=lambda c: ', '.join(f'{HAND[h]} {steady(c, h)[1]:.2f} of {steady(c, h)[2]} N m with the heaviest part' for h in c.hands()),
           trust='The load that is held still is only mass and distance, so it is quite sure. The knocks are less sure: the simulated arm is stiffer than a real one, so real knocks can be lower.'),
    record('tray', 'How well do the hands pick small parts from a tray?', ('runs.csv', 'by_part.csv', 'picks.csv'), '12 small parts that lie apart from each other on a flat tray', bins=('tray',), hands=('rail', 'iris'), runs=f'{RUNS} for each hand, with 12 parts each', charts=tray_charts, meaning=tray_meaning,
           settings=f'Seeds {SEEDS}. Grip 10 or 15 N. The fingertips stay 0.8 mm above the tray. OLGA Link is not in this test, because its fingertips move down while they close', tables=tray_table,
           answer=lambda c: ', '.join(f'{HAND[h]} {moved(c, h, "tray")[0]["good"]} of {moved(c, h, "tray")[0]["of"]} parts moved' for h in c.hands()), trust='An easy test: the program knows the place of each part exactly, and nothing lies in the way. An error of 1 mm of a real robot matters much more for a part of 3 mm than for a large one.'),
    trial('long_fingers', 'Do longer fingers pick more?', loaded='Hard fingers of 80 mm against hard fingers of 62 mm, on the same piles. The hand may lean', charts=long_charts, meaning=long_meaning, tables=long_table,
          answer=lambda c: ', '.join(f'{HAND[h]} {signed(gain(c, h, b, (80, "on"), (62, "on"))[0], 1)} parts per run ({SHORT[b]})' for b in FAR for h in c.hands()), trust='A small sample. That the longer finger bends more is in the model as a simple rule.'),
    Campaign(key='hand_model_checks', question='Does the simulated hand behave like the calculated one?', data={h: checks_of(h) for h in HANDS}, loaded='Stroke, force, tilt and springs of the simulated hand, compared with the calculation in motion.json', settings='Each check has its own limit, written down in the program', program=f'[olga_checks.py]({M}olga_checks.py)',
             command=[f'python {M}olga_checks.py {h}' for h in HANDS], charts=lambda c: [], tables=check_table, meaning=check_meaning, answer=check_answer, more=MORE, trust='This compares two calculations of ours. It shows that both say the same, not that a real hand does it.'),
]


# ================================================================ 10 the older study of other fingers
def older_fingers(c):
    return [(h, f.split('fingers_')[1][:2], c.get(h, i)) for h in c.hands() for i, f in enumerate(c.data[h])]


def older_charts(c):
    Q = older_fingers(c)
    top = max(1, math.ceil(max(abs(x) for _, _, d in Q for x in d['ci95'])))
    title = 'Older finger shapes against the finger of that time'
    rows = [dict(name=f'Finger shape {v}' if h == c.hands()[0] else '', right=f'{HAND[h]} {signed(d["parts_per_run"], 1)}', h=h, mid=d['parts_per_run'], span=d['ci95']) for h, v, d in sorted(Q, key=lambda q: (q[1], q[0]))]
    draw = lambda T: lanes(T, title, 'Parts per run, more or fewer. Line: 95% range.', [{**r, 'color': T.hand[r['h']]} for r in rows], -top, top, list(range(-top, top + 1)), '{:+g}', limit=0, limit_name='0 = the same')
    return [Chart('picking_other_fingers', f'{title}: ' + '; '.join(f'{HAND[h]}, {v}: {signed(d["parts_per_run"], 1)} parts per run' for h, v, d in Q) + '.', draw)]


if os.path.exists(path(M + 'what_if.py')):
    CAMPAIGNS.append(Campaign(
        key='other_fingers', question='Would other finger shapes pick more?', data={h: [f'{R}{h}/what_if_fingers_v{v}_shallow.json' for v in (1, 2)] for h in TWO}, loaded='Two older shapes of the hard finger on the same seeds as the finger of that time', settings=f'Low bin. Seeds {OLD_SEEDS}. {STRAIGHT}', runs=lambda c: f'{older_fingers(c)[0][2]["runs"]} for each hand and finger',
        ready=lambda c, h: (EARLIER, f'Seeds {OLD_SEEDS}, made with the finger and the hands of 25 December.', '2026-12-25'), program=f'[what_if.py]({M}what_if.py)', command=[f'python {M}what_if.py --gripper {h} --fingers fingers_v2' for h in TWO], more=MORE,
        charts=older_charts, answer=lambda c: ', '.join(f'{HAND[h]} {signed(d["parts_per_run"], 1)} parts per run with {v}' for h, v, d in older_fingers(c)), trust='Same limits as for the other picking runs.',
        meaning=lambda c: (lambda q: f'{len(q)} of {len(older_fingers(c))} comparisons show more parts than chance alone can explain: ' + listed([f'{HAND[h]} with {v}' for h, v, _ in q]) + '.' if q else 'No older finger is clearly better.')([q for q in older_fingers(c) if q[2]['ci95'][0] > 0]),
        tables=lambda c: [('All numbers of the chart', ['Hand', 'Finger', 'Parts per run, difference', '95 % range'], [(HAND[h], v, f'{signed(d["parts_per_run"], 2)}', f'{signed(d["ci95"][0], 1)} to {signed(d["ci95"][1], 1)}') for h, v, d in older_fingers(c)])]))
