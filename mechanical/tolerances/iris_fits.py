"""Tolerance stacks of OLGA Iris, the fits: bearings, steel cores, glue, ribs, soft sleeves, the crown on the body, screws, heights. And how often a hand needs work by hand. Calculated, nothing is measured.

    python iris_fits.py         writes results/iris_fits.csv, results/iris_fits_sizes.csv, results/iris_fits_work.csv (each place that needs work), results/iris_fits_hands.csv (how many places a hand has), results/iris_fits_*.png and iris_fits.md

States: as printed = no coupon, parts as they come. our pages today = after the coupon and with the build steps. with the old sizes = the same with the five sizes before 2 January 2027 (OLD in iris_drive.py).
The random hands are those of iris_drive.py: the same error has the same name and the same random number in both files."""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np                                                 # noqa: E402
import iris_drive as I                                             # noqa: E402
from stack import Stack, write_csv                                 # noqa: E402

P, PB, OUT, EST, n_, u_ = I.P, I.PB, I.OUT, I.EST, I.n_, I.u_
A, B, OLDER = I.A, I.B, 'with the old sizes'
N = 200_000
K3 = I.K3
ALL, SIZES, VAL = [], [], {}

# ---------------------------------------------------------------- limits, fixed before the calculation, with the reason
LIMIT = {'glue': (.02, .15), 'slide': (.02, .20), 'on': (0, .15), 'core': (0, .35), 'film': (0, .50), 'ribs': (.02, .35), 'tight': (.05, .60), 'room': (0, None), 'thread4': (4, None), 'thread6': (6, None), 'air': (.1, None), 'washer': (.4, 3.3), 'edge': (None, .30)}
WHY = {'glue': 'the film of glue that epoxy fills well, the same limit as for the small bearings of OLGA Link',
       'slide': 'below 0.02 the wave washer cannot push the bearing up, above 0.20 the fingertip gets 0.4 mm of play from this seat alone',
       'on': 'below 0 the part does not go into the bearing, above 0.15 it rattles in it',
       'core': 'below 0 the steel does not go in, above 0.35 it rattles until its two screws are tight',
       'film': 'below 0 the steel does not go in, up to 0.50 the epoxy fills the rest, the same limit as for the glued M4 sleeves of OLGA Link',
       'ribs': 'below 0.02 the arm does not go on by hand, above 0.35 it can stand 1.7 mm off at the fingertip',
       'tight': 'below 0.05 the soft sleeve comes off with the part, above 0.60 nobody can push it on',
       'room': 'below 0 it does not go together',
       'thread4': 'as long as the screw is thick', 'thread6': 'as long as the screw is thick',
       'air': 'turning parts must not rub',
       'washer': 'flat at 0.3, free at 3.56: between these it always presses, with 6 to 110 N',
       'edge': 'an edge of 0.3 mm can be seen and felt'}
RING_OD, RING_ID = (-.011, 0, 'normal', 'JTEKT table 7-3, class 0, 30 to 50'), (-.010, 0, 'normal', 'JTEKT table 7-3, class 0, 18 to 30')
RING_OD2, RING_ID2 = (-.009, 0, 'normal', 'JTEKT table 7-3, class 0, 18 to 30'), (-.008, 0, 'normal', 'JTEKT table 7-3, class 0, 10 to 18')
HEX = (-.22, 0, 'normal', 'ISO 4032, width across flats 10, class A: 9.78 to 10.00')
FREE_FIRST = 1.70                                                   # mm, free height of the washer of the first buy list (McMaster 9714K17, product page): a higher room leaves it loose
WASHER = lambda h: 66.7 + (1.57 - h) * 35.0                         # N at the height h, Smalley SSB-0095: 66.7 N at 1.57, 35 N/mm


def keep(s, state, why, name=None):
    old = I.ALL, I.SIZES, I.VAL
    I.ALL, I.SIZES, I.VAL = ALL, SIZES, VAL
    r = I.keep(s, state, name, WHY[why])
    I.ALL, I.SIZES, I.VAL = old
    return r


def proc(state, kind):
    raw = {'hole': 'print_hole_raw', 'size': 'print_xy_raw', 'slot': 'print_slot_raw', 'open': 'print_slot_raw'}
    tuned = {'hole': 'print_hole_tuned', 'size': 'print_xy_tuned', 'slot': 'print_slot_tuned', 'open': 'print_slot_open_tuned'}
    return (raw if state == A else tuned)[kind]


def drawn(state):
    """the five sizes that were changed on 2 January 2027"""
    return I.OLD if state == OLDER else I.NOW


def fits():
    for st in (A, B, OLDER):
        q = drawn(st)
        k = 'front'
        s = Stack('Big bearing 6805 in the crown, gap for the glue', LIMIT['glue'], samples=N)
        s.add(f'bore for the big bearing, {k}', q['top'], proc(st, 'hole')).add(f'ring of the big bearing, outside, {k}', 37.0, RING_OD, gain=-1)
        keep(s, st, 'glue')
        s = Stack('Small bearing 6802 in the body, it has to slide', LIMIT['slide'], samples=N)
        s.add(f'bore for the small bearing, {k}', q['seat'], proc(st, 'hole')).add(f'ring of the small bearing, outside, {k}', 24.0, RING_OD2, gain=-1)
        keep(s, st, 'slide')
        s = Stack('Neck of the arm in the big bearing', LIMIT['on'], samples=N)
        s.add(f'ring of the big bearing, inside, {k}', 25.0, RING_ID).add(f'neck of the arm, {k}', q['neck'], proc(st, 'size'), gain=-1)
        keep(s, st, 'on')
        s = Stack('Lower end of the sector in the small bearing', LIMIT['on'], samples=N)
        s.add(f'ring of the small bearing, inside, {k}', 15.0, RING_ID2).add(f'lower end of the sector, {k}', q['shaft'], proc(st, 'size'), gain=-1)
        keep(s, st, 'on')
        s = Stack('Steel core of a pivot in its hexagon pocket', LIMIT['core'], samples=N)
        s.add(f'pocket for the steel core, arm, {k}', P.CORE['af'] + P.CORE['play'], proc(st, 'slot')).add(f'steel core across flats, arm, {k}', P.CORE['af'], HEX, gain=-1)
        keep(s, st, 'core')
        s = Stack('Steel core of a finger in the socket of its arm, gap for the glue', LIMIT['film'], samples=N)
        s.add(f'socket for the steel core, finger, {k}', P.CORE['af'] + P.CORE['play'], proc(st, 'slot')).add(f'steel core across flats, finger, {k}', P.CORE['af'], HEX, gain=-1)
        keep(s, st, 'film')
        s = Stack('Ribs of the arm in the grooves of the sector', LIMIT['ribs'], samples=N)
        s.add(f'grooves of the sector, {k}', P.KEY['w'] + 2 * P.KEY['play'], proc(st, 'open')).add(f'ribs of the arm, {k}', P.KEY['w'], proc(st, 'size'), gain=-1)
        keep(s, st, 'ribs')
        s = Stack('Soft sleeve on its steel core, stretched by', LIMIT['tight'], samples=N)
        s.add(f'steel core across flats, finger, {k}', P.CORE['af'], HEX).add(f'hexagon hole of the soft sleeve, {k}', P.CORE['af'] - q['tight'], 'tpu_all', gain=-1)
        keep(s, st, 'tight')
    for st in (A, B):
        how = I.STATES[st]
        for name, what in (('Three noses of the crown in their holes, room that is left', lambda h: h.nose_room), ('Four M3 of the motor unit find their inserts, room that is left', lambda h: h.m3_room)):
            s = I.errors(Stack(name, LIMIT['room'], samples=N), how)
            s.chain(lambda d, what=what, how=how: I.many(lambda x: what(I.Hand(x, how | dict(centered=False, gauge=False), (80.0,))), {k: np.atleast_1d(v) for k, v in d.items()}))
            keep(s, st, 'room')
        s = I.errors(Stack('Edge at the outside, crown beside the body', LIMIT['edge'], samples=N), how)
        s.add('outside of the crown', 0, 'print_face_raw' if st == A else 'print_face_tuned').add('outside of the body', 0, 'print_face_raw' if st == A else 'print_face_tuned')
        s.chain(lambda d, how=how: I.many(lambda x: np.hypot(*np.moveaxis(I.Hand(x, how | dict(centered=False, gauge=False), (80.0,)).crown, -1, 0)) + np.abs(x['outside of the crown'] - x['outside of the body']), {k: np.atleast_1d(v) for k, v in d.items()}))
        keep(s, st, 'edge')


def heights():
    """chains along the axis of one pivot. All printed parts lie with their top face on the bed"""
    s = Stack('Height left for the wave washer', LIMIT['washer'], samples=N)
    s.add('body, seam to the ledge', PB.SEAM - P.LEDGE, 'print_height_tall').add('crown, seam to the lip over the bearing', P.TOP_BRG[1] - PB.SEAM, 'print_height_tall')
    s.add('big bearing, width', 7.0, 'bearing_width', gain=-1).add('sector, its top to the shoulder over the small bearing', P.SEC_Z[1] - P.LOW_BRG[1], 'print_height_tall', gain=-1).add('small bearing, width', 5.0, 'bearing_width', gain=-1)
    keep(s, B, 'washer')
    s = Stack('Steel core in a pivot, air at its ends', LIMIT['room'], samples=N)
    s.add('sector, its top to the floor of the pocket', P.SEC_Z[1] - (P.PIVOT_Z - P.CORE['gap']), 'print_height_tall').add('big bearing, width', 7.0, 'bearing_width')
    s.add('arm, shoulder on the bearing to the roof of the pocket', P.PIVOT_Z + P.CORE['l'] + P.CORE['gap'] - P.TOP_BRG[1], 'print_height_tuned').add('steel core, length', P.CORE['l'], n_(.3, 'DIN ISO 2768-1 m, named in the data sheet of the maker'), gain=-1)
    keep(s, B, 'room')
    s = Stack('Air between an arm and the crown', LIMIT['air'], samples=N)
    s.add('arm, shoulder on the bearing to its lower face', P.ARM_Z[0] - P.TOP_BRG[1], 'print_height_own').add('crown, lip over the bearing', P.CROWN_Z - P.TOP_BRG[1], 'print_height_tuned', gain=-1)
    s.add('arm leans down at its end', 0, (0, .25, 'skewed', 'iris_drive.py: both bearing seats off their places, 45 from the pivot'), gain=-1)
    keep(s, B, 'air')
    s = Stack('Air between a sector and the body', LIMIT['air'], samples=N)
    s.add('crown, seam to the lip over the bearing', P.TOP_BRG[1] - PB.SEAM, 'print_height_tall').add('big bearing, width', 7.0, 'bearing_width', gain=-1).add('sector, height of its teeth', P.SEC_Z[1] - P.SEC_Z[0], 'print_height_tuned', gain=-1)
    s.add('sector leans', 0, (0, .15, 'skewed', 'the same, 33 from the pivot'), gain=-1).add('top face of the body not flat', 0, 'print_flat_60', gain=-1)
    keep(s, B, 'air')
    s = Stack('M4 x 35 of the crown, length of thread in its insert', LIMIT['thread4'], samples=N)
    s.add('screw', 35.0, 'screw_length_40_50').add('head under the top of the crown', .1, n_(.2, '`csk_width` and `csk_head_m3`'), gain=1).add('crown and body, top to the insert', PB.TOP - PB.INSERT_Z, 'print_height_tall', gain=-1)
    s.add('insert melted too deep', 0, (0, .3, 'uniform', EST + 'the cone of the hole stops the tip of the iron'), gain=-1)
    keep(s, B, 'thread4')
    s = Stack('M6 x 12 in a steel core, length of thread', LIMIT['thread6'], samples=N)
    s.add('screw', 12.0, 'screw_length_12_16').add('head under the surface', .1, n_(.2, '`csk_width`'), gain=1).add('plastic under the head, to the roof of the pocket', P.ARM_Z[1] - (P.PIVOT_Z + P.CORE['l'] + P.CORE['gap']), 'print_height_tuned', gain=-1).add('air at the end of the core', P.CORE['gap'], n_(.25, 'the stack above'), gain=-1)
    keep(s, B, 'thread6')


# ================================================================ how often a hand needs work by hand
def work(state):
    """reason -> (hands, places) true where work is needed"""
    q = drawn(state)
    how = I.STATES[B if state == OLDER else state] | dict(fits=q)
    d = I.sample(how, N)
    s = Stack('more', (None, None), samples=N)
    names = []
    for k in K3:
        for a, row, n in ((f'pocket for the steel core, arm, {k}', proc(state, 'slot'), 10.1), (f'pocket for the steel core, sector, {k}', proc(state, 'slot'), 10.1), (f'socket for the steel core, finger, {k}', proc(state, 'slot'), 10.1), (f'steel core across flats, arm, {k}', HEX, 10.0), (f'steel core across flats, sector, {k}', HEX, 10.0),
                          (f'steel core across flats, finger, {k}', HEX, 10.0), (f'hexagon hole of the soft sleeve, {k}', 'tpu_all', 10.0 - q['tight']), (f'ring of the big bearing, outside, {k}', RING_OD, 37.0), (f'ring of the small bearing, outside, {k}', RING_OD2, 24.0),
                          (f'ring of the big bearing, inside, {k}', RING_ID, 25.0), (f'ring of the small bearing, inside, {k}', RING_ID2, 15.0)):
            s.add(a, n, row)
            names.append(a)
    box = {}
    s.chain(lambda e: (box.update(e) if np.shape(e[names[0]]) == (N,) else None, np.asarray(e[names[0]], float))[1])
    s.result
    d |= box
    col = lambda n: np.stack([d[n.format(k)] for k in K3], -1)
    tight = I.many(lambda x: (lambda h: (h.backlash().min(-2) - h.uneven).min(-1))(I.Hand(x, how, I.STROKE)), d) < 0
    rooms = I.many(lambda x: (lambda h: np.stack([h.nose_room, h.m3_room], -1))(I.Hand(x, how | dict(centered=False), (80.0,))), d)
    return {'Neck of an arm too thick for its bearing': col('ring of the big bearing, inside, {}') - col('neck of the arm, {}') < 0,
            'Lower end of a sector too thick for its bearing': col('ring of the small bearing, inside, {}') - col('lower end of the sector, {}') < 0,
            'Seat in the crown too small for its bearing': col('bore for the big bearing, {}') - col('ring of the big bearing, outside, {}') < .02,
            'Seat in the body too small for its bearing': col('bore for the small bearing, {}') - col('ring of the small bearing, outside, {}') < .02,
            'Pocket of a pivot too small for its steel core': np.concatenate([col('pocket for the steel core, arm, {}') - col('steel core across flats, arm, {}'), col('pocket for the steel core, sector, {}') - col('steel core across flats, sector, {}')], -1) < 0,
            'Socket of an arm too small for the steel core of its finger': col('socket for the steel core, finger, {}') - col('steel core across flats, finger, {}') < 0,
            'Ribs of an arm too thick for the grooves': col('grooves of the sector, {}') - col('ribs of the arm, {}') < .02,
            'Soft sleeve sits loose': col('steel core across flats, finger, {}') - col('hexagon hole of the soft sleeve, {}') < .05,
            'Crown does not go on its three noses': rooms[:, :1] < 0,
            'The four M3 of the motor unit do not all find their inserts': rooms[:, 1:] < 0,
            'The teeth jam at one place': tight[:, None]}


HELP = {'Neck of an arm too thick for its bearing': 'sand it until the bearing slides on by hand',
        'Lower end of a sector too thick for its bearing': 'sand it until the bearing slides on by hand',
        'Seat in the crown too small for its bearing': 'scrape or sand the bore',
        'Seat in the body too small for its bearing': 'scrape or sand the bore until the bearing drops in',
        'Pocket of a pivot too small for its steel core': 'file the six flats, or warm the steel a little and press it in',
        'Socket of an arm too small for the steel core of its finger': 'file the six flats until the steel goes in by hand, with room for the glue',
        'Ribs of an arm too thick for the grooves': 'scrape the sides of the ribs',
        'Soft sleeve sits loose': 'print it again with a smaller hole',
        'Crown does not go on its three noses': 'file the noses',
        'The four M3 of the motor unit do not all find their inserts': 'widen one hole of the plate to 3.8',
        'The teeth jam at one place': 'find the tooth with a marker, file it'}


def summary():
    """for each state: reason -> (hands of 100, places of 100), and how many places one hand has"""
    out = {}
    for st in (A, B, OLDER):
        w = work(st)
        n = sum(v.sum(-1) for v in w.values())
        out[st] = dict(reasons={k: (100 * float(v.any(-1).mean()), 100 * float(v.mean()), v.shape[-1]) for k, v in w.items()}, none=100 * float((n == 0).mean()), places=[float(x) for x in np.percentile(n, (5, 50, 95))], mean=float(n.mean()))
    return out


def picture(W):
    """of 100 hands so many need this work, before and after the coupon"""
    fig = I.figure(8, 7.2, 'The coupon saves most of the sanding, but not all', 'Hands of 100 in which at least one of these places needs sanding, filing or a new print.\nCalculated, nothing is measured.')
    ax = fig.add_axes([.47, .03, .47, .79])
    names = sorted((k for k in W[B]['reasons'] if max(W[st]['reasons'][k][0] for st in (A, B)) >= 1), key=lambda k: -W[B]['reasons'][k][0])[:9]        # the worst one after the coupon on top
    for i, k in enumerate(names):
        y = -i
        for j, (st, col) in enumerate(((A, I.LIGHT), (B, I.BLUE))):
            v = W[st]['reasons'][k][0]
            ax.barh(y + .19 - .38 * j, v, .34, color=col)
            ax.text(v + 1.5, y + .19 - .38 * j, I.share(v), va='center', fontsize=11, color=I.INK)
        ax.text(-3, y, re.sub(r' (for its (?:steel|bearing)|for the (?:steel|grooves)|on its three|do not all find)', r'\n\1', k), ha='right', va='center', fontsize=11, color=I.INK)
    ax.set_xlim(0, 112), ax.set_ylim(-len(names) + .4, .6)
    ax.axis('off')
    for x, t, col in ((.47, 'straight from the printer', I.LIGHT), (.75, 'after the coupon', I.BLUE)):
        fig.text(x, .845, '\u25a0', fontsize=13, color=col, va='center')
        fig.text(x + .024, .845, t, fontsize=11, color=I.INK, va='center')
    fig.savefig(os.path.join(OUT, 'iris_fits_work.png'), dpi=130)


def page(W):
    q = {(x['stack'], x['state']): x for x in ALL}
    f2, span, share, D, O = I.f2, I.span, I.share, I.NOW, I.OLD
    ins = lambda n, st: share(100 - q[n, st]['below_percent'])
    out = lambda n, st: share(q[n, st]['below_percent'])
    names = {'glue': 'Big bearing 6805 in the crown, gap for the glue', 'slide': 'Small bearing 6802 in the body, it has to slide', 'neck': 'Neck of the arm in the big bearing', 'end': 'Lower end of the sector in the small bearing', 'core': 'Steel core of a pivot in its hexagon pocket', 'film': 'Steel core of a finger in the socket of its arm, gap for the glue', 'ribs': 'Ribs of the arm in the grooves of the sector', 'soft': 'Soft sleeve on its steel core, stretched by'}
    room = P.CORE['af'] + P.CORE['play']
    now = {'glue': f"{D['top']:.2f} for 37", 'slide': f"{D['seat']:.2f} for 24", 'neck': f"{D['neck']:.2f} for 25", 'end': f"{D['shaft']:.2f} for 15", 'core': f'{room:.1f} for 10', 'film': f'{room:.1f} for 10', 'ribs': f"{P.KEY['w']:.1f} in {P.KEY['w'] + 2 * P.KEY['play']:.1f}", 'soft': f"{10 - D['tight']:.1f} for 10"}
    rows = '\n'.join(f'| {names[k]} | {now[k]} | {ins(names[k], A)} | {ins(names[k], B)} |' for k in names)
    R = lambda st, k: W[st]['reasons'][k]
    work_ = '\n'.join(f'| {k} | {v[2]} | {share(R(A, k)[0])} | {share(v[0])} | {HELP[k]} |' for k, v in W[B]['reasons'].items())
    places = lambda n: f'{n:.0f} place' + ('' if round(n) == 1 else 's')
    wash = VAL['Height left for the wave washer', B]
    N_ = WASHER(wash)
    edge, nose, m4, core, film, arm, sec = (q[n, B] for n in ('Edge at the outside, crown beside the body', 'Three noses of the crown in their holes, room that is left', 'M4 x 35 of the crown, length of thread in its insert', 'Steel core in a pivot, air at its ends', names['film'], 'Air between an arm and the crown', 'Air between a sector and the body'))
    with open(os.path.join(OUT, 'iris_drive_steps.csv'), encoding='utf-8-sig') as h:
        play = {r['name'].split(':')[0]: float(r['play_p50']) for r in csv.DictReader(h)}
    before, after = play['the same, and every arm pushed outward'], play['the same, and more air at the bearings']
    limits = '\n'.join(f'| {n} | {LIMIT[k][0] if LIMIT[k][0] is not None else ""}{" to " if None not in LIMIT[k] else ""}{LIMIT[k][1] if LIMIT[k][1] is not None else ""}{" or more" if LIMIT[k][1] is None else " or less" if LIMIT[k][0] is None else ""} | {WHY[k]} |' for n, k in (
        ('Gap for the glue of a 6805', 'glue'), ('Gap of a 6802 in the body', 'slide'), ('Neck or lower end in its bearing', 'on'), ('Steel core of a pivot in its pocket', 'core'), ('Gap for the glue of a steel core in its arm', 'film'), ('Ribs in their grooves', 'ribs'), ('Soft sleeve, stretched by', 'tight'), ('Noses, screws, ends of the cores', 'room'), ('Height for the wave washer', 'washer'), ('Air between parts that turn', 'air'), ('Edge at the outside', 'edge'), ('Thread in an M4 insert', 'thread4')))
    text = f"""# OLGA Iris, the fits: what goes together and what does not

> **Status: calculated.** Nothing is measured yet. The limits of each part come from [process.json](process.json), most limits of printed parts are our estimate.

This page looks at every place of the Iris where a bought part sits in a print or two prints go into each other. It says how often that fits straight from the printer, how often after the test coupon, and how much work by hand is left. All numbers come from [iris_fits.py](iris_fits.py) with {N:,} random hands, the same hands as in [iris_drive.md](iris_drive.md). A typical hand is the one in the middle: half of the hands are better, half are worse. Sizes in mm, forces in N.

## In short

1. Print the coupon first. Straight from the printer {ins(names['glue'], A)} of 100 seats take a big bearing and {ins(names['slide'], A)} of 100 a small one. After the coupon it is {ins(names['glue'], B)} and {ins(names['slide'], B)}.
2. Keep sandpaper and a file ready also after the coupon. {share(W[B]['none'])} of 100 hands need no work at all. A typical hand has {places(W[B]['places'][1])} to sand or to print again, and 95 of 100 have {W[B]['places'][2]:.0f} or fewer.
3. The lower end of the sector needs sandpaper most often. {out(names['end'], B)} of 100 are too thick for their bearing, that is at least one in {share(W[B]['reasons']['Lower end of a sector too thick for its bearing'][0])} of 100 hands.
4. The steel core of each finger is glued into its arm. In a typical arm the gap is {f2(film['p50'])} across two flats, so the glue is {f2(film['p50'] / 2)} thick on each side. Straight from the printer {out(names['film'], A)} of 100 sockets are too small for the steel, after the coupon {out(names['film'], B)}.
5. The crown goes on the body. In {share(nose['outside_percent'])} of 100 hands a nose has to be filed. The edge that one sees at the seam is {f2(edge['p50'])} in a typical hand and {f2(edge['p95'])} or less in 95 of 100.
6. The wave washer presses in every hand. It gets {span(float(np.percentile(wash, .135)), float(np.percentile(wash, 99.865)))} of height and lifts each arm with {np.percentile(N_, .135):.0f} to {np.percentile(N_, 99.865):.0f} N.

![Of 100 hands, what does not fit](results/iris_fits_work.png)

## Bearing seats, sleeves and cores

How many of 100 single parts go together as they should. Too loose is not counted here, it shows as play in [iris_drive.md](iris_drive.md).

| Place | Drawn | Straight from the printer | After the coupon |
|---|---|---|---|
{rows}

The coupon helps where the printer makes the same error every time: holes come out 0.2 too small, and the setting of the slicer takes that away. What is left changes from part to part. So a size in the middle of its limits is worth more than a better printer.

### Five sizes were changed on 2 January 2027

They lay too close to one of their limits. The seat of the big bearing went from {O['top']:.2f} to {D['top']:.2f}, the seat of the small one from {O['seat']:.2f} to {D['seat']:.2f}, the neck of the arm from {O['neck']:.2f} to {D['neck']:.2f}, the lower end of the sector from {O['shaft']:.2f} to {D['shaft']:.2f}, and the hole of the soft sleeve from {10 - O['tight']:.1f} to {10 - D['tight']:.1f} across flats. With the old sizes a typical hand had {places(W[OLDER]['places'][1])} to work on after the coupon, now it has {W[B]['places'][1]:.0f}. Hands with nothing to do went from {share(W[OLDER]['none'])} to {share(W[B]['none'])} of 100. In return the play at the fingertip of a typical hand went from {f2(before)} to {f2(after)}, because the sector sits in its small bearing with more air. The big bearing is glued and the M6 clamps the neck, so more air costs nothing there.

On the same day the build guide got the film of epoxy for the steel core of each finger. Without it the plastic of the arm bends before the steel helps, and then a grip of many hours is over our limit ([strength of OLGA Iris](../../dev/simulation/fea/olga/results/iris.md)).

## How often a hand needs work by hand

| What does not fit | Places in a hand | Hands straight from the printer, of 100 | After the coupon, of 100 | What to do |
|---|---|---|---|---|
{work_}
| Hands with nothing to do |  | {share(W[A]['none'])} | {share(W[B]['none'])} |  |

## Heights

All four printed parts of a pivot lie with their top face on the bed, so the first layer does not change the chain of heights.

The drawing leaves 1.40 for the wave washer. Bearings are never wider than their size and tall prints come out a little too tall, so a typical hand has {np.median(wash):.2f}. The washer in the buy list (Smalley SSB-0095, free height 3.56, 66.7 N at 1.57) presses in every hand. The washer of the first buy list is only {FREE_FIRST:.2f} high when it is free: {share(100 * float((wash > FREE_FIRST).mean()))} of 100 pivots would have had no spring force at all. So do not buy a flat one as a replacement.

Above and below the steel core of a pivot there is {span(core['usual_lo'], core['usual_hi'])} of air in all. So its two M6 press on the plastic and hold arm, bearing and sector together. Between arm and crown there is {span(arm['usual_lo'], arm['usual_hi'])} of air, between sector and body {span(sec['usual_lo'], sec['usual_hi'])}: nothing rubs. {m4['usual_lo']:.1f} to {m4['usual_hi']:.1f} of thread sit in each M4 insert of the crown.

## Limits

They were fixed before the calculation.

| Question | Limit | Why |
|---|---|---|
{limits}

## All stacks

"Usual" holds 99.7 of 100 parts or hands. "Outside" is the share outside the need, too tight and too loose together.

{I.table(ALL, (A, B)).replace(', front ', ' ')}

## What we do not know

- How much a printed PET-CF bore differs from hole to hole on the same plate. We count -0.15 to +0.10 after the coupon, from a printer of the same class and another fiber filled plastic.
- How round the printed necks are. A seam or an oval of 0.1 would make more of them too thick than counted here.
- The soft sleeve: a print service gives +/-0.5 for TPU 95A, we count +/-0.30.
- How well the glue fills the socket of an arm. Where a bubble stays, the steel can tilt until it touches the plastic, and the arm is weaker there ([strength of OLGA Iris](../../dev/simulation/fea/olga/results/iris.md)).
"""
    with open(os.path.join(HERE, 'iris_fits.md'), 'w', encoding='utf-8', newline='\n') as h:
        h.write(text)


def main(n=N):
    global N
    N = I.N = n
    os.makedirs(OUT, exist_ok=True)
    fits(), heights()
    W = summary()
    write_csv(os.path.join(OUT, 'iris_fits.csv'), ALL)
    write_csv(os.path.join(OUT, 'iris_fits_sizes.csv'), SIZES)
    write_csv(os.path.join(OUT, 'iris_fits_work.csv'), [dict(state=st, reason=k, places=v[2], hands_percent=round(v[0], 3), places_percent=round(v[1], 3), what_to_do=HELP[k]) for st in W for k, v in W[st]['reasons'].items()])
    write_csv(os.path.join(OUT, 'iris_fits_hands.csv'), [dict(state=st, nothing_to_do_percent=round(W[st]['none'], 3), places_mean=round(W[st]['mean'], 2), **{f'places_p{p}': v for p, v in zip((5, 50, 95), W[st]['places'])}) for st in W])
    picture(W)
    page(W)
    return W


if __name__ == '__main__':
    import time
    t0 = time.time()
    W = main(20_000 if sys.argv[1:] == ['quick'] else N)
    for q in ALL:
        print(f"{q['state'][:16]:16s} {q['stack'][:66]:66s} {q['need'][:14]:14s} n {q['nominal']:7.3f} u {q['usual_lo']:7.3f} {q['usual_hi']:7.3f} half {q['p50']:6.3f} below {q['below_percent']:6.2f} above {q['above_percent']:6.2f} {q['contributors'][:60]}")
    for st in W:
        print(st, round(W[st]['none'], 1), W[st]['places'], round(W[st]['mean'], 2), {k[:30]: (round(v[0], 1), round(v[1], 1)) for k, v in W[st]['reasons'].items()})
    print(round(time.time() - t0), 's')
