"""Strength: do the parts hold, how far does a fingertip give way, and does the program calculate correctly? The model for all other pages."""
import base64
import os
import re

from .core import TODO, Campaign, Chart, HAND, down, listed, load, path, sha

TITLE = 'Strength'
R = 'dev/simulation/fea/olga/results/'
INTRO = """
Do the parts hold? A computer cuts each part into many small blocks and calculates how the blocks bend. This is called finite elements. The number to look at is the **margin**: allowed stress divided by the highest stress. Above 1 is inside our limit.

We use two limits. Work and handling are compared with our own limit. It lies far below the point where the part bends for good. Accidents have a higher limit, because after an accident the part only has to be whole. For metal and printed plastic it is the point where the part bends for good. For screws and glue it is a limit of our own, about twice the daily one.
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
}
ACCIDENT = {
    'side_100N': '100 N from the side',
    'finger80_side_100N': '100 N side, long',
    'stop_fast': 'Stop at full speed',
    'motor_7Nm': 'Motor 7 N m, stop',
    'motor_7Nm_grip': 'Motor 7 N m, both fingers',
    'motor_7Nm_one_finger': 'Motor 7 N m, one finger',
    'one_finger_cap': 'One finger, full force',
}
PART = {'M4 x 10 at the side of the foot': 'M4 screws of the foot', 'M3 inserts behind the rails': 'rail inserts', 'Spring K44, the thick one': 'thick spring', 'Spring K17, the thin one': 'thin spring', 'M3 between rack and jaw': 'rack screws', 'M3 of the Motor Plate in the slots': 'motor plate screws',
        'Bearing 688, front pivot of the inner arm': 'front bearing', 'Lever Cover under its M2.5 head, 0.3 N m': 'lever cover', 'Friction under the motor plate': 'motor plate slips'}
LOAD = {                                                               # where the text in the data needs to know the program
    ('rail', 'stop_slow'): 'slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m',
}
ADVICE = {                                                             # words only, no numbers. Shown only while the margin is below 1
    ('rail', 'one_finger_limit'): 'Let the part stand free between both fingers, then both carry the same.',
    ('rail', 'stop_slow'): 'This is a hand without fingers and a program that keeps pushing with 2.4 N m. Our own firmware lets go earlier, see [the closed stop](docs/results/design_experiments.md#how-hard-does-olga-rail-hit-its-closed-stop). With fingers the pads meet first.',
    ('rail', 'deck'): 'This lasts only for the moment when the deck clicks in.',
    ('rail', 'foot_tightened'): 'The screw closes the small gap to the robot plate and bends the wall.',
    ('rail', 'foot_tightened_held'): 'The wall stays bent as long as the hand is mounted. Look at it now and then.',
    ('rail', 'motor_7Nm_one_finger'): 'The torque limit in the firmware must keep the motor away from this. Test the limit before the first real grip.',
    ('rail', 'stop_fast'): 'The slow zone before both ends must keep the fingers away from this. It works only after homing.',
}


def short(part):
    """name of a part for a chart: small letters, but M3, PET-CF and N stay as they are"""
    return PART.get(part) or ' '.join(w.lower() if re.fullmatch(r'[A-Z][a-z]+', w) else w for w in part.split(', ')[0].split())


# ================================================================ the data
def by_case(rows):
    """{case: [row, ...]}, the weakest row of every part, the weakest part first"""
    out = {}
    for r in rows:
        q = out.setdefault(r['case'], {})
        if r['part'] not in q or r['margin'] < q[r['part']]['margin']:
            q[r['part']] = r
    return {c: sorted(q.values(), key=lambda r: r['margin']) for c, q in out.items()}


def ended(c, h):
    """the run writes case after case. Only when its last file fits to the table, the run has ended"""
    rows, num = load(f'dev/simulation/fea/olga/results/{h}.json')['rows'], load(f'dev/simulation/fea/olga/results/numbers_fea_{h}.json')
    low, solid = by_case(rows), by_case([r for r in rows if not str(r.get('model')).startswith('formula')])          # Link counts only finite elements in its short table, Rail counts the formulas, too
    for k, v in num.items():
        case = k.split('_', 1)[1].removesuffix('_margin')
        if k.endswith('_margin') and (case not in low or f'{v[0]:.1f}' not in [down(q[case][0]['margin']) for q in (low, solid) if case in q]):
            return TODO, 'The files of the run do not fit together yet, so the run has not ended.'
    return ''


def cases(c, h, names):
    """[(case, short name, rows)] of one kind, weakest case first. A case that nobody has named yet appears with its own name"""
    d = by_case(c.get(h)['rows'])
    known = DAILY | SPECIAL | ACCIDENT
    mine = [k for k in d if k in names or k not in known and names is (ACCIDENT if d[k][0]['limits'] == 'accident' else SPECIAL)]
    return sorted(((k, names.get(k, k.replace('_', ' ')), d[k]) for k in mine), key=lambda q: q[2][0]['margin'])


def weak(c, h, names):
    return [(k, n, q) for k, n, q in cases(c, h, names) if q[0]['margin'] < 1]


def count(n, all_, word=' loads'):
    return f'all {n}{word}' if n == all_ > 1 else f'{n} of {all_}{word}'


# ================================================================ the record
NEAR = {'link': '2 mm', 'rail': '1 mm'}                                   # how far from a sharp edge the margin is read: link.py and rail.py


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


def dots(c, h, names, title, sub, limit_name):
    q = cases(c, h, names)
    rows = [(n, [r['margin'] for r in p[:5]], f'{short(p[0]["part"])} {down(p[0]["margin"])}') for _, n, p in q]
    return lambda T: T.dot_rows(title, sub, rows, T.hand[h], limit_name=limit_name, zone='too much', axis_name='margin')


def charts(c):
    h, out = c.hands()[0], []
    low = lambda names: ', '.join(f'{n}: {short(q[0]["part"])} {down(q[0]["margin"])}' for _, n, q in cases(c, h, names))
    for key, names, title, sub, limit in (
            ('daily', DAILY, 'Work', 'Big dot: weakest part, with its name and margin. Gray: the next four parts. Over 4 is not drawn.', '1 = our limit'),
            ('special', SPECIAL, 'Stops, screws and handling', 'Same reading. Loads from mounting, from the end stops, or from one finger that takes everything.', '1 = our limit'),
            ('accident', ACCIDENT, 'Accidents', '1 = metal or plastic bends for good. For screws and glue 1 is our own limit for accidents.', '1 = limit in an accident')):
        if cases(c, h, names):
            n = len(weak(c, h, names))
            end = {'daily': 'no part is over our limit' if not n else f'{count(n, len(cases(c, h, names)))} are over our limit',
                   'special': 'nothing is over our limit' if not n else f'{count(n, len(cases(c, h, names)))} are over our limit',
                   'accident': 'nothing is too much' if not n else f'{count(n, len(cases(c, h, names)), "")} are too much for a part'}[key]
            out.append(Chart(f'strength_{h}_{key}', f'{HAND[h]}. {title}: {end}. Smallest margins: {low(names)}.', dots(c, h, names, f'{title}: {end}', sub, limit)))
    return out + [shot_chart(q) for q in SHOTS.get(h, ()) if os.path.exists(path(R + q['file']))]


def answer(c):
    h = c.hands()[0]
    d, s, a = (len(weak(c, h, n)) for n in (DAILY, SPECIAL, ACCIDENT))
    first = cases(c, h, DAILY)[0]
    t = f'smallest margin at work: {down(first[2][0]["margin"])}' + (f', {d} loads are over our limit' if d else '')
    return t + (f'. Too much: {s + a} loads from stops, mounting and accidents' if s + a else '')


def broken(over):
    """what an accident does. Screws and glue have a limit of our own below the point where they give up"""
    gone = listed([short(r['part']) for r in over if r['margin_to_yield'] < 1][:4])
    return f'One time is enough to bend or break: {gone}.' if gone else 'Nothing bends for good yet, but the reserve is gone.'


def meaning(c):
    h = c.hands()[0]
    d, s, a = (weak(c, h, n) for n in (DAILY, SPECIAL, ACCIDENT))
    k, n, q = cases(c, h, DAILY)[0]
    if d:
        L = [f'At work {count(len(d), len(cases(c, h, DAILY)))} go over our limit. The weakest place is the {short(q[0]["part"])} with a margin of {down(q[0]["margin"])} (load: {n[0].lower() + n[1:]}).']
    else:
        L = [f'At work every part stays inside our limit, but the reserve is small: the {short(q[0]["part"])} has a margin of {down(q[0]["margin"])} (load: {n[0].lower() + n[1:]}).']
        if 'spring' in q[0]['part'].lower():
            L[0] += ' The [design experiments](docs/results/design_experiments.md#did-we-choose-the-best-gear-and-springs-for-olga-rail) judge the same spring with a formula for many strokes and get nearly the same number. Both say: there is no reserve.'
    if d or s or a:
        L += ['', 'These loads are too much. Avoid them:' if len(d) < len(cases(c, h, DAILY)) else 'Do not build this version for real work. These loads are too much:', '']
        for kind, w in ((d + s, True), (a, False)):
            for k, n, q in kind:
                over = [r for r in q if r['margin'] < 1]
                parts = listed([f'{short(r["part"])} ({down(r["margin"])})' for r in over[:3]] + ([f'{len(over) - 3} more'] if len(over) > 3 else []))
                L.append(f'- **{n}:** {parts}. ' + (f'The margin to bending for good is {down(min(r["margin_to_yield"] for r in over))}' + ('.' if min(r['margin_to_yield'] for r in over) >= 1 else ', so it bends for good.') if w else broken(over)) + (f' {ADVICE[h, k]}' if (h, k) in ADVICE else ''))
    return '\n'.join(L)


def real_edges(c, h):
    """some values at an edge are true ones. Then the margin beside the edge is too good"""
    q = sorted((r for r in c.get(h)['rows'] if r.get('edge_MPa') and r['edge_word'].startswith('real') and r['edge_MPa'] > r['allowed_MPa'] and r['margin'] >= 1), key=lambda r: r['allowed_MPa'] / r['edge_MPa'])
    names = DAILY | SPECIAL | ACCIDENT
    return ('A few of these values are true ones. With them more places are over the limit: ' + listed([f'{short(r["part"])} with {down(r["allowed_MPa"] / r["edge_MPa"], 2)} instead of {down(r["margin"], 2)} ({names.get(r["case"], r["case"])[0].lower() + names.get(r["case"], r["case"])[1:]})' for r in q]) + '. ') if q else ''


def trust(c):
    h = c.hands()[0]
    low = [q[0] for n in (DAILY, SPECIAL, ACCIDENT) for _, _, q in cases(c, h, n)]
    big = max(abs(r['other_mesh_percent']) for r in c.get(h)['rows'] if r['other_mesh_percent'])
    m = max((r for r in low if r['other_mesh_percent']), key=lambda r: abs(r['other_mesh_percent']))
    return (f'Good for finding the weak place, weaker for the exact value. We compared the stress with a second model that has blocks of another size. For the weakest parts the largest difference was {abs(m["other_mesh_percent"]):.0f} % ({short(m["part"])}), over all parts {big:.0f} %. Beside a sharp edge the calculated stress grows with finer blocks and is no true value. We leave the last {NEAR[h]} out and list it below. ' + real_edges(c, h) +
            'The strength of the printed plastic is a careful guess until somebody breaks test bars. Many screwed joints count as glued. Heat, wear, bad prints and a hit by a fast robot are not in it.')


def amount(v):
    """three digits are enough, and never a power of ten"""
    return f'{v:.0f}' if abs(v) >= 100 else f'{v:.3g}'


def tables(c):
    h = c.hands()[0]
    unit = lambda r: ' N m' if r['kind_of_stress'].endswith(', N m') else ' N' if r['kind_of_stress'].endswith(', N') else ' %' if r['kind_of_stress'].startswith('percent') else ' MPa'
    name = lambda k, r: LOAD.get((h, k), r['load'])
    rows = [(name(k, r), r['part'], re.sub(', N( m)?$', '', r['kind_of_stress']), '' if r['opening_mm'] is None else f'{r["opening_mm"]:g} mm', f'{amount(r["stress_MPa"])}{unit(r)}', f'{amount(r["allowed_MPa"])}{unit(r)}', down(r['margin'], 2))
            for n in (DAILY, SPECIAL, ACCIDENT) for k, _, q in cases(c, h, n) for i, r in enumerate(q) if i < 5 or r['margin'] < 1]
    out = [('All numbers of the charts, and every part that is over its limit', ['Load', 'Part', 'Stress', 'Open', 'Calculated', 'Allowed', 'Margin'], rows)]
    edge = sorted((r for r in c.get(h)['rows'] if r.get('edge_MPa') and r['edge_MPa'] > r['allowed_MPa']), key=lambda r: (not r['edge_word'].startswith('real'), -r['edge_MPa'] / r['allowed_MPa']))
    if edge:
        n = sum(r['edge_word'].startswith('real') for r in edge)
        out.append((f'Sharp edges: {len(edge)} values over the limit that the margin leaves out' + (f', {n} of them are real' if n else ''), ['Load', 'Part', 'Stress', 'At the edge', 'Allowed', 'Margin beside it', 'What it means'],
                    [(name(r['case'], r), r['part'], r['kind_of_stress'], f'{amount(r["edge_MPa"])} MPa', f'{amount(r["allowed_MPa"])} MPa', down(r['margin'], 2), 'real, about the same as beside it' if r['edge_word'].startswith('real') else 'no true value, grows with finer blocks') for r in edge]))
    return out


# ================================================================ pictures of the stress
SHOTS = {                                                              # file: the part that we show, the weak place, both in pixels, and the picture they belong to. For another picture the arrow is left out
    'rail': [dict(name='strength_rail_body', file='rail_side_100N_body.jpg', of='bbb41a1a3be1', case='side_100N', crop=(170, 90, 1030, 845), spot=(384, 463), word='weakest place', at=(640, 760), bigger=10,
                  title='100 N from the side: the corner of the jaw window', sub='Body of OLGA Rail, 140 mm open. Movement drawn {} times larger than it is.',
                  alt='Body of OLGA Rail with 100 N from the side. The stress is highest at the lower corner of the window for the jaw'),
             dict(name='strength_rail_finger', file='rail_one_finger_limit_finger62.jpg', of='28453bb0bdc6', case='one_finger_limit', crop=(300, 90, 900, 845), spot=(600, 350), word='weakest place', at=(690, 560), bigger=5,
                  title='One finger alone with full force: the thin blade', sub='Hard finger of 62 mm, 207 N at the tip. Movement drawn {} times larger than it is.',
                  alt='Hard finger that takes all the force alone. The stress is highest in the thin blade over the foot')],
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
        mark = im.copy()                                               # the white around the part becomes the color of the card
        for p in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)):
            if mark.getpixel(p) != (255, 0, 255):
                ImageDraw.floodfill(mark, p, (255, 0, 255), thresh=20)
        back = (np.asarray(mark) == (255, 0, 255)).all(axis=2)
        a = np.asarray(im).copy()
        a[back] = [int(T.surface[i:i + 2], 16) for i in (1, 3, 5)]
        w = 620
        im = Image.fromarray(a).resize((w, round(w * im.height / im.width)), Image.LANCZOS)
        a = np.asarray(im).astype(int)
        hot = (a[..., 0] > 200) & (a[..., 2] < 110) & (a[..., 0] - a[..., 2] > 90)
        a = np.asarray(im.quantize(64, dither=Image.Dither.NONE).convert('RGB')).copy()      # fewer colors, a small file
        a[hot] = (224, 112, 48)                                        # but never lose the small places that are over the limit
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


WAYS = (('grip', 'Grip, 50 N on each finger'), ('side', '50 N from the side, one finger'))


def give_charts(c):
    H = c.hands()
    words = '; '.join(f'{n}: ' + ', '.join(f'{HAND[h]} {give(c, h, w):.2g} mm' for h in H) for w, n in WAYS)
    side = max(H, key=lambda h: give(c, h, 'side') / give(c, h, 'grip'))
    f = give(c, side, 'side') / give(c, side, 'grip')
    two = sorted(H, key=lambda h: -give(c, h, 'side'))
    title = f'{HAND[two[0]]} gives way more than {HAND[two[1]]}' if len(H) == 2 and give(c, two[0], 'grip') > give(c, two[1], 'grip') else f'{HAND[side]} is about {f:.0f} times softer from the side' if f >= 1.95 else 'How far a fingertip gives way'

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
    hand('link', more=[('the run on the older parts', 'dev/simulation/fea/olga/results/link.md')]),
    Campaign(key='fingertip_give', question='How far does a fingertip give way?', data={h: [f'{V}olga/results/numbers_fea_{h}.json', f'{V}olga/results/{h}.json'] for h in ('rail', 'link')}, ready=ended,
             loaded='50 N on both fingertips in the grip direction, and 50 N on one fingertip from the side', settings='All parts together: finger, arms or jaw, bearings, body and foot. Without play. The worst opening counts',
             program='[link.py and rail.py](dev/simulation/fea/olga)', command=['python dev/simulation/fea/olga/rail.py', 'python dev/simulation/fea/olga/link.py'],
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
