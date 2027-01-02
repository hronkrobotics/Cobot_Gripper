"""Simulated gripper, rail, link or iris. It follows software/registers/README.md: same registers, states, faults and error replies.

In one process:   sim = SimGripper('link', part=60); g = Gripper(RtuBus(sim))     or   g = Gripper('sim:link')
Over TCP:         cobot-gripper sim link --part 60      then   g = Gripper('socket://127.0.0.1:5020')

It is a test double, not a force model: constant speeds, no peak at the first touch. As in the simulation of software/firmware_ak
the force grows with 400 N/s after the touch, and each finger bends 0.05 mm for each N (Iris 0.02), so a part looks thinner under a high force.
Springs, torque limits, heat and the parking place come from the motion file of the gripper (geometry.drive), like those of the firmware.
The firmware version it reports is 2.99, so that a program can tell it from a real gripper.
"""
import socketserver
import struct
import threading
import time
from contextlib import suppress

from . import gripper_registers as reg
from .geometry import as_type, drive
from .modbus import crc16, frame, words

R, S, F, D = reg.StopReason, reg.State, reg.Fault, reg.Detail
VERSION = 299
TICK = 0.005                      # s
HOME_SPEED = 40.0                 # mm/s of opening
SPRING_SPEED = 20.0               # mm/s: fingers without motor force, the motor brakes
CUT_SPEED = {reg.GripperType.RAIL: 115.0, reg.GripperType.LINK: 178.0, reg.GripperType.IRIS: 113.0}      # mm/s of opening: 24 V gone, the brake on the board slows them down. 140 mm in 1.22 s, 130 mm in 0.73 s (dev/tests/expected.json), 147 mm in 1.30 s (simulated)
LONG_HOLD = 1800                  # s, as Tuning::longHold in the firmware
REST = 0.2                        # s until the motor has let go of a parked hand
SOFT_START = 0.3                  # s
SLOW_ZONE = 6.0                   # mm before the expected width
LOST = 1.5                        # mm
TOO_FAR = 5.0                     # mm past the point where the pads should meet
TOUCH = 5.0                       # N at the first touch
RAMP = 400.0                      # N/s
HOME_FORCE = 15.0                 # N that press the pads together while homing
CHECK_TO = 100.0                  # mm: homing opens so far to measure friction and springs
PADS_PLAY = 5.5                   # mm that the pads may meet too early or too late
NM_PER_AMP = 1.13                 # of the AK45-10 at its output
HOT, COOL = 85, 65                # C of the driver
ROOM, WARN, FADE, FADE_SPEED = 25, 0.85, 0.90, 0.2      # C, parts of the heat account, N m/s: like firmware_ak/lib/grip_control
BLOCKS = ((reg.COMMAND, reg.COMMAND_COUNT), (reg.MOVE, reg.MOVE_COUNT), (reg.HOME, reg.HOME_COUNT),
          (reg.STATUS, reg.STATUS_COUNT), (reg.RESERVE, reg.RESERVE_COUNT), (reg.SETTINGS, reg.SETTINGS_COUNT))
BAD_REGISTER, BAD_VALUE, NOT_NOW = 2, 3, 6


class Refused(Exception):
    """Holds the number of the error reply."""


class SimGripper:
    def __init__(self, kind='rail', part=None, homed=True, slave=reg.SLAVE_ID, clock=None):
        self.kind = as_type(kind)          # what it really is
        self.drive = drive(self.kind)
        self.full, self.closed = float(self.drive.full), self.drive.closed      # mm, fully open and closed on nothing
        self.give = 2 / self.drive.stiff   # mm of opening for each N: a finger bends, and every finger counts for half of the opening
        if part is not None and not 0 <= part <= self.full:
            raise ValueError(f'OLGA {self.kind.name.capitalize()} opens to {self.full:g} mm, a part of {part:g} mm cannot be between its fingers')
        self.hung = False                  # the program of the board hangs: no answer to anything, until the 24 V go off and on
        self.brake_broken = False          # the transistor of the brake lets a current through all the time
        self.part = part                   # width of a part between the pads in mm, None = nothing there
        self.wall = self.full              # opening where something stops the opening fingers
        self.homed_as = self.kind if homed else reg.GripperType.NOT_SET
        self.zero = 0.0                    # true opening where the gripper says 0
        self.volts, self.celsius = 24.0, 35
        self.settings = [reg.VALUES[n].standard for n in reg.SETTINGS_NAMES]
        self.settings[0] = slave
        self.clock = clock or (lambda: time.perf_counter())
        self.mm = self.closed if part is None else float(part)      # true opening. The springs have closed it
        self._t = self.clock()
        self._lock = threading.RLock()
        self._in, self._out = b'', b''
        self._power_on()

    # ---- what a test can do to it
    def power(self, on):
        """The robot switches the 24 V."""
        with self._lock:
            self._advance()
            self.powered = on
            if on:
                self._power_on()

    def fail(self, fault, detail=D.NONE):
        """Stop with a fault."""
        with self._lock:
            self.state, self.fault, self.detail, self.stop_reason = S.FAULT, fault, detail, R.FAULT
            self.holding = False
            self.known = self.known and detail in (D.SUPPLY, D.NONE)        # the motor still talks
            self.speed = 0.0

    @property
    def parked(self):
        """Fully open and held by the mechanism. Stays like that without power."""
        return self.drive.parks and self.mm >= self.full - 0.01

    @property
    def newton(self):
        return self.force if self.holding and self.state == S.READY else 0.0

    # ---- inside
    def _power_on(self):
        self.powered, self.hung, self.slave = True, False, self.settings[0]
        self.command = [0] * 3
        self.goal, self.regrip = (self.full, float(reg.SPEED_MIN), float(reg.FORCE_MIN), 0.0), False        # mm, mm/s, N, mm
        self.force = self.wanted = 0.0     # N on the part now and later
        self.state, self.fault, self.detail, self.stop_reason = S.OFF, F.NONE, D.NONE, R.NONE
        self.contact, self.holding, self.lost, self.hot = reg.Contact.MOVING, False, False, False
        self.known = False                 # the position
        self.cleared = False               # rACT must be seen at 0 once before it can start anything
        self.speed, self.since, self.heard, self.step = 0.0, self._t, self._t, 0
        self.shut, self.rests = 0.0, False
        self.still = 0.0                   # s that the fingers have stood at the end of a move
        self.warm, self.strong, self.warned = self.drive.warm ** 2, self.drive.strongest, False      # (N m)^2, N m that heat allows for a grip
        self.held, self.held_long = 0.0, False      # s with more force than the printed parts take for hours
        self.torque = 0.0                  # N m of the motor now, + opens

    @property
    def shown(self):
        """The opening as the gripper sees it."""
        return self.mm - self.zero

    def _springs(self):
        """N of the springs alone on what is between the pads."""
        return self.drive.spring(self.part or 0.0)

    def _grip(self, force):
        """Where the part, or the other pad, stops closing fingers."""
        return max(self.part - self.give * force, self.closed) if self._between() else self.closed

    def _between(self):
        return self.part is not None and self.mm > self.part - 2 * reg.FORCE_MAX * self.give

    def _advance(self):
        """Everything that happened since the last message."""
        now = self.clock()
        if now - self._t > 7200:                           # only the heat takes longer
            self._t = now - 7200
        while self._t < now:
            dt = min(TICK if self._busy() else 0.1, now - self._t)
            self._t += dt
            self._tick(dt)

    def _busy(self):
        """Something moves or is about to."""
        if not self.powered or self.state in (S.OFF, S.FAULT, S.RELEASED):
            return self.speed != 0 or self.brake_broken or self._t - self.since < 1
        gone = self.holding and self.mm > self._grip(self.force) + LOST
        return self.state != S.READY or self._moves() or gone or self.holding and abs(self._reach() - self.force) > 0.5 or self.volts < 18

    def _reach(self):
        """N on the part that the opening and the heat allow, at most what was asked. Friction keeps a force that is there already."""
        most = self.drive.possible_force(self.mm, self.strong)
        keeps = min(self.force, self.drive.steady_force(self.mm, self.strong))
        return min(self.wanted, max(most, keeps))

    def _heat(self, dt):
        d, ready = self.drive, self.state == S.READY
        self.still = self.still + dt if ready and not self._moves() and not self.holding else 0.0
        rests = self.still >= REST and (self.parked or self.stop_reason == R.CLOSED_EMPTY)
        self.torque = 0.0
        if self.powered and self.state in (S.READY, S.HOMING, S.RELEASING) and not rests:
            self.torque = -d.torque(self.mm, self.force) if self.holding and ready else max(d.pull(self.mm) - 0.6 * d.drag, 0.0)
        self.rests = rests
        ever = d.ever ** 2
        self.warm = min(self.warm + (self.torque ** 2 - self.warm) * dt / d.time, 1.5 * ever)
        used = self.used
        self.warned = used > (WARN - 0.05 if self.warned else WARN)
        if not self.holding or not ready:
            self.held = 0.0
        else:
            self.held = min(self.held + dt, LONG_HOLD) if self.force > d.hold_for_hours(self.mm) + 2 else max(self.held - 20 * dt, 0.0)
        self.held_long = self.held >= LONG_HOLD or self.held_long and self.held > LONG_HOLD / 2
        left = min(max((1 - used) / (1 - FADE), 0.0), 1.0)
        cool = min(max((HOT - 5 - self.celsius) / (HOT - 5 - COOL), 0.0), 1.0)
        wanted = d.ever + left * (d.strongest - d.ever) if left > 0 else d.ever * (0.7 + 0.3 * cool)
        self.strong += min(max(wanted - self.strong, -FADE_SPEED * dt), FADE_SPEED * dt)

    @property
    def used(self):
        """Part of the heat that may be in the motor."""
        return max(self.warm / self.drive.ever ** 2, (self.celsius - ROOM) / (COOL - ROOM))

    def _slide(self, target, speed, dt):
        """Move toward target. True when it is reached."""
        way = target - self.mm
        if abs(way) <= speed * dt + 1e-9:
            self.mm = target
            return True
        self.speed = speed if way > 0 else -speed
        self.mm += self.speed * dt
        return False

    def _tick(self, dt):
        self.speed = 0.0
        self._heat(dt)
        if self.powered and self.brake_broken and self.detail != D.BRAKE_ON:
            self.fail(F.INTERNAL, D.BRAKE_ON)
        silence = self.settings[1] / 1000
        if self.powered and self.command[0] and silence and self._t - self.heard > silence and self.fault != F.NO_HOST:
            if self.state in (S.HOMING, S.RELEASING):
                self.fail(F.NO_HOST)
            elif self.state in (S.STARTING, S.READY):
                self.fault = F.NO_HOST
                if self._moves():
                    self._stand(R.ROBOT_SILENT)
        self.hot = self.celsius >= HOT or self.hot and self.celsius >= COOL
        if self.volts < 18 and self.state not in (S.OFF, S.FAULT):
            self.fail(F.LOW_VOLTAGE, D.SUPPLY)
        if not self.powered or self.state in (S.OFF, S.FAULT, S.STARTING):
            speed = SPRING_SPEED if self.powered else CUT_SPEED[self.kind]
            still = self.parked or self._slide(min(self._grip(self._springs()), self.mm), speed, dt)
            if self.state == S.STARTING:
                if not still:
                    self.since = self._t
                elif self._t - self.since >= SOFT_START:
                    self.state, self.known, self.contact = S.READY, True, reg.Contact.ARRIVED
                    self.holding = self.shown > self.closed + 1 and self._between()
                    self.stop_reason = R.PART if self.holding else R.NONE
                    self.force = self.wanted = self._springs()
                    if self.parked:
                        self.goal = (self.full, *self.goal[1:])
                    self.regrip = True
                    if reg.rATR.get(self.command[0]):  # these two came together with rACT
                        self._release()
                    elif reg.rGTO.get(self.command[0]):
                        self._start_command()
        elif self.state == S.HOMING:
            self._home(dt)
        elif self.state == S.RELEASING:
            opens = reg.rARD.get(self.command[0])
            if self._slide(min(self.full, self.wall) if opens else self._grip(self._springs()), HOME_SPEED, dt):
                self.state, self.fault = S.RELEASED, F.RELEASED        # and stays there
                self.stop_reason = (R.TARGET if self.mm == self.full else R.BLOCKED_OPENING) if opens else R.PART if self.mm > self.closed + 1 else R.CLOSED_EMPTY
        elif self._moves():
            self._go(dt)
        elif self.holding and self.mm > self._grip(self.force) + LOST:
            self.holding, self.lost = False, True          # the part is gone
            self.contact, self.stop_reason = (reg.Contact.MOVING, R.NONE) if self.regrip else (reg.Contact.ARRIVED, R.PART_LOST)
            if not reg.rGTO.get(self.command[0]) and self.regrip:
                self.command[:2] = reg.rGTO.put(self.command[0], 1), reg.COUNT_CLOSED
                self.goal = (0.0, *self.goal[1:3], 0.0)
        elif self.holding:
            way = self._reach() - self.force
            self.force += min(max(way, -RAMP * dt), RAMP * dt)
            self.mm = self._grip(self.force)

    def _moves(self):
        return self.state == S.READY and reg.rGTO.get(self.command[0]) and self.contact == reg.Contact.MOVING

    def _stand(self, why):
        """A move ends without reaching the goal."""
        self.command[0] = reg.rGTO.put(self.command[0], 0)
        self.stop_reason = why

    def _go(self, dt):
        opening, speed, force, width = self.goal
        target = opening + self.zero if opening > self.closed else self.closed           # 0 = until something stops the fingers
        if target > self.mm:
            if self._slide(min(target, self.wall), 2 * speed, dt):
                blocked = self.mm < target - 0.05
                self.contact, self.stop_reason = (reg.Contact.OPENING, R.BLOCKED_OPENING) if blocked else (reg.Contact.ARRIVED, R.TARGET)
            return
        if not width or self.shown <= width + SLOW_ZONE or self.lost:
            speed = min(speed, max(force / self.drive.peak, reg.SPEED_MIN))       # gentle enough for this force
        stop = min(self._grip(TOUCH), self.mm)
        if self._slide(max(target, stop), 2 * speed, dt):
            if self._between() and self.mm > target + 0.05 and self.shown > self.closed + 1:
                self.contact, self.stop_reason, self.holding = reg.Contact.CLOSING, R.PART, True
                self.force, self.wanted = TOUCH, force
            else:
                self.contact, self.stop_reason = reg.Contact.ARRIVED, R.CLOSED_EMPTY if opening <= self.closed else R.TARGET
        if self.shown < self.closed - TOO_FAR:
            self.fail(F.INTERNAL, D.WRONG_TYPE)

    def _home(self, dt):
        """Pads, open stop, pads, half open, and to where the empty hand may wait. The travel of the motor and its springs must fit the type."""
        end = self.drive.home_end()
        half = max(end, min(CHECK_TO, self.drive.free_opening()))
        if not self._slide((min(self._grip(HOME_FORCE), self.mm), min(self.full, self.wall), self._grip(HOME_FORCE), min(half, self.wall), min(end, self.wall))[self.step], HOME_SPEED, dt):
            return
        self.step += 1
        if self.step == 1:
            self.shut = self.mm
        elif self.step == 2:
            if self.kind != self.homing_as or self.drive.parks and self.mm < self.full:       # the springs of Link let go only at its real end
                self.fail(F.ACTIVATION, D.WRONG_TYPE)
            elif self.mm - self.shut < self.full - self.closed - PADS_PLAY:
                self.fail(F.ACTIVATION, D.PADS_NOT_FOUND)
        elif self.step == 3:
            self.zero = self.mm - self.closed              # a thin part is not noticed
        elif self.step == 5:
            self.homed_as, self.state, self.known, self.stop_reason = self.homing_as, S.READY, True, R.TARGET
            self.goal = (self.shown, *self.goal[1:])

    # ---- commands
    def _start_move(self, goal, regrip, refuse):
        """refuse: a move that is not possible gets an error reply, else a fault number."""
        closing = goal[0] < self.shown - 0.05
        if self.hot and closing and not self.holding:
            if refuse:
                raise Refused(NOT_NOW)
            return self._stand(R.TOO_HOT)
        self.goal, self.regrip, self.lost = goal, regrip, False
        if self.fault == F.NO_HOST:
            self.fault = F.NONE
        if self.holding and goal[0] < self.shown + 0.5:             # only the force changes
            self.contact, self.stop_reason, self.wanted = reg.Contact.CLOSING, R.PART, goal[2]
            return None
        self.holding = False
        here = abs(goal[0] - self.shown) < 0.05
        self.contact, self.stop_reason = (reg.Contact.ARRIVED, R.TARGET if goal[0] > self.closed else R.CLOSED_EMPTY) if here else (reg.Contact.MOVING, R.NONE)
        return None

    def _command_goal(self):
        """The move in 1000 to 1002."""
        return (reg.mm_from_count(reg.rPR.get(self.command[1])),
                reg.SPEED_MIN + reg.rSP.get(self.command[2]) * (reg.SPEED_MAX - reg.SPEED_MIN) / 255,
                reg.FORCE_MIN + reg.rFR.get(self.command[2]) * (reg.FORCE_MAX - reg.FORCE_MIN) / 255, 0.0)

    def _start_command(self):
        self._start_move(self.goal, reg.rFR.get(self.command[2]) > 0, False)

    def _release(self):
        self.state, self.fault, self.holding, self.stop_reason = S.RELEASING, F.RELEASING, False, R.NONE

    def _write_command(self, first, values):
        old = list(self.command)
        for i, v in enumerate(values, first - reg.COMMAND):
            if i < 3:
                self.command[i] = v
        action = self.command[0]
        # Only what has changed goes into the goal: a goal in mm is finer than the numbers here
        same = [reg.rPR.get(self.command[1] ^ old[1]) == 0, reg.rSP.get(self.command[2] ^ old[2]) == 0, reg.rFR.get(self.command[2] ^ old[2]) == 0]
        self.goal = tuple(a if s else b for s, a, b in zip([*same, same[0] and same[2]], self.goal, self._command_goal()))
        go, went = reg.rGTO.get(action), reg.rGTO.get(old[0])
        if not reg.rACT.get(action):
            self.cleared, self.state, self.holding, self.lost = True, S.OFF, False, False
            self.fault, self.detail, self.stop_reason = F.NOT_ACTIVE if go else F.NONE, D.NONE, R.NONE
        elif not self.cleared:
            self.fault = F.NOT_ACTIVE
        elif not reg.rACT.get(old[0]):
            self._activate()
        elif self.state in (S.STARTING, S.HOMING):
            self.fault = F.WAIT if go else F.NONE
        elif self.state == S.READY:
            back = self.fault == F.NO_HOST
            if back:
                self.fault = F.NONE
            if reg.rATR.get(action):
                self._release()
            elif not go:
                if went and self.contact == reg.Contact.MOVING:
                    self.stop_reason = R.STOPPED
            elif back or not went or reg.rPR.get(self.command[1] ^ old[1]) or reg.rFR.get(self.command[2] ^ old[2]):
                self._start_command()

    def _activate(self):
        self.contact, self.stop_reason, self.detail, self.fault = reg.Contact.MOVING, R.NONE, D.NONE, F.NONE
        if self.homed_as == reg.GripperType.NOT_SET:
            self.fail(F.ACTIVATION, D.NOT_HOMED)
        elif self.volts < 18:
            self.fail(F.LOW_VOLTAGE, D.SUPPLY)
        else:
            self.state, self.since = S.STARTING, self._t

    def _write(self, first, values):
        """All or nothing."""
        start, count = self._block(first, len(values))
        names = {reg.MOVE: ('MOVE_OPENING', 'MOVE_SPEED', 'MOVE_FORCE', 'MOVE_PART_WIDTH'), reg.HOME: ('HOME_KEY', 'HOME_TYPE'),
                 reg.SETTINGS: reg.SETTINGS_NAMES}.get(start)
        if start in (reg.STATUS, reg.RESERVE):
            raise Refused(BAD_REGISTER)
        if start == reg.COMMAND:
            return self._write_command(first, values)
        places = [reg.VALUES[n] for n in names[first - start:]]
        if start != reg.SETTINGS and len(values) != count or any(not p.low <= v <= p.high for p, v in zip(places, values)):
            raise Refused(BAD_VALUE)
        if start == reg.MOVE:
            if self.state != S.READY:
                raise Refused(NOT_NOW)
            goal = tuple(p.real(v) for p, v in zip(places, values))
            if max(goal[0], goal[3]) > self.full:
                raise Refused(BAD_VALUE)
            self._start_move(goal, True, True)
            self.command = reg.command(True, True, reg.count_from_mm(goal[0]), reg.byte_from_speed(goal[1]), reg.byte_from_force(goal[2]))
            return None
        if reg.rACT.get(self.command[0]):
            raise Refused(NOT_NOW)
        if start == reg.HOME:
            if self.hot or self.state != S.OFF:
                raise Refused(NOT_NOW)
            self.command[0], self.cleared = reg.command()[0], True
            self.homing_as, self.homed_as = reg.GripperType(values[1]), reg.GripperType.NOT_SET
            self.state, self.step, self.zero, self.known = S.HOMING, 0, 0.0, False
            self.fault, self.detail, self.stop_reason, self.contact = F.NONE, D.NONE, R.NONE, reg.Contact.MOVING
        else:
            self.settings[first - start:first - start + len(values)] = values
        return None

    # ---- registers
    @staticmethod
    def _block(first, count):
        for start, size in BLOCKS:
            if count and start <= first and first + count <= start + size:
                return start, size
        raise Refused(BAD_REGISTER)

    def _status(self):
        ready, known = self.state == S.READY, self.known
        going = ready and reg.rGTO.get(self.command[0])
        busy = self.state in (S.STARTING, S.HOMING)
        sta = reg.gACT.put(0, reg.rACT.get(self.command[0])) | reg.gGTO.put(0, going)
        sta |= reg.gSTA.put(0, 3 if ready else 1 if busy else 0) | reg.gOBJ.put(0, self.contact if going else 0)
        fault = F.HOT if self.hot and self.fault in (F.NONE, F.NOT_ACTIVE, F.WAIT) else self.fault
        shown = min(max(self.shown, 0.0), 150.0)
        amps = self.torque / NM_PER_AMP
        count = reg.count_from_mm(shown) if known else 0
        flags = reg.HOMING_NEEDED.put(0, self.homed_as == reg.GripperType.NOT_SET) | reg.HOLDING.put(0, self.holding)
        flags |= reg.PART_LOST.put(0, self.lost) | reg.LIMITED.put(0, self.holding and self._reach() < self.wanted - 0.5)
        flags |= reg.PARKED.put(0, ready and self.parked and self.rests) | reg.HEAT_WARNING.put(0, self.warned) | reg.LONG_HOLD.put(0, self.held_long)
        flags |= reg.SWITCH_OFF_24V.put(0, self.detail == D.BRAKE_ON)
        shift = reg.tip_shift(self.homed_as, shown) if known else 0.0
        return [sta, reg.gFLT.put(0, fault) | reg.gPR.put(0, reg.rPR.get(self.command[1])),
                reg.gPO.put(0, count) | reg.gCU.put(0, min(round(abs(amps) * 100), 255)),
                reg.OPENING.pack(shown if known else None), reg.FORCE.pack(self.newton), int(self.stop_reason), int(self.detail), flags,
                reg.TIP_SHIFT.pack(shift), int(self.state), reg.SPEED.pack(self.speed / 2), reg.SUPPLY.pack(self.volts),
                reg.MOTOR_CURRENT.pack(amps), reg.DRIVER_TEMPERATURE.pack(self.celsius), int(self.homed_as), VERSION]

    def _reserve(self):
        homed = self.homed_as != reg.GripperType.NOT_SET
        return [reg.HEAT_USED.pack(self.used * 100), reg.WAIT_OPENING.pack(self.drive.free_opening() if homed else None),
                reg.POSSIBLE_FORCE.pack(self.drive.possible_force(self.mm, self.strong) if homed and self.known else None),
                reg.BRAKE_CURRENT.pack(3.0 if self.brake_broken else 0.0)]

    def _read(self, first, count):
        start, size = self._block(first, count)
        block = {reg.COMMAND: lambda: [*self.command, 0, 0, 0, 0, 0], reg.HOME: lambda: [0, 0], reg.STATUS: self._status, reg.RESERVE: self._reserve,
                 reg.MOVE: lambda: reg.move(*self.goal), reg.SETTINGS: lambda: self.settings}[start]()
        return block[first - start:first - start + count]

    def handle(self, request):
        """One RTU frame in, the reply out. Silent on a wrong check sum, another id or an unknown function, or without power."""
        with self._lock:
            self._advance()
            if len(request) < 8 or crc16(request) or request[0] != self.slave or not self.powered or self.hung or request[1] not in (3, 4, 6, 16, 23):
                return b''
            if self.fault != F.NO_HOST:
                self.heard = self._t
            function = request[1]
            try:
                return frame(self.slave, function, self._answer(function, request))
            except Refused as e:
                return frame(self.slave, function | 0x80, bytes([e.args[0]]))
            finally:
                if self.fault != F.NO_HOST:
                    self.heard = self._t

    def _answer(self, function, request):
        first, n = struct.unpack('>HH', request[2:6])
        if function == 6:
            self._write(first, [n])
            return request[2:6]
        if function == 16:
            self._write(first, struct.unpack(f'>{n}H', request[7:-2]))
            return request[2:6]
        if function == 23:
            self._block(first, n)
            start, m = struct.unpack('>HH', request[6:10])
            self._write(start, struct.unpack(f'>{m}H', request[11:-2]))
        values = self._read(first, n)
        return bytes([2 * n]) + words(values)

    # ---- looks like a serial port, for use in one process
    def write(self, data):
        self._in += data
        frames, self._in = split_frames(self._in)
        for f in frames:
            self._out += self.handle(f)

    def read(self, n):
        data, self._out = self._out[:n], self._out[n:]
        return data

    def reset_input_buffer(self):
        self._out = b''

    def close(self):
        pass


def split_frames(data):
    """Cut a byte stream into requests by their known lengths. Returns (frames, rest)."""
    frames = []
    while len(data) >= 8:
        size = {16: 9 + data[6], 23: 13 + data[10] if len(data) > 10 else 256}.get(data[1], 8)
        if len(data) >= size and not crc16(data[:size]):
            frames.append(data[:size])
            data = data[size:]
        elif len(data) < size and data[1] in (16, 23) and data[0] != 8:
            break
        else:
            data = data[1:]                                # noise: skip it byte by byte
    return frames, data


class SimServer(socketserver.ThreadingTCPServer):
    """Raw Modbus RTU bytes over TCP, like the tool port forwarder of a robot."""
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, sim, host='127.0.0.1', port=5020):
        self.sim = sim
        super().__init__((host, port), _Handler)

    @property
    def url(self):
        return f'socket://127.0.0.1:{self.server_address[1]}'

    def start(self):
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return self


class _Handler(socketserver.BaseRequestHandler):
    def handle(self):
        data = b''
        with suppress(ConnectionError):                    # a client that was killed
            while chunk := self.request.recv(256):
                frames, data = split_frames(data + chunk)
                for f in frames:
                    self.request.sendall(self.server.sim.handle(f))
