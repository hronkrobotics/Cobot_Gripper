"""Gripper on a Dobot CR3 (controller firmware V3), driven from a PC through the robot controller.

    PC --TCP port 29999--> controller --RS485 in the wrist connector--> gripper

    python dobot_gripper.py 192.168.5.1       run the demo
    python dobot_gripper.py --fake            same demo against a fake controller, no robot needed (--fake link, --fake iris)

The demo moves only the gripper, never the arm. Home the gripper on a PC before, once after the assembly (software/host).
Call park() before you switch the robot off or press the stop button on purpose. BrakeBroken and BoardSilent mean: switch the tool power off at once.
The V3 text commands cannot do that, see the README.
"""
import argparse
import re
import socket
import sys
import threading
import time
from pathlib import Path

try:
    import cobot_gripper  # noqa: F401
except ImportError:                       # not installed: use the copy in this repository
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'host'))
from cobot_gripper import PATIENCE, BoardSilent, BrakeBroken, Gripper, GripperError
from cobot_gripper.geometry import KINDS, tip_move
from cobot_gripper.gripper_registers import BAUD, SLAVE_ID, STATUS
from cobot_gripper.modbus import PAUSE

ERRORS = {-1: 'failed', -10000: 'command does not exist', -20000: 'wrong number of parameters',
          -3: 'wrong type of parameter', -4: 'parameter out of range'}
HOW_OFF = ('In DobotStudio Pro leave the TCP/IP mode and run a script with the one line SetToolPower(1), that is OFF with V3 firmware. Not at hand: '
           'switch the robot controller off')


class DobotError(OSError):
    """The controller answered with an error code, or not at all (code None)."""

    def __init__(self, text, code=None):
        super().__init__(text)
        self.code = code


class Dashboard:
    """Text commands on port 29999. ask('RobotMode()') returns the values between { and }."""

    def __init__(self, ip, port=29999, timeout=3):
        self.address, self.timeout, self.sock = (ip, port), timeout, None
        self.lock = threading.Lock()                         # another thread may want to stop the gripper
        self.connect()

    def connect(self):
        try:
            self.sock = socket.create_connection(self.address, self.timeout)
        except OSError as e:
            raise DobotError(f'cannot connect to {self.address[0]}:{self.address[1]} ({e})') from None

    def ask(self, command):
        with self.lock:
            if self.sock is None:
                self.connect()
            reply = b''
            try:
                self.sock.sendall(command.encode())
                while b';' not in reply:
                    chunk = self.sock.recv(1024)
                    if not chunk:
                        raise ConnectionError
                    reply += chunk
            except BaseException as e:
                self.close()                                 # a late reply on this connection would be taken for the next one
                if isinstance(e, OSError):
                    raise DobotError(f'{command}: no full reply, got {reply!r}. Is the controller in TCP/IP mode?') from None
                raise
        m = re.match(r'\s*(-?\d+)\s*,\s*\{(.*?)\}', reply.decode('ascii', 'replace'))
        if not m:
            raise DobotError(f'{command}: strange reply {reply!r}')
        code = int(m[1])
        if code:
            text = ERRORS.get(code) or ERRORS.get(-(-code // 10000)) or 'error'
            raise DobotError(f'{command}: {text} ({code})', code)
        return [v.strip() for v in m[2].split(',') if v.strip()]

    def close(self):
        if self.sock:
            self.sock.close()
        self.sock = None


class DobotBus:
    """Register access for Gripper(DobotBus(ip)). The controller moves at most 4 registers per command."""

    def __init__(self, ip, port=29999, slave=SLAVE_ID, baud=BAUD):
        self.dash, self.silent = Dashboard(ip, port), False
        if baud:                                             # needs controller V3.5.7, frame is fixed at 8N1
            self.dash.ask(f'SetTerminal485({baud})')
        create = f'ModbusCreate(127.0.0.1,60000,{slave},1)'  # this address means the wrist connector
        try:
            self.index = self.dash.ask(create)[0]
        except DobotError:                                   # all 5 links taken, left over from a crash
            for i in range(5):
                try:
                    self.dash.ask(f'ModbusClose({i})')
                except DobotError:
                    pass
            self.index = self.dash.ask(create)[0]

    def read(self, addr, n):
        out = []
        for a in range(addr, addr + n, 4):
            values = self._retry(f'GetHoldRegs({self.index},{a},{min(4, addr + n - a)},U16)')
            out += [int(float(v)) for v in values]
        if len(out) != n:
            raise DobotError(f'{len(out)} values instead of {n}')
        return out

    def write(self, addr, values):
        for i in range(0, len(values), 4):
            part = values[i:i + 4]
            table = '{' + ','.join(map(str, part)) + '}'
            self._retry(f'SetHoldRegs({self.index},{addr + i},{len(part)},{table},U16)')

    def close(self):
        try:
            self.dash.ask(f'ModbusClose({self.index})')
        except OSError:
            pass
        self.dash.close()

    def _retry(self, command, times=3):
        if self.silent:
            raise BoardSilent(HOW_OFF)
        start = time.perf_counter()
        for i in range(times):
            try:
                return self.dash.ask(command)
            except DobotError as e:
                problem = e
        self._listen(start, problem)                         # the controller says -1 for a refusal and for no answer
        for i in range(times):                               # three again, one more lost answer is no refusal
            try:
                return self.dash.ask(command)
            except DobotError as e:
                problem = e
        raise DobotError(f'{problem}. The gripper answers, but it refused this', problem.code)

    def _listen(self, start, problem):
        """Until the gripper answers a simple question. If it does not in PATIENCE seconds, a person has to act."""
        while True:
            if problem.code is None:                         # the controller waits longer for the gripper than we do for it, or it is away itself
                self.dash.ask('RobotMode()')
            elif problem.code != -1:
                raise problem
            try:
                self.dash.ask(f'GetHoldRegs({self.index},{STATUS},1,U16)')
                return
            except DobotError as e:
                problem = e
            if time.perf_counter() - start >= PATIENCE:
                self.silent = True
                raise BoardSilent(HOW_OFF)
            time.sleep(PAUSE)


def demo(g):
    print('activate, open fingers close first:', g.activate())
    kind = g.type
    print('type:', kind.name.lower())
    print('open to 70 mm:', g.open(70))                   # 10 mm wider than the part
    s = g.close(width=60, force=20)
    print(f'holding a part, about {s.mm:.0f} mm wide' if s.holding else 'nothing between the pads')
    print(f'fingertips: from 70 to {s.mm:.0f} mm the arm must move {tip_move(kind, 70, s.mm):.1f} mm along its tool Z to keep them at one height')
    print('open again:', g.open(70))
    for text in g.warnings():
        print('WARNING:', text)
    print('park:', 'stays open without power' if g.park() else 'this gripper cannot park, without the 24 V its fingers close')


def main(argv=None):
    ap = argparse.ArgumentParser(description='Gripper demo through a Dobot CR3 controller (V3).')
    ap.add_argument('ip', nargs='?', default='192.168.5.1', help='controller address (192.168.5.1)')
    ap.add_argument('--port', type=int, default=29999)
    ap.add_argument('--fake', nargs='?', const='rail', choices=KINDS, help='start a fake controller with a simulated gripper')
    a = ap.parse_args(argv)
    if a.fake:
        from fake_dobot import FakeDobot, FakeServer
        a.ip, a.port = FakeServer(FakeDobot(a.fake, part=60), port=0).start().server_address
    try:
        with Gripper(DobotBus(a.ip, a.port)) as g:
            demo(g)
    except (BoardSilent, BrakeBroken) as e:
        print(f'\n*** {e}\n' + ('' if isinstance(e, BoardSilent) else f'*** {HOW_OFF}\n'), file=sys.stderr)
        return 2
    except (OSError, GripperError) as e:
        print('error:', e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
