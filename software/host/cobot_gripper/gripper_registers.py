"""Registers of all grippers. Written by software/registers/gen.py from registers.json. Do not edit, your change would be lost.

What they mean is in software/registers/README.md.
"""
from enum import IntEnum
from typing import NamedTuple

MAP_VERSION = 2                    # hundreds of the register VERSION
SLAVE_ID, BAUD, PARITY, STOP_BITS = 9, 115200, 'N', 1
NOT_KNOWN = 65535
STROKE, STROKE_IRIS = 140, 150     # mm. STROKE is the scale of rPR and gPO on every hand
COUNT_OPEN, COUNT_CLOSED = 3, 230   # rPR and gPO at both ends
SPEED_MIN, SPEED_MAX = 10, 125       # mm/s of each finger
FORCE_MIN, FORCE_MAX = 5, 100        # N on each finger
TIP_STEP = 10                      # mm of opening from one number to the next
TIP_SHIFT_LINK = (0.0, 0.9, 1.5, 1.7, 1.6, 1.2, 0.5, -0.5, -2.0, -3.7, -5.9, -8.6, -11.7, -15.4, -19.7)     # mm
EXCEPTIONS = {2: 'there is no such register, or it cannot be written', 3: 'a value is out of range, or a block was not written as a whole. Nothing was changed', 6: 'not possible in this state, for example a move before the activation. Nothing was changed'}


class Activation(IntEnum):       # gSTA
    OFF = 0
    BUSY = 1
    READY = 3


class Contact(IntEnum):       # gOBJ, only while rGTO is 1
    MOVING = 0
    OPENING = 1
    CLOSING = 2
    ARRIVED = 3


class Fault(IntEnum):       # gFLT
    NONE = 0
    WAIT = 5
    NOT_ACTIVE = 7
    HOT = 8
    NO_HOST = 9
    LOW_VOLTAGE = 10
    RELEASING = 11
    INTERNAL = 12
    ACTIVATION = 13
    OVERLOAD = 14
    RELEASED = 15


class Detail(IntEnum):       # register 2006
    NONE = 0
    MOTOR_SILENT = 1
    MOTOR_RESTARTED = 2
    MOTOR_FAULT = 3
    ANGLE = 4
    NOT_HOMED = 5
    NO_OPEN_STOP = 6
    PADS_NOT_FOUND = 7
    TOO_LONG = 8
    SUPPLY = 9
    BOARD_HOT = 10
    TABLE = 11
    SLOW_FEEDBACK = 12
    POSITION_RANGE = 13
    WRONG_TYPE = 14
    BRAKE_ON = 15
    NO_DIRECTION = 16
    WRONG_WAY = 17
    MOTOR_WINDING_HOT = 21
    MOTOR_OVER_CURRENT = 22
    MOTOR_OVER_VOLTAGE = 23
    MOTOR_UNDER_VOLTAGE = 24
    MOTOR_ENCODER = 25
    MOTOR_BOARD_HOT = 26
    MOTOR_STALL = 27


class StopReason(IntEnum):       # register 2005
    NONE = 0
    TARGET = 1
    PART = 2
    BLOCKED_OPENING = 3
    CLOSED_EMPTY = 4
    STOPPED = 5
    PART_LOST = 6
    ROBOT_SILENT = 7
    FAULT = 8
    TOO_HOT = 9


class State(IntEnum):       # register 2009
    OFF = 0
    STARTING = 1
    READY = 2
    HOMING = 3
    RELEASING = 4
    RELEASED = 5
    FAULT = 6


class GripperType(IntEnum):       # registers 1201 and 2014
    NOT_SET = 0
    RAIL = 1
    LINK = 2
    IRIS = 3


TEXTS = {
    Activation: {
        0: 'off, or stopped by a fault',
        1: 'activating or homing',
        3: 'ready, takes commands',
    },
    Contact: {
        0: 'moving',
        1: 'stopped by something while opening',
        2: 'stopped by something while closing: a part is held',
        3: 'at the target, no part found or the part is lost',
    },
    Fault: {
        0: 'no fault',
        5: 'activation or homing must finish first',
        7: 'not activated',
        8: 'too hot. If gSTA is 3: opening works, closing has to wait',
        9: 'no message for too long, stopped. A grip stays a grip',
        10: '24 V too low',
        11: 'automatic release running',
        12: 'motor, its data cable, or the board',
        13: 'activation or homing refused or failed',
        14: 'the motor reports too much current or a stall',
        15: 'automatic release done',
    },
    Detail: {
        0: 'nothing to add',
        1: 'no messages from the motor, check its plug and the 24 V',
        2: 'the motor started again, its supply was gone for a moment',
        3: 'the motor reports a fault that is not in this list',
        4: 'the motor angle does not fit the gripper: home it again',
        5: 'home it first',
        6: 'open stop not found, does the motor turn the fingers?',
        7: 'the pads do not meet where they should: is something between them, or is the gripper type wrong? If neither, do test T04',
        8: 'homing took too long, do the fingers move freely?',
        9: 'check the 24 V and the fuse',
        10: 'motor driver too hot, let it cool down',
        11: 'wrong numbers in the firmware, report it',
        12: 'the motor reports too seldom, set 500 Hz periodic feedback in its PC tool',
        13: 'the motor does not go where it is told: is the motor type right? If it is, do test T04',
        14: 'the travel or the springs do not fit this gripper type: home it as the type that it is. Else a spring is missing, or do test T04',
        15: 'THE BRAKE ON THE BOARD IS BROKEN AND GETS VERY HOT: switch the 24 V off now, then change the board',
        16: 'the board does not know yet which way its motor turns: type direction at its USB port',
        17: 'the hand did not open, or it moved the wrong way: is it the type that you named, is something in its way, do the gears turn easily? Else type direction again',
        21: 'motor: winding too hot',
        22: 'motor: too much current',
        23: 'motor: voltage too high, check the brake resistor',
        24: 'motor: voltage too low',
        25: 'motor: position sensor fault',
        26: 'motor: driver too hot',
        27: 'motor: blocked',
    },
    StopReason: {
        0: 'moving, or nothing has moved yet',
        1: 'reached the target',
        2: 'touched a part while closing and holds it',
        3: 'hit something while opening',
        4: 'the pads met, no part',
        5: 'stop command: rGTO went to 0',
        6: 'the part is gone and closing again is off (rFR 0)',
        7: 'no message for too long',
        8: 'a fault, see gFLT and the detail',
        9: 'closing refused, too hot',
    },
    State: {
        0: 'off',
        1: 'activating',
        2: 'ready',
        3: 'homing',
        4: 'automatic release running',
        5: 'automatic release done',
        6: 'stopped by a fault',
    },
    GripperType: {
        0: 'not known, home it',
        1: 'jaws on rails',
        2: 'arms',
        3: 'three fingers',
    },
}


class Bits(NamedTuple):
    """Some bits of one register."""
    address: int
    shift: int
    width: int
    enum: type | None = None

    def get(self, reg):
        x = reg >> self.shift & (1 << self.width) - 1
        return as_enum(self.enum, x)

    def put(self, reg, x):
        mask = (1 << self.width) - 1
        return reg & ~(mask << self.shift) | (int(x) & mask) << self.shift


class Value(NamedTuple):
    """A whole register that is one number. low, high and standard are as in the register."""
    address: int
    unit: str
    scale: float
    signed: bool
    low: int
    high: int
    standard: int | None = None      # default of a setting
    enum: type | None = None
    can_be_unknown: bool = False

    def real(self, reg):
        """Register to mm, N and so on. None = not known."""
        if self.can_be_unknown and reg == NOT_KNOWN:
            return None
        n = reg - 0x10000 if self.signed and reg & 0x8000 else reg
        return as_enum(self.enum, n) if self.enum else n if self.scale == 1 else round(n * self.scale, 2)

    def pack(self, x):
        """mm, N and so on to register. Raises ValueError if it is out of range."""
        if x is None and self.can_be_unknown:
            return NOT_KNOWN
        n = round(x / self.scale) if abs(x) < 1e6 else None      # None also for inf and nan
        if n is None or not self.low <= n <= self.high:
            low, high = (round(v * self.scale, 2) for v in (self.low, self.high))
            raise ValueError(f'{x} is out of range, allowed is {low} to {high} {self.unit}'.rstrip())
        return n & 0xFFFF


def as_enum(enum, x):
    try:
        return enum(x) if enum else x
    except ValueError:               # a newer firmware
        return x


# name of the block = first register, number of registers
COMMAND, COMMAND_COUNT = 1000, 8
MOVE, MOVE_COUNT = 1100, 4
HOME, HOME_COUNT = 1200, 2
STATUS, STATUS_COUNT = 2000, 16
RESERVE, RESERVE_COUNT = 2100, 4
SETTINGS, SETTINGS_COUNT = 4000, 4

rACT = Bits(1000, 8, 1)
rGTO = Bits(1000, 11, 1)
rATR = Bits(1000, 12, 1)
rARD = Bits(1000, 13, 1)
rPR = Bits(1001, 0, 8)
rSP = Bits(1002, 8, 8)
rFR = Bits(1002, 0, 8)
MOVE_OPENING = Value(1100, 'mm', 0.1, False, 0, 1500, None, None, False)
MOVE_SPEED = Value(1101, 'mm/s', 1, False, 10, 125, None, None, False)
MOVE_FORCE = Value(1102, 'N', 0.1, False, 50, 1000, None, None, False)
MOVE_PART_WIDTH = Value(1103, 'mm', 0.1, False, 0, 1500, None, None, False)
HOME_KEY = Value(1200, '', 1, False, 4663, 4663, None, None, False)
HOME_TYPE = Value(1201, '', 1, False, 1, 3, None, GripperType, False)
gACT = Bits(2000, 8, 1)
gGTO = Bits(2000, 11, 1)
gSTA = Bits(2000, 12, 2, Activation)
gOBJ = Bits(2000, 14, 2, Contact)
gFLT = Bits(2001, 8, 4, Fault)
gPR = Bits(2001, 0, 8)
gPO = Bits(2002, 8, 8)
gCU = Bits(2002, 0, 8)
OPENING = Value(2003, 'mm', 0.1, False, 0, 1600, None, None, True)
FORCE = Value(2004, 'N', 0.1, False, 0, 2000, None, None, False)
STOP_REASON = Value(2005, '', 1, False, 0, 9, None, StopReason, False)
DETAIL = Value(2006, '', 1, False, 0, 27, None, Detail, False)
HOMING_NEEDED = Bits(2007, 0, 1)
HOLDING = Bits(2007, 1, 1)
PART_LOST = Bits(2007, 2, 1)
LIMITED = Bits(2007, 3, 1)
PARKED = Bits(2007, 4, 1)
HEAT_WARNING = Bits(2007, 5, 1)
LONG_HOLD = Bits(2007, 7, 1)
SWITCH_OFF_24V = Bits(2007, 6, 1)
TIP_SHIFT = Value(2008, 'mm', 0.1, True, -400, 400, None, None, False)
STATE = Value(2009, '', 1, False, 0, 6, None, State, False)
SPEED = Value(2010, 'mm/s', 1, True, -300, 300, None, None, False)
SUPPLY = Value(2011, 'V', 0.1, False, 0, 600, None, None, False)
MOTOR_CURRENT = Value(2012, 'A', 0.01, True, -6000, 6000, None, None, False)
DRIVER_TEMPERATURE = Value(2013, 'C', 1, True, -40, 200, None, None, False)
GRIPPER_TYPE = Value(2014, '', 1, False, 0, 3, None, GripperType, False)
VERSION = Value(2015, '', 1, False, 200, 299, None, None, False)
HEAT_USED = Value(2100, '%', 1, False, 0, 200, None, None, False)
WAIT_OPENING = Value(2101, 'mm', 0.1, False, 0, 1500, None, None, True)
POSSIBLE_FORCE = Value(2102, 'N', 0.1, False, 0, 2000, None, None, True)
BRAKE_CURRENT = Value(2103, 'A', 0.01, False, 0, 1000, None, None, False)
SET_SLAVE_ID = Value(4000, '', 1, False, 1, 247, 9, None, False)
SET_SILENCE = Value(4001, 'ms', 1, False, 0, 60000, 1250, None, False)
SET_PEAK_CURRENT = Value(4002, 'A', 0.1, False, 5, 20, 10, None, False)
SET_FORCE_SCALE = Value(4003, '%', 1, False, 50, 200, 100, None, False)

BITS = {
    'rACT': rACT, 'rGTO': rGTO, 'rATR': rATR, 'rARD': rARD,
    'rPR': rPR, 'rSP': rSP, 'rFR': rFR, 'gACT': gACT,
    'gGTO': gGTO, 'gSTA': gSTA, 'gOBJ': gOBJ, 'gFLT': gFLT,
    'gPR': gPR, 'gPO': gPO, 'gCU': gCU, 'HOMING_NEEDED': HOMING_NEEDED,
    'HOLDING': HOLDING, 'PART_LOST': PART_LOST, 'LIMITED': LIMITED, 'PARKED': PARKED,
    'HEAT_WARNING': HEAT_WARNING, 'LONG_HOLD': LONG_HOLD, 'SWITCH_OFF_24V': SWITCH_OFF_24V,
}
VALUES = {
    'MOVE_OPENING': MOVE_OPENING, 'MOVE_SPEED': MOVE_SPEED, 'MOVE_FORCE': MOVE_FORCE, 'MOVE_PART_WIDTH': MOVE_PART_WIDTH,
    'HOME_KEY': HOME_KEY, 'HOME_TYPE': HOME_TYPE, 'OPENING': OPENING, 'FORCE': FORCE,
    'STOP_REASON': STOP_REASON, 'DETAIL': DETAIL, 'TIP_SHIFT': TIP_SHIFT, 'STATE': STATE,
    'SPEED': SPEED, 'SUPPLY': SUPPLY, 'MOTOR_CURRENT': MOTOR_CURRENT, 'DRIVER_TEMPERATURE': DRIVER_TEMPERATURE,
    'GRIPPER_TYPE': GRIPPER_TYPE, 'VERSION': VERSION, 'HEAT_USED': HEAT_USED, 'WAIT_OPENING': WAIT_OPENING,
    'POSSIBLE_FORCE': POSSIBLE_FORCE, 'BRAKE_CURRENT': BRAKE_CURRENT, 'SET_SLAVE_ID': SET_SLAVE_ID, 'SET_SILENCE': SET_SILENCE,
    'SET_PEAK_CURRENT': SET_PEAK_CURRENT, 'SET_FORCE_SCALE': SET_FORCE_SCALE,
}
SETTINGS_NAMES = ('SET_SLAVE_ID', 'SET_SILENCE', 'SET_PEAK_CURRENT', 'SET_FORCE_SCALE')


def decode(first, words):
    """Registers as read, starting at address `first`, to a dict: name to real value. Not known is None."""
    words = {first + i: w for i, w in enumerate(words)}
    out = {}
    for table in (BITS, VALUES):
        for name, place in table.items():
            if place.address in words:
                w = words[place.address]
                out[name] = place.get(w) if table is BITS else place.real(w)
    return out


def text(x):
    """What a Fault, Detail, StopReason, State or Contact means, in words."""
    return TEXTS.get(type(x), {}).get(x, f'unknown, {x}')


def mm_from_count(count):
    c = min(max(count, COUNT_OPEN), COUNT_CLOSED)
    return (COUNT_CLOSED - c) * STROKE / (COUNT_CLOSED - COUNT_OPEN)


def count_from_mm(mm):
    return min(max(round(COUNT_CLOSED - mm * (COUNT_CLOSED - COUNT_OPEN) / STROKE), COUNT_OPEN), COUNT_CLOSED)


def byte_from_speed(mm_s):
    """rSP for a speed of each finger in mm/s."""
    return min(max(round((mm_s - SPEED_MIN) * 255 / (SPEED_MAX - SPEED_MIN)), 0), 255)


def byte_from_force(newton):
    """rFR for a force on each finger in N."""
    return min(max(round((newton - FORCE_MIN) * 255 / (FORCE_MAX - FORCE_MIN)), 0), 255)


def command(activate=True, go=False, count=0, speed=0, force=0, release=False, release_open=False):
    """The three registers to write to 1000, as drivers for common two-finger grippers with Modbus RTU do."""
    action = rACT.put(0, activate) | rGTO.put(0, go) | rATR.put(0, release) | rARD.put(0, release_open)
    return [action, rPR.put(0, count), rSP.put(0, speed) | rFR.put(0, force)]


def move(opening, speed=50, force=30, part_width=0):
    """The four registers to write to 1100: opening in mm, speed of each finger in mm/s, force in N, width of the part in mm."""
    return [MOVE_OPENING.pack(opening), MOVE_SPEED.pack(speed), MOVE_FORCE.pack(force), MOVE_PART_WIDTH.pack(part_width)]


def stroke_of(gripper_type):
    """mm, fully open."""
    return STROKE_IRIS if gripper_type == GripperType.IRIS else STROKE


def home(gripper_type):
    """The two registers to write to 1200. THE FINGERS MOVE AT ONCE. Nothing may be between them."""
    return [HOME_KEY.low, HOME_TYPE.pack(GripperType(gripper_type))]


def tip_shift(gripper_type, opening):
    """How much farther from the robot the fingertips are at this opening than when closed, in mm. Below 0 = nearer."""
    if gripper_type != GripperType.LINK:
        return 0.0
    x = min(max(opening / TIP_STEP, 0), len(TIP_SHIFT_LINK) - 1)
    i = min(int(x), len(TIP_SHIFT_LINK) - 2)
    return TIP_SHIFT_LINK[i] + (TIP_SHIFT_LINK[i + 1] - TIP_SHIFT_LINK[i]) * (x - i)
