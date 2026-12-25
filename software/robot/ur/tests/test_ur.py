import re
from pathlib import Path

import pytest
from cobot_gripper import gripper_registers as reg
from cobot_gripper import modbus
from cobot_gripper.geometry import drive, tip_move
from cobot_gripper.modbus import crc16, write_frame
from cobot_gripper.sim import SimGripper
from ur_gripper import main
from urscript import Halt, Robot, load

SCRIPT = Path(__file__).resolve().parents[1] / 'cobot_gripper.script'


class Program:
    """The script on a fake arm, with a simulated gripper on the tool port."""

    def __init__(self, kind='rail', **options):
        self.sim = SimGripper(kind, **options)
        self.robot = Robot(lambda host, port: self.sim if (host, port) == ('127.0.0.1', 54321) else None)
        self.call = load(SCRIPT, self.robot)

    def __getattr__(self, name):
        return self.call['gripper_' + name]


@pytest.fixture(params=['rail', 'link'])
def ur(clock, request):
    program = Program(request.param)
    program.connect()
    return program


def test_blocks_are_closed():
    text = re.sub(r'#.*', '', SCRIPT.read_text(encoding='utf-8'))
    depth = 0
    for line in map(str.rstrip, text.splitlines()):
        if line.strip() == 'end':
            depth -= 1
            assert line == '  ' * depth + 'end'
        elif line.strip():
            assert len(line) - len(line.lstrip()) == 2 * (depth - line.strip().startswith(('else', 'elif')))
            depth += bool(re.match(r'\s*(def|while|if) .*:$', line))
    assert depth == 0


def test_crc(ur):
    for data in (b'123456789', bytes.fromhex('091003E800030609000000FFFF'), bytes(range(256))):
        assert ur.crc(list(data), 0, len(data)) == crc16(data)
    assert ur.crc([1, 2, *b'123456789', 3], 2, 9) == 0x4B37


def test_close_waits_for_the_force(ur):
    """An arm that lifts at the first touch drops the part."""
    ur.activate()
    ur.open()
    ur.sim.part = 60
    ur.close(0, 80)
    assert ur.sim.newton == 80


def test_connect_sets_the_tool_port(ur):
    assert ur.robot.setup == [24, (True, 115200, 0, 1)]


def test_grip_and_release(ur):
    ur.activate()
    assert ur.mm() == 0 and ur.is_link() == (ur.sim.kind == 2)
    ur.move(100, 50, 40)
    assert ur.sim.mm == pytest.approx(100, abs=.05) and not ur.is_holding()
    ur.sim.part = 60
    ur.close(60)
    assert ur.is_holding() and ur.mm() == 57 and ur.sim.newton == 30
    ur.close(0, 85)                                 # more force on the same part
    assert ur.is_holding() and ur.sim.newton == 85
    ur.open()
    assert not ur.is_holding() and ur.mm() == 140
    ur.sim.part = None
    ur.close()
    assert not ur.is_holding() and ur.mm() == 0
    assert ur.robot.syncs > 1000                    # gives time back to the controller


def test_part_held_through_a_power_cut(ur, clock):
    ur.activate()
    ur.open()
    ur.sim.part = 60
    ur.close()
    ur.sim.power(False)
    ur.sim.power(True)
    ur.activate()
    assert ur.is_holding() and ur.mm() == pytest.approx(60 - .1 * ur.sim.drive.spring(60), abs=.06)


def test_park(ur, clock):
    ur.activate()
    ur.move(130)
    link = ur.sim.kind == 2
    assert ur.park() == link and ur.mm() == (140 if link else drive('rail').wait)
    ur.sim.power(False)
    clock[0] += 5
    ur.sim.power(True)
    assert ur.sim.mm == (140 if link else 0)
    ur.activate()
    ur.move(30)
    assert ur.park() == link and ur.mm() == (140 if link else 30)    # a rail gripper that is less open stays where it is
    ur.open(100)
    ur.sim.part = 60
    ur.close()
    with pytest.raises(Halt, match='A part is held'):
        ur.park()


def test_heat_and_limits(clock):
    ur = Program('link')
    ur.connect()
    with pytest.raises(Halt, match='gripper_activate'):
        ur.possible_force()
    ur.activate()
    ur.open()
    ur.sim.part = 138
    ur.close(0, 100)
    assert ur.is_holding() and ur.is_limited() and ur.sim.newton <= ur.possible_force() + .2 < 99
    assert 50 < ur.heat() < 80
    ur.close(0, 40)
    assert not ur.is_limited()


def test_brake_fault_switches_the_24_v_off(ur, clock):
    """While it carries a part, and in the middle of a move."""
    ur.activate()
    ur.open()
    ur.sim.part = 60
    ur.close()
    ur.sim.brake_broken = True
    clock[0] += .1
    for action in (ur.is_holding, ur.open):
        ur.robot.setup.clear()
        with pytest.raises(Halt, match='BRAKE BROKEN.*24 V were switched off'):
            action()
        assert ur.robot.setup == [0]


@pytest.mark.parametrize('start, end', [(140, 60), (0, 140), (33, 7.5), (140, 140), (-3, 150)])
def test_tip_move_is_the_same_as_in_python(ur, start, end):
    assert ur.tip_move(start, end) == pytest.approx(tip_move(ur.sim.kind, start, end))


def test_a_break_ends_a_move(ur, clock):
    ur.activate()
    ur.call['sleep'] = lambda s: clock.__setitem__(0, clock[0] + 2)       # the program was busy with something else
    with pytest.raises(Halt, match='Stopped before the target, fault 9'):
        ur.move(140, 10)


def test_limits(ur):
    ur.activate()
    for bad in ((141,), (50, 5), (50, 60, 101), (50, 60, 30, -1)):
        with pytest.raises(Halt, match='0 to 140 mm'):
            ur.move(*bad)


def test_messages(ur):
    with pytest.raises(Halt, match='gripper_activate'):
        ur.close()
    with pytest.raises(Halt, match='not known'):
        ur.mm()
    ur.activate()
    ur.sim.wall = 90
    with pytest.raises(Halt, match='while opening'):
        ur.open()
    ur.sim.celsius = 90
    ur.status()
    with pytest.raises(Halt, match='error 6 *.*too hot'):
        ur.close()


def test_not_homed(clock):
    ur = Program(homed=False)
    ur.connect()
    with pytest.raises(Halt, match='not homed'):
        ur.activate()


def test_silent_motor(ur):
    """Not every refusal means that the homing is missing."""
    ur.activate()
    ur.sim.fail(reg.Fault.INTERNAL, reg.Detail.MOTOR_SILENT)
    with pytest.raises(Halt, match='No messages from the motor'):
        ur.close()


def test_stop(ur, clock):
    ur.stop()                                       # not activated: must not start anything
    assert ur.sim.command[0] == 0
    ur.activate()
    ur.open()
    ur.sim.handle(write_frame(9, 1100, [0, 20, 300, 0]))
    clock[0] += .5
    ur.stop()
    here = ur.mm()
    clock[0] += .5
    assert ur.mm() == here > 0


def test_damaged_replies_are_asked_again(ur):
    ur.activate()
    read, bad = ur.sim.read, [1, 1]

    def noisy(n):
        data = read(n)
        return bytes([data[0], data[1] ^ 1]) + data[2:] if bad and bad.pop() else data
    ur.sim.read = noisy
    assert ur.mm() == 0 and not bad


def test_rest_of_a_damaged_reply_is_dropped(ur, clock):
    """Found by software/day: the script gives up after 5 bytes, and the rest is still on its way."""
    ur.activate()
    line, damage = [], [1]                          # (time, byte)

    class Port:                                     # a new socket does not empty the line
        def write(self, data):
            ur.sim.write(data)
            start = max([clock[0] + .002] + [t for t, _ in line])
            line.extend((start + i * 10 / 115200, b) for i, b in enumerate(ur.sim.read(300), 1))

        def read(self, n):
            end = clock[0] + .02
            while (len(line) < n or line[n - 1][0] > clock[0]) and clock[0] < end:
                clock[0] += .0001
            data = bytes(b for t, b in line[:n] if t <= clock[0])
            del line[:len(data)]
            return bytes([data[0] ^ 64]) + data[1:] if damage and damage.pop() else data
    ur.robot.connect = lambda host, port: Port()
    ur.robot.link = Port()
    assert ur.mm() == 0 and not damage


def test_no_reply(ur):
    ur.sim.slave = 1
    with pytest.raises(Halt, match='No reply'):
        ur.activate()


def test_no_urcap(clock):
    program = Program()
    program.robot.connect = lambda host, port: None
    with pytest.raises(Halt, match='54321'):
        program.connect()


def test_python_example(capsys, monkeypatch):
    """In real time. A busy computer may need long for a reply, so nobody loses patience here."""
    real = modbus.open_port
    monkeypatch.setattr(modbus, 'open_port', lambda port, baud, _: real(port, baud, 10))
    monkeypatch.setattr(reg, 'VALUES', reg.VALUES | {'SET_SILENCE': reg.SET_SILENCE._replace(standard=0)})
    for kind in ('rail', 'link'):
        assert main(['--fake', kind]) == 0
        out = capsys.readouterr().out
        assert 'holding a part, about 58 mm wide' in out and ('stays open' if kind == 'link' else 'cannot park') in out and 'type: ' + kind in out
    assert main(['socket://127.0.0.1:1']) == 1
