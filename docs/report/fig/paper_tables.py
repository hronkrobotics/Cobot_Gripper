"""Tables and numbers of the paper (OLGA_report.tex) that report_figures.py does not make. Reads the parts lists, the expected values of the bench tests and the picking runs.

    python docs/report/fig/paper_tables.py

Writes paper_tab_bom.tex, paper_tab_plan.tex and paper_numbers.tex beside itself. Needs scipy."""
import csv
import json
import math
import os
import re

from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HEAD = '% written by python docs/report/fig/paper_tables.py, do not edit by hand\n'


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf8') as f:
        return f.read()


def write(name, s):
    with open(os.path.join(HERE, name), 'w', encoding='utf8', newline='\n') as f:
        f.write(HEAD + s)


# ---------------------------------------------------------------- bill of materials: the rows of both parts lists in groups
# designator, component, what the rows are called in the lists, material type
GROUPS = [
    ('Motor', 'Geared CAN motor with driver, AK45-10 V3.0 KV75', r'Motor CubeMars', 'Other: motor'),
    ('Adapter', 'USB adapter to set up the motor, RUBIK LINK V3.0', r'Setup adapter', 'Semi-conductor'),
    ('Robot Plate', 'Plate on the robot flange, machined', r'Robot Plate', 'Metal'),
    ('Cam Disc', 'Disc with two spiral grooves, machined', r'Cam Disc', 'Metal'),
    ('Lever Plate', 'Lever plates, right and left, machined', r'Lever Plates', 'Metal'),
    ('Hub', 'Hub of the gear, machined', r'Hub', 'Metal'),
    ('Jaw', 'Jaws, machined', r'Jaw', 'Metal'),
    ('Motor Plate, Deck', 'Sheet parts, cut', r'Motor Plate|Deck', 'Metal'),
    ('Foot Strip', 'Strips for the side screws, cut', r'Foot Strip', 'Metal'),
    ('Bearings', 'Ball bearings 688-2RS and 695', r'Ball bearing', 'Metal'),
    ('Rails', 'Linear rails MGN9, 150 mm, with one block each', r'Linear rail', 'Metal'),
    ('Gear, racks', 'Pinion with 24 teeth and two racks, module 1', r'Rack|Pinion', 'Metal'),
    ('Springs', 'Compression springs (Link), extension springs to cut (Rail)', r'Compression spring|Extension spring', 'Metal'),
    ('Pins', 'Axle pins, dowels, threaded sleeves, shims', r'Axle pin|Dowel pin|Threaded sleeve|Shim ring', 'Metal'),
    ('Fasteners', 'Screws, nuts, washers, heat-set inserts', r'M[\d.]+ (x|washer|flange nut|hex nut|heat-set)', 'Metal'),
    ('Consumables', 'Glues, thread lock, grease, rubber strip, cable ties', r'Lithium grease|Loctite|Epoxy|Super glue|Rubber strip|Cable tie', 'Polymer'),
    ('Board', 'All parts of the control board', r'\[?Parts for the board', 'Semi-conductor'),
    ('Cables', 'Robot cable M8 with 8 pins, bare motor plug XT30(2+2)', r'Robot cable|Motor plug', 'Other: cable'),
    ('Printed parts', 'PET-CF filament, 1 kg', r'PET-CF', 'Composite'),
    ('Pads, flaps', 'TPU 95A filament, 1 kg', r'TPU', 'Polymer'),
    ('Delivery', 'From the motor maker and two part shops', r'From JLC', ''),
]


def parts(page):
    out = []
    for line in read(page).splitlines():
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) != 5 or c[0] in ('Part', '---') or c[0].startswith('**') and 'Total' not in c[0]:
            continue
        cost = float(c[2].strip('*').replace(',', ''))
        out.append((c[0], c[1], cost, re.findall(r'\[([^\]]+)\]', c[3])))
    total = [r for r in out if 'Total' in r[0]][0][2]
    out = [r for r in out if 'Total' not in r[0]]
    assert abs(sum(r[2] for r in out) - total) < .02, page
    return out, total


def bom():
    shop = {'the list': 'DigiKey and others', 'settings': None}
    lists = [parts('bom/OLGA_LINK.md'), parts('bom/OLGA_RAIL.md')]
    used, lines = set(), ''
    for name, what, find, material in GROUPS:
        hit = [[r for r in L if re.match(find, r[0])] for L, t in lists]
        for i in (0, 1):
            for r in hit[i]:
                assert (i, r[0]) not in used, r[0]
                used.add((i, r[0]))
        n = []
        for h in hit:
            q = [r[1] for r in h]
            n.append('--' if not h else q[0] if re.search(r' g$', q[0]) else '' if not q[0] else str(sum(int(x) for x in q)))
        cost = [sum(r[2] for r in h) for h in hit]
        where = []
        for r in hit[0] + hit[1]:
            for s in r[3][:1]:
                s = shop.get(s, s)
                if s and s not in where:
                    where.append(s)
        one = ''
        for i in (0, 1):                                                       # price of one piece, only where a row is one kind of part
            if len(hit[i]) == 1 and n[i].isdigit() and not one:
                one = f'{cost[i] / int(n[i]):,.2f}'
        if len(hit[0]) > 1 or len(hit[1]) > 1 or name == 'Springs':
            one = 'various'
        if name == 'Consumables':                                              # 1 tube, 10 cable ties: a sum of pieces says nothing
            n = ['set', 'set']
        if name in ('Printed parts', 'Pads, flaps'):
            one = f'{cost[0]:,.2f}'
        lines += f"{name} & {what} & {n[0]} & {n[1]} & {one} & {cost[0]:,.2f} & {cost[1]:,.2f} & {', '.join(where)} & {material} \\\\ \\hline\n".replace(' & 0.00', ' & --')
    for i, (L, t) in enumerate(lists):
        rest = [r[0] for r in L if (i, r[0]) not in used]
        assert not rest, rest
    lines += f"\\multicolumn{{5}}{{|l|}}{{\\textbf{{Together, before tax and some delivery}}}} & \\textbf{{{lists[0][1]:,.0f}}} & \\textbf{{{lists[1][1]:,.0f}}} & & \\\\ \\hline\n"
    write('paper_tab_bom.tex', lines)


# ---------------------------------------------------------------- planned measurements. Tool and repeats: dev/tests/protocols
PLAN = [
    ('Samples, no hand needed', [
        ('bend_flat', 'Bending strength of printed bars, along the layers', 'bars 80 x 10 x 4 mm on two rods, bucket, scale', '10 bars'),
        ('bend_up', 'The same, across the layers', 'the same', '10 bars'),
        ('insert_pull', 'Force that pulls an M3 insert out', 'lever 5 to 1, bucket, scale', '8 blocks'),
        ('seat_sink', 'Bearing seat after 100 N for 24 h', 'caliper, weight', '5 prints')]),
    ('Motor and power cut', [
        ('torque_per_amp', 'Torque of the motor for each ampere', 'lever, scale, multimeter', '4 each'),
        ('shut_time', 'Time to close after a power cut', 'slow motion video, 240 pictures/s', '5'),
        ('cut_firm', 'Force that stays on a 40 mm part after a power cut', 'force block with lever 3 to 1, scale', '5 each'),
        ('cut_drops', '1 kg part dropped after a power cut', 'hand on the stand, foam below', '30 tries')]),
    ('Play, stiffness, repeatability', [
        ('play', 'Play of one fingertip', 'dial indicator 0.01 mm, pull of 2 and 5 N', '6 each'),
        ('flex_50', 'Bend of one fingertip from 0 to 50 N', 'dial indicator, luggage scale', '4 each'),
        ('repeat_3s', 'Repeatability of the opening, three standard deviations', 'caliper 0.01 mm, random order', '60 moves')]),
    ('Force, time and heat', [
        ('force_slope', 'Measured force divided by the commanded force', 'force block, scale', '4 each'),
        ('force_scatter', 'Scatter of the force, two standard deviations', 'the same', '4 each'),
        ('force_even', 'Largest difference of the force between the openings', 'the same with two spacers', '6 each'),
        ('peak_100', 'First peak at 100 mm/s, 10 N asked', 'load cell, 80 readings/s', '6'),
        ('stroke_close', 'Full stroke, closing', 'slow motion video', '4 each'),
        ('plastic_max', 'Hottest printed part while 50 N are held', 'four wire sensors', '1 run'),
        ('false_stops', 'Strokes that stop although nothing is there', 'log of the board', '300')]),
    ('Use and wear', [
        ('mu_steel', 'Friction of the pad on dry steel', 'luggage scale, 30 N of grip', '16 each'),
        ('bump_shift', 'Lasting shift after 5 bumps of 50 N', 'dial indicator', '5 each'),
        ('pick_ok', 'Parts picked at the first try, ten household parts', 'robot, bin', '24 bins'),
        ('wear_play', 'Play gained in up to 100,000 cycles', 'dial indicator', '5 each'),
        ('wear_force', 'Change of the force at 50 N in the same time', 'force block, scale', '5 each')]),
]


def plan():
    V = json.loads(read('dev/tests/expected.json'))['values']
    f = lambda x: (f'{x:,.3g}' if abs(x) < 1000 else f'{x:,.0f}').replace('-', '\\textminus{}') if isinstance(x, (int, float)) else x

    def stop(v, how):
        s = v['stop']
        return f'outside {f(s[0])} to {f(s[1])}' if isinstance(s, list) else f'{how} {f(s)}'
    lines = ''
    for title, rows in PLAN:
        lines += f'\\multicolumn{{8}}{{|l|}}{{\\textit{{{title}}}}} \\\\ \\hline\n'
        for key, what, tool, n in rows:
            v = V[key]
            unit = {'C': '\\textdegree{}C', '%': '\\%', 'N m/A': 'N\\,m/A', '': ''}.get(v['unit'], v['unit'])
            val = lambda h: 'not known' if v[h]['value'] is None else f"{f(v[h]['value'])} \\textpm{{}} {f(v[h]['accept'])}"
            a, b = stop(v['link'], v['stop_if']), stop(v['rail'], v['stop_if'])
            lines += f"{v['test']} & {what}{', ' + unit if unit else ''} & {tool} & {n} & {val('link')} & {'--' if key == 'seat_sink' else val('rail')} & {a if a == b or key == 'seat_sink' else a + ' / ' + b.split()[-1]} & not measured \\\\ \\hline\n".replace(' x ', ' $\\times$ ')
    write('paper_tab_plan.tex', lines)


# ---------------------------------------------------------------- picking: spread of the simulated bins and how many real bins are needed
def bins(want, a, b, power=.8):
    """bins per hand to see a difference of `want` parts between two hands with the spreads a and b, two-sided t test (Welch), 5 %"""
    n = 3
    while True:
        se = math.sqrt((a * a + b * b) / n)
        df = (a * a / n + b * b / n) ** 2 / ((a * a / n) ** 2 / (n - 1) + (b * b / n) ** 2 / (n - 1))
        t = stats.t.ppf(.975, df)
        if 1 - stats.nct.cdf(t, df, want / se) >= power:
            return n
        n += 1


def same(margin, a, b, power=.8):
    """bins per hand to show that two equal hands differ by less than `margin`, two one-sided t tests, 5 % each"""
    n = 3
    while True:
        se = math.sqrt((a * a + b * b) / n)
        df = 2 * n - 2
        if 2 * stats.t.cdf(margin / se - stats.t.ppf(.95, df), df) - 1 >= power:
            return n
        n += 1


def numbers():
    N = {}
    page = read('dev/simulation/mujoco/README.md')
    sign = lambda x: x.replace('-', '\\textminus{}')
    for b in ('shallow', 'deep'):
        got = {}
        for h in ('link', 'rail'):
            with open(os.path.join(ROOT, f'dev/simulation/mujoco/results/{h}/{b}/runs.csv'), encoding='utf8') as f:
                got[h] = {r['seed']: int(r['own_grip']) for r in csv.DictReader(f)}                # without parts that only came along
        d = [got['link'][s] - got['rail'][s] for s in got['link']]
        high = {'shallow': 55, 'deep': 120}[b]                                 # the interval on that page: whole runs drawn again
        diff, low, top = re.search(rf'\| bin {high} mm high \| OLGA Link against OLGA Rail \| ([-+.\d]+) \| ([-+.\d]+) to ([-+.\d]+) \|', page).groups()
        assert abs(float(diff) - sum(d) / len(d)) < .006, (diff, sum(d) / len(d))
        N |= {f'use.{b}_diff': sign(f'{float(diff):+.1f}'), f'use.{b}_low': sign(low), f'use.{b}_high': sign(top)}
        for h in ('link', 'rail'):
            x = list(got[h].values())
            N |= {f'use.{b}_{h}': f'{sum(x) / len(x):.1f}', f'use.{b}_{h}_sd': f'{stats.tstd(x):.1f}'}
        s = [stats.tstd(list(got[h].values())) for h in ('link', 'rail')]
        N |= {f'use.{b}_bins': str(bins(1.5, *s)), f'use.{b}_same': str(same(1.5, *s))}
    with open(os.path.join(ROOT, 'dev/simulation/mujoco/results/link/shallow/left_over.csv'), encoding='utf8') as f:
        left = [r['in_the_way'] for r in csv.DictReader(f)]
    N |= {'left.link_all': str(len(left)), 'left.link_wall': str(left.count('the bin wall'))}
    size = []
    for h in ('link', 'rail'):
        s = read(f'dev/simulation/fea/olga/results/{h}.json')
        size += [int(x) for x in re.findall(r'"(?:dof|unknowns|n_dof)": (\d+)', s)]
    N |= {'fea.dof_low': f'{round(min(size), -3):,}', 'fea.dof_high': f'{round(max(size), -3):,}'}
    write('paper_numbers.tex', ''.join(f'\\olgadef{{{k}}}{{{v}}}\n' for k, v in N.items()))
    print(N)


if __name__ == '__main__':
    bom()
    plan()
    numbers()
