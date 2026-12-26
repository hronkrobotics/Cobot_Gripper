"""Reads lengths, mass and springs of both grippers out of the CAD and writes them wherever the programs of the PC and the robots need them.

    python make_geometry.py              after every CAD change. Seconds, or some minutes if many parts are new
    python make_geometry.py --no-cad     leaves the CAD alone: keeps tip height and mass, reads the motion files, writes the texts again
    python make_geometry.py --check      changes nothing, exit code 1 if something is out of date. Also with --no-cad

Writes cobot_gripper/geometry_data.py and the blocks between "numbers" and "end of numbers" in the robot scripts and READMEs.
    tip height, mass, center of mass     mechanical/<gripper>/table.py, for each kind of finger in mechanical/common/fingers.py
    speed of fingers that close alone    dev/tests/expected.json, into numbers_closing.json. dev/tools/text_numbers.py writes it into the pages
    springs, limits, heat, parking       mechanical/<gripper>/motion.json, read by firmware_ak/tools/make_grippers.py like the firmware does
The movement of the tips over the opening comes from motion.json too, by way of software/registers/gen.py. Here it is compared with the CAD.
Can the CAD of a gripper not be read, its old numbers stay, this program says so and ends with exit code 1.
"""
import json
import pprint
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MECH = ROOT / 'mechanical'
DATA = HERE / 'cobot_gripper/geometry_data.py'
CLOSING = HERE / 'numbers_closing.json'
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

KINDS = 'rail', 'link'
FINGERS = {'62': ('hard', 62), '80': ('hard', 80), 'soft': ('soft', 62)}      # name for the programs: finger of mechanical/common/fingers.py
STANDARD = '62'
MIDDLE = 70                          # opening for the center of mass
CR3 = 3.0, 80                        # kg and mm in front of the flange, from the Dobot CR3 hardware manual
G = 9.81


def from_cad(kind):
    """Numbers of the CAD table for every kind of finger, and the height of the finger seat over the opening."""
    for folder in ('common', 'cadkit'):
        sys.path.insert(0, str(MECH / folder))
    from asm import Asm
    from fingers import finger_parts
    a = Asm(kind)
    seat = {o: a.T.groups(o)['finR'][0][2] for o in range(0, 141, 20)}
    own = {n for n in finger_parts(*FINGERS[STANDARD])[0]}
    rest = [c for c in a.T.CH if not (c[0] in ('finR', 'finL') and c[1] in own)]
    if len(a.T.CH) - len(rest) != len(finger_parts(*FINGERS[STANDARD])[1]):
        raise SystemExit(f'the {kind} table does not hold one pair of {STANDARD} fingers')
    fingers = {}
    for name, which in FINGERS.items():
        parts, places, _ = finger_parts(*which)
        a.T.PARTS.update({n: p for n, p in parts.items() if n not in a.T.PARTS})
        a.T.CH = rest + places
        length = max(float(a.mesh(n)[0][:, 2].max()) for g, n, f, _ in places if g == 'finR' and parts[n]['kind'] == 'printed')
        grams, com = a.mass(MIDDLE)['TOTAL']
        fingers[name] = dict(tip=round(seat[0] + length, 1), mass=round(grams / 1000, 2), com=tuple(round(float(v), 1) + 0.0 for v in com))
    return fingers, {o: round(z - seat[0], 3) for o, z in seat.items()}


def drives():
    """Springs, limits and heat of both, through the reader that also writes the tables of the firmware."""
    sys.path.insert(0, str(HERE.parent / 'firmware_ak/tools'))
    from make_grippers import read
    out = {}
    for g in read([])[1]:
        ever, warm, time = g.heat
        out[g.name.lower()] = dict(
            curve=[(round(o, 2), round(slope, 2), round(spring, 2)) for _, o, slope, spring in g.true.rows], limits=g.limits,
            efficiency=g.m['loss']['efficiency'], drag=g.m['loss']['drag_Nm'], most=g.most, ever=ever, warm=round(warm, 3), time=round(time), parks=any(g.park),
            hold=g.hold, motor_to=g.m.get('grip', {}).get('motor_grips_up_to_mm', g.full), wait=float(min(g.m.get('wait_opening_mm', g.full), g.wait() // 1)))      # never more than `status` of the gripper says
    return out


def read_cad(old):
    """Both grippers. Returns (numbers, everything was read)."""
    sys.path.insert(0, str(HERE.parent / 'registers'))
    import gripper_registers as reg                                # not from the package, which may not start before its numbers are new
    out, good = {}, True
    for kind in KINDS:                                             # a new process for each, both tables use the same module names
        run = subprocess.run([sys.executable, __file__, '--one', kind], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
        if run.returncode:
            print(f'{kind}: THE CAD CANNOT BE READ, its old numbers stay: ' + (run.stderr.strip().splitlines() or ['no reason given'])[-1])
            out[kind], good = old[kind], False
            continue
        fingers, shift = eval(run.stdout.splitlines()[-1])
        out[kind] = dict(source=f'mechanical/{kind}/table.py', fingers=fingers)
        n, motion = fingers[STANDARD], json.loads((MECH / kind / 'motion.json').read_text(encoding='utf-8'))
        print(f'{kind}: tip {n["tip"]} mm, {n["mass"]} kg, center of mass {n["com"]} mm with {STANDARD} mm fingers')
        for mm, real in shift.items():
            told = reg.tip_shift(reg.GripperType[kind.upper()], mm)
            if abs(real - told) > 0.15:
                good = False
                print(f'  THE CAD AND motion.json DO NOT FIT: tips at {mm} mm opening {real:+.1f} mm in the CAD, {told:+.1f} in the registers')
        if abs(motion['tip_height_closed'] - n['tip']) > 0.15:
            good = False
            print(f'  THE CAD AND motion.json DO NOT FIT: closed tips at {n["tip"]} mm in the CAD, {motion["tip_height_closed"]} in motion.json')
    return out, good


def data_text(numbers, drive):
    return ('"""Written by make_geometry.py, do not edit. Calculated from the CAD, not measured."""\n\n'
            '# tip: robot flange to fingertip when closed, com: center of mass from the middle of the flange face, half open, mm. mass: kg\n'
            f'NUMBERS = {pprint.pformat(numbers, width=140, sort_dicts=False)}\n\n'
            '# curve: opening mm, mm for one rad of the motor, spring N on each finger. limits: opening mm, N m closing, N m opening\n'
            '# drag, ever, warm: N m. most: N. time: s. wait: mm\n'
            f'DRIVE = {pprint.pformat(drive, width=140, sort_dicts=False, compact=True)}\n')


# ---- texts
def markdown():
    """Load data and tool center for the robot."""
    from cobot_gripper import geometry as geo
    out = ['| Enter | ' + ' | '.join(f'{k.capitalize()}, {finger_name(f)}' for k in KINDS for f in FINGERS) + ' |', '|---' * (len(KINDS) * len(FINGERS) + 1) + '|']
    n = [geo.numbers(k, f) for k in KINDS for f in FINGERS]
    out += ['| Mass, kg | ' + ' | '.join(f'{q["mass"]:.2f}' for q in n) + ' |']
    out += [f'| Center of mass {axis}, mm | ' + ' | '.join(f'{q["com"][i] + 0.0:.0f}'.replace('-0', '0') for q in n) + ' |' for i, axis in enumerate('XYZ')]
    out += [f'| Tool center {name} | ' + ' | '.join([value] * len(n)) + ' |' for name, value in (('X, Y, mm', '0, 0'), ('Rx, Ry, Rz', '0, 0, 0'))]
    steps = range(0, geo.reg.STROKE + 1, 20)
    out += ['', '| Opening, mm | ' + ' | '.join(map(str, steps)) + ' |', '|---' * (len(steps) + 1) + '|']
    out += [f'| Tool center Z, {k}, {finger_name(f)}, mm | ' + ' | '.join(f'{geo.tip_height(k, mm, f):.1f}' for mm in steps) + ' |' for k in KINDS for f in ('62', '80')]
    out += ['', geo.tip_words('link'), '', 'Calculated from ' + ' and '.join(f'`{geo.numbers(k)["source"]}`' for k in KINDS) + ', not measured. Weigh yours.']
    return '\n'.join(out)


def finger_name(finger):
    return 'soft fingers' if finger == 'soft' else f'{finger} mm fingers'


def heaviest():
    """The heaviest part on a CR3, both ways to read its manual."""
    from cobot_gripper.geometry import heaviest_part, numbers
    kg, reach = CR3

    def row(k, f):
        mild, strict = (int(heaviest_part(k, kg, reach, f, strict=s) * 20 + 1e-6) / 20 for s in (False, True))
        return f'| {k.capitalize()}, {finger_name(f)} | {numbers(k, f)["com"][2]:.0f} mm | {mild:.2f} kg | ' + (f'{strict:.2f} kg |' if strict else 'none |')
    return '\n'.join([
        f'The CR3 manual allows {kg:g} kg with the center of mass up to {reach} mm in front of the flange and 60 mm beside it. It says nothing about a longer but lighter tool. '
        f'We compare the bending moment: {kg:g} kg at {reach} mm is {kg * G * reach / 1000:.2f} N m. **That is our own reading, not a promise of Dobot.** '
        'The strict reading takes the 80 mm for every load.', '',
        '| Gripper | Its own center of mass | Heaviest part, by bending moment | Heaviest part, strict reading |', '|---|---|---|---|',
        *(row(k, f) for k in KINDS for f in FINGERS), '',
        'This is a part held at the fingertips with the gripper level, the worst case. Calculated, not tried. Gripper and part together must stay '
        f'below {kg:g} kg in every position. Ask Dobot before you go to the limit.'])


def holding():
    """How hard it grips, and how long."""
    from cobot_gripper import geometry as geo
    far = min(geo.drive(k).motor_to for k in KINDS)
    steps = sorted({*range(0, geo.reg.STROKE + 1, 20), 130, int(far)})
    out = ['| Part between the pads, mm | ' + ' | '.join(map(str, steps)) + ' |', '|---' * (len(steps) + 1) + '|']
    for k in KINDS:
        d = geo.drive(k)
        for name, value in (('springs alone, 24 V off', d.spring), ('for hours', d.grip_for_ever), ('for a short time', lambda mm, d=d: d.possible_force(mm) if mm <= d.motor_to else d.spring(mm))):
            out.append(f'| {k.capitalize()}, {name}, N | ' + ' | '.join(f'{value(mm):.0f}' for mm in steps) + ' |')
    safe = min(geo.drive(k).grip_for_ever(mm) for k in KINDS for mm in range(int(far) + 1)) // 5 * 5
    return '\n'.join([*out, '', f'Force on each finger. Calculated from the motion files, not measured. **{safe:.0f} N can stay for hours with every part up to {far:g} mm.** '
                                f'With a part of more than {far:g} mm count only on the springs of OLGA Link: at the first touch its motor can add almost nothing there.'])


def waiting():
    """Where an open hand may wait."""
    from cobot_gripper import geometry as geo
    rail, link = geo.drive('rail'), geo.drive('link')
    return (f'- **OLGA Rail** holds itself open with the motor. Let it wait at {rail.wait:g} mm or less, there it never gets too warm. Go to 140 mm only for the moment you need it.\n'
            f'- **OLGA Link** parks when it is told to open to 140 mm. The motor then lets go, and the hand may stay open as long as you like. Not parked it may wait at {link.wait:g} mm or less.')


def lua():
    from cobot_gripper import gripper_registers as reg
    from cobot_gripper.geometry import drive
    tips, wait = ', '.join(f'{t:g}' for t in reg.TIP_SHIFT_LINK), f'{drive("rail").wait:g}'
    return (f'GRIPPER_ID = {reg.SLAVE_ID}                 -- Modbus slave id\n'
            f'GRIPPER_COMMAND, GRIPPER_MOVE, GRIPPER_STATUS = {reg.COMMAND}, {reg.MOVE}, {reg.STATUS}      -- first registers\n'
            f'GRIPPER_DETAIL, GRIPPER_FLAGS, GRIPPER_TYPE = {reg.DETAIL.address}, {reg.HOLDING.address}, {reg.GRIPPER_TYPE.address}\n'
            f'GRIPPER_RESERVE = {reg.RESERVE}         -- heat used in %, waiting opening 0.1 mm, possible force 0.1 N, current of the brake 0.01 A\n'
            f'GRIPPER_WAIT = {wait}              -- mm, Rail may wait for ever up to here. Link waits parked at {reg.STROKE}\n'
            f'GRIPPER_TIPS = {{{tips}}}      -- Link, mm, every {reg.TIP_STEP} mm of opening. Below 0 = nearer to the robot')


def urscript():
    from cobot_gripper import gripper_registers as reg
    from cobot_gripper.geometry import drive
    tips, wait = ', '.join(f'{t:.1f}' for t in reg.TIP_SHIFT_LINK), f'{drive("rail").wait:.1f}'
    return (f'global gripper_id = {reg.SLAVE_ID}\nglobal gripper_command_register = {reg.COMMAND}\nglobal gripper_move_register = {reg.MOVE}\n'
            f'global gripper_status_register = {reg.STATUS}\nglobal gripper_detail_register = {reg.DETAIL.address}\nglobal gripper_flags_register = {reg.HOLDING.address}\n'
            f'global gripper_type_register = {reg.GRIPPER_TYPE.address}\n'
            f'global gripper_reserve_register = {reg.RESERVE}\nglobal gripper_wait_mm = {wait}     # mm, Rail may wait for ever up to here. Link waits parked at {reg.STROKE}\n'
            f'global gripper_tips = [{tips}]     # Link, mm, every {reg.TIP_STEP} mm of opening. Below 0 = nearer to the robot')


TEXTS = {
    'host/README.md': [waiting, holding],
    'robot/README.md': [waiting],
    'robot/dobot_cr3/README.md': [markdown, heaviest],
    'robot/ur/README.md': [markdown],
    'robot/dobot_cr3/lua/global.lua': [lua],
    'robot/ur/cobot_gripper.script': [urscript],
}
BLOCK = re.compile(r'^([^\n]*numbers, written by make_geometry\.py[^\n]*\n)(.*?)(^[^\n]*end of numbers)', re.S | re.M)


def texts(check):
    """Fill in the blocks. Returns the files that did not fit."""
    changed = []
    for name, makers in TEXTS.items():
        path = HERE.parent / name
        old = path.read_text(encoding='utf-8')
        todo = list(makers)
        new = BLOCK.sub(lambda m: f'{m[1]}{todo.pop(0)()}\n{m[3]}', old)
        if todo:
            raise SystemExit(f'{path}: {len(todo)} blocks are missing')
        if new != old:
            changed.append(name)
            if not check:
                path.write_text(new, encoding='utf-8', newline='\n')
    return changed


def closing_text():
    """numbers_closing.json: mm/s of one finger at the end when nobody holds the hand open, as calculated for test T06."""
    facts = {f['text']: f for f in json.loads((ROOT / 'dev/tests/expected.json').read_text(encoding='utf-8'))['facts'] if f['test'] == 'T06'}
    slow = next(f for text, f in facts.items() if text.startswith('All springs, brake works: speed of a finger'))
    snap = next(f for text, f in facts.items() if 'motor driver dead' in text)
    out = {}
    for kind in KINDS:
        low, high = re.fullmatch(r'(\d+) to (\d+)', slow[kind]).groups()
        out |= {f'{kind}.shut_speed_low_mm_s': [int(low), 0], f'{kind}.shut_speed_high_mm_s': [int(high), 0],
                f'{kind}.snap_speed_mm_s': [int(re.search(r'(\d+) mm/s', snap[kind])[1]), 0]}
    return '{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '\n}\n'


def main(args):
    if args[:1] == ['--one']:
        print(from_cad(args[1]))
        return 0
    if set(args) - {'--check', '--no-cad'}:
        raise SystemExit(__doc__)
    check, good, old = '--check' in args, True, {}
    exec(DATA.read_text(encoding='utf-8'), old)
    numbers = old['NUMBERS']
    if '--no-cad' not in args:
        numbers, good = read_cad(numbers)
    new, changed = data_text(numbers, drives()), []
    if new != DATA.read_text(encoding='utf-8'):
        changed.append('host/cobot_gripper/geometry_data.py')
        if not check:
            DATA.write_text(new, encoding='utf-8', newline='\n')
            for name in [m for m in sys.modules if m.startswith('cobot_gripper')]:
                del sys.modules[name]                        # read the new numbers
    changed += texts(check)
    if not CLOSING.exists() or CLOSING.read_text(encoding='utf-8') != closing_text():
        changed.append('host/numbers_closing.json')
        if not check:
            CLOSING.write_text(closing_text(), encoding='utf-8', newline='\n')
    print(*([('out of date: ' if check else 'changed: ') + ', '.join(changed)] if changed else ['everything is up to date']))
    return 0 if good and not (changed and check) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
