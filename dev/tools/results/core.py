"""Campaigns, their state, the record block, pages, overview and check mode. See __init__.py"""
import ast
import csv
import datetime
import glob
import hashlib
import importlib
import importlib.util
import json
import math
import os
import re
import traceback
from dataclasses import dataclass, field
from typing import Callable

from . import GROUPS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, 'docs', 'results')
IMG = os.path.join(OUT, 'img')
LEDGER = os.path.join(HERE, 'made_with.json')
RECORDS = os.path.join(OUT, 'records.json')                            # the same facts for the website
HAND = {'link': 'OLGA Link', 'rail': 'OLGA Rail', 'iris': 'OLGA Iris', '': ''}
IRIS = {'light': '#842375', 'dark': '#a840a2'}                         # the color of OLGA Iris, purple: T.iris and T.hand['iris'] in every chart. The colors of the other two stand in style.py.
#   Checked against orange and blue on both cards: for normal sight, for red, green and blue blindness, and in gray. No green: green already means "both hands" in the charts of the fingers
FINAL, OLDER, TODO = 'final', 'older parts', 'not run yet'
EARLIER, TRIAL = 'earlier parts and program', 'short trial'            # picking runs before the last change of the hands and of the picking program, and small samples
SHOW = (FINAL, OLDER, EARLIER, TRIAL)                                  # these have data to show. All but FINAL carry a clear mark
TODO_WORDS = 'not run yet'
SAID = {FINAL: 'final', OLDER: 'made with older parts', EARLIER: 'made with earlier parts and an earlier picking program', TRIAL: 'short trial, a small sample with earlier parts', TODO: 'not run yet'}
TAG = {OLDER: 'OLDER PARTS', EARLIER: 'EARLIER PARTS AND PROGRAM', TRIAL: 'SHORT TRIAL, EARLIER PARTS'}      # over the title of a chart
CAREFUL = {OLDER: '**Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.',
           EARLIER: '**Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.',
           TRIAL: '**This is a short trial.** The sample is small, the parts are earlier ones, and the program was tuned on half of these piles.'}
SHOWN = 520                                                            # width of a chart on a page, px. On a phone it shrinks to the screen

SHARED = ['mechanical/common/olga_shared*.py', 'mechanical/common/fingers.py', 'mechanical/common/core_dims.py']
SETS = {                                                               # what a result can depend on. A campaign names the sets
    'link': ['mechanical/link/par*.py'] + SHARED,
    'rail': ['mechanical/rail/par*.py'] + SHARED,
    'iris': ['mechanical/iris/par*.py'] + SHARED,
    'fingers': ['mechanical/common/fingers.py', 'mechanical/common/core_dims.py'],
    'motion_link': ['mechanical/link/motion.json'],
    'motion_rail': ['mechanical/rail/motion.json'],
    'motion_iris': ['mechanical/iris/motion.json'],
    'firmware': ['software/firmware_ak/lib/**/*.h', 'software/firmware_ak/lib/**/*.cpp'],
    'board': ['electrical/olga_board/design/board.py'],
    'scene': ['dev/simulation/mujoco/config/scene.json', 'dev/simulation/mujoco/config/parts.json', 'dev/simulation/mujoco/config/tray.json'],
}
SET_NAME = dict(link='parts of OLGA Link', rail='parts of OLGA Rail', iris='parts of OLGA Iris', fingers='fingers', motion_link='motion.json of OLGA Link', motion_rail='motion.json of OLGA Rail', motion_iris='motion.json of OLGA Iris', firmware='firmware', board='board', scene='bin and parts of the scene')


# ================================================================ files
def path(rel):
    return os.path.join(ROOT, *rel.split('/'))


def text(rel):
    """a text file, always with the same line ends, so that a hash is the same on every computer"""
    with open(path(rel), encoding='utf-8-sig', newline='') as f:
        return f.read().replace('\r\n', '\n')


def write(file, t):
    os.makedirs(os.path.dirname(file), exist_ok=True)
    if os.path.exists(file) and open(file, encoding='utf8', newline='').read().replace('\r\n', '\n') == t:
        return False
    with open(file, 'w', encoding='utf8', newline='\n') as f:
        f.write(t)
    return True


def load(rel):
    """.json as it is, .csv as a list of dicts with numbers where the text is a number"""
    if rel.endswith('.json'):
        return json.loads(text(rel))

    def value(v):
        try:
            return float(v) if v not in (None, '') else v
        except ValueError:
            return v
    return [{k: value(v) for k, v in row.items()} for row in csv.DictReader(text(rel).splitlines())]


def program(rel):
    """a small program of the repository as a module, to ask it for numbers. Only for programs that need numpy at most and end in a second"""
    s = importlib.util.spec_from_file_location('asked_' + sha(rel), path(rel))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def sha(t):
    return hashlib.sha256(t.encode('utf8')).hexdigest()[:12]


def numbers_only(d):
    """without the keys that end in "why" or "note": they hold sentences"""
    return {k: numbers_only(v) for k, v in d.items() if not k.endswith(('why', 'note'))} if isinstance(d, dict) else d


def code(rel):
    """what counts in a part file: no comments, no texts of functions, no notes for the drawings. In a motion.json the sentences that explain a number do not count"""
    if os.path.basename(rel) == 'motion.json':
        return json.dumps(numbers_only(json.loads(text(rel))), sort_keys=True)
    if not rel.endswith('.py'):
        return text(rel)
    tree = ast.parse(text(rel))
    tree.body = [n for n in tree.body if not (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'DRAW' or isinstance(n, ast.Import) and n.names[0].name.startswith('gdt'))]
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(n, False) is not None:
            n.body = n.body[1:] or [ast.Pass()]
    return ast.dump(tree)


def members(name):
    return sorted({os.path.relpath(f, ROOT).replace(os.sep, '/') for p in SETS[name] for f in glob.glob(path(p), recursive=True)})


_seen = {}


def print_of(name):
    """fingerprint of a set of files"""
    if name not in _seen:
        _seen[name] = sha(''.join(f + code(f) for f in members(name)))
    return _seen[name]


def ledger():
    return json.load(open(LEDGER, encoding='utf8')) if os.path.exists(LEDGER) else {}


def note_down(key, entry):
    d = ledger()                                                       # read again: somebody else may run another page at the same time
    d[key] = entry
    write(LEDGER, json.dumps(dict(sorted(d.items())), indent=1, ensure_ascii=False) + '\n')


# ================================================================ campaigns
@dataclass
class State:
    word: str
    why: str = ''
    date: str = ''


def with_iris(draw):
    """gives every chart the color of the third hand, no matter which program makes the Theme"""
    def go(T):
        T.iris = T.hand['iris'] = IRIS[T.mode]
        return draw(T)
    return go


@dataclass
class Chart:
    """name = file name without ending. alt = the result in words, for people who cannot see the chart. draw(T) gives a figure, T is a style.Theme"""
    name: str
    alt: str
    draw: Callable

    def __post_init__(self):
        self.draw = self.draw and with_iris(self.draw)


@dataclass
class Campaign:
    """One test campaign. Texts can be a string or a function f(c). A function is only called when there is data to show."""
    key: str                                   # file name of the record, never change it later
    question: str                              # the ONE question, also the heading
    data: dict                                 # {hand: [files]}, hand is 'link', 'rail', 'iris' or '' for all or none of them
    loaded: object                             # what was loaded or varied
    program: str                               # program, with a link that starts at the main folder of the repository
    command: object                            # makes the data again. A list when it takes more than one command: ['python a.py x', 'python a.py y']
    settings: object = ''                      # loads, openings, limits of the material, seeds
    runs: object = ''                          # how many
    parts: dict = None                         # {hand: (names of SETS)}. Without it: the parts of that hand
    ready: Callable = None                     # f(c, hand) gives '' or (state, reason) when the file is there but is not the final run
    will: str = ''                               # what will be tried, in words without numbers, when loaded is made from the result
    running: dict = field(default_factory=dict)  # {hand: 'a new run is going on'}, shown only as long as the result is old
    why_todo: str = ''                         # when there is no result file at all
    answer: Callable = None                    # f(c): a few words for the overview
    charts: Callable = None                    # f(c): list of Chart
    meaning: Callable = None                   # f(c): first ONE plain sentence for a builder, then more if needed
    trust: object = ''                         # how far to trust it
    tables: Callable = None                    # f(c): list of (title, head, rows), folded in under the chart
    pictures: list = field(default_factory=list)  # [(file from the main folder, alt)]
    more: list = field(default_factory=list)   # [(text, file from the main folder)], links to longer texts
    also: list = field(default_factory=list)   # [(key of another record, file)]: files of another record that this page uses too. That record watches their state
    show_old: bool = True                      # a result of older parts is shown with a clear mark. False hides it
    group: str = ''

    def __post_init__(self):
        self.parts = self.parts if self.parts is not None else {h: (h,) if h else () for h in self.data}
        self.states = {}

    # ---- state
    def fingerprint(self, h):
        return sha(''.join(text(f) for f in self.data[h]))

    def name(self, h):
        return self.key + (f'.{h}' if h and len(self.data) > 1 else '')

    def find_state(self, h, save):
        files = self.data[h]
        gone = [f for f in files if not os.path.exists(path(f))]
        if not files or gone:
            return State(TODO, self.why_todo or 'There is no result file yet.')
        if self.ready:
            q = self.ready(self, h)
            if q:
                return State(*q)
        now, was = {s: print_of(s) for s in self.parts.get(h, ())}, ledger().get(self.name(h))
        data = self.fingerprint(h)
        if not was or was['data'] != data:                             # new data: made with the parts of today, if it is newer than they are
            made = min(os.path.getmtime(path(f)) for f in files)
            late = [s for s in now if max(os.path.getmtime(path(f)) for f in members(s)) > made]
            was = dict(data=data, date=str(datetime.date.fromtimestamp(made)), parts=None if late else now,
                       why=f'The result is older than the last change of: {", ".join(SET_NAME[s] for s in late)}.' if late else '')
            if save:
                note_down(self.name(h), was)
        if was['parts'] is None:
            return State(OLDER, was['why'], was['date'])
        new = [s for s in now if was['parts'].get(s) != now[s]]
        if new:
            return State(OLDER, f'Changed after the run: {", ".join(SET_NAME[s] for s in new)}.', was['date'])
        return State(FINAL, was.get('why', ''), was['date'])

    def look(self, save=False):
        self.states = {h: self.find_state(h, save) for h in self.data}

    def ok(self, h=''):
        """may this hand be shown?"""
        s = self.states.get(h)
        return bool(s) and (s.word == FINAL or self.show_old and s.word in SHOW)

    def hands(self):
        return [h for h in self.data if self.ok(h)]

    def old(self):
        return any(self.states[h].word != FINAL for h in self.hands())

    def mark(self):
        """the state that needs a mark, '' when all is final"""
        return next((self.states[h].word for h in self.hands() if self.states[h].word != FINAL), '')

    def tag(self):
        """words over the title of a chart. Names the hands when not all of them are old"""
        w = self.mark()
        q = [h for h in self.hands() if self.states[h].word == w]
        return (f'{" and ".join(HAND[h] for h in q)}: '.upper() if len(q) < len(self.hands()) else '') + TAG[w] if w else ''

    def get(self, h='', i=0):
        """file number i of this hand. Refuses old data, so no page can show it by accident"""
        if not self.ok(h):
            raise ValueError(f'{self.name(h)} has nothing to show. Ask c.ok("{h}") first, or use c.hands()')
        return load(self.data[h][i])

    def state_words(self):
        w = {s.word for s in self.states.values()}
        return w.pop() if len(w) == 1 else ', '.join(f'{h.title() or "Both"}: {s.word}' for h, s in self.states.items())


# ================================================================ writing
def up(rel):
    """a link from docs/results to a file of the repository"""
    return rel if re.match(r'https?:|#', rel) else '../../' + rel


def relink(t):
    """links in texts are written from the main folder: [strength](dev/simulation/fea/README.md)"""
    return re.sub(r'\]\((?!https?:|#|\.\./)([^)]+)\)', lambda m: f']({up(m[1])})' if not m[1].startswith('docs/results/') else f']({m[1][13:]})', t)


def slug(h):
    return re.sub(r'[^\w\- ]', '', h.strip().lower()).replace(' ', '-')


def say_(c, v):
    return v(c) if callable(v) else v


def down(v, digits=1):
    """a margin is always rounded down"""
    return f'{math.floor(v * 10 ** digits + 1e-6) / 10 ** digits:.{digits}f}'


def signed(v, digits=2, unit=''):
    """a change with its sign. A true minus, and no sign when nothing is left after rounding"""
    t = f'{abs(v):.{digits}f}'
    return ('' if not float(t) else '+' if v > 0 else '\u2212') + t + unit


def minus(t):
    """a true minus in front of numbers"""
    return re.sub(r'(?<![\w.])-(?=\d)', '\u2212', str(t))


def guide(h, n):
    """link to a step of the build guide. The name of the step comes from the guide, so the link stays right"""
    m = re.search(rf'^## (Step {n}: .*)$', text(f'mechanical/{h}/BUILD.md'), re.M)
    return f'[step {n}](mechanical/{h}/BUILD.md' + (f'#{slug(m[1])})' if m else ')')


def ticks(lo, hi, most=6):
    """round numbers for an axis, never 2.5 or 17.5 when 5 and 10 do it"""
    for p in range(-4, 7):
        for s in (1, 2, 5):
            d = s * 10.0 ** p
            q = [round(k * d, 6) for k in range(math.ceil(lo / d - 1e-9), math.floor(hi / d + 1e-9) + 1)]
            if len(q) <= most:
                return q


def listed(q, word='and'):
    q = [str(x) for x in q]
    return q[0] if len(q) == 1 else ', '.join(q[:-1]) + f' {word} ' + q[-1] if q else ''


def table(head, rows):
    cell = lambda v: str(v).replace('|', '/').replace('\n', ' ')
    num = [bool(rows) and all(re.fullmatch(r'[-+\u2212]?[\d.,]*( %)?', cell(r[i])) for r in rows) for i in range(len(head))]
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '|'.join('---:' if n else '---' for n in num) + '|'] + ['| ' + ' | '.join(cell(v) for v in r) + ' |' for r in rows])


def picture(ch):
    """two files, one for the light and one for the dark look of GitHub"""
    alt = ch.alt.replace('"', "'")
    return (f'<p>\n<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="img/{ch.name}_dark.svg">\n'
            f'  <img src="img/{ch.name}_light.svg" width="{SHOWN}" alt="{alt}">\n</picture>\n</p>')


def raw(files):
    """links to the data. Many files become links to their folders, or the line fills a whole page"""
    if len(files) > 8:
        return 'in ' + ', '.join(f'[{"/".join(d.split("/")[-2:])}]({d})' for d in dict.fromkeys(os.path.dirname(f) for f in files))
    names = [f.split('/')[-1] for f in files]
    return ', '.join(f'[{n if names.count(n) == 1 else "/".join(f.split("/")[-3:])}]({f})' for f, n in zip(files, names))


def make_again(command):
    """one command, or a list of commands. Every command gets its own code, so that one line can be copied and works"""
    q = [command] if isinstance(command, str) else command
    return '<br>'.join(f'`{x}`' if x.startswith('python ') else x for x in q)


def state_line(c):
    """one short line. The reasons are in the folded block"""
    one = SAID
    if len({s.word for s in c.states.values()}) == 1:
        t = one[next(iter(c.states.values())).word]
    else:
        t = '. '.join(f'{HAND[h] or "Both"}: {one[s.word]}' for h, s in c.states.items())
    now = [c.running[h] for h, s in c.states.items() if s.word != FINAL and h in c.running]
    return f'State: **{t}.**' + (' ' + ' '.join(now) if now else '')


def record(c):
    """settings, data and command, the same lines for every campaign. Folded in, because most readers want the answer first"""
    st = []
    for h, s in c.states.items():
        t = 'Final.' + ('' if s.why else ' Made with the parts of today.' if c.parts.get(h) else ' Does not depend on the parts.') if s.word == FINAL else SAID[s.word][0].upper() + SAID[s.word][1:] + '.'
        st.append((f'{HAND[h]}: ' if len(c.data) > 1 and h else '') + t + (f' {s.why}' if s.why else ''))
    any_ = bool(c.hands())
    made = [f'{HAND[h] + ": " if len(c.data) > 1 and h else ""}{s.date}' + (f', check number of the parts `{sha("".join(print_of(x) for x in c.parts[h]))[:8]}`' if s.word == FINAL and c.parts.get(h) else '') for h, s in c.states.items() if s.date]
    files = [f for q in c.data.values() for f in q if os.path.exists(path(f))]
    rows = [('What we loaded or changed', c.loaded), ('Settings', c.settings), ('Number of runs', c.runs), ('State', '<br>'.join(st)), ('Result of', '<br>'.join(made)), ('Program', c.program),
            ('Raw data' if any_ or not files else 'Raw data of the older run', raw(files) or 'none yet'), ('Make it again', make_again(c.command))]
    if c.also and any_:
        i = next(i for i, r in enumerate(rows) if r[0].startswith('Raw data'))
        rows[i] = (rows[i][0], rows[i][1] + '<br>Shared with another record: ' + raw([f for _, f in c.also]))
    out = []
    for k, v in rows:
        v = '' if callable(v) and not any_ else say_(c, v)
        if v:
            out.append(f'| **{k}** | {v} |')
    return '<details><summary>Settings, data and command</summary>\n\n| | |\n|---|---|\n' + '\n'.join(out) + '\n\n</details>'


def short_record(c):
    """a record without a result stays short: what will be tried, and the command"""
    files = [f for q in c.data.values() for f in q if os.path.exists(path(f))]
    todo = next((s.why for s in c.states.values() if s.word == TODO and s.why), '') if not files else ''
    t = c.will or ('' if callable(c.loaded) else c.loaded)
    will = f'What {"we try" if files else "will be tried"}: {t[0].lower() + t[1:]}.' if t else ''
    return [q for q in (will + (f' {todo}' if todo and todo != 'There is no result file yet.' else ''), f'Command: {make_again(c.command)}' + (f'. Older run: {raw(files)}' if files else '')) if q.strip()]


def section(c, draw):
    """the order that a reader needs: answer, picture, trust, and at the end how it was made"""
    L = [f'## {c.question}', '', state_line(c), '']
    if not c.hands():
        w = [s.word for s in c.states.values()]
        if OLDER in w:
            L += ['This page shows no number from the older run.', '']
        for q in short_record(c):
            L += [q, '']
        if c.more:
            L += ['More: ' + ', '.join(f'[{t}]({f})' for t, f in c.more) + '.', '']
        return relink('\n'.join(L))
    if not c.charts:
        L += ['**The data is there.** The chart and the text of this record are still to do.', '']
    else:
        if c.old():
            L += ['> ' + CAREFUL[c.mark()], '']
        L += [f'**For a builder:** {c.meaning(c)}', '']
        for ch in c.charts(c):
            if draw:
                draw(ch, c.tag())
            L += [picture(ch), '']
        for f, alt in c.pictures if not c.old() else ():
            L += [f'<p>\n<img src="{up(f)}" width="{SHOWN}" alt="{alt}">\n<br><sub>{alt}</sub>\n</p>', '']
        L += [f'**How far to trust it:** {say_(c, c.trust)}', '']
        for title, head, rows in c.tables(c) if c.tables else ():
            L += [f'<details><summary>{title}</summary>', '', table(head, rows), '', '</details>', '']
    L += [record(c), '']
    if c.more:
        L += ['More: ' + ', '.join(f'[{t}]({f})' for t, f in c.more) + '.', '']
    return relink('\n'.join(L))


def made_from(c):
    return ' '.join(f'{c.name(h)}={c.fingerprint(h) if c.data[h] and all(os.path.exists(path(f)) for f in c.data[h]) else "none"}:{s.word.replace(" ", "_")}' for h, s in c.states.items())


STAMP = re.compile(r'<!-- made from (.*?) -->')
BODY = re.compile(r'<!-- text (\w+) -->\n?$')
STATUS = '> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.'


def page(name, M, draw):
    C = M.CAMPAIGNS
    L = ['<!-- written by python dev/tools/results.py, do not edit by hand -->', f'# {M.TITLE}', '', STATUS, '', '[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)', '', relink(M.INTRO.strip()), '']
    if len(C) > 1:
        L += [table(['Question', 'State'], [(f'[{c.question}](#{slug(c.question)})', c.state_words()) for c in C]), '']
    for c in C:
        L += [f'<!-- made from {made_from(c)} -->', section(c, draw)]
    t = '\n'.join(L).rstrip() + '\n\n'
    return t + f'<!-- text {sha(t)} -->\n'


def facts(name, M):
    out = []
    for c in M.CAMPAIGNS:
        done = bool(c.hands() and c.charts)
        out.append(dict(key=c.key, group=name, page=f'docs/results/{name}.md', anchor=slug(c.question), question=c.question, state=c.state_words(), states={h or 'both': s.word for h, s in c.states.items()},
                        answer=c.answer(c) if done and c.answer else TODO_WORDS if not c.hands() else 'record still to do', older=done and c.old(),
                        charts=[dict(light=f'docs/results/img/{q.name}_light.svg', dark=f'docs/results/img/{q.name}_dark.svg', alt=q.alt) for q in (c.charts(c) if done else ())]))
    return dict(title=M.TITLE, records=out)


INTRO = """Every calculation and every simulation of the three hands has a record here. A record begins with the answer for a builder and a chart. Then it says how far to trust it. The settings, the raw data and the command are folded in below. OLGA Link is always orange, OLGA Rail always blue, OLGA Iris always purple."""

WORDS = """## Words

| Word | Meaning |
|---|---|
| final | made with the parts of today |
| older parts | a part has changed since the run. The numbers are shown with a clear mark |
| earlier parts and program | picking runs from before the last change of the hands and of the picking program |
| short trial | a small sample. Good for an idea, not for a decision |
| not run yet | there is no result |
| margin | allowed stress divided by the calculated stress. Above 1 is inside our limit. We round it down |
| stress, MPa | how hard the material is loaded, 1 MPa is 1 N on each square millimeter |
| across the layers | the direction in which a print splits easily. It carries about half as much |
| von Mises | one number for a load from many directions, used for metal |
| N m | how hard the motor turns. 1 N m is 1 N on a lever of 1 m |
| creep | plastic gives way slowly under a load that stays for hours |
| finite elements | the computer cuts a part into small blocks and calculates how they bend |
| random hands | the computer builds a hand many times, each time with other small errors in its parts |"""

KEY_CHARTS = ('round_marks', 'round_centre', 'strength_rail_daily', 'three_hands_hours', 'three_hands_80', 'thin_tube', 'play', 'picking_moved', 'picking_lean')      # shown at the top of the overview, as long as their records have a result


def overview(F):
    every = [r for g in F.values() for r in g['records']]
    n = [r['state'] for r in every]
    todo = n.count(TODO_WORDS)
    img = {q['light'].split('/')[-1].removesuffix('_light.svg'): (q, g, r) for g, d in F.items() for r in d['records'] for q in r['charts']}
    L = ['<!-- written by python dev/tools/results.py, do not edit by hand -->', '# Results: what we calculated, and what came out', '', STATUS, '', '[Front page](../../README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)', '', INTRO, '',
         f'**{len(n)} records: {n.count(FINAL)} final, {len(n) - n.count(FINAL) - todo} with older parts, earlier parts or a short trial{f', {todo} not run yet' if todo else ''}.** The state is beside every answer. What was never run is one short list on the page about [picking](picking.md#not-run-yet).', '', 'All data and tests in one document, with every table: [data book, PDF](../report/OLGA_data_book.pdf).', '']
    if any(k in img for k in KEY_CHARTS):
        L += ['## The most important charts', '']
        last = None
        for k in KEY_CHARTS:
            if k in img:
                q, g, r = img[k]
                L += ([] if r is last else [f'[{r["question"]}]({g}.md#{r["anchor"]})', '']) + [picture(Chart(k, q['alt'], None)), '']
                last = r
    for g, d in F.items():
        there = sorted((r for r in d['records'] if r['charts'] or r['answer'] != TODO_WORDS), key=lambda r: (r['older'], r['state'] != FINAL))
        open_ = [r for r in d['records'] if r not in there]
        L += [f'## {d["title"]}', '']
        if there:
            L += [table(['Question', 'Answer, calculated', 'State'], [(f'[{r["question"]}]({g}.md#{r["anchor"]})', r['answer'], r['state']) for r in there]), '']
        if open_:
            L += ['Not run yet: ' + ' · '.join(f'[{r["question"]}]({g}.md#{r["anchor"]})' for r in open_), '']
    L += [WORDS, '', '## Make the pages again', '', '```', 'python dev/tools/results.py', 'python dev/tools/results.py --check', '```', '',
          'The first line reads all result files and writes these pages and charts. It starts no simulation. The second line changes nothing and says which page is older than its data. More: [tools](../../dev/tools/README.md).', '',
          'The same facts for programs, for example for the website: [records.json](records.json).']
    t = '\n'.join(L).rstrip() + '\n\n'
    return t + f'<!-- text {sha(t)} -->\n'


# ================================================================ the command
def modules(only=()):
    out, bad = {}, []
    for g in GROUPS:
        try:
            M = importlib.import_module('results.' + g)
            for c in M.CAMPAIGNS:
                c.group = g
            out[g] = M
        except Exception:
            bad.append(g)
            print(f'NOT READ: dev/tools/results/{g}.py\n{traceback.format_exc()}')
    return out, bad


def draw_chart(ch, tag=''):
    from . import style
    for mode in ('light', 'dark'):
        T = style.Theme(mode, tag)
        with T.on():
            svg = T.svg(ch.draw(T))
        if len(svg) > 150_000:
            raise ValueError(f'{ch.name}: {len(svg) / 1000:.0f} kB, the limit is 150 kB. Draw fewer points, or use rasterized=True for a cloud of dots')
        write(os.path.join(IMG, f'{ch.name}_{mode}.svg'), svg)


def check(Ms):
    """changes nothing. Which page is older than its data?"""
    bad = 0

    def tell(t):
        nonlocal bad
        bad += 1
        print('OLD  ' + t)
    want, recs = set(), []
    for g, M in Ms.items():
        f = os.path.join(OUT, g + '.md')
        for c in M.CAMPAIGNS:
            c.look()
        if not os.path.exists(f):
            tell(f'docs/results/{g}.md does not exist')
            continue
        t = open(f, encoding='utf8').read()
        was, now = [dict(q.rsplit('=', 1) for q in m.split()) for m in STAMP.findall(t)], [dict(q.rsplit('=', 1) for q in made_from(c).split()) for c in M.CAMPAIGNS]
        a, b = {k: v for q in was for k, v in q.items()}, {k: v for q in now for k, v in q.items()}
        for k in b:
            if a.get(k) != b[k]:
                (d0, s0), (d1, s1) = (a.get(k, 'none:nothing').split(':'), b[k].split(':'))
                tell(f'docs/results/{g}.md, {k}: ' + ('the data has changed' if d0 != d1 else 'the parts or the settings have changed') + f', state {s0.replace("_", " ")} -> {s1.replace("_", " ")}')
        for k in set(a) - set(b):
            tell(f'docs/results/{g}.md still has {k}, which is not in the program any more')
        m = BODY.search(t)
        if not m or m[1] != sha(t[:m.start()]):
            tell(f'docs/results/{g}.md was edited by hand')
        elif page(g, M, None) != t:
            tell(f'docs/results/{g}.md: the program writes another text now')
        recs += [q for q in facts(g, M)['records']]
    want = {p.split('/')[-1] for r in recs for q in r['charts'] for p in (q['light'], q['dark'])}
    have = {os.path.basename(f) for f in glob.glob(os.path.join(IMG, '*.svg'))}
    for f in sorted(want - have):
        tell(f'docs/results/img/{f} is missing')
    if len(Ms) == len(GROUPS):
        for f in sorted(have - want):
            tell(f'docs/results/img/{f} is not used any more')
        f, F = os.path.join(OUT, 'README.md'), {g: facts(g, M) for g, M in Ms.items()}
        if not os.path.exists(f) or open(f, encoding='utf8').read() != overview(F):
            tell('docs/results/README.md, the overview')
        from . import website
        if not os.path.exists(website.FILE) or open(website.FILE, encoding='utf8').read() != website.text(Ms, F)[0]:
            tell('dev/site/data/results.json, the charts of the website')
    print(f'{bad} old. Run: python dev/tools/results.py' if bad else 'All pages belong to their data.')
    return bool(bad)


def main(a):
    Ms, bad = modules()
    every = {c.name(h): (c, h) for M in Ms.values() for c in M.CAMPAIGNS for h in c.data}
    if a[:1] in (['--accept'], ['--older']):
        keys = [k for k in every if len(a) > 1 and (k == a[1] or every[k][0].key == a[1])]
        if not keys or len(a) < 3:
            print(f'Use: {a[0]} NAME "why". Names: ' + ' '.join(every))
            return 2
        for k in keys:
            c, h = every[k]
            made = min(os.path.getmtime(path(f)) for f in c.data[h])
            note_down(k, dict(data=c.fingerprint(h), date=(ledger().get(k) or {}).get('date') or str(datetime.date.fromtimestamp(made)), parts={s: print_of(s) for s in c.parts.get(h, ())} if a[0] == '--accept' else None, why=a[2]))
            print(k, 'noted. Now run python dev/tools/results.py')
        return 0
    if '--check' in a:
        return int(check(Ms) or bool(bad))
    for M in Ms.values():
        for c in M.CAMPAIGNS:
            c.look(save='--list' not in a)
    if '--list' in a:
        for k, (c, h) in every.items():
            print(f'{k:34} {c.states[h].word:12} {c.states[h].date:11} {" ".join(c.data[h]) or "-"}\n{"":47}{c.question} {c.states[h].why}')
        return 0
    unknown = [q for q in a if q not in GROUPS]
    if unknown:
        print(f'Unknown: {" ".join(unknown)}. Pages: {" ".join(GROUPS)}')
        return 2
    before = json.load(open(RECORDS, encoding='utf8'))['groups'] if os.path.exists(RECORDS) else {}
    F = {}
    for g in GROUPS:
        try:
            M = Ms[g]
            if not a or g in a:
                new = write(os.path.join(OUT, g + '.md'), page(g, M, draw_chart))
                print(f'{g:26} ' + ('written' if new else 'as before'))
            F[g] = facts(g, M)
        except Exception:
            if g in Ms:
                bad.append(g)
                print(f'NOT WRITTEN: {g}\n{traceback.format_exc()}')
            if g in before:
                F[g] = before[g]                                       # a broken page does not stop the others
    write(RECORDS, json.dumps(dict(about='Written by python dev/tools/results.py. Everything is calculated or simulated, nothing was measured.', groups=F), indent=1, ensure_ascii=False) + '\n')
    write(os.path.join(OUT, 'README.md'), overview(F))
    try:
        from . import website                                          # the same campaigns for the project page
        bad += website.write(Ms, F)
    except Exception:
        bad.append('website')
        print(f'NOT WRITTEN: dev/site/data/results.json\n{traceback.format_exc()}')
    used = {os.path.basename(p) for d in F.values() for r in d['records'] for q in r['charts'] for p in (q['light'], q['dark'])}
    if not bad:
        for f in glob.glob(os.path.join(IMG, '*.svg')):
            if os.path.basename(f) not in used:
                os.remove(f)
    return int(bool(bad))
