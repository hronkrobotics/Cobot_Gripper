"""Data of the section "Tests and results" on the project page: dev/site/data/results.json, read by dev/site/js/results.js.

It is no page of docs/results and stands not in GROUPS. core.py calls write() at the end of every run and text() in the check mode.
The campaigns and their state come from the other modules, the numbers come from the same result files. A chart shows a hand only when the
campaign may show it. All others go to the list "waiting", with the reason and without a number.

A chart = one campaign. CHARTS names them in the order of the page, each with a function f(c) that gives a list of views:
    name    word on the button, only needed when there are several views
    text    ONE plain sentence for a builder
    form    'share'  rows = [dict(name, note, hand, value, show, more)]               a bar per row: how much of its limit is used. more = [[value, words]] for the box
            'bars'   rows = [dict(name, bars=[dict(hand, value, show, lo, hi, note, worse)])]    one or two bars per row, also below zero. worse = gray
            'lines'  lines = [dict(hand, points)], x, y = words at the axes
    min, max, limit, limit_name, zone, unit, key    the frame, where the form needs it. zone = word on the bad side of the limit
    head, table    the same numbers as a table
show is the text for the reader, made here, so that it is rounded here as on the other pages. hand is 'link', 'rail', 'iris' or 'same' (all hands, or none).
"""
import json
import math
import os
import re

from .core import FINAL, HAND, ROOT, down, listed, minus, signed

FILE = os.path.join(ROOT, 'dev', 'site', 'data', 'results.json')
ABOUT = 'Written by python dev/tools/results.py, do not edit. Everything is calculated or simulated, nothing was measured.'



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


def in_order(c):
    """the hands of a campaign, in every chart in the same order"""
    return sorted(c.hands(), key=list(HAND).index)


def at(points, x):
    """value of a table between its points, as the control program reads it"""
    for (a, p), (b, q) in zip(points, points[1:]):
        if a <= x <= b:
            return p + (q - p) * (x - a) / (b - a) if b > a else q
    return points[0][1] if x < points[0][0] else points[-1][1]


# ================================================================ how much of its limit a part uses
FAR = 150                                                              # percent. A longer bar is cut here, its number stays true


def share_view(**k):
    return dict(form='share', max=FAR, limit=100, limit_name='100 % = our limit', zone='too much', unit='%') | k


def margins(c):
    from . import strength as S
    h, out = c.hands()[0], []
    pct = lambda r: f'{S.used(r)} %'
    for key, names, limit in (('Work', S.DAILY, 'our limit'), ('Stops, screws', S.SPECIAL, 'our limit'), ('Accidents', S.ACCIDENT, 'limit in an accident')):
        q = S.cases(c, h, names)
        if not q:
            continue
        bad, (_, load, first) = [k for k in q if k[2][0]['margin'] < 1], q[0]
        worst = f'the {S.short(first[0]["part"])} {S.uses(first[0]["part"])} {pct(first[0])} of it (load: {S.small(load)})'
        many = f'{len(bad)} of these {len(q)} {"accidents" if names is S.ACCIDENT else "loads"} {"is" if len(bad) == 1 else "are"}'
        if names is S.DAILY:
            parts = S.by_part(c, h, names)
            over = sum(r['margin'] < 1 for r, _ in parts)
            text = f'At work {"every part stays inside our limit" if not over else f"{over} of {len(parts)} parts {"goes" if over == 1 else "go"} over our limit"}. The highest: {worst}.'
            rows = [dict(name=S.big(S.short(r['part'])), note=S.small(n), hand=h, value=S.used(r), show=pct(r), more=sorted(([pct(x), S.small(m)] for _, m, p in q for x in p if x['part'] == r['part']), key=lambda y: -int(y[0].split()[0]))[:4]) for r, n in parts[:S.SHOWN]]
            words = 'One bar for each part, with the load that uses it most.'
        else:
            text = f'{many} {"too much for a part: it bends for good, slips or breaks" if names is S.ACCIDENT else "over our limit"}. The highest: {worst}.' if bad else f'None of these {len(q)} loads is over the limit. The highest: {worst}.'
            rows = [dict(name=S.big(S.small(n)), note=S.short(p[0]['part']), hand=h, value=S.used(p[0]), show=pct(p[0]), more=[[pct(r), S.short(r['part'])] for r in p[:4]]) for _, n, p in q]
            words = 'One bar for each load, with its weakest part.'
        out.append(share_view(name=key, text=text, rows=rows, limit_name=f'100 % = {limit}',
                              key=words + (' 100 % = metal or plastic bends for good. For screws and glue it is our own limit for accidents.' if names is S.ACCIDENT else ' Our limit lies well below the point where the part bends for good.'),
                              head=['Load', 'Part', 'Share of the limit'], table=[[n, S.short(r['part']), pct(r)] for _, n, p in q for r in p[:5]]))
    return out


def finger(c):
    from . import fingers as F, strength as S
    q = F.hard_rows(c)                                                 # the same rows as on the page, also the grip for hours
    moves = {f'{F.LOAD[l]}, {F.PART[p]}': r['moves_at_load_mm'] for p, l, r in F.hard(c)}
    use = F.share
    n, _, low = q[0]
    text = f'Every load in this chart stays inside our limit. The highest: {use(low)} % with the load "{n[0].lower() + n[1:]}".' if low >= 1 else f'{sum(m < 1 for _, _, m in q)} of {len(q)} loads on a finger are over our limit. The highest: {use(low)} % with the load "{n[0].lower() + n[1:]}".'
    s = next((k for k in S.CAMPAIGNS if k.key == 'strength_rail'), None)
    one = {}
    for names in (S.SPECIAL, S.ACCIDENT) if s and s.ok('rail') else ():
        for k, _, rows in S.cases(s, 'rail', names):
            v = [r['margin'] for r in rows if r['part'].startswith('Hard Finger')]
            if v and k in ('one_finger_limit', 'motor_7Nm_one_finger'):
                one[k] = min(v)
    if len(one) == 2:
        text += f' When one finger takes the full force alone it is {use(one["one_finger_limit"])} %. When the motor runs wild against one finger it is {use(one["motor_7Nm_one_finger"])} % of the limit in an accident. Both loads stand in the strength chart of OLGA Rail.'
    for r in c.get('', 1):
        if r['gap_starts_below_preload_N'] > r['preload_N']:
            text += f' Do not use the {F.part(r["part"])} mm finger at 100 N: its foot lifts from the seat.'
    return [share_view(text=text, key='OLGA Link and OLGA Rail use the same fingers. The movement is at the point of the load, 5 mm below the tip.',
                       rows=[dict(name=n.rpartition(', ')[0], note=f'finger of {n.rpartition(", ")[2]}', hand='same', value=use(m), show=f'{use(m)} %', more=[[f'{use(m)} %', 'of our limit']] + ([[f'{F.mm(moves[n])} mm', 'movement at the load']] if n in moves else [])) for n, _, m in q],
                       head=['Load', 'Share of the limit', 'Movement at the load'], table=[[n, f'{use(m)} %', f'{F.mm(moves[n])} mm' if n in moves else ''] for n, _, m in q])]


# ================================================================ grip, waiting, give, play
def grip(c):
    from .grip_and_motion import drives, first, lasts
    H, V = in_order(c), drives(c)
    way = lambda h: [float(q) for q in V[h].openings() if q >= first(V[h])] if V[h].n > 2 else [float(q) for q in V[h].openings()]      # OLGA Iris cannot close below 3 mm
    hours = {h: [[o, lasts(h, V[h], o)] for o in way(h)] for h in H}
    left = {h: [[o, V[h].alone(o)] for o in way(h)] for h in H}         # the friction of motor and gear is off
    say = lambda q: listed([f'{at(q[h], 80):.0f} N with {HAND[h]}' for h in H])
    more = [h for h in H if V[h].n > 2]
    a = f'On a part of 80 mm each finger can press for hours: {say(hours)}.' + ''.join(f' {HAND[h]} has three fingers, so all of them together give {V[h].n * at(hours[h], 80):.0f} N, ' + ' and '.join(f'{HAND[k]} {2 * at(hours[k], 80):.0f} N' for k in H if k != h) + '.' for h in more)
    b = f'When the power is gone only the springs press. On a part of 80 mm each finger still gives {say(left)}.'

    def view(q, name, text, wider, **k):
        none = lambda h, x: f'closes to {V[h].d["opening"][0]:.0f} mm' if x < q[h][0][0] else wider
        top = max(v for h in H for _, v in q[h])
        xs = list(range(0, int(max(p[0] for h in H for p in q[h])) + 1, 20))
        return dict(name=name, text=text, form='lines', x='Opening in mm', y='Force on each finger in N', unit='N', x_unit='mm', digits=0, step=2, lines=[dict(hand=h, points=[[round(x, 2), round(v, 2)] for x, v in q[h]]) for h in H],
                    max=20 * math.ceil(top * 1.02 / 20), head=['Opening', *(HAND[h] for h in H)], table=[[f'{x} mm', *(f'{at(q[h], x):.0f} N' if q[h][0][0] <= x <= q[h][-1][0] else none(h, x) for h in H)] for x in xs], **k)
    return [view(hours, 'For hours', a, 'springs only', key='The smaller one of two limits: what the motor can hold without getting too hot, and what the plastic can carry without creeping.' + ''.join(f' {HAND[h]}: wider than {V[h].top:g} mm only the springs hold.' for h in H if V[h].top < V[h].d['opening'][1])),
            view(left, 'Without power', b, 'not calculated', key='The friction of motor and gear is taken off.' + ''.join(f' For {HAND[h]} it is calculated up to {V[h].top:g} mm.' for h in H if V[h].top < V[h].d['opening'][1]))]


def wait(c):
    from .grip_and_motion import NEAR_CLOSED, drives, small_waiting
    H, V = in_order(c), drives(c)
    D, q = {h: V[h].d for h in H}, {}
    for h in H:                                                        # torque = force of a finger x change of the opening per turn of the motor
        q[h] = from_closed([[r[1], V[h].waiting(r[1])] for r in sorted(D[h]['curve'], key=lambda r: r[1])])
    hot = [h for h in H if not small_waiting(V[h])]
    text = ' and '.join(f'{HAND[h]} may wait up to {D[h]["wait_opening_mm"]:g} mm open' for h in hot)
    if 'link' in H and (D['link'].get('park') or {}).get('stays_without_power'):
        text += '. Fully open OLGA Link can park without any motor force'
    for h in H:
        if h not in hot:
            text += f'. The motor of {HAND[h]} never gets too warm, but let it wait at {NEAR_CLOSED} mm or less: if a part fails, the springs snap it shut'
    over = [(h, D[h]['wait_opening_mm'], at(q[h], D[h]['wait_opening_mm'])) for h in hot]
    over = ''.join(f' At {x:g} mm {HAND[h]} is at {v:.0f} %, a little over the line.' for h, x, v in over if v > 100.5)
    top = max(v for h in H for _, v in q[h])
    return [dict(text=text + '.', form='lines', x='Opening in mm', y='Load of the motor in %', unit='%', x_unit='mm', digits=0, step=2, max=50 * math.ceil(top / 50), limit=100, limit_name='100% = limit', zone='too warm',
                 key='The motor holds the hand open against the springs. 100 % is what it may do for ever without getting too warm. Friction is not counted.' + over,
                 lines=[dict(hand=h, points=[[round(x, 2), round(v, 2)] for x, v in q[h]]) for h in H],
                 head=['Opening', *(HAND[h] for h in H)], table=[[f'{x} mm', *(f'{at(q[h], x):.0f} %' for h in H)] for x in range(0, 141, 20)])]


def give(c):
    from . import strength as S
    H = in_order(c)
    g = {(h, w): S.give(c, h, w) for h in H for w, _ in S.WAYS}
    top = max(g.values())
    return [dict(text='Under 50 N a fingertip moves this far in the grip and from the side: ' + listed([f'{HAND[h]} {g[h, "grip"]:.2g} and {g[h, "side"]:.2g} mm' for h in H]).replace(' and OLGA', ', OLGA') + '.', form='bars', min=0, max=top, unit='mm',
                 rows=[dict(name=n, bars=[dict(hand=h, value=small(g[h, w]), show=f'{g[h, w]:.2g} mm') for h in H]) for w, n in S.WAYS], key='At the worst opening, without play.',
                 head=['Load', *(HAND[h] for h in H)], table=[[n, *(f'{g[h, w]:.2f} mm' for h in H)] for w, n in S.WAYS])]


def play(c):
    H, D = in_order(c), {h: c.get(h) for h in c.hands()}
    pressed = {}
    for h in H:                                                        # the second value stands only in the note of motion.json
        m = re.search(r'springs pressing it is ([\d.]+)', D[h]['play_note'])
        if m:
            pressed[h] = float(m[1])
    rows = [('Springs press, the normal case', pressed), ('Springs do not press', {h: D[h]['play_mm'] for h in H})]
    if len(pressed) < len(H):
        rows = rows[1:]
    free = pressed if len(rows) == 2 else {h: D[h]['play_mm'] for h in H}
    text = ('While the springs press' if len(rows) == 2 else 'Without the springs') + ', the play of a fingertip is ' + listed([f'{free[h]:.2f} mm on {HAND[h]}' for h in H]) + '.'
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


COLOR = {'link': 'Orange', 'rail': 'Blue', 'iris': 'Purple'}


# ================================================================ picking
def bins(c):
    from . import picking as P
    H, B = c.hands(), P.bins_of(c)
    m = {(b, h): P.moved(c, h, b) for b in B for h in H}               # (parts moved, range), the same numbers as on the page
    pct = lambda b, h: m[b, h][0]['pct']
    of = lambda b, h: f'{m[b, h][0]["good"]} of {m[b, h][0]["of"]} parts, 95 % range {m[b, h][1][0]:.0f} to {m[b, h][1][1]:.0f} %'
    return [dict(text=' '.join(f'Out of the {P.say_bin(b).split(" (")[0]} ' + listed([f'{HAND[h]} took {P.percent(pct(b, h))} % of the parts' if h == H[0] else f'{HAND[h]} {P.percent(pct(b, h))} %' for h in H]) + '.' for b in B), form='bars', min=0, max=100, unit='%',
                 key='A full bar is all parts. Thin line: 95 % range. The program knows where every part lies, a real camera makes errors.',
                 rows=[dict(name=P.name(b), bars=[dict(hand=h, value=small(pct(b, h)), show=f'{P.percent(pct(b, h))} %', lo=small(m[b, h][1][0]), hi=small(m[b, h][1][1]), note=of(b, h)) for h in H]) for b in B],
                 head=['Container', *(HAND[h] for h in H)], table=[[P.name(b), *(f'{pct(b, h):.0f} %, {of(b, h)}' for h in H)] for b in B])]


def left_over(c):
    from . import picking as P
    H, Q, ALL = in_order(c), P.reasons_in_short(c), P.reasons(c)
    n = {(k, h): sum(v for (_, q), v in Q[k].items() if q == h) for k in Q for h in H}
    stay = {h: sum(n[k, h] for k in Q) or 1 for h in H}
    if not sum(n.values()):
        return [dict(text='No part stayed behind in any run.', form='bars', min=0, max=100, unit='%', rows=[dict(name='Parts that stayed', bars=[dict(hand=h, value=0, show='0 %') for h in H])], head=['', *(HAND[h] for h in H)], table=[['Parts that stayed', *('0' for h in H)]])]
    share = lambda k, h: 100 * n[k, h] / stay[h]
    of = lambda h, word: sum(share(k, h) for k in Q if word in k)
    two = [h for h in H if h != 'iris']
    wall, parts = all(of(h, 'wall') > 75 for h in two), 'iris' in H and of('iris', 'parts') > 75
    text = (f'With {" and ".join(HAND[h] for h in two)} a wall is nearly always in the way.' if wall else 'Walls and other parts are in the way.') + (f' With {HAND["iris"]} it is mostly other parts, because three fingers need free space on three sides.' if parts else '')
    return [dict(text=text, form='bars', min=0, max=max(share(k, h) for k in Q for h in H), unit='%',
                 key=f'{listed([P.name(b) for b in P.bins_of(c)])}. Of all parts that a hand left behind, how many stayed for this reason. The bars of one hand add up to 100 %.', rows=[dict(name=k, bars=[dict(hand=h, value=small(share(k, h)), show=f'{share(k, h):.0f} %' if share(k, h) >= .5 or not n[k, h] else '<1 %', note=f'{n[k, h]} of {stay[h]} parts that stayed') for h in H]) for k in Q],
                 head=['Reason', *(HAND[h] for h in H)], table=[[P.WHY.get(k, k), *(str(sum(x for (_, q), x in v.items() if q == h)) for h in H)] for k, v in ALL.items()])]


# ================================================================ tubes that stand upright
def tubes_marks(c):
    from . import round_parts as P
    H, G = P.HANDS, sorted({t['gap'] for t in P.S(c)['table'] if (t['sees'], t['twice'], t['mu']) == (P.SEES, 0, .4)}, reverse=True)
    t = {(g, h): P.tab(c, h, gap=g) for g in G for h in H}
    main = [t[P.MAIN, h] for h in H]
    pct = lambda q: f"{100 * q['share'][0]:.0f} %"
    return [dict(text=f"With {P.MAIN} mm between the tubes {HAND['iris']} puts {pct(main[2])} of them within {P.NEAR} mm of their mark, {HAND['link']} {pct(main[0])} and {HAND['rail']} {pct(main[1])}.", form='bars', min=0, max=100, unit='%',
                 key=f'Share of the tubes that stand {P.NEAR} mm or less beside their mark at the end. Thin line: 95 % range. The camera sees every tube up to {P.SEES} mm beside its true place. A tube that is left where it was or falls over counts as a miss.',
                 rows=[dict(name=f'{g:g} mm between the tubes', bars=[dict(hand=h, value=small(100 * q['share'][0]), show=pct(q), lo=small(100 * q['share'][1]), hi=small(100 * q['share'][2]), note=f"{q['near']} of {q['tubes']} tubes, {q['left'] + q['fallen']} not on a mark at all") for h in H for q in [t[g, h]]]) for g in G],
                 head=['Between the tubes', *(HAND[h] for h in H)], table=[[f'{g:g} mm', *(f"{t[g, h]['near']} of {t[g, h]['tubes']}" for h in H)] for g in G])]


def tubes_centre(c):
    from . import round_parts as P
    H, E = P.HANDS, (4, 6, 8, 12)
    q = {(e, h): P.at(P.off(c, h), e) for e in E for h in H}
    good = P.off(c, 'iris')['always_centred_up_to']
    return [dict(text=f"{HAND['iris']} pulls a 40 mm tube to the middle from every side when it stands up to {good:g} mm off. Further off the tube can jam between two fingers. The hand feels that, and the robot tries once more.", form='bars', min=0, max=max(max(E), *(q[e, h]['worst_held'] for e in E for h in H)), unit='mm',
                 key='How far beside the middle of the hand the tube stands after one grip: the worst of 24 directions, friction 0.4. Two flat fingers pull it to the middle in one direction only.',
                 rows=[dict(name=f'{e} mm off before the grip' + ''.join(f", {HAND[h]} dropped {q[e, h]['lost']} of {q[e, h]['of']}" for h in H if q[e, h]['lost']), bars=[dict(hand=h, value=small(q[e, h]['worst_held']), show=f"{q[e, h]['worst_held']:.1f} mm", note=f"{q[e, h]['centred']} of {q[e, h]['of']} directions end 1 mm or less off{P.fell(q[e, h])}") for h in H]) for e in E],
                 head=['Before the grip', *(HAND[h] for h in H)], table=[[f'{e} mm off', *(f"{q[e, h]['worst_held']:.1f} mm{P.fell(q[e, h])}" for h in H)] for e in E])]


def tubes_pull(c):
    from . import round_parts as P
    H, D = P.HANDS, (20, 40, 60, 80, 100)
    out = []
    for way, name, words in (('middle', 'At the fingers', 'at the height of the fingers'), ('end', 'At the lower end', 'at its lower end')):
        q = {(d, h): P.pull(c, h, D=d, way=way) for d in D for h in H}
        out.append(dict(name=name, text=f"Pulled sideways {words}, a 40 mm tube slips at {q[40, 'iris']['weakest']:.0f} N in {HAND['iris']}, at {q[40, 'link']['weakest']:.0f} N in {HAND['link']} and at {q[40, 'rail']['weakest']:.0f} N in {HAND['rail']}.", form='bars', min=0, max=max(v['weakest'] for v in q.values()), unit='N',
                        key='Weakest of 24 directions. All fingers of a hand press with 60 N together, friction 0.4.', rows=[dict(name=f'{d} mm tube', bars=[dict(hand=h, value=small(q[d, h]['weakest']), show=f"{q[d, h]['weakest']:.0f} N", note=f"strongest direction {q[d, h]['strongest']:.0f} N") for h in H]) for d in D],
                        head=['Tube', *(HAND[h] for h in H)], table=[[f'{d} mm', *(f"{q[d, h]['weakest']:.0f} N" for h in H)] for d in D]))
    return out


def tubes_room(c):
    from . import round_parts as P
    H = P.HANDS
    q = {(f, h): P.room(c, h, field=f) for f, _ in P.FIELD for h in H}
    return [dict(text=f"Between 40 mm tubes in a row {HAND['iris']} needs {q['row', 'iris']:g} mm of free space. The two other hands turn their fingers to the free side and need none.", form='bars', min=0, max=max(q.values()), unit='mm',
                 key='Smallest gap between the tubes that still lets the open hand get down over the one in the middle and stay 1.5 mm away from all others.',
                 rows=[dict(name=n, bars=[dict(hand=h, value=small(q[f, h]), show=f'{q[f, h]:g} mm') for h in H]) for f, n in P.FIELD], head=['Tubes', *(HAND[h] for h in H)], table=[[n, *(f'{q[f, h]:g} mm' for h in H)] for f, n in P.FIELD])]


# ================================================================ the file
CHARTS = {'strength_rail': margins, 'strength_link': margins, 'strength_iris': margins, 'hard_finger': finger, 'grip_over_opening': grip, 'wait_open': wait, 'fingertip_give': give, 'play': play, 'rail_sizes': sizes, 'bins': bins, 'left_over': left_over,
          'round_table': tubes_marks, 'round_centre': tubes_centre, 'round_pull': tubes_pull, 'round_room': tubes_room}


def place(c, F):
    return next(dict(page=r['page'], anchor=r['anchor']) for r in F[c.group]['records'] if r['key'] == c.key)


def missing(c):
    """what is not final yet, one line per hand, and why, in words for a reader of the page"""
    out = []
    for h, s in c.states.items():
        if s.word != FINAL and not c.ok(h):
            out.append(dict(hand=h or 'same', state=s.word, why=' '.join(filter(None, [f'The parts of {HAND[h]} have changed since the last run.' if h and 'parts of' in s.why else end(s.why), end(c.running.get(h, ''))]))))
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
            waiting.append(q | dict(will=[end(t.split('<br>')[0]) for t in (c.loaded,) if isinstance(t, str) and t]))
            continue
        try:
            charts.append(q | dict(hands=[h for h in c.hands() if h], older=c.old(), date=max(c.states[h].date for h in c.hands()), views=true_minus(make(c))))
        except Exception as e:
            bad.append(f'{key}: {type(e).__name__}: {e}')
    groups = [dict(title=d['title'], page=f'docs/results/{g}.md', records=[dict(question=r['question'], anchor=r['anchor'], final=r['state'] == FINAL, state=r['state'], answer=minus(plain(r['answer']))) for r in d['records']]) for g, d in F.items()]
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
    print(f'{"dev/site/data/results.json":26} ' + ('written' if new else 'as before') + f', {len(t) / 1000:.0f} kB')
    for b in bad:
        print('NOT ON THE WEBSITE: ' + b)
    return bad
