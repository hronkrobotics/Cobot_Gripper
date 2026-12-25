"""Splits a saved terminal log into two CSV files for a spreadsheet: samples ("s" lines) and moves ("m" lines).

    python tools/split_log.py logs/device-monitor-<date>-<time>.log
"""
import sys
from pathlib import Path


def split(log):
    lines = log.read_text(encoding='utf-8', errors='replace').splitlines()
    for letter, name in (('s', 'samples'), ('m', 'moves')):
        rows = [line for line in lines if line.startswith(letter + ',') and line.count(',') == 13]     # only whole lines
        heads = [row for row in rows if 'target_mm' in row]            # every test prints its own, one is enough
        values = [row for row in rows if 'target_mm' not in row]
        out = log.with_name(f'{log.stem}_{name}.csv')
        out.write_text('\n'.join(heads[:1] + values) + '\n', encoding='utf-8')
        print(f'{out}: {len(values)} {name}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for name in sys.argv[1:]:
        split(Path(name))
