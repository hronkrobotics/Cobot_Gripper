"""Step-by-step build guide of a gripper: one numbered picture per build step, and BUILD.md. Made from table.py and steps.json.

    python build_guide.py link                  all pictures and BUILD.md
    python build_guide.py link 5 7c             only the pictures of step 5 and the file step_07c.jpg, then BUILD.md
    python build_guide.py link text             only BUILD.md
    python build_guide.py options tables        only the tables in the pages PRINT.md, ORDER_METAL.md and options/README.md. "text" does that, too
    python build_guide.py drawing setup link x.jpg      only this drawing (functions drawing_... below), into this file
Needs BPY_PYTHON like photo.py. Pictures: <gripper>/guide/step_01.jpg ... New parts are blue and carry a number, screws and pins stand a little out of
their holes, on a thin line. The numbers in the picture are the numbers in the parts table of the step.

Entries of steps.json that only this tool reads (all optional, the other entries are explained in dev/site/README.md):
    "show": ["Motor Plate", "ak45*"]    work on the bench: of the earlier parts only these are in the picture. [] shows only new parts
    "only": ["Hub", "pinion*"]          of the new parts only these are in the picture
    "hide": ["Front Shell", "armL/*"]   leave these out. In every list a pattern is a part name or group/part, so "armL/*" is the whole left arm. "m6x12_csk@5" = only the ones of step 5,
                                        "m6x12_csk#2" = of several in one group and step only the second, in the order of table.py
    "done": ["Crown"]                   new parts, or parts of "again", that are in their place already: gray, without a number
    "shift": {"ak45*": [0, 0, -60]}     a part stands off by so many mm, without a line. For a unit on its way in
    "cut": {"Body": "y<-5"}             only this side of the part is drawn, here what lies behind y = -5. To look inside
    "half": "front"                     "front" or "rear": leave out every part whose middle lies more than 5 mm on the other side of the parting plane y = 0
    "photo": [60, 25]                   camera for this picture, like "view": angle round the gripper (90 front, 0 right side, -90 back), angle above the ground
    "focus": ["m2.5x8*"]                the picture is filled by these parts
    "pull": {"Cam Disc": [0, 40, 0]}    a new part stands off by so many mm. Screws, inserts, pins and bearings do that by themselves, "m3x8*": 0 stops it
    "check": "The arm turns freely"     how the builder sees that it is right
    "minutes": 20                       time for the step, a guess of the author
    "wait": "then 24 h for the glue"    said behind the minutes. "wait_h": 24 are the hours of glue in it, their sum is {glue_days} in guide_start.md
    "more": [{"text": "The spring in its lock", "open": 78, "only": ["Spring*"], "photo": [30, 20]}]
                                        more pictures of the same step. Each takes its own open, show, only, hide, half, photo, focus and pull
    "part": "b"                         in a picture: it belongs to this part of the step (see "text"), without it to the first part
    "drawing": "lock"                   in "more": no photo, a drawing from the function drawing_lock below (also "leads" and "setup")
    "also": [{"part": "Thermal fuse", "pieces": 1, "id": "E105"}]
                                        rows for the parts table that the CAD does not have in this step. "id" finds the shop in bom/olga.json, "from": "step 8" says where it lies
    "again": ["Cam Disc"]               parts of an earlier step that get a number and the blue color once more
    "say": {"plug_link": {"part": "Motor lead", "pieces": "1", "from": "step 2"}}      other words for a row of the table
    "stand_in": {"Cam Disc": {"make": "tools.cam_trial", "part": "Cam Trial", "folder": "bench", "name": "Trial cam"}}
                                        this bench tool takes the place of the part, in the pictures and in the table, until a step has the part in "again"
    "links": {"test T02": "../../dev/tests/..."}       these words of the text become a link in BUILD.md
    "props": [{"no": "A", "rod": [[0, 23, 27], [0, 23, 88]], "d": 3}]
                                        in a picture: things that the CAD does not have, in yellow, with a letter instead of a number. World places in mm.
                                        "rod" = from, to. "wrench": 10 (size), "at": [x, y, z], "deg": 30, "long": 150. "arrow": 30 (radius), "at", "from": 0, "to": 90 degrees,
                                        "front": true stands it upright, as seen from the front (0 degrees = right, 90 = up)
                                        A row of "also" with the same "no" explains the letter in the parts table. A "no" of more than two letters is a word in a box.
                                        "box": [[x, y, z], [x, y, z]]. "ball": [x, y, z], "d": 2. "loop": [60, 24] is a cable tie with this free inside, "at", "rot". "coils" is a spring, see coil().
                                        "color": yellow, orange, gray, dark, wood, glass, blue, light
    "free": [{"part": "Spring Stretcher", "make": "tools.spring_stretcher", "at": [0, 0, 0], "rot": [0, 0, 90]}]
                                        in a picture: a part of the hand or a bench tool at any place, turned round x, y, z. Otherwise like "props"
    "paint": {"spring*": "orange"}      in a picture: another color for these parts
    "lay": "back"                       in a picture: everything lies on its back, or on its "face". All places are still those of the standing hand
Entries beside "steps", for the whole file:
    "names": {"standoff_m6_60": "Steel core M6 x 60"}  name for people. Goes before dev/site/content/part_names.json
    "same": {"spring_up": "spring_low"} two drawn parts that are one thing in the hand: one number, one row, counted once
"text": one line for each action. A line "Part a, metal cam in:" starts a part of the step with its own list and pictures. "Careful, " starts a warning. The
website shows the same lines, so every line begins with a capital letter and ends with a full stop.
A new part that no picture of the step shows is reported as HIDDEN. Change photo, show, hide or pull until every part can be seen.
BUILD.md = guide_start.md + the steps + guide_end.md, both written by hand, both in the folder of the gripper. {steps}, {hours} and {glue_days} in them are filled in.

Tables that nobody types. A line in guide_start.md or guide_end.md that is only one of these words is replaced:
    {printed_parts}   pieces, material, nozzle, time, grams, plate        from table.py, print/parts.csv, print/PLATES.md
    {metal_parts}     pieces, material, finish, size, files                from table.py, drawings/machining.csv
    {bench_tools}     the printed tools of the bench, time and grams       from bench/print/parts.csv
    {print_plates}    the plates with a link to each file, time and grams  from print/PLATES.md
    {bench_plates}    the same for the bench tools                         from bench/print/PLATES.md
The three pages named above hold the same tables between <!-- table link printed_parts --> and <!-- /table -->.
What a file does not know stays "-" with a sentence below the table. So run printing.py and drawing.py first, this script after them.
"""
import csv
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import asm                                                             # noqa: E402

W, H = 1500, 1050
BLUES = [(.33, .60, .97), (.16, .43, .88), (.47, .72, 1.0)]                  # big new parts take turns, so that one can tell them apart
DEEP = (.05, .20, .62)                                                 # new screws, pins, bearings
GUIDE = {'petcf': (.47, .48, .50), 'asagf': (.62, .60, .57), 'tpu': (.93, .66, .42), 'peba': (.86, .86, .82), '6061': (.80, .81, .83), 'steel': (.70, .71, .73),
         'stainless': (.74, .75, .77), 'brass': (.80, .68, .42), 'pom': (.82, .82, .82), 'pcb': (.22, .50, .34), 'rubber': (.35, .35, .36), 'copper': (.75, .50, .36)}
SMALL = re.compile(r'^(m\d[\d.]*x|insert_|dowel_|b\d{3,4}(_2rs|zz)?$|standoff|shim|wave_washer|m\d.*washer|m\d.*nut)')
HANDS = ('Link', 'Rail', 'Iris')


YELLOW = (.98, .74, .10)                                               # things that the CAD does not have: pins, a wrench, arrows
PAINT = dict(yellow=YELLOW, orange=(1.0, .42, .04), gray=(.60, .62, .65), dark=(.20, .21, .23), wood=(.78, .58, .34), glass=(.66, .84, .92), blue=BLUES[1], light=BLUES[2])


def turned(v, rot):
    """points turned round x, then y, then z, in degrees"""
    for k, deg in enumerate(rot or ()):
        c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
        i, j = (k + 1) % 3, (k + 2) % 3
        v = v.copy()
        v[:, i], v[:, j] = c * v[:, i] - s * v[:, j], s * v[:, i] + c * v[:, j]
    return v


def coil(q):
    """a spring along z from z = 0. "coils": [[5, 6], [44, 80.9], [5, 6]] = five coils on 6 mm, then 44 on 80.9, then five on 6"""
    r, w = (q['od'] - q['wire']) / 2, q['wire'] / 2
    ang, z = [0.0], [0.0]
    for n, long in q['coils']:
        k = int(n * 24)
        ang += [ang[-1] + 2 * np.pi * n * (i + 1) / k for i in range(k)]
        z += [z[-1] + long * (i + 1) / k for i in range(k)]
    ang, z = np.array(ang), np.array(z)
    m, ring = len(ang), np.linspace(0, 2 * np.pi, 10, endpoint=False)
    out, up = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1), np.array([0, 0, 1.0])
    mid = out * r + z[:, None] * up
    v = (mid[:, None] + w * (np.cos(ring)[None, :, None] * out[:, None] + np.sin(ring)[None, :, None] * up)).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(10), indexing='ij')
    a, b, c, d = i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + j, (i + 1) * 10 + (j + 1) % 10
    return v, np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([b, d, c], -1).reshape(-1, 3)])


def prop(q):
    """mesh of a thing that is only in the picture, see "props" above"""
    import manifold3d as m3
    circle = lambda r: m3.CrossSection.circle(r, 48)
    if 'coils' in q:
        v, t = coil(q)
        return turned(v, q.get('rot')) + np.array(q['at'], float), t
    if 'box' in q:
        a, b = (np.array(p, float) for p in q['box'])
        m = m3.Manifold.cube((b - a).tolist()).translate(a.tolist())
    elif 'ball' in q:
        m = m3.Manifold.sphere(q.get('d', 2) / 2, 32).translate(q['ball'])
    elif 'loop' in q:                                                  # a cable tie: long and wide are the free inside, it lies in the plane z = 0 before "rot"
        x, y = (k / 2 for k in q['loop'])
        r = min(x, y, q.get('r', 8))
        inner = m3.CrossSection([[[-x + r, -y + r], [x - r, -y + r], [x - r, y - r], [-x + r, y - r]]]) if x > r and y > r else m3.CrossSection.square([max(2 * (x - r), .02), max(2 * (y - r), .02)], True)
        inner = inner.offset(r, m3.JoinType.Round, 2, 64)
        band = q.get('band', 3.6)
        m = m3.Manifold.extrude(inner.offset(1.3, m3.JoinType.Round, 2, 64) - inner, band).translate([0, 0, -band / 2])
        if q.get('head', True):                                        # its lock
            m += m3.Manifold.cube([6.5, 5.0, 5.6], True).translate([q.get('head_x', 0), y + 2.2, 0])
        mesh = m.to_mesh()
        return turned(np.array(mesh.vert_properties, float)[:, :3], q.get('rot')) + np.array(q['at'], float), np.array(mesh.tri_verts)
    elif 'rod' in q:
        a, b = (np.array(p, float) for p in q['rod'])
        d = b - a
        n = float(np.linalg.norm(d))
        r = q.get('d', 3) / 2
        m = m3.Manifold.extrude(circle(r), n)
        if q.get('tip'):                                               # a straight arrow
            m += m3.Manifold.cylinder(6.5 * r, 2.4 * r, 0.05, 48).translate([0, 0, n])
        m = m.rotate([0, float(np.degrees(np.arccos(d[2] / n))), float(np.degrees(np.arctan2(d[1], d[0])))]).translate(a.tolist())
    elif 'wrench' in q:                                                # open end, the jaw at "at", the handle points to "deg"
        w, long = q['wrench'], q.get('long', 120)
        hexagon = m3.CrossSection.circle(w / 3 ** .5, 6)                # two of its flats lie along the handle, so "deg" is the angle of a corner of the nut
        c = circle(w * 1.1) + m3.CrossSection.square([long, w * .9]).translate([0, -w * .45]) + circle(w * .9).translate([long, 0])
        c = c - hexagon - m3.CrossSection.square([w * 2, w]).translate([-w * 2, -w / 2]) - circle(w * .45).translate([long, 0])
        m = m3.Manifold.extrude(c, q.get('t', 5)).rotate([0, 0, q.get('deg', 0)]).translate(q['at'])
    else:                                                              # bent arrow round the upright axis through "at", with "front" round the axis that points to the front
        r, a, b, w = q['arrow'], q.get('from', 0), q.get('to', 90), q.get('w', 2.4)
        s = 1 if b > a else -1
        n = max(4, int(abs(b - a) / 4))
        on = lambda deg, k=r: [k * np.cos(np.radians(deg)), k * np.sin(np.radians(deg))]
        angles = np.linspace(a, b, n + 1)
        ring = [on(x, r + w / 2) for x in angles] + [on(x, r - w / 2) for x in angles[::-1]]
        tip = [on(b, r + w * 1.6), on(b + s * np.degrees(w * 3.4 / r)), on(b, r - w * 1.6)]
        c = m3.CrossSection([ring[::s]]) + m3.CrossSection([tip[::s]])      # the outline has to run counter-clockwise
        m = m3.Manifold.extrude(c, q.get('t', 1.2))
        m = m.transform([[-1, 0, 0, q['at'][0]], [0, 0, 1, q['at'][1]], [0, 1, 0, q['at'][2]]]) if q.get('front') else m.translate(q['at'])
    mesh = m.to_mesh()
    return np.array(mesh.vert_properties, float)[:, :3], np.array(mesh.tri_verts)


def trim(m, cut):
    """mesh of what is left of a part: "y<-5" keeps only what lies behind y = -5"""
    k, side, at = re.match(r'([xyz])([<>])(-?[\d.]+)$', cut).groups()
    d = 1 if side == '>' else -1
    q = m.trim_by_plane([float(d * (x == k)) for x in 'xyz'], d * float(at)).to_mesh()
    return np.array(q.vert_properties, float)[:, :3], np.array(q.tri_verts)


def match(name, group, pats):
    """a pattern fits the part name or "group/part" """
    return any(fnmatch.fnmatchcase(f'{group}/{name}' if '/' in q else name, q) for q in pats or ())


def names():
    with open(os.path.join(REPO, 'dev', 'site', 'content', 'part_names.json'), encoding='utf8') as h:
        return {k: v for k, v in json.load(h).items() if not k.startswith('_')}


def plain(part, table):
    """name for people"""
    for k, v in table.items():
        if fnmatch.fnmatchcase(part, k):
            return v
    m = re.match(r'^m([\d.]+)x([\d.]+)_(\w+)$', part)
    if m:
        kind = dict(csk='countersunk screw', cap='socket head screw', low='low head screw', plastic='thread-forming screw').get(m[3], m[3])
        return f'M{m[1]} x {m[2]} {kind}'
    m = re.match(r'^dowel_([\d.]+)x([\d.]+)$', part)
    if m:
        return f'Pin {m[1]} x {m[2]}'
    m = re.match(r'^insert_m([\d.]+)$', part)
    if m:
        return f'M{m[1]} heat-set insert'
    m = re.match(r'^b(\d{3,4})$', part)
    if m:
        return f'Ball bearing {m[1]}'
    m = re.match(r'^m([\d.]+)_washer$', part)
    if m:
        return f'M{m[1]} washer'
    m = re.match(r'^shim_([\d.]+)x([\d.]+)x([\d.]+)$', part)
    if m:
        return f'Shim {m[1]} x {m[2]} x {m[3]}'
    return part if part[:1].isupper() else part.replace('_', ' ').capitalize()


# ---------------------------------------------------------------- tables from the files of the slicer, the drawings and the parts list
PAGES = ('PRINT.md', 'ORDER_METAL.md', 'options/README.md')               # below mechanical/
MATNAME = dict(petcf='PET-CF', tpu='TPU 95A', peba='PEBA 90A', asagf='ASA-GF')


def rows_of(path, key='part'):
    """{part: row} of a csv file, {} when it is not there"""
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8-sig', newline='') as h:
        return {r[key]: r for r in csv.DictReader(h)}


def buy_list(folder):
    """{part name of the CAD: entry of bom/olga.json} for one gripper"""
    out, hand = {}, os.path.basename(folder)
    try:
        with open(os.path.join(REPO, 'bom', 'olga.json'), encoding='utf8') as h:
            items = json.load(h)['items']
    except FileNotFoundError:
        return out
    for own in (True, False):                                           # "Hub (Iris)" is another part than "Hub", so the names with a hand in brackets come first
        for it in items:
            for k in re.split(r',\s*', it['cad']):
                m = re.search(r' \((%s)\)$' % '|'.join(HANDS), k)
                if bool(m) != own or m and m[1].lower() != hand:
                    continue
                k = k[:m.start()] if m else k
                if k and (it['status'] == 'required' or hand.title() not in HANDS):
                    out.setdefault(k, it)
    return out


def file_of(folder, sub, part, ends):
    """exact spelling of the file: GitHub knows capital letters, Windows does not"""
    d, want = os.path.join(folder, sub), part.lower().replace(' ', '_') + ends
    return next((f'{sub}/{f}' for f in sorted(os.listdir(d)) if f.lower() == want), None) if os.path.isdir(d) else None


APART = {'Hub': lambda e: f', {e[2]:.1f} mm long', 'Motor Plate': lambda e: ', {:.0f} x {:.0f} mm'.format(*sorted(e)[:0:-1])}   # same name in more than one hand, but another part


def us(text):
    return text.replace('Aluminium', 'Aluminum').replace('nodis', 'nodiz')


def hours(minutes):
    m = int(round(float(minutes)))
    return f'{m // 60} h {m % 60:02d}' if m >= 60 else f'{m} min'


class Tables:
    """A = Asm of the gripper, page = the file the table goes into, for the links"""
    def __init__(self, A, page):
        self.A, self.dir, self.T = A, A.dir, A.T
        self.link = lambda f: os.path.relpath(os.path.join(A.dir, f), os.path.dirname(page)).replace(os.sep, '/')
        self.count = {}
        for q in A.place(0.0):
            self.count[q[2]] = self.count.get(q[2], 0) + 1

    def of(self, kind):
        return [(p, self.count[p]) for p in self.T.PARTS if p in self.count and self.T.PARTS[p]['kind'] == kind]

    def command(self, script):
        return f'`python mechanical/cadkit/{script} {self.A.name}`'

    def plates(self, sub='print'):
        """from PLATES.md: {part: "1, 2"}, the sentences about the time, and the rows of the table"""
        f, where, total, lines = os.path.join(self.dir, sub, 'PLATES.md'), {}, [], []
        for line in open(f, encoding='utf8').read().splitlines() if os.path.exists(f) else ():
            c = [q.strip() for q in line.strip('|').split('|')]
            if len(c) == 8 and c[0].isdigit():
                lines.append(c)
                for m in re.finditer(r'\d+ x (.+?)(?=, \d+ x |$)', c[2]):
                    where.setdefault(m[1], []).append(c[0])
            elif len(c) == 8 and c[2] == 'all plates':
                total.append(f'All plates one after the other: {c[5]}, {c[6]} g.')
        return {k: ', '.join(v) for k, v in where.items()}, total, lines

    def plate_table(self, sub):
        _, total, lines = self.plates(sub)
        if not lines:
            return [f"Not sliced yet. {self.command('printing.py')} makes the plates and writes this table."]
        d = os.path.join(self.dir, sub, 'plates')
        out = ['| Open this file | Parts on it | Plastic | Time | Filament |', '|---|---|---|---|---|']
        for c in lines:
            f = next((q for q in sorted(os.listdir(d)) if f'_plate_{c[0]}_' in q), None) if os.path.isdir(d) else None
            name = f'[Plate {c[0]}]({self.link(sub + "/plates/" + f)})' if f else f'Plate {c[0]}'
            parts = re.sub(r'\b1 x ', '', c[2])
            out.append(f'| {name} | {parts} | {c[4]} | {c[5]} | {c[6]} g |')
        return out + ['', ' '.join(total)]

    def print_plates(self):
        return self.plate_table('print')

    def bench_plates(self):
        return self.plate_table('bench/print')

    def printed_parts(self):
        rows, (where, total, _) = rows_of(os.path.join(self.dir, 'print', 'parts.csv')), self.plates()
        out = ['| Part | Pieces | Material | Nozzle | Time each | Grams each | Plate |', '|---|---|---|---|---|---|---|']
        order = list(MATNAME)
        solid = unknown = False
        for part, n in sorted(self.of('printed'), key=lambda q: (order.index(self.T.PARTS[q[0]]['mat']), -self.A.grams(q[0]))):
            r, d = rows.get(part, {}), self.T.PARTS[part]
            f = file_of(self.dir, 'print/stl', part, '.stl')
            t, g = r.get('minutes_each'), r.get('grams_each')
            solid, unknown = solid or not g, unknown or not t or part not in where
            grams = float(g) if g else self.A.grams(part)
            out.append(f"| {f'[{part}]({self.link(f)})' if f else part} | {n} | {MATNAME[d['mat']]} | {r.get('nozzle_mm') or d.get('nozzle', 0.4)} | {hours(t) if t else '-'} | "
                       f"{grams:.{0 if grams >= 10 else 1}f}{'' if g else '*'} | {where.get(part, '-')} |")
        out.append('')
        if total:
            out.append(f"{' '.join(total)} [All plates]({self.link('print/PLATES.md')}).")
        if solid:
            out.append('\\* Grams of the solid part from the CAD, not from the slicer.')
        if unknown:
            out.append(f"A dash means: not sliced yet. {self.command('printing.py')} fills it in.")
        return out

    def bench_tools(self):
        out = []
        for part, r in rows_of(os.path.join(self.dir, 'bench', 'print', 'parts.csv')).items():
            f = file_of(self.dir, 'bench/print/stl', part, '.stl')
            t, g = r.get('minutes_each'), r.get('grams_each') or r.get('grams_solid_cad')
            out.append(f"| {f'[{part}]({self.link(f)})' if f else part} | {r['pieces']} | {r['material']} | {hours(t) if t else '-'} | {float(g):.0f} |")
        if not out:
            print(f'{self.A.name}: bench/print/parts.csv is not there, no table of the bench tools')
            return []
        return ['| Tool | Pieces | Material | Time each | Grams each |', '|---|---|---|---|---|'] + out

    def metal_parts(self):
        rows = rows_of(os.path.join(self.dir, 'drawings', 'machining.csv'))
        out = ['| Part | Upload | Quantity | Material | Finish | When to order |', '|---|---|---|---|---|---|']
        missing = False
        draw = {**getattr(sys.modules.get('olga_shared'), 'DRAW', {}), **getattr(self.T, 'DRAW', {})}   # shared parts: common/olga_shared.py
        coupon = self.A.name.title() not in HANDS or os.path.isdir(os.path.join(REPO, 'mechanical', 'print_coupon', self.A.name))      # else the hand has a fit test in bench/
        for part, n in sorted(self.of('machined'), key=lambda q: -self.A.grams(q[0])):
            r, d = rows.get(part, {}), draw.get(part, {})
            files = [(q, file_of(self.dir, 'drawings', part, '.' + q.lower())) for q in ('STEP', 'PDF', 'DXF')]
            missing = missing or not files[0][1] or not files[1][1]
            name = part + (APART[part](np.ptp(self.A.mesh(part)[0], axis=0)) if part in APART else '')
            out.append(f"| {name} | {', '.join(f'[{q}]({self.link(f)})' for q, f in files if f) or '-'} | {f'{n + 1}, one for the test coupon' if part == 'Foot Strip' and coupon else n} | {us(r.get('material') or d.get('material', '-'))} | "
                       f"{us(r.get('finish') or d.get('finish') or getattr(self.T, 'FINISH', '-'))} | {'**Last,** after step 11 of the build' if part == 'Cam Disc' else 'after the test coupon' if coupon else 'after the fit test'} |")
        if missing:
            out += ['', f"A part without files has no drawing yet. {self.command('drawing.py')} makes it."]
        return out


def pages(A):
    """writes the tables of one gripper into the pages"""
    for name in PAGES:
        p = os.path.join(REPO, 'mechanical', *name.split('/'))
        if not os.path.exists(p):
            continue
        with open(p, encoding='utf8', newline='') as h:
            old = h.read()
        T = Tables(A, p)
        new = re.sub(rf'(<!-- table {re.escape(A.name)} (\w+) -->\n).*?(?=<!-- /table -->)', lambda m: m[1] + '\n'.join(getattr(T, m[2])()) + '\n\n', old, flags=re.S)
        if new != old:
            with open(p, 'w', encoding='utf8', newline='') as h:
                h.write(new)
            print(p)


def parts_of(text):
    """[[letter, title, actions], ...] of one step. A line "Part b, three springs:" begins a new part, every other line is one action"""
    parts = [['', '', []]]
    for q in text.strip().split('\n'):
        m = re.match(r'^Part ([a-z]), (.+):$', q)
        if m:
            parts.append([m[1], m[2], []])
        else:
            parts[-1][2].append(q)
    return [q for q in parts if q[0] or q[2]]


class Guide:
    def __init__(self, gripper):
        self.A = gripper if isinstance(gripper, asm.Asm) else asm.Asm(gripper)
        self.dir = self.A.dir
        with open(os.path.join(self.dir, 'steps.json'), encoding='utf8') as h:
            self.src = json.load(h)
        self.steps = sorted(self.src['steps'], key=lambda s: s['step'])
        self.place = self.A.place(0.0)
        self.num = [p[4] for p in self.place]
        for s in self.steps:
            for pat in s.get('parts', []):
                for i, p in enumerate(self.place):
                    if fnmatch.fnmatchcase(p[2], pat):
                        self.num[i] = s['step']
        seen = {}
        self.nth = []                                                  # 1, 2, ... among the same parts of one group and step
        for n, (_, g, part, _, _) in zip(self.num, self.place):
            seen[n, g, part] = seen.get((n, g, part), 0) + 1
            self.nth.append(seen[n, g, part])
        self.names = {**self.src.get('names', {}), **names()}
        self.names.update(self.src.get('names', {}))
        self.same = self.src.get('same', {})
        self.buy = buy_list(self.dir)
        with open(os.path.join(REPO, 'bom', 'olga.json'), encoding='utf8') as h:
            self.shop = {it['id']: it for it in json.load(h)['items']}
        self.out = os.path.join(self.dir, 'guide')
        self.stand = {}                                                # step number: {part: entry of "stand_in"}
        now = {}
        for s in self.steps:
            now = {k: v for k, v in {**now, **s.get('stand_in', {})}.items() if not match(k, '', s.get('again'))}
            self.stand[s['step']] = now

    def back(self, i, pats):
        """place i has one of these patterns: a part name or group/part, with "@5" only the ones of step 5, with "#2" only the second one of this step in its group"""
        g, part = self.place[i][1:3]
        for q in pats or ():
            name, step, nth = re.match(r'([^@#]*)(?:@(\d+))?(?:#(\d+))?$', q).groups()
            if match(part, g, [name]) and step in (None, str(self.num[i])) and nth in (None, str(self.nth[i])):
                return True
        return False

    def new(self, n):
        """[(part, count), ...] of step n, own parts first, then bought ones, small things last"""
        c, old = {}, next((s.get('again') for s in self.steps if s['step'] == n), None)
        for i, p in enumerate(self.place):
            if p[2] not in self.same and (self.num[i] == n or self.num[i] < n and self.back(i, old)):
                c[p[2]] = c.get(p[2], 0) + 1
        return sorted(c.items(), key=lambda q: (bool(SMALL.match(q[0])), -self.A.grams(q[0])))

    def world(self, n, part, f):
        """mesh in the world, of the part or of what stands in for it in step n"""
        q = self.stand[n].get(part)
        if q:
            self.A.T.PARTS.setdefault(q['part'], dict(make=q['make'], kind='printed', mat='petcf'))
        return self.A.world_mesh(q['part'] if q else part, f)

    # ------------------------------------------------------------ pictures
    def shots(self, s):
        """the pictures of one step: [(file name, entries), ...]"""
        n = s['step']
        out = [(f'step_{n:02d}.jpg', s)]
        for k, m in enumerate(s.get('more', [])):
            out.append((f'step_{n:02d}{chr(98 + k)}.jpg', {**{q: s[q] for q in ('step', 'view', 'open', 'again') if q in s}, **m}))
        return out

    def job(self, name, s, folder):
        A, n = self.A, s['step']
        order = [q[0] for q in self.new(n)]
        arr, items = {}, []
        for (i, g, part, f, _), num in zip(A.place(float(s.get('open', 0))), self.num):
            done = self.back(i, s.get('done'))
            fresh = not done and (num == n or num < n and self.back(i, s.get('again')))
            keep = None if done else s.get('only' if fresh else 'show')
            if num > n or self.back(i, s.get('hide')) or (keep is not None and not self.back(i, keep)):
                continue
            v, t = self.world(n, part, f)
            cut = next((q for k, q in (s.get('cut') or {}).items() if self.back(i, [k])), None)
            if cut:
                v, t = trim(self.A.closed(v, t), cut)
            if s.get('half') and dict(front=1, rear=-1)[s['half']] * (v[:, 1].min() + v[:, 1].max()) / 2 < -5:
                continue
            off = next((q for k, q in (s.get('shift') or {}).items() if self.back(i, [k])), None)
            v = v + np.array(off, float) if off else v
            it = dict(name=part, mat='', own=True, fit=not s.get('focus') or self.back(i, s['focus']))
            d = A.T.PARTS[part]
            paint = next((q for k, q in (s.get('paint') or {}).items() if self.back(i, [k])), None)
            if fresh:
                k = order.index(self.same.get(part, part))
                it.update(col=DEEP if SMALL.match(part) else BLUES[k % 3], label=k + 1)
                off = next((q for k, q in (s.get('pull') or {}).items() if self.back(i, [k])), None)
                if off is None and SMALL.match(part):
                    z = np.array(f[3], float)
                    size = float(np.ptp(A.mesh(part)[0][:, 2]))
                    it['pull'] = dict(axis=z.tolist(), by=size + 5.0, sign=-1 if re.match(r'^m\d[\d.]*x', part) else 0)
                elif off:
                    it['pull'] = dict(shift=[float(q) for q in off])
            else:
                it['col'] = (.40, .41, .43) if part.startswith('ak45') else GUIDE['petcf'] if part in self.stand[n] else GUIDE.get(d.get('mat'), (.6, .6, .62))
            if paint:
                it['col'] = PAINT[paint]
            arr[f'v{len(items)}'], arr[f't{len(items)}'] = v.astype(np.float32), t.astype(np.int32)
            items.append(it)
        for q in s.get('free', []) + s.get('props', []):
            if 'part' in q:                                            # a part of the hand or a bench tool, anywhere in the picture
                if q.get('make'):
                    A.T.PARTS.setdefault(q['part'], dict(make=q['make'], kind='printed', mat='petcf'))
                v, t = A.mesh(q['part'])
                v = turned(v, q.get('rot')) + np.array(q['at'], float)
            else:
                v, t = prop(q)
            arr[f'v{len(items)}'], arr[f't{len(items)}'] = v.astype(np.float32), t.astype(np.int32)
            items.append(dict(name=q.get('part') or f"prop {q.get('no', '')}", mat='', own=True, fit=q.get('fit', not s.get('focus')), col=PAINT[q.get('color', 'yellow')], **({'label': q['no']} if q.get('no') else {})))
        if s.get('lay'):                                               # "back": the front looks up. "face": the front looks down
            sign = [1, -1, 1] if s['lay'] == 'back' else [1, 1, -1]
            for k, it in enumerate(items):
                arr[f'v{k}'] = arr[f'v{k}'][:, [0, 2, 1]] * np.array(sign, np.float32)
                it.get('pull', {}).update({w: [q[0] * sign[0], q[2] * sign[1], q[1] * sign[2]] for w, q in it.get('pull', {}).items() if w in ('axis', 'shift')})
        az, el = (s.get('photo') or s.get('view') or [60, 25])[:2]
        a, e = np.radians(az), np.radians(el)
        npz = os.path.join(folder, name + '.npz')
        np.savez(npz, **arr)
        return dict(npz=npz, items=items, view=f'{np.cos(a) * np.cos(e):.5f},{np.sin(a) * np.cos(e):.5f},{np.sin(e):.5f}', path=os.path.join(folder, name + '.png'), w=W, h=H,
                    zoom=.86, samples=64, exposure=.15, ground=0 if el < 0 else 1, look='flat')

    def pictures(self, only=None):
        bpy = os.environ.get('BPY_PYTHON', '')
        if not bpy:
            sys.exit('Set BPY_PYTHON to the Python that has bpy (see photo.py).')
        todo = [q for s in self.steps for q in self.shots(s) if not only or str(s['step']) in only or q[0][5:-4].lstrip('0') in only]
        os.makedirs(self.out, exist_ok=True)
        for name, s in [q for q in todo if q[1].get('drawing')]:
            globals()['drawing_' + s['drawing']](os.path.join(self.out, name), self.A.name)
            print(f'guide/{name}  drawing {s["drawing"]}')
        todo = [q for q in todo if not q[1].get('drawing')]
        with tempfile.TemporaryDirectory() as tmp:
            jobs = [self.job(name, s, tmp) for name, s in todo]
            cfg = os.path.join(tmp, 'jobs.json')
            with open(cfg, 'w', encoding='utf8') as h:
                json.dump(jobs, h)
            r = subprocess.run([bpy, os.path.join(HERE, 'photo_blender.py'), cfg], capture_output=True, text=True, encoding='utf8', errors='replace', stdin=subprocess.DEVNULL)
            if r.returncode:
                sys.exit(r.stdout[-1500:] + r.stderr[-3000:])
            seen = {}
            for (name, s), j in zip(todo, jobs):
                marks = {}                                             # a step without new parts has no numbers, then there is no such file
                if os.path.exists(j['path'] + '.json'):
                    with open(j['path'] + '.json', encoding='utf8') as h:
                        marks = {k: m for k, m in json.load(h).items() if m['seen']}
                for k in {q['no'] for q in s.get('free', []) + s.get('props', []) if q.get('no')} - set(marks):
                    print(f'guide/{name}  HIDDEN: prop {k}')
                seen.setdefault(s['step'], set()).update(int(k) for k in marks if k.isdigit())
                draw(j['path'], marks, os.path.join(self.out, name))
                print(f'guide/{name}  {len(marks)} numbers')
            for n, got in seen.items() if not only or all(q.isdigit() for q in only) else ():
                miss = [plain(p, self.names) for i, (p, _) in enumerate(self.new(n)) if i + 1 not in got]
                if miss:
                    print(f'step {n} HIDDEN: {", ".join(miss)}')

    # ------------------------------------------------------------ text
    def row(self, s, part, count):
        """name with a link to its file or shop, pieces, where it comes from"""
        say = next((v for k, v in s.get('say', {}).items() if match(part, '', [k])), {})
        d, it, q = self.A.T.PARTS[part], self.buy.get(part), self.stand[s['step']].get(part)
        name, f, kind = plain(part, self.names), None, 'bought'
        if q:
            name, kind = q['name'], 'printed'
            f = file_of(self.dir, q['folder'] + '/print/stl', q['part'], '.stl')
        elif d['kind'] == 'printed':
            kind, f = 'printed', file_of(self.dir, 'print/stl', part, '.stl')
        elif d['kind'] == 'machined':
            kind, f = 'metal', file_of(self.dir, 'drawings', part, '.pdf')
        elif it and it.get('primary'):
            f = it['primary']['link']
        name = say.get('part', name)
        return f"{f'[{name}]({f})' if f and 'from' not in say else name} | {say.get('pieces', count)} | {say.get('from', kind)}"

    def more_row(self, q):
        it = self.shop.get(q.get('id')) or {}
        f = (it.get('primary') or {}).get('link')
        name = q['part']
        return f"{f'[{name}]({f})' if f else name} | {q.get('pieces', 1)} | {q.get('from', 'bought')}"

    def text(self):
        made = Tables(self.A, os.path.join(self.dir, 'BUILD.md'))
        auto = {k: getattr(made, k) for k in ('printed_parts', 'print_plates', 'metal_parts', 'bench_tools', 'bench_plates')}
        word = dict(steps=len(self.steps), hours=f"{sum(s.get('minutes', 0) for s in self.steps) / 60:.0f}", glue_days=f"{sum(s.get('wait_h', 0) for s in self.steps) / 24:.0f}")

        def read(n):
            p = os.path.join(self.dir, n)
            t = open(p, encoding='utf8').read().strip() + '\n' if os.path.exists(p) else ''
            t = re.sub(r'^\{(\w+)\}$', lambda m: '\n'.join(auto[m[1]]()) if m[1] in auto else m[0], t, flags=re.M)
            t = re.sub(r'\{(\w+)\}', lambda m: str(word.get(m[1], m[0])), t)
            return re.sub(r'\n{3,}', '\n\n', t)
        out = [read('guide_start.md') or f'# Build {self.A.T.NAME}\n']
        for k, s in enumerate(self.steps):
            links = dict(s.get('links', {}))

            def linked(t):
                """each phrase of "links" becomes a link where it stands first"""
                for w in sorted(links, key=len, reverse=True):
                    if w in t:
                        t = t.replace(w, f'[{w}]({links.pop(w)})', 1)
                return t
            out.append(f'\n## Step {k + 1}: {s["title"]}\n')
            if s.get('minutes'):
                out.append(f'**{s["minutes"]} min{", " + s["wait"] if s.get("wait") else ""}**\n')
            if s.get('warn'):
                out.append('> [!WARNING]\n> ' + linked(s['warn']) + '\n')
            new = [self.row(s, part, c) for part, c in self.new(s['step'])]
            also = [self.more_row(q) for q in s.get('also', [])]
            parts = parts_of(s['text'])
            shots = self.shots(s)
            for i, (letter, title, do) in enumerate(parts):
                mine = [(f, q) for f, q in shots if q.get('part', parts[0][0]) == letter]
                if not i and not letter:
                    out += self.show(mine, s, k)
                if not i and (new or also):
                    out.append('| No. | Part | Pieces | From |\n|---|---|---|---|')
                    out += [f'| {j + 1} | {q} |' for j, q in enumerate(new)] + [f"| {d.get('no', '')} | {q} |".replace('|  |', '| |') for d, q in zip(s.get('also', []), also)] + ['']
                if not i and s.get('tools'):
                    out.append('**Tools:** ' + ' · '.join(s['tools']) + '\n')
                if not i and s.get('torque'):
                    out.append(f'**How tight:** {s["torque"].rstrip(".")}.\n')
                if letter:
                    out.append(f'### {k + 1}{letter}. {title[:1].upper() + title[1:]}\n')
                    out += self.show(mine, s, k)
                j = 0
                for q in do:
                    if q.startswith('Careful, '):
                        out.append(f'{"   " if j else ""}**Careful:** {linked(q[9:10].upper() + q[10:])}')
                        out[-1] = out[-1] if j else out[-1] + '\n'
                    else:
                        j += 1
                        out.append(f'{j}. {linked(q)}')
                out.append('')
            if s.get('check'):
                out.append(f'**Good when:** {linked(s["check"]).rstrip(".")}.')
            if links:
                sys.exit(f'step {s["step"]}: these words of "links" are not in the text: {", ".join(links)}')
        end = read('guide_end.md')
        if end:
            out.append('\n' + end)
        p = os.path.join(self.dir, 'BUILD.md')
        with open(p, 'w', encoding='utf8', newline='\n') as h:
            h.write(re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).rstrip() + '\n')
        print(p)

    @staticmethod
    def show(shots, s, k):
        """the pictures with their words"""
        out = []
        for name, q in shots:
            t = q.get('text', '') if q is not s else s.get('caption', '')
            out.append(f'![Step {k + 1}: {t.split(". ")[0].rstrip(".") if t else s["title"]}](guide/{name})\n')
            if t:
                out.append(f'*{t.rstrip(".")}.*\n')
        return out


INK, PAPER = (20, 28, 44), (246, 247, 249)


def font(size, bold=True):
    from PIL import ImageFont
    for f in (('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf') if bold else
              ('C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf')):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def sheet(h):
    """empty drawing, twice as big as the file"""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W * 2, h * 2), PAPER)
    return im, ImageDraw.Draw(im)


def drawing_lock(path, hand):
    """the edges of the two flanges of the spring cartridge, unrolled, seen from outside with the tube below: put together, LOCK, WORK. Places from _marks in parts_arm.py:
    ONE line at 60 degrees, arrow at 90, TWO lines at 120, way in at 180. A notch every 30 degrees"""
    im, dr = sheet(620)
    from PIL import Image
    post, tube, dark = (70, 118, 214), (150, 186, 244), (12, 34, 92)
    per = 5.2 * 2                                                      # pixels for one degree
    for k, (head, say, at) in enumerate((('1. Put together', 'two notches beyond the TWO lines', 180), ('2. LOCK', 'over the TWO lines', 120), ('3. WORK', 'over the ONE line', 60))):
        x0 = (20 + k * 490) * 2
        X = lambda deg: x0 + (deg - 42) * per * .58 + 30
        dr.rounded_rectangle([x0, 40, x0 + 940, 1200], 28, fill=(255, 255, 255), outline=(214, 220, 230), width=3)
        dr.text((x0 + 470, 110), head, font=font(72), fill=INK, anchor='mm')
        dr.text((x0 + 470, 200), 'Line of the post stands', font=font(42, False), fill=INK, anchor='mm')
        dr.text((x0 + 470, 254), say, font=font(42), fill=INK, anchor='mm')
        for y, col, name in ((360, post, 'Post'), (760, tube, 'Tube')):
            dr.rectangle([x0 + 30, y, x0 + 910, y + 200], fill=col)
            for deg in range(45, 170, 30):                             # notches of the flange, for the screwdriver
                dr.rectangle([X(deg) - 26, y + (0 if y < 500 else 140), X(deg) + 26, y + (60 if y < 500 else 200)], fill=(255, 255, 255))
            dr.text((x0 + 44, y + (-34 if y < 500 else 234)), name + ' flange', font=font(38, False), fill=INK, anchor='lm')
        for deg in (60, 120 - 5, 120 + 5):
            dr.rectangle([X(deg) - 7, 760, X(deg) + 7, 900], fill=dark)
        dr.polygon([(X(76), 830), (X(103), 790), (X(103), 870)], fill=dark)
        dr.text((X(60), 1040), 'ONE', font=font(40), fill=INK, anchor='mm')
        dr.text((X(120), 1040), 'TWO', font=font(40), fill=INK, anchor='mm')
        dr.text((X(60), 1088), 'WORK', font=font(36, False), fill=INK, anchor='mm')
        dr.text((X(120), 1088), 'LOCK', font=font(36, False), fill=INK, anchor='mm')
        dr.rectangle([X(at) - 9, 420, X(at) + 9, 560], fill=(200, 30, 30))
        dr.line([(X(at), 575), (X(at), 745)], fill=(200, 30, 30), width=5)
        if k:
            dr.line([(X(at + 52), 655), (X(at + 14), 655)], fill=(200, 30, 30), width=8)
            dr.polygon([(X(at + 6), 655), (X(at + 16), 632), (X(at + 16), 678)], fill=(200, 30, 30))
    im.resize((W, 620), Image.LANCZOS).save(path, quality=88, optimize=True)


def _plug(dr, x, y, n, name):
    """board plug with its pin numbers"""
    dr.rounded_rectangle([x, y, x + 200, y + n * 110], 18, fill=(255, 255, 255), outline=INK, width=5)
    for i in range(n):
        dr.text((x + 100, y + 55 + i * 110), str(i + 1), font=font(48), fill=INK, anchor='mm')
    dr.text((x + 100, y - 40), name, font=font(40), fill=INK, anchor='mm')


def _wire(dr, pts, col, width=13):
    dr.line(pts, fill=INK, width=width + 7, joint='curve')
    dr.line(pts, fill=col, width=width, joint='curve')


RED, BLACK, WHITE, BLUE, GRAY, BROWN, YELLOW_, GREEN = (196, 40, 40), (40, 40, 44), (255, 255, 255), (38, 96, 200), (140, 146, 156), (134, 84, 44), (226, 176, 30), (40, 140, 80)
ALARM, BRASS, TAPE = (170, 24, 24), (236, 206, 120), (244, 184, 84)


def drawing_leads(path, hand):
    """the two leads with their lengths. Pins from electrical/olga_board/README.md, lengths from the step. Motor plug XT30(2+2): order of the contacts and the colors as on the power cable of the maker"""
    im, dr = sheet(910)
    from PIL import Image
    short = '50 mm from the motor plug to the board plug, 55 mm at most'
    long = {'link': '105 mm from the back of the motor plug to the top of the board plug', 'rail': short, 'iris': short}[hand]
    dr.text((60, 60), 'Motor lead', font=font(60), fill=INK, anchor='lm')
    dr.text((420, 64), long, font=font(42, False), fill=INK, anchor='lm')
    dr.text((470, 200), 'Motor plug, seen on its solder cups', font=font(40), fill=INK, anchor='mm')
    dr.rounded_rectangle([120, 245, 820, 535], 24, fill=(255, 255, 255), outline=INK, width=5)
    for x, y, d in ((240, 390, 170), (465, 390, 170), (740, 325, 66), (740, 455, 66)):
        dr.ellipse([x - d / 2, y - d / 2, x + d / 2, y + d / 2], fill=BRASS, outline=INK, width=4)
    for pts, col in (([(740, 325), (1000, 325), (1260, 235), (2298, 235)], WHITE), ([(740, 455), (1060, 455), (1380, 345), (2298, 345)], BLUE),
                     ([(497, 420), (497, 600), (1180, 600), (1480, 455), (2298, 455)], BLACK), ([(433, 420), (433, 660), (1290, 660), (1560, 565), (2298, 565)], BLACK),
                     ([(272, 420), (272, 720), (1400, 720), (1560, 675), (2298, 675)], RED), ([(208, 420), (208, 780), (1480, 780), (1560, 785), (2298, 785)], RED)):
        _wire(dr, pts, col)
    for x, t in ((240, '24 V'), (465, 'GND')):
        dr.text((x, 360), t, font=font(44), fill=INK, anchor='mm')
    for y, t in ((325, 'CAN H'), (455, 'CAN L')):
        dr.text((694, y), t, font=font(34), fill=INK, anchor='rm')
    for i, t in enumerate(('CAN H, white', 'CAN L, blue', 'GND, black', 'GND, black', '24 V, red', '24 V, red')):
        dr.text((2260, 235 + i * 110 - 32), t, font=font(34, False), fill=INK, anchor='rm')
    _plug(dr, 2300, 180, 6, 'Board plug, 6 pins')
    dr.text((60, 866), 'Order and colors as on the power cable from the box of the motor. Lay that cable beside your plug, the same side up. Your own wires may have other colors.', font=font(38, False), fill=INK, anchor='lm')
    dr.text((60, 922), 'Step ' + {'link': '3b', 'rail': '6c', 'iris': '4a'}[hand] + ' checks plus with a meter, before this lead goes onto the motor.', font=font(40), fill=ALARM, anchor='lm')

    y0 = 1080
    dr.text((60, y0 - 50), 'Robot lead', font=font(60), fill=INK, anchor='lm')
    _plug(dr, 2300, y0 + 100, 4, 'Board plug, 4 pins')
    rows = (('Gray, +24 V, round plug pin 5', GRAY), ('RED, GND, round plug pin 8', RED), ('White, RS485 A, pin 1', WHITE), ('Brown, RS485 B, pin 2', BROWN))
    joint = lambda x, y: dr.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(190, 196, 206), outline=INK, width=4)
    for i, (name, col) in enumerate(rows):
        y = y0 + 155 + i * 110
        dr.text((60, y), name, font=font(40), fill=INK, anchor='lm')
        _wire(dr, [(760, y), (2298, y)], col)
        joint(1890, y)
        dr.text((2100, y - 34), '40 mm', font=font(36), fill=INK, anchor='mm')
    y = y0 + 155
    dr.rounded_rectangle([1420, y - 46, 1760, y + 46], 22, fill=(250, 226, 150), outline=INK, width=5)
    dr.text((1590, y), 'Thermal fuse', font=font(40), fill=INK, anchor='mm')
    joint(1190, y)
    joint(850, y)
    dr.text((1030, y - 44), '80 mm', font=font(40), fill=INK, anchor='mm')
    dr.text((1590, y - 80), 'folded and taped, see its page', font=font(36, False), fill=INK, anchor='mm')
    dr.text((60, y0 + 640), 'Gray dots are solder joints, each under a shrink sleeve. Insulate the other four robot wires one by one.', font=font(40, False), fill=INK, anchor='lm')
    im.resize((W, 910), Image.LANCZOS).save(path, quality=88, optimize=True)


def drawing_setup(path, hand=''):
    """what is connected to what while the motor gets its settings. From the manual of the maker and software/firmware_ak/README.md, part A"""
    im, dr = sheet(690)
    from PIL import Image

    def box(x0, y0, x1, y1, lines, fill=(255, 255, 255)):
        dr.rounded_rectangle([x0, y0, x1, y1], 26, fill=fill, outline=INK, width=5)
        for i, (t, size, bold) in enumerate(lines):
            dr.text(((x0 + x1) / 2, (y0 + y1) / 2 + (i - (len(lines) - 1) / 2) * 58), t, font=font(size, bold), fill=INK, anchor='mm')

    note = lambda x, y, t, size=38, col=INK, bold=False, anchor='mm': dr.text((x, y), t, font=font(size, bold), fill=col, anchor=anchor)
    dr.text((60, 64), 'Motor settings: only these four things are connected', font=font(56), fill=INK, anchor='lm')
    dr.ellipse([1110, 260, 1690, 840], fill=(222, 226, 232), outline=INK, width=6)
    dr.ellipse([1270, 420, 1530, 680], fill=(246, 247, 249), outline=INK, width=4)
    note(1400, 530, 'Motor', 48, bold=True)
    note(1400, 584, 'AK45-10', 38)
    for pts, col in (([(1100, 480), (900, 480), (800, 400), (545, 400)], RED), ([(1100, 520), (880, 520), (545, 520)], BLACK), ([(1100, 575), (900, 575), (820, 690), (700, 690)], WHITE), ([(1100, 615), (920, 615), (840, 780), (700, 780)], BLUE)):
        _wire(dr, pts, col, 15)
    dr.rounded_rectangle([1070, 450, 1170, 645], 12, fill=(250, 226, 150), outline=INK, width=5)
    for y in (690, 780):
        dr.rounded_rectangle([620, y - 26, 730, y + 26], 10, fill=TAPE, outline=INK, width=4)
    box(80, 300, 540, 620, [('Bench supply', 48, True), ('24 V, limit 1 A', 40, False)])
    for y, t, col in ((400, '+', RED), (520, '\u2212', BLACK)):
        dr.ellipse([505, y - 36, 577, y + 36], fill=col, outline=INK, width=4)
        dr.text((541, y - 3), t, font=font(56), fill=(255, 255, 255), anchor='mm')
    note(590, 735, 'white and blue: tape', anchor='rm')
    note(590, 781, 'round each bare end', anchor='rm')
    note(840, 340, 'power cable from', anchor='lm')
    note(840, 384, 'the motor box', anchor='lm')
    for k, col in enumerate((BLACK, YELLOW_, GREEN)):
        _wire(dr, [(1640, 522 + k * 24), (2000, 522 + k * 24)], col, 9)
    dr.rounded_rectangle([1620, 495, 1700, 597], 10, fill=(255, 255, 255), outline=INK, width=5)
    note(1850, 440, 'serial cable', bold=True)
    note(1850, 660, 'into the white')
    note(1850, 706, '3 pin socket')
    box(2000, 400, 2380, 700, [('RUBIK LINK', 48, True), ('switch stays', 38, False), ('at 3.3 V', 38, False)])
    _wire(dr, [(2382, 550), (2580, 550)], GRAY, 17)
    note(2480, 500, 'USB', bold=True)
    dr.rounded_rectangle([2580, 360, 2930, 640], 20, fill=(255, 255, 255), outline=INK, width=5)
    dr.polygon([(2540, 740), (2970, 740), (2930, 645), (2580, 645)], fill=(222, 226, 232), outline=INK)
    note(2755, 470, 'Windows PC', 46, bold=True)
    note(2755, 530, 'CubeMarsTool', 38)
    note(60, 960, 'The red wire should sit on the contact that was plus when you turned the bare motor by hand. If not, stop and ask the maker.', 40, ALARM, True, 'lm')
    note(60, 1040, '1. Supply off. Clip red to plus and black to minus.', 40, anchor='lm')
    note(60, 1100, '2. Plug in the serial cable, then USB.', 40, anchor='lm')
    note(60, 1160, '3. Switch the 24 V on. Read the values, change them, write them.', 40, anchor='lm')
    note(60, 1220, '4. Switch off and on, connect again and read once more: your values must be there.', 40, anchor='lm')
    note(60, 1300, 'The control board and the robot stay unplugged.', 40, bold=True, anchor='lm')
    im.resize((W, 690), Image.LANCZOS).save(path, quality=88, optimize=True)


def draw(png, marks, path):
    """numbers in circles left and right of the gripper, a thin line to a dot on the part"""
    from PIL import Image, ImageDraw
    S = 2
    im = Image.open(png).convert('RGBA')
    back = Image.new('RGBA', im.size, (246, 247, 249, 255))
    im = Image.alpha_composite(back, im).convert('RGB').resize((W * S, H * S), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    big = font(30 * S)
    r = 27 * S
    mid = sorted(m['x'] for m in marks.values())[len(marks) // 2] if marks else 0
    sides = {0: [], 1: []}
    for k, m in sorted(marks.items(), key=lambda q: q[1]['x']):
        sides[0 if len(sides[0]) < (len(marks) + 1) // 2 and m['x'] <= max(mid, .5) else 1].append((k, m))
    for side, L in sides.items():
        L.sort(key=lambda q: q[1]['y'])
        gap = max(2.35 * r, 0)
        y = [m['y'] * H * S for _, m in L]
        for _ in range(200):                                            # push the circles apart until they no longer touch
            for i in range(len(y) - 1):
                d = gap - (y[i + 1] - y[i])
                if d > 0:
                    y[i] -= d / 2
                    y[i + 1] += d / 2
            y = [min(max(q, r * 1.3), H * S - r * 1.3) for q in y]
        for (k, m), v in zip(L, y):
            px, py = m['x'] * W * S, m['y'] * H * S
            wide = dr.textlength(str(k), font=big) / 2 + .45 * r if len(str(k)) > 2 else 0      # a word instead of a number: a box as wide as the word
            x = max(1.5 * r, wide + .5 * r) if side == 0 else W * S - max(1.5 * r, wide + .5 * r)
            for wd, col in ((5 * S, (255, 255, 255)), (2 * S, (38, 48, 66))):
                dr.line([(x, v), (px, py)], fill=col, width=wd)
            q = 5 * S
            dr.ellipse([px - q, py - q, px + q, py + q], fill=(38, 48, 66), outline=(255, 255, 255), width=S)
            if wide:
                dr.rounded_rectangle([x - wide, v - .8 * r, x + wide, v + .8 * r], .4 * r, fill=(255, 255, 255), outline=(26, 92, 219), width=3 * S)
            else:
                dr.ellipse([x - r, v - r, x + r, v + r], fill=(255, 255, 255), outline=(26, 92, 219), width=3 * S)
            dr.text((x, v), str(k), font=big, fill=INK, anchor='mm')
    im.resize((W, H), Image.LANCZOS).save(path, quality=86, optimize=True)


def main(a):
    if not a:
        print(__doc__)
        return 2
    if a[0] == 'drawing':
        globals()['drawing_' + a[1]](a[3], a[2])
        return 0
    if 'tables' in a[1:]:
        pages(asm.Asm(a[0]))
        return 0
    g = Guide(a[0])
    if 'text' not in a[1:]:
        g.pictures(a[1:])
    g.text()
    pages(g.A)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
