"""Checks of stack.py against cases that can be worked out by hand. Run: python test_stack.py (needs numpy, scipy, matplotlib)"""
import json
import math
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stack as K
from stack import Stack

ROWS = {
    'print_outside': dict(process='print', feature='outside', lo=-0.15, hi=0.15, unit='mm', dist='normal', sigmas=3, mean=0.0, source='test'),
    'print_hole': dict(process='print', feature='hole', lo=-0.2, hi=0.0, unit='mm', dist='skewed', sigmas=3, mean=-0.07, source='test'),
    'print_shrink': dict(process='print', feature='shrink', lo=-0.4, hi=0.0, unit='%', dist='uniform', sigmas=3, source='test'),
    'cnc_general': dict(process='cnc', feature='general', lo=-100, hi=100, unit='um', dist='normal', sigmas=3, mean=0, source='test'),
}


def near(a, b, tol):
    assert abs(a - b) <= tol, f'{a} is not {b} +/- {tol}'


def stops(text, function):
    try:
        function()
    except K.ToleranceError as e:
        assert text in str(e), str(e)
    else:
        raise AssertionError('should have stopped: ' + text)


def test_three_parts():
    # room 50 +/-0.1, two parts 30 +/-0.2 and 19 +/-0.2. Gap 1. Worst 0.5 to 1.5. Root sum square 0.1, 0.2, 0.2 -> 0.3
    s = Stack('Three parts', need=(0.8, 1.2))
    s.add('Room', 50, (-0.1, 0.1, 'normal', 'hand'))
    s.add('Part A', 30, (-0.2, 0.2, 'normal', 'hand'), gain=-1).add('Part B', 19, (-0.2, 0.2, 'normal', 'hand'), gain=-1)
    r = s.result
    near(r.nominal, 1, 1e-9), near(r.worst[0], 0.5, 1e-9), near(r.worst[1], 1.5, 1e-9)
    near(r.rss[0], 0.7, 1e-9), near(r.rss[1], 1.3, 1e-9)
    near(r.sd, 0.1, 0.001), near(r.usual[0], 0.7, 0.01), near(r.usual[1], 1.3, 0.01)
    near(r.outside, 4.55, 0.2)                                          # 2 sigma: 4.55 %
    part = {a: p for a, p, _ in r.sensitivity}
    near(part['Room'], 100 / 9, 1e-6), near(part['Part A'], 400 / 9, 1e-6)
    near(r.worst_at[0]['Room'], 49.9, 1e-9), near(r.worst_at[0]['Part A'], 30.2, 1e-9)


def test_common_factor():
    # two lengths of 100 and 60 from one print, shrinkage 0 to 0.4 %. The difference 40 sees 0.16, not 0.64
    s = Stack('Common', process=ROWS)
    s.add('Long', 100, 'print_shrink', share='shell').add('Short', 60, 'print_shrink', gain=-1, share='shell')
    r = s.result
    near(r.nominal, 40, 1e-9), near(r.worst[0], 39.84, 1e-9), near(r.worst[1], 40, 1e-9)
    near(r.rss_sd, 0.16 / math.sqrt(12), 1e-9), near(r.sd, 0.16 / math.sqrt(12), 3e-4), near(r.mean, 39.92, 1e-3)
    assert len(r.sensitivity) == 1
    # without the common key: 0.4 down, 0.24 up
    s = Stack('Not common', process=ROWS).add('Long', 100, 'print_shrink').add('Short', 60, 'print_shrink', gain=-1)
    near(s.result.worst[0], 39.6, 1e-9), near(s.result.worst[1], 40.24, 1e-9)


def test_opposite():
    # too much plastic: pin 0.1 thicker and hole 0.1 smaller together. Gap -0.2 to +0.2. Same sign: always 0
    for key, want in (('-flow', 0.2), ('flow', 0.0)):
        s = Stack('Flow').add('Hole', 10.4, (-0.1, 0.1, 'normal', 'hand'), share='flow')
        s.add('Pin', 10, (-0.1, 0.1, 'normal', 'hand'), gain=-1, share=key)
        near(s.result.worst[1], 0.4 + want, 1e-9), near(s.result.sd, want / 3, 1e-3), near(s.result.rss_sd, want / 3, 1e-9)
        s.chain(lambda d: d['Hole'] - d['Pin'])                          # the same as a chain. add() with gain is refused there
        stops('gain does not work', s.run)


def four_bar(d):
    """crank on 0,0 at 90 degrees, rocker on (ground, 0). Angle of the rocker in degrees"""
    px, py = 0 * d['Crank'], d['Crank']                                  # end of the crank
    gx, gy = d['Ground'] - px, 0 - py                                    # from there to the pivot of the rocker
    L = np.hypot(gx, gy)
    a = np.arccos((L ** 2 + d['Coupler'] ** 2 - d['Rocker'] ** 2) / (2 * L * d['Coupler']))
    t = np.arctan2(gy, gx) + a
    x, y = px + d['Coupler'] * np.cos(t) - d['Ground'], py + d['Coupler'] * np.sin(t)
    return np.degrees(np.arctan2(y, x))


def test_four_bar():
    # parallelogram 60 / 100 at 90 degrees: rocker angle = 90. A coupler longer by e or a ground shorter by e turns the
    # rocker by e / 60. Limits 0.1 and 0.05, shortest rocker 59.95: worst +/- atan(0.15 / 59.95) = 0.1434 degrees.
    # The two cranks do nothing to first order
    s = Stack('Four-bar', need=(89.9, 90.1), unit='deg')
    for name, size, e in (('Crank', 60, 0.05), ('Rocker', 60, 0.05), ('Coupler', 100, 0.1), ('Ground', 100, 0.05)):
        s.add(name, size, (-e, e, 'normal', 'hand'), unit='mm')
    r = s.chain(four_bar).result
    near(r.nominal, 90, 1e-9)
    near(r.worst[0], 90 - 0.1434, 1e-4), near(r.worst[1], 90 + 0.1434, 1e-4)
    near(r.gains['Coupler'], -math.degrees(1 / 60), 1e-5), near(r.gains['Ground'], math.degrees(1 / 60), 1e-5)
    sd = math.degrees(math.hypot(0.1, 0.05) / 3 / 60)
    near(r.rss_sd, sd, 1e-6), near(r.sd, sd, 2e-4)
    part = {a: p for a, p, _ in r.sensitivity}
    near(part['Coupler'], 80, 0.6), near(part['Ground'], 20, 0.6), near(part['Crank'], 0, 0.1)


def test_worst_inside():
    # x * x on -1 to 2: the smallest value 0 is not at a corner
    r = Stack('Square').add('x', 0.5, (-1.5, 1.5, 'uniform', 'hand')).chain(lambda d: d['x'] ** 2).result
    near(r.worst[0], 0, 1e-6), near(r.worst[1], 4, 1e-9), near(r.mean, 1.0, 0.01)
    assert any('not linear' in n for n in r.notes)
    # 16 sizes, the largest sum is at one corner
    s = Stack('Many')
    for i in range(16):
        s.add(f'x{i}', 1, (-0.1, 0.1, 'normal', 'hand'))
    r = s.chain(lambda d: sum((-1) ** i * d[f'x{i}'] for i in range(16))).result
    near(r.worst[0], -1.6, 1e-9), near(r.worst[1], 1.6, 1e-9)


def test_position():
    # center inside a circle of 0.2 diameter: distance never above 0.1, one direction 1 sigma = 0.1 / 3
    s = Stack('Center').add_position('Hole', 0.2, 'hand').chain(lambda d: np.hypot(d['Hole x'], d['Hole y']))
    near(s.result.worst[1], 0.1, 1e-9), near(s.result.worst[0], 0, 1e-4), near(s.result.values.max(), 0.1, 1e-6)
    r = Stack('One way').add_position('Hole', 0.2, 'hand').chain(lambda d: d['Hole x'] + d['Hole y']).result
    near(r.worst[1], 0.1 * math.sqrt(2), 1e-6), near(r.sd, 0.1 / 3 * math.sqrt(2), 6e-4)
    assert K.position(0.2, 'hand')[:2] == (-0.1, 0.1) and K.position(0.2, bonus=0.1).hi == 0.15000000000000002


def test_curves():
    r = Stack('Skewed', process=ROWS).add('Hole', 4, 'print_hole').result
    near(r.mean, 3.93, 1e-3), near(r.sd, 0.2 / 6, 1e-3)
    assert r.values.min() >= 3.8 and r.values.max() <= 4.0
    r = Stack('Flat', need=(None, 0.5)).add('x', 0, (-1, 1, 'uniform', 'hand')).result
    near(r.outside, 25, 0.3), near(r.above, 25, 0.3), near(r.below, 0, 0)
    r = Stack('Two sigma').add('x', 0, (-1, 1, 'normal', 'hand'), sigmas=2).result
    near(r.sd, 0.5, 0.003)
    # mean near an edge still works and is kept
    r = Stack('Edge').add('x', 0, (0, 1, 'skewed', 'hand'), mean=0.05).result
    near(r.mean, 0.05, 1e-3)


def test_units():
    r = Stack('um', process=ROWS).add('x', 10, 'cnc_general').result
    near(r.worst[1], 10.1, 1e-9)
    r = Stack('Lever').add('Tilt', 0, (-1, 1, 'normal', 'hand', None, 3, 'deg'), length=100).result
    near(r.worst[1], 1.7453, 1e-4)
    s = Stack('Mix').add('Tilt', 0, (-1, 1, 'normal', 'hand', None, 3, 'deg'))
    stops('Give gain= or length=', s.run)
    # a coordinate on the minus side shrinks toward 0
    r = Stack('Minus', process=ROWS).add('x', -100, 'print_shrink').result
    near(r.worst[0], -100, 1e-9), near(r.worst[1], -99.6, 1e-9)


def test_wrong_input():
    stops('print_hole', lambda: Stack('a', process=ROWS).add('x', 1, 'print_holes'))
    stops('Similar', lambda: Stack('a', process=ROWS).add('x', 1, 'hole'))
    stops('not in order', lambda: Stack('a').add('x', 1, (0.1, -0.1, 'normal', 'hand')))
    stops('twice', lambda: Stack('a').add('x', 1, 0.1).add('x', 1, 0.1))
    stops('between the limits', lambda: Stack('a').add('x', 1, (0, 0.1, 'skewed', 'hand'), mean=0))
    stops('is not normal', lambda: Stack('a').add('x', 1, (0, 0.1, 'gauss', 'hand')))
    assert any('without a source' in n for n in Stack('a').add('x', 1, 0.1).result.notes)
    # does not close: arccos of more than 1 in half of the cases
    r = Stack('Open', need=(0, None), unit='deg').add('x', 1, (-0.1, 0.1, 'uniform', 'hand'), unit='mm').chain(lambda d: np.degrees(np.arccos(d['x']))).result
    near(r.broken, 50, 0.4), near(r.outside, 50, 0.4)
    assert not r.fits


def test_helpers():
    a = K.layer_steps(5.8, 0.2)
    assert (a.printed, a.error, a.layers) == (5.8, 0.0, 29)
    assert K.layer_steps(5.75, 0.2).printed == 5.8 and K.layer_steps(5.68, 0.2).printed == 5.6
    assert K.layer_steps(5.7, 0.2).printed == 5.6                       # exactly half: down
    a = K.layer_steps(5.05, 0.2, bottom=0.45)                            # 5.05 -> 5.0, 0.45 -> 0.4
    assert (a.printed, a.error, a.layers) == (4.6, 0.0, 23)
    assert K.layer_steps(1.02, 0.2, first=0.3).printed == 1.1 and K.layer_steps(0.05, 0.2).printed == 0
    assert K.layer_any(0.2)[:3] == (-0.1, 0.1, 'uniform')
    near(K.hole_offset(8).lo, -0.15, 1e-9), near(K.hole_offset(3).lo, -0.17, 1e-9), near(K.hole_offset(8, correction=0.05).lo, -0.05, 1e-9)
    near(K.hole_offset(3, 'print_hole', process_file=ROWS).mean, -0.07, 1e-9)
    near(K.hole_offset(10, segments=12).hi, 0.05 - 10 * (1 - math.cos(math.pi / 12)), 1e-9)
    assert K.play(3.4, 3.0).hi == 0.19999999999999996 and K.play(3, 3.1).hi == 0
    near(K.angle_over(60, 0.1), 0.09549, 1e-5), near(K.angle_over(60), 0.95493, 1e-5)
    near(K.expansion(100, ('aluminum', 'steel'), 20), 100 * 11.9e-6 * 20, 1e-12)
    near(K.expansion(100, 10, 20), 0.02, 1e-12)
    t = K.expansion(100, ('PET-CF flat', 'steel'), (-15, 20))
    near(t.hi, 100 * (27 - 11.7) * 1e-6 * 20, 1e-12), near(t.lo, -100 * (27 - 11.7) * 1e-6 * 15, 1e-12)
    t = K.settle([0.1, 0.02])
    near(t.lo, -0.06, 1e-12), near(t.hi, -0.012, 1e-12)
    near(K.preload_loss(-0.01, 20000, 20000), 100, 1e-9)


def test_output():
    s = Stack('Gap beside the gear', need=(0.1, 0.6), process=ROWS)
    s.add('Room in the shell', 12.4, 'print_outside').add('Gear', 12.0, (-0.05, 0.0, 'uniform', 'maker drawing'), gain=-1)
    with tempfile.TemporaryDirectory() as folder:
        s.save(folder)
        assert sorted(os.listdir(folder)) == ['gap_beside_the_gear.csv', 'gap_beside_the_gear.md', 'gap_beside_the_gear.png']
        K.write_csv(os.path.join(folder, 'all.csv'), [s.summary()])
        p = os.path.join(folder, 'process.json')                         # the same rows from a file
        json.dump(dict(rows=ROWS), open(p, 'w'))
        r = Stack('File', process=p).add('x', 1, 'print_outside').result
        near(r.worst[1], 1.15, 1e-9)
    assert '`print_outside`' in s.markdown() and len(s.csv_rows()) == 2
    # same name, same random numbers: the result does not move between two runs
    a = Stack('A').add('x', 0, 0.1).result.values
    b = Stack('B').add('y', 0, 0.1).add('x', 0, 0.1).chain(lambda d: d['x']).result.values
    assert np.array_equal(a, b)


if __name__ == '__main__':
    tests = [(n, f) for n, f in list(globals().items()) if n.startswith('test_')]
    bad = 0
    for n, f in tests:
        try:
            f()
            print('ok   ', n)
        except Exception as e:
            bad += 1
            print('WRONG', n, '-', type(e).__name__, e)
    print(f'{len(tests) - bad} of {len(tests)} pass')
    sys.exit(bad > 0)
