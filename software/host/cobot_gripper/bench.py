"""Bench logger. Runs the filled-in sheets of the test plan (dev/tests/plan.py), one test move for each row.

It moves the gripper, asks you for what only you can read (scale, caliper), fills the sheet in and saves it after every row, so
you can stop and go on later. Rows that have a value are left alone. The whole course of every move goes to logs/ next to the
sheet, one CSV file for each row, and one picture for each sheet.

Values the gripper reports are its own calculation. Only your readings are measurements.
"""
import csv
import time
from pathlib import Path

from . import gripper_registers as reg
from .gripper import SETTLE, GripperError

SIMULATED = 299                 # firmware version of the simulator
LOG = {'opening_mm': 'OPENING', 'speed_mm_s': 'SPEED', 'motor_A': 'MOTOR_CURRENT', 'supply_V': 'SUPPLY', 'force_N': 'FORCE',
       'driver_C': 'DRIVER_TEMPERATURE', 'contact': 'gOBJ', 'fault': 'gFLT', 'stop_reason': 'STOP_REASON'}

# Numbers of dev/tests/protocols for OLGA Rail, OLGA Link and OLGA Iris
BLOCK = {'rail': 40, 'link': 40, 'iris': 50}            # mm, the block of the force tests. Three fingers need a round one
TOUCH = {'rail': 20, 'link': 20, 'iris': 10}            # N of the first touch: if one finger alone meets the block, it gets the whole force of the motor
LONG = {'rail': 50, 'link': 45, 'iris': 20}             # N in T17, 90 minutes. Never more than the rule for hours in software/registers/README.md
CYCLE = {'rail': (100, 50), 'link': (100, 50), 'iris': (60, 20)}       # mm and N in T21. OLGA Iris never gives more than about 25 N on its block


def record(g, start, seconds=60, stop=True):
    """Run start(g), then log until the fingers have stopped (stop=False: for the whole time). Returns (last status, rows)."""
    rows, t0, ended = [], time.perf_counter(), None
    start(g)
    while True:
        asked = time.perf_counter()
        d = g.details()
        now = time.perf_counter()
        rows.append({'t_s': round(now - t0, 4), **{k: d[v] if d[v] is None else float(d[v]) for k, v in LOG.items()},
                     'reply_ms': round((now - asked) * 1000, 2)})
        moving = d['gSTA'] == reg.Activation.BUSY or d['gGTO'] and d['gOBJ'] == reg.Contact.MOVING
        if not moving and ended is None:
            ended = now
        if stop and ended is not None and now - ended >= SETTLE or now - t0 > seconds:
            s = g.status()
            if not s.ready:
                raise GripperError(g.reason())
            return s, rows
        time.sleep(0.005)


def stop_time(rows):
    """Seconds until the fingers stopped."""
    return next((r['t_s'] for r in rows if r['contact']), rows[-1]['t_s'])


def save_log(path, rows, simulated, about=''):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        f.write(f'# data={"made up, simulated gripper" if simulated else "reported by the gripper"}\n# {about}\n')
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)


# ---- the sheets
class Sheet:
    """A CSV file of dev/tests/plan.py."""

    def __init__(self, path):
        self.path = Path(path)
        lines = self.path.read_text(encoding='utf-8-sig').splitlines()
        marks = [q.strip(' ,;"') for q in lines if q.strip(' ,;"').startswith('#')]
        self.meta = {k.strip(): v.strip() for k, _, v in (q[1:].partition('=') for q in marks)}
        body = [q for q in lines if q.strip(' ,;') and not q.strip(' ,;"').startswith('#')]
        if not body or 'test' not in self.meta or 'gripper' not in self.meta:
            raise ValueError(f'{path} is no sheet of dev/tests/plan.py')
        self.sep = ';' if body[0].count(';') > body[0].count(',') else ','
        reader = csv.DictReader(body, delimiter=self.sep)
        self.rows, self.columns = list(reader), reader.fieldnames
        self.test = self.meta['test'].upper()

    def save(self):
        """First a new file, then rename: pulling the plug never costs the old one."""
        new = self.path.with_suffix('.new')
        with open(new, 'w', newline='', encoding='utf-8-sig') as f:
            f.writelines(f'# {k}={v}\n' for k, v in self.meta.items())
            w = csv.DictWriter(f, self.columns, delimiter=self.sep)
            w.writeheader()
            w.writerows(self.rows)
        new.replace(self.path)


class Bench:
    """One method for each test the gripper can help with. It gets a row and returns what goes into the sheet."""

    def __init__(self, g, ask=input):
        self.g, self.ask, self.logs, self.fitted, self.started, self.strokes = g, ask, [], None, None, 0

    @property
    def iris(self):
        return self.g.type == reg.GripperType.IRIS

    def reading(self, text, standard=''):
        """Ask for a number. Enter = the standard value, or leave the cell empty."""
        while True:
            answer = self.ask(f'  {text}' + (f' [{standard}]' if standard != '' else '') + ': ').strip().replace(',', '.') or str(standard)
            try:
                return answer and f'{float(answer):g}'
            except ValueError:
                print('  please type a number')

    def go(self, start, **options):
        s, rows = record(self.g, start, **options)
        self.logs += rows
        if s.moving or not s.going:
            raise GripperError(f'this move did not finish, the row stays empty: {s}')
        return s, rows

    def stroke(self, mm, **options):
        """A move that nothing may stop. Returns the log."""
        s, rows = self.go(lambda g: g.move(mm, wait=False, **options))
        if not s.arrived:
            raise GripperError(f'something stopped the fingers, the row stays empty: {s}')
        return rows

    def grip(self, force, speed=60, width=0):
        s, _ = self.go(lambda g: g.close(width, speed, force, wait=False))
        if not s.holding:
            raise GripperError('closed on nothing. Is the block between the pads?')
        return s

    def free(self, width):
        """Open just enough for the block."""
        self.g.open(min(width + 10, reg.stroke_of(self.g.type)))

    def touch(self, width):
        """A block that is new between the fingers: first touch it gently, and somebody looks."""
        if width == self.fitted:
            return
        look = 'Do all three fingers touch, and finger 1 the middle of the nose?' if self.iris else 'Do both pads touch the block?'
        while True:
            self.free(width)
            self.grip(TOUCH[kind_of(self.g)])
            if not self.ask(f'  {look} Enter = yes, n = no: ').strip().lower().startswith('n'):
                break
            self.free(width)
            self.ask('  Put it right, hands off, then press Enter ')
        self.fitted, self.logs = width, []                    # the course of this touch belongs to no row

    def pause(self, seconds):
        """Stand still. The gripper wants to hear something all the time."""
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            self.g.status()
            time.sleep(1)

    @staticmethod
    def speed(percent):
        return max(float(percent) * reg.SPEED_MAX / 100, reg.SPEED_MIN)

    # ---- tests
    def T10(self, row):
        target = float(row['target_mm'])
        self.g.move(min(target + 30, reg.stroke_of(self.g.type)) if row['way'] == 'closing' else max(target - 30, 0))
        self.stroke(target)
        # no caliper reaches the opening between three round fingers. analyse.py makes it out of the gap between two of them
        return {'reading_mm': self.reading('gap between fingers 1 and 2, inner jaws of the caliper, mm' if self.iris else 'opening between the pads, mm')}

    def T11(self, row):
        force, width = float(row['command_N']), float(row['opening_mm'])
        if force > reg.FORCE_MAX:
            return {'note': f'left out, the gripper takes {reg.FORCE_MAX} N at most'}
        self.touch(width)
        self.free(width)
        if row['way'] == 'from above':
            self.grip(min(force + 20, reg.FORCE_MAX))
        self.grip(force)
        time.sleep(3)
        says = self.g.details()['FORCE']
        out = {'scale_g': self.reading('scale, g'), 'gripper_says_N': f'{says:g}'}
        self.free(width)                                      # not further, there the motor may rest
        return out

    def T12(self, row):
        width = float(row['opening_mm'])
        if width != self.fitted:
            self.g.open(100 if self.iris else None)           # wide enough for its blocks. Its fingers snap shut if the motor driver stops
            self.ask(f'  Make the block {width:g} mm wide ({"round half" if self.iris else "spacer"}), hands off, then press Enter ')
            self.touch(width)
        self.free(width)
        self.grip(float(row['command_N']))
        time.sleep(3)
        out = {'scale_g': self.reading('scale, g')}
        self.free(width)
        return out

    def T13(self, row):
        full = reg.stroke_of(self.g.type)
        start, end = (0, full) if row['way'] == 'opening' else (full, 0)
        self.g.move(start)
        own = round(stop_time(self.stroke(end, speed=self.speed(row['speed_pct']), force=50)), 2)
        seconds = self.reading('time from the video, s. Enter = the time of the gripper', own)
        return {'time_s': seconds, 'peak_supply_A': self.reading('highest supply current, A'),
                'note': 'time from the log' if float(seconds or own) == own else ''}

    def T14(self, row):
        self.touch(BLOCK[kind_of(self.g)])
        self.g.open(100)
        # a wrong width of 1 mm switches the gentle speed off, or the gripper would never hit the block that fast
        self.grip(float(row['command_N']), float(row['speed_mm_s']), width=1)
        out = {'peak_N': self.reading('highest force in the first second, N'), 'settled_N': self.reading('force after 3 s, N')}
        self.free(self.fitted)
        return out

    def T17(self, row):
        if self.started is None:
            if float(row['time_min']):
                raise GripperError('this test cannot go on after a break, the motor has cooled down. Start with a fresh sheet')
            self.touch(BLOCK[kind_of(self.g)])
            self.grip(LONG[kind_of(self.g)])
            self.started = time.perf_counter()
        left = self.started + 60 * float(row['time_min']) - time.perf_counter()
        while left > 0:                                       # one line each second is enough
            self.logs.append(record(self.g, lambda g: None, seconds=0)[1][0])
            time.sleep(min(left, 1))
            left = self.started + 60 * float(row['time_min']) - time.perf_counter()
        if not self.g.is_holding():
            raise GripperError('the block is not held any more')
        out = {c: self.reading(f'{row["time_min"]} min, {c}') for c in ('motor_C', 'motor_plate_C', 'housing_C', 'room_C', 'supply_A')}
        return out | {'driver_C': f'{self.g.details()["DRIVER_TEMPERATURE"]:g}'}

    def T18(self, row):
        start, end = (5, 135) if row['way'] == 'opening' else (135, 5)
        false = 0
        if self.strokes and not self.iris:                    # the motor cools down between two rows
            self.g.move(60, wait=False)
            self.g.wait()
            self.pause(120)
        self.strokes += int(row['strokes'])
        for _ in range(int(row['strokes'])):
            self.g.move(start, wait=False)
            self.g.wait()                                     # a false stop on the way back is not counted, but it does not end the test
            s, _ = self.go(lambda g: g.move(end, self.speed(row['speed_pct']), 50, wait=False))
            false += not s.arrived
        return {'false_stops': str(false)}


TESTS = [n for n in vars(Bench) if n[0] == 'T']
SETTING = {'T10': 'target_mm', 'T11': 'command_N', 'T12': 'opening_mm', 'T13': 'speed_pct', 'T14': 'speed_mm_s', 'T17': 'time_min', 'T18': 'speed_pct'}


def run(g, path, ask=input):
    """Do the open rows of a sheet. A simulated gripper never writes into it, but into a copy that says "made up"."""
    sheet = Sheet(path)
    if sheet.test not in TESTS:
        raise ValueError(f'{sheet.test} is done by hand. The bench helps with ' + ', '.join(TESTS))
    d = g.details()
    kind, simulated = reg.GripperType(d['GRIPPER_TYPE']).name.lower(), d['VERSION'] == SIMULATED
    if kind != sheet.meta['gripper'].lower():
        raise ValueError(f'the sheet is for the {sheet.meta["gripper"]} gripper, this one is homed as {kind}')
    if simulated:
        sheet.path = sheet.path.with_name(sheet.path.stem + '_simulated.csv')
        sheet.meta['data'] = 'made up'
    elif sheet.meta.get('data', '').lower() != 'measured':
        raise ValueError('this sheet holds made up data. Take a fresh one')
    g.activate()
    bench, given, setting = Bench(g, ask), sheet.columns[1:-1], SETTING[sheet.test]
    todo = [r for r in sheet.rows if not any(r[c] for c in _blank(sheet))]
    for i, row in enumerate(todo, 1):
        about = ', '.join(f'{c} {row[c]}' for c in given if row[c])
        print(f'{sheet.test} row {i} of {len(todo)}: {about}')
        bench.logs = []
        row.update({k: v for k, v in getattr(bench, sheet.test)(row).items() if k in sheet.columns})
        sheet.save()
        if bench.logs:
            save_log(sheet.path.parent / 'logs' / f'{sheet.path.stem}_{int(row["run"]):03d}.csv', bench.logs, simulated,
                     f'{setting}={row[setting]}')
    if todo and (bench.fitted or g.is_holding()):             # nobody knows how long the hand will stand there now
        print('The block is still between the fingers. Do not leave the hand like this: take the block away, then type: cobot-gripper park')
    elif todo:
        print('the hand goes to where it may wait. Hands off')
        g.park()
    return sheet.path


def _blank(sheet):
    """The columns that the test plan leaves empty."""
    filled = {'T10': ['reading_mm'], 'T11': ['scale_g', 'gripper_says_N'], 'T12': ['scale_g'], 'T13': ['time_s', 'peak_supply_A'],
              'T14': ['peak_N', 'settled_N'], 'T17': ['motor_C', 'motor_plate_C', 'housing_C', 'driver_C', 'room_C', 'supply_A'], 'T18': ['false_stops']}
    return [c for c in [*filled[sheet.test], 'note'] if c in sheet.columns]


def kind_of(g):
    """'rail', 'link' or 'iris'"""
    return reg.GripperType(g.type).name.lower()


def cycle(g, count, wide=None, force=None, say=1000):
    """Wear test T21: open and close on a block again and again. Stops as soon as it closes on nothing. Returns the cycles done."""
    g.activate()
    wide, force = wide or CYCLE[kind_of(g)][0], force or CYCLE[kind_of(g)][1]
    for n in range(1, count + 1):
        g.open(wide)
        if not g.close(force=force).holding:
            raise GripperError(f'cycle {n}: closed on nothing')
        if n % say == 0 or n == count:
            print(f'{n} cycles, motor driver {g.details()["DRIVER_TEMPERATURE"]:g} C', flush=True)
    return count


# ---- picture
INK, SOFT, GRID = '#191919', '#666666', '#e8e8e8'
LIGHT, DARK = (0x9c, 0xc6, 0xf5), (0x0e, 0x3d, 0x7e)


def read_log(path):
    lines = Path(path).read_text(encoding='utf-8').splitlines()
    about = [q[1:].strip() for q in lines if q.startswith('#')]
    rows = list(csv.DictReader(q for q in lines if not q.startswith('#')))
    return about, {k: [float(r[k]) if r[k] else float('nan') for r in rows] for k in rows[0]}


def plot(files, out):
    """Opening, speed and motor current over the time, one line for each log. Needs matplotlib. Returns the path of the picture."""
    try:
        import matplotlib
    except ImportError:
        raise GripperError('pictures need matplotlib. In the main folder: pip install "software/host[plot]"') from None
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    logs = [read_log(f) for f in files]
    if not logs:
        raise ValueError('no logs to draw')
    names = [a[-1] for a, _ in logs]
    order = sorted(set(names), key=lambda n: float(n.partition('=')[2]) if n.partition('=')[2].replace('.', '', 1).isdigit() else 0)
    made_up = any('made up' in a[0] for a, _ in logs)
    with plt.rc_context({'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'axes.edgecolor': GRID, 'xtick.color': SOFT, 'ytick.color': SOFT,
                         'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'axes.axisbelow': True,
                         'legend.frameon': False}):
        fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True, layout='constrained')
        for (about, d) in logs:
            i = order.index(about[-1])
            share = i / max(len(order) - 1, 1)
            color = tuple((a + (b - a) * share) / 255 for a, b in zip(LIGHT, DARK))
            for ax, column in zip(axes, ('opening_mm', 'speed_mm_s', 'motor_A')):
                ax.plot(d['t_s'], d[column], color=color, linewidth=1.6, label=about[-1].replace('=', ' '))
        for ax, text in zip(axes, ('opening, mm', 'speed of a finger, mm/s\n(below 0 = closing)', 'motor current, A')):
            ax.set_ylabel(text)
        axes[-1].set_xlabel('time since the command, s')
        seen = dict(zip(*reversed(axes[0].get_legend_handles_labels())))
        axes[0].legend([seen[n.replace('=', ' ')] for n in order], [n.replace('=', ' ') for n in order], loc='center left', bbox_to_anchor=(1, .5))
        fig.suptitle(('SIMULATED, NOT MEASURED. ' if made_up else '') + 'Reported by the gripper', x=.01, ha='left', fontsize=11, color='#c0392b' if made_up else INK)
        fig.savefig(out, dpi=130)
        plt.close(fig)
    return str(out)
