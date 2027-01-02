"""A normal working day of all three grippers, played on this computer: the real firmware against every program that can drive it.

    python day.py                      all programs, all grippers, 10 to 45 minutes
    python day.py rail dobot-lua       only these

The motor, the fingers and the cables are simulated, the firmware and the programs are the real ones. After every step the
script compares what the program believes with what the simulated fingers really do. Two moves are ones that nobody should see on a real
bench: the 24 V go away with open fingers, and the brake on the board breaks.
Needs a C++ compiler (g++ or clang++) and: pip install pyserial pytest. dobot-lua also needs lua or texlua, or its path in LUA.
"""
import argparse
import random
import re
import socket
import subprocess
import sys
import tempfile
import threading
from contextlib import suppress

from device import RS485, SOFTWARE, USB, Clock, Device, Port, library, real_sleep

from cobot_gripper import Gripper, GripperError, GripperType, RtuBus
from cobot_gripper.geometry import KINDS, drive
from cobot_gripper.gripper_registers import WAIT_OPENING

PICKS = 50
SOFT = 3.0                       # mm that soft pads give way: closed on nothing the real opening is below Drive.closed
CUT = {'rail': 75, 'link': 120, 'iris': 95}  # mm/s of each finger that the brake on the board may let through when the 24 V go away
HOLD = 600                       # s of the long grip


class Problem(Exception):
    """The program under test stopped with this message."""


# ---- the programs. All do the same things in their own way --------------------------------------------------------------
class Python:
    """software/host over the USB to RS485 adapter."""
    cable, threads, switches = RS485, 0, False                                  # switches: it can switch the 24 V off by itself

    def __init__(self, device):
        self.device = device
        self.start()

    def start(self):
        """The program starts, also again after it was stopped by an error."""
        self.gripper = Gripper(self.bus())

    def bus(self):
        return RtuBus(self.device.port(self.cable))

    def _do(self, action, *a, **named):
        try:
            return action(*a, **named)
        except (GripperError, OSError) as e:
            raise Problem(str(e)) from None

    def activate(self): self._do(self.gripper.activate)
    def open(self, mm): self._do(self.gripper.open, mm)
    def close(self, width, force, speed): self._do(self.gripper.close, width, speed, force)
    def holding(self): return self._do(self.gripper.is_holding)
    def park(self): return self._do(self.gripper.park)
    def mm(self): return self._do(self.gripper.status).mm
    def stop(self): self._do(self.gripper.stop)
    def end(self): self.gripper.disconnect()

    def lock(self):
        bus = self.gripper.bus
        return bus.dash.lock if hasattr(bus, 'dash') else bus._lock

    def busy(self): return self.lock().locked()

    def pause(self, seconds):
        with self.lock():
            self.device.clock.sleep(seconds)


class PythonUsb(Python):
    """software/host over the USB port of the board, where people can also type."""
    cable = USB


class PythonTcp(Python):
    """software/host over TCP, as through the tool port of a UR arm. In real threads."""
    threads = 8

    def bus(self):
        server, device = socket.create_server(('127.0.0.1', 0)), self.device
        port = server.getsockname()[1]

        def serve():
            link = server.accept()[0]
            line = device.port(RS485)

            def back():
                while link.fileno() >= 0:
                    if data := line._take(256):
                        link.sendall(data)
                    real_sleep(.0005)
            threading.Thread(target=back, daemon=True).start()
            while data := link.recv(256):
                line.write(data)
            link.close()
            server.close()
        threading.Thread(target=serve, daemon=True).start()
        return RtuBus(f'socket://127.0.0.1:{port}', timeout=2 if device.on else .05)


class Dobot(Python):
    """software/robot/dobot_cr3/dobot_gripper.py through the fake controller."""

    def bus(self):
        import dobot_gripper
        import fake_dobot
        if not hasattr(self, 'server'):
            fake_dobot.SimGripper = lambda kind, part: self.device.port(RS485)
            dobot_gripper.Dashboard.__init__.__defaults__ = 29999, 60         # a busy computer may need long for a reply
            self.server = fake_dobot.FakeServer(fake_dobot.FakeDobot(), port=0).start()
        return dobot_gripper.DobotBus('127.0.0.1', self.server.server_address[1])

    def end(self):
        super().end()
        self.server.shutdown()
        self.server.server_close()


class DobotLua:
    """software/robot/dobot_cr3/lua/global.lua in a real Lua interpreter."""
    threads, switches = 0, True
    LOOP = '''while true do
  io.write("NEXT\\n") io.flush()
  local ok, r = pcall((loadstring or load)(io.read("*l")))
  io.write(ok and "OK " or "ERROR ", tostring(r), "\\n")
end'''

    def __init__(self, device):
        import test_lua as t
        if not t.LUA:
            raise SystemExit('dobot-lua needs lua or texlua on the PATH, or its path in LUA')
        t.SimGripper = lambda kind, part: PowerPort(device, RS485, .3)
        self.robot, folder, self.library = t.Robot(), tempfile.mkdtemp(), t.FILES[0].as_posix()
        with open(folder + '/loop.lua', 'w') as f:
            f.write(self.LOOP)
        self.lua = subprocess.Popen([t.LUA, str(t.HERE / 'dobot_api.lua'), str(t.FILES[0]), folder + '/loop.lua'], text=True,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        assert self.lua.stdout.readline() == 'NEXT\n'
        self.start()

    def do(self, text):
        self._answer(text)
        result = None
        for line in self.lua.stdout:
            word, _, rest = line.rstrip('\n').partition(' ')
            if word == 'NEXT':
                break
            if word == 'CALL':
                name, *a = rest.split()
                self._answer(' '.join(map(str, getattr(self.robot, name)(*a))))
            else:
                result = word, rest
        if result[0] == 'ERROR':
            raise Problem(result[1])
        return result[1]

    def _answer(self, line):
        self.lua.stdin.write(line + '\n')
        self.lua.stdin.flush()

    def start(self):                                                            # every start of a script project runs global.lua anew
        self.do(f'dofile([[{self.library}]]) GripperConnect()')

    def activate(self): self.do('GripperActivate()')
    def open(self, mm): self.do(f'GripperOpen({mm})')
    def close(self, width, force, speed): self.do(f'GripperClose({width}, {force}, {speed})')
    def holding(self): return self.do('return GripperHolding()') == 'true'
    def park(self): return self.do('return GripperPark()') == 'true'
    def end(self): self.lua.kill()

    def mm(self):
        x = self.do('return GripperStatus().mm')
        return None if x == 'nil' else float(x)


class PowerPort(Port):
    """Also has the switch for the 24 V, as the tool plug of a robot does."""

    def power(self, on):
        self.device.power(on)


class Ur:
    """software/robot/ur/cobot_gripper.script in the small URScript interpreter of its tests."""
    threads, switches = 0, True

    def __init__(self, device):
        import urscript
        self.device, self.halt = device, urscript.Halt
        self.robot = urscript.Robot(lambda host, port: device.port(RS485, .3))
        self.robot.set_tool_voltage = lambda volts: device.power(volts == 24)
        self.call = urscript.load(SOFTWARE / 'robot/ur/cobot_gripper.script', self.robot)
        self.start()

    def do(self, name, *a):
        try:
            return self.call['gripper_' + name](*a)
        except self.halt as e:
            raise Problem(str(e)) from None

    def start(self): self.do('connect')
    def activate(self): self.do('activate')
    def open(self, mm): self.do('open', mm)
    def close(self, width, force, speed): self.do('close', width, force, speed)
    def holding(self): return self.do('is_holding')
    def park(self): return self.do('park')
    def mm(self): return self.do('mm')
    def end(self): pass


class Ros:
    """The node of software/ros2 with stand-ins for ROS. In real threads."""
    threads, switches = 8, False

    def __init__(self, device):
        import fake_ros
        fake_ros.install()
        from cobot_gripper_driver import gripper_node
        gripper_node.Gripper = type('OnTheBench', (Gripper,), {
            '__init__': lambda s, port, slave: Gripper.__init__(s, RtuBus(device.port(RS485), slave=slave))})
        fake_ros.Node.overrides = {'models': 'none'}
        self.device, self.node = device, gripper_node.GripperNode()
        self.start()

    def start(self):
        for _ in range(100):
            if self.node.status:
                return
            self.device.clock.sleep(.1)
        raise Problem(self.node.error)

    def last(self):
        return self.node.log[-1] if self.node.log else ''

    def activate(self):
        r = self.node.services['~/activate']()
        if not r.success:
            raise Problem(r.message)

    def _goal(self, mm, force):
        self.goal = self.node.actions['~/gripper_cmd'](mm / 1000, float(force))
        if self.goal is None:
            raise Problem(self.last())
        self.goal.thread.join()
        if self.goal.state != 'succeeded':
            raise Problem(f'{self.goal.state}: {self.node.reason() if self.node.status is None or not self.node.status.ready else self.node.status}')

    def open(self, mm):
        self._goal(mm, 30)

    def close(self, width, force, speed):
        self.node.values |= {'speed': speed, 'part_width': width}
        self._goal(0, force)

    def holding(self):
        self.device.clock.sleep(.2)                                             # a few polls later
        self.node.diagnose()
        report = self.node.topics['/diagnostics'][-1].status[0]
        if report.level == b'\2':
            raise Problem(report.message)
        return {v.key: v.value for v in report.values}['holding'] == 'yes'

    def mm(self):
        self.device.clock.sleep(.2)
        if self.node.status is None:
            raise Problem(self.node.error)
        return self.node.status.mm

    def park(self):
        r = self.node.services['~/park']()
        if not r.success:
            raise Problem(r.message)
        return 'stays open' in r.message

    def stop(self): self.node.services['~/stop']()
    def busy(self): return False
    def end(self): self.node.destroy_node()

    def pause(self, seconds):
        with self.node.lock:
            self.device.clock.sleep(seconds)


PROGRAMS = {'python': Python, 'python-usb': PythonUsb, 'python-tcp': PythonTcp, 'dobot': Dobot, 'dobot-lua': DobotLua, 'ur': Ur, 'ros': Ros}


# ---- the day -----------------------------------------------------------------------------------------------------------
class Day:
    def __init__(self, lib, name, kind):
        self.name, self.kind, self.wrong, self.notes, self.checks = name, kind, [], [], 0
        self.other = 'link' if kind == 'rail' else 'rail'
        self.clock = Clock(PROGRAMS[name].threads)
        self.d = Device(lib, self.clock, kind)
        self.pc = Gripper(RtuBus(self.d.port(USB)))                             # somebody with a laptop
        self.step, self.drive = '', drive(kind)
        self.full, self.closed = self.drive.full, self.drive.closed
        self.home_end = self.drive.home_end()

    def can(self, force, mm=60):
        """N that this hand presses a part of this width with, when a program asks for force."""
        return min(force, self.drive.possible_force(mm))

    def springs(self, mm=60):
        """N that the springs hold at least without the motor. Friction takes a part away."""
        return min(20, .6 * self.drive.spring(mm))

    def check(self, good, text):
        self.checks += 1
        if not good:
            self.wrong.append(f'{self.step}: {text}')

    def note(self, text):
        """A number worth reading, right or wrong."""
        self.notes.append(text)

    def near(self, value, wanted, room, what):
        self.check(value is not None and abs(value - wanted) <= room, f'{what} is {value if value is None else round(value, 2)}, not {wanted:.1f}')

    def refused(self, words, action, *a):
        """The program must stop here, with a message that helps."""
        try:
            action(*a)
        except (Problem, GripperError) as e:
            self.check(re.search(words, str(e), re.I), f'the message "{e}" does not name the reason ({words})')
        else:
            self.check(False, f'no error, expected one about {words}')

    def during(self, condition, action):
        """While the program waits for the fingers, something else happens."""
        if not self.clock.live:
            return self.clock.when(condition, action)

        def watch():
            while not condition():
                self.clock.sleep(.01)
            action()
        threading.Thread(target=watch, daemon=True).start()

    def pause(self, seconds=5):
        """The robot program does nothing for a while, as after a protective stop."""
        self.p.pause(seconds) if self.clock.live else self.clock.sleep(seconds)

    def closing(self):
        return self.d.speed < -8 and self.d.mm < 90

    def play(self):
        for step in (self.first_start, self.picks, self.lost_part, self.robot_stop, self.stop_call, self.power_cut, self.parking,
                     self.power_cut_at_100, self.can_plug, self.heat_and_dips, self.two_masters, self.bad_cable, self.wide_part,
                     self.long_grip, self.brake_fault, self.wrong_type):
            self.step = step.__name__.replace('_', ' ')
            try:
                step()
            except (Problem, GripperError) as e:
                self.wrong.append(f'{self.step}: stopped by "{e}"')
                with suppress(Problem, GripperError, OSError):                  # get up again for the next step
                    self.d.part = None
                    self.d.cable(True)
                    self.d.set(self.d.BRAKE, 0)
                    self.d.power(True)
                    self.clock.sleep(1)
                    self.pc.off()
                    self.pc.home(self.kind, confirmed=True)
        self.check(self.d.problems == 0, 'the firmware found a mistake in itself')
        with suppress(Problem, OSError):
            self.p.end()
        self.clock.live = 0
        return self

    def grip(self, width=60, force=30, speed=60):
        """A part comes between the open fingers and gets gripped."""
        self.empty()
        self.d.part = width
        self.p.close(width, force, speed)

    def empty(self, mm=None):
        """Open, then the part is taken away."""
        self.p.open(mm or self.full)
        self.d.part = None

    # ---- the steps
    def first_start(self):
        """New board: not homed, then homed with the wrong type, then with the right one."""
        d = self.d
        self.clock.sleep(2)
        self.p, before = PROGRAMS[self.name](d), d.mm
        self.refused('home', self.p.activate)
        self.refused('home|activ', self.p.close, 0, 30, 60)
        self.check(d.commands == 0 and abs(d.mm - before) < .1, f'moved before the homing, {d.commands:.0f} commands to the motor')
        self.refused('type', self.pc.home, self.other, True)
        self.check(self.pc.type == GripperType.NOT_SET, 'the wrong type was stored')
        self.refused('home', self.p.activate)
        self.pc.home(self.kind, confirmed=True)
        self.check(self.pc.type.name.lower() == self.kind, 'the type was not stored')
        self.near(d.mm, self.home_end, 1.5, 'opening after homing')
        waits, says = WAIT_OPENING.real(self.pc.bus.read(WAIT_OPENING.address, 1)[0]), self.drive.free_opening()
        self.check(abs(self.drive.pull(waits) - self.drive.pull(says)) < .05,             # near the middle the torque hardly changes over many mm
                   f'the waiting opening of the firmware is {waits}, not {says:.1f}')
        self.check(self.pc.reserve().wait_opening == min(waits, self.drive.wait), 'the PC program names another place to wait')
        self.p.activate()
        self.near(self.p.mm(), d.mm, .5, 'opening after the activation')

    def picks(self):
        dice, d, p = random.Random(7), self.d, self.p
        self.worst = 0
        for i in range(PICKS):
            self.step = f'pick {i + 1}'
            part = None if i % 8 == 5 else max(dice.randint(6, 260) / 2, 3 + self.closed)
            force, speed = dice.randint(20, 90), dice.randint(15, 125)
            width = part if part and dice.random() < .5 else 0
            goal = min(self.full, (part or 60) + dice.randint(8, 40))
            if d.part:
                self.empty(min(self.full, d.part + 10))
            p.open(goal)
            self.near(d.mm, goal, .5, 'opened')
            self.near(p.mm(), d.mm, .3, 'opening shown')
            self.check(not p.holding(), 'still says it holds')
            if i % 5 == 1:
                self.near(self.pc.reserve().possible_force, self.drive.possible_force(d.mm), 5, f'possible force at {d.mm:.0f} mm')
            d.part = part
            d.set(d.PEAK, 0)
            what = f'part {part}, {force} N, {speed} mm/s, width {width}'
            p.close(width, force, speed)
            newton, mm = d.newton, d.mm                                         # now the robot would lift
            self.check(p.holding() == bool(part), f'{what}: says holding = {p.holding()}')
            if not part:
                self.near(p.mm(), max(mm, 0), .7, f'{what}: opening shown')
                continue
            most = self.can(force, part)                                        # wide open OLGA Link cannot press with everything, OLGA Iris nowhere
            self.near(newton, most, max(2.5, .1 * force), f'{what}: real force')
            self.near(p.mm(), max(mm, 0), .5, f'{what}: opening shown')
            self.worst = max(self.worst, d.peak / force)
            if i % 5 == 0:
                force = dice.randint(20, 90)
                p.close(0, force, speed)
                self.near(d.newton, self.can(force, part), max(2.5, .1 * force), f'{what}, then {force} N: real force')
                self.check(p.holding(), 'lost it while the force changed')

    def lost_part(self):
        d, p = self.d, self.p
        self.grip(60)
        d.part = None                                                           # it slips away
        self.clock.sleep(.2)
        self.check(not p.holding(), 'did not notice that the part is gone')
        for _ in range(20):
            self.clock.sleep(.1)
            p.holding()
        self.near(d.mm, self.closed, SOFT, 'the fingers did not follow, opening')
        self.check(not p.holding(), 'says it holds nothing at all')
        self.grip(60)
        d.part = 40                                                             # it slips and is caught again at a thinner place
        for _ in range(20):
            self.clock.sleep(.1)
            p.holding()
        self.check(p.holding() and d.newton > self.springs(40), 'did not catch it again')
        self.check(self.pc.details()['PART_LOST'], 'does not tell that it slipped')

    def robot_stop(self):
        d, p = self.d, self.p
        self.empty()
        self.during(self.closing, self.pause)
        self.refused('9|no message|silen|abort', p.close, 0, 30, 15)
        here = d.mm
        self.check(here > 20, 'the fingers went on although nobody was there')
        self.clock.sleep(1)
        self.near(d.mm, here, .2, 'standing fingers')
        self.near(p.mm(), here, .3, 'opening shown')
        p.close(0, 30, 60)
        self.near(d.mm, self.closed, SOFT, 'opening after the next command')
        self.grip(50, 40)
        self.pause()
        self.near(d.newton, self.can(40, 50), 4, 'force while nobody talks')
        self.check(p.holding(), 'forgot the part')
        p.close(0, 60, 60)
        self.near(d.newton, self.can(60, 50), 6, 'force after the pause')
        p.open(self.full)

    def stop_call(self):
        d, p = self.d, self.p
        if not hasattr(p, 'stop'):
            return
        self.empty()
        self.during(lambda: self.closing() and not p.busy(), p.stop)
        self.refused('stop|abort', p.close, 0, 30, 30)
        here = d.mm
        self.clock.sleep(1)
        self.check(here > 20 and abs(d.mm - here) < .5, 'the fingers did not stand still')

    def power_cut(self):
        d, p = self.d, self.p
        self.grip(60, 60)
        d.power(False)
        self.clock.sleep(1)
        self.check(d.newton > self.springs(), f'the springs hold only {d.newton:.0f} N')
        self.note(f'60 mm part, 24 V off: {d.newton:.0f} N on each finger')
        self.refused('reply|power|connect', p.holding)
        d.power(True)
        self.clock.sleep(2)
        self.check(d.commands == 0 and d.newton > self.springs(), 'something happened without a command')
        with suppress(Problem):                                                 # the program that was running
            self.refused('activ', p.close, 0, 30, 60)
        self.check(d.newton > self.springs(), 'the old program let the part go')
        p.start()
        p.activate()
        self.check(p.holding(), 'does not know about the held part')
        self.near(p.mm(), d.mm, .5, 'opening shown')
        self.check(d.newton > self.springs(), 'lost force in the activation')
        p.close(0, 45, 60)
        self.near(d.newton, self.can(45), 5, 'force after the activation')
        p.open(120)
        d.part = None
        d.power(False)                                                          # open fingers close
        self.clock.sleep(2)
        d.power(True)
        self.clock.sleep(2)
        p.start()
        p.activate()
        self.near(p.mm(), max(d.mm, 0), .5, 'opening shown')
        self.check(not p.holding(), 'says it holds nothing at all')
        d.set(d.MOTOR_BOOT, 1500)                                               # the motor starts later than the board
        d.power(False)
        self.clock.sleep(1)
        d.power(True)
        self.clock.sleep(.6)
        p.start()
        p.activate()
        d.set(d.MOTOR_BOOT, 300)

    def cut(self, seconds=4):
        """The 24 V go away. Returns the fastest finger, in mm/s."""
        self.d.power(False)
        fastest = 0
        for _ in range(int(seconds / .01)):
            self.clock.sleep(.01)
            fastest = max(fastest, -self.d.speed)
        return fastest

    def back(self):
        """The 24 V come back, the program starts again."""
        before = self.d.mm
        self.d.power(True)
        self.clock.sleep(2)
        self.near(self.d.mm, before, .3, 'without a command something moved, opening')
        self.p.start()
        self.p.activate()

    def parking(self):
        """Open fully, park, and switch the 24 V off for a while. OLGA Link must stay open, the others close and the program says so."""
        d, p, link = self.d, self.p, self.drive.parks
        self.empty(110)
        self.check(p.park() == link, 'the answer to "does it stay open without power" is wrong')
        self.clock.sleep(1)
        at, s = self.full if link else min(110, self.drive.wait), self.pc.details()
        self.near(d.mm, at, .7, 'where it waits')
        self.check(bool(s['PARKED']) == link, f'register 2007 says parked = {s["PARKED"]}')
        self.check(not link or abs(s['MOTOR_CURRENT']) < .02, f'a parked hand needs {s["MOTOR_CURRENT"]} A')
        fastest = self.cut(30 if link else 4)
        self.near(d.mm, self.full if link else self.closed, .7 if link else SOFT, 'opening without the 24 V')
        self.check(fastest < (1 if link else CUT[self.kind]), f'a finger moved with {fastest:.0f} mm/s')
        self.back()
        self.near(p.mm(), max(d.mm, 0), .5, 'opening shown')
        self.near(d.mm, self.full if link else self.closed, .7 if link else SOFT, 'opening after the activation')
        self.clock.sleep(.5)
        self.check(bool(self.pc.details()['PARKED']) == link, 'after power on the parked hand is not recognised')
        self.grip(60, 40)                                                       # and it works on
        self.near(d.newton, self.can(40), 5, 'force after parking')
        self.refused('part is held|put it down', p.park)
        self.check(p.holding(), 'park() dropped the part')

    def power_cut_at_100(self):
        """An open hand that is not parked closes. The brake on the board must slow it down."""
        d, p = self.d, self.p
        self.empty(100)
        fastest = self.cut()
        self.note(f'power cut at 100 mm: {fastest:.0f} mm/s')
        self.near(d.mm, self.closed, SOFT, 'opening without the 24 V')
        self.check(10 < fastest < CUT[self.kind], f'a finger moved with {fastest:.0f} mm/s')
        self.back()
        self.near(p.mm(), max(d.mm, 0), .5, 'opening shown')

    def wide_part(self):
        """100 N on a part that is 2 mm smaller than the open hand. The motor of OLGA Link can add little there, more once the fingers have bent. If it is not enough, it
        must say so."""
        d, p, wide = self.d, self.p, self.full - 2
        p.open(self.full)
        d.part = wide
        p.close(0, 100, 60)
        self.clock.sleep(1)
        s, r = self.pc.details(), self.pc.reserve()
        self.check(p.holding(), 'does not hold the wide part')
        self.check(bool(s['LIMITED']) or d.newton > 90, f'does not say limited, but grips with {d.newton:.0f} N')
        self.near(s['FORCE'], d.newton, 10, 'force shown')
        self.note(f'100 N at {wide:g} mm: {d.newton:.0f} N real, {s["FORCE"]:.0f} N shown, {r.possible_force:.0f} N called possible, limited = {s["LIMITED"]}')
        self.check(d.newton > .85 * self.drive.spring(wide), f'only {d.newton:.0f} N')
        self.check(d.newton > 90 or self.kind != 'rail', f'only {d.newton:.0f} N')
        easy = 40 if self.kind != 'iris' else 30
        p.close(0, easy, 60)
        self.check(p.holding() and not self.pc.details()['LIMITED'], f'{easy} N are possible, but it says limited')
        p.open(self.full)

    def long_grip(self):
        """100 N for ten minutes: first the warning, then slowly less force, and the part stays."""
        d, p = self.d, self.p
        self.grip(60, 100)
        first, forces, warned = d.newton, [d.newton], None
        for second in range(HOLD):
            self.clock.sleep(1)
            if second % 5 == 0:
                self.check(p.holding(), f'lost the part after {second} s')
                if warned is None and self.pc.details()['HEAT_WARNING']:
                    warned = second, d.newton
            forces.append(d.newton)
        ever = self.drive.force_when_warm(60)
        self.note(f'100 N on 60 mm: {first:.0f} N, warning after {warned and warned[0]} s, {forces[-1]:.0f} N after {HOLD} s, heat {self.pc.reserve().heat} %')
        if self.drive.possible_force(60) <= ever:                               # OLGA Iris: the plastic allows less than the heat of the motor
            self.check(warned is None and min(forces) > first - 1, f'a warning after {warned}, or the force fell to {min(forces):.0f} N')
            p.open(100)
            d.part = None
            return
        self.check(warned is not None, 'no heat warning')
        self.check(warned is None or warned[1] > first - 3, 'the force fell before the warning came')
        self.check(min(forces) > ever - 6, f'only {min(forces):.0f} N left, {ever:.0f} N may stay for ever')
        self.check(forces[-1] < first - 5, 'the force did not fall, the motor would get too hot')
        self.check(max(a - b for a, b in zip(forces, forces[1:])) < 12, 'the force fell too fast')
        self.check(any('warm' in t for t in self.pc.warnings()), 'the warnings do not name the heat')
        p.close(0, 60, 60)                                                      # that much can stay for ever
        self.near(d.newton, 60, 6, '60 N with a warm motor')
        p.open(100)
        d.part = None

    def brake_fault(self):
        """The transistor of the brake breaks while the robot carries a part. The 24 V have to go off at once."""
        d, p = self.d, self.p
        self.grip(60, 50)
        d.set(d.BRAKE, 1)
        self.clock.sleep(.2)
        self.check(self.pc.details()['SWITCH_OFF_24V'], 'the firmware does not ask to switch the 24 V off')
        self.refused('24 V|tool power', p.holding)
        self.check(d.on != p.switches, 'the program did not switch the 24 V off' if p.switches else 'who switched the 24 V?')
        if d.on:
            self.refused('24 V', p.activate)                                    # still broken
        d.power(False)                                                          # else a person does it
        self.clock.sleep(5)
        self.check(d.newton > self.springs(), 'dropped the part')
        d.set(d.BRAKE, 0)                                                       # a new board
        self.back()
        self.check(p.holding() and not self.pc.details()['SWITCH_OFF_24V'], 'does not work with the new board')
        p.open(100)
        d.part = None

    def can_plug(self):
        d, p = self.d, self.p
        self.empty()
        self.during(self.closing, lambda: d.cable(False))
        self.refused('motor|12', p.close, 0, 30, 30)
        self.refused('motor|plug', p.activate)
        d.cable(True)
        self.clock.sleep(1)
        p.activate()
        self.grip(70, 50)
        d.cable(False)
        self.clock.sleep(1)
        with suppress(Problem):
            self.check(not p.holding(), 'says it holds the part, but nothing is measured any more')
        self.clock.sleep(3)
        self.check(d.newton > self.springs(70), 'dropped the part')
        d.cable(True)
        self.clock.sleep(1)
        p.activate()
        self.check(p.holding() and d.newton > self.springs(70), 'lost the part in the activation')
        p.open(self.full)

    def heat_and_dips(self):
        d, p = self.d, self.p
        self.empty(100)
        d.set(d.CELSIUS, 90)
        self.clock.sleep(.2)
        self.refused('hot', p.close, 0, 30, 60)
        self.near(d.mm, 100, .5, 'hot fingers')
        p.open(self.full)
        d.set(d.CELSIUS, 35)
        self.clock.sleep(.2)
        self.grip(60, 40)
        d.set(d.VOLTS, 15)
        self.clock.sleep(.1)
        d.set(d.VOLTS, 24)
        self.refused('24 V|10', p.close, 0, 40, 60)
        self.check(d.newton > self.springs(), 'the springs do not hold')
        p.activate()
        self.check(p.holding(), 'does not know about the held part')
        p.open(self.full)

    def two_masters(self):
        """The laptop reads over USB while the robot works. Somebody also types."""
        d, p = self.d, self.p
        self.empty(120)
        usb = d.port(USB)
        self.during(self.closing, lambda: (usb.write(b'status\r\n'), self.pc.details()))
        d.part = 40
        p.close(0, 35, 60)
        s = self.pc.details()
        self.near(s['FORCE'], d.newton, 5, 'force shown')
        self.near(s['OPENING'], d.mm, .3, 'opening shown')
        self.check(p.holding() and s['HOLDING'], 'the two do not agree')
        p.open(self.full)

    def bad_cable(self):
        """One byte in 1500 arrives damaged, in both directions."""
        d, p = self.d, self.p
        self.empty()
        d.noise, before = 1 / 1500, d.damaged
        for i in range(8):
            self.grip(20 + 12 * i, 30 + 5 * i)
            self.near(d.newton, self.can(30 + 5 * i, 20 + 12 * i), 5, 'real force')
            self.check(p.holding(), 'does not know about the part')
        self.empty()
        d.noise = 0
        self.check(d.damaged > before + 2, 'nothing was damaged, this step proves nothing')

    def wrong_type(self):
        """Homed as the other type, also with a forgotten part that makes the travel fit. Then the right type, with the part and without."""
        d, p = self.d, self.p
        for part in (39, 60, None):
            p.open(100)
            d.part = part
            self.pc.off()
            self.clock.sleep(8)
            self.refused('type', self.pc.home, self.other, True)
            if part:
                self.refused('between|in its way', self.pc.home, self.kind, True)      # a wide part holds the fingers where the homing may not pull hard enough
            d.part = None
            self.check(self.pc.type == GripperType.NOT_SET, 'a homing that failed was stored')
            self.pc.off()
            self.clock.sleep(8)
            self.pc.home(self.kind, confirmed=True)
            self.clock.sleep(.5)                                                # ROS asks 20 times per second, until then it does not know
        self.pc.off()
        self.clock.sleep(1)
        usb = d.port(USB)                                                       # this time with text commands
        usb.write(b'home ' + self.kind.encode() + b'\r\n')
        self.clock.sleep(22)
        said = usb._take(9999).decode()
        self.check('ready, ' in said and 'reached the target' in said, f'the text commands say {said!r}')
        self.near(d.mm, self.home_end, 1.5, 'opening after homing by hand')
        self.near(p.mm(), d.mm, .5, 'opening shown')
        self.grip(60, 30)
        self.check(p.holding(), 'does not work after the right homing')
        self.empty(100)
        self.check(p.park() == self.drive.parks, 'the end of the day')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('only', nargs='*', help=', '.join([*KINDS, *PROGRAMS]))
    only = ap.parse_args().only
    if bad := set(only) - {*KINDS, *PROGRAMS}:
        ap.error(f'unknown: {", ".join(bad)}')
    kinds = [k for k in KINDS if k in only] or list(KINDS)
    names = [n for n in PROGRAMS if n in only] or list(PROGRAMS)
    lib, wrong = library(), 0
    for kind in kinds:
        for name in names:
            day = Day(lib, name, kind).play()
            print(f'{kind}  {name:11s} {day.checks:4d} checks, {len(day.wrong)} wrong. {day.clock.now - 100:5.0f} s simulated', flush=True)
            for text in day.notes:
                print('       ', text)
            for text in day.wrong:
                print('  WRONG:', text)
            wrong += len(day.wrong)
    print('Everything agrees.' if not wrong else f'{wrong} differences')
    return wrong > 0


if __name__ == '__main__':
    sys.exit(main())
