"""Play of the fingertips, tolerances, does every joint fit. The rows of the tolerance charts are the ones of mechanical/tolerances/overview.py."""
import re

from .core import HAND, Campaign, Chart, guide, listed, load, minus, program, signed, text

T = 'mechanical/tolerances/'


def number(rel, pattern):
    """a setting that stands in a program, so that nobody has to type it here"""
    m = re.search(pattern, text(rel))
    return f'{int(m[1].replace("_", "")):,}' if m else 'many'


ALL, ARMS, TEETH = number(T + 'stack.py', r'\nSAMPLES = ([\d_]+)'), number(T + 'link_arms.py', r'samples=([\d_]+)'), number(T + 'rail_drive.py', r'\nN = ([\d_]+)')
JAWS, FOOT = number(T + 'rail_guides.py', r'n=(\d+)\)'), number(T + 'body_foot.py', r'samples=([\d_]+)\)')
FINGERS = number(T + 'iris_drive.py', r'\nN = ([\d_]+)')
TITLE = 'Play and tolerances'
INTRO = f"""
No part has exactly the size of the drawing. A printed hole comes out smaller, a bearing is a little thinner. We built up to {ALL} hands in the computer, each one with other random errors, and counted how many miss what they need.

Every place in a hand is counted on its own. A real hand must get all of them right at the same time, so more hands need some work than one line alone says. For OLGA Iris we also counted [how many places one hand has](#does-olga-iris-go-together-when-no-size-is-exact).
"""
ERRORS = 'Errors of printing, of bought parts and of metal parts, [each with its source](mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon'
WORK = 5.0                                                             # percent. Above it overview.py says "does not fit without fitting"
SHORT = {                                                              # name in overview.py: name that fits on one line of a chart
    'Pads touch over their whole length, closed': 'Pads touch all along',
    'Pads touch over their whole length': 'Pads touch all along',
    'Pin 5 x 10 free of the groove floor': 'Pin 5 x 10 free of the groove',
    'Roller rolls in the groove, not loose': 'Roller rolls and is not loose',
    'Middle between the knuckles, closed': 'Knuckles stand in the middle',
    'Grip without power, closed (N)': 'Springs alone grip hard enough',
    '688 bearing in its printed seat, room for glue (Link)': 'Bearing 688 goes into its seat',
    'Closed stop leaves room for the full grip': 'Closed stop leaves room to grip',
    'Opens 140 or more': 'Opens 140 mm or more',
    'Jaw slides, drag from errors (N)': 'Jaw slides easily',
    'The same, rail with preload (N)': 'Jaw slides, rail with preload',
    'Heads of the block screws sit in their cones': 'Block screws sit in their cones',
    'Play of one mesh, one shim': 'Teeth have play, one shim',
    'Thick spring free of the turning gear': 'Thick spring free of the gear',
    'Four dowels go into both shells': 'Rail: four dowels go in',
    'Motor plate screws have air at the tip': 'Rail: motor plate screws have air',
    'Metal rests on metal, no plastic skirt on the robot': 'Metal rests on metal',
    'M8 screw in a UR20 or UR30, depth': 'UR20, UR30: depth of the M8',
    'USB-C plug through the window (Link)': 'Link: USB-C plug fits through',
    'Tool point along the opening, Link': 'Link: tool point is in place',
    'Turn of the hand on the robot flange (degrees)': 'Hand stands straight on the robot',
}


# ================================================================ what every tolerance record needs
def rows_of(c):
    """[(name, row as drawn, row at the end, counts for one ..., what the builder does)], the worst one at the end first. A row belongs to the record that has its file"""
    O = program(T + 'overview.py')
    files = {f.split('/')[-1][:-4]: O.load(f.split('/')[-1][:-4]) for f in c.get(c.hands()[0]) and c.data[c.hands()[0]]}
    after = {r[5]: q[5] for L in (O.LINK, O.RAIL, O.BOTH) for q, r in zip(L, L[1:]) if r[5].startswith('The same measurement')}
    own = {'link_fits': O.LINK + [r for r in O.BOTH if r[1] != 'body_foot'], 'rail_fits': O.RAIL, 'both_fits': O.BOTH + O.RAIL}[c.key]
    return sorted(((w, files[f][a], files[f][b], unit, do.replace('The same measurement', after[do]) if do in after else do) for w, f, a, b, unit, do in own if f in files), key=lambda r: -out_(r[2]))


def out_(r):
    return float(r['outside_percent'])


def pct(p, gap=''):
    return f'<0.01{gap}%' if p < .01 else f'{p:.2g}{gap}%' if p < 9.95 else f'{p:.0f}{gap}%'


def two_bars(T_, title, sub, rows, color, words=('before', 'now'), line=True):
    """for each place a gray bar before and a colored one now, and the line where work by hand begins. rows = [(name, before, now)], in percent"""
    q = [r for n, a, b in rows for r in ((n, a, T_.gray, f'{words[0]} {pct(a)}'), ('', b, color, f'{words[1]} {pct(b)}'))]
    return T_.bar_rows(title, sub, q, xmax=100, **(dict(limit=WORK, limit_name=f'over {WORK:g}%: work by hand') if line else {}))


def fit_charts(c):
    R = rows_of(c)
    n = sum(out_(r[2]) > WORK for r in R)
    was = sum(out_(r[1]) > WORK for r in R)
    title = f'{HAND[c.hands()[0]] or "Body and foot"}: {was} of {len(R)} places missed too often, now {n or "none"}'
    q = [(SHORT.get(w, w), out_(a), out_(b)) for w, a, b, _, _ in R]
    show = [r for r in q if r[2] >= 1 or r[1] > WORK]                  # the others are fine before and after: one line says so
    rest = f' {len(q) - len(show)} other places miss in less than 1 of 100.' if len(show) < len(q) else ''
    color = lambda T_: T_.hand[c.hands()[0]]
    return [Chart(c.key, f'{title}. ' + '; '.join(f'{w}: before {pct(a)}, now {pct(b)}' for w, a, b in show) + '.' + rest,
                  lambda T_: two_bars(T_, title, f'How many of 100 do not fit. Gray: as first drawn. Color: after the build steps.' + rest.replace(' places miss in less than 1 of 100', ' places: under 1'), show, color(T_)))]


def fit_answer(c):
    R = rows_of(c)
    n = [r for r in R if out_(r[2]) > WORK]
    return f'{len(R) - len(n)} of {len(R)} places are right in 95 of 100 hands or more' + (f'. Work by hand: {listed([SHORT.get(r[0], r[0]) for r in n])}' if n else '')


STEP = re.compile(r'Step (\d+)')


def what_to_do(c, t):
    """the words of overview.py, with a link where they name a step of the build guide"""
    h = c.hands()[0]
    return STEP.sub(lambda m: guide(h, m[1])[0:1] + 'S' + guide(h, m[1])[2:] if h else m[0], t)


def fit_meaning(c):
    R = rows_of(c)
    hard, some = [r for r in R if out_(r[2]) > WORK], [r for r in R if .3 < out_(r[2]) <= WORK]
    top = max(R, key=lambda r: out_(r[1]))
    L = [(f'After the steps of the build guide most places fit, but {len(hard)} of {len(R)} still {"misses too often and needs" if len(hard) == 1 else "miss too often and need"} more work by hand.' if hard else f'After the steps of the build guide no place misses in more than {WORK:g} of 100.')
         + f' Without the new sizes and these steps the worst place was "{SHORT.get(top[0], top[0])}": {pct(out_(top[1]), " ")} missed. Now it is {pct(out_(top[2]), " ")}.']
    for r in hard:
        L.append(f'- {SHORT.get(r[0], r[0])}: {pct(out_(r[2]), " ")} of the {plural(r[3])} still miss. What to do: {r[4][0].lower() + r[4][1:] if not STEP.match(r[4]) else what_to_do(c, r[4])}.')
    if hard:
        L.insert(1, '')
    if some:
        L += ['', f'Tight, look at them on the bench: {listed([f"\"{SHORT.get(r[0], r[0])}\" ({pct(out_(r[2]), " ")})" for r in some])}.']
    more = [q for q in others(c) if q[4]]
    if more:
        L += ['', f'{len(more)} more places also need work. They are not in the chart, because the hand works without them. {"The worst" if len(more) > 3 else "They are"}:', '']
        L += [f'- {q[4]} {q[3][0].upper() + q[3][1:]} of the hands miss our goal.' for q in sorted(more, key=lambda q: -float(q[3].strip('<').split()[0]))[:3]]
    return '\n'.join(L)


def plural(u):
    return u + ('es' if u.endswith('sh') else 's')


#        place: what it means for a builder, with {lo} and {hi} from the data. None = a way of building that we do not use
EXTRA = {
    'Pads parallel, closed, all parts from ONE printer': None, 'Pads parallel, 140 mm open': None, 'Pads parallel, closed, arms glued without the jig': None, 'Pads parallel, closed, no jig, inner and outer arm from different printers': None,
    'Tightest tooth over the whole stroke, 1 shim, motor plate tightened': None, 'Gear runs out over one turn, pointer reading, hub not moved to the middle': None,
    'F2 Screw hole of the strip above the thread, strips glued WITHOUT the plate as gauge': None, 'J1R Four dowels go into both shells, OLGA Rail (upper rear holes 3.2, not drilled)': None, 'J1R Four dowels go into both shells, OLGA Rail (one printer, as drawn)': None,
    'Lean of one pad over its length': ('One pad leans by {lo} to {hi} mm over its length, we want 0.5 at most. Foil under the finger foot sets it, see {9}.', 'link'),
    'Pads parallel, closed, long fingers of 80 mm': ('With the long fingers the pads stand open by up to {hi} mm at one end. Set them with foil too, see {9}.', 'link'),
    'Pads parallel, 140 mm open, set with foil while closed': ('The foil is set with a closed hand. Wide open the pads can still stand {hi} mm out of parallel.', 'link'),
    'Right fingertip higher than the left, 140 mm open': ('Wide open one fingertip can stand {hi} mm higher than the other. That is normal, so grip thin parts with the hand nearly closed.', 'link'),
    'Opening fully open': ('Fully open the hand measures {lo} to {hi} mm, not always the 139 mm that we want. Measure it in {9} and tell the program your number.', 'link'),
    'End play of an inner arm, with the change': ('An inner arm can move {lo} to {hi} mm along its pin, we want 0.1 to 0.6. Use paper rings or sandpaper, see {8}.', 'link'),
    'Right knuckle minus left knuckle, as step 7 asks, 0 mm open': ('The two knuckles can stand {hi} mm apart from equal when the hand is closed. Up to 2 mm is fine, see {7}.', 'link'),
    'Rail seat flat enough for HIWIN, no preload': ('The printed seat of a rail bends by up to {hi} mm, the maker of the rail wants 0.026 at most. Use ruler, sandpaper and foil, see {2}.', 'rail'),
    'Rail seat flat enough for HIWIN, preload': ('For a rail with preload the maker wants a seat flat within 0.013 mm, and a printed one bends by up to {hi} mm. Take the light rail without preload.', 'rail'),
    'Most loaded corner of a block, rail with preload': ('A bent seat loads the corner of a block with preload with up to {hi} % of what we allow. Another reason for the light rail.', 'rail'),
    'Distance of gear and rack, error of one side, one shim': ('The distance of gear and rack is wrong by {lo} to {hi} mm. Measure the play and change shims, see {6}.', 'rail'),
    'Free play at one fingertip, springs do not press, 1 shim': ('When the springs do not press, a fingertip has {lo} to {hi} mm of play, and we want 0.3 at most. See [the play of a fingertip](#how-much-play-does-a-fingertip-have).', 'rail'),
    'F4L Ledges of front and back shell at one height, OLGA Link': ('The two shells of OLGA Link stand on ledges that differ by {lo} to {hi} mm in height. File the one that does not carry, see {1}.', 'link'),
    'C3 Camera aim at the fingertips, from the parts alone': ('From the parts alone the camera points up to {hi} mm beside the fingertips. Calibrate it against the robot.', ''),
}


def others(c):
    """all other places of the same files that still miss more than WORK, so that nothing is hidden: [(place, need, usual, miss, a sentence for the builder or '')]"""
    O = program(T + 'overview.py')
    used = {(r[1], *k) for r in O.LINK + O.RAIL + O.BOTH for k in r[2:4]}
    out = []
    for f in c.data[c.hands()[0]]:
        n = f.split('/')[-1][:-4]
        D = O.load(n)
        names = {s for _, s in D}
        for (state, s), r in D.items():
            last = {'link_arms': 'after the coupon', 'link_drive': 'after the coupon', 'rail_guides': 'C', 'rail_drive': 'with the changes' if ('with the changes', s) in D else 'our pages today', 'body_foot': 'tuned'}[n]
            newer = s.endswith(', as drawn') and any(s.replace(', as drawn', e) in names for e in (', with the change', ', with the changes')) or n == 'body_foot' and r['version'] == 'now' and any(o != s and o.startswith(s + ' (') for o in names)
            if state == last and not newer and (n, state, s) not in used and r['need'] and out_(r) > WORK:
                name = s[:-len(', as drawn')] if s.endswith(', as drawn') else s
                lo, hi = (minus(f'{float(r[k]):.1f}' if abs(float(r[k])) >= 5 else f'{float(r[k]):.2f}') for k in ('usual_lo', 'usual_hi'))
                words = EXTRA.get(name, (f'{name}: {{lo}} to {{hi}} {r["unit"]}, and we want {r["need"]}.', ''))      # a new place counts as work until somebody has looked at it
                say = re.sub(r'\{(\d+)\}', lambda m: guide(words[1], m[1]), words[0]).format(lo=lo, hi=hi) if words else ''
                out.append((re.sub('^[A-Z]+[0-9]+[A-Za-z]? ', '', name), minus(r['need']) + ('' if r['unit'] == 'mm' else ' ' + r['unit']), f'{lo} to {hi}', pct(out_(r), ' '), say))
    return out


def fit_tables(c):
    O = program(T + 'overview.py')
    n = lambda r, k: minus(f'{float(r[k]):.2f}')
    unit = lambda r: '' if r['unit'] == 'mm' else '°' if r['unit'] == 'deg' else ' ' + r['unit']
    t = [('All numbers, and what the builder does. A number under "Now" counts only when this work is done', ['What must fit', 'Need, mm', 'As first drawn', 'Now', 'Usual, 997 of 1000', 'Worst case', 'Verdict', 'What the builder does'],
          [(SHORT.get(w, w), minus(b['need']) + unit(b), pct(out_(a), ' '), f'{pct(out_(b), " ")} of the {plural(u)}', f'{n(b, "usual_lo")} to {n(b, "usual_hi")}', f'{n(b, "worst_lo")} to {n(b, "worst_hi")}', O.verdict(b), what_to_do(c, do)) for w, a, b, u, do in rows_of(c)])]
    o = others(c)
    if o:
        work, unused = [q for q in o if q[4]], [q[:4] for q in o if not q[4]]
        if work:
            t.append((f'{len(work)} more places that need work', ['Place', 'Need', 'Usual, 997 of 1000', 'Miss', 'What it means'], work))
        if unused:
            t.append((f'{len(unused)} ways of building that we calculated but do not use', ['Way', 'Need', 'Usual, 997 of 1000', 'Miss'], unused))
    return t


FIT = dict(loaded='All sizes that add up to a gap, a play or a force', settings=ERRORS, answer=fit_answer, charts=fit_charts, meaning=fit_meaning, tables=fit_tables,
           trust='Good for finding the places that need care, weaker for the exact share. For printed PET-CF there are few published errors, so many limits are our own estimate. Print the test coupon and measure: your own numbers are better.', more=[('all pages of this work', T + 'README.md')])


# ================================================================ play
def play_of(c, h):
    d = c.get(h)
    return float(re.search(r'springs pressing it is ([\d.]+)', d['play_note'])[1]), d['play_mm']


def random_play(h):
    """rows of the tolerance work without spring force: [(name, row)]. Empty while that work is not final"""
    c = next(q for q in CAMPAIGNS if q.key == ('iris_teeth' if h == 'iris' else f'{h}_fits'))
    if not c.ok(h):
        return []
    if h == 'iris':
        return [('OLGA Iris, 80 mm open', iris(c, 'Play of one fingertip without spring force'))]
    if h == 'link':
        rows = [r for r in c.get(h, 1) if r['state'] == 'after the coupon' and r['stack'].startswith('Play of one fingertip without spring force')]
        return [(f'OLGA Link, {q} open' if q != '0 mm' else 'OLGA Link, closed', r) for r in rows for q in [r['stack'].split(', ')[-1]]]
    return [('OLGA Rail, one shim', r) for r in c.get(h, 1) if r['state'] == 'our pages today' and r['stack'].startswith('Free play at one fingertip, springs do not press')]


def need(r):
    """upper end of what the row needs"""
    return float(re.findall(r'[\d.]+', r['need'])[-1])


def middle(r):
    """the hand in the middle: half are better, half are worse. The files of OLGA Link and OLGA Rail have only the average, which is nearly the same"""
    return r.get('p50') or r['mean']


def play_charts(c):
    P = {h: play_of(c, h) for h in c.hands()}
    names = ('While the springs press', 'Springs do not press')
    rows = [(n, {h: P[h][i] for h in P}) for i, n in enumerate(names)]
    title = f'While the springs press, a fingertip has {max(p[0] for p in P.values()):.2f} mm of play or less'
    out = [Chart('play', '; '.join(f'{n}: ' + ', '.join(f'{HAND[h]} {v[h]:.2f} mm' for h in v) for n, v in rows) + '.', lambda T_: T_.bar_rows(
        title, 'Way of a fingertip when you push and pull it lightly. Usual value.', [(n if i == 0 else '', v[h], T_.hand[h], f'{HAND[h]} {v[h]:.2f} mm') for n, v in rows for i, h in enumerate(v)]))]
    R = [(h, n, r) for h in c.hands() for n, r in random_play(h)]
    if R:
        top = max(max(r['usual_hi'], need(r)) for _, _, r in R) * 1.02
        bad = max(R, key=lambda q: q[2]['outside_percent'])
        title2 = f'Without springs {pct(bad[2]["outside_percent"], " ")} of the {HAND[bad[0]]} hands have more play than we want' if bad[2]['outside_percent'] > 1 else 'Without springs nearly all hands stay inside our goal'

        def draw(T_):
            K = 50.0                                                   # height of one place
            fig, ax = T_.card(title2, 'Play without the springs. 997 of 1000 random hands have less than the bar. The line is our goal.', plot=K * len(R), top=8)
            ax.set_xlim(0, top)
            ax.set_ylim(K * len(R), 0)
            ax.axis('off')
            for i, (h, n, r) in enumerate(R):
                y = i * K + 34
                T_.names(ax, i * K + 18, n, f'goal {need(r):g}, up to {r["usual_hi"]:.2f}\u00a0mm')
                T_._bar(ax, 0, r['usual_hi'], y, 16, top / (T_.W - 2 * T_.PAD), T_.hand[h])
                ax.plot([need(r)] * 2, [y - 12, y + 12], color=T_.limit_ink, lw=1.5, ls=(0, (4, 2.5)), zorder=6)
            return fig
        out.append(Chart('play_range', 'Play without the springs in random hands. ' + '; '.join(f'{n}: {r["usual_lo"]:.2f} to {r["usual_hi"]:.2f} mm, middle {middle(r):.2f}, goal {need(r):g} or less, {pct(r["outside_percent"], " ")} outside' for _, n, r in R) + '.', draw))
    return out


def play_meaning(c):
    P = {h: play_of(c, h) for h in c.hands()}
    L = ['In normal work the springs press everything to one side, and a fingertip has little play: ' + ', '.join(f'{p[0]:.2f} mm on {HAND[h]}' for h, p in P.items()) + '.' + (' OLGA Iris has more, because the lower bearing of each arm must slide in its printed seat.' if 'iris' in P else ''),
         'When you grip about as hard as the springs push, or pull a finger harder than that, the play of gear or cam appears: ' + ', '.join(f'{p[1]:.2f} mm on {HAND[h]}' for h, p in P.items()) + '. So stay away from that force for exact work.']
    for h, p in P.items():
        m = [middle(r) for _, r in random_play(h)]
        if m and abs(p[1] - max(m)) > .2 * p[1]:
            L.append(f'For {HAND[h]} our two calculations do not agree: the short one gives {p[1]:.2f} mm, the random hands give {max(m):.2f} mm in the middle. Plan with the larger one.')
    return ' '.join(L)


# ================================================================ OLGA Iris: one set of random hands, three questions
FIRST, RAW, TODAY, GAUGE = 'before the change', 'as printed', 'our pages today', 'with both proposals'      # the states of iris_drive.py. The proposals: a gauge for the arms, and springs that are wound more
OLDER = 'with the old sizes'                                           # iris_fits.py: today, but with the five sizes before 2 January 2027
NOW = 'the same, and more air'                                         # iris_drive_steps.csv: OLGA Iris as it is drawn and built today
PLACES = (('closed', 'Closed'), ('80 mm open', '80 mm open'), ('150 mm open', '150 mm open'))
IRIS_ERRORS = ERRORS + '. The parts are those of 2 January 2027'


def iris(c, start, state=TODAY):
    """the row of one question in one state, from the first file of a record"""
    q = [r for r in c.get('iris') if r['state'] == state and r['stack'].startswith(start)]
    if len(q) != 1:
        raise KeyError(f'{start}, {state}: {len(q)} rows')
    return q[0]


def step(c, name):
    """the row of iris_drive_steps.csv that begins like this: one change after the other"""
    return next(r for r in c.get('iris', 1) if r['name'].startswith(name))


def hands(p):
    """percent as hands, for a sentence"""
    return f'{p:.0f} of 100 hands' if p >= .95 else f'{10 * p:.0f} of 1000 hands' if p >= .1 else 'fewer than 1 of 1000 hands'


def every_stack(c, heads):
    """every question of the first file, so that nothing is hidden. heads = {state: head of its column}"""
    g = {}
    for r in c.get('iris'):
        g.setdefault(r['stack'], {})[r['state']] = r
    rows = []
    for n, q in g.items():
        r = q.get(TODAY) or next(iter(q.values()))
        f = lambda v: minus(f'{v:.1f}' if abs(r['p95']) >= 20 else f'{v:.2f}').replace('\u22120.00', '0.00')
        rows.append((re.sub(r'\bone fingertip\b', 'a fingertip', n), minus(r['need']) + ('' if r['unit'] == 'mm' or r['need'] == 'no limit' else ' ' + r['unit']), f(r['p50']), f'{f(r["p5"])} to {f(r["p95"])}', *('' if s not in q or r['need'] == 'no limit' else pct(q[s]['outside_percent'], ' ') for s in heads)))
    return rows


STACKS = ['What', 'Need, mm', 'Half of the hands are below', '90 of 100 hands']


# ---------------------------------------------------------------- do the teeth jam, and what does the play cost
def teeth_charts(c):
    a, b, d, e = (step(c, n) for n in ('first drawings', 'motor unit centered', 'play 0.30', NOW))
    raw = iris(c, 'Teeth, play at the tightest', RAW)['outside_percent']
    now = e['tight_percent']
    title = f'The teeth jam in {hands(now)}, before it was {a["tight_percent"]:.0f} of 100'
    rows = [('First drawings, teeth with 0.20 mm of play', a['tight_percent'], 0), ('Motor unit put in the middle before it is tight', b['tight_percent'], 0), ('Teeth with 0.30 mm of play', d['tight_percent'], 0), ('Both, as OLGA Iris is now', now, 1), ('The same, but without the test coupon', raw, 0)]
    P = [('Spring presses, first drawings', iris(c, 'Play of one fingertip while', FIRST)['p95'], 0), ('Spring presses, as OLGA Iris is now', iris(c, 'Play of one fingertip while')['p95'], 1), ('A pull that is stronger than the spring', iris(c, 'Play of one fingertip without')['p95'], 1)]
    title2 = 'While its spring presses, a fingertip has less play than our goal' if P[1][1] < .6 else 'A fingertip has more play than our goal'
    return [Chart('iris_teeth', f'{title}. Hands in which the teeth press on each other at one place: ' + '; '.join(f'{n}: {pct(v)}' for n, v, _ in rows) + '.',
                  lambda T_: T_.bar_rows(title, 'Random hands in the computer. Share with a place where the teeth press on each other.', [(n, v, T_.iris if k else T_.gray, pct(v)) for n, v, k in rows])),
            Chart('iris_play', f'{title2}. 95 of 100 hands have less than: ' + '; '.join(f'{n}: {v:.2f} mm' for n, v, _ in P) + '. Our goal is 0.6 mm.',
                  lambda T_: T_.bar_rows(title2, 'Way of one fingertip, pushed and pulled, 80 mm open. 95 of 100 random hands have less than the bar.', [(n, v, T_.iris if k else T_.gray, f'{v:.2f} mm') for n, v, k in P], limit=.6, limit_name='our goal: 0.6 mm'))]


def teeth_meaning(c):
    a, b, d, e = (step(c, n) for n in ('first drawings', 'motor unit centered', 'play 0.30', NOW))
    raw = iris(c, 'Teeth, play at the tightest', RAW)['outside_percent']
    was, now, free = iris(c, 'Play of one fingertip while', FIRST), iris(c, 'Play of one fingertip while'), iris(c, 'Play of one fingertip without')
    grow, glue = iris(c, 'Teeth, change of the play'), step(c, 'the same, and every arm')['play_p50']
    return f"""Before the four screws of the motor unit are tight, open the hand 20 mm on a string and let it close again, five times ({guide('iris', 8)}): then the gear finds the middle of the three sectors, and the teeth run free.

In the first drawings the teeth had 0.20 mm of play, and the motor unit was tightened where it happened to lie. In {hands(a['tight_percent'])} they would have pressed on each other at one place. Centering the motor unit brings that to {hands(b['tight_percent'])}, and 0.30 mm of play to {hands(d['tight_percent'])}. OLGA Iris has both now: {hands(e['tight_percent'])}. Print the test coupon first. Without it the teeth come out too thick, and {hands(raw)} jam again.

The larger play costs nothing while the springs press, because they push every sector to one side of its teeth. A fingertip then moves by {now['p50']:.2f} mm in a typical hand (half of the hands are better, half are worse), and by {now['p95']:.2f} mm or less in 95 of 100. With the first drawings it was {was['p50']:.2f} and {was['p95']:.2f} mm. The glue around the big bearings ({guide('iris', 1)}) brought a typical hand down to {glue:.2f} mm. Then the small bearing under each sector got more air, so that it goes together without sandpaper more often, and that took {now['p50'] - glue:.2f} mm back. Only when something pulls a finger outward harder than its spring, teeth and gearbox add their play: {free['p50']:.2f} mm in a typical hand. That is more than our goal of 0.6 mm in {free['outside_percent']:.0f} of 100 hands. In use it grows by {grow['usual_hi']:.2f} mm at most."""


def teeth_tables(c):
    rows = [(r['name'][0].upper() + r['name'][1:], pct(r['tight_percent'], ' '), f'{r["play_p50"]:.2f}', f'{r["play_p95"]:.2f}') for r in c.get('iris', 1)]
    return [('One change after the other', ['What is done', 'Hands with a place where the teeth jam', 'Play of a fingertip while its spring presses, half of the hands below, mm', '95 of 100 below, mm'], rows[:7])]


# ---------------------------------------------------------------- do three fingers meet
def pair(c, start, state):
    return [iris(c, f'{start}, {p}', state) for p, _ in PLACES]


LAST, MIDDLE, WANDER = 'Last finger behind the first one, part that cannot move', 'Middle of a held round part, distance from the axis of the hand', 'The same middle moves between closed and 150 mm'


def fixed(c, state=TODAY):
    """force of the strongest and of the weakest finger on a part that cannot move, and their mean"""
    q = [iris(c, f'{n} finger on a part that cannot move', state) for n in ('Strongest', 'Weakest')]
    return q[0], q[1], float(re.search(r'mean (\d+) N', q[0]['stack'])[1])


def together_charts(c):
    def two(name, title, sub, start, goal):
        now, then = pair(c, start, TODAY), pair(c, start, GAUGE)
        alt = f'{title}. {sub} ' + '; '.join(f'{n}: {a["p95"]:.2f} mm, with a gauge {b["p95"]:.2f} mm' for (_, n), a, b in zip(PLACES, now, then)) + f'. Our goal is {goal:g} mm.'
        return Chart(name, alt, lambda T_: T_.bar_rows(title, sub, [r for (_, n), a, b in zip(PLACES, now, then) for r in ((n, a['p95'], T_.iris, f'{a["p95"]:.2f} mm'), ('', b['p95'], T_.gray, f'{b["p95"]:.2f} mm with a gauge'))], limit=goal, limit_name=f'our goal: {goal:g} mm'))
    hi, lo, mean = fixed(c)
    far, off = (max(q['p95'] for q in pair(c, n, TODAY)) for n in (LAST, MIDDLE))  # the longest bar of each chart
    title = f'A part that cannot move feels {hi["p50"]:.0f} N from one finger and {lo["p50"]:.0f} N from another'
    return [two('iris_last', f'The last finger touches up to {far:.2f} mm after the first one', 'From the first to the last finger that touches. 95 of 100 hands stay below the bar. Gray: with a gauge, a proposal.', LAST, .8),
            two('iris_middle', f'A held round part lies up to {off:.2f} mm beside the axis', 'Distance from the axis of the hand. 95 of 100 hands stay below the bar. Gray: with a gauge, a proposal.', MIDDLE, 1.0),
            Chart('iris_forces', f'{title}. A part that can move gets {mean:.0f} N from each of the three.', lambda T_: T_.bar_rows(title, f'A typical hand, 80 mm open, {3 * mean:.0f} N from all three fingers together.', [
                ('A part that can move', mean, T_.iris, f'each finger {mean:.0f} N'), ('A part that cannot move', hi['p50'], T_.iris, f'strongest finger {hi["p50"]:.0f} N'), ('', lo['p50'], T_.iris, f'weakest finger {lo["p50"]:.0f} N')]))]


def together_meaning(c):
    far, off, wander = (iris(c, n) for n in (LAST + ', 80', MIDDLE + ', 80', WANDER))
    hi, lo, mean = fixed(c)
    far2, off2 = (iris(c, n, GAUGE) for n in (LAST + ', 80', MIDDLE + ', 80'))
    a, b = step(c, 'the same, and the big bearings glued'), step(c, 'the same, and every arm')
    return f"""Measure where OLGA Iris really holds a round bar and tell it to the robot, because the three fingers do not touch at exactly the same moment.

At 80 mm the last finger comes {far['p50']:.1f} mm after the first one in a typical hand (half of the hands are better, half are worse). In {far['outside_percent']:.0f} of 100 hands it is more than our goal of 0.8 mm. A loose round part does not feel it: the fingers push it until all three touch, and then all three press with the same force. It only lies a little beside the axis of the hand, {off['p50']:.1f} mm in a typical hand and {off['p95']:.1f} mm or less in 95 of 100. The robot can learn this distance. But it changes a little with the size of the part, by {wander['p50']:.1f} mm in a typical hand.

A part that cannot move, for example a tube in a clamp, gets three different forces. When {mean:.0f} N per finger are asked for, the strongest finger of a typical hand presses with {hi['p50']:.0f} N and the weakest with {lo['p50']:.0f} N. So let the part or the robot give way while the hand closes.

Most of it comes from the play of the arms in their ribs, from the crown on its noses and from the place of the motor unit. To push every arm outward while you tighten it ({guide('iris', 8)}) helps a little, {a['last_over_limit_percent']:.1f} of 100 hands miss the goal without it and {b['last_over_limit_percent']:.1f} with it. A round gauge that stands in the middle of the crown would help much more: {hands(far2['outside_percent'])} would miss it, and a part would lie {off2['p50']:.1f} mm beside the axis. This gauge is a proposal. It is not in the drawings and not in the guide, and it has a weak point: only friction under one screw holds an arm in the place where the gauge put it, so a hard grip can move it again."""


def together_tables(c):
    f = lambda r, k: f'{r[k + "_p50"]:.2f} ({r[k + "_p95"]:.2f})'
    return [('What moves the middle of a held part, 80 mm open. One group of errors at a time, 95 of 100 hands are below the number', ['What is a little off', 'Now, mm', 'With a gauge, mm'], [(r['group'], f'{r["today_mm"]:.2f}', f'{r["gauge_mm"]:.2f}') for r in c.get('iris', 2)]),
            ('One change after the other, 80 mm open. Half of the hands are below the first number, 95 of 100 below the one in brackets', ['What is done', 'Last finger behind the first, mm', 'Hands over 0.8 mm', 'Held part beside the axis, mm'], [(r['name'][0].upper() + r['name'][1:], f(r, 'last'), pct(r['last_over_limit_percent'], ' '), f(r, 'center')) for r in c.get('iris', 1) if 'opened all the way' not in r['name']]),
            ('The springs, wound more or less', ['Wound in the closed hand', 'Each finger without power, closed', 'Hands below 5 N', 'Torque to wait at 150 mm', 'Hands above 1.10 N m, the most the motor can hold for hours', '99 of 100 hands can wait at'],
             [(f'{r["wound_deg"]:.0f}°', f'{r["power_p50_N"]:.1f} N', pct(r['below_limit_percent'], ' '), f'{r["wait_p50_Nm"]:.2f} N m', pct(r['above_limit_percent'], ' '), f'{r["waits_to_mm"]:.0f} mm') for r in c.get('iris', 3)]),
            ('All questions of this calculation. Outside means outside the need', STACKS + ['Outside with the first drawings', 'Outside now', 'Outside with a gauge, springs wound 88°'], every_stack(c, (FIRST, TODAY, GAUGE)))]


# ---------------------------------------------------------------- does it go together
WORDS = {'The four M3 of the motor unit do not all find their inserts': 'Four M3 of the motor unit miss an insert',            # too long for one line
         'Socket of an arm too small for the steel core of its finger': 'Socket of an arm too small for the finger core'}


def work_rows(c):
    """[(place, how many in a hand, percent of hands in three states, what to do)], the worst one after the coupon first"""
    g = {}
    for r in c.get('iris', 1):
        g.setdefault(r['reason'], {})[r['state']] = r
    return sorted(((n, int(q[TODAY]['places']), *(q[s]['hands_percent'] for s in (RAW, TODAY, OLDER)), q[TODAY]['what_to_do']) for n, q in g.items()), key=lambda r: -r[3])


def count_of(c):
    """places that need work in a typical hand, in three states"""
    q = {r['state']: r for r in c.get('iris', 2)}
    return [q[s] for s in (RAW, TODAY, OLDER)]


def changes(c):
    """[(size, before, now, share of the parts that go together before and now)], after the coupon"""
    S = {(r['state'], r['stack'], r['size']): r['nominal'] for r in c.get('iris', 3)}
    out = []
    for stack, size, name, f in (('Big bearing 6805 in the crown, gap for the glue', 'bore for the big bearing, front', 'Seat of the big bearing in the crown', lambda v: f'{v:.2f}'), ('Small bearing 6802 in the body, it has to slide', 'bore for the small bearing, front', 'Seat of the small bearing in the body', lambda v: f'{v:.2f}'),
                                 ('Neck of the arm in the big bearing', 'neck of the arm, front', 'Neck of an arm', lambda v: f'{v:.2f}'), ('Lower end of the sector in the small bearing', 'lower end of the sector, front', 'Lower end of a sector', lambda v: f'{v:.2f}'),
                                 ('Soft sleeve on its steel core, stretched by', 'hexagon hole of the soft sleeve, front', 'Hole of a soft sleeve, across flats', lambda v: f'{v:.1f}')):
        a, b = S[OLDER, stack, size], S[TODAY, stack, size]
        if f(a) != f(b):
            out.append((name, f(a), f(b), *(100 - iris(c, stack, s)['below_percent'] for s in (OLDER, TODAY))))
    return out


def iris_fit_charts(c):
    R, P = work_rows(c), changes(c)
    bad = sum(r[3] > WORK for r in R)
    raw, now, old = (round(q['places_p50']) for q in count_of(c))
    title = f'The test coupon takes the work by hand from {raw} places to {now}'
    bars = [('Straight from the printer', raw, 0)] + ([(f'After the coupon, before {spell(len(P))} sizes were changed', old, 0)] if P else []) + [('After the coupon, as OLGA Iris is now', now, 1)]
    title2 = f'After the coupon {spell(bad)} kinds of places still need work in many hands'
    show = [r for r in R if r[3] >= 1 or r[2] > WORK]
    return [Chart('iris_work', f'{title}. A typical hand: ' + '; '.join(f'{w}: {plural_(v)}' for w, v, _ in bars) + '.',
                  lambda T_: T_.bar_rows(title, f'Places that need sanding, filing or a new print, of the {sum(r[1] for r in R)} in a hand. Typical hand: half are better, half worse.', [(w, v, T_.iris if k else T_.gray, plural_(v)) for w, v, k in bars])),
            Chart('iris_fits', f'{title2}. Hands that need work there: ' + '; '.join(f'{w}: straight from the printer {pct(a)}, after the coupon {pct(b)}' for w, _, a, b, _, _ in show) + '.',
                  lambda T_: two_bars(T_, title2, 'Share of the hands that need work there. Gray: straight from the printer. Color: after the test coupon.', [(WORDS.get(w, w), a, b) for w, _, a, b, _, _ in show], T_.iris, ('before', 'after'), line=False))]


def plural_(n):
    return f'{n} place' + ('' if n == 1 else 's')


def spell(n):
    return ('no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')[n] if n < 10 else str(n)


def iris_fit_meaning(c):
    raw, now, old = count_of(c)
    R, P = [r for r in work_rows(c) if r[3] > WORK], changes(c)
    seam, washer, core, glue = (iris(c, n) for n in ('Edge at the outside', 'Height left for the wave washer', 'Steel core in a pivot', 'Steel core of a finger'))
    n = round(now['places_p50'])
    L = [f'Print the test coupon first and keep sandpaper and a file ready: after the coupon {spell(n)} place{"" if n == 1 else "s"} of a typical hand still need{"s" if n == 1 else ""} some work, straight from the printer it is {raw["places_p50"]:.0f}.', '', f'Of 100 hands {now["nothing_to_do_percent"]:.0f} need no work at all. These places need it most often:', '']
    L += [f'- {n}: {b:.0f} of 100 hands. {do[0].upper() + do[1:]}.' for n, _, _, b, _, do in R]
    if P:
        L += ['', f'A better printer would not change much, because what is left differs from part to part. A size in the middle of its limits helps more, so {spell(len(P))} sizes of bearings and sleeves were changed on 2 January 2027. Before that a typical hand had {plural_(round(old["places_p50"]))} to work on, and {old["nothing_to_do_percent"]:.0f} of 100 hands had none. In return a fingertip has a little more play, [see above](#can-the-teeth-of-olga-iris-jam-and-how-much-play-is-left).']
    L += ['', f'The steel core of each finger is glued into its arm ({guide("iris", 1)}). The film of glue is {glue["p50"] / 2:.2f} mm thick on each side in a typical arm.', '', f'The long chains are fine. Crown and body differ by {seam["p95"]:.2f} mm or less at the seam in 95 of 100 hands. The wave washer under each pivot gets {washer["usual_lo"]:.1f} to {washer["usual_hi"]:.1f} mm of height and always presses, and no steel core is too long for its pivot.']
    return '\n'.join(L)


def iris_fit_tables(c):
    t = [('How often each place needs work, in percent of the hands', ['What does not fit', 'Places in a hand', 'Straight from the printer', 'After the coupon', 'After the coupon, sizes before the change', 'What to do'], [(n, k, pct(a, ' '), pct(b, ' '), pct(d, ' '), do) for n, k, a, b, d, do in work_rows(c)])]
    P = changes(c)
    if P:
        t.append((f'The {spell(len(P))} sizes that were changed on 2 January 2027', ['Size', 'Before, mm', 'Now, mm', 'Parts that went together before', 'And now'], [(n, a, b, f'{x:.0f} %', f'{y:.0f} %') for n, a, b, x, y in P]))
    return t + [('All places of this calculation, for single parts. Outside means too tight or too loose', STACKS + ['Outside straight from the printer', 'Outside after the coupon', 'The same before the change'], every_stack(c, (RAW, TODAY, OLDER)))]


# ================================================================ every made part
FEATURE = {                                                            # name in made_parts.csv: name that fits on one line of the chart
    'Rack Gauge (tool): thickness': 'thickness of the rack gauge, a tool',
    'Front and Back Shell: flatness of the rail seat': 'flat seat of a rail',
    'Front and Back Shell: seat of the 688 bearing': 'seat of bearing 688 in a shell',
    'Inner and Outer Arm: seat of the 695 bearing': 'seat of bearing 695 in an arm',
    'Inner and Outer Arm: hole for the 8 mm pins': 'hole for the 8 mm pins',
    'Knuckle Seat: slot for the key of the finger': 'slot for the key of the finger',
    'Inner Arm: depth of the sleeve pocket': 'depth of the sleeve pocket',
    'Knuckle Seat: holes for the 5 mm pins': 'holes for the 5 mm pins',
    'Shells: Foot Strip, how much it stands out': 'foot strip does not stand out',
    'Hard Finger 62: key in the milled groove of the Jaw (Rail)': 'key of the finger in the jaw',
    'Pin Gauge (tool): notch 0.30': 'notch of the pin gauge, a tool',
    'Rear Door: lug, hole for the M3 insert': 'rear door, hole for the insert',
    'Sector: lower end in the 6802 bearing': 'lower end of a sector in its bearing',
    'Arm: neck in the 6805 bearing': 'neck of an arm in its bearing',
    'Crown: seat of the 6805 bearing': 'seat of the big bearing in the crown',
    'Body: seat of the 6802 bearing': 'seat of the small bearing in the body',
    'Finger Sleeve: hexagon hole on the steel core, stretched by': 'soft sleeve on its steel core',
    'Arm: ribs in the grooves of the sector': 'ribs of an arm in the sector',
}
WHOSE = {'both': '', 'Link': 'link', 'Rail': 'rail', 'Iris': 'iris'}   # hand in made_parts.csv: key of the color. both = parts that hands share


DONE = {'after coupon': 'after the test coupon', 'as printed, tuned': 'on a printer that was tuned', 'sanded, foil under it': 'after sanding, with foil under it',
        'after the change: pocket 3.15 deep (body_foot.md also makes it 0.1 longer)': 'with the deeper pocket'}


def features(c):
    """[(hand, name, first state, last state)], the worst one at the end first. The file has one row for each state, in the order of the work. The last one is what the CAD has now"""
    g = {}
    for r in c.get():
        g.setdefault((r['hand'], r['stack']), []).append(r)
    return sorted(((h, n, v[0], v[-1]) for (h, n), v in g.items()), key=lambda q: -q[3]['outside_percent'])


def size_name(h, s):
    """the same name in the chart and in the text"""
    return (h if h != 'both' else 'Shared') + ': ' + FEATURE.get(s, s.split(': ')[-1])


def made_charts(c):
    F = features(c)
    bad = [q for q in F if q[3]['outside_percent'] > WORK]
    n, name = len(bad), size_name
    title = f'{len(F) - n} of {len(F)} sizes come out right, {n} need work by hand' if n else f'All {len(F)} sizes come out right in 95 of 100 parts or more'
    show = bad or F[:6]
    return [Chart('made_parts', f'{title}. The worst ones, share of parts that miss: ' + '; '.join(f'{name(h, s)}: {pct(b["outside_percent"])}' for h, s, _, b in show) + '.',
                  lambda T_: T_.bar_rows(title, f'These {len(show)} miss in more than {WORK:g} of 100 parts, also after the test coupon and the drill. So try them before you build.' if bad else 'Share of parts that miss.',
                                         [(name(h, s), b['outside_percent'], T_.hand[WHOSE[h]], pct(b['outside_percent'])) for h, s, _, b in show], limit=WORK, limit_name=f'over {WORK:g}%: work by hand'))]


def made_meaning(c):
    F = features(c)
    bad, metal = [q for q in F if q[3]['outside_percent'] > WORK], [q for q in F if q[3]['state'] == 'with the mark proposed']
    L = [f'Print the test coupon first, and try each of these {len(bad)} sizes before you glue or screw. The others come out right in 95 of 100 parts or more.' if bad else 'Print the test coupon first. Then all sizes come out right in 95 of 100 parts or more.', '']
    L += [f'- {size_name(h, n)}: {pct(b["outside_percent"], " ")} miss, {DONE.get(b["state"], "after the coupon, with the new size" if b["state"].startswith("after the change") else b["state"])}.' for h, n, _, b in bad]
    if metal:
        w = max(metal, key=lambda q: q[2]['outside_percent'])
        L += ['', f'Send the drawing with every metal part, not the 3D file alone. Without the mark on the drawing up to {pct(w[2]["outside_percent"], " ")} of the parts miss ({w[1]}), with it {pct(w[3]["outside_percent"], " ")}.']
    return '\n'.join(L)


# ================================================================ every joint
COPY = 'from electronics.csv'                                          # rail.csv says this in the source of a row that is taken over
SAME = {'M6 x 10 low head into an older UR5 (CB3) (4)': 'M6 x 10 in the flange, UR5 CB3'}       # a wrong joint of link.csv that stands in electronics.csv for both hands
WRONG = {                                                              # short names for the chart
    'Rubber strip over a cam screw (1)': 'rubber strip lies over a cam screw', 'Iron at the two inserts beside the closed end wall (1 in each shell, x 70)': 'soldering iron too thick at two inserts',
    'ready made plug (molded, not in the list any more) in OLGA Rail': 'cable with a molded plug, OLGA Rail', 'M6 x 10 in the flange, UR5 CB3': 'M6 screws too long for an old UR5 (CB3)', 'OAK-D on the Tripod Shelf': 'camera OAK-D on the tripod shelf',
}
LISTS = (('OLGA Link', 'link'), ('OLGA Rail', 'rail'), ('Board, cables, robot side', ''))
VERDICTS = ('fits', 'tight', 'wrong')


def joints(c):
    """[(name, key for the color, rows)], every joint once"""
    there = {r['joint'] for r in c.get('', 2)}
    return [(n, h, [r for r in c.get('', i) if COPY not in str(r.get('source A')) and SAME.get(r['joint']) not in there]) for i, (n, h) in enumerate(LISTS)]


def count(rows):
    return [sum(r['verdict'] == v for r in rows) for v in VERDICTS]


def joint_charts(c):
    J = joints(c)
    N = [sum(q) for q in zip(*(count(r) for _, _, r in J))]
    title = f'{N[0]} of {sum(N)} joints fit, {N[1]} are tight, {N[2]} are wrong'

    def draw(T_):
        K, S = 62.0, 21.0                                              # one list, one wrong joint under it
        bad = [[WRONG.get(r['joint'], r['joint'][:42]) for r in rows if r['verdict'] == 'wrong'] for _, _, rows in J]
        tall = sum(K + S * len(b) + (6 if b else 0) for b in bad)
        fig, ax = T_.card(title, 'Color: fits. Gray: tight, try it on the bench first. Cross: wrong as it is, with a way out below.', plot=tall, top=8)
        W = max(len(r) for _, _, r in J)
        ax.set_xlim(0, W)
        ax.set_ylim(tall, 0)
        ax.axis('off')
        one, y = W / (T_.W - 2 * T_.PAD), 0.0                          # data for one point
        for (n, h, rows), names in zip(J, bad):
            a, b, _ = count(rows)
            T_.names(ax, y + 18, n, f'{a} fit, {b}\u00a0tight')
            ax.barh(y + 38, a - 2 * one, height=16, color=T_.hand[h], zorder=3)
            ax.barh(y + 38, b, left=a, height=16, color=T_.gray, zorder=3)
            for i, t in enumerate(names):
                ax.scatter([7 * one], [y + 62 + S * i], s=42, marker='x', color=T_.ink, linewidths=2.4, zorder=4)
                ax.annotate(t, (20 * one, y + 62 + S * i), ha='left', va='center', fontsize=T_.SMALL, color=T_.ink)
            y += K + S * len(names) + (6 if names else 0)
        return fig
    return [Chart('joint_fit', f'{title}. ' + '; '.join('{}: {} fit, {} tight, {} wrong'.format(n, *count(r)) for n, _, r in J) + '.', draw)]


def joint_meaning(c):
    J = joints(c)
    bad = [(n, r) for n, _, rows in J for r in rows if r['verdict'] == 'wrong']
    N = sum(len(r) for _, _, r in J)
    if not bad:
        return f'All {N} joints go together. Try the tight ones on the bench before you glue.'
    L = [f'{len(bad)} of {N} joints do not go together as they are, and each one has a way out. Read them before you order:', '']
    L += [f'- {r["joint"]} ({n}). {r["on the bench"]}' for n, r in bad]
    return '\n'.join(L)


def joint_tables(c):
    J = joints(c)
    g = lambda r, k: next((str(v) for q, v in r.items() if q.startswith(k)), '')
    f = lambda v: signed(v) or '0' if isinstance(v, float) else str(v)
    val = lambda r, k: next((f(v) for q, v in r.items() if q.startswith(k)), '')
    step = lambda r: re.sub(r'\.0$', '', g(r, 'build step') or g(r, 'step'))
    tight = [(n, step(r), r['joint'], f'{val(r, "smallest gap")} to {val(r, "largest gap")}', r['needed']) for n, _, rows in J for r in rows if r['verdict'] != 'fits']
    return [('The counts', ['List', 'Joints', 'Fit', 'Tight', 'Wrong'], [(n, len(r), *count(r)) for n, _, r in J]),
            (f'All {len(tight)} joints that are tight or wrong', ['List', 'Step', 'Joint', 'Gap in mm, minus means press', 'Needed'], tight)]


CAMPAIGNS = [
    Campaign(key='play', question='How much play does a fingertip have?', data={h: [f'mechanical/{h}/motion.json'] for h in ('link', 'rail', 'iris')}, loaded='One fingertip, pushed one way and pulled back, without bending anything',
             settings='The bars: usual play of bearings, gear or cam and gearbox, added up. The ranges: random hands from the tolerance work', runs=f'Random hands: {ALL} for OLGA Link and OLGA Iris, {TEETH} for OLGA Rail',
             program='[calc.py of OLGA Link](mechanical/link/calc.py), [of OLGA Rail](mechanical/rail/calc.py) and [of OLGA Iris](mechanical/iris/calc.py), [link_drive.py](mechanical/tolerances/link_drive.py), [rail_drive.py](mechanical/tolerances/rail_drive.py), [iris_drive.py](mechanical/tolerances/iris_drive.py)',
             command=['python mechanical/link/calc.py --json', 'python mechanical/rail/calc.py --json', 'python mechanical/iris/calc.py --json', f'python {T}link_drive.py', f'python {T}rail_drive.py', f'python {T}iris_drive.py'], also=[('link_fits', T + 'results/link_drive.csv'), ('rail_fits', T + 'results/rail_drive.csv'), ('iris_teeth', T + 'results/iris_drive.csv')],
             answer=lambda c: 'with the springs ' + ', '.join(f'{HAND[h]} {play_of(c, h)[0]:.2f} mm' for h in c.hands()) + '. Without them ' + ', '.join(f'{play_of(c, h)[1]:.2f} mm' for h in c.hands()), charts=play_charts, meaning=play_meaning,
             trust='The play inside the motor comes from its data sheet, the play of the bearings from their class. The gap of printed and milled parts is a guess until somebody has measured the first hand. The bend under load is not in it: see [how far a fingertip gives way](docs/results/strength.md#how-far-does-a-fingertip-give-way).',
             tables=lambda c: [('All numbers of the charts', ['Play of one fingertip', 'With the springs, mm', 'Without, mm'], [(HAND[h], *(f'{v:.2f}' for v in play_of(c, h))) for h in c.hands()])]
             + [(f'Random hands without the springs, {HAND[h]}', ['Place', 'Middle, mm', 'Usual, 997 of 1000', 'Worst case', 'Goal', 'Outside the goal'], [(n, f'{middle(r):.2f}', f'{r["usual_lo"]:.2f} to {r["usual_hi"]:.2f}', f'{r["worst_lo"]:.2f} to {r["worst_hi"]:.2f}', r['need'], pct(r['outside_percent'], ' ')) for n, r in random_play(h)]) for h in c.hands() if random_play(h)],
             more=[('test: play', 'dev/tests/protocols/3_play_and_stiffness.md')]),
    Campaign(key='iris_teeth', question='Can the teeth of OLGA Iris jam, and how much play is left?', data={'iris': [T + 'results/iris_drive.csv', T + 'results/iris_drive_steps.csv']}, loaded='The steel gear in three printed sectors, over the whole stroke, and one fingertip, pushed and pulled lightly', settings=IRIS_ERRORS,
             runs=f'{FINGERS} random hands', program=f'[iris_drive.py]({T}iris_drive.py)', command=f'python {T}iris_drive.py', answer=lambda c: f'the teeth jam in {hands(step(c, NOW)["tight_percent"])}. A fingertip has {iris(c, "Play of one fingertip while")["p50"]:.2f} mm of play while its spring presses',
             charts=teeth_charts, meaning=teeth_meaning, tables=teeth_tables, trust='How thick a printed tooth comes out decides it, and for printed PET-CF there are few published errors. So try the sectors of your own printer on the gear. That three printed parts of one print job are alike is not counted for bearings and ribs, it would make the hand better.', more=[('the whole calculation', T + 'iris_drive.md')]),
    Campaign(key='iris_together', question='Do the three fingers of OLGA Iris close together?', data={'iris': [T + 'results/iris_drive.csv', T + 'results/iris_drive_steps.csv', T + 'results/iris_drive_shares.csv', T + 'results/iris_drive_springs.csv']}, loaded='Three fingers that close on a round part, once on one that can move and once on one that cannot', settings=IRIS_ERRORS,
             runs=f'{FINGERS} random hands', program=f'[iris_drive.py]({T}iris_drive.py)', command=f'python {T}iris_drive.py', answer=lambda c: f'the last finger touches {iris(c, LAST + ", 80")["p50"]:.1f} mm after the first. A held part lies {iris(c, MIDDLE + ", 80")["p50"]:.1f} mm beside the axis of the hand',
             charts=together_charts, meaning=together_meaning, tables=together_tables, trust='The arms, the crown and the motor unit are counted anywhere inside their play. How a builder really sets them is not known. The bend of the arms comes from our strength calculation, the friction at the part is left out.', more=[('the whole calculation', T + 'iris_drive.md')]),
    Campaign(key='link_fits', question='Does OLGA Link go together when no size is exact?', data={'link': [T + 'results/link_arms.csv', T + 'results/link_drive.csv']}, runs=f'Up to {ALL} random hands for each place, {ARMS} where the arms move', program=f'[link_arms.py]({T}link_arms.py), [link_drive.py]({T}link_drive.py)', command=[f'python {T}link_arms.py', f'python {T}link_drive.py'], **FIT),
    Campaign(key='rail_fits', question='Does OLGA Rail go together when no size is exact?', data={'rail': [T + 'results/rail_guides.csv', T + 'results/rail_drive.csv']}, runs=f'{JAWS} random hands for each place, {TEETH} for the teeth', program=f'[rail_guides.py]({T}rail_guides.py), [rail_drive.py]({T}rail_drive.py)', command=[f'python {T}rail_guides.py', f'python {T}rail_drive.py'], **FIT),
    Campaign(key='iris_fits', question='Does OLGA Iris go together when no size is exact?', data={'iris': [T + 'results/iris_fits.csv', T + 'results/iris_fits_work.csv', T + 'results/iris_fits_hands.csv', T + 'results/iris_fits_sizes.csv']}, loaded='Every place where a bearing, a steel core or a soft sleeve meets a print, and where two prints go into each other', settings=IRIS_ERRORS,
             runs=f'{FINGERS} random hands', program=f'[iris_fits.py]({T}iris_fits.py)', command=f'python {T}iris_fits.py', answer=lambda c: f'work by hand in a typical hand: {plural_(round(count_of(c)[0]["places_p50"]))} straight from the printer, {plural_(round(count_of(c)[1]["places_p50"]))} after the test coupon',
             charts=iris_fit_charts, meaning=iris_fit_meaning, tables=iris_fit_tables, trust=FIT['trust'], more=[('the whole calculation', T + 'iris_fits.md'), ('all pages of this work', T + 'README.md')]),
    Campaign(key='both_fits', question='Do body, foot and robot plate fit?', data={'': [T + 'results/body_foot.csv']}, parts={'': ('link', 'rail')}, runs=f'Up to {FOOT} random hands for each place', program=f'[body_foot.py]({T}body_foot.py)', command=f'python {T}body_foot.py', **FIT | dict(loaded='The bodies of OLGA Link and OLGA Rail, the foot and the robot plate')),
    Campaign(key='made_parts', question='Can a shop make the parts within the drawing?', data={'': [T + 'results/made_parts.csv']}, parts={'': ('link', 'rail', 'iris')}, loaded='Every size that matters for a fit, on every part that is printed, milled or cut', settings=ERRORS,
             runs=lambda c: f'{len(features(c))} sizes, {number(T + "made_parts.py", chr(10) + r"N = ([0-9_]+)")} random parts for each', program=f'[made_parts.py]({T}made_parts.py)', command=f'python {T}made_parts.py',
             answer=lambda c: f'{sum(q[3]["outside_percent"] <= WORK for q in features(c))} of {len(features(c))} sizes come out right in 95 of 100 parts or more', charts=made_charts, meaning=made_meaning,
             trust='The errors of milled and cut parts are the ones that the shop publishes. For printed PET-CF there are few published errors, so many limits are our own estimate. Your printer decides.',
             tables=lambda c: [(f'All {len(features(c))} sizes', ['Hand', 'Part and size', 'Need, mm', 'First', 'Miss', 'At the end', 'Miss', 'Pieces in a hand', 'Hands with one that misses'],
                                [(h if h != 'both' else 'shared', n, b['need'], a['state'], pct(a['outside_percent'], ' '), b['state'], pct(b['outside_percent'], ' '), f'{b["pieces_per_hand"]:.0f}', pct(b['one_hand_has_one_outside_percent'], ' ')) for h, n, a, b in features(c)])],
             more=[('every size with its verdict', T + 'made_parts.md')]),
    Campaign(key='joint_fit', question='Does every joint go together?', data={'': ['bom/fit/link.csv', 'bom/fit/rail.csv', 'bom/fit/electronics.csv']}, parts={'': ('link', 'rail')}, loaded='Every screw, bearing, seal, plug and glued joint, in the order of the assembly', settings='Worst case of both parts. Where it is tight, also the usual case (997 of 1000)',
             runs=lambda c: f'{sum(len(r) for _, _, r in joints(c))} joints. {sum(COPY in str(r.get("source A")) for r in c.get("", 1))} rows of the list of OLGA Rail are taken over from the electronics list, they are counted once. A few joints of board, cables and robot stand in the list of OLGA Link and in the electronics list, so the total is a little too high. The {sum(count(r)[2] for _, _, r in joints(c))} wrong ones are all different',
             program='Lists made by hand from the CAD and the data sheets. The long chains come from the tolerance work', command='No program. By hand, see the pages under More',
             answer=lambda c: '{} fit, {} are tight, {} are wrong'.format(*(sum(q) for q in zip(*(count(r) for _, _, r in joints(c))))), charts=joint_charts, meaning=joint_meaning, tables=joint_tables,
             trust='Every size comes from the CAD, a drawing or a data sheet, and nothing was put together yet. Where a maker gives no size, the joint counts as tight.', more=[('OLGA Link', 'bom/fit/link.md'), ('OLGA Rail', 'bom/fit/rail.md'), ('electronics', 'bom/fit/electronics.md')]),
]
