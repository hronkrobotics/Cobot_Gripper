"""All quick software tests with one command, about two minutes. No hand, board or motor needed, everything is simulated.

    python software/test.py          the quick tests
    python software/test.py --all    all tests of the firmware, too. 5 to 20 minutes more

What cannot run on this computer is named at the end, with the tool that is missing. Exit code 1 if a test failed, else 0.
Everything for Python:  pip install -e "software/host[test]"
The whole day with every robot program is a test of its own: software/day/README.md
"""
import argparse
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
PYTEST = [sys.executable, '-m', 'pytest', '-q', '-rs', '-p', 'no:cacheprovider']
SUITES = [                                          # name, folder, arguments for pytest
    ('registers', 'registers', ['test_registers.py']),
    ('Python and command line', 'host', []),
    ('Universal Robots', 'robot/ur', []),
    ('Dobot', 'robot/dobot_cr3', []),
    ('ROS 2 driver, without ROS', 'ros2', [])]
FIRMWARE = 'hom', 'park', 'part', 'registers'       # the quick ones: tests with this word in their name


def there(module):
    return importlib.util.find_spec(module) is not None


def missing():
    """What this computer does not have: (name, what does not run, how to get it, True if pytest cannot run without it)"""
    if not there('pytest'):
        yield 'pytest', 'the tests in Python', 'pip install -e "software/host[test]"', True
    if not there('serial'):
        yield 'pyserial', 'the tests in Python', 'pip install -e "software/host[test]"', True
    if not (os.environ.get('CXX') or shutil.which('g++') or shutil.which('clang++') or there('ziglang')):
        yield 'a C++ compiler', 'the firmware', 'g++ or clang++, or: pip install ziglang', False
    if not (os.environ.get('LUA') or any(map(shutil.which, ('lua', 'lua5.4', 'lua5.3', 'lua5.1', 'luajit', 'texlua')))):
        yield 'Lua', 'the Lua script of the Dobot', 'lua or texlua on the PATH, or its full path in the variable LUA', False
    if not there('pymodbus'):
        yield 'pymodbus', 'one test of the registers against another Modbus program', 'pip install pymodbus', False
    if not there('matplotlib'):
        yield 'matplotlib', 'one test of the plots', 'pip install matplotlib', False


def run(command, folder):
    """Exit code, output, seconds"""
    start = time.time()
    r = subprocess.run(list(map(str, command)), cwd=HERE / folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding='utf-8', errors='replace', env=os.environ | {'PYTHONIOENCODING': 'utf8', 'PYTHONDONTWRITEBYTECODE': '1'})
    return r.returncode, r.stdout.rstrip(), time.time() - start


def firmware(everything):
    """Builds the tests of the firmware once, then runs them"""
    sys.path.insert(0, str(HERE / 'firmware_ak/tools'))
    import run_tests
    start = time.time()
    try:
        program = run_tests.build(sorted((run_tests.ROOT / 'test').glob('*.cpp')), 'tests')
    except SystemExit as e:                         # build() stops with a text when something does not compile
        return 1, str(e), time.time() - start
    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(lambda word: run([program, *word], 'firmware_ak'), [()] if everything else [(w,) for w in FIRMWARE]))
    return max(abs(d[0]) for d in done), '\n'.join(d[1] for d in done), time.time() - start


def count(text, word):
    return sum(map(int, re.findall(rf'(\d+) {word}', '\n'.join(q for q in text.splitlines() if re.search(r'\d+ passed|\d+ failed|\d+ skipped', q)))))


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--all', action='store_true', help='all tests of the firmware, too')
    everything = ap.parse_args().all
    gone = list(missing())
    jobs = {}
    if not any(needed for *_, needed in gone):
        jobs |= {name: lambda f=folder, a=arguments: run([*PYTEST, *a], f) for name, folder, arguments in SUITES}
    if not any(name == 'a C++ compiler' for name, *_ in gone):
        jobs['firmware, all' if everything else 'firmware, quick part'] = lambda: firmware(everything)
    print(f'{len(jobs)} groups of tests, all at the same time. A hand is not needed.\n', flush=True)
    bad, passed, failed, reasons = [], 0, 0, []
    with ThreadPoolExecutor(6) as pool:
        futures = {pool.submit(job): name for name, job in jobs.items()}
        for f in as_completed(futures):
            code, text, seconds = f.result()
            good, wrong, skipped = count(text, 'passed'), count(text, 'failed'), count(text, 'skipped')
            passed, failed = passed + good, failed + wrong
            ok = code == 0 and good and not wrong
            print(f'{"ok    " if ok else "FAILED"} {futures[f]:28} {good:4} passed' + (f', {wrong} failed' if wrong else '') + (f', {skipped} skipped' if skipped else '') + f', {seconds:.0f} s', flush=True)
            reasons += [re.sub(r'^SKIPPED \[\d+\] ', '', q) for q in text.splitlines() if q.startswith('SKIPPED')]
            if not ok:
                bad.append((futures[f], text))
    for name, text in bad:
        print(f'\n{name}, the last lines:', *('    ' + q for q in text.splitlines()[-40:]), sep='\n')
    if reasons:
        print('\nSkipped:', *('    ' + q for q in reasons), sep='\n')
    if gone:
        print('\nMissing on this computer:', *(f'    {name}: {what} did not run. {how}' for name, what, how, _ in gone), sep='\n')
    print(f'\n{passed} tests passed, {failed} failed.' + (' Look above.' if bad else '' if not gone else ' The rest needs the tools above.') + ' All of it is simulated, no real hand was tested.')
    return int(bool(bad) or not jobs)


if __name__ == '__main__':
    sys.exit(main())
