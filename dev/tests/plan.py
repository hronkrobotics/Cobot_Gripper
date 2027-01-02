"""Makes the sheets to fill in, in random order, and keeps the calculated values in the protocols up to date.

    python plan.py rail                     fresh sheets in data/rail/  (also link and iris). Never overwrites a sheet
    python plan.py link T08 T11             only these tests
    python plan.py rail seed=7 to=folder    another random order, another folder
    python plan.py repeats 0.03 0.05        how many repeats to see a difference of 0.05 when readings scatter by 0.03
    python plan.py text                     writes the values of expected.json and the repeats into protocols/*.md (update_expected.py does this, too)

A sheet is a CSV file. The lines with # on top say which test, which gripper and that the data is measured. Leave them in.
"""
import csv
import glob
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED = json.load(open(os.path.join(HERE, 'expected.json'), encoding='utf8'))
GRIPPERS = ('rail', 'link', 'iris')
LIMITS = EXPECTED['limits']
OPENINGS_BLOCK = (40, 75, 120)                                        # Force Block alone, with Spacer 35, with Spacer 80
FORCES = (10, 20, 35, 50, 65, 80)                                      # N. "from above" starts 20 N higher, and the gripper takes 100 N at most
ROUND_BLOCKS = (50, 80)                                                # Force Block with Round Half 50, with Round Half 80. For OLGA Iris
FORCES_IRIS = (5, 10, 15, 20, 25)                                      # N. The firmware gives OLGA Iris about 25 N at 50 mm, so nothing comes down to 25 N from above
TUBES = (20, 40, 60, 80, 100)                                          # mm, T25: the tubes of the simulation
ROW = (55, 55, 40, 40, 25, 25)                                         # mm, T25: six tubes in a row, taken from the big end
PARTS, PULLS = ('1 one grip', '2 row of six', '3 pull'), ('from the side', 'straight down')
HOUSEHOLD = ('battery_AA', 'marker_pen', 'bolt_M12x60', 'soap_bar', 'card_deck', 'paper_tube', 'tennis_ball', 'drink_can', 'rice_bag_500g', 'spoon')
STAGES = ('weak springs, no power', 'all springs, plug pulled', 'all springs, supply switched off')
CYCLES = (0, 1000, 3000, 10000, 30000, 100000)

# How many repeats: kind, repeats planned, guessed scatter of one reading (standard deviation), difference that matters, unit
#   mean = compare one mean with a fixed number, two = compare two means, rate = share of failures
REPEATS = {
    'T03': ('mean', 5, .15, .3, 'of the value'), 'T04': ('mean', 4, .02, .05, 'N m'), 'T06': ('mean', 5, .05, .1, 's'),
    'T08': ('mean', 6, .012, .02, 'mm'), 'T09': ('mean', 4, .02, .05, 'mm'), 'T10': ('spread', 10, None, None, ''),
    'T11': ('mean', 4, 2.0, 5.0, 'N'), 'T12': ('two', 6, 2.0, 4.0, 'N'), 'T13': ('mean', 4, .03, .1, 's'), 'T14': ('mean', 6, 2.5, 4.0, 'N'),
    'T15': ('two', 16, .10, .11, 'on a log scale, that is 11 %'), 'T16': ('mean', 5, 2.5, 5.0, 'N'), 'T18': ('rate', 300, None, None, 'strokes'),
    'T19': ('mean', 5, .02, .04, 'mm'), 'T20': ('two', 12, .08, .10, 'of the parts'), 'T21': ('two', 5, .012, .03, 'mm'),
    'T22': ('mean', 10, 4.0, 5.0, 'MPa'), 'T23': ('mean', 8, 80, 100, 'N'), 'T24': ('mean', 5, .01, .02, 'mm'), 'T25': ('two', 15, .7, 2.0, 'mm')}


def need(kind, s, d, power=0.8, alpha=0.05):
    """smallest number of repeats that shows a difference d with 80 % chance when single readings scatter by s (t test)"""
    from scipy import stats
    for n in range(2, 2000):
        df, nc = (n - 1, d / s * math.sqrt(n)) if kind == 'mean' else (2 * n - 2, d / s * math.sqrt(n / 2))
        t = stats.t.ppf(1 - alpha / 2, df)
        if 1 - stats.nct.cdf(t, df, nc) + stats.nct.cdf(-t, df, nc) >= power:
            return n
    return 2000


def repeats_line(test):
    kind, n, s, d, unit = REPEATS[test]
    if kind == 'rate':
        return f'{n} {unit} in all. With no failure in {n} the true rate is below {100 * (1 - .05 ** (1 / n)):.0f} % (95 % sure). With 50 it would only be below 6 %.'
    if kind == 'spread':
        return f'{n} for each target and direction, 60 in all. A spread needs many readings: from 60 it is known to about 20 %, from 3 the true one could be six times as large.'
    m = need(kind, s, d)
    if test == 'T25':                                                      # 38 points: two fingers against three in the simulation. 21 points: scatter of the share from one row of six to the next, there too
        return (f'15 grips with the tube 4 mm off across the line of two fingers, 6 rows of six tubes. A hand with two fingers should leave the tube at 4 mm and OLGA Iris at 0. To tell them apart at {d:g} mm when single readings '
                f'scatter by {s:g} mm, {m} grips with each hand are enough. In the row test the share of tubes near their mark differs by 38 points and scatters by 21 points from row to row: that takes {need("two", 21, 38)} rows with each hand '
                f'(80 % chance to see it).')
    more = {'T16': ' For the part that must not fall 30 tries: with no drop in 30 the true rate is below 10 % (95 % sure).', 'T15': ' OLGA Iris has one kind of finger, so nothing is compared: 8 pulls for each material.'}.get(test, '')
    each = 'for each side of the comparison' if kind == 'two' else 'for each setting'
    return f'{n} {each}. If single readings scatter by {s:g} and a difference of {d:g} {unit} matters, {m} are needed (80 % chance to see it).{more}'


# ---------------------------------------------------------------- the sheets: (file name, columns, rows, block columns)
def runs(rng, blocks, inside):
    """blocks stay together (refitting takes time), their order and the order inside are random"""
    blocks, out = list(blocks), []
    rng.shuffle(blocks)
    for b in blocks:
        q = [dict(b, **i) for i in inside]
        rng.shuffle(q)
        out += q
    return out


def grid(**k):
    out = [{}]
    for n, vals in k.items():
        out = [dict(o, **{n: v}) for o in out for v in vals]
    return out


def checklist(test):
    def make(g, rng):
        return [dict(item=c['item'], how=c['how'], unit=c['unit'], low=c['low'], high=c['high']) for c in EXPECTED['checks'][test] if c.get('only', g) == g and c.get('not_for') != g]
    return ['item', 'how', 'unit', 'low', 'high'], ['reading', 'note'], make


def pick_rounds(g, rng):
    """2 x 2 x 2 plan, three rounds. Each round holds all 8 settings in a new random order"""
    out = []
    for r in (1, 2, 3):
        out += [dict(q, round=r) for q in runs(rng, [{}], grid(finger=('hard', 'soft'), pad=('plain', 'rubber'), speed=('slow', 'fast')))]
    return out


def brake_steps(g, rng):
    """not in random order: the weak springs come first, the strong ones only when the weak ones have closed slowly"""
    a = LIMITS['cut_from_mm'][g]
    return [dict(stage=s, repeat=i, from_mm=o) for s, o in ((STAGES[0], LIMITS['weak_from_mm'][g]), (STAGES[1], a), (STAGES[2], a)) for i in range(1, 6)]


def tube_rows(g, rng):
    """T25. Part 1: 5 tubes x 7 places x 3. Part 2: six rows of six tubes. Each tube stands up to 6 mm beside its mark, the 36 places cover the disc evenly, as the camera errors of the simulation do. Part 3: ten pulls"""
    places = [dict(put_along_mm=0, put_across_mm=0)] + [dict(put_along_mm=e * (w == 'along'), put_across_mm=e * (w == 'across')) for w in ('along', 'across') for e in (4, 8, 12)]
    out = [dict(q, part=PARTS[0]) for q in runs(rng, [dict(tube_mm=d) for d in TUBES for _ in range(3)], places)]
    half = lambda v: round(2 * v) / 2 + 0.0                                # to half a millimeter. + 0.0 makes 0 out of -0
    disc = [(6 * math.sqrt((i + .5) / 36), math.radians(137.508 * i)) for i in range(36)]
    rng.shuffle(disc)
    out += [dict(part=PARTS[1], row=1 + i // 6, tube_mm=ROW[i % 6], put_along_mm=half(r * math.cos(a)), put_across_mm=half(r * math.sin(a))) for i, (r, a) in enumerate(disc)]
    return out + [dict(q, part=PARTS[2], tube_mm=40) for q in runs(rng, [{}], grid(pull=PULLS, repeat=range(5)))]


SHEETS = {
    'T01': ('T01_before_power', *checklist('T01')),
    'T02': ('T02_motor_alone', *checklist('T02')),
    'T03': ('T03_signal_noise', ['state', 'repeat'], ['std_current_A', 'std_speed_rad_s', 'log_file', 'note'], lambda g, r: runs(r, [{}], grid(state=('still, motor off', 'still, holding', 'moving 10 mm/s'), repeat=range(1, 6)))),
    'T04': ('T04_motor_torque', ['command_Nm', 'way', 'lever_mm'], ['scale_g', 'motor_A', 'supply_A', 'note'],
            lambda g, r: runs(r, [{}], [dict(q, lever_mm=100) for q in grid(command_Nm=(.25, .5, 1.0, 1.5, 2.0), way=('up', 'down'), repeat=(1, 2))])),
    'T05': ('T05_board_on_bench', *checklist('T05')),
    'T06': ('T06_brake_without_power', ['stage', 'repeat', 'from_mm'], ['shut_s', 'note'], brake_steps),
    'T07': ('T07_first_run_and_size', *checklist('T07')),
    'T08': ('T08_play', ['finger', 'opening_mm', 'repeat'], ['at_minus5N_mm', 'at_minus2N_mm', 'at_plus2N_mm', 'at_plus5N_mm', 'note'],
            lambda g, r: runs(r, grid(finger=('left', 'right'), opening_mm=(10, 70, 130)), grid(repeat=range(1, 7)))),
    'T09': ('T09_stiffness', ['finger', 'opening_mm', 'repeat'], ['at_0N_mm', 'at_10N_mm', 'at_20N_mm', 'at_30N_mm', 'at_40N_mm', 'at_50N_mm', 'back_at_0N_mm', 'says_at_0N_mm', 'says_at_50N_mm', 'note'],
            lambda g, r: runs(r, grid(finger=('left', 'right'), opening_mm=(10, 70, 130)), grid(repeat=range(1, 5)))),
    'T10': ('T10_repeatability', ['target_mm', 'way'], ['reading_mm', 'note'], lambda g, r: runs(r, [{}], grid(target_mm=(30, 60, 100), way=('closing', 'opening'), repeat=range(10)))),
    'T11': ('T11_force_against_command', ['opening_mm', 'command_N', 'way', 'lever_ratio'], ['scale_g', 'gripper_says_N', 'note'],
            lambda g, r: runs(r, [{}], [dict(q, opening_mm=40, lever_ratio=3) for q in grid(command_N=FORCES, way=('from below', 'from above'), repeat=(1, 2))])),
    'T12': ('T12_force_over_opening', ['opening_mm', 'command_N', 'lever_ratio'], ['scale_g', 'note'],
            lambda g, r: runs(r, grid(opening_mm=OPENINGS_BLOCK, part=(1, 2)), [dict(command_N=50, lever_ratio=3) for _ in range(3)])),
    'T13': ('T13_speed', ['speed_pct', 'way'], ['time_s', 'peak_supply_A', 'note'], lambda g, r: runs(r, [{}], grid(speed_pct=(25, 50, 100), way=('opening', 'closing'), repeat=range(4)))),
    'T14': ('T14_contact_peak', ['command_N', 'speed_mm_s'], ['peak_N', 'settled_N', 'note'], lambda g, r: runs(r, [{}], grid(command_N=(10,), speed_mm_s=(25, 50, 100), repeat=range(6)))),
    'T15': ('T15_slip', ['finger', 'pad', 'fitted', 'part', 'grip_N'], ['pull_N', 'note'],
            lambda g, r: runs(r, grid(finger=('hard', 'soft'), pad=('plain', 'rubber'), fitted=(1, 2)), [dict(q, grip_N=30) for q in grid(part=('steel', 'oily steel', 'plastic', 'cardboard'), repeat=range(2))])),
    'T16': ('T16_power_cut', ['kind', 'set_N', 'opening_mm', 'lever_ratio'], ['before_g', 'after_g', 'after_10min_g', 'dropped', 'note'],
            lambda g, r: runs(r, [{}], [dict(kind='force block', opening_mm=40, lever_ratio=3, **q) for q in grid(set_N=(15, 45, 70), repeat=range(5))])
            + [dict(kind='1 kg part', set_N=25) for _ in range(30)]),
    'T17': ('T17_heat', ['time_min'], ['motor_C', 'motor_plate_C', 'housing_C', 'driver_C', 'room_C', 'supply_A', 'note'], lambda g, r: [dict(time_min=t) for t in range(0, 91, 5)]),
    'T18': ('T18_false_contacts', ['speed_pct', 'way', 'strokes'], ['false_stops', 'note'], lambda g, r: runs(r, [{}], [dict(q, strokes=25) for q in grid(speed_pct=(25, 50, 100), way=('opening', 'closing'), repeat=(1, 2))])),
    'T19': ('T19_bump', ['direction', 'force_N'], ['before_mm', 'after_mm', 'note'], lambda g, r: runs(r, grid(direction=('opening way', 'closing way', 'sideways', 'from below')), [dict(force_N=50) for _ in range(5)])),
    'T20': ('T20_bin_picking', ['round', 'finger', 'pad', 'speed'], list(HOUSEHOLD) + ['minutes', 'note'], pick_rounds),
    'T21': ('T21_wear', ['cycles', 'repeat'], ['play_left_mm', 'play_right_mm', 'force_scale_g', 'lever_ratio', 'stroke_s', 'friction_A', 'loose_screws', 'note'],
            lambda g, r: [dict(q, lever_ratio=3) for q in grid(cycles=CYCLES, repeat=range(1, 6))]),
    'T22': ('T22_bending_bars', ['bar', 'printed', 'span_mm'], ['width_mm', 'thickness_mm', 'sag_at_20N_mm', 'break_N', 'note'],
            lambda g, r: [dict(q, bar=i + 1, span_mm=64) for i, q in enumerate(runs(r, [{}], grid(printed=('flat', 'upright'), repeat=range(10))))]),
    'T23': ('T23_insert_pull_out', ['sample'], ['pull_N', 'what_broke', 'note'], lambda g, r: [dict(sample=i + 1) for i in range(8)]),
    'T24': ('T24_bearing_seat', ['print', 'drawn_mm'], ['measured_mm', 'fit', 'sink_mm', 'note'], lambda g, r: grid(print=(1, 2, 3, 4, 5), drawn_mm=(16.00, 16.05, 16.10, 16.15, 16.20))),
    'T25': ('T25_tubes', ['part', 'row', 'tube_mm', 'put_along_mm', 'put_across_mm', 'pull'], ['ends_along_mm', 'ends_across_mm', 'stays', 'pull_N', 'note'], tube_rows),
}

# OLGA Iris: three fingers, about half of the force, a round block. Columns to fill in and rows that are different. A test that is not in here has the same sheet for all hands
IRIS = {
    'T04': (['scale_g', 'motor_A', 'supply_A', 'note'],                   # its motor is limited to 1.4 A, 1.58 N m. "down" starts 0.4 N m higher, so 1.5 N m only comes from below
            lambda g, r: runs(r, [{}], [dict(q, lever_mm=100) for q in grid(command_Nm=(.25, .5, 1.0), way=('up', 'down'), repeat=(1, 2)) + grid(command_Nm=(1.5,), way=('up',), repeat=(1, 2))])),
    'T08': (['at_minus5N_mm', 'at_minus2N_mm', 'at_plus2N_mm', 'at_plus5N_mm', 'note'], lambda g, r: runs(r, grid(finger=(1, 2, 3), opening_mm=(10, 130)), grid(repeat=range(1, 7)))),
    'T09': (['at_0N_mm', 'at_5N_mm', 'at_10N_mm', 'at_15N_mm', 'at_20N_mm', 'back_at_0N_mm', 'says_at_0N_mm', 'says_at_20N_mm', 'note'], lambda g, r: runs(r, grid(finger=(1, 2, 3), opening_mm=(10, 130)), grid(repeat=range(1, 5)))),
    'T11': (['scale_g', 'gripper_says_N', 'note'],
            lambda g, r: runs(r, [{}], [dict(q, opening_mm=ROUND_BLOCKS[0], lever_ratio=3) for q in grid(command_N=FORCES_IRIS, way=('from below', 'from above'), repeat=(1, 2)) if (q['command_N'], q['way']) != (25, 'from above')])),
    'T12': (['scale_g', 'note'], lambda g, r: runs(r, grid(opening_mm=ROUND_BLOCKS, part=(1, 2)), [dict(command_N=LIMITS['grip_N'][g], lever_ratio=3) for _ in range(3)])),
    'T15': (['pull_N', 'note'], lambda g, r: runs(r, [dict(finger='round', pad='sleeve', fitted=i) for i in (1, 2)], [dict(q, grip_N=20) for q in grid(part=('steel', 'oily steel', 'plastic', 'cardboard'), repeat=range(4))])),
    'T16': (['before_g', 'after_g', 'after_10min_g', 'dropped', 'moved_mm', 'note'],
            lambda g, r: runs(r, [{}], [dict(kind='force block', opening_mm=ROUND_BLOCKS[0], lever_ratio=3, **q) for q in grid(set_N=(5, 10, 15), repeat=range(5))])
            + [dict(kind=f"{LIMITS['part_kg'][g]:g} kg part", set_N=LIMITS['firm_N']) for _ in range(10)]
            + [dict(kind=f"{LIMITS['thin'][2]:g} kg rod, {LIMITS['thin'][0]:g} mm", set_N=LIMITS['thin'][1]) for _ in range(30)]),
    'T20': (list(HOUSEHOLD) + ['minutes', 'note'], lambda g, r: [dict(q, round=i) for i in range(1, 13) for q in runs(r, [{}], grid(finger=('round',), pad=('sleeve',), speed=('slow', 'fast')))]),
    'T21': (['play_1_mm', 'play_2_mm', 'play_3_mm', 'force_scale_g', 'lever_ratio', 'stroke_s', 'friction_A', 'loose_screws', 'note'], lambda g, r: [dict(q, lever_ratio=3) for q in grid(cycles=CYCLES, repeat=range(1, 6))]),
}


def sheet(test, gripper):
    """(file name, given columns, columns to fill in, function that makes the rows)"""
    name, given, blank, rows = SHEETS[test]
    return (name, given, *IRIS[test]) if gripper == 'iris' and test in IRIS else (name, given, blank, rows)


def dated(gripper):
    """day of the expected values: for a hand with fixed values the day when they were fixed"""
    return (EXPECTED.get('_fixed') or {}).get(gripper, EXPECTED['_date'])


def write_sheet(path, test, gripper, given, blank, rows, data='measured'):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        f.write(f'# test={test}\n# gripper={gripper}\n# data={data}\n# expected=expected.json of {dated(gripper)}\n')
        w = csv.DictWriter(f, ['run'] + given + blank, extrasaction='ignore')
        w.writeheader()
        for i, r in enumerate(rows, 1):
            w.writerow(dict(run=i, **{k: ('' if v is None else v) for k, v in r.items()}))


def make(gripper, folder, tests=None, seed=None):
    os.makedirs(folder, exist_ok=True)
    seed = seed if seed is not None else random.randrange(10 ** 6)
    for t in tests or SHEETS:
        name, given, blank, rows = sheet(t, gripper)
        path = os.path.join(folder, name + '.csv')
        if os.path.exists(path):
            print('kept, is already there:', path)
            continue
        write_sheet(path, t, gripper, given, blank, rows(gripper, random.Random(f'{seed}{t}')))
        print('new:', path)
    print(f'random order from seed {seed}')


# ---------------------------------------------------------------- text for the protocols
KIND = {'calculated': 'Calculated', 'simulated': 'Simulated', 'text': 'From a text', 'maker': 'From the maker or published tests', 'estimate': 'Our guess'}


def num(x):
    return '' if x is None else f'{x:g}'


def side(d, k):
    """the stop limit in words, '' when there is none"""
    if d[k]['stop'] is None:
        return ''
    if d['stop_if'] == 'outside':
        return f"outside {num(d[k]['stop'][0])} to {num(d[k]['stop'][1])}"
    return f"{d['stop_if']} {num(d[k]['stop'])}"


def each(f, mark=' ', sep=', ', among=GRIPPERS):
    """f(hand) for all hands in one text. The same for all: once. Else with the names in front, hands with the same text together"""
    said = {}
    for g in among:
        said.setdefault(f(g), []).append(g.capitalize())
    if len(said) == 1:
        return next(iter(said))
    return sep.join(f"{' and '.join(who)}{mark}{t}" for t, who in said.items() if t)


def block(test):
    """the lines between <!-- values Txx --> and <!-- end --> in a protocol"""
    out = []
    if test in REPEATS:
        out += [f'**Repeats:** {repeats_line(test)}', '']
    vals = [v for v in EXPECTED['values'].values() if v['test'] == test]
    if vals:
        out += ['| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |', '|---|---|---|---|---|---|---|']
        for d in vals:
            asked = [g for g in GRIPPERS if d[g]['source'] != 'not measured with this hand']
            f = lambda k: '' if k not in asked else 'not known' if d[k]['value'] is None else f"{num(d[k]['value'])} +/-{num(d[k]['accept'])}"
            stop = each(lambda g: side(d, g), among=asked) or 'no limit, nothing can break'
            out.append(f"| {d['text']} | {d['unit']} | {' | '.join(f(g) for g in GRIPPERS)} | {stop} | {KIND[d[asked[0]]['kind']]}. {each(lambda g: '. '.join(q for q in (d[g]['source'], d[g].get('note')) if q), ': ', '. ', asked)} |")
    know = [q for q in EXPECTED.get('facts', ()) if q['test'] == test]
    if know:
        show = lambda v: num(v) if isinstance(v, (int, float)) else v
        out += [''] * bool(out) + ['| Good to know before you start | Unit | Rail | Link | Iris | Where from |', '|---|---|---|---|---|---|']
        out += [f"| {q['text']} | {q['unit']} | {' | '.join(show(q[g]) for g in GRIPPERS)} | {KIND[q['kind']]}. {q['source']} |" for q in know]
    if test in EXPECTED['checks']:
        out += [''] * bool(out) + ['| Check | How | Good | Why this number |', '|---|---|---|---|']
        for c in EXPECTED['checks'][test]:
            lo, hi = c['low'], c['high']
            good = 'yes' if c['unit'] == '1 = yes' else f"write it down ({c['unit']})" if lo is None and hi is None else f"{num(hi)} {c['unit']} or less" if lo is None else f"{num(lo)} {c['unit']} or more" if hi is None else f"{num(lo)} {c['unit']}" if lo == hi else f"{num(lo)} to {num(hi)} {c['unit']}"
            who = f" ({c['only'].capitalize()} only)" if c.get('only') else f" ({' and '.join(g.capitalize() for g in GRIPPERS if g != c['not_for'])})" if c.get('not_for') else ''
            out.append(f"| {c['item']}{who} | {c['how']} | {good} | {c['source']} |")
    return '\n'.join(out)


def text(write=True):
    """puts the tables into the protocols. Returns the files that were out of date"""
    seen, late = set(), []
    for f in sorted(glob.glob(os.path.join(HERE, 'protocols', '*.md'))):
        s = open(f, encoding='utf8').read()

        def put(m):
            seen.add(m[1])
            return f'<!-- values {m[1]} -->\n{block(m[1])}\n<!-- end -->'
        new = re.sub(r'<!-- values (T\d\d) -->.*?<!-- end -->', put, s, flags=re.S)
        if new != s:
            late.append(f)
            if write:
                open(f, 'w', encoding='utf8', newline='\n').write(new)
    missing = set(SHEETS) - seen
    if missing:
        sys.exit('no protocol has a place for ' + ', '.join(sorted(missing)))
    return late


def main(a):
    if a[:1] == ['text']:
        return print('written again: ' + (', '.join(os.path.basename(f) for f in text()) or 'nothing, all were up to date'))
    if a[:1] == ['repeats'] and len(a) == 3:
        s, d = float(a[1]), float(a[2])
        return print(f'single readings scatter by {s:g}, difference that matters {d:g}: {need("mean", s, d)} repeats against a fixed number, {need("two", s, d)} on each side to compare two things')
    if not a or a[0] not in GRIPPERS:
        sys.exit(__doc__)
    opt = dict(q.split('=', 1) for q in a[1:] if '=' in q)
    tests = [q.upper() for q in a[1:] if '=' not in q]
    bad = [t for t in tests if t not in SHEETS]
    if bad:
        sys.exit(f'no test called {", ".join(bad)}. There are {", ".join(SHEETS)}')
    make(a[0], opt.get('to') or os.path.join(HERE, 'data', a[0]), tests or None, int(opt['seed']) if 'seed' in opt else None)


if __name__ == '__main__':
    main(sys.argv[1:])
