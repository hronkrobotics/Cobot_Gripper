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


def test_load(capsys):
    assert main(['load', 'rail', '--part', '0.2']) == 0
    text = capsys.readouterr().out
    assert 'own reading' in text and f'{geometry.numbers("rail")["mass"] + .2:.2f} kg' in text
    assert main(['load', 'link', '--part', '1.5', '--finger', '80']) == 1 and 'TOO HEAVY' in capsys.readouterr().out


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
    for kind in ('rail', 'link'):
        subprocess.run([sys.executable, '-B', str(PLAN), kind, 'seed=1', f'to={folder / kind}'], check=True, stdout=subprocess.DEVNULL)
    return folder


ANSWERS = {'scale': '1200', 'caliper': '30', 'time': '', 'highest force': '20.5', 'force after': '10'}


@pytest.mark.parametrize('kind', ['rail', 'link'])
@pytest.mark.parametrize('test, part', [('T10', None), ('T11', 40), ('T12', None), ('T13', None), ('T14', 40), ('T17', 40), ('T18', None)])
def test_bench(sheets, clock, kind, test, part):
    sheet = next((sheets / kind).glob(test + '*[a-z].csv'))
    if test == 'T18':                                             # fewer strokes, to save time
        sheet.write_bytes(sheet.read_bytes().replace(b',25,,', b',3,,'))
    before = sheet.read_bytes()
    sim = SimGripper(kind)

    def ask(text):
        if 'spacer' in text:
            sim.part = float(text.split()[3])
        return next((v for k, v in ANSWERS.items() if k in text), '25')
    if part:                                                      # the block stands there, but the springs must not close on it at the start
        sim.part = part
        sim.mm = float(part)
    out = bench.run(Gripper(RtuBus(sim)), sheet, ask)
    assert sheet.read_bytes() == before and out.name.endswith('_simulated.csv')
    text = out.read_text(encoding='utf-8-sig')
    assert text.splitlines()[2] == '# data=made up'
    rows = list(csv.DictReader(q for q in text.splitlines() if not q.startswith('#')))
    first = {'T10': 'reading_mm', 'T11': 'scale_g', 'T12': 'scale_g', 'T13': 'time_s', 'T14': 'peak_N', 'T17': 'driver_C', 'T18': 'false_stops'}[test]
    assert all(r[first] or 'left out' in r['note'] for r in rows)
    logs = sorted((out.parent / 'logs').glob(out.stem + '_*.csv'))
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


def test_bench_goes_on_where_it_stopped(sheets, clock, tmp_path):
    """With a real gripper, here one that only says so."""
    sheet = tmp_path / 'T10_repeatability.csv'
    sheet.write_bytes(next((sheets / 'rail').glob('T10*y.csv')).read_bytes())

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
    sheet = bench.Sheet(next((sheets / 'rail').glob('T17*t.csv')))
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
        bench.run(Gripper(RtuBus(sim)), next((sheets / 'rail').glob(test + '*[a-z].csv')), lambda _: '30')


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
        bench.run(Gripper('sim'), next((sheets / 'link').glob('T10*.csv')))
    with pytest.raises(ValueError, match='done by hand'):
        bench.run(Gripper('sim'), next((sheets / 'rail').glob('T08*.csv')))


def test_cycle(clock, capsys):
    g = Gripper(RtuBus(SimGripper(part=40)))
    assert bench.cycle(g, 25, say=10) == 25 and capsys.readouterr().out.count('cycles') == 3
    g.bus.port.part = None
    with pytest.raises(Exception, match='cycle 1: closed on nothing'):
        bench.cycle(g, 5)
