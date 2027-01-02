"""Control program, board, robot models. The brake is calculated here, live: its program needs only some seconds and writes no file."""
import functools
import glob
import os
import re

from .core import HAND, ROOT, Campaign, Chart, listed, load, program, text
from .grip_and_motion import H, TEST3 as SAME_TEST, THREE, pairs, said, sim, span, value

TITLE = 'Control and electronics'
INTRO = """
The real control program ran against a calculated hand in the computer. So we could try things that would hurt a real one: hard contact, a power cut, a broken wire.
"""
TEST = SAME_TEST | dict(more=[('the control program', 'software/firmware_ak/CONTROL.md'), ('test: force', 'dev/tests/protocols/4_force.md')])
B, S = 'electrical/olga_board/design/', 'software/firmware_ak/'


# ================================================================ first touch and asked force, from dev/tests/expected.json
SPEEDS = (25, 50, 100)


def asked(c):
    """N that the first touch was asked for, from the text of the value"""
    return float(re.search(r'([\d.]+) N asked', c.get()['values']['peak_50']['text'])[1])


def peak_rows(c, name='peak_mean_N'):
    return [(f'Fingers close with {v} mm/s', {h: sim(c, h, f'{name}_{v}') for h in THREE}) for v in SPEEDS]


def peak_charts(c):
    rows, a = peak_rows(c), asked(c)
    slow, fast = max(rows[0][1].values()), max(rows[-1][1].values())
    title = f'Closing fast makes the first touch {fast / a:.1f} times as hard as asked' if fast > 1.2 * a else 'The first touch is about as hard as asked'
    return [Chart('contact_peak', f'Highest force at the first touch when {a:g} N are asked. ' + said(rows, '{:.1f} N'), lambda T: T.bar_rows(title, 'Highest force of each finger on a hard block, middle of 6 touches.', pairs(T, rows, '{:.1f} N'), limit=a, limit_name=f'asked: {a:g} N'))]


def peak_meaning(c):
    rows, a = peak_rows(c), asked(c)
    ok = [v for v, (_, r) in zip(SPEEDS, rows) if max(r.values()) < 1.1 * a]
    return ((f'Close with {max(ok)} mm/s or slower when a part breaks easily: then the first touch is not much harder than the force that you ask for. ' if ok else 'At every speed the first touch is harder than the force that you ask for. ')
            + f'At {SPEEDS[-1]} mm/s it reaches {listed([f"{rows[-1][1][h]:.0f} N ({HAND[h]})" for h in THREE])} instead of {a:g} N, because the turning motor cannot stop at once. The program sees the touch and lets the force down again.')


def asked_table(c):
    v = lambda k, form: [f'{value(c, k, h):{form}}' for h in THREE]
    kind = lambda k: {'text': 'written in the description of the control program', 'simulated': 'simulated', 'estimate': 'our guess', 'calculated': 'calculated'}.get(value(c, k, 'link', 'kind'), value(c, k, 'link', 'kind'))
    rows = [(c.get()['values'][k]['text'].replace(' commanded ', ' asked '), *(f'{q}{" " + u if u else ""}' for q in v(k, f)), kind(k)) for k, f, u in (('force_min', '.1f', 'N'), ('force_slope', '.2f', ''), ('force_scatter', '.1f', 'N'), ('force_even', '.0f', '%'))]
    return [('All numbers, and where each one comes from', ['', *(HAND[h] for h in THREE), 'Kind'], rows)]


def least(c):
    return float(re.search(r'when ([\d.]+) N', c.get()['values']['force_min']['text'])[1])


def asked_charts(c):
    a, r = least(c), {h: value(c, 'force_min', h) for h in THREE}
    off = max(abs(q - a) for q in r.values())
    return [Chart('force_asked', f'{a:g} N asked: ' + ', '.join(f'{HAND[h]} gives {r[h]:.1f} N' for h in THREE) + '.',
                  lambda T: T.bar_rows(f'Asked for {a:g} N, all three hands stay within {off:.1f} N', 'Force of each finger on a hard block after the first touch.', pairs(T, [(f'{a:g} N asked', r)], '{:.1f} N'), limit=a, limit_name=f'asked: {a:g} N'))]


def asked_meaning(c):
    a, r, s = least(c), {h: value(c, 'force_min', h) for h in THREE}, {h: value(c, 'force_scatter', h) for h in THREE}
    return (f'In the simulation you get the force that you ask for: {listed([f"{r[h]:.1f} N on {HAND[h]}" for h in THREE])} for {a:g} N. '
            f'On a real hand expect every grip to be up to {listed([f"{s[h]:.1f} N ({HAND[h]})" for h in THREE], "or")} higher or lower, because friction holds back a part of the force. We measure no force: the hand works it out from the current of the motor.')


# ================================================================ the brake, calculated live
@functools.lru_cache(None)
def brake():
    """[(name, (s to close, mm/s at the end, A, V, J in the switch, J in the resistor))]"""
    P = program(B + 'brake_sim.py')
    return P, [('No brake, no clamp diode', P.power_cut('none')), ('Only the clamp diode helps', P.power_cut('clamp')), ('Brake works, switches early', P.power_cut('mosfet', 1.0, 2.0)), ('Brake works, switches late', P.power_cut('mosfet', 1.0, 4.0)),
               ('24 V stay on, motor driver dead', P.power_cut('mosfet', 1.0, 4.0, v_robot=24.0))]


def brake_charts(c):
    P, R = brake()
    v = {n: q for n, q in R}
    slow, free, on = max(v['Brake works, switches early'][1], v['Brake works, switches late'][1]), v['No brake, no clamp diode'][1], v['24 V stay on, motor driver dead'][1]
    a = [(n, q[1]) for n, q in R]
    b = [(n, q[3]) for n, q in R]
    return [Chart('brake_speed', 'Speed of a finger at the end: ' + '; '.join(f'{n} {q:.0f} mm/s' for n, q in a) + '.',
                  lambda T: T.bar_rows(f'The brake slows the fingers from {free:.0f} to {slow:.0f} mm/s', 'Speed of a finger at the end, when a wide open hand falls shut without power.', [(n, q, T.same, f'{q:.0f} mm/s') for n, q in a])),
            Chart('brake_voltage', 'Highest voltage on the board: ' + '; '.join(f'{n} {q:.0f} V' for n, q in b) + '.',
                  lambda T: T.bar_rows(f'Without brake and clamp the motor makes {b[0][1]:.0f} V', 'Highest voltage on the 24 V line of the board while the springs turn the motor.', [(n, q, T.same, f'{q:.0f} V') for n, q in b], limit=30.0, limit_name='30 V, the clamp diode starts'))]


def brake_meaning(c):
    P, R = brake()
    v = dict(R)
    e, l, on = v['Brake works, switches early'], v['Brake works, switches late'], v['24 V stay on, motor driver dead']
    now = {h: max(r[3] for r in load(f'mechanical/{h}/motion.json')['curve']) for h in H}
    return (f'With the brake an open hand closes in {span(min(e[0], l[0]), max(e[0], l[0]), ".1f")} s. That is slower, but it can still pinch you. Without it the hand shuts in {v["No brake, no clamp diode"][0]:.2f} s.\n\n'
            f'**The weak point:** when the robot power stays on and only the motor driver is dead, the brake does not work. The fingers then still reach {on[1]:.0f} mm/s, and the hand is closed after {on[0]:.2f} s. Never put a finger into an open hand that has power.\n\n'
            f'This study uses springs of {P.F0 + P.F1:.0f} N open and {P.F0:.0f} N closed. The springs of today push with {" and ".join(f"{now[h]:.0f} N ({HAND[h]})" for h in H)} when the hand is wide open. '
            + ('So take the times of this chart only as a rough guide.' if max(now.values()) <= P.F0 + P.F1 else '**That is more than in this study, so a real hand closes faster than in this chart.**') + ' The numbers for each hand are on the page [grip and motion](docs/results/grip_and_motion.md#what-happens-when-the-power-goes-away).')


def brake_table(c):
    P, R = brake()
    w, z = P.first_pulse(cap=100e-6), P.first_pulse()
    return [('All numbers of the charts', ['Case', 'Closed after', 'Speed at the end', 'Highest current', 'Highest voltage', 'Heat in the switch', 'Heat in the resistor'], [(n, f'{q[0]:.2f} s', f'{q[1]:.0f} mm/s', f'{q[2]:.2f} A', f'{q[3]:.1f} V', f'{q[4]:.2f} J', f'{q[5]:.2f} J') for n, q in R]),
            ('The moment when the robot cable is pulled', ['Capacitors on the board', 'Highest current', 'Highest power in the resistor', 'Heat in the resistor'], [(n, f'{q[0]:.0f} A', f'{q[1]:.0f} W, for less than {max(1, round(q[2] * 5000))} ms', f'{q[3] * 1000:.0f} mJ') for n, q in (('100 uF, the one on the board', w), ('320 uF, with a guess for the motor', z))])]


# ================================================================ robot models
MODELS = tuple(dict.fromkeys((*H, 'iris')))


def tests(c, h):
    return [r for r in c.get(h, 0) if r['result']]


def failed(c, h):
    """[(name, value, unit, limit)]. A name that begins with a space belongs to the line above it"""
    out, head = [], ''
    for r in c.get(h, 0):
        n = r['test (simulated)']
        head = head if n.startswith(' ') else n
        if r['result'] == 'FAIL':
            out.append((f'{head}, {n.strip().removeprefix("same, ")}' if n.strip().startswith('same, ') else n.strip(), r['value'], r['unit'], r['limit']))
    return out


def force_limit(c, h):
    return next(float(r['limit']) for r in c.get(h, 0) if r['test (simulated)'].startswith('largest difference to the command'))


def off_rows(c, h):
    """[(block, [difference in N for every asked force])]"""
    g = {}
    for r in c.get(h, 1):
        g.setdefault(r['block_mm'], []).append(max(abs(v - r['commanded_N']) for k, v in r.items() if k.endswith('_pad_N')))
    return sorted(g.items())


def model_charts(c):
    out = []
    for h in c.hands():
        R, lim, bad = off_rows(c, h), force_limit(c, h), failed(c, h)
        n = len(tests(c, h))
        title = f'Model of {HAND[h]}: ' + (f'{len(bad)} of {n} checks failed' if bad else f'all {n} checks passed')
        top = max(max(v) for _, v in R)
        out.append(Chart(f'robot_models_{h}', f'{title}. Largest difference between asked and simulated force: ' + '; '.join(f'part of {b:.0f} mm {max(v):.1f} N' for b, v in R) + f'. Limit {lim:g} N.',
                         lambda T, h=h, R=R, lim=lim, title=title, top=top: T.dot_rows(title, 'Difference between asked force and model, in N, for four forces. Big dot: the largest.', [(f'Part of {b:.0f} mm', v, f'at most {max(v):.1f}\u00a0N') for b, v in R], T.hand[h], limit=lim,
                                                                                    limit_name=f'limit {lim:g} N', zone='too much', xmax=max(top * 1.1, lim * 2), ticks=[q for q in range(0, int(max(top * 1.1, lim * 2)) + 1, 2)], worst=max, unit=' N')))
    return out


def model_meaning(c):
    L = []
    for h in c.hands():
        bad = failed(c, h)
        L.append(f'The model of {HAND[h]} ' + ('passed all checks, so you can plan movements and grip forces with it.' if not bad else 'is good for planning movements that follow the table of the fingertips. It is not good for choosing a grip force or for a drive by motor alone. These checks failed:'))
        L += [''] + [f'- {n}: {v:.2g} {u}, the limit is {l:g}.' if isinstance(l, float) else f'- {n}: {v} {u}, the limit is {l}.' for n, v, u, l in bad] + ['']
    return '\n'.join(L).strip()


# ================================================================ how many tests there are. A count of the code, not a result
def count(pattern, files):
    return sum(len(re.findall(pattern, open(f, encoding='utf8').read(), re.M)) for f in glob.glob(os.path.join(ROOT, *files.split('/')), recursive=True))


FIRMWARE = count(r'^TEST\(', S + 'test/*.cpp')

TESTS = 'dev/tests/software_tests.json'                                    # written from the output of the test programs


def soft(c):
    return c.get()['software']


def board(c):
    return c.get()['board']


def test_charts(c):
    q = soft(c)['suites']
    n, k = soft(c)['passed'], soft(c)['failed']
    title = f'All {n} tests passed' if not k else f'{k} of {n + k} tests failed'
    say_ = lambda t: t[0].upper() + t[1:]
    return [Chart('software_tests', f'{title}. ' + '; '.join(f'{s["name"]}: {s["passed"]}' for s in q) + '.', lambda T: T.bar_rows(title, 'Number of tests in each group. All on a computer, with a calculated hand.', [(say_(s['name']), s['passed'], T.same, f'{s["passed"]} passed' + (f', {s["failed"]} failed' if s['failed'] else '')) for s in q]))]


def test_meaning(c):
    s = soft(c)
    by = {g: sum(q['passed'] for q in s['suites'] if q['group'] == g) for g in dict.fromkeys(q['group'] for q in s['suites'])}
    return f'{s["passed"]} tests passed and {s["failed"]} failed: ' + ' and '.join(f'{v} for the {g}' for g, v in by.items()) + ('. That is every test there is. Run them again when you have changed something, before you load the program into a board.' if '--all' in s['command'] else
                                                                                                                           f'. These are the quick tests. The code of the control program has {FIRMWARE} tests in all, and the long ones were not run. Run them before you load the program into a board.')


def day_answer(c):
    d = soft(c)['day']
    return f'yes, {d["checks"]:,} comparisons and no difference' if 'agrees' in d['result'] else d['result']


def day_meaning(c):
    d = soft(c)['day']
    return (f'The day was played {d["runs"]} times, each of the three hands with every program that can drive it: Python over three kinds of connection, both Dobot programs, Universal Robots and ROS 2. '
            f'After each step we compared what the program believes with what the simulated fingers do, {d["checks"]:,} times in all. ' + ('The two always agreed.' if 'agrees' in d['result'] else f'The result: {d["result"]}'))


CAMPAIGNS = [
    Campaign(key='contact_peak', question='How hard is the first touch?', loaded='A hard block of 40 mm between the fingers, three closing speeds', settings='The rule that slows the fingers for a small force is switched off here, to see the bare peak. Fingers of 20 N/mm, no noise on the signals', runs='6 touches for each speed and hand',
             answer=lambda c: f'{asked(c):g} N asked, closing with {SPEEDS[-1]} mm/s: ' + ', '.join(f'{HAND[h]} {peak_rows(c)[-1][1][h]:.0f} N' for h in THREE), charts=peak_charts, meaning=peak_meaning,
             tables=lambda c: [('All numbers of the chart', ['Speed of a finger', *(f'{HAND[h]}, middle' for h in THREE), *(f'{HAND[h]}, worst' for h in THREE)], [(f'{v} mm/s', *(f'{a[1][h]:.1f} N' for h in THREE), *(f'{b[1][h]:.1f} N' for h in THREE)) for v, a, b in zip(SPEEDS, peak_rows(c), peak_rows(c, 'peak_worst_N'))])],
             trust='The control program is the real one. The motor is calculated, and nobody knows yet how much noise its signals have. Soft pads make the peak smaller.', **TEST),
    Campaign(key='force_asked', question='Does the hand grip as hard as we ask?', loaded='The asked force, on a hard block of 40 mm', settings='No noise on the signals. The torque for each ampere is the value from the motor maker', runs='6 touches for each hand',
             answer=lambda c: f'{least(c):g} N asked: ' + ', '.join(f'{HAND[h]} {value(c, "force_min", h):.1f} N' for h in THREE), charts=asked_charts, meaning=asked_meaning, tables=asked_table,
             trust='Weak until a real hand has pressed on a scale. If the torque for each ampere is wrong, all forces are wrong by about the same share. One setting in the program corrects that after the first measurement.', **TEST),
    Campaign(key='brake', question='What does the brake on the board do when the power goes away?', data={'': [B + 'brake_sim.py']}, parts={'': ()}, loaded='Hand wide open, strong springs, motor driver without power. Then the springs turn the motor, and the motor makes current',
             settings=lambda c: f'Round numbers for the springs, not the parts of today:  {brake()[0].F0 + brake()[0].F1:.0f} N open and {brake()[0].F0:.0f} N closed for each finger. Brake resistor 1 ohm. The switch of the brake starts at 2 V (early) or 4 V (late), as its data sheet says', runs=lambda c: f'{len(brake()[1])} cases',
             program=f'[brake_sim.py]({B}brake_sim.py). It is fast, so this page runs it itself', command=f'python {B}brake_sim.py', answer=lambda c: f'it slows the fingers from {brake()[1][0][1][1]:.0f} to {max(brake()[1][2][1][1], brake()[1][3][1][1]):.0f} mm/s', charts=brake_charts, meaning=brake_meaning, tables=brake_table,
             trust='Weak until somebody has tested it. We guess that the dead motor feeds its own plug like a simple rectifier. If it does not, there is no brake at all. A multimeter shows it in some minutes.', more=[('the circuit', 'electrical/olga_board/README.md'), ('test: brake', 'dev/tests/protocols/2_brake_and_size.md')]),
    Campaign(key='board_checks', question='Is the board drawn without a mistake?', data={'': [TESTS]}, parts={'': ('board',)}, loaded='Distances, connections, heat, room in all three hands and the rules of the board maker', program=f'[check.py]({B}check.py)', command=f'python {B}check.py', runs=lambda c: f'{board(c)["checks"]} checks',
             answer=lambda c: f'{board(c)["checks"] - board(c)["failed"]} of {board(c)["checks"]} checks passed', charts=lambda c: [], meaning=lambda c: ('All checks passed. ' if not board(c)['failed'] else f'{board(c)["failed"]} checks failed. ') + 'The drawing, the parts list and the wiring table say the same. The board still has to be made and measured.',
             trust='The checks read the drawing of the board. They find a wrong connection or a too small distance. They do not show that the circuit works: no board was made yet.',
             tables=lambda c: [(f'All {board(c)["checks"]} checks', ['Group', 'Check', 'Value', 'Result'], [(q['group'], q['check'], q['value'], 'passed' if q['result'] == 'ok' else 'FAILED') for q in board(c)['lines']])], more=[('the board', 'electrical/olga_board/README.md')]),
    Campaign(key='firmware_tests', question='Do the programs do what they should?', data={'': [TESTS]}, parts={'': ('firmware',)}, loaded='The control program of the hand, the register table, the PC program, the programs for Universal Robots and Dobot and the ROS 2 node, also with random messages and lost messages',
             runs=lambda c: f'{soft(c)["passed"] + soft(c)["failed"]} tests in {len(soft(c)["suites"])} groups', program='[test.py](software/test.py)', command='python software/test.py --all',
             answer=lambda c: f'{soft(c)["passed"]} of {soft(c)["passed"] + soft(c)["failed"]} tests passed', charts=test_charts, meaning=test_meaning,
             trust='The hand and the robot are calculated in these tests. They show that the programs follow their own rules. They do not show that a real motor, cable or robot does the same.',
             tables=lambda c: [('All groups', ['Group', 'Programs', 'Passed', 'Failed', 'Time'], [(q['name'], q['group'], q['passed'], q['failed'], f'{q["seconds"]} s') for q in soft(c)['suites']])], more=[('the tests', S + 'README.md')]),
    Campaign(key='working_day', question='Does the software get through a whole day?', data={'': [TESTS]}, parts={'': ('firmware',)}, loaded='A simulated working day with 50 picks and many faults: power cuts, a part that slips away, a cut data line, a hot board, a broken brake, two programs at once', program='[day.py](software/day/day.py)', command='python software/day/day.py', runs=lambda c: f'{soft(c)["day"]["runs"]} days',
             answer=day_answer, charts=lambda c: [], meaning=day_meaning,
             trust='The day is made up, and the motor in it is calculated. A real day has dust, heat and people.', more=[('what was tested, and how', 'software/day/README.md')]),
    Campaign(key='robot_models', question='Do the models for robot programs move like the hands?', data={h: [f'dev/simulation/robots/results/{h}_{n}.csv' for n in ('tests', 'force', 'frames')] for h in MODELS}, loaded='Mass, stroke, grip force and tool point of the model files', settings='Parts of 10, 50, 100 and 130 mm, four grip forces for each', runs=lambda c: '<br>'.join(f'{HAND[h]}: {len(tests(c, h))} checks with a limit' for h in c.hands()),
             program='[export_robot.py](mechanical/cadkit/export_robot.py)', command=[f'python mechanical/cadkit/export_robot.py {h}' for h in MODELS], answer=lambda c: ', '.join(f'{HAND[h]}: {len(tests(c, h)) - len(failed(c, h))} of {len(tests(c, h))} checks passed' for h in c.hands()), charts=model_charts, meaning=model_meaning,
             trust='This compares the model files with the CAD and with the table of forces, not with a real hand. Friction in the hand is only partly in the models.',
             tables=lambda c: [(f'All checks of {HAND[h]}', ['Check', 'Value', 'Unit', 'Limit', 'Result'], [(r['test (simulated)'].strip(), f'{r["value"]:.3g}' if isinstance(r['value'], float) else r['value'], r['unit'], r['limit'], r['result'] or 'no limit') for r in c.get(h, 0)]) for h in c.hands()], more=[('the models', 'dev/simulation/robots/README.md')]),
]
