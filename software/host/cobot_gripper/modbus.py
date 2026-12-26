"""Small Modbus RTU master: functions 03, 04, 06, 16 and 23. No other library needed but pyserial."""
import os
import struct
import threading
import time
from contextlib import suppress

from .gripper_registers import BAUD, EXCEPTIONS, SLAVE_ID

# Somebody may have typed half a text command into the USB port. These backspaces delete it. They go out alone, before the
# first request and after a bad reply. On RS485 they are noise between two messages.
CLEAR = b'\b' * 64


# How long a robot program asks a silent board before it calls for a person. A normal answer takes some ms. A board that hangs restarts by
# itself after 2 s and gets 1.5 s to start.
PATIENCE = 4.0           # s
PAUSE = 0.2              # s between the later tries
SILENT_TEXT = ('THE GRIPPER BOARD GIVES NO REPLY. SWITCH THE 24 V OF THE GRIPPER OFF NOW: nobody commands the motor any more, and a broken brake on '
               'the board may be getting very hot. Hands away, an open hand closes then. Support the part, only the springs hold it')
SILENT_END = ('Leave the 24 V off until you know why: plug, A and B wires, id, baud rate, or a broken board. Then switch them on, start the program again '
              'and activate')
USB_JTAG = 0x303A, 0x1001            # USB port that is built into the ESP32-C3. The ESP32-S3 shows it only while it waits for new firmware


class ModbusError(OSError):
    """No reply, a damaged reply, or an error reply. code is the number of the error reply, else None."""

    def __init__(self, text, code=None):
        super().__init__(text)
        self.code = code


class BoardSilent(ModbusError):
    """No good reply for PATIENCE seconds. This program cannot switch the 24 V off, a person has to do it now. Every later call fails at once."""

    def __init__(self, how_off=''):
        super().__init__(f'{SILENT_TEXT}. {how_off + ". " if how_off else ""}{SILENT_END}')


def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = crc >> 1 ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def frame(slave, function, payload):
    body = bytes([slave, function]) + payload
    return body + struct.pack('<H', crc16(body))


def words(values):
    return struct.pack(f'>{len(values)}H', *values)


def read_frame(slave, addr, n, function=3):
    return frame(slave, function, struct.pack('>HH', addr, n))


def write_frame(slave, addr, values):
    return frame(slave, 16, struct.pack('>HHB', addr, len(values), 2 * len(values)) + words(values))


def write_one_frame(slave, addr, value):
    return frame(slave, 6, struct.pack('>HH', addr, value))


def read_write_frame(slave, addr, n, write_addr, values):
    head = struct.pack('>HHHHB', addr, n, write_addr, len(values), 2 * len(values))
    return frame(slave, 23, head + words(values))


def open_port(port, baud=BAUD, timeout=0.3):
    """port: 'COM5', '/dev/ttyUSB0', or 'socket://host:tcp_port' for raw RTU bytes over TCP."""
    import serial
    p = serial.serial_for_url(port, baudrate=baud, timeout=timeout, write_timeout=1, do_not_open=True)
    if os.name == 'nt' and restarts(port):
        p.dtr = p.rts = False
    p.open()
    return p


def restarts(port):
    """True for the built-in USB port of the ESP32-C3. RTS on with DTR off restarts the chip, and nothing in the chip can switch that off.
    On Windows both lines then stay off all the time. Linux and macOS switch both on when they open a port, that is harmless. There switching
    them off one after the other would do the harm, so they stay on until close()."""
    from serial.tools.list_ports import comports
    return any(p.device.upper() == port.upper() and (p.vid, p.pid) == USB_JTAG for p in comports())


class RtuBus:
    """Reads and writes registers of one slave. port is a name (see open_port) or an open port object.

    patience: for a robot program, PATIENCE is a good value. It then goes on asking a silent board for so many seconds and raises BoardSilent.
    how_off: one sentence that says how a person switches the 24 V off here, for that message."""

    def __init__(self, port, slave=SLAVE_ID, baud=BAUD, timeout=0.3, gap=0.004, retries=2, patience=0, how_off=''):
        self.port = open_port(port, baud, timeout) if isinstance(port, str) else port
        self.slave, self.gap, self.retries, self.timeout = slave, gap, retries, timeout
        self.patience, self.how_off, self.silent = patience, how_off, False
        self._quiet_until = 0.0
        self._clear = True
        self._lock = threading.Lock()                        # another thread may want to stop the gripper

    def read(self, addr, n, function=3):
        return self._words(self._ask(read_frame(self.slave, addr, n, function), 5 + 2 * n), n)

    def write(self, addr, values):
        request = write_frame(self.slave, addr, values)
        reply = self._ask(request, 8)
        if reply[2:6] != request[2:6]:
            raise ModbusError(f'wrong write reply {reply.hex(" ")}')

    def write_one(self, addr, value):
        """Function 06."""
        request = write_one_frame(self.slave, addr, value)
        if self._ask(request, 8) != request:
            raise ModbusError('wrong write reply')

    def read_write(self, addr, n, write_addr, values):
        """Function 23. The gripper writes first, then reads."""
        return self._words(self._ask(read_write_frame(self.slave, addr, n, write_addr, values), 5 + 2 * n), n)

    def close(self):
        try:                         # RTS first: an ESP32 USB port resets if DTR drops while RTS is on
            self.port.rts = False
            self.port.dtr = False
        except (AttributeError, OSError, ValueError):
            pass
        self.port.close()

    @staticmethod
    def _words(reply, n):
        if reply[2] != 2 * n:
            raise ModbusError(f'wrong length in {reply.hex(" ")}')
        return list(struct.unpack(f'>{n}H', reply[3:3 + 2 * n]))

    def _send(self, data):
        """Send after the pause that ends a message in Modbus RTU. The pause counts from the end of the last bytes."""
        pause = self._quiet_until - time.perf_counter()
        if pause > 0:
            time.sleep(pause)
        self.port.write(data)
        self._quiet_until = time.perf_counter() + len(data) * 10 / BAUD + self.gap

    def _ask(self, request, length):
        """Send, wait for a reply of a known length, ask again after a bad one."""
        with self._lock:
            return self._try(request, length)

    def _exchange(self, request, length):
        if self._clear:
            self._send(CLEAR)
            self._clear = False
        self.port.reset_input_buffer()
        self._send(request)
        reply = self.port.read(5)
        if len(reply) == 5 and not reply[1] & 0x80:
            reply += self.port.read(length - 5)
        self._quiet_until = time.perf_counter() + self.gap
        return reply

    def _try(self, request, length):
        if self.silent:
            raise BoardSilent(self.how_off)
        tries, start = 0, time.perf_counter()
        while tries <= self.retries or time.perf_counter() - start < self.patience:
            if tries > self.retries:
                time.sleep(PAUSE)
            tries += 1
            try:
                reply = self._exchange(request, length)
            except OSError:                                   # the port itself is gone: cable, network, or the board restarts on USB
                if not self.patience:
                    raise
                reply = b''
                with suppress(OSError, AttributeError):
                    self.port.close()
                    self.port.open()
            if len(reply) >= 5 and crc16(reply) == 0 and reply[0] == request[0]:
                if reply[1] == request[1] and len(reply) == length:
                    if tries > 1:                             # the answers to the first tries may still come. The next request drops them
                        time.sleep(self.timeout + PAUSE)
                    return reply
                if reply[1] == request[1] | 0x80:
                    raise ModbusError(f'the gripper refused: {EXCEPTIONS.get(reply[2], "error")} (error {reply[2]})', reply[2])
            self._clear = True
        if self.patience:
            self.silent = True
            raise BoardSilent(self.how_off)
        raise ModbusError('no reply from the gripper. Check 24 V, wiring (try swapping A and B), port and slave id'
                          if not reply else f'bad reply {reply.hex(" ")}')
