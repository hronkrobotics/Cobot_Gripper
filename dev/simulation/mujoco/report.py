"""Writes the numbers in results/ into README.md, so the text always fits the last run.

  python report.py                 every gripper that has results, and the comparison
"""
import json
import re

import pandas as pd

import common
import design
from common import ROOT


def table(head, rows):
    line = lambda r: '| ' + ' | '.join(str(x) for x in r) + ' |'
    return '\n'.join([line(head), line(['---'] * len(head)), *map(line, rows)])


pc = lambda r: f"{r['good']} of {r['of']}, {r['pct']:.1f} % ({r['ci95'][0]:.0f} to {r['ci95'][1]:.0f})"
names = lambda x: ', '.join(f'{a} {b}' if b > 1 else a for a, b in x.value_counts().items())
moved = lambda mm: 'lost' if mm > 50 else f'moved {mm} mm'                # a part that falls out of the hand goes on falling
WHERE = dict(shallow='bin 55 mm high', deep='bin 120 mm high', tray='tray')


def comparison(rows):
    """the table with all grippers"""
    title = {r['gripper']: r['title'] for r in rows}
    say = lambda r: title[r['gripper']]
    out = [f"Every line: the same {rows[0]['runs']} seeds ({rows[0]['seeds']}) with 12 parts each. In brackets the 95 % interval. For the parts it comes from drawing whole runs again, because parts of one run are not independent."]
    out.append(table(['Bin', 'Gripper', 'Parts moved', 'Bins emptied', 'Grips that worked', 'Median time per pick', 'Pushes', 'Arm stops'], [
        (WHERE[r['bin']], say(r), f"{r['parts_moved']['good']} of {r['parts_moved']['of']}, {r['parts_moved']['pct']:.1f} % ({r['parts_moved_ci95_runs_resampled'][0]:.0f} to {r['parts_moved_ci95_runs_resampled'][1]:.0f})", pc(r['bins_emptied']),
         f"{r['grips']['good']} of {r['grips']['of']}", f"{r['cycle_s']} s" if r['cycle_s'] else '', r['pushes'], r['arm_stops']) for r in rows]))
    D = [(WHERE[r['bin']], f'{say(r)} against {t}', r[k]) for r in rows for k, t in (('against_first_design', 'the first design'), ('against_link', 'OLGA Link'), ('against_rail', 'OLGA Rail')) if k in r]
    if D:
        out.append('The same runs compared one by one. If the interval does not contain 0, the difference is probably more than chance. An interval that ends close to 0 is a weak sign, because several pairs are compared:')
        out.append(table(['Bin', 'Compared', 'Parts per run, more or fewer', '95 % interval', 'Bins emptied only by the first named, only by the second'], [(b, n, f"{d['parts_per_run']:+.2f}", f"{d['ci95'][0]:+.1f} to {d['ci95'][1]:+.1f}", f"{d['empty_only_here']}, {d['empty_only_there']}") for b, n, d in D]))
    f = ROOT / 'results' / 'room.json'
    if f.exists():
        q = json.loads(f.read_text(encoding='utf-8'))
        out.append('**Why: the room beside the part.** Free room that a hand needs on each side of a 40 mm part before it can close on it, by height over the fingertips. First number: along the closing direction, from the side of the part outwards. Second number: across, from the middle of the part. A part that lies closer to a wall than that can only be gripped the other way round:')
        out.append(table(['Gripper', *(f'{h} mm high' for h, _, _ in next(iter(q.values())))], [(title.get(h, h), *(f'{x:.0f} / {y:.0f} mm' for _, x, y in v)) for h, v in q.items()]))
    W = [json.loads(f.read_text(encoding='utf-8')) for g in ('link', 'rail') for f in sorted((ROOT / 'results' / g).glob('what_if_*.json'))]
    if W:
        share = lambda x: f"{x['parts_moved']['good']} of {x['parts_moved']['of']}, {x['parts_moved']['pct']:.1f} % ({x['parts_moved_ci95_runs_resampled'][0]:.0f} to {x['parts_moved_ci95_runs_resampled'][1]:.0f})"
        out.append('**What if: other fingers.** Runs of 25 December 2026 with seeds 360 to 399, so do not compare them with the table above. The same hand and the same piles, only the finger file is another one (`what_if.py`):')
        out.append(table(['Bin', 'Gripper', 'Fingers', 'Parts moved', 'Bins emptied', 'Grips that worked', 'Arm stops', 'Parts per run against the line above'], [x for w in W for x in (
            (WHERE[w['bin']], title.get(w['gripper'], w['gripper']), '`' + w.get('before_fingers', 'fingers') + '`', share(w['before']), pc(w['before']['bins_emptied']), f"{w['before']['grips']['good']} of {w['before']['grips']['of']}", w['before']['arm_stops'], ''),
            (WHERE[w['bin']], title.get(w['gripper'], w['gripper']), f"`{w['fingers']}`", share(w['after']), pc(w['after']['bins_emptied']), f"{w['after']['grips']['good']} of {w['after']['grips']['of']}", w['after']['arm_stops'], f"{w['parts_per_run']:+.2f} ({w['ci95'][0]:+.1f} to {w['ci95'][1]:+.1f})"))]))
    out.append('![All grippers and both bins](results/comparison.png)')
    return '\n\n'.join(out)


def block(g):
    """results of one OLGA gripper"""
    top = ROOT / 'results' / g
    J = design.of(next((top / b for b in WHERE if (top / b / 'design.json').exists()), top), g)
    S = {b: json.loads((top / b / 'summary.json').read_text(encoding='utf-8')) for b in WHERE if (top / b / 'summary.json').exists()}
    C = json.loads((top / 'checks.json').read_text(encoding='utf-8')) if (top / 'checks.json').exists() else None
    out = [f"**{J['title']}: {J['status']}.** CAD folder `{J['folder']}`, fingers from `mechanical/common/{J['fingers']}.py`. All masses and forces are calculated."]
    other = [WHERE[b] for b in S if design.of(top / b, g).get('shapes') != J.get('shapes')] + (['the checks'] if C and C.get('cad', J['cad']) != J['cad'] else [])
    if other:
        out.append(f"**CAREFUL: not from the same drawing: {', '.join(other)}. Run `run_all.py --gripper {g}` again.**")
    B = [b for b in ('shallow', 'deep') if b in S]
    if B:
        s0 = S[B[0]]
        L = {b: S[b].get('load_on_robot') for b in B}

        def row(t, f):
            out = [t]
            for b in B:
                try:
                    out.append(f(S[b], L[b]))
                except (KeyError, TypeError):                          # a bin without one good pick
                    out.append('no good pick')
            return out
        out.append(f"{' and '.join(str(S[b]['runs']) for b in B)} runs, seeds {s0['seeds']}, {sum(S[b]['simulated_minutes'] for b in B):.0f} minutes of simulated time.")
        out.append(table(['', *(WHERE[b] for b in B)], [
            row('Parts moved by their own grip', lambda s, l: pc({**s['parts_moved'], 'ci95': s['parts_moved_ci95_whole_runs_resampled']})), row('Grips that worked, every try counted', lambda s, l: pc(s['pick_attempts'])),
            row('Bins emptied', lambda s, l: pc(s['bins_emptied'])), row('Parts left in the bin, fell outside', lambda s, l: f"{s['left_in_the_bin']}, {s['outside']}"),
            row('Pushes to free a part', lambda s, l: s['pushes']['total']), row('Runs ended by an arm stop', lambda s, l: s['arm_stops']),
            row('Time from plan to release, median, highest', lambda s, l: f"{s['cycle_s']['median']} s, {s['cycle_s']['max']} s"), row('Movement of the part in the hand, median, 95 % below, highest', lambda s, l: f"{s['slip_mm']['median']}, {s['slip_mm']['p95']}, {s['slip_mm']['max']} mm"),
            row('Good picks in which the part turned by more than 3 degrees', lambda s, l: s['turned_over_3_deg']), row('Friction force divided by weight and inertia, lowest, median', lambda s, l: f"{s['grip_safety']['lowest']}, {s['grip_safety']['median']}"),
            row('Highest force on one pad', lambda s, l: f"{s['peak_pad_N']} N"), row('Highest joint speed (cap 90 deg/s)', lambda s, l: f"{s['top_joint_speed_deg_s']} deg/s"),
            row('Lowest margin against tipping of the cell', lambda s, l: min(e['margin'] for e in s['tipping']['edges'].values()) if 'tipping' in s else '')]))
        F = [pd.read_csv(top / b / 'failures.csv', keep_default_na=False).assign(bin=WHERE[b]) for b in B]
        F = pd.concat(F)
        out.append('**What went wrong**')
        if len(F):
            n = F.groupby(['bin', 'what', 'cause'], sort=False)
            out.append(table(['Bin', 'What', 'Cause', 'Count', 'Parts'], [(*k, len(x), names(x.part)) for k, x in n]))
            f = top / 'shallow' / 'left_over.csv'
            X = pd.read_csv(f) if f.exists() else F[:0]
            if len(X):
                out.append(f'What was in the way of the {len(X)} parts that stayed in the shallow bin ([left_over.csv](results/{g}/shallow/left_over.csv)): ' + '; '.join(f"{len(x)} times {k.replace('. One of them gone would be enough', ', one of them gone would be enough')}" for k, x in sorted(X.groupby('in_the_way').part, key=lambda q: -len(q[1]))) + '.')
        else:
            out.append('Nothing: every part was moved on the first try.')
        T = {b: pd.read_csv(top / b / 'by_part.csv').set_index('part') for b in B}
        t, num = T[B[0]], lambda v, u='': '' if pd.isna(v) else f'{v:g}{u}'
        out.append('**By part**')
        out.append(table(['Part', 'Mass, g', *(f'Moved, {WHERE[b]}' for b in B), 'Force of each finger, N', 'Movement in the hand, median, highest, mm'],
                         [(k, num(t.mass_g[k]) if 'mass_g' in t else '', *(f'{int(T[b].good[k])} of {S[b]["runs"]}' for b in B), num(t.pad_N[k]) if 'pad_N' in t else '', f'{num(t.slip_mm_median[k])}, {num(t.slip_mm_max[k])}' if 'slip_mm_max' in t else '') for k in t.index]))
        l = L[B[0]]
        out.append('**Load on the robot**')
        out.append(table(['', 'value', 'limit of the CR3'], [
            ('Gripper alone', f"{l['gripper_kg']} kg, center of mass {l['gripper_com_z_mm']:.0f} mm ahead, {l['gripper_com_side_mm']:.0f} mm beside", '3 kg, 80 mm, 60 mm'),
            ('With the heaviest part', f"{l['heaviest_total_kg']} kg, {l['heaviest_com_z_mm']:.0f} mm ahead", '3 kg, 80 mm'),
            ('The same held level, bending moment', f"{l['heaviest_level_Nm']} N m", f"{l['rated_bending_Nm']} N m"), ('Part mass that reaches the limit when held level, with the part as far out as usual in the runs', f"{l['part_mass_g_that_reaches_rated_bending_when_level']} g", ''),
            ('Highest bending moment in the runs, short knocks included', ', '.join(f"{L[b]['peak_bending_Nm']['max']} N m ({WHERE[b]}, {L[b]['peak_bending_Nm']['picks_over_rated']} picks above, at most {L[b]['peak_bending_Nm']['longest_time_over_s']} s)" for b in B if L[b]), f"{l['rated_bending_Nm']} N m")]))
    if 'tray' in S:
        s = S['tray']
        T = pd.read_csv(top / 'tray' / 'by_part.csv')
        out.append('**Table test: small parts lying free on a tray**')
        out.append(f"{s['runs']} runs with 12 parts each, 0.4 to 5 g, 3 to 10 mm high, 10 to 15 N at each finger, fingertips 0.8 mm over the tray. Moved: {pc(s['parts_moved'])}. Grips that worked: {pc(s['pick_attempts'])}. "
                   f"Median {s['cycle_s']['median']} s per pick, {s['parts_per_minute']} parts per minute. Movement in the hand: median {s['slip_mm']['median']} mm, highest {s['slip_mm']['max']} mm.")
        bad = T[T.good < s['runs']]
        out.append('Not always moved: ' + ', '.join(f'{r.part} {int(r.good)} of {s["runs"]}' for r in bad.itertuples()) + '.' if len(bad) else 'Every kind of part was moved in every run.')
    if C:
        p, a, f, h, e = C['pass'], C['stroke'], C['force'], C['motor_off'], C['flange']
        ok = lambda *k: 'pass' if all(p[i] for i in k) else '**FAIL**'
        shapes = C['contact_shapes']
        near = max(q['near_tip']['extra_max_mm'] for q in shapes.values() if 'near_tip' in q)
        far = max(q['rest']['extra_max_mm'] for q in shapes.values() if 'rest' in q)
        out.append('**Checks of the gripper model**')
        out.append(table(['Check', 'Result', ''], [
            ('Contact shapes against the CAD', f"nothing of the CAD sticks out except the springs, which are left out. Extra size at most {near} mm in the last 30 mm at the tip (goal 0.5, limit 0.55) and {far} mm elsewhere (limit 2)", ok('shapes')),
            ('Stroke, with springs pulling', f"{a['stroke_mm'][0]} to {a['stroke_mm'][1]} mm. Play and spring bend take {a['play_and_spring_bend_mm'][1]} mm at the open end", ok('stroke', 'opening')),
            ('Motor turn for the stroke', f"{a['motor_turn_deg']} deg", ok('one_turn')),
            ('Height of the fingertips over the stroke', f"moves {a['tip_goes_mm'][0]} to {a['tip_goes_mm'][1]} mm, at most {a['tip_height_error_mm']} mm off the CAD", ok('tip_height')),
            ('Loop closure, pad tilt', f"largest gap {a['loop_gap_mm']} mm, tilt {a['pad_tilt_deg']} deg", ok('loop', 'tilt')),
            ('Pad force for a given motor torque', f"at most {f['per_torque_error_pct']} % off {f['compared_with']}", ok('force_per_torque')),
            ('Force that the controller reaches, 10 to 70 N asked', f"{f['controller_error_N'][0]:+.1f} to {f['controller_error_N'][1]:+.1f} N", ok('force', 'found_part')),
            *([('Motor without power, 0.7 kg part, shaken with 0.25 g, as the robot does', ', '.join(f"{q['width_mm']} mm: {q['force_after_N']} N, moved {q['part_moved_mm_robot']} mm" for q in h), ok('holds_without_power')),
               ('The same with 0.5 g and with 1 g, not required of this hand', ', '.join(f"{q['width_mm']} mm: {moved(q['part_moved_mm'])}, {moved(q['part_moved_mm_1g'])}" for q in h), '')] if g == 'iris' else
              [('Motor without power, 0.7 kg part, shaken with 0.5 g (more than the robot does)', ', '.join(f"{q['width_mm']} mm: {q['force_after_N']} N, moved {q['part_moved_mm']} mm" for q in h), ok('holds_without_power')),
               ('The same with 1 g, not required', ', '.join(f"{q['width_mm']} mm: moved {q['part_moved_mm_1g']} mm" for q in h), '')]),
            ('Open and close over 140 mm, 1 A supply', f"{a['open_s']} s, {a['close_s']} s", ''),
            ('Static load on the flange with 0.7 kg, its middle 22 mm behind the fingertips', f"{e['with_700_g']['kg']} kg, {e['with_700_g']['ahead_mm']} mm ahead, {e['with_700_g']['bending_Nm']} of {e['with_700_g']['allowed_Nm']} N m. Heaviest part that stays inside: {e['heaviest_part_at_the_fingertip_kg']} kg", ok('flange'))]))
    pic = [(n, t) for n, t in (('media/overview.jpg', 'The cell'), ('media/grip.jpg', 'Closing on a part'), ('media/carry.jpg', 'Carrying'), ('media/deep.jpg', 'In the deep bin'), ('media/tray.jpg', 'Table test'), ('media/left_over.jpg', 'The run that left the most parts behind')) if (top / n).exists()]
    if pic:
        out.append(('**[Film](results/%s/media/picking.mp4)**\n\n' % g if (top / 'media/picking.mp4').exists() else '') + '\n'.join(f'![{t}](results/{g}/{n})' for n, t in pic))
    more = [f'[{t}](results/{g}/{n})' for n, t in (('contact_shapes.png', 'contact shapes against the CAD'), ('checks.png', 'gripper checks'), *((f'{b}/plots/{k}.png', f'{v}, {WHERE[b]}') for b in S for k, v in (('success', 'success'), ('time', 'time'), ('flange_load', 'flange load'), ('grip_safety', 'grip safety'), ('one_pick', 'one pick'), ('joints', 'joints')))) if (top / n).exists()]
    out.append('Plots: ' + ', '.join(more) + f'. Tables and logs of every run: `results/{g}/`.')
    return '\n\n'.join(out)


def main():
    f = ROOT / 'README.md'
    s = f.read_text(encoding='utf-8')

    def put(key, text):
        nonlocal s
        a, b = f'<!-- {key}: written by report.py -->', f'<!-- end of {key} -->'
        if a not in s:
            print(f'README.md has no part for {key}')
            return
        s = re.sub(re.escape(a) + '.*?' + re.escape(b), lambda _: f'{a}\n\n{text}\n\n{b}', s, flags=re.S)
    c = ROOT / 'results' / 'comparison.json'
    if c.exists():
        put('comparison', comparison(json.loads(c.read_text(encoding='utf-8'))))
    for g in ('link', 'rail', 'iris'):
        if (common.CONFIG / f'{g}.json').exists():
            put(g, block(g))
    f.write_text(s, encoding='utf-8', newline='\n')
    print('README.md updated')


if __name__ == '__main__':
    main()
