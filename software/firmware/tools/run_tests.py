"""Build and run the firmware tests on this computer. No gripper and no board needed.

python tools/run_tests.py             all tests, about half a minute
python tools/run_tests.py homing      only tests with "homing" in the name

The tests run the real firmware core against a simulated motor, screw, linkage, part and encoder.
It needs a C++17 compiler: g++ or clang++ on the PATH, or "pip install ziglang", which brings one along.
"""
import importlib.util
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / 'lib' / 'gripper_core' / 'src'
TESTS = ROOT / 'test' / 'test_core'
JOBS = min(4, os.cpu_count() or 1)
FLAGS = ['-std=c++17', '-O2', '-D_USE_MATH_DEFINES', '-Wall', '-Wextra', '-Wshadow', f'-I{CORE}', f'-I{TESTS}']


def compiler():
    chosen = os.environ.get('CXX')
    if chosen:
        return chosen.split()
    for name in ('g++', 'clang++'):
        if shutil.which(name):
            return [name]
    if importlib.util.find_spec('ziglang'):
        return [sys.executable, '-m', 'ziglang', 'c++']
    sys.exit('No C++ compiler found. Install g++ or clang++, or run: pip install ziglang')


def newest_header():
    return max(p.stat().st_mtime for folder in (CORE, TESTS) for p in folder.glob('*.h'))


def build():
    """Compile what changed and link. Returns the path of the test program."""
    cxx = compiler()
    name = re.sub(r'\W', '', ''.join(cxx))[-20:]
    out = Path(os.environ.get('GRIPPER_TEST_BUILD', Path(tempfile.gettempdir()) / 'gripper_tests')) / name
    out.mkdir(parents=True, exist_ok=True)
    headers = newest_header()

    def compile_one(source):
        target = out / (source.stem + '.o')
        if target.exists() and target.stat().st_mtime > max(headers, source.stat().st_mtime):
            return target, ''
        r = subprocess.run([*cxx, *FLAGS, '-c', str(source), '-o', str(target)], capture_output=True, text=True)
        if r.returncode:
            target.unlink(missing_ok=True)
            sys.exit(f'{source.name} does not compile:\n{r.stderr}')
        return target, r.stderr

    sources = sorted(CORE.glob('*.cpp')) + sorted(TESTS.glob('*.cpp'))
    with ThreadPoolExecutor(JOBS) as pool:
        done = list(pool.map(compile_one, sources))
    warnings = ''.join(text for _, text in done).strip()
    if warnings:
        print(warnings)
    program = out / ('gripper_tests.exe' if os.name == 'nt' else 'gripper_tests')
    extra = ['-static'] if os.name == 'nt' and 'g++' in cxx[0] else []       # runs without the DLLs of the compiler
    r = subprocess.run([*cxx, *(str(o) for o, _ in done), *extra, '-o', str(program)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'linking failed:\n{r.stderr}')
    return program


def run(program, name=''):
    """Run the tests, several at a time. Returns the text lines of the report."""
    calls = [[str(program), name]] if name else [[str(program), '--part', str(i), str(JOBS)] for i in range(JOBS)]
    with ThreadPoolExecutor(JOBS) as pool:
        results = list(pool.map(lambda c: subprocess.run(c, capture_output=True, text=True, timeout=600), calls))
    for r in results:
        if r.returncode not in (0, 1):
            print(f'FAIL the test program crashed (exit code {r.returncode})')
    return [line for r in results for line in r.stdout.splitlines()]


def check_constants():
    """Compare the linkage constants in the header with mechanical/design/params.py."""
    r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'gen_params.py'), '--check'], capture_output=True, text=True)
    good = r.returncode == 0
    print(f'{"PASS" if good else "FAIL"} constants_match_the_mechanics ({r.stdout.strip()})')
    return good


def check_linkage():
    """The linkage equations once more in Python, straight from params.py, against the drawing at both ends."""
    source = ROOT.parents[1] / 'mechanical' / 'design'
    if not (source / 'params.py').exists():
        return True
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(source))
    import params as p
    header = (CORE / 'gripper_params.h').read_text(encoding='utf-8')
    value = {k: float(v) for k, v in re.findall(r'constexpr float (\w+) = ([-\d.e]+)f;', header)}

    def opening(s):
        angle = value['THETA_CLOSED'] + s / value['SECTOR_RADIUS']
        return 2 * (value['PIVOT_X'] + value['LINK'] * math.sin(angle) - value['PAD_TO_PIN'])

    good = abs(opening(0)) < 1e-3 and abs(opening(value['RACK_TRAVEL']) - p.STROKE) < 1e-3
    print(f'{"PASS" if good else "FAIL"} linkage_ends (0 mm of rack: {opening(0):.4f} mm open, '
          f'{value["RACK_TRAVEL"]:.3f} mm of rack: {opening(value["RACK_TRAVEL"]):.4f} mm open)')
    return good


def main(name=''):
    start = time.time()
    good = check_constants() and check_linkage()
    lines = run(build(), name)
    print('\n'.join(lines))
    passed, bad = (sum(line.startswith(word) for line in lines) for word in ('PASS', 'FAIL'))
    print(f'\n{passed} passed, {bad} failed, {time.time() - start:.0f} s')
    return 0 if good and passed and not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ''))
