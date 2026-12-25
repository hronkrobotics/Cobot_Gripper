"""Builds and runs all tests on this computer. No motor and no board needed.

python run_tests.py            all tests
python run_tests.py power      only tests with "power" in the name

It needs a C++17 compiler: the one named in CXX, else g++ or clang++, else "pip install ziglang".
"""
import atexit
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBS = [ROOT / 'lib' / name / 'src' for name in ('ak45_can', 'grip_control', 'gripper_app')]
FLAGS = ['-std=gnu++17', '-O2', '-D_USE_MATH_DEFINES', '-Wall', '-Wextra', '-Wshadow',
         *(f'-I{p}' for p in (*LIBS, ROOT / 'test', ROOT / 'test' / 'fake'))]
CORE_FLAGS = ['-Wdouble-promotion']             # the board calculates double in software, that is slow


def compiler():
    if os.environ.get('CXX'):
        return os.environ['CXX'].split()
    for name in ('g++', 'clang++'):
        if shutil.which(name):
            return [name]
    if importlib.util.find_spec('ziglang'):
        return [sys.executable, '-m', 'ziglang', 'c++']
    sys.exit('No C++ compiler found. Install g++ or clang++, or run: pip install ziglang')


def build(sources, name):
    cxx = compiler()
    if os.environ.get('GRIPPER_TEST_BUILD'):
        out = Path(os.environ['GRIPPER_TEST_BUILD']) / name
        out.mkdir(parents=True, exist_ok=True)
    else:                                       # a folder for each run. In a shared one two runs at once mix their files and test the wrong firmware
        out = Path(tempfile.mkdtemp(prefix=f'gripper_{name}_'))
        atexit.register(shutil.rmtree, out, ignore_errors=True)
    core = [f for lib in LIBS for f in sorted(lib.glob('*.cpp'))]

    def one(source):
        target = out / (source.stem + '.o')
        extra = CORE_FLAGS if source in core else []
        r = subprocess.run([*cxx, *FLAGS, *extra, '-c', str(source), '-o', str(target)], capture_output=True, text=True)
        if r.returncode or r.stderr.strip():
            print(r.stderr)
        if r.returncode:
            sys.exit(f'{source.name} does not compile')
        return target

    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        objects = list(pool.map(one, core + list(sources)))
    program = out / (name + ('.exe' if os.name == 'nt' else ''))
    static = ['-static'] if os.name == 'nt' and 'g++' in cxx[0] else []
    r = subprocess.run([*cxx, *map(str, objects), *static, '-o', str(program)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'linking failed:\n{r.stderr}')
    return program


if __name__ == '__main__':
    program = build(sorted((ROOT / 'test').glob('*.cpp')), 'tests')
    sys.exit(subprocess.run([str(program), *sys.argv[1:2]]).returncode)
