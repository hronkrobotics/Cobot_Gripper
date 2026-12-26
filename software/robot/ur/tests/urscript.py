"""Runs the small part of URScript that cobot_gripper.script uses, by turning it into Python.

This checks the logic. It is not the robot controller: PolyScope or URSim must still accept the file.
"""
import math
import re
import time


PYTHON_ONLY = re.compile(r'\b(for|in|import|lambda|is|pass|None|yield)\b|//|\*\*|&|\||<<|>>|[+\-*/]=')


class Halt(Exception):
    """The program stopped with a message on the screen."""


def to_python(text):
    out = []
    for line in text.splitlines():
        code = line.split('#')[0].rstrip()
        if not code or code.strip() == 'end':
            continue
        assert not PYTHON_ONLY.search(re.sub(r'"[^"]*"', '""', code)), line
        code = re.sub(r'\blocal (\w+) =', r'\1 =', code)
        code = re.sub(r'^global (\w+) =', r'\1 =', code)
        code = re.sub(r'\bxor\b', '^', code)
        code = re.sub(r'\bhalt\b', 'halt()', code)
        code = re.sub(r'^(\s*)def (\w+)', r'\1@by_value\n\1def \2', code)
        out.append(code)
    return '\n'.join(out)


def by_value(f):
    """Lists are always passed as copies."""
    def call(*args, **named):
        return f(*[list(a) if isinstance(a, list) else a for a in args], **named)
    return call


class Robot:
    """The controller functions the script calls. connect(host, port) returns an object with write and read."""

    def __init__(self, connect):
        self.connect, self.link, self.message, self.setup, self.syncs, self.logged = connect, None, None, [], 0, []

    def functions(self):
        names = ('set_tool_voltage set_tool_communication socket_open socket_close socket_send_byte '
                 'socket_read_byte_list integer_to_binary_list binary_list_to_integer sync popup textmsg halt')
        return {n: getattr(self, n) for n in names.split()} | {
            'by_value': by_value, 'floor': math.floor, 'to_str': str, 'sleep': time.sleep}

    def set_tool_voltage(self, volts):
        assert volts in (0, 12, 24)
        self.setup.append(volts)

    def set_tool_communication(self, on, baud, parity, stop, rx, tx):
        assert baud in (9600, 19200, 38400, 57600, 115200, 1000000, 2000000, 5000000)
        assert parity in (0, 1, 2) and stop in (1, 2) and 1 <= rx <= 40 and 0 <= tx <= 40
        self.setup.append((on, baud, parity, stop))

    def socket_open(self, host, port, name):
        self.link = self.connect(host, port)
        return self.link is not None

    def socket_close(self, name):
        self.link = None

    def socket_send_byte(self, value, name):
        assert isinstance(value, int) and 0 <= value <= 255 and self.link
        self.link.write(bytes([value]))
        return True

    def socket_read_byte_list(self, n, name, timeout):
        assert n <= 30
        data = self.link.read(n)
        if len(data) < n:
            time.sleep(timeout)
            return [0] + [-1] * n
        return [n, *data]

    @staticmethod
    def integer_to_binary_list(x):
        return [bool(x >> i & 1) for i in range(32)]

    @staticmethod
    def binary_list_to_integer(bits):
        return sum(1 << i for i, b in enumerate(bits) if b)

    def sync(self):
        self.syncs += 1
        time.sleep(0.002)

    def popup(self, text, title, warning, error, blocking):
        self.message = text

    def textmsg(self, text):
        self.logged.append(text)

    def halt(self):
        raise Halt(self.message)


def load(path, robot):
    """Returns the functions of a script file, ready to call."""
    names = robot.functions()
    exec(compile(to_python(path.read_text(encoding='utf-8')), str(path), 'exec'), names)
    return names
