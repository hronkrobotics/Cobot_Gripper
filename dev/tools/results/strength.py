"""Strength: do the parts hold, how far does a fingertip give way, and does the program calculate correctly? The model for all other pages."""
import base64
import math
import os
import re

from .core import TODO, Campaign, Chart, HAND, down, listed, load, path, sha

TITLE = 'Strength'
R = 'dev/simulation/fea/olga/results/'
INTRO = """
Do the parts hold? A computer cuts each part into many small blocks and calculates how the blocks bend. This is called finite elements. The charts show how much of its limit a part uses. 100 % is the limit. What is over it is too much.

We use two limits. Work and handling are compared with our own limit. It lies far below the point where the part bends for good. Accidents have a higher limit, because after an accident the part only has to be whole. For metal and printed plastic it is the point where the part bends for good. For screws and glue it is a limit of our own, about twice the daily one.

The tables have the same numbers as a **margin**: allowed stress divided by the highest stress. A part that uses 80 % of its limit has a margin of 1.25.
"""

DAILY = {                                                              # name of the case in the data: short name for the chart. A name must fit on one line of a phone
    'grip_100N': 'Grip 100 N',
    'grip_70N_held': 'Grip 70 N for hours',
    'springs_held': 'Only the springs, always',
    'one_finger_100N': '100 N on one finger',
    'side_50N': '50 N from the side',
    'grip_70N_side_50N': 'Grip 70 N + 50 N side',
    'table_100N': '100 N onto the table',
    'grip_100N_finger80': 'Grip 100 N, long finger',
    'finger80_grip_100N': 'Grip 100 N, long finger',
    'finger80_grip_70N_held': '70 N for hours, long finger',
    'finger80_one_finger_100N': '100 N on one long finger',
    'side_50N_finger80': '50 N side, long finger',
    'finger80_side_50N': '50 N side, long finger',
    'grip_limit': 'Grip as hard as allowed',
    'grip_held': 'Grip for hours',
    'inside_grip': 'Part held from inside',
    'robot_1kg': 'Robot swings a 1 kg part',
}
SPECIAL = {
    'one_finger_limit': 'One finger, full force',
    'stop_slow': 'Slow stop, motor pushes on',
    'deck': 'Deck clicks in',
    'lip': 'Thumb on the lip',
    'foot_tightened': 'Side screw, first day',
    'foot_tightened_held': 'Side screw, after weeks',
    'spring_seats': 'Spring seats, always',
    'spring_work': 'Spring at work, always',
    'spring_lock': 'Spring locked, assembly',
    'rear_door': 'Thumb on the rear door',
    'knuckle_screw': 'Finger screw, always',
    'screws_tight': 'Screws tightened',
    'crown_joint_50N': 'Crown screws + 50 N side',
    'grip_full': 'Grip, full motor limit',
}
ACCIDENT = {
    'side_100N': '100 N from the side',
    'finger80_side_100N': '100 N side, long',
    'stop_fast': 'Stop at full speed',
    'motor_7Nm': 'Motor 7 N m, stop',
    'motor_7Nm_grip': 'Motor 7 N m on a part',
    'motor_7Nm_one_finger': 'Motor 7 N m, one finger',
    'one_finger_cap': 'One finger, full force',
    'one_finger_full': 'One finger, motor limit',
    'stop_limit': 'Stop at the speed limit',
    'snap_shut': 'Driver dies, hand snaps shut',
    'crown_joint_100N': 'Crown screws + 100 N side',
}
PART = {                                                               # part in the data: plain words for a chart or a sentence. Name and load together must fit on one line of a phone
    'M4 x 10 at the side of the foot': 'side screws of the foot', 'Glue of a Foot Strip': 'glue of the foot strips', 'Foot Strip': 'foot strips', 'M4 thread in the Robot Plate': 'threads in the robot plate', 'M6 x 10 of the Robot Plate': 'screws of the robot plate',
    'M2.5 in the motor ring': 'screws of the motor', 'M2.5 x 8 in the motor ring': 'screws of the motor', 'M2.5 x 8 in the motor ring, 0.25 N m': 'screws of the motor', 'M2.5 in the hub': 'screws of the hub', 'Hard Finger 62': '62 mm finger', 'Hard Finger 80': '80 mm finger',
    # OLGA Rail
    'Spring K44, the thick one': 'thick spring', 'Spring K17, the thin one': 'thin spring', 'M3 inserts behind the rails': 'inserts behind the rails', 'M3 between rack and jaw': 'screws of the rack', 'M3 between jaw and block': 'screws of the jaw',
    'M3 of the Motor Plate in the slots': 'screws of the motor plate', 'M3 nuts of the Motor Plate': 'nuts of the motor plate', 'Blocks MGN9C': 'rail blocks', 'Glue between hub and gear': 'glue of the gear', 'Long screws and plastic round them': 'long screws of the shells',
    'M3 inserts of the four long screws': 'inserts of the shells', 'Dowels between the shells': 'dowels of the shells', 'M5 of the finger': 'screw of the finger',
    # OLGA Link
    'Bearing 688, front pivot of the inner arm': 'front bearing', 'Outer Arm, skin on its glued pins': 'outer arm at its pins', 'Inner Arm, skin on its glued pins': 'inner arm at its pins', 'Friction under the motor plate': 'motor plate slips', 'Spring 9657K517': 'spring',
    'Lever Cover under its M2.5 head, 0.3 N m': 'lever cover', 'Lever Cover under its M2.5 head, 0.1 N m': 'lever cover', 'M3 insert with 0.4 N m': 'M3 inserts, 0.4 N m', 'M3 insert with 0.2 N m (front posts)': 'M3 inserts, 0.2 N m', 'Flange nut M5 in the knuckle, 0.55 N m': 'nut in the knuckle',
    'M3 insert, motor plate in the back shell': 'inserts of the motor plate', 'M3 insert, front post at the shoulder': 'inserts of the front posts',
    # OLGA Iris
    'Sector, teeth': 'teeth of a sector', 'Steel core of the finger': 'steel core of the finger', 'Three ribs between arm and sector': 'ribs under an arm', 'Big bearings 6805': 'big bearings', 'Small bearings 6802': 'small bearings', 'Slot for the leg of a spring': 'slot of a spring leg',
    'M4 inserts of the crown': 'inserts of the crown', 'Round noses of the crown': 'noses of the crown', 'M3 of the Motor Plate': 'screws of the motor plate', 'M3 inserts of the Motor Plate': 'inserts of the motor plate', 'Glue between hub and pinion': 'glue of the pinion',
    'Ring under a column of the crown': 'ring under a column', 'Ring under a column of the crown, M4 0.5 N m': 'ring under a column', 'Spring on a pivot': 'spring', 'M6 of the finger': 'screw of the finger', 'M6 of the pivot': 'screw of the pivot',
    'M3 inserts of the Motor Plate, 0.3 N m': 'inserts of the motor plate', 'M4 inserts of the crown, 0.5 N m': 'inserts of the crown', 'Crown under the heads of its M4, 0.5 N m': 'crown under its screws', 'Arm under the steel core of the finger, M6 0.5 N m': 'arm under a steel core',
    'Arm and sector under the heads of the M6, 0.5 N m': 'arm under the M6 heads', 'Glue round the steel core of a finger': 'glue of a steel core',
}
LOAD = {                                                               # where the text in the data needs to know the program
    ('rail', 'stop_slow'): 'slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m',
    ('link', 'screws_tight'): 'all screws tight, as the build guide says, nothing else pushes',
}
AGAIN = {                                                              # the table sorts the loads, so "the same" would point at the wrong row
    'the same with the torque that nothing may pass': 'one finger alone with the torque that nothing may pass',
    'the same after weeks': 'a side screw after weeks',
}
ADVICE = {                                                             # words only, no numbers. Shown only while the margin is below 1
    ('link', 'screws_tight'): 'The plastic creeps under a tight screw. So tighten the screws again after a day and after a week, the guide lists which ones.',
    ('rail', 'springs_held'): 'These are the two end walls that hold the springs, and only while the hand is wide open. Close the hand when it has nothing to do.',
    ('rail', 'grip_70N_held'): 'It comes from the springs, the grip adds nothing to it. So do not hold a very wide part for days.',
    ('rail', 'one_finger_limit'): 'Let the part stand free between both fingers, then both carry the same.',
    ('rail', 'stop_slow'): 'This is a hand without fingers and a program that keeps pushing with 2.4 N m. Our own firmware lets go earlier, see [the closed stop](docs/results/design_experiments.md#how-hard-does-olga-rail-hit-its-closed-stop). With fingers the pads meet first.',
    ('rail', 'deck'): 'This lasts only for the moment when the deck clicks in.',
    ('rail', 'foot_tightened'): 'The screw closes the small gap to the robot plate and bends the wall.',
    ('rail', 'foot_tightened_held'): 'The wall stays bent as long as the hand is mounted. Look at it now and then.',
    ('rail', 'motor_7Nm_one_finger'): 'The torque limit in the firmware must keep the motor away from this. Test the limit before the first real grip.',
    ('rail', 'stop_fast'): 'The slow zone before both ends must keep the fingers away from this. It works only after homing.',
    ('iris', 'grip_held'): 'The printed PET-CF parts stay inside the limit. The soft sleeve gets a dent from a thin part, so turn it from time to time.',
    ('iris', 'one_finger_limit'): 'Never close on a fixed part that only one finger can touch. A loose part is fine, because it moves until all three fingers touch it.',
    ('iris', 'grip_full'): 'This is the torque that nothing may pass. The firmware stays at a lower limit.',
    ('iris', 'one_finger_full'): 'This is the torque that nothing may pass. The firmware stays at a lower limit, so this needs a wrong program.',
    ('iris', 'stop_slow'): 'Open the hand only a little wider than the part, then it never gets there.',
    ('iris', 'screws_tight'): 'The plastic creeps under a tight screw. So tighten the screws again after a day and after a week, the guide lists which ones.',
    ('iris', 'foot_tightened'): 'The screw closes the small gap to the robot plate and bends the wall, as in the other two hands.',
    ('iris', 'foot_tightened_held'): 'The wall stays bent as long as the hand is mounted. Look at it now and then.',
    ('iris', 'stop_fast'): 'The speed limit must be set in the motor itself.',
    ('iris', 'robot_1kg'): 'This is a wide part at the full acceleration of the robot. Start and stop a little slower with it.',
    ('iris', 'snap_shut'): 'This happens only with an open and empty hand. Open it only a little wider than the part.',
    ('iris', 'motor_7Nm_grip'): 'The torque limit in the firmware must keep the motor away from this. Test the limit before the first real grip.',
    ('iris', 'motor_7Nm_one_finger'): 'The same torque limit protects the hand here.',
}


def short(part):
    """name of a part in plain words: small letters, but M3, PET-CF and N stay as they are"""
    return PART.get(part) or ' '.join(w.lower() if re.fullmatch(r'[A-Z][a-z]+', w) else w for w in part.split(', ')[0].split())


big = lambda t: t[:1].upper() + t[1:]
small = lambda t: t[:1].lower() + t[1:] if t[1:2].islower() else t      # M3 stays M3


def uses(part):
    """the sleeve uses, but the teeth of a sector use"""
    return 'use' if re.split(',| of | under | at | behind | in ', short(part))[0].endswith(('s', 'teeth')) else 'uses'


def used(r):
    """how much of its limit a part uses, in percent. Rounded up, as a margin is rounded down: 101 is over the limit, 100 is not"""
    return math.ceil(100 * r['stress_MPa'] / r['allowed_MPa'] - 1e-6)


def over_limit(r):
    """the same question for texts, tables and bars"""
    return used(r) > 100


# ================================================================ the data
def by_case(rows):
    """{case: [row, ...]}, the weakest row of every part, the weakest part first"""
    out = {}
    for r in rows:
        q = out.setdefault(r['case'], {})
        if r['part'] not in q or r['margin'] < q[r['part']]['margin']:
            q[r['part']] = r
    return {c: sorted(q.values(), key=lambda r: (r['margin'], r['allowed_MPa'] / max(r['stress_MPa'], 1e-9))) for c, q in out.items()}


def ended(c, h):
    """the run writes case after case. Only when its last file fits to the table, the run has ended"""
    rows, num = load(f'dev/simulation/fea/olga/results/{h}.json')['rows'], load(f'dev/simulation/fea/olga/results/numbers_fea_{h}.json')
    low, solid = by_case(rows), by_case([r for r in rows if not str(r.get('model')).startswith('formula')])          # Link counts only finite elements in its short table, Rail counts the formulas, too
    for k, v in num.items():
        case = k.split('_', 1)[1].removesuffix('_margin')
        if case.endswith('_printed'):                                  # the same case without the soft sleeve, checked with the plain key
            continue
        if k.endswith('_margin') and (case not in low or f'{v[0]:.1f}' not in [down(q[case][0]['margin']) for q in (low, solid) if case in q]):
            return TODO, 'The files of the run do not fit together yet, so the run has not ended.'
    return ''


def cases(c, h, names):
    """[(case, short name, rows)] of one kind, weakest case first. A case that nobody has named yet appears with its own name"""
    d = by_case(c.get(h)['rows'])
    known = DAILY | SPECIAL | ACCIDENT
    mine = [k for k in d if k in names or k not in known and names is (ACCIDENT if d[k][0]['limits'] == 'accident' else SPECIAL)]
    return sorted(((k, names.get(k, k.replace('_', ' ')), d[k]) for k in mine), key=lambda q: (-used(q[2][0]), q[2][0]['margin']))


def by_part(c, h, names):
    """[(row, short name of the load)]: every part once, under the load that uses it most"""
    q = {}
    for _, n, p in cases(c, h, names):
        for r in p:
            if r['part'] not in q or r['margin'] < q[r['part']][0]['margin']:
                q[r['part']] = r, n
    return sorted(q.values(), key=lambda q: (-used(q[0]), q[0]['margin']))


def weak(c, h, names):
    return [(k, n, q) for k, n, q in cases(c, h, names) if over_limit(q[0])]


def count(n, all_, word=' loads'):
    return f'all {n}{word}' if n == all_ > 1 else f'{n} of {all_}{word}'


# ================================================================ the record
NEAR = {'link': '2 mm', 'rail': '1 mm', 'iris': '1 mm'}                   # how far from a sharp edge the stress is read: link.py, rail.py, iris.py
JOINTS = {'link': 'Many screwed joints count as glued.', 'rail': 'Many screwed joints count as glued.', 'iris': 'The joints of arms and crown can open and slide as in the real hand, the others count as glued.'}


def loaded(c):
    h = c.hands()[0]
    d = by_case(c.get(h)['rows'])
    n = [len(cases(c, h, k)) for k in (DAILY, SPECIAL, ACCIDENT)]
    return f'{len(d)} loads: {n[0]} from work, {n[1]} from stops, screws and handling, {n[2]} accidents. The table under the charts describes each one'


def settings(c):
    rows = c.get(c.hands()[0])['rows']
    o = sorted({r['opening_mm'] for r in rows if r['opening_mm'] is not None})
    a = {(r['limits'], r['kind_of_stress']): r['allowed_MPa'] for r in rows}
    pet = lambda k: f'{a[k, "along the layers"]:g} MPa along the layers and {a[k, "across the layers"]:g} across them'
    out = [f'Hand {", ".join(f"{x:g}" for x in o)} mm open, the worst one counts', f'Stress nearer than {NEAR[c.hands()[0]]} to a sharp edge does not count for the margin. The table of the sharp edges lists it']
    out += [f'Printed PET-CF: {pet(k)} {w}' for k, w in (('short', 'for a short time'), ('held', 'for hours'), ('accident', 'before it bends for good')) if (k, 'along the layers') in a and (k, 'across the layers') in a]
    return '<br>'.join(out)


def runs(c):
    rows = c.get(c.hands()[0])['rows']
    u = [r['unknowns'] for r in rows if r['unknowns']]
    return f'{len(rows)} results for {len({r["part"] for r in rows})} parts. One model has {min(u):,} to {max(u):,} numbers to find'


def share_rows(T, title, sub, rows, color, limit_name, more='', top=150.0):
    """One bar per row, rows = [(part, load, percent of the limit)]. The track of a bar ends at the limit. What is over it is drawn in the color of the text. A bar longer than top is cut, its number stays true"""
    from matplotlib.patches import Rectangle
    from .style import width
    R, H, room = 46.0, 14.0, width('000%', T.TEXT, True) + 10
    tall = R * len(rows) + (26 if more else 0)
    fig, ax = T.card(title, sub, plot=tall, bottom=T.PAD - 4, top=34)
    L = T.W - 2 * T.PAD
    per = top / (L - room)                                             # percent for one point
    ax.set_xlim(0, L * per)
    ax.set_ylim(tall, 0)
    ax.axis('off')
    k = dict(ha='left', va='baseline', textcoords='offset points', annotation_clip=False)
    for i, (part, load, v) in enumerate(rows):
        y, m = i * R + 14, i * R + 22 + H / 2
        if width(part, T.TEXT) + width(load, T.SMALL) + 9 > L:
            print(f'Too long for one line, give it a shorter name: "{part}", "{load}"')
        ax.annotate(part, (0, y), xytext=(0, 0), fontsize=T.TEXT, color=T.ink, **k)
        ax.annotate(load, (0, y), xytext=(width(part, T.TEXT) + 9, 0), fontsize=T.SMALL, color=T.soft, **k)
        ax.add_patch(Rectangle((0, m - H / 2), 100, H, fc=T.grid if T.mode == 'light' else T.edge, ec='none', zorder=1))
        if v <= 100:
            T._bar(ax, 0, max(v, 1.5), m, H, per, color)
        else:
            e = min(v, top)
            ax.add_patch(Rectangle((0, m - H / 2), 100, H, fc=color, ec='none', zorder=3))
            T._bar(ax, 100 + 2 * per, max(e, 100 + 4 * per), m, H, per, T.ink)
            for d in (16, 10) if v > top else ():
                ax.plot([e - (d + 3) * per, e - (d - 3) * per], [m + H / 2 + 2, m - H / 2 - 2], color=T.surface, lw=2.5, zorder=5)
        ax.plot([100, 100], [m - H / 2 - 2, m + H / 2 + 4], color=T.limit_ink, lw=1.5, solid_capstyle='butt', zorder=4)
        ax.annotate(f'{v:.0f}%', (L * per, m), ha='right', va='center', fontsize=T.TEXT, fontweight='bold', color=T.ink, annotation_clip=False, zorder=6)
    k = dict(textcoords='offset points', va='baseline', fontsize=T.SMALL, annotation_clip=False)
    ax.annotate(limit_name, (100, 0), xytext=(-4, 7), ha='right', color=T.ink, **k)
    ax.annotate('too much', (100, 0), xytext=(6, 7), ha='left', color=T.soft, **k)
    if more:
        ax.annotate(more, (0, R * len(rows) + 17), xytext=(0, 0), ha='left', color=T.soft, **k)
    return fig


SHOWN = 8                                                              # parts in the first chart


def charts(c):
    h, out = c.hands()[0], []
    def bars(key, title, sub, rows, limit, more=''):
        alt = f'{HAND[h]}. {title}. Used share of the limit: ' + ', '.join(f'{small(p)} {v}% ({l})' for p, l, v in rows) + '.'
        out.append(Chart(f'strength_{h}_{key}', alt, lambda T: share_rows(T, title, sub, rows, T.hand[h], limit, more)))
    q = by_part(c, h, DAILY)
    if q:
        n, rest = sum(over_limit(r) for r, _ in q), q[SHOWN:]
        bars('daily', 'Work: ' + ('no part is over our limit' if not n else f'{n} of {len(q)} parts {"is" if n == 1 else "are"} over our limit'), 'How much of its limit each part uses. Gray: the load that does it.',
             [(big(short(r['part'])), small(l), used(r)) for r, l in q[:SHOWN]], '100% = our limit', f'{len(rest)} more parts use {used(rest[0][0])}% or less' if rest else '')
    for key, names, title, word, sub, limit in (('special', SPECIAL, 'Stops, screws and handling', 'over our limit', 'One bar for each load, with its weakest part.', '100% = our limit'),
                                                ('accident', ACCIDENT, 'Accidents', 'too much', 'One bar for each load, with its weakest part. Over the limit plastic and metal stay bent.', '100% = limit in an accident')):
        q = cases(c, h, names)
        if q:
            n = len(weak(c, h, names))
            bars(key, f'{title}: ' + (f'nothing is {word}' if not n else f'{count(n, len(q))} {"is" if n == 1 else "are"} {word}'), sub, [(big(short(p[0]['part'])), small(l), used(p[0])) for _, l, p in q], limit)
    return out + [shot_chart(q) for q in SHOTS.get(h, ()) if os.path.exists(path(R + q['file']))]


def answer(c):
    h = c.hands()[0]
    d, s, a = (len(weak(c, h, n)) for n in (DAILY, SPECIAL, ACCIDENT))
    r = cases(c, h, DAILY)[0][2][0]
    t = f'at work the weakest part, the {short(r["part"])}, uses {used(r)} % of our limit' + (f', and {d} loads are over it' if d > 1 else '')
    return t + (f'. Too much: {s + a} loads from stops, mounting and accidents' if s + a else '')


def broken(over):
    """what an accident does. Screws and glue have a limit of our own below the point where they give up"""
    gone = [short(r['part']) for r in over if r['margin_to_yield'] < 1 and not r['part'].startswith('Friction')]
    t = [f'One time is enough to bend or break: {listed(gone[:4])}.'] if gone else []
    if any(r['part'].startswith('Friction') for r in over):
        t.append('The plate slips on its screws, and the fingers lose their zero.')
    return ' '.join(t) or 'Nothing bends for good yet, but the reserve is gone.'


def meaning(c):
    h = c.hands()[0]
    d, s, a = (weak(c, h, n) for n in (DAILY, SPECIAL, ACCIDENT))
    k, n, q = cases(c, h, DAILY)[0]
    worst = f'the {short(q[0]["part"])} {uses(q[0]["part"])} {used(q[0])} % of it (load: {small(n)})'
    L = [f'At work {count(len(d), len(cases(c, h, DAILY)))} go over our limit: {worst}.' if d else f'At work every part stays inside our limit, but {"the reserve is small" if used(q[0]) > 80 else "look at the weakest one"}: {worst}.']
    if not d and 'spring' in q[0]['part'].lower() and h == 'rail':
        L[0] += ' The [design experiments](docs/results/design_experiments.md#did-we-choose-the-best-gear-and-springs-for-olga-rail) judge the same spring with a formula for many strokes and get nearly the same number. Both say: there is no reserve.'
    if d or s or a:
        L += ['', 'These loads are too much. Avoid them:' if len(d) < len(cases(c, h, DAILY)) else 'Do not build this version for real work. These loads are too much:', '']
        for kind, w in ((d + s, True), (a, False)):
            for k, n, q in kind:
                over = [r for r in q if over_limit(r)]
                parts = listed([f'{short(r["part"])} ({used(r)} %)' for r in over[:3]] + ([f'{len(over) - 3} more'] if len(over) > 3 else []))
                y = min(r['margin_to_yield'] for r in over)
                L.append(f'- **{n}:** {parts}. ' + ((f'Lasting damage starts at about {down(y)} times this load.' if y >= 1.1 else 'Lasting damage is close.' if y >= 1 else 'This is enough for lasting damage.') if w else broken(over)) + (f' {ADVICE[h, k]}' if (h, k) in ADVICE else ''))
    if h == 'iris':
        L += ['', one_finger(c)]
    return '\n'.join(L).rstrip()


def one_finger(c):
    """OLGA Iris: one motor moves three fingers, so one finger alone is over the limit at every opening"""
    n = c.get('iris', 1)
    if 'fea.iris_one_finger_over_closed_times' not in n:
        return ''
    v = lambda k: f'{n["fea.iris_one_finger_" + k][0]:g}'
    return (f'Even with the torque limit of the firmware one finger that is blocked alone gets {v("over_closed_times")} to {v("over_150_times")} times our limit: {v("over_closed_times")} times when the hand is closed, {v("over_80_times")} times at 80 mm and {v("over_150_times")} times at 150 mm. '
            f'Wide open that is {v("150_MPa")} MPa beside the steel core of the finger, and at about 40 the plastic bends for good. This finger gets the whole motor and all three springs, {v("firmware_150_N")} N at 150 mm. The torque limit cannot prevent it there, because the springs alone give {v("springs_150_N")} N.')


def edge(r):
    """what a stress at a sharp edge means: 'real' (the free plastic beside it has about the same), 'sharp' (it grows with finer blocks) or 'unknown'.
    iris.py and rail.py compare it with the stress within 3 mm. link.py takes the highest stress of the whole part, which says nothing when that is somewhere else"""
    if not r['edge_word'].startswith('real'):
        return 'sharp'
    at = r.get('one_mm_at') or r['at']
    return 'real' if '3 mm' in r['edge_word'] or at and math.dist(at, r['edge_at']) < 5 else 'unknown'


EDGE_WORD = {'real': 'real, about the same as beside it', 'sharp': 'no true value, grows with finer blocks', 'unknown': 'not known, the stress right beside it was not read'}


def real_edges(c, h):
    """some values at an edge are true ones. Then the margin beside the edge is too good"""
    q = sorted((r for r in c.get(h)['rows'] if r.get('edge_MPa') and edge(r) == 'real' and r['edge_MPa'] > r['allowed_MPa'] and r['margin'] >= 1), key=lambda r: r['allowed_MPa'] / r['edge_MPa'])
    names = DAILY | SPECIAL | ACCIDENT
    start = 'One of these values is a true one. With it one more place is over the limit: ' if len(q) == 1 else 'A few of these values are true ones. With them more places are over the limit: '
    return (start + listed([f'{short(r["part"])} with {down(r["allowed_MPa"] / r["edge_MPa"], 2)} instead of {down(r["margin"], 2)} ({names.get(r["case"], r["case"])[0].lower() + names.get(r["case"], r["case"])[1:]})' for r in q]) + '. ') if q else ''


def changed(c):
    """what this calculation changed in the CAD"""
    if c.hands() != ['iris'] or 'fea.iris_socket_flat_pct' not in c.get('iris', 1):
        return ''
    n = lambda k: f'{c.get("iris", 1)["fea.iris_" + k][0]:g}'
    return (f'Our first model of the finger socket was too coarse. For 100 N on one finger at 150 mm it gave {n("socket_first_pct")} % of our limit, and a model with very small pieces at the rim of the socket gives {n("socket_corner_pct")} %. So the steel core was turned by 30 degrees, now a flat takes the push and not a corner, and it is {n("socket_flat_pct")} %. '
            'The first drawing of the crown had a sharp corner where its columns meet the top, so this place was read 1 mm beside the corner. Now the corner is round, and its true stress counts. ')


def trust(c):
    h = c.hands()[0]
    low = [q[0] for n in (DAILY, SPECIAL, ACCIDENT) for _, _, q in cases(c, h, n)]
    counts = lambda rows: [r for r in rows if r['other_mesh_percent'] and used(r) > 33]                # a place with little stress can differ a lot, and nobody has to care
    big = max(counts(c.get(h)['rows']), key=lambda r: abs(r['other_mesh_percent']))
    m = max(counts(low), key=lambda r: abs(r['other_mesh_percent']))
    return (f'Good for finding the weak place, weaker for the exact value. We compared the stress with a second model that has blocks of another size. For the weakest parts the largest difference was {abs(m["other_mesh_percent"]):.0f} % ({short(m["part"])}), over all places that use more than a third of their limit {abs(big["other_mesh_percent"]):.0f} % ({short(big["part"])}). Beside a sharp edge the calculated stress grows with finer blocks and is no true value. We leave the last {NEAR[h]} out and list it below. ' + real_edges(c, h) + changed(c) +
            f'The strength of the printed plastic is a careful guess until somebody breaks test bars. {JOINTS[h]} Heat, wear, bad prints and a hit by a fast robot are not in it.')


def amount(v):
    """three digits are enough, and never a power of ten"""
    return f'{v:.0f}' if abs(v) >= 100 else f'{v:.3g}'


def tables(c):
    h = c.hands()[0]
    unit = lambda r: ' N m' if r['kind_of_stress'].endswith(', N m') else ' N' if r['kind_of_stress'].endswith(', N') else ' %' if r['kind_of_stress'].startswith('percent') else ' MPa'

    def name(k, r):
        t = LOAD.get((h, k), r['load'])
        return next((new + t[len(old):] for old, new in AGAIN.items() if t.startswith(old)), t)
    rows = [(name(k, r), r['part'], re.sub(', N( m)?$', '', r['kind_of_stress']), '' if r['opening_mm'] is None else f'{r["opening_mm"]:g} mm', f'{amount(r["stress_MPa"])}{unit(r)}', f'{amount(r["allowed_MPa"])}{unit(r)}', down(min(r['margin'], .99) if over_limit(r) else r['margin'], 2))
            for n in (DAILY, SPECIAL, ACCIDENT) for k, _, q in cases(c, h, n) for i, r in enumerate(q) if i < 5 or over_limit(r)]
    out = [('All numbers of the charts, and every part that is over its limit', ['Load', 'Part', 'Stress', 'Open', 'Calculated', 'Allowed', 'Margin'], rows)]
    over = sorted((r for r in c.get(h)['rows'] if r.get('edge_MPa') and r['edge_MPa'] > r['allowed_MPa']), key=lambda r: (('real', 'unknown', 'sharp').index(edge(r)), -r['edge_MPa'] / r['allowed_MPa']))
    if over:
        n = sum(edge(r) == 'real' for r in over)
        out.append((f'Sharp edges: {len(over)} values over the limit that the margin leaves out' + (f', {n} of them {"is" if n == 1 else "are"} real' if n else ''), ['Load', 'Part', 'Stress', 'At the edge', 'Allowed', 'Margin beside it', 'What it means'],
                    [(name(r['case'], r), r['part'], r['kind_of_stress'], f'{amount(r["edge_MPa"])} MPa', f'{amount(r["allowed_MPa"])} MPa', down(r['margin'], 2), EDGE_WORD[edge(r)]) for r in over]))
    return out


# ================================================================ pictures of the stress
SHOTS = {                                                              # file: the part that we show, the holes through it, the weak place, all in pixels, and the picture they belong to. For another picture the arrow is left out
    'rail': [dict(name='strength_rail_body', file='rail_side_100N_body.jpg', of='bbb41a1a3be1', case='side_100N', crop=(170, 90, 1030, 845), spot=(384, 463), word='weakest place', at=(640, 760), bigger=10,
                  title='100 N from the side: the corner of the jaw window', sub='Body of OLGA Rail, 140 mm open. Movement drawn {} times larger than it is.',
                  alt='Body of OLGA Rail with 100 N from the side. The stress is highest at the lower corner of the window for the jaw'),
             dict(name='strength_rail_finger', file='rail_one_finger_limit_finger62.jpg', of='28453bb0bdc6', case='one_finger_limit', crop=(300, 90, 900, 845), spot=(600, 350), word='weakest place', at=(690, 560), bigger=5,
                  title='One finger alone with full force: the thin blade', sub='Hard finger of 62 mm, 207 N at the tip. Movement drawn {} times larger than it is.',
                  alt='Hard finger that takes all the force alone. The stress is highest in the thin blade over the foot')],
    'iris': [dict(name='strength_iris_arm', file='iris_one_finger_arm.jpg', of='857f79f6caab', case='one_finger_limit', crop=(150, 90, 1050, 845), spot=(827, 229), word='weakest place', at=(560, 205), bigger=10,
                  title='One finger alone with full force: the socket of the finger', sub='Head of an arm of OLGA Iris, 150 mm open, without the steel core. Movement drawn {} times larger than it is.',
                  alt='Head of the arm of a finger that takes all the force alone. The stress is highest at the rim of the hexagon socket, where a flat of the steel core of the finger presses'),
             dict(name='strength_iris_crown', file='iris_stop_slow_crown.jpg', of='e97902486c56', case='stop_slow', crop=(210, 90, 990, 845), holes=((575, 290), (415, 570), (755, 665)), spot=(537, 212), word='weakest place', at=(305, 130), bigger=20,
                  title='Slow stop, motor pushes on: the corner beside a stop', sub='Crown of OLGA Iris from below. Movement drawn {} times larger than it is.',
                  alt='Crown of OLGA Iris from below while all three arms push on their open stops. The stress is highest where the block of a stop meets the ring of a big bearing')],
}


def shot_chart(q):
    """a picture of the strength run on a card, with a scale that can be read on a phone"""
    def draw(T):
        import matplotlib.pyplot as plt
        import numpy as np
        from matplotlib.patheffects import withStroke
        from PIL import Image, ImageDraw
        full = Image.open(path(R + q['file'])).convert('RGB')
        x0, y0, x1, y1 = q['crop']
        im = full.crop(q['crop'])
        mark = im.copy()                                               # the white around the part and in its holes becomes the color of the card
        for p in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), *((x - x0, y - y0) for x, y in q.get('holes', ()))):
            if mark.getpixel(p) != (255, 0, 255):
                ImageDraw.floodfill(mark, p, (255, 0, 255), thresh=20)
        back = (np.asarray(mark) == (255, 0, 255)).all(axis=2)
        a = np.asarray(im).copy()
        b = a.astype(int)
        hot = (b[..., 0] > 200) & (b[..., 2] < 110) & (b[..., 0] - b[..., 2] > 90)
        card = a[back] = [int(T.surface[i:i + 2], 16) for i in (1, 3, 5)]
        size = 620, round(620 * im.height / im.width)
        share = lambda m: np.asarray(Image.fromarray((m * 255).astype('uint8')).resize(size, Image.BOX))      # how much of a new pixel the mask covers, 255 = all
        im = Image.fromarray(a).resize(size, Image.LANCZOS)
        a = np.asarray(im.quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB')).copy()      # fewer colors, a small file. This method keeps the rare dark blue, too
        a[share(back) == 255] = card
        a[share(hot) > 90] = (224, 112, 48)                            # never lose the small places that are over the limit
        im = Image.fromarray(a)
        room = T.W - 2 * T.PAD
        tall = min(330.0, room * im.height / im.width)
        fig, ax = T.card(q['title'], q['sub'].format(q['bigger']), plot=tall, bottom=66, top=8)
        ax.imshow(np.asarray(im), extent=(x0, x1, y1, y0), interpolation='nearest', aspect='equal')
        ax.set_xlim((x0 + x1) / 2 - (y1 - y0) * room / tall / 2, (x0 + x1) / 2 + (y1 - y0) * room / tall / 2)
        ax.set_ylim(y1, y0)
        ax.axis('off')
        if sha(base64.b64encode(open(path(R + q['file']), 'rb').read()).decode()) == q['of']:
            ax.annotate(q['word'], q['spot'], xytext=q['at'], ha='center', va='center', fontsize=T.TEXT, fontweight='bold', color='#1b1d1f', bbox=dict(fc='#ffffff', ec='#a39e93', boxstyle='round,pad=0.35'),
                        arrowprops=dict(arrowstyle='-|>', color='#1b1d1f', lw=1.6, shrinkB=5, path_effects=[withStroke(linewidth=4, foreground='#ffffff')]), annotation_clip=False, zorder=8)     # on the part, which is light on both backgrounds
        else:
            print(f'{q["file"]} is a new picture. Look at it and set the arrow again in dev/tools/results/strength.py')
        H = fig.get_size_inches()[1] * 72
        b = fig.add_axes([T.PAD / T.W, 40 / H, 190 / T.W, 12 / H])
        b.imshow(np.asarray(full.crop((25, 866, 503, 878)).resize((160, 4))), aspect='auto', interpolation='nearest')
        b.axis('off')
        for x, t, ha in ((T.PAD, '0', 'left'), (T.PAD + 190, '100% of our limit', 'center')):
            fig.text(x / T.W, 22 / H, t, ha=ha, fontsize=T.SMALL, color=T.soft)
        fig.text((T.PAD + 290) / T.W, 41 / H, 'over it', fontsize=T.SMALL, color=T.soft)
        o = fig.add_axes([(T.PAD + 268) / T.W, 40 / H, 14 / T.W, 12 / H])
        o.axis('off')
        o.add_patch(plt.Rectangle((0, 0), 1, 1, fc='#e07030'))
        return fig
    return Chart(q['name'], q['alt'] + '.', draw)


def hand(h, **k):
    return Campaign(key=f'strength_{h}', question=f'Do the parts of {HAND[h]} hold?', data={h: [f'{R}{h}.json', f'{R}numbers_fea_{h}.json']}, ready=ended, will='grips at work, loads on one finger and from the side, end stops, mounting and accidents, on every part of the hand', loaded=loaded, settings=settings, runs=runs,
                    program=f'[{h}.py](dev/simulation/fea/olga/{h}.py) with our own [finite element program](dev/simulation/fea/README.md)', command=f'python dev/simulation/fea/olga/{h}.py',
                    answer=answer, charts=charts, meaning=meaning, trust=trust, tables=tables, **k)


# ================================================================ give of the fingertip
def give(c, h, way):
    return c.get(h)[f'fea.{h}_give_{way}_50N_mm'][0]


WAYS = (('grip', 'Grip, 50 N on every finger'), ('side', '50 N from the side, one finger'))


def give_charts(c):
    H = c.hands()
    words = '; '.join(f'{n}: ' + ', '.join(f'{HAND[h]} {give(c, h, w):.2g} mm' for h in H) for w, n in WAYS)
    soft, stiff = ({f(H, key=lambda h: give(c, h, w)) for w, _ in WAYS} for f in (max, min))      # the softest and the stiffest hand of both loads
    title = f'{HAND[soft.pop()]} gives way most, {HAND[stiff.pop()]} least' if len(soft) == len(stiff) == 1 and len(H) > 1 else f'Every fingertip stays within {max(give(c, h, w) for h in H for w, _ in WAYS):.1f} mm'

    def draw(T):
        rows = [(n if i == 0 else '', give(c, h, w), T.hand[h], f'{HAND[h]} {give(c, h, w):.2g} mm') for w, n in WAYS for i, h in enumerate(H)]
        return T.bar_rows(title, 'Movement of one fingertip at 50 N, at the worst opening, 5 mm below the tip.', rows)
    return [Chart('fingertip_give', words + '.', draw)]


def give_meaning(c):
    t = [f'Under 50 N of grip a fingertip of {HAND[h]} moves {give(c, h, "grip"):.2g} mm, under 50 N from the side {give(c, h, "side"):.2g} mm.' for h in c.hands()]
    return ' '.join(t) + ' So do not push parts sideways with the fingers when the place must be exact.'


# ================================================================ is the program right?
GROUP = dict(bars='Bars and plates, bent', extras='Loads far away, sums', shaft='Shafts and discs, twisted', traps='Known traps', layers='Printed layers', hole='Plate with a hole', ring='Curved hook', cad='Volume of CAD parts', pin='Pin in a hole',
             patch='Smallest test of the blocks', turned='Turned parts', beam='Long beam', plate='Round plate')


def share(r):
    return abs(r['diff_percent']) / r['limit_percent'] * 100


def check_groups(c):
    g = {}
    for r in c.get():
        g.setdefault(r['group'], []).append(r)
    return sorted(g.items(), key=lambda q: -max(share(r) for r in q[1]))


def check_charts(c):
    rows, bad = c.get(), [r for r in c.get() if not r['ok']]
    title = f'All {len(rows)} checks passed' if not bad else f'{len(bad)} of {len(rows)} checks failed'
    top = max(120, max(share(r) for r in rows) * 1.05)

    def draw(T):
        q = [(GROUP.get(g, g), [share(r) for r in v], f'{len(v)} checks {max(share(r) for r in v):.0f}%') for g, v in check_groups(c)]
        return T.dot_rows(title, 'Difference from the known answer, in percent of what we allow. Big dot: worst check of the group.', q, T.same, limit=100, limit_name='100% = allowed', zone='', xmax=top,
                          ticks=[0, 25, 50, 75, 100], worst=max, unit='%')
    return [Chart('fea_check', f'{title}. The worst check uses {max(share(r) for r in rows):.0f} percent of the allowed difference.', draw)]


def check_meaning(c):
    rows = c.get()
    w = max(rows, key=lambda r: abs(r['diff_percent']))
    n = sum(r['ok'] for r in rows)
    return f'The program calculates correctly: {n} of {len(rows)} known answers came out right, and the largest difference was {abs(w["diff_percent"]):.1f} % ({w["case"]}).' if n == len(rows) else f'{len(rows) - n} of {len(rows)} known answers did not come out right. Be careful with the margins above.'


V = 'dev/simulation/fea/'
CAMPAIGNS = [
    hand('rail', more=[('all parts, and what is not covered', 'dev/simulation/fea/olga/results/rail.md'), ('how the stress is judged', 'dev/simulation/fea/README.md#how-the-stress-is-judged')]),
    hand('link', more=[('all parts, and what is not covered', 'dev/simulation/fea/olga/results/link.md')]),
    hand('iris', more=[('all parts, and what is not covered', 'dev/simulation/fea/olga/results/iris.md')]),
    Campaign(key='fingertip_give', question='How far does a fingertip give way?', data={h: [f'{V}olga/results/numbers_fea_{h}.json', f'{V}olga/results/{h}.json'] for h in ('rail', 'link', 'iris')}, ready=ended,
             loaded='50 N on every fingertip in the grip direction, and 50 N on one fingertip from the side', settings='All parts together: finger, arms or jaw, gear teeth, bearings, body and foot. Without play, only the air round the steel cores in the pivots of OLGA Iris is in it. The worst opening counts',
             program='[link.py, rail.py and iris.py](dev/simulation/fea/olga)', command=['python dev/simulation/fea/olga/rail.py', 'python dev/simulation/fea/olga/link.py', 'python dev/simulation/fea/olga/iris.py'],
             answer=lambda c: ', '.join(f'{HAND[h]} {give(c, h, "grip"):.2g} mm in the grip and {give(c, h, "side"):.2g} mm from the side, at 50 N' for h in c.hands()),
             charts=give_charts, meaning=give_meaning, trust='The shape and the metal parts are known well. The printed plastic can be softer than our guess, and then the hand gives way more. Play comes on top: see [play and tolerances](docs/results/play_and_tolerances.md).',
             tables=lambda c: [('All numbers of the chart', ['Load', *(HAND[h] for h in c.hands())], [(n, *(f'{give(c, h, w):.2f} mm' for h in c.hands())) for w, n in WAYS])]),
    Campaign(key='fea_check', question='Does our strength program calculate correctly?', data={'': [V + 'results/validation.json']}, loaded='Shapes with an answer that is known from a formula or a published paper',
             settings='Every check has its own allowed difference, written down in the program', runs=lambda c: f'{len(c.get())} checks in {len(check_groups(c))} groups', program='[validate.py](dev/simulation/fea/validate.py)', command='python dev/simulation/fea/validate.py',
             answer=lambda c: f'{sum(r["ok"] for r in c.get())} of {len(c.get())} checks passed', charts=check_charts, meaning=check_meaning,
             trust='This shows that the program solves the task that we give it. It does not show that the task is right: loads, plastic and screws of a real hand can be different.',
             tables=lambda c: [(f'All {len(c.get())} checks', ['Group', 'Check', 'Our program', 'Known answer', 'Unit', 'Difference', 'Allowed'], [(GROUP.get(g, g), r['case'], f'{r["ours"]:.5g}', f'{r["reference"]:.5g}', r['unit'], f'{r["diff_percent"]:.2f} %', f'{r["limit_percent"]:g} %') for g, v in check_groups(c) for r in v])],
             more=[('the program and its limits', 'dev/simulation/fea/README.md')]),
]
