import re
from bisect import insort
from pathlib import Path

import pytest
from cobot_gripper import gripper_registers as reg
from cobot_gripper import modbus
from cobot_gripper.geometry import KINDS, drive, tip_move
from cobot_gripper.modbus import crc16, frame, write_frame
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


@pytest.fixture(params=KINDS)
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
    assert ur.sim.newton == pytest.approx(most(ur, 80), abs=.5)


def most(ur, newton):
    """Iris cannot press as hard as the other two."""
    return min(newton, ur.sim.drive.possible_force(ur.sim.mm))


def held(ur):
    """mm that it shows with a part of 60 mm and the usual 30 N: the fingers bend."""
    return 60 - ur.sim.give * most(ur, 30)


def test_connect_sets_the_tool_port(ur):
    assert ur.robot.setup == [24, (True, 115200, 0, 1)]


def test_grip_and_release(ur):
    ur.activate()
    assert ur.mm() == pytest.approx(ur.sim.closed, abs=.06) and ur.is_link() == (ur.sim.kind == 2) and ur.type() == ur.sim.kind
    ur.move(100, 50, 40)
    assert ur.sim.mm == pytest.approx(100, abs=.05) and not ur.is_holding()
    ur.sim.part = 60
    ur.close(60)
    assert ur.is_holding() and ur.mm() == pytest.approx(held(ur), abs=.1) and ur.sim.newton == pytest.approx(most(ur, 30), abs=.5)
    ur.close(0, 85)                                 # more force on the same part
    assert ur.is_holding() and ur.sim.newton == pytest.approx(most(ur, 85), abs=.5)
    ur.open()
    assert not ur.is_holding() and ur.mm() == ur.sim.full
    ur.sim.part = None
    ur.close()
    assert not ur.is_holding() and ur.mm() == pytest.approx(ur.sim.closed, abs=.06)
    assert ur.robot.syncs > 1000                    # gives time back to the controller


def test_part_held_through_a_power_cut(ur, clock):
    ur.activate()
    ur.open()
    ur.sim.part = 60
    ur.close()
    ur.sim.power(False)
    ur.sim.power(True)
    ur.activate()
    assert ur.is_holding() and ur.mm() == pytest.approx(60 - ur.sim.give * ur.sim.drive.spring(60), abs=.06)


def test_park(ur, clock):
    ur.activate()
    ur.move(130)
    link = ur.sim.kind == 2
    assert ur.park() == link and ur.mm() == (140 if link else min(130, ur.sim.drive.wait))
    ur.sim.power(False)
    clock[0] += 5
    ur.sim.power(True)
    assert ur.sim.mm == (140 if link else ur.sim.closed)
    ur.activate()
    ur.move(10)
    assert ur.park() == link and ur.mm() == (140 if link else 10)    # the others stay where they are if they are less open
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
    for bad in ((ur.sim.full + 1,), (50, 5), (50, 60, 101), (50, 60, 30, -1)):
        with pytest.raises(Halt, match=f'0 to {ur.sim.full:g} mm'):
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
        return bytes([data[0], data[1] ^ 1]) + data[2:] if len(data) > 1 and bad and bad.pop() else data
    ur.sim.read = noisy
    assert ur.mm() == pytest.approx(ur.sim.closed, abs=.06) and not bad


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
    assert ur.mm() == pytest.approx(ur.sim.closed, abs=.06) and not damage


SILENT = 'No reply from the gripper board.*24 V were switched off.*HANDS AWAY.*only the springs hold it'


def test_no_reply(ur, clock):
    """It never answered, for example because A and B are swapped."""
    ur.sim.slave = 1
    ur.robot.setup.clear()
    start = clock[0]
    with pytest.raises(Halt, match=SILENT):
        ur.activate()
    assert ur.robot.setup == [0] and 4 <= clock[0] - start < 5 and ur.robot.logged == [ur.robot.message]


def grips(ur):
    ur.activate()
    ur.open()
    ur.sim.part = 60
    ur.close()
    ur.robot.setup.clear()


def test_silent_for_ever_while_holding(ur, clock):
    grips(ur)
    ur.sim.hung = True
    start = clock[0]
    with pytest.raises(Halt, match=SILENT):
        ur.is_holding()
    assert ur.robot.setup == [0] and 4 <= clock[0] - start < 5
    for action in (ur.is_holding, ur.open, ur.activate, ur.stop):              # nothing but gripper_connect() switches them on again
        with pytest.raises(Halt, match=SILENT):
            action()
    assert set(ur.robot.setup) == {0}


def test_silent_in_a_move(ur, clock):
    ur.activate()
    ur.open()
    ur.robot.setup.clear()
    handle = ur.sim.handle

    def hangs(request):
        ur.sim.hung = ur.sim.hung or ur.sim.mm < 70
        return handle(request)
    ur.sim.handle = hangs
    with pytest.raises(Halt, match=SILENT):
        ur.close()
    assert ur.robot.setup == [0]


@pytest.mark.parametrize('lost', [1, 2, 5])
def test_some_lost_answers_change_nothing(ur, lost):
    grips(ur)
    handle, left = ur.sim.handle, [lost]

    def loses(request):
        reply = handle(request)
        left[0] -= 1
        return b'' if left[0] >= 0 else reply
    ur.sim.handle = loses
    assert ur.is_holding() and left[0] < 0 and ur.robot.setup == []


@pytest.mark.parametrize('seconds', [.5, 2, 3.5])
def test_a_board_that_restarts_keeps_its_power(ur, clock, seconds):
    """It answers again before the patience ends. It is off then, and the program must not think that all is well."""
    grips(ur)
    ur.sim.hung = True
    handle, back = ur.sim.handle, clock[0] + seconds

    def restarts(request):
        if ur.sim.hung and clock[0] > back:
            ur.sim.power(False)
            ur.sim.power(True)
        return handle(request)
    ur.sim.handle = restarts
    with pytest.raises(Halt, match='it started again.*Only the springs hold a part.*gripper_activate'):
        ur.is_holding()
    assert ur.robot.setup == [] and ur.sim.command[0] == 0
    ur.activate()                                   # a person starts the program again
    assert ur.is_holding()


def test_the_board_needs_some_seconds_after_power_on(clock):
    program = Program()
    program.sim.hung = True
    program.connect()
    handle, awake = program.sim.handle, clock[0] + 2.5

    def wakes(request):
        program.sim.hung = clock[0] < awake
        return handle(request)
    program.sim.handle = wakes
    program.activate()
    assert program.mm() == 0 and program.robot.setup[0] == 24 and 0 not in program.robot.setup


def test_power_already_off(ur):
    grips(ur)
    ur.sim.power(False)
    with pytest.raises(Halt, match=SILENT):
        ur.is_holding()
    assert ur.robot.setup == [0]


class Line:
    """A serial line in fake time. Bytes that nobody has read stay on it, a new socket does not empty it."""

    def __init__(self, sim, clock, delay=lambda: .002, noise=0):
        self.sim, self.clock, self.delay, self.bytes = sim, clock, delay, []
        self.noise, self.noisy_at = noise, clock[0]          # a wrong byte every so many s

    def write(self, data):
        self.sim.write(data)
        start = self.clock[0] + self.delay()
        self.bytes += [(start + i * 10 / 115200, b) for i, b in enumerate(self.sim.read(300), 1)]
        self.bytes.sort(key=lambda b: b[0])

    def read(self, n):
        while self.noise and self.noisy_at < self.clock[0]:
            self.noisy_at = max(self.noisy_at + self.noise, self.clock[0] - .1)
            insort(self.bytes, (self.noisy_at, 0x55))
        del self.bytes[:-200]                       # what nobody reads is lost at some time
        data = bytes(b for t, b in self.bytes[:n] if t <= self.clock[0])
        del self.bytes[:len(data)]
        return data


def on_line(ur, clock, **how):
    """Puts the line between the script and the gripper. A read waits in small steps, like the real one."""
    line = Line(ur.sim, clock, **how)
    ur.robot.connect, ur.robot.link = lambda host, port: line, line

    def read(n, name, timeout):
        got, end = b'', clock[0] + timeout
        while len(got) < n and clock[0] < end:
            got += line.read(n - len(got))
            clock[0] += .001
        return [n, *got] if len(got) == n else [0] + [-1] * n
    ur.call['socket_read_byte_list'] = read
    return line


def test_late_answers(ur, clock):
    """Three answers come 0.35 s late, when the next question is out already. None of them may be taken for the answer to another question."""
    grips(ur)
    delays = [.35, .35, .35]
    line = on_line(ur, clock, delay=lambda: delays.pop() if delays else .002)
    for _ in range(3):
        assert ur.is_holding() and ur.mm() == pytest.approx(held(ur), abs=.1) and ur.is_limited() == (ur.sim.kind == 3)      # Iris cannot press with 30 N there
    assert ur.robot.setup == [] and line.bytes == [] and not delays


def test_a_burst_of_garbage(ur, clock):
    grips(ur)
    line = on_line(ur, clock)
    line.bytes = [(clock[0] + i * .0001, 0x55 + i % 3) for i in range(60)]
    assert ur.is_holding() and ur.mm() == pytest.approx(held(ur), abs=.1) and ur.robot.setup == []


@pytest.mark.parametrize('noise', [.0001, .0005, .005, .019, .059])
def test_garbage_for_ever(ur, clock, noise):
    """The board is dead and something babbles on the line all the time. Slow noise once stretched the 4 s to 45 s."""
    grips(ur)
    on_line(ur, clock, noise=noise)
    ur.sim.hung = True
    start = clock[0]
    with pytest.raises(Halt, match=SILENT):
        ur.is_holding()
    assert ur.robot.setup == [0] and 4 <= clock[0] - start < 10


@pytest.mark.parametrize('noise', [.0001, .005, .019])
def test_a_noisy_restart_keeps_the_power(ur, clock, noise):
    """The line may babble as long as the board is away. What it left behind must not cost the time that is left."""
    grips(ur)
    line, back = on_line(ur, clock, noise=noise), clock[0] + 3.5
    ur.sim.hung, handle = True, ur.sim.handle

    def restarts(request):
        ur.sim.hung = clock[0] < back
        line.noise = noise if ur.sim.hung else 0
        return handle(request)
    ur.sim.handle = restarts
    assert ur.is_holding() and ur.robot.setup == []


def test_somebody_else_answers(ur, clock):
    grips(ur)
    handle = ur.sim.handle
    ur.sim.handle = lambda request: frame(5, 3, handle(request)[2:-2])
    start = clock[0]
    with pytest.raises(Halt, match=SILENT):
        ur.is_holding()
    assert ur.robot.setup == [0] and 4 <= clock[0] - start < 6


def test_only_connect_switches_the_power_on():
    text = SCRIPT.read_text(encoding='utf-8')
    assert re.findall(r'^ *set_tool_voltage\((\d+)\)', text, re.M) == ['0', '24'] and text.index('voltage(24)') > text.index('def gripper_connect')


def test_no_urcap(clock):
    program = Program()
    program.robot.connect = lambda host, port: None
    with pytest.raises(Halt, match='54321'):
        program.connect()


def test_python_example_shouts_when_the_board_is_silent(clock, capsys, monkeypatch):
    """A PC cannot switch the 24 V off. So it tells the person how, and ends."""
    sim = SimGripper('rail', part=60)
    monkeypatch.setattr(modbus, 'open_port', lambda *_: sim)
    handle = sim.handle

    def hangs(request):
        sim.hung = sim.hung or sim.holding
        return handle(request)
    sim.handle = hangs
    start = clock[0]
    assert main(['COM9']) == 2 and clock[0] - start < 12
    text = capsys.readouterr().err
    assert 'SWITCH THE 24 V OF THE GRIPPER OFF NOW' in text and 'Tool Output, Voltage 0' in text and 'emergency stop' in text


def test_python_example(capsys, monkeypatch):
    """In real time. A busy computer may need long for a reply, so nobody loses patience here."""
    real = modbus.open_port
    monkeypatch.setattr(modbus, 'open_port', lambda port, baud, _: real(port, baud, 10))
    monkeypatch.setattr(reg, 'VALUES', reg.VALUES | {'SET_SILENCE': reg.SET_SILENCE._replace(standard=0)})
    for kind in KINDS:
        assert main(['--fake', kind]) == 0
        out = capsys.readouterr().out
        assert f'holding a part, about {59 if kind == "iris" else 58} mm wide' in out and ('stays open' if kind == 'link' else 'cannot park') in out and 'type: ' + kind in out
    assert main(['socket://127.0.0.1:1']) == 1
