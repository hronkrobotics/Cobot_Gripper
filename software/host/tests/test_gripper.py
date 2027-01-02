"""The API against the simulated gripper, for all three types."""
import threading
import time

import pytest

from cobot_gripper import BrakeBroken, Gripper, GripperError, GripperType, ModbusError, RtuBus
from cobot_gripper import gripper_registers as reg
from cobot_gripper.geometry import drive
from cobot_gripper.sim import SimGripper


def hold(clock, g, seconds):
    for _ in range(round(seconds / 0.05)):
        clock[0] += 0.05
        g.status()


@pytest.fixture
def ready(g):
    g.activate()
    return g


# ---- start
def test_type_comes_from_the_board(g, sim):
    assert g.type == sim.kind and g.type in (GripperType.RAIL, GripperType.LINK, GripperType.IRIS)


def test_activation_does_not_open(g, sim):
    assert g.status().mm is None and 'not activated, position not known' == str(g.status())
    s = g.activate()
    assert s.ready and s.mm == sim.mm == sim.closed
    g.move(50)
    assert g.activate().mm == pytest.approx(50, abs=.1)            # already active, does nothing


def test_power_cut_keeps_the_part(ready, sim, clock):
    ready.open()
    sim.part = 60
    ready.close()
    sim.power(False)
    with pytest.raises(ModbusError, match='no reply'):
        ready.status()
    clock[0] += 5
    sim.power(True)
    s = ready.activate()
    assert s.ready and not s.going and s.mm == pytest.approx(60 - 2 * sim.drive.spring(60) / sim.drive.stiff, abs=.06) and ready.is_holding()


def test_open_fingers_close_after_a_power_cut(ready, sim, clock):
    ready.open(100)
    sim.power(False)
    clock[0] += .2
    sim.power(True)
    assert 50 < sim.mm < 90                                              # the brake on the board slows them down
    t = clock[0]
    assert ready.activate().mm == sim.closed and 3 < clock[0] - t < 6


# ---- parking
@pytest.mark.parametrize('kind', ['rail', 'link', 'iris'])
def test_only_a_parked_hand_stays_open_without_power(clock, kind):
    sim = SimGripper(kind)
    g = Gripper(RtuBus(sim))
    g.activate()
    g.move(130)
    assert g.park() == (kind == 'link') == g.parked
    here = g.status().mm
    assert here == pytest.approx(140 if kind == 'link' else min(130, drive(kind).wait), abs=3)
    hold(clock, g, 2)
    assert (g.details()['MOTOR_CURRENT'] == 0) == g.parked and g.warnings() == []
    sim.power(False)
    clock[0] += 600
    sim.power(True)
    assert sim.mm == (140 if kind == 'link' else sim.closed)
    s = g.activate()
    hold(clock, g, .5)
    assert s.mm == sim.mm and g.parked == (kind == 'link')               # recognised again, nothing moves
    g.close()
    assert not g.parked


def test_park_while_the_fingers_still_open(clock):
    sim = SimGripper('rail')
    g = Gripper(RtuBus(sim))
    g.activate()
    g.open(140, wait=False)
    while g.status().mm < 60:
        clock[0] += .01
    assert not g.park()
    hold(clock, g, 3)
    assert g.status().mm == pytest.approx(drive('rail').wait, abs=1) and g.warnings() == []


def test_park_never_drops_a_part(ready, sim):
    ready.open(100)
    sim.part = 60
    ready.close()
    with pytest.raises(GripperError, match='a part is held'):
        ready.park()
    assert ready.is_holding()


def test_rail_parks_only_to_close(clock):
    """A closed or half open rail gripper waits well where it is."""
    g = Gripper(RtuBus(SimGripper('rail')))
    g.activate()
    g.move(40)
    assert g.park() is False and g.status().mm == pytest.approx(40)


def test_a_hand_that_does_not_stay_parked(clock):
    class Worn(SimGripper):
        parked = False
    g = Gripper(RtuBus(Worn('link')))
    g.activate()
    with pytest.raises(GripperError, match='does not stay parked'):
        g.park()


# ---- force and heat
def test_limited(clock):
    """100 N at 138 mm: OLGA Link has only its springs and a little motor there."""
    sim = SimGripper('link')
    g = Gripper(RtuBus(sim))
    g.activate()
    g.open()
    sim.part = 138
    s = g.close(force=100)
    d = g.details()
    assert s.holding and d['LIMITED'] and d['FORCE'] < 97 and 'less force than asked' in g.warnings()[0]
    assert d['FORCE'] == pytest.approx(g.reserve().possible_force, abs=1)
    assert g.close(force=30).holding and not g.details()['LIMITED'] and g.warnings() == []


def test_long_grip_fades_but_never_ends(ready, sim, clock):
    ready.open(100)
    sim.part = 60
    ready.close(force=60)
    hold(clock, ready, 1200)
    assert ready.details()['FORCE'] == min(60, round(sim.newton, 1)) and not ready.details()['HEAT_WARNING']          # this can stay for ever
    if sim.drive.possible_force(60) < 60:
        return                                           # Iris: the limit for one finger alone is below what heat allows
    ready.close(force=100)
    first, seen = ready.details()['FORCE'], []
    for _ in range(90):
        hold(clock, ready, 10)
        d = ready.details()
        seen.append((d['HEAT_WARNING'], d['FORCE'], d['LIMITED']))
        assert ready.is_holding()
    assert seen[0][0] == 0 and seen[-1][0] == 1 and seen[-1][2] == 1 and any('warm' in t for t in ready.warnings())
    assert sim.drive.force_when_warm(60) - 1 <= seen[-1][1] < first - 5
    assert next(i for i, q in enumerate(seen) if q[0]) <= next(i for i, q in enumerate(seen) if q[1] < first - 1)       # the warning comes first


def test_a_gentle_grip_on_a_wide_part_warms_the_motor(clock):
    """The motor holds the springs back, as with an open hand. Less force would make it worse."""
    sim = SimGripper('rail', part=130)
    g = Gripper(RtuBus(sim))
    g.activate()
    g.close(force=5)
    hold(clock, g, 3600)
    assert g.is_holding() and g.details()['HEAT_WARNING'] and any('With about 53 N it stays cool' in t for t in g.warnings())
    g.close(force=15)
    hold(clock, g, 7200)
    assert g.is_holding() and not g.details()['HEAT_WARNING']


@pytest.mark.parametrize('kind, part, calm', [('rail', 120, 60), ('link', 120, 35), ('iris', 149, 20)])      # OLGA Iris grips that hard only on its widest parts
def test_a_strong_grip_for_hours_warns(clock, kind, part, calm):
    sim = SimGripper(kind)
    g = Gripper(RtuBus(sim))
    g.activate()
    g.open()
    sim.part = part
    g.close(force=calm)
    hold(clock, g, 2400)
    assert not any('creeps' in t for t in g.warnings())
    g.close(force=100)
    hold(clock, g, 1700)
    assert not g.details()['LONG_HOLD']
    hold(clock, g, 200)
    assert g.is_holding() and any('creeps' in t for t in g.warnings())
    g.close(force=calm)
    hold(clock, g, 100)
    assert not g.details()['LONG_HOLD']


def test_waiting_where_it_may_is_no_problem(clock):
    """At 90 mm OLGA Rail gets warm enough for the bit, and may stay there all the same. Nobody needs to do anything."""
    sim = SimGripper('rail')
    g = Gripper(RtuBus(sim))
    g.activate()
    g.open(drive('rail').wait)
    sim.warm = 0.9 * sim.drive.ever ** 2
    texts = g.warnings()
    assert g.details()['HEAT_WARNING'] and len(texts) == 1 and 'The empty hand may wait here' in texts[0] and 'Hold with' not in texts[0]


def test_waiting_far_open_warms_the_motor(clock):
    sim = SimGripper('rail')
    g = Gripper(RtuBus(sim))
    g.activate()
    g.open(140)
    assert 'park()' in g.warnings()[0]
    hold(clock, g, 1800)
    assert g.details()['HEAT_WARNING'] and g.status().mm == 140 and g.reserve().heat > 85        # open is never given up
    g.park()
    hold(clock, g, 3600)
    assert g.status().mm == pytest.approx(drive('rail').wait, abs=3) and g.reserve().heat <= 85      # below the warning, and a grip has its full force again


def test_iris_waiting_open_is_told_even_if_the_motor_stays_cool(clock):
    """Its motor may hold it fully open for ever, and register 2101 says so. But if the driver stops, the springs snap the hand shut."""
    sim = SimGripper('iris')
    g = Gripper(RtuBus(sim))
    assert g.activate().ready and g.warnings() == []
    g.open()
    texts = g.warnings()
    assert reg.WAIT_OPENING.real(g.bus.read(reg.WAIT_OPENING.address, 1)[0]) == 150 and g.reserve().wait_opening == 12 and len(texts) == 1
    assert 'snap it shut' in texts[0] and '12 mm or less' in texts[0] and '10 mm wider' in texts[0] and 'warm' not in texts[0]
    sim.part = 60                                       # wide open round a part it still waits. A grip is no waiting
    assert g.close(width=60, force=20).holding and g.warnings() == []
    sim.part = None
    g.open()
    assert not g.park() and g.status().mm == pytest.approx(12, abs=.1) and g.warnings() == []


@pytest.mark.parametrize('kind, may', [('rail', 90), ('link', 58), ('iris', 12)])
def test_where_the_hand_may_wait(clock, kind, may):
    """The smaller one of what the heat allows and the own rule of the hand. Until it is homed nobody knows."""
    sim = SimGripper(kind, homed=False)
    g = Gripper(RtuBus(sim))
    assert g.reserve().wait_opening is None
    g.home(kind, confirmed=True)
    assert g.reserve().wait_opening == g.reserve(sim.kind).wait_opening == pytest.approx(may, abs=1) and drive(kind).wait == may
    assert g.warnings() == []                           # also right after the homing, which leaves OLGA Rail at 92 mm


# ---- the brake on the board
def test_broken_brake(ready, sim, clock):
    ready.open(100)
    sim.part = 60
    ready.close(force=50)
    sim.brake_broken = True
    hold(clock, ready, .1)
    assert ready.status().fault == 12 and ready.reserve().brake_current > 2
    for call in (ready.is_holding, ready.activate, ready.open, lambda: ready.parked, ready.wait):
        with pytest.raises(BrakeBroken, match='SWITCH THE 24 V'):
            call()
    assert 'SWITCH THE 24 V' in ready.warnings()[0] and 50 < sim.mm < 60          # the springs keep the part
    sim.power(False)
    sim.brake_broken = False                                                      # repaired
    sim.power(True)
    assert ready.activate().ready and ready.is_holding()


def test_brake_breaks_during_a_move(ready, sim, clock):
    ready.open(100)
    ready.close(speed=10, wait=False)
    sim.brake_broken = True
    with pytest.raises(BrakeBroken):
        ready.wait()


def test_a_repeated_command_does_nothing_after_power_on(g, sim, clock):
    g.bus.write(reg.COMMAND, reg.command(True, True, 3, 255, 255))
    clock[0] += 1
    assert g.status().fault == 7 and sim.mm == sim.closed
    assert g.activate().ready


@pytest.mark.parametrize('kind', ['rail', 'link', 'iris'])
def test_homing(clock, kind):
    sim = SimGripper(kind, homed=False)
    g = Gripper(RtuBus(sim))
    with pytest.raises(GripperError, match='home it first'):
        g.activate()
    with pytest.raises(ValueError, match='confirmed=True'):
        g.home(kind)
    assert sim.mm == sim.closed
    t = clock[0]
    assert g.home(kind, confirmed=True).mm == pytest.approx({'rail': drive('rail').home_end(), 'link': 140, 'iris': 12}[kind], abs=.1)
    assert 9 < clock[0] - t < 18 and g.type.name.lower() == kind and g.status().ready
    clock[0] += .3
    assert g.parked == (kind == 'link')


@pytest.mark.parametrize('kind, told, part, text', [
    ('rail', 'link', None, 'do not fit this gripper type'), ('link', 'rail', None, 'do not fit this gripper type'),
    ('rail', 'rail', 20, 'is something between them'), ('link', 'link', 60, 'is something between them'),
    ('rail', 'link', 39, 'do not fit this gripper type'), ('link', 'rail', 39, 'do not fit this gripper type'),
    ('iris', 'rail', None, 'do not fit this gripper type'), ('link', 'iris', None, 'do not fit this gripper type'), ('iris', 'iris', 20, 'is something between them')])
def test_homing_that_must_fail(clock, kind, told, part, text):
    sim = SimGripper(kind, part=part, homed=False)
    g = Gripper(RtuBus(sim))
    with pytest.raises(GripperError, match=text):
        g.home(told, confirmed=True)
    assert g.type == GripperType.NOT_SET
    with pytest.raises(GripperError, match='home it first'):
        g.activate()


def test_a_thin_part_is_not_noticed(clock):
    """The one mistake that homing cannot see. So a person must look at the pads."""
    sim = SimGripper('rail', part=4, homed=False)
    g = Gripper(RtuBus(sim))
    g.home('rail', confirmed=True)
    assert g.close().mm <= 1 and sim.mm > 2


def test_lost_reply_to_the_homing_command(clock):
    sim = SimGripper('rail', homed=False)
    real, lost = sim.read, []

    def read(n):
        data = real(n)
        if sim.state == reg.State.HOMING and not lost:
            lost.append(data)
            return b''
        return data
    sim.read = read
    assert Gripper(RtuBus(sim)).home('rail', confirmed=True).ready and lost


# ---- moves
@pytest.mark.parametrize('mm', [0, 12.5, 70, 139.9, 140])
def test_move(ready, sim, mm):
    ready.move(30)
    s = ready.move(mm)
    mm = max(mm, sim.closed)
    assert s.arrived and not s.holding and s.mm == pytest.approx(mm, abs=.05)
    assert sim.mm == pytest.approx(mm, abs=.05)


def test_grip(ready, sim):
    ready.open()
    sim.part = 60
    s = ready.close(force=20)
    assert s.holding and ready.is_holding() and s.mm == pytest.approx(60 - 2 * 20 / sim.drive.stiff)        # the fingers bend
    assert ready.details()['FORCE'] == 20
    assert ready.close(force=80).holding and sim.newton == pytest.approx(min(80, sim.drive.possible_force(sim.mm)), abs=.5)            # the same target again, more force
    assert not ready.open().holding and not ready.is_holding()


def test_close_waits_for_the_force(ready, sim):
    """At the first touch there are only a few N. A robot that lifts now drops the part."""
    ready.open()
    sim.part = 60
    ready.close(force=100, wait=False)
    while not ready.status().holding:
        time.sleep(.01)
    assert sim.newton < 15
    ready.open()
    assert ready.close(force=100).holding and sim.newton == pytest.approx(min(100, sim.drive.possible_force(sim.mm)), abs=.5)


def test_move_in_the_same_message_as_the_activation(clock, sim):
    """Allowed for programs that were written for common two-finger grippers. The fingers go there as soon as the gripper is ready."""
    g = Gripper(RtuBus(sim))
    g.off()
    g.bus.write(reg.COMMAND, reg.command(True, True, reg.count_from_mm(80), 128, 60))
    assert g.wait().arrived and sim.mm == pytest.approx(80, abs=.4)


def test_known_width_saves_time(ready, sim, clock):
    times = []
    for width in (0, 60):
        ready.open()
        sim.part = 60
        t = clock[0]
        assert ready.close(width, speed=125, force=10).holding
        times.append(clock[0] - t)
        sim.part = None
    assert times[1] < .7 * times[0]


def test_lost_part(ready, sim, clock):
    ready.open()
    sim.part = 60
    ready.close()
    sim.part = None
    hold(clock, ready, .1)
    assert not ready.is_holding() and ready.details()['PART_LOST']
    assert ready.wait().mm == sim.closed                                 # the fingers follow


def test_lost_part_after_an_activation(ready, sim, clock):
    """The last command is then an activation, not a move. The gripper closes anyway and says so, as the firmware does."""
    ready.open()
    sim.part = 60
    ready.close()
    ready.off()
    ready.activate()
    assert ready.is_holding() and not ready.status().going
    sim.part = None
    hold(clock, ready, 1)
    s = ready.status()
    assert s.going and s.contact == 0 and ready.details()['PART_LOST'] and not ready.is_holding()
    hold(clock, ready, 5)
    assert ready.status().mm == sim.closed


def test_blocked_while_opening(ready, sim):
    sim.wall = 80
    with pytest.raises(GripperError, match='while opening, at 80'):
        ready.open()


def test_stop(ready, clock):
    ready.open()
    ready.close(speed=20, wait=False)
    clock[0] += .5
    ready.stop()
    here = ready.status().mm
    assert 0 < here < 140
    clock[0] += .5
    assert ready.status().mm == here


def test_stop_keeps_a_grip_and_starts_nothing(g, sim, clock):
    g.stop()
    clock[0] += 1
    assert not g.status().ready
    g.activate()
    g.open()
    sim.part = 60
    g.close(force=20)
    g.stop()
    clock[0] += 1
    assert g.is_holding() and sim.newton == 20


def test_stop_keeps_the_goal(ready):
    """Else a program for common two-finger grippers that sets rGTO again would open the fingers."""
    ready.move(80, speed=20, force=40, width=70)
    ready.stop()
    assert ready.bus.read(reg.MOVE, 4) == reg.move(80, 20, 40, 70) and not ready.status().going


@pytest.mark.parametrize('error', [KeyboardInterrupt, ValueError])
def test_leaving_with_an_error_stops_the_fingers(clock, sim, error):
    with pytest.raises(error), Gripper(RtuBus(sim)) as g:
        g.activate()
        g.open()
        g.close(speed=10, wait=False)
        clock[0] += .5
        raise error
    here = sim.mm
    clock[0] += .5
    assert not Gripper(RtuBus(sim)).status().moving and sim.mm == here > 100


def test_ctrl_c_leaves_a_grip_alone(ready, sim):
    ready.open()
    sim.part = 60
    ready.close(force=20)
    with pytest.raises(KeyboardInterrupt), ready:
        raise KeyboardInterrupt
    assert ready.status().holding and sim.newton == 20


def test_two_threads_never_talk_at_once():
    """One waits for the end of a move, the other one wants to stop."""
    class Port(SimGripper):
        busy, clashes = False, 0

        def write(self, data):
            self.clashes += self.busy and len(data) < 64
            self.busy = len(data) < 64
            super().write(data)
            time.sleep(.001)

        def read(self, n):
            data = super().read(n)
            self.busy = self.busy and n == 5
            return data
    port = Port()
    g = Gripper(RtuBus(port))

    def ask():
        for _ in range(40):
            assert g.status().fault == 0
        done.append(1)
    done = []
    threads = [threading.Thread(target=ask) for _ in range(3)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len(done) == 3 and port.clashes == 0


def test_homing_a_hot_gripper_says_why(clock):
    sim = SimGripper(homed=False)
    sim.celsius = 90
    with pytest.raises(GripperError, match='too hot'):
        Gripper(RtuBus(sim)).home('rail', confirmed=True)
    assert sim.mm == 0


def test_stop_during_homing(clock):
    sim = SimGripper('rail', homed=False)
    g = Gripper(RtuBus(sim))
    g.bus.write(reg.HOME, reg.home(1))
    clock[0] += .5
    g.stop()
    clock[0] += 9
    assert not g.status().ready and sim.mm == 0                          # the springs close it


# ---- errors
def test_errors_say_what_to_do(g, sim):
    with pytest.raises(GripperError, match='call activate'):
        g.close()
    g.activate()
    for bad in (dict(mm=sim.full + 1), dict(mm=151), dict(mm=50, width=sim.full + 1), dict(mm=50, speed=5), dict(mm=50, force=150), dict(mm=50, width=-1)):
        with pytest.raises(ValueError, match='out of range'):
            g.move(**bad)
    g.open()
    with pytest.raises(GripperError, match='not finished'):
        g.move(0, speed=10, timeout=.5)
    sim.fail(reg.Fault.INTERNAL, reg.Detail.MOTOR_SILENT)
    with pytest.raises(GripperError, match='no messages from the motor'):
        g.close()
    assert g.activate().ready


def test_low_voltage(ready, sim):
    sim.volts = 16
    with pytest.raises(GripperError, match='24 V too low'):
        ready.open()


def test_too_hot(ready, sim):
    ready.open()
    sim.celsius = 90
    ready.status()
    with pytest.raises(GripperError, match='too hot to close'):
        ready.close()
    assert ready.open().ready
    sim.celsius = 40
    assert ready.close().mm == sim.closed


def test_silence(ready, sim, clock):
    ready.open()
    ready.close(speed=10, wait=False)
    clock[0] += 60                                                       # the program forgot to poll
    s = ready.status()
    assert s.fault == 9 and s.ready and not s.moving and sim.mm > 100
    assert ready.close().mm == sim.closed                                # a new command works again
    ready.open()
    sim.part = 40
    ready.close()
    clock[0] += 600
    assert ready.is_holding() and sim.newton == pytest.approx(min(30, sim.drive.possible_force(sim.mm)), abs=.5)


def test_silence_during_a_wait_says_why(ready, clock):
    ready.open()
    slow = ready.bus.read

    def read(*a):
        clock[0] += 2
        return slow(*a)
    ready.bus.read = read
    with pytest.raises(GripperError, match='stopped before the target.*no message'):
        ready.close(speed=10)


def test_automatic_release(ready, clock):
    ready.move(30)
    ready.bus.write(reg.COMMAND, reg.command(release=True, release_open=True))
    assert ready.status().moving
    with pytest.raises(GripperError, match='release'):
        ready.wait()
    assert ready.status().mm > 138 and ready.status().failed
    assert ready.activate().ready


# ---- settings
def test_settings(g):
    assert g.settings() == {'slave_id': 9, 'silence': 1250, 'peak_current': 1.0, 'force_scale': 100}
    g.set('peak_current', .6)
    g.set('peak-current', .7)
    assert g.settings()['peak_current'] == .7
    with pytest.raises(ValueError, match='out of range'):
        g.set('peak_current', 9)
    with pytest.raises(ValueError, match='no setting'):
        g.set('colour', 1)
    g.activate()
    with pytest.raises(GripperError, match='while the gripper is off'):
        g.set('silence', 2000)


def test_new_slave_id_counts_after_power_on(g, sim):
    g.set('slave_id', 12)
    assert g.settings()['slave_id'] == 12
    sim.power(False)
    sim.power(True)
    assert Gripper(RtuBus(sim, slave=12)).activate().ready


def test_simulated_by_name():
    with Gripper('sim:rail') as a, Gripper('sim:link') as b, Gripper('sim:iris') as c:
        assert (a.type, b.type, c.type) == (1, 2, 3)
        assert [q.activate() and q.open().mm for q in (a, b, c)] == [140, 140, 150]
        assert a.details()['VERSION'] == 299


# ---- the line
class Broken(SimGripper):
    """Damages the first replies."""

    def __init__(self, *damage):
        super().__init__()
        self.damage = list(damage)

    def read(self, n):
        data = super().read(n)
        return self.damage.pop(0)(data) if self.damage and data else data


def test_retries(clock):
    def flip(d):
        return bytes([d[0], d[1] ^ 1]) + d[2:]
    assert Gripper(RtuBus(Broken(flip, lambda d: d[:2]))).status().fault == 0
    with pytest.raises(ModbusError, match='bad reply'):
        Gripper(RtuBus(Broken(*[flip] * 20))).status()
    with pytest.raises(ModbusError, match='no reply'):
        Gripper(RtuBus(SimGripper(), slave=1)).status()


def test_half_a_command_left_in_a_terminal(g, sim, clock):
    """The USB port also takes text. A line without its Enter must not block the requests."""
    sim.write(b'home rail')
    assert g.activate().ready
