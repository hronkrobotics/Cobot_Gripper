"""Command line tool. Run: cobot-gripper --help"""
import argparse
import os
import sys
import time
from pathlib import Path

from . import geometry
from . import gripper_registers as reg
from .gripper import Gripper, GripperError

USB_VENDORS = (0x303A, 0x2886)      # Espressif and Seeed, the two ids a XIAO board shows
HOMING = """The fingers move at once and for 13 to 20 s: gently closed, fully open, closed until the pads meet, open again.
Nothing and no hand may be between or near them."""


def list_ports():
    from serial.tools.list_ports import comports
    return sorted(comports(), key=lambda p: p.device)


def find_port():
    found = [p.device for p in list_ports() if p.vid in USB_VENDORS]
    if len(found) == 1:
        return found[0]
    raise SystemExit('Give the port with -p, for example -p COM5. "ports" lists them, "-p sim:rail" simulates.')


def parser():
    ap = argparse.ArgumentParser(prog='cobot-gripper', description='Talk to OLGA Rail, OLGA Link or OLGA Iris.')
    ap.add_argument('-p', '--port', default=os.environ.get('COBOT_GRIPPER_PORT'),
                    help='COM5, /dev/ttyUSB0, socket://127.0.0.1:5020, sim:rail, sim:link or sim:iris. Default: $COBOT_GRIPPER_PORT, or the only XIAO board on USB')
    ap.add_argument('--id', type=int, default=reg.SLAVE_ID, help=f'Modbus slave id ({reg.SLAVE_ID})')
    sub = ap.add_subparsers(dest='cmd', required=True, metavar='command')

    def add(name, text):
        return sub.add_parser(name, help=text, description=text)
    add('ports', 'list serial ports')
    p = add('home', 'once after the assembly: find both ends and store the type')
    p.add_argument('type', choices=geometry.KINDS)
    p.add_argument('--yes', action='store_true', help='do not ask, for scripts')
    add('activate', 'after every power on. The fingers do not open')
    for name, text in (('open', 'open fully'), ('close', 'close until a part or the other pad stops the fingers'), ('move', 'move to an opening in mm')):
        p = add(name, text)
        if name == 'move':
            p.add_argument('mm', type=float, help='0 closed to 140 open, on iris 150')
        if name != 'open':
            p.add_argument('--width', type=float, default=0, metavar='MM', help='how wide the part is, if you know it. Saves time')
        p.add_argument('--speed', type=float, default=60, metavar='MM_S', help=f'of each finger, {reg.SPEED_MIN} to {reg.SPEED_MAX} (60)')
        p.add_argument('--force', type=float, default=30, metavar='N', help=f'on each finger, {reg.FORCE_MIN} to {reg.FORCE_MAX} (30)')
        p.add_argument('--log', metavar='FILE', help='write the course of the move to a CSV file')
    add('stop', 'stop the fingers. A grip stays a grip')
    p = add('park', 'bring the empty hand to where it may wait for ever. Do this before you switch the 24 V off')
    p.add_argument('--speed', type=float, default=60, metavar='MM_S', help=f'of each finger, {reg.SPEED_MIN} to {reg.SPEED_MAX} (60)')
    add('off', 'motor off. Only the springs hold a part, and open fingers close slowly. A parked link gripper stays open')
    p = add('status', 'show everything the gripper reports')
    p.add_argument('-w', '--watch', action='store_true', help='repeat until Ctrl+C')
    p = add('settings', 'show the settings, or change one while the gripper is off')
    p.add_argument('name', nargs='?')
    p.add_argument('value', nargs='?', type=float)
    p = add('tips', 'where the fingertips are, and how far a robot must move while the fingers go from one opening to another')
    p.add_argument('type', choices=geometry.KINDS)
    p.add_argument('start', nargs='?', type=float)
    p.add_argument('end', nargs='?', type=float)
    p = add('load', 'mass and center of mass for the settings of the robot, and the heaviest part on a CR3')
    p.add_argument('type', choices=geometry.KINDS)
    p.add_argument('--finger', choices=('62', '80', 'soft'), help='of rail and link: 62 or 80 mm long, or soft (62). Iris has its own')
    p.add_argument('--part', type=float, default=0, metavar='KG')
    p = add('sim', 'run a simulated gripper on a TCP port')
    p.add_argument('type', nargs='?', choices=geometry.KINDS, default='rail')
    p.add_argument('--part', type=float, metavar='MM', help='width of a part between the pads')
    p.add_argument('--not-homed', action='store_true', help='like a new gripper')
    p.add_argument('--tcp', type=int, default=5020, metavar='PORT')
    p = add('bench', 'run the open rows of a sheet from dev/tests/plan.py, write logs and a picture')
    p.add_argument('sheet')
    p = add('cycle', 'wear test: open and close on a block many times')
    p.add_argument('count', type=int)
    p = add('plot', 'draw log files')
    p.add_argument('logs', nargs='+')
    p.add_argument('--out', default='gripper_log.png')
    return ap


def main(argv=None):
    a = parser().parse_args(argv)
    try:
        if a.cmd in ('ports', 'sim', 'tips', 'load', 'plot'):
            return globals()['do_' + a.cmd](a)
        with Gripper(a.port or find_port(), **{} if (a.port or '').split(':')[0] == 'sim' else {'slave': a.id}) as g:
            return globals()['do_' + a.cmd](g, a) or 0
    except (GripperError, OSError, ValueError, OverflowError) as e:
        print('error:', e, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):              # EOFError: nobody there to answer
        print('stopped')
        return 1


# ---- without a gripper
def do_ports(_):
    ports = list_ports()
    if not ports:
        print('no serial port found. Is the USB cable plugged in, and does it carry data?')
    for p in ports:
        print(f'{p.device:14s} {p.description}' + ('  <- XIAO' if p.vid in USB_VENDORS else ''))
    return 0


def do_sim(a):
    from .sim import SimGripper, SimServer
    server = SimServer(SimGripper(a.type, part=a.part, homed=not a.not_homed), port=a.tcp)
    print(f'simulated {a.type} gripper on {server.url}, stop with Ctrl+C', flush=True)
    server.serve_forever()
    return 0


def do_tips(a):
    full = geometry.drive(a.type).full
    if a.start is not None and a.end is None:
        raise ValueError('give two openings, from and to, or none for the whole table')
    for mm in (a.start, a.end):
        if mm is not None and not 0 <= mm <= full:
            raise ValueError(f'OLGA {a.type.capitalize()} opens 0 to {full} mm, got {mm:g}')
    if a.end is None:
        round_ = a.type == 'iris'
        print('opening   robot flange to fingertip, mm, calculated' + (', and the first finger, degrees from +X toward +Y' if round_ else ', with 62 mm fingers'))
        for mm in range(0, full + 1, reg.TIP_STEP):
            print(f'{mm:4d} mm   {geometry.tip_height(a.type, mm):.1f}' + (f'   {geometry.finger_angle(mm):.1f}' if round_ else ''))
        print(geometry.tip_words(a.type) + (' The two other fingers stand 120 and 240 degrees further.' if round_ else ''))
        return 0
    move, deeper = geometry.tip_move(a.type, a.start, a.end), geometry.dip(a.type, a.start, a.end)
    print(f'{a.start:g} to {a.end:g} mm: ' + (f'move the robot {abs(move):.1f} mm {"toward" if move > 0 else "away from"} the table while the fingers move'
                                              if abs(move) > .05 else 'the robot can stay where it is'))
    if deeper > .05:
        print(f'if the robot stands still, the tips are up to {deeper:.1f} mm lower on the way than at the end')
    return 0


def do_load(a):
    kg, (x, y, z) = geometry.payload(a.type, a.part, a.finger)
    mild, strict = (geometry.heaviest_part(a.type, finger=a.finger, strict=s) for s in (False, True))
    limit, reach = geometry.CR3
    print(f'mass            {kg:.2f} kg' + (f', with a part of {a.part:g} kg at the fingertips' if a.part else ', without a part'))
    print(f'center of mass  X {x:.1f}, Y {y:.1f}, Z {z:.1f} mm from the middle of the robot flange')
    print(f'heaviest part on a CR3, gripper level: {mild:.2f} kg. The manual allows {limit:g} kg at {reach:g} mm, we compare the bending moment. That is our own reading')
    print('strict reading, center of mass never beyond that: ' + (f'{strict:.2f} kg' if strict else f'no part at all, the gripper alone is at {geometry.numbers(a.type, a.finger)["com"][2]:.0f} mm'))
    print('All calculated from the CAD, not measured. Weigh yours.')
    if kg > limit or a.part > mild:
        print('TOO HEAVY for a CR3')
        return 1
    return 0


def do_plot(a):
    from .bench import plot
    print(plot(a.logs, a.out))
    return 0


# ---- with a gripper
def say(g, s):
    """After a stop or an activation the status alone does not show a held part, so ask."""
    held = s.ready and not s.holding and g.is_holding()
    print(f'{s}, holding a part' if held else s, flush=True)
    warn(g)


def warn(g):
    for text in g.warnings():
        print('WARNING:', text, flush=True)


def do_home(g, a):
    print(HOMING)
    if not a.yes and input(f'This is a {a.type} gripper and the space is free. Type yes: ').strip().lower() != 'yes':
        print('nothing was done')
        return 1
    print(g.home(a.type, confirmed=True))
    if a.yes:
        return 0
    if input('Now it closes gently on nothing, so that you can look. Hands off, then press Enter (n = no) ').strip().lower().startswith('n'):
        return 0
    print(g.close(speed=20, force=20))
    if not input('Look: do the two pads touch each other, with nothing between them? (y/n) ').strip().lower().startswith('y'):
        g.off()
        print('Then something thin was between them. Do not use it like this. Take it out and home it again.')
        return 1
    return 0


def do_activate(g, _):
    say(g, g.activate())


def do_open(g, a):
    return _move(g, a, reg.stroke_of(g.type))


def do_close(g, a):
    return _move(g, a, 0)


def do_move(g, a):
    return _move(g, a, a.mm)


def _move(g, a, mm):
    width = getattr(a, 'width', 0)
    if not a.log:
        print(g.move(mm, a.speed, a.force, width))
        warn(g)
        return
    from .bench import SIMULATED, record, save_log
    simulated = g.details()['VERSION'] == SIMULATED
    s, rows = record(g, lambda q: q.move(mm, a.speed, a.force, width, wait=False))
    save_log(a.log, rows, simulated, f'move to {mm:g} mm, {a.speed:g} mm/s, {a.force:g} N')
    print(f'{s}\n{len(rows)} lines in {a.log}')


def do_stop(g, _):
    g.stop()
    say(g, g.status())


def do_park(g, a):
    stays = g.park(a.speed)
    print(g.status())
    print('parked. The motor is without force, and the hand stays open when the 24 V go away' if stays else
          f'OLGA {g.type.name.capitalize()} cannot park. It may wait here for ever, but WITHOUT THE 24 V ITS FINGERS CLOSE. Keep hands out when you switch off')


def do_off(g, _):
    g.off()
    print(g.status())


def do_status(g, a):
    while True:
        s, d = g.status(), g.details()
        say(g, s)
        if a.watch:
            time.sleep(0.2)
            continue
        for name, value in d.items():
            if name in reg.VALUES:
                words = f'  ({reg.text(value)})' if type(value) in reg.TEXTS else ''
                print(f'  {name.lower():20s} {"not known" if value is None else getattr(value, "name", None) or format(value, "g")} {reg.VALUES[name].unit}{words}')
        r = g.reserve()
        for name, value in (('heat_used', f'{r.heat} % of what the motor may take, calculated'),
                            ('may_wait_up_to', 'not known' if r.wait_opening is None else f'{r.wait_opening:.0f} mm for hours' + (', or parked' if d['GRIPPER_TYPE'] == reg.GripperType.LINK else '')),
                            ('possible_force', 'not known' if r.possible_force is None else f'{r.possible_force:.0f} N on each finger at this opening'),
                            ('brake_current', f'{r.brake_current:g} A')):
            print(f'  {name:20s} {value}')
        flags = [n.lower() for n in ('HOMING_NEEDED', 'HOLDING', 'PART_LOST', 'LIMITED', 'PARKED', 'HEAT_WARNING', 'LONG_HOLD', 'SWITCH_OFF_24V') if d[n]]
        print(f'  {"flags":20s} ' + (', '.join(flags) or 'none'))
        if not s.ready and not s.moving:
            print('  ' + g.reason())
        return


def do_settings(g, a):
    if a.name:
        if a.value is None:
            raise ValueError('give a value too')
        g.set(a.name, a.value)
        print('stored' + ('. It counts after the next power on' if 'id' in a.name else ''))
    for name, value in g.settings().items():
        print(f'{name:14s} {value:g} {reg.VALUES["SET_" + name.upper()].unit}')


def do_bench(g, a):
    from . import bench
    sheet = bench.run(g, a.sheet)
    print('saved', sheet)
    warn(g)
    logs = sorted((sheet.parent / 'logs').glob(sheet.stem + '_[0-9]*.csv'))
    if logs:
        print('drawn', bench.plot(logs, Path(sheet.parent / 'logs' / (sheet.stem + '.png'))))


def do_cycle(g, a):
    from .bench import cycle
    cycle(g, a.count)
