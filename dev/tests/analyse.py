"""Reads the filled sheets of one gripper, works out the results with their uncertainty, compares them with expected.json and draws the figures.

    python analyse.py data/rail             all sheets in the folder, results go to data/rail/results/. The same for data/link and data/iris
    python analyse.py data/rail T08 T11     only these tests
Needs numpy, scipy and matplotlib. Empty rows are left out, so it can be run while a test is still going on.

Uncertainty: "low" and "high" are the ends of the 95 % interval. A second full test would mostly land near it. It holds random scatter only, not a wrong scale:
check the scale and the indicator first (README.md).
Answers:  STOP             past the stop limit of expected.json
          as calculated    the whole interval lies inside value +/- accept
          better           further away than that, but on the good side
          differs          the whole interval lies outside: find out why, or correct the calculation
          not clear        the interval covers both. Measure more
          measured         there is no calculated value
T25 checks a simulation and has its own rule, without the interval: see protocols/8_standing_tubes.md
"""
import csv
import glob
import math
import os
import re
import sys
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                        # noqa: E402
import numpy as np                                                     # noqa: E402
from scipy import optimize, stats                                      # noqa: E402

from plan import EXPECTED, GRIPPERS, HOUSEHOLD, PARTS, PULLS, STAGES    # noqa: E402

LIMITS = EXPECTED['limits']

G0 = 9.80665
MADE_UP = 'made up'
BLUE, ORANGE, VIOLET, INK, SOFT, GRID = '#257de0', '#f47230', '#6a4ce2', '#191919', '#666666', '#e8e8e8'
plt.rcParams.update({'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'axes.edgecolor': '#b8b8b8', 'axes.titlelocation': 'left', 'axes.titlesize': 11,
                     'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'axes.axisbelow': True,
                     'lines.linewidth': 2, 'legend.frameon': False, 'legend.fontsize': 9, 'savefig.dpi': 130})


class SheetError(Exception):
    pass


# ---------------------------------------------------------------- reading
def read_sheet(path):
    """(meta, rows). Takes comma or semicolon files, decimal point or comma, as Excel writes them"""
    raw = open(path, encoding='utf-8-sig', errors='replace').read().splitlines()
    meta, body = {}, []
    for i, line in enumerate(raw, 1):
        q = line.strip().strip(',;"').strip()
        if q.startswith('#'):
            k, _, v = q[1:].partition('=')
            meta[k.strip().lower()] = v.strip(' ,;"').lower()
        elif q:
            body.append((i, line))
    for k in ('test', 'gripper', 'data'):
        if k not in meta:
            raise SheetError(f'{path}: the line "# {k}=..." on top is missing')
    if not body:
        raise SheetError(f'{path}: no table')
    sep = ';' if body[0][1].count(';') > body[0][1].count(',') else ','
    lines = list(csv.reader([q for _, q in body], delimiter=sep))
    head = [h.strip() for h in lines[0]]
    rows = []
    for (nr, _), cells in zip(body[1:], lines[1:]):
        if len(cells) > len(head) and any(c.strip() for c in cells[len(head):]):
            raise SheetError(f'{path}, line {nr}: {len(cells)} cells but {len(head)} columns. A decimal comma in a comma file? Use a point')
        rows.append(dict(zip(head, [c.strip() for c in cells]), _line=nr, _file=path))
    return meta, rows


def is_log(path):
    """a log of the motor signals for T03 that lies next to the sheets"""
    s = open(path, encoding='utf-8-sig', errors='replace').read()
    return '# test=' not in s and any(q in s for q in ('motor_A', 'current_A'))


def num(row, col):
    """number in a cell, None when empty"""
    if col not in row:
        raise SheetError(f"{row['_file']}: column {col} is missing")
    s = row[col]
    if s == '':
        return None
    try:
        return float(s.replace(',', '.'))
    except ValueError:
        raise SheetError(f"{row['_file']}, line {row['_line']}, column {col}: \"{s}\" is not a number") from None


def table(rows, *cols):
    """rows where all these columns are filled, as dicts of numbers plus the text columns"""
    out = []
    for r in rows:
        v = {c: num(r, c) for c in cols}
        if None not in v.values():
            out.append({**{k: x for k, x in r.items() if k not in v}, **v})
    return out


def cells(rows, *keys):
    """{key values: rows}, in order of the key"""
    out = {}
    for r in rows:
        k = tuple(r[q] for q in keys)
        out.setdefault(k if len(keys) > 1 else k[0], []).append(r)
    return dict(sorted(out.items(), key=lambda q: str(q[0]) if isinstance(q[0], str) else q[0]))


# ---------------------------------------------------------------- statistics
def mean(x):
    """(mean, low, high, n)"""
    x = np.asarray(x, float)
    n = len(x)
    if n < 2:
        return float(x[0]), math.nan, math.nan, n
    h = stats.t.ppf(.975, n - 1) * x.std(ddof=1) / math.sqrt(n)
    return float(x.mean()), float(x.mean() - h), float(x.mean() + h), n


def pooled(groups):
    """standard deviation inside the groups and its degrees of freedom"""
    ss = sum(((np.asarray(g) - np.mean(g)) ** 2).sum() for g in groups)
    df = sum(len(g) - 1 for g in groups)
    return (math.sqrt(ss / df) if df else math.nan), df


def contrast(groups, weights):
    """weighted sum of the group means, with the scatter inside the groups as error"""
    s, df = pooled(groups)
    v = sum(w * np.mean(g) for w, g in zip(weights, groups))
    h = stats.t.ppf(.975, df) * s * math.sqrt(sum(w * w / len(g) for w, g in zip(weights, groups))) if df else math.nan
    return float(v), float(v - h), float(v + h), sum(len(g) for w, g in zip(weights, groups) if w)


def worst(groups):
    """group with the highest mean: (key, (mean, low, high, n)), scatter pooled over all groups"""
    keys = list(groups)
    k = max(keys, key=lambda q: np.mean(groups[q]))
    return k, contrast([groups[q] for q in keys], [float(q == k) for q in keys])


def share(bad, n):
    """share in % with exact limits (Clopper-Pearson)"""
    lo = 0.0 if bad == 0 else stats.beta.ppf(.025, bad, n - bad + 1)
    hi = (1 - .05 ** (1 / n)) if bad == 0 else 1.0 if bad == n else stats.beta.ppf(.975, bad + 1, n - bad)
    return 100 * bad / n, 100 * lo, 100 * hi, n


def whole(row, col, top):
    """a count between 0 and top"""
    v = num(row, col)
    if v is not None and (v != int(v) or not 0 <= v <= top):
        raise SheetError(f"{row['_file']}, line {row['_line']}, column {col}: {v:g} is not possible, it must be a whole number from 0 to {top:g}")
    return v


def line(x, y):
    """straight line: (slope, low, high, n), (value at x = 0, low, high, n), scatter"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    f = stats.linregress(x, y)
    t = stats.t.ppf(.975, n - 2) if n > 2 else math.nan
    s = math.sqrt(((y - f.intercept - f.slope * x) ** 2).sum() / (n - 2)) if n > 2 else math.nan
    return (f.slope, f.slope - t * f.stderr, f.slope + t * f.stderr, n), (f.intercept, f.intercept - t * f.intercept_stderr, f.intercept + t * f.intercept_stderr, n), s


def spread3(groups):
    """3 x standard deviation inside the groups with its 95 % interval"""
    s, df = pooled(groups)
    return 3 * s, 3 * s * math.sqrt(df / stats.chi2.ppf(.975, df)), 3 * s * math.sqrt(df / stats.chi2.ppf(.025, df)), sum(map(len, groups))


# ---------------------------------------------------------------- results
def for_hand(text, gripper):
    """the words of a value for one hand. Brackets like "(OLGA Link: 45 N, OLGA Iris: 20 N)" say what is different for a hand, and only its own part stays"""
    def own(m):
        mine = [q for q in re.split(', (?=OLGA )', m[1]) if q.startswith(f'OLGA {gripper.capitalize()}') and not q.endswith(' only')]
        return f' ({mine[0]})' if mine else ''
    return re.sub(r' \((OLGA [^)]*)\)', own, text)


class Out:
    def __init__(self, test, gripper):
        self.test, self.gripper, self.rows, self.lines = test, gripper, [], []

    def add(self, key, q, note=''):
        """key of expected.json, q = (value, low, high, n)"""
        d = EXPECTED['values'][key]
        self.rows.append(dict(test=self.test, key=key, text=for_hand(d['text'], self.gripper), unit=d['unit'], value=q[0], low=q[1], high=q[2], n=q[3], answer=self.answer(d, q), note=note,
                              expected=d[self.gripper]['value'], accept=d[self.gripper]['accept'], stop=d[self.gripper]['stop'], stop_if=d['stop_if']))

    def extra(self, text, q, unit='', note=''):
        """a result without a calculated value"""
        self.rows.append(dict(test=self.test, key='', text=text, unit=unit, value=q[0], low=q[1], high=q[2], n=q[3], answer='measured', note=note, expected=None, accept=None, stop=None, stop_if=''))

    def answer(self, d, q):
        v, lo, hi, e = q[0], q[1], q[2], d[self.gripper]
        s, how = e['stop'], d['stop_if']
        if s is not None and ((how == 'above' and v > s) or (how == 'below' and v < s) or (how == 'outside' and not s[0] <= v <= s[1])):
            return 'STOP'
        if e['value'] is None:
            return 'measured'
        a = -math.inf if d.get('good') == 'low' else e['value'] - e['accept']
        b = math.inf if d.get('good') == 'high' else e['value'] + e['accept']
        if math.isnan(lo):
            return 'not clear'
        if (d.get('good') == 'low' and v < e['value'] - e['accept']) or (d.get('good') == 'high' and v > e['value'] + e['accept']):
            return 'better'
        return 'as calculated' if a <= lo and hi <= b else 'differs' if hi < a or lo > b else 'not clear'


def newton(r):
    """force between the pads from the kitchen scale under the Force Block"""
    return num(r, 'scale_g') / 1000 * G0 * num(r, 'lever_ratio')


def dots(ax, x, y, c, label=None, **k):
    ax.scatter(x, y, s=42, color=c, edgecolor='white', linewidth=1.1, zorder=4, label=label, **k)


def expected_line(ax, key, g, what='calculated', stop=True):
    d = EXPECTED['values'][key][g]
    if d['value'] is not None:
        ax.axhspan(d['value'] - d['accept'], d['value'] + d['accept'], color=GRID, alpha=.6, zorder=0)
        ax.axhline(d['value'], color=SOFT, lw=1.2, zorder=1, label=what)
    if stop and d['stop'] is not None and not isinstance(d['stop'], list):
        ax.axhline(d['stop'], color=INK, lw=1.2, ls=(0, (5, 4)), zorder=1, label='stop limit')


def figure(title, cols=1, w=7.5, h=4.2):
    fig, ax = plt.subplots(1, cols, figsize=(w, h), layout='constrained', squeeze=False)
    fig.suptitle(title, x=.01, ha='left', fontsize=12, fontweight='bold')
    return fig, ax[0]


def jitter(n, w):
    return (np.arange(n) - (n - 1) / 2) * (w / max(n - 1, 1))


def called(f):
    """'left' is the left finger of a hand with two, '1' is finger 1 of OLGA Iris"""
    return f'finger {f}' if str(f).isdigit() else f'{f} finger'


def fingers(names):
    """(finger, color, shift to the side in the picture) for two or three fingers"""
    names = sorted(names)
    return list(zip(names, (BLUE, ORANGE, VIOLET), (-2.2, 2.2) if len(names) == 2 else (-3.2, 0, 3.2)))


# ---------------------------------------------------------------- one function per test: fills Out, returns a figure or None
def checklist(o, rows):
    bad = todo = good = 0
    for r in rows:
        v = num(r, 'reading')
        if v is None:
            todo += 1
            continue
        lo, hi = num(r, 'low'), num(r, 'high')
        ok = (lo is None or v >= lo - 1e-9) and (hi is None or v <= hi + 1e-9)
        good, bad = good + ok, bad + (not ok)
        if not ok:
            o.lines.append(f"STOP: {r['item']}: {v:g}, good is {r['low'] + ' or more' if not r['high'] else r['high'] + ' or less' if not r['low'] else r['low'] + ' to ' + r['high']} ({r['unit']})")
    o.rows.append(dict(test=o.test, key='', text=f'Checklist: {good} good, {bad} not good, {todo} still to do', unit='', value=good, low=None, high=None, n=good + bad, answer='STOP' if bad else 'not clear' if todo else 'all good',
                       note='', expected=None, accept=None, stop=None, stop_if=''))


def t03(o, rows):
    """a log file is what `log 10` of the gripper writes (motor_A, motor_rad_s), or has the columns current_A and speed_rad_s. Slow changes are taken out before the scatter is counted"""
    def scatter(r):
        if not r.get('log_file'):
            return num(r, 'std_current_A'), num(r, 'std_speed_rad_s')
        p = os.path.join(os.path.dirname(r['_file']), r['log_file'])
        if not os.path.exists(p):
            raise SheetError(f"{r['_file']}, line {r['_line']}: log file {p} not found")
        lines = [q.strip().split(',') for q in open(p, encoding='utf-8-sig', errors='replace') if ',' in q and not q.lstrip().startswith(('#', '>'))]
        out = []
        for names in (('motor_A', 'current_A'), ('motor_rad_s', 'speed_rad_s')):
            head = next((q for q in lines if any(n in q for n in names)), None)
            if head is None:
                raise SheetError(f"{r['_file']}, line {r['_line']}: no column {' or '.join(names)} in {p}. The first line of the log must be in the file")
            c, v = next(head.index(n) for n in names if n in head), []
            for q in lines:
                if len(q) == len(head) and q != head:
                    try:
                        v.append(float(q[c]))
                    except ValueError:
                        pass                                           # a line that broke off
            if len(v) < 50:
                raise SheetError(f"{r['_file']}, line {r['_line']}: only {len(v)} readings in {p}, 50 or more are needed")
            out.append(float(np.std(np.diff(v))) / math.sqrt(2))
        return tuple(out)
    data = [(r['state'], *scatter(r)) for r in rows]
    data = [q for q in data if None not in q]
    if not data:
        return None
    states = sorted({q[0] for q in data}, reverse=True)
    fig, ax = figure('T03  Noise of the motor signals', 2)
    for i, (key, name) in enumerate((('noise_current', 'current, A'), ('noise_speed', 'speed, rad/s')), 1):
        gr = {s: [q[i] for q in data if q[0] == s] for s in states}
        k, q = worst(gr) if len(data) > len(states) else (states[0], mean([max(z[i] for z in data)]))
        o.add(key, q, f'worst state: {k}')
        for x, s in enumerate(states):
            dots(ax[i - 1], x + jitter(len(gr[s]), .3), gr[s], BLUE)
        expected_line(ax[i - 1], key, o.gripper)
        ax[i - 1].set(xticks=range(len(states)), xticklabels=[s.replace(', ', ',\n').replace('moving ', 'moving\n') for s in states], ylabel='standard deviation of the ' + name, ylim=(0, None))
        ax[i - 1].legend()
    return fig


def t04(o, rows):
    d = table(rows, 'command_Nm', 'lever_mm', 'scale_g', 'motor_A')
    if len(d) < 4:
        return None
    T = np.array([r['scale_g'] / 1e3 * G0 * r['lever_mm'] / 1e3 for r in d])
    A, up = np.array([r['motor_A'] for r in d]), np.array([r['way'] == 'up' for r in d])
    X = np.column_stack([A, np.ones(len(d)), np.where(up, -1.0, 1.0)])
    if np.linalg.matrix_rank(X) < 3:                                    # for example only readings from below so far
        return None
    b, *_ = np.linalg.lstsq(X, T, rcond=None)
    df = len(d) - 3
    s2 = ((T - X @ b) ** 2).sum() / df
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X))) * stats.t.ppf(.975, df)
    o.add('torque_per_amp', (b[0], b[0] - se[0], b[0] + se[0], len(d)), 'slope of torque against motor current')
    o.add('motor_friction', (b[2], b[2] - se[2], b[2] + se[2], len(d)), 'half of the distance between coming from above and from below')
    sent = line([r['command_Nm'] for r in d], A)[0]                     # what the torque field of the motor really counts
    o.add('amp_per_Nm', sent, 'slope of motor current against command')
    if any(r['answer'] != 'as calculated' for r in o.rows if r['key'] in ('torque_per_amp', 'amp_per_Nm')):
        o.lines.append(f'For ak45_can.h of the firmware: torquePerAmp = {b[0]:.3f} and fieldPerNm = {1 / (sent[0] * b[0]):.3f}, see the last step of T04')
    fig, ax = figure('T04  Torque of the motor on the lever', 2)
    for w, c, n in ((True, BLUE, 'coming from below'), (False, ORANGE, 'coming from above')):
        dots(ax[0], A[up == w], T[up == w], c, n)
    x = np.array([0, A.max() * 1.05])
    ax[0].plot(x, b[1] + b[0] * x, color=INK, lw=1.2, label=f'{b[0]:.2f} N m per A')
    ax[0].set(xlabel='motor current, A', ylabel='torque on the scale, N m', xlim=(0, None), ylim=(0, None))
    ax[0].legend()
    e = [r for r in table(rows, 'command_Nm', 'supply_A')]
    if e:
        one = [r['supply_A'] for r in e if abs(r['command_Nm'] - 1) < .01]
        if one:
            o.add('supply_1Nm', mean(one))
        dots(ax[1], [r['command_Nm'] for r in e], [r['supply_A'] for r in e], BLUE)
        ax[1].set(xlabel='commanded torque, N m', ylabel='current from the 24 V supply, A', xlim=(0, None), ylim=(0, None))
    return fig


def t06(o, rows):
    gr = cells(table(rows, 'shut_s', 'from_mm'), 'stage')
    if not gr:
        return None
    fig, ax = figure('T06  Closing without power', 3, w=10, h=3.8)
    for a, s, key in zip(ax, STAGES, ('shut_weak', 'shut_time', 'shut_off')):
        a.set(title=s.replace(', ', ',\n'), xlabel='try')
        if s not in gr:
            continue
        d = [r['shut_s'] for r in gr[s]]
        o.add(key, mean(d))
        if min(d) < EXPECTED['values'][key][o.gripper]['stop']:
            o.rows[-1]['answer'] = 'STOP'
            o.lines.append(f'STOP: {s}: one try took only {min(d):.2f} s. The brake must work every time, not on average')
        dots(a, range(1, len(d) + 1), d, BLUE)
        expected_line(a, key, o.gripper)
        a.set(ylabel=f"time to close from {gr[s][0]['from_mm']:g} mm, s", ylim=(0, None), xticks=range(1, len(d) + 1))
    ax[0].legend()
    return fig


def t08(o, rows):
    d = table(rows, 'opening_mm', 'at_minus5N_mm', 'at_minus2N_mm', 'at_plus2N_mm', 'at_plus5N_mm')
    if len(d) < 3:
        return None
    for r in d:                                                       # straight line on each side with the same give, carried on to zero force
        a, b, c, e = (r[k] for k in ('at_minus5N_mm', 'at_minus2N_mm', 'at_plus2N_mm', 'at_plus5N_mm'))
        if e < a:                                                     # indicator counts the other way round
            a, b, c, e = -a, -b, -c, -e
        r['give'] = ((b - a) + (e - c)) / 6
        r['play'] = (c - b) - 4 * r['give']
    gr = {k: [r['play'] for r in q] for k, q in cells(d, 'finger', 'opening_mm').items()}
    k, q = worst(gr)
    o.add('play', q, f'worst place: {called(k[0])} at {k[1]:g} mm')
    o.extra('Play of one fingertip, mean of all places', mean([np.mean(v) for v in gr.values()]) if len(gr) > 1 else q, 'mm')
    o.extra('Give of one fingertip', mean([1000 * r['give'] for r in d]), 'um/N')
    fig, ax = figure('T08  Play of the fingertips', h=4)
    for f, c, dx in fingers({k[0] for k in gr}):
        first = True
        for (g, op), v in gr.items():
            if g == f:
                dots(ax[0], op + dx + jitter(len(v), 2.4), v, c, called(f) if first else None)
                first = False
    expected_line(ax[0], 'play', o.gripper)
    ax[0].set(xlabel='opening, mm', ylabel='play, mm', xticks=sorted({k[1] for k in gr}), ylim=(min(0, min(map(min, gr.values()))), None))
    ax[0].legend(ncols=4, loc='upper center', bbox_to_anchor=(.5, 1.16))
    return fig


def t09(o, rows):
    N = sorted(int(c[3:-4]) for c in rows[0] if re.fullmatch(r'at_\d+N_mm', c))       # the pulls stand in the heads of the columns, up to 50 N, OLGA Iris up to 20
    top, cols = N[-1], [f'at_{n}N_mm' for n in N]
    last, says = cols[-1], f'says_at_{top}N_mm'
    d = table(rows, 'opening_mm', *cols, 'back_at_0N_mm', 'says_at_0N_mm', says)
    n = len(table(rows, 'opening_mm', *cols, 'back_at_0N_mm')) - len(d)
    if n:
        o.lines.append(f'{n} lines left out: says_at_0N_mm or {says} is empty. The motor gives way under the pull, only the gripper knows how far')
    if len(d) < 2:
        return None
    for r in d:
        if r[last] < r['at_0N_mm']:                                   # indicator counts the other way round
            r.update({c: -r[c] for c in (*cols, 'back_at_0N_mm')})
        r['motor'] = abs(r[says] - r['says_at_0N_mm']) / 2            # the opening is twice the way of one finger, and all fingers follow the motor
        r['flex'] = r[last] - r['at_0N_mm'] - r['motor']
        r['stays'] = r['back_at_0N_mm'] - r['at_0N_mm']
    k, q = worst({k: [r['flex'] * 50 / top for r in v] for k, v in cells(d, 'finger', 'opening_mm').items()})
    o.add('flex_50', q, f'worst place: {called(k[0])} at {k[1]:g} mm' + ('' if top == 50 else f'. Pulled with {top} N, times {50 / top:g}'))
    o.extra(f'The motor gives way under {top} N', mean([r['motor'] for r in d]), 'mm', 'taken out of the bend above. Not a fault, the motor holds like a spring')
    o.extra(f'Does not come back after {top} N', mean([r['stays'] for r in d]), 'mm', 'friction and joints that slip')
    names = sorted({r['finger'] for r in d})
    fig, ax = figure('T09  Bend of one fingertip under load', len(names), w=max(9, 3.7 * len(names)))
    for a, f in zip(ax, names):
        for (g, op), v in cells(d, 'finger', 'opening_mm').items():
            if g == f:
                y = np.mean([[r[c] - r['at_0N_mm'] - r['motor'] * f / top for c, f in zip(cols, N)] for r in v], axis=0)
                c = {10: BLUE, 70: ORANGE, 130: VIOLET}.get(op, INK)
                a.plot(N, y, color=c, zorder=3, label=f'{op:g} mm open')
                dots(a, N, y, c)
        e = EXPECTED['values']['flex_50'][o.gripper]
        a.errorbar([top], [e['value'] * top / 50], yerr=e['accept'] * top / 50, color=SOFT, lw=1.2, capsize=4, marker='_', ms=14, label='calculated', zorder=5)
        a.set(title=called(f), xlabel='pull at the fingertip, N', ylabel='bend, mm (motor taken out)', ylim=(0, None))
        a.legend()
    return fig


def t10(o, rows):
    d = table(rows, 'target_mm', 'reading_mm')
    if o.gripper == 'iris':                                           # read as the gap between two of three round fingers. The opening is the round part that fits between all three
        for r in d:
            r['reading_mm'] = (r['reading_mm'] + LIMITS['round_finger_mm']) * 2 / math.sqrt(3) - LIMITS['round_finger_mm']
    gr = {k: [r['reading_mm'] - r['target_mm'] for r in v] for k, v in cells(d, 'target_mm', 'way').items()}
    if not gr or max(map(len, gr.values())) < 2:
        return None
    o.add('repeat_3s', spread3(list(gr.values())), 'inside one target and one direction')
    keys = list(gr)
    nt = len({k[0] for k in keys if (k[0], 'closing') in gr and (k[0], 'opening') in gr})
    if nt:
        q = contrast([gr[k] for k in keys], [(1 if k[1] == 'opening' else -1) / nt if (k[0], 'closing') in gr and (k[0], 'opening') in gr else 0 for k in keys])
        q = q if q[0] >= 0 else (-q[0], -q[2], -q[1], q[3])
        o.add('lost_motion', q, 'mean over the targets')
    o.extra('Opening minus target, mean', mean([np.mean(v) for v in gr.values()]) if len(gr) > 1 else mean(list(gr.values())[0]), 'mm', 'cured by homing or by the table in the firmware')
    fig, ax = figure('T10  Repeatability of the opening', h=4)
    for w, c, dx in (('closing', BLUE, -1.6), ('opening', ORANGE, 1.6)):
        for i, k in enumerate(q for q in keys if q[1] == w):
            dots(ax[0], k[0] + dx + jitter(len(gr[k]), 2), gr[k], c, w if i == 0 else None)
    ax[0].axhline(0, color=SOFT, lw=1.2)
    ax[0].set(xlabel='target opening, mm', ylabel='reading minus target, mm', xticks=sorted({k[0] for k in keys}))
    ax[0].legend()
    return fig


def t11(o, rows):
    d = table(rows, 'command_N', 'scale_g', 'lever_ratio')
    if len(d) < 4:
        return None
    C, F, up = np.array([r['command_N'] for r in d]), np.array([newton({**r, 'scale_g': str(r['scale_g']), 'lever_ratio': str(r['lever_ratio'])}) for r in d]), np.array([r['way'] == 'from below' for r in d])
    low = F[C == 10]
    if len(low):
        o.add('force_min', mean(low))
    floor = 4 if o.gripper == 'iris' else EXPECTED['values']['force_min'][o.gripper]['value']
    use = C > floor                                                   # below the floor the line cannot be straight. OLGA Iris follows the command down to 5 N in the simulation
    if use.sum() > 3:
        sl, ic, s = line(C[use], F[use])
        o.add('force_slope', sl, f'commands above {floor:g} N')
        df = use.sum() - 2
        o.add('force_scatter', (2 * s, 2 * s * math.sqrt(df / stats.chi2.ppf(.975, df)), 2 * s * math.sqrt(df / stats.chi2.ppf(.025, df)), int(use.sum())), 'round the straight line, both ways together')
        o.extra('Force at zero command, line carried on', ic, 'N')
        if min(up[use].sum(), (~up[use]).sum()) > 1:
            twice = [c for c in np.unique(C[use]) if up[C == c].any() and not up[C == c].all()]        # reached from both sides
            g = [[F[i] for i in np.where((C == c) & (up == w))[0]] for c in twice for w in (True, False)]
            k = len(g) // 2
            if g:
                o.extra('Higher when coming from above', contrast(g, [-1 / k, 1 / k] * k), 'N', 'friction of motor and rails')
    both = [(r['gripper_says_N'], r['scale_g'] / 1000 * G0 * r['lever_ratio']) for r in table(rows, 'command_N', 'scale_g', 'lever_ratio', 'gripper_says_N') if r['command_N'] > floor]
    if len(both) > 3:                                                 # measured / shown, the strong grips count more
        q = 100 * sum(a * b for a, b in both) / sum(a * a for a, _ in both)
        o.lines.append(f'the scale shows {q:.0f} % of what the gripper says. ' + ('That is within 3 %, nothing to correct' if abs(q - 100) <= 3 else
                       f'Type `off`, then `set scale {q:.0f}`, before any other force test. Was `set scale` not at 100 during this test? Then type {q / 100:.2f} x its old number'))
    fig, ax = figure('T11  Force against command', w=6.5, h=5)
    m = max(C.max(), F.max()) * 1.08
    ax[0].plot([0, m], [0, m], color=SOFT, lw=1.2, label='calculated')
    ax[0].fill_between([0, m], [0, .85 * m], [0, 1.15 * m], color=GRID, alpha=.6, zorder=0)
    if use.sum() > 3:
        ax[0].plot([floor, m], [ic[0] + sl[0] * floor, ic[0] + sl[0] * m], color=INK, lw=1.2, label=f'line, slope {sl[0]:.2f}')
    for w, c, n in ((True, BLUE, 'coming from below'), (False, ORANGE, 'coming from above')):
        dots(ax[0], C[up == w], F[up == w], c, n)
    ax[0].set(xlabel='commanded force per finger, N', ylabel='measured force, N', xlim=(0, m), ylim=(0, m))
    ax[0].legend()
    return fig


def t12(o, rows):
    d = table(rows, 'opening_mm', 'command_N', 'scale_g', 'lever_ratio')
    gr = {k: [r['scale_g'] / 1e3 * G0 * r['lever_ratio'] for r in v] for k, v in cells(d, 'opening_mm').items()}
    if len(gr) < 2:
        return None
    keys, all_ = list(gr), np.mean([np.mean(v) for v in gr.values()])
    hi, lo = max(keys, key=lambda k: np.mean(gr[k])), min(keys, key=lambda k: np.mean(gr[k]))
    q = contrast([gr[k] for k in keys], [(k == hi) - float(k == lo) for k in keys])
    o.add('force_even', (100 * q[0] / all_, 100 * q[1] / all_, 100 * q[2] / all_, sum(map(len, gr.values()))), f'highest at {hi:g} mm, lowest at {lo:g} mm')
    fig, ax = figure('T12  Force over the opening', h=4)
    for k, v in gr.items():
        dots(ax[0], k + jitter(len(v), 5), v, BLUE)
    c = d[0]['command_N']
    ax[0].axhline(c, color=SOFT, lw=1.2, label=f'command {c:g} N')
    ax[0].axhspan(.9 * c, 1.1 * c, color=GRID, alpha=.6, zorder=0)
    ax[0].set(xlabel='opening, mm', ylabel='measured force, N', xticks=keys, ylim=(0, None))
    ax[0].legend()
    return fig


def t13(o, rows):
    d = table(rows, 'speed_pct', 'time_s')
    if not d:
        return None
    fig, ax = figure('T13  Time for the full stroke', h=4)
    for w, key, c, dx in (('opening', 'stroke_open', BLUE, -1.2), ('closing', 'stroke_close', ORANGE, 1.2)):
        full = [r['time_s'] for r in d if r['way'] == w and r['speed_pct'] == 100]
        if full:
            o.add(key, mean(full), 'full speed')
            e = EXPECTED['values'][key][o.gripper]
            ax[0].errorbar([100 + 3.2 * dx], [e['value']], yerr=e['accept'], color=c, lw=1.2, capsize=4, marker='_', ms=12, label=f'{w}, calculated')
        dots(ax[0], [r['speed_pct'] + dx for r in d if r['way'] == w], [r['time_s'] for r in d if r['way'] == w], c, w)
    p = [r['peak_supply_A'] for r in table(rows, 'speed_pct', 'peak_supply_A') if r['speed_pct'] == 100]
    if p:
        o.add('peak_supply', mean(p), f'highest single reading {max(p):.2f} A')
    ax[0].set(xlabel='speed setting, %', ylabel=f"time for {150 if o.gripper == 'iris' else 140} mm, s", xticks=sorted({r['speed_pct'] for r in d}), ylim=(0, None))
    ax[0].legend()
    return fig


def t14(o, rows):
    d = table(rows, 'command_N', 'speed_mm_s', 'peak_N')
    gr = {k: [r['peak_N'] for r in v] for k, v in cells(d, 'speed_mm_s').items()}
    if not gr:
        return None
    fig, ax = figure('T14  Contact peak, 10 N asked', h=4)
    x, y, e = [], [], []
    for k, v in gr.items():
        key = f'peak_{k:g}'
        if key in EXPECTED['values']:
            o.add(key, mean(v))
            q = EXPECTED['values'][key][o.gripper]
            x.append(k); y.append(q['value']); e.append(q['accept'])
        dots(ax[0], k + jitter(len(v), 3), v, BLUE, 'measured' if k == min(gr) else None)
    if len(gr) > 1:
        o.extra('Peak for each mm/s of speed', line([r['speed_mm_s'] for r in d], [r['peak_N'] for r in d])[0], 'N per mm/s', 'new peakPerSpeed for the firmware')
    ax[0].errorbar(x, y, yerr=e, color=SOFT, lw=1.2, capsize=4, label='calculated', zorder=2)
    ax[0].set(xlabel='speed of one finger, mm/s', ylabel='highest force, N', xlim=(0, None), ylim=(0, None))
    ax[0].legend()
    return fig


def two_level(o, d, y, factors, rest=(), text='{}', unit='', scale=1.0, ratio=False):
    """effects of two-level factors and of their pairs, from the cell means. Error = scatter inside the cells"""
    gr = {}
    for r in sorted(d, key=lambda r: tuple(r[f] for f in (*factors, *rest))):
        gr.setdefault(tuple(r[f] for f in (*factors, *rest)), []).append(r)
    keys = list(gr)
    lev = {f: sorted({r[f] for r in d}) for f in factors}
    full = math.prod(len({r[f] for r in d}) for f in (*factors, *rest))
    if any(len(v) != 2 for v in lev.values()) or len(gr) != full or any(len(v) < 2 for v in gr.values()):
        o.lines.append('The plan is not complete yet: effects of the factors are shown when every setting has 2 results or more')
        return
    G = [[r[y] for r in gr[k]] for k in keys]
    sign = {f: np.array([1.0 if k[i] == lev[f][1] else -1.0 for k in keys]) for i, f in enumerate(factors)}
    fx = lambda q: tuple(100 * (math.exp(v) - 1) for v in q[:3]) + (q[3],) if ratio else tuple(scale * v for v in q[:3]) + (q[3],)
    for f in factors:
        o.extra(text.format(f'{f} {lev[f][1]} instead of {lev[f][0]}'), fx(contrast(G, sign[f] * 2 / len(keys))), unit)
    for i, f in enumerate(factors):
        for g in factors[i + 1:]:
            o.extra(text.format(f'{f} and {g} together, more than the two alone'), fx(contrast(G, sign[f] * sign[g] * 2 / len(keys))), unit)


def t15(o, rows):
    d = table(rows, 'grip_N', 'pull_N')
    if not d:
        return None
    n = 3 if o.gripper == 'iris' else 2                               # fingers that press on the part
    for r in d:
        r['mu'] = r['pull_N'] / n / r['grip_N']
        r['ln'] = math.log(max(r['mu'], 1e-3))
    for part, key in (('steel', 'mu_steel'), ('oily steel', 'mu_oil'), ('plastic', 'mu_plastic'), ('cardboard', 'mu_card')):
        v = [r['mu'] for r in d if r['part'] == part and (r['finger'], r['pad']) in (('hard', 'plain'), ('round', 'sleeve'))]
        if v:
            o.add(key, mean(v), 'TPU sleeve on the round finger' if n == 3 else 'hard finger')
    if n == 2:
        two_level(o, d, 'ln', ('finger', 'pad'), ('part',), 'Friction: {}', '%', ratio=True)
    parts = [p for p in ('steel', 'oily steel', 'plastic', 'cardboard') if any(r['part'] == p for r in d)]
    fig, ax = figure('T15  Slip: friction of fingers and pads', 1 if n == 3 else 2, w=6 if n == 3 else 9.5)
    for a, f in zip(ax, ('round',) if n == 3 else ('hard', 'soft')):
        for p, c, dx in (('sleeve', BLUE, 0),) if n == 3 else (('plain', BLUE, -.15), ('rubber', ORANGE, .15)):
            for i, m in enumerate(parts):
                v = [r['mu'] for r in d if (r['part'], r['finger'], r['pad']) == (m, f, p)]
                if v:
                    dots(a, i + dx + jitter(len(v), .16), v, c, (p if n == 3 else p + ' pad') if i == 0 else None)
        for i, m in enumerate(parts):
            e = EXPECTED['values'][{'steel': 'mu_steel', 'oily steel': 'mu_oil', 'plastic': 'mu_plastic', 'cardboard': 'mu_card'}[m]][o.gripper]['value']
            a.plot([i - .35, i + .35], [e, e], color=SOFT, lw=1.2, zorder=1, label='table value' if i == 0 else None)
        a.set(title=f + ' finger', xticks=range(len(parts)), xticklabels=parts, ylabel=f'friction = pull / ({n} x grip)', ylim=(0, 1.12 * max(r['mu'] for r in d)))
        a.legend(loc='upper right')
    return fig


def t16(o, rows):
    d = table([r for r in rows if r['kind'] == 'force block'], 'set_N', 'lever_ratio', 'before_g', 'after_g')
    n = lambda r, c: r[c] / 1e3 * G0 * r['lever_ratio']
    for s, key in zip((5, 15) if o.gripper == 'iris' else (15, 70), ('cut_soft', 'cut_firm')):
        v = [n(r, 'after_g') for r in d if r['set_N'] == s]
        if v:
            o.add(key, mean(v))
    e = table([r for r in d if str(r.get('after_10min_g', ''))], 'after_10min_g')
    if e:
        o.extra('Force lost in the next 10 minutes', mean([n(r, 'after_g') - n(r, 'after_10min_g') for r in e]), 'N')
    p = [q for q in (whole(r, 'dropped', 1) for r in rows if r['kind'] != 'force block') if q is not None]
    if p:
        o.add('cut_drops', share(int(sum(p)), len(p)))
        if sum(p):
            o.lines.append('STOP: a part fell. Do not use the gripper over people or hard to replace parts')
    for key, kind in (('cut_moved', 'part'), ('cut_slip', 'rod')) if 'moved_mm' in rows[0] else ():
        v = [r['moved_mm'] for r in table([r for r in rows if kind in r['kind']], 'moved_mm')]
        if v:
            o.add(key, mean(v), f'furthest {max(v):g} mm')
            if max(v) > EXPECTED['values'][key][o.gripper]['stop']:
                o.rows[-1]['answer'] = 'STOP'
                o.lines.append(f'STOP: a {kind} moved {max(v):g} mm down when the power went')
    if not d:
        return None
    fig, ax = figure('T16  Force before and after a power cut', w=6, h=4.6)
    x, y = [n(r, 'before_g') for r in d], [n(r, 'after_g') for r in d]
    m = 1.1 * max(x + y)
    dots(ax[0], x, y, BLUE, 'measured')
    expected_line(ax[0], 'cut_soft', o.gripper, 'calculated: springs, and what friction can hold')
    ax[0].set(xlabel='force before the cut, N', ylabel='force after the cut, N', xlim=(0, m), ylim=(0, m))
    ax[0].legend()
    return fig


def t17(o, rows):
    d = table(rows, 'time_min', 'motor_C', 'room_C')
    if len(d) < 4:
        return None
    t, y = np.array([r['time_min'] for r in d]), np.array([r['motor_C'] - r['room_C'] for r in d])
    f = lambda t, a, b, tau: a + b * (1 - np.exp(-t / tau))
    fit = None
    try:
        p, c = optimize.curve_fit(f, t, y, p0=(y[0], max(y.max() - y[0], 1), max(t.max() / 2, 5)), bounds=([-20, 0, 2], [60, 200, 400]))
        se = math.sqrt(c[0, 0] + c[1, 1] + 2 * c[0, 1]) * stats.t.ppf(.975, len(t) - 3)
        fit = p
        o.add('rise_final', (p[0] + p[1], p[0] + p[1] - se, p[0] + p[1] + se, len(t)), f'curve carried on to the end, time constant {p[2]:.0f} min. Highest reading {y.max():.1f} K')
        if t.max() < 1.5 * p[2]:
            o.lines.append(f'The test ran {t.max():.0f} min, the time constant is {p[2]:.0f} min. Go on for at least {2 * p[2]:.0f} min for a sure end value')
    except RuntimeError:
        o.lines.append('No heating curve could be fitted, go on measuring')
    h = [r['housing_C'] for r in table(rows, 'housing_C')]
    if h:
        o.add('plastic_max', (max(h), max(h), max(h), len(h)), 'highest reading, no interval')
    a = [r['supply_A'] for r in table(rows, 'supply_A')]
    if a:
        o.add('hold_current', mean(a))
    fig, ax = figure(f"T17  Heat while holding {LIMITS['long_grip_N'][o.gripper]} N", h=4)
    dots(ax[0], t, y, BLUE, 'motor')
    for col, c, n in (('motor_plate_C', ORANGE, 'motor plate'), ('housing_C', VIOLET, 'printed housing')):
        q = table(rows, 'time_min', col, 'room_C')
        if q:
            dots(ax[0], [r['time_min'] for r in q], [r[col] - r['room_C'] for r in q], c, n)
    if fit is not None:
        x = np.linspace(0, t.max(), 200)
        ax[0].plot(x, f(x, *fit), color=BLUE, lw=1.2)
    expected_line(ax[0], 'rise_final', o.gripper, 'calculated end value', stop=False)
    ax[0].set(xlabel='time, min', ylabel='warmer than the room, K', ylim=(min(0, y.min()), None))
    ax[0].legend()
    return fig


def t18(o, rows):
    d = table(rows, 'speed_pct', 'strokes', 'false_stops')
    if not d:
        return None
    for r in rows:
        whole(r, 'false_stops', num(r, 'strokes') or 0)
    o.add('false_stops', share(int(sum(r['false_stops'] for r in d)), int(sum(r['strokes'] for r in d))))
    for k, v in cells(d, 'speed_pct', 'way').items():
        b = int(sum(r['false_stops'] for r in v))
        if b:
            o.lines.append(f'false stops: {b} at {k[0]:g} % speed, {k[1]}')


def t19(o, rows):
    d = table(rows, 'force_N', 'before_mm', 'after_mm')
    if not d:
        return None
    ways = list(cells(d, 'direction').items())
    rest = [b['before_mm'] - a['after_mm'] for _, v in ways for a, b in zip(v, v[1:])]     # nothing happens in between, so this is the scatter of reading and moving
    h = stats.t.ppf(.975, len(rest)) * math.sqrt(sum(x * x for x in rest) / len(rest)) if rest else math.nan
    total = {k: abs(v[-1]['after_mm'] - v[0]['before_mm']) for k, v in ways}
    k = max(total, key=total.get)
    o.add('bump_shift', (total[k], max(0, total[k] - h), total[k] + h, len(dict(ways)[k])), f'worst direction: {k}')
    fig, ax = figure('T19  Lasting shift after bumps', h=3.8)
    for i, (k, v) in enumerate(ways):
        y = [r['after_mm'] - v[0]['before_mm'] for r in v]
        ax[0].plot(range(1, len(y) + 1), y, color=(BLUE, ORANGE, VIOLET, INK)[i % 4], marker='o', ms=6, mec='white', label=k)
    for q in (.1, -.1):
        ax[0].axhline(q, color=INK, lw=1.2, ls=(0, (5, 4)), label='stop limit' if q > 0 else None)
    ax[0].set(xlabel='bumps in this direction', ylabel='shift since the first bump, mm')
    ax[0].set(xticks=range(1, max(len(v) for _, v in ways) + 1))
    lim = 1.5 * max(map(abs, ax[0].get_ylim()))
    ax[0].set_ylim(-lim, lim)
    ax[0].legend(ncols=3, loc='upper center')
    return fig


def t20(o, rows):
    d = []
    for r in rows:
        v = [whole(r, p, 1) for p in HOUSEHOLD]
        if all(q is not None for q in v):
            d.append({**r, 'ok': sum(v) / len(v), 'each': v})
    if not d:
        return None
    n = len(d) * len(HOUSEHOLD)
    q = mean([100 * r['ok'] for r in d])                              # one bin is one result: the parts in it are not independent
    o.add('pick_ok', (q[0], max(q[1], 0), min(q[2], 100), len(d)) if q[3] > 1 else q, f'{round(sum(r["ok"] for r in d) * len(HOUSEHOLD))} of {n} parts, {len(d)} bins')
    two_level(o, d, 'ok', ('speed',) if o.gripper == 'iris' else ('finger', 'pad', 'speed'), (), 'Picks: {}', '% points', 100)
    fig, ax = figure('T20  Bin picking, first try', 2, w=10, h=4.4)
    by = {p: 100 * np.mean([r['each'][i] for r in d]) for i, p in enumerate(HOUSEHOLD)}
    names = sorted(by, key=by.get)
    ax[0].barh([p.replace('_', ' ') for p in names], [by[p] for p in names], color=BLUE, height=.62)
    for i, p in enumerate(names):
        ax[0].annotate(f'{by[p]:.0f}', (by[p], i), xytext=(-4, 0), textcoords='offset points', ha='right', va='center', color='white', fontsize=9)
    ax[0].set(xlabel='picked at the first try, %', xlim=(0, 100))
    ax[0].grid(axis='y', visible=False)
    gr = cells(d, 'finger', 'pad', 'speed')
    lab = [', '.join(k) for k in gr]
    for i, v in enumerate(gr.values()):
        dots(ax[1], [100 * r['ok'] for r in v], i + jitter(len(v), .3), ORANGE, 'one bin' if i == 0 else None)
    e = EXPECTED['values']['pick_ok'][o.gripper]
    ax[1].axvline(e['stop'], color=INK, lw=1.2, ls=(0, (5, 4)), label='stop limit')
    ax[1].set(yticks=range(len(lab)), yticklabels=lab, xlabel='parts of one bin picked at the first try, %', xlim=(min(60, min(100 * r['ok'] for r in d) - 5), 102))
    ax[1].legend(loc='lower left')
    return fig


def t21(o, rows):
    cols = [c for c in rows[0] if re.fullmatch(r'play_\w+_mm', c)]     # left and right, or 1, 2 and 3
    d = table(rows, 'cycles', *cols, 'force_scale_g', 'lever_ratio')
    if not d:
        return None
    gr = cells(d, 'cycles')
    ks = list(gr)
    force = lambda r: r['force_scale_g'] / 1e3 * G0 * r['lever_ratio']
    if len(ks) > 1:
        w = [-1.0] + [0.0] * (len(ks) - 2) + [1.0]
        side = max(cols, key=lambda c: contrast([[r[c] for r in gr[k]] for k in ks], w)[0])
        o.add('wear_play', contrast([[r[side] for r in gr[k]] for k in ks], w), f'{called(side.split("_")[1])}, after {ks[-1]:g} cycles')
        f0 = np.mean([force(r) for r in gr[ks[0]]])
        q = contrast([[force(r) for r in gr[k]] for k in ks], w)
        o.add('wear_force', tuple(100 * v / f0 for v in q[:3]) + (q[3],), f'after {ks[-1]:g} cycles')
    loose = sum(r['loose_screws'] for r in table(rows, 'loose_screws'))
    if loose:
        o.lines.append(f'loose screws found: {loose:g}. Secure them with thread locker, then count again from here')
    fig, ax = figure('T21  Wear', 2, w=9.5)
    x = {k: i for i, k in enumerate(ks)}
    for col, c, dx in zip(cols, (BLUE, ORANGE, VIOLET), (-.1, .1) if len(cols) == 2 else (-.15, 0, .15)):
        dots(ax[0], [x[r['cycles']] + dx for r in d], [r[col] for r in d], c, called(col.split('_')[1]))
        ax[0].plot([i + dx for i in x.values()], [np.mean([r[col] for r in v]) for v in gr.values()], color=c, lw=1.2)
    ax[0].axhline(EXPECTED['values']['play'][o.gripper]['stop'], color=INK, lw=1.2, ls=(0, (5, 4)), label='stop limit of the play')
    dots(ax[1], [x[r['cycles']] for r in d], [force(r) for r in d], BLUE)
    ax[1].plot(list(x.values()), [np.mean([force(r) for r in v]) for v in gr.values()], color=BLUE, lw=1.2)
    for a, t in zip(ax, ('play of the fingertip, mm', f"force at {LIMITS['grip_N'][o.gripper]} N command, N")):
        a.set(xticks=list(x.values()), xticklabels=[f'{k:,.0f}' for k in ks], xlabel='cycles', ylabel=t, ylim=(0, None))
    ax[0].legend()
    return fig


def weakest(x):
    """95 % sure that 19 of 20 samples are at least this strong (one-sided tolerance limit, normal distribution)"""
    n = len(x)
    k = stats.nct.ppf(.95, n - 1, stats.norm.ppf(.95) * math.sqrt(n)) / math.sqrt(n)
    return np.mean(x) - k * np.std(x, ddof=1)


def t22(o, rows):
    d = table(rows, 'span_mm', 'width_mm', 'thickness_mm', 'break_N')
    if not d:
        return None
    fig, ax = figure('T22  Printed bars, bent until they break', h=4)
    allowed = {'flat': EXPECTED['limits']['allowed_flat_MPa'], 'upright': EXPECTED['limits']['allowed_upright_MPa']}
    for i, (w, sk, ek) in enumerate((('flat', 'bend_flat', 'E_flat'), ('upright', 'bend_up', 'E_up'))):
        q = [r for r in d if r['printed'] == w]
        if not q:
            continue
        s = [3 * r['break_N'] * r['span_mm'] / 2 / r['width_mm'] / r['thickness_mm'] ** 2 for r in q]
        o.add(sk, mean(s))
        e = [20 * r['span_mm'] ** 3 / 4 / r['sag_at_20N_mm'] / r['width_mm'] / r['thickness_mm'] ** 3 for r in table(q, 'sag_at_20N_mm') if r['sag_at_20N_mm'] > 0]
        if e:
            o.add(ek, mean(e))
        if len(s) > 2:
            u = weakest(s)
            o.extra(f'{w}: 19 of 20 parts stand at least', (u, math.nan, math.nan, len(s)), 'MPa', f'allowed in the calculations {allowed[w]:g} MPa, so safety {u / allowed[w]:.1f} against it')
            if u < 2 * allowed[w]:
                o.lines.append(f'STOP: bars printed {w} leave less than 2 x safety on the allowed {allowed[w]:g} MPa')
        new = not ax[0].get_legend_handles_labels()[0]
        dots(ax[0], i + jitter(len(s), .4), s, BLUE, 'measured' if new else None)
        v = EXPECTED['values'][sk][o.gripper]['value']
        ax[0].plot([i - .35, i + .35], [v, v], color=SOFT, lw=1.2, label='calculated with' if new else None)
        ax[0].plot([i - .35, i + .35], [allowed[w]] * 2, color=INK, lw=1.2, ls=(0, (5, 4)), label='allowed in the calculations' if new else None)
    ax[0].set(xticks=(0, 1), xticklabels=('printed flat', 'printed upright'), ylabel='bending strength, MPa', xlim=(-.6, 1.6), ylim=(0, None))
    ax[0].legend()
    return fig


def t23(o, rows):
    v = [r['pull_N'] for r in table(rows, 'pull_N')]
    if v:
        o.add('insert_pull', mean(v), 'mostly: ' + (max({r['what_broke'] for r in rows}, key=[r['what_broke'] for r in rows].count) or 'not written down'))
        if len(v) > 2:
            o.extra('19 of 20 inserts hold at least', (weakest(v), math.nan, math.nan, len(v)), 'N')


def t24(o, rows):
    d = table(rows, 'drawn_mm', 'measured_mm')
    if not d:
        return None
    o.extra('Printed hole minus drawn hole', mean([r['measured_mm'] - r['drawn_mm'] for r in d]), 'mm')
    fits = cells([r for r in d if r['fit']], 'drawn_mm')
    pick = [k for k, v in fits.items() if sum(r['fit'] == 'push' for r in v) > len(v) / 2]
    if pick:
        o.extra('Draw the seat at', (float(np.mean(pick)), math.nan, math.nan, len(d)), 'mm', 'sizes that gave a push fit in more than half of the prints: ' + ', '.join(f'{k:g}' for k in pick))
    s = [r['sink_mm'] for r in table(rows, 'sink_mm')]
    if s:
        o.add('seat_sink', mean(s))
    fig, ax = figure('T24  Printed seats for a bearing 16 x 5', h=4)
    for f, c in (('loose', BLUE), ('push', ORANGE), ('press', VIOLET)):
        q = [r for r in d if r['fit'] == f]
        dots(ax[0], [r['drawn_mm'] for r in q], [r['measured_mm'] for r in q], c, f + ' fit')
    ax[0].axhline(16, color=SOFT, lw=1.2, label='bearing 16.00')
    ax[0].set(xlabel='drawn hole, mm', ylabel='measured hole, mm')
    ax[0].legend()
    return fig


def drawn(groups, f):
    """f of all values together. The interval comes from 2000 draws of whole rows, because the tubes of one row are not independent"""
    v, n = float(f(np.concatenate(groups))), sum(map(len, groups))
    if len(groups) < 3:
        return v, math.nan, math.nan, n
    rng = np.random.default_rng(1)
    got = [f(np.concatenate([groups[i] for i in rng.integers(len(groups), size=len(groups))])) for _ in range(2000)]
    return v, float(np.percentile(got, 2.5)), float(np.percentile(got, 97.5)), n


def t25(o, rows):
    """tubes that stand upright: does the simulation tell the truth?"""
    sim, ends = EXPECTED['tubes'][o.gripper], ('ends_along_mm', 'ends_across_mm')

    def rule(key, q, note=''):
        """the result itself is compared, not its interval. Further away on the good side is wrong too"""
        o.add(key, q, note)
        r = o.rows[-1]
        r['answer'] = 'as calculated' if abs(r['value'] - r['expected']) <= r['accept'] + 1e-9 else 'differs'

    def beside(d, zero):
        """distance from the middle. Zero is the mean of these readings, so a card or a robot point that is a little off does not count"""
        a, c = (np.mean([r[k] for r in zero]) if zero else 0.0 for k in ends)
        for r in d:
            r['beside'] = math.hypot(r[ends[0]] - a, r[ends[1]] - c)
        return a, c

    fig, ax = figure('T25  Standing tubes', 3, w=12.5, h=4.2)
    one = table([r for r in rows if r['part'] == PARTS[0]], 'tube_mm', 'put_along_mm', 'put_across_mm', *ends)
    if one:
        a, c = beside(one, [r for r in one if not r['put_along_mm'] and not r['put_across_mm']])
        if math.hypot(a, c) > 1.5:
            o.lines.append(f'the tubes from the middle of the card end {a:.1f} mm along and {c:.1f} mm across. Move the strips by that much and do part 1 again')
        got, done, same = cells(one, 'tube_mm', 'put_along_mm', 'put_across_mm'), 0, 0
        for q in sim['settings']:
            v = got.get((q['tube_mm'], q['off_mm'] * (q['way'] == 'along'), q['off_mm'] * (q['way'] == 'across')))
            if v is None or q['centered'] is None:                    # with None the simulation itself changes its answer between friction 0.3 and 0.4
                continue
            centered = sum(r['beside'] <= LIMITS['centered_mm'] for r in v) > len(v) / 2
            done, same = done + 1, same + (centered == q['centered'])
            if centered != q['centered']:
                o.lines.append(f"one grip, tube of {q['tube_mm']} mm, {q['off_mm']} mm off {q['way']}: ends {np.mean([r['beside'] for r in v]):.1f} mm beside the middle, simulated {q['beside_mm']['0.4']:.1f} mm")
        if done:
            v, all_ = 100 * same / done, sum(q['centered'] is not None for q in sim['settings'])
            rule('tube_agree', (v, v, v, done), f'{same} of {done} settings, each with the majority of its grips')
            if done < all_:
                o.rows[-1]['answer'] = 'not clear'
                o.lines.append(f'one grip: {done} of {all_} settings done')
        v = [r['beside'] for r in one if r['put_across_mm'] == 4]
        if v:
            q = mean(v)
            rule('tube_4mm', q, '' if math.isnan(q[1]) else 'this hand centers across the line of two fingers, too' if q[2] < 2 else 'this hand does not center across the line of two fingers' if q[1] > 2 else 'the interval goes over 2 mm, so more grips are needed')
        held = [x for x in (whole(r, 'stays', 1) for r in rows if r['part'] == PARTS[0]) if x is not None]
        if held:
            o.extra('One grip: the tube stays in the hand when the board is pulled away', share(int(sum(held)), len(held)), '%')
        sizes = sorted({q['tube_mm'] for q in sim['settings']})
        dx = dict(zip(sizes, jitter(len(sizes), 1.1)))
        for q in sim['settings']:
            for s in ((-.75,) if q['way'] == 'along' else (.75,) if q['way'] == 'across' else (-.75, .75)):
                ax[0].plot([q['off_mm'] + s + dx[q['tube_mm']]], [q['beside_mm']['0.4']], marker='_', ms=9, mew=1.6, color=SOFT, ls='none', zorder=2, label='simulated' if q is sim['settings'][0] and s < 0 else None)
        for way, c, s in (('along', BLUE, -.75), ('across', ORANGE, .75)):
            v = [r for r in one if r[f'put_{way}_mm'] or not r['put_along_mm'] and not r['put_across_mm']]
            dots(ax[0], [r[f'put_{way}_mm'] + s + dx.get(r['tube_mm'], 0) for r in v], [r['beside'] for r in v], c, way)
        ax[0].set(title='one grip', xlabel='tube started so far beside the middle, mm', ylabel='ends so far beside the middle, mm', xticks=(0, 4, 8, 12), ylim=(0, None))
        ax[0].legend()
    row = table([r for r in rows if r['part'] == PARTS[1]], 'row', *ends)
    if row:
        beside(row, row)                                              # the starting points cover the disc evenly, so the mean of all tubes is the error of the robot points
        gr = [np.array([r['beside'] for r in v]) for v in cells(row, 'row').values()]
        near = LIMITS['row_near_mm']
        rule('tube_beside', drawn(gr, np.median))
        rule('tube_near', drawn(gr, lambda x: 100 * np.mean(x <= near)))
        d = np.sort(np.concatenate(gr))
        ax[1].step([0, *d], 100 * np.arange(len(d) + 1) / len(d), where='post', color=BLUE, label='measured')
        e, f = EXPECTED['values']['tube_beside'][o.gripper], EXPECTED['values']['tube_near'][o.gripper]
        ax[1].errorbar([e['value']], [50], xerr=e['accept'], color=SOFT, lw=1.2, capsize=4, marker='_', ms=10, label='simulated')
        ax[1].errorbar([near], [f['value']], yerr=[[f['accept']], [min(f['accept'], 100 - f['value'])]], color=SOFT, lw=1.2, capsize=4, marker='_', ms=10)
        ax[1].set(title='six tubes in a row', xlabel='distance from the mark, mm', ylabel='share of the tubes that stand closer, %', xlim=(0, max(7, 1.05 * d.max())), ylim=(0, 104))
        ax[1].legend(loc='lower right')
    fell = [x for x in (whole(r, 'stays', 1) for r in rows if r['part'] == PARTS[1]) if x is not None]
    if fell:
        o.extra('Robot, six tubes in a row: tubes that stand after the work', share(int(sum(fell)), len(fell)), '%')
    p = table([r for r in rows if r['part'] == PARTS[2]], 'pull_N')
    side, down = ([r['pull_N'] for r in p if r['pull'] == w] for w in PULLS)
    mu = sorted(sim['down_N'], key=float)
    x, straight, sideways = [float(m) for m in mu], [sim['down_N'][m] for m in mu], [sim['pull_N'][m] for m in mu]
    if side and down:
        of = lambda n: float(np.interp(n, straight, x))                # the pull straight down tells the friction
        to = lambda n: float(np.interp(.4, x, sideways) / np.interp(of(n), x, sideways))
        q, b = mean(side), mean(down)
        rule('tube_pull', (q[0] * to(b[0]), q[1] * to(b[2]), q[2] * to(b[1]), q[3]), f'friction {of(b[0]):.2f} from the pull straight down, {q[0]:.0f} N read from the side')
        if not straight[0] <= b[0] <= straight[-1]:
            o.lines.append(f'the tube slipped straight down at {b[0]:.0f} N. The simulation knows {straight[0]:.0f} to {straight[-1]:.0f} N, friction 0.2 to 0.6. Clean the tube and the fingers and pull again')
        dots(ax[2], [of(b[0])] * len(side), side, BLUE, 'measured')
    ax[2].plot(x, sideways, color=SOFT, lw=1.2, label='simulated')
    ax[2].set(title='pull from the side', xlabel='friction', ylabel='pull that moves the tube by 2 mm, N', ylim=(0, None))
    ax[2].legend()
    if not o.rows:
        plt.close(fig)
        return None
    return fig


# ---------------------------------------------------------------- report
def show(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return ''
    return f'{v:.0f}' if abs(v) >= 100 else f'{v:.1f}' if abs(v) >= 10 else f'{v:.2f}' if abs(v) >= 1 else f'{v:.3f}'


def overview(rows, path, stamp, gripper):
    """every value that has a calculated one, as measured minus calculated in units of what is accepted"""
    q = [r for r in rows if r['expected'] is not None]
    if not q:
        return
    fig, ax = plt.subplots(figsize=(9.5, 1.3 + .3 * len(q)), layout='constrained')
    fig.suptitle(f'{gripper.capitalize()}: measured against calculated', x=.01, ha='left', fontsize=12, fontweight='bold')
    ax.axvspan(-1, 1, color=GRID, zorder=0)
    ax.axvline(0, color=SOFT, lw=1.2)
    for i, r in enumerate(q[::-1]):
        s = lambda v: float(np.clip((v - r['expected']) / r['accept'], -5, 5))
        c = {'STOP': ORANGE, 'differs': VIOLET}.get(r['answer'], BLUE)
        if r['low'] is not None and not math.isnan(r['low']):
            ax.plot([s(r['low']), s(r['high'])], [i, i], color=c, lw=2, zorder=3)
        ax.scatter([s(r['value'])], [i], s=46, color=c, edgecolor='white', zorder=4)
        ax.annotate(r['answer'], (5.25, i), va='center', fontsize=8.5, color=SOFT, annotation_clip=False)
    ax.set(yticks=range(len(q)), yticklabels=[textwrap.fill(f"{r['test']}  {r['text']}", 84) for r in q[::-1]], xlim=(-5.2, 5.2), ylim=(-.7, len(q) - .3),
           xlabel='0 = calculated, gray = accepted distance, 5 = five times that or more')
    ax.tick_params(axis='y', labelsize=8.5)
    ax.grid(axis='y', visible=False)
    save(fig, path, stamp)


def save(fig, path, stamp):
    for a in fig.axes:
        if a.get_legend() and not a.get_legend().get_texts():
            a.get_legend().remove()
        lo, hi = a.get_ylim()
        if lo == 0:
            a.set_ylim(0, 1.05 * hi)
    if stamp:
        fig.get_layout_engine().set(rect=(0, .05, 1, .95))
        fig.text(.5, .5, 'MADE UP DATA', fontsize=34, color='#c03030', alpha=.16, ha='center', va='center', rotation=20, fontweight='bold', zorder=10)
        fig.text(.005, .005, 'made up numbers, nothing was measured', fontsize=8, color='#c03030', ha='left', va='bottom')
    fig.savefig(path)
    plt.close(fig)


RUN = {f'T{i:02d}': globals()[f't{i:02d}'] for i in range(1, 26) if f't{i:02d}' in globals()}
RUN.update({t: checklist for t in ('T01', 'T02', 'T05', 'T07')})


def analyse(folder, only=()):
    files = [f for f in sorted(glob.glob(os.path.join(folder, 'T*.csv'))) if not is_log(f)]
    if not files:
        raise SheetError(f'no sheets T*.csv in {folder}. Make them with plan.py')
    sheets, kinds, grippers = [], {}, {}
    for f in files:
        meta, rows = read_sheet(f)
        t = meta['test'].upper()
        if t not in RUN:
            raise SheetError(f'{f}: there is no test {t}')
        if meta['data'] not in ('measured', MADE_UP):
            raise SheetError(f'{f}: "# data=" must be measured or {MADE_UP}')
        if any(q[0] == t for q in sheets):
            raise SheetError(f'{f}: a second sheet for {t}. Keep one, move the other one to another folder')
        kinds[meta['data']], grippers[meta['gripper']] = f, f
        if meta['data'] == 'measured' and any(MADE_UP in (r.get('note') or '').lower() for r in rows):
            raise SheetError(f'{f}: says measured, but its notes say made up. Nothing was calculated')
        sheets.append((t, rows, f))
    if len(kinds) > 1:
        raise SheetError('measured and made up sheets are mixed in this folder: ' + ' / '.join(kinds.values()) + '. Nothing was calculated')
    if len(grippers) > 1 or next(iter(grippers)) not in GRIPPERS:
        raise SheetError('one folder is for one gripper, rail, link or iris: ' + ', '.join(grippers))
    made_up, gripper = MADE_UP in kinds, next(iter(grippers))
    if made_up != ('example_made_up' in os.path.abspath(folder).replace(os.sep, '/').split('/')):
        raise SheetError('made up sheets belong into dev/tests/example_made_up/, measured ones into dev/tests/data/. Nothing was calculated')
    out = os.path.join(folder, 'results')
    os.makedirs(out, exist_ok=True)
    every, notes = [], []
    for t, rows, f in sheets:
        if only and t not in only:
            continue
        o = Out(t, gripper)
        fig = RUN[t](o, rows)
        if fig is not None:
            save(fig, os.path.join(out, os.path.basename(f)[:-4] + '.png'), made_up)
        if not o.rows:
            notes.append(f'{t}: not enough readings yet')
        every += o.rows
        notes += [f'{t}: {q}' for q in o.lines]
    if not only:
        overview(every, os.path.join(out, 'overview.png'), made_up, gripper)
    cols = ['test', 'key', 'text', 'unit', 'value', 'low', 'high', 'n', 'expected', 'accept', 'stop_if', 'stop', 'answer', 'note']
    name = 'results' if not only else 'results_' + '_'.join(only)
    with open(os.path.join(out, name + '.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        f.write(f'# gripper={gripper}\n# data={MADE_UP if made_up else "measured"}\n')
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(every)
    md = [f'# {gripper.capitalize()} gripper, results of the tests', '', '**MADE UP NUMBERS. Nothing was measured. This only shows what the script does.**' if made_up else 'Measured. "Calculated" comes from `dev/tests/expected.json`.', '', EXPECTED['_status'], '',
          '| Test | What | Measured | 95 % interval | Readings | Calculated | Answer |', '|---|---|---|---|---|---|---|']
    for r in every:
        iv = f"{show(r['low'])} to {show(r['high'])}" if show(r['low']) else ''
        ex = '' if r['expected'] is None else f"{r['expected']:g} +/-{r['accept']:g}"
        val = '' if r['text'].startswith('Checklist') else f"{show(r['value'])} {r['unit']}"
        md.append(f"| {r['test']} | {r['text']}{' (' + r['note'] + ')' if r['note'] else ''} | {val} | {iv} | {r['n']} | {ex} | {'**STOP**' if r['answer'] == 'STOP' else r['answer']} |")
    if notes:
        md += ['', '## Remarks', ''] + ['- ' + q for q in notes]
    if not only:
        md += ['', '![Overview](overview.png)']
    open(os.path.join(out, name + '.md'), 'w', encoding='utf8', newline='\n').write('\n'.join(md) + '\n')
    if made_up:
        print('MADE UP DATA. Nothing below was measured.')
    for r in every:
        ex = '' if r['expected'] is None else f"calculated {r['expected']:g} +/-{r['accept']:g}"
        iv = f"({show(r['low'])} to {show(r['high'])})" if show(r['low']) else ''
        val = '' if r['text'].startswith('Checklist') else show(r['value'])
        print(f"{r['test']} {r['answer']:14s} {r['text'][:74]:74s} {val:>8s} {r['unit']:8s} {iv:20s} n {r['n']:<4d} {ex}")
    print('\n'.join(notes))
    stops = sum(': STOP: ' in q for q in notes) + sum(r['answer'] == 'STOP' and r['test'] != 'T06' and not r['text'].startswith('Checklist') for r in every)      # those have a note each
    print(f"{len(every)} results, {stops} past a stop limit. Written to {out}")
    return every


if __name__ == '__main__':
    if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
        sys.exit(__doc__ if len(sys.argv) < 2 else f'no folder {sys.argv[1]}')
    try:
        analyse(sys.argv[1], [q.upper() for q in sys.argv[2:]])
    except SheetError as e:
        sys.exit(f'ERROR: {e}')
