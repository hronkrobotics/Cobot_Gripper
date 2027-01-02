"""The real firmware on this computer, with a simulated motor and simulated fingers, behind a simulated RS485 or USB cable.

Compiles device.cpp and the libraries of firmware_ak. Time is simulated too: every time.sleep() of the program under test
moves the gripper on, so a day passes in a minute and gives the same result every time.
"""
import ctypes
import importlib.util
import os
import random
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from contextlib import suppress
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOFTWARE = HERE.parent
for folder in ('host', 'robot/dobot_cr3', 'robot/dobot_cr3/tests', 'robot/ur', 'robot/ur/tests',
               'ros2/cobot_gripper_driver', 'ros2/cobot_gripper_driver/test'):
    sys.path.append(str(SOFTWARE / folder))

from cobot_gripper.geometry import KINDS  # noqa: E402

RS485, USB = 0, 1
real_sleep = time.sleep


def library():
    """The compiler settings are those of the firmware tests."""
    spec = importlib.util.spec_from_file_location('firmware_tests', SOFTWARE / 'firmware_ak/tools/run_tests.py')
    tests = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tests)
    folder = Path(tempfile.gettempdir()) / 'gripper_day'
    folder.mkdir(exist_ok=True)
    out = folder / f'device_{os.getpid()}.{"dll" if os.name == "nt" else "so"}'
    core = [str(f) for lib in tests.LIBS for f in sorted(lib.glob('*.cpp'))]
    r = subprocess.run([*tests.compiler(), *tests.FLAGS, '-shared', '-static' if os.name == 'nt' else '-fPIC', str(HERE / 'device.cpp'), *core,
                        '-o', str(out)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    for old in set(folder.iterdir()) - {out}:                # left over from earlier runs. Not the one that another run has just built
        with suppress(OSError):
            if time.time() - old.stat().st_mtime > 7200:
                old.unlink()
    lib = ctypes.CDLL(str(out))
    number, whole, pointer, text = ctypes.c_double, ctypes.c_int, ctypes.c_void_p, ctypes.c_char_p
    for name, result, *arguments in (
            ('new', pointer, whole, number, number), ('free', None, pointer), ('run', None, pointer, whole),
            ('send', None, pointer, whole, text, whole), ('receive', whole, pointer, whole, text, whole),
            ('power', None, pointer, whole), ('set', None, pointer, whole, number), ('get', number, pointer, whole)):
        function = getattr(lib, 'device_' + name)
        function.restype, function.argtypes = result, arguments
    return lib


class Clock:
    """Takes the place of time.sleep and time.perf_counter.

    Normally sleep() just moves the time on. With live=True, for programs with several threads, the time runs by itself,
    at most this many times faster than real time. If the computer is busy it waits, so nothing is late."""

    def __init__(self, live=0):
        self.now, self.live, self.hook = 100.0, live, None
        self.moved = threading.Condition()
        time.perf_counter, time.sleep = lambda: self.now, self.sleep
        if live:
            threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            while self.live:
                real_sleep(.001)
                with self.moved:
                    self.now += .001 * self.live
                    self.moved.notify_all()
        except BaseException:                                # nothing moves the time any more, and every program would wait for ever
            traceback.print_exc()
            print('THE CLOCK OF THE SIMULATION STOPPED with the error above. The day cannot go on.', file=sys.stderr, flush=True)
            os._exit(1)

    def sleep(self, seconds):
        if self.live:
            with self.moved:
                end = self.now + max(seconds, 0)
                self.moved.wait_for(lambda: self.now >= end)
            return
        self.now += max(seconds, 0)
        hook = self.hook
        if hook and hook[0]():                               # something happens while the program waits
            self.hook = None
            hook[1]()

    def when(self, condition, action):
        """Run action() once, in the first sleep() in which condition() is true."""
        self.hook = condition, action


class Device:
    """A gripper on the bench. part = width of a part between the pads in mm, None = nothing."""
    PART, CABLE, VOLTS, CELSIUS, FAULT, MOTOR_BOOT, PEAK, HAND, BRAKE = range(9)

    def __init__(self, lib, clock, kind, part=None, opening=0.0):
        self.lib, self.clock, self.kind = lib, clock, kind
        self.on, self._part = True, part
        self.noise, self.damaged, self.dice = 0.0, 0, random.Random(3)          # part of the bytes that arrive damaged
        self.lock = threading.RLock()
        self.t = clock.now
        self.d = lib.device_new(KINDS.index(kind), -1.0 if part is None else part, part if part and part > opening else opening)

    def _catch_up(self):
        ms = round((self.clock.now - self.t) * 1000)
        if ms > 0:
            self.lib.device_run(self.d, ms)
            self.t += ms / 1000

    def _get(self, what):
        with self.lock:
            self._catch_up()
            return self.lib.device_get(self.d, what)

    def set(self, what, x):
        with self.lock:
            self._catch_up()
            self.lib.device_set(self.d, what, x)

    # ---- the truth. No program can see this
    mm = property(lambda self: self._get(0))
    newton = property(lambda self: self._get(1), doc='real force of each pad')
    peak = property(lambda self: self._get(2))
    speed = property(lambda self: self._get(3), doc='mm/s of each finger')
    commands = property(lambda self: self._get(4), doc='CAN frames to the motor since the last power on')
    problems = property(lambda self: self._get(5), doc='checks inside the firmware that failed')

    @property
    def part(self):
        return self._part

    @part.setter
    def part(self, mm):
        self._part = mm
        self.set(self.PART, -1.0 if mm is None else mm)

    def cable(self, plugged):
        self.set(self.CABLE, plugged)

    def power(self, on):
        """The 24 V. Switching on what is on already does nothing."""
        with self.lock:
            self._catch_up()
            if on != self.on:
                self.on = on
                self.lib.device_power(self.d, on)

    def damage(self, data):
        if not self.noise:
            return bytes(data)
        out = bytes(b ^ 1 << self.dice.randrange(8) if self.dice.random() < self.noise else b for b in data)
        self.damaged += out != bytes(data)
        return out

    def port(self, cable, timeout=.3):
        return Port(self, cable, timeout)


class Port:
    """Looks like a serial port of pyserial."""

    def __init__(self, device, cable, timeout):
        self.device, self.cable, self.timeout = device, cable, timeout

    def write(self, data):
        d = self.device
        with d.lock:
            d._catch_up()
            d.lib.device_send(d.d, self.cable, d.damage(data), len(data))
        return len(data)

    def _take(self, n):
        d, buffer = self.device, ctypes.create_string_buffer(n)
        with d.lock:
            d._catch_up()
            got = d.lib.device_receive(d.d, self.cable, buffer, n)
            return d.damage(buffer.raw[:got])

    def read(self, n):
        clock, data = self.device.clock, b''
        end = clock.now + self.timeout
        while True:
            data += self._take(n - len(data))
            if len(data) == n or clock.now >= end:
                return data
            clock.sleep(.001)

    def reset_input_buffer(self):
        self._take(65536)

    def close(self):
        pass
