"""Builds study.cpp with the real controller, runs it, prints the tables and draws contact.png. Takes some minutes.

python study.py            needs the same C++ compiler as tools/run_tests.py; matplotlib for the picture
Simulated. Nothing was measured.
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'tools'))
sys.dont_write_bytecode = True
from run_tests import build  # noqa: E402

INK, SOFT, GRID = '#191919', '#666666', '#e7e7e7'
COLOURS = {25: '#86b6ef', 50: '#257de0', 100: '#0d366b'}         # one hue, light to dark = slow to fast


def draw(trace):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = list(csv.DictReader(open(trace, encoding='utf-8')))
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=160)
    ax.axhline(10, color=SOFT, lw=1, ls=(0, (4, 3)))
    ax.text(302, 10, 'asked: 10 N', va='center', color=SOFT, fontsize=9)
    for speed, colour in COLOURS.items():
        x = [float(r['ms']) for r in rows if float(r['speed']) == speed and float(r['ms']) <= 300]
        y = [float(r['force']) for r in rows if float(r['speed']) == speed and float(r['ms']) <= 300]
        ax.plot(x, y, color=colour, lw=2, solid_capstyle='round', label=f'{speed} mm/s')
        top = max(y)
        at = x[y.index(top)]
        if speed > 25:
            ax.plot([at], [top], 'o', ms=8, color=colour, mec='white', mew=2)
            ax.annotate(f'{speed} mm/s: {top:.0f} N', (at, top), xytext=(10, 5), textcoords='offset points', color=INK, fontsize=9)
        else:
            ax.annotate(f'{speed} mm/s: {top:.0f} N', (100, y[100]), xytext=(0, -16), textcoords='offset points', color=INK, fontsize=9)
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 29)
    ax.set_xlabel('ms after the first touch', color=SOFT, fontsize=9)
    ax.set_ylabel('force on each finger, N', color=SOFT, fontsize=9)
    ax.set_title('Rail gripper closing on a hard part, simulated', loc='left', color=INK, fontsize=11)
    ax.grid(axis='y', color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SOFT, labelsize=9, length=0)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(GRID)
    fig.subplots_adjust(left=0.08, right=0.86, top=0.9, bottom=0.13)
    fig.savefig(HERE / 'contact.png', facecolor='white')


if __name__ == '__main__':
    program = build([HERE / 'study.cpp'], 'study')
    trace = program.parent / 'trace.csv'
    text = subprocess.run([str(program), str(trace)], capture_output=True, text=True, check=True)
    for block in text.stdout.split('#')[1:]:
        title, _, body = block.partition('\n')
        print(f'\n{title}')
        table = list(csv.reader(io.StringIO(body)))
        wide = [max(len(r[i]) for r in table) for i in range(len(table[0]))]
        for r in table:
            print('  '.join(c.ljust(n) for c, n in zip(r, wide)))
    print(text.stderr)
    draw(trace)
