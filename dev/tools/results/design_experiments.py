"""Design experiments: change the sizes, look what happens.

No number of a result stands in this file. Sizes, limits and heat limits come from the two experiments.py, with the function const()."""
import ast
import re

import numpy as np

from . import strength
from .core import Campaign, Chart, down, listed, minus, signed, text, ticks

TITLE = 'Design experiments'
INTRO = """
Which size matters? We changed the sizes of a hand in the computer, many at the same time and in a clever plan, and calculated the hand again each time. So we know which size decides what, and where the best place is.

The first experiments of OLGA Link led to stronger arms. A record that says "older parts" was calculated before such a change. It explains the decision, it does not describe the hand of today.

Before you run an experiment again, delete its folder `data`. A finished row is not calculated twice.
"""
L, R = 'dev/simulation/experiments/link/', 'dev/simulation/experiments/rail/'
PL, PR = f'[experiments.py]({L}experiments.py)', f'[experiments.py]({R}experiments.py)'
WHOLE = {'link': [('the whole study', L + 'README.md')], 'rail': [('the whole study', R + 'README.md')]}


# ================================================================ helpers
_const = {}


def const(rel, name):
    """a constant of a program, without starting the program: it would need the CAD"""
    if (rel, name) not in _const:
        for n in ast.parse(text(rel)).body:
            if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == name:
                _const[rel, name] = eval(compile(ast.Expression(n.value), rel, 'eval'), {'__builtins__': {}, 'dict': dict})
                break
        else:
            raise KeyError(f'{name} is not in {rel} any more')
    return _const[rel, name]


def par(h):
    """{size: (low, as designed, high, unit, name)}"""
    return const((L if h == 'link' else R) + 'experiments.py', 'PAR')


def limit(kind, way=0):
    """what we allow the printed plastic, MPa. way 0 = along the layers, 1 = across"""
    return const(L + 'experiments.py', 'LIMIT')[kind][way]


def beside(c, key):
    """another record of this page, or of the strength page. None when its data belongs to other parts than the data of c"""
    q = next(q for q in CAMPAIGNS + strength.CAMPAIGNS if q.key == key)
    q.look()
    (h, s), = q.states.items()
    return q if q.ok(h) and s.word == c.states[h].word else None


def near(rows, **k):
    """the row where all these columns have these values"""
    return next(r for r in rows if all(r[a] == b for a, b in k.items()))


def first_big(t):
    return t[0].upper() + t[1:]


# ================================================================ which size decides what
#                size: (what changes, the size in a sentence)
SIZE = {'link': dict(LEVER=('Longer roller lever', 'the roller lever'), PLATE=('Thicker lever plate', 'the lever plate'), WALL=('Thicker arm walls', 'the arm walls'), WIDTH=('Wider arms', 'the arm width'), SPRING=('Stiffer spring', 'the spring'),
                     SLOPE=('Flatter cam', 'the slope of the cam'), FINGER=('Longer finger', 'the finger length')),
        'rail': dict(PLATE=('Jaw plate 10 % thicker', 'the jaw plate'), SPACING=('Blocks 10 % further apart', 'the distance of the blocks'), BLOCK=('', 'the size of the rail'), FINGER=('', 'the finger length'), DEPTH=('', 'the depth of the body'),
                     PINION=('Gear with 10 % more teeth', 'the gear'), COILS=('Springs with 10 % more coils', 'the springs'))}
#                answer: (name in a title, words for the sub line, better: 1 more, -1 less, digits, unit, name in the table)
ANSWER = {'link': dict(grip_long_N=('Grip for hours', 'The grip that the motor can hold for hours.', 1, 1, 'N', 'Grip for hours'), no_power_N=('Grip without power', 'The grip of the springs alone.', 1, 1, 'N', 'Grip without power'),
                       arm_MPa=('Stress in the arms', 'Highest stress in the arms, 100 N on each finger near the fingertip.', -1, 1, 'MPa', 'Stress in the arms, 100 N near the fingertip'),
                       side_open_mm=('Give from the side', 'Movement of a fingertip, 50 N from the side, hand open.', -1, 2, 'mm', 'Give, 50 N from the side'),
                       grip_short_N=('', '', 1, 0, 'N', 'Short grip'), wait_opening_mm=('', '', 1, 0, 'mm', 'Widest opening to wait for ever'), shelf_MPa=('', '', -1, 1, 'MPa', 'Stress under the spring, all the time'),
                       shell_one_MPa=('', '', -1, 1, 'MPa', 'Stress in the shells, 100 N on one finger'), give_all_mm=('', '', -1, 2, 'mm', 'Give, 50 N of grip'), cam_wall_mm=('', '', 1, 2, 'mm', 'Wall between the cam grooves'), mass_g=('', '', -1, 0, 'g', 'Mass')),
          'rail': dict(give_side_mm=('Give from the side', 'Movement of a fingertip, 50 N from the side, hand open.', -1, 2, 'mm', 'Give, 50 N from the side'), grip_hours_N=('Grip for hours', 'The grip that the motor can hold for hours, hand closed.', 1, 1, 'N', 'Grip for hours'),
                       m_jaw=('Margin of the jaw', 'Allowed stress divided by the stress. The worst load counts.', 1, 2, '', 'Margin of the jaw'), no_power_N=('', '', 1, 1, 'N', 'Grip without power'), wait_mm=('', '', 1, 0, 'mm', 'Widest opening to wait for ever'),
                       m_body=('', '', 1, 2, '', 'Margin of the shells'), m_spring=('', '', 1, 2, '', 'Margin of the springs'), give_grip_mm=('', '', -1, 3, 'mm', 'Give, 50 N of grip'), play_side_mm=('', '', -1, 3, 'mm', 'Play from the side'), mass_g=('', '', -1, 0, 'g', 'Mass'))}


def step(h, k):
    """what was done to a size: 10 % more, or one real step where 10 % is not possible"""
    lo, now, hi, *_ = par(h)[k]
    if h == 'rail' and k in ('BLOCK', 'FINGER', 'DEPTH'):
        return {'BLOCK': f'Rail MGN{hi:g}C instead of MGN{lo:g}C', 'FINGER': f'Finger {hi:g} mm instead of {lo:g} mm', 'DEPTH': f'Body {hi - now:g} mm deeper'}[k]
    return SIZE[h][k][0]


def effects(c, h):
    """{answer: (value as designed, {size: change})}"""
    if h == 'link':
        return {r['result']: (r['now'], {k: r[k + '_per_10_percent'] for k in par(h)}) for r in c.get(h)}
    return {r['answer']: (r['as_designed'], {k: r[k + '_table'] for k in par(h)}) for r in c.get(h)}


def sorted_effects(c, h, answer):
    """[(size, change in percent)], the largest first, and the ones under 1 percent"""
    now, e = effects(c, h)[answer]
    q = sorted(((k, 100 * v / now) for k, v in e.items()), key=lambda x: -abs(x[1]))
    return [x for x in q if abs(x[1]) >= 1], [x for x in q if abs(x[1]) < 1]


def who(c, h, answer):
    """the sizes that decide this answer: all that have at least half of the largest effect"""
    q = sorted_effects(c, h, answer)[0]
    return [SIZE[h][k][1] for k, v in q if abs(v) >= abs(q[0][1]) / 2]


def decide(names):
    return listed(names) + (' decides' if len(names) == 1 else ' matter most')


def shown(h):
    return [a for a, v in ANSWER[h].items() if v[0]]


SHORT = dict(grip_long_N='Grip,\nhours', no_power_N='Grip, no\npower', arm_MPa='Stress,\narms', side_open_mm='Give,\nside', give_side_mm='Give,\nside', grip_hours_N='Grip,\nhours', m_jaw='Margin,\njaw', m_spring='Margin,\nsprings')


def size_charts(c):
    """one table of colors with all sizes"""
    h, out = c.hands()[0], []
    E, A = effects(c, h), shown(h)
    pct = {(k, a): 100 * E[a][1][k] / E[a][0] for a in A for k in par(h)}
    order = sorted(par(h), key=lambda k: -max(abs(pct[k, a]) for a in A))
    lazy = [SIZE[h][k][1] for k in order if max(abs(pct[k, a]) for a in A) < 1]
    top = {a: max(par(h), key=lambda k: abs(pct[k, a])) for a in A}
    title = 'Each size has its own job' if len(set(top.values())) == len(A) else 'A few sizes decide nearly everything'

    def whole(T):
        t = 'What changes when one size grows by 10 %. ' if h == 'link' else 'What changes when one size changes. '
        return matrix(T, title, t + 'Color: better. Gray: worse. Stronger: more.', [(k, step(h, k)) for k in order], [(a, SHORT[a]) for a in A], pct, {a: ANSWER[h][a][2] for a in A}, T.hand[h])
    out.append(Chart(c.key, f'{title}. ' + ' '.join(f'{ANSWER[h][a][0]}: {decide(who(c, h, a))}.' for a in A) + (f' Hardly any effect: {listed(lazy)}.' if lazy else ''), whole))
    return out


def matrix(T, title, sub, rows, cols, value, good, color):
    """rows = sizes, columns = answers, the number is the change in percent"""
    from matplotlib.patches import FancyBboxPatch
    from .style import width
    H = 33.0
    left = T.PAD + max(width(n, T.SMALL) for _, n in rows) + 12
    fig, ax = T.card(title, sub, plot=H * len(rows), left=left, right=18, top=52)
    ax.set_xlim(0, len(cols))
    ax.set_ylim(len(rows), 0)
    ax.axis('off')
    wide = (T.W - left - 18) / len(cols)
    gx, gy = 1.5 / wide, 1.5 / H
    for i, (a, n) in enumerate(cols):
        top = max(abs(value[k, a]) for k, _ in rows)
        for y, line in zip((26, 9), n.split('\n')):
            ax.annotate(line, (i + .5, 0), xytext=(0, y), textcoords='offset points', ha='center', va='baseline', fontsize=T.SMALL, color=T.soft, annotation_clip=False)
        for j, (k, _) in enumerate(rows):
            v = value[k, a]
            fc = blend(T.surface, color if v * good[a] > 0 else T.gray, .16 + .62 * abs(v) / top) if abs(v) >= .5 else T.surface
            ax.add_patch(FancyBboxPatch((i + gx, j + gy), 1 - 2 * gx, 1 - 2 * gy, boxstyle='round,pad=0,rounding_size=.06', mutation_aspect=wide / H, fc=fc, ec='none', zorder=3))
            ax.text(i + .5, j + .52, signed(v, 0, '%') if abs(v) >= .5 else '0', ha='center', va='center', fontsize=T.TEXT, color=ink_on(T, fc) if abs(v) >= .5 else T.soft, zorder=5)
    for j, (_, n) in enumerate(rows):
        ax.annotate(n, (0, j + .5), xytext=(T.PAD - left, 0), textcoords='offset points', ha='left', va='center', fontsize=T.SMALL, color=T.ink, annotation_clip=False)
    return fig


def size_answer(c):
    h = c.hands()[0]
    return '; '.join(f'{ANSWER[h][a][0][0].lower() + ANSWER[h][a][0][1:]}: {listed(who(c, h, a))}' for a in shown(h))


def size_meaning(c):
    h = c.hands()[0]
    t = 'Change the right size. This decides:\n\n' + '\n'.join(f'- **{ANSWER[h][a][0]}:** {listed(who(c, h, a))}' for a in shown(h)) + '\n\n'
    E = effects(c, h)
    if h == 'link':
        s, lim, rows = E['arm_MPa'][0], limit('short'), [r for r in c.get(h, 1) if r['run'] > 0]
        thin = const(L + 'experiments.py', 'WALL_MIN')
        n = sum(r['cam_wall_mm'] < thin for r in rows)
        t += f'With 100 N near the fingertips the arms saw {s:.1f} MPa' + (f', and our limit is {lim:g} MPa. That is too much' + (', so the arms were made stronger after this.' if c.old() else '.') if s > lim else f', inside our limit of {lim:g} MPa.')
        t += f' A stiffer spring also loads its seat in the arm all the time: {E["shelf_MPa"][0]:.1f} MPa, with a limit of {limit("held"):g} MPa for such a load.'
        t += f'\n\nIn {n} of the {len(rows)} runs the wall between the two cam grooves gets thinner than {thin:g} mm. Such a cam cannot be made. These runs only show the direction.' if n else ''
    else:
        t += f'A bigger rail makes the hand stiffer, but it also adds {E["mass_g"][1]["BLOCK"]:.0f} g. The springs have the smallest reserve: their margin is {down(E["m_spring"][0], 2)}. So cut them one coil too long, never too short.'
    return t


def size_trust(c):
    h = c.hands()[0]
    a = 'arm_MPa' if h == 'link' else 'give_side_mm'
    r = next(r for r in c.get(h) if (r.get('result') or r.get('answer')) == a)
    pair, most = abs(r.get('pair_effect', r.get('largest_pair'))), max(abs(r[k if h == 'link' else k + '_low_to_high']) for k in par(h))
    return (f'Good for comparing, weaker for exact values. Each effect is a straight line between a low and a high value, so do not use it far outside of them. Two sizes together can do more or less than their sum: for the {ANSWER[h][a][0][0].lower() + ANSWER[h][a][0][1:]} '
            f'the largest such extra is {100 * pair / most:.0f} % of the largest single effect. ' + ('Wear, hits and bad prints are not in it.' if h == 'link' else 'The margin of the jaw leaves out the places close to its screws. Beside the rack screw it is lower, see [the next record](#what-makes-olga-rail-stiffer-and-stronger). '
                                                                                         'Not every step fits into the hand without other changes: another gear or a thicker jaw needs new places for screws and springs.'))


def size_tables(c):
    h = c.hands()[0]
    P, E = par(h), effects(c, h)
    form = lambda v, d, sign='': '0' if not float(f'{abs(v):.{d}f}') else minus(f'{v:{sign}.{d}f}')
    rows = [(n + (f', {u}' if u else ''), form(E[a][0], d), *(form(E[a][1][k], d, '+') for k in P)) for a, (_, _, _, d, u, n) in ANSWER[h].items()]
    return [('What we changed', ['Size', 'Low', 'As designed', 'High', 'Unit'], [(P[k][4], *(f'{v:g}' for v in P[k][:3]), P[k][3]) for k in P]),
            ('All effects, in units', ['Answer', 'As designed'] + [step(h, k) + (', 10 %' if h == 'link' else '') for k in P], rows)]


def size_runs(c):
    h = c.hands()[0]
    n = [r['run'] for r in c.get(h, 1)]
    return f'{sum(r > 0 for r in n)} planned runs and the hand as designed. All combinations would be {2 ** len(par(h))}'


def sizes(h, **k):
    return Campaign(key=f'{h}_sizes', show_old=True, loaded=lambda c: f'{len(par(h))} sizes, each at a low and a high value: ' + ', '.join(SIZE[h][q][1].removeprefix('the ') for q in par(h)), runs=size_runs, answer=size_answer, charts=size_charts, meaning=size_meaning, trust=size_trust, tables=size_tables,
                    more=WHOLE[h], **k)


# ================================================================ maps: two sizes, one number in every field
def blend(a, b, t):
    q = [[int(s[i:i + 2], 16) for i in (1, 3, 5)] for s in (a, b)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(*q))


def light(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return sum(w * (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for w, x in zip((.2126, .7152, .0722), v))


def ink_on(T, c):
    """the ink with more contrast on this color"""
    con = lambda a, b: (max(light(a), light(b)) + .05) / (min(light(a), light(b)) + .05)
    return max(('#1b1d1f', '#ffffff'), key=lambda q: con(q, c))


def field(T, title, sub, X, Y, xname, yname, value, good, chosen, color, left=62, over=()):
    """a field for every pair of sizes with its number. Darker = more. Fields that are not possible have no color. A frame marks the chosen one. X, Y = [(value, text)], Y from top to bottom. over = [(first column, last column, words above them)]"""
    from matplotlib.patches import FancyBboxPatch
    H = 33.0
    fig, ax = T.card(title, sub, plot=H * len(Y), left=left, bottom=60, top=58 if over else 34)
    for i, j, words in over:
        ax.annotate(words, ((i + j + 1) / 2, 0), xytext=(0, 9), textcoords='offset points', ha='center', va='baseline', fontsize=T.SMALL, color=T.soft, annotation_clip=False)
    ax.set_xlim(0, len(X))
    ax.set_ylim(len(Y), 0)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ok = [value[x, y] for x, _ in X for y, _ in Y if good[x, y]]
    lo, hi = min(ok), max(ok)
    lo = min(lo, .8 * hi)                                              # nearly equal fields also get nearly the same color
    wide = (T.W - left - T.PAD) / len(X)
    gx, gy = 1.5 / wide, 1.5 / H                                       # the gap between two fields
    for i, (x, _) in enumerate(X):
        for j, (y, _) in enumerate(Y):
            v, me = value[x, y], (x, y) == chosen
            fc = blend(T.surface, color, .16 + .62 * (v - lo) / (hi - lo or 1)) if good[x, y] else 'none'
            ax.add_patch(FancyBboxPatch((i + gx, j + gy), 1 - 2 * gx, 1 - 2 * gy, boxstyle='round,pad=0,rounding_size=.06', mutation_aspect=wide / H, fc=fc, ec=T.ink if me else 'none', lw=2.5 if me else 0, zorder=4 if me else 3))
            ax.text(i + .5, j + .52, f'{v:.0f}', ha='center', va='center', fontsize=T.TEXT, fontweight='bold' if me else 'normal', color=ink_on(T, fc) if good[x, y] else T.gray, zorder=5)
    ax.set_xticks([i + .5 for i in range(len(X))], [t for _, t in X])
    ax.set_yticks([j + .5 for j in range(len(Y))], [t for _, t in Y])
    ax.set_xlabel(xname, fontsize=T.SMALL, labelpad=7)
    ax.annotate(yname, (0, 1), xycoords='axes fraction', xytext=(T.PAD - left, 34 if over else 11), textcoords='offset points', ha='left', va='baseline', fontsize=T.SMALL, color=T.soft, annotation_clip=False)
    return fig


BEND = 6.55                                                            # mm, setting of chart_window() in link/experiments.py: the cam groove must not turn tighter than its roller


def cam_map(c):
    """all runs, which cams can be made, the one as designed, the best one"""
    rows, thin, P = c.get('link'), const(L + 'experiments.py', 'WALL_MIN'), par('link')
    at = {(r['SPRING'], r['SLOPE']): r for r in rows}
    ok = {k: r['cam_wall_mm'] >= thin and r['cam_bend_mm'] >= BEND for k, r in at.items()}
    now = P['SPRING'][1], P['SLOPE'][1]
    return at, ok, now, max((k for k in at if ok[k]), key=lambda k: at[k]['grip_long_N'])


def cam_title(c):
    at, ok, now, best = cam_map(c)
    if not ok[now]:
        return 'The chosen cam cannot be made'
    if best == now:
        return 'No other cam that can be made grips more'
    d = at[best]['grip_long_N'] - at[now]['grip_long_N']
    return f'Another cam would grip {d:.1f} N more'


def cam_charts(c):
    at, ok, now, best = cam_map(c)
    X, Y = sorted({k[0] for k in at}), sorted({k[1] for k in at}, reverse=True)

    def draw(T):
        return field(T, cam_title(c), 'Grip for hours in N on each finger. No color: this cam cannot be made. Frame: the chosen one.', [(x, f'{x:.2f}') for x in X], [(y, f'{y:g}') for y in Y], 'spring, N/mm', 'slope of the cam in N, a flatter cam is higher up',
                     {k: r['grip_long_N'] for k, r in at.items()}, ok, now, T.link)
    return [Chart('link_spring_and_cam', f'{cam_title(c)}. The chosen spring and cam hold {at[now]["grip_long_N"]:.0f} N for hours. {sum(ok.values())} of {len(ok)} cams can be made.', draw)]


def cam_meaning(c):
    at, ok, now, best = cam_map(c)
    q, S = at[now], sorted(c.get('link', 1), key=lambda r: r['SPRING'])
    mid = min(S, key=lambda r: abs(r['SPRING'] - now[0]))
    t = (f'Keep the cam and the spring: of all cams that can be made, none holds more than the {q["grip_long_N"]:.0f} N for hours of the chosen one.' if best == now else
         f'The chosen cam holds {q["grip_long_N"]:.0f} N for hours, the best one that can be made {at[best]["grip_long_N"]:.0f} N.')
    t += f' A flatter cam would grip more, but then the wall between its two grooves gets thinner than {const(L + "experiments.py", "WALL_MIN"):g} mm.'
    soft = [r for r in S if r['SPRING'] < mid['SPRING']]
    if soft:
        r = soft[0]
        t += (f'\n\nYou already have the cam? Another spring works too. A spring that is {100 * (1 - r["SPRING"] / mid["SPRING"]):.0f} % softer still holds {r["grip_long_N"]:.0f} N for hours, but only {r["no_power_N"]:.0f} instead of {mid["no_power_N"]:.0f} N without power. '
              f'In return the motor needs less torque to keep the hand open: {r["wait_Nm"]:.2f} instead of {mid["wait_Nm"]:.2f} N m.')
    return t


def cam_tables(c):
    at, ok, now, _ = cam_map(c)
    base = min((r['SPRING'] for r in c.get('link', 1)), key=lambda v: abs(v - now[0]))
    return [('All combinations', ['Spring, N/mm', 'Cam slope, N', 'Grip for hours, N', 'Short grip, N', 'Without power, N', 'Wall between the grooves, mm', 'Tightest bend of the groove, mm', 'Can be made'],
             [(f'{k[0]:g}', f'{k[1]:g}', f'{r["grip_long_N"]:.1f}', f'{r["grip_short_N"]:.0f}', f'{r["no_power_N"]:.1f}', f'{r["cam_wall_mm"]:.2f}', f'{r["cam_bend_mm"]:.2f}', ('yes, chosen' if k == now else 'yes') if ok[k] else 'no') for k, r in at.items()]),
            ('Another spring in the finished cam', ['Spring', 'Grip for hours, N', 'Short grip, N', 'Without power, N', 'Torque to wait, N m'],
             [('as designed' if r['SPRING'] == base else f'{abs(100 * (r["SPRING"] / base - 1)):.0f} % {"softer" if r["SPRING"] < base else "stiffer"}', f'{r["grip_long_N"]:.0f}', f'{r["grip_short_N"]:.0f}', f'{r["no_power_N"]:.0f}', f'{r["wait_Nm"]:.2f}') for r in c.get('link', 1)])]


def gear_map(c):
    rows, P = c.get('rail'), par('rail')
    at = {(r['PINION'], r['COILS']): r for r in rows}
    now = P['PINION'][1], P['COILS'][1]
    ok = {k: k[0] == now[0] and r['m_spring'] >= 1 and r['spring_fits'] == 'yes' for k, r in at.items()}      # another gear moves both racks: not possible in this hand. 'no': with all coils pressed together the spring is longer than its room
    return at, ok, now, max((k for k in at if ok[k] and k[0] == now[0]), key=lambda k: at[k]['grip_hours_N'])


def gear_title(c):
    at, ok, now, best = gear_map(c)
    return 'The chosen springs do not last' if not ok[now] else 'No spring that lasts grips more with this gear' if best == now else f'{best[1]:g} coils would grip {at[best]["grip_hours_N"] - at[now]["grip_hours_N"]:.1f} N more'


def gear_charts(c):
    at, ok, now, best = gear_map(c)
    X, Y = sorted({k[0] for k in at}), sorted({k[1] for k in at})
    i = X.index(now[0])
    over = [q for q in ((0, i - 1, 'racks must move'), (i + 1, len(X) - 1, 'racks must move')) if q[0] <= q[1]]

    def draw(T):
        return field(T, gear_title(c), 'Grip for hours in N on each finger, hand closed. Color: fits this hand and lasts. Frame: the chosen one.', [(x, f'{x:g}') for x in X], [(y, f'{y:g}') for y in Y], 'teeth of the gear', 'coils of the thick spring',
                     {k: r['grip_hours_N'] for k, r in at.items()}, ok, now, T.rail, left=50, over=over)
    return [Chart('rail_gear_and_springs', f'{gear_title(c)}. The chosen gear has {now[0]:g} teeth, the thick spring {now[1]:g} coils, together they hold {at[now]["grip_hours_N"]:.0f} N for hours. Fewer teeth would grip more, but with any other gear the racks must move, so it does not fit into this hand. Fewer coils grip more too, but such springs wear out.', draw)]


def gear_meaning(c):
    at, ok, now, best = gear_map(c)
    q, few = at[now], min(k[0] for k in at)
    more = next((at[k] for k in sorted(at) if k[0] == now[0] and k[1] > now[1]), None)
    t = f'Keep {now[0]:g} teeth and {now[1]:g} coils, and never cut the springs shorter: their margin against wear is only {down(q["m_spring"], 2)}.' if ok[now] else f'The chosen springs do not last for ever: their margin is {down(q["m_spring"], 2)}.'
    if more:
        t += f' With {more["COILS"]:g} coils the margin is {down(more["m_spring"], 2)} and the hand loses {q["grip_hours_N"] - more["grip_hours_N"]:.1f} N.'
    if (few, now[1]) in at:
        s = at[few, now[1]]
        t += (f'\n\nA gear with {few:g} teeth would hold {s["grip_hours_N"]:.0f} N for hours instead of {q["grip_hours_N"]:.0f} N, and the hand could wait {s["wait_mm"]:.0f} mm open instead of {q["wait_mm"]:.0f} mm. But it does not fit into this hand: every other gear moves both racks. With {few:g} teeth they move inward, '
              'and then their screws miss the metal of the jaw. That is a new jaw, not only a new gear. The gears between were calculated, but nobody has drawn a place for their racks.')
    s = beside(c, 'strength_rail')
    r = min((r for r in s.get('rail')['rows'] if r['part'].startswith('Spring ') and r['case'] == 'springs_held'), key=lambda r: r['margin'], default=None) if s else None
    if r:
        t += f' The [strength run](docs/results/strength.md#do-the-parts-of-olga-rail-hold) uses a fixed limit of {r["allowed_MPa"]:g} MPa for the wire and gives a margin of {down(r["margin"], 2)}, the formula here counts the strokes and gives {down(q["m_spring"], 2)}. Both say: no reserve.'
    return t


def gear_tables(c):
    at, ok, now, _ = gear_map(c)
    return [('All combinations', ['Teeth', 'Coils', 'Grip for hours, N', 'Without power, N', 'Waits for ever up to, mm', 'Full stroke with our firmware, s', 'Margin of the springs', 'Possible'],
             [(f'{k[0]:g}', f'{k[1]:g}', f'{r["grip_hours_N"]:.1f}', f'{r["no_power_N"]:.1f}', f'{r["wait_mm"]:.0f}', f'{r["stroke_firmware_s"]:.2f}', down(r['m_spring'], 2), ('yes, chosen' if k == now else 'yes') if ok[k] else 'no, the racks must move' if k[0] != now[0] else 'no, wears out' if r['m_spring'] < 1 else 'no, does not fit') for k, r in at.items()])]


# ================================================================ arms of OLGA Link
OPENINGS = (0, 100, 134)                                               # names of the columns


def worst(r, loads, way='along', arms=('inner', 'outer')):
    return max(r[f'{a}_{n}{o}_{way}'] for a in arms for n in loads for o in OPENINGS)


def arm_data(c):
    """{wall: [(width, stress)]}, wall and width as designed"""
    out = {}
    for r in c.get('link'):
        out.setdefault(r['WALL'], []).append((r['WIDTH'], worst(r, ('tip',))))
    return {k: sorted(v) for k, v in sorted(out.items())}, par('link')['WALL'][1], par('link')['WIDTH'][1]


def arm_title(c):
    d, w, b = arm_data(c)
    best, lim = min(s for q in d.values() for _, s in q), limit('short')
    return 'Thicker and wider arms help, but not enough' if best > lim else 'Some arms stay inside the limit'


LAYERS = {'x': 'Arm lies on its side, as we say', 'y': 'Layers from front to rear', 'z': 'Arm stands up'}


def layer_data(c):
    """[(name, stress across the layers)], as designed first"""
    _, w, b = arm_data(c)
    now = near(c.get('link'), WALL=w, WIDTH=b)
    q = {'x': now} | {r['layers']: r for r in c.get('link', 1) if r['mesh'] == 'same'}
    return [(k, LAYERS[k], worst(r, ('tip', 'side', 'spring'), 'across')) for k, r in q.items()]


def arm_charts(c):
    d, w, b = arm_data(c)
    lim = limit('short')
    s = dict(d[w])[b]

    def draw(T):
        every = [y for q in d.values() for _, y in q] + [lim]
        fig, ax = T.card(arm_title(c), 'Highest stress in the arms in MPa, 100 N on each finger near the fingertip. Ring: ' + ('as designed, before the change.' if c.old() else 'as designed.'), plot=250, left=46, right=100, bottom=62)
        for k, q in d.items():
            T.line(ax, *zip(*q), T.link if k == w else T.gray, f'wall {k:.1f} mm')
        ax.scatter([b], [s], s=190, facecolor='none', edgecolor=T.ink, linewidth=2, zorder=6)
        ax.annotate(f'{s:.1f}', (b, s), xytext=(0, 13), textcoords='offset points', ha='center', fontsize=T.TEXT, fontweight='bold', color=T.ink)
        ax.set_ylim(np.floor(min(every) - 1.6), np.ceil(max(every)))
        ax.set_xlim(min(x for q in d.values() for x, _ in q) - .1, max(x for q in d.values() for x, _ in q) + .02)
        T.limit(ax, lim, f'our limit {lim:g} MPa', at=0.02, ha='left', va='top')
        q = ticks(min(x for x, _ in d[w]), max(x for x, _ in d[w]))
        ax.set_xticks(q, [f'{x:g}' for x in q])
        ax.set_xlabel('width of the arms, mm', labelpad=7)
        ax.grid(axis='x', visible=False)
        return fig
    q, a = layer_data(c), limit('short', 1)
    bad = [n for _, n, v in q[1:] if v > a]

    def layers(T):
        rows = [(n, v, T.link if k == 'x' else T.gray, f'{v:.1f} MPa') for k, n, v in q]
        return T.bar_rows(layer_title, 'Highest pull that tries to split the layers. The worst of 100 N of grip, 50 N from the side and the springs alone.', rows, limit=a, limit_name=f'our limit {a:g} MPa')
    layer_title = 'Print the arms lying down, other ways are too weak' if len(bad) == len(q) - 1 and q[0][2] <= a else 'The print direction of the arms'
    return [Chart('link_arm_walls', f'{arm_title(c)}. As calculated: {s:.1f} MPa, our limit is {lim:g} MPa. ' + ', '.join(f'wall {k:g} mm at the same width: {dict(v)[b]:.1f} MPa' for k, v in d.items()) + '.', draw),
            Chart('link_arm_layers', f'{layer_title}. ' + ', '.join(f'{n}: {v:.1f} MPa' for _, n, v in q) + f'. Our limit is {a:g} MPa.', layers)]


def arm_meaning(c):
    d, w, b = arm_data(c)
    s, lim, top = dict(d[w])[b], limit('short'), max(d)
    t = dict(d[top])[b]
    out = f'Make the walls thicker and print the arms lying on their side: {top:g} mm instead of {w:g} mm takes the stress from {s:.1f} to {t:.1f} MPa'
    out += f', but that alone is not enough, because our limit is {lim:g} MPa.' if t > lim else f', inside our limit of {lim:g} MPa.'
    out += f' The plastic begins to bend for good at about {const_yield():g} MPa, so such an arm does not break at once.' if t < const_yield() else ''
    wide = max(x for x, _ in d[w])
    return out + f' Wider arms would help too, but at {wide:g} mm the inner and the outer arm touch when the hand is open.'


def const_yield():
    """stress along the layers where printed PET-CF bends for good, from dev/simulation/fea/materials.py"""
    return float(re.search(r"'petcf': dict\(.*?yield_=([\d.]+)", text('dev/simulation/fea/materials.py'), re.S)[1])


def arm_trust(c):
    _, w, b = arm_data(c)
    now = worst(near(c.get('link'), WALL=w, WIDTH=b), ('tip',))
    d = max(abs(worst(r, ('tip',)) / now - 1) for r in c.get('link', 1) if r['mesh'] in ('coarser', 'finer'))
    over = [worst(r, ('tip', 'side', 'spring'), 'across') for r in [near(c.get('link'), WALL=w, WIDTH=b)] + [r for r in c.get('link', 1) if r['mesh'] in ('coarser', 'finer')]]
    return (f'Good for comparing. With smaller and with bigger blocks in the model this stress changed by {100 * d:.1f} % at most. We count stress only from 2 mm beside a sharp corner on, the check of the final parts looks closer and finds more. '
            f'The pull across the layers is less exact: {min(over):.1f} to {max(over):.1f} MPa, and our limit is {limit("short", 1):g} MPa. '
            'How far the front bearing lets its pin tilt is an estimate, and it changes the result a lot.')


def arm_tables(c):
    d, w, b = arm_data(c)
    X = [x for x, _ in d[w]]
    q = {'x': near(c.get('link'), WALL=w, WIDTH=b)} | {r['layers']: r for r in c.get('link', 1) if r['mesh'] == 'same'}
    return [('Stress in the arms, MPa', ['Wall'] + [f'{x:g} mm wide' for x in X], [(f'{k:g} mm', *(f'{y:.1f}' for _, y in v)) for k, v in d.items()]),
            ('Print direction, highest pull across the layers in MPa', ['Direction', 'Inner arm', 'Outer arm'], [(LAYERS[k], *(f'{worst(r, ("tip", "side", "spring"), "across", (a,)):.1f}' for a in ('inner', 'outer'))) for k, r in q.items()])]


# ================================================================ shells of OLGA Link
def shell_rows(c):
    """[(name, stress, is it as designed)], and the same for the bearing seat"""
    W = c.get('link', 2)
    now = W[0]
    v, o = shell_open(c, 'one tip')
    out = [('Both fingers grip, wide open', now['tip_shell_along'], True), ('One finger alone, wide open', now['one_shell_along'], True)]
    if v > now['one_shell_along']:
        out.insert(2, (f'One finger alone, {f"{o:g} mm open" if o else "closed"}: worst', v, True))
    out += [(f'One finger, side walls {r["wall"]:g} mm, not {now["wall"]:g}' if r['wall'] != now['wall'] else f'One finger, front and rear {r["skin"]:g} mm, not {now["skin"]:g}', r['one_shell_along'], False) for r in W[1:]]
    seat = {r['rings']: r['tip_seat_0mm'] for r in c.get('link', 1)}
    return out, [('Steel rings, glued in, as we say', seat['glued'], True), ('Steel rings, not glued', seat['loose'], False), ('No rings, bearing in the plastic', seat['none'], False)]


def shell_title(c):
    a, lim = shell_rows(c)[0], limit('short')
    return 'One finger alone is too much for the shells' if a[0][1] <= lim < a[1][1] else 'Stress in the shells'


def shell_charts(c):
    A, S = shell_rows(c)
    lim = limit('short')
    bars = lambda T, title, sub, q: T.bar_rows(title, sub, [(n, v, T.link if me else T.gray, f'{v:.1f} MPa') for n, v, me in q], limit=lim, limit_name=f'our limit {lim:g} MPa')
    seat = 'Glue the steel rings in' if S[0][1] < S[1][1] < S[2][1] else 'The seat of the front ball bearing'
    alt = lambda q: ', '.join(f'{n}: {v:.1f} MPa' for n, v, _ in q)
    return [Chart('link_shells', f'{shell_title(c)}. {alt(A)}. Our limit is {lim:g} MPa.', lambda T: bars(T, shell_title(c), 'Highest stress in the shells, 100 N on a finger near its tip. Gray: thicker shells, hand wide open.', A)),
            Chart('link_shells_seat', f'{seat}. {alt(S)}. Our limit is {lim:g} MPa.', lambda T: bars(T, seat, 'Highest stress at the bearing seat in the front shell. 100 N on each finger near the fingertip, hand wide open.', S))]


def shell_open(c, load):
    return max((r['shell_along'], r['opening']) for r in c.get('link') if r['load'] == load)


def shell_meaning(c):
    A, S = shell_rows(c)
    lim = limit('short')
    v, o = shell_open(c, 'one tip')
    t = f'Glue the steel rings in, and let both fingers touch the part: then the shells stay at {shell_open(c, "tip")[0]:.1f} MPa.' + (f' With 100 N on one finger alone they see up to {v:.1f} MPa, our limit is {lim:g} MPa.' if v > lim else '')
    a = [r['one_shell_across'] for r in c.get('link', 2)[:1]] + [r['shell_across'] for r in c.get('link') if r['load'] == 'one tip']
    if max(a) > limit('short', 1):
        t += f' The pull that splits the layers is over its limit too: up to {max(a):.1f} MPa, {limit("short", 1):g} MPa allowed.'
    gain = [(n, 100 * (1 - q / A[1][1])) for n, q, me in A if not me]
    n, g = max(gain, key=lambda q: q[1])
    if v > lim:
        t += f' Keep one finger alone under {lim / v * 100 // 5 * 5:.0f} N.'
    return t + f' Thicker shells help little: the best try takes {g:.0f} % off.'


def shell_tables(c):
    O = sorted({r['opening'] for r in c.get('link')})
    names = {'middle': 'Both fingers, middle of the pad', 'tip': 'Both fingers, near the fingertip', 'one middle': 'One finger, middle of the pad', 'one tip': 'One finger, near the fingertip', 'held tip': 'Both fingers for hours, near the fingertip'}
    v = {(r['load'], r['opening']): r['shell_along'] for r in c.get('link')}
    A, S = shell_rows(c)
    x = {(r['load'], r['opening']): r['shell_across'] for r in c.get('link')}
    both = lambda v: [(n, *(f'{v[k, o]:.1f}' for o in O)) for k, n in names.items() if (k, O[0]) in v]
    return [(f'Highest stress along the layers over the opening, MPa ({limit("short"):g} allowed, {limit("held"):g} for hours)', ['Load'] + [f'{o:g} mm open' for o in O], both(v)),
            (f'Highest pull across the layers over the opening, MPa ({limit("short", 1):g} allowed, {limit("held", 1):g} for hours)', ['Load'] + [f'{o:g} mm open' for o in O], both(x)),
            ('The numbers of the two charts', ['What', 'Stress, MPa'], [(n, f'{q:.1f}') for n, q, _ in A + S])]


# ================================================================ OLGA Rail from the side
def finger(L_):
    return const(R + 'experiments.py', 'FINGER')[float(L_)]


def side_total(c, L_):
    """{depth: movement of the fingertip at 50 N from the side}: jaw and blocks (calculated with 100 N), body, finger. None when the plan belongs to other parts"""
    q = beside(c, 'rail_sizes')
    if not q:
        return {}
    P = par('rail')
    jaw = max(r[f'moves_side_{L_}'] for r in q.get('rail', 3) if all(r[k] == P[k][1] for k in ('PLATE', 'SPACING', 'BLOCK'))) / 2
    return {r['DEPTH']: jaw + r[f'side{L_}_moves'] + finger(L_)['side'] for r in sorted(q.get('rail', 2), key=lambda r: r['DEPTH']) if r['SPACING'] == P['SPACING'][1] and r['BLOCK'] == P['BLOCK'][1]}


WORDS = {'window corner r 3.5 instead of 2.5': 'Rounder corner of the side window', 'front and rear wall 3.0 instead of 2.4': 'Thicker front and rear wall', 'blocks with more preload, Z1 instead of Z0': 'Rail blocks with more preload', 'MGN12C instead of MGN9C': 'Bigger rail, hand also deeper'}


def side_rows(c):
    """[(what, movement, is it as designed)], the stiffest first"""
    d, P = side_total(c, 62), par('rail')
    if not d:
        return []
    now, body0 = d[P['DEPTH'][1]], near(c.get('rail', 3), DEPTH=P['DEPTH'][1])['side62_moves']
    J = {r['WHAT']: r for r in c.get('rail', 0)}
    B = {r['WHAT']: r for r in c.get('rail', 1)}
    close = {(r['PLATE'], r['BLOCK']): r for r in c.get('rail', 2)}
    jaw0 = close[P['PLATE'][1], P['BLOCK'][1]]['moves_side_62']
    add = {}
    for q, part in ((J, lambda r: (r['moves_side_62'] - jaw0) / 2), (B, lambda r: r['side62_moves'] - body0)):
        for w, r in q.items():
            if w != 'finer mesh':
                add[w] = add.get(w, 0) + part(r)
    thick = max(k[0] for k in close)
    out = [(WORDS.get(w, w), now + v, False) for w, v in add.items()] + [(f'Jaw plate {thick:g} mm, not {P["PLATE"][1]:g}', now + (close[thick, P['BLOCK'][1]]['moves_side_62'] - jaw0) / 2, False)]
    deep = next((k for k in d if k == P['DEPTH'][1] + 6), None)        # as deep as the hand with the bigger rail
    if deep:
        out.append((f'Only a deeper body, {deep:g} mm, not {P["DEPTH"][1]:g}', d[deep], False))
    return sorted(out + [('As designed', now, True)], key=lambda q: q[1])


def one_finger(L_):
    """N that the torque limit gives one finger alone, the way rail/experiments.py calculates it"""
    f = finger(62)
    return min(limit('short') / f['along'], limit('short', 1) / f['across']) * 100


def screw_rows(c):
    """[(plate, big rail, stress with the short finger, with the long one)] beside the screw of the rack, one finger alone"""
    k = one_finger(62) / 100
    return [(r['PLATE'], r['BLOCK'], r['grip100_62'] * k, r['grip100_80'] * k) for r in c.get('rail', 2)]


def jaw_allowed(c):
    q = beside(c, 'strength_rail')
    return next(r['allowed_MPa'] for r in q.get('rail')['rows'] if r['part'] == 'Jaw' and r['limits'] == 'short') if q else None


def side_charts(c):
    rows, P, out = side_rows(c), par('rail'), []
    if rows:
        top = [n for n, v, me in rows if not me and v < next(q for _, q, m in rows if m) * .9]
        title = 'Only a deeper body makes the hand much stiffer' if len(top) == 2 else 'What makes the hand stiffer from the side'
        out.append(Chart('rail_side_stiffness', f'{title}. ' + ', '.join(f'{n}: {v:.2f} mm' for n, v, _ in rows) + '.',
                         lambda T: T.bar_rows(title, 'Movement of a fingertip, 50 N from the side, hand open. Shorter is better. One thing changed in each row.', [(n, v, T.rail if me else T.gray, f'{v:.2f} mm') for n, v, me in rows])))
    A, B = side_total(c, 62), side_total(c, 80)
    if A and B:
        now = P['DEPTH'][1]
        deep = max(A)

        def depth(T):
            fig, ax = T.card('The first millimeters help most' if curved else 'A deeper body is stiffer', 'Movement of a fingertip in mm, 50 N from the side, hand open. Ring: as designed.', plot=230, left=46, right=112, bottom=62)
            for d, n in ((B, '80 mm finger'), (A, '62 mm finger')):
                T.line(ax, list(d), list(d.values()), T.rail, n)
                ax.scatter([now], [d[now]], s=190, facecolor='none', edgecolor=T.ink, linewidth=2, zorder=6)
                ax.annotate(f'{d[now]:.2f}', (now, d[now]), xytext=(0, 13), textcoords='offset points', ha='center', fontsize=T.TEXT, fontweight='bold', color=T.ink)
            ax.set_ylim(0, max(B.values()) * 1.12)
            ax.set_xlim(min(A) - .4, deep + .2)
            ax.set_xticks(list(A), [f'{x:g}' for x in A])
            ax.set_xlabel('depth of the body, mm', labelpad=7)
            ax.grid(axis='x', visible=False)
            return fig
        x = list(A)
        curved = A[x[0]] - A[x[1]] > 1.5 * (A[x[-2]] - A[x[-1]])
        out.append(Chart('rail_body_depth', f'A deeper body is stiffer. With the 62 mm finger the tip moves {A[now]:.2f} mm at {now:g} mm of depth and {A[deep]:.2f} mm at {deep:g} mm, with the 80 mm finger {B[now]:.2f} and {B[deep]:.2f} mm.', depth))
    a = jaw_allowed(c)
    if a:
        q = [(f'Plate {p:g} mm' + (', as designed' if me else ', bigger rail' if b != P['BLOCK'][1] else ''), s, me) for p, b, s, _ in screw_rows(c) for me in [p == P['PLATE'][1] and b == P['BLOCK'][1]]]
        me = next(s for _, s, m in q if m)
        t = 'One finger alone is too much for the jaw' if me > a else 'One finger alone stays inside the limit of the jaw'
        out.append(Chart('rail_jaw_plate', f'{t}. ' + ', '.join(f'{n}: {s:.0f} MPa' for n, s, _ in q) + f'. Our limit is {a:g} MPa.',
                         lambda T: T.bar_rows(t, f'Stress beside a screw of the rack, {one_finger(62):.0f} N on one finger of 62 mm: all that the torque limit allows.', [(n, s, T.rail if m else T.gray, f'{s:.0f} MPa') for n, s, m in q], limit=a, limit_name=f'our limit {a:g} MPa')))
    return out


def side_meaning(c):
    rows, P, a, t = side_rows(c), par('rail'), jaw_allowed(c), ''
    A, B = side_total(c, 62), side_total(c, 80)
    now = P['DEPTH'][1]
    if rows:
        best = next(k for k in A if k > now + 3)
        t = f'Take the short finger when you push from the side, and make the body deeper if you ever draw a new version: at {best:g} mm instead of {now:g} mm the fingertip moves {A[best]:.2f} instead of {A[now]:.2f} mm. The bigger rail helps mostly because the hand gets deeper with it. With the 80 mm finger the tip moves {B[now]:.2f} mm.'
    if a:
        q = {(p, b): (s, l_) for p, b, s, l_ in screw_rows(c)}[P['PLATE'][1], P['BLOCK'][1]]
        if max(q) > a:
            t += (f'\n\nThe weak point is the jaw beside the rack screw, when one finger alone takes all the force: {q[0]:.0f} MPa with the 62 mm finger (margin {down(a / q[0], 2)}) and {q[1]:.0f} MPa with the 80 mm finger (margin {down(a / q[1], 2)}). '
                  f'Our limit is reached at about {one_finger(62) * a / q[0] // 5 * 5:.0f} N and {one_finger(62) * a / q[1] // 5 * 5:.0f} N. A lower torque limit in the firmware solves it without a new part.')
    return t.strip()


def side_trust(c):
    P = par('rail')
    b = near(c.get('rail', 1), WHAT='finer mesh')['side62_moves'] / near(c.get('rail', 3), DEPTH=P['DEPTH'][1])['side62_moves'] - 1
    s, jaw = beside(c, 'strength_rail'), ''
    if s:
        v = max(r['stress_MPa'] for r in s.get('rail')['rows'] if r['case'] == 'one_finger_limit' and r['part'] == 'Jaw')
        jaw = f' For the jaw with one finger alone it finds {v:.0f} MPa, here it is {next(q for p_, b_, q, _ in screw_rows(c) if (p_, b_) == (P["PLATE"][1], P["BLOCK"][1])):.0f} MPa.'
    return (f'The movement is the better number: with smaller blocks in the model it changed by {abs(100 * b):.1f} %. Small holes and nut slots of the body are left out. The bigger rail was drawn only as far as this comparison needs it. '
            'The [strength page](docs/results/strength.md) counts the movement 5 mm below the fingertip, so its number is a little smaller.' + jaw)


def side_tables(c):
    rows, a, out = side_rows(c), jaw_allowed(c), []
    if rows:
        now = next(v for _, v, me in rows if me)
        A, B = side_total(c, 62), side_total(c, 80)
        out = [('Movement of every variant, 62 mm finger', ['What', 'Movement', 'Change'], [(n, f'{v:.2f} mm', '' if me else signed(v - now, 2, ' mm')) for n, v, me in rows]),
               ('Movement over the depth of the body', ['Depth', '62 mm finger', '80 mm finger'], [(f'{k:g} mm', f'{A[k]:.2f} mm', f'{B[k]:.2f} mm') for k in A])]
    if a:
        out.append((f'Jaw beside the rack screw, {one_finger(62):.0f} N on one finger, {a:g} MPa allowed', ['Plate', 'Rail', '62 mm finger', 'Margin', '80 mm finger', 'Margin'], [(f'{p:g} mm', f'MGN{b:g}C', f'{s:.0f} MPa', down(a / s, 2), f'{q:.0f} MPa', down(a / q, 2)) for p, b, s, q in screw_rows(c)]))
    return out


# ================================================================ closed stop of OLGA Rail
def stop_data(c):
    """hits of the firmware, and {N m: N} of a program that keeps pushing, with the rubber as designed and the speed of the slow zone"""
    S = [r for r in c.get('rail', 1) if r['stop'] == 'closed']
    rubber = sorted({r['rubber_mm'] for r in S})[1]                    # rows_fine() in experiments.py: 0.6 thinner, as designed, 1 and 2 thicker
    slow = max({r['rpm'] for r in S}, key=lambda n: sum(r['rpm'] == n for r in S))
    q = {r['Nm']: r['peak_N'] for r in S if r['rubber_mm'] == rubber and r['rpm'] == slow}
    full = max((r for r in S if r['rubber_mm'] == rubber), key=lambda r: r['rpm'])
    return [r['peak_N'] for r in c.get('rail')], dict(sorted(q.items())), rubber, slow, full


def stop_limit(c):
    """N that the wall behind the stop takes inside our limit: the push of the strength run times its margin"""
    s = beside(c, 'strength_rail')
    r = min((r for r in s.get('rail')['rows'] if r['case'] == 'stop_slow' and 'closed' in str(r['push'])), key=lambda r: r['margin'], default=None) if s else None
    return float(re.match(r'[\d.]+', r['push'])[0]) * r['margin'] if r else None


def stop_title(c):
    f, _, _, _, _ = stop_data(c)
    lim = stop_limit(c)
    return 'Our firmware lets go at the closed stop' if not lim else 'Our firmware stays far below the limit' if max(f) < .7 * lim else 'Our firmware stays below the limit' if max(f) < lim else 'Our firmware hits the closed stop too hard'


def stop_charts(c):
    f, q, rubber, slow, _ = stop_data(c)
    lim = stop_limit(c)
    show = {k: v for k, v in q.items() if k in (0, 1, 1.5, 1.8, max(q))}
    rows = [(f'Our firmware, worst of {len(f)} runs', max(f), True)] + [(f'Another program, {k:g} N m' if k else 'No torque, only the springs', v, False) for k, v in show.items()]

    def draw(T):
        return T.bar_rows(stop_title(c), f'Force of the hit, hand without fingers, {slow:g} rpm. Gray: a program that keeps pushing with this torque.', [(n, v, T.rail if me else T.gray, f'{v:.0f} N') for n, v, me in rows],
                          limit=lim, limit_name=f'the wall takes {lim:.0f} N' if lim else '')
    return [Chart('rail_closed_stop', f'{stop_title(c)}. ' + ', '.join(f'{n}: {v:.0f} N' for n, v, _ in rows) + (f'. The wall behind the stop takes about {lim:.0f} N inside our limit.' if lim else '.'), draw)]


def stop_meaning(c):
    f, q, rubber, slow, full = stop_data(c)
    lim, later = stop_limit(c), max(r['later_N'] for r in c.get('rail'))
    t = f'With our firmware the hit stays small in the simulation: {min(f):.0f} to {max(f):.0f} N, then the motor lets go and about {later:.0f} N stay.' if not lim or max(f) < lim else f'Do not close a hand without fingers: our firmware hits the stop with up to {max(f):.0f} N.'
    if lim:
        ok = [k for k, v in q.items() if v <= lim]
        if len(ok) < len(q):
            t += f' If you write your own program, use {max(ok):g} N m at most near the closed stop. With {max(q):g} N m the hit is {q[max(q)]:.0f} N, and the wall behind the stop takes only about {lim:.0f} N inside our limit.'
    return t + f' At full speed the hit would be {full["peak_N"]:.0f} N. With fingers the pads meet first, so this concerns only a hand without fingers.'


def stop_settings(c):
    r = c.get('rail')
    v = lambda k: listed([f'{x:g}' for x in sorted({q[k] for q in r})])
    return f'The real control program runs against a calculated drive. Speed {v("speed_mm_s")} mm/s, asked force {v("asked_N")} N, softness of the rubber {v("rubber_Nm_per_rad")} N m/rad and of the teeth {v("teeth_Nm_per_rad")} N m/rad, play of the gearbox {v("play_arcmin")} arcmin (60 arcmin are 1°)'


def stop_tables(c):
    f, q, rubber, slow, _ = stop_data(c)
    lim = stop_limit(c)
    S = [r for r in c.get('rail', 1) if r['stop'] == 'closed']
    return [('A program that keeps pushing, for every rubber', ['Rubber', 'Speed', 'Torque', 'Hit', 'Inside our limit?'], [(f'{r["rubber_mm"]:g} mm' + (', as designed' if r['rubber_mm'] == rubber else ''), f'{r["rpm"]:g} rpm', f'{r["Nm"]:g} N m', f'{r["peak_N"]:.0f} N',
                                                                                                                       ('yes' if r['peak_N'] <= lim else 'no') if lim and r['rubber_mm'] == rubber else 'not checked') for r in S]),
            (f'Our firmware, all {len(f)} runs', ['Rubber, N m/rad', 'Teeth, N m/rad', 'Play, arcmin', 'Speed, mm/s', 'Arrives with, mm/s', 'Asked, N', 'Hit, N', 'Stays, N'],
             [tuple(f'{r[k]:g}' for k in ('rubber_Nm_per_rad', 'teeth_Nm_per_rad', 'play_arcmin', 'speed_mm_s', 'arrives_mm_s', 'asked_N', 'peak_N', 'later_N')) for r in c.get('rail')])]


# ================================================================ the records
CAMPAIGNS = [
    sizes('link', question='Which size decides what on OLGA Link?', data={'link': [L + 'data/effects.csv', L + 'data/all_runs.csv']},
          settings='Only a few of all combinations, chosen so that the effect of one size is never mixed with another size or with a pair of sizes (a plan of the type 2^(7-3), resolution IV)', program=PL, command=[f'python {L}experiments.py {q}' for q in ('strength', 'drive', 'report')]),
    Campaign(key='link_spring_and_cam', question='Did we choose the best spring and cam for OLGA Link?', data={'link': [L + 'data/fine_drive.csv', L + 'data/spring_swap.csv']}, show_old=True, loaded='Spring rate and slope of the cam in fine steps, every run with its own new cam. Then other springs in the finished cam',
             settings=lambda c: f'Everything else as designed. The motor holds {const(L + "experiments.py", "HEAT_NM"):g} N m for hours. A cam can be made when the wall between its grooves has at least {const(L + "experiments.py", "WALL_MIN"):g} mm and the groove never bends tighter than {BEND:g} mm',
             runs=lambda c: f'{len(c.get("link"))} combinations, and {len(c.get("link", 1))} springs in the finished cam', program=PL, command=[f'python {L}experiments.py {q}' for q in ('fine_drive', 'play')], more=WHOLE['link'],
             answer=lambda c: f'{cam_title(c)[0].lower() + cam_title(c)[1:]}: {cam_map(c)[0][cam_map(c)[2]]["grip_long_N"]:.0f} N for hours', charts=cam_charts, meaning=cam_meaning, tables=cam_tables,
             trust='The walls of the cam come from its exact shape. How much the motor can hold for hours comes from a simple heat model, so take the newtons as a guide and the comparison as the result.'),
    Campaign(key='link_arm_walls', question='How thick must the arms of OLGA Link be?', data={'link': [L + 'data/fine_arms.csv', L + 'data/side_arms.csv']}, show_old=True, loaded='Wall and width of both arms, 100 N on each finger near the fingertip. Then the print direction',
             settings=lambda c: f'Hand {", ".join(str(o) for o in OPENINGS)} mm open, the worst one counts. Printed PET-CF: {limit("short"):g} MPa along the layers and {limit("short", 1):g} MPa across them', runs=lambda c: f'{len(c.get("link"))} pairs of arms, {len(c.get("link", 1))} more for print direction, block size and other plates',
             program=PL, command=[f'python {L}experiments.py {q}' for q in ('fine', 'side')], more=WHOLE['link'], answer=lambda c: f'{arm_title(c)[0].lower() + arm_title(c)[1:]}: {dict(arm_data(c)[0][max(arm_data(c)[0])])[arm_data(c)[2]]:.1f} MPa with the thickest wall, our limit is {limit("short"):g} MPa',
             charts=arm_charts, meaning=arm_meaning, trust=arm_trust, tables=arm_tables),
    Campaign(key='link_shells', question='What makes the shells of OLGA Link strong enough?', data={'link': [L + 'data/shell_openings.csv', L + 'data/shell_seat.csv', L + 'data/shell_walls.csv', L + 'data/shells.csv']}, show_old=True, loaded='100 N on both fingers or on one finger alone, at several openings. Then thicker walls, and the bearing seats with and without steel rings',
             settings=lambda c: f'Printed PET-CF: {limit("short"):g} MPa along the layers for a short time, {limit("held"):g} MPa for hours', runs=lambda c: f'{len(c.get("link"))} loads and openings, {len(c.get("link", 2))} thicknesses, {len(c.get("link", 1))} bearing seats',
             program=PL, command=[f'python {L}experiments.py {q}' for q in ('arms', 'side', 'body', 'shell')], more=WHOLE['link'], answer=lambda c: f'both fingers {shell_open(c, "tip")[0]:.1f} MPa, one finger alone {shell_open(c, "one tip")[0]:.1f} MPa, our limit is {limit("short"):g} MPa', charts=shell_charts, meaning=shell_meaning, tables=shell_tables,
             trust=lambda c: 'Good for comparing. We count stress only from 2 mm beside sharp corners on, only at the bearing seat right up to the edge.' + (' The forces come from the hand before the arms were changed.' if c.old() else '')),
    sizes('rail', question='Which size decides what on OLGA Rail?', data={'rail': [R + 'data/effects.csv', R + 'data/drive.csv', R + 'data/body.csv', R + 'data/jaw.csv']},
          settings='Only a few of all combinations, chosen so that the effect of one size is never mixed with another size or with a pair of sizes (a plan of the type 2^(7-3), resolution IV). The strength of jaw and body and the drive were calculated in separate models', program=PR, command=f'python {R}experiments.py jaw body drive report'),
    Campaign(key='rail_side_stiffness', question='What makes OLGA Rail stiffer and stronger?', data={'rail': [R + 'data/side_jaw.csv', R + 'data/side_body.csv', R + 'data/close_jaw.csv', R + 'data/close_body.csv']}, show_old=True, loaded='50 N on one fingertip from the side. Then one finger alone with all the force that the torque limit allows',
             settings='Hand 140 mm open for the body, closed for the jaw. One thing changed at a time', runs=lambda c: f'{len(side_rows(c))} variants, {len(side_total(c, 62))} depths of the body, {len(c.get("rail", 2))} jaws', program=PR, also=[('rail_sizes', R + 'data/body.csv'), ('rail_sizes', R + 'data/jaw.csv')], command=f'python {R}experiments.py jaw fine side close', more=WHOLE['rail'],
             answer=lambda c: ', '.join(f'{n[0].lower() + n[1:]}: {v:.2f} mm' for n, v, me in side_rows(c) if me or n.startswith('Only')) + ' at 50 N from the side', charts=side_charts, meaning=side_meaning, trust=side_trust, tables=side_tables),
    Campaign(key='rail_gear_and_springs', question='Did we choose the best gear and springs for OLGA Rail?', data={'rail': [R + 'data/fine_drive.csv']}, show_old=True, loaded='Teeth of the gear and coils of the thick spring in fine steps. The thin spring changes in the same proportion',
             settings='Everything else as designed. A spring lasts when its margin against wear and against setting is 1 or more', runs=lambda c: f'{len(c.get("rail"))} combinations', program=PR, command=f'python {R}experiments.py drive', more=WHOLE['rail'],
             answer=lambda c: f'{gear_title(c)[0].lower() + gear_title(c)[1:]}: {gear_map(c)[0][gear_map(c)[2]]["grip_hours_N"]:.0f} N for hours', charts=gear_charts, meaning=gear_meaning, tables=gear_tables,
             trust='Forces and wear come from spring formulas and from a simple heat model of the motor. The comparison is better than the exact newtons.'),
    Campaign(key='rail_closed_stop', question='How hard does OLGA Rail hit its closed stop?', data={'rail': [R + 'data/closed_stop.csv', R + 'data/stops.csv']}, show_old=True, loaded='A hand without fingers closes until the jaws hit the rubber', settings=stop_settings,
             runs=lambda c: f'{len(c.get("rail"))} runs of the control program, {len(c.get("rail", 1))} calculated hits', program=f'[closed_stop.cpp]({R}closed_stop.cpp), {PR}', command=f'python {R}experiments.py drive stop', more=WHOLE['rail'],
             answer=lambda c: f'{max(stop_data(c)[0]):.0f} N at most with our firmware' + (f', the wall takes about {stop_limit(c):.0f} N' if stop_limit(c) else ''), charts=stop_charts, meaning=stop_meaning, tables=stop_tables,
             trust='The control program is the real one, the rest is a model. How soft the rubber and the teeth are is a guess, so we tried a wide range. A real hand needs this test before anybody trusts it.'),
]
