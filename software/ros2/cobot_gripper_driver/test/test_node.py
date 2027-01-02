"""Runs the node against the simulated gripper, with stand-ins for ROS (see fake_ros.py)."""
import json
import math
import sys
import threading
import time
from pathlib import Path
from xml.etree import ElementTree

import pytest

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
try:
    import cobot_gripper  # noqa: F401
except ImportError:                       # not installed: use the copy in this repository
    sys.path.insert(0, str(HERE.parents[3] / 'host'))
import fake_ros  # noqa: E402

fake_ros.install()
from cobot_gripper import Gripper, RtuBus  # noqa: E402
from cobot_gripper.geometry import KINDS, drive  # noqa: E402
from cobot_gripper.sim import SimGripper  # noqa: E402
from cobot_gripper_driver import gripper_node  # noqa: E402

FAST = 4                                  # the simulated gripper runs this much faster than real time


def until(condition, seconds=10):
    end = time.perf_counter() + seconds
    while not condition():
        assert time.perf_counter() < end, 'waited too long'
        time.sleep(0.005)


# joints as in the files of mechanical/cadkit/export_robot.py, made small: rail and iris with one leading joint, link also with a rack
TABLES = {
    'rail': (dict(finR_joint=('slide', True, False), finL_joint=('slide', False, True)),
             [['opening_mm', 'finR_joint_m', 'finL_joint_m'], [0, 0, 0], [140, .07, -.07]]),
    'link': (dict(arm_joint=('turn', True, False), other_joint=('turn', False, True), rack_joint=('slide', False, False)),
             [['opening_mm', 'arm_joint_rad', 'other_joint_rad', 'rack_joint_m'], [0, 0, 0, 0], [70, -.4, .4, .02], [140, -.9, .9, .05]]),
    'iris': (dict(pinion_joint=('turn', False, True), arm1_joint=('turn', True, False), arm2_joint=('turn', False, True), arm3_joint=('turn', False, True)),
             [['opening_mm', 'pinion_joint_rad', 'arm1_joint_rad', 'arm2_joint_rad', 'arm3_joint_rad'], [3, 0, 0, 0, 0], [150, -5, 2.1, 2.1, 2.1]]),
}


@pytest.fixture(scope='module')
def models(tmp_path_factory):
    folder = tmp_path_factory.mktemp('robots')
    for kind, (joints, rows) in TABLES.items():
        (folder / kind).mkdir()
        info = {'joints': {j: dict(kind=k, lead=lead, mimic=mimic) for j, (k, lead, mimic) in joints.items()}}
        (folder / kind / f'{kind}.json').write_text(json.dumps(info))
        (folder / kind / f'{kind}_curves.csv').write_text('\n'.join(','.join(map(str, r)) for r in rows))
    return folder


@pytest.fixture
def start(monkeypatch, models):
    nodes = []

    def make(kind='rail', homed=True, **parameters):
        sim = SimGripper(kind, homed=homed, clock=lambda: FAST * time.perf_counter())
        sim.settings[1] = 0                                   # a busy computer may be slow, this is not what most tests are about
        monkeypatch.setattr(gripper_node, 'Gripper', type('Fake', (Gripper,), {
            '__init__': lambda self, port, slave: Gripper.__init__(self, RtuBus(sim, slave=slave))}))
        monkeypatch.setattr(fake_ros.Node, 'overrides', {'rate': 50, 'models': str(models), **parameters})
        node = gripper_node.GripperNode()
        nodes.append(node)
        node.sim, node.send = sim, node.actions['~/gripper_cmd']
        until(lambda: node.status)
        return node
    yield make
    for node in nodes:
        node.destroy_node()


@pytest.fixture(params=KINDS)
def node(start, request):
    node = start(request.param)
    assert node.services['~/activate']().success and node.sim.mm == node.sim.closed
    assert node.send(0.14).wait() == 'succeeded'
    return node


def newest(node):
    """Values of the last /diagnostics message."""
    return {v.key: v.value for v in node.topics['/diagnostics'][-1].status[0].values}


def test_before_activation(start):
    node = start()
    assert node.send(0.1) is None and 'activate' in node.log[-1]
    until(lambda: node.topics['/diagnostics'])
    assert not node.topics['joint_states']                    # the position is not known yet
    report = node.topics['/diagnostics'][-1].status[0]
    assert report.level == b'\1' and 'not activated' in report.message
    assert node.sim.mm == 0                                   # nothing moved by itself


def test_not_homed(start):
    node = start(homed=False)
    answer = node.services['~/activate']()
    assert not answer.success and 'cobot-gripper home' in answer.message
    until(lambda: node.topics['/diagnostics'] and node.topics['/diagnostics'][-1].status[0].level == b'\2')


@pytest.mark.parametrize('kind', list(TABLES))
def test_homed_while_the_node_runs(start, kind):
    """The first day of a new hand: somebody homes it over USB, the node listens on RS485 since before."""
    node = start(kind, homed=False)
    assert not node.services['~/activate']().success
    Gripper(RtuBus(node.sim)).home(kind, confirmed=True)
    assert node.services['~/activate']().success
    until(lambda: node.topics['joint_states'])
    assert node.send(0.1).wait() == 'succeeded'
    answer = node.services['~/park']()
    assert answer.success and ('stays open' in answer.message) == (kind == 'link')


def test_move(node):
    goal = node.send(0.1)
    assert goal.wait() == 'succeeded' and goal.result.reached_goal and not goal.result.stalled
    assert goal.result.position == pytest.approx(0.1, abs=0.0002)
    state = node.topics['joint_states'][-1]
    if node.sim.kind == 1:
        assert state.name == ['finR_joint'] and state.position == [pytest.approx(.05, abs=.0002)]
    elif node.sim.kind == 3:
        assert state.name == ['arm1_joint'] and state.position == [pytest.approx(2.1 * 97 / 147, abs=.003)]
    else:
        assert state.name == ['arm_joint', 'rack_joint'] and state.position[0] == pytest.approx(-.4 - .5 * 30 / 70, abs=.002)
    seen = [f.position for f in goal.feedback]
    assert len(seen) > 2 and seen == sorted(seen, reverse=True)
    until(lambda: newest(node).get('opening') == '100')
    assert node.topics['/diagnostics'][-1].status[0].level == b'\0'
    assert newest(node)['supply'] == '24' and newest(node)['gripper_type'] == node.sim.kind.name


@pytest.mark.parametrize('asked, real', [(0.0, 30), (1.0, 5), (42.0, 42), (300.0, 100)])
def test_grip(node, asked, real):
    node.sim.part = 60
    goal = node.send(0.0, asked)
    assert goal.wait() == 'succeeded' and goal.result.stalled and not goal.result.reached_goal
    real = min(real, node.sim.drive.possible_force(node.sim.mm))              # OLGA Link does not reach 100 N there
    assert goal.result.position == pytest.approx(0.06 - node.sim.give * real / 1000, abs=0.0002) and goal.result.effort == pytest.approx(real, abs=.5)
    assert node.sim.newton == pytest.approx(real, abs=.5)


def test_limited_grip_says_so(start):
    """100 N on a part of 138 mm: the goal ends well, with the force that is really there."""
    node = start('link')
    node.services['~/activate']()
    node.send(0.14).wait()
    node.sim.part = 138
    goal = node.send(0.0, 100.0)
    assert goal.wait() == 'succeeded' and goal.result.stalled and 40 < goal.result.effort < 98
    until(lambda: newest(node).get('limited') == 'yes')
    until(lambda: 'less force than asked' in node.topics['/diagnostics'][-1].status[0].message)
    assert node.topics['/diagnostics'][-1].status[0].level == b'\1' and float(newest(node)['heat']) > 50


@pytest.mark.parametrize('kind, may, text', [('rail', 90, 'gets warm'), ('link', 58, 'gets warm'), ('iris', 12, 'snap it shut')])
def test_an_empty_hand_that_waits_far_open(start, kind, may, text):
    """The diagnostics say up to where it may wait, and why. It is a hint, no fault: the level stays OK."""
    node = start(kind)
    node.services['~/activate']()
    node.send(0.12).wait()
    until(lambda: text in node.topics['/diagnostics'][-1].status[0].message)
    assert f'{float(newest(node)["wait_opening"]):.0f} mm or less' in node.topics['/diagnostics'][-1].status[0].message
    assert float(newest(node)['wait_opening']) == pytest.approx(may, abs=1) and node.topics['/diagnostics'][-1].status[0].level == b'\0'
    assert node.services['~/park']().success
    until(lambda: text not in node.topics['/diagnostics'][-1].status[0].message)


@pytest.mark.parametrize('kind, text, mm', [('rail', 'cannot park', drive('rail').wait), ('link', 'stays open without power', 140),
                                            ('iris', 'cannot park', drive('iris').wait)])
def test_park_service(start, kind, text, mm):
    node = start(kind)
    assert not node.services['~/park']().success                  # not active yet
    node.services['~/activate']()
    node.send(0.12).wait()
    running = node.send(0.05)                                     # a goal that still runs has to end
    until(lambda: len(running.feedback) > 2)
    answer = node.services['~/park']()
    assert answer.success and text in answer.message and running.wait() == 'aborted'
    assert node.sim.mm == pytest.approx(mm, abs=.1)
    until(lambda: newest(node)['parked'] == ('yes' if kind == 'link' else 'no') and node.topics['/diagnostics'][-1].status[0].level == b'\0')
    node.send(0.1).wait()
    node.sim.part = 60
    node.send(0.0).wait()
    answer = node.services['~/park']()
    assert not answer.success and 'a part is held' in answer.message and node.sim.holding


def test_brake_fault(node):
    node.sim.brake_broken = True
    until(lambda: 'SWITCH THE 24 V' in node.topics['/diagnostics'][-1].status[0].message)
    assert node.topics['/diagnostics'][-1].status[0].level == b'\2' and newest(node)['switch_off_24v'] == 'yes'
    assert node.send(0.05) is None
    answer = node.services['~/activate']()
    assert not answer.success and 'SWITCH THE 24 V' in answer.message


def test_a_part_lost_after_the_goal_is_reported(node):
    node.sim.part = 60
    node.send(0.0, 40.0).wait()
    until(lambda: newest(node).get('holding') == 'yes')
    node.sim.part = None
    until(lambda: newest(node)['part_lost'] == 'yes' and newest(node)['holding'] == 'no')


def test_parameters_count_for_the_next_goal(node):
    node.values |= {'speed': 100, 'force': 12.5, 'part_width': 60}
    assert node.send(0.05).wait() == 'succeeded'
    assert node.sim.goal == (50, 100, 12.5, 60)
    node.values['speed'] = 500
    assert node.send(0.06).wait() == 'aborted' and 'out of range' in node.log[-1]


def test_blocked_while_opening(node):
    assert node.send(0.02).wait() == 'succeeded'
    node.sim.wall = 80
    assert node.send(0.14).wait() == 'aborted'


def test_cancel(node):
    goal = node.send(0.0)
    until(lambda: len(goal.feedback) > 3)
    goal.cancel()
    assert goal.wait() == 'canceled'
    here = node.sim.mm
    time.sleep(0.1)
    assert node.sim.mm == here > 0


def test_newer_goal_takes_over(node):
    first = node.send(0.0)
    until(lambda: len(first.feedback) > 3)
    second = node.send(0.12)
    assert first.wait() == 'aborted'
    assert second.wait() == 'succeeded' and node.sim.mm == pytest.approx(120, abs=0.1)


def test_stop_service(node):
    goal = node.send(0.0)
    until(lambda: len(goal.feedback) > 3)
    assert node.services['~/stop']().success
    assert goal.wait() == 'aborted' and node.sim.mm > 0


@pytest.mark.parametrize('position', [100.0, -0.01, 0.1512, math.nan])
def test_wrong_unit_is_rejected(node, position):
    assert node.send(position) is None and 'opening in m' in node.log[-1]


@pytest.mark.parametrize('kind, value, mm', [('rail', .03, 60), ('link', -.2, 35), ('link', -.9, 140), ('iris', 1.05, 76.5), ('iris', 2.1, 150)])
def test_joint_goals(start, kind, value, mm):
    node = start(kind, goal_is_joint=True)
    assert node.services['~/activate']().success
    goal = node.send(value)
    assert goal.wait() == 'succeeded' and node.sim.mm == pytest.approx(mm, abs=.1)
    assert goal.result.position == pytest.approx(value, abs=.001)
    assert node.send(2.5) is None and 'limits' in node.log[-1]


def test_every_hand_opens_as_far_as_it_can(node):
    full = node.sim.full / 1000
    assert node.send(full).wait() == 'succeeded' and node.sim.mm == node.sim.full
    assert node.send(full + .002) is None and f'outside 0 to {full:g}' in node.log[-1]


def test_without_model_files(start, tmp_path):
    node = start(models=str(tmp_path))
    assert any('model of the rail gripper is missing' in line for line in node.log)
    assert node.services['~/activate']().success and node.send(0.05).wait() == 'succeeded'
    assert not node.topics['joint_states']


def test_lost_connection(node):
    node.sim.settings[1], real = 1250, node.sim.handle

    def handle(request):                                      # half way it does not hear us any more
        if node.sim.mm < 80 and not cut:
            cut.append(1)
            node.sim.slave = 1
        return real(request)
    cut, node.sim.handle = [], handle
    node.values['speed'] = 20
    goal = node.send(0.0)
    assert goal.wait() == 'aborted'
    until(lambda: node.topics['/diagnostics'][-1].status[0].level == b'\2')
    assert 'no reply' in node.topics['/diagnostics'][-1].status[0].message
    assert node.send(0.1) is None and not node.services['~/activate']().success
    node.sim.slave = 9
    until(lambda: node.status)
    here = node.sim.mm
    time.sleep(0.1)
    assert node.sim.mm == here > 0 and not node.status.moving      # does not carry on with the aborted goal
    assert node.send(0.1).wait() == 'succeeded'


def test_success_only_with_the_full_force(node):
    node.send(0.14).wait()
    node.sim.part = 60
    assert node.send(0.0, 100.0).wait() == 'succeeded' and node.sim.newton == pytest.approx(min(100, node.sim.drive.possible_force(node.sim.mm)), abs=.5)


def test_a_goal_that_waits_for_the_port_is_stopped_too(node):
    """The port is busy, a goal comes, then ~/stop. The goal must not start after the stop."""
    here = node.sim.mm
    with node.lock:
        goal = node.send(0.0)
        time.sleep(.2)
        stop = threading.Thread(target=node.services['~/stop'])
        stop.start()
        until(lambda: node.stops)
    stop.join()
    assert goal.wait() == 'aborted' and node.sim.mm == here


def test_shutdown_stops_the_fingers(start, monkeypatch):
    node = start()
    node.services['~/activate']()
    node.send(0.14).wait()
    node.values['speed'] = 10
    node.send(0.0)
    until(lambda: node.busy)
    monkeypatch.setattr(gripper_node, 'GripperNode', lambda: node)
    gripper_node.main()
    here = node.sim.mm
    time.sleep(.1)
    node.sim.handle(b'')
    assert node.sim.mm == here > 100


def test_main_closes_the_port(start, monkeypatch):
    seen = []
    monkeypatch.setattr(gripper_node.GripperNode, 'destroy_node', lambda self: seen.append(self.gripper))
    start().alive = False
    gripper_node.main()
    assert seen == [None]


REAL = HERE.parents[4] / 'dev/simulation/robots'


@pytest.mark.parametrize('kind', KINDS)
def test_exported_model(kind):
    """The files of the CAD, if they are there: names in the table fit the URDF, and all meshes exist."""
    if not (REAL / kind / f'{kind}_curves.csv').exists():
        pytest.skip('not exported yet')
    from cobot_gripper.geometry import Model
    model, root = Model(REAL / kind), ElementTree.parse(REAL / kind / f'{kind}_ros.urdf').getroot()
    joints = {j.get('name'): j for j in root.iter('joint') if j.get('type') != 'fixed'}
    assert {n for n, j in joints.items() if j.find('mimic') is None} == set(model.published)
    for name in model.published:
        limit = joints[name].find('limit')
        for mm in (0, 70, drive(kind).full):
            assert float(limit.get('lower')) - 1e-6 <= model.value(name, mm) <= float(limit.get('upper')) + 1e-6
    for mm in range(0 if kind != 'iris' else 7, int(drive(kind).full) + 1, 7):       # the fingers of Iris touch at 2.6 mm
        assert model.opening(model.value(model.lead, mm)) == pytest.approx(mm, abs=.01)
    start = 'package://cobot_gripper_robots/'
    meshes = {m.get('filename') for m in root.iter('mesh')}
    assert meshes and all(m.startswith(start) for m in meshes)
    if not (REAL / kind / 'meshes').exists():
        pytest.skip(f'no meshes in this copy. They come from: python mechanical/cadkit/export_robot.py {kind} notest')
    assert all((REAL / m[len(start):]).exists() for m in meshes)
