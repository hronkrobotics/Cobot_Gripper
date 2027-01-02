"""Fills the sheets with MADE UP numbers, so that analyse.py can be tried and tested before a gripper exists. Nothing here was measured.

    python make_example.py              writes rail/, link/ and iris/ in this folder, then runs analyse.py on each
    python make_example.py selftest     20 made up tests: does the 95 % interval hold the number that was put in? (some minutes)

TRUE is what the made up gripper really does: the expected value times a freely chosen factor, so that every kind of answer turns up.
"""
import contextlib
import csv
import io
import math
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import analyse                                                         # noqa: E402
import plan                                                            # noqa: E402

G0 = 9.80665
def true(g, **own):
    """expected value of this gripper times a freely chosen factor, so the example still fits after a CAD change"""
    e = lambda k: plan.EXPECTED['values'][k][g]['value']
    f = own['factor']
    lo, hi = e('cut_soft') * .85, e('cut_soft') * 1.12
    return {**dict(sd_pos=.012 if g == 'rail' else .017, noise_s=.012, friction=.11, fric_n=2.0, sd_force=1.4, slope=.95, off=1.5, floor=8, soft=1.15, rubber=1.5, tau=50, soft_pick=.04, bend=(56, 21), E=(3900, 1700), insert=720,
                   mu={'steel': .52, 'oily steel': .19, 'plastic': .41, 'cardboard': .33}, cut=(round(lo, 1), round(hi, 1)), motor=.12 if g == 'rail' else .25, false=0, bump=.002, step=.10, wear=.012, pick=.92),
            **own, 'shut': tuple(e(k) * f['shut'] for k in ('shut_weak', 'shut_time', 'shut_off')), 'give': e('flex_50') / 50 * f['flex'], 'lost': e('lost_motion') * f['lost'],
            'stroke': {'opening': e('stroke_open') * f['stroke'], 'closing': e('stroke_close') * f['stroke']}, 'slower': {(w, v): plan.EXPECTED['_simulated'][g][f'{s}_s_{v}'] * f['stroke'] for w, s in (('opening', 'open'), ('closing', 'close')) for v in (25, 50)}, 'amps': e('peak_supply'), 'hold': e('hold_current') * 1.1, 'rise': e('rise_final') * f['rise'],
            'peak': [e(f'peak_{v}') * f['peak'] for v in (25, 50, 100)], 'even': dict(zip(plan.ROUND_BLOCKS if g == 'iris' else plan.OPENINGS_BLOCK, own['even']))}


TRUE = {
    'rail': true('rail', noise_a=.03, kt=1.02, play={'left': .055, 'right': .035}, slope=.88, even=(50, 53, 48), false=.03, factor=dict(shut=1.15, flex=1.1, lost=1.05, stroke=1.08, rise=1.1, peak=1.1)),
    'link': true('link', noise_a=.06, kt=1.10, play={'left': .06, 'right': .16}, off=2.0, even=(49, 56, 50), bump=.012, wear=.025, pick=.94, factor=dict(shut=.9, flex=.75, lost=.9, stroke=1.12, rise=1.6, peak=1.05)),
    'iris': true('iris', noise_a=.03, kt=1.06, play={1: .31, 2: .42, 3: .35}, slope=.92, off=.8, floor=5, fric_n=1.4, sd_force=.7, even=(20.3, 18.9), motor=.7, factor=dict(shut=1.1, flex=.9, lost=1.1, stroke=1.05, rise=1.1, peak=1.1))}


def between(table, x, want):
    """value of one column of EXPECTED['tubes'] at a friction that lies between two columns"""
    k = sorted(table, key=float)
    for a, b in zip(k, k[1:]):
        if float(a) <= x <= float(b):
            return want(table[a]) + (want(table[b]) - want(table[a])) * (x - float(a)) / (float(b) - float(a))


def tubes(g, z, q, n):
    """T25 as the simulation has it, with the errors of a ruler, and with more friction than in the tables"""
    sim, read, mu = plan.EXPECTED['tubes'][g], lambda v: round(2 * v) / 2 + 0.0, .46
    if z['part'] == plan.PARTS[2]:
        z['pull_N'] = round(between(sim['pull_N' if z['pull'] == plan.PULLS[0] else 'down_N'], mu, float) * (1 + n(0, .05)), 1)
        return
    along, across = z['put_along_mm'], z['put_across_mm']
    if z['part'] == plan.PARTS[0]:
        way = 'along' if along else 'across' if across else 'middle'
        s = next(s for s in sim['settings'] if (s['tube_mm'], s['off_mm'], s['way']) == (z['tube_mm'], along or across, way))
        end, z['stays'] = s['beside_mm']['0.4'], s['held']
        along, across = end * (way != 'across'), end * (way == 'across')
    else:
        along, across, z['stays'] = 0, across * (g != 'iris'), 1       # two fingers center along their line only, three in both directions
    z.update(ends_along_mm=read(along + .3 + n(0, .3)), ends_across_mm=read(across - .2 + n(0, .3)))


def fill(g, t, rows, r):
    q, n, grip = TRUE[g], r.gauss, plan.LIMITS['grip_N'][g]
    scale = lambda force, ratio=3: round(force / ratio / G0 * 1000 / 5) * 5                    # kitchen scale shows 5 g steps
    shift, last = {}, None
    for i, z in enumerate(rows):
        if t in ('T01', 'T02', 'T05', 'T07'):
            lo, hi = z['low'], z['high']
            a, b = lo if lo is not None else 0 if hi is None else .5 * hi, hi if hi is not None else 1 if lo is None else 2 * lo
            z['reading'] = lo if lo is not None and lo == hi else round(a) if lo is hi is None else float(f'{a + r.uniform(.3, .7) * (b - a):.3g}')
        elif t == 'T03':
            f = {'still, motor off': .4, 'still, holding': .8, 'moving 10 mm/s': 1.0}[z['state']]
            z.update(std_current_A=round(q['noise_a'] * f * math.exp(n(0, .12)), 4), std_speed_rad_s=round(q['noise_s'] * f * math.exp(n(0, .12)), 4))
        elif t == 'T04':
            a = z['command_Nm'] / 1.1286
            T = q['kt'] * a + (q['friction'] if z['way'] == 'down' else -q['friction']) + n(0, .015)
            z.update(motor_A=round(a + n(0, .005), 3), scale_g=round(max(T, 0) / .1 / G0 * 1000), supply_A=round(.063 + .09 * z['command_Nm'] ** 2 + n(0, .004), 3))
        elif t == 'T06':
            z['shut_s'] = round(q['shut'][plan.STAGES.index(z['stage'])] * (1 + n(0, .04)), 2)
        elif t == 'T08':
            p, zero = q['play'][z['finger']] + {10: -.005, 70: 0, 130: .005}[z['opening_mm']], r.uniform(2, 3)
            for c, f in (('at_minus5N_mm', -5), ('at_minus2N_mm', -2), ('at_plus2N_mm', 2), ('at_plus5N_mm', 5)):
                z[c] = round(zero + math.copysign(p / 2, f) + q['give'] * f + n(0, .004), 3)
        elif t == 'T09':
            zero, slip, says = r.uniform(1, 2), q['step'] * .1, r.uniform(-.04, .04) + z['opening_mm']
            pulls = [int(c[3:-4]) for c in plan.sheet(t, g)[2] if c.startswith('at_')]
            for f in pulls:
                z[f'at_{f}N_mm'] = round(zero + (q['give'] * {10: .9, 70: 1, 130: 1.1}[z['opening_mm']] + q['motor'] / 50) * f + n(0, .006), 3)
            z['says_at_0N_mm'], z[f'says_at_{pulls[-1]}N_mm'] = round(says, 1), round(says - 2 * q['motor'] * pulls[-1] / 50, 1)
            z['back_at_0N_mm'] = round(zero + slip + n(0, .006), 3)
        elif t == 'T10':
            a = z['target_mm'] + .08 + (q['lost'] / 2 if z['way'] == 'opening' else -q['lost'] / 2) + n(0, q['sd_pos'])
            d = plan.LIMITS['round_finger_mm']
            z['reading_mm'] = round((a + d) * math.sqrt(3) / 2 - d if g == 'iris' else a, 2)        # OLGA Iris: gap between two of its three fingers
        elif t in ('T11', 'T12'):
            if t == 'T11':
                f = max(q['off'] + q['slope'] * z['command_N'] + (q['fric_n'] if z['way'] == 'from above' else -q['fric_n']) / 2, q['floor'])
                z['gripper_says_N'] = round(z['command_N'] + n(0, .5), 1)
            else:
                f = q['even'][z['opening_mm']]
            z['scale_g'] = scale(f + n(0, q['sd_force']))
        elif t == 'T13':
            z.update(time_s=round(q['slower'].get((z['way'], z['speed_pct']), q['stroke'][z['way']]) + n(0, .02), 2), peak_supply_A=round(q['amps'] * (z['speed_pct'] / 100) ** .6 + n(0, .02), 2))
        elif t == 'T14':
            z.update(peak_N=round(q['peak'][(25, 50, 100).index(z['speed_mm_s'])] * (1 + n(0, .07)), 1), settled_N=round(12 + n(0, 1), 1))
        elif t == 'T15':
            mu = q['mu'][z['part']] * (q['soft'] if z['finger'] == 'soft' else 1) * (q['rubber'] if z['pad'] == 'rubber' else 1) * math.exp(n(0, .09))
            z['pull_N'] = round((3 if g == 'iris' else 2) * mu * z['grip_N'], 1)
        elif t == 'T16':
            if z['kind'] == 'force block':
                b = q['off'] + q['slope'] * z['set_N'] + n(0, 1)
                a = min(max(b, q['cut'][0]), q['cut'][1]) + n(0, 1)
                z.update(before_g=scale(b), after_g=scale(a), after_10min_g=scale(a - .6 + n(0, .3)), dropped='')
            else:
                z['dropped'] = 0
                if g == 'iris':
                    z['moved_mm'] = round(2 * max(n(.5, .4), 0)) / 2 if 'rod' in z['kind'] else 0
        elif t == 'T17':
            m = z['time_min']
            rise, room = q['rise'] * (1 - math.exp(-m / q['tau'])), 22 + .4 * math.sin(m / 30)
            z.update(motor_C=round(room + rise + n(0, .2), 1), motor_plate_C=round(room + .8 * rise + n(0, .2), 1), housing_C=round(room + .35 * rise + n(0, .2), 1),
                     driver_C=round(room + 6 + rise + n(0, .3)), room_C=round(room, 1), supply_A=round(q['hold'] + n(0, .004), 3))
        elif t == 'T18':
            z['false_stops'] = sum(r.random() < q['false'] * z['speed_pct'] / 60 for _ in range(z['strokes']))
        elif t == 'T19':
            d = z['direction']
            b = shift.get(d, 1.0)
            shift[d] = a = b + q['bump'] * (2.2 if d == 'sideways' else 1)
            z.update(before_mm=round(b + n(0, .006), 3), after_mm=round(a + n(0, .006), 3))
        elif t == 'T20':
            p = q['pick'] + (q['soft_pick'] if z['finger'] == 'soft' else 0) + (.03 if z['pad'] == 'rubber' else 0) - (.02 if z['speed'] == 'fast' else 0)
            for name in plan.HOUSEHOLD:
                hard = {'spoon': -.3, 'card_deck': -.06, 'rice_bag_500g': -.05}.get(name, .03)
                z[name] = int(r.random() < min(p + hard, .995))
            z['minutes'] = round(3 + n(0, .3), 1)
        elif t == 'T21':
            w = q['wear'] * math.log10(1 + z['cycles'] / 300)
            z.update({f'play_{f}_mm': round(p + (1.3 if f == 'right' else 1) * w + n(0, .008), 3) for f, p in q['play'].items()})
            z.update(force_scale_g=scale(q['off'] + q['slope'] * grip - .7 * math.log10(1 + z['cycles'] / 300) * grip / 50 + n(0, 1.2 * grip / 50)), stroke_s=round(q['stroke']['opening'] + n(0, .02), 2),
                     friction_A=round(.12 + n(0, .006), 3), loose_screws=int(z['cycles'] == 1000 and z['repeat'] == 1))
        elif t == 'T22':
            k = int(z['printed'] == 'upright')
            b, h = round(10 + n(0, .05), 2), round(4.05 + n(0, .03), 2)
            z.update(width_mm=b, thickness_mm=h, sag_at_20N_mm=round(20 * 64 ** 3 / (4 * q['E'][k] * (1 + n(0, .04)) * b * h ** 3), 2), break_N=round(2 * b * h * h * (q['bend'][k] + n(0, 3.5)) / 3 / 64, 1))
        elif t == 'T23':
            z.update(pull_N=round(q['insert'] + n(0, 70)), what_broke='insert came out' if r.random() < .7 else 'block split')
        elif t == 'T24':
            m = z['drawn_mm'] - .11 + n(0, .012)
            z.update(measured_mm=round(m, 2), fit='press' if m < 15.96 else 'push' if m < 16.02 else 'loose')
            if z['drawn_mm'] == 16.10:
                z['sink_mm'] = round(max(.025 + n(0, .006), 0), 3)
        elif t == 'T25':
            tubes(g, z, q, n)
    return rows


def write(g, folder, seed=11):
    os.makedirs(folder, exist_ok=True)
    for t in plan.SHEETS:
        name, given, blank, rows = plan.sheet(t, g)
        r = random.Random(f'{seed}{t}{g}')
        z = fill(g, t, [dict(q) for q in rows(g, random.Random(f'{seed}{t}'))], r)
        z = [dict(q, note='made up') for q in z]
        plan.write_sheet(os.path.join(folder, name + '.csv'), t, g, given, blank, z, analyse.MADE_UP)


def selftest(runs=10):
    """95 % intervals should hold the true number in about 95 of 100 cases"""
    want = lambda g: {'torque_per_amp': TRUE[g]['kt'], 'motor_friction': TRUE[g]['friction'], 'shut_time': TRUE[g]['shut'][1], 'play': max(TRUE[g]['play'].values()) + .005, 'force_slope': TRUE[g]['slope'],
                      'lost_motion': TRUE[g]['lost'], 'flex_50': 55 * TRUE[g]['give'], 'bump_shift': 5 * 2.2 * TRUE[g]['bump'], 'repeat_3s': 3 * TRUE[g]['sd_pos'], 'stroke_open': TRUE[g]['stroke']['opening'], 'peak_50': TRUE[g]['peak'][1],
                      'cut_soft': TRUE[g]['cut'][0], 'cut_firm': TRUE[g]['cut'][1], 'rise_final': TRUE[g]['rise'], 'bend_flat': TRUE[g]['bend'][0], 'bend_up': TRUE[g]['bend'][1], 'insert_pull': TRUE[g]['insert'],
                      'force_even': 100 * (max(TRUE[g]['even'].values()) - min(TRUE[g]['even'].values())) / (sum(TRUE[g]['even'].values()) / len(TRUE[g]['even']))}
    hit, seen = {}, {}
    figure, analyse.save = analyse.save, lambda f, *a: analyse.plt.close(f)
    for g in TRUE:
        for s in range(runs):
            folder = os.path.join(HERE, 'selftest_tmp')
            write(g, folder, 1000 + s)
            with contextlib.redirect_stdout(io.StringIO()):
                res = analyse.analyse(folder)
            for r in res:
                if r['key'] in want(g):
                    seen[r['key']] = seen.get(r['key'], 0) + 1
                    hit[r['key']] = hit.get(r['key'], 0) + (r['low'] <= want(g)[r['key']] <= r['high'])
                elif r['text'].startswith('Friction: pad rubber'):
                    k = 'pad effect'
                    seen[k] = seen.get(k, 0) + 1
                    hit[k] = hit.get(k, 0) + (r['low'] <= 100 * (TRUE[g]['rubber'] - 1) <= r['high'])
            shutil.rmtree(folder)
    analyse.save = figure
    for k in seen:
        print(f'{k:16s} interval held the true number {hit[k]:3d} of {seen[k]}')
    a, b = sum(hit.values()), sum(seen.values())
    print(f'all: {100 * a / b:.1f} % of {b}, should be near 95')
    sys.exit(0 if a / b > .90 else 'too few')


if __name__ == '__main__':
    if sys.argv[1:] == ['selftest']:
        selftest()
    for g in TRUE:
        write(g, os.path.join(HERE, g))
        analyse.analyse(os.path.join(HERE, g))
        print()
