"""Round parts: the tests with tubes that stand upright, made for OLGA Iris. All three hands do them.

Data: dev/simulation/mujoco/results/tubes/, made by tubes.py and tubes_report.py in that folder. What is counted was fixed in TUBES.md before the runs.
The panels "seen from above" are drawn to scale in points: one place, one dot.
"""
import math

import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, FancyBboxPatch, Polygon

from .core import HAND, Campaign, Chart, signed

M = 'dev/simulation/mujoco/'
R = M + 'results/tubes/'
HANDS = ('link', 'rail', 'iris')
SUM = R + 'summary.json'
PARTS = {'': ('link', 'rail', 'iris', 'motion_link', 'motion_rail', 'motion_iris')}
MAIN, SEES, NEAR = 25, 6, 3                                            # mm: gap of the main result, largest camera error, "near its mark"

TITLE = 'Round parts'
INTRO = """
OLGA Iris has three round fingers, OLGA Link and OLGA Rail have two flat ones. What does the third finger do for round parts, and what does it cost? Here every hand grips tubes that stand upright on a table.

The tubes are aluminum, 80 mm tall, with a 2.5 mm wall. The fingers reach 42 mm down over them. All fingers of a hand press with 60 N together, so 2 x 30 N or 3 x 20 N. The friction is 0.4, our value for metal. The plan was written down [before the runs](dev/simulation/mujoco/TUBES.md), with the limits and with what could speak against OLGA Iris.

Round parts in a bin, mixed with other parts, are on the page about [picking](docs/results/picking.md).
"""


# ================================================================ the numbers
def S(c):
    return c.get('', 0)


def one(rows, **k):
    q = [r for r in rows if all(r[a] == b for a, b in k.items())]
    if len(q) != 1:
        raise ValueError(f'{len(q)} rows for {k}')
    return q[0]


def tab(c, hand, gap=MAIN, sees=SEES, twice=0, mu=.4):
    return one(S(c)['table'], hand=hand, gap=gap, sees=sees, twice=twice, mu=mu)


def off(c, hand, D=40, mu=.4, twice=0):
    return one(S(c)['off'], hand=hand, D=D, mu=mu, twice=twice)


def at(q, e):
    return one(q['rows'], e=e)


def fell(r):
    """in words how many of the tubes the hand did not hold at the end"""
    return f", {r['lost']} of {r['of']} fell" if r['lost'] else ''


def pull(c, hand, D=40, way='middle', mu=.4):
    return one(S(c)['pull'], hand=hand, D=D, way=way, mu=mu)


def room(c, hand, D=40, field='row'):
    return one(S(c)['room'], hand=hand, D=D, field=field)['gap_mm']


def span(v, form='{:.0f}'):
    a, b = (form.format(x) for x in (min(v), max(v)))
    return a if a == b else f'{a} to {b}'


def share(t):
    return f"{100 * t['share'][0]:.0f} %"


# ================================================================ forms that only this page needs
def mix(a, b, t):
    """color between a and b, t = share of a"""
    return tuple(t * x + (1 - t) * y for x, y in zip(to_rgb(a), to_rgb(b)))


def panels(T, title, sub, rows, key='', h=124.0, under=46.0, row_name=26.0):
    """a card with one or more rows of three squares, one for each hand, measured in points. rows = [(name of the row, {hand: (draw, line under it)})]. draw(ax, x, y) gets the middle of its square"""
    wide, gap = 124.0, 16.0
    step = h + under
    names = row_name if any(n for n, _ in rows) else 0.0
    tall = len(rows) * (step + names) + (26 if key else 0)
    fig, ax = T.card(title, sub, plot=tall, top=12, bottom=6)
    ax.set_xlim(0, T.W - 2 * T.PAD)
    ax.set_ylim(tall, 0)
    ax.axis('off')
    for i, (name, one_row) in enumerate(rows):
        y0 = i * (step + names) + names
        if name:
            ax.text(0, y0 - 9, name, fontsize=T.TEXT, color=T.ink, va='baseline', fontweight='bold')
        for j, h_ in enumerate(HANDS):
            draw, line = one_row[h_]
            x0 = j * (wide + gap)
            ax.add_patch(FancyBboxPatch((x0, y0), wide, h, boxstyle='round,pad=0,rounding_size=6', fc=T.zone if T.mode == 'light' else '#23211f', ec='none', zorder=0))
            draw(ax, x0 + wide / 2, y0 + h / 2)
            ax.text(x0 + wide / 2, y0 + h + 18, HAND[h_], fontsize=T.TEXT, color=T.ink, ha='center', va='baseline')
            for k, words in enumerate(line.split('\n')):
                ax.text(x0 + wide / 2, y0 + h + 36 + 16 * k, words, fontsize=T.SMALL, color=T.soft, ha='center', va='baseline')
    if key:
        ax.text(0, tall - 7, key, fontsize=T.SMALL, color=T.soft, va='baseline')
    return fig


def fingers(T, ax, x, y, hand, r=54.0):
    """where the fingers are and which way they close. Not to scale. Two flat ones, or three round ones"""
    for a in (0, 180) if hand != 'iris' else (90, 210, 330):
        c, s = math.cos(math.radians(a)), -math.sin(math.radians(a))
        px, py = x + r * c, y + r * s
        if hand == 'iris':
            ax.add_patch(Circle((px, py), 6, fc=T.gray, ec='none', zorder=2))
        else:
            ax.add_patch(FancyBboxPatch((px - 2.5, py - 15), 5, 30, boxstyle='round,pad=0,rounding_size=2', fc=T.gray, ec='none', zorder=2))
        tip, tail = 32.0 - 54 + r, 42.0 - 54 + r                       # a small arrow that points to the middle
        ax.plot([x + tail * c, x + tip * c], [y + tail * s, y + tip * s], color=T.gray, lw=1.6, zorder=2)
        q = [(x + (tip - 1) * c, y + (tip - 1) * s)] + [(x + (tip + 5) * c - k * 3.6 * s, y + (tip + 5) * s + k * 3.6 * c) for k in (1, -1)]
        ax.add_patch(Polygon(q, closed=True, fc=T.gray, ec='none', zorder=2))


def turned(hand, px, py):
    """the simulation has finger 1 of OLGA Iris at 0 degrees, the picture has it on top"""
    return (-py, px) if hand == 'iris' else (px, py)


# ================================================================ 1: the robot
def marks(c):
    def draw(T):
        k = 8.4                                                        # points for 1 mm

        def target(hand):
            t = tab(c, hand)
            P = t['places']

            def go(ax, x, y):
                ax.add_patch(Circle((x, y), NEAR * k, fc='none', ec=T.limit_ink, lw=1.3, ls=(0, (4, 3)), zorder=3))
                for a, b in (((x - 7, x + 7), (y, y)), ((x, x), (y - 7, y + 7))):
                    ax.plot(a, b, color=T.soft, lw=1.2, zorder=1)
                T.dots(ax, [x + k * p[0] for p in P], [y - k * p[1] for p in P], T.hand[hand], size=4.2, z=4, alpha=.9)
            return go, f"{t['near']} of {t['tubes']} inside"
        n = tab(c, 'iris')['tubes']
        return panels(T, marks_title(c), f'Seen from above. Each dot is one tube, {n} for each hand. The dashed ring is {NEAR} mm around the mark', [('', {h: target(h) for h in HANDS})])
    return draw


def marks_title(c):
    q = {h: tab(c, h) for h in HANDS}
    return f"Camera up to {SEES} mm wrong: three fingers still put the tube on its mark" if q['iris']['near'] > max(q['link']['near'], q['rail']['near']) else f'Where the tubes stand when the camera is up to {SEES} mm wrong'


def gaps(c):
    def draw(T):
        G = sorted({t['gap'] for t in S(c)['table'] if (t['sees'], t['twice'], t['mu']) == (SEES, 0, .4)}, reverse=True)
        line, head, top = 23.0, 27.0, 30.0
        tall = top + len(G) * (head + 3 * line) + 6
        fig, ax = T.card('The third finger needs room between the tubes', f"Share of the tubes, {tab(c, 'iris')['tubes']} for each bar. The robot sees them up to {SEES} mm beside their true place", plot=tall, top=10, bottom=10)
        full, left, right = T.W - 2 * T.PAD, 42.0, 84.0
        ax.set_xlim(0, full)
        ax.set_ylim(tall, 0)
        ax.axis('off')
        x = 0.0
        for fc, ec, t, w in ((T.soft, 'none', f'{NEAR} mm or less off', 138), (mix(T.soft, T.surface, .35), 'none', 'further off', 104), ('none', T.rule, 'not on a mark', 120)):
            ax.add_patch(FancyBboxPatch((x + 1, 3), 12, 12, boxstyle='round,pad=0,rounding_size=2', fc=fc, ec=ec, lw=1.2, zorder=3))
            ax.text(x + 19, 14, t, fontsize=T.SMALL, color=T.soft, va='baseline')
            x += w
        y = top
        for g in G:
            ax.text(0, y + 18, f'{g:g} mm between the tubes', fontsize=T.TEXT, color=T.ink, va='baseline')
            y += head
            for h in HANDS:
                t, x0, room_ = tab(c, h, gap=g), left, full - left - right
                for v, fc, ec in ((t['near'], T.hand[h], 'none'), (t['further'], mix(T.hand[h], T.surface, .35), 'none'), (t['left'] + t['fallen'], 'none', T.rule)):
                    w = room_ * v / t['tubes']
                    if w > 0:
                        ax.add_patch(FancyBboxPatch((x0 + 1, y + 3), max(w - 2, .8), 15, boxstyle='round,pad=0,rounding_size=2', fc=fc, ec=ec, lw=1.1, zorder=3))
                    x0 += w
                ax.text(0, y + 15, h.title(), fontsize=T.SMALL, color=T.soft, va='baseline')
                ax.text(full, y + 15, f"{t['near']} of {t['tubes']}", fontsize=T.SMALL, color=T.ink, va='baseline', ha='right')
                y += line
        return fig
    return draw


def table_rows(c, keep):
    out = []
    for t in S(c)['table']:
        if keep(t):
            b = t['beside']
            out.append((f"{t['gap']:g} mm" if (t['sees'], t['twice'], t['mu']) == (SEES, 0, .4) else 'camera right, 25 mm' if not t['sees'] else 'gripped twice, 35 mm' if t['twice'] else f"friction {t['mu']:g}, 25 mm",
                        HAND[t['hand']], t['near'], t['further'], t['left'], t['fallen'], f"{100 * t['share'][0]:.0f} % ({100 * t['share'][1]:.0f} to {100 * t['share'][2]:.0f})", f"{b['median']:.1f} mm" if b else '', f"{t['table_s']:.0f} s" if t['table_s'] else ''))
    return out


def differences(c):
    return [(f"{d['gap']:g} mm", f"{HAND[d['first']]} against {HAND[d['second']]}", f"{signed(100 * d['difference'][0], 0)} points", f"{signed(100 * d['difference'][1], 0)} to {signed(100 * d['difference'][2], 0)}", 'yes' if d['clear'] else 'no')
            for d in S(c)['table_differences'] if (d['sees'], d['twice'], d['mu']) == (SEES, 0, .4)]


HEAD = ['Between the tubes', 'Hand', f'{NEAR} mm or less off', 'further off', 'left standing', 'fallen', f'share of {NEAR} mm or less (95 %)', 'median off the mark', 'six tubes take']


def robot_meaning(c):
    q, w = {h: tab(c, h) for h in HANDS}, {h: tab(c, h, gap=min(t['gap'] for t in S(c)['table'])) for h in HANDS}
    t2, i1 = {h: tab(c, h, gap=35, twice=1) for h in HANDS}, tab(c, 'iris', gap=35)
    lost = lambda t: t['left'] + t['fallen']
    return (f"With 25 mm between the tubes OLGA Iris put {q['iris']['near']} of {q['iris']['tubes']} tubes within {NEAR} mm of their mark, OLGA Link {q['link']['near']} and OLGA Rail {q['rail']['near']}. Two flat fingers push a tube to the middle in one direction only. In the other direction the error of the camera stays. That is why their dots lie on two lines: the robot turned the hand in one of two ways, to where it had the most room.\n\n"
            f"The price is room. With {w['iris']['gap']:g} mm between the tubes the three fingers fit around few of them, and OLGA Iris left {lost(w['iris'])} of {w['iris']['tubes']} behind. The two others left {lost(w['link'])} and {lost(w['rail'])}.\n\n"
            f"A hand with two fingers can do it too, when it grips every tube twice from two sides: {t2['link']['near']} (Link) and {t2['rail']['near']} (Rail) of {t2['rail']['tubes']} tubes, with 35 mm between them. Six tubes then take {t2['link']['table_s']:.0f} and {t2['rail']['table_s']:.0f} s. OLGA Iris needs {i1['table_s']:.0f} s with one grip.")


# ================================================================ 2: off the middle
def above(c, E=(4, 8)):
    def draw(T):
        k = 5.0

        def panel(hand, e):
            q = at(off(c, hand), e)

            def go(ax, x, y):
                fingers(T, ax, x, y, hand)
                ax.add_patch(Circle((x, y), e * k, fc='none', ec=T.soft, lw=1.2, ls=(0, (2, 2.5)), zorder=1))
                P = [turned(hand, a, b) for _, a, b in q['points']]
                T.dots(ax, [x + k * a for a, _ in P], [y - k * b for _, b in P], T.hand[hand], size=5, z=4)
            return go, f"up to {q['worst_held']:.1f} mm off" + (f"\n{q['lost']} of {q['of']} fell" if q['lost'] else '')
        return panels(T, 'Three fingers push a tube to the middle, two push it only sideways', 'Seen from above, 40 mm tube. Dotted ring: the tube before the grip. Dots: the same tube after the grip',
                      [(f'The tube stood {e:g} mm off the middle', {h: panel(h, e) for h in HANDS}) for e in E], under=46.0 + 16 * any(at(off(c, h), e)['lost'] for h in HANDS for e in E))
    return draw


def far(c):
    def draw(T):
        good = off(c, 'iris')['always_centred_up_to']
        fig, ax = T.card('Too far off the middle, a tube can jam in OLGA Iris', f'40 mm tube, friction 0.4, one grip, worst of 24 directions. Up to {good:g} mm off it still comes to the middle', plot=250, left=58, right=24, bottom=58, top=16)
        ax.set_xlim(0, 12.4)
        ax.set_ylim(0, 12.9)
        for h, lw in (('link', 7.0), ('rail', 2.5), ('iris', 3.0)):    # Link and Rail lie on each other: a wide line below, a thin one above
            r = [dict(e=0, worst_held=0)] + off(c, h)['rows']
            ax.plot([p['e'] for p in r], [p['worst_held'] for p in r], color=T.hand[h], lw=lw, zorder=3 if h == 'link' else 4)
            T.dots(ax, [p['e'] for p in r[1:]], [p['worst_held'] for p in r[1:]], T.hand[h], size=9 if h == 'link' else 6, z=3.5 if h == 'link' else 4.5)
            for p in r[1:]:
                if p['lost']:
                    ax.annotate(f"{p['lost']} of {p['of']} fell", (p['e'], p['worst_held']), xytext=(p['e'] + .7, p['worst_held'] - 2.6), ha='left', va='center', fontsize=T.SMALL, color=T.ink, zorder=6, arrowprops=dict(arrowstyle='-', color=T.soft, lw=1.1, shrinkA=2, shrinkB=5, relpos=(0, 1)))
        ax.annotate('OLGA Link (wide line) and\nOLGA Rail (thin line)', (7.4, 7.6), xytext=(.4, 10.4), ha='left', va='center', fontsize=T.SMALL, color=T.ink, zorder=6, arrowprops=dict(arrowstyle='-', color=T.soft, lw=1.1, shrinkA=4, shrinkB=2, relpos=(1, 0)))
        ax.annotate('OLGA Iris', (max(good - 1.2, 2), at(off(c, 'iris'), 2)['worst_held']), xytext=(0, 12), textcoords='offset points', ha='center', va='bottom', fontsize=T.SMALL, color=T.ink, zorder=6)
        ax.set_xticks(range(0, 13, 2))
        ax.set_yticks(range(0, 13, 2))
        ax.set_xlabel('Tube off the middle before the grip, mm', fontsize=T.SMALL, labelpad=8)
        ax.set_ylabel('After the grip, mm', fontsize=T.SMALL, labelpad=8)
        return fig
    return draw


def centre_meaning(c):
    i, f = off(c, 'iris'), {m: [off(c, 'iris', D=D, mu=m)['always_centred_up_to'] for D in (20, 40, 60, 80, 100)] for m in (.2, .3, .4, .6)}
    return (f"OLGA Iris centers a 40 mm tube from every side as long as it stands at most {i['always_centred_up_to']:g} mm off the middle. Further off it can jam between two fingers. The hand notices that, because its fingers stop too early or too late for the width of the tube, and can try again. Of the {at(i, 8)['of']} tubes that stood 8 mm off, {at(i, 8)['lost'] or 'none'} fell out of the hand.\n\n"
            f"The size of the tube and the friction change this limit: it is {span(f[.4], '{:g}')} mm for tubes from 20 to 100 mm at friction 0.4, {span(f[.2], '{:g}')} mm at 0.2 and {span(f[.6], '{:g}')} mm at 0.6. There 0 mm means that even 2 mm off was too much from one of the 24 sides. OLGA Link and OLGA Rail center only in the direction in which they close. Across it the tube stays where it was, up to {at(off(c, 'link'), 12)['worst']:.0f} mm off in this test. Nothing jams there.")


def centre_tables(c):
    Q = [off(c, h, D=D, twice=t) for h in HANDS for t in (0, 1) for D in (20, 40, 60, 80, 100)]
    cell = lambda q, e: f"{at(q, e)['mean']:.1f} / {at(q, e)['worst']:.1f}" + (f", {at(q, e)['lost']} lost" if at(q, e)['lost'] else '')
    return [('Every tube: mean and worst distance from the middle after the grip, in mm, friction 0.4. "Lost": not held at the end, of 24', ['Hand', 'Grips', 'Tube', '4 mm off before', '6 mm', '8 mm', '12 mm', '1 mm or less from every side, up to'],
             [(HAND[q['hand']], 2 if q['twice'] else 1, f"{q['D']:g} mm", cell(q, 4), cell(q, 6), cell(q, 8), cell(q, 12), f"{q['always_centred_up_to']:g} mm") for q in Q]),
            ('Friction: how far off OLGA Iris still centers a tube from every side', ['Tube', *(f'friction {m:g}' for m in (.2, .3, .4, .6))], [(f'{D:g} mm', *(f"{off(c, 'iris', D=D, mu=m)['always_centred_up_to']:g} mm" for m in (.2, .3, .4, .6))) for D in (20, 40, 60, 80, 100)])]


# ================================================================ 3: pull
def around(c):
    def draw(T):
        k, ring = .72, 50

        def panel(hand, way):
            q = pull(c, hand, way=way)

            def go(ax, x, y):
                ax.add_patch(Circle((x, y), ring * k, fc='none', ec=T.soft, lw=1.1, ls=(0, (2, 2.5)), zorder=3))
                P = [turned(hand, f * math.cos(math.radians(a)), f * math.sin(math.radians(a))) for a, f in q['by_direction']]
                ax.add_patch(Polygon([(x + k * a, y - k * b) for a, b in P], closed=True, fc=mix(T.hand[hand], T.surface, .35), ec=T.hand[hand], lw=2, joinstyle='round', zorder=2))
                ax.plot([x], [y], marker='+', color=T.ink, ms=7, mew=1.2, zorder=4)
                if hand != 'iris':                                     # which way the two fingers close
                    for s in (-1, 1):
                        ax.add_patch(FancyBboxPatch((x + s * 56 - 2.5, y - 12), 5, 24, boxstyle='round,pad=0,rounding_size=2', fc=T.gray, ec='none', zorder=2))
                else:
                    for a in (90, 210, 330):
                        ax.add_patch(Circle((x + 56 * math.cos(math.radians(a)), y - 56 * math.sin(math.radians(a))), 4.5, fc=T.gray, ec='none', zorder=2))
            return go, f"weakest {q['weakest']:.0f} N"
        return panels(T, 'Two fingers hold a tube well one way, three hold it in every direction', 'Pull until a 40 mm tube slips, seen from above. The further out the edge, the more it takes. Dotted ring: 50 N',
                      [('Pulled at the height of the fingers', {h: panel(h, 'middle') for h in HANDS}), ('Pulled at the lower end of the tube', {h: panel(h, 'end') for h in HANDS})])
    return draw


def sizes(c):
    def draw(T):
        D = (20, 40, 60, 80, 100)
        top = max(pull(c, h, D=d)['weakest'] for h in HANDS for d in D)
        fig, ax = T.card('The weakest direction, for tubes from 20 to 100 mm', 'Pull at the height of the fingers until the tube slips. All fingers press with 60 N together, friction 0.4', plot=230, left=52, right=92, bottom=58, top=16)
        ax.set_xlim(14, 104)
        ax.set_ylim(0, 1.12 * top)
        for h in HANDS:
            T.line(ax, D, [pull(c, h, D=d)['weakest'] for d in D], T.hand[h], HAND[h])
            T.dots(ax, D, [pull(c, h, D=d)['weakest'] for d in D], T.hand[h], size=7)
        ax.set_xticks(D)
        ax.set_xlabel('Diameter of the tube, mm', fontsize=T.SMALL, labelpad=8)
        ax.set_ylabel('Pull, N', fontsize=T.SMALL, labelpad=8)
        return fig
    return draw


def pull_meaning(c):
    m, e = {h: pull(c, h) for h in HANDS}, {h: pull(c, h, way='end') for h in HANDS}
    return (f"Pull a 40 mm tube sideways between the two fingers of OLGA Link or OLGA Rail, across the way they close, and it slips at {m['link']['weakest']:.0f} or {m['rail']['weakest']:.0f} N. Between the fingers of OLGA Iris it takes {m['iris']['weakest']:.0f} N in the weakest direction. All hands press with 60 N in total.\n\n"
            f"A bump at the lower end of the tube is worse, because it also tips the tube: {e['link']['weakest']:.0f}, {e['rail']['weakest']:.0f} and {e['iris']['weakest']:.0f} N. For a tube that is pushed into a hole or a machine the third finger helps most there.\n\n"
            "Straight up and down the number of fingers makes little difference. There only the friction and the total force count.")


def pull_tables(c):
    D = S(c)['down']
    return [('Every tube, friction 0.4: weakest and strongest direction', ['Hand', 'Tube', 'at the fingers, weakest', 'at the fingers, strongest', 'at the lower end, weakest', 'at the lower end, strongest'],
             [(HAND[h], f'{d} mm', *(f"{pull(c, h, D=d, way=w)[k]:.0f} N" for w in ('middle', 'end') for k in ('weakest', 'strongest'))) for h in HANDS for d in (20, 40, 60, 80, 100)]),
            ('Other friction, 40 mm tube: weakest direction at the fingers / at the lower end', ['Hand', *(f'friction {m:g}' for m in (.2, .3, .4, .6))], [(HAND[h], *(' / '.join(f"{pull(c, h, mu=m, way=w)['weakest']:.0f} N" for w in ('middle', 'end')) for m in (.2, .3, .4, .6))) for h in HANDS]),
            ('The check: pulled straight down, force at the slip divided by friction x force', ['Hand', 'lowest', 'highest'], [(HAND[h], f'{min(x):.2f}', f'{max(x):.2f}') for h in HANDS for x in [[q['ratio'] for q in D if q['hand'] == h]]])]


# ================================================================ 4: room
FIELD = (('row', 'In a row'), ('square', 'In a square pattern'), ('hexagon', 'In a honeycomb pattern'))


def room_chart(c):
    def draw(T):
        rows = [(name if h == 'link' else '', room(c, h, field=f), T.hand[h], f'{h.title()} {room(c, h, field=f):g} mm') for f, name in FIELD for h in HANDS]
        return T.bar_rows('How much room must be between 40 mm tubes?', 'Smallest gap that lets the hand get down over the tube in the middle and stay 1.5 mm away from all others', rows)
    return draw


def room_meaning(c):
    q = {(h, f): room(c, h, field=f) for h in HANDS for f, _ in FIELD}
    return (f"Between tubes in a row, or in a square pattern, OLGA Iris needs more room than the two others: {q['iris', 'row']:g} mm against {q['link', 'row']:g} mm, and {q['iris', 'square']:g} mm against {q['link', 'square']:g} mm for 40 mm tubes. In a honeycomb pattern it is the other way round, {q['iris', 'hexagon']:g} mm against {q['link', 'hexagon']:g} mm, because its three fingers fit into the three gaps.\n\n"
            "So a rack for OLGA Iris should have a honeycomb pattern.")


TRUST = ('The robot knows the width of every tube, and the friction is one number. Real friction changes from place to place. The soft pads, the bend of the printed fingers and the cables are not in the model. '
         'Two fingers with a V-shaped jaw would center a tube as well. We have not made such jaws, so they are not in this comparison.')
COMMON = dict(program=f'[`tubes.py`]({M}tubes.py) in MuJoCo, tables from [`tubes_report.py`]({M}tubes_report.py)', parts=PARTS, more=[('the plan, the limits and all tables', M + 'TUBES.md')])


def commands(what):
    return [f'python {M}tubes.py {what} --jobs 4', f'python {M}tubes_report.py']


CAMPAIGNS = [
    Campaign(
        key='round_table', question='Does the robot put round parts on their marks?', data={'': [SUM, R + 'table.csv']}, **COMMON,
        loaded=f'Six tubes of 25, 40 and 55 mm on a table, 10 to 35 mm apart. The camera sees each one up to {SEES} mm beside its true place',
        settings='CR3 arm at half of its top speed at most. Every hand gets the same tables, the same camera errors and the same program. Each tube is tried twice at most. Friction 0.4, in two controls 0.2 and 0.6',
        runs=lambda c: f"{S(c)['runs']['table'] / 6:.0f} tables, {S(c)['runs']['table']:.0f} tubes", command=commands('table'),
        answer=lambda c: f"With 25 mm between the tubes: Iris {tab(c, 'iris')['near']}, Link {tab(c, 'link')['near']}, Rail {tab(c, 'rail')['near']} of {tab(c, 'iris')['tubes']} within {NEAR} mm of the mark",
        charts=lambda c: [
            Chart('round_marks', 'Three squares seen from above, one for each hand, with the mark in the middle. ' + ' '.join(f"{HAND[h]}: {tab(c, h)['near']} of {tab(c, h)['tubes']} tubes inside the ring of {NEAR} mm, the furthest {tab(c, h)['beside']['max']:.1f} mm off." for h in HANDS), marks(c)),
            Chart('round_gaps', 'Bars for 35, 25, 15 and 10 mm between the tubes. ' + ' '.join(f"{g} mm: " + ', '.join(f"{h.title()} {tab(c, h, gap=g)['near']} near, {tab(c, h, gap=g)['left'] + tab(c, h, gap=g)['fallen']} not on a mark" for h in HANDS) + '.' for g in (35, 25, 15, 10)), gaps(c))],
        meaning=robot_meaning, trust=TRUST + ' All numbers of this test come from 30 tables. When none of 30 goes wrong, up to about one table in ten could still go wrong.',
        tables=lambda c: [('Every line: 30 tables with six tubes', HEAD, table_rows(c, lambda t: (t['sees'], t['twice'], t['mu']) == (SEES, 0, .4))),
                          ('The controls', ['Control', *HEAD[1:]], table_rows(c, lambda t: (t['sees'], t['twice'], t['mu']) != (SEES, 0, .4))),
                          ('The same tables compared one by one', ['Between the tubes', 'Compared', f'Difference in the share of {NEAR} mm or less', '95 % interval', 'Leaves out 0?'], differences(c))]),
    Campaign(
        key='round_centre', question='Does the grip pull a round part to the middle of the hand?', data={'': [SUM, R + 'off.csv']}, **COMMON,
        loaded='The hand comes down 0 to 12 mm beside the tube, in 24 directions. Tubes of 20 to 100 mm', settings='Friction 0.2, 0.3, 0.4 and 0.6. One grip, or two with the hand turned in between', runs=lambda c: f"{S(c)['runs']['off']:,.0f} grips", command=commands('off'),
        answer=lambda c: f"Iris yes, up to {off(c, 'iris')['always_centred_up_to']:g} mm off (40 mm tube). Link and Rail only in one direction",
        charts=lambda c: [
            Chart('round_centre', 'Two rows of three squares, seen from above. ' + ' '.join(f"Tube {e} mm off the middle before the grip, worst place after it: " + ', '.join(f"{HAND[h]} {at(off(c, h), e)['worst_held']:.1f} mm{fell(at(off(c, h), e))}" for h in HANDS) + '.' for e in (4, 8)), above(c)),
            Chart('round_centre_far', f'Lines: how far off the tube is after the grip, over how far off it was before. OLGA Link and OLGA Rail: the same as before. OLGA Iris: close to 0 up to {off(c, "iris")["always_centred_up_to"]:g} mm, then up to {max(r["worst_held"] for r in off(c, "iris")["rows"]):.1f} mm.', far(c))],
        meaning=centre_meaning, trust=TRUST, tables=centre_tables),
    Campaign(
        key='round_pull', question='How hard can you pull before a round part slips?', data={'': [SUM, R + 'pull.csv']}, **COMMON,
        loaded='A sideways pull that grows by 40 N per second until the tube slips, in 24 directions, at the height of the fingers or at the lower end of the tube', settings='Slip: 2 mm moved, 2 mm sunk or 5 degrees leaned. Tubes of 20 to 100 mm. Friction 0.4, for the 40 mm tube also 0.2, 0.3 and 0.6',
        runs=lambda c: f"{S(c)['runs']['pull']:,.0f} pulls", command=commands('pull'),
        answer=lambda c: 'Weakest direction, 40 mm tube: ' + ', '.join(f"{h.title()} {pull(c, h)['weakest']:.0f} N" for h in HANDS),
        charts=lambda c: [
            Chart('round_pull', 'Six shapes seen from above: the force until a 40 mm tube slips, in every direction. Weakest direction at the height of the fingers: ' + ', '.join(f"{HAND[h]} {pull(c, h)['weakest']:.0f} N" for h in HANDS) + '. At the lower end: ' + ', '.join(f"{HAND[h]} {pull(c, h, way='end')['weakest']:.0f} N" for h in HANDS) + '.', around(c)),
            Chart('round_pull_sizes', 'Lines over the diameter of the tube, weakest direction. ' + ' '.join(f"{HAND[h]}: {span([pull(c, h, D=d)['weakest'] for d in (20, 40, 60, 80, 100)])} N." for h in HANDS), sizes(c))],
        meaning=pull_meaning, trust=TRUST, tables=pull_tables),
    Campaign(
        key='round_room', question='How close together may round parts stand?', data={'': [SUM, R + 'room.csv']}, **COMMON,
        loaded='Tubes of 20 to 80 mm in a row, in a square pattern and in a honeycomb pattern', settings='The open hand stays 1.5 mm away from every other tube. It may turn to the side that has the most room', runs=lambda c: f"{S(c)['runs']['room']:.0f} patterns", command=commands('room'),
        answer=lambda c: f"40 mm tubes in a square pattern: Iris {room(c, 'iris', field='square'):g} mm, Link and Rail {span([room(c, h, field='square') for h in ('link', 'rail')], '{:g}')} mm. In a honeycomb Iris needs less",
        charts=lambda c: [Chart('round_room', 'Bars: smallest gap between 40 mm tubes. ' + ' '.join(f"{n}: " + ', '.join(f"{h.title()} {room(c, h, field=f):g} mm" for h in HANDS) + '.' for f, n in FIELD), room_chart(c))],
        meaning=room_meaning, trust='This is geometry from the CAD shapes, so it is the most certain result on this page. It counts only the open fingers at the height where they hold, not a camera or a cable beside the hand.',
        tables=lambda c: [('All tubes', ['Hand', 'Tube', *(n.lower() for _, n in FIELD)], [(HAND[h], f'{d} mm', *(f'{room(c, h, D=d, field=f):g} mm' for f, _ in FIELD)) for h in HANDS for d in (20, 40, 60, 80)])]),
]
