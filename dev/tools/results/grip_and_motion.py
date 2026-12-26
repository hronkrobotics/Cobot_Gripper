"""Grip force, waiting open, speed, power cut, heat. The first two read motion.json, the others dev/tests/expected.json."""
import bisect
import re

from .core import HAND, Campaign, Chart, listed, load

TITLE = 'Grip and motion'
INTRO = """
How hard does a hand hold, how fast does it move, and what happens when the power goes away? The motor closes the fingers, and springs help it to hold. The curves come from the table `motion.json`. The control program of the hand uses the same table.

All forces are for one finger. 10 N is about the weight of 1 kg.
"""
H = ('link', 'rail')
MOTION = {h: [f'mechanical/{h}/motion.json'] for h in H}
CALC = '[calc.py of OLGA Link](mechanical/link/calc.py) and [calc.py of OLGA Rail](mechanical/rail/calc.py)'
AGAIN = ['python mechanical/link/calc.py --json', 'python mechanical/rail/calc.py --json']
TEST = dict(data={'': ['dev/tests/expected.json']}, parts={'': ('motion_link', 'motion_rail', 'firmware')}, program='[update_expected.py](dev/tests/update_expected.py): the real control program runs on a calculated hand', command='python dev/tests/update_expected.py')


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

    def springs(self, o):
        return between(self.push, o)

    def hours(self, o):
        return between(self.d['grip']['long_N'], o)

    def allowed(self, o):
        """N m that the control program allows here. For one printed finger alone, because the program cannot see whether both fingers touch"""
        d = self.d
        return min(between(d['torque_limit'], o), between(d.get('torque_limit_one_printed_finger') or d['torque_limit'], o))

    def friction(self, o):
        """N that the friction of motor and gear takes off the springs when the power is gone"""
        return self.d['loss']['drag_Nm'] * 1000 / between(self.way, o)

    def alone(self, o):
        """what stays of the springs without power"""
        return self.springs(o) - self.friction(o)

    def short(self, o):
        """everything the motor may give for a short time, friction taken off"""
        d, near = self.d, self.d['near_the_stops']
        T = self.allowed(o)
        if o <= near.get('before_closed_mm', near.get('mm', 0)):
            T = min(T, near.get('max_Nm', near.get('Nm', T)))
        lever = max(between(self.way, o), self.steep / 4) / 1000
        return min((self.springs(o) + max(T - d['loss']['drag_Nm'], 0) / lever) * d['loss']['efficiency'], self.most)

    def waiting(self, o):
        """percent of the torque that the motor can hold for ever, only to keep the springs open"""
        return self.springs(o) * between(self.way, o) / 1000 / self.ever * 100

    def openings(self, step=2):
        return sorted({*range(0, int(self.top) + 1, step), int(self.top)})


def low_high(f, D):
    v = [f(o) for o in D.openings()]
    return min(v), max(v)


def span(a, b, form='.0f'):
    a, b = f'{a:{form}}', f'{b:{form}}'
    return a if a == b else f'{a} to {b}'


def drives(c):
    return {h: Drive(c.get(h)) for h in c.hands()}


def wide(D):
    return f' (parts up to {D.top:.0f} mm)' if D.top < D.d['opening'][1] else ''


def force_charts(c):
    out = []
    for h, D in drives(c).items():
        def draw(T, D=D, h=h):
            end = D.d['opening'][1]
            fig, ax = T.card(f'{HAND[h]} holds {span(*low_high(D.hours, D))} N for hours', 'Force of each finger in N.' + (f' Over {D.top:.0f} mm only the springs hold.' if D.top < end else '') + f' No power: friction takes {max(map(D.friction, D.openings())):.0f} N off.', plot=285, left=52, right=28, bottom=62)
            o, s = D.openings(), [q for q in range(0, int(end) + 1, 2)]
            ax.set_xlim(0, end)
            ax.set_ylim(0, D.most * 1.13)
            ax.set_xticks(range(0, int(end) + 1, 20))
            ax.set_yticks(range(0, int(D.most) + 1, 20))
            ax.set_xlabel('opening in mm', fontsize=T.SMALL, labelpad=6)
            ax.tick_params(axis='x', pad=9)
            T.line(ax, o, [D.short(q) for q in o], T.gray)
            T.line(ax, o, [D.hours(q) for q in o], T.hand[h], linewidth=3.5)
            T.line(ax, s, [D.springs(q) for q in s], T.gray)
            for f, name in ((D.short, 'short grip'), (D.hours, 'for hours'), (D.springs, 'no power, springs only')):
                x = end * .42                                          # the name stands under its line, at the lowest point over the length of the text
                ax.annotate(name, (x, min(f(q) for q in range(int(x), int(x + end * .12)))), xytext=(0, -7), textcoords='offset points', ha='left', va='top', fontsize=T.SMALL, color=T.ink)
            T.limit(ax, D.most, f'{D.most:.0f} N, the program allows no more', at=0, ha='left')
            return fig
        out.append(Chart(f'grip_over_opening_{h}', f'{HAND[h]}, force of each finger over the opening. For hours {span(*low_high(D.hours, D))} N, for a short time {span(*low_high(D.short, D))} N{wide(D)}. Without power the springs push with {D.springs(0):.0f} N closed and {D.springs(D.d["opening"][1]):.0f} N open, and friction takes about {max(map(D.friction, D.openings())):.0f} N of it.', draw))
    return out


def force_meaning(c):
    Q = drives(c)
    N = load('dev/simulation/fea/olga/results/numbers_fea_link.json')
    soft = [f'{N[f"fea.link_grip_held_max_{o}_N"][0]:.0f} N at {o} mm' for o in (0, 70, 134)]
    L = ['The motor can hold this for hours: ' + ' and '.join(f'{span(*low_high(D.hours, D))} N on each finger for {HAND[h]}{wide(D)}' for h, D in Q.items()) + '.', '',
         f'**The plastic of OLGA Link should hold less than its motor can.** Around the glued pins of the outer arms our limit for hours is reached at about {listed(soft)}. Below that a grip may stay. See [strength](docs/results/strength.md#do-the-parts-of-olga-link-hold).', '']
    for h, D in Q.items():
        T, s = D.d['heat']['short'][0]
        L.append(f'- **{HAND[h]}:** a short grip gives {span(*low_high(D.short, D))} N{wide(D)}. The program allows {span(*low_high(D.allowed, D), ".1f")} N m for it, less when the hand is open wide, so that one finger alone is not overloaded. That is only for a short time: at {T:g} N m a warm motor has {s:.0f} s until the force goes down. Without power the springs push with {D.springs(0):.1f} N when the hand is closed, and friction in motor and gear takes about {D.friction(0):.1f} N of it. So count on about {D.alone(0):.0f} N.')
    return '\n'.join(L)


def force_table(c):
    out = []
    for h, D in drives(c).items():
        end = int(D.d['opening'][1])
        o = sorted({*range(0, end + 1, 20), int(D.top)})
        out.append((f'{HAND[h]}, all numbers', ['Opening, mm', 'For hours, N', 'Short grip, N', 'Torque for the short grip, N m', 'Springs, N', 'No power, friction off, N'],
                    [(q, f'{D.hours(q) if q <= D.top else D.springs(q):.1f}', f'{D.short(q):.1f}' if q <= D.top else 'springs only', f'{D.allowed(q):.2f}' if q <= D.top else 'none', f'{D.springs(q):.1f}', f'{D.alone(q):.1f}' if q <= D.top else 'not calculated') for q in o]))
    return out


def wait_text(c):
    out = []
    for h, D in drives(c).items():
        p = D.d.get('park') or {}
        out.append(f'{HAND[h]} up to about {D.d["wait_opening_mm"]:.0f} mm' + (f', or parked at {p["opening_mm"]:.0f} mm' if p.get('stays_without_power') else ''))
    return out


def wait_charts(c):
    Q = drives(c)
    top = max(D.waiting(o) for D in Q.values() for o in range(0, int(D.d['opening'][1]) + 1))
    title = 'Widest place to wait: ' + ', '.join(f'{HAND[h]} about {D.d["wait_opening_mm"]:.0f} mm' for h, D in Q.items())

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
            w, up = D.d['wait_opening_mm'], D.waiting(D.d['wait_opening_mm']) == max(E.waiting(D.d['wait_opening_mm']) for E in Q.values())
            T.dots(ax, [w], [D.waiting(w)], T.hand[h], size=11, z=5)
            ax.annotate(f'{HAND[h]} {w:.0f} mm', (w, D.waiting(w)), xytext=(-4, 30) if up else (-10, -26), textcoords='offset points', ha='right' if up else 'left', va='bottom' if up else 'top', fontsize=T.SMALL, color=T.ink, zorder=6)
            if (D.d.get('park') or {}).get('stays_without_power'):
                T.dots(ax, [D.d['park']['opening_mm']], [0], T.hand[h], size=11, z=5)
                ax.annotate(f'{HAND[h]} parked: 0', (D.d['park']['opening_mm'], 0), xytext=(-14, 10), textcoords='offset points', ha='right', va='bottom', fontsize=T.SMALL, color=T.ink, zorder=6)
        return fig
    return [Chart('wait_open', '. '.join(f'{HAND[h]}: the springs ask for {D.waiting(0):.0f} percent of the torque for ever when it is closed and {max(D.waiting(o) for o in range(0, 141)):.0f} percent at most. It may wait up to {D.d["wait_opening_mm"]:.0f} mm' for h, D in Q.items()) + '.', draw)]


def wait_meaning(c):
    Q = drives(c)
    L = ['Between two jobs do not let a hand wait wider open than this: ' + ', '.join(wait_text(c)) + '.']
    for h, D in Q.items():
        w, end = D.d['wait_opening_mm'], D.d['opening'][1]
        if not (D.d.get('park') or {}).get('stays_without_power'):
            L.append(f'{HAND[h]} cannot park. Fully open the springs ask for {D.waiting(end):.0f} % of what the motor can hold for ever, so the motor gets too warm after some time.')
        else:
            L.append(f'{HAND[h]} asks for the most torque near {max(range(0, int(end) + 1), key=D.waiting)} mm. Parked it needs none.')
        if D.waiting(w) > 100.5:
            L.append(f'The dot of {HAND[h]} lies a little above the line ({D.waiting(w):.0f} %), because the limit in the table is rounded down. So take a few millimeters less for many hours.')
    return ' '.join(L)


def wait_table(c):
    Q = drives(c)
    f = lambda D, q: f'{D.springs(q) * between(D.way, q) / 1000:.2f} N m, {D.waiting(q):.0f} %'
    rows = [(f'{q} mm open', *(f(D, q) for D in Q.values())) for q in range(0, 141, 20)] + [('For ever', *(f'{D.ever:.2f} N m' for D in Q.values()))]
    return [('All numbers of the chart', ['Torque to stay open', *(HAND[h] for h in Q)], rows)]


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
    """[(name, {hand: value})] as two bars per name"""
    return [(n if i == 0 else '', v[h], T.hand[h], f'{HAND[h]} {form.format(v[h])}') for n, v in rows for i, h in enumerate(H)]


def said(rows, form='{:.2f} s'):
    return '; '.join(f'{n}: ' + ', '.join(f'{HAND[h]} {form.format(v[h])}' for h in H) for n, v in rows) + '.'


def speed_rows(c):
    return [(f'{w} at {p} % speed', {h: sim(c, h, f'{k}_s_{p}') for h in H}) for p in (100, 50, 25) for w, k in (('Opening', 'open'), ('Closing', 'close'))]


def speed_charts(c):
    rows = speed_rows(c)
    v = [q for _, r in rows[:2] for q in r.values()]
    return [Chart('speed', said(rows), lambda T: T.bar_rows(f'A full stroke takes {span(min(v), max(v), ".1f")} s at full speed', 'Time for the whole way of the fingers, closed to fully open or back.', pairs(T, rows)))]


def speed_meaning(c):
    a, b = (r for _, r in speed_rows(c)[:2])
    amp = max(sim(c, h, f'{k}_peak_A') for h in H for k in ('open', 'close'))
    return ('Plan ' + ' and '.join(f'{a[h] + b[h]:.1f} s for {HAND[h]}' for h in H) + ' to open and close once at full speed. '
            f'The program keeps the hand slow enough, so that it takes no more than {amp:.2f} A from the robot. Closing takes longer than opening, because the springs push along and the motor must hold them back.' if all(b[h] > a[h] for h in H) else
            'Plan ' + ' and '.join(f'{a[h] + b[h]:.1f} s for {HAND[h]}' for h in H) + f' to open and close once at full speed. The hand takes no more than {amp:.2f} A from the robot.')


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


CAMPAIGNS = [
    Campaign(key='grip_over_opening', question='How hard do the hands grip?', data=MOTION, loaded='The opening, from closed to fully open. Three cases: a grip for hours, a short grip, and no power',
             settings=lambda c: '<br>'.join(f'{HAND[h]}: motor {D.ever:g} N m for hours. For a short grip the control program allows {span(*low_high(D.allowed, D), ".2f")} N m, by opening. The motor could give {max(q[1] for q in D.d["torque_limit"]):g} N m. {(1 - D.d["loss"]["efficiency"]) * 100:.0f} % and {D.d["loss"]["drag_Nm"]:g} N m are lost by friction' for h, D in drives(c).items()),
             runs='One calculation for each opening', program=CALC, command=AGAIN, answer=lambda c: 'the motor holds for hours: ' + ', '.join(f'{HAND[h]} {span(*low_high(D.hours, D))} N' for h, D in drives(c).items()) + ' on each finger',
             charts=force_charts, meaning=force_meaning, tables=force_table,
             trust='The lever of cam and gear is known well, and the springs come from a catalog. Not sure: the torque for each ampere (two pages of the motor maker do not agree) and the friction. The time limits come from a simple heat model. Nobody has put a hand on a scale yet.',
             more=[('test: force against command', 'dev/tests/protocols/4_force.md')]),
    Campaign(key='wait_open', question='How far open may a hand wait for hours?', data=MOTION, loaded='The opening. The springs push, the motor holds against them',
             settings=lambda c: 'Limit: the torque that the motor can hold for ever without getting too hot, ' + ', '.join(f'{HAND[h]} {D.ever:g} N m' for h, D in drives(c).items()) + '. Friction would help, it is not counted', runs='One calculation for each opening', program=CALC, command=AGAIN,
             answer=lambda c: ', '.join(wait_text(c)), charts=wait_charts, meaning=wait_meaning, tables=wait_table, trust='The springs are known well. The limit comes from a simple heat model of a motor in a closed plastic body, and nobody has measured it. The motor reports its own temperature, so look at that first.',
             more=[('heat in the control program', 'software/firmware_ak/CONTROL.md#heat')]),
    Campaign(key='speed', question='How fast do the hands open and close?', loaded='Full stroke at three speeds', settings='At most 1 A from the robot. The motor gives nothing back to the brake', runs='6 strokes for each hand',
             answer=lambda c: 'full stroke, open and close: ' + ', '.join(f'{HAND[h]} {sim(c, h, "open_s_100"):.1f} s and {sim(c, h, "close_s_100"):.1f} s' for h in H), charts=speed_charts, meaning=speed_meaning,
             trust='The control program is the real one, the motor, the gears and the friction are calculated. More friction makes the hand slower.', tables=lambda c: [('All numbers of the chart', ['Stroke', *(HAND[h] for h in H)], [(n, *(f'{r[h]:.2f} s' for h in H)) for n, r in speed_rows(c)])],
             more=[('test: speed and time', 'dev/tests/protocols/5_speed_and_heat.md')], **TEST),
    Campaign(key='power_cut', question='What happens when the power goes away?', loaded='Power cut while a hand is open, and while it holds a part of 40 mm', settings='All springs in. OLGA Link starts at 130 mm, because at 140 mm it is parked and stays open. OLGA Rail starts at 140 mm', runs='4 cases with an open hand, 4 with a part',
             answer=lambda c: 'an open hand closes in ' + ', '.join(f'{cut_rows(c)[0][1][h]:.1f} s ({HAND[h]})' for h in H) + ' when the brake works', charts=cut_charts, meaning=cut_meaning, tables=cut_table,
             trust='Weak until somebody has tested it. The brake works only if the motor feeds its own plug when it is turned without power. That is a guess. Check it with a multimeter before any spring goes in.', more=[('test: brake', 'dev/tests/protocols/2_brake_and_size.md'), ('the circuit of the brake', 'electrical/olga_board/README.md')], **TEST),
    Campaign(key='heat', question='How warm does a hand get?', loaded='A grip of 50 N for hours, and a grip of 100 N, both on a part of 40 mm', settings='Room of 25 °C, closed plastic body, still air', runs='One calculation for each hand and grip',
             answer=lambda c: 'after hours at 50 N: ' + ', '.join(f'{value(c, "plastic_max", h):.0f} °C ({HAND[h]})' for h in H), charts=heat_charts, meaning=heat_meaning,
             trust='A simple heat model with a few bodies and guessed air gaps. Expect a real hand to be some degrees off, up or down. The motor reports the temperature of its driver, not of its winding.',
             tables=lambda c: [('All numbers of the charts', ['', *(HAND[h] for h in H)], [('Hottest plastic at 50 N, room of 25 °C', *(f'{value(c, "plastic_max", h):.0f} °C' for h in H)), ('Limit', *(f'{value(c, "plastic_max", h, "stop"):.0f} °C' for h in H)), ('Current from the robot at 50 N', *(f'{sim(c, h, "hold_A_50"):.2f} A' for h in H)),
                                                                                         ('Minutes at 100 N until the warning', *(f'{sim(c, h, "heat_warning_min"):.1f}' for h in H)), ('Force after ten minutes, 100 N asked', *(f'{sim(c, h, "after_10min_N"):.0f} N' for h in H))])],
             more=[('test: heat', 'dev/tests/protocols/5_speed_and_heat.md')], **TEST),
]
