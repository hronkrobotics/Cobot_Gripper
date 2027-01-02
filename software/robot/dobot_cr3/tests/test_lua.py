"""Runs the DobotStudio Pro scripts in a normal Lua interpreter, with fake robot functions.

Needs lua, luajit or texlua on the PATH, or the full path in the LUA environment variable.
"""
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest
from cobot_gripper import ModbusError, RtuBus
from cobot_gripper import gripper_registers as reg
from cobot_gripper.geometry import KINDS, drive, tip_move
from cobot_gripper.sim import SimGripper

HERE = Path(__file__).resolve().parent
LUA = os.environ.get('LUA') or next(filter(None, map(shutil.which, ('lua', 'lua5.4', 'lua5.3', 'lua5.1', 'luajit', 'texlua'))), None)
pytestmark = pytest.mark.skipif(not LUA, reason='no Lua interpreter')


class Robot:
    """The DobotStudio Pro functions, V3 rules."""

    def __init__(self, kind='rail', part=None):
        self.sim, self.calls, self.printed = SimGripper(kind, part=part), [], []
        self.sim.power(False)
        self.bus, self.links = None, set()                         # the controller has room for 5 links

    def ModbusCreate(self, ip, port, slave, rtu):
        assert (ip, port, rtu) == ('127.0.0.1', '60000', '1')
        free = sorted(set(range(5)) - self.links)
        if not free:
            return -1, 0
        self.links.add(free[0])
        self.bus = RtuBus(self.sim, slave=int(slave), retries=0)
        return 0, free[0]

    def GetHoldRegs(self, _, addr, n, kind):
        assert kind == 'U16' and int(n) <= 13
        try:
            return self.bus.read(int(addr), int(n)) 
        except ModbusError:
            return []

    def SetHoldRegs(self, _, addr, n, values, kind):
        values = [int(v) for v in values.split(',')]               # int() fails on "9.0", as a register would
        assert kind == 'U16' and len(values) == int(n) <= 27
        try:
            self.bus.write(int(addr), values)
        except ModbusError:
            pass                                                   # the script sees nothing of it
        return []

    def ModbusClose(self, link):
        self.links.discard(int(link))
        self.bus = None
        return [0]

    def SetToolPower(self, status):
        self.sim.power(status == '0')                              # V3: 0 = on
        return []

    def ToolAnalogMode(self, mode):
        assert mode == '0'
        return []

    def Sleep(self, ms):
        time.sleep(int(ms) / 1000)                                 # fails on "10.0", the real one does too
        return []

    def Sync(self):
        return []

    def run(self, *files):
        p = subprocess.Popen([LUA, str(HERE / 'dobot_api.lua'), *map(str, files)], text=True,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        for line in p.stdout:
            words = line.split()
            if words[:1] == ['CALL']:
                self.calls.append(words[1])
                p.stdin.write(' '.join(map(str, getattr(self, words[1])(*words[2:]))) + '\n')
                p.stdin.flush()
            elif line.strip() == 'DONE':
                return True
            else:
                self.printed.append(line.strip())
        self.printed.append(p.stderr.read())
        return False


FILES = HERE.parent / 'lua/global.lua', HERE.parent / 'lua/src0.lua'


def script(tmp_path, robot, lines):
    main = tmp_path / 'main.lua'
    main.write_text('GripperConnect() ' + lines)
    return robot.run(FILES[0], main)


@pytest.mark.parametrize('kind', KINDS)
@pytest.mark.parametrize('part, text', [(60, 'holding a part, about {} mm wide'), (None, 'nothing between the pads')])
def test_example(clock, kind, part, text):
    robot = Robot(kind, part)
    assert robot.run(*FILES), robot.printed
    link = kind == 'link'
    assert robot.printed[0] == text.format(59 if kind == 'iris' else 58) and ('parked' if link else 'cannot park') in robot.printed[-1]       # the fingers bend, those of Iris less
    wait = 140 if link else min(70, drive(kind).wait)                    # the example opens to 70 mm
    if part and wait < part:                                             # OLGA Iris waits nearly closed, and nobody took the part away: it stands at the part again
        wait = part - robot.sim.give * robot.sim.force
    assert robot.sim.mm == pytest.approx(wait, abs=0.1) and robot.bus is None
    assert robot.calls.count('Sync') == (4 if link or drive(kind).wait < 70 else 3)      # one before every move. Rail already stands where it may wait


def test_links_left_over_from_programs_that_were_stopped(clock, tmp_path):
    robot = Robot('rail')
    robot.links = set(range(5))
    assert script(tmp_path, robot, 'GripperActivate() print(GripperStatus().ready)'), robot.printed
    assert robot.printed == ['true'] and robot.links == {0}


def test_park_and_flags(clock, tmp_path):
    robot = Robot('link')
    assert script(tmp_path, robot, 'GripperActivate() print(GripperPark()) print(GripperPark(), GripperFlags().parked, GripperReserve().heat > 50)'), robot.printed
    assert robot.printed == ['true', 'true\ttrue\ttrue']
    robot = Robot('link', part=60)
    assert not script(tmp_path, robot, 'GripperActivate() GripperOpen(100) GripperClose(60) GripperPark()') and 'a part is held' in ' '.join(robot.printed)
    assert robot.sim.holding


def test_warnings(clock, tmp_path):
    robot = Robot('link', part=138)
    assert script(tmp_path, robot, 'GripperActivate() print(#GripperWarnings()) GripperOpen() GripperClose(nil, 100) print(GripperWarnings()[1])'), robot.printed
    assert robot.printed[0] == '0' and 'less force than asked' in robot.printed[1]
    robot = Robot('rail')
    assert script(tmp_path, robot, 'GripperActivate() GripperOpen() print(GripperWarnings()[1]) print(GripperReserve().wait > 80)'), robot.printed
    assert 'GripperPark' in robot.printed[0] and robot.printed[1] == 'true'
    robot = Robot('iris')                       # its motor stays cool, but the springs may snap the open hand shut
    assert script(tmp_path, robot, 'GripperActivate() GripperOpen() print(GripperWarnings()[1]) print(GripperReserve().wait) GripperPark() print(#GripperWarnings())'), robot.printed
    assert 'snap it shut' in robot.printed[0] and 'warm' not in robot.printed[0] and [float(t) for t in robot.printed[1:]] == [12, 0]


@pytest.mark.parametrize('action', ['GripperHolding()', 'GripperOpen()', 'GripperWarnings()', 'GripperPark()'])
def test_brake_fault_switches_the_tool_power_off(clock, tmp_path, action):
    robot = Robot('rail', part=60)
    before = robot.GetHoldRegs

    def read(*a):
        if len(robot.calls) > 30:
            robot.sim.brake_broken = True
        return before(*a)
    robot.GetHoldRegs = read
    assert not script(tmp_path, robot, 'GripperActivate() GripperOpen(100) for i = 1, 30 do ' + action + ' end')
    assert 'BRAKE BROKEN' in ' '.join(robot.printed) and not robot.sim.powered and robot.calls[-1] == 'SetToolPower'


def test_same_target_with_more_force(clock, tmp_path):
    robot = Robot(part=60)
    assert script(tmp_path, robot, 'GripperActivate() GripperOpen(80) GripperClose(nil, 10) GripperClose(nil, 90, 125) print(GripperHolding())')
    assert robot.printed == ['true'] and robot.sim.newton == 90


def test_part_held_through_a_power_cut(clock, tmp_path):
    robot = Robot(part=60)                                         # the springs hold it
    assert script(tmp_path, robot, 'print(GripperStatus().mm) GripperActivate() print(GripperHolding(), GripperStatus().going)')
    assert robot.printed == ['nil', 'true\tfalse']


@pytest.mark.parametrize('lost', [1, 3])
def test_a_lost_move_is_seen(clock, tmp_path, lost):
    """SetHoldRegs reports nothing. Without a check the program would carry a part away that it thinks it has let go."""
    class Lossy(Robot):
        def SetHoldRegs(self, *a):
            if a[1] == '1100' and self.sim.holding:
                self.misses = getattr(self, 'misses', 0) + 1
                if self.misses <= lost:
                    return []
            return super().SetHoldRegs(*a)
    robot = Lossy(part=60)
    ok = script(tmp_path, robot, 'GripperActivate() GripperOpen(80) GripperClose(60) GripperOpen(100) print(GripperHolding())')
    assert ok == (lost < 3)
    assert robot.printed == ['false'] if ok else 'did not take the move' in ' '.join(robot.printed)


def test_too_hot_to_close(clock, tmp_path):
    robot = Robot(part=60)
    robot.sim.celsius = 90
    assert not script(tmp_path, robot, 'GripperActivate() GripperOpen(100) GripperClose(60)')
    assert 'did not take the move, fault 8' in ' '.join(robot.printed) and robot.sim.mm == 100


@pytest.mark.parametrize('kind', KINDS)
def test_tip_move_is_the_same_as_in_python(clock, tmp_path, kind):
    pairs = [(140, 60), (0, 140), (33, 7.5), (140, 140), (-3, 150)]
    robot = Robot(kind)
    assert script(tmp_path, robot, ' '.join(f'print(GripperTipMove({a}, {b}))' for a, b in pairs)), robot.printed
    assert [float(v) for v in robot.printed] == pytest.approx([tip_move(kind, a, b) for a, b in pairs])


SILENT = 'gripper: no reply from the board. The tool power was switched off'


class Moody(Robot):
    """when(robot) is asked before every read and may do something to the gripper."""

    def __init__(self, when, **options):
        super().__init__(**options)
        self.when, self.reads, self.log = when, 0, []

    def GetHoldRegs(self, *a):
        self.reads += 1
        self.when(self)
        return super().GetHoldRegs(*a)

    def SetToolPower(self, status):
        self.log.append((status, time.perf_counter()))
        return super().SetToolPower(status)


HOLD = 'GripperActivate() GripperOpen(80) GripperClose(60) print("held") '


@pytest.mark.parametrize('fault', ['hung', 'no power'])
def test_silent_for_ever_while_holding(clock, tmp_path, fault):
    since = []

    def when(robot):
        if robot.printed and not since:
            since.append(clock[0])
            robot.sim.hung = True
            if fault == 'no power':
                robot.sim.power(False)
    robot = Moody(when, part=60)
    assert not script(tmp_path, robot, HOLD + 'while true do GripperHolding() Sleep(100) end')
    assert SILENT in ' '.join(robot.printed) and robot.printed[0] == 'held'
    assert [s for s, _ in robot.log] == ['0', '1'] and 4 <= robot.log[1][1] - since[0] < 5 and robot.calls[-1] == 'SetToolPower'


def test_no_answer_as_a_number(clock, tmp_path):
    """Nobody says what GetHoldRegs gives back without an answer. A -1 once stopped the script with the power still on."""
    class Number(Robot):
        def GetHoldRegs(self, *a):
            self.sim.hung = True
            return super().GetHoldRegs(*a) or [-1]
    robot = Number(part=60)
    assert not script(tmp_path, robot, 'GripperActivate()')
    assert SILENT in ' '.join(robot.printed) and not robot.sim.powered


def test_silent_in_a_move(clock, tmp_path):
    def when(robot):
        robot.sim.hung = robot.sim.hung or robot.sim.command[0] and 20 < robot.sim.mm < 70
    robot = Moody(when)
    assert not script(tmp_path, robot, 'GripperActivate() GripperOpen(80) GripperClose()')
    assert SILENT in ' '.join(robot.printed) and [s for s, _ in robot.log] == ['0', '1']


@pytest.mark.parametrize('lost', [1, 2, 5])
def test_some_lost_answers_change_nothing(clock, tmp_path, lost):
    left = [lost]

    def when(robot):
        robot.sim.hung = bool(robot.printed) and left[0] > 0
        left[0] -= bool(robot.printed)
    robot = Moody(when, part=60)
    assert script(tmp_path, robot, HOLD + 'print(GripperHolding())'), robot.printed
    assert robot.printed == ['held', 'true'] and [s for s, _ in robot.log] == ['0'] and left[0] < 0


def test_a_board_that_restarts_keeps_its_power(clock, tmp_path):
    back = []

    def when(robot):
        if robot.printed and not back:
            back.append(clock[0] + 3)
            robot.sim.hung = True
        if robot.sim.hung and clock[0] > back[0]:
            robot.sim.power(False)
            robot.sim.power(True)
    robot = Moody(when, part=60)
    assert not script(tmp_path, robot, HOLD + 'while true do GripperHolding() Sleep(100) end')
    assert 'it started again. Only the springs hold a part' in ' '.join(robot.printed) and [s for s, _ in robot.log] == ['0'] and robot.sim.powered


def test_the_board_needs_some_seconds_after_power_on(clock, tmp_path):
    awake = clock[0] + 4

    def when(robot):
        robot.sim.hung = clock[0] < awake
    robot = Moody(when)
    assert script(tmp_path, robot, 'GripperActivate() print(GripperStatus().mm)'), robot.printed
    assert robot.printed == ['0.0'] and [s for s, _ in robot.log] == ['0']


def test_late_and_wrong_answers(clock, tmp_path):
    """The controller checks the messages. What it cannot use comes back as an empty table, or shorter than asked."""
    class Odd(Robot):
        odd = [[], [7], [], [7, 7]]

        def GetHoldRegs(self, *a):
            good = super().GetHoldRegs(*a)
            return self.odd.pop() if self.printed and self.odd else good
    robot = Odd(part=60)
    assert script(tmp_path, robot, HOLD + 'print(GripperStatus().mm)'), robot.printed
    assert robot.printed == ['held', '57.0'] and not robot.odd and robot.sim.powered


def test_nothing_switches_the_power_on_again(clock, tmp_path):
    robot = Moody(lambda robot: setattr(robot.sim, 'hung', bool(robot.printed)), part=60)
    assert script(tmp_path, robot, HOLD + '''print(pcall(GripperHolding)) print(pcall(GripperOpen)) print(pcall(GripperActivate)) print(pcall(GripperConnect))''')
    assert [s for s, _ in robot.log] == ['0', '1', '1', '1'] and 'start the program again' in robot.printed[-1]


@pytest.mark.parametrize('lines, text', [
    ('GRIPPER_ID = 1 GripperConnect() GripperActivate()', 'gripper: no reply'),
    ('GripperClose()', 'Only the springs hold a part. Call GripperActivate first'),
    ('GripperActivate() GripperMove(141)', 'gripper: allowed are 0 to 140 mm'),
    ('GripperActivate() GripperMove(50, 50, 101)', 'gripper: allowed are 0 to 140 mm'),
    ('GripperActivate() GripperMove(50, 50, 30, 141)', 'gripper: allowed are 0 to 140 mm'),
    # the gripper ends a move by itself if it is too hot or was left alone for too long
    ('GripperActivate() GripperWait = function() Sleep(2000) return GripperStatus() end GripperMove(140, 10)', 'gripper: stopped before the target, fault 9'),
])
def test_clear_errors(clock, tmp_path, lines, text):
    robot = Robot()
    assert not script(tmp_path, robot, lines)
    assert text in ' '.join(robot.printed)


def test_iris_opens_to_150(clock, tmp_path):
    robot = Robot('iris')
    assert script(tmp_path, robot, 'GripperActivate() GripperMove(141) GripperOpen() print(GripperStatus().mm, GripperPark(), GripperStatus().mm)'), robot.printed
    assert robot.printed == ['150.0\tfalse\t12.0'] and robot.sim.mm == 12 == drive('iris').wait
    assert not script(tmp_path, robot, 'GripperActivate() GripperMove(151)') and 'allowed are 0 to 150 mm' in ' '.join(robot.printed)


def test_other_errors(clock, tmp_path):
    robot = Robot()
    robot.sim.homed_as = 0
    assert not script(tmp_path, robot, 'GripperActivate()') and 'not homed' in ' '.join(robot.printed)
    robot = Robot()
    robot.sim.wall = 90
    assert not script(tmp_path, robot, 'GripperActivate() GripperOpen()') and 'while opening' in ' '.join(robot.printed)
    robot = Robot()
    robot.Sync = lambda: robot.sim.fail(reg.Fault.INTERNAL, reg.Detail.MOTOR_SILENT) or []            # the data line of the motor breaks before the move
    assert not script(tmp_path, robot, 'GripperActivate() GripperClose()') and 'no messages from the motor' in ' '.join(robot.printed)
