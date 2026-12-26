"""Data of the section "Tests and results" on the project page: site/data/results.json, read by site/results.js.

It is no page of docs/results and stands not in GROUPS. core.py calls write() at the end of every run and text() in the check mode.
The campaigns and their state come from the other modules, the numbers come from the same result files. A chart shows a hand only when the
campaign may show it. All others go to the list "waiting", with the reason and without a number.

A chart = one campaign. CHARTS names them in the order of the page, each with a function f(c) that gives a list of views:
    name    word on the button, only needed when there are several views
    text    ONE plain sentence for a builder
    form    'dots'   rows = [dict(name, hand, value, show, note, others, more)]        a dot per row against a limit, gray dots for the others
            'bars'   rows = [dict(name, bars=[dict(hand, value, show, lo, hi, note, worse)])]    one or two bars per row, also below zero. worse = gray
            'lines'  lines = [dict(hand, points)], x, y = words at the axes
    min, max, ticks, limit, limit_name, zone, unit, key    the frame, where the form needs it. zone = word on the bad side of the limit
    head, table    the same numbers as a table
show is the text for the reader: made here, so that a margin is rounded down here as on the other pages. hand is 'link', 'rail' or 'same' (both hands, or neither).
"""
import json
import math
import os
import re

from .core import FINAL, HAND, ROOT, down, listed, minus, signed

FILE = os.path.join(ROOT, 'site', 'data', 'results.json')
ABOUT = 'Written by python tools/results.py, do not edit. Everything is calculated or simulated, nothing was measured.'



def plain(t):
    """a text of a page without its marks: no links, no bold, no code"""
    t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t)
    return re.sub(r'\*\*|`', '', t).replace('<br>', ' ').strip()


def end(t):
    t = plain(t)
    return t if not t or t[-1] in '.!?' else t + '.'


def from_closed(points):
    """the table starts a little below 0 mm, where the pads press. A reader wants it from 0 on"""
    return [[0.0, at(points, 0.0)]] + [p for p in points if p[0] > 0]


def small(v):
    return round(float(v), 4)


def at(points, x):
    """value of a table between its points, as the control program reads it"""
    for (a, p), (b, q) in zip(points, points[1:]):
        if a <= x <= b:
            return p + (q - p) * (x - a) / (b - a) if b > a else q
    return points[0][1] if x < points[0][0] else points[-1][1]


# ================================================================ margins
def margins(c):
    from . import strength as S
    h, out = c.hands()[0], []
    # a run writes case after case, S.cases gives the weakest case first and in it the weakest part first
    for key, names, word in (('Work', S.DAILY, 'our limit'), ('Stops and mounting', S.SPECIAL, 'our limit'), ('Accidents', S.ACCIDENT, 'limit in an accident')):
        q = S.cases(c, h, names)
        if not q:
            continue
        bad, low = [k for k in q if k[2][0]['margin'] < 1], q[0]
        part, m = S.short(low[2][0]['part']), down(low[2][0]['margin'])
        name = low[1][0].lower() + low[1][1:]
        if names is S.DAILY:
            text = (f'At work every part stays inside our limit, but the reserve is small: the lowest margin is {m}, {part}, load "{name}".' if not bad else
                    f'At work {len(bad)} of {len(q)} loads go over our limit: the lowest margin is {m}, {part}, load "{name}".')
        elif names is S.SPECIAL:
            text = f'{len(bad)} of these {len(q)} loads are over our limit: the lowest margin is {m}, {part}, load "{name}".' if bad else f'None of these {len(q)} loads is over our limit. The lowest margin is {m}, {part}.'
        else:
            text = f'{len(bad)} of these {len(q)} accidents are too much for a part: it bends for good, slips or breaks. The lowest margin is {m}, {part}, load "{name}".' if bad else f'None of these {len(q)} accidents is too much for a part. The lowest margin is {m}, {part}.'
        rows = [dict(name=n, hand=h, value=small(p[0]['margin']), show=down(p[0]['margin']), note=S.short(p[0]['part']), others=[small(r['margin']) for r in p[1:5]],
                     more=[[S.short(r['part']), down(r['margin'], 2)] for r in p[:5]]) for _, n, p in q]
        out.append(dict(name=key, text=text, form='dots', rows=rows, min=0, max=4, ticks=[0, 1, 2, 3, 4], limit=1, limit_name=f'1 = {word}', zone='too much', unit='',
                        key=('1 = metal or plastic bends for good. For screws and glue 1 is our own limit for accidents. ' if names is S.ACCIDENT else 'Margin: allowed stress divided by calculated stress. ') + 'Big dot: the weakest part. Gray: the next four, up to 4.',
                        head=['Load', 'Part', 'Margin'], table=[[n, S.short(r['part']), down(r['margin'], 2)] for _, n, p in q for r in p[:5]]))
    return out


def finger(c):
    from . import fingers as F, strength as S
    q = F.hard_rows(c)                                                 # the same rows as on the page, also the grip for hours
    moves = {f'{F.LOAD[l]}, {F.PART[p]}': r['moves_at_load_mm'] for p, l, r in F.hard(c)}
    n, _, low = q[0]
    text = f'Every load in this chart stays inside our limit. The lowest margin is {down(low)}, load "{n[0].lower() + n[1:]}".' if low >= 1 else f'{sum(m < 1 for _, _, m in q)} of {len(q)} loads on a finger are over our limit. The lowest margin is {down(low)}, load "{n[0].lower() + n[1:]}".'
    s = next((k for k in S.CAMPAIGNS if k.key == 'strength_rail'), None)
    one = {}
    for names in (S.SPECIAL, S.ACCIDENT) if s and s.ok('rail') else ():
        for k, _, rows in S.cases(s, 'rail', names):
            v = [r['margin'] for r in rows if r['part'].startswith('Hard Finger')]
            if v and k in ('one_finger_limit', 'motor_7Nm_one_finger'):
                one[k] = min(v)
    if len(one) == 2:
        text += f' It gets worse when one finger takes the full force alone: then the margin is {down(one["one_finger_limit"])}. When the motor runs wild against one finger it is only {down(one["motor_7Nm_one_finger"])}, too much for the finger. Both loads stand in the strength chart.'
    for r in c.get('', 1):
        if r['gap_starts_below_preload_N'] > r['preload_N']:
            text += f' Do not use the {F.part(r["part"])} mm finger at 100 N: its foot lifts from the seat.'
    return [dict(text=text, form='dots', min=0, max=4, ticks=[0, 1, 2, 3, 4], limit=1, limit_name='1 = our limit', zone='too much', unit='',
                 key='Margin: allowed stress divided by calculated stress. Both hands use the same fingers. The movement is at the point of the load, 5 mm below the tip.',
                 rows=[dict(name=n, hand='same', value=small(m), show=down(m), note='', others=[], more=[['margin', down(m, 2)]] + ([['moves', f'{F.mm(moves[n])} mm']] if n in moves else [])) for n, _, m in q],
                 head=['Load', 'Margin', 'Movement at the load'], table=[[n, down(m, 2), f'{F.mm(moves[n])} mm' if n in moves else ''] for n, _, m in q])]


# ================================================================ grip, waiting, give, play
def grip(c):
    from .grip_and_motion import Drive
    H, D = c.hands(), {h: c.get(h) for h in c.hands()}
    limit = {h: D[h]['grip']['max_N'] for h in H}
    long_ = {h: D[h]['grip']['long_N'] for h in H}
    V = {h: Drive(D[h]) for h in H}
    left = {h: [[float(o), V[h].alone(o)] for o in V[h].openings()] for h in H}      # the friction of motor and gear is off
    lo_hi = lambda h, q: (min(v for o, v in q[h] if o <= V[h].top), max(v for o, v in q[h] if o <= V[h].top))
    a = '. '.join(f'{HAND[h]} {lo_hi(h, long_)[0]:.0f} to {lo_hi(h, long_)[1]:.0f} N' + (f' for parts up to {V[h].top:g} mm, wider only the springs hold with about {V[h].springs(D[h]["opening"][1]):.0f} N' if V[h].top < D[h]['opening'][1] else '') for h in H)
    b = ', '.join(f'{HAND[h]} with {lo_hi(h, left)[0]:.0f} to {lo_hi(h, left)[1]:.0f} N' for h in H)

    def view(q, name, text, **k):
        top = max(v for h in H for _, v in q[h])
        xs = list(range(0, int(max(p[0] for h in H for p in q[h])) + 1, 20))
        return dict(name=name, text=text, form='lines', x='Opening in mm', y='Force on each finger in N', unit='N', x_unit='mm', digits=0, step=2, lines=[dict(hand=h, points=[[round(x, 2), round(v, 2)] for x, v in q[h]]) for h in H],
                    max=20 * math.ceil(max(top, k.get('limit', 0)) * 1.02 / 20), head=['Opening', *(HAND[h] for h in H)], table=[[f'{x} mm', *(f'{at(q[h], x):.0f} N' if x <= q[h][-1][0] else 'not calculated' for h in H)] for x in xs], **k)
    one = {f'{v:g}' for v in limit.values()}
    return [view(long_, 'For hours', f'This is what each finger can press for hours: {a}.',
                 **(dict(limit=max(limit.values()), limit_name=f'{one.pop()} N, most for a short grip') if len(one) == 1 else {})),
            view(left, 'Without power', f'When the power is gone only the springs press: {b}.', key='The friction of motor and gear is taken off.' + ''.join(f' For {HAND[h]} it is calculated up to {V[h].top:g} mm.' for h in H if V[h].top < D[h]['opening'][1]))]


def wait(c):
    H, D = c.hands(), {h: c.get(h) for h in c.hands()}
    q = {}
    for h in H:                                                        # torque = force of a finger x change of the opening per turn of the motor
        q[h] = from_closed([[r[1], r[3] * r[2] / 1000 / D[h]['heat']['for_ever_Nm'] * 100] for r in D[h]['curve']])
    text = ', '.join(f'{HAND[h]} may wait up to {D[h]["wait_opening_mm"]:g} mm open' for h in H)
    if 'link' in H and (D['link'].get('park') or {}).get('stays_without_power'):
        text += ', and parked fully open OLGA Link needs no motor force at all'
    over = [(h, D[h]['wait_opening_mm'], at(q[h], D[h]['wait_opening_mm'])) for h in H]
    over = ''.join(f' At {x:g} mm {HAND[h]} is at {v:.0f} %, a little over the line.' for h, x, v in over if v > 100.5)
    top = max(v for h in H for _, v in q[h])
    return [dict(text=text + '.', form='lines', x='Opening in mm', y='Load of the motor in %', unit='%', x_unit='mm', digits=0, step=2, max=50 * math.ceil(top / 50), limit=100, limit_name='100% = limit', zone='too warm',
                 key='The motor holds the hand open against the springs. 100 % is what it may do for ever without getting too warm. Friction is not counted.' + over,
                 lines=[dict(hand=h, points=[[round(x, 2), round(v, 2)] for x, v in q[h]]) for h in H],
                 head=['Opening', *(HAND[h] for h in H)], table=[[f'{x} mm', *(f'{at(q[h], x):.0f} %' for h in H)] for x in range(0, 141, 20)])]


def give(c):
    from . import strength as S
    H = c.hands()
    g = {(h, w): S.give(c, h, w) for h in H for w, _ in S.WAYS}
    top = max(g.values())
    return [dict(text=' '.join(f'With 50 N a fingertip of {HAND[h]} moves {g[h, "grip"]:.2g} mm in the grip and {g[h, "side"]:.2g} mm from the side.' for h in H), form='bars', min=0, max=top, unit='mm',
                 rows=[dict(name=n, bars=[dict(hand=h, value=small(g[h, w]), show=f'{g[h, w]:.2g} mm') for h in H]) for w, n in S.WAYS], key='At the worst opening, without play.',
                 head=['Load', *(HAND[h] for h in H)], table=[[n, *(f'{g[h, w]:.2f} mm' for h in H)] for w, n in S.WAYS])]


def play(c):
    H, D = c.hands(), {h: c.get(h) for h in c.hands()}
    pressed = {}
    for h in H:                                                        # the second value stands only in the note of motion.json
        m = re.search(r'springs pressing it is ([\d.]+)', D[h]['play_note'])
        if m:
            pressed[h] = float(m[1])
    rows = [('Springs press, the normal case', pressed), ('Springs do not press', {h: D[h]['play_mm'] for h in H})]
    if len(pressed) < len(H):
        rows = rows[1:]
    text = 'While the springs press, a fingertip has ' + ' and '.join(f'{pressed[h]:.2f} mm of play on {HAND[h]}' for h in H) + '.' if len(rows) == 2 else 'Without the springs a fingertip has ' + ' and '.join(f'{D[h]["play_mm"]:.2f} mm of play on {HAND[h]}' for h in H) + '.'
    return [dict(text=text, form='bars', min=0, max=max(v for _, q in rows for v in q.values()), unit='mm', key='One fingertip, the usual hand, both ways added.',
                 rows=[dict(name=n, bars=[dict(hand=h, value=small(q[h]), show=f'{q[h]:.2f} mm') for h in H]) for n, q in rows], head=['', *(HAND[h] for h in H)], table=[[n, *(f'{q[h]:.2f} mm' for h in H)] for n, q in rows])]


# ================================================================ which size decides what
def sizes(c):
    from . import design_experiments as E
    h, out = c.hands()[0], []
    D = E.effects(c, h)
    for key, name, words in (('give_side_mm', 'Give from the side', 'the give from the side'), ('grip_hours_N', 'Grip for hours', 'the grip for hours with a closed hand'), ('wait_mm', 'Waiting open', 'the widest opening for waiting'), ('mass_g', 'Mass', 'the mass')):
        _, _, better, n, unit, _ = E.ANSWER[h][key]
        now, q = D[key][0], E.sorted_effects(c, h, key)
        if not q[0]:
            continue
        real = lambda k: signed(D[key][1][k], n, f' {unit}')
        word = lambda v: 'better' if v * better > 0 else 'worse'
        k, v = q[0][0]
        first = E.step(h, k)
        lazy = [E.SIZE[h][k][1] for k, _ in q[1]]
        out.append(dict(name=name, text=f'For {words} this change matters most: {first[0].lower() + first[1:]}, {signed(v, 0)} % ({real(k)}). The hand as designed has {now:.{n}f} {unit}.' + (f' Under 1 %: {listed(lazy)}.' if lazy else ''),
                        form='bars', min=min(0, *(small(v) for _, v in q[0])), max=max(0, *(small(v) for _, v in q[0])), unit='%', key=f'{COLOR[h]}: better. Gray: worse. Left of the line: less. Right of it: more. This study has its own, simpler model, so its values differ a little from the strength run.',
                        rows=[dict(name=E.step(h, k), bars=[dict(hand=h, value=small(v), show=f'{signed(v, 0)} %', worse=v * better < 0, note=f'{real(k)}, {word(v)}')]) for k, v in q[0]],
                        head=['Change', name, 'In percent', ''], table=[[E.step(h, k), real(k), f'{signed(v, 0)} %', word(v)] for k, v in q[0]] + [[E.step(h, k), real(k) if real(k)[0] != '0' else f'0 {unit}', 'under 1 %', ''] for k, _ in q[1]]))
    return out


COLOR = {'link': 'Orange', 'rail': 'Blue'}


# ================================================================ picking
def bins(c):
    from . import picking as P
    H, B = c.hands(), P.bins_of(c)
    m = {(b, h): P.moved(c, h, b) for b in B for h in H}               # (parts moved, range), the same numbers as on the page
    pct = lambda b, h: m[b, h][0]['pct']
    of = lambda b, h: f'{m[b, h][0]["good"]} of {m[b, h][0]["of"]} parts, 95 % range {m[b, h][1][0]:.0f} to {m[b, h][1][1]:.0f} %'
    ends = lambda h: (min(pct(b, h) for b in B), max(pct(b, h) for b in B))
    return [dict(text=listed([f'{HAND[h]} moved {ends(h)[0]:.0f} to {ends(h)[1]:.0f} % of the parts' for h in H]) + ', depending on the container. The others stayed in it.', form='bars', min=0, max=100, unit='%',
                 key='A full bar is all parts. Thin line: 95 % range. The program knows where every part lies, a real camera makes errors.',
                 rows=[dict(name=P.name(b), bars=[dict(hand=h, value=small(pct(b, h)), show=f'{pct(b, h):.0f} %', lo=small(m[b, h][1][0]), hi=small(m[b, h][1][1]), note=of(b, h)) for h in H]) for b in B],
                 head=['Container', *(HAND[h] for h in H)], table=[[P.name(b), *(f'{pct(b, h):.0f} %, {of(b, h)}' for h in H)] for b in B])]


def left_over(c):
    from . import picking as P
    H, Q, name = c.hands(), P.reasons(c), lambda k: P.WHY.get(k, k)
    all_ = {h: sum(P.get(c, h, b, 'summary.json')['parts'] for b in P.bins_of(c)) for h in H}
    n = {(k, h): sum(v for (_, q), v in Q[k].items() if q == h) for k in Q for h in H}
    left = sum(n.values())
    if not left:
        return [dict(text='No part stayed behind in any run.', form='bars', min=0, max=100, unit='%', rows=[dict(name='Parts that stayed', bars=[dict(hand=h, value=0, show='0 %') for h in H])], head=['', *(HAND[h] for h in H)], table=[['Parts that stayed', *('0' for h in H)]])]
    first = next(iter(Q))
    share = lambda k, h: 100 * n[k, h] / all_[h]
    return [dict(text=f'The most frequent reason: {name(first)[0].lower() + name(first)[1:]}, {100 * sum(n[first, h] for h in H) / left:.0f} % of the parts that stay.', form='bars', min=0, max=max(share(k, h) for k in Q for h in H), unit='%',
                 key='Percent of all parts, all containers together.', rows=[dict(name=name(k), bars=[dict(hand=h, value=small(share(k, h)), show=f'{share(k, h):.0f} %' if share(k, h) >= .5 or not n[k, h] else '<1 %', note=f'{n[k, h]} of {all_[h]} parts') for h in H]) for k in Q],
                 head=['Reason', *(HAND[h] for h in H)], table=[[name(k), *(f'{n[k, h]} of {all_[h]}' for h in H)] for k in Q])]


# ================================================================ the file
CHARTS = {'strength_rail': margins, 'strength_link': margins, 'hard_finger': finger, 'grip_over_opening': grip, 'wait_open': wait, 'fingertip_give': give, 'play': play, 'rail_sizes': sizes, 'bins': bins, 'left_over': left_over}


def place(c, F):
    return next(dict(page=r['page'], anchor=r['anchor']) for r in F[c.group]['records'] if r['key'] == c.key)


def missing(c):
    """what is not final yet, one line per hand, and why, in words for a reader of the page"""
    out = []
    picking = c.group == 'picking'
    for h, s in c.states.items():
        if s.word != FINAL and not c.ok(h):
            out.append(dict(hand=h or 'same', state=s.word, why='We changed the hands after the last run.' if picking else ' '.join(filter(None, [f'The parts of {HAND[h]} have changed since the last run.' if h and 'parts of' in s.why else end(s.why), end(c.running.get(h, ''))]))))
    return out


def true_minus(x):
    return minus(x) if isinstance(x, str) else [true_minus(v) for v in x] if isinstance(x, (list, tuple)) else {k: true_minus(v) for k, v in x.items()} if isinstance(x, dict) else x


def data(Ms, F):
    """(contents of the file, names of the charts that could not be made)"""
    C, bad = {c.key: c for M in Ms.values() for c in M.CAMPAIGNS}, []
    charts, waiting = [], []
    for key, make in CHARTS.items():
        c = C.get(key)
        if c is None or c.group not in F:
            bad.append(f'{key}: its page could not be read')           # no chart is better than an old one
            continue
        q = dict(key=key, question=c.question, **place(c, F), missing=missing(c))
        if not c.hands():
            waiting.append(q | dict(will=[f'{Ms["picking"].RUNS} random fillings for each hand and each container.'] if c.group == 'picking' else [end(t.split('<br>')[0]) for t in (c.loaded,) if isinstance(t, str) and t]))
            continue
        try:
            charts.append(q | dict(hands=[h for h in c.hands() if h], older=c.old(), date=max(c.states[h].date for h in c.hands()), views=true_minus(make(c))))
        except Exception as e:
            bad.append(f'{key}: {type(e).__name__}: {e}')
    groups = [dict(title=d['title'], page=f'docs/results/{g}.md', records=[dict(question=r['question'], anchor=r['anchor'], final=r['state'] == FINAL, state=r['state'], answer=minus(plain(('older parts: ' if r['older'] else '') + r['answer']))) for r in d['records']]) for g, d in F.items()]
    every = [r for g in groups for r in g['records']]
    return dict(about=ABOUT, records=len(every), final=sum(r['final'] for r in every), charts=charts, waiting=waiting, groups=groups), bad


def text(Ms, F):
    d, bad = data(Ms, F)
    return json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('},{', '},\n{') + '\n', bad


def write(Ms, F):
    """writes the file. Gives the list of charts that could not be made"""
    from .core import write as put
    t, bad = text(Ms, F)
    new = put(FILE, t)
    print(f'{"site/data/results.json":26} ' + ('written' if new else 'as before') + f', {len(t) / 1000:.0f} kB')
    for b in bad:
        print('NOT ON THE WEBSITE: ' + b)
    return bad
