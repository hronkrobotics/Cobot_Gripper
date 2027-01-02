"""Writes everything that has to agree about the registers, from registers.json:

    gripper_registers.h     for the firmware, C++17, header only
    gripper_registers.py    for programs on a computer, Python 3.10 or newer, no other packages
    the tables in README.md

python gen.py               write them, and refresh every copy of the two files below software/
python gen.py --check       write nothing, say what is out of date (exit code 1)

One line of registers.json comes from the drawing: tip_shift_link, from mechanical/link/motion.json. gen.py renews it too.

Another folder needs one of the files? Copy it there once. gen.py finds it by its name and keeps it up to date.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOFTWARE = HERE.parent
HEADER, MODULE = 'gripper_registers.h', 'gripper_registers.py'
MECHANICS = SOFTWARE.parent / 'mechanical'
MOTION = MECHANICS / 'link' / 'motion.json'
SKIP = {'.pio', '.git', '.venv', 'node_modules', '__pycache__', 'build', 'dist', 'site-packages'}


# ---- the source ----------------------------------------------------------------------------------------------------
def load(path=HERE / 'registers.json'):
    m = json.loads(with_tips(Path(path).read_text(encoding='utf-8')))
    check(m)
    return m


def tips(motion, step, stroke):
    """How much farther from the robot the fingertips are than when closed, in 0.1 mm, one number every `step` mm of opening."""
    k = [motion['curve_columns'].index(c) for c in ('opening_mm', 'tip_drop_mm')]
    points = [(row[k[0]], row[k[1]]) for row in motion['curve']]

    def drop(opening):
        i = next((i for i in range(1, len(points) - 1) if points[i][0] >= opening), len(points) - 1)
        (a, low), (b, high) = points[i - 1], points[i]
        return low + (high - low) * (opening - a) / (b - a)
    return [round(10 * (drop(0) - drop(mm))) for mm in range(0, stroke + 1, step)]


def springs():
    """Table of the closing springs for README.md, N on each finger at some openings."""
    rows = ['| Opening, mm | closed | ' + ' | '.join(map(str, [*range(20, 141, 20), 150])) + ' |', '|---' * 10 + '|']
    for name in ('rail', 'link', 'iris'):
        motion = json.loads((MECHANICS / name / 'motion.json').read_text(encoding='utf-8'))
        opening, spring = (motion['curve_columns'].index(c) for c in ('opening_mm', 'spring_N'))
        points = sorted((row[opening], row[spring]) for row in motion['curve'])

        def at(mm):
            i = next((i for i in range(1, len(points) - 1) if points[i][0] >= mm), len(points) - 1)
            (a, low), (b, high) = points[i - 1], points[i]
            return low + (high - low) * min((mm - a) / (b - a), 1)
        rows.append(f'| {name.capitalize()}, N on each finger | ' + ' | '.join(f'{at(mm):.0f}' if mm <= motion['opening'][1] else '' for mm in [max(motion['opening'][0], 0), *range(20, 141, 20), 150]) + ' |')
    return '\n'.join(rows)


def with_tips(text):
    """registers.json with the tip shift of the drawing as it is now. Without the drawing the numbers in the file count."""
    if not MOTION.exists():
        return text
    g = json.loads(text)['gripper']
    line = json.dumps(tips(json.loads(MOTION.read_text(encoding='utf-8')), g['tip_step_mm'], g['stroke_mm']))
    text, n = re.subn(r'("tip_shift_link": )\[[^]]*]', lambda hit: hit[1] + line, text)
    assert n == 1, 'registers.json needs tip_shift_link once'
    return text


def registers(m):
    """(block, register) for every register, in order."""
    return [(b, r) for b in m['blocks'] for r in b['registers']]


def check(m):
    """Finds mistakes in registers.json."""
    used, names = {}, set()

    def new_name(name):
        assert re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', name), f'{name}: use letters, digits and _'
        assert name not in names, f'{name} is used twice'
        names.add(name)

    for b in m['blocks']:
        new_name(b['id'])
        for r in range(b['start'], b['start'] + b['count']):
            assert r not in used, f'register {r} is in two blocks'
            used[r] = b['id']
        if b.get('whole'):
            assert len(b['registers']) == b['count'], f'{b["id"]}: a block that is written as a whole has no gaps'
    seen = set()
    for b, r in registers(m):
        new_name(r['name'])
        at = r['at']
        assert used.get(at) == b['id'] and at not in seen, f'{r["name"]}: wrong address {at}'
        seen.add(at)
        if 'bits' in r:
            taken = 0
            for f in r['bits']:
                new_name(f['name'])
                mask = ((1 << f['width']) - 1) << f['bit']
                assert mask < 1 << 16 and not taken & mask, f'{f["name"]}: bits overlap'
                taken |= mask
        else:
            low, high = (-32768, 32767) if r.get('signed') else (0, m['not_known'] - 1)
            assert low <= r['min'] <= r['max'] <= high, f'{r["name"]}: bad range'
            assert r['min'] <= r.get('default', r['min']) <= r['max'], f'{r["name"]}: default out of range'
            assert not (r.get('signed') and r.get('not_known')), f'{r["name"]}: 65535 is a normal value here'
    for name, e in m['enums'].items():
        new_name(name)
        members = [v[0] for v in e['values'].values()]
        assert len(set(members)) == len(members), f'{name}: a name is used twice'
    for r in [f for _, r in registers(m) for f in [r, *r.get('bits', [])] if 'enum' in f]:
        top = (1 << r['width']) - 1 if 'width' in r else r['max']
        assert max(map(int, m['enums'][r['enum']]['values'])) <= top, f'{r["name"]}: too small for {r["enum"]}'
    assert '\u2014' not in json.dumps(m, ensure_ascii=False), 'no long dashes please'


# ---- C++ -----------------------------------------------------------------------------------------------------------
def quote(text):
    return json.dumps(text)


def cpp(m):
    s, g = m['serial'], m['gripper']
    out = [f'''// Written by software/registers/gen.py from registers.json. Do not edit, your change would be lost.
// Registers of all grippers. What they mean is in software/registers/README.md.
#pragma once
#include <cmath>
#include <cstdint>

namespace regs {{

constexpr int MAP_VERSION = {m['map_version']};                    // VERSION register = 100 x this + number of the firmware
constexpr uint8_t SLAVE_ID = {s['slave_id']};
constexpr uint32_t BAUD = {s['baud']};                  // {s['data_bits']}{s['parity']}{s['stop_bits']}
constexpr uint16_t NOT_KNOWN = {m['not_known']};
constexpr float STROKE = {g['stroke_mm']:.1f}f;                  // mm. The scale of rPR and gPO on every hand
constexpr float STROKE_IRIS = {g['stroke_mm_iris']:.1f}f;             // mm
constexpr float COUNT_OPEN = {g['count_open']:.1f}f, COUNT_CLOSED = {g['count_closed']:.1f}f;          // rPR and gPO at both ends
constexpr float SPEED_MIN = {g['speed_mm_s'][0]:.1f}f, SPEED_MAX = {g['speed_mm_s'][1]:.1f}f;        // mm/s of each finger at rSP 0 and 255
constexpr float FORCE_MIN = {g['force_n'][0]:.1f}f, FORCE_MAX = {g['force_n'][1]:.1f}f;         // N on each finger at rFR 0 and 255

enum class Reply : uint8_t {{                          // Modbus exception codes
  OK = 0,''']
    for code, (name, text) in m['exceptions'].items():
        out.append(f'  {name} = {code},'.ljust(24) + f'// {text}')
    out.append('};\n')

    for name, e in m['enums'].items():
        out.append(f'enum class {name} : uint8_t {{'.ljust(48) + f'// {e["bits"]}')
        out += [f'  {member} = {value},'.ljust(28) + f'// {text}' for value, (member, text) in e['values'].items()]
        out.append('};')
        out.append(f'inline const char* text({name} x) {{\n  switch (x) {{')
        out += [f'    case {name}::{member}: return {quote(text)};' for member, text in e['values'].values()]
        out.append('  }\n  return "unknown";\n}\n')

    out.append('constexpr float strokeOf(GripperType type) { return type == GripperType::IRIS ? STROKE_IRIS : STROKE; }      // mm, fully open\n')
    out.append('''// ---- places --------------------------------------------------------------------------------------------------------
struct Block {
  uint16_t start, count;
  bool whole;                       // may only be written in one message with all its registers
  constexpr bool has(uint32_t address) const { return address >= start && address < uint32_t{start} + count; }
};
struct Bits {                       // some bits of one register
  uint16_t address;
  uint8_t shift, width;
  constexpr uint16_t mask() const { return static_cast<uint16_t>(((1u << width) - 1u) << shift); }
  constexpr unsigned get(uint16_t reg) const { return (reg & mask()) >> shift; }
  constexpr uint16_t put(uint16_t reg, unsigned x) const { return static_cast<uint16_t>((reg & ~mask()) | ((x << shift) & mask())); }
};
struct Value {                      // a whole register that is one number
  uint16_t address;
  float scale;                      // real value = number x scale
  bool negative;                    // signed
  int32_t low, high, standard;      // as in the register, standard = default of a setting
  const char* name;
  int32_t number(uint16_t reg) const { return negative ? static_cast<int16_t>(reg) : reg; }
  bool allowed(uint16_t reg) const { return number(reg) >= low && number(reg) <= high; }
  float real(uint16_t reg) const { return static_cast<float>(number(reg)) * scale; }
  // Real value to register. Too large or too small becomes the limit, a value that is not a number becomes NOT_KNOWN or 0.
  uint16_t pack(float x) const;
};
''')
    for b in m['blocks']:
        out.append(f'constexpr Block {b["id"]}{{{b["start"]}, {b["count"]}, {"true" if b.get("whole") else "false"}}};'.ljust(48)
                   + f'// {b["access"]}')
    out.append('')
    known = []
    for b, r in registers(m):
        if 'bits' in r:
            out.append(f'constexpr uint16_t {r["name"]} = {r["at"]};')
            out += [f'constexpr Bits {f["name"]}{{{r["at"]}, {f["bit"]}, {f["width"]}}};'.ljust(44) + f'// {f["text"]}' for f in r['bits']]
        else:
            out.append(f'constexpr Value {r["name"]}{{{r["at"]}, {float(r.get("scale", 1))}f, {"true" if r.get("signed") else "false"}, '
                       f'{r["min"]}, {r["max"]}, {r.get("default", r["min"])}, "{r["name"]}"}};'
                       + f'      // {r.get("unit", "")}{": " if r.get("unit") else ""}{r["text"]}')
            if r.get('not_known'):
                known.append(r['at'])
    settings = [r['name'] for b, r in registers(m) if b['id'] == 'SETTINGS']
    out.append(f'\nconstexpr const Value* SETTING[] = {{{", ".join("&" + s for s in settings)}}};\n')
    out.append(f'''inline uint16_t Value::pack(float x) const {{
  if (!std::isfinite(x)) return {" || ".join(f"address == {a}" for a in known)} ? NOT_KNOWN : uint16_t{{0}};
  const float n = x / scale;
  return static_cast<uint16_t>(n <= static_cast<float>(low) ? low : n >= static_cast<float>(high) ? high : static_cast<int32_t>(std::lround(n)));
}}

// ---- the bytes of 1000 to 1002 to real values and back ---------------------------------------------------------------
inline float mmFromCount(unsigned count) {{
  const float c = static_cast<float>(count);
  return c <= COUNT_OPEN ? STROKE : c >= COUNT_CLOSED ? 0.0f : (COUNT_CLOSED - c) * STROKE / (COUNT_CLOSED - COUNT_OPEN);
}}
inline uint8_t countFromMm(float mm) {{               // 3 to 230. 0 is left for "not known"
  const float c = COUNT_CLOSED - mm * (COUNT_CLOSED - COUNT_OPEN) / STROKE;
  return static_cast<uint8_t>(std::lround(!(c > COUNT_OPEN) ? COUNT_OPEN : c > COUNT_CLOSED ? COUNT_CLOSED : c));
}}
inline float speedFromByte(unsigned b) {{ return SPEED_MIN + (SPEED_MAX - SPEED_MIN) * static_cast<float>(b) / 255.0f; }}
inline float forceFromByte(unsigned b) {{ return FORCE_MIN + (FORCE_MAX - FORCE_MIN) * static_cast<float>(b) / 255.0f; }}

// How much farther from the robot the fingertips of the arm gripper are than when closed, in mm. Calculated from the drawing.
constexpr float TIP_STEP = {g['tip_step_mm']:.1f}f;               // mm of opening from one number to the next
constexpr int TIP_COUNT = {len(g['tip_shift_link'])};
constexpr float TIP_SHIFT_LINK[TIP_COUNT] = {{{", ".join(f"{x / 10:.1f}f" for x in g['tip_shift_link'])}}};
inline float tipShift(GripperType type, float mm) {{
  if (type != GripperType::LINK || !(mm > 0.0f)) return 0.0f;
  const float x = mm / TIP_STEP;
  if (x >= static_cast<float>(TIP_COUNT - 1)) return TIP_SHIFT_LINK[TIP_COUNT - 1];
  const int i = static_cast<int>(x);
  return TIP_SHIFT_LINK[i] + (TIP_SHIFT_LINK[i + 1] - TIP_SHIFT_LINK[i]) * (x - static_cast<float>(i));
}}

}}  // namespace regs
''')
    return '\n'.join(out)


# ---- Python --------------------------------------------------------------------------------------------------------
PY_CODE = '''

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
'''

PY_HELPERS = '''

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
'''


def python(m):
    s, g = m['serial'], m['gripper']
    out = ['"""Registers of all grippers. Written by software/registers/gen.py from registers.json. Do not edit, your change would be lost.',
           '', 'What they mean is in software/registers/README.md.', '"""',
           'from enum import IntEnum', 'from typing import NamedTuple', '',
           f'MAP_VERSION = {m["map_version"]}                    # hundreds of the register VERSION',
           f'SLAVE_ID, BAUD, PARITY, STOP_BITS = {s["slave_id"]}, {s["baud"]}, {s["parity"]!r}, {s["stop_bits"]}',
           f'NOT_KNOWN = {m["not_known"]}',
           f'STROKE, STROKE_IRIS = {g["stroke_mm"]}, {g["stroke_mm_iris"]}     # mm. STROKE is the scale of rPR and gPO on every hand',
           f'COUNT_OPEN, COUNT_CLOSED = {g["count_open"]}, {g["count_closed"]}   # rPR and gPO at both ends',
           f'SPEED_MIN, SPEED_MAX = {g["speed_mm_s"][0]}, {g["speed_mm_s"][1]}       # mm/s of each finger',
           f'FORCE_MIN, FORCE_MAX = {g["force_n"][0]}, {g["force_n"][1]}        # N on each finger',
           f'TIP_STEP = {g["tip_step_mm"]}                      # mm of opening from one number to the next',
           f'TIP_SHIFT_LINK = ({", ".join(str(x / 10) for x in g["tip_shift_link"])})     # mm',
           'EXCEPTIONS = {' + ', '.join(f'{c}: {t!r}' for c, (_, t) in m['exceptions'].items()) + '}', '']
    for name, e in m['enums'].items():
        out += ['', f'class {name}(IntEnum):       # {e["bits"]}']
        out += [f'    {member} = {value}' for value, (member, _) in e['values'].items()]
        out.append('')
    out += ['', 'TEXTS = {']
    for name, e in m['enums'].items():
        out.append(f'    {name}: {{')
        out += [f'        {value}: {text!r},' for value, (_, text) in e['values'].items()]
        out.append('    },')
    out.append('}')
    out.append(PY_CODE.rstrip('\n'))
    out += ['', '', '# name of the block = first register, number of registers']
    out += [f'{b["id"]}, {b["id"]}_COUNT = {b["start"]}, {b["count"]}' for b in m['blocks']]
    out.append('')
    bits, values = [], []
    for _, r in registers(m):
        if 'bits' in r:
            for f in r['bits']:
                bits.append(f['name'])
                out.append(f'{f["name"]} = Bits({r["at"]}, {f["bit"]}, {f["width"]}{", " + f["enum"] if "enum" in f else ""})')
        else:
            values.append(r['name'])
            out.append(f'{r["name"]} = Value({r["at"]}, {r.get("unit", "")!r}, {r.get("scale", 1)}, {bool(r.get("signed"))}, {r["min"]}, {r["max"]}, '
                       f'{r.get("default")}, {r.get("enum")}, {bool(r.get("not_known"))})')

    def table(name, names):
        rows = [f'{name} = {{']
        for i in range(0, len(names), 4):
            rows.append('    ' + ', '.join(f'{n!r}: {n}' for n in names[i:i + 4]) + ',')
        return [*rows, '}']
    out += ['', *table('BITS', bits), *table('VALUES', values),
            "SETTINGS_NAMES = (" + ', '.join(repr(r['name']) for b, r in registers(m) if b['id'] == 'SETTINGS') + ')']
    return '\n'.join(out) + '\n' + PY_HELPERS


# ---- README --------------------------------------------------------------------------------------------------------
def crc(data):
    c = 0xFFFF
    for byte in data:
        c ^= byte
        for _ in range(8):
            c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return c.to_bytes(2, 'little')


def write_frame(m, first, words):
    body = bytes([m['serial']['slave_id'], 16]) + b''.join(x.to_bytes(2, 'big') for x in (first, len(words)))
    body += bytes([2 * len(words)]) + b''.join(w.to_bytes(2, 'big') for w in words)
    return body + crc(body)


def read_frame(m, first, count):
    body = bytes([m['serial']['slave_id'], 3]) + first.to_bytes(2, 'big') + count.to_bytes(2, 'big')
    return body + crc(body)


EXAMPLES = (                         # what, first register, values to write or number of registers to read
    ('off, clear faults', 1000, [0, 0, 0]),
    ('activate', 1000, [256, 0, 0]),
    ('read the status', 2000, 4),
    ('read the whole status', 2000, 16),
    ('go to 50 mm, 60 mm/s, 30 N', 1100, [500, 60, 300, 0]),
    ('the same for a part that is about 40 mm wide: close on it', 1100, [0, 60, 300, 400]),
    ('close, full speed and force, in bytes', 1000, [2304, 255, 65535]),
    ('open, full speed and force, in bytes', 1000, [2304, 0, 65535]),
    ('stop', 1000, [256]),
    ('home the rail gripper, **the fingers move**', 1200, [4663, 1]),
    ('home the link gripper, **the fingers move**', 1200, [4663, 2]),
    ('home OLGA Iris, **the fingers move**', 1200, [4663, 3]),
)


def tables(m):
    """Name of the marker in README.md to its text."""
    out = {}
    s = m['serial']
    out['serial'] = (f'Modbus RTU, slave id **{s["slave_id"]}**, **{s["baud"]}** baud, {s["data_bits"]} data bits, '
                     f'{"no" if s["parity"] == "N" else s["parity"]} parity, {s["stop_bits"]} stop bit.')
    out['functions'] = '\n'.join(['| Function | What it does |', '|---|---|',
                                  *(f'| {int(c):02d} | {t} |' for c, t in m['functions'].items())])
    out['exceptions'] = '\n'.join(['| Error reply | Meaning |', '|---|---|', *(f'| {c:0>2} | {t} |' for c, (_, t) in m['exceptions'].items())])
    for b in m['blocks']:
        rows = [f'{b["text"]}\n']
        if any('bits' not in r for r in b['registers']):
            extra = b['id'] == 'SETTINGS'
            limits = b['access'] != 'read only'
            rows += ['| Register | Name | Unit |' + (' Range |' if limits else '') + (' Default |' if extra else '') + ' Meaning |',
                     '|---|---|---|' + '---|' * (limits + extra) + '---|']
            for r in b['registers']:
                if 'bits' in r:
                    cells = [f'{r["at"]}', f'`{r["name"]}`', 'bits']
                    text = 'see below'
                    limit = ''
                else:
                    scale, unit = r.get('scale', 1), r.get('unit', '')
                    cells = [f'{r["at"]}', f'`{r["name"]}`', (unit if scale == 1 else f'{scale:g} {unit}') + (', signed' if r.get('signed') else '')]
                    text = r['text']
                    limit = f'{r["min"]}' if r['min'] == r['max'] else f'{r["min"]} to {r["max"]}'
                if limits:
                    cells.append(limit)
                if extra:
                    cells.append(f'{r["default"]}')
                rows.append('| ' + ' | '.join([*cells, text]) + ' |')
            rows.append('')
        if any('bits' in r for r in b['registers']):
            rows += ['| Register | Bits | Name | Meaning |', '|---|---|---|---|']
            for r in b['registers']:
                for f in r.get('bits', []):
                    low, top = f['bit'], f['bit'] + f['width'] - 1
                    rows.append(f'| {r["at"]} | {low if low == top else f"{low} to {top}"} | `{f["name"]}` | {f["text"]} |')
        out[b['id'].lower()] = '\n'.join(rows).rstrip()
    for name in ('Fault', 'Detail', 'StopReason', 'State'):
        out[name] = '\n'.join(['| Value | Meaning |', '|---|---|', *(f'| {v} | {t} |' for v, (_, t) in m['enums'][name]['values'].items())])
    rows = ['| What | Function | Register | Values | The bytes on the wire |', '|---|---|---|---|---|']
    for what, first, x in EXAMPLES:
        frame = read_frame(m, first, x) if isinstance(x, int) else write_frame(m, first, x)
        values = f'{x} registers' if isinstance(x, int) else ', '.join(map(str, x))
        rows.append(f'| {what} | {"03" if isinstance(x, int) else 16} | {first} | {values} | `{frame.hex(" ").upper()}` |')
    out['examples'] = '\n'.join(rows)
    if all((MECHANICS / name / 'motion.json').exists() for name in ('rail', 'link', 'iris')):         # else the table stays as it is
        out['springs'] = springs()
    g = m['gripper']
    pairs = [(i * g['tip_step_mm'], x / 10) for i, x in enumerate(g['tip_shift_link'])][::2]
    out['tip'] = '\n'.join(['| Opening, mm | ' + ' | '.join(str(a) for a, _ in pairs) + ' |', '|---' * (len(pairs) + 1) + '|',
                            '| Tip shift, mm | ' + ' | '.join(f'{b:+.1f}' if b else '0' for _, b in pairs) + ' |', '',
                            f'Closing on a 40 mm part from fully open, the tips move about {dict(pairs)[40] - pairs[-1][1]:.0f} mm away from the robot. '
                            '**Leave that much room above the table.**'])
    return out


def readme(m, old):
    parts = tables(m)
    for name, text in parts.items():
        pattern = re.compile(rf'(<!-- {name} -->\n).*?(<!-- /{name} -->)', re.S)
        old, n = pattern.subn(lambda hit: hit[1] + text + '\n' + hit[2], old)
        if n != 1:
            sys.exit(f'README.md needs the markers <!-- {name} --> and <!-- /{name} --> once')
    return old


# ---- files ---------------------------------------------------------------------------------------------------------
def copies(name):
    """The file here and every copy of it below software/."""
    found = [HERE / name]
    stack = [SOFTWARE]
    while stack:
        for p in stack.pop().iterdir():
            if p.is_dir() and p.name not in SKIP and not p.name.startswith('.'):
                stack.append(p)
            elif p.name == name and p != HERE / name:
                found.append(p)
    return found


def outputs(m):
    """Path to text for everything gen.py writes."""
    files = {p: cpp(m) for p in copies(HEADER)} | {p: python(m) for p in copies(MODULE)}
    source = HERE / 'registers.json'
    files[source] = with_tips(source.read_text(encoding='utf-8'))
    page = HERE / 'README.md'
    if page.exists():
        files[page] = readme(m, page.read_text(encoding='utf-8'))
    return files


def main(args):
    if args not in ([], ['--check']):
        sys.exit(__doc__)
    old = {p: text for p, text in outputs(load()).items() if not p.exists() or p.read_text(encoding='utf-8') != text}
    for p, text in old.items():
        if args:
            print('out of date:', p)
        else:
            p.write_text(text, encoding='utf-8', newline='\n')
            print('written:', p)
    if not old:
        print('everything is up to date')
    return 1 if args and old else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
