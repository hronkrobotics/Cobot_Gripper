"""Fake Dobot V3 controller: the few text commands of port 29999 that the gripper needs, with a simulated gripper
on its wrist connector. Limits and error codes follow the maker's TCP/IP guide.

    python fake_dobot.py link --part 60        then, in a second window:  python dobot_gripper.py 127.0.0.1
"""
import argparse
import re
import socketserver
import sys
import threading
from pathlib import Path

try:
    import cobot_gripper  # noqa: F401
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'host'))
from cobot_gripper import ModbusError, RtuBus
from cobot_gripper.geometry import KINDS
from cobot_gripper.sim import SimGripper

SIZES = {'U16': 1}           # the real controller also knows U32, F32 and F64


class CommandError(Exception):
    """Holds the error code of the reply."""


class FakeDobot:
    def __init__(self, kind='rail', part=None):
        self.sim = SimGripper(kind, part=part)
        self.baud, self.gripper_baud = 9600, 115200
        self.masters = {}                              # index: bus
        self.log = []

    def handle(self, text):
        """One command in, one reply out."""
        self.log.append(text)
        m = re.fullmatch(r'\s*(\w+)\((.*)\)\s*', text, re.S)
        name = m[1].lower() if m else ''
        args = [a.strip() for a in re.findall(r'\{[^}]*\}|[^,]+', m[2])] if m else []
        command = getattr(self, 'do_' + name, None)
        try:
            if command is None:
                raise CommandError(-10000)
            values = command(*args) if self._count_ok(command, args) else None
            code = 0
        except CommandError as e:
            code, values = e.args[0], None
        return f'{code},{{{",".join(map(str, values or []))}}},{text.strip()};'

    @staticmethod
    def _count_ok(command, args):
        need = command.__code__.co_argcount - 1
        if not need - len(command.__defaults__ or ()) <= len(args) <= need:
            raise CommandError(-20000)
        return True

    @staticmethod
    def _int(text, position, low, high):
        if not re.fullmatch(r'-?\d+', text):
            raise CommandError(-30000 - position)
        if not low <= int(text) <= high:
            raise CommandError(-40000 - position)
        return int(text)

    # ---- commands ----
    def do_setterminal485(self, baud, data='8', parity='N', stop='1'):
        self.baud = self._int(baud, 1, 9600, 5000000)

    def do_getterminal485(self):
        return self.baud, 'N', 1

    def do_modbuscreate(self, ip, port, slave, rtu='0'):
        free = [i for i in range(5) if i not in self.masters]
        if not free or ip != '127.0.0.1' or rtu != '1':
            raise CommandError(-1)
        self._int(port, 2, 1, 65535)
        self.masters[free[0]] = self._int(slave, 3, 0, 247)
        return [free[0]]

    def do_modbusclose(self, index):
        if self.masters.pop(self._int(index, 1, 0, 4), None) is None:
            raise CommandError(-1)

    def do_getholdregs(self, index, addr, count, kind='U16'):
        return self._bus(index, lambda bus: bus.read(self._int(addr, 2, 0, 9998), self._int(count, 3, 1, 4)), kind)

    def do_getinregs(self, index, addr, count, kind='U16'):
        return self._bus(index, lambda bus: bus.read(self._int(addr, 2, 0, 9998), self._int(count, 3, 1, 4), 4), kind)

    def do_setholdregs(self, index, addr, count, table, kind='U16'):
        if not re.fullmatch(r'\{\s*\d+(\s*,\s*\d+)*\s*\}', table):
            raise CommandError(-30004)
        values = [int(v) for v in table.strip('{}').split(',')]
        if len(values) != self._int(count, 3, 1, 4) or max(values) > 0xFFFF:
            raise CommandError(-40004)
        self._bus(index, lambda bus: self._write(bus, self._int(addr, 2, 0, 9998), values), kind)

    def do_robotmode(self):
        return [5]                                     # enabled and idle

    # ---- wrist RS485 ----
    def _bus(self, index, action, kind='U16'):
        if kind.upper() != 'U16':
            raise CommandError(-40000)
        slave = self.masters.get(self._int(index, 1, 0, 4))
        if slave is None or self.baud != self.gripper_baud:
            raise CommandError(-1)
        try:
            return action(RtuBus(self.sim, slave=slave, retries=0))
        except ModbusError:
            raise CommandError(-1) from None

    @staticmethod
    def _write(bus, addr, values):
        """The controller sends one register with function code 06, several with 16."""
        if len(values) > 1:
            return bus.write(addr, values)
        return bus.write_one(addr, values[0])


class FakeServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, robot, host='127.0.0.1', port=29999):
        self.robot = robot
        super().__init__((host, port), _Handler)

    def start(self):
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return self


class _Handler(socketserver.BaseRequestHandler):
    def handle(self):
        text = ''
        while chunk := self.request.recv(1024):
            text += chunk.decode('ascii', 'replace')
            while ')' in text:                         # a command ends at the closing bracket
                command, text = text.split(')', 1)
                self.request.sendall(self.server.robot.handle(command.lstrip() + ')').encode())


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Fake Dobot V3 controller with a simulated gripper.')
    ap.add_argument('type', nargs='?', choices=KINDS, default='rail')
    ap.add_argument('--part', type=float, metavar='MM', help='width of a part between the pads')
    ap.add_argument('--port', type=int, default=29999)
    a = ap.parse_args()
    print(f'fake controller on 127.0.0.1:{a.port}, stop with Ctrl+C', flush=True)
    try:
        FakeServer(FakeDobot(a.type, a.part), port=a.port).serve_forever()
    except KeyboardInterrupt:
        pass
