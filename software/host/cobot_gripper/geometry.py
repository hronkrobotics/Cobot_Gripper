"""Where the fingertips are, what the gripper weighs, how hard it can grip, and the joint values of the robot models.

Tool frame of both: origin at the center of the robot flange face, +Z to the fingertips, X = opening direction, +Y = camera side,
-Y = motor side. OLGA Rail has its tips always at the same height. The tips of OLGA Link swing on arcs: fully open they are nearer
to the robot than closed. Lengths, mass, springs and limits come from geometry_data.py (make_geometry.py writes it from the CAD), the
movement of the tips from the table in gripper_registers.py. All of it is calculated, nothing was measured.
"""
import csv
import json
from bisect import bisect_right
from pathlib import Path

from . import gripper_registers as reg
from .geometry_data import DRIVE, NUMBERS

STANDARD = '62'                      # finger: 62 or 80 mm long and hard, or 'soft'
CR3 = 3.0, 80.0                      # kg, and mm in front of the flange: what the manual of the Dobot CR3 allows


def as_type(kind):
    """'rail', 'link', 1, 2 or a GripperType to a GripperType."""
    try:
        t = reg.GripperType[kind.upper()] if isinstance(kind, str) else reg.GripperType(kind)
    except (KeyError, ValueError):
        t = reg.GripperType.NOT_SET
    if t == reg.GripperType.NOT_SET:
        raise ValueError(f"the gripper type must be 'rail' or 'link', got {kind!r}")
    return t


def numbers(kind, finger=None):
    """dict(tip, mass, com, source): mm and kg, calculated, with 62 mm fingers, 80 mm fingers or 'soft' ones."""
    n = NUMBERS[as_type(kind).name.lower()]
    name = str(finger or STANDARD)
    if name not in n['fingers']:
        raise ValueError(f'no finger {finger!r}, there are ' + ', '.join(n['fingers']))
    return {**n['fingers'][name], 'source': n['source']}


def tip_height(kind, mm, finger=None):
    """Robot flange to fingertip in mm at an opening. This is Z of the tool center point. finger: 62, 80 or 'soft'."""
    return numbers(kind, finger)['tip'] + reg.tip_shift(as_type(kind), mm)


def tip_words(kind):
    """In words: where the tips go when the hand opens."""
    kind = as_type(kind)
    shift = [reg.tip_shift(kind, mm) for mm in range(reg.STROKE + 1)]
    if not any(shift):
        return 'The tips of OLGA Rail stay at the same height at every opening.'
    far = max(range(len(shift)), key=shift.__getitem__)
    level = next(mm for mm in range(far, len(shift)) if shift[mm] <= 0)
    return (f'When OLGA Link opens from closed to {reg.STROKE} mm, its tips move {-shift[-1]:.1f} mm TOWARD THE ROBOT: up, away from the table, if the gripper points down. '
            f'On the way, up to about {level} mm, they are at most {shift[far]:.1f} mm farther from the robot. Closing goes the other way: from {reg.STROKE} mm the tips go down {-shift[-1]:.1f} mm.')


def tip_move(kind, start, end):
    """How far the ROBOT must move along the approach axis while the fingers go from opening start to end, in mm,
    so that the tips stay at the same height. + = toward the table, - = back. Always 0 for the rail gripper."""
    kind = as_type(kind)
    return reg.tip_shift(kind, start) - reg.tip_shift(kind, end)


def dip(kind, start, end):
    """How much deeper than at the end the tips go on the way, in mm. Keep this much air under them if the robot stands still."""
    kind, (low, high) = as_type(kind), sorted((start, end))
    way = [low, high, *(mm for mm in range(0, reg.STROKE + 1) if low < mm < high)]
    return max(reg.tip_shift(kind, mm) for mm in way) - reg.tip_shift(kind, end)


def payload(kind, part_kg=0.0, finger=None):
    """What the robot carries: (mass in kg, (x, y, z) of the center of mass in mm). Calculated, gripper half open.
    The middle of the part is taken at the fingertips, that is on the far side for most parts."""
    n = numbers(kind, finger)
    total = n['mass'] + part_kg
    arm = (0.0, 0.0, tip_height(kind, reg.STROKE / 2, finger))
    return total, tuple((n['mass'] * c + part_kg * a) / total for c, a in zip(n['com'], arm))


def heaviest_part(kind, robot_kg=CR3[0], reach=CR3[1], finger=None, strict=False):
    """Heaviest part in kg at the fingertips of a level gripper, if a robot allows robot_kg with the center of mass reach mm in front of
    its flange. Gripper and part may bend the wrist as much as that load does: OUR OWN READING, the CR3 manual says nothing about it.
    strict=True: the center of mass of gripper and part must stay within reach, however light they are."""
    n = numbers(kind, finger)
    tip = n['tip'] + max(reg.tip_shift(as_type(kind), mm) for mm in range(reg.STROKE + 1))
    if strict:
        by_place = n['mass'] * (reach - n['com'][2]) / (tip - reach)
    else:
        by_place = (robot_kg * reach - n['mass'] * n['com'][2]) / tip
    return max(min(robot_kg - n['mass'], by_place), 0.0)


class Drive:
    """Springs, motor limits and heat of one gripper, from its motion.json. The same sums as in the firmware (controller.cpp)."""

    def __init__(self, name, curve, limits, efficiency, drag, most, ever, warm, time, parks, motor_to, wait, hold):
        self.name, self.efficiency, self.drag, self.most, self.parks = name, efficiency, drag, most, parks
        self.ever, self.warm, self.time = ever, warm, time      # N m for ever, N m that it is warm from at power on, s
        self.motor_to = motor_to                                # mm, wider parts are held by the springs alone
        self.wait = wait                                        # mm, an open hand that is not parked may wait up to here for ever
        self._at, self._slope, self._spring = zip(*curve)
        self.hold = hold                                        # (mm, N) that one finger may hold for hours
        self._where, self._close, _ = zip(*limits)
        self.strongest, self._steep = max(self._close), max(self._slope) / 4

    def spring(self, mm):
        """N on each finger from the springs alone. That is the grip without the 24 V."""
        return _between(self._at, self._spring, mm)

    def pull(self, mm):
        """N m that the springs put on the motor."""
        return self.spring(mm) * _between(self._at, self._slope, mm) / 1000

    def limit(self, mm):
        """N m the motor may close with at this opening."""
        return _between(self._where, self._close, mm)

    def torque(self, mm, force):
        """N m that the motor presses with while it holds this force. Friction then helps, so it is left out."""
        return max(force * self._lever(mm) - self.pull(mm), 0.0)

    def steady_force(self, mm, torque):
        """N on each finger that this much torque keeps up, once they are there."""
        return min(self.spring(mm) + min(self.limit(mm), torque) / self._lever(mm), self.most)

    def free_opening(self):
        """mm: up to here the motor may hold the open fingers for ever, friction not counted. Register 2101 says the same."""
        rows = [(mm, self.pull(mm)) for mm in range(reg.STROKE + 1)]
        for (a, p), (_, q) in zip(rows, rows[1:]):
            if q > self.ever:
                return a + (self.ever - p) / (q - p)
        return float(reg.STROKE)

    def _lever(self, mm):
        """N m of the motor for one N on each finger. Where the cam gets flat, at least a quarter of the largest."""
        return max(_between(self._at, self._slope, mm), self._steep) / 1000

    def possible_force(self, mm, torque=None):
        """N on each finger with this much torque of the motor, or with all it may give for a short time. Register 2102 says the same."""
        motor = min(self.limit(mm), self.strongest if torque is None else torque) - self.drag
        return min((self.spring(mm) + max(motor, 0.0) / self._lever(mm)) * self.efficiency, self.most)

    def hold_for_hours(self, mm):
        """N on one finger from the motion file. The gripper warns after half an hour above it."""
        return _between(*zip(*self.hold), mm)

    def grip_for_ever(self, mm):
        """N on each finger that may stay for hours: heat of the motor, and plastic that creeps. Friction not counted, it helps to hold."""
        if mm > self.motor_to:
            return self.spring(mm)
        return min(self.hold_for_hours(mm), self.spring(mm) + min(self.ever, self.limit(mm)) / self._lever(mm) * self.efficiency, self.possible_force(mm))


def drive(kind):
    """The Drive of 'rail' or 'link'."""
    name = as_type(kind).name.lower()
    return Drive(name, **DRIVE[name])


class Model:
    """Joint values of a robot model over the opening. folder: dev/simulation/robots/rail or link, written by export_robot.py."""

    def __init__(self, folder):
        folder = Path(folder)
        self.info = json.loads((folder / f'{folder.name}.json').read_text(encoding='utf-8'))
        with open(folder / f'{folder.name}_curves.csv', newline='', encoding='utf-8') as f:
            head, *rows = csv.reader(f)
        self.curve = dict(zip(head, zip(*([float(v) for v in r] for r in rows))))
        joints = self.info['joints']
        self.unit = {j: '_m' if d['kind'] == 'slide' else '_rad' for j, d in joints.items()}
        self.lead = next(j for j, d in joints.items() if d['lead'])
        self.published = [j for j, d in joints.items() if not d['mimic']]        # robot_state_publisher works out the others

    def value(self, joint, mm):
        """Joint value in m or rad at an opening in mm."""
        return _between(self.curve['opening_mm'], self.curve[joint + self.unit[joint]], mm)

    def opening(self, value):
        """Opening in mm at a value of the leading joint."""
        x, y = self.curve[self.lead + self.unit[self.lead]], self.curve['opening_mm']
        return _between(x, y, value) if x[-1] > x[0] else _between(x[::-1], y[::-1], value)


def _between(x, y, at):
    """Straight line between the points, the end values outside. x must rise."""
    i = min(max(bisect_right(x, at), 1), len(x) - 1)
    t = min(max((at - x[i - 1]) / (x[i] - x[i - 1]), 0.0), 1.0)
    return y[i - 1] + t * (y[i] - y[i - 1])


if __name__ == '__main__':
    print('robot flange to fingertip in mm, calculated\nopening   rail   link')
    for opening in range(0, reg.STROKE + 1, 10):
        print(f'{opening:7d} {tip_height("rail", opening):6.1f} {tip_height("link", opening):6.1f}')
