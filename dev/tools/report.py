"""The two PDF documents in docs/report: all their numbers, charts and tables come from the data files of the repository.

    python dev/tools/report.py             numbers.tex, all charts and tables, then both PDF files
    python dev/tools/report.py --numbers   only docs/report/numbers.tex
    python dev/tools/report.py --data      numbers, charts and tables, no PDF
    python dev/tools/report.py --pdf       only the PDF files, from the tables and charts that are there
    python dev/tools/report.py --book      like the first line, but only the data book

What it writes, never edit these by hand:
    docs/report/numbers.tex            \\val{link.mass_kg}: every number of dev/tools/numbers.json, and the counts of the records and tests
    docs/report/fig/data_rec_*.tex     one record of docs/results: answer, charts, how far to trust it, tables, settings
    docs/report/fig/data_tab_*.tex     tables that belong to no single record: overview, commands, data files, bench tests, tolerances of the metal parts
    docs/report/fig/data_*.pdf         the charts, made by the code in dev/tools/results, on white
Written by hand: olga.sty (the look of the data book), OLGA_data_book.tex (the text between the records), OLGA_report.tex (the paper, in the format of the journal HardwareX).

Needs Python 3 with numpy and matplotlib, and pdflatex (MiKTeX or TeX Live). Run python dev/tools/results.py first when data has changed.
"""
import csv
import datetime
import glob
import importlib.util
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from results import core                                                # noqa: E402

DOC = os.path.join(ROOT, 'docs', 'report')
FIG = os.path.join(DOC, 'fig')
WEB = 'https://github.com/hronkrobotics/Cobot_Gripper/blob/main/'
NOTE = '% written by python dev/tools/report.py, do not edit by hand\n'
STATE = {core.FINAL: r'\statefinal', core.OLDER: r'\stateolder', core.EARLIER: r'\stateearlier', core.TRIAL: r'\statetrial', core.TODO: r'\stateplanned'}
TESTED = ('board_checks', 'firmware_tests', 'working_day')             # records about programs: "final parts" would say nothing here
ONE, SIDE = .44, .53                                                   # width of a chart, and of the text beside a single chart
PAGE = 170.0                                                           # width of the text of the data book, mm


def put(name, t):
    core.write(os.path.join(DOC, *name.split('/')), NOTE + t)


# ================================================================ text for LaTeX
SIGN = {'\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '$': r'\$', '&': r'\&', '#': r'\#', '%': r'\%', '_': r'\_', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}', '<': r'\textless{}', '>': r'\textgreater{}', '|': r'\textbar{}',
        '\u2212': r'\textminus{}', '\u00b0': r'\textdegree{}', '\u00b1': r'\textpm{}', '\u00d7': r'\texttimes{}', '\u00b7': r'\textperiodcentered{}', '\u00b5': r'\textmu{}', '\u03bc': r'\textmu{}', '\u2264': r'$\leq$', '\u2265': r'$\geq$', '\u00b2': r'\textsuperscript{2}',
        '\u00b3': r'\textsuperscript{3}', '\u00d8': r'\O{}', '\u00f8': r'\o{}', '\u2192': r'$\rightarrow$', '\u00a0': '~', '\u2009': r'\,', '\u202f': r'\,', '\u2013': '--', '\u03a9': r'$\Omega$', '\u2248': r'$\approx$', '\u221a': r'$\surd$', '\u2019': "'", '\u201c': '``', '\u201d': "''", '\u00bd': r'\textonehalf{}', '\u2300': r'\O{}', '\u2205': r'\O{}'}
odd = set()


def esc(t):
    t = str(t)
    out = ''.join(SIGN.get(c, c) for c in t)
    odd.update(c for c in out if ord(c) > 255)
    out = re.sub(r'"([^"]*)"', r"``\1''", out)
    return re.sub(r'(?<=\d) (?=(?:mm|N|MPa|A|V|W|s|ms|kg|g|\\%|\\textdegree|mm/s)(?![\w]))', '~', out)      # a number stays with its unit


TOKEN = re.compile(r'\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|`([^`]+)`|<br>')


def tex(t, links=True):
    """the few marks that the texts of the records use: links, bold, code, line break"""
    out, at = [], 0
    for m in TOKEN.finditer(str(t)):
        out.append(esc(str(t)[at:m.start()]))
        at = m.end()
        if m[1]:
            u = m[2]
            u = u if u.startswith('http') else None if u.startswith('#') or u.startswith('docs/results/') else WEB + u
            out.append(r'\href{%s}{%s}' % (u.replace('%', r'\%').replace('#', r'\#'), esc(m[1])) if u and links else esc(m[1]))
        elif m[3]:
            out.append(r'\textbf{%s}' % tex(m[3], links))
        elif m[4]:
            out.append(r'\cmd{%s}' % m[4].replace('%', r'\%').replace('#', r'\#'))
        else:
            out.append(r'\newline ' if links is None else '. ')
    return re.sub(r'\.\s*\. ', '. ', ''.join(out + [esc(str(t)[at:])]))


def paragraphs(t):
    """a text with empty lines, lists and quotes"""
    L, items = [], []

    def close():
        if items:
            L.append('\\begin{itemize}\n' + '\n'.join(r'\item ' + q for q in items) + '\n\\end{itemize}')
            items.clear()
    for q in t.strip().split('\n'):
        q = q.strip()
        if q.startswith('- '):
            items.append(tex(q[2:]))
        elif q:
            close()
            L.append(tex(q))
    close()
    return '\n\n'.join(L)


# ================================================================ tables
def longest_word(t):
    return max((len(w) for w in re.split(r'[\s/_\-]+', plain(t))), default=0)


def plain(t):
    return TOKEN.sub(lambda m: m[1] or m[3] or m[4] or ' ', str(t))


def widths(head, rows, cw, room):
    """width of every column in mm: first the longest word, then the free room goes where it saves the most lines"""
    n = len(head)
    L = [[len(plain(r[i])) for r in rows] for i in range(n)]
    low = [max([longest_word(head[i]) * 1.12] + [min(longest_word(r[i]), 24) for r in rows]) * cw + .8 for i in range(n)]
    full = [max([len(plain(r[i])) for r in rows] + [longest_word(head[i]) * 1.12]) * cw + .8 for i in range(n)]
    w = [b if b <= 17 * cw else min(max(a, 9), b) for a, b in zip(low, full)]            # a short column never wraps
    if sum(w) > room:
        w = [min(max(a, 6), b) for a, b in zip(low, full)]
    free = room - sum(w)
    lines = lambda i, x: [max(1, math.ceil(v * cw * 1.06 / x)) for v in L[i]]
    now = [lines(i, w[i]) for i in range(n)]
    H = lambda q: sum(max(c) for c in zip(*q)) if rows else 0
    step = 2.0
    while free >= step:
        best, h0 = None, H(now)
        for i in range(n):
            if w[i] >= full[i]:
                continue
            for k in (1, 3, 7):                                        # a single step often saves nothing, a larger one does
                d = min(k * step, free, full[i] - w[i] + .1)
                q = now[:i] + [lines(i, w[i] + d)] + now[i + 1:]
                gain = (h0 - H(q)) / d
                if best is None or gain > best[0]:
                    best = (gain, i, d, q)
        if best is None:
            break
        if best[0] <= 0:                                               # nothing gets shorter: help the column with the longest text
            i = max((i for i in range(n) if w[i] < full[i]), key=lambda i: full[i] / w[i])
            d = min(step, full[i] - w[i] + .1)
            best = (0, i, d, now[:i] + [lines(i, w[i] + d)] + now[i + 1:])
        w[best[1]] += best[2]
        now, free = best[3], free - best[2]
    return w, free


NUMBER = re.compile(r'[-+\u2212<]?[\d.,]*( ?%)?')


def small(title, head, rows, label, state):
    """(LaTeX, height in mm) of a table that fits into half the width of the page, or None. It never breaks over a page"""
    rows = [[re.sub(r'^OLGA (Link|Rail)$', r'\1', str(v)) for v in r] for r in rows]
    keep = [i for i in range(len(head)) if any(r[i].strip() for r in rows)]
    head, rows = [head[i] for i in keep], [[r[i] for i in keep] for r in rows]
    n, cw, sep = len(head), 1.27, 3
    if len(rows) > 16 or n > 7:
        return None
    w, free = widths(head, rows, cw, 81 - (n - 1) * 2 * sep * .3515)
    if free < -.5 or any(w[i] < 6 for i in range(n) if max(len(plain(r[i])) for r in rows) > 5):
        return None
    tall = [max(math.ceil(len(plain(r[i])) * cw * 1.06 / w[i]) for i in range(n)) for r in rows]
    if sum(tall) > 1.7 * len(rows) + 2:
        return None
    num = [all(NUMBER.fullmatch(r[i].strip()) for r in rows) for i in range(n)]
    cell = lambda v, j: tex(v, False).replace('-', r'\textminus{}', 1) if num[j] and v.startswith('-') else tex(v, False)
    top = max(math.ceil(len(h) * cw * 1.2 / w[i]) for i, h in enumerate(head))
    L = [r'\captionof{table}{%s %s}%s' % (esc(title.rstrip('.') + '.'), state, r'\label{%s}' % label), r'{\sffamily\scriptsize\setlength{\tabcolsep}{%dpt}\begin{tabular}{@{}%s@{}}' % (sep, ''.join(('R' if num[i] else 'L') + '{%.1fmm}' % w[i] for i in range(n))),
         r'\toprule', ' & '.join(r'\textbf{%s}' % tex(h, False) for h in head) + r'\\', r'\midrule', *(' & '.join(cell(v, j) for j, v in enumerate(r)) + r'\\' for r in rows), r'\bottomrule\end{tabular}}']
    return '\n'.join(L), 12 + 3.3 * (sum(tall) + top)


def table(title, head, rows, label='', state='', most=None, rest='', lines=False):
    """a long table that may break over pages. When the first column repeats long texts, they become lines between the rows"""
    rows = [[re.sub(r'^OLGA (Link|Rail)$', r'\1', str(v)) for v in r] for r in rows]
    cut = ''
    if most and len(rows) > most:
        cut = f' The first {most} of {len(rows)} rows.' + (f' {rest}' if rest else '')
        rows = rows[:most]
    keep = [i for i in range(len(head)) if any(r[i].strip() for r in rows)]                                             # no empty columns
    head, rows = [head[i] for i in keep], [[r[i] for i in keep] for r in rows]
    group = None
    firsts = [r[0] for r in rows]
    if lines or len(head) > 3 and max(map(len, firsts), default=0) > 26 and sum(a != b for a, b in zip(firsts, [None] + firsts)) < .7 * len(rows):
        group, title_ = firsts, head[0]
        head, rows = head[1:], [r[1:] for r in rows]
    n = len(head)
    num = [bool(rows) and all(NUMBER.fullmatch(r[i].strip()) for r in rows) for i in range(n)]
    for size, cw, sep in ((r'\footnotesize', 1.46, 4.5), (r'\scriptsize', 1.27, 3.5), (r'\tiny', 1.0, 3))[len(rows) > 14:]:
        room = PAGE - (n - 1) * 2 * sep * .3515
        w, free = widths(head, rows, cw, room)
        if free >= -.5:
            break
    else:
        w = [x * room / sum(w) for x in w]
    wide = sum(w) + (n + 1) * 2 * sep * .3515
    k = int((PAGE + 1) // wide) if not group and len(rows) > 12 else 1
    if k > 1:                                                          # a narrow, long table stands in two or more columns
        k = min(k, 3)
        m = -(-len(rows) // k)
        rows = [sum((rows[i + j * m] if i + j * m < len(rows) else [''] * n for j in range(k)), []) for i in range(m)]
        head, w, num, n = head * k, w * k, num * k, n * k
    many = any(len(plain(r[i])) * cw * 1.06 > w[i] for r in rows for i in range(n))
    spec = ''.join((r'@{\hspace{8mm}}' if k > 1 and i and i % (n // k) == 0 else '') + ('R' if num[i] else 'L') + '{%.1fmm}' % w[i] for i in range(n))
    top = ' & '.join(r'\textbf{%s}' % tex(h, False) for h in head) + r'\\'
    L = [r'\par\Needspace{%d\baselineskip}' % min(len(rows) + 5, 14), r'{\sffamily%s\setlength{\tabcolsep}{%.1fpt}' % (size, sep), r'\begin{longtable}{@{}%s@{}}' % spec, r'\caption{%s%s%s}' % (esc(title.rstrip('.') + '.'), esc(cut), (' ' + state) if state else '') + (r'\label{%s}' % label if label else '') + r'\\', r'\toprule', top, r'\midrule', r'\endfirsthead',
         r'\toprule', top, r'\midrule', r'\endhead', r'\midrule\multicolumn{%d}{r@{}}{\itshape goes on}\\' % n, r'\endfoot', r'\bottomrule', r'\endlastfoot']
    was = None
    for i, r in enumerate(rows):
        if group and group[i] != was:
            was = group[i]
            L.append((r'\addlinespace[3pt]' if i else '') + r'\multicolumn{%d}{@{}L{%.1fmm}@{}}{\textbf{%s}}\\*' % (n, sum(w) + (n - 1) * 2 * sep * .3515 - .5, tex(was, False)))
        L.append(' & '.join(tex(v, False).replace('-', r'\textminus{}', 1) if num[j] and v.startswith('-') else tex(v, False) for j, v in enumerate(r)) + r'\\' + ('[1.2pt]' if many and not group else ''))
    return '\n'.join(L + [r'\end{longtable}}']) + '\n'


# ================================================================ numbers
def shown(v, digits):
    return f'{v:,.{digits}f}'


def numbers(Ms):
    N = json.load(open(os.path.join(HERE, 'numbers.json'), encoding='utf8'))
    L = {k: shown(q['value'], q['digits']) for k, q in N.items() if isinstance(q['value'], (int, float))}
    every = [r for g, M in Ms.items() for r in core.facts(g, M)['records']]
    st = [r['state'] for r in every]
    T = json.load(open(os.path.join(ROOT, 'dev', 'tests', 'software_tests.json'), encoding='utf8'))
    s = T['software']
    by = lambda g: sum(q['passed'] for q in s['suites'] if q['group'].startswith(g))
    L |= {'records.all': len(st), 'records.final': st.count(core.FINAL), 'records.open': len(st) - st.count(core.FINAL),
          'tests.all': s['passed'], 'tests.failed': s['failed'], 'tests.firmware': by('firmware'), 'tests.programs': by('PC'), 'tests.board': T['board']['checks'], 'tests.board_failed': T['board']['failed'],
          'doc.date': (lambda d: f'{d.day} {d.strftime("%B %Y")}')(datetime.date.fromisoformat(max(c.states[h].date or '' for M in Ms.values() for c in M.CAMPAIGNS for h in c.states)))}
    for q in json.load(open(core.path('dev/simulation/mujoco/results/trial_leaning/summary.json'), encoding='utf8'))['lines']:
        k = f'trial.{q["hand"]}_{q["container"]}_{q["finger_mm"]}_{q["lean"]}'
        L |= {k + '_percent': f'{q["pct"]:.0f}', k + '_moved': q['moved'], k + '_of': q['of'], k + '_runs': q['runs']}
    for h in ('link', 'rail', 'iris'):
        for b in ('shallow', 'deep') + (('tray',) if h != 'link' else ()):
            q = json.load(open(core.path(f'dev/simulation/mujoco/results/{h}/{b}/summary.json'), encoding='utf8'))
            L |= {f'pick.{h}_{b}_moved': q['parts_moved']['good'], f'pick.{h}_{b}_of': q['parts_moved']['of'], f'pick.{h}_{b}_grips_good': q['pick_attempts']['good'], f'pick.{h}_{b}_grips': q['pick_attempts']['of']}
    state = {}
    for M in Ms.values():
        for c in M.CAMPAIGNS:
            state[c.key] = state_of(c)
    L_ = [r'\expandafter\def\csname olga@state@%s\endcsname{%s}' % q for q in state.items()] + [r'\providecommand{\stateof}[1]{\csname olga@state@#1\endcsname}']
    put('numbers.tex', '% \\val{key} prints a number. Sources: dev/tools/numbers.json names the file of each one\n' + '\n'.join(r'\olgadef{%s}{%s}' % (k, esc(v)) for k, v in L.items()) + '\n% \\stateof{record} prints how fresh the data of a record is\n' + '\n'.join(L_) + '\n')
    print(f'docs/report/numbers.tex: {len(L)} numbers')


# ================================================================ charts and records
def draw(ch, tag):
    from results import style
    T = style.Theme('light', tag)
    T.surface, T.zone, T.edge, T.grid = '#ffffff', '#efece5', '#dedbd3', '#e6e3dc'
    with T.on():
        import matplotlib
        with matplotlib.rc_context({'pdf.fonttype': 42}):
            fig = ch.draw(T)
            w, h = fig.get_size_inches()
            fig.savefig(os.path.join(FIG, f'data_{ch.name}.pdf'), metadata={'CreationDate': None, 'Creator': None, 'Producer': None})
    return h / w


def state_of(c):
    q = {s.word for h, s in c.states.items()}
    if c.key in TESTED and q == {core.FINAL}:
        return r'\statetested'
    if c.key == 'fea_check' or c.key == 'finger_model_check':
        return r'\statetested' if q == {core.FINAL} else STATE[next(iter(q))]
    if len(q) == 1:
        return STATE[q.pop()]
    return ', '.join(f'{core.HAND[h]}: {STATE[s.word]}' for h, s in c.states.items())


ALL = 'The data file has all of them.'
MOST = {('strength_rail', 1): (8, ALL), ('strength_link', 1): (10, ALL), ('strength_iris', 1): (10, ALL), ('joint_fit', 1): (18, 'All joints: the files in bom/fit.'), ('made_parts', 0): (24, ALL), ('link_spring_and_cam', 0): (10, ALL), ('rail_gear_and_springs', 0): (10, ALL),
        ('rail_closed_stop', 0): (24, ALL), ('rail_closed_stop', 1): (10, ALL), ('finger_model_check', 0): (22, 'The failed ones come first. ' + ALL)}


def order(c, i, rows):
    """the worst rows first, where only a part of a table is shown"""
    say_ = lambda r: ' '.join(map(str, r))
    if c.key.startswith('strength_') and i == 0:
        by = {}
        for r in rows:
            by.setdefault(r[0], []).append(r)
        low = lambda r: float((re.findall(r'[\d.]+', str(r[-1])) or ['99'])[0])
        return [r for q in by.values() for r in sorted(q, key=low)[:3]]
    if (c.key, i) == ('joint_fit', 1):
        return sorted(rows, key=lambda r: 'wrong' not in say_(r).lower())
    if (c.key, i) == ('finger_model_check', 0):
        return sorted(rows, key=lambda r: 'FAIL' not in say_(r).upper())
    if (c.key, i) == ('made_parts', 0):
        last = lambda r: max([float(x[0]) for x in [re.findall(r'[\d.]+', str(v)) for v in r if str(v).strip().endswith('%')] if x] or [0])
        return sorted(rows, key=lambda r: -last(r))
    return rows


def merged(T):
    """tables with the same checks, one for each hand, become one"""
    H = [next((h for h in ('link', 'rail', 'iris') if core.HAND[h] in t[0]), '') for t in T]
    if len(T) < 2 or len(set(H)) != len(T) or '' in H or any(t[1] != T[0][1] for t in T) or T[0][1][:2] != ['Check', 'Value']:
        return T
    Q = [{r[0]: r for r in t[2]} for t in T]
    rows = []
    for k in dict.fromkeys(k for q in Q for k in q):
        have = [q[k] for q in Q if k in q]
        rows.append((k, *(q[k][1] if k in q else '' for q in Q), *have[0][2:4], ', '.join(dict.fromkeys(str(r[4]) for r in have))))
    return [('All checks of the hands', ['Check', *(core.HAND[h] for h in H), 'Unit', 'Limit', 'Result'], rows)]


def first(alt):
    """the first sentence of the text of a chart. The numbers themselves stand in the chart and in the table"""
    q, *more = re.split(r'(?<=[a-z%)\d])\. (?=[A-Za-z])', alt.strip())
    while len(q) < 34 and more:
        q += '. ' + more.pop(0)
    q = q.split('; ')[0]
    return (q.split(': ')[0] if len(q) > 170 and ': ' in q else q).rstrip('.') + '.'


def figures(c, charts, st):
    """two charts beside each other"""
    out, Q, tall = [], [], []
    for ch in charts:
        Q.append((ch, draw(ch, c.tag())))
    k = 0
    while k < len(Q):
        pair = Q[k:k + 2]
        tall.append(max(h for _, h in pair) * ONE * PAGE + 14)
        one = lambda ch, w: (r'\begin{minipage}[t]{%s\textwidth}\vspace{0pt}\centering\includegraphics[width=\linewidth]{data_%s}\captionof{figure}{%s %s}\label{fig:%s}\end{minipage}' % (w, ch.name, esc(first(ch.alt)), st, ch.name))
        out.append('\\noindent' + '\\hspace{.05\\textwidth}\n'.join(one(ch, ONE) for ch, _ in pair) + ('' if len(pair) > 1 else '\\hfill\n%BESIDE%') + '\n\\par\\vspace{6pt}\n')
        k += 2
    return '\n'.join(out), tall[0]


def record(c):
    """(text of the record, small tables, long tables). The tables go to the last chapter, except the small ones that fit beside the chart"""
    st = state_of(c)
    L = [r'\par\Needspace{NEEDmm}', r'\subsection{%s}\label{rec:%s}' % (esc(c.question), c.key), '']
    if not c.hands():
        return '\n'.join(L + [st + '\n']).replace('NEEDmm', '30mm', 1), [], []
    answer = tex(c.answer(c)) if c.answer else ''
    L += [r'\textbf{Answer:} %s. \hfill\mbox{}\quad %s' % (answer[0].upper() + answer[1:].rstrip('.'), st) if answer else st, '']
    text = [q for q in (paragraphs(c.meaning(c)) if c.meaning else '').split('\n\n') if q]
    trust = core.say_(c, c.trust)
    if trust:
        text += [r'\textit{How far to trust it.} ' + tex(trust)]
    how = [(n, core.say_(c, v)) for n, v in (('Loaded or changed', c.loaded), ('Settings', c.settings), ('Runs', c.runs))]
    why = [f'{core.HAND[h]}: {s.why}' if len(c.data) > 1 and h else s.why for h, s in c.states.items() if s.why]
    how += [('Note on the state', ' '.join(why))] if why else []
    tables = list(merged(c.tables(c))) if c.tables else []
    dates = sorted({s.date for s in c.states.values() if s.date})
    how += [('Date of the data', ', '.join(dates))] if dates else []
    text += [r'{\footnotesize\color{osoft}' + ' '.join(r'\textit{%s:} %s.' % (n, tex(core.minus(v)).rstrip('. ')) for n, v in how if v) + (r' \textit{All numbers:} \cref{%s}.' % ','.join(f'tab:{c.key}_{i}' for i in range(len(tables))) if tables else '') + '}']
    charts = c.charts(c) if c.charts else []
    T, few = [], []                                                    # the tables: long ones, and those that fit into half the width
    for i, (title, head, rows) in enumerate(tables):
        most, rest = MOST.get((c.key, i), (None, ''))
        rows = order(c, i, rows)
        if c.key.startswith('strength_') and i == 0:
            title = 'The weakest places of every load, three at most. ' + ALL
        title = re.sub(r'^All numbers of the charts?', c.question.rstrip('?') + ': all numbers', title)
        label = f'tab:{c.key}_{i}'
        q = small(title + (f'. The first {most} of {len(rows)} rows. {rest}' if most and len(rows) > most else ''), head, rows[:most], label, st)
        few += [q] if q else []
        T += [] if q else [table(title, head, rows, label, st, most, rest)]
    if len(charts) % 2:                                                # beside a single chart stand text and small tables, as much as there is room
        ch = charts[-1]
        tall, beside, used = ONE * PAGE * draw(ch, c.tag()) + 12, [], 0
        while text and len(charts) == 1:
            n = len(re.sub(r'\\[a-z]+(\{http[^}]*\})?|[{}]', '', text[0]))
            high = (n / 64 * 3.6 if text[0].startswith(r'{\footnotesize') else n / 52 * 4.5) + 6 + 3 * text[0].count(r'\item')
            if used + high > tall + 12:
                break
            used += high
            beside.append(text.pop(0))
        while few and used + few[0][1] < tall + 14:
            used += few[0][1]
            beside.append(few.pop(0)[0])
        q, need = figures(c, charts, st)
        L += [q.replace('%BESIDE%', r'\begin{minipage}[t]{SIDE\textwidth}'.replace('SIDE', str(SIDE)) + r'\vspace{0pt}\setlength{\parskip}{5pt}\raggedright' + '\n' + '\n\n'.join(beside) + '\n' + r'\end{minipage}')]
    elif charts:
        q, need = figures(c, charts, st)
        L += [q]
    L += ['\n\n'.join(text), '']
    return '\n'.join(L).replace('NEEDmm', f'{min(need, 190) + 26:.0f}mm' if charts else '40mm', 1), few, T


def pairs(few):
    """small tables two by two, those of nearly the same height beside each other"""
    few, L = list(few), []
    while few:
        a = few.pop(0)
        b = min(few[:6], key=lambda q: abs(q[1] - a[1]), default=None)
        if b:
            few.remove(b)
        L.append(r'\noindent' + '\\hfill\n'.join(r'\begin{minipage}[t]{.485\textwidth}\vspace{0pt}' + '\n' + q[0] + '\n' + r'\end{minipage}' for q in (a, b) if q) + '\n\\par\\vspace{8pt}\n')
    return '\n'.join(L)


def records(Ms):
    n = 0
    for g, M in Ms.items():
        few, T = [], []
        for c in M.CAMPAIGNS:
            q = record(c)
            put(f'fig/data_rec_{c.key}.tex', q[0])
            few += q[1]
            T += q[2]
            n += 1
        put(f'fig/data_num_{g}.tex', '\n'.join(T) + '\n' + pairs(few))
        put(f'fig/data_intro_{g}.tex', paragraphs('\n'.join(q for q in M.INTRO.split('## Not run yet')[0].split('\n') if not q.startswith('|'))) + '\n')
    print(f'{n} records with their charts and tables')


# ================================================================ tables for the whole book
def overview(Ms):
    rows = []
    for g, M in Ms.items():
        for r, c in zip(core.facts(g, M)['records'], M.CAMPAIGNS):
            rows.append((M.TITLE, r['question'], r['answer'][:1].upper() + r['answer'][1:], r['state'], c.key))
    q = table('All records, their answer and the state of their data', ['Chapter', 'Question', 'Answer, calculated or simulated', 'State'], [r[:4] for r in rows], 'tab:overview', lines=True)
    put('fig/data_tab_overview.tex', q)


def commands(Ms):
    by = {}
    for M in Ms.values():
        for c in M.CAMPAIGNS:
            q = [c.command] if isinstance(c.command, str) else c.command
            by.setdefault('<br>'.join(f'`{x}`' if x.startswith('python ') else x for x in q), []).append(c.question)
    rows = [(' '.join(v), k) for k, v in by.items()]
    put('fig/data_tab_commands.tex', table('The command that makes each result again', ['Question', 'Command, from the main folder of the repository'], rows, 'tab:commands'))
    seen = {}
    for M in Ms.values():
        for c in M.CAMPAIGNS:
            for q in c.data.values():
                for f in q:
                    seen.setdefault(f, []).append(c.question)
    by, rows = {}, []
    for f in seen:
        by.setdefault(os.path.dirname(f), []).append(os.path.basename(f))
    for d, F in sorted(by.items()):
        rows.append((d + '/', ', '.join(sorted(F)), f'{sum(os.path.getsize(core.path(d + "/" + f)) for f in F if os.path.exists(core.path(d + "/" + f))) / 1000:,.0f} kB'))
    put('fig/data_tab_files.tex', table('Data files behind the records', ['Folder', 'Files', 'Size'], rows, 'tab:files'))


KIND = {'text': 'from a text', 'calculated': 'calculated', 'simulated': 'simulated', 'maker': 'from the maker'}


def bench():
    E = json.load(open(os.path.join(ROOT, 'dev', 'tests', 'expected.json'), encoding='utf8'))
    t = core.text('dev/tests/README.md')
    t = t[t.index('## All tests, in this order'):]
    rows = [[re.sub(r'\*\*', '', x.strip()) for x in q.strip('|').split('|')] for q in t.split('\n') if re.match(r'\| \**T\d\d', q)]
    rows.sort(key=lambda r: r[0])
    put('fig/data_tab_tests.tex', table(f'The bench tests {rows[0][0]} to {rows[-1][0]}. The times are guesses', ['Test', 'What', 'Time'], [r[:3] for r in rows], 'tab:tests', r'\stateplanned'))

    def cell(q):
        if q.get('value') is None:
            return 'not measured' if q.get('source') == 'not measured with this hand' else 'not known'
        return f'{q["value"]:g}' + (f' \u00b1 {q["accept"]:g}' if q.get('accept') is not None else '')

    def stop(q, w):
        s = q.get('stop')
        return '' if s is None else f'outside {s[0]:g} to {s[1]:g}' if isinstance(s, list) else f'{w} {s:g}'
    unit = lambda u: {'C': '\u00b0C'}.get(u, u)
    hands, rows = ('link', 'rail', 'iris'), []
    for v in sorted(E['values'].values(), key=lambda v: v['test']):
        have = {h: v[h] for h in hands if isinstance(v.get(h), dict)}
        by = {}                                                        # the limits at which the test stops, hands with the same one together
        for h, q in have.items():
            by.setdefault(stop(q, v.get('stop_if', '')), []).append(core.HAND[h].replace('OLGA ', ''))
        say_ = next(iter(by), '') if len(by) < 2 else ', '.join(f'{" and ".join(H)} {s or "no limit"}' for s, H in by.items())
        kind = next((q.get('kind') for q in have.values() if q.get('kind')), '')
        rows.append((v['test'], v['text'], unit(v['unit']), *(cell(have[h]) if h in have else '' for h in hands), say_, KIND.get(kind, kind)))
    put('fig/data_tab_expected.tex', table('Expected values of the bench tests, with the distance that still counts as the same, and the limit where the test stops', ['Test', 'What is measured', 'Unit', *(core.HAND[h] for h in hands), 'Stop', 'Value is'], rows, 'tab:expected', r'\stateplanned'))
    rows = []
    for k, q in E['checks'].items():
        for x in q:
            lo, hi = x['low'], x['high']
            want = 'yes' if x['unit'] == '1 = yes' else f'{lo:g}' if lo == hi and lo is not None else f'{lo:g} to {hi:g}' if None not in (lo, hi) else f'at least {lo:g}' if lo is not None else f'at most {hi:g}' if hi is not None else 'write it down'
            rows.append((k, x['item'], want, '' if x['unit'] == '1 = yes' else unit(x['unit']), ', '.join(core.HAND[h].replace('OLGA ', '') for h in hands if h in x.get('only', hands) and h not in x.get('not_for', ())) if x.get('only') or x.get('not_for') else 'all'))
    put('fig/data_tab_checks.tex', table('Checks with a fixed good range: before the build, motor alone, board and first run', ['Test', 'Check', 'Good', 'Unit', 'Hand'], rows, 'tab:checks', r'\stateplanned'))


CHAR = dict(flatness='flatness', perpendicularity='perpendicularity', parallelism='parallelism', position='position', profile='profile of a surface', circular_runout='circular runout', total_runout='total runout', angularity='angularity')


def gdt():
    rows, base = [], []
    for h in ('link', 'rail', 'iris'):
        s = importlib.util.spec_from_file_location(f'gdt_{h}', core.path(f'mechanical/{h}/gdt_metal.py'))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        for part, G in m.GDT.items():
            name = f'{core.HAND[h]}, {part}'
            letter = {str(d['on']): d['letter'] for d in G['datums']}
            base += [(name, d['letter'], d['what'], d['how']) for d in G['datums']]
            for f in G['frames']:
                kind, *more = f['on']
                n = f.get('n') or (len(more[0]) if kind.endswith('s') and isinstance(more[0], list) else 1)
                what = f'{n} {kind if kind.endswith("s") else kind + "s"}' if n > 1 else kind.rstrip('s') if kind != 'shaft' else 'round boss'
                if str(f['on']) in letter:
                    what += f', datum {letter[str(f["on"])]}'
                size = f.get('size') or (f'{more[1]:g}' if len(more) > 1 and isinstance(more[1], (int, float)) else '')
                for q in [f] + ([f['also']] if f.get('also') else []):
                    rows.append((name, what if q is f else 'the same', size if q is f else '', CHAR.get(q['char'], q['char'].replace('_', ' ')), f'{q["zone"]:g}', ' '.join(q.get('refs', [])), f.get('note', '') if q is f else ''))
    put('fig/data_tab_gdt.tex', table('Geometric tolerances of the metal parts after ASME Y14.5-2018, zones in mm', ['Part', 'Feature', 'Size', 'Tolerance', 'Zone', 'Datums', 'Note'], rows, 'tab:gdt', r'\statefinal'))
    put('fig/data_tab_datums.tex', table('Datums of the metal parts', ['Part', 'Datum', 'What it is', 'How to set it up at home'], base, 'tab:datums', r'\statefinal'))


def key_numbers():
    N = json.load(open(os.path.join(HERE, 'numbers.json'), encoding='utf8'))
    f = lambda k: shown(N[k]['value'], N[k]['digits']) if k in N else ''
    ROW = [('Opening', '0 to {opening_mm} mm'), ('Grip on each finger that may last for hours', '{hours_low_N} to {hours_high_N} N'), ('Short grip on each finger', '{grip_short_low_N} to {grip_short_high_N} N'), ('Widest part that the motor grips', '{grip_wide_mm} mm'),
           ('Springs alone, closed and open', '{springs_closed_N} and {springs_open_N} N'), ('Mass with motor, board and fingers', '{mass_kg} kg'), ('Width closed, at 60 mm, open', '{width_closed_mm}, {width_60_mm}, {width_open_mm} mm'),
           ('Flange to fingertip, closed and open', '{tip_closed_mm} and {tip_open_mm} mm'), ('Turn of the motor, closed to open', '{motor_turn_deg}\u00b0'), ('Play at a fingertip while the springs press', '{play_mm} to {play_high_mm} mm'), ('Play without the springs', '{play_no_springs_mm} mm'),
           ('Full stroke, open and close', '{open_time_s} and {close_time_s} s'), ('Closing after a power cut, with the brake', '{shut_time_s} s'), ('Printed, metal and bought pieces', '{printed_pieces}, {metal_pieces}, {bought_pieces}'), ('Print time and PET-CF', '{print_h} h, {print_petcf_g} g'),
           ('Parts, everything bought', 'C${cost_all_cad}'), ('Parts, with motor, XIAO and filament at hand', 'C${cost_owner_cad}')]
    fill = lambda t, h: re.sub(r'\{(\w+)\}', lambda m: f(f'{h}.{m[1]}'), t)
    put('fig/data_tab_key.tex', table('Main numbers of the three hands', ['', 'OLGA Link', 'OLGA Rail', 'OLGA Iris'], [(n, *(fill(t, h) for h in ('link', 'rail', 'iris'))) for n, t in ROW], 'tab:key', 'All calculated.'))


# ================================================================ PDF
def compile_(names):
    bad = 0
    for name in names:
        out = tempfile.mkdtemp(prefix='olga_tex_')
        log = os.path.join(out, name + '.log')
        q = ['pdflatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory', out, name + '.tex']
        if shutil.which('bibtex') and os.path.exists(os.path.join(DOC, 'references.bib')) and 'bibliography{' in open(os.path.join(DOC, name + '.tex'), encoding='utf8').read():
            for _ in range(2):                                         # twice, a note in the list of sources may name another source
                subprocess.run(q, cwd=DOC, stdin=subprocess.DEVNULL, capture_output=True)
                subprocess.run(['bibtex', name], cwd=out, stdin=subprocess.DEVNULL, capture_output=True, env=os.environ | {'BIBINPUTS': DOC + os.pathsep, 'BSTINPUTS': DOC + os.pathsep})
        for _ in range(3):                                             # twice for the table of contents, a third time for the widths of the long tables
            r = subprocess.run(q, cwd=DOC, stdin=subprocess.DEVNULL, capture_output=True)
        t = open(log, encoding='latin-1').read() if os.path.exists(log) else ''
        pdf = os.path.join(out, name + '.pdf')
        if r.returncode or not os.path.exists(pdf):
            bad += 1
            print(f'{name}: LaTeX stopped.\n' + '\n'.join(t.split('\n')[-40:]))
        else:
            shutil.copy(pdf, os.path.join(DOC, name + '.pdf'))
            n = re.search(r'Output written on .*?\((\d+) pages?', t, re.S)
            wide = sorted((float(x) for x in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide', t)), reverse=True)
            print(f'{name}.pdf: {n[1] if n else "?"} pages, {os.path.getsize(pdf) / 1e6:.1f} MB, {len(wide)} lines too wide' + (f', the worst by {wide[0]:.0f} pt' if wide else '')
                  + ''.join(f'\n    {x}' for x in sorted(set(re.findall(r'unknown number \S+|Reference `[^\']+\' .*?undefined|Citation `[^\']+\' .*?undefined|File `[^\']+\' not found', t)))))
        shutil.rmtree(out, ignore_errors=True)
    return bad


def main(a):
    os.makedirs(FIG, exist_ok=True)
    if '--pdf' not in a:
        Ms, bad = core.modules()
        if bad:
            return 1
        for M in Ms.values():
            for c in M.CAMPAIGNS:
                c.look()
        numbers(Ms)
        if '--numbers' in a:
            return 0
        with open(os.devnull, 'w') as quiet:
            was, sys.stdout = sys.stdout, quiet                        # the charts were already checked by dev/tools/results.py
            try:
                keep = io.StringIO()
                records(Ms)
            finally:
                sys.stdout = was
        for f in (overview, commands):
            f(Ms)
        bench()
        gdt()
        key_numbers()
        print('charts and tables written' + (f'. Signs that LaTeX may not know: {" ".join(sorted(odd))}' if odd else ''))
        if '--data' in a:
            return 0
    names = ['OLGA_data_book'] + ([] if '--book' in a else [os.path.basename(f)[:-4] for f in glob.glob(os.path.join(DOC, 'OLGA_*.tex')) if 'data_book' not in f])
    return compile_(names)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
