"""One command after a change of the CAD, the board or the firmware. Works out every expected value and limit of the tests again.

    python dev/tests/update_expected.py            writes expected.json, the tables in protocols/*.md, the empty sheets and the made up example. About a minute
    python dev/tests/update_expected.py --check    changes nothing. Says what would change, exit code 1 if something would
    python dev/tests/update_expected.py --values   only expected.json, protocols and sheets, not the example

Run it before you measure, not after: an expected value that was changed after the measurement is no check any more.

Where the numbers come from (every line of expected.json says it again, with one of the words in brackets):
    [calculated]  calc.py and motion.json of mechanical/rail and mechanical/link, table.py through cad_values.py, formulas in expected_calc.py and below
    [simulated]   expected_sim.cpp: the real control code on the simulated gripper of software/firmware_ak. Needs g++ or "pip install ziglang"
    [text]        a number that stands only in a text. The script looks for the sentence, reads the number, and complains when the sentence is gone
    [maker]       a page or manual of a maker
    [estimate]    our own guess, with the reason
Nothing was measured.
"""
import ast
import contextlib
import datetime
import glob
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
FILE = os.path.join(HERE, 'expected.json')
sys.path.insert(0, HERE)
import expected_calc as F                                              # noqa: E402

GRIPPERS = ('rail', 'link')
problems = []                                                          # things that somebody has to look at


# ================================================================ reading the project
def child(code, folder, need=True):
    """runs a piece of Python in its own process (both grippers have files with the same names) and returns what it hands to give()"""
    head = ('import sys, json, io, contextlib\nsys.dont_write_bytecode = True\n'
            'def give(x):\n    def plain(v):\n        try:\n            return float(v)\n        except Exception:\n            return str(v)\n    sys.stdout.write("\\n@@@" + json.dumps(x, default=plain))\n')
    r = subprocess.run([sys.executable, '-c', head + code], cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace',
                       env=os.environ | {'PYTHONIOENCODING': 'utf8', 'PYTHONDONTWRITEBYTECODE': '1'})
    if r.returncode or '@@@' not in r.stdout:
        if not need:
            return dict(error=(r.stderr.strip().splitlines() or ['no answer'])[-1])
        sys.exit(f'ERROR in {os.path.relpath(folder, ROOT)}. Nothing was changed.\n{r.stderr[-1500:]}')
    return json.loads(r.stdout.rsplit('@@@', 1)[1])


def calc(g):
    """what calc.py of a gripper returns, and the text it prints"""
    more = {'rail': 'o["thin_spring_N"] = [calc.S["K17"]["F"](q) for q in (0, 70, 140)]\no["finger_mm_per_N"] = calc.FINGER["grip"]\n', 'link': ''}[g]
    late = ('import os, tempfile\nwith tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):\n    f = os.path.join(t, "m.json")\n    calc.write_json(dict(o), f)\n'
            '    o["motion"] = json.load(open(f, encoding="utf8"))\n')                  # only into a temporary folder
    o = child('import calc\nb = io.StringIO()\nwith contextlib.redirect_stdout(b):\n    o = calc.main()\n' + more + 'o["text"] = b.getvalue()\n' + late + 'give(o)', os.path.join(ROOT, 'mechanical', g))
    there = json.load(open(os.path.join(ROOT, 'mechanical', g, 'motion.json'), encoding='utf8'))
    old = [k for k in ('curve', 'loss', 'heat', 'torque_limit', 'torque_limit_one_printed_finger', 'torque_100N_on_one_finger', 'wait_opening_mm', 'park') if o['motion'].get(k) != there.get(k)]
    if old:
        problems.append(f'mechanical/{g}/motion.json is not what its calc.py would write now ({", ".join(old)}). Run "python calc.py --json" there, then software/update_from_cad.py, then this again')
    return o


def cad(g, old):
    """mass and size from table.py. When the CAD cannot be drawn at the moment, the values of the last run stay"""
    v = child(f'sys.path.insert(0, r"{HERE}")\nimport cad_values\nv = cad_values.values("{g}")\nv["centre"] = [round(float(q), 1) for q in v["centre"]]\ngive(v)', HERE, need=False)
    if 'error' in v:
        if g not in old.get('_cad', {}):
            sys.exit(f'ERROR: the CAD of {g} cannot be drawn: {v["error"]}. Nothing was changed')
        problems.append(f'the CAD of {g} cannot be drawn at the moment ({v["error"]}). Mass and size in T07 are those of the last run. Do this again when the CAD is whole')
        return old['_cad'][g]
    return v


def simulate():
    """{gripper: {name: value}} from expected_sim.cpp, None without a compiler"""
    sys.path.insert(0, os.path.join(ROOT, 'software', 'firmware_ak', 'tools'))
    from pathlib import Path
    os.environ.setdefault('GRIPPER_TEST_BUILD', os.path.join(tempfile.gettempdir(), 'olga_expected'))
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            from run_tests import build
            program = build([Path(HERE, 'expected_sim.cpp')], 'expected_sim')
    except SystemExit as e:
        problems.append(f'The simulation was not run ({str(e).splitlines()[0]}). The simulated values are those of the last run')
        return None
    out = {}
    for q in subprocess.run([str(program)], capture_output=True, text=True, check=True).stdout.splitlines():
        g, name, v = q.split(',')
        out.setdefault(g, {})[name] = float(v)
    for g in GRIPPERS:
        if out.get(g, {}).get('failed'):
            sys.exit(f'ERROR: the simulated {g} gripper does not home. Nothing was changed')
    # the simulation has its own copy of the motion files
    h = open(os.path.join(ROOT, 'software', 'firmware_ak', 'test', 'gripper_curves.h'), encoding='utf8').read()
    for g in GRIPPERS:
        rows = [[float(x) for x in q] for q in re.findall(r'\{(-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\}', h[h.index(g.upper() + '_CURVE'):].split('};')[0])]
        d = F.Hand(g)
        off = max((abs(d.at(k, r[1]) - r[k]) for r in rows for k in (2, 3) if 0 <= r[1] <= 130), default=9)
        if off > .1:
            problems.append(f'The simulation still has the old {g} gripper. Run "python software/update_from_cad.py", then this again')
    return out


def grab(file, pattern, old=None):
    """numbers from a sentence in a text. Marked [text] in expected.json"""
    s = re.sub(r'\s+', ' ', open(os.path.join(ROOT, *file.split('/')), encoding='utf8').read())
    m = re.search(pattern, s)
    if not m:
        problems.append(f'{file}: the sentence with this number is gone or changed: {pattern}')
        return old
    v = [float(q) for q in m.groups()]
    return v[0] if len(v) == 1 else v


BOARD, CONTROL, FIRMWARE, SHARED, FINGERS, PARKING = ('electrical/olga_board/README.md', 'software/firmware_ak/CONTROL.md', 'software/firmware_ak/README.md', 'mechanical/common/OLGA_SHARED.md',
                                                      'mechanical/common/FINGERS.md', 'software/registers/README.md')

# Strength runs, when they exist: dev/simulation/fea/results/<file>.json. key of a value below: {gripper: (file, name of the stiffness probe, N in that run, N wanted)}
# The movement then replaces the one of calc.py. Example: 'flex_50': {'rail': ('rail_grip_100N', 'pad', 100, 50)}
FEA = {}


def fea(key, g):
    """mm from a strength run, None if there is no such file yet"""
    q = FEA.get(key, {}).get(g)
    f = q and os.path.join(ROOT, 'dev', 'simulation', 'fea', 'results', q[0] + '.json')
    if not q or not os.path.exists(f):
        return None
    for case in json.load(open(f, encoding='utf8'))['cases'].values():
        if q[1] in case.get('stiffness', {}):
            return case['stiffness'][q[1]]['moves_mm'] * q[3] / q[2]
    problems.append(f'{q[0]}.json has no stiffness called {q[1]}')
    return None


# ================================================================ the values
def r(x, n=2):
    """n digits that count"""
    return x if not x or math.isinf(x) else round(x, n - 1 - int(math.floor(math.log10(abs(x)))))


def build(old):
    C, V, H = {g: calc(g) for g in GRIPPERS}, {g: cad(g, old) for g in GRIPPERS}, {g: F.Hand(g) for g in GRIPPERS}
    S = simulate() or old.get('_simulated')
    if not S:
        sys.exit('ERROR: no C++ compiler and no older simulated values. Install g++ or run: pip install ziglang')
    values, checks, facts = {}, {}, []
    top = {g: 130 if H[g].d.get('park') else 140 for g in GRIPPERS}    # a parked hand does not close, so the Link starts a little further in
    both = lambda f: {g: f(g) for g in GRIPPERS}
    calc_py = lambda g: f'mechanical/{g}/calc.py'

    def value(key, test, text, unit, stop_if, side, good=None):
        """side(gripper) = (value, accept, stop, kind, source)"""
        values[key] = dict(test=test, text=text, unit=unit, **({'good': good} if good else {}), stop_if=stop_if,
                           **{g: dict(zip(('value', 'accept', 'stop', 'kind', 'source'), side(g))) for g in GRIPPERS})

    def fact(test, text, unit, side, kind, source):
        """a number that the builder needs for the test, but that is not measured in it"""
        facts.append(dict(test=test, text=text, unit=unit, **both(side), kind=kind, source=source))

    def check(test, item, how, unit, low, high, source='', only=None):
        checks.setdefault(test, []).append(dict(item=item, how=how, unit=unit, low=low if low is None else round(low, 3), high=high if high is None else round(high, 3), source=source, **({'only': only} if only else {})))

    def yes(test, item, how, source='', only=None):
        check(test, item, how, '1 = yes', 1, 1, source, only)

    def note(test, item, how, unit='write it down', source='', only=None):
        """nobody knows the answer yet. Every reading is fine"""
        check(test, item, how, unit, None, None, source, only)

    # ------------------------------------------------ T03, T04: the motor
    amp, rad = grab(CONTROL, r'With ([\d.]+) A of current noise and ([\d.]+) rad/s of speed noise', [.05, .02])
    say = f'not known. {CONTROL}: works up to %s, false stops at twice that'
    value('noise_current', 'T03', 'Noise of the motor current signal, standard deviation', 'A', 'above', lambda g: (None, None, amp, 'text', say % f'{amp:g} A'))
    value('noise_speed', 'T03', 'Noise of the motor speed signal, standard deviation', 'rad/s', 'above', lambda g: (None, None, rad, 'text', say % f'{rad:g} rad/s'))
    table = float(re.search(r'AK45_10\{"[^"]+", (?:[\d.]+f, ){5}([\d.]+)f', open(os.path.join(ROOT, 'software/firmware_ak/lib/ak45_can/src/ak45_can.h'), encoding='utf8').read())[1])
    page = F.AK45['kt'] * F.AK45['ratio']
    value('torque_per_amp', 'T04', 'Torque of the motor for each ampere of motor current', 'N m/A', 'outside',
          lambda g: (table, .15, [round(.7 * table, 1), round(1.3 * table, 1)], 'maker', f'the CAN table of the maker says {table:g}, his product page {page:.2f}'))
    value('motor_friction', 'T04', 'Friction inside the motor', 'N m', 'above', lambda g: (F.AK45['backdrive'], .05, .25, 'maker', 'back-drive torque on the product page'), 'low')
    one = F.ak45_hold(1.0)['amp']
    value('supply_1Nm', 'T04', 'Current from the 24 V supply at 1 N m, standing still', 'A', 'above',
          lambda g: (one, .05, round(2.3 * one, 2), 'calculated', 'winding loss from the motor constant + 1.5 W (mechanical/common/hand_calc.py). 1.5 times as much if the maker counts the winding for each phase'), 'low')

    # ------------------------------------------------ T06: closing without power
    thin = [a / H['rail'].spring(o) for a, o in zip(C['rail']['thin_spring_N'], (0, 70, 140))]
    weak = {'rail': lambda o: thin[0] + (thin[1] - thin[0]) * o / 70 if o <= 70 else thin[1] + (thin[2] - thin[1]) * (o - 70) / 70, 'link': .5}
    WEAK_FROM = 100

    def shut(g, start, springs=1.0):
        t = [H[g].close(start, v, springs, d)[0] for v, d in ((F.THRESHOLDS[0], .7), (F.THRESHOLDS[1], 1.0), (F.THRESHOLDS[2], .7))]
        bad = H[g].close(start, springs=springs, brake=False)[0]       # only the clamp diode helps
        return t[1], max(t[0] - t[1], t[1] - t[2]) + .05, math.sqrt(t[2] * bad)      # stop: half way (on a log scale) between the fastest good brake and no brake
    of = 'expected_calc.py, brake Q1 starts at 2 to 4 V. Stop: half way to a hand without brake'

    def side(g):
        t, a, s = shut(g, WEAK_FROM, weak[g])
        return round(t, 2), round(a, 2), round(s, 2), 'calculated', of
    value('shut_weak', 'T06', f'Weak springs, no power, from {WEAK_FROM} mm: time to close', 's', 'below', side, 'high')

    def side(g):
        t, a, s = shut(g, top[g])
        return round(t, 2), round(a, 2), round(s, 2), 'calculated', f'from {top[g]} mm. {of}'
    value('shut_time', 'T06', 'All springs, plug pulled: time to close', 's', 'below', side, 'high')

    def side(g):
        a, b = (H[g].close(top[g], robot=F.MOTOR_LETS_GO, port=c)[0] for c in (1e-5, 1e-3))
        bad = H[g].close(top[g], brake=False)[0]
        return round((a + b) / 2, 2), round(abs(a - b) / 2 + .05, 2), round(math.sqrt(b * bad), 2), 'calculated', f'from {top[g]} mm. A capacitor of 10 to 1000 uF behind the plug keeps the brake waiting (size not known)'
    value('shut_off', 'T06', 'All springs, plug stays in and the supply is switched off: time to close', 's', 'below', side, 'high')
    fact('T06', 'Weak springs for the first try', '', lambda g: {'rail': 'only the thin spring (9664K17) in both jaws', 'link': 'the spring on one side only, the other side without'}[g], 'calculated', 'one thin spring in one jaw alone is too weak, friction would hold the Rail open')
    fact('T06', f'They push each finger with, {WEAK_FROM} mm open', 'N', lambda g: round(H[g].spring(WEAK_FROM) * (weak[g](WEAK_FROM) if callable(weak[g]) else weak[g])), 'calculated', 'springs of motion.json')
    fact('T06', 'If the brake does not work, weak springs close in only', 's', lambda g: round(H[g].close(WEAK_FROM, springs=weak[g], brake=False)[0], 2), 'calculated', 'expected_calc.py')
    fact('T06', 'If the motor does not feed its plug, there is no brake at all. Weak springs then', '', lambda g: '{0:.2f} s, {2:.0f} mm/s'.format(*H[g].close(WEAK_FROM, springs=weak[g], brake=False, diode=None)), 'calculated', 'T02 A1 and T05 G2 find this out before any spring is in')
    foam = lambda g, **k: H[g].close(top[g], upto=60, **k)[0]
    fact('T06', '**First try with foam of 60 mm:** time until the pads touch it, plug pulled, brake works', 's', lambda g: ' to '.join(f'{foam(g, threshold=v):.2f}' for v in F.THRESHOLDS[::-2]), 'calculated', 'expected_calc.py. The limits of the first table count for the whole way, not for a try with foam')
    fact('T06', 'The same, supply switched off and plug left in, brake works', 's', lambda g: ' to '.join(f'{foam(g, robot=F.MOTOR_LETS_GO, port=c):.2f}' for c in (1e-3, 1e-5)), 'calculated', 'expected_calc.py')
    fact('T06', 'The same, brake does not work', 's', lambda g: round(foam(g, brake=False), 2), 'calculated', 'expected_calc.py')
    fact('T06', 'All springs, brake works: speed of a finger at the end', 'mm/s', lambda g: ' to '.join(f'{r(H[g].close(top[g], v)[2]):.0f}' for v in F.THRESHOLDS[::2]), 'calculated', 'expected_calc.py')
    fact('T06', 'All springs, Q1 does not work', '', lambda g: '{0:.2f} s, {2:.0f} mm/s'.format(*H[g].close(top[g], brake=False)), 'calculated', 'only the diode D2 helps')
    fact('T06', '**24 V still there, motor driver dead. Nothing stops this**', '', lambda g: '{0:.2f} s, {2:.0f} mm/s'.format(*H[g].close(top[g], robot=24.0)), 'calculated', 'Q1 waits until the motor side is above 24 V')

    # ------------------------------------------------ T08, T09, T10: play, stiffness, stopping
    def side(g):
        p = C[g]['play grip direction, with springs']['p95'] if g == 'rail' else C[g]['play_typical_high'][1]
        return round(p, 2), max(.03, round(p / 2, 2)), .3, 'calculated', f'{calc_py(g)}, 95 of 100 hands are better. ' + ('The springs press the gears to one side' if g == 'rail' else 'The springs press the rollers against one side of the groove')
    value('play', 'T08', 'Play of one fingertip, worst place', 'mm', 'above', side, 'low')
    fact('T08', 'Play if the springs did not press', 'mm', lambda g: round(C[g]['play grip direction, no springs']['p95'] if g == 'rail' else C[g]['play_no_springs'][1], 2), 'calculated', 'calc.py of the gripper')
    fact('T08', 'Torque of the motor to hold 130 mm open. For ever it may give', 'N m', lambda g: f'{H[g].spring(130) * H[g].slope(130) / 1000:.2f}, {H[g].for_ever:.2f}', 'calculated', 'motion.json')

    def side(g):
        f = fea('flex_50', g)
        if f is None:
            f = C['rail']['flex_grip'] if g == 'rail' else C['link']['give_50N'] + 50 * C['rail']['finger_mm_per_N']
        if g == 'link':                                                      # two calculations far apart, so a range: without and with the tilt of the bearings in the plastic
            with open(os.path.join(ROOT, 'dev', 'simulation', 'fea', 'olga', 'results', 'numbers_fea_link.json'), encoding='utf8') as h:
                most = json.load(h)['fea.link_give_grip_50N_mm'][0]
            return (round((f + most) / 2, 2), round((most - f) / 2, 2), r(2 * most), 'calculated',
                    f'from {f:.2f} ({calc_py(g)} {C["link"]["give_50N"]:.2f} + hard finger {50 * C["rail"]["finger_mm_per_N"]:.2f}) to {most:.2f} (whole hand with bearings that tilt, dev/simulation/fea/olga/results/link.md)')
        f = r(f)
        return f, round(f / 3, 2), r(2 * f), 'calculated', f'{calc_py(g)}, jaw, rails, body, teeth and finger'
    value('flex_50', 'T09', 'Bend of one fingertip from 0 to 50 N, hard 62 mm finger included, motor taken out', 'mm', 'above', side, 'low')
    fact('T09', 'The motor gives way under 50 N on one finger, at 10 / 70 / 130 mm', 'mm', lambda g: ' / '.join(f"{S[g][f'gives_way_50N_mm_{o}']:.2f}" for o in (10, 70, 130)), 'simulated', 'expected_sim.cpp')

    def side(g):
        v = math.radians(.1) * max(H[g].slope(o) for o in (30, 60, 100))
        return round(v, 2), round(.6 * v, 2) or .02, .3, 'estimate', 'as much as 0.1 degree of the motor'
    value('repeat_3s', 'T10', 'Repeatability of the opening, 3 x standard deviation', 'mm', 'above', side, 'low')
    value('lost_motion', 'T10', 'Difference between closing and opening to the same target', 'mm', 'above',
          lambda g: (round(S[g]['lost_motion_mm'], 2), round(.5 * S[g]['lost_motion_mm'], 2), round(3 * S[g]['lost_motion_mm'], 1), 'simulated', 'expected_sim.cpp: friction keeps the motor a little short of its target'), 'low')

    # ------------------------------------------------ T11, T12: force
    lo, hi = grab(CONTROL, r'torque constant that is 11 % off makes the force (\d+) to (\d+) % off', [9, 13])
    value('force_slope', 'T11', 'Measured force divided by commanded force, slope of the line', '', 'outside', lambda g: (1.0, .15, [.6, 1.4], 'text', f'{CONTROL}: {lo:.0f} to {hi:.0f} % off if the torque constant is 11 % off'))

    def side(g):
        f = H[g].friction(40, 50)
        return r(.6 * f), r(.45 * f), 15, 'estimate', f'a good half of the friction between motor and pad, {f:.1f} N (expected_calc.py)'
    value('force_scatter', 'T11', 'Scatter of the force, 2 x standard deviation', 'N', 'above', side, 'low')
    value('force_min', 'T11', 'Force that comes out when 10 N are asked for', 'N', 'above',
          lambda g: (round(S[g]['peak_worst_N_25'], 1), round(H[g].friction(40, 10)), 40, 'simulated', 'expected_sim.cpp. Accepted: the friction between motor and pad'), 'low')
    value('force_even', 'T12', 'Largest difference of the force between the openings', '%', 'above',
          lambda g: (10, 8, 40, 'estimate', 'the firmware takes springs and leverage out by a table, 10 % tolerance of the springs is left'), 'low')
    touch = grab('SAFETY.md', r'Touch a part with \*\*(\d+) N or less\*\*', 30)
    fact('T11', 'Most force when one finger alone touches. The firmware does not know this case', 'N', lambda g: touch, 'text', 'decision of the design (SAFETY.md)')
    if all(H[g].limit(40, 'torque_limit_one_printed_finger') for g in GRIPPERS):
        fact('T11', 'Motor torque that one printed finger alone may see, 40 mm', 'N m', lambda g: round(H[g].limit(40, 'torque_limit_one_printed_finger'), 2), 'calculated', 'torque_limit_one_printed_finger in motion.json')

    # ------------------------------------------------ T13, T14: speed and contact
    for key, name, way in (('stroke_open', 'opening', 'open'), ('stroke_close', 'closing', 'close')):
        value(key, 'T13', f'Full stroke, {name}', 's', 'above', lambda g, w=way: (r(S[g][f'{w}_s_100']), round(.2 * S[g][f'{w}_s_100'] + .05, 2), round(2.5 * S[g][f'{w}_s_100'], 1), 'simulated', 'expected_sim.cpp, 1 A limit, BRAKE_WATTS 0'), 'low')
    value('peak_supply', 'T13', 'Highest supply current in a full stroke', 'A', 'above', lambda g: (r(max(S[g]['open_peak_A'], S[g]['close_peak_A'])), .15, 1.3, 'simulated', 'expected_sim.cpp. The firmware keeps it at 1 A or less for the CR3'), 'low')
    fact('T13', 'Closing once T06 has passed and BRAKE_WATTS is 1', 's', lambda g: r(S[g]['close_s_brake1_100']), 'simulated', 'expected_sim.cpp')
    fact('T13', 'Opening / closing at 25 and 50 % speed', 's', lambda g: ', '.join(f"{S[g][f'open_s_{p}']:.1f} / {S[g][f'close_s_{p}']:.1f}" for p in (25, 50)), 'simulated', 'expected_sim.cpp')
    for v in (25, 50, 100):
        def side(g, v=v):
            m, w = S[g][f'peak_mean_N_{v}'], S[g][f'peak_worst_N_{v}']
            return round(m, 1), round(w - m + .15 * m + 2, 0), round(max(40, 3 * m), -1), 'simulated', 'expected_sim.cpp, hard block, mean of six touches'
        value(f'peak_{v}', 'T14', f'Contact peak, 10 N asked, {v} mm/s', 'N', 'above', side, 'low')

    # ------------------------------------------------ T15, T16: slip and power cut
    mu = json.load(open(os.path.join(ROOT, 'dev/simulation/mujoco/config/parts.json'), encoding='utf8'))['materials']
    for key, name, m in (('mu_steel', 'dry steel', 'metal'), ('mu_plastic', 'hard plastic', 'plastic'), ('mu_card', 'cardboard', 'cardboard')):
        value(key, 'T15', f'Friction of the plain TPU pad on {name}', '', 'below', lambda g, m=m: (mu[m]['mu'], .1, .1, 'maker', 'dev/simulation/mujoco/config/parts.json: published tests, not our pads'), 'high')
    value('mu_oil', 'T15', 'Friction of the plain TPU pad on oily steel', '', 'below', lambda g: (.2, .1, .1, 'estimate', 'half of dry steel, as in docs/studies/scripts/adaptive_calc.py'), 'high')

    def side(g):
        s, f = H[g].spring(40), H[g].friction(40, H[g].spring(40))
        return round(s), round(f + .1 * s), max(12, math.floor(.5 * s)), 'calculated', f'the springs give {s:.0f} N at 40 mm, friction can hold {f:.0f} N more or less, and springs may be 10 % off'
    for key, n in (('cut_soft', 15), ('cut_firm', 70)):
        value(key, 'T16', f'Force left on the part after a power cut, {n} N asked before, 40 mm part', 'N', 'below', side, 'high')
    kg = 9.81 / 2 / mu['metal']['mu']
    value('cut_drops', 'T16', '1 kg part dropped after a power cut, share of the tries', '%', 'above',
          lambda g: (0, 10, 10, 'calculated', f"1 kg needs {kg:.0f} N on each finger with a friction of {mu['metal']['mu']:g}, the springs give more than {math.floor(H[g].spring(40) * .9 - H[g].friction(40, 30))} N"), 'low')

    # ------------------------------------------------ T17, T18: heat, false contacts
    value('hold_current', 'T17', 'Supply current while holding 50 N', 'A', 'above', lambda g: (r(S[g]['hold_A_50']), .05, round(4 * S[g]['hold_A_50'], 1), 'simulated', 'expected_sim.cpp, 3 W for all electronics (assumed)'), 'low')

    def side(g):
        w = H[g].warmer(H[g].torque(40, 50))
        return round(w), round(.5 * w), 35, 'calculated', f"heat model of the gripper: {H[g].for_ever:g} N m end at 60 C, 50 N on 40 mm take {H[g].torque(40, 50):.2f} N m. Stop: 60 C at the plastic in a room of 25 C"
    value('rise_final', 'T17', 'Motor warmer than the room in the end, 50 N, on the bench', 'K', 'above', side, 'low')
    value('plastic_max', 'T17', 'Hottest printed part', 'C', 'above', lambda g: (F.ROOM + values['rise_final'][g]['value'], values['rise_final'][g]['accept'], 60, 'calculated', 'room 25 C + the line above. Stop: limit of motion.json'), 'low')
    fact('T17', 'Force that may stay for ever on a 40 mm part, each finger', 'N', lambda g: round(H[g].pad(40, H[g].for_ever)), 'calculated', 'for_ever_Nm in motion.json')
    fact('T17', 'May stand open for ever up to', 'mm', lambda g: f'{H[g].wait_opening()}' + (', or parked' if H[g].d.get('park') else ''), 'calculated', 'motion.json')
    value('false_stops', 'T18', 'Strokes that stop although nothing is there', '%', 'above', lambda g: (0, 1, 2, 'text', f'{CONTROL}: none in the simulation as long as the noise stays below the limits of T03'), 'low')

    # ------------------------------------------------ T19 to T21
    value('bump_shift', 'T19', 'Lasting shift of the fingertip after 5 bumps of 50 N, worst direction', 'mm', 'above', lambda g: (0, .05, .1, 'estimate', 'goal of the design: everything comes back, 0.1 mm at most'))
    sideways = grab(SHARED, r'at most (\d+) N from the side at a fingertip', 50)
    fact('T19', 'Most force from the side on one fingertip', 'N', lambda g: sideways, 'text', f'{SHARED}: the screws in the foot are the weak point')
    picks = {}
    f = os.path.join(ROOT, 'dev/simulation/mujoco/results/comparison.json')
    for q in json.load(open(f, encoding='utf8')) if os.path.exists(f) else []:
        if q.get('bin') == 'shallow':
            picks[q['gripper']] = q['grips']['pct'], q.get('status', '')
    g0 = next(iter(picks), None)
    value('pick_ok', 'T20', 'Parts picked at the first try', '%', 'below',
          lambda g: (*((round(picks[g][0]), 10, 75, 'simulated', f'dev/simulation/mujoco, share of grips that worked, other parts, {picks[g][1]}. A rough hint only') if g in picks else
                       (round(picks[g0][0]), 10, 75, 'simulated', f'no run with this gripper yet, taken from {g0}. A rough hint only') if g0 else (None, None, 75, 'estimate', 'no simulation yet')),), 'high')
    out = {q['gripper']: q['parts_moved']['pct'] for q in (json.load(open(f, encoding='utf8')) if os.path.exists(f) else []) if q.get('bin') == 'shallow' and 'parts_moved' in q}
    if all(g in out for g in GRIPPERS):
        fact('T20', 'Parts that came out of the bin at all', '%', lambda g: round(out[g]), 'simulated', 'dev/simulation/mujoco. The program could not reach the others and did not try them. If you count such a part as 0, expect this number and not the one above')
    value('wear_play', 'T21', 'Play gained from the first to the last check', 'mm', 'above', lambda g: (None, None, .1, 'estimate', 'not calculated'))
    value('wear_force', 'T21', 'Change of the force at 50 N from the first to the last check', '%', 'outside', lambda g: (0, 10, [-20, 20], 'calculated', f'the springs stay below their endless-life limit ({calc_py(g)})'))

    # ------------------------------------------------ T22 to T24: samples
    sys.path.insert(0, os.path.join(ROOT, 'dev', 'simulation', 'fea'))
    q = next(n.value for n in ast.parse(open(os.path.join(ROOT, 'dev/simulation/fea/materials.py'), encoding='utf8').read()).body if isinstance(n, ast.Assign) and any("'petcf'" in ast.dump(k) for k in getattr(n.value, 'keys', [])))
    pet = {k.arg: k.value for k in next(v for k, v in zip(q.keys, q.values) if k.value == 'petcf').keywords}
    num = lambda n: ast.literal_eval(n)
    short = {n: next(num(k.value) for k in pet[n].keywords if k.arg == 'short') for n in ('along', 'across')}
    for key, n, name in (('bend_flat', 'along', 'flat'), ('bend_up', 'across', 'upright (layers carry the pull)')):
        a = short[n]
        value(key, 'T22', f'Bending strength, bar printed {name}', 'MPa', 'below', lambda g, a=a: (round(3.1 * a), round(.5 * a), 2 * a, 'estimate', f'dev/simulation/fea/materials.py allows {a:g} MPa, about a third of the breaking value'), 'high')
    for key, n, name in (('E_flat', 'E', 'flat'), ('E_up', 'Ez', 'upright')):
        e = num(pet[n])
        value(key, 'T22', f'Stiffness E, bar printed {name}', 'MPa', 'below', lambda g, e=e: (e, .2 * e, round(.55 * e, -2), 'estimate', 'dev/simulation/fea/materials.py'), 'high')
    fact('T22', 'Allowed in the calculations: flat / upright', 'MPa', lambda g: f"{short['along']:g} / {short['across']:g}", 'estimate', 'dev/simulation/fea/materials.py')
    fact('T22', 'So a bar 10 x 4 breaks at about: flat / upright', 'N', lambda g: ' / '.join(f"{2 * 10 * 4 ** 2 * 3.1 * short[n] / 3 / 64:.0f}" for n in ('along', 'across')), 'calculated', 'force = 2 x width x thickness^2 x strength / 3 / span')
    pull = math.pi * 4.7 * 4.3 * 10
    value('insert_pull', 'T23', 'M3 insert pulls out at', 'N', 'below', lambda g: (round(pull, -1), 200, 300, 'estimate', 'the plastic round an insert of 4.7 x 4.3 mm shears at 10 MPa (careful guess)'), 'high')
    value('seat_sink', 'T24', 'Bearing 16 x 5 sinks into its printed seat, 100 N for 24 h', 'mm', 'above', lambda g: (.03, .02, .1, 'estimate', 'docs/studies/pivots.md: 0.14 mm at the fingertip, divided by 4 for the leverage' + ('. The Rail has no such seat' if g == 'rail' else '')), 'low')

    # ================================================================ the lists to tick off
    low24, high24 = grab(BOARD, r'pin 1 to pin 2 \| \*\*(\d+) to ([\d.]+) V\*\*', [23, 26.5])
    ceiling = grab(BOARD, r'More than (\d+) V is too much', 28)
    tip = float((re.search(r'tip ([\d.]+) deep', C['link']['text']) or [0, 4.75])[1])
    flange = grab(SHARED, r'M6 x 10 goes ([\d.]+) in', 6.3)
    coil = [round(q) for q in C['link']['spring_N']]
    yes('T01', 'A1. Motor label says AK45-10 V3.0 KV75 and 24 V', 'read it, take a photo')
    check('T01', 'A2. Depth of the threaded holes in the outer ring of the motor', 'thin rod and caliper', 'mm', math.ceil(tip * 10 + 1) / 10, None, f'the M2.5 x 8 go {tip:g} mm in (calc.py). Shorter hole: do not order the Motor Plate yet')
    check('T01', 'A3. Turns of an M2.5 screw in this hole, by hand, until it stops', 'count, one turn is 0.45 mm', 'turns', 3.5, None, 'only about 1.6 mm of thread in the maker model, we need all of it')
    check('T01', 'A4. Depth of the M6 threads in the flange of your robot', 'thin rod and caliper', 'mm', math.ceil(flange * 10 + 7) / 10, None, f'our screws go {flange:g} mm in, a long one 6.9. The manuals give 8 for CR3, UR3e and UR5e, and only 6 for an older UR5 CB3: grind the screws to 9.0 there ({SHARED})')
    check('T01', 'A5. Supply voltage, nothing connected', 'multimeter', 'V', 23.5, 24.5, f'more than {ceiling:.0f} V is too much for the board')
    check('T01', 'A6. Robot port: pin 5 (gray) to pin 8 (red), tool power on, gripper not connected', 'multimeter at the free wire ends of the robot cable, red probe on pin 5. **RED IS GND on this cable.** Count the pins, do not trust colors', 'V', low24, high24, f'{SHARED} and {BOARD}')
    yes('T01', 'A7. Supply: current limit set to 0.1 A, checked with the leads touching', 'look')
    yes('T01', 'B1. Every spring of the Link locked before it goes in: line of the post over the TWO lines, cable tie round both flanges', 'look, safety glasses on. Never look along the spring', f'each one pushes with {coil[0]} to {coil[1]} N', 'link')
    yes('T01', 'B2. Cable ties off, line of the post over the ONE line at each spring (WORK), gripper shut', 'look, safety glasses on', 'mechanical/link/BUILD.md, steps 12 and 13', 'link')
    steps = 'mechanical/rail/steps.json'
    pulled = grab(steps, r'Pull every bare spring plug once with (\d+) N', 80)
    thick, single, pair = grab(steps, r'thick spring with more than (\d+) N, the thin one with more than (\d+), the pair with more than (\d+)', [40, 22, 60])
    yes('T01', f'B1. Every spring plug pulled once with {pulled:.0f} N on a screw, **without a spring on it**', 'luggage scale, safety glasses on',
        f'{steps}. Never pull the springs themselves that hard, they would stay long: thick {thick:.0f} N at most, thin {single:.0f} N, both together {pair:.0f} N', 'rail')
    yes('T01', 'B2. Closed, both fingers stand the same distance from the body', 'steel rule', 'one tooth wrong is 3 mm', 'rail')
    yes('T01', 'B3. No loose screw, all nuts and screws marked with paint', 'hex key, by hand')
    check('T01', 'B4a. Finger screws M5 x 16', 'torque key, or two fingers on the short leg', 'N m', .45, grab(FINGERS, r'Tighten to about ([\d.]+) N m', .55), f'{FINGERS}: more would press the plastic flat. Again after one day')
    m4 = grab(SHARED, r'creep:\*\* ([\d.]+) N m gives', 1.0)
    check('T01', 'B4b. The four side screws of the foot, each through its glued metal strip', 'torque key. Again after one day and after one week, the plastic gives way a little', 'N m', .9 * m4, 1.1 * m4, SHARED)
    yes('T01', 'B5. Fingers move over the whole stroke without a hard spot', '**before the springs go in**, power off, slowly by hand', 'with springs in, an open hand can snap shut on your hand')
    for g in GRIPPERS:
        h, t = H[g], 135 if H[g].d.get('park') else 140
        for name, o, n in (('B6. Pull that opens the fingers from closed', 0, 1), (f'B7. Pull that holds the fingers {t} mm open', t, 0)):
            s, f = h.spring(o), h.friction(o if not (n == 0 and g == 'link') else 120, h.spring(o))
            a, b = (.85 * s, 1.15 * s + 1.5 * f) if n else (.85 * s - f, 1.15 * s + f)
            check('T01', name + ', power off', 'gripper loose on the table. One fingertip tied to a fixed hook, luggage scale on the other one, pull apart slowly', 'N', math.floor(a), math.ceil(b),
                  f'springs {s:.0f} N (15 % off is fine), friction about {f:.0f} N (motion.json)', g)
    check('T01', 'B8. Pull on the robot cable once', 'luggage scale, 5 seconds. The plug on the board must not move', 'N', 48, 52, f'{SHARED}: the margin is thin')

    # ---- T02 motor alone
    v, _ = F.turned_by_hand()
    phase = grab(FIRMWARE, r'Phase current limit: ([\d.]+) A', 2.3)
    bus = grab(FIRMWARE, r'bus current limit: ([\d.]+) A', 1.5)
    side_link, side_rail = C['link']['motor_side_N'], H['rail'].limit(0) * 1000 / C['rail_r'] if 'rail_r' in C else H['rail'].limit(0) * 1e6 / (H['rail'].slope(0) / 2) / 1000 / math.cos(math.radians(20))
    check('T02', 'A1. **Nothing connected.** Turn the output by hand, one turn in a second: volts on the two big contacts of the motor plug', 'multimeter, DC. The most important minute of this whole plan', 'V', round(.4 * v, 1), round(2 * v, 1),
          f'calculated {v:.1f} V. **0 V means: a dead motor does not feed its own plug, so the brake of the board cannot work.** Then stop and do not fit springs')
    note('T02', 'A2. Which contact was plus? 1 = the one far from the two CAN pins, 2 = the one next to them', 'the red probe is on plus when the meter shows no minus. Mark it with paint', '1 or 2', 'the maker does not publish it. Plus and minus swapped kills the motor')
    yes('T02', 'A3. Turned the other way round, the same contact is plus', 'as A1', 'the driver works as a rectifier. If the sign changes, ask the maker before you go on')
    check('T02', 'A4. Torque that turns the output, no power', 'lever and kitchen scale, 1 N m = 1020 g at 100 mm', 'N m', 0, .25, f"maker {F.AK45['backdrive']}")
    note('T02', 'A5. Ohms between the two CAN pins of the motor', 'multimeter, no power', 'ohm', f'open or 120: shunt on JP3. About 60: no shunt ({BOARD})')
    note('T02', 'A6. Answer of CubeMars: allowed side load on the output', 'write to the maker', 'N', f"we need {side_link:.0f} N (Link) in normal work, and {side_rail:.0f} N (Rail) when one finger takes the whole motor")
    check('T02', 'B1. Phase current limit in the PC tool', 'set it, switch off and on, read it back', 'A', phase - .1, phase, f'{FIRMWARE}: second limit for gears and cam')
    check('T02', 'B2. Bus current limit in the PC tool', 'the same', 'A', bus - .1, bus, FIRMWARE)
    check('T02', 'B3. Messages of the motor each second', 'PC tool: set 500, read back', 'Hz', 480, 520, FIRMWARE)
    note('T02', 'B4. CAN id of the motor', 'PC tool. The board finds it alone', 'id')
    check('T02', 'B5. 90 degrees by hand shows this angle', 'set square on the lever', 'deg', 88, 92)
    check('T02', 'B6. Angle before minus angle after 24 V off and on', 'note both', 'deg', -.3, .3, 'the firmware relies on it within one turn')
    check('T02', 'B7. The same, but turned by 180 degrees while it was off: angle seen', 'turn by hand', 'deg', 178, 182, 'the firmware knows a parked hand by it')
    check('T02', 'B8. Send 12.0 rad and read the angle back', 'PC tool, MIT mode, lever free, hands away', 'rad', 11.9, 12.1, f'12.56 or 12.5 for the full range: open question in {CONTROL}')
    note('T02', 'B9. Data wires (CAN) pulled while the motor pushes 0.5 N m on the scale: 0 = lets go, 1 = keeps pushing, 2 = brakes', 'film the scale. Decides if a part survives a broken cable', '0, 1 or 2', f'open question in {CONTROL}')
    check('T02', 'B10. Time from pulling the data wires until the motor reacts', 'from the film', 'ms', 0, 300, 'timeout set to about 100 ms')
    note('T02', 'B11. A motor fault can be cleared without switching off: 1 = yes, 0 = no', 'cause one with a very low current limit, then set the limit back', '0 or 1', f'open question in {CONTROL}')

    # ---- T05 board
    a, b = grab(BOARD, r'J1 pin 1 \(24V\) to GND \| (\d+) to (\d+) k', [3, 6])
    check('T05', 'A1. J1 pin 1 (24V) to GND', 'no power, XIAO, U2 and U4 out, ohms', 'kohm', a, b, BOARD + ', step 1')
    check('T05', 'A2. J2 pin 6 (24V) to GND, when it has stopped climbing', 'ohms', 'kohm', grab(BOARD, r'climbs while C1 charges, ends above (\d+) k', 1), None, 'step 1')
    check('T05', 'A3. U1 socket 5V to GND, and 3V3 to GND, the smaller one', 'ohms', 'kohm', grab(BOARD, r'U1 socket 5V to GND, and 3V3 to GND \| no short, above (\d+) k', 1), None, 'step 1')
    yes('T05', 'A4. No beep: 3V3 to J2 pin 6, every pad of J3 to J2 pin 6, neighbor pins of U1, U2, U4 (only U4 pins 2 and 3 may beep)', 'beeper', 'step 1')
    a = grab(BOARD, r'U1 socket D0 to GND, and D2 to GND \| (\d+) k each', 10)
    check('T05', 'A5. U1 socket D0 to GND, and D2 to GND', 'ohms', 'kohm', .9 * a, 1.1 * a, 'step 1')
    a, b = grab(BOARD, r'U1 socket D1 to GND \| (\d+) to (\d+) ohm', [430, 500])
    check('T05', 'A6. U1 socket D1 to GND', 'ohms', 'ohm', a, b, 'step 1')
    a = grab(BOARD, r'D4 to 3V3, and D5 to 3V3 \| ([\d.]+) k each', 4.7)
    check('T05', 'A7. U1 socket D4 to 3V3, and D5 to 3V3', 'ohms', 'kohm', round(.93 * a, 1), round(1.07 * a, 1), 'step 1')
    a = grab(BOARD, r'J2 pin 1 to pin 2 with a shunt on JP3 \| (\d+) ohm', 120)
    check('T05', 'A8. J2 pin 1 to pin 2 with a shunt on JP3', 'ohms', 'ohm', round(.95 * a), round(1.05 * a), 'step 1')
    a = grab(BOARD, r'Q1 middle leg to GND \| about (\d+) ohm', 1)
    check('T05', 'A9. Q1 middle leg to GND, leads of the meter taken off', 'ohms', 'ohm', .8 * a, 1.5 * a, f"step 1, R11 ({F.R11:g} ohm)")
    check('T05', 'B1. Free plug of the robot cable: pin 1 to pin 2', 'multimeter, red probe on pin 1', 'V', low24, high24, f'step 2. More than {ceiling:.0f} V is too much')
    a, b = grab(BOARD, r'pin 3 to pin 2, and pin 4 to pin 2 \| between (\d+) and (\d+) V', [0, 5])
    check('T05', 'B2. Free plug: pin 3 to pin 2, and pin 4 to pin 2', 'multimeter', 'V', a, b, 'step 2. Never 24 V')
    a, b = grab(BOARD, r'J2 pins 5 and 6 \| ([\d.]+) to ([\d.]+) V less', [.1, .4])
    check('T05', 'C1. Supply minus J2 pin 6, bench supply 24 V, limit 0.1 A', 'multimeter', 'V', a, b, 'step 3, modules still out')
    a, b = grab(BOARD, r'U3 pin 3, and U2 socket pin 3 \| ([\d.]+) to ([\d.]+) V', [4.9, 5.1])
    check('T05', 'C2. U3 pin 3', 'multimeter', 'V', a, b, 'step 3')
    a, b = grab(BOARD, r'U1 socket 5V \| ([\d.]+) to ([\d.]+) V', [4.6, 5.0])
    check('T05', 'C3. U1 socket 5V', 'multimeter', 'V', a, b, 'step 3')
    a, b = grab(BOARD, r'24 V gives ([\d.]+) to ([\d.]+) V', [2.0, 2.4])
    check('T05', 'C4. U1 socket D1', 'multimeter', 'V', a, b, 'step 3, a divider by 11')
    check('T05', 'C5. U1 socket D0 (current of the brake)', 'multimeter', 'V', 0, .02, 'step 3. More, and the supply in its limit: Q1 is broken or turned round')
    check('T05', 'C6. Reversed supply, 0.1 A limit, modules out: current', 'swap plus and minus at J1 for a moment', 'A', 0, .01, 'diode D1 blocks')
    a, b = grab(BOARD, r'XIAO in\. 3V3 reads ([\d.]+) to ([\d.]+) V', [3.2, 3.4])
    check('T05', 'D1. XIAO in: 3V3', 'switch off and wait 10 s before every module', 'V', a, b, 'step 4')
    check('T05', 'D2. U4 in: its pin 3', 'multimeter', 'V', 0, grab(BOARD, r'U4 in\. Pin 8 reads [\d.]+ V, pin 3 reads below ([\d.]+) V', .4), 'step 4')
    a = grab(BOARD, r'J2 pins 1 and 2 read about ([\d.]+) V each', 2.5)
    check('T05', 'D3. U2 in, shunt on JP3: J2 pin 1 and pin 2', 'multimeter', 'V', a - .4, a + .4, 'step 4')
    check('T05', 'D4. Current of the finished board at 24 V, no motor', 'bench supply', 'A', .01, .1, 'the 0.1 A limit of step 3 must be enough')
    for u in (18, 20, 22, 24, 26):
        check('T05', f'D5. `status` says, with the supply at {u} V', 'multimeter on the plug. USB cable with its 5 V wire cut', 'V', u - .5, u + .5, 'the firmware stops pushing below 18 V')
    a, b = grab(BOARD, r'goes into its current limit somewhere between (\d+) and (\d+) V', [2, 5])
    check('T05', 'E1. **Brake without a motor.** Robot plug out, motor out. Supply 0.3 A limit, plus to J2 pin 6, minus to J2 pin 3, turn up from 0: it goes into its limit at', 'a few seconds. Never above 8 V', 'V', a, b, 'step 5. No current up to 8 V: the brake does not work, check Q1, R9, Z1')
    a = grab(BOARD, r'U1 socket D0 to GND \| about ([\d.]+) V', .3)
    check('T05', 'E2. D0 at the same time', 'multimeter', 'V', round(.8 * a, 2), round(1.2 * a, 2), 'step 5, 1 V for each ampere')
    check('T05', 'F1. Modbus over a CR3 cable (A on pin 1), JP1 on 1-2 and 3-4: lost answers of 1000', '`python count_answers.py COM5`', 'lost', 0, 1)
    check('T05', 'F2. Modbus over a cable of a newer UR (A and B swapped), JP1 on 1-3 and 2-4: lost answers of 1000', '`python count_answers.py COM5`', 'lost', 0, 1, BOARD)
    check('T05', 'F3. 24 V switched off and on 20 times: board starts again', 'count', 'of 20', 20, 20)
    yes('T05', 'G1. **Motor lead.** Only its board end is in J2: plus of the free end is the contact that was plus in T02 A2', 'multimeter', 'step 6. Swapped wires kill the motor')
    a, b = (F.turned_by_hand(board=True, threshold=q)[0] for q in F.THRESHOLDS[::2])
    check('T05', 'G2. **Motor in, robot plug out, no power.** Turn the output by hand, one turn in a second: volts on J2 pin 6', 'multimeter. The output must feel much heavier than without the board', 'V', math.floor(a * 10 - 5) / 10, math.ceil(b * 10 + 5) / 10,
          f'calculated {a:.1f} to {b:.1f} V instead of {v:.1f}: the brake works on a real motor, and nothing can snap shut here')
    check('T05', 'G3. 24 V on, 0.5 A limit, `listen`: messages each second', 'nothing may move', '1/s', 480, 520, FIRMWARE)
    check('T05', 'G4. The same while the board sends commands', '`status`: a message every 2.0 ms. Here: 1000 / that time', '1/s', 480, 520, f'open question in {CONTROL}')
    check('T05', 'G5. Time from 24 V on to the first message of the motor', 'type `listen` as soon as the serial monitor is back, stopwatch. Five times, the longest', 's', 0, grab(CONTROL, r'it also waits up to (\d+) s for the first message', 3), 'the firmware does not wait longer')
    for g in GRIPPERS:
        yes('T05', f"G6. Output turned **{V[g]['opens']}**, seen on its turning face: the angle grows", '`listen`, turn by hand', f'this way opens the fingers (CAD). If the angle falls, **stop before homing**: it would push the wrong way. Cure: {FIRMWARE}, part 2, B5', g)
    check('T05', 'G7. `status`: current through the brake at rest', '`status`', 'A', 0, .02, 'more: switch the 24 V off at once')
    yes('T05', 'G8. `listen` says `fine`, also after 24 V off and on', 'if it says `coarse`: type `motor setup`, answer `yes` twice', f'{FIRMWARE}, part 2, B4')

    # ---- T07 first run
    first, forever = grab(PARKING, r'`HEAT_USED` starts at about (\d+) after power on', 64), 60
    longest = dict(zip(GRIPPERS, grab(CONTROL, r'Homing, at most \| ([\d.]+) s \| ([\d.]+) s', [14.4, 17.9])))
    q1 = grab(BOARD, r'metal of Q1 with a thermometer: (\d+) °?C is the most', 100)
    lo, hi = grab(FIRMWARE, r'Springs should be ([\d.]+) to ([\d.]+) x the drawing', [.7, 1.3])
    warn = grab(CONTROL, r'(\d+) % \| warning bit', 85)
    for g in GRIPPERS:
        h, s, m, t = H[g], S[g], V[g]['mass'], [q['tip'] for q in V[g]['rows']]
        wait, src = h.wait_opening(), 'expected_sim.cpp, simulated'
        check('T07', 'A1. Homing takes', f'`home {g}`, hands away, nothing between the fingers', 's', math.floor(.7 * s['homing_s']), math.ceil(longest[g] + 1), f"simulated {s['homing_s']:.0f} s, at most {longest[g]:g} s ({CONTROL})", g)
        check('T07', 'A2. `status`: springs, times the drawing', '`status`', 'x', lo, hi, FIRMWARE, g)
        check('T07', 'A3. `status`: friction', '`status`', 'N m', round(.5 * s['friction_Nm'], 2), round(1.5 * s['friction_Nm'], 2), src + '. More: something rubs', g)
        check('T07', 'A4. Opening after homing', '`status`', 'mm', round(s['after_homing_mm'] - 3), round(s['after_homing_mm'] + 3), 'it goes to a place where it may wait for ever', g)
        if h.d.get('park'):
            yes('T07', 'A5. `goto 140`, wait 3 s: `status` says parked', '`status`', CONTROL, g)
            check('T07', 'A6. **Parked, plug pulled: the hand stays open**', 'five times, foam between the fingers, wait 1 minute each', 'of 5', 5, 5, 'the last degrees of the cam are round. If it slides off, never reach into an open hand', g)
            note('T07', 'A7. Parked, no power: push one fingertip inward until the hand leaves the parking place', 'luggage scale with a flat hook, foam between the fingers, not more than 50 N. Write 50 if it stays', 'N', 'shows how much of a bump a parked hand takes', g)
            yes('T07', 'A8. Parked, 24 V on again, `on`: nothing moves and `status` says parked', '`status`', CONTROL, g)
        else:
            yes('T07', 'A5. Open at 90 mm, plug pulled: the hand closes slowly, as in T06', 'foam between the fingers', 'the Rail cannot park', g)
        check('T07', 'B1. `status`: may stand for ever up to', '`status`', 'mm', wait - 6, wait + 6, f'motion.json gives {wait} mm', g)
        check('T07', 'B2. `status`: heat, right after power on', '`status`', '%', first - 2, first + 2, 'the board assumes a motor that has worked for hours', g)
        check('T07', 'B3. 100 N on the Force Block (40 mm), right after power on: minutes until the heat warning', f'first `grip 20 30 40`. Both pads touch? Then `grip 100`. `status` every half minute, warning at {warn:.0f} %. Stop after 10 minutes', 'min', round(.6 * s['heat_warning_min'], 1), round(1.6 * s['heat_warning_min'], 1), src, g)
        check('T07', 'B4. The same after 10 minutes: force that `status` shows', 'it must get weaker slowly and never let go', 'N', math.floor(s['after_10min_N'] * .92), math.ceil(s['after_10min_N'] * 1.08), src, g)
    note('T07', 'C1. Highest volts on J2 pin 6 while the hand closes at 100 % speed', 'multimeter with peak hold, or a scope. Before you close the body, solder two thin wires to J2 pins 6 and 3', 'V', f'the motor gives power back while it brakes. {BOARD} has a calculated value. **Above {ceiling:.0f} V: stop**')
    checks['T07'][-1].update(low=low24 - 1, high=ceiling)
    check('T07', 'C2. The same when the fingers hit the Force Block at 100 mm/s and stop dead', '`goto 100`, then `grip 30 100`, not more than 30 N', 'V', low24 - 1, ceiling, 'nobody has calculated this one well')
    check('T07', 'C3. Ten full strokes at 100 % one after the other: metal of Q1', 'thin temperature sensor taped on Q1 before the body is closed', 'C', None, q1, BOARD + ', step 7')
    check('T07', 'C4. Current through the brake in these strokes', 'register 2103 or `log 10`', 'A', 0, .6, f'{BOARD}. 0 is normal as long as BRAKE_WATTS is 0')
    note('T07', 'C5. `silent 1000`, then `yes`, hand open at 100 mm: what the board says. 0 = LET GO, 1 = HELD, but WENT ON in the trial run, 2 = HELD', 'foam of 60 mm between the fingers, see step 5', '0, 1 or 2', f'open question in {CONTROL}. Here the board brakes again at once. If the cable really breaks and the motor lets go, the hand snaps shut with about {S["rail"]["can_out_mm_s"]:.0f} (Rail) or {S["link"]["can_out_mm_s"]:.0f} mm/s (Link)')
    check('T07', 'C6. Motor plate after 60 minutes standing open at the opening of B1, nothing gripped', 'sensors as in T17, on the same day', 'C', None, forever, 'this is what "for ever" must mean. Hotter: for_ever_Nm in motion.json is too high')
    for g in GRIPPERS:
        m, t, src = V[g]['mass'], [q['tip'] for q in V[g]['rows']], f"CAD (table.py through cad_values.py), {V[g]['mass']:.0f} g"
        check('T07', 'D1. Mass with hard fingers, board and cable end, without camera', 'kitchen scale', 'g', round(.94 * m, -1), round(1.06 * m, -1), src, g)
        check('T07', 'D2. Center of mass over the robot face, closed', 'hang it on a string from two points, see step 6', 'mm', round(V[g]['centre'][2] - 4), round(V[g]['centre'][2] + 4), f"CAD, {V[g]['centre'][2]:g} mm. The other two are {abs(V[g]['centre'][0]):g} and {abs(V[g]['centre'][1]):g} from the middle", g)
        check('T07', 'D3. Fingertip above the robot face, closed', 'caliper or steel rule', 'mm', round(t[0] - 1.5, 1), round(t[0] + 1.5, 1), f'CAD, {t[0]:.1f} mm', g)
        w = max(t) - min(t)
        check('T07', 'D4. Fingertip height over the stroke, highest minus lowest', 'indicator' if w < 1 else 'steel rule', 'mm', max(0, round(w - 1.5, 1)), round(w + (1.5 if w > 1 else .2), 1), f'CAD, {w:.1f} mm', g)
    check('T07', 'D5. Gap between the pads at the foot when the tips just touch', 'feeler gauge', 'mm', 0, .3, 'pads parallel within 0.3 degrees')
    check('T07', 'D6. Largest opening', 'caliper between the pads', 'mm', 138, 142)

    limits = dict(cut_from_mm=top, weak_from_mm=WEAK_FROM, allowed_flat_MPa=short['along'], allowed_upright_MPa=short['across'], rise_K=35, force_block_mm=40)
    new = dict(_about='Expected values and stop limits of all tests, written by update_expected.py. Do not edit: change the source or the script and run it again. '
                      'value = calculated, accept = how far a measurement may be away and still count as the same, stop = something is wrong, good = low or high: better in that direction is fine too. '
                      'kind says where a number comes from, "text" = read from a sentence, no file holds it as a number.',
               _date=None, _status='Everything calculated or simulated from the CAD, the board and the firmware of that day. Nothing was measured.',
               limits=limits, values=values, checks=checks, facts=facts, _simulated=S, _cad=V)
    return json.loads(json.dumps(new))


# ================================================================ comparing and writing
def flat(x, name=''):
    if isinstance(x, dict):
        return {k: v for key, q in x.items() for k, v in flat(q, f'{name} {key}'.strip()).items()}
    if isinstance(x, list) and x and isinstance(x[0], dict):
        return {k: v for q in x for k, v in flat({a: b for a, b in q.items() if a != 'item' and a != 'text' and a != 'test'}, f"{name} {q.get('item') or q.get('text')} {q.get('only', '')}".strip()).items()}
    return {name: x}


def differences(old, new):
    a, b = (flat({k: v for k, v in d.items() if not k.startswith('_')}) for d in (old, new))
    return [f'{k}: {a.get(k, "new")} -> {b.get(k, "gone")}' for k in [*a, *(q for q in b if q not in a)] if a.get(k) != b.get(k) or (k in a) != (k in b)]


def followers(write):
    """protocols and empty sheets, all made from expected.json. Returns what is out of date (write = and puts it right)"""
    import importlib
    import plan
    importlib.reload(plan)
    late = [os.path.basename(f) for f in plan.text(write)]
    for g in GRIPPERS:
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            plan.make(g, tmp, seed=1)
            for f in sorted(glob.glob(os.path.join(tmp, '*.csv'))):
                s, there = open(f, encoding='utf-8-sig').read(), os.path.join(HERE, 'sheets', g, os.path.basename(f))
                if not os.path.exists(there) or open(there, encoding='utf-8-sig').read() != s:
                    late.append(f'sheets/{g}/{os.path.basename(f)}')
                    if write:
                        os.makedirs(os.path.dirname(there), exist_ok=True)
                        open(there, 'w', encoding='utf-8-sig', newline='\n').write(s)
    return late


def main(a):
    if set(a) - {'--check', '--values'}:
        sys.exit(__doc__)
    t0, check = time.time(), '--check' in a
    old = json.load(open(FILE, encoding='utf8')) if os.path.exists(FILE) else {}
    new = build(old)
    diff = differences(old, new)
    for q in diff[:400]:
        print('  ' + q[:230])
    new['_date'] = str(datetime.date.today()) if diff or not old.get('_date') else old['_date']
    if not check:
        with open(FILE, 'w', encoding='utf8', newline='\n') as f:
            json.dump(new, f, indent=1, ensure_ascii=False)
            f.write('\n')
    late = followers(not check)
    for q in problems:
        print('LOOK: ' + q)
    print(f"{len(new['values'])} values, {sum(map(len, new['checks'].values()))} checks. {len(diff)} numbers or texts {'would change' if check else 'changed'}, {len(late)} protocols and sheets {'are out of date' if check else 'written again'}"
          + (': ' + ', '.join(late[:6]) + (' ...' if len(late) > 6 else '') if late else ''))
    if not check and '--values' not in a:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'example_made_up', 'make_example.py')], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace', env=os.environ | {'PYTHONIOENCODING': 'utf8', 'PYTHONDONTWRITEBYTECODE': '1'})
        if r.returncode:
            sys.exit('ERROR in example_made_up/make_example.py:\n' + r.stderr[-1500:])
        print('made up example written again')
    print(f'{time.time() - t0:.0f} s. Calculated and simulated, nothing was measured')
    return 1 if problems or check and (diff or late) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
