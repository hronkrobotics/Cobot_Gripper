"""Proves that registers.json, the C++ header, the Python module, README.md and the firmware libraries agree.

python -m pytest test_registers.py        needs pytest and a C++ compiler (g++, clang++, the variable CXX, or "pip install ziglang")
"""
import copy
import importlib.util
import inspect
import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import threading

import pytest

import gen
import gripper_registers as reg

MAP = gen.load()
PLACES = {f['name']: (r['at'], f) for _, r in gen.registers(MAP) for f in r.get('bits', [])}
NUMBERS = {r['name']: (b, r) for b, r in gen.registers(MAP) if 'bits' not in r}
README = (gen.HERE / 'README.md').read_text(encoding='utf-8')
GRIP = gen.SOFTWARE / 'firmware_ak' / 'lib' / 'grip_control' / 'src'


# ---- gen.py --------------------------------------------------------------------------------------------------------
def test_written_files_are_up_to_date():
    assert [str(p) for p, text in gen.outputs(MAP).items() if p.read_text(encoding='utf-8') != text] == []


def test_gen_finds_an_edited_file_and_a_copy(tmp_path, monkeypatch, capsys):
    here, other = tmp_path / 'registers', tmp_path / 'host' / 'deep'
    here.mkdir()
    other.mkdir(parents=True)
    for name in ('registers.json', 'README.md'):
        shutil.copy(gen.HERE / name, here)
    (other / gen.MODULE).write_text('old')
    monkeypatch.setattr(gen, 'HERE', here)
    monkeypatch.setattr(gen, 'SOFTWARE', tmp_path)
    monkeypatch.setattr(gen, 'load', lambda: MAP)
    assert gen.main(['--check']) == 1 and (other / gen.MODULE).read_text() == 'old'       # only looks
    assert gen.main([]) == 0 and gen.main(['--check']) == 0
    assert (other / gen.MODULE).read_bytes() == (here / gen.MODULE).read_bytes() == (gen.SOFTWARE / 'registers' / gen.MODULE).read_bytes()
    page = here / 'README.md'
    page.write_text(page.read_text(encoding='utf-8').replace('| 4663 |', '| 4664 |'), encoding='utf-8')
    assert gen.main(['--check']) == 1
    assert 'out of date' in capsys.readouterr().out


def test_the_tip_shift_comes_from_the_drawing(tmp_path, monkeypatch):
    rows = [[deg, mm, 30, 30, drop] for deg, mm, drop in ((-5, -2.5, 0.2), (0, 0, 0.1), (50, 35, -1.9), (100, 70, -0.9), (200, 139.9, 20.1))]
    motion = dict(curve_columns=['motor_deg', 'opening_mm', 'opening_mm_per_rad', 'spring_N', 'tip_drop_mm'], curve=rows)
    assert gen.tips(motion, 35, 140) == [0, 20, 10, -95, -200]
    text = (gen.HERE / 'registers.json').read_text(encoding='utf-8')
    monkeypatch.setattr(gen, 'MOTION', tmp_path / 'motion.json')
    assert gen.with_tips(text) == text                           # no drawing here: the numbers in the file stay
    gen.MOTION.write_text(json.dumps(motion), encoding='utf-8')
    new = json.loads(gen.with_tips(text))['gripper']['tip_shift_link']
    assert len(new) == 15 and new[0] == 0 and new[-1] == -200


def broken(path, value):
    m = copy.deepcopy(MAP)
    at = m
    for key in path[:-1]:
        at = at[key]
    at[path[-1]] = value
    return m


@pytest.mark.parametrize('path, value', [
    (['blocks', 1, 'start'], 1004),                              # two blocks on the same registers
    (['blocks', 1, 'registers', 1, 'at'], 1100),                 # two registers on the same address
    (['blocks', 1, 'registers', 1, 'at'], 1104),                 # outside of the block
    (['blocks', 1, 'registers', 1, 'name'], 'SPEED'),            # a name twice
    (['blocks', 1, 'registers', 1, 'name'], 'move speed'),
    (['blocks', 1, 'registers', 1, 'max'], 65535),               # that means "not known"
    (['blocks', 0, 'registers', 0, 'bits', 1, 'bit'], 8),        # bits on top of each other
    (['blocks', 0, 'registers', 0, 'bits', 1, 'bit'], 16),
    (['blocks', 5, 'registers', 1, 'default'], 60001),
    (['blocks', 3, 'registers', 6, 'max'], 20),                  # smaller than the largest detail code
])
def test_gen_refuses_mistakes(path, value):
    with pytest.raises(AssertionError):
        gen.check(broken(path, value))


# ---- C++ against Python --------------------------------------------------------------------------------------------
def compiler():
    if os.environ.get('CXX'):
        return os.environ['CXX'].split()
    for name in ('g++', 'clang++'):
        if shutil.which(name):
            return [name]
    if importlib.util.find_spec('ziglang'):
        return [sys.executable, '-m', 'ziglang', 'c++']
    pytest.skip('no C++ compiler')


def run_cpp(folder, body, *flags, head=''):
    """Compiles a small program around gripper_registers.h and returns its output, split into lines and words."""
    source, program = folder / 'check.cpp', folder / 'check.exe'
    source.write_text(f'{head}\n#include "gripper_registers.h"\n#include <cstdio>\nint main() {{\n{body}\n}}\n', encoding='utf-8')
    cxx = compiler()
    static = ['-static'] if os.name == 'nt' and 'g++' in cxx[0] else []
    r = subprocess.run([*cxx, '-std=c++17', '-Wall', '-Wextra', '-Wshadow', '-Wdouble-promotion', '-Wconversion', '-Werror', f'-I{gen.HERE}', *flags,
                        str(source), *static, '-o', str(program)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stderr
    r = subprocess.run([str(program)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert r.returncode == 0
    return [line.split('|') for line in r.stdout.splitlines()]


def samples(r):
    return sorted({r['min'], r['max'], r.get('default', r['min']), (r['min'] + r['max']) // 2, min(max(0, r['min']), r['max'])})


def test_round_trip(tmp_path):
    """Every field: C++ packs, Python reads, and the other way round."""
    body, expected = [], []
    for name, (at, f) in PLACES.items():
        top = (1 << f['width']) - 1
        for x in {0, 1, top}:
            for old in (0, 0xFFFF):
                word = getattr(reg, name).put(old, x)
                body.append(f'  std::printf("%u|%u|%u\\n", unsigned{{regs::{name}.address}}, unsigned{{regs::{name}.put({old}, {x})}}, regs::{name}.get({word}));')
                expected.append([str(at), str(word), str(x)])
                assert reg.BITS[name].get(word) == x and word & ~getattr(reg, name).put(0, top) == old & ~getattr(reg, name).put(0, top)
    for name, (_, r) in NUMBERS.items():
        value = getattr(reg, name)
        for n in samples(r):
            real = n * r.get('scale', 1)
            word = value.pack(real)
            assert word == n & 0xFFFF and value.real(word) == pytest.approx(real)
            body.append(f'  std::printf("%u|%u|%.2f|%d\\n", unsigned{{regs::{name}.address}}, unsigned{{regs::{name}.pack({float(real)!r}f)}}, '
                        f'static_cast<double>(regs::{name}.real({word})), regs::{name}.allowed({word}));')
            expected.append([str(r['at']), str(word), f'{real:.2f}', '1'])
        for n in (r['min'] - 1, r['max'] + 1):                   # one too far
            with pytest.raises(ValueError):
                value.pack(n * r.get('scale', 1))
            if n >= 0 or r.get('signed'):
                body.append(f'  std::printf("%d\\n", regs::{name}.allowed({n & 0xFFFF}));')
                expected.append(['0'])
        body.append(f'  std::printf("%u|%u|%u\\n", unsigned{{regs::{name}.pack(NAN)}}, unsigned{{regs::{name}.pack(1e9f)}}, unsigned{{regs::{name}.pack(-1e9f)}});')
        expected.append([str(65535 if r.get('not_known') else 0), str(r['max'] & 0xFFFF), str(r['min'] & 0xFFFF)])
    got = run_cpp(tmp_path, '\n'.join(body))
    assert len(got) == len(expected) > 200
    assert [(b, g, e) for b, g, e in zip(body, got, expected) if g != e] == []


def test_the_rest_of_the_header(tmp_path):
    body, expected = [], []
    for name, e in MAP['enums'].items():
        for value, (member, text) in e['values'].items():
            body.append(f'  std::printf("%d|%s\\n", static_cast<int>(regs::{name}::{member}), regs::text(regs::{name}::{member}));')
            expected.append([value, text])
            assert getattr(reg, name)[member] == int(value) and reg.text(getattr(reg, name)(int(value))) == text
    body.append('  std::printf("%s\\n", regs::text(static_cast<regs::Fault>(77)));')
    expected.append(['unknown'])
    for code, (name, _) in MAP['exceptions'].items():
        body.append(f'  std::printf("%d\\n", static_cast<int>(regs::Reply::{name}));')
        expected.append([code])
    for b in MAP['blocks']:
        body.append(f'  std::printf("%d%d%d%d%d\\n", regs::{b["id"]}.has({b["start"] - 1}), regs::{b["id"]}.has({b["start"]}), '
                    f'regs::{b["id"]}.has({b["start"] + b["count"] - 1}), regs::{b["id"]}.has({b["start"] + b["count"]}), regs::{b["id"]}.whole);')
        expected.append([f'0110{int(b.get("whole", False))}'])
        assert getattr(reg, b['id']) == b['start'] and getattr(reg, b['id'] + '_COUNT') == b['count']
    settings = [(r, reg.VALUES[n]) for n, (b, r) in NUMBERS.items() if b['id'] == 'SETTINGS']
    body.append('  for (const regs::Value* v : regs::SETTING) std::printf("%u|%d\\n", unsigned{v->address}, static_cast<int>(v->standard));')
    expected += [[str(r['at']), str(r['default'])] for r, v in settings if v.standard == r['default']]
    body.append('  for (unsigned c = 0; c < 256; c++) std::printf("%.3f|%.3f|%.3f|%d\\n", static_cast<double>(regs::mmFromCount(c)), '
                'static_cast<double>(regs::speedFromByte(c)), static_cast<double>(regs::forceFromByte(c)), regs::countFromMm(regs::mmFromCount(c)));')
    for c in range(256):
        speed, force = (low + (high - low) * c / 255 for low, high in ((reg.SPEED_MIN, reg.SPEED_MAX), (reg.FORCE_MIN, reg.FORCE_MAX)))
        assert reg.byte_from_speed(speed) == reg.byte_from_force(force) == c
        assert reg.count_from_mm(reg.mm_from_count(c)) == min(max(c, 3), 230)
        expected.append([f'{reg.mm_from_count(c):.3f}', f'{speed:.3f}', f'{force:.3f}', str(min(max(c, 3), 230))])
    body.append('  for (int i = -2; i < 32; i++) std::printf("%.2f|%.2f\\n", static_cast<double>(regs::tipShift(regs::GripperType::LINK, 5.0f * static_cast<float>(i))), '
                'static_cast<double>(regs::tipShift(regs::GripperType::RAIL, 5.0f * static_cast<float>(i))));')
    expected += [[reg.tip_shift(reg.GripperType.LINK, 5 * i), 0.0] for i in range(-2, 32)]
    body.append('  std::printf("%d|%d\\n", regs::countFromMm(NAN), regs::countFromMm(-5.0f));')
    expected.append(['3', '230'])
    body.append('  std::printf("%d|%u|%d\\n", regs::SLAVE_ID, unsigned{regs::BAUD}, regs::MAP_VERSION);')
    expected.append([str(reg.SLAVE_ID), str(reg.BAUD), str(reg.MAP_VERSION)])
    got = run_cpp(tmp_path, '\n'.join(body))
    assert len(got) == len(expected)
    for g, e in zip(got, expected):
        if isinstance(e[0], float) or '.' in e[0] and g[0].replace('.', '').isdigit():
            assert [float(x) for x in g] == pytest.approx([float(x) for x in e], abs=0.006)
        else:
            assert g == e


def test_values_out_of_range_never_leave_python():
    for bad in (dict(opening=151), dict(opening=-1), dict(opening=50, force=4), dict(opening=50, speed=0), dict(opening=math.nan), dict(opening=math.inf),
                dict(opening=50, part_width=-math.inf)):
        with pytest.raises(ValueError, match='is out of range, allowed is'):
            reg.move(**bad)
    with pytest.raises(ValueError):
        reg.home(0)
    with pytest.raises(ValueError):
        reg.home(4)


def test_new_things_are_in_free_places():
    """Programs written for the first version of the map must go on working. By hand on purpose."""
    assert {n: tuple(b[:3]) for n, b in reg.BITS.items() if b.address == 2007} == dict(
        HOMING_NEEDED=(2007, 0, 1), HOLDING=(2007, 1, 1), PART_LOST=(2007, 2, 1), LIMITED=(2007, 3, 1),
        PARKED=(2007, 4, 1), HEAT_WARNING=(2007, 5, 1), SWITCH_OFF_24V=(2007, 6, 1), LONG_HOLD=(2007, 7, 1))
    assert [v.address for v in (reg.OPENING, reg.FORCE, reg.STOP_REASON, reg.DETAIL, reg.TIP_SHIFT, reg.STATE, reg.SPEED, reg.SUPPLY, reg.MOTOR_CURRENT,
                                reg.DRIVER_TEMPERATURE, reg.GRIPPER_TYPE, reg.VERSION)] == [2003, 2004, 2005, 2006, *range(2008, 2016)]
    assert (reg.STATUS, reg.STATUS_COUNT, reg.RESERVE, reg.RESERVE_COUNT, reg.MAP_VERSION) == (2000, 16, 2100, 4, 2)
    assert reg.decode(2100, [91, 1040, 982, 4]) == dict(HEAT_USED=91, WAIT_OPENING=104, POSSIBLE_FORCE=98.2, BRAKE_CURRENT=0.04)
    assert reg.decode(2101, [65535, 65535]) == dict(WAIT_OPENING=None, POSSIBLE_FORCE=None)
    assert reg.Detail.BRAKE_ON == 15 and '24 V off' in reg.text(reg.Detail.BRAKE_ON)


def test_decode():
    s = reg.decode(2000, [0xB900, 0x00FF, 0x9632, 498, 301, 2, 0, 0b0010, 0xFFF1, 2, 0xFFFF, 240, 0xFF9C, 41, 2, 203])
    assert (s['gSTA'], s['gOBJ'], s['gFLT']) == (reg.Activation.READY, reg.Contact.CLOSING, reg.Fault.NONE)
    assert (s['OPENING'], s['FORCE'], s['TIP_SHIFT'], s['SPEED'], s['SUPPLY'], s['MOTOR_CURRENT']) == (49.8, 30.1, -1.5, -1, 24, -1)
    assert s['HOLDING'] and not s['HOMING_NEEDED'] and s['GRIPPER_TYPE'] is reg.GripperType.LINK and s['VERSION'] == 203
    assert len(s) == len([n for n in [*reg.BITS, *reg.VALUES] if 2000 <= ({**reg.BITS, **reg.VALUES}[n]).address < 2016])
    assert reg.decode(2003, [65535]) == {'OPENING': None}
    assert reg.decode(2005, [99, 99]) == {'STOP_REASON': 99, 'DETAIL': 99}                # newer firmware, no crash
    assert reg.text(reg.StopReason.PART) == 'touched a part while closing and holds it'


# ---- common two-finger grippers with Modbus RTU, and the firmware ---------------------------------------------------
def test_the_2f_registers_stay():
    """These places and values are what existing drivers use. This test is written by hand on purpose."""
    s = MAP['serial']
    assert (s['slave_id'], s['baud'], s['data_bits'], s['parity'], s['stop_bits']) == (9, 115200, 8, 'N', 1)
    assert {'3', '4', '16', '23'} <= set(MAP['functions'])
    places = dict(rACT=(1000, 8, 1), rGTO=(1000, 11, 1), rATR=(1000, 12, 1), rARD=(1000, 13, 1), rPR=(1001, 0, 8), rSP=(1002, 8, 8), rFR=(1002, 0, 8),
                  gACT=(2000, 8, 1), gGTO=(2000, 11, 1), gSTA=(2000, 12, 2), gOBJ=(2000, 14, 2), gFLT=(2001, 8, 4), gPR=(2001, 0, 8),
                  gPO=(2002, 8, 8), gCU=(2002, 0, 8))
    assert {n: tuple(reg.BITS[n][:3]) for n in places} == places
    assert reg.command(go=True, count=255, speed=255, force=255) == [0x0900, 0x00FF, 0xFFFF]
    assert reg.command(activate=False) == [0, 0, 0] and reg.command() == [0x0100, 0, 0]
    assert [int(x) for x in reg.Contact] == [0, 1, 2, 3] and [int(x) for x in reg.Activation] == [0, 1, 3]
    assert [int(x) for x in reg.Fault] == [0, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15]


def cpp_enum(text, name):
    body = re.search(rf'enum class {name}\b[^{{]*{{(.*?)}}', text, re.S)[1]
    members, value = {}, -1
    for item in re.sub(r'//.*', '', body).split(','):
        if item.strip():
            word, _, number = item.partition('=')
            value = int(number, 0) if number.strip() else value + 1
            members[word.strip()] = value
    return members


@pytest.mark.skipif(not (GRIP / 'controller.h').exists(), reason='software/firmware_ak is not here')
def test_the_controller_uses_the_same_numbers():
    text = (GRIP / 'controller.h').read_text(encoding='utf-8')
    for name, ours in (('State', reg.State), ('Contact', reg.Contact), ('Fault', reg.Fault), ('Detail', reg.Detail)):
        theirs, mine = cpp_enum(text, name), {x.name: int(x) for x in ours}
        assert theirs.items() <= mine.items(), name                       # the contract may have more, never other numbers
    tuning = {k: float(v) for k, v in re.findall(r'\b(\w+) = (-?[\d.]+)f?[,;]', text[text.index('struct Tuning'):text.index('struct Calibration')])}
    assert (tuning['minSpeed'], tuning['maxSpeed'], tuning['minForce'], tuning['maxForce']) == (reg.SPEED_MIN, reg.SPEED_MAX, reg.FORCE_MIN, reg.FORCE_MAX)
    assert tuning['hostTimeout'] == reg.SET_SILENCE.standard
    supply = (GRIP / 'supply.h').read_text(encoding='utf-8')
    assert float(re.search(r'peakAmps = ([\d.]+)f', supply)[1]) == reg.SET_PEAK_CURRENT.real(reg.SET_PEAK_CURRENT.standard)


@pytest.mark.skipif(not (GRIP.parents[1] / 'ak45_can').exists(), reason='software/firmware_ak is not here')
def test_motor_faults_are_20_plus_the_number_of_the_motor():
    text = (GRIP.parents[1] / 'ak45_can' / 'src' / 'ak45_can.h').read_text(encoding='utf-8')
    motor = {v for v in cpp_enum(text, 'Fault').values() if 0 < v < 0x77}
    assert {20 + v for v in motor} == {int(d) for d in reg.Detail if d > 20}


# ---- README.md -----------------------------------------------------------------------------------------------------
def frames():
    rows = re.search(r'<!-- examples -->(.*?)<!-- /examples -->', README, re.S)[1]
    return [bytes.fromhex(f) for f in re.findall(r'`([0-9A-F ]+)`', rows)]


def test_readme_messages_are_what_pymodbus_sends():
    """A second opinion on the bytes, from a common Modbus package. It talks to a small stand-in for the gripper."""
    pymodbus = pytest.importorskip('pymodbus')
    from pymodbus.client import ModbusTcpClient
    seen = []

    def stand_in(server):
        link, _ = server.accept()
        with link:
            while request := link.recv(256):
                seen.append(request)
                body = request[:2] + bytes([2 * request[5]]) + bytes(2 * request[5]) if request[1] == 3 else request[:6]
                link.sendall(body + gen.crc(body))

    with socket.create_server(('127.0.0.1', 0)) as server:
        threading.Thread(target=stand_in, args=(server,), daemon=True).start()
        client = ModbusTcpClient('127.0.0.1', port=server.getsockname()[1], framer=pymodbus.FramerType.RTU, retries=0)
        assert client.connect()
        name = next(n for n in ('device_id', 'slave') if n in inspect.signature(client.write_registers).parameters)       # depends on the version
        for _, first, x in gen.EXAMPLES:
            reply = (client.read_holding_registers(first, count=x, **{name: 9}) if isinstance(x, int)
                     else client.write_registers(first, x, **{name: 9}))
            assert not reply.isError()
        client.close()
    assert seen == frames() and len(seen) == len(gen.EXAMPLES)


def test_readme_examples_are_allowed_and_mean_what_they_say():
    writes = {first: [] for first in (1000, 1100, 1200)}
    for _, first, x in gen.EXAMPLES:
        if isinstance(x, list):
            writes[first].append(x)
            for i, word in enumerate(x):
                for _, r in NUMBERS.values():
                    assert r['at'] != first + i or r['min'] <= word <= r['max']
    assert writes[1100] == [reg.move(50, 60, 30), reg.move(0, 60, 30, 40)]
    assert writes[1200] == [reg.home(t) for t in reg.GripperType if t]
    assert writes[1000][-1] == reg.command()[:1]


def test_readme_text_uses_codes_that_exist():
    text = re.sub(r'<!-- (\w+) -->.*?<!-- /\1 -->', '', README, flags=re.S)
    faults = {int(x) for x in re.findall(r'(?:`gFLT`|[Ff]ault) (\d+)', text)}
    details = {int(x) for x in re.findall(r'detail (\d+)', text)}
    assert faults >= {5, 8, 9, 10, 12, 13} and faults <= {int(x) for x in reg.Fault}
    assert details >= {1, 2, 5, 7, 14, 21} and details <= {int(x) for x in reg.Detail}
    known = {a for b in MAP['blocks'] for a in range(b['start'], b['start'] + b['count'])}
    for x in map(int, re.findall(r'\b([124]\d{3})\b', text)):
        assert x in known | {1400, 2304, 4663}, x          # these three are values
    assert '\u2014' not in README and '\u2013' not in README


def test_readme_python_example(capsys):
    code = re.search(r'```python\n(.*?)```', README, re.S)[1]
    memory = {}
    exec(code, {'write': lambda first, values: memory.update({first: values}), 'read': lambda first, count: [0x3900, 0, 0, 498, 0, 1] + [0] * (count - 6)})
    assert memory == {1200: [4663, 1], 1100: [0, 60, 300, 400]}
    assert capsys.readouterr().out == '49.8 mm, reached the target\n'


def test_readme_cpp_example(tmp_path):
    code = re.search(r'```cpp\n(.*?)```', README, re.S)[1].replace('#include "gripper_registers.h"', '')
    head = f'#include "gripper_registers.h"\nstatic regs::Reply f(uint16_t value, uint16_t& a, uint16_t& b) {{\n{code}\n  a = out;\n  b = mm;\n  return regs::Reply::OK;\n}}'
    body = '  uint16_t a = 0, b = 0;\n  const int bad = static_cast<int>(f(60001, a, b)), good = static_cast<int>(f(1250, a, b));\n  std::printf("%d|%d|%d|%d\\n", bad, good, a, b);'
    assert run_cpp(tmp_path, body, head=head) == [['3', '0', str(3 << 12), '498']]
