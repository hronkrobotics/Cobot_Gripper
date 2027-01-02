"""Grip force, waiting open, speed, power cut, heat. The first three read motion.json, the others dev/tests/expected.json."""
import bisect
import math
import re

from .core import HAND, Campaign, Chart, listed, load, program

TITLE = 'Grip and motion'
INTRO = """
How hard does a hand hold, how fast does it move, and what happens when the power goes away? The motor closes the fingers, and springs help it to hold. The curves come from the table `motion.json`. The control program of the hand uses the same table.

Forces are for one finger, unless a chart says all fingers together. 10 N is about the weight of 1 kg.
"""
H = ('link', 'rail')
THREE = (*H, 'iris')
MOTION = {h: [f'mechanical/{h}/motion.json'] for h in (*H, 'iris')}
RING, RINGS = 'dev/simulation/experiments/iris/ring.py', 'dev/simulation/experiments/iris/data/ring.csv'
ALL3 = {**MOTION, 'iris': ['mechanical/iris/motion.json', RINGS]}
CALC = 'calc.py of [OLGA Link](mechanical/link/calc.py), [OLGA Rail](mechanical/rail/calc.py) and [OLGA Iris](mechanical/iris/calc.py)'
AGAIN = [f'python mechanical/{h}/calc.py --json' for h in MOTION]
TEST = dict(data={'': ['dev/tests/expected.json']}, parts={'': ('motion_link', 'motion_rail', 'firmware')}, program='[update_expected.py](dev/tests/update_expected.py): the real control program runs on a calculated hand', command='python dev/tests/update_expected.py')
TEST3 = TEST | dict(parts={'': ('motion_link', 'motion_rail', 'motion_iris', 'firmware')})       # the records with a value of every hand


# ================================================================ motion.json
def between(pairs, x):
    """straight line between the points of a table"""
    X = [p[0] for p in pairs]
    i = min(max(bisect.bisect_left(X, x), 1), len(X) - 1)
    (a, p), (b, q) = pairs[i - 1], pairs[i]
    return p + (q - p) * min(max((x - a) / (b - a), 0), 1)


class Drive:
    """the forces of one hand, with the same formulas as the control program"""

    def __init__(self, d):
        c = {n: i for i, n in enumerate(d['curve_columns'])}
        rows = sorted((r[c['opening_mm']], r[c['opening_mm_per_rad']], r[c['spring_N']]) for r in d['curve'])
        self.d, self.way, self.push = d, [(o, w) for o, w, _ in rows], [(o, s) for o, _, s in rows]
        self.top, self.most = d['grip'].get('motor_grips_up_to_mm', d['opening'][1]), d['grip']['max_N']
        self.steep, self.ever = max(w for _, w in self.way), d['heat']['for_ever_Nm']
        self.n = d.get('fingers', 2)                                   # the torque goes to this many fingers. The opening is twice the way of one finger, for two fingers and for three

    def springs(self, o):
        return between(self.push, o)

    def hours(self, o):
        """what a finger holds for hours. Friction helps to hold, so motion.json leaves it out. But nothing can be held that the motor cannot build up against friction first"""
        return min(between(self.d['grip']['long_N'], o), self.short(o))

    def allowed(self, o):
        """N m that the control program allows here. For one printed finger alone, because the program cannot see whether both fingers touch"""
        d = self.d
        return min(between(d['torque_limit'], o), between(d.get('torque_limit_one_printed_finger') or d['torque_limit'], o))

    def friction(self, o):
        """N that the friction of motor and gear takes off the springs when the power is gone"""
        return self.d['loss']['drag_Nm'] * 1000 / between(self.way, o) * 2 / self.n

    def alone(self, o):
        """what stays of the springs without power"""
        return self.springs(o) - self.friction(o)

    def short(self, o):
        """everything the motor may give for a short time, friction taken off"""
        d, near = self.d, self.d['near_the_stops']
        T = self.allowed(o)
        if o <= near.get('before_closed_mm', near.get('mm', 0)):
            T = min(T, near.get('max_Nm', near.get('Nm', T)))
        return self.gives(T, o)

    def gives(self, T, o):
        """N at each finger when the motor turns with T, friction taken off"""
        lever = max(between(self.way, o), self.steep / 4) / 1000 * self.n / 2
        return min((self.springs(o) + max(T - self.d['loss']['drag_Nm'], 0) / lever) * self.d['loss']['efficiency'], self.most if self.n == 2 else 1e9)

    def waiting(self, o):
        """percent of the torque that the motor can hold for ever, only to keep the springs open"""
        return self.springs(o) * between(self.way, o) * self.n / 2 / 1000 / self.ever * 100

    def openings(self, step=2):
        return sorted({*range(0, int(self.top) + 1, step), int(self.top)})


def low_high(f, D):
    v = [f(o) for o in D.openings()]
    return min(v), max(v)


def span(a, b, form='.0f'):
    a, b = f'{a:{form}}', f'{b:{form}}'
    return a if a == b else f'{a} to {b}'


NEAR_CLOSED = 12                                                       # mm, where an empty OLGA Iris waits


def drives(c):
    return {h: Drive(c.get(h)) for h in c.hands()}


def wide(D):
    return f' (parts up to {D.top:.0f} mm)' if D.top < D.d['opening'][1] else ''


def force_charts(c):
    out = []
    for h, D in drives(c).items():
        hours = lambda o, D=D, h=h: lasts(h, D, o)
        most = D.most if D.n == 2 else max(map(D.short, D.openings()))      # the program of OLGA Iris has no round number for its strongest grip

        def draw(T, D=D, h=h, hours=hours, most=most):
            end = D.d['opening'][1]
            fig, ax = T.card(f'{HAND[h]} holds {span(*low_high(hours, D))} N for hours', 'Force of each finger in N.' + (f' Over {D.top:.0f} mm only the springs hold.' if D.top < end else '') + (' A short grip is no harder.' if D.n > 2 else '') + f' No power: friction takes {max(map(D.friction, D.openings())):.0f} N off.', plot=285, left=52, right=28, bottom=62)
            o, s = D.openings(), [q for q in range(0, int(end) + 1, 2)]
            ax.set_xlim(0, end)
            ax.set_ylim(0, most * 1.13)
            ax.set_xticks(range(0, int(end) + 1, 20))
            ax.set_yticks(range(0, int(most) + 1, 20 if most > 60 else 10))
            ax.set_xlabel('opening in mm', fontsize=T.SMALL, labelpad=6)
            ax.tick_params(axis='x', pad=9)
            T.line(ax, o, [D.short(q) for q in o], T.gray)
            T.line(ax, o, [hours(q) for q in o], T.hand[h], linewidth=3.5)
            T.line(ax, s, [D.springs(q) for q in s], T.gray)
            x = end * .42                                              # the name stands under its line, at the lowest point over the length of the text
            one = D.short(x) - hours(x) < most * .03                   # both lines lie on each other
            for f, name in ((hours, 'for hours'), (D.springs, 'no power, springs only'), *([] if one else [(D.short, 'short grip')])):
                ax.annotate(name, (x, min(f(q) for q in range(int(x), int(x + end * .12)))), xytext=(0, -7), textcoords='offset points', ha='left', va='top', fontsize=T.SMALL, color=T.ink)
            if D.n == 2:
                T.limit(ax, D.most, f'{D.most:.0f} N, the program allows no more', at=0, ha='left')
            return fig
        out.append(Chart(f'grip_over_opening_{h}', f'{HAND[h]}, force of each finger over the opening. For hours {span(*low_high(hours, D))} N, for a short time {span(*low_high(D.short, D))} N{wide(D)}. Without power the springs push with {D.springs(0):.0f} N closed and {D.springs(D.d["opening"][1]):.0f} N open, and friction takes about {max(map(D.friction, D.openings())):.0f} N of it.', draw))
    return out


def force_meaning(c):
    Q = drives(c)
    N = load('dev/simulation/fea/olga/results/numbers_fea_link.json')
    soft = [f'{N[f"fea.link_grip_held_max_{o}_N"][0]:.0f} N at {o} mm' for o in (0, 70, 134)]
    L = ['For hours each finger can press this hard: ' + listed([f'{HAND[h]} {span(*low_high(lambda o: lasts(h, D, o), D))} N{wide(D)}' for h, D in Q.items()]) + '. The motor must not get too hot and the plastic must not creep, the smaller of the two counts.', '',
         f'For OLGA Link it is the plastic. Its motor could hold {span(*low_high(lambda o: Q["link"].gives(Q["link"].ever, o), Q["link"]))} N, but around the glued pins of the outer arms our limit for hours is reached at about {listed(soft)}. See [strength](docs/results/strength.md#do-the-parts-of-olga-link-hold).', '']
    for h, D in Q.items():
        if h == 'iris':
            L.append(f'- **{HAND[h]}:** a short grip is no harder than one for hours. The program cannot see whether one finger touches the part or all three, so it allows only {span(*low_high(D.allowed, D), ".2f")} N m. With that one arm alone does not bend for good. Without power the springs push with {D.springs(first(D)):.1f} N on each finger when the hand is nearly closed, friction takes about {D.friction(first(D)):.1f} N of it, and about {D.alone(first(D)):.0f} N stay.')
            continue
        T, s = D.d['heat']['short'][0]
        L.append(f'- **{HAND[h]}:** a short grip gives {span(*low_high(D.short, D))} N{wide(D)}. The program allows {span(*low_high(D.allowed, D), ".1f")} N m for it, less when the hand is open wide, so that one finger alone is not overloaded. That is only for a short time: at {T:g} N m a warm motor has {s:.0f} s until the force goes down. Without power the springs push with {D.springs(0):.1f} N when the hand is closed, and friction in motor and gear takes about {D.friction(0):.1f} N of it. So count on about {D.alone(0):.0f} N.')
    return '\n'.join(L)


def force_table(c):
    out = []
    for h, D in drives(c).items():
        end = int(D.d['opening'][1])
        o = sorted({*range(0, end + 1, 20), int(D.top)})
        out.append((f'{HAND[h]}, all numbers', ['Opening, mm', 'For hours, N', 'Short grip, N', 'Torque for the short grip, N m', 'Springs, N', 'No power, friction off, N'],
                    [(q, f'{lasts(h, D, q) if q <= D.top else D.springs(q):.1f}', f'{D.short(q):.1f}' if q <= D.top else 'springs only', f'{D.allowed(q):.2f}' if q <= D.top else 'none', f'{D.springs(q):.1f}', f'{D.alone(q):.1f}' if q <= D.top else 'not calculated') for q in o]))
    return out


def small_waiting(D):
    """OLGA Iris: the heat allows every opening, but nobody should let it wait wide open"""
    return D.d['wait_opening_mm'] >= D.d['opening'][1]


def wait_text(c):
    out = []
    for h, D in drives(c).items():
        if small_waiting(D):
            out.append(f'{HAND[h]} at {NEAR_CLOSED} mm or less, because it can snap shut and not because of the heat')
            continue
        p = D.d.get('park') or {}
        out.append(f'{HAND[h]} up to about {D.d["wait_opening_mm"]:.0f} mm' + (f', or parked at {p["opening_mm"]:.0f} mm' if p.get('stays_without_power') else ''))
    return out


def wait_charts(c):
    Q = drives(c)
    top = max(D.waiting(o) for D in Q.values() for o in range(0, int(D.d['opening'][1]) + 1))
    title = 'For hours ' + ' and '.join(f'{HAND[h]} may wait up to {D.d["wait_opening_mm"]:.0f} mm open' if h == 'link' else f'{HAND[h]} up to {D.d["wait_opening_mm"]:.0f} mm' for h, D in Q.items() if not small_waiting(D))

    def draw(T):
        fig, ax = T.card(title, 'What the springs ask from the motor, in percent of what it can hold for ever. Dot: widest place to wait.', plot=290, left=62, right=28, bottom=62)
        end = max(D.d['opening'][1] for D in Q.values())
        ax.set_xlim(0, end)
        ax.set_ylim(0, max(top * 1.12, 115))
        ax.set_xticks(range(0, int(end) + 1, 20))
        ax.set_yticks(range(0, int(max(top, 100)) + 1, 25))
        ax.set_yticklabels([f'{t}%' for t in range(0, int(max(top, 100)) + 1, 25)])
        ax.set_xlabel('opening in mm', fontsize=T.SMALL, labelpad=6)
        ax.tick_params(axis='x', pad=9)
        T.limit(ax, 100, '100% = for ever', at=0, ha='left')
        for h, D in Q.items():
            o = sorted({q / 2 for q in range(0, int(D.d['opening'][1]) * 2 + 1)})
            T.line(ax, o, [D.waiting(q) for q in o], T.hand[h])
            if small_waiting(D):                                       # no dot: it may stay anywhere as far as the heat goes
                ax.annotate(f'{HAND[h][5:]}: never too warm', (26, D.waiting(26)), xytext=(0, -8), textcoords='offset points', ha='left', va='top', fontsize=T.SMALL, color=T.ink, zorder=6)
                continue
            w, up = D.d['wait_opening_mm'], D.waiting(D.d['wait_opening_mm']) == max(E.waiting(D.d['wait_opening_mm']) for E in Q.values())
            T.dots(ax, [w], [D.waiting(w)], T.hand[h], size=11, z=5)
            ax.annotate(f'{HAND[h][5:]} {w:.0f} mm', (w, D.waiting(w)), xytext=(-4, 30) if up else (2, -10), textcoords='offset points', ha='right' if up else 'left', va='bottom' if up else 'top', fontsize=T.SMALL, color=T.ink, zorder=6)
            if (D.d.get('park') or {}).get('stays_without_power'):
                T.dots(ax, [D.d['park']['opening_mm']], [0], T.hand[h], size=11, z=5)
                ax.annotate(f'{HAND[h][5:]} parked: 0', (D.d['park']['opening_mm'], 0), xytext=(-14, 10), textcoords='offset points', ha='right', va='bottom', fontsize=T.SMALL, color=T.ink, zorder=6)
        return fig
    return [Chart('wait_open', '. '.join(f'{HAND[h]}: the springs ask for {D.waiting(0):.0f} percent of the torque for ever when it is closed and {max(D.waiting(o) for o in range(0, int(D.d["opening"][1]) + 1)):.0f} percent at most' + ('' if small_waiting(D) else f'. It may wait up to {D.d["wait_opening_mm"]:.0f} mm') for h, D in Q.items()) + '.', draw)]


def wait_meaning(c):
    Q = drives(c)
    L = ['Between two jobs do not let a hand wait wider open than this: ' + ', '.join(wait_text(c)) + '.']
    for h, D in Q.items():
        w, end = D.d['wait_opening_mm'], D.d['opening'][1]
        if small_waiting(D):
            L.append(f'The motor of {HAND[h]} never gets too warm, wide open the springs ask for {D.waiting(end):.0f} % of what it can hold for ever. But when a motor driver dies, the springs shut a wide open hand so hard that the blow comes close to what its printed arms can take. So let it wait nearly closed, or about {D.d["wait_above_part_mm"]:.0f} mm wider than the next part.')
        elif not (D.d.get('park') or {}).get('stays_without_power'):
            L.append(f'{HAND[h]} cannot park. Fully open the springs ask for {D.waiting(end):.0f} % of what the motor can hold for ever, so the motor gets too warm after some time.')
        else:
            L.append(f'{HAND[h]} asks for the most torque near {max(range(0, int(end) + 1), key=D.waiting)} mm. Parked it needs none.')
        if D.waiting(w) > 100.5:
            L.append(f'The dot of {HAND[h]} lies a little above the line ({D.waiting(w):.0f} %), because the limit in the table is rounded down. So take a few millimeters less for many hours.')
    return ' '.join(L)


def wait_table(c):
    Q = drives(c)
    f = lambda D, q: f'{D.springs(q) * between(D.way, q) * D.n / 2 / 1000:.2f} N m, {D.waiting(q):.0f} %'
    rows = [(f'{q} mm open', *(f(D, q) for D in Q.values())) for q in range(0, 141, 20)] + [('For ever', *(f'{D.ever:.2f} N m' for D in Q.values()))]
    return [('All numbers of the chart', ['Torque to stay open', *(HAND[h] for h in Q)], rows)]

# ================================================================ three hands beside each other
SOFT = [(o, load('dev/simulation/fea/olga/results/numbers_fea_link.json')[f'fea.link_grip_held_max_{o}_N'][0]) for o in (0, 70, 100, 134)]      # what the plastic of OLGA Link holds for hours, N on each finger


def arm_of_iris():
    """the limit of its printed arm for hours, in the words of motion.json"""
    m = re.search(r'(\d+) N for the printed arm', load('mechanical/iris/motion.json')['grip']['long_why'])
    return f', and {m[1]} N on each finger for the printed arm' if m else ''


def harder(D):
    """openings where the program allows more than hand and motor may hold for hours"""
    return [o for o in D.openings(1) if D.short(o) > D.hours(o) + .2]


def no_harder(D):
    """where a short grip is not harder than one for hours"""
    return f'Up to {min(harder(D)) - 1} mm' if harder(D) else 'At every opening'


def lasts(h, D, o):
    """N at each finger for hours: what the motor can hold and the plastic too"""
    return min(D.hours(o), between(SOFT, o)) if h == 'link' else D.hours(o)


def rings(c):
    return {int(r['fingers']): r for r in c.get('iris', 1)}


def first(D):
    return math.ceil(D.d['opening'][0])


def sums(h, D, step=2):
    o = [D.d['opening'][0] or 0, *(q for q in range(0, int(D.top) + 1, step) if q > D.d['opening'][0])]
    return o, [D.n * lasts(h, D, q) for q in o]


def sum_chart(c):
    Q = drives(c)
    S = {h: sums(h, D) for h, D in Q.items()}
    at = {h: D.n * lasts(h, D, 80) for h, D in Q.items()}
    best = max(at, key=at.get)

    def draw(T):
        fig, ax = T.card(f'For hours {HAND[best]} holds hardest, {at[best]:.0f} N on a part of 80 mm', 'All fingers of a hand together, in N. What the motor holds for hours and the plastic too.', plot=285, left=52, right=24, bottom=62)
        ax.set_xlim(0, 150)
        ax.set_ylim(0, 200)
        ax.set_xticks(range(0, 151, 25))
        ax.set_yticks(range(0, 201, 50))
        ax.set_xlabel('size of the part in mm', fontsize=T.SMALL, labelpad=6)
        ax.tick_params(axis='x', pad=9)
        for h, (o, f) in S.items():
            T.line(ax, o, f, T.hand[h], linewidth=3)
        for h, x, up in (('rail', 86, 1), ('link', 34, 1), ('iris', 34, -1)):
            if h in S:
                y = between(list(zip(*S[h])), x)
                ax.annotate(HAND[h], (x, y), xytext=(0, 9 * up), textcoords='offset points', ha='left', va='bottom' if up > 0 else 'top', fontsize=T.TEXT, color=T.ink)
        return fig
    return Chart('three_hands_hours', 'All fingers together, for hours: ' + '; '.join(f'{HAND[h]} {", ".join(f"{D.n * lasts(h, D, o):.0f} N at {o} mm" for o in (10, 80, int(min(D.top, D.d["opening"][1]))))}' for h, D in Q.items()) + '.', draw)


def cases(c, o):
    Q = drives(c)
    return [(name, [(h, D.n, f(h, D)) for h, D in Q.items()]) for name, f in (('For hours', lambda h, D: lasts(h, D, o)), ('Short grip', lambda h, D: D.short(o)), ('Without power, springs only', lambda h, D: D.alone(o)))]


def finger_bars(T, title, sub, groups):
    """one bar for each hand, in as many pieces as it has fingers. The piece is one finger, the whole bar is the hand"""
    words = lambda n, f: f'{n} × {f:.3g} = {n * f:.0f} N'  # one digit more, so that the sum is right
    tall = sum(26 + 24 * len(q) for _, q in groups)
    fig, ax = T.card(title, sub, plot=tall, right=T.PAD + 215, top=8)
    hi = max(n * f for _, q in groups for _, n, f in q) * 1.02
    per = hi / (T.W - 2 * T.PAD - 215)
    ax.set_xlim(0, hi)
    ax.set_ylim(tall, 0)
    ax.grid(False)
    ax.axis('off')
    y = 0
    for name, q in groups:
        y += 26
        ax.annotate(name, (0, y - 8), va='baseline', fontsize=T.TEXT, color=T.ink, annotation_clip=False)
        for h, n, f in q:
            for i in range(n):
                T._bar(ax, i * f + (per if i else 0), (i + 1) * f - per, y + 9, 16, per, T.hand[h])
            ax.annotate(HAND[h], (n * f, y + 9), xytext=(8, 0), textcoords='offset points', va='center', fontsize=T.SMALL, color=T.soft, annotation_clip=False)
            ax.annotate(words(n, f), (hi, y + 9), xytext=(215, 0), textcoords='offset points', ha='right', va='center', fontsize=T.SMALL, color=T.ink, annotation_clip=False)
            y += 24
    ax.plot([0, 0], [0, tall], color=T.rule, lw=1, zorder=2)
    return fig


def part_chart(c, o=80):
    q = cases(c, o)
    a = {h: (n, f) for h, n, f in q[0][1]}
    return Chart(f'three_hands_{o}', f'Part of {o} mm. ' + '. '.join(f'{name}: ' + ', '.join(f'{HAND[h]} {n} times {f:.0f} N' for h, n, f in r) for name, r in q) + '.',
                 lambda T: finger_bars(T, f'Part of {o} mm: a finger of OLGA Iris gives {a["iris"][1]:.0f} N, one of OLGA Rail {a["rail"][1]:.0f} N', 'Each piece of a bar is one finger, the whole bar is the hand.', q))


def ring_chart(c):
    import numpy as np
    R, shape = rings(c), program(RING).inward
    a, b = R[2], R[3]
    times, less = a['moment_same_total_SR'] / b['moment_same_total_SR'], a['wall_moves_in_same_total_SR3_per_EI'] / b['wall_moves_in_same_total_SR3_per_EI']

    def draw(T):
        fig, ax = T.card(f'With the same total force three fingers bend a thin tube {times:.1f} times less than two', 'A tube seen from its end. The bending is drawn much too large.', plot=262, left=10, right=10, bottom=14, top=6)
        ax.set_xlim(0, 420)
        ax.set_ylim(0, 262)
        ax.set_aspect('equal')
        ax.axis('off')
        t = np.linspace(0, 2 * np.pi, 241)
        big = 6.2                                                     # same enlargement for both rings
        for x, n, col, name, r in ((105, 2, T.same, 'two fingers', a), (315, 3, T.iris, 'three fingers', b)):
            y, rad, turn = 156, 62, 0 if n == 2 else np.pi / 2
            ax.plot(x + rad * np.cos(t), y + rad * np.sin(t), color=T.gray, lw=1.5, ls=(0, (3, 3)), zorder=2)
            q = rad * (1 - big * shape(n, t - turn) / n)
            ax.plot(x + q * np.cos(t), y + q * np.sin(t), color=T.ink, lw=3, zorder=3)
            for i in range(n):
                w = turn + 2 * np.pi * i / n
                at = rad * (1 - big * shape(n, 0.0) / n) + 4
                far = at + 66 / n
                ax.annotate('', (x + at * np.cos(w), y + at * np.sin(w)), xytext=(x + far * np.cos(w), y + far * np.sin(w)), arrowprops=dict(arrowstyle='-|>,head_width=.42,head_length=.7', color=col, lw=5, shrinkA=0, shrinkB=0), zorder=4)
            ax.text(x, 46, name, ha='center', va='baseline', fontsize=T.TEXT, color=T.ink)
            ax.text(x, 24, f'wall bent: {100 * r["moment_same_total_SR"] / a["moment_same_total_SR"]:.0f} %', ha='center', va='baseline', fontsize=T.SMALL, color=T.ink, fontweight='bold')
            ax.text(x, 4, f'pushed in: {100 * r["wall_moves_in_same_total_SR3_per_EI"] / a["wall_moves_in_same_total_SR3_per_EI"]:.0f} %', ha='center', va='baseline', fontsize=T.SMALL, color=T.soft)
        return fig
    return Chart('thin_tube', f'The same total force on a thin tube. Three fingers bend its wall {times:.1f} times less than two and push it in {less:.0f} times less.', draw)


def three_charts(c):
    return [sum_chart(c), part_chart(c), ring_chart(c)]


PIPE = dict(d=80, wall=2.0, long=30, total=100)                        # the example in the text: a plastic pipe


def pipe(r):
    """MPa in the wall of the example, r = row of ring.csv"""
    return 6 * r['moment_same_total_SR'] * PIPE['total'] * PIPE['d'] / 2 / (PIPE['long'] * PIPE['wall'] ** 2)


def three_meaning(c):
    Q, R = drives(c), rings(c)
    I, at = Q['iris'], (10, 40, 80, 120)
    f = lambda h, o: lasts(h, Q[h], o)
    tell = lambda q: listed([f'{v:.0f}' for v in q])
    L = ['Take OLGA Iris for round parts and thin tubes, and one of the other two hands when a grip has to be hard.', '',
         f'For hours each finger of OLGA Iris gives {tell(f("iris", o) for o in at)} N on parts of {tell(at)} mm. A finger of OLGA Rail gives {tell(f("rail", o) for o in at)} N, one of OLGA Link {tell(f("link", o) for o in at)} N. '
         f'OLGA Iris has three fingers, so on a part of 80 mm all of them together hold with {3 * f("iris", 80):.0f} N, OLGA Link with {2 * f("link", 80):.0f} N and OLGA Rail with {2 * f("rail", 80):.0f} N.', '',
         f'Two weak points of OLGA Iris show here. {no_harder(I)} it has no stronger short grip: the control program cannot see if one finger touches the part or all three, so it stays below the torque that would bend one arm alone for good. For a short time motor and teeth could give about {I.gives(between(I.d["torque_limit"], 80), 80):.0f} N on each finger at 80 mm. The program allows {I.short(80):.0f} N there. '
         f'And without power it holds least of all: {I.alone(first(I)):.0f} N on each finger when it is almost closed, {I.alone(80):.0f} N at 80 mm. OLGA Rail has {Q["rail"].alone(80):.0f} N there, OLGA Link {Q["link"].alone(80):.0f} N.', '',
         f'A thin tube is the other side. What bends its wall is the largest bending moment, and that sits under each finger. With two fingers it is {R[2]["moment_under_a_finger_FR"]:.3f} x force of one finger x radius, with three fingers {R[3]["moment_under_a_finger_FR"]:.3f}. Friction carries the part, and friction depends on the force of all fingers together. '
         f'So at the same hold three fingers bend the wall {R[2]["moment_same_total_SR"] / R[3]["moment_same_total_SR"]:.1f} times less. An example: a plastic pipe of {PIPE["d"]} mm with a wall of {PIPE["wall"]:.0f} mm, held with {PIPE["total"]} N in all over {PIPE["long"]} mm of its length. Two fingers load its wall with {pipe(R[2]):.0f} MPa, three with {pipe(R[3]):.0f} MPa.']
    return '\n'.join(L)


def three_tables(c):
    Q, R = drives(c), rings(c)
    rows = []
    for o in (0, 20, 40, 60, 80, 100, 120, 140, 150):
        for h, D in Q.items():
            q = max(o, first(D))
            if q <= D.top and q - o < 10:
                v = lasts(h, D, q), D.short(q), D.alone(q)
                rows.append((f'{q} mm', HAND[h], *(w for x in v for w in (f'{x:.1f}', f'{D.n * x:.0f}'))))
    a, b = R[2], R[3]
    return [('Grip of the three hands, all numbers', ['Part', 'Hand', 'For hours, each finger, N', 'all fingers, N', 'Short grip, each finger, N', 'all fingers, N', 'No power, friction off, each finger, N', 'all fingers, N'], rows),
            ('A thin ring under two and under three fingers', ['F = force of one finger, S = force of all fingers, R = radius, E I = stiffness of the wall', 'Two fingers', 'Three fingers'],
             [('Largest bending moment, same force on each finger', f'{a["moment_under_a_finger_FR"]:.4f} F R', f'{b["moment_under_a_finger_FR"]:.4f} F R'), ('Largest bending moment, same total force', f'{a["moment_same_total_SR"]:.4f} S R', f'{b["moment_same_total_SR"]:.4f} S R'),
              ('The wall moves in under a finger, same force on each finger', f'{a["wall_moves_in_FR3_per_EI"]:.4f} F R³ / (E I)', f'{b["wall_moves_in_FR3_per_EI"]:.4f} F R³ / (E I)'), ('The wall moves in, same total force', f'{a["wall_moves_in_same_total_SR3_per_EI"]:.4f} S R³ / (E I)', f'{b["wall_moves_in_same_total_SR3_per_EI"]:.4f} S R³ / (E I)'),
              ('Checked with 720 beams: moment, way of the wall', f'{a["the_same_with_720_beams"]:.4f}, {a["the_same_with_720_beams_"]:.4f}', f'{b["the_same_with_720_beams"]:.4f}, {b["the_same_with_720_beams_"]:.4f}'),
              (f'Stress in the wall of the example, MPa', f'{pipe(a):.0f}', f'{pipe(b):.0f}')])]


# ================================================================ expected.json
def sim(c, h, name):
    return c.get()['_simulated'][h][name]


def value(c, key, h, what='value'):
    return c.get()['values'][key][h][what]


def fact(c, start, h):
    """first number in a line of the list "facts", and the whole text"""
    t = next(f[h] for f in c.get()['facts'] if f['text'].lstrip('*').startswith(start))
    return float(re.search(r'[\d.]+', str(t))[0]), str(t)


def pairs(T, rows, form='{:.2f} s'):
    """[(name, {hand: value})] as one bar per hand"""
    return [(n if i == 0 else '', v[h], T.hand[h], f'{HAND[h]} {form.format(v[h])}') for n, v in rows for i, h in enumerate(k for k in THREE if k in v)]


def said(rows, form='{:.2f} s'):
    return '; '.join(f'{n}: ' + ', '.join(f'{HAND[h]} {form.format(v[h])}' for h in THREE if h in v) for n, v in rows) + '.'


def speed_rows(c):
    return [(f'{w} at {p} % speed', {h: sim(c, h, f'{k}_s_{p}') for h in THREE}) for p in (100, 50, 25) for w, k in (('Opening', 'open'), ('Closing', 'close'))]


def speed_charts(c):
    rows = speed_rows(c)
    v = [q for _, r in rows[:2] for q in r.values()]
    return [Chart('speed', said(rows), lambda T: T.bar_rows(f'A full stroke takes {span(min(v), max(v), ".1f")} s at full speed', 'Time for the whole way of the fingers, closed to fully open or back.', pairs(T, rows)))]


def speed_meaning(c):
    a, b = (r for _, r in speed_rows(c)[:2])
    slow = ' When nobody tells the program how wide the part is, it closes more slowly, so that the first touch stays gentle.'
    amp = max(sim(c, h, f'{k}_peak_A') for h in THREE for k in ('open', 'close'))
    return ('Plan ' + listed([f'{a[h] + b[h]:.1f} s for {HAND[h]}' for h in THREE]) + ' to open and close once at full speed. '
            f'The program keeps the hand slow enough, so that it takes no more than {amp:.2f} A from the robot. Closing takes longer than opening, because the springs push along and the motor must hold them back.' + slow if all(b[h] > a[h] for h in THREE) else
            'Plan ' + listed([f'{a[h] + b[h]:.1f} s for {HAND[h]}' for h in THREE]) + f' to open and close once at full speed. The hand takes no more than {amp:.2f} A from the robot.' + slow)


CUT = ('Plug pulled, brake works', 'Switched off, plug stays in', 'Plug pulled, brake broken', '24 V on, motor driver dead')


def cut_rows(c):
    q = [{h: value(c, 'shut_time', h) for h in H}, {h: value(c, 'shut_off', h) for h in H}, {h: fact(c, 'All springs, Q1 does not work', h)[0] for h in H}, {h: fact(c, '24 V still there, motor driver dead', h)[0] for h in H}]
    return list(zip(CUT, q))


def left_rows(c):
    return [(f'{f} N asked before', {h: sim(c, h, f'after_cut_N_{f}') for h in H}) for f in (15, 25, 45, 70)]


def cut_charts(c):
    a, b = cut_rows(c), left_rows(c)
    good, bad = [q for _, r in a[:1] for q in r.values()], [q for _, r in a[2:] for q in r.values()]
    left = [q for _, r in b for q in r.values()]
    return [Chart('power_cut_time', 'Time until an open hand is closed. ' + said(a), lambda T: T.bar_rows(f'With the brake an open hand closes in {span(min(good), max(good), ".1f")} s, without it in {span(min(bad), max(bad), ".1f")} s', 'Time from wide open to closed. Short is bad: the fingers snap shut.', pairs(T, a))),
            Chart('power_cut_force', 'Force that stays on a part of 40 mm after a power cut. ' + said(b, '{:.0f} N'), lambda T: T.bar_rows(f'After a power cut the springs keep {span(min(left), max(left))} N on the part', 'Force of each finger on a part of 40 mm.', pairs(T, b, '{:.0f} N')))]


def cut_meaning(c):
    a = cut_rows(c)
    left = [q for _, r in left_rows(c) for q in r.values()]
    return (f'A hand that holds a part keeps {span(min(left), max(left))} N after a power cut, but a hand that is open closes by itself, so keep your fingers out. '
            f'The brake makes this slow ({", ".join(f"{HAND[h]} {a[0][1][h]:.2f} s" for h in H)}). '
            f'It cannot help when the 24 V stay on and only the motor driver is dead: then the hand is closed after {" and ".join(f"{a[3][1][h]:.2f} s ({HAND[h]})" for h in H)}. OLGA Link that is parked stays open.')


def cut_table(c):
    a = [(n, *(f'{r[h]:.2f} s' for h in H)) for n, r in cut_rows(c)]
    a += [('Speed of a finger, brake works', *(fact(c, 'All springs, brake works', h)[1] + ' mm/s' for h in H)), ('Time and speed, brake broken', *(fact(c, 'All springs, Q1 does not work', h)[1] for h in H)),
          ('Time and speed, 24 V on, motor driver dead', *(fact(c, '24 V still there, motor driver dead', h)[1] for h in H))]
    return [('All numbers of the charts', ['Case', *(HAND[h] for h in H)], a + [(f'Force left, {n}', *(f'{r[h]:.1f} N' for h in H)) for n, r in left_rows(c)])]


def heat_charts(c):
    rise = {h: value(c, 'rise_final', h) for h in H}
    stop = min(value(c, 'rise_final', h, 'stop') for h in H)
    t = [value(c, 'plastic_max', h) for h in H]
    m = {h: sim(c, h, 'heat_warning_min') for h in H}
    ok = max(rise.values()) < stop
    return [Chart('heat_hold', f'Plastic beside the motor after hours of holding 50 N: {", ".join(f"{HAND[h]} {rise[h]:.0f} °C warmer than the room" for h in H)}. The limit is {stop:.0f} °C warmer.',
                  lambda T: T.bar_rows(f'After hours at 50 N the plastic has {span(min(t), max(t))} °C' + ('' if ok else ', too warm'), 'How much warmer than the room the plastic beside the motor gets, in °C. Part of 40 mm.', pairs(T, [('Holding 50 N', rise)], '{:.0f} °C'), limit=stop, limit_name=f'limit {stop:.0f} °C')),
            Chart('heat_minutes', f'Time at 100 N until the hand warns: {", ".join(f"{HAND[h]} {m[h]:.1f} minutes" for h in H)}.',
                  lambda T: T.bar_rows(f'At 100 N the hand warns after {span(min(m.values()), max(m.values()))} minutes' if min(m.values()) >= 1.5 else f'At 100 N the hand warns after {span(min(m.values()), max(m.values()), ".1f")} minutes', 'Minutes until the heat warning, part of 40 mm. At power on the motor counts as warm.', pairs(T, [('Holding 100 N', m)], '{:.1f} min')))]


def heat_meaning(c):
    t = {h: value(c, 'plastic_max', h) for h in H}
    return (f'50 N may stay for hours: the hottest plastic then has {" and ".join(f"{t[h]:.0f} °C ({HAND[h]})" for h in H)} in a room of 25 °C, and the limit is {value(c, "plastic_max", "link", "stop"):.0f} °C. '
            f'100 N is only for a short grip. After ten minutes the program has taken the force down to {" and ".join(f"{sim(c, h, "after_10min_N"):.0f} N ({HAND[h]})" for h in H)}.')


# ================================================================ OLGA Iris alone. Its power cut and its heat stand in motion.json
def iris_cases(c):
    """[(case, shortest and longest time, speed of a finger in mm/s, MPa on the teeth and on the arms when the fingers meet)], from wide open to closed"""
    d = c.get('iris')
    p = d['power_loss']
    fast = lambda k: ([p[k + '_s']] * 2, *(f'{p[k + e]:.0f}' for e in ('_mm_s', '_MPa', '_arm_MPa')))
    return [(CUT[0], p['plug_pulled_s'], span(*p['plug_pulled_mm_s']), '', ''), (CUT[3], *fast('driver_stops')), ('Lead to the motor broken, no brake', *fast('lead_open'))]


def iris_motion_charts(c):
    q = iris_cases(c)
    title = f'Without power an open OLGA Iris shuts in {span(*q[0][1], ".1f")} s, with a fault in {q[2][1][0]:g} s'
    words = lambda t: span(*t, '.1f' if t[0] > .5 else '.2f') + ' s'
    return [Chart('iris_shuts', f'{title}. Time from wide open to closed. ' + '; '.join(f'{n}: {words(t)}' for n, t, *_ in q) + '.',
                  lambda T: T.bar_rows(title, 'Time from wide open to closed, nothing in the way. Short is bad: the fingers snap shut.', [(n, t[0], T.iris, words(t)) for n, t, *_ in q]))]


def iris_motion_meaning(c):
    D = drives(c)['iris']
    d, q = D.d, iris_cases(c)
    end, near = d['opening'][1], re.search(r'(\d+) MPa with a part of (\d+) mm', d['wait_above_part_why'])
    top = max(D.allowed(o) for o in D.openings())
    return (f'A grip has no time limit: the program asks for {top:.2f} N m at most, and {D.ever:.2f} N m may stay for hours. '
            + (f'Only on the largest parts, {min(harder(D))} mm and more, stay at {D.hours(end):.0f} N on each finger when the grip lasts for hours, because of the printed arms. ' if harder(D) else '')
            + f'The heat lets the motor hold the hand open at any opening. Wide open the springs ask for {D.waiting(end):.0f} % of what it can hold for ever, and in [a few hands](mechanical/tolerances/iris_drive.md#springs) a little too much. But a hand that waits wide open can snap shut, see below. So let an empty hand wait at {NEAR_CLOSED} mm or less.\n\n'
            f'When the plug is pulled, a part of 40 mm keeps {D.alone(40):.0f} N from each finger. An open hand shuts by itself in {span(*q[0][1], ".1f")} s, so keep your fingers out. The brake on the board makes it slow.\n\n'
            f'Two faults are fast. If the motor driver dies while the 24 V stay on, the springs shut the hand in {q[1][1][0]:g} s. If the lead to the motor breaks, in {q[2][1][0]:g} s. The printed arms then get {q[1][4]} and {q[2][4]} MPa, and the plastic bends for good at about 40. So the hand should survive a dead driver, but not by much. With a broken lead the arms can break. '
            f'Open the hand only {d["wait_above_part_mm"]:.0f} mm wider than the part' + (f': then a dead driver puts {near[1]} MPa on the arms with a part of {near[2]} mm.' if near else '.'))


def iris_motion_table(c):
    return [('All numbers', ['From wide open to closed, nothing in the way', 'Time', 'Speed of a finger, mm/s', 'On the printed teeth, MPa', 'On the printed arms, MPa'], [(n, span(*t, '.2f') + ' s', *w) for n, t, *w in iris_cases(c)])]


CAMPAIGNS = [
    Campaign(key='three_hands', question='Which hand grips how hard, and which one is gentle to a thin tube?', data=ALL3, loaded='The size of the part, from closed to fully open. Three cases: a grip for hours, a short grip, and no power. Then a thin ring under two and under three fingers',
             settings=lambda c: 'For hours: the smaller one of what the motor can hold and what the plastic can hold. OLGA Link: ' + ', '.join(f'{v:.0f} N at {o} mm' for o, v in SOFT) + ' for the plastic round the glued pins. OLGA Rail: 80 N for the printed finger. OLGA Iris: the torque that one blocked finger may get, 16 MPa in the print' + arm_of_iris() + '. Friction helps to hold, so it is not counted there. Short grip: what the control program allows, less friction. No hand can hold more for hours than it can build up this way. ' + no_harder(drives(c)['iris']) + ' that is the limit of OLGA Iris, so the table shows the same number twice. Without power: springs less the friction of motor and gear',
             runs='One calculation for each size. The ring in three ways: formula, sum over waves, 720 straight beams', program=f'{CALC}, and [ring.py]({RING})', command=AGAIN + [f'python {RING}'],
             answer=lambda c: 'all fingers together, for hours on a part of 80 mm: ' + ', '.join(f'{HAND[h]} {D.n * lasts(h, D, 80):.0f} N' for h, D in drives(c).items()) + f'. Three fingers bend a thin tube {rings(c)[2]["moment_same_total_SR"] / rings(c)[3]["moment_same_total_SR"]:.1f} times less than two',
             charts=three_charts, meaning=three_meaning, tables=three_tables,
             trust='The levers of the fingers are exact geometry. The springs may be 10 % off, friction and the torque of the motor more, so expect 10 to 20 % on every force. The two numbers of the ring are textbook mechanics for a thin elastic ring, and three ways of calculating agree. They are not a promise for every part. A thick wall, a bottom or a lid make a part stiffer, a dent or a seam weaker. The numbers compare fingers, not materials. And they say nothing about boxes: a flat side wants a flat pad, and only the other two hands have that.',
             more=[('how well the three fingers meet', 'mechanical/tolerances/iris_drive.md')]),
    Campaign(key='grip_over_opening', question='How hard do the hands grip?', data=MOTION, loaded='The opening, from closed to fully open. Three cases: a grip for hours, a short grip, and no power',
             settings=lambda c: '<br>'.join(f'{HAND[h]}: motor {D.ever:g} N m for hours. For a short grip the control program allows {span(*low_high(D.allowed, D), ".2f")} N m, by opening. The motor could give {max(q[1] for q in D.d["torque_limit"]):g} N m. {(1 - D.d["loss"]["efficiency"]) * 100:.0f} % and {D.d["loss"]["drag_Nm"]:g} N m are lost by friction' for h, D in drives(c).items()),
             runs='One calculation for each opening', program=CALC, command=AGAIN, answer=lambda c: 'each finger for hours on a part of 80 mm: ' + ', '.join(f'{HAND[h]} {lasts(h, D, 80):.0f} N' for h, D in drives(c).items()),
             charts=force_charts, meaning=force_meaning, tables=force_table,
             trust='The lever of cam and gear is known well, and the springs come from a catalog. Not sure: the torque for each ampere (two pages of the motor maker do not agree) and the friction. The time limits come from a simple heat model. Nobody has put a hand on a scale yet.',
             more=[('test: force against command', 'dev/tests/protocols/4_force.md')]),
    Campaign(key='wait_open', question='How far open may a hand wait for hours?', data=MOTION, loaded='The opening. The springs push, the motor holds against them',
             settings=lambda c: 'Limit: the torque that the motor can hold for ever without getting too hot, ' + ', '.join(f'{HAND[h]} {D.ever:g} N m' for h, D in drives(c).items()) + '. Friction would help, it is not counted', runs='One calculation for each opening', program=CALC, command=AGAIN,
             answer=lambda c: ', '.join(wait_text(c)), charts=wait_charts, meaning=wait_meaning, tables=wait_table, trust='The springs are known well. The limit comes from a simple heat model of a motor in a closed plastic body, and nobody has measured it. The motor reports its own temperature, so look at that first.',
             more=[('heat in the control program', 'software/firmware_ak/CONTROL.md#heat')]),
    Campaign(key='speed', question='How fast do the hands open and close?', loaded='Full stroke at three speeds', settings='At most 1 A from the robot. The motor gives nothing back to the brake', runs='6 strokes for each hand',
             answer=lambda c: 'full stroke, open and close: ' + ', '.join(f'{HAND[h]} {sim(c, h, "open_s_100"):.1f} s and {sim(c, h, "close_s_100"):.1f} s' for h in THREE), charts=speed_charts, meaning=speed_meaning,
             trust='The control program is the real one, the motor, the gears and the friction are calculated. More friction makes the hand slower.', tables=lambda c: [('All numbers of the chart', ['Stroke', *(HAND[h] for h in THREE)], [(n, *(f'{r[h]:.2f} s' for h in THREE)) for n, r in speed_rows(c)])],
             more=[('test: speed and time', 'dev/tests/protocols/5_speed_and_heat.md')], **TEST3),
    Campaign(key='power_cut', question='What happens when the power goes away?', loaded='Power cut while a hand is open, and while it holds a part of 40 mm', settings='All springs in. OLGA Link starts at 130 mm, because at 140 mm it is parked and stays open. OLGA Rail starts at 140 mm', runs='4 cases with an open hand, 4 with a part',
             answer=lambda c: 'an open hand closes in ' + ', '.join(f'{cut_rows(c)[0][1][h]:.1f} s ({HAND[h]})' for h in H) + ' when the brake works', charts=cut_charts, meaning=cut_meaning, tables=cut_table,
             trust='Weak until somebody has tested it. The brake works only if the motor feeds its own plug when it is turned without power. That is a guess. Check it with a multimeter before any spring goes in.', more=[('test: brake', 'dev/tests/protocols/2_brake_and_size.md'), ('the circuit of the brake', 'electrical/olga_board/README.md')], **TEST),
    Campaign(key='heat', question='How warm does a hand get?', loaded='A grip of 50 N for hours, and a grip of 100 N, both on a part of 40 mm', settings='Room of 25 °C, closed plastic body, still air', runs='One calculation for each hand and grip',
             answer=lambda c: 'after hours at 50 N: ' + ', '.join(f'{value(c, "plastic_max", h):.0f} °C ({HAND[h]})' for h in H), charts=heat_charts, meaning=heat_meaning,
             trust='A simple heat model with a few bodies and guessed air gaps. Expect a real hand to be some degrees off, up or down. The motor reports the temperature of its driver, not of its winding.',
             tables=lambda c: [('All numbers of the charts', ['', *(HAND[h] for h in H)], [('Hottest plastic at 50 N, room of 25 °C', *(f'{value(c, "plastic_max", h):.0f} °C' for h in H)), ('Limit', *(f'{value(c, "plastic_max", h, "stop"):.0f} °C' for h in H)), ('Current from the robot at 50 N', *(f'{sim(c, h, "hold_A_50"):.2f} A' for h in H)),
                                                                                         ('Minutes at 100 N until the warning', *(f'{sim(c, h, "heat_warning_min"):.1f}' for h in H)), ('Force after ten minutes, 100 N asked', *(f'{sim(c, h, "after_10min_N"):.0f} N' for h in H))])],
             more=[('test: heat', 'dev/tests/protocols/5_speed_and_heat.md')], **TEST),
    Campaign(key='iris_motion', question='How long can OLGA Iris hold, and what does it do without power?', data={'iris': ['mechanical/iris/motion.json']}, loaded='A grip for hours, and a hand that stands wide open when the power or a part fails', settings='From 150 mm to closed, all three springs in. Brake of our board, its switch begins to conduct at 2 to 4 V. Room of 25 °C',
             runs='One calculation for each case', program='[calc.py of OLGA Iris](mechanical/iris/calc.py)', command='python mechanical/iris/calc.py --json', answer=lambda c: f'for hours, the motor stays cool enough. Without power an open hand shuts in {span(*c.get("iris")["power_loss"]["plug_pulled_s"], ".1f")} s',
             charts=iris_motion_charts, meaning=iris_motion_meaning, tables=iris_motion_table, trust='Weak until somebody has tested it. The brake works only if the motor feeds its own plug when it is turned without power. That is a guess. Check it with a multimeter before any spring goes in.',
             more=[('test: brake', 'dev/tests/protocols/2_brake_and_size.md'), ('the circuit of the brake', 'electrical/olga_board/README.md')]),
]
