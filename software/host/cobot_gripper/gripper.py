"""The gripper API, the same for OLGA Rail, OLGA Link and OLGA Iris."""
import time
from contextlib import suppress
from dataclasses import dataclass

from . import gripper_registers as reg
from .geometry import as_type, drive, tip_height
from .modbus import RtuBus

POLL = 0.02          # s between status reads while waiting
SETTLE = 0.5         # s that the force needs to grow after the first touch
REST = 3.0           # s that a hand may need until it stands parked. It tries more than once
Fault, Contact, Activation = reg.Fault, reg.Contact, reg.Activation


class GripperError(RuntimeError):
    """The gripper refused a command, reported a fault or did not finish in time."""


class BrakeBroken(GripperError):
    """Switch the 24 V off at once: the brake on the board is broken and a resistor there gets very hot."""


BRAKE_TEXT = ('SWITCH THE 24 V OF THE GRIPPER OFF NOW. The brake on its board is broken and gets very hot. Support the part, only the springs '
              'hold it. The board has to be repaired')


@dataclass(frozen=True)
class Reserve:
    """What the gripper can do now, registers 2100 to 2103. For programs that wait or grip for a long time."""
    heat: int                      # %, how much of the heat that the motor may take is in it, calculated. Above 90 a strong grip gets weaker
    wait_opening: float | None     # mm, up to here the empty hand may stand open for hours. None = not homed. See Gripper.park()
    possible_force: float | None   # N on each finger that this opening and the heat allow now. None = not activated
    brake_current: float           # A through the brake on the board. Not 0 only for moments

    @classmethod
    def decode(cls, words, kind):
        d = reg.decode(reg.RESERVE, words)
        cool = d['WAIT_OPENING']                         # up to here the motor stays cool. On OLGA Iris that is the whole way, its own limit is smaller
        return cls(d['HEAT_USED'], min(cool, drive(kind).wait) if kind and cool is not None else None, d['POSSIBLE_FORCE'], d['BRAKE_CURRENT'])


@dataclass(frozen=True)
class Status:
    """The four registers from 2000 on. One read of a Dobot V3 controller holds no more than that."""
    activation: int
    going: bool          # a go to command is active
    contact: int         # counts only while going
    fault: int
    mm: float | None     # opening between the pads, None = not known, activate first
    current: float       # motor current in A, without sign, ends at 2.55

    @classmethod
    def decode(cls, words):
        d = reg.decode(reg.STATUS, words)
        return cls(d['gSTA'], bool(d['gGTO']), d['gOBJ'], d['gFLT'], d['OPENING'], d['gCU'] / 100)

    @property
    def ready(self):
        """Takes commands. Faults 8 and 9 are then only warnings."""
        return self.activation == Activation.READY

    @property
    def moving(self):
        """Also while it activates, homes or releases."""
        return (self.activation == Activation.BUSY or self.fault == Fault.RELEASING
                or self.ready and self.going and self.contact == Contact.MOVING)

    @property
    def holding(self):
        """Stopped on a part while closing. After an activation ask Gripper.is_holding() instead."""
        return self.ready and self.going and self.contact == Contact.CLOSING

    @property
    def blocked(self):
        """Hit something while opening."""
        return self.ready and self.going and self.contact == Contact.OPENING

    @property
    def arrived(self):
        return self.ready and self.going and self.contact == Contact.ARRIVED

    @property
    def failed(self):
        """Stopped by a fault or by the automatic release. Needs a new activation."""
        return self.activation == Activation.OFF and self.fault not in (Fault.NONE, Fault.NOT_ACTIVE, Fault.RELEASING)

    def __str__(self):
        what = ('moving' if self.moving else 'holding a part' if self.holding else 'hit something while opening' if self.blocked
                else 'at the target' if self.arrived else 'ready' if self.ready else 'stopped by a fault' if self.failed else 'not activated')
        where = 'position not known' if self.mm is None else f'{self.mm:.1f} mm'
        return f'{what}, {where}' + (f', fault {self.fault}: {reg.text(self.fault)}' if self.fault else '')


class Gripper:
    """port: 'COM5', '/dev/ttyUSB0', 'socket://host:port', 'sim:rail', 'sim:link', 'sim:iris',
    or any object with read(addr, n) and write(addr, values), such as the Dobot bus in software/robot.

    Opening in mm between the pads, 0 to 140. On OLGA Iris it is the diameter of a round part between the three fingers, 0 to 150, and
    closed on nothing it reads 2 to 3. Speed in mm/s of EACH finger, 10 to 125. Force in N on EACH finger, 5 to 100.
    The force is calculated from the motor current, nothing measures it.
    Keep polling while the fingers move, wait() does it: after 1.25 s of silence the gripper stops. A grip stays a grip.
    Use it in a "with" block: then an error or Ctrl+C stops moving fingers at once. Another thread may call stop() at any time.
    """

    def __init__(self, port, **bus_options):
        if isinstance(port, str) and port.split(':')[0] == 'sim':
            from .sim import SimGripper
            port = RtuBus(SimGripper(port.partition(':')[2] or 'rail'))
        self.bus = RtuBus(port, **bus_options) if isinstance(port, str) else port

    def __enter__(self):
        return self

    def __exit__(self, error, *_):
        if error:
            with suppress(OSError):
                if self.status().moving:
                    self.stop()
        self.disconnect()

    def disconnect(self):
        """Close the port. The gripper keeps holding."""
        if hasattr(self.bus, 'close'):
            self.bus.close()

    # ---- start
    def home(self, kind, confirmed=False, timeout=60):
        """Once after the assembly: finds both ends and stores which gripper this is, 'rail', 'link' or 'iris'.

        THE FINGERS MOVE AT ONCE, for 13 to 20 s: they close gently, open fully, close until the pads meet, and open again. OLGA Link
        then stands parked at 140 mm, OLGA Rail at about 90 mm, OLGA Iris at 12 mm. Nothing and no hand may be between them. Say so with confirmed=True.
        The wrong type and a thick part between the pads are noticed. Something thinner than about 5 mm is not, so look.
        """
        kind = as_type(kind)
        if not confirmed:
            raise ValueError('homing moves the fingers at once. Clear the space between them, then call home(kind, confirmed=True)')
        self.off()
        try:
            self.bus.write(reg.HOME, reg.home(kind))
        except OSError:
            d = self.details()
            if d['STATE'] != reg.State.HOMING:           # else only the reply was lost, the gripper has started
                if d['gFLT']:
                    raise self._error() from None
                raise
        return self.wait(timeout)

    def activate(self, wait=True, timeout=30):
        """Once after power on or after a fault. Does not open the fingers. A part held by the springs stays held, a parked hand stays parked.
        Does nothing if the gripper is ready. After a fault only the springs hold a part for a moment: support a heavy one first."""
        s = self.status()
        if s.ready:
            return s
        if s.activation != Activation.BUSY:
            self.bus.write(reg.COMMAND, reg.command(activate=False))
            self.bus.write(reg.COMMAND, reg.command())
        return self.wait(timeout) if wait else self.status()

    # ---- commands
    def move(self, mm, speed=60, force=30, width=0, wait=True, timeout=30):
        """Go to an opening in mm. width: how wide the part is, if you know it. Then the fingers go fast and slow down just before it.
        If a part stops them, it waits half a second more until the force is there."""
        self._write(reg.MOVE, reg.move(mm, speed, force, width))
        if not wait:
            return self.status()
        s = self.wait(timeout)
        if s.holding:                                    # so far this was only the first touch
            end = time.perf_counter() + SETTLE
            while time.perf_counter() < end:
                self.status()
                time.sleep(POLL)
            s = self.wait(timeout)
        if not s.going:
            d = self.details()
            if d['SWITCH_OFF_24V']:
                raise BrakeBroken(BRAKE_TEXT)
            why = reg.text(d['STOP_REASON'])
            raise GripperError(f'stopped before the target at {s.mm} mm: {why}')
        if s.blocked:
            raise GripperError(f'hit something while opening, at {s.mm} mm')
        return s

    def open(self, mm=None, speed=100, force=30, wait=True, timeout=30):
        """mm=None: fully open, as far as this gripper goes. Fully open OLGA Link parks: the motor lets go and the hand stays open. OLGA Rail
        holds itself open with the motor, there wait at 90 mm or less. Open OLGA Iris only about 10 mm wider than the part: if its motor
        driver stops, the springs shut a wide open hand so fast that the printed teeth can break. See park()."""
        return self.move(reg.stroke_of(self.type) if mm is None else mm, speed, force, 0, wait, timeout)

    def close(self, width=0, speed=60, force=30, wait=True, timeout=30):
        """Close until a part or the other pad stops the fingers. Then look at .holding and .mm of the result.
        Call it again with another force to press harder or softer on the part. If the opening or the heat allow less force than asked,
        it grips with what it can, and warnings() says so."""
        return self.move(0, speed, force, width, wait, timeout)

    def park(self, speed=100, wait=True, timeout=30):
        """Bring the empty hand to where it may wait for ever. Do this before a long break, and before you switch the 24 V off or press the
        stop button on purpose. Returns True if the hand also STAYS OPEN without power.

        OLGA Link: opens to 140 mm and stands parked, True. OLGA Rail and OLGA Iris cannot park: they go to where they may
        wait, Rail 90 mm or less, Iris 12 mm or less, and return False. When the 24 V go away, their fingers close.
        """
        d = self.details()
        if d['HOLDING']:
            raise GripperError('a part is held. Put it down first, parking opens the fingers')
        if d['GRIPPER_TYPE'] == reg.GripperType.NOT_SET:
            raise self._error()
        hand = drive(d['GRIPPER_TYPE'])
        far = hand.full if hand.parks else self.reserve(d['GRIPPER_TYPE']).wait_opening or 0
        moves = d['gGTO'] and d['gOBJ'] == Contact.MOVING                 # on the way it says nothing where it will stand
        if not hand.parks and not moves and d['OPENING'] is not None and d['OPENING'] <= far:
            return False                                 # it waits well where it is
        self.open(far, speed, wait=wait, timeout=timeout)
        if not hand.parks or not wait:
            return False
        end = time.perf_counter() + REST
        while not self.parked:
            if time.perf_counter() > end:
                raise GripperError('it is fully open but does not stay parked, the motor holds it. Look for dirt or wear at the cam, '
                                   'and keep hands out: without the 24 V the fingers close')
            time.sleep(POLL)
        return True

    def stop(self):
        """Stop and stand. A grip stays a grip. Cancels a homing. Never starts anything."""
        s = self.status()
        if s.ready:
            self.bus.write(reg.COMMAND, reg.command()[:1])
        elif s.moving:
            self.off()

    def off(self):
        """The motor lets go. Only the springs hold a part then, and open fingers close slowly. A parked OLGA Link stays open."""
        self.bus.write(reg.COMMAND, reg.command(activate=False))

    # ---- state
    def status(self):
        return Status.decode(self.bus.read(reg.STATUS, 4))

    def details(self):
        """Every status value as {name of gripper_registers.py: value in mm, N, A, V and so on}."""
        return reg.decode(reg.STATUS, self.bus.read(reg.STATUS, reg.STATUS_COUNT))

    def reserve(self, kind=None):
        """Heat, waiting opening and possible force, see Reserve. kind: the gripper type if you have just read it, saves one read."""
        kind = self.bus.read(reg.GRIPPER_TYPE.address, 1)[0] if kind is None else kind
        return Reserve.decode(self.bus.read(reg.RESERVE, reg.RESERVE_COUNT), kind)

    def _flags(self):
        """Register 2007. A broken brake counts more than any answer."""
        word = self.bus.read(reg.HOLDING.address, 1)[0]
        if reg.SWITCH_OFF_24V.get(word):
            raise BrakeBroken(BRAKE_TEXT)
        return word

    def is_holding(self):
        """True while a part is held, also right after an activation. Ask now and then while you carry it."""
        return bool(reg.HOLDING.get(self._flags()))

    @property
    def parked(self):
        """True while OLGA Link stands parked: fully open, motor without force. It then stays open when the 24 V go away."""
        return bool(reg.PARKED.get(self._flags()))

    @staticmethod
    def _parks_soon(d):
        """OLGA Link has just arrived fully open. Its motor needs a moment to let go."""
        return (d['gSTA'] == Activation.READY and d['GRIPPER_TYPE'] == reg.GripperType.LINK and not d['PARKED'] and not d['HOLDING']
                and d['OPENING'] is not None and d['OPENING'] > reg.STROKE - 0.5)

    def warnings(self, d=None, r=None):
        """What a person or a robot program should know now, as a list of texts. Empty = all is well. d, r: details() and reserve(), if you
        have just read them."""
        if d is None:
            d, end = self.details(), time.perf_counter() + REST
            while self._parks_soon(d) and time.perf_counter() < end:
                time.sleep(POLL)
                d = self.details()
        r, out = r or self.reserve(d['GRIPPER_TYPE']), []
        if d['SWITCH_OFF_24V']:
            out.append(BRAKE_TEXT)
        if d['LIMITED']:
            out.append(f'less force than asked: {d["FORCE"]:.0f} N on each finger. This opening, the heat or the supply allow no more')
        hand = drive(d['GRIPPER_TYPE']) if d['GRIPPER_TYPE'] and d['OPENING'] is not None else None
        calm = hand.grip_for_ever(d['OPENING']) // 5 * 5 if hand else 0
        waits = d['gSTA'] == Activation.READY and not d['HOLDING'] and not d['PARKED'] and not (d['gGTO'] and d['gOBJ'] == Contact.MOVING)
        far = waits and r.wait_opening is not None and d['OPENING'] is not None and d['OPENING'] > r.wait_opening + 3      # homing leaves OLGA Rail at 92
        if d['HEAT_WARNING'] and hand and d['HOLDING'] and hand.torque(d['OPENING'], d['FORCE']) < 0:
            out.append(f'the motor is warm, {r.heat} % of the allowed heat. The springs press harder than this grip, and the motor holds them back. '
                       f'With about {min(hand.spring(d["OPENING"]), calm):.0f} N it stays cool')
        elif d['HEAT_WARNING'] and waits and not far:
            out.append(f'the motor is warm, {r.heat} % of the allowed heat. The empty hand may wait here, but the next strong grip can be weaker')
        elif d['HEAT_WARNING']:
            out.append(f'the motor is warm, {r.heat} % of the allowed heat. A strong grip slowly gets weaker, a new one starts weaker. '
                       f'Hold with {calm:.0f} N or less, and let it wait where it needs no force')
        if d['LONG_HOLD']:
            out.append(f'held with {d["FORCE"]:.0f} N for more than half an hour. That is too much for hours at this opening, plastic creeps. Hold with {calm:.0f} N or less')
        if far and d['GRIPPER_TYPE'] == reg.GripperType.IRIS:
            out.append('the empty hand stands open. If its motor driver stops, the springs snap it shut, and the printed teeth can break. '
                       f'For a break call park(), or wait at {r.wait_opening:.0f} mm or less, or about 10 mm wider than the next part')
        elif far:
            out.append(f'the motor holds the fingers open and gets warm. For a long break call park(), or wait at {r.wait_opening:.0f} mm or less')
        return out

    @property
    def type(self):
        """GripperType.RAIL, .LINK or .IRIS, stored by the homing. NOT_SET = home it."""
        return self.details()['GRIPPER_TYPE']

    def tip_height(self, finger=None):
        """Fingertips above the robot flange now, in mm."""
        d = self.details()
        if d['OPENING'] is None:
            raise GripperError('the opening is not known, activate first')
        return tip_height(d['GRIPPER_TYPE'], d['OPENING'], finger)

    def wait(self, timeout=30):
        """Poll until the fingers stop. Returns the last status, raises GripperError after a fault."""
        end = time.perf_counter() + timeout
        while (s := self.status()).moving:
            if time.perf_counter() > end:
                raise GripperError(f'not finished after {timeout} s ({s})')
            time.sleep(POLL)
        if not s.ready:
            raise self._error()
        return s

    def _error(self):
        d = self.details()
        return BrakeBroken(BRAKE_TEXT) if d['SWITCH_OFF_24V'] else GripperError(self.reason(d))

    def reason(self, d=None):
        """Why the gripper takes no commands, in words."""
        d = d or self.details()
        if d['SWITCH_OFF_24V']:
            return BRAKE_TEXT
        if d['HOMING_NEEDED'] and d['gFLT'] in (Fault.NONE, Fault.NOT_ACTIVE) or d['DETAIL'] == reg.Detail.NOT_HOMED:
            return 'home it first, once after the assembly: cobot-gripper home rail (or link, or iris)'
        if d['gFLT'] in (Fault.NONE, Fault.NOT_ACTIVE):
            return 'not activated, call activate() first'
        return f'fault {d["gFLT"]}, {reg.text(d["gFLT"])}' + (f': {reg.text(d["DETAIL"])}' if d['DETAIL'] else '')

    # ---- settings
    def settings(self):
        """{'slave_id': 9, 'silence': 1250, 'peak_current': 1.0, 'force_scale': 100}"""
        values = reg.decode(reg.SETTINGS, self.bus.read(reg.SETTINGS, reg.SETTINGS_COUNT))
        return {n[4:].lower(): values[n] for n in reg.SETTINGS_NAMES}

    def set(self, name, value):
        """Change one setting. It is stored at once. Works only after off()."""
        place = reg.VALUES.get('SET_' + name.upper().replace('-', '_'))
        if place is None:
            raise ValueError(f'no setting {name}, there are ' + ', '.join(n[4:].lower() for n in reg.SETTINGS_NAMES))
        try:
            self.bus.write(place.address, [place.pack(value)])
        except OSError:
            if self.details()['gACT']:
                raise GripperError('settings can only be changed while the gripper is off') from None
            raise

    # ---- inside
    def _write(self, address, values):
        """Write a command. If the gripper refuses, say what is missing."""
        try:
            self.bus.write(address, values)
        except OSError:
            s = self.status()                            # raises the real problem if nobody answers
            if not s.ready:
                raise self._error() from None
            if s.fault == Fault.HOT:
                raise GripperError('too hot to close, wait. Opening works') from None
            full = reg.stroke_of(self.type)
            if address == reg.MOVE and max(reg.MOVE_OPENING.real(values[0]), reg.MOVE_PART_WIDTH.real(values[3])) > full:
                raise ValueError(f'out of range: this gripper opens to {full} mm') from None
            raise
