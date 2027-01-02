"""Rebuilds everything the firmware knows about the mechanics of ALL grippers, from the motion files of the CAD:

    mechanical/rail/motion.json    mechanical/link/motion.json    mechanical/iris/motion.json    (what is in them: mechanical/MOTION_JSON.md)

python make_grippers.py            writes what is below
python make_grippers.py --check    writes nothing, exit code 1 if one of them is out of date
    --rail FILE  --link FILE  --iris FILE       take another motion file

    lib/grip_control/src/gripper_tables.h    for the firmware: as few rows as the curve needs, more where it bends
    test/gripper_curves.h                    for the simulated gripper of the tests: every row of the motion file
    CONTROL.md                               only the table between <!-- drives --> and <!-- /drives -->

No number is typed by hand. Everything is calculated, nothing was measured. Needs only Python.
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MECH = ROOT.parents[1] / 'mechanical'
REGISTERS = ROOT.parent / 'registers' / 'registers.json'
FIRMWARE, PLANT = ROOT / 'lib' / 'grip_control' / 'src' / 'gripper_tables.h', ROOT / 'test' / 'gripper_curves.h'
PAGE = ROOT / 'CONTROL.md'
MOST_ERROR = 0.02                           # mm of opening between the table and the motion file
AIM = 0.010, 0.005, 0.10                    # what a new row is set for: mm, part of the steepest slope, N of spring
MOST_TURN = 345.0                           # deg from stop to stop. The motor knows its angle only inside one turn
MOST_CURVE = math.degrees(5.93)             # deg from the first to the last row of the curve, as Gearing::good() in the firmware
HOME_PUSH = 0.3                             # N m, homing never pushes with more against a stop. Less if a limit is lower,
HOME_LEAST = 0.25                           # but not less than this: it must get past friction and a wrong spring
WAIT_EMPTY = 100.0                          # mm, the widest place where homing leaves a hand if the file has no wait_above_part_mm
STIFF = 20.0                                # N/mm of a finger with its pad if the file says nothing
# N per mm/s of speed: the first hit on a hard part. From the simulation: 10 N asked, 25, 50 and 100 mm/s, parts of 5 to 140 mm, twelve touch moments
# each, the gentle speed switched off. The hardest hit divided by its speed, where it is harder than the 10 N that were asked, and a little more.
# Rail 0.29, Link 0.24. Iris 0.35 with fingers of 50 N/mm, 0.33 with 40, 0.66 with 130. When finger_with_pad_N_mm changes, do it again:
# python study/study.py peakPerSpeed
PEAK = {'IRIS': (50.0, 0.40)}
PEAK_ELSE = 20.0, 0.30
ROTOR = 157.33e-7 * 10 * 10                 # kg m2 at the output: rotor of the maker's data sheet, 10:1. Used if the file says nothing


class Curve:
    """Cubics through rows of angle in rad, opening in mm, slope in mm/rad. The spring is a straight line between two rows."""

    def __init__(self, rows):
        self.rows = rows

    def at(self, x):
        rows = self.rows
        i = next((i for i in range(len(rows) - 2) if x <= rows[i + 1][0]), len(rows) - 2)
        a, b = rows[i], rows[i + 1]
        h = b[0] - a[0]
        t = (x - a[0]) / h
        u = 1 - t
        opening = u * u * ((1 + 2 * t) * a[1] + t * h * a[2]) + t * t * ((3 - 2 * t) * b[1] - u * h * b[2])
        slope = 6 * t * u * (b[1] - a[1]) / h + u * (1 - 3 * t) * a[2] + t * (3 * t - 2) * b[2]
        return opening, slope, a[3] + (b[3] - a[3]) * t


def smooth(rows):
    """The CAD rounds the opening to 0.001 mm. At the flat end of the cam that is enough to make the curve run back by some microns between two rows,
    and the firmware refuses a curve that runs back. A slope of less than 3 times the way between two rows cannot do that. Only tiny corrections:
    problems() tells when more is wrong."""
    ways = [2.9 * (b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:])]
    out = []
    for i, r in enumerate(rows):
        most = min(ways[max(i - 1, 0):i + 1])
        out.append((r[0], r[1], most if 0 < r[2] - most < AIM[1] * max(q[2] for q in rows) else r[2], r[3]))
    return out


def backwards(rows):
    """rad where the fingers would run back between two rows, None = nowhere. Gearing::good() refuses such a table."""
    fit = Curve(rows)
    return next((a[0] + (b[0] - a[0]) * i / 40 for a, b in zip(rows, rows[1:]) for i in range(40) if fit.at(a[0] + (b[0] - a[0]) * i / 40)[1] <= 0), None)


def misses(true, rows, steps=12):
    """Largest errors of opening, slope and spring if only these rows are kept."""
    fit, worst = Curve(rows), [0.0, 0.0, 0.0]
    for a, b in zip(true.rows, true.rows[1:]):
        if a[0] < rows[0][0] - 1e-9 or b[0] > rows[-1][0] + 1e-9:
            continue
        for i in range(steps + 1):
            x = a[0] + (b[0] - a[0]) * i / steps
            worst = [max(w, abs(p - q)) for w, p, q in zip(worst, true.at(x), fit.at(x))]
    return worst


def thin(true):
    """As few of the rows as possible: from each one as far as a single cubic is good enough."""
    rows, steepest = true.rows, max(r[2] for r in true.rows)
    aim = AIM[0], AIM[1] * steepest, AIM[2]
    kept, i = [rows[0]], 0
    while i < len(rows) - 1:
        far = i + 1
        for j in range(i + 2, len(rows)):
            if all(e <= a for e, a in zip(misses(Curve(rows[i:j + 1]), [rows[i], rows[j]]), aim)) and backwards([rows[i], rows[j]]) is None:
                far = j
        kept.append(rows[far])
        i = far
    return kept


def between(pairs, x):
    if x <= pairs[0][0]:
        return pairs[0][1]
    for (a, p), (b, q) in zip(pairs, pairs[1:]):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return pairs[-1][1]


def limits(m):
    """Both torque limits at the same openings, without rows that lie on a straight line."""
    close, open_ = m['torque_limit'], m.get('torque_limit_opening', m['torque_limit'])
    # One finger alone may meet something at any time. Closing, the springs of both fingers push on it too. Opening, they pull it back.
    weak, n = m.get('torque_limit_one_printed_finger', [[0, math.inf]]), near(m)
    # The lower limit in front of the stops, towards them. The last row of it ends the slow bit, from there the limit rises to the next row.
    shut, wide = n['closed_mm'], math.inf if n['open_mm'] is None else n['open_mm']
    rows = [(x, min(between(close, x), between(weak, x), n['Nm_closed'] if x <= shut else math.inf), min(between(open_, x), n['Nm_open'] if x >= wide else math.inf))
            for x in sorted({p[0] for q in (close, open_, weak) for p in q} | {shut} | {wide} - {math.inf})]
    i = 1
    while i < len(rows) - 1:
        a, b, c = rows[i - 1:i + 2]
        t = (b[0] - a[0]) / (c[0] - a[0])
        if all(abs(a[k] + (c[k] - a[k]) * t - b[k]) < 1e-6 for k in (1, 2)):
            del rows[i]
        else:
            i += 1
    return rows


def near(m):
    """The rule for the last bit before both stops. The two files name it differently: OLGA Link counts its open end in degrees."""
    n = m.get('near_the_stops') or {}

    def first(*names):
        value = next((n[k] for k in names if n.get(k) is not None), None)
        if value is None:
            sys.exit(f'{m["gripper"]}: near_the_stops in the motion file has no {" or ".join(names)}. Without this rule the fingers would hit their stops at full '
                     'speed. Write the file again with calc.py --json, or see near() in make_grippers.py if the name has changed')
        return float(value)
    turned = n.get('before_groove_end_deg')
    return dict(mm=first('before_closed_mm', 'mm'), closed_mm=m['opening'][0] + first('before_closed_mm', 'mm'), degrees=turned, open_mm=None if turned is not None else m['opening'][1] - first('mm'),
                rpm=first('max_rpm', 'rpm'), homing_rpm=first('homing_rpm'), Nm_closed=first('max_Nm_closed', 'max_Nm', 'Nm'),
                Nm_open=first('max_Nm_open_end', 'max_Nm_open', 'max_Nm', 'Nm'))


def heat(m):
    """For ever, N m. Warm at power on, N m. Time constant, s: the slowest warming that every pair in "short" still allows."""
    h = m['heat']
    ever = h['for_ever_Nm']
    warm = h.get('short_after_Nm', 0.8 * ever)         # the short times count on top of a motor that is warm from this torque
    most = max(q[1] for k in ('torque_limit', 'torque_limit_opening') for q in m.get(k, []))       # the firmware never gives more
    times = [t / math.log((n * n - warm * warm) / (n * n - ever * ever)) for n, t in h['short'] if ever < n <= most + 1e-6]
    return ever, warm, min(times) if times else 1200.0


class Mechanics:
    def __init__(self, name, path):
        self.name, m = name, json.loads(Path(path).read_text(encoding='utf-8'))
        self.m, self.path = m, Path(path)
        assert m['gripper'] == name.lower(), f'{path} is not about the {name.lower()} gripper'
        columns = [m['curve_columns'].index(c) for c in ('motor_deg', 'opening_mm', 'opening_mm_per_rad', 'spring_N')]
        self.true = Curve([(math.radians(r[columns[0]]), *(float(r[c]) for c in columns[1:])) for r in m['curve']])
        rows = self.true.rows = smooth(self.true.rows)
        for a, b in zip(rows, rows[1:]):
            assert a[0] < b[0] and a[1] < b[1] and a[2] > 0 and b[2] >= 0 and a[3] >= 0, f'{name}: the curve must rise, see {a} and {b}'
        assert abs(rows[-1][1] - m['opening'][1]) < 1e-6, f'{name}: the curve must end at {m["opening"][1]} mm'
        self.rows = thin(self.true)
        self.error = misses(self.true, self.rows)
        # Every second row of the motion file against the ones in between: 16 times the error between its own rows
        self.own = misses(self.true, rows[::2] if len(rows) % 2 else rows[:-1:2])[0] / 16
        self.stops = [math.radians(m['stops'][k]) for k in ('closed_deg', 'open_deg')]
        park = m.get('park')
        self.park = [math.radians(park.get(k, park['motor_deg'])) for k in ('from_deg', 'motor_deg', 'to_deg')] if park else [0.0] * 3
        self.fingers = m.get('fingers', 2)
        assert self.fingers in (2, 3), f'{name}: the firmware knows hands with two or three fingers, not {self.fingers}'
        self.pairs = self.fingers / 2            # torque of all fingers = force of one x slope / 1000 x pairs, as Gearing::pairs()
        self.meet = round(self.true.at(0.0)[0], 2) + 0.0
        assert abs(self.meet - m['opening'][0]) < 0.06, f'{name}: at motor angle 0 the opening is {self.meet} mm, but the file says it closes to {m["opening"][0]}'
        top = m.get('speed_limit', {}).get('plan_rpm')
        self.top = top * math.pi / 30 if top else 1000.0
        # A hand whose teeth may break if it snaps shut waits only a little open, rounded down to whole mm, as park() of the PC programs
        self.wait_empty = (m['opening'][0] + m['wait_above_part_mm']) // 1 if 'wait_above_part_mm' in m else WAIT_EMPTY
        self.stiff = m.get('finger_with_pad_N_mm', STIFF)
        by, self.peak = PEAK.get(name, PEAK_ELSE)
        assert by == self.stiff, f'{name}: fingers of {self.stiff:g} N/mm in the motion file, but the contact peak in PEAK was worked out with {by:g}. Do that again'
        self.limits, self.heat = limits(m), heat(m)
        self.push = min(HOME_PUSH, *(q[k] for q in self.limits for k in (1, 2)))
        while self.push > HOME_LEAST and any(a > b + 1e-6 for _, a, b in self.homing()):
            self.push = round(self.push - 0.01, 3)
        self.full, n = m['opening'][1], near(m)
        self.near = (n['closed_mm'], self.stops[1] - math.radians(n['degrees']) if n['open_mm'] is None else self.angle(n['open_mm']),
                     n['rpm'] * math.pi / 30, n['homing_rpm'] * math.pi / 30)
        ends = [(q[0], q[2]) for q in self.limits if n['open_mm'] is None and q[0] >= self.full]
        assert all(v <= n['Nm_open'] for _, v in ends), f'{name}: the limit at the open end is higher than near_the_stops allows'
        self.most = m.get('grip', {}).get('max_N', 100.0)
        self.hold = [tuple(q) for q in m.get('grip', {}).get('long_N', [])]
        assert self.hold, f'{name}: the motion file has no grip.long_N, the force that one finger may hold for hours. Write it again with calc.py --json'
        assert all(a[0] < b[0] for a, b in zip(self.hold, self.hold[1:])), f'{name}: grip.long_N must rise in mm'          # it may be less than the springs: the motor holds them back
        self.mass = 0.0 if m['moving_mass_g'].get('in_output_inertia') else m['moving_mass_g']['each_finger_side'] / 1000
        self.inertia = m.get('output_inertia_kgm2', ROTOR)
        assert isinstance(m.get('opens_clockwise'), bool), f'{name}: the motion file has no opens_clockwise, true or false: how the turning face of the motor turns when the hand opens, as you look at it. Write it again with calc.py --json'
        self.direction = 1 if m['opens_clockwise'] else -1
        self.source = m['source'] if m.get('source', '').startswith('STAND-IN') else f'mechanical/{name.lower()}/motion.json'

    def homing(self):
        """opening, N m that homing may push open with there, N m that the motion file allows there. Homing does not know the place yet, only
        what the springs take: the same rule as Controller::limitNow()."""
        for r in self.true.rows:
            pull = 1.02 * r[3] * r[2] / 1000 * self.pairs
            yield r[1], min(1.1 * pull + self.push, max(self.push, 2.2 * pull)), between([(q[0], q[2]) for q in self.limits], r[1])

    def wait(self):
        """mm: up to here the motor can hold the springs for ever, friction not counted, as Controller::waitOpening()."""
        x = 0.0
        while x < self.full and self.pull(x) <= self.heat[0]:
            x += 0.5
        return x

    def angle(self, opening):
        low, high = self.true.rows[0][0], self.true.rows[-1][0]
        for _ in range(50):
            x = (low + high) / 2
            low, high = (x, high) if self.true.at(x)[0] < opening else (low, x)
        return x

    def pull(self, opening):
        x = self.angle(opening)
        return self.true.at(x)[1] * self.true.at(x)[2] / 1000 * self.pairs

    def grip_for_ever(self, opening):
        """N on each finger for hours, the smallest of three: springs and what the motor may give all the time, what the plastic takes, and what the
        motor can build up against friction. Less than the springs alone: the motor holds them back. The same sum as grip_for_ever() in
        software/host/cobot_gripper/geometry.py."""
        limit, loss = between([(q[0], q[1]) for q in self.limits], opening), self.m['loss']
        spring = between([(r[1], r[3]) for r in self.true.rows], opening)
        newton = spring / self.pull(opening)               # N on each finger for 1 N m of the motor
        return min(self.most, between(self.hold, opening), spring + loss['efficiency'] * min(self.heat[0], limit) * newton,
                   loss['efficiency'] * (spring + max(limit - loss['drag_Nm'], 0) * newton))

    def turn(self):
        return self.stops[1] - self.stops[0]

    def problems(self):
        out = []
        if self.error[0] > MOST_ERROR:
            out.append(f'table error {self.error[0]:.3f} mm, allowed are {MOST_ERROR}')
        gripper = json.loads(REGISTERS.read_text(encoding='utf-8'))['gripper']
        stroke = gripper.get('stroke_mm_' + self.name.lower(), gripper['stroke_mm'])
        if abs(self.full - stroke) > 0.05:
            out.append(f'fully open is {self.full:g} mm in the motion file, but {stroke} mm for every robot program (stroke_mm in registers.json). Told to open '
                       'fully, OLGA Link would miss its parking place. End the curve at that opening')
        if math.degrees(self.turn()) > MOST_TURN:
            out.append(f'more than {MOST_TURN:g} deg from stop to stop. After power on the motor could not tell where the fingers are')
        curve = math.degrees(self.rows[-1][0] - self.rows[0][0])
        if curve > MOST_CURVE:
            out.append(f'the curve is {curve:.1f} deg long, the firmware takes at most {MOST_CURVE:.1f}: more does not fit in one turn of the motor with room to spare')
        for rows, what in ((self.true.rows, 'the motion file'), (self.rows, 'the table of the firmware')):
            back = backwards(rows)
            if back is not None:
                out.append(f'in {what} the fingers would run back at {math.degrees(back):.1f} deg: opening and slope of the rows there do not fit together')
        if any(self.park) and not self.true.rows[-1][0] - 1e-6 <= self.park[0] <= self.park[1] <= self.park[2] <= self.stops[1]:
            out.append('the parking place must lie between the end of the curve and the open stop')
        if any(self.park) != (self.true.rows[-1][2] < 1e-6):
            out.append('a parking place needs a curve that ends flat, and the other way round')
        for x, slope, spring in ((r[0], r[2], r[3]) for r in self.true.rows):
            o = self.true.at(x)[0]
            pull, most = spring * slope / 1000 * self.pairs, between([(q[0], q[2]) for q in self.limits], o)
            if pull * 1.05 + 0.02 > most:
                out.append(f'at {o:.1f} mm the springs pull with {pull:.2f} N m, but the motor may only give {most:.2f} N m: it could not hold the hand open')
        told = self.m.get('wait_opening_mm')
        if told is not None and abs(told - self.wait()) > 3:
            out.append(f'the file says it may wait for ever at {told:g} mm, its springs and its heat numbers say {self.wait():.0f} mm')
        out += [f'homing could push with {push:.2f} N m at {x:.1f} mm, allowed are {most:.2f}' for x, push, most in self.homing() if push > most + 1e-6]
        return out

    def about(self):
        slopes, springs = [r[2] for r in self.true.rows], [r[3] for r in self.true.rows]
        parks = f'parks at {math.degrees(self.park[1]):.1f} deg' if any(self.park) else 'does not park'
        return (f'{math.degrees(self.stops[0]):.1f} to {math.degrees(self.stops[1]):.1f} deg from stop to stop, at most {max(slopes):.1f} mm/rad, '
                f'springs {springs[0]:.1f} N closed and {springs[-1]:.1f} N open, {parks}')


def f(x, n=4):
    return f'{x:.{n}f}f'


def firmware(both):
    out = ['// Written by tools/make_grippers.py from the motion files of the CAD. Do not edit. Calculated, nothing was measured.', '#pragma once', '#include "controller.h"',
           '', 'namespace grip {', '']
    for g in both:
        n = g.name
        ever, warm, time = g.heat
        out += [f'// ---- {g.source}: {g.about()}', f'// Largest error of the table: {g.error[0]:.4f} mm and {g.error[1]:.3f} mm/rad.',
                f'constexpr Row {n}_ROWS[] = {{                  // rad, mm, mm/rad, N',
                ',\n'.join('    {%.6ff, %.4ff, %.4ff, %.2ff}' % tuple(q) for q in g.rows) + '};',
                f'constexpr Limit {n}_LIMITS[] = {{              // mm, N m closing, N m opening',
                ',\n'.join('    {%.1ff, %.3ff, %.3ff}' % tuple(q) for q in g.limits) + '};',
                f'constexpr Hold {n}_HOLDS[] = {{                // mm, N on one finger for hours',
                ',\n'.join('    {%.1ff, %.1ff}' % q for q in g.hold) + '};',
                f'constexpr Gripper {n}{{',
                f'    "{n.lower()}", Gearing({n}_ROWS, {len(g.rows)}, {f(g.m["loss"]["efficiency"], 3)}, {g.fingers}), {n}_LIMITS, {len(g.limits)}, {n}_HOLDS, {len(g.hold)},',
                f'    {f(g.stops[0], 5)}, {f(g.stops[1], 5)},'.ljust(48) + '// rad, the rubber stops',
                f'    {f(g.park[0], 5)}, {f(g.park[1], 5)}, {f(g.park[2], 5)},'.ljust(48) + '// rad, parking place: from, middle, to. All 0 = does not park',
                f'    {f(g.most, 1)},'.ljust(48) + '// N that it may grip with',
                f'    {f(g.near[0], 1)}, {f(g.near[1], 4)}, {f(g.near[2], 3)}, {f(g.near[3], 3)},'.ljust(48) + '// mm and rad: from here on slowly to the stops. rad/s there, rad/s of homing',
                f'    {f(g.inertia, 6)}, {f(g.mass, 3)}, {f(g.m["loss"]["drag_Nm"], 3)},'.ljust(48) + '// kg m2, kg of one finger, N m of friction',
                f'    {f(g.push, 3)},'.ljust(48) + '// N m that homing may push against a stop',
                f'    {f(ever, 3)}, {f(warm, 3)}, {f(time, 0)[:-1]}.0f,'.ljust(48) + '// N m for ever, N m that it is warm from at power on, s',
                f'    {g.direction}.0f,'.ljust(48) + '// 1 = opens while the face of the motor turns clockwise, as you look at it. -1 = counterclockwise',
                f'    {f(g.meet, 2)}, {f(g.top, 2)}, {f(g.wait_empty, 1)},'.ljust(48) + '// mm where the pads meet, rad/s that no move goes above, mm where the empty hand waits after homing',
                f'    {f(g.stiff, 1)}, {f(g.peak, 2)}}};'.ljust(48) + '// N/mm of a finger with its pad, N per mm/s of the contact peak', '']
    return '\n'.join(out + ['}  // namespace grip', ''])


def plant(both):
    out = ['// Written by tools/make_grippers.py from the motion files of the CAD. Do not edit. Calculated, nothing was measured.',
           '// The "real" gripper of the simulation: every row of the motion file, more than the firmware knows.', '#pragma once', '', 'namespace sim {', '',
           'struct RealRow { double angle, opening, slope, spring; };             // rad, mm, mm/rad, N', 'struct RealLimit { double opening, close, open; };                    // mm, N m, N m',
           'struct Mechanics {', '  const RealRow* rows;', '  int count;', '  const RealLimit* limits;', '  int limitCount;',
           '  double stopClosed, stopOpen, parkFrom, parkAt, parkTo;              // rad', '  double openingSoft, efficiency, drag, inertia, fingerMass;          // mm, 1, N m, kg m2, kg', '  int fingers;', '  double meetAt, fingerStiffness;                                     // mm, N/mm', '};', '']
    for g in both:
        n = g.name
        out += [f'// {g.source}', f'constexpr RealRow {n}_CURVE[] = {{', ',\n'.join('    {%.6f, %.4f, %.4f, %.3f}' % tuple(r) for r in g.true.rows) + '};',
                f'constexpr RealLimit {n}_MOST[] = {{', ',\n'.join('    {%.1f, %.3f, %.3f}' % tuple(r) for r in g.limits) + '};',
                f'constexpr Mechanics {n}{{{n}_CURVE, {len(g.true.rows)}, {n}_MOST, {len(g.limits)}, ' + ', '.join(f'{x:.5f}' for x in (*g.stops, *g.park))
                + f', {g.m["opening_soft"]:.2f}, {g.m["loss"]["efficiency"]:.3f}, {g.m["loss"]["drag_Nm"]:.3f}, {g.inertia:.6f}, {g.mass:.3f}, {g.fingers}, {g.meet:.2f}, {g.stiff:.1f}}};', '']
    return '\n'.join(out + ['}  // namespace sim', ''])


def page(both, old):
    """CONTROL.md with a fresh table of both drives."""
    def openings(g, value):
        return ', '.join(value(g, x) for x in (g.meet, 70, 130, g.full))

    def closing(g, x):
        return f'{between([(q[0], q[1]) for q in g.limits], x):.2f}'

    def spring(g, x):
        return f'{between([(r[1], r[3]) for r in g.true.rows], x):.0f}'

    def lasts(g):
        ever, warm, time = g.heat
        most = max(q[1] for q in g.limits)
        if most <= ever:
            return f'{ever:g} N m, more than it may close with'
        return f'{ever:g} N m. From warm {most:g} N m for {time * math.log((most ** 2 - warm ** 2) / (most ** 2 - ever ** 2)):.0f} s. Time constant {time / 60:.0f} min'
    lines = [
        ('Motor turn from closed to fully open', lambda g: f'{math.degrees(g.true.rows[-1][0]):.0f} deg'),
        ('From stop to stop', lambda g: f'{math.degrees(g.turn()):.0f} deg'),
        ('Rows in the firmware, largest error', lambda g: f'{len(g.rows)}, {g.error[0]:.3f} mm'),
        ('Opening for one rad of the motor', lambda g: f'{min(r[2] for r in g.true.rows if r[1] < 125):.0f} to {max(r[2] for r in g.true.rows):.0f} mm, 0 at the end' if any(g.park)
         else f'{min(r[2] for r in g.true.rows):.0f} to {max(r[2] for r in g.true.rows):.0f} mm' if max(r[2] for r in g.true.rows) > 1.05 * min(r[2] for r in g.true.rows) else f'{max(r[2] for r in g.true.rows):.0f} mm'),
        ('Springs closed, at 70, 130 mm and fully open, each finger', lambda g: openings(g, spring) + ' N'),
        ('Motor may close with, closed, at 70, 130 mm and fully open', lambda g: openings(g, closing) + ' N m'),
        ('Slowly near the stops', lambda g: f'closed: the last {near(g.m)["mm"]:g} mm, open: ' + (f'the last {near(g.m)["degrees"]:g} deg' if near(g.m)['degrees'] else f'the last {near(g.m)["mm"]:g} mm')
         + f'. At most {g.near[2] * 30 / math.pi:g} rpm, homing {g.near[3] * 30 / math.pi:g} rpm'),
        ('Motor may stand for ever', lasts),
        ('Grip for hours, each finger, parts of 10, 40, 80, 120 mm and the widest', lambda g: ', '.join(f'{g.grip_for_ever(x):.0f}' for x in (10, 40, 80, 120, g.full)) + ' N'),
        ('Holding it fully open takes', lambda g: 'nothing, it parks' if any(g.park) else f'{g.pull(g.full):.2f} N m without friction'),
        ('The motor stays cool while it waits', lambda g: f'up to about {g.wait():.0f} mm' + (', or parked at 140 mm' if any(g.park) else '')),
        ('After homing it stands at', lambda g: f'{g.full:g} mm, parked' if any(g.park) else f'about {min(g.wait_empty, g.wait()):.0f} mm'),
    ]
    table = '\n'.join(['| | ' + ' | '.join(g.m['name'] for g in both) + ' |', '|---' * (len(both) + 1) + '|', *(f'| {name} | ' + ' | '.join(value(g) for g in both) + ' |' for name, value in lines)])
    begin, end = '<!-- drives -->\n', '<!-- /drives -->'
    if old.count(begin) != 1 or old.count(end) != 1:
        sys.exit('CONTROL.md needs the markers <!-- drives --> and <!-- /drives --> once')
    return old[:old.index(begin) + len(begin)] + table + '\n' + old[old.index(end):]


def read(args=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--check', action='store_true')
    p.add_argument('--link', default=MECH / 'link' / 'motion.json')
    p.add_argument('--rail', default=MECH / 'rail' / 'motion.json')
    p.add_argument('--iris', default=MECH / 'iris' / 'motion.json')
    a = p.parse_args(args)
    for path in (a.link, a.rail, a.iris):
        if not Path(path).exists():
            sys.exit(f'{path} is not there. The calc.py beside it writes it: python calc.py --json')
    return a, [Mechanics('RAIL', a.rail), Mechanics('LINK', a.link), Mechanics('IRIS', a.iris)]


def main():
    a, both = read()
    bad = False
    for g in both:
        ever, warm, time = g.heat
        print(f'{g.name}: {g.source}: {g.about()}')
        print(f'  {len(g.rows)} rows of {len(g.true.rows)}, errors {g.error[0]:.4f} mm, {g.error[1]:.3f} mm/rad, {g.error[2]:.2f} N. Between the rows of the motion file itself about {g.own:.4f} mm')
        print(f'  heat: {ever:g} N m for ever, time constant {time / 60:.0f} minutes, warm from {warm:g} N m at power on. May stand open for ever: up to {g.wait():.0f} mm'
              + (', or parked' if any(g.park) else ''))
        for text in g.problems():
            bad = True
            print(f'  ERROR: {text}')
    if bad:
        return 1
    files = {FIRMWARE: firmware(both), PLANT: plant(both), PAGE: page(both, PAGE.read_text(encoding='utf-8'))}
    old = [p.name for p, text in files.items() if not p.exists() or p.read_text(encoding='utf-8') != text]
    if a.check:
        print(f'out of date: {", ".join(old)}' if old else 'up to date')
        return 1 if old else 0
    for p, text in files.items():
        if p.name in old:                                # the others keep their date: the result pages compare it with the date of a result
            p.write_text(text, encoding='utf-8', newline='\n')
    print('written' if old else 'nothing has changed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
