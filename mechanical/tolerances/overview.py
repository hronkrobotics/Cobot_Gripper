"""overview.py: fills the four result tables of README.md from the csv files in results/.

    python overview.py            run it after the other scripts, it calculates nothing itself
One line of a table = one line of a csv as drawn, and one with the changes and the building steps."""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OK, ON, CH = 'after the coupon', 'our pages today', 'with the changes'
WAS, OLDER = 'before the change', 'with the old sizes'                    # OLGA Iris: the drawings of 1 January 2027 after the coupon, in iris_drive.py and in iris_fits.py
F5, F7 = 'F5 Foot Strip stands proud of the side of the foot', 'F7 Front and rear screw holes of the strips against the threads in the plate (y)'
# requirement, file, (state, stack) as drawn or None, (state, stack) at the end, counts for one ..., what the builder does
LINK = [
    ('Pads touch over their whole length, closed', 'link_arms', (OK, 'Pads parallel, closed: tips against lower ends'), (OK, 'Pads parallel, closed, set with foil'), 'hand', 'Step 9: over 0.5 mm open at one end, lay foil under one end of the finger foot'),
    ('Knuckles turn freely', 'link_arms', (OK, 'Tightest of the four knuckle places of a hand, as drawn'), (OK, 'Tightest of the four knuckle places of a hand, with the change'), 'hand', 'Step 4: try each knuckle dry, with its shim'),
    ('End play of an outer arm', 'link_arms', (OK, 'End play of an outer arm, as drawn'), (OK, 'End play of an outer arm, with the change'), 'arm', 'Step 8, dry: over 0.6 paper rings, under 0.1 sand the collars'),
    ('Lever plate free of the cam', 'link_drive', (OK, 'Lever plate over the cam, arm at the rear, as drawn'), (OK, 'Lever plate over the cam, arm at the rear, with the changes'), 'arm', 'Step 7: push each arm to the rear and measure with a feeler gauge'),
    ('Roller free of the groove floor', 'link_drive', (OK, 'Roller over the floor of the groove, one shim off below 0.5, as drawn'), (OK, 'Roller over the floor of the groove, one shim off below 0.5, with the changes'), 'arm', 'Step 7: under 0.5 mm take one of the two shims off'),
    ('Pin 5 x 10 free of the groove floor', 'link_drive', (OK, 'Pin 5 x 10 over the floor of the groove, arm at the rear, as drawn'), (OK, 'Pin 5 x 10 over the floor of the groove, arm at the rear, with the changes'), 'arm', 'Step 4: set it with the gauge, 4.6 mm out at the rear'),
    ('Pin 8 x 12 free of the cam', 'link_arms', (OK, 'Pin 8 x 12 over the front face of the cam, as drawn'), (OK, 'Pin 8 x 12 over the front face of the cam, with the change'), 'arm', 'Step 4: measure the pins, 12.1 long or less'),
    ('Pin 8 x 12 free of the front shell', 'link_arms', (OK, 'Front pin of the inner arm to the front shell, as drawn'), (OK, 'Front pin of the inner arm to the front shell, with the change'), 'arm', 'The same measurement. Longer pins: grind one end'),
    ('Rear pin free of the back shell', 'link_arms', (OK, 'Rear pin of the inner arm to the rear door, as drawn'), (OK, 'Rear pin of the inner arm to the back shell, with the change'), 'arm', 'Step 4: set the pins with the arm jig'),
    ('Roller rolls in the groove, not loose', 'link_drive', (OK, 'Roller in the groove, play left'), (OK, 'Roller in the groove, play left'), 'arm', 'Roll a bearing through both grooves of the metal cam. It sticks: send the cam back'),
    ('Middle between the knuckles, closed', 'link_drive', (OK, 'Middle between the knuckles off, 0 mm open'), (OK, 'Middle between the knuckles off, 0 mm open'), 'hand', 'Step 7: half open, left and right may differ by 2 mm at most'),
    ('Cam free of the board', 'link_drive', (OK, 'Edge of the cam over the board'), (OK, 'Edge of the cam over the board'), 'hand', 'Pass a 0.3 mm feeler between board and cam'),
    ('Grip without power, closed (N)', 'link_drive', (OK, 'Grip without power, closed'), (OK, 'Grip without power, closed'), 'hand', 'Test T01 measures it'),
]
RAIL = [
    ('Closed stop leaves room for the full grip', 'rail_guides', ('B', 'Closed stop, room for the full grip of 80 N'), ('C', 'Closed stop, room for the full grip of 80 N'), 'hand', 'Step 6: the closed pads must hold a strip of paper'),
    ('Opens 140 or more', 'rail_guides', ('B', 'Opening at the open stop'), ('C', 'Opening at the open stop'), 'hand', 'Step 3: push both racks toward the thin end of the jaw'),
    ('Jaw slides, drag from errors (N)', 'rail_guides', ('B', 'Drag of one jaw from errors and wipers'), ('C', 'Drag of one jaw from errors and wipers'), 'jaw', 'Step 2: ruler on the rail seat, sand and foil. Step 6: pull with a luggage scale'),
    ('The same, rail with preload (N)', 'rail_guides', ('B', 'Drag of one jaw from errors and wipers, rail with preload'), ('C', 'Drag of one jaw from errors and wipers, rail with preload'), 'jaw', 'Take the light rail without preload if you can choose'),
    ('Rail fits between the end walls', 'rail_guides', ('B', 'Rail end to the end wall'), ('C', 'Rail end to the end wall'), 'rail', 'Measure the rail before you print: 150.5 at most, first hole 4.0 to 5.5'),
    ('Heads of the block screws sit in their cones', 'rail_guides', ('B', 'Four countersunk heads of one block seat'), ('C', 'Four countersunk heads of one block seat'), 'block', 'Look at the heads: 0.2 proud, all four the same'),
    ('Teeth never press on each other', 'rail_drive', (ON, 'Tightest tooth, the same, but the weight of the motor pulls the gear onto the front rack'), (CH, 'Tightest tooth, the same, motor plate pushed half way by hand before it is tightened'), 'hand', 'Step 9: hold the motor plate half way, then tighten. Watch the first slow run'),
    ('Play of one mesh, one shim', 'rail_drive', (ON, 'Play of one mesh at the tightest place, 1 shim on each screw, gear free in the middle'), (ON, 'Play of one mesh at the tightest place, 1 shim on each screw, gear free in the middle'), 'mesh', 'Step 6: measure the free way, 0.10 to 0.50 is good, else change shims'),
    ('Gear runs true', 'rail_drive', (ON, 'Gear runs out over one turn, hub pushed to the middle as far as its play lets it'), (CH, 'Gear runs out over one turn, best of the three places of the hub, then pushed'), 'hand', 'Step 4: pointer on the teeth, 0.10 at most, best of three places. The limit was 0.05'),
    ('Four dowels go into both shells', 'body_foot', ('tuned', 'J1R Four dowels go into both shells, OLGA Rail'), ('tuned', 'J1R Four dowels go into both shells, OLGA Rail (upper rear holes 3.2)'), 'hand', 'Print both shells on one printer. Step 1: drill 3.0, the upper two rear holes 3.2'),
    ('Motor plate screws have air at the tip', 'body_foot', ('tuned', 'S7 M3 x 12 of the motor plate, air at the end of the hole, OLGA Rail (one washer)'), ('tuned', 'S7 M3 x 12 of the motor plate, air at the end of the hole, OLGA Rail (one washer) (hole 0.4 deeper)'), 'hand', 'Never leave the washers out'),
    ('Pads touch over their whole length', 'rail_guides', ('B', 'Pads parallel, air at the tips'), ('C', 'Pads parallel, air at the tips'), 'hand', 'Print one of the two fingers turned by 90 degrees on the plate'),
    ('Fingertips at the same height', 'rail_guides', ('B', 'Height difference of the fingertips'), ('C', 'Height difference of the fingertips'), 'hand', 'Sand the top of the longer finger'),
    ('Thick spring free of the turning gear', 'rail_drive', (ON, 'Thick spring above the turning gear'), (ON, 'Thick spring above the turning gear'), 'hand', 'Step 2: push the rails toward the fingertips while you tighten'),
]
IRIS = [
    ('Teeth never press on each other', 'iris_drive', (WAS, 'Teeth, play at the tightest place of the whole stroke'), (ON, 'Teeth, play at the tightest place of the whole stroke'), 'hand', 'Step 8: open the hand 20 mm and let it close, five times, before the four M3 of the motor unit are tight'),
    ('Play of a fingertip, spring pressing', 'iris_drive', (WAS, 'Play of one fingertip while its spring presses, 80 mm open'), (ON, 'Play of one fingertip while its spring presses, 80 mm open'), 'hand', 'Step 1: glue the three big bearings into the crown'),
    ('Play of a fingertip, pulled outward', 'iris_drive', (WAS, 'Play of one fingertip without spring force, 80 mm open'), (ON, 'Play of one fingertip without spring force, 80 mm open'), 'hand', 'Nothing. Teeth and gearbox have this play, it shows only when a pull is stronger than the spring'),
    ('Middle of a held round part on the axis', 'iris_drive', (WAS, 'Middle of a held round part, distance from the axis of the hand, 80 mm open'), (ON, 'Middle of a held round part, distance from the axis of the hand, 80 mm open'), 'hand', 'Measure it with the robot and a round bar'),
    ('The same middle, from closed to 150 mm', 'iris_drive', (WAS, 'The same middle moves between closed and 150 mm'), (ON, 'The same middle moves between closed and 150 mm'), 'hand', 'Measure it at two openings'),
    ('Three fingers touch a fixed part together', 'iris_drive', (WAS, 'Last finger behind the first one, part that cannot move, 80 mm open'), (ON, 'Last finger behind the first one, part that cannot move, 80 mm open'), 'hand', 'Step 8: push every arm outward while you tighten it'),
    ('Fingertips at the same height', 'iris_drive', (WAS, 'Highest fingertip above the lowest one, closed'), (ON, 'Highest fingertip above the lowest one, closed'), 'hand', 'Trim the soft sleeve that stands out'),
    ('Opens 150 or more', 'iris_drive', (WAS, 'Opening when the first sector meets its rubber stop'), (ON, 'Opening when the first sector meets its rubber stop'), 'hand', 'Trim the rubber stop that is met first'),
    ('Force of a finger without power, closed (N)', 'iris_drive', (ON, 'Force of each finger without power, closed'), (ON, 'Force of each finger without power, closed'), 'hand', 'Test T01 measures it'),
    ('Torque to stay open at 150 mm (N m)', 'iris_drive', (ON, 'Torque to keep the hand open at 150 mm'), (ON, 'Torque to keep the hand open at 150 mm'), 'hand', 'Keep the hand fully open only while it is needed'),
    ('6805 bearing in the crown, room for glue', 'iris_fits', (OLDER, 'Big bearing 6805 in the crown, gap for the glue'), (ON, 'Big bearing 6805 in the crown, gap for the glue'), 'bearing', 'Try every bearing dry, sand the seat until it goes in by hand'),
    ('6802 bearing slides in the body', 'iris_fits', (OLDER, 'Small bearing 6802 in the body, it has to slide'), (ON, 'Small bearing 6802 in the body, it has to slide'), 'bearing', 'Push it down, the wave washer must push it up again. Else sand the seat'),
    ('Neck of an arm in its bearing', 'iris_fits', (OLDER, 'Neck of the arm in the big bearing'), (ON, 'Neck of the arm in the big bearing'), 'arm', 'Sand the neck until it goes in by hand'),
    ('Lower end of a sector in its bearing', 'iris_fits', (OLDER, 'Lower end of the sector in the small bearing'), (ON, 'Lower end of the sector in the small bearing'), 'sector', 'Sand the end until the bearing slides on by hand'),
    ('Steel core of a finger in its arm, room for glue', 'iris_fits', (OLDER, 'Steel core of a finger in the socket of its arm, gap for the glue'), (ON, 'Steel core of a finger in the socket of its arm, gap for the glue'), 'core', 'Step 1: try it dry, then glue it in with a thin film of epoxy'),
    ('Soft sleeve sits tight on its steel core', 'iris_fits', (OLDER, 'Soft sleeve on its steel core, stretched by'), (ON, 'Soft sleeve on its steel core, stretched by'), 'sleeve', 'Pull at each sleeve. Print a loose one again with a smaller hole'),
    ('Crown goes on its three noses', 'iris_fits', (ON, 'Three noses of the crown in their holes, room that is left'), (ON, 'Three noses of the crown in their holes, room that is left'), 'hand', 'File the nose that does not go in'),
    ('Wave washer presses, height left for it', 'iris_fits', (ON, 'Height left for the wave washer'), (ON, 'Height left for the wave washer'), 'pivot', 'Use the washer of the buy list, a flat one does not press'),
]
BOTH = [
    ('Metal rests on metal, no plastic skirt on the robot', 'body_foot', ('tuned', 'F1 Skirt of the shells over the robot flange'), ('tuned', 'F1 Skirt of the shells over the robot flange (skirt 0.2 shorter)'), 'hand', 'Look for light under the skirt'),
    ('Foot strips do not stand out', 'body_foot', ('tuned', F5), ('tuned', F5 + ' (pocket 0.1 deeper, 0.1 longer)'), 'strip', 'Step 1: sand a strip that stands out before the camera bracket goes on'),
    ('Side screws meet their threads', 'body_foot', ('tuned', F7), ('tuned', F7 + ' (both halves closed on the plate)'), 'hand', 'Step 1: glue all strips with both shells closed on the robot plate'),
    ('M8 screw in a UR20 or UR30, depth', 'body_foot', ('tuned', 'S4 M8 x 12 in the UR20 and UR30 flange'), ('tuned', 'S4 M8 x 12 in the UR20 and UR30 flange (seat 0.2 higher)'), 'screw', '6.8 at most may stand out of the adapter'),
    ('688 bearing in its printed seat, room for glue (Link)', 'link_arms', (OK, '688 bearing in the shell, gap for the glue'), (OK, '688 bearing in the shell, gap for the glue'), 'bearing', 'Try every bearing dry, sand until it drops in by its own weight'),
    ('USB-C plug through the window (Link)', 'body_foot', ('tuned', 'U1L USB-C plug through its window, worse side, OLGA Link'), ('tuned', 'U1L USB-C plug through its window, worse side, OLGA Link (plug 11.5 wide)'), 'hand', 'Use a cable with a plug body of 11.5 x 6.5 or less'),
    ('Tool point along the opening, Link', 'body_foot', ('tuned', 'TLx Tool point, along the opening, OLGA Link, closed'), ('tuned', 'TLx Tool point, along the opening, OLGA Link, closed'), 'hand', 'Measure the tool point with the robot'),
    ('Turn of the hand on the robot flange (degrees)', 'body_foot', ('tuned', 'TY Turn of the hand about its axis, plate on the flange'), ('tuned', 'TY Turn of the hand about its axis, plate on the flange'), 'hand', 'Measure the angle too, and again when the plate was off'),
]


def load(name):
    out = {}
    with open(os.path.join(HERE, 'results', name + '.csv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if 'coupon' in r:                                             # body_foot: the state stands in the name
                m = re.fullmatch(r'(.*) \[(raw|tuned)\]', r['stack'])
                out[m[2], m[1]] = r
            else:
                out[r['state'], r['stack']] = r
    return out


def pc(p):
    return 'under 0.01 %' if p < .01 else f'{p:.2g} %' if p < 10 else f'{p:.0f} %'


def verdict(r):
    lo, hi = (float(x) for x in limits(r['need']))
    p = float(r['outside_percent'])
    if float(r['worst_lo']) >= lo and float(r['worst_hi']) <= hi:
        return 'fits, also at the worst case'
    return 'fits in practice' if p <= .3 else 'tight' if p <= 5 else 'does not fit without fitting'


def limits(need):
    m = re.fullmatch(r'(-?[\d.]+) (?:to (-?[\d.]+)|or (more|less))(?: .*)?', need)
    return (m[1], m[2]) if m[2] else (m[1], 'inf') if m[3] == 'more' else ('-inf', m[1])


def table(rows, data):
    L = ['| What must fit | Need | Outside, as drawn | Usual at the end | Worst case at the end | Outside at the end | Verdict | What the builder does |', '|---|---|---|---|---|---|---|---|']
    for word, f, a, b, unit, do in rows:
        x, y = data[f][a], data[f][b]
        v = verdict(y) if f != 'iris_drive' else verdict(y).replace('does not fit without fitting', 'misses too often')          # a play or a force is not a fit
        n = lambda v: f'{float(v):.1f}' if abs(float(y['worst_hi']) - float(y['worst_lo'])) > 8 else f'{float(v):.2f}'
        L.append(f"| {word} | {y['need']} | {pc(float(x['outside_percent']))} | {n(y['usual_lo'])} to {n(y['usual_hi'])} | {n(y['worst_lo'])} to {n(y['worst_hi'])} | {pc(float(y['outside_percent']))} of the {unit}s | {v} | {do} |".replace('meshs', 'meshes'))
    return '\n'.join(L)


def main():
    data = {f: load(f) for f in ('link_arms', 'link_drive', 'rail_guides', 'rail_drive', 'iris_drive', 'iris_fits', 'body_foot')}
    path = os.path.join(HERE, 'README.md')
    with open(path, encoding='utf8') as f:
        t = f.read()
    for name, rows in (('link', LINK), ('rail', RAIL), ('iris', IRIS), ('both', BOTH)):
        a, b = f'<!-- table {name} -->\n', f'\n<!-- end {name} -->'
        if t.count(a) != 1 or t.count(b) != 1:
            raise SystemExit(f'README.md: marks of the table "{name}" are missing')
        t = t[:t.index(a) + len(a)] + table(rows, data) + t[t.index(b):]
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(t)
    print('README.md: four tables written')


if __name__ == '__main__':
    main()
