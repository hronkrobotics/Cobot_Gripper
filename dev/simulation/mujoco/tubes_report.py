"""The tables of the tube tests. Reads results/tubes/*.csv, writes results/tubes/summary.json, results/tubes/numbers_tubes.json (the numbers
that other pages, the report and the website use) and the tables in TUBES.md.

    python tubes_report.py            the runs that count
    python tubes_report.py --quick    the few runs in results_quick/, only on the screen

What is counted was fixed in TUBES.md before the runs. The pictures are drawn from summary.json by dev/tools/results/round_parts.py.
"""
import argparse
import csv
import json
import re

import numpy as np

import common
import tubes

HANDS = tubes.HANDS
NAME = dict(link='OLGA Link', rail='OLGA Rail', iris='OLGA Iris')
NEAR, CENTRED = 3.0, 1.0                                                 # mm: beside the mark in test 4, beside the middle of the hand in test 1
PAIRS = (('iris', 'link'), ('iris', 'rail'), ('rail', 'link'))
DRAWS = 10000


def load(path):
    def value(v):
        try:
            return float(v)
        except ValueError:
            return v
    with open(path, encoding='utf-8') as f:
        return [{k: value(v) for k, v in r.items()} for r in csv.DictReader(f)]


def interval(x, seed=0):
    """mean and 95 % interval of numbers that belong to whole tables. The interval comes from drawing whole tables again, 10,000 times"""
    x = np.asarray(x, float)
    i = np.random.default_rng(seed).integers(0, len(x), (DRAWS, len(x)))
    return [float(x.mean()), *np.percentile(x[i].mean(1), (2.5, 97.5)).tolist()]


def choose(R, **k):
    return [r for r in R if all(r[a] == b for a, b in k.items())]


# ---- the four tests ---------------------------------------------------------------------------------------------------------------------------
def off(R):
    """test 1: for every hand, tube, friction and number of grips: how far beside the middle, for every distance before the grip"""
    out = []
    for h in HANDS:
        for twice in (0, 1):
            for D in sorted({r['D'] for r in R}):
                for mu in sorted({r['mu'] for r in R}):
                    Q = choose(R, hand=h, D=D, mu=mu, twice=twice)
                    if not Q:
                        continue
                    E = sorted({r['e'] for r in Q if r['e']})
                    rows = [dict(e=e, mean=float(np.mean(x)), worst=max(x), worst_from=choose(Q, e=e)[int(np.argmax(x))]['phi'], worst_held=max(r['beside_mm'] for r in choose(Q, e=e) if r['held']),
                                 lost=sum(not r['held'] for r in choose(Q, e=e)), centred=sum(v <= CENTRED for v in x), of=len(x))
                            for e in E for x in [[r['beside_mm'] for r in choose(Q, e=e)]]]
                    good = [q['e'] for i, q in enumerate(rows) if all(p['centred'] == p['of'] for p in rows[:i + 1])]
                    if (D, mu) == (40, .4):                              # for the picture from above: direction before the grip, place after it
                        for q in rows:
                            q['points'] = [[r['phi'], r['x_mm'], r['y_mm']] for r in choose(Q, e=q['e']) if r['held']]
                    out.append(dict(hand=h, D=D, mu=mu, twice=twice, rows=rows, always_centred_up_to=max(good, default=0.0), not_held=sum(not r['held'] for r in Q), runs=len(Q)))
    return out


def pull(R):
    """test 2: the weakest and the strongest direction. And the check of the simulation: straight down"""
    out = []
    for h in HANDS:
        for way in ('middle', 'end'):
            for D in sorted({r['D'] for r in R}):
                for mu in sorted({r['mu'] for r in R}):
                    Q = sorted(choose(R, hand=h, D=D, mu=mu, way=way), key=lambda r: r['slips_at_N'])
                    if Q:
                        out.append(dict(hand=h, D=D, mu=mu, way=way, weakest=Q[0]['slips_at_N'], weakest_at=Q[0]['psi'], strongest=Q[-1]['slips_at_N'], strongest_at=Q[-1]['psi'],
                                        all_fingers_N=float(np.mean([r['total_N'] for r in Q])), by_direction=[[r['psi'], r['slips_at_N']] for r in sorted(Q, key=lambda r: r['psi'])]))
    down = [dict(hand=r['hand'], D=r['D'], mu=r['mu'], slips_at=r['slips_at_N'], friction_x_force=r['mu'] * r['total_N'], ratio=r['slips_at_N'] / (r['mu'] * r['total_N'])) for r in R if r['way'] == 'down']
    return out, down


def table(R):
    """test 4. One entry for every setting and hand, and the differences between the hands on the same tables"""
    cases = sorted({(r['gap'], r['sees'], r['twice'], r['mu']) for r in R}, key=lambda c: (c[1] != 6, c[2], c[3] != .4, c[3], c[0]))
    out, diff = [], []
    for gap, sees, twice, mu in cases:
        k, S = dict(gap=gap, sees=sees, twice=twice, mu=mu), {}
        for h in HANDS:
            Q = choose(R, hand=h, **k)
            if not Q:
                continue
            T = {s: choose(Q, seed=s) for s in sorted({r['seed'] for r in Q})}
            near = lambda r: r['state'] == 'on its mark' and r['beside_mark_mm'] <= NEAR
            S[h] = {s: np.mean([near(r) for r in q]) for s, q in T.items()}
            b = sorted(r['beside_mark_mm'] for r in Q if r['state'] == 'on its mark')
            seen = [[round(r['dx_mm'], 2), round(r['dy_mm'], 2)] for r in Q if r['state'] == 'on its mark'] if (sees, twice, mu) == (6, 0, .4) else []      # for the picture from above
            full = [q[0]['total_s'] for q in T.values() if all(r['state'] == 'on its mark' for r in q)]
            why = {}
            for r in Q:
                if r['state'] != 'on its mark':
                    why[r['why']] = why.get(r['why'], 0) + 1
            out.append(k | dict(hand=h, tables=len(T), tubes=len(Q), near=sum(map(near, Q)), further=sum(r['state'] == 'on its mark' and not near(r) for r in Q), left=sum(r['state'] == 'left' for r in Q),
                                fallen=sum(r['state'] == 'fallen' for r in Q), share=interval(list(S[h].values())), beside=dict(median=float(np.median(b)), p95=float(np.percentile(b, 95)), max=b[-1]) if b else None,
                                second_try=sum(r['tries'] > 1 for r in Q), whole_tables=len(full), table_s=float(np.median(full)) if full else None, why=why, places=seen))
        for a, b in PAIRS:
            if a in S and b in S:
                d = interval([S[a][s] - S[b][s] for s in S[a] if s in S[b]])
                diff.append(k | dict(first=a, second=b, difference=d, clear=bool(d[1] > 0 or d[2] < 0)))
    return out, diff


def numbers(S):
    """single numbers for sentences elsewhere: name -> [value, digits]. Filled in by dev/tools/text_numbers.py, dev/tools/report.py and the website"""
    N, one = {}, lambda rows, **k: next(iter(choose(rows, **k)))
    N['tubes.tubes_total'], N['tubes.tables_total'] = [sum(t['tubes'] for t in S['table']), 0], [sum(t['tables'] for t in S['table']), 0]
    N['tubes.gap_mm'], N['tubes.camera_mm'], N['tubes.near_mm'] = [25, 0], [tubes.SEES, 0], [NEAR, 0]
    N['tubes.runs_off'], N['tubes.runs_pull'] = [S['runs']['off'], 0], [S['runs']['pull'], 0]
    main = dict(sees=6, twice=0, mu=.4)
    for h in HANDS:
        m = one(S['table'], hand=h, gap=25, **main)
        N['tubes.tables'], N['tubes.per_hand'] = [m['tables'], 0], [m['tubes'], 0]
        for k, v in zip(('near', 'near_low', 'near_high'), m['share']):
            N[f'tubes.{h}_{k}_percent'] = [100 * v, 0]
        N[f'tubes.{h}_near'] = [m['near'], 0]
        N[f'tubes.{h}_beside_median_mm'], N[f'tubes.{h}_beside_max_mm'], N[f'tubes.{h}_table_s'] = [m['beside']['median'], 1], [m['beside']['max'], 1], [m['table_s'], 0]
        for name, t in [(f'gap{g}', one(S['table'], hand=h, gap=g, **main)) for g in (10, 15, 35)] + [(f'mu{round(10 * mu)}', one(S['table'], hand=h, gap=25, sees=6, twice=0, mu=mu)) for mu in (.2, .6)] + \
                [('twice', one(S['table'], hand=h, gap=35, sees=6, twice=1, mu=.4)), ('right', one(S['table'], hand=h, gap=25, sees=0, twice=0, mu=.4))]:
            N[f'tubes.{h}_{name}_percent'], N[f'tubes.{h}_{name}_near'], N[f'tubes.{h}_{name}_left'] = [100 * t['share'][0], 0], [t['near'], 0], [t['left'] + t['fallen'], 0]
            if name == 'twice':
                N[f'tubes.{h}_twice_s'], N[f'tubes.{h}_once_s'] = [t['table_s'], 0], [one(S['table'], hand=h, gap=35, **main)['table_s'], 0]
                N[f'tubes.{h}_twice_longer_percent'] = [100 * (t['table_s'] / one(S['table'], hand=h, gap=35, **main)['table_s'] - 1), 0]
        for q in choose(S['off'], hand=h, mu=.4):
            g, D = 'twice_' * q['twice'], round(q['D'])
            N[f'tubes.{h}_{g}centres_{D}_mm'] = [q['always_centred_up_to'], 0]
            for r in q['rows']:
                if r['e'] in (4, 8, 12):
                    N[f"tubes.{h}_{g}off{r['e']:g}_{D}_mean_mm"], N[f"tubes.{h}_{g}off{r['e']:g}_{D}_worst_mm"] = [r['mean'], 1], [r['worst'], 1]
                    N[f"tubes.{h}_{g}off{r['e']:g}_{D}_held_mm"], N[f"tubes.{h}_{g}off{r['e']:g}_{D}_lost"] = [r['worst_held'], 1], [r['lost'], 0]
        for q in choose(S['pull'], hand=h, mu=.4):
            N[f"tubes.{h}_pull_{q['way']}_{round(q['D'])}_low_N"], N[f"tubes.{h}_pull_{q['way']}_{round(q['D'])}_high_N"] = [q['weakest'], 0], [q['strongest'], 0]
        for way in ('middle', 'end'):
            w = [q['weakest'] for q in choose(S['pull'], hand=h, mu=.4, way=way)]
            N[f'tubes.{h}_pull_{way}_from_N'], N[f'tubes.{h}_pull_{way}_to_N'] = [min(w), 0], [max(w), 0]
        for field in ('row', 'square', 'hexagon'):
            w = [q['gap_mm'] for q in choose(S['room'], hand=h, field=field)]
            N[f'tubes.{h}_{field}_from_mm'], N[f'tubes.{h}_{field}_to_mm'] = [min(w), 0], [max(w), 0]
    for d in S['table_differences']:
        if (d['gap'], d['sees'], d['twice'], d['mu']) == (25, 6, 0, .4):
            for k, v in zip(('', '_low', '_high'), d['difference']):
                N[f"tubes.{d['first']}_{d['second']}{k}_points"] = [100 * v, 0]
    x = [q['ratio'] for q in S['down']]
    N['tubes.check_low'], N['tubes.check_high'] = [min(x), 2], [max(x), 2]
    return {k: [round(float(v), 4), n] for k, (v, n) in N.items()}


# ---- words and tables ---------------------------------------------------------------------------------------------------------------------------
def md(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '| ' + ' | '.join('---' for _ in head) + ' |'] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])


def pct(s):
    return f'{100 * s[0]:.0f} % ({100 * s[1]:.0f} to {100 * s[2]:.0f})'


def points(d):
    return f'{100 * d[0]:+.0f} points ({100 * d[1]:+.0f} to {100 * d[2]:+.0f})'


def words(S):
    out = []
    if 'table' in S:
        T = S['table']
        main = [t for t in T if (t['sees'], t['twice'], t['mu']) == (6, 0, .4)]
        row = lambda t, first: [first, NAME[t['hand']], f"**{t['near']}**", t['further'], t['left'], t['fallen'], pct(t['share']), f"{t['beside']['median']:.1f} mm" if t['beside'] else 'none on a mark', f"{t['table_s']:.0f} s" if t['table_s'] else 'no table done']
        head = ['', 'Hand', 'On the mark, 3 mm or less', 'On the mark, further off', 'Left on the table', 'Fallen', 'Share of 3 mm or less', 'Beside the mark, median', 'Time for six tubes']
        out += [f"### Test 4, the robot\n\nEvery line: {main[0]['tables']} tables with six tubes each. In brackets the 95 % interval. Where it says 100 to 100, none of the 30 tables went wrong, and up to about one table in ten still could.", md(['Between the tubes'] + head[1:], [row(t, f"{t['gap']:g} mm") for t in main])]
        D = [d for d in S['table_differences'] if (d['sees'], d['twice'], d['mu']) == (6, 0, .4)]
        out += ['The same tables compared one by one. If the interval leaves out 0, we call the difference clear.',
                md(['Between the tubes', 'Compared', 'Difference in the share of 3 mm or less', 'Clear?'], [[f"{d['gap']:g} mm", f"{NAME[d['first']]} against {NAME[d['second']]}", points(d['difference']), 'yes' if d['clear'] else 'no'] for d in D])]
        say = lambda t: 'The camera is right' if not t['sees'] else 'Every tube gripped twice' if t['twice'] else f"Friction {t['mu']:g}"
        C = [t for t in T if (t['sees'], t['twice'], t['mu']) != (6, 0, .4)]
        if C:
            out += ['The controls.', md(['Control'] + head[1:], [row(t, f"{say(t)}, {t['gap']:g} mm between the tubes") for t in C])]
    if 'off' in S:
        mid = [q for q in S['off'] if q['mu'] == .4]
        rows = []
        for q in mid:
            r = {p['e']: p for p in q['rows']}
            rows.append([NAME[q['hand']], 'two' if q['twice'] else 'one', f"{q['D']:g} mm"] + [f"{r[e]['mean']:.1f} / {r[e]['worst']:.1f}" + (f", {r[e]['lost']} lost" if r[e]['lost'] else '') if e in r else '' for e in (4, 8, 12)] + [f"{q['always_centred_up_to']:g} mm"])
        out += ['### Test 1, off the middle\n\nFriction 0.4. Beside the middle of the hand after the grip, mean and worst of 24 directions, in mm. "Lost" means that so many of the 24 tubes were not held at the end: they fell out or leaned by 10 degrees or more.',
                md(['Hand', 'Grips', 'Tube', 'Was 4 mm off', 'Was 8 mm off', 'Was 12 mm off', '1 mm or less from every side, up to'], rows)]
        F = sorted({q['mu'] for q in S['off']})
        out += ['How far off the tube may stand so that one grip still centers it to 1 mm or less from every side.',
                md(['Hand', 'Tube'] + [f'Friction {m:g}' for m in F], [[NAME[h], f'{D:g} mm'] + [f"{q['always_centred_up_to']:g} mm" for m in F for q in choose(S['off'], hand=h, D=D, mu=m, twice=0)] for h in HANDS for D in sorted({q['D'] for q in S['off']})])]
    if 'pull' in S:
        P = [p for p in S['pull'] if p['mu'] == .4]
        rows = []
        for h in HANDS:
            for D in sorted({p['D'] for p in P}):
                q = {p['way']: p for p in P if p['hand'] == h and p['D'] == D}
                if len(q) == 2:
                    rows.append([NAME[h], f'{D:g} mm', f"**{q['middle']['weakest']:.0f} N**", f"{q['middle']['strongest']:.0f} N", f"**{q['end']['weakest']:.0f} N**", f"{q['end']['strongest']:.0f} N"])
        out += ['### Test 2, pull\n\nFriction 0.4. Force at which the tube slips, in the weakest and in the strongest direction.',
                md(['Hand', 'Tube', 'Middle, weakest', 'Middle, strongest', 'Lower end, weakest', 'Lower end, strongest'], rows)]
        M = sorted({p['mu'] for p in S['pull']})
        if len(M) > 1:
            out += ['The 40 mm tube with other friction, weakest direction, at the middle of the grip and at the lower end.',
                    md(['Hand'] + [f'Friction {m:g}' for m in M], [[NAME[h]] + [' / '.join(f"{p['weakest']:.0f} N" for w in ('middle', 'end') for p in choose(S['pull'], hand=h, D=40, mu=m, way=w)) for m in M] for h in HANDS])]
        d = [q['ratio'] for q in S['down']]
        out += [f"The check of the simulation: pulled straight down the tubes slip at {min(d):.2f} to {max(d):.2f} times friction x force. " + ', '.join(f"{NAME[h]} {min(x):.2f} to {max(x):.2f}" for h in HANDS for x in [[q['ratio'] for q in S['down'] if q['hand'] == h]] if x) + '.']
    if 'room' in S:
        cell = lambda h, D, k: next((f"{r['gap_mm']:g} mm" for r in S['room'] if (r['hand'], r['D'], r['field']) == (h, D, k)), '')
        out += ['### Test 3, room\n\nSmallest gap between the tubes that still lets the hand get down over the one in the middle.',
                md(['Hand', 'Tube', 'In a row', 'Square pattern', 'Honeycomb pattern'], [[NAME[h], f'{D:g} mm'] + [cell(h, D, k) for k in ('row', 'square', 'hexagon')] for h in HANDS for D in sorted({r['D'] for r in S['room']})])]
    return '\n\n'.join(out)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--quick', action='store_true')
    a = a.parse_args()
    d = common.ROOT / ('results_quick' if a.quick else 'results') / 'tubes'
    R, S = {k: load(d / f'{k}.csv') for k in ('off', 'pull', 'room', 'table') if (d / f'{k}.csv').exists()}, {}
    S['runs'] = {k: len(v) for k, v in R.items()}
    S['models'] = {h: json.loads((common.ROOT / 'config' / f'{h}.json').read_text(encoding='utf-8'))['source_sha1'] for h in HANDS}
    if 'off' in R:
        S['off'] = off(R['off'])
    if 'pull' in R:
        S['pull'], S['down'] = pull(R['pull'])
    if 'room' in R:
        S['room'] = R['room']
    if 'table' in R:
        S['table'], S['table_differences'] = table(R['table'])
    tidy = lambda x: {k: tidy(v) for k, v in x.items()} if isinstance(x, dict) else [tidy(v) for v in x] if isinstance(x, list) else round(x, 4) if isinstance(x, float) else x
    (d / 'summary.json').write_text(json.dumps(tidy(S), indent=1) + '\n', encoding='utf-8', newline='\n')
    if not a.quick:
        (d / 'numbers_tubes.json').write_text('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in numbers(S).items()) + '\n}\n', encoding='utf-8', newline='\n')
    t = words(S)
    if a.quick:
        print(t)
        return
    page = common.ROOT / 'TUBES.md'
    s = page.read_bytes().decode('utf-8')
    crlf = '\r\n' in s
    s, n = re.subn(r'(<!-- results: written by tubes_report.py -->\n\n).*?(\n\n<!-- end of results -->)', lambda m: m[1] + t + m[2], s.replace('\r\n', '\n'), flags=re.S)
    assert n == 1, 'TUBES.md has lost its two marks'
    page.write_bytes((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))
    print('written:', d / 'summary.json', page)


if __name__ == '__main__':
    main()
