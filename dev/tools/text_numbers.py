"""One place for every number in the texts. Everything is calculated or simulated, nothing was measured.

    python dev/tools/text_numbers.py            collects the numbers from the CAD, the calculations, the slicer, the parts list, the simulation and the strength runs into
                                            dev/tools/numbers.json, then writes them into all .md files and into dev/site/data/facts.json
    python dev/tools/text_numbers.py --check    changes nothing. Ends with 1 when a text holds an old number or a key that does not exist
    python dev/tools/text_numbers.py --text     only writes the texts again, from the numbers.json that is there
    python dev/tools/text_numbers.py --list grip     shows all keys with this word, with their value and where they come from

In a text:        The gripper weighs <!--=link.mass_kg-->1.26<!--/--> kg.          GitHub shows only: The gripper weighs 1.26 kg.
In facts.json:    {"numbers": {"mass": {"from": "mass_kg", ...}}}                   fills "link", "rail" and "iris" of this entry
Needs the CAD tools of the repository (build123d), see mechanical/cadkit/README.md. Takes about one minute.
"""
import csv
import glob
import io
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, 'numbers.json')
GRIPS = ('link', 'rail', 'iris')
SIZES = (0, 40, 70, 80, 100, 120, 140, 150)                             # parts for which the grip force is given, as far as the hand opens
MARK = re.compile(r'<!--=([\w.\-]+)-->(.*?)<!--/-->', re.S)
SKIP = ('_media_in', 'node_modules', '.git', '__pycache__')
MISSED = []                                                             # hands whose CAD could not be read


def path(*a):
    return os.path.join(ROOT, *a)


def load(*a):
    f = path(*a)
    return json.load(open(f, encoding='utf8')) if os.path.exists(f) else None


# ---------------------------------------------------------------- one gripper, in its own process because both have files with the same names
def ask(g):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), '--one', g], capture_output=True, text=True, encoding='utf8', env=dict(os.environ, PYTHONIOENCODING='utf8', PYTHONDONTWRITEBYTECODE='1'))
    if r.returncode:
        print(f'NOT READ: the CAD of {g} stops with an error, its old numbers stay as they are:\n   {r.stderr.strip().splitlines()[-1]}')
        return None
    return json.loads(r.stdout.strip().splitlines()[-1])


def one(g):
    """prints everything the CAD and the calculation of one gripper know as one line of JSON"""
    import contextlib
    folder = path('mechanical', g)
    sys.path[:0] = [folder, path('dev', 'tests'), path('mechanical', 'cadkit')]
    os.chdir(folder)
    with contextlib.redirect_stdout(io.StringIO()):
        import calc
        out = calc.main()
        from cad_values import values
        v = values(g)
        from asm import Asm
        A = Asm(g)
        m = json.load(open('motion.json', encoding='utf8'))
        first, widest = max(0.0, m['opening'][0]), m['opening'][1]      # the three fingers of OLGA Iris meet before they reach 0
        size = {}
        for q in (first, 60, widest):                                # the body without the cable that hangs out of it
            w = [A.world_mesh(part, f)[0] for _, _, part, f, _ in A.place(q) if not re.match(r'olga_robot_cable|plug_', part)]
            lo, hi = [min(x[:, k].min() for x in w) for k in range(3)], [max(x[:, k].max() for x in w) for k in range(3)]
            size['closed' if q == first else 'open' if q == widest else '60'] = [float(hi[k] - lo[k]) for k in range(3)]
        parts = {}
        for _, _, part, _, _ in A.place(first):
            parts[part] = parts.get(part, 0) + 1
        kinds = {p: (A.T.PARTS[p]['kind'], n) for p, n in parts.items()}
        slope = {}
        if g == 'link':
            import params as P
            grip = lambda o, T: min(float(P.pad_force(o, T)), float(calc.GRIP_MAX))
        else:
            grip = lambda o, T: float(calc.pad(T, max(o, first)))
        ever = m['heat']['for_ever_Nm']
        last = m.get('grip', {}).get('motor_grips_up_to_mm', widest)
        slope = dict(ever={o: grip(min(o, last), ever) for o in (0, 40, 70, 100, 140)}, short={o: grip(min(o, last), 2.43) for o in (0, 40, 70, 100, 140)})
    json.dump(dict(size=size, out=out, cad=v, kinds=kinds, grip=slope, motion=m), sys.stdout, default=lambda q: q.item() if hasattr(q, 'item') else str(q))
    print()


# ---------------------------------------------------------------- all numbers: key -> (value, digits after the point, where it comes from)
def gather():
    N, same = {}, {}

    def put(key, value, digits, source, words=None):
        if value is None:
            return
        N[key] = dict(**({'words': words} if words else {}), value=[round(float(q), digits) for q in value] if isinstance(value, (list, tuple)) else round(float(value), digits), digits=digits, source=source)

    for g in GRIPS:
        d = ask(g)
        if d is None:                                                  # somebody is changing it right now
            N.update({k: v for k, v in (load('dev', 'tools', 'numbers.json') or {}).items() if k.startswith(g + '.')})
            MISSED.append(g)
            continue
        o, c, m, src = d['out'], d['cad'], d['motion'], f'mechanical/{g}'
        rows = {r['opening']: r for r in c['rows']}
        a, z = min(rows), max(rows)
        put(f'{g}.mass_g', c['mass'], 0, src + '/table.py')
        put(f'{g}.mass_kg', c['mass'] / 1000, 2, src + '/table.py')
        put(f'{g}.centre_mm', c['centre'][2], 0, src + '/table.py, above the robot flange, closed')
        for n in ('closed', '60', 'open'):
            put(f'{g}.width_{n}_mm', d['size'][n][0], 0, src + '/table.py')
        put(f'{g}.depth_mm', max(v[1] for v in d['size'].values()), 0, src + '/table.py, without the cable')
        put(f'{g}.tip_closed_mm', rows[a]['tip'], 1, src + '/table.py, above the robot flange'), put(f'{g}.tip_open_mm', rows[z]['tip'], 1, src + '/table.py, above the robot flange')
        for k, n in (('printed', 'printed'), ('made', 'metal'), ('bought', 'bought')):
            q = [v[1] for v in d['kinds'].values() if (v[0] == k or (k == 'made' and v[0] not in ('printed', 'bought')))]
            put(f'{g}.{n}_pieces', sum(q), 0, src + '/table.py')
            put(f'{g}.{n}_kinds', len(q), 0, src + '/table.py')
        put(f'{g}.all_pieces', sum(v[1] for v in d['kinds'].values()), 0, src + '/table.py')
        put(f'{g}.all_kinds', len(d['kinds']), 0, src + '/table.py, different parts')
        q = [v[1] for p, v in d['kinds'].items() if re.match(r'm\d', p) and 'washer' not in p]
        put(f'{g}.screws', sum(q), 0, src + '/table.py'), put(f'{g}.screw_kinds', len(q), 0, src + '/table.py, different sizes')
        same[g] = set(d['kinds'])
        st = load('mechanical', g, 'steps.json')
        put(f'{g}.steps', len(st['steps']) if st else None, 0, src + '/steps.json')
        m_ = [q.get('minutes') for q in st['steps']] if st else []
        put(f'{g}.build_h', sum(m_) / 60 if m_ and all(m_) else None, 0, src + '/steps.json, minutes of all steps')
        # drive
        put(f'{g}.opening_mm', m['opening'][1], 0, src + '/motion.json')
        c0 = sorted((r[1], r[0]) for r in m['curve'])
        first, widest = max(0.0, m['opening'][0]), m['opening'][1]
        k = next(i for i, r in enumerate(c0) if r[0] >= first)         # motor angle of the closed hand, between two rows
        (o0, d0), (o1, d1) = c0[max(k - 1, 0)], c0[k]
        put(f'{g}.motor_turn_deg', max(r[0] for r in m['curve']) - (d1 if o1 == o0 else d0 + (first - o0) * (d1 - d0) / (o1 - o0)), 0, src + '/motion.json')
        sp = lambda q: min(m['curve'], key=lambda r: abs(r[1] - q))[3]
        for q, n in ((first, 'closed'), (70, 'half'), (widest, 'open')):
            put(f'{g}.springs_{n}_N', sp(q), 0, src + '/motion.json')
        # grip force on each finger as the software gives it: friction counted, limited to what fingers and drive may take
        sys.path.insert(0, path('software', 'host'))
        from cobot_gripper import geometry as G
        D, soft = G.drive(g), 'software/host/cobot_gripper/geometry.py, per finger'
        wide = int(D.motor_to)
        put(f'{g}.grip_wide_mm', wide, 0, src + '/motion.json, up to here the motor grips, wider open only the springs')
        for f, n in ((D.grip_for_ever, 'grip_always'), (D.possible_force, 'grip_short')):
            v = {q: f(max(q, first)) if q <= wide else D.spring(q) for q in SIZES if q <= widest}
            for q in v:
                put(f'{g}.{n}_{q}_N', v[q], 0, soft)
            all_ = [f(max(q, first)) for q in range(0, wide + 1, 2)]
            put(f'{g}.{n}_low_N', min(all_), 0, soft + ', weakest opening')
            put(f'{g}.{n}_high_N', max(all_), 0, soft + ', strongest opening')
            put(f'{g}.{n}_wide_N', f(wide), 0, soft + ', at grip_wide_mm')
            put(f'{g}.{n}_curve_N', [v[q] for q in (0, 40, 70, 100, 140)], 0, soft + ', at 0, 40, 70, 100, 140 mm')
        # a grip for hours: what the software allows (motor, fingers) and what the plastic takes in the strength run, the smaller one
        held = load('dev', 'simulation', 'fea', 'olga', 'results', f'numbers_fea_{g}.json') or {}
        r = sorted((int(t[1]), v[0]) for k, v in held.items() if (t := re.fullmatch(rf'fea\.{g}_grip_held_max_(\d+)_N', k)))

        def plastic(q):
            i = next((i for i in range(1, len(r)) if r[i][0] >= q), len(r) - 1)
            return r[i - 1][1] + (min(max(q, r[0][0]), r[-1][0]) - r[i - 1][0]) / (r[i][0] - r[i - 1][0]) * (r[i][1] - r[i - 1][1]) if len(r) > 1 else 1e9

        hours = lambda q: min(D.grip_for_ever(max(q, first)), plastic(q))
        both = soft + f' and dev/simulation/fea/olga/results/numbers_fea_{g}.json, the smaller one'
        for q in SIZES:
            if q <= wide:
                put(f'{g}.hours_{q}_N', hours(q), 0, both)
            if q <= widest:
                put(f'{g}.springs_{q}_N', D.spring(max(q, first)), 0, src + '/motion.json')
        all_ = [hours(q) for q in range(0, wide + 1, 2)]
        put(f'{g}.hours_low_N', min(all_), 0, both + ', weakest opening'), put(f'{g}.hours_high_N', max(all_), 0, both + ', strongest opening')
        put(f'{g}.hours_wide_N', hours(wide), 0, both + ', at grip_wide_mm'), put(f'{g}.springs_wide_N', D.spring(wide), 0, src + '/motion.json, at grip_wide_mm')
        put(f'{g}.hours_curve_N', [hours(q) for q in (0, 40, 70, 100, 140)], 0, both + ', at 0, 40, 70, 100, 140 mm')
        put(f'{g}.hours_80_all_N', round(2 * D.share) * hours(80), 0, f'the same, all {round(2 * D.share)} fingers together')
        down = lambda q, s: int(q / s + 1e-9) * s                      # rounded down, a load limit must not grow by rounding
        for strict, n in ((False, 'part_moment_kg'), (True, 'part_strict_kg')):
            q = down(G.heaviest_part(g, strict=strict), .05)
            put(f'{g}.{n}', q, 2, 'software/host/cobot_gripper/geometry.py, heaviest part on a Dobot CR3, ' + ('by the 80 mm rule' if strict else 'by bending moment'), words='none' if q < .05 else None)
        v = {int(q): f for q, f in d['grip']['short'].items()}
        put(f'{g}.grip_motor_low_N', min(v.values()), 0, src + '/calc.py, per finger, what the drive could press at 2.43 N m without the limit of the software')
        put(f'{g}.grip_motor_high_N', max(v.values()), 0, src + '/calc.py, the same, strongest opening')
        put(f'{g}.torque_always_Nm', m['heat']['for_ever_Nm'], 2, src + '/motion.json')
        put(f'{g}.torque_short_s', m['heat']['short'][0][1], 0, src + '/motion.json, how long 2.43 N m is allowed')
        put(f'{g}.wait_opening_mm', m.get('wait_opening_mm') or (60 if g == 'link' else None), 0, src + '/motion.json' if m.get('wait_opening_mm') else 'software/firmware_ak/CONTROL.md')
        if m.get('park'):
            put(f'{g}.park_deg', m['park']['motor_deg'], 1, src + '/motion.json')
        put(f'{g}.one_finger_low_Nm', min(r[1] for r in m['torque_limit_one_printed_finger']) if m.get('torque_limit_one_printed_finger') else None, 2, src + '/motion.json')
        # play and give, from the calculation of the gripper
        if g == 'rail':
            p, n = o['play grip direction, with springs'], o['play grip direction, no springs']
            put('rail.play_mm', p['p50'], 2, src + '/calc.py'), put('rail.play_high_mm', p['p95'], 2, src + '/calc.py')
            put('rail.play_no_springs_mm', n['p50'], 2, src + '/calc.py')
            put('rail.give_grip_50N_mm', o['flex_grip'], 2, src + '/calc.py'), put('rail.give_side_50N_mm', o['flex_side'], 1, src + '/calc.py')
        elif g == 'iris':
            p, n = o['play springs press'], o['play no springs']
            put('iris.play_mm', p['p50'], 2, src + '/calc.py'), put('iris.play_high_mm', p['p95'], 2, src + '/calc.py')
            put('iris.play_no_springs_mm', n['p50'], 2, src + '/calc.py')
        else:
            put('link.play_mm', o['play_typical_high'][0], 2, src + '/calc.py'), put('link.play_high_mm', o['play_typical_high'][1], 2, src + '/calc.py')
            put('link.play_no_springs_mm', o['play_no_springs'][0], 2, src + '/calc.py')
            put('link.give_grip_50N_mm', o['give_50N'], 2, src + '/calc.py'), put('link.give_side_50N_mm', o.get('give_side_50N'), 1, src + '/calc.py')
        # printing
        f = path('mechanical', g, 'print', 'parts.csv')
        if os.path.exists(f):
            r = list(csv.DictReader(open(f, encoding='utf8')))
            if r and all(q['minutes_each'] and q['grams_each'] for q in r):
                t = re.search(r'\| all plates \|[ |]*?(\d+) h (\d+)', open(path('mechanical', g, 'print', 'PLATES.md'), encoding='utf8').read())      # whole plates, one part alone would take longer
                put(f'{g}.print_h', int(t[1]) + int(t[2]) / 60, 0, src + '/print/PLATES.md')
                for mat, n in (('PET-CF', 'petcf'), ('TPU 95A', 'tpu')):
                    put(f'{g}.print_{n}_g', sum(float(q['grams_each']) * int(q['pieces']) for q in r if q['material'] == mat), 0, src + '/print/parts.csv')
        f = path('mechanical', g, 'bench', 'print', 'PLATES.md')
        if os.path.exists(f):
            t = re.search(r'\| all plates \|[ |]*?(\d+) h (\d+)', open(f, encoding='utf8').read())
            put(f'{g}.bench_print_h', int(t[1]) + int(t[2]) / 60, 0, src + '/bench/print/PLATES.md')
    old = load('dev', 'tools', 'numbers.json') or {}
    for key, hands, words in (('both.same_kinds', ('link', 'rail'), 'mechanical/link/table.py and mechanical/rail/table.py, parts that both hands use'), ('all.same_kinds', GRIPS, 'the table.py of all hands, parts that all of them use')):
        if all(g in same for g in hands):
            put(key, len(set.intersection(*(same[g] for g in hands))), 0, words)
        elif key in old:
            N[key] = old[key]
    # parts list
    b = load('bom', 'olga.json')
    if b:
        src = 'bom/olga.json'
        put('usd_cad', b['exchange_rate']['usd_cad'], 4, src)
        for c in b['cost_cases']:
            for k, n in (('total_cad', 'cad'), ('total_usd', 'usd'), ('total_cad_metal_low', 'low_cad'), ('total_cad_metal_high', 'high_cad')):
                put(f"{c['gripper']}.cost_{c['id']}_{n}", c[k], 0, src)
            if c['id'] == 'all':
                put(f"{c['gripper']}.metal_cad", c['suppliers'].get('JLCCNC', {}).get('goods'), 0, src)
        for k, v in b['options'].items():
            put(f'option.{k}_cad', v['about_cad'], 0, src), put(f'option.{k}_first_cad', v['about_cad_first_choice'], 0, src)
        put('tools.cost_cad', b['lists']['tools']['total'], 0, src)
        put('bought.price_140_cad', b['commercial_grippers'][0]['price_cad'], 0, src)
        for g in GRIPS:
            put(f'{g}.part_of_bought_percent', 100 * next(c['total_cad'] for c in b['cost_cases'] if (c['gripper'], c['id']) == (g, 'all')) / b['commercial_grippers'][0]['price_cad'], 0, src)
    tested(put)
    more(put)
    return N


def tested(put):
    """what the test plan expects, and the picking simulation (not from study versions)"""
    e, src = load('dev', 'tests', 'expected.json') or {}, 'dev/tests/expected.json'
    for g in GRIPS:
        for k, n, digits in (('shut_time', 'shut_time', 2), ('shut_off', 'shut_off', 2), ('stroke_open', 'open_time', 1), ('stroke_close', 'close_time', 1)):
            v = e.get('values', {}).get(k, {}).get(g)
            put(f'{g}.{n}_s', v and v['value'], digits, src)
        for k, n, digits in (('peak_25', 'touch_25_N', 0), ('peak_50', 'touch_50_N', 0), ('peak_100', 'touch_100_N', 0), ('hold_current', 'hold_A', 2), ('peak_supply', 'stroke_A', 2), ('plastic_max', 'plastic_C', 0)):
            v = e.get('values', {}).get(k, {}).get(g)
            put(f'{g}.{n}', v and v['value'], digits, src)
        for f in e.get('facts', []):
            if 'motor driver dead' in f['text'] and re.match(r'[\d.]+ s', str(f.get(g))):
                put(f'{g}.snap_time_s', float(str(f[g]).split()[0]), 2, src)
        for folder, n in (('shallow', 'bin55'), ('deep', 'bin120'), ('tray', 'tray')):
            r = load('dev', 'simulation', 'mujoco', 'results', g, folder, 'summary.json')
            if not r or 'study' in r.get('status', ''):
                continue
            q, s = r['parts_moved'], f'dev/simulation/mujoco/results/{g}/{folder}/summary.json'
            put(f'pick.{g}_{n}_percent', q['pct'], 0 if q['pct'] >= 10 or q['pct'] == round(q['pct']) else 1, s)
            put(f'pick.{g}_{n}_low_percent', q['ci95'][0], 0, s), put(f'pick.{g}_{n}_high_percent', q['ci95'][1], 0, s)
            put(f'pick.{g}_{n}_emptied', r['bins_emptied']['good'], 0, s), put(f'pick.{g}_{n}_runs', r['runs'], 0, s)
            put(f'pick.{g}_{n}_first_percent', r['first_attempts']['pct'], 1, s)
            old = load('dev', 'simulation', 'mujoco', 'results', 'first_design', folder, 'summary.json')
            if g == 'link' and old and old.get('seeds') == r.get('seeds') and old['runs'] == r['runs']:
                put(f'pick.first_design_{n}_percent', old['parts_moved']['pct'], 0, f'dev/simulation/mujoco/results/first_design/{folder}/summary.json')
            c = r.get('cycle_s') or {}
            put(f'pick.{g}_{n}_time_s', c.get('median') if isinstance(c, dict) else c, 1, s + ', median of one pick')


def more(put):
    """numbers that other folders hand over: any file numbers_*.json with {"key": [value, digits]} below dev/simulation/, software/, electrical/ and dev/tests/"""
    for f in sorted(q for top in ('dev', 'software', 'electrical') for q in glob.glob(path(top, '**', 'numbers_*.json'), recursive=True)):
        for k, v in json.load(open(f, encoding='utf8')).items():
            put(k, v[0], v[1], os.path.relpath(f, ROOT).replace(os.sep, '/'))


# ---------------------------------------------------------------- texts
def text(n):
    if n.get('words'):
        return n['words']
    f = lambda v: f"{v:,.{n['digits']}f}"
    return ' / '.join(map(f, n['value'])) if isinstance(n['value'], list) else f(n['value'])


def files():
    for f in glob.glob(path('**', '*.md'), recursive=True):
        if not any(s in f.replace(os.sep, '/').split('/') for s in SKIP):
            yield f


def fill(N, write):
    bad, changed, used = [], [], 0
    for f in files():
        t = open(f, encoding='utf8', newline='').read()
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')

        def new(m):
            nonlocal used
            used += 1
            k = m.group(1)
            if k not in N:
                bad.append(f'{rel}: there is no number {k}')
                return m.group(0)
            v = text(N[k])
            if v != m.group(2):
                changed.append(f'{rel}: {k} {m.group(2) or "(empty)"} -> {v}')
            return f'<!--={k}-->{v}<!--/-->'

        # a mark inside a code block would be visible, so leave those alone
        q = ''.join(s if i % 2 else MARK.sub(new, s) for i, s in enumerate(re.split(r'(```.*?```)', t, flags=re.S)))
        if q != t and write:
            open(f, 'w', encoding='utf8', newline='').write(q)
    p = path('dev', 'site', 'data', 'facts.json')
    facts = load('dev', 'site', 'data', 'facts.json')
    if facts:
        for k, e in facts.get('numbers', {}).items():
            if not e.get('from'):
                continue
            for g in GRIPS:
                key = f"{g}.{e['from']}"
                used += 1
                if key not in N:
                    bad.append(f'facts.json: there is no number {key}')
                elif e.get(g) != N[key]['value']:
                    changed.append(f'facts.json: {key} {e.get(g)} -> {N[key]["value"]}')
                    e[g] = N[key]['value']
        for c in facts.get('charts', []):
            for g in GRIPS:
                key = f"{g}.{c.get('from')}"
                if c.get('from') and key in N and c.get(g) != N[key]['value']:
                    changed.append(f'facts.json: chart {c["id"]}, {key}')
                    c[g] = N[key]['value']
        if write and changed:
            json.dump(facts, open(p, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=2)
    return bad, changed, used


def main(a):
    if a[:1] == ['--one']:
        return one(a[1])
    old = load('dev', 'tools', 'numbers.json') or {}
    if a[:1] == ['--list']:
        for k, n in old.items():
            if not a[1:] or any(w.lower() in k.lower() for w in a[1:]):
                print(f"{k:36s} {text(n):>14s}   {n['source']}")
        return 0
    if a not in ([], ['--check'], ['--text']):
        sys.exit(__doc__)
    N = old if a == ['--text'] else gather()
    if not N:
        sys.exit('ERROR: no numbers, run python dev/tools/text_numbers.py first')
    write = a != ['--check']
    for k in sorted(set(N) | set(old)):
        x, y = text(old[k]) if k in old else 'new', text(N[k]) if k in N else 'gone'
        if x != y:
            print(f'number {k}: {x} -> {y}')
    if write and a != ['--text']:
        open(OUT, 'w', encoding='utf8', newline='\n').write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in N.items()) + '\n}\n')
    bad, changed, used = fill(N, write)
    print('\n'.join(changed + bad))
    print(f"{len(N)} numbers, used {used} times, {len(changed)} {'changed' if write else 'out of date'}, {len(bad)} unknown")
    return 1 if bad or MISSED or (not write and (changed or N != old)) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
