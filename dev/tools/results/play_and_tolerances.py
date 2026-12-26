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
TITLE = 'Play and tolerances'
INTRO = f"""
No part has exactly the size of the drawing. A printed hole comes out smaller, a bearing is a little thinner. We built up to {ALL} hands in the computer, each one with other random errors, and counted how many miss what they need.

Every place in a hand is counted on its own. A real hand must get all of them right at the same time, so more hands need some work than one line alone says.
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


def before_after(T_, title, sub, rows, color):
    """a gray dot before, a colored one after, and a line between them. rows = [(name, before, after)]"""
    q = [(n, [a, b], f'was {pct(a)}, now {pct(b)}' if pct(a) != pct(b) else f'before and now {pct(b)}') for n, a, b in rows]
    fig = T_.dot_rows(title, sub, q, color, limit=WORK, limit_name=f'over {WORK:g}%: work by hand', zone='', xmax=100, ticks=[0, 25, 50, 75, 100], worst=lambda v: v[-1], unit='%', side='right')
    for i, (_, a, b) in enumerate(rows):
        fig.axes[0].plot([a, b], [i * 46 + 33] * 2, color=T_.gray, lw=2, zorder=3)
    return fig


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
                  lambda T_: before_after(T_, title, f'How many of 100 miss. Gray: as first drawn. Color: after the build steps.' + rest.replace(' places miss in less than 1 of 100', ' places: under 1'), show, color(T_)))]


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
        L.append(f'- **{SHORT.get(r[0], r[0])}:** {pct(out_(r[2]), " ")} of the {plural(r[3])} still miss. What to do: {r[4][0].lower() + r[4][1:] if not STEP.match(r[4]) else what_to_do(c, r[4])}.')
    if hard:
        L.insert(1, '')
    if some:
        L += ['', f'Tight, look at them on the bench: {listed([f"\"{SHORT.get(r[0], r[0])}\" ({pct(out_(r[2]), " ")})" for r in some])}.']
    more = [q for q in others(c) if q[4]]
    if more:
        L += ['', f'**{len(more)} more places also need work.** They are not in the chart, because the hand works without them. {"The worst" if len(more) > 3 else "They are"}:', '']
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
    c = next(q for q in CAMPAIGNS if q.key == f'{h}_fits')
    if not c.ok(h):
        return []
    if h == 'link':
        rows = [r for r in c.get(h, 1) if r['state'] == 'after the coupon' and r['stack'].startswith('Play of one fingertip without spring force')]
        return [(f'OLGA Link, {q} open' if q != '0 mm' else 'OLGA Link, closed', r) for r in rows for q in [r['stack'].split(', ')[-1]]]
    return [('OLGA Rail, one shim', r) for r in c.get(h, 1) if r['state'] == 'our pages today' and r['stack'].startswith('Free play at one fingertip, springs do not press')]


def need(r):
    """upper end of what the row needs"""
    return float(re.findall(r'[\d.]+', r['need'])[-1])


def play_charts(c):
    P = {h: play_of(c, h) for h in c.hands()}
    names = ('While the springs press', 'Springs do not press')
    rows = [(n, {h: P[h][i] for h in P}) for i, n in enumerate(names)]
    title = f'With the springs a fingertip has only {" and ".join(f"{p[0]:.2f}" for p in P.values())} mm of play'
    out = [Chart('play', '; '.join(f'{n}: ' + ', '.join(f'{HAND[h]} {v[h]:.2f} mm' for h in v) for n, v in rows) + '.', lambda T_: T_.bar_rows(
        title, 'Way of a fingertip when you push and pull it lightly. Usual value, worst opening.', [(n if i == 0 else '', v[h], T_.hand[h], f'{HAND[h]} {v[h]:.2f} mm') for n, v in rows for i, h in enumerate(v)]))]
    R = [(h, n, r) for h in c.hands() for n, r in random_play(h)]
    if R:
        top = max(max(r['worst_hi'], need(r)) for _, _, r in R)
        bad = max(R, key=lambda q: q[2]['outside_percent'])
        title2 = f'Without springs {pct(bad[2]["outside_percent"], " ")} of the {HAND[bad[0]]} hands have more play than we want' if bad[2]['outside_percent'] > 1 else 'Without springs nearly all hands stay inside our goal'

        def draw(T_):
            K = 50.0
            fig, ax = T_.card(title2, 'Random hands, in mm. Thick: 997 of 1000. Thin: worst case. Dot: middle. Dashed: our goal.', plot=K * len(R), bottom=42, top=8)
            ax.set_xlim(0, round(top + .05, 1))
            ax.set_ylim(K * len(R), 0)
            ax.grid(False)
            ax.set_yticks([])
            t = [i / 5 for i in range(int(top * 5) + 1)]
            for i, (h, n, r) in enumerate(R):
                y = i * K + 35
                T_.names(ax, i * K + 18, n, f'{r["usual_lo"]:.2f} to {r["usual_hi"]:.2f} mm'.replace(' ', '\u00a0'))
                for q in t:
                    ax.plot([q, q], [y - 8, y + 8], color=T_.edge, lw=1, zorder=1)
                ax.plot([r['worst_lo'], r['worst_hi']], [y, y], color=T_.gray, lw=2, zorder=2)
                ax.plot([r['usual_lo'], r['usual_hi']], [y, y], color=T_.hand[h], lw=8, zorder=3, solid_capstyle='butt')
                T_.dots(ax, [r['mean']], [y], T_.hand[h], size=11, z=5)
                ax.plot([need(r)] * 2, [y - 12, y + 12], color=T_.limit_ink, lw=1.5, ls=(0, (4, 2.5)), zorder=6)
            ax.set_xticks(t)
            ax.set_xticklabels([f'{q:.1f}' for q in t])
            for s in ('left', 'bottom'):
                ax.spines[s].set_visible(False)
            return fig
        out.append(Chart('play_range', 'Play without the springs in random hands. ' + '; '.join(f'{n}: {r["usual_lo"]:.2f} to {r["usual_hi"]:.2f} mm, middle {r["mean"]:.2f}, goal {need(r):g} or less, {pct(r["outside_percent"], " ")} outside' for _, n, r in R) + '.', draw))
    return out


def play_meaning(c):
    P = {h: play_of(c, h) for h in c.hands()}
    L = ['In normal work the springs press everything to one side, and a fingertip has nearly no play: ' + ', '.join(f'{p[0]:.2f} mm on {HAND[h]}' for h, p in P.items()) + '.',
         'When you grip about as hard as the springs push, or pull a finger harder than that, the play of gear or cam appears: ' + ', '.join(f'{p[1]:.2f} mm on {HAND[h]}' for h, p in P.items()) + '. So stay away from that force for exact work.']
    for h, p in P.items():
        m = [r['mean'] for _, r in random_play(h)]
        if m and abs(p[1] - max(m)) > .2 * p[1]:
            L.append(f'For {HAND[h]} our two calculations do not agree: the short one gives {p[1]:.2f} mm, the random hands give {max(m):.2f} mm in the middle. Plan with the larger one.')
    return ' '.join(L)


# ================================================================ every made part
FEATURE = {
    'Front and Back Shell: flatness of the rail seat': 'Shells: flat seat of the rail',
    'Front and Back Shell: seat of the 688 bearing': 'Shells: seat of bearing 688',
    'Inner and Outer Arm: seat of the 695 bearing': 'Arms: seat of bearing 695',
    'Inner and Outer Arm: hole for the 8 mm pins': 'Arms: hole for the 8 mm pins',
    'Knuckle Seat: slot for the key of the finger': 'Knuckle: slot for the finger',
    'Inner Arm: depth of the sleeve pocket': 'Arm: depth of the sleeve pocket',
    'Knuckle Seat: holes for the 5 mm pins': 'Knuckle: holes for 5 mm pins',
    'Shells: Foot Strip, how much it stands out': 'Foot strip does not stand out',
    'Hard Finger 62: key in the milled groove of the Jaw (Rail)': 'Finger: key in the jaw',
    'Rack Gauge (tool): thickness': 'Rack gauge, a tool: thickness',
    'Pin Gauge (tool): notch 0.30': 'Pin gauge, a tool: notch',
    'Rear Door: lug, hole for the M3 insert': 'Rear door: hole for the insert',
}


def features(c):
    """[(hand, name, first state, last state)], the worst one at the end first. The file has one row for each state, in the order of the work"""
    g = {}
    for r in c.get():
        g.setdefault((r['hand'], r['stack']), []).append(r)
    return sorted(((h, n, v[0], v[-1]) for (h, n), v in g.items()), key=lambda q: -q[3]['outside_percent'])


def made_charts(c):
    F = features(c)
    n = sum(q[3]['outside_percent'] > WORK for q in F)
    q = [(f'{FEATURE.get(s, s.split(": ")[-1])}', a['outside_percent'], b['outside_percent']) for _, s, a, b in F[:12]]
    title = f'{len(F) - n} of {len(F)} sizes come out right, {n} need work by hand' if n else f'All {len(F)} sizes come out right in 95 of 100 parts or more'
    return [Chart('made_parts', f'{title}. The worst ones: ' + '; '.join(f'{s}: before {pct(a)}, now {pct(b)}' for s, a, b in q) + '.',
                  lambda T_: before_after(T_, title, f'The {len(q)} worst sizes, how many of 100 parts miss. Gray: as made. Color: after drill or sandpaper.', q, T_.same))]


def made_meaning(c):
    F = features(c)
    bad, metal = [q for q in F if q[3]['outside_percent'] > WORK], [q for q in F if q[3]['state'] == 'with the mark proposed']
    whose = {'both': 'both hands', 'Link': 'OLGA Link', 'Rail': 'OLGA Rail'}
    L = [f'Print the test coupon first, and try each of these {len(bad)} sizes before you glue or screw. The others come out right in 95 of 100 parts or more.' if bad else 'Print the test coupon first. Then all sizes come out right in 95 of 100 parts or more.', '']
    L += [f'- **{n}** ({whose[h]}): {pct(b["outside_percent"], " ")} miss, {b["state"]}.' for h, n, _, b in bad]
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
    L += [f'- **{r["joint"]}** ({n}). {r["on the bench"]}' for n, r in bad]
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
    Campaign(key='play', question='How much play does a fingertip have?', data={h: [f'mechanical/{h}/motion.json'] for h in ('link', 'rail')}, loaded='One fingertip, pushed one way and pulled back, without bending anything',
             settings='The bars: usual play of bearings, gear or cam and gearbox, added up. The ranges: random hands from the tolerance work', runs=f'Random hands: {ALL} for OLGA Link, {TEETH} for OLGA Rail',
             program='[calc.py of OLGA Link](mechanical/link/calc.py) and [of OLGA Rail](mechanical/rail/calc.py), [link_drive.py](mechanical/tolerances/link_drive.py), [rail_drive.py](mechanical/tolerances/rail_drive.py)', command=['python mechanical/link/calc.py --json', 'python mechanical/rail/calc.py --json', f'python {T}link_drive.py', f'python {T}rail_drive.py'], also=[('link_fits', T + 'results/link_drive.csv'), ('rail_fits', T + 'results/rail_drive.csv')],
             answer=lambda c: 'with the springs ' + ', '.join(f'{HAND[h]} {play_of(c, h)[0]:.2f} mm' for h in c.hands()) + '. Without them ' + ', '.join(f'{play_of(c, h)[1]:.2f} mm' for h in c.hands()), charts=play_charts, meaning=play_meaning,
             trust='The play inside the motor comes from its data sheet, the play of the bearings from their class. The gap of printed and milled parts is a guess until somebody has measured the first hand. The bend under load is not in it: see [how far a fingertip gives way](docs/results/strength.md#how-far-does-a-fingertip-give-way).',
             tables=lambda c: [('All numbers of the charts', ['Play of one fingertip', 'With the springs, mm', 'Without, mm'], [(HAND[h], *(f'{v:.2f}' for v in play_of(c, h))) for h in c.hands()])]
             + [(f'Random hands without the springs, {HAND[h]}', ['Place', 'Middle, mm', 'Usual, 997 of 1000', 'Worst case', 'Goal', 'Outside the goal'], [(n, f'{r["mean"]:.2f}', f'{r["usual_lo"]:.2f} to {r["usual_hi"]:.2f}', f'{r["worst_lo"]:.2f} to {r["worst_hi"]:.2f}', r['need'], pct(r['outside_percent'], ' ')) for n, r in random_play(h)]) for h in c.hands() if random_play(h)],
             more=[('test: play', 'dev/tests/protocols/3_play_and_stiffness.md')]),
    Campaign(key='link_fits', question='Does OLGA Link go together when no size is exact?', data={'link': [T + 'results/link_arms.csv', T + 'results/link_drive.csv']}, runs=f'Up to {ALL} random hands for each place, {ARMS} where the arms move', program=f'[link_arms.py]({T}link_arms.py), [link_drive.py]({T}link_drive.py)', command=[f'python {T}link_arms.py', f'python {T}link_drive.py'], **FIT),
    Campaign(key='rail_fits', question='Does OLGA Rail go together when no size is exact?', data={'rail': [T + 'results/rail_guides.csv', T + 'results/rail_drive.csv']}, runs=f'{JAWS} random hands for each place, {TEETH} for the teeth', program=f'[rail_guides.py]({T}rail_guides.py), [rail_drive.py]({T}rail_drive.py)', command=[f'python {T}rail_guides.py', f'python {T}rail_drive.py'], **FIT),
    Campaign(key='both_fits', question='Do body, foot and robot plate fit?', data={'': [T + 'results/body_foot.csv']}, parts={'': ('link', 'rail')}, runs=f'Up to {FOOT} random hands for each place', program=f'[body_foot.py]({T}body_foot.py)', command=f'python {T}body_foot.py', **FIT | dict(loaded='The bodies of both hands, the foot and the robot plate')),
    Campaign(key='made_parts', question='Can a shop make the parts within the drawing?', data={'': [T + 'results/made_parts.csv']}, parts={'': ('link', 'rail')}, loaded='Every size that matters for a fit, on every part that is printed, milled or cut', settings=ERRORS,
             runs=lambda c: f'{len(features(c))} sizes, {number(T + "made_parts.py", chr(10) + r"N = ([0-9_]+)")} random parts for each', program=f'[made_parts.py]({T}made_parts.py)', command=f'python {T}made_parts.py',
             answer=lambda c: f'{sum(q[3]["outside_percent"] <= WORK for q in features(c))} of {len(features(c))} sizes come out right in 95 of 100 parts or more', charts=made_charts, meaning=made_meaning,
             trust='The errors of milled and cut parts are the ones that the shop publishes. For printed PET-CF there are few published errors, so many limits are our own estimate. Your printer decides.',
             tables=lambda c: [(f'All {len(features(c))} sizes', ['Hand', 'Part and size', 'Need, mm', 'First', 'Miss', 'At the end', 'Miss', 'Pieces in a hand', 'Hands with one that misses'],
                                [(h, n, b['need'], a['state'], pct(a['outside_percent'], ' '), b['state'], pct(b['outside_percent'], ' '), f'{b["pieces_per_hand"]:.0f}', pct(b['one_hand_has_one_outside_percent'], ' ')) for h, n, a, b in features(c)])],
             more=[('every size with its verdict', T + 'made_parts.md')]),
    Campaign(key='joint_fit', question='Does every joint go together?', data={'': ['bom/fit/link.csv', 'bom/fit/rail.csv', 'bom/fit/electronics.csv']}, parts={'': ('link', 'rail')}, loaded='Every screw, bearing, seal, plug and glued joint, in the order of the assembly', settings='Worst case of both parts. Where it is tight, also the usual case (997 of 1000)',
             runs=lambda c: f'{sum(len(r) for _, _, r in joints(c))} joints. {sum(COPY in str(r.get("source A")) for r in c.get("", 1))} rows of the list of OLGA Rail are taken over from the electronics list, they are counted once. A few joints of board, cables and robot stand in the list of OLGA Link and in the electronics list, so the total is a little too high. The {sum(count(r)[2] for _, _, r in joints(c))} wrong ones are all different',
             program='Lists made by hand from the CAD and the data sheets. The long chains come from the tolerance work', command='No program. By hand, see the pages under More',
             answer=lambda c: '{} fit, {} are tight, {} are wrong'.format(*(sum(q) for q in zip(*(count(r) for _, _, r in joints(c))))), charts=joint_charts, meaning=joint_meaning, tables=joint_tables,
             trust='Every size comes from the CAD, a drawing or a data sheet, and nothing was put together yet. Where a maker gives no size, the joint counts as tight.', more=[('OLGA Link', 'bom/fit/link.md'), ('OLGA Rail', 'bom/fit/rail.md'), ('electronics', 'bom/fit/electronics.md')]),
]
