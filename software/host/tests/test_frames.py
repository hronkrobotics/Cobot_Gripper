"""Byte-exact frames of common two-finger grippers with Modbus RTU (published for them, CRCs checked again), and the rules of the registers."""
import pytest

from cobot_gripper import Status, modbus
from cobot_gripper import gripper_registers as reg
from cobot_gripper.sim import SimGripper, split_frames


def b(text):
    return bytes.fromhex(text)


def error(reply):
    """Number of an error reply, None for a good one."""
    assert modbus.crc16(reply) == 0
    return reply[2] if reply[1] & 0x80 else None


def test_crc():
    assert modbus.crc16(b'123456789') == 0x4B37


@pytest.mark.parametrize('made, expected', [
    (modbus.write_frame(9, 0x03E8, [0, 0, 0]), '09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30'),
    (modbus.write_frame(9, 0x03E8, [0x0100, 0, 0]), '09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1'),
    (modbus.write_frame(9, 0x03E8, [0x0900, 0x00FF, 0xFFFF]), '09 10 03 E8 00 03 06 09 00 00 FF FF FF 42 29'),
    (modbus.write_frame(9, 0x03E8, [0x0900, 0x0000, 0xFFFF]), '09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19'),
    (modbus.write_frame(9, 0x03E9, [0x60E6, 0x3CC8]), '09 10 03 E9 00 02 04 60 E6 3C C8 EC 7C'),
    (modbus.read_frame(9, 0x07D0, 1, 4), '09 04 07 D0 00 01 30 0F'),
    (modbus.read_frame(9, 0x07D0, 3), '09 03 07 D0 00 03 04 0E'),
    (modbus.read_write_frame(9, 0x07D0, 2, 0x03E9, [0x00E6, 0x3CC8]), '09 17 07 D0 00 02 03 E9 00 02 04 00 E6 3C C8 2D 0C'),
    (modbus.read_write_frame(9, 0x07D0, 3, 0x03E8, [0x0900, 0x00FF, 0xFFFF]), '09 17 07 D0 00 03 03 E8 00 03 06 09 00 00 FF FF FF E6 3E'),
])
def test_requests(made, expected):
    assert made == b(expected)


@pytest.mark.parametrize('reply, values', [
    ('09 04 06 39 00 00 FF 0E 0A B6 6D', dict(moving=True, holding=False, current=.1)),
    ('09 04 06 B9 00 00 FF BD 00 5C 9A', dict(holding=True, contact=2, moving=False)),
    ('09 04 06 F9 00 00 00 0D 00 17 AA', dict(holding=False, contact=3, arrived=True)),
])
def test_replies_of_the_manual(reply, values):
    data = b(reply)
    assert modbus.crc16(data) == 0
    s = Status.decode([int.from_bytes(data[i:i + 2], 'big') for i in (3, 5, 7)] + [0])
    assert {k: getattr(s, k) for k in values} == values


@pytest.mark.parametrize('kind', ['rail', 'link', 'iris'])
def test_a_program_for_a_2f_gripper_works(clock, kind):
    """Clear, activate, close, open, with the bytes of the manual."""
    def later(request):
        for _ in range(60):
            clock[0] += .1
            reply = sim.handle(b(request))
        return reply
    sim = SimGripper(kind)
    ok = b('09 10 03 E8 00 03 01 30')
    assert sim.handle(b('09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30')) == ok
    assert sim.handle(b('09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1')) == ok
    assert sim.handle(b('09 04 07 D0 00 01 30 0F')) == b('09 04 02 11 00 54 A1')       # activating
    assert later('09 04 07 D0 00 01 30 0F') == b('09 04 02 31 00 4D 61')                # ready
    assert sim.handle(b('09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19')) == ok          # open
    reply = later('09 03 07 D0 00 03 04 0E')
    assert reply[:8] == b('09 03 06 F9 00 00 00 03')
    sim.part = 60
    assert sim.handle(b('09 17 07 D0 00 03 03 E8 00 03 06 09 00 00 FF FF FF E6 3E'))[:7] == b('09 17 06 39 00 00 FF')     # moving in the same message
    reply = later('09 03 07 D0 00 03 04 0E')
    assert reply[3] == 0xB9 and reg.mm_from_count(reply[7]) == pytest.approx(60 - 2 * min(100, sim.drive.possible_force(50)) / sim.drive.stiff, abs=.5)     # the force bends the fingers


# ---- rules of software/registers/README.md
@pytest.fixture
def ask(clock):
    sim = SimGripper()

    def send(*request):
        return sim.handle(modbus.frame(9, request[0], modbus.words(request[1:3]) + bytes([2 * len(request[3:])] * bool(request[3:]))
                                       + modbus.words(request[3:])))
    send.sim = sim
    return send


def test_error_replies(ask, clock):
    def write(first, *values):
        return error(ask(16, first, len(values), *values))
    assert error(ask(3, 1500, 1)) == error(ask(3, 2000, 17)) == error(ask(3, 1007, 2)) == 2         # no such register
    assert write(2000, 1) == write(2100, 1) == 2 and error(ask(6, 2003, 5)) == 2                                       # only for reading
    assert write(1100, 500, 60, 300) == write(1100, 500, 9, 300, 0) == write(1200, 4663, 4) == write(1200, 1, 1) == 3
    assert write(1100, *reg.move(50)) == 6                                                           # not activated
    assert write(1000, 0, 0, 0) is None and write(1000, 256, 0, 0) is None
    assert write(4000, 5) == 6 and write(1200, 4663, 1) == 6                                         # only while it is off
    clock[0] += 1
    assert write(1100, *reg.move(50)) is None
    assert error(ask(6, 1001, 230)) is None                                                          # one register, function 06


def test_silent_for_others(ask):
    good = modbus.read_frame(9, 2000, 1)
    assert ask.sim.handle(good)
    for bad in (good[:-1] + b'\0', modbus.read_frame(8, 2000, 1), modbus.read_frame(0, 2000, 1), modbus.frame(9, 1, modbus.words([0, 1]))):
        assert ask.sim.handle(bad) == b''


def test_nothing_of_a_refused_function_23_happens(clock):
    sim = SimGripper()
    assert error(sim.handle(modbus.read_write_frame(9, 1500, 1, 1000, [0x0100]))) == 2
    assert sim.command == [0, 0, 0]


def test_every_status_word_fits_its_place(clock):
    for kind in ('rail', 'link', 'iris'):
        sim = SimGripper(kind, homed=False)
        send = [modbus.write_frame(9, reg.HOME, reg.home(sim.kind))] + [modbus.read_frame(9, reg.STATUS, 16)] * 900
        for request in send:
            clock[0] += .02
            reply = sim.handle(request)
        d = reg.decode(reg.STATUS, [int.from_bytes(reply[i:i + 2], 'big') for i in range(3, 35, 2)])
        assert d['gSTA'] == 3 and d['OPENING'] == pytest.approx({'rail': sim.drive.free_opening(), 'link': 140, 'iris': 12}[kind], abs=.1) and d['SUPPLY'] == 24 and d['GRIPPER_TYPE'] == sim.kind
        assert d['TIP_SHIFT'] == pytest.approx(reg.tip_shift(sim.kind, d['OPENING']), abs=.05)


def test_split_frames():
    one, two = modbus.read_frame(9, 0x07D0, 3), modbus.write_frame(9, 0x03E8, [1, 2, 3])
    assert split_frames(one + two + one[:3]) == ([one, two], one[:3])
    assert split_frames(modbus.CLEAR + b'noise' + one) == ([one], b'')


# ---- a board that says nothing any more
def test_patience_then_a_loud_message(clock):
    sim = SimGripper()
    bus = modbus.RtuBus(sim, patience=modbus.PATIENCE, how_off='Pull the plug')
    assert bus.read(reg.STATUS, 1)
    sim.hung, start = True, clock[0]
    with pytest.raises(modbus.BoardSilent, match='SWITCH THE 24 V OF THE GRIPPER OFF NOW.*Hands away.*only the springs hold it. Pull the plug. Leave the 24 V off'):
        bus.read(reg.STATUS, 1)
    assert 4 <= clock[0] - start < 5
    sim.power(True)                                  # the program stays stopped, somebody has to look first
    with pytest.raises(modbus.BoardSilent):
        bus.read(reg.STATUS, 1)


def test_without_patience_only_an_error(clock):
    sim = SimGripper()
    bus = modbus.RtuBus(sim)
    sim.hung = True
    with pytest.raises(modbus.ModbusError, match='no reply') as e:
        bus.read(reg.STATUS, 1)
    assert not isinstance(e.value, modbus.BoardSilent)
    sim.power(True)
    assert bus.read(reg.STATUS, 1)


def test_a_restart_is_no_silent_board(clock):
    sim = SimGripper()
    bus = modbus.RtuBus(sim, patience=modbus.PATIENCE)
    sim.hung, handle, back = True, sim.handle, clock[0] + 3.5

    def restarts(request):
        sim.hung = sim.hung and clock[0] < back
        return handle(request)
    sim.handle = restarts
    assert bus.read(reg.STATUS, 1)


def test_the_port_goes_away(clock):
    """A pulled cable or a closed connection. With patience it is opened again, and after 4 s a person has to act."""
    class Fragile(SimGripper):
        away = 0

        def write(self, data):
            if self.away:
                raise OSError('port gone')
            super().write(data)

        def open(self):
            self.away = max(0, self.away - 1)

        def close(self):
            pass
    port = Fragile()
    bus = modbus.RtuBus(port, patience=modbus.PATIENCE)
    port.away = 2
    assert bus.read(reg.STATUS, 1)
    port.away, start = 10 ** 6, clock[0]
    with pytest.raises(modbus.BoardSilent):
        bus.read(reg.STATUS, 1)
    assert 4 <= clock[0] - start < 5
    port.away = 1
    with pytest.raises(OSError, match='port gone'):
        modbus.RtuBus(port).read(reg.STATUS, 1)


# ---- the USB port that is built into the ESP32-C3 restarts the chip when RTS is on and DTR is off
class Port:
    def __init__(self, log):
        self.log, self.is_open = log, False
        self.lines = {'dtr': True, 'rts': True}

    def __setattr__(self, name, value):
        if name in ('dtr', 'rts'):
            self.lines[name] = value
            self.log.append((self.is_open, self.lines['dtr'], self.lines['rts']))
        else:
            super().__setattr__(name, value)

    def open(self):
        self.is_open = True
        self.log.append((True, self.lines['dtr'], self.lines['rts']))

    def close(self):
        self.is_open = False


@pytest.mark.parametrize('system, ids, lines', [
    ('nt', (0x303A, 0x1001), (True, False, False)),          # Windows and ESP32-C3: both stay off
    ('nt', (0x2886, 0x0056), (True, True, True)),            # ESP32-S3 in software: only answers with DTR on
    ('nt', (0x0403, 0x6001), (True, True, True)),            # some RS485 adapter
    ('posix', (0x303A, 0x1001), (True, True, True)),         # Linux and macOS switch both on at once, switching them off would do the harm
])
def test_opening_and_closing_never_restarts_the_board(monkeypatch, system, ids, lines):
    serial = pytest.importorskip('serial')
    from types import SimpleNamespace

    from serial.tools import list_ports
    log = []
    monkeypatch.setattr(serial, 'serial_for_url', lambda *a, do_not_open=False, **k: Port(log))
    monkeypatch.setattr(list_ports, 'comports', lambda: [SimpleNamespace(device='COM7', vid=ids[0], pid=ids[1])])
    monkeypatch.setattr(modbus, 'os', SimpleNamespace(name=system))
    bus = modbus.RtuBus('com7')
    assert log[-1] == lines
    bus.close()
    assert not [state for state in log if state == (True, False, True)]      # port open, DTR off, RTS on
