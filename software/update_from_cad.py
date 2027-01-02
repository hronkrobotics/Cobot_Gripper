"""One command after a change of the CAD. Brings the new numbers into the firmware, the register list, the PC package and the robot programs.

    python software/update_from_cad.py            does it, tests it, and prints what changed. Some minutes
    python software/update_from_cad.py --check    changes nothing. Says in about a minute what is out of date, exit code 1 if something is
    python software/update_from_cad.py --all      also the long tests: all of the firmware, and the whole day with every program

First let the CAD write its motion files, "python calc.py --json" in mechanical/link, mechanical/rail and mechanical/iris. Then this. In this order it runs:

    firmware_ak/tools/make_grippers.py    motion.json of all grippers -> firmware, its simulation, CONTROL.md
    registers/gen.py                      registers.json and the tip movement -> C++, Python, page of the registers
    host/make_geometry.py                 parts tables and motion.json -> tip height, mass, center of mass, forces, texts, Lua, URScript

If one of them finds a mistake it stops there. Afterwards load the new firmware into the board and home the gripper again.
Needs: pip install pyserial pytest, the CAD packages ("All steps with CAD" in dev/tools/README.md), a C++ compiler for the tests of the firmware
(g++, clang++ or pip install ziglang), and lua or texlua (or its path in LUA) for the Lua script. What is missing is named at the end, exit code 1.
No gripper: everything is calculated or simulated.
"""
import argparse
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import time
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / 'host/cobot_gripper/geometry_data.py'
ENDINGS = {'.h', '.py', '.json', '.md', '.lua', '.script'}
PYTEST = '-m', 'pytest', '-q', '-p', 'no:cacheprovider'
GENERATORS = 'firmware_ak/tools/make_grippers.py', 'registers/gen.py', 'host/make_geometry.py'
NO_CAD = 2                                   # exit code of make_geometry.py: this Python has no CAD packages, all the rest is right
QUICK = [                                    # name, folder, arguments for Python, needs a C++ compiler
    ('registers', 'registers', [*PYTEST, 'test_registers.py'], False),
    ('PC: geometry, frames, gripper', 'host', [*PYTEST, 'tests/test_geometry.py', 'tests/test_frames.py', 'tests/test_gripper.py'], False),
    ('UR', 'robot/ur', [*PYTEST], False),
    ('Dobot', 'robot/dobot_cr3', [*PYTEST], False),
    ('firmware: homing', 'firmware_ak', ['tools/run_tests.py', 'hom'], True),
    ('firmware: parking', 'firmware_ak', ['tools/run_tests.py', 'park'], True),
    ('firmware: parts', 'firmware_ak', ['tools/run_tests.py', 'part'], True),
    ('firmware: registers', 'firmware_ak', ['tools/run_tests.py', 'registers'], True),
    ('a day, firmware against the PC program', 'day', ['day.py', 'python'], True)]
LONG = [
    ('PC, all', 'host', [*PYTEST], False),
    ('ROS 2', 'ros2', [*PYTEST], False),
    ('firmware, all', 'firmware_ak', ['tools/run_tests.py'], True),
    ('the whole day', 'day', ['day.py'], True)]


def run(folder, arguments):
    """Exit code and everything it said."""
    r = subprocess.run([sys.executable, *arguments], cwd=HERE / folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding='utf-8', errors='replace', env=os.environ | {'PYTHONIOENCODING': 'utf8', 'PYTHONDONTWRITEBYTECODE': '1'})
    return r.returncode, r.stdout.rstrip()


def show(text, lines=40):
    print(*('    ' + line for line in text.splitlines()[-lines:]), sep='\n', flush=True)


def texts():
    """Every file that could change, with its text."""
    found = {}
    for folder, inside, names in os.walk(HERE):
        inside[:] = [d for d in inside if not d.startswith(('.', '__'))]
        for path in (Path(folder, n) for n in names if Path(n).suffix in ENDINGS):
            found[path] = path.read_text(encoding='utf-8', errors='replace')
    return found


def flat(value, name=''):
    if isinstance(value, dict):
        return {k: v for key, x in value.items() for k, v in flat(x, f'{name} {key}'.strip()).items()}
    return {name: value}


def numbers(text):
    names = {}
    exec(text, names)                        # only our own generated file
    return flat({k: names[k] for k in ('NUMBERS', 'DRIVE')})


def shown(value):
    return f'{value:g}' if isinstance(value, float) else f'({len(value)} values)' if isinstance(value, (list, tuple)) and len(str(value)) > 60 else str(value)


def differences(before, after):
    """What changed, as lines to read."""
    out = []
    for path in sorted(p for p in after if after[p] != before.get(p)):
        a, b = before.get(path, '').splitlines(), after[path].splitlines()
        lines = sum(max(j - i, n - m) for word, i, j, m, n in SequenceMatcher(None, a, b, False).get_opcodes() if word != 'equal')
        out.append(f'{path.relative_to(HERE).as_posix()}: {lines} lines')
    if before.get(DATA) != after[DATA]:
        a, b = numbers(before[DATA]), numbers(after[DATA])
        for name in [*a, *(n for n in b if n not in a)]:
            if a.get(name) != b.get(name):
                out.append(f'    {name}: {shown(a.get(name))} -> {shown(b.get(name))}')
    return out


def tests(which):
    """Runs them one after the other. Returns the names that failed and the ones that could not run."""
    compiler = os.environ.get('CXX') or any(map(shutil.which, ('g++', 'clang++'))) or importlib.util.find_spec('ziglang')
    failed, skipped = [], []
    for name, folder, arguments, needs in which:
        if needs and not compiler:
            skipped.append(name)
            print(f'  NOT RUN  {name}: no C++ compiler (g++ or clang++, or: pip install ziglang)')
            continue
        start = time.perf_counter()
        code, said = run(folder, arguments)
        print(f'  {"FAILED" if code else "ok":7s}  {name}, {time.perf_counter() - start:.0f} s: {said.splitlines()[-1] if said else ""}', flush=True)
        if code:
            failed.append(name)
            show(said)
            show('\n'.join(line for line in said.splitlines() if line.lstrip().startswith(('FAIL', 'WRONG'))))
        elif left := re.search(r'\d+ skipped', said.splitlines()[-1] if said else ''):
            skipped.append(f'{name} ({left[0]}, for the Lua script set LUA to the path of lua or texlua)')
    return failed, skipped


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--check', action='store_true', help='change nothing, only say what is out of date')
    p.add_argument('--all', action='store_true', help='also the long tests')
    a = p.parse_args()
    if a.check and a.all:
        p.error('--check runs no tests')

    before, bad, no_cad = texts(), [], False
    for script in GENERATORS:
        folder, name = script.rsplit('/', 1)
        print(script, flush=True)
        code, said = run(folder, [name, *(['--check'] if a.check else [])])
        show(said)
        if script == GENERATORS[-1] and code == NO_CAD:
            no_cad = True
        elif code:
            bad.append(script)
            if not a.check and script != GENERATORS[-1]:             # the last one goes on with the old CAD numbers by itself
                print(f'\nSTOPPED: {script} found a mistake, see above. The scripts after it did not run.')
                show('\n'.join(differences(before, texts())) or 'No file was changed.')
                return 1
    if a.check:
        print((f'\nOut of date or wrong: {", ".join(bad)}.' if bad else '\nEverything is up to date' + (', but the CAD part was not checked, its packages are missing.' if no_cad else '.')) + ' Nothing was changed.')
        return bool(bad)

    changed = differences(before, texts())
    print('\nWhat changed:' if changed else '\nNothing changed.')
    show('\n'.join(changed), 200) if changed else None
    print('\nTests, all simulated:', flush=True)
    failed, skipped = tests(QUICK + LONG * a.all)
    skipped += ['the CAD part, tip height and mass: its packages are missing'] * no_cad
    if skipped:
        print(f'\nNOT TESTED: {", ".join(skipped)}')
    if bad or failed:
        print(f'\nNOT GOOD: {", ".join(bad + failed)}. Do not load this firmware into a board.')
        return 1
    print('\nAll good' + ('.' if a.all else ', but the long tests did not run (--all). Run them before you load the firmware into a board.')
          + (' Then load it and home the gripper again.' if changed else ''))
    return bool(skipped)


if __name__ == '__main__':
    sys.exit(main())
