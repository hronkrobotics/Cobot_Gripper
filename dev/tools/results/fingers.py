"""Hard and soft fingers: do they hold, how far do they bend, and how were the sizes chosen? OLGA Link and OLGA Rail use the same fingers, so the charts are in the neutral color."""
import math

import numpy as np

from .core import FINAL, OLDER, Campaign, Chart, down, listed, program, signed

TITLE = 'Fingers'
INTRO = """
OLGA Link and OLGA Rail use the same fingers. The hard finger is stiff, for exact work. The soft finger bends around the part. We searched the sizes of both in the computer and calculated the winners again with a finer model. OLGA Iris has its own round fingers, they are on the page about [strength](docs/results/strength.md).
"""
F = 'dev/simulation/finray/'
R = F + 'results/'
SEARCH = {'': ()}                                                      # a search does not get old when the finger changes: it led to the finger
FINGERS = [('the fingers in the CAD', 'mechanical/common/FINGERS.md')]
STUDY = [('the study', F + 'README.md')]
HOLD_GRIP = 80                                                         # N, a grip that lasts for hours. The stress grows in a straight line with the load


# ================================================================ hard finger
LOAD = {'grip 100 N': 'Grip 100 N', 'side 50 N': '50 N from the side', 'back 60 N': '60 N from behind', 'side 20 N': '20 N from the side'}
PART = {'62': '62 mm', '80': '80 mm', 'shell': 'shell'}


def mm(v, digits=2):
    """0.155 becomes 0.16, as in FINGERS.md"""
    return f'{round(v + 1e-9, digits):.{digits}f}'


def part(v):
    return v if isinstance(v, str) else f'{v:g}'


def hard(c):
    """[(part, load, row)] of the fingers of today, weakest first"""
    q = [(part(r['part']), r['load'], r) for r in c.get() if r['version'] == 'new']
    return sorted(q, key=lambda q: q[2]['margin'])


def allowed():
    """allowed stress of printed PET-CF (along, across the layers), for a short load and for hours, from the table of materials"""
    m = program('dev/simulation/fea/materials.py').MAT['petcf']
    return tuple((m['along'][k], m['across'][k]) for k in ('short', 'held'))


def margins(r, lim):
    return [lim[0] / r['along_MPa'], lim[0] / r['along_corner_MPa'], lim[1] / r['across_MPa'], lim[1] / r['across_corner_MPa']]


def held(c):
    """[(part, margin)] for the grip that lasts for hours"""
    return [(p, min(margins(r, allowed()[1])) * 100 / HOLD_GRIP) for p, l, r in hard(c) if l == 'grip 100 N']


def share(margin):
    """how much of its limit a part uses, in percent, rounded up as on the strength page"""
    return math.ceil(100 / margin - 1e-6)


def hard_rows(c):
    rows = [(f'{LOAD[l]}, {PART[p]}', margins(r, allowed()[0]), r['margin']) for p, l, r in hard(c)]
    rows += [(f'Grip {HOLD_GRIP} N for hours, {PART[p]}', [v * 100 / HOLD_GRIP for v in margins(r, allowed()[1])], m) for (p, m), r in zip(held(c), [r for _, l, r in hard(c) if l == 'grip 100 N'])]
    return sorted(rows, key=lambda q: q[2])


def hard_charts(c):
    rows = hard_rows(c)
    bad = [n for n, _, m in rows if m < 1]
    title = 'Hard finger: every load is inside our limit' if not bad else f'Hard finger: {len(bad)} of {len(rows)} loads over our limit'
    from .strength import share_rows
    draw = lambda T: share_rows(T, title, 'How much of its limit the weakest place of the plastic uses.', [(*n.rpartition(', ')[::2], share(m)) for n, _, m in rows], T.same, '100% = our limit')
    G = [(l, [(p, r) for p, k, r in sorted(hard(c)) if k == l]) for l in ('grip 100 N', 'side 50 N')]
    most = max(r['moves_at_load_mm'] for _, q in G for _, r in q)
    t2 = f'At 100 N the hard finger gives way {mm(most)} mm' if most == max(r['moves_at_load_mm'] for _, r in G[0][1]) else f'The hard finger gives way {mm(most)} mm'
    d2 = lambda T: T.bar_rows(t2, 'Movement at the point of the load, 5 mm below the tip.', [(LOAD[l] if i == 0 else '', r['moves_at_load_mm'], T.same if p == '62' else T.gray, f'{PART[p]} finger: {mm(r["moves_at_load_mm"])} mm') for l, q in G for i, (p, r) in enumerate(q)])
    return [Chart('fingers_hard', f'{title}. Used share of the limit: ' + '; '.join(f'{n}: {share(m)}%' for n, _, m in rows) + '.', draw),
            Chart('fingers_hard_bend', f'{t2}. ' + '; '.join(f'{LOAD[l]}, {PART[p]}: {mm(r["moves_at_load_mm"])} mm' for l, q in G for p, r in q) + '.', d2)]


def hard_meaning(c):
    rows, h, j = hard_rows(c), dict(held(c)), c.get('', 1)
    n, _, m = rows[0]
    grip = max(r['moves_at_load_mm'] for _, l, r in hard(c) if l == 'grip 100 N')
    t = f'With a grip of 100 N the hard fingers use {share(min(r["margin"] for _, l, r in hard(c) if l == "grip 100 N"))} % of our limit and give way {mm(grip)} mm at the point of the load.'
    t += f' For a grip that lasts for hours, take {HOLD_GRIP} N or less. Printed plastic gives way slowly, so the limit for hours is lower, and {HOLD_GRIP} N already use {share(min(h.values()))} % of it.'
    stop = ''
    if m < 1:
        t += f' The load "{n}" is over our limit.'
    for r in j:
        if r['gap_starts_below_preload_N'] > r['preload_N']:
            stop += f'\n\n**Do not use the {part(r["part"])} mm finger at 100 N: its foot lifts.** The screw pulls with {r["preload_N"]:.0f} N, and {r["gap_starts_below_preload_N"]:.0f} N are needed. By proportion the foot starts to lift at about {100 * r["preload_N"] // r["gap_starts_below_preload_N"]:.0f} N. Stay below that with this finger, also for hours.'
    return t + stop + f'\n\nTighten the screw with {j[0]["torque_Nm"]:g} N m, not more: the plastic under the washer is near its limit.'


def hard_tables(c):
    J = c.get('', 1)
    lines = (('Screw torque', 'torque_Nm', ' N m'), ('Pull of the tight screw', 'preload_N', ' N'), ('Needed so that the foot stays down at 100 N grip', 'gap_starts_below_preload_N', ' N'), ('Needed so that it does not turn at 50 N from the side', 'side_50N_needs_N', ' N'),
             ('Pressure under the washer', 'washer_MPa', ' MPa'), ('Pressure on the cross key at 100 N', 'key_100N_pressure_MPa', ' MPa'), ('Shear around the insert', 'insert_shear_MPa', ' MPa'))
    return [('All stresses', ['Part', 'Load', 'Moves', 'Along the layers', 'In the corner', 'Across the layers', 'In the corner', 'Margin'],
             [(PART[p], LOAD[l], f'{r["moves_at_load_mm"]:.3f} mm', *(f'{r[k]:.1f} MPa' for k in ('along_MPa', 'along_corner_MPa', 'across_MPa', 'across_corner_MPa')), down(r['margin'], 2)) for p, l, r in hard(c)]),
            ('The screw joint in the seat', ['', *(f'{part(r["part"])} mm finger' for r in J)], [(n, *(f'{r[k]:.3g}{u}' for r in J)) for n, k, u in lines])]


# ================================================================ sizes of the hard finger
TIP, DEEP, TOPS = 4.5, 16.0, (26.0, 34.0, 42.0)                        # the slice of the scan that the chart shows
PICK = dict(t_tip=4.5, t_mid=6.5, hg=42.0, depth=16.0)                 # the pick of the study, dev/simulation/finray/README.md


def blade(c, **k):
    return [r for r in c.get() if all(r[q] == v for q, v in k.items())]


def blade_charts(c):
    lim = allowed()[1][0]
    p = blade(c, **PICK)[0]
    thin = max((r for r in blade(c, t_tip=TIP, depth=DEEP, hg=PICK['hg']) if r['stress_MPa'] > lim), key=lambda r: r['t_mid'], default=None)
    title = f'For {p["load_N"] if "load_N" in p else 50:g} N for hours {p["t_mid"]:g} mm is enough' + (f', {thin["t_mid"]:g} mm is too thin' if thin else '')

    def draw(T):
        fig, ax = T.card(title, 'Highest stress in MPa at 50 N, by thickness of the finger where the wide foot begins.', plot=260, left=48, right=24, bottom=62, top=20)
        for h in TOPS:
            q = blade(c, t_tip=TIP, depth=DEEP, hg=h)
            x, y = [r['t_mid'] for r in q], [r['stress_MPa'] for r in q]
            T.line(ax, x, y, T.same if h == PICK['hg'] else T.gray)
        T.limit(ax, lim, f'limit for hours {lim:g} MPa')
        q = blade(c, t_tip=TIP, depth=DEEP, hg=TOPS[0])[0]
        top = max(r['stress_MPa'] for h in TOPS for r in blade(c, t_tip=TIP, depth=DEEP, hg=h))
        T.dots(ax, [p['t_mid']], [p['stress_MPa']], T.same, size=11, z=6)
        ax.annotate(f'our pick, {p["stress_MPa"]:.1f} MPa', (p['t_mid'], p['stress_MPa']), xytext=(10, 8), textcoords='offset points', color=T.ink, fontsize=T.SMALL, bbox=dict(fc=T.surface, ec='none', pad=1), zorder=7)
        ax.annotate(f'gray: foot begins\n{TOPS[0]:g} or {TOPS[1]:g} mm high', (q['t_mid'], q['stress_MPa']), xytext=(14, -2), textcoords='offset points', va='top', color=T.ink, fontsize=T.SMALL)
        ax.set_xlim(4.8, 13)
        ax.set_ylim(0, top * 1.05)
        ax.set_xlabel('thickness, mm', fontsize=T.SMALL, labelpad=6)
        return fig
    return [Chart('fingers_hard_sizes', f'{title}. The pick has {p["stress_MPa"]:.1f} MPa at 50 N, the limit for hours is {lim:g} MPa. A foot that begins lower gives more stress.', draw)]


def blade_meaning(c):
    p = blade(c, **PICK)[0]
    more = blade(c, **(PICK | {'t_mid': 8.0}))[0]
    tips = blade(c, t_mid=PICK['t_mid'], hg=PICK['hg'], depth=PICK['depth'])
    return (f'What counts is the thickness where the wide foot begins, not the thickness at the tip: tips of {min(r["t_tip"] for r in tips):g} to {max(r["t_tip"] for r in tips):g} mm change the stress by {max(r["stress_MPa"] for r in tips) - min(r["stress_MPa"] for r in tips):.1f} MPa. '
            f'The study took {p["t_tip"]:g} mm at the tip and {p["t_mid"]:g} mm there. {more["t_mid"]:g} mm would save {p["tip_mm"] - more["tip_mm"]:.2f} mm of bending and make the finger wider in a full bin. The finger in the CAD came out of this study, but it has other sizes, so read its margin in the first record.'
            f'\n\nThis chart is about 50 N. At {HOLD_GRIP} N for hours the same thickness would see {p["stress_MPa"] * HOLD_GRIP / 50:.1f} MPa, and the limit is {allowed()[1][0]:g} MPa.')


# ================================================================ soft finger of today
NOW, FIRST = 'C62 fins, key hole', 'A62 as drawn, key hole'            # today and the version before (mechanical/common/fingers_v1.py), names in compare_final.csv


def files_of(rows):
    """names of (today, the version before) in compare_final_whole.csv. The part files got new names after the first run"""
    return ('fingers_v2', 'fingers') if any(r['part'] == 'fingers_v2' for r in rows) else ('fingers', 'fingers_v1')


FORCES = (10, 20, 40)
DEEPEST = 22                                                           # mm, the rule of dev/simulation/finray/README.md for the middle of a part


def named(rows, n):
    return next(r for r in rows if r['name'] == n)


def bars(c):
    """({diameter: row} of the finger of today, the same for the version before it), center of the bar 2 mm below the tip plus its radius"""
    q = [r for r in c.get() if r['below_tip_mm'] == r['bar_mm'] / 2 + 2]
    return tuple({r['bar_mm']: r for r in q if r['part'] == n} for n in files_of(c.get()))


def soft_charts(c):
    n, f = named(c.get('', 1), NOW), named(c.get('', 1), FIRST)
    x = [0, *FORCES]
    y = lambda r, k: [0, *(r[f'{k}_d{v}'] for v in FORCES)]
    lo, hi = sorted((n['tip_d20'], n['mid_d20']))
    t1 = f'The soft finger bends {lo:.1f} to {hi:.1f} mm at 20 N'
    top = max(y(f, 'mid') + y(n, 'mid')) * 1.08

    def bend(T):
        fig, ax = T.card(t1, 'Bending in mm, by grip force in N. Color: finger of today. Gray: the version before.', plot=250, left=40, right=112, bottom=62, top=10)
        for r, col, ls in ((f, T.gray, '-'), (n, T.same, '-')):
            T.line(ax, x, y(r, 'mid'), col, 'in the middle')
            T.line(ax, x, y(r, 'tip'), col, 'near the tip', shift=(8, 7 if r is n else -7), dashes=(5, 2))
        ax.set_xlim(0, 40)
        ax.set_ylim(0, top)
        ax.set_xticks(x)
        ax.set_xlabel('grip force, N', fontsize=T.SMALL, labelpad=6)
        return fig

    now, first = bars(c)
    fits = [d for d, r in now.items() if not r['on_foot']]
    t2 = f'Near the tip: good for bars up to {max(d for d in fits if now[d]["slide"] >= 10):g} mm'
    rows = lambda T: [q for d, r in sorted(now.items()) for q in [(f'Bar {d:g} mm', r['slide'], T.same, f'{r["slide"]:.1f} N' if not r['on_foot'] else 'rests on the foot, 0 N')] + ([('', first[d]['slide'], T.gray, f'version before {first[d]["slide"]:.1f} N')] if d in first else [])]
    hold = lambda T: T.bar_rows(t2, 'Pull that makes a round bar start to slide out. Grip 20 N, the hand does not move.', rows(T))
    return [Chart('fingers_soft_bend', f'{t1}. At 40 N it is {n["tip_d40"]:.1f} mm near the tip and {n["mid_d40"]:.1f} mm in the middle. The version before: {f["tip_d40"]:.1f} and {f["mid_d40"]:.1f} mm.', bend),
            Chart('fingers_soft_hold', f'{t2}. Pull at the start of sliding: ' + '; '.join(f'bar {d:g} mm: {r["slide"]:.1f} N' for d, r in sorted(now.items())) + '.', hold)]


def soft_meaning(c):
    now, _ = bars(c)
    n = named(c.get('', 1), NOW)
    good = [d for d, r in now.items() if r['slide'] >= 10]
    foot = [d for d, r in now.items() if r['on_foot']]
    kept = [r['kept'] for r in now.values()]
    deep = [r for r in c.get() if r['part'] == files_of(c.get())[0] and r['on_foot'] and r['bar_mm'] in good]
    t = f'Use the soft finger for round parts up to about {max(good):g} mm, and hold them near the tip, with their middle no more than about {DEEPEST} mm below it: there, with 20 N of grip they start to slide at {min(now[d]["slide"] for d in good):.0f} to {max(now[d]["slide"] for d in good):.0f} N of pull.'
    if foot:
        t += f' Bars of {min(foot):g} mm and more rest on the hard foot and come loose at once. Take the hard finger for them.'
    t += ' Lower on the finger the hold gets weak, see [the next record](#how-deep-may-a-part-sit-in-the-soft-finger).'
    if deep:
        t += f' A bar of {deep[0]["bar_mm"]:g} mm that sits {deep[0]["below_tip_mm"]:g} mm below the tip rests on the foot too and comes loose at once.'
    old = named(c.get('', 1), FIRST)
    if n['b40_wrap20'] < old['b40_wrap20']:
        t += f' It wraps less than the version before: {n["b40_wrap20"]:.0f} instead of {old["b40_wrap20"]:.0f} degrees on a bar of 40 mm.'
    return t + f' When the gripper keeps pushing, it holds up to {min(kept):.0f} to {max(kept):.0f} N, but thick bars first move {max(r["mm_to_10N"] for r in now.values()):.0f} mm. At 40 N the plastic is stretched by {max(n["tip_strain40"], n["mid_strain40"], n["b40_strain40"]) * 100:.0f} %, so stay below 40 N.'


def soft_table(c):
    now, first = bars(c)
    row = lambda who, r: (who, f'{r["bar_mm"]:g} mm', f'{r["below_tip_mm"]:g} mm', f'{r["travel20"]:.1f} mm', 'yes' if r['on_foot'] else 'no', f'{r["slide"]:.1f} N', f'{r["below50"]:.0f} N', f'{r["kept"]:.1f} N', f'{r["mm_to_10N"]:g} mm')
    q = [row('today', r) for r in c.get() if r['part'] == files_of(c.get())[0]] + [row('version before', r) for r in c.get() if r['part'] == files_of(c.get())[1]]
    return [('All numbers for the bars', ['Finger', 'Bar', 'Center below the tip', 'Bends at 20 N', 'Rests on the foot', 'Starts to slide at', 'Largest pull, hand still, up to 50 N on the finger', 'Largest pull, grip kept at 20 N', 'Slides until it holds 10 N'], q),
            ('Bending', ['Finger', 'Place', *(f'{v} N' for v in FORCES)], [(w, p, *(f'{named(c.get("", 1), k)[f"{a}_d{v}"]:.2f} mm' for v in FORCES)) for w, k in (('today', NOW), ('version before', FIRST)) for a, p in (('tip', 'near the tip'), ('mid', 'in the middle'))])]


# ================================================================ how deep a bar may sit
def depths(c):
    """[(diameter, middle of the bar below the tip, pull at the start of sliding)] of the finger of today"""
    return sorted((r['bar_mm'], r['below_tip_mm'], r['slide']) for r in c.get() if r['name'] == NOW)


def depth_charts(c):
    q = depths(c)
    D = sorted({d for d, _, _ in q})
    top, low = min(s for _, z, s in q if z <= DEEPEST), max(s for _, z, s in q if z >= 38)
    title = f'Hold it near the tip: lower down the hold falls to {min(s for _, _, s in q):.0f} N'

    def draw(T):
        fig, ax = T.card(title, f'Pull in N that makes a round bar start to slide. Each line is one bar, {D[0]:g} to {D[-1]:g} mm. Grip 20 N.', plot=240, left=44, right=22, bottom=62, top=26)
        ends = max(z for _, z, _ in q)
        for d in D:
            x, y = zip(*((z, s) for b, z, s in q if b == d))
            ax.plot(x, y, color=T.same, lw=1.4, alpha=.6, zorder=3)
            T.dots(ax, x, y, T.same, size=6)
        T.limit(ax, DEEPEST, f'not deeper than {DEEPEST} mm', axis='x', at=.97, ha='left', va='top')
        ax.set_xlim(0, ends + 2)
        ax.set_ylim(0, 16)
        ax.set_yticks([0, 5, 10, 15])
        ax.set_xticks([0, 10, 20, 30, 40])
        ax.set_xlabel('middle of the bar below the tip, mm', fontsize=T.SMALL, labelpad=6)
        return fig
    return [Chart('fingers_soft_depth', f'{title}. Down to {DEEPEST} mm below the tip every bar holds at least {top:.0f} N, from 38 mm on {low:.0f} N at most.', draw)]


def depth_meaning(c):
    q = depths(c)
    D = sorted({d for d, _, _ in q})
    return (f'Pick a round part so that its middle is no more than about {DEEPEST} mm below the fingertip. There bars of {D[0]:g} to {D[-1]:g} mm start to slide at {min(s for _, z, s in q if z <= DEEPEST):.0f} to {max(s for _, z, s in q if z <= DEEPEST):.0f} N of pull. '
            f'From 38 mm on it is only {min(s for _, z, s in q if z >= 38):.0f} to {max(s for _, z, s in q if z >= 38):.0f} N, because the finger pushes the part toward its middle. The thickness of the bar matters much less than the place.')


def depth_table(c):
    q = depths(c)
    return [('All numbers of the chart', ['Bar', 'Middle below the tip', 'Starts to slide at'], [(f'{d:g} mm', f'{z:g} mm', f'{s:.1f} N') for d, z, s in q])]


# ================================================================ other plastic, other friction
CASE = {'E 75, friction 0.3': 'As planned', 'E 50': 'Softer plastic', 'E 110': 'Harder plastic', 'softer with strain': 'Gets softer when stretched', 'TPU 95A': 'TPU 95A, cheaper', 'friction 0.2': 'Slippery, friction 0.2', 'friction 0.4': 'Better grip, friction 0.4', 'width factor 1.15': 'Stiffer because it is wide'}
BASE = 'E 75, friction 0.3'


def strain(r):
    return max(r['tip_strain40'], r['mid_strain40'], r['b40_strain40']) * 100


def fold(r):
    """(force in N, does a wall fold there?) for a load near the tip or in the middle. Without a fold the force is only the end of the test"""
    snaps = [r[f'{p}_limit'] for p in ('tip', 'mid') if str(r[f'{p}_snap']) == 'True']
    return (min(snaps), True) if snaps else (min(r['tip_limit'], r['mid_limit']), False)


def bars_whole():
    """start of sliding of the 20 mm bar in the model of the whole finger"""
    return bars(GRIP)[0][20]['slide']


def robust_ready(c, h):
    """the candidate has the sizes of the finger of today only as long as the record of that finger is valid"""
    s = GRIP.find_state('', False)
    return '' if s.word == FINAL else (OLDER, 'The soft finger changed after the run.')


def robust_charts(c):
    q = c.get()
    b = named(q, BASE)
    lo, hi = min(q, key=lambda r: r['b20_slide']), max(q, key=lambda r: r['tip_d20'])
    col = lambda T, r: T.same if r is b else T.gray
    t1 = f'Friction matters most: {lo["b20_slide"]:.0f} N when slippery, not {b["b20_slide"]:.0f} N' if lo['name'] == 'friction 0.2' else f'The hold falls to {lo["b20_slide"]:.0f} N at worst'
    t2 = f'{CASE.get(hi["name"], hi["name"])}: it bends {hi["tip_d20"]:.1f} mm, not {b["tip_d20"]:.1f} mm'
    form = lambda k, u: lambda T: [(CASE.get(r['name'], r['name']), r[k], col(T, r), f'{r[k]:.1f} {u}') for r in q]
    a, d = form('b20_slide', 'N'), form('tip_d20', 'mm')
    return [Chart('fingers_soft_other_hold', f'{t1}. ' + '; '.join(f'{CASE.get(r["name"], r["name"])}: {r["b20_slide"]:.1f} N' for r in q) + '.', lambda T: T.bar_rows(t1, 'Pull that makes a bar of 20 mm start to slide. Grip 20 N.', a(T))),
            Chart('fingers_soft_other_bend', f'{t2}. ' + '; '.join(f'{CASE.get(r["name"], r["name"])}: {r["tip_d20"]:.1f} mm' for r in q) + '.', lambda T: T.bar_rows(t2, 'Bending near the tip at 20 N of grip.', d(T)))]


def robust_meaning(c):
    q = c.get()
    b, w, f = named(q, BASE), max(q, key=strain), min(q, key=lambda r: (not fold(r)[1], fold(r)[0]))
    return (f'Clean, dry pads are worth more than the exact plastic: only friction changes the hold much. Softer plastic bends more and is stretched more, up to {strain(w):.0f} % at 40 N ({CASE.get(w["name"], w["name"])}) instead of {strain(b):.0f} %, so expect a shorter life. '
            + (f'A wall folds first at {fold(f)[0]:.0f} N ({CASE.get(f["name"], f["name"])}), when the load sits near the tip or in the middle.' if fold(f)[1] else 'No wall folds in the tested range.')
            + f' These numbers come from the simpler model, so the finger as planned holds {b["b20_slide"]:.1f} N here. The model of the whole finger gives {bars_whole():.1f} N.')


# ================================================================ search 1: which size does what
SIZE = dict(tf='Front wall thicker', tb='Back wall thicker', tr='Fins thicker', n='More fins', ang='Fins steeper', wb='Wider at the foot', wt='Wider at the tip', L='Longer finger', hs='Higher shell', scoop='More hollow')


def scan(c):
    """[(worst pull of three bars in N, stretch at 40 N in percent)] of the shapes that carry 40 N"""
    out = []
    for r in c.get():
        v = [r[k] for k in ('b20_pull', 'b40_pull', 'b80_pull', 'tip_strain40', 'mid_strain40', 'b40_strain40')]
        if r['id'] >= 0 and all(isinstance(x, float) and x == x for x in v):
            out.append((min(v[:3]), 100 * max(v[3:])))
    return out


def shapes(c):
    q = [r for r in c.get() if r['id'] >= 0]
    return len(q), sum(r['bad'] in ('', None) for r in q)


def search_charts(c):
    p = scan(c)
    z = max(c.get('', 2), key=lambda r: r['score'] if isinstance(r['score'], float) else -1)
    zx, zy = z['hold'], 100 * z['strain40']
    t1 = f'Largest pull: {zx:.0f} N for the best shape, most first shapes reach less than {np.percentile([x for x, _ in p], 75):.0f} N'

    def cloud(T):
        fig, ax = T.card(t1, f'Longer soft fingers. Gray: {len(p)} shapes of the first search that carry 40 N. Good is right and low.', plot=280, left=52, right=24, bottom=62, top=30)
        ax.scatter([x for x, _ in p], [y for _, y in p], s=20, color=T.gray, alpha=.55, linewidths=0, zorder=3)
        T.dots(ax, [zx], [zy], T.same, size=12, z=6)
        ax.annotate('best of the\nsecond search', (zx, zy), xytext=(0, -14), textcoords='offset points', ha='right', va='top', fontsize=T.SMALL, color=T.ink)
        ax.annotate('stretch of the plastic at 40 N', (0, 1), xycoords='axes fraction', xytext=(-34, 12), textcoords='offset points', fontsize=T.SMALL, color=T.soft)
        ax.set_xlim(0, 20)
        ax.set_ylim(0, 30)
        ax.set_yticks([0, 10, 20, 30])
        ax.set_yticklabels(['0', '10%', '20%', '30%'])
        ax.set_xticks([0, 5, 10, 15, 20])
        ax.set_xlabel('largest pull of the worst of three bars, N', fontsize=T.SMALL, labelpad=6)
        return fig
    e = sorted(c.get('', 1), key=lambda r: -abs(r['hold']))
    t2 = f'{SIZE[e[0]["factor"]]}: this helps the hold most' if e[0]['hold'] > 0 else f'{SIZE[e[0]["factor"]]}: this hurts the hold most'
    eff = lambda T: T.bar_rows(t2, 'Effect of each size on the hold. +1: always more, 0: none, \u22121: always less.', [(SIZE[r['factor']], r['hold'], T.same if r['hold'] > 0 else T.gray, signed(r['hold'])) for r in e], xmin=-.5, xmax=.5)
    return [Chart('fingers_soft_search', f'{t1}. The best shape is stretched by {zy:.0f} percent at 40 N.', cloud), Chart('fingers_soft_sizes', f'{t2}. ' + '; '.join(f'{SIZE[r["factor"]]}: {signed(r["hold"])}' for r in e) + '.', eff)]


def search_meaning(c):
    E = {r['factor']: r for r in c.get('', 1)}
    n, ok = shapes(c)
    big = sorted(E.values(), key=lambda r: -abs(r['hold']))[:3]
    return (f'No single size makes a good soft finger. The hold depends most on: {listed([SIZE[r["factor"]].lower() + (" (better)" if r["hold"] > 0 else " (worse)") for r in big])}. A longer finger is also much softer from the side ({signed(E["L"]["side"])} on the same scale). '
            f'{n - ok} of the {n:,} first shapes cannot be built, and only {len(scan(c))} carry 40 N in all tests. The winner here is {max(c.get("", 2), key=lambda r: r["score"] if isinstance(r["score"], float) else -1)["L"]:g} mm long. It is not the finger of today: we wanted the same height as the hard finger, so a third search followed, see the next record. The {max(c.get("", 2), key=lambda r: r["score"] if isinstance(r["score"], float) else -1)["hold"]:.0f} N are the largest pull while the hand stands still and the grip force climbs. The other records count the pull when a bar starts to slide, and that is less. Do not compare the two.')


# ================================================================ search 2: the finger of 62 mm
CHOSEN = dict(tf=2.52, tb=2.52, tr=1.26, n=3.0, ang=20.0, hs=34.0, hook=6.0, zk=32.0, zc=21.0, wt=8.0, z1=38.0)      # sizes of the soft finger of today, mechanical/common/fingers.py


def short_ones(c):
    q = [r for r in c.get() if all(isinstance(r[k], float) for k in ('strain', 'near_tip', 'score'))]
    return q, next(r for r in q if all(abs(r[k] - v) < 1e-6 for k, v in CHOSEN.items()))


def short_charts(c):
    q, b = short_ones(c)
    rank = 1 + sum(r['score'] > b['score'] for r in q)
    t = f'The chosen shape has the best mark of {len(q)}' if rank == 1 else f'The chosen shape is number {rank} of {len(q)}'

    def draw(T):
        fig, ax = T.card(t, 'Soft fingers of 62 mm. Good is right and low. The mark counts bending, stiffness and folding too.', plot=280, left=52, right=24, bottom=62, top=30)
        ax.scatter([r['near_tip'] for r in q], [100 * r['strain'] for r in q], s=20, color=T.gray, alpha=.55, linewidths=0, zorder=3)
        T.dots(ax, [b['near_tip']], [100 * b['strain']], T.same, size=12, z=6)
        ax.annotate('chosen', (b['near_tip'], 100 * b['strain']), xytext=(0, -12), textcoords='offset points', ha='center', va='top', fontsize=T.SMALL, color=T.ink, bbox=dict(fc=T.surface, ec='none', pad=1, alpha=.85), zorder=7)
        ax.annotate('stretch of the plastic at 40 N', (0, 1), xycoords='axes fraction', xytext=(-34, 12), textcoords='offset points', fontsize=T.SMALL, color=T.soft)
        ax.set_xlim(0, 16)
        ax.set_ylim(0, 30)
        ax.set_yticks([0, 10, 20, 30])
        ax.set_yticklabels(['0', '10%', '20%', '30%'])
        ax.set_xticks([0, 5, 10, 15])
        ax.set_xlabel('pull until bars near the tip start to slide, N', fontsize=T.SMALL, labelpad=6)
        return fig
    return [Chart('fingers_soft_62', f'{t}. It holds {b["near_tip"]:.1f} N near the tip and is stretched by {100 * b["strain"]:.0f} percent at 40 N.', draw)]


def short_meaning(c):
    q, b = short_ones(c)
    more, less = sum(r['near_tip'] > b['near_tip'] for r in q), sum(r['strain'] < b['strain'] for r in q)
    second = sorted((r['score'] for r in q), reverse=True)[1]
    return (f'The soft finger of today is a compromise: {more} shapes hold more near the tip and {less} are stretched less, but none is better in everything together. The second best has nearly the same mark ({second:.2f} against {b["score"]:.2f}), so small changes of the sizes do no harm.')


def short_table(c):
    q, _ = short_ones(c)
    return [('The ten best shapes', ['Mark', 'Front wall', 'Back wall', 'Fins', 'Fin thickness', 'Shell height', 'Hold near the tip', 'Hold, all places', 'Bends at 20 N', 'Stretch at 40 N', 'Side stiffness'],
             [(f'{r["score"]:.2f}', f'{r["tf"]:g} mm', f'{r["tb"]:g} mm', f'{r["n"]:g}', f'{r["tr"]:g} mm', f'{r["hs"]:g} mm', f'{r["near_tip"]:.1f} N', f'{r["all_depths"]:.1f} N', f'{r["tip_d20"]:.1f} mm', f'{100 * r["strain"]:.0f} %', f'{r["side"]:.1f} N per mm') for r in sorted(q, key=lambda r: -r['score'])[:10]])]


# ================================================================ is the program right?
CHECKS = dict(closed='Known formulas', mesh='Finer model', solid='Bending, solid blocks', pull='Pull-out, solid blocks', slide='Sliding, solid blocks', width='Width of the finger', paper='Published paper')


def checks(c):
    """{group: [rows with a limit]}"""
    return {k: [r for r in c.get('', i) if isinstance(r['limit'], float) and r['limit'] > 0] for i, k in enumerate(CHECKS)}


def used(r):
    return 100 * abs(r['error']) / r['limit']


def failed(c):
    return [(k, r) for k, q in checks(c).items() for r in q if r['result'] == 'FAIL']


def model_charts(c):
    G, bad = checks(c), failed(c)
    n = sum(len(q) for q in G.values())
    title = f'All {n} checks passed' if not bad else f'{len(bad)} of {n} checks failed'
    rows = [(CHECKS[k], [used(r) for r in q], f'{len(q)} checks {max(used(r) for r in q):.0f}%') for k, q in sorted(G.items(), key=lambda q: -max(used(r) for r in q[1]))]
    top = 200
    draw = lambda T: T.dot_rows(title, 'Difference in percent of what we allow. Big dot: worst check of the group. Over 200% it sits at the edge.', rows, T.same, limit=100, limit_name='100% = allowed', zone='too much', xmax=top, ticks=[0, 50, 100, 150, 200], worst=max, unit='%')
    return [Chart('fingers_model_check', f'{title}. ' + '; '.join(f'{a}: {w}' for a, _, w in rows) + '.', draw)]


def words(r):
    d = 100 * abs(r['error']) if r['error_kind'] == 'relative' else abs(r['error'])
    u = ' %' if r['error_kind'] == 'relative' else f' {r["unit"]}'
    return f'{r["check"].replace("current finger", "first design").replace("centre", "center").replace("3D stiffness / plane stress stiffness", "stiffness with its real width against the flat model")}: {d:.2g}{u} off, {100 * r["limit"] if u == " %" else r["limit"]:g}{u} allowed'.replace(' deg', '°')


def model_meaning(c):
    bad = failed(c)
    n = sum(len(q) for q in checks(c).values())
    if not bad:
        return f'The finger program agrees with all {n} known answers.'
    today = [r for _, r in bad if r['check'].startswith('chosen')]
    t = [f'The finger program is good for comparing shapes, but not exact: {n - len(bad)} of {n} checks passed.' + (f' {len(today)} of the failed checks {"is" if len(today) == 1 else "are"} about the soft finger that the first study chose.' if today else ''), '', 'These checks failed:', '']
    return '\n'.join(t + [f'- {CHECKS[k]}, {words(r)}.' for k, r in bad])


def model_table(c):
    val = lambda v: f'{v:.4g}' if isinstance(v, float) else v
    return [('All checks with a limit', ['Group', 'Check', 'Our program', 'Known answer', 'Unit', 'Uses of the limit', 'Result'], [(CHECKS[k], r['check'].replace('current finger', 'first design'), val(r['model']), val(r['reference']), r['unit'], f'{used(r):.0f} %', '**FAILED**' if r['result'] == 'FAIL' else 'passed') for k, q in checks(c).items() for r in q])]


# ================================================================ the records
MATERIAL = 'Printed PET-CF: {0[0]:g} MPa along the layers and {0[1]:g} across them for a short time, {1[0]:g} and {1[1]:g} for hours'
GRIP = Campaign(key='soft_finger_grip', question='How well does the soft finger hold a part?', data={'': [R + 'compare_final_whole.csv', R + 'compare_final.csv', R + 'compare_final_foot.csv', R + 'compare_final_solid.csv']}, parts={'': ('fingers',)}, loaded='Round bars of 20 to 80 mm near the tip, pulled out toward the tip. And a push near the tip and in the middle',
                settings='Grip 20 N on each finger, friction 0.3. Plastic PEBA 90A', program=f'[compare_final.py]({F}compare_final.py)', command=[f'python {F}compare_final.py {q}' for q in ('run', 'whole', 'foot', 'solid')],
                answer=lambda c: f'near the tip, bars up to {max(d for d, r in bars(c)[0].items() if r["slide"] >= 10):g} mm hold at least 10 N of pull. Lower on the finger much less', charts=soft_charts, meaning=soft_meaning, tables=soft_table,
                trust=lambda c: f'The bending is quite sure. The hold is less sure: for the start of sliding a second program with solid blocks differs by up to {max(abs(r["slide_solid"] - r["slide_beam"]) for r in c.get("", 3)):.1f} N, and friction and plastic come from tables. Real parts are not round bars. Nobody has tried how often the finger can bend before it breaks.', more=FINGERS)

CAMPAIGNS = [
    Campaign(key='hard_finger', question='Does the hard finger hold?', data={'': [R + 'hard_final.csv', R + 'hard_final_joint.csv']}, parts={'': ('fingers',)}, loaded='Grip and side loads on the finger of 62 mm and of 80 mm, 5 mm below the tip. The hard shell behind the soft finger. The screw joint in the seat',
             settings=lambda c: MATERIAL.format(*allowed()), runs=lambda c: f'{len(hard(c))} loads. The grip of {HOLD_GRIP} N for hours comes from the run with 100 N, made smaller in proportion', program=f'[hard_final.py]({F}hard_final.py)', command=[f'python {F}hard_final.py {q}' for q in ('62', '80', 'shell', 'joint')],
             answer=lambda c: f'smallest margin {down(min(m for _, _, m in hard_rows(c)))}, bends {mm(max(r["moves_at_load_mm"] for _, l, r in hard(c) if l == "grip 100 N"))} mm at 100 N. The foot of the 80 mm finger lifts at 100 N' if any(r["gap_starts_below_preload_N"] > r["preload_N"] for r in c.get("", 1)) else f'smallest margin {down(min(m for _, _, m in hard_rows(c)))}', charts=hard_charts, meaning=hard_meaning, tables=hard_tables,
             trust='Good for the grip, less sure from the side: there one sharp corner decides, and a coarser model gave a lower margin. We wanted a margin of 2 for short loads. The strength of the printed plastic is a careful guess until somebody breaks test bars. The rubber pad is not counted, and the seat counts as stiff.', more=FINGERS),
    Campaign(key='hard_finger_search', question='How thick must the hard finger be?', data={'': [R + 'hard_scan.csv']}, parts=SEARCH, loaded='Thickness at the tip and at the foot, height and depth of the foot', settings='50 N, 5 mm below the tip. The chart shows 4.5 mm at the tip and a foot of 16 mm', runs=lambda c: f'{len(c.get()) - 1:,} shapes',
             program=f'[doe_hard.py]({F}doe_hard.py)', command=f'python {F}doe_hard.py scan', answer=lambda c: f'{PICK["t_mid"]:g} mm where the foot begins, {blade(c, **PICK)[0]["stress_MPa"]:.1f} MPa at 50 N', charts=blade_charts, meaning=blade_meaning,
             trust='Good for choosing, not for the final margin. The formula for a simple bar does not see the corners, where the stress is higher.', more=STUDY),
    GRIP,
    Campaign(key='soft_finger_depth', question='How deep may a part sit in the soft finger?', data={'': [R + 'compare_final_heights.csv']}, parts=SEARCH, ready=robust_ready, loaded='Round bars at different heights, pulled out toward the tip',
             settings='Grip 20 N on each finger, friction 0.3. Plastic PEBA 90A. The hand does not move', runs=lambda c: f'{len(depths(c))} grips', program=f'[compare_final.py]({F}compare_final.py)', command=f'python {F}compare_final.py heights',
             answer=lambda c: f'its middle no more than about {DEEPEST} mm below the tip. From 38 mm on it holds only {max(s for _, z, s in depths(c) if z >= 38):.0f} N at most', charts=depth_charts, meaning=depth_meaning, tables=depth_table,
             trust='Good for the shape of the curve. The numbers come from the simpler model, without the solid foot. Near the tip they are less than about 1 N away from the model of the whole finger. Deep down that model is worse: a thick bar rests on the hard foot and holds nothing. Friction and plastic come from tables.', more=STUDY),
    Campaign(key='soft_finger_robust', question='What if the plastic or the friction is different?', data={'': [R + 'compare_final_robust.csv']}, parts=SEARCH, ready=robust_ready, loaded='The chosen shape with softer and harder plastic, with TPU 95A and with other friction. The soft finger of today has the same sizes',
             settings='Grip 20 N, bar of 20 mm. As planned: PEBA 90A with a stiffness of 75 MPa, friction 0.3', runs=lambda c: f'{len(c.get())} cases', program=f'[compare_final.py]({F}compare_final.py)', command=f'python {F}compare_final.py robust',
             answer=lambda c: f'a bar of 20 mm holds {min(r["b20_slide"] for r in c.get()):.0f} to {max(r["b20_slide"] for r in c.get()):.0f} N, friction matters most', charts=robust_charts, meaning=robust_meaning,
             tables=lambda c: [('All cases', ['Case', 'Bends at 20 N', 'Bar 20 mm starts to slide at', 'Stretch at 40 N', 'A wall folds at, load near the tip or in the middle'], [(CASE.get(r['name'], r['name']), f'{r["tip_d20"]:.2f} mm', f'{r["b20_slide"]:.1f} N', f'{strain(r):.0f} %', f'{fold(r)[0]:.0f} N' if fold(r)[1] else f'none up to {fold(r)[0]:.0f} N') for r in c.get()])],
             trust='Good for seeing what matters. The real stiffness of printed PEBA is not known to us, so print one finger and bend it before you trust the numbers.', more=STUDY),
    Campaign(key='soft_finger_search', question='Which shape of the soft finger is best?', data={'': [R + 'soft_scan.csv', R + 'soft_effects.csv', R + 'soft_zoom.csv', R + 'soft_robust.csv']}, parts=SEARCH, loaded='Ten sizes of a longer soft finger: walls, fins, length, shell',
             settings='Bars of 20, 40 and 80 mm, grip 20 N, friction 0.3. Counted is the largest pull while the hand stands still, not the start of sliding', runs=lambda c: f'{shapes(c)[0]:,} shapes in the first search, {len(c.get("", 2)):,} in the second', program=f'[doe_soft.py]({F}doe_soft.py)', command=[f'python {F}doe_soft.py {q}' for q in ('scan 1024', 'zoom', 'robust')],
             answer=lambda c: f'{shapes(c)[0] + len(c.get("", 2)):,} shapes tried, the best one takes {max(c.get("", 2), key=lambda r: r["score"] if isinstance(r["score"], float) else -1)["hold"]:.0f} N of largest pull, a different measure than in the other records', charts=search_charts, meaning=search_meaning,
             trust='Good for seeing which size does what. What counts as best is our opinion: nine marks multiplied with each other. Another person can weigh them in another way.', more=STUDY),
    Campaign(key='soft_finger_62', question='Which soft finger has the height of the hard one?', data={'': [R + 'compare_final_search.csv']}, parts=SEARCH, loaded='Walls, fins, shell and foot of a soft finger that is 62 mm high', settings='Bars of 10 to 80 mm at several heights, grip 20 N, friction 0.3',
             runs=lambda c: f'{len(c.get())} shapes, {len(short_ones(c)[0])} of them could carry every load of the test', program=f'[search_62.py]({F}search_62.py)', command=[f'python {F}search_62.py random 7 60', f'python {F}search_62.py near 8 60', f'python {F}search_62.py show', 'Repeat the second line as often as you like. New shapes are added to the file. The third line shows the best ones'], answer=lambda c: f'three fins, {CHOSEN["tf"]:g} mm walls: {short_ones(c)[1]["near_tip"]:.0f} N near the tip', charts=short_charts, meaning=short_meaning, tables=short_table,
             trust='Good for choosing between shapes. The search used a faster model without the solid foot. The record of the finished finger has the better numbers.', more=FINGERS),
    Campaign(key='finger_model_check', question='Does the finger program calculate correctly?', data={'': [f'{R}verify_{n}.csv' for n in CHECKS]}, parts=SEARCH, loaded='Known answers, a second program with solid blocks, and tests from a published paper', settings='Every check has its own allowed difference, written down in the program',
             runs=lambda c: f'{sum(len(q) for q in checks(c).values())} checks with a limit', program=f'[verify.py]({F}verify.py)', command=[f'python {F}verify.py {q}' for q in CHECKS], answer=lambda c: f'{sum(len(q) for q in checks(c).values()) - len(failed(c))} of {sum(len(q) for q in checks(c).values())} checks passed',
             charts=model_charts, meaning=model_meaning, tables=model_table, trust='This compares programs with each other. It does not show how a printed finger behaves. The paper also has only calculated values, not measured ones.', more=STUDY),
]
