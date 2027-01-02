import socket
import threading
import time

import pytest
from cobot_gripper import BoardSilent, BrakeBroken, Gripper, GripperError
from cobot_gripper.geometry import KINDS, tip_move
import dobot_gripper
from dobot_gripper import Dashboard, DobotBus, DobotError, demo, main
from fake_dobot import FakeDobot, FakeServer


@pytest.fixture(params=KINDS)
def robot(request, monkeypatch):
    """In real time. A busy computer may need long for a reply, so nobody loses patience here."""
    monkeypatch.setattr(Dashboard.__init__, '__defaults__', (29999, 60))
    robot = FakeDobot(request.param, part=60)
    robot.sim.settings[1] = 0
    robot.server = FakeServer(robot, port=0).start()
    robot.port = robot.server.server_address[1]
    yield robot
    robot.server.shutdown()
    robot.server.server_close()


@pytest.mark.parametrize('command, reply', [
    ('SetTerminal485(115200)', '0,{},SetTerminal485(115200);'),
    ('GetTerminal485()', '0,{9600,N,1},GetTerminal485();'),
    ('modbuscreate(127.0.0.1,60000,9,1)', '0,{0},modbuscreate(127.0.0.1,60000,9,1);'),
    ('Mov(-500,100,200,150,0,90)', '-10000,{},Mov(-500,100,200,150,0,90);'),
    ('ModbusClose()', '-20000,{},ModbusClose();'),
    ('SetTerminal485(fast)', '-30001,{},SetTerminal485(fast);'),
    ('ModbusClose(7)', '-40001,{},ModbusClose(7);'),
    ('GetHoldRegs(0,2000,3)', '-1,{},GetHoldRegs(0,2000,3);'),           # no link made yet
])
def test_fake_controller_replies(command, reply):
    assert FakeDobot().handle(command) == reply


def test_at_most_four_registers():
    robot = FakeDobot()
    robot.handle('SetTerminal485(115200)')
    robot.handle('ModbusCreate(127.0.0.1,60000,9,1)')
    assert robot.handle('GetHoldRegs(0,2000,4,U16)').startswith('0,{')
    assert robot.handle('GetHoldRegs(0,2000,5,U16)').startswith('-40003,')
    assert robot.handle('SetHoldRegs(0,1000,3,{0,0,0}, U16)').startswith('0,{}')
    assert robot.handle('SetHoldRegs(0,1000,1,{256},U16)').startswith('0,{}')


def test_demo(robot, capsys):
    assert main(['127.0.0.1', '--port', str(robot.port)]) == 0
    out = capsys.readouterr().out
    s = 60 - 20 * robot.sim.give                                         # the fingers bend with 20 N
    assert f'holding a part, about {s:.0f} mm wide' in out and f'type: {robot.sim.kind.name.lower()}' in out
    assert f'must move {tip_move(robot.sim.kind, 70, s):.1f} mm' in out
    assert ('stays open without power' if robot.sim.kind == 2 else 'cannot park') in out
    assert robot.masters == {}                                           # the link was released
    names = {c.split('(')[0] for c in robot.log}
    assert names == {'SetTerminal485', 'ModbusCreate', 'GetHoldRegs', 'SetHoldRegs', 'ModbusClose'}


def test_nothing_to_grip(clock, robot, capsys):
    robot.sim.part = None
    with Gripper(DobotBus('127.0.0.1', robot.port)) as g:
        demo(g)
    assert 'nothing between the pads' in capsys.readouterr().out


def test_long_blocks_are_split(robot):
    bus = DobotBus('127.0.0.1', robot.port)
    assert len(bus.read(2000, 16)) == 16
    assert len([c for c in robot.log if c.startswith('GetHoldRegs')]) == 4
    bus.write(1000, [0x0100, 0, 0, 0, 0, 0])
    assert bus.read(1000, 6) == [0x0100, 0, 0, 0, 0, 0]


def test_refused_commands_say_why(clock, robot):
    """The controller hides the error number of the gripper, so the class has to look at the status."""
    g = Gripper(DobotBus('127.0.0.1', robot.port))
    with pytest.raises(GripperError, match='not activated'):
        g.close()
    g.activate()
    with pytest.raises(GripperError, match='while the gripper is off'):
        g.set('silence', 2000)


def test_homing_through_the_robot(clock, robot):
    robot.sim.part = None
    robot.sim.homed_as = 0
    g = Gripper(DobotBus('127.0.0.1', robot.port))
    assert g.home(robot.sim.kind, confirmed=True).ready and g.type == robot.sim.kind


def test_brake_fault_over_the_robot(clock, robot):
    """The V3 commands cannot switch the tool power, so the program has to tell a person."""
    g = Gripper(DobotBus('127.0.0.1', robot.port))
    g.activate()
    robot.sim.brake_broken = True
    with pytest.raises(BrakeBroken, match='SWITCH THE 24 V'):
        g.open()
    assert 'SWITCH THE 24 V' in g.warnings()[0] and g.reserve().brake_current > 2


def test_links_left_over_from_a_crash(robot):
    for _ in range(5):
        robot.handle('ModbusCreate(127.0.0.1,60000,9,1)')
    assert not Gripper(DobotBus('127.0.0.1', robot.port)).status().ready


SILENT = r'SWITCH THE 24 V OF THE GRIPPER OFF NOW.*only the springs hold it.*SetToolPower\(1\).*robot controller off'


def holds(robot):
    g = Gripper(DobotBus('127.0.0.1', robot.port))
    g.activate()
    g.open(100)
    assert g.close(width=60).holding
    return g


@pytest.mark.parametrize('fault', ['hung', 'no power'])
def test_silent_for_ever_while_holding(clock, robot, fault):
    """No V3 command switches the tool power, so a person has to. After that every call fails at once."""
    g = holds(robot)
    robot.sim.hung = True
    if fault == 'no power':
        robot.sim.power(False)
    start = clock[0]
    with pytest.raises(BoardSilent, match=SILENT):
        g.status()
    assert 4 <= clock[0] - start < 5
    robot.sim.power(True)                                                # nobody has looked after it yet
    asked = len(robot.log)
    for action in (g.status, g.open, g.activate, g.stop):
        with pytest.raises(BoardSilent):
            action()
    assert len(robot.log) == asked


def test_silent_in_a_move(clock, robot):
    robot.sim.part = None
    g = Gripper(DobotBus('127.0.0.1', robot.port))
    g.activate()
    g.open()
    handle = robot.handle

    def hangs(text):
        robot.sim.hung = robot.sim.hung or robot.sim.mm < 70
        return handle(text)
    robot.handle = hangs
    with pytest.raises(BoardSilent, match=SILENT):
        g.close()


@pytest.mark.parametrize('lost', [1, 2, 5])
def test_some_lost_answers_change_nothing(clock, robot, lost):
    g = holds(robot)
    handle, left = robot.handle, [lost]

    def loses(text):
        robot.sim.hung = left[0] > 0
        left[0] -= 1
        return handle(text)
    robot.handle = loses
    assert g.status().holding and left[0] < 0


def test_a_board_that_restarts(clock, robot):
    g = holds(robot)
    robot.sim.hung = True
    handle, back = robot.handle, clock[0] + 3

    def restarts(text):
        if robot.sim.hung and clock[0] > back:
            robot.sim.power(False)
            robot.sim.power(True)
        return handle(text)
    robot.handle = restarts
    s = g.status()
    assert not s.ready and not s.holding
    with pytest.raises(GripperError, match='not activated'):
        g.open()
    g.activate()
    assert g.details()['HOLDING']


def test_the_controller_waits_longer_than_we_do(robot, monkeypatch):
    """No answer from the controller to a question for the gripper, but it is there: then the gripper is silent."""
    g = holds(robot)
    handle, wait = robot.handle, threading.Event()
    monkeypatch.setattr(dobot_gripper, 'PATIENCE', 1)
    g.bus.dash.timeout = 1
    g.bus.dash.close()

    def slow(text):
        if text.startswith('GetHoldRegs'):
            wait.wait(3)
        return handle(text)
    robot.handle = slow
    with pytest.raises(BoardSilent, match=SILENT):
        g.status()
    wait.set()


def test_controller_gone(robot):
    """That is no silent board, so no false alarm."""
    g = holds(robot)
    robot.server.shutdown()
    robot.server.server_close()
    g.bus.dash.close()
    with pytest.raises(DobotError, match='cannot connect'):
        g.status()


def test_demo_shouts(clock, robot, capsys):
    handle = robot.handle

    def hangs(text):
        robot.sim.hung = robot.sim.hung or robot.sim.holding
        return handle(text)
    robot.handle = hangs
    assert main(['127.0.0.1', '--port', str(robot.port)]) == 2
    assert 'SWITCH THE 24 V OF THE GRIPPER OFF NOW' in capsys.readouterr().err


def test_a_late_reply_is_not_taken_for_the_next_one():
    """The controller answers the first command only after we have given up."""
    server = socket.create_server(('127.0.0.1', 0))

    def serve():
        for delay in (.6, 0):
            link = server.accept()[0]
            command = link.recv(100).decode()
            time.sleep(delay)
            link.sendall(f'0,{{{command[4:6]}}},{command};'.encode())
    threading.Thread(target=serve, daemon=True).start()
    dash = Dashboard('127.0.0.1', server.getsockname()[1], timeout=.3)
    with pytest.raises(DobotError, match='no full reply'):
        dash.ask('Get(11)')
    dash.timeout = 5
    assert dash.ask('Get(22)') == ['22']
    dash.close()
    server.close()


def test_no_controller():
    assert main(['127.0.0.1', '--port', '1']) == 1
