"""Command line tool, TCP simulator and bench."""
import csv
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from cobot_gripper import Gripper, GripperError, RtuBus, bench, cli, geometry, modbus
from cobot_gripper.cli import main
from cobot_gripper.sim import SimGripper, SimServer

PLAN = Path(__file__).resolve().parents[3] / 'dev/tests/plan.py'


@pytest.fixture
def server(monkeypatch):
    """In real time. A busy computer may need long for a reply, so nobody loses patience here."""
    real = modbus.open_port
    monkeypatch.setattr(modbus, 'open_port', lambda port, baud, _: real(port, baud, 10))
    server = SimServer(SimGripper('link'), port=0).start()
    server.sim.settings[1] = 0
    yield server
    server.shutdown()
    server.server_close()


def test_cli_over_tcp(server, capsys, tmp_path):
    def run(*args):
        code = main(['-p', server.url, *args])
        return code, ''.join(capsys.readouterr())
    assert run('close') == (1, 'error: not activated, call activate() first\n')
    assert run('activate')[0] == 0
    code, text = run('move', '120', '--speed', '125', '--log', str(tmp_path / 'a.csv'))
    assert code == 0 and 'at the target, 120.0 mm' in text
    about, log = bench.read_log(tmp_path / 'a.csv')
    assert 'made up' in about[0] and log['opening_mm'][0] < 60 < log['opening_mm'][-1] == 120
    server.sim.part = 100
    assert 'holding a part, 96' in run('close', '--force', '40', '--width', '100')[1]
    text = run('status')[1]
    assert 'gripper_type         LINK' in text and 'STARTING' not in text and '1.7' not in text.split('supply')[0].split('tip_shift')[0]
    assert run('settings', 'silence', '2000') == (1, 'error: settings can only be changed while the gripper is off\n')
    assert 'ready, 96.0 mm, holding a part' in run('stop')[1] and run('off')[0] == 0
    assert 'silence        2000 ms' in run('settings', 'silence', '2000')[1]


def test_homing_asks_first(clock, monkeypatch, capsys):
    sim = SimGripper('link', homed=False)
    monkeypatch.setattr(cli, 'Gripper', lambda *a, **k: Gripper(RtuBus(sim)))
    answers = ['no']
    monkeypatch.setattr('builtins.input', lambda _: answers.pop(0))
    assert main(['-p', 'x', 'home', 'link']) == 1 and sim.mm == 0 and sim.homed_as == 0
    answers += ['yes', '', 'y']
    assert main(['-p', 'x', 'home', 'link']) == 0 and sim.homed_as == 2 and sim.mm == 0
    answers += ['yes', 'n']                                       # nobody wants to look, it stays open
    assert main(['-p', 'x', 'home', 'link']) == 0 and sim.mm == 140
    answers += ['yes', '', 'n']
    assert main(['-p', 'x', 'home', 'link']) == 1 and 'home it again' in capsys.readouterr().out


def test_tips(capsys):
    assert main(['tips', 'link', '140', '60']) == 0
    assert f'move the robot {-geometry.tip_move("link", 140, 60):.1f} mm away from the table' in capsys.readouterr().out
    assert main(['tips', 'rail', '140', '0']) == 0
    assert 'can stay' in capsys.readouterr().out
    assert main(['tips', 'link']) == 0
    text = capsys.readouterr().out
    assert len(text.splitlines()) == 17 and 'TOWARD THE ROBOT' in text
    assert main(['tips', 'iris']) == 0
    text = capsys.readouterr().out
    assert '  40 mm   170.1   18.5\n' in text and '120 and 240 degrees further' in text
    for bad, words in ((['link', '200', '0'], 'opens 0 to 140 mm, got 200'), (['iris', '0', '151'], 'opens 0 to 150 mm'), (['link', '60'], 'two openings'), (['link', '0', 'nan'], 'got nan')):
        assert main(['tips', *bad]) == 1 and words in capsys.readouterr().err


def test_load(capsys):
    assert main(['load', 'rail', '--part', '0.2']) == 0
    text = capsys.readouterr().out
    assert 'own reading' in text and f'{geometry.numbers("rail")["mass"] + .2:.2f} kg' in text
    assert main(['load', 'link', '--part', '1.5', '--finger', '80']) == 1 and 'TOO HEAVY' in capsys.readouterr().out
    for bad in ('-3', 'nan', 'inf'):
        assert main(['load', 'link', '--part', bad]) == 1 and '0 kg or more' in capsys.readouterr().err


@pytest.mark.parametrize('bad', ['-1', '141', 'nan'])
def test_a_part_that_does_not_fit_between_the_fingers(capsys, bad):
    assert main(['sim', 'link', '--part', bad]) == 1 and 'cannot be between its fingers' in capsys.readouterr().err


def test_park_and_warnings(clock, monkeypatch, capsys):
    for kind, text in (('link', 'stays open when the 24 V go away'), ('rail', 'WITHOUT THE 24 V ITS FINGERS CLOSE')):
        sim = SimGripper(kind)
        monkeypatch.setattr(cli, 'Gripper', lambda *a, _s=sim, **k: Gripper(RtuBus(_s)))
        assert main(['-p', 'x', 'activate']) == 0 and main(['-p', 'x', 'park']) == 0 and text in capsys.readouterr().out
        assert main(['-p', 'x', 'move', '110']) == 0 and 'WARNING: the motor holds the fingers open' in capsys.readouterr().out
        sim.brake_broken = True
        assert main(['-p', 'x', 'status']) == 0
        out = capsys.readouterr().out
        assert 'SWITCH THE 24 V OF THE GRIPPER OFF NOW' in out and 'switch_off_24v' in out and 'possible_force' in out
        assert main(['-p', 'x', 'open']) == 1 and 'SWITCH THE 24 V' in capsys.readouterr().err


def test_two_clients_at_once(server):
    def poll():
        with Gripper(server.url) as g:
            for _ in range(50):
                good.append(g.status().fault)
    good = []
    threads = [threading.Thread(target=poll) for _ in range(2)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert good == [0] * 100


# ---- bench, with fresh sheets of the test plan
@pytest.fixture(scope='module')
def sheets(tmp_path_factory):
    if not PLAN.exists():
        pytest.skip('no test plan')
    folder = tmp_path_factory.mktemp('data')
    for kind in geometry.KINDS:
        subprocess.run([sys.executable, '-B', str(PLAN), kind, 'seed=1', f'to={folder / kind}'], check=True, stdout=subprocess.DEVNULL)
    return folder


def empty(sheets, kind, test):
    """The sheet of one test. A run puts its own sheet beside it, and Linux lists the files of a folder in any order."""
    return next(f for f in sorted((sheets / kind).glob(test + '_*.csv')) if not f.stem.endswith('_simulated'))


ANSWERS = {'scale': '1200', 'caliper': '30', 'time': '', 'highest force': '20.5', 'force after': '10'}


class Asked(Gripper):
    """Writes down every closing move: N, and mm/s."""

    def __init__(self, bus):
        super().__init__(bus)
        self.grips = []

    def close(self, width=0, speed=60, force=30, wait=True, timeout=30):
        self.grips.append(force)
        return super().close(width, speed, force, wait, timeout)


def on_the_bench(sheets, kind, test, answer=None):
    """Run one sheet with a simulated hand. Returns (sheet, hand, the texts that it asked)."""
    sheet, sim, texts = empty(sheets, kind, test), SimGripper(kind), []

    def ask(text):
        texts.append(text)
        if 'Make the block' in text:
            sim.part = float(text.split()[3])
        return answer(text) if answer else next((v for k, v in ANSWERS.items() if k in text), '25')
    if test in ('T11', 'T14', 'T17'):                             # the block stands there, but the springs must not close on it at the start
        sim.part = sim.mm = float(bench.BLOCK[kind])
    g = Asked(RtuBus(sim))
    return bench.run(g, sheet, ask), g, texts


@pytest.mark.parametrize('kind', geometry.KINDS)
@pytest.mark.parametrize('test', ['T10', 'T11', 'T12', 'T13', 'T14', 'T17', 'T18'])
def test_bench(sheets, clock, capsys, kind, test):
    sheet = empty(sheets, kind, test)
    if test == 'T18':                                             # fewer strokes, to save time
        sheet.write_bytes(sheet.read_bytes().replace(b',25,,', b',3,,'))
    before = sheet.read_bytes()
    out, g, texts = on_the_bench(sheets, kind, test)
    sim = g.bus.port
    assert sheet.read_bytes() == before and out.name.endswith('_simulated.csv')
    text = out.read_text(encoding='utf-8-sig')
    assert text.splitlines()[2] == '# data=made up'
    rows = list(csv.DictReader(q for q in text.splitlines() if not q.startswith('#')))
    first = {'T10': 'reading_mm', 'T11': 'scale_g', 'T12': 'scale_g', 'T13': 'time_s', 'T14': 'peak_N', 'T17': 'driver_C', 'T18': 'false_stops'}[test]
    assert all(r[first] or 'left out' in r['note'] for r in rows)
    logs = sorted((out.parent / 'logs').glob(out.stem + '_*.csv'))
    assert sim.holding == (test == 'T17'), 'what it does now'
    if test in ('T10', 'T13', 'T18'):
        assert sim.parked or sim.mm <= sim.drive.wait, 'where it stands now'
    else:
        assert sim.mm < sim.part + 10.5 and 'take the block away' in capsys.readouterr().out, 'with the block between the fingers'
    if test == 'T10':
        assert all(('gap between fingers 1 and 2' in t) == (kind == 'iris') for t in texts), 'the words of the protocol'
    if test == 'T11':
        most = sim.drive.possible_force(30)                         # the link gripper does not reach 100 N there
        assert all(min(float(r['command_N']), most) - 1 <= float(r['gripper_says_N']) <= float(r['command_N']) for r in rows if r['scale_g'])
    if test == 'T13':
        assert {r['note'] for r in rows} == {'time from the log'} and all(.4 < float(r['time_s']) < 7 for r in rows)
        pytest.importorskip('matplotlib')
        assert Path(bench.plot(logs, out.parent / 'x.png')).stat().st_size > 20000
    if test == 'T18':
        assert {r['false_stops'] for r in rows} == {'0'}
    assert len(logs) == sum(bool(r[first]) for r in rows)


@pytest.mark.parametrize('kind, rule', [('rail', 60), ('link', 45), ('iris', 20)])
def test_heat_test_keeps_the_rule_for_hours(sheets, clock, kind, rule):
    """T17 holds a block for 90 minutes: never with more than the rule in software/registers/README.md, and no long_hold."""
    _, g, _ = on_the_bench(sheets, kind, 'T17')
    most = geometry.drive(kind).grip_for_ever(bench.BLOCK[kind])
    assert g.grips and max(g.grips) <= min(rule, most), 'more than this hand may hold for hours'
    d = g.details()
    assert d['HOLDING'] and not d['LONG_HOLD'] and not d['HEAT_WARNING'] and abs(d['FORCE'] - max(g.grips)) < 1
    text = (Path(bench.__file__).parents[2] / 'registers/README.md').read_text(encoding='utf-8')
    assert f'| OLGA {kind.capitalize()} | {rule} N on ' in text, 'the rule on the page is another one'


@pytest.mark.parametrize('kind, most', [('rail', 30), ('link', 30), ('iris', 20)])
@pytest.mark.parametrize('test', ['T11', 'T12', 'T14', 'T17'])
def test_first_touch_is_gentle(sheets, clock, kind, most, test):
    """If one finger alone meets the block, it gets the whole force of the motor: dev/tests/protocols/4_force.md. So somebody looks, and may say no."""
    no = iter(['n'])

    def answer(text):
        if 'touch' in text:
            looks.append(text)
            return next(no, '')
        return next((v for k, v in ANSWERS.items() if k in text), '25')
    looks = []
    _, g, texts = on_the_bench(sheets, kind, test, answer)
    blocks = len({r['opening_mm'] for r in bench.Sheet(empty(sheets, kind, 'T12')).rows}) if test == 'T12' else 1
    assert len(looks) >= blocks + 1 and sum('Put it right' in t for t in texts) == 1
    assert max(g.grips[:2]) <= most, 'the first touch, and the one after the no'


def test_bench_goes_on_where_it_stopped(sheets, clock, tmp_path):
    """With a real gripper, here one that only says so."""
    sheet = tmp_path / 'T10_repeatability.csv'
    sheet.write_bytes(empty(sheets, 'rail', 'T10').read_bytes())

    class Real(Gripper):
        def details(self):
            return super().details() | {'VERSION': 201}
    g, asked = Real(RtuBus(SimGripper())), []

    def ask(text):
        asked.append(text)
        if len(asked) == 4:
            raise KeyboardInterrupt
        return 'about 30' if len(asked) == 1 else '30,02'         # typed wrong first, then a decimal comma
    with pytest.raises(KeyboardInterrupt):
        bench.run(g, sheet, ask)
    done = [r['reading_mm'] for r in bench.Sheet(sheet).rows]
    assert done[:3] == ['30.02', '30.02', ''] and bench.Sheet(sheet).meta['data'] == 'measured'
    bench.run(g, sheet, lambda _: '31')
    assert [r['reading_mm'] for r in bench.Sheet(sheet).rows][:4] == ['30.02', '30.02', '31', '31']


def test_heat_test_cannot_go_on_after_a_break(sheets, clock, tmp_path):
    """The motor has cooled down, the next reading would be wrong."""
    sheet = bench.Sheet(empty(sheets, 'rail', 'T17'))
    sheet.path = tmp_path / 'T17_heat.csv'
    sheet.rows[0]['motor_C'] = '25'
    sheet.save()
    with pytest.raises(GripperError, match='fresh sheet'):
        bench.run(Gripper(RtuBus(SimGripper(part=40))), sheet.path, lambda _: '30')


@pytest.mark.parametrize('test', ['T10', 'T13'])
def test_a_stopped_move_is_no_reading(sheets, clock, test):
    """A part between the pads, or fingers that were stopped, must not become a value in the sheet."""
    sim = SimGripper(part=50)
    with pytest.raises(GripperError, match='something stopped|hit something'):
        bench.run(Gripper(RtuBus(sim)), empty(sheets, 'rail', test), lambda _: '30')


def test_false_stops_are_counted(clock):
    """Something stops the fingers in both directions."""
    sim = SimGripper(part=50)
    g = Gripper(RtuBus(sim))
    g.activate()
    for way in ('closing', 'opening', 'closing'):
        assert bench.Bench(g).T18(dict(way=way, strokes='3', speed_pct='100')) == {'false_stops': '3' if way == 'closing' else '0'}
    sim.part, sim.wall = None, 90
    assert bench.Bench(g).T18(dict(way='opening', strokes='2', speed_pct='50')) == {'false_stops': '2'}


def test_bench_refuses(sheets, clock):
    with pytest.raises(ValueError, match='sheet is for the link gripper'):
        bench.run(Gripper('sim'), empty(sheets, 'link', 'T10'))
    with pytest.raises(ValueError, match='done by hand'):
        bench.run(Gripper('sim'), empty(sheets, 'rail', 'T08'))


@pytest.mark.parametrize('kind', geometry.KINDS)
def test_cycle(clock, capsys, kind):
    g = Gripper(RtuBus(SimGripper(kind, part=bench.BLOCK[kind])))
    assert bench.cycle(g, 25, say=10) == 25 and capsys.readouterr().out.count('cycles') == 3
    wide, force = bench.CYCLE[kind]
    assert wide >= bench.BLOCK[kind] + 10 and force <= geometry.drive(kind).grip_for_ever(bench.BLOCK[kind])
    g.bus.port.part = None
    with pytest.raises(Exception, match='cycle 1: closed on nothing'):
        bench.cycle(g, 5)
