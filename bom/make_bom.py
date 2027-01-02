"""Makes the parts lists of OLGA Link, OLGA Rail and OLGA Iris.

    python bom/make_bom.py            write everything
    python bom/make_bom.py --check    write nothing, say what is out of date (exit code 1)

It writes   OLGA_LINK.md, OLGA_RAIL.md, OLGA_IRIS.md, BOARD.md, TOOLS.md     the lists, complete pages
            README.md, details.md                              only the parts between <!-- name --> and <!-- /name -->
            olga.json                                          everything, for scripts. "lists" holds the lists as they stand on the pages, and "three": one of each hand in one order
            olga_link.csv, olga_rail.csv, olga_iris.csv        every line with order numbers and both shops
How many    from the CAD tables, mechanical/<gripper>/table.py, and from the board, electrical/olga_board*/design/board.py (the newest revision)
What to buy from catalogue/*.json: links, prices and stock, keyed by the CAD part name
Filament    from first_design/bom.json, grams from mechanical/<gripper>/print/parts.csv or from the CAD
It stops when a bought or milled CAD part or a board part has no catalogue line, when a line has no link or no price, and when a list does not add up to its total.
Run it with the Python that has build123d (the one for mechanical/cadkit). Then run make_sheet.py for the Excel file.
"""
import csv
import glob
import importlib
import io
import itertools
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRIPS = ('link', 'rail', 'iris')
TWO = ('link', 'rail')                              # the two-finger hands. Only these take the wrist camera
SETS = {'link': ('link',), 'rail': ('rail',), 'iris': ('iris',), 'both': TWO, 'three': GRIPS}
NAME = {'link': 'OLGA Link', 'rail': 'OLGA Rail', 'iris': 'OLGA Iris', 'both': 'Link + Rail', 'three': 'All three'}
DATE = '2026-12-25'
USD = 1.4339                                       # C$ for US$1, Bank of Canada, 24 December 2026
RATE_LINK = 'https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/'

# ---------------------------------------------------------------- rules a table can not know
BOARD = dict(xiao_socket='E05', can='E06', buck='E07', rs485='E08', xh4='E09', xh6='E10', ptc='E16', schottky2='E17', tvs='E18', schottky1='E19', bulk='E20', cer='E21',
             r4k7='E25', r470='E26', r1k='E27', r10k='E28', r120='E29', button='E30', led='E31', pfet='E32', r1w='E33', zener15='E34')                 # kind in board.py: line
BOARD_EXTRA = {'113991114': 'E01', '1-2199298-2': 'E22', 'PREC040SAAN-RC': 'E23', 'QPC02SXGN-RC': 'E24', 'XHP-4': 'E12', 'XHP-6': 'E13', 'SXH-001T-P0.6': 'E15'}
PIECES = {'SP14': 914 // 64, 'SP15': 914 // 83, 'SP16': 100}      # CAD pieces out of one length or strip: 64 and 83 mm of spring, 4.4 x 7 mm of rubber
SPARE = {'CU10': 1, 'SP01': 1, 'SP03': 1, 'E38': 4}        # pieces more of a line for every hand that needs it. The first three are used up in the test coupon, cable ties: two for a repair, two for a slip
ONCE_MORE = {'E33': 1}                              # pieces more in every order, however many hands: a second R11 is used up when you open a thermal fuse on purpose
ONE_FOR_ALL = ('MO02', 'E40', 'E41', 'SP17', 'SP19', 'SP20', 'SP21', 'SP22')      # one spool, tube or bottle does all three hands. All tools too
DRAWN_TWICE = ('spring_up',)                        # the CAD draws each spring of OLGA Iris in two halves, because its legs turn against each other. Only the lower half counts
OWNED = {'MO01': 1, 'MO02': 1, 'E01': 99, 'MO03': 99, 'K01': 1e6, 'K04': 1e6}          # what one kind of builder has at home: one motor that is set up, some XIAO boards, filament
IN_THE_BOX = {}                                    # {'E39': 'MO01'} would mean: comes with the motor, so it is never bought
KEEP_FIRST = {                                     # the cheapest way does not use the second choice of these lines
    'SP04': 'the AliExpress pin is soft and has no stated tolerance', 'SP10': 'the hex width of the AliExpress sleeve is not stated', 'SP13': 'the AliExpress spring has no stated rate',
    'SP14': 'the AliExpress spring has no stated preload', 'SP15': 'the AliExpress spring has no stated preload', 'SP19': 'this glue carries the grip force, so no copy', 'SP22': 'the AliExpress bottle is a copy brand',
    'SP23': 'the AliExpress bottle is a copy brand', 'E10': 'wire gauge of the AliExpress set not stated, this plug carries the motor current', 'E13': 'see E10', 'E15': 'the AliExpress set covers only one of the two plugs',
    'MO06': 'the AliExpress rack has no holes and is hardened',
    'SP35': 'the McMaster washer is only 1.70 mm high when it is free, in 16 of 100 pivots it would lie loose (calculated). Use it only where it is tight'}
PARCEL = {'RobotShop': 15, 'Bolt Depot': 20, 'Bearings Canada': 15, 'Newark': 15, 'Prusa': 25}      # C$ for a parcel of a shop that shows it only at checkout, our guess. Only to find the cheapest way, in no total
WASTE = 1.10                                       # filament for brims, supports and purge, assumed
AS_NEEDED = {'E02': 1, 'E37': 1, 'E49': 1, 'E50': 1, 'E51': 1, 'E63': 1, 'MO03': 1, 'SP18': 1, 'MO05': 2,
             'SP26': 1, 'E86': 1, 'E87': 1, 'E88': 1, 'E90': 1, 'E96': 1, 'S39': 3, 'SP31': 2, 'E100': 1, 'E101': 1, 'E102': 1, 'E103': 1}          # pieces of an option or tool, if you want it
BENCH_CABLE = 'E37'                                  # an option of the hand, and for the bench everybody needs one. An arm with holes in its plug has it on the hand, then E36 is the bench cable
MAY_HAVE = ('E102', 'E103')                          # dear tools that many builders have already. Also in AS_NEEDED, their price is told apart
CAMERA = {'E42': 1, 'S13': 4, 'S18': 1, 'S19': 1, 'S22': 4, 'S24': 2, 'S25': 2, 'E38': 2}
ADAPTER = {'CU09': 1, 'S21': 6, 'SP09': 1}         # UR20 and UR30
# ---------------------------------------------------------------- the lists
READ_ON, READ_LAST = '25 December 2026', '2 January 2027'          # day of DATE in words, and the day when the last parts of OLGA Iris were read
IRIS_READ = '2027-01-01'                             # an offer with this date or a later one belongs to OLGA Iris
METAL, WAIT = 'Metal parts', 'order these last, when the [printed trial](../mechanical/ORDER_METAL.md) fits'
PLACE = [('Motor', ('MO01', 'MO02')), (METAL, ('CU',)), ({'link': 'Bearings and springs', 'rail': 'Rails, gears and springs', 'iris': 'Gear, bearings and springs', 'three': 'Rails, gears, bearings and springs'},
          ('SP01', 'SP25', 'SP02', 'MO04', 'MO06', 'MO07', 'MO08', 'SP33', 'SP34', 'SP35', 'SP13', 'SP14', 'SP15', 'SP32')),
         ('Screws and pins', ('S', 'SP03', 'SP04', 'SP05', 'SP06', 'SP07', 'SP08', 'SP10', 'SP11', 'SP12')), ('Glue and small stuff', ('SP17', 'SP19', 'SP20', 'SP21', 'SP22', 'SP23', 'SP16', 'E38')),
         ('Board and cables', ('E36', 'E39')), ('Filament for the [printed parts](../mechanical/PRINT.md)', ('K01', 'K04'))]              # the longest matching start of the number counts
ON_BOARD = [('Board and modules', ('E03', 'E01', 'E07', 'E06', 'E08')), ('Brake, fuses and protection', ('E32', 'E33', 'E34', 'E16', 'E105', 'E17', 'E18', 'E19', 'E20')),
            ('Resistors, capacitors, button and light', ('E25', 'E26', 'E27', 'E28', 'E29', 'E21', 'E30', 'E31')), ('Sockets, plugs and wire', ('E05', 'E22', 'E23', 'E24', 'E09', 'E10', 'E12', 'E13', 'E15', 'E40', 'E41'))]
AT_THE_BOARD = ('E52', 'E53', 'E54', 'E55', 'E56', 'E57', 'E58', 'E59', 'E60', 'E78', 'SP27', 'E89')                             # tools to solder and test the board
PART = {'MO01': 'Motor CubeMars AK45-10, with driver', 'MO02': 'Setup adapter RUBIK LINK V3.0 for the motor', 'MO04': 'Linear rail MGN9, 150 mm, with one MGN9C block', 'MO06': 'Rack, module 1, 78 mm long, three side holes',
        'MO07': 'Pinion, module 1, 24 teeth, bore 12 mm', 'MO08': 'Gear, module 1.5, 18 teeth, 15 mm wide, bore 12 mm', 'CU05': 'Lever Plates, one right and one left', 'CU06': 'Motor Plate', 'CU07': 'Motor Plate', 'CU11': 'Hub', 'CU12': 'Motor Plate', 'CU10': 'Foot Strip, one is for the print test',
        'SP01': 'Ball bearing 688-2RS, 8 x 16 x 5 mm', 'SP25': 'Ball bearing 695-2RS, 5 x 13 x 4 mm, rubber seals, for the arms', 'SP02': 'Ball bearing 695-2Z, 5 x 13 x 4 mm, metal shields, for the cam',
        'SP03': 'Axle pin 8 x 24 mm, hardened, g6 (not m6)', 'SP04': 'Axle pin 8 x 12 mm, hardened, g6 (not m6)', 'SP05': 'Axle pin 5 x 36 mm, hardened, g6 (not m6)', 'SP06': 'Axle pin 5 x 10 mm, hardened, g6 (not m6)',
        'SP07': 'Dowel pin 6 x 12 mm, m6', 'SP08': 'Dowel pin 3 x 12 mm, m6', 'SP10': 'Threaded sleeve M4 x 8 mm, 7 mm hex', 'SP11': 'Shim ring 5 x 7 x 0.5 mm', 'SP12': 'Shim ring 3 x 6 x 0.1 mm',
        'SP13': 'Compression spring, 24.8 mm wide, 101.6 mm long', 'SP14': 'Extension spring 12.7 x 1.19 mm, 914 mm long, cut two of 64 mm', 'SP15': 'Extension spring 7.95 x 0.89 mm, 914 mm long, cut two of 83 mm',
        'SP16': 'Rubber strip, 1.6 mm thick, self adhesive', 'SP32': 'Torsion spring, 24.6 mm wide, wire 1.93 mm, 8.2 coils', 'SP33': 'Ball bearing 6805-2RS, 25 x 37 x 7 mm', 'SP34': 'Ball bearing 6802-2RS, 15 x 24 x 5 mm',
        'SP35': 'Wave washer for a 24 mm bearing, 3.56 mm high', 'S44': 'M4 heat-set insert, brass, 8.2 mm long', 'S45': 'Hexagon standoff M6 x 60 mm, steel, 10 mm across flats', 'SP17': 'Lithium grease, small tube', 'SP19': 'Loctite 638, strong glue for metal in metal', 'SP20': 'Epoxy glue, two parts', 'SP21': 'Super glue, small tube',
        'SP22': 'Loctite 243, blue, holds screws', 'SP23': 'Loctite 222MS, purple, holds small screws', 'E38': 'Cable tie 2.5 x 99 mm, some are spares', 'E39': 'Motor plug XT30(2+2), female, bare', 'E40': 'Hook-up wire, solid, 22 AWG, 7.6 m',
        'E41': 'Heat shrink tube, small sizes', 'S22': 'M2 x 6 screw for plastic, thread forming', 'S26': 'M3 heat-set insert, brass, 4.3 mm long', 'S27': 'M5 flange nut, steel', 'S29': 'M3 hex nut', 'K01': 'PET-CF, 1.75 mm', 'K04': 'TPU, 1.75 mm, black',
        'E03': 'Bare board, made from our files', 'E105': 'Thermal fuse 115 °C, one-time, for the robot lead', 'E15': 'JST XH lead, contact on both ends, 22 AWG, 305 mm', 'SP27': 'Clear varnish for circuit boards',
        'E05': 'U1: low socket strip 1 x 7', 'E07': 'U3: 24 V to 5 V converter TSR 1-2450, 1 A', 'E16': 'F1: resettable fuse, 30 V, 1.35 A', 'E22': 'Socket for U2 and U4, DIP-8', 'E23': 'Pin strip 1 x 40, 2.54 mm', 'E24': 'Jumper, 2.54 mm',
        'E25': 'R1, R4, R5: resistor 4.7 k, 1/4 W', 'E26': 'R2: resistor 470 ohm, 1/4 W', 'E27': 'R6: resistor 1 k, 1/4 W', 'E28': 'R3, R9, R10: resistor 10 k, 1/8 W, small', 'E29': 'R7, R8: resistor 120 ohm, 1/8 W, small',
        'E30': 'SW1: push button, 6 x 6 mm', 'E32': 'Q1: MOSFET FQP27P06, the brake', 'E106': 'Nitrile gloves', 'E72': 'Drill, 8 mm', 'E97': 'Drill, 5 mm', 'E98': 'Drill, 3 mm', 'E107': 'Drill, 3.2 mm', 'E99': 'Long cable tie, 292 x 4.8 mm, for the springs'}
SECOND = {'E32': 'IRF9Z34NPBF-ND'}                    # a second choice that stands under "other" in the catalogue
NOTE = {'MO01': 'V3.0 KV75, not the older one', 'CU04': 'The very last one, after the printed cam runs freely', 'MO04': 'Rail and block must come from one maker', 'E59': 'Cut the 5 V wire (red) in one, mark it', 'E108': 'Any 10 mm open-end wrench does it',
        'SP19': 'Original Loctite only, not a copy', 'E36': 'Robot plug with holes (newer UR arms): the [male cable](%E37%)', 'E03': '[How to order it](../electrical/olga_board/jlcpcb/ORDER.md)', 'S44': 'The short one fits the same hole, but holds less', 'S45': 'The steel cores of pivots and fingers',
        'SP32': 'Wound to the right, free angle 72 degrees', 'SP35': 'Price shown only in the cart, this is our guess', 'CU02': '14.1 mm long, the one of OLGA Iris is longer', 'CU11': '18.1 mm long, the one of OLGA Rail is shorter', 'CU12': 'Not the one of OLGA Link or OLGA Rail', 'E05': 'Low type only, 8.5 mm sockets do not fit'}
SETTINGS = ('JLCMC',)                                 # shops where a part is put together from settings
OPTIONS = [('Wrist camera', ('E42', 'E43', 'S13', 'S19', 'S25', 'S28', 'SP31')), ('Adapter for UR20 and UR30', ('CU09', 'S21', 'SP09')), ('In place of a part on the list', ('E37', 'E04', 'E02', 'MO05', 'SP18')),
           ('Extras', ('MO03', 'E49', 'E50', 'E51', 'K05'))]


class Stop(Exception):
    pass


# ---------------------------------------------------------------- read
def worker(what):
    """own process: the two tables use the same module names"""
    if what == 'board':
        best = None
        for f in sorted(glob.glob(os.path.join(ROOT, 'electrical', 'olga_board*', 'design', 'board.py'))):
            rev = re.search(r'^REV = "(\w+)"', open(f, encoding='utf8').read(), re.M).group(1)
            if best is None or rev > best[0]:
                best = (rev, f)
        sys.path.insert(0, os.path.dirname(best[1]))
        B = importlib.import_module('board')
        n, refs, mpn = Counter(), {}, {}
        for ref, d in B.PARTS.items():
            if d.get('bom', True) and d.get('mpn') and d.get('qty', 1):
                n[d['kind']] += d.get('qty', 1)
                refs.setdefault(d['kind'], []).append(ref)
                mpn[d['kind']] = d['mpn']
        pins = sum(len(d['nets']) for d in B.PARTS.values() if d['kind'] in ('xh4', 'xh5', 'xh6'))
        return dict(rev=best[0], file=os.path.relpath(best[1], ROOT).replace('\\', '/'), kinds=n, refs=refs, mpn=mpn, contacts=pins, extra=[[e[2], e[1]] for e in B.EXTRA])
    sys.path.insert(0, os.path.join(ROOT, 'mechanical', 'cadkit'))
    from asm import Asm
    A = Asm(what)
    n = Counter(c[1] for c in A.T.CH)
    return {p: dict(n=k, kind=A.T.PARTS[p]['kind'], mat=A.T.PARTS[p]['mat'], bom=A.T.PARTS[p].get('bom', ''), g=round(A.grams(p), 2) if A.T.PARTS[p]['kind'] != 'bought' else None) for p, k in sorted(n.items())}


def ask(what):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), '--worker', what], capture_output=True, text=True, encoding='utf8', stdin=subprocess.DEVNULL,
                       env=dict(os.environ, PYTHONIOENCODING='utf8', PYTHONDONTWRITEBYTECODE='1'))
    if r.returncode or '@@' not in r.stdout:
        raise Stop(f'{what}: the table could not be read\n' + r.stderr[-1500:])
    return json.loads(r.stdout.split('@@', 1)[1])


def catalogue():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'catalogue', '*.json'))):
        for d in json.load(open(f, encoding='utf8')):
            if d.get('same_as'):
                continue
            if d['id'] in out:
                raise Stop(f"{d['id']} is there twice, second time in {os.path.basename(f)}")
            for k in ('first', 'second'):
                o = d.get(k)
                if o is None and k == 'second':
                    continue
                if not o or not str(o.get('link') or '').startswith('http'):
                    raise Stop(f"{d['id']} {d['name']}: the {k} choice has no link ({os.path.basename(f)})")
                if not isinstance(o.get('price'), (int, float)) or o.get('currency') not in ('CAD', 'USD') or not o.get('pack'):
                    raise Stop(f"{d['id']} {d['name']}: the {k} choice has no price, currency or pack ({os.path.basename(f)})")
            out[d['id']] = d
    return out


def group_of(d):
    i, s = d['id'], d['status']
    if s == 'tool':
        return 'tests' if d['group'] == 'tests' else 'tools'
    if s != 'required':
        return 'options'
    if i.startswith('MO'):
        return 'drive'
    if i.startswith('CU'):
        return 'custom'
    if i.startswith('SP'):
        return 'glue' if not d['cad'] else 'bearings'
    if i.startswith('S'):
        return 'screws'
    return 'cables' if i in ('E36', 'E38', 'E39') else 'board'


def made(d, cad, say):
    """size, weight and drawing of a part made to order, from the drawing tool and the CAD"""
    files = []
    for c in d['cad'].split(', '):
        m = re.match(r'(.+?)(?: \((Link|Rail|Iris)\))?$', c)
        for g in ([m.group(2).lower()] if m.group(2) else [*GRIPS, 'options']):
            p = os.path.join(ROOT, 'mechanical', g, 'drawings', 'machining.csv')
            for r in csv.DictReader(open(p, encoding='utf-8-sig')) if os.path.exists(p) else ():
                if r['part'] not in (m.group(1), re.sub(' (Left|Right)$', '', m.group(1)), f"{m.group(1)} {g.capitalize()}") or (files and m.group(1) == d['cad']):
                    continue                                          # one drawing is enough for a part that the hands share
                f = f"mechanical/{g}/drawings/{r['drawing']}"
                if f in files:
                    continue
                files.append(f)
                al = ' or '.join(dict.fromkeys(re.findall(r'\b(?:6061|7075|5052)\b', r['material']))) or r['material']
                size = ' x '.join(f'{float(v):g}' for v in r['size mm'].split(' x '))
                gr = [cad[k][q]['g'] for k in ((g,) if m.group(2) else GRIPS) for q in (m.group(1), r['part']) if q in cad[k]] if g != 'options' else []
                w = f'{gr[0]:.1f} g' if gr else re.search(r'[\d.]+ g', d['spec']).group(0)
                d['spec'] = f"{al}, {size} mm, {w}" + (' each' if ',' in d['cad'] else '')
                black = 'anodi' in r['finish'].lower()
                if black != ('anodi' in (d['first'].get('option') or '').lower()):
                    say.append(f"{d['id']} {d['name']}: the drawing says \"{r['finish']}\", the catalogue orders \"{d['first'].get('option')}\"")
    if files:
        d['drawing'] = ', '.join(files)
    else:
        say.append(f"{d['id']} {d['name']}: no drawing found")


def fixed(d, g):
    """pieces of a line that is not in the CAD, as the catalogue says. A line without a number for OLGA Iris takes the smaller one of the two others"""
    return (d[f'qty_{g}'] if f'qty_{g}' in d else min(d.get('qty_link') or 0, d.get('qty_rail') or 0) if g == 'iris' else 0) or 0


def load():
    cad = {g: ask(g) for g in GRIPS}
    board, cat = ask('board'), catalogue()
    say = []
    by = {}
    for i, d in cat.items():
        for c in (d['cad'] or '').split(','):
            if c.strip():
                by.setdefault(c.strip(), []).append(i)
    qty, seen, miss = {i: {g: 0 for g in GRIPS} for i in cat}, {i: False for i in cat}, []
    for g in GRIPS:
        for part, p in cad[g].items():
            if p['kind'] == 'printed' or part in DRAWN_TWICE:
                continue
            ids = by.get(part) or by.get(f'{part} ({g.capitalize()})')
            if not ids:
                miss.append(f"{part} ({p['n']} in {NAME[g]}, CAD text: {p['bom']})")
                continue
            for i in ids:
                seen[i] = True
                qty[i][g] += p['n']
    if miss:
        raise Stop('these CAD parts have no line in bom/catalogue:\n  ' + '\n  '.join(miss))
    # rails and blocks are one line: sets of one rail and one block
    rail, block = cad['rail'].get('mgn9_rail_150', {}).get('n', 0), cad['rail'].get('mgn9c', {}).get('n', 0)
    qty['MO04']['rail'], qty['MO05']['rail'] = max(rail, block), 0
    on_board = Counter()
    for k, n in board['kinds'].items():
        if k not in BOARD:
            raise Stop(f'board part {k} ({", ".join(board["refs"][k])}) has no line, add it to BOARD in make_bom.py and to the catalogue')
        if BOARD[k] not in cat:
            raise Stop(f'board part {k} ({", ".join(board["refs"][k])}) should be line {BOARD[k]}, bom/catalogue has no such line')
        on_board[BOARD[k]] += n
        o = cat[BOARD[k]]['first']
        t = re.sub(r'\W', '', f"{o['part_number']} {o['description']}").upper()
        if re.sub(r'\W', '', board['mpn'][k]).upper() not in t:
            say.append(f"{'/'.join(board['refs'][k])}: the board list says {board['mpn'][k]}, the catalogue buys {o['description']}")
    for mpn, n in board['extra']:
        if mpn not in BOARD_EXTRA:
            raise Stop(f'board item {mpn} has no line, add it to BOARD_EXTRA in make_bom.py and to the catalogue')
        i = BOARD_EXTRA[mpn]
        if i not in cat:
            raise Stop(f'board item {mpn} should be line {i}, bom/catalogue has no such line')
        on_board[i] += math.ceil(board['contacts'] / 2) + 1 if i == 'E15' else n             # one lead has two contacts, one lead is spare
    for i, d in cat.items():
        if i in on_board:
            for g in GRIPS:
                if d.get(f'qty_{g}') not in (None, on_board[i]):
                    say.append(f"{i} {d['name']}: {on_board[i]} on the board, the catalogue says {d[f'qty_{g}']} for {NAME[g]}")
                qty[i][g] = on_board[i]
            seen[i] = True
        elif i in set(BOARD.values()) | set(BOARD_EXTRA.values()):
            qty[i] = {g: 0 for g in GRIPS}
        elif not seen[i]:
            qty[i] = {g: fixed(d, g) for g in GRIPS}
    # filament and printed parts
    first = {d['id']: d for d in json.load(open(os.path.join(HERE, 'first_design', 'bom.json'), encoding='utf8'))['items']}
    printed = {}
    for g in GRIPS:
        f, rows = os.path.join(ROOT, 'mechanical', g, 'print', 'parts.csv'), {}
        if os.path.exists(f):
            rows = {r['part']: r for r in csv.DictReader(open(f, encoding='utf8'))}
        printed[g] = []
        for part, p in cad[g].items():
            if p['kind'] != 'printed':
                continue
            r, gr, src = rows.get(part), p['g'], 'CAD, solid'
            if r and r['grams_each'] and r['grams_solid_cad'] and abs(float(r['grams_solid_cad']) - p['g']) <= max(0.1, 0.02 * p['g']):
                gr, src = float(r['grams_each']), 'slicer'
            mat = {'petcf': 'PET-CF', 'tpu': 'TPU 95A'}.get(p['mat'])
            if mat is None:
                raise Stop(f"{part}: no filament line for the material {p['mat']}")
            printed[g].append(dict(part=part, material=mat, pieces=p['n'], grams_each=round(gr, 1), grams=round(gr * p['n'], 1), grams_from=src))
    for i, mat in (('K01', 'PET-CF'), ('K04', 'TPU 95A')):
        d = first[i]
        cat[i] = dict(id=i, cad='', group='filament', name=d['name'], spec='structural parts' if i == 'K01' else 'soft parts and covers', unit='g', status='filament', owner_has=True, use='printed parts',
                      first=dict(d['primary'], seen=True), second=dict(d['alternative'], seen=True) if d['alternative'] else None, other=[], drawing=None, notes='Price of the first list, grams with 10 % for brims and supports.')
        qty[i] = {g: math.ceil(WASTE * sum(p['grams'] for p in printed[g] if p['material'] == mat)) for g in GRIPS}
    for d in cat.values():
        if d['id'].startswith('CU'):
            made(d, cad, say)
        d['group2'] = 'filament' if d['status'] == 'filament' else group_of(d)
    say += [f"{i} {cat[i]['name']}: in the CAD of {NAME[g]}, but the catalogue says optional, so it is not in the totals" for i in cat for g in GRIPS if seen.get(i) and qty[i][g] and cat[i]['status'] == 'optional' and i != 'E04']
    say += [f"{i} {d['name']}: checked by nobody on a page, price is a guess" for i, d in cat.items() if not d['first'].get('seen') and not d['first'].get('price_low')]
    return cad, board, cat, qty, printed, say


# ---------------------------------------------------------------- money
def cad_of(price, cur):
    return price * (USD if cur == 'USD' else 1.0)


def units(i, which, qty, cat, extra=None):
    n = [qty[i][g] for g in SETS[which]]
    n = [v + SPARE.get(i, 0) if v else 0 for v in n]
    t = max(n) if i in ONE_FOR_ALL or cat[i]['status'] == 'tool' else sum(n)
    t += ONCE_MORE.get(i, 0) if t else 0
    m = (extra or {}).get(i, 0)
    return max(t, m) if cat[i]['status'] == 'optional' else t + m       # the catalogue already names the pieces of an option


def packs(i, offer, n):
    return math.ceil(n / (offer['pack'] * PIECES.get(i, 1)) - 1e-9)


class Shop:
    def __init__(self, cad, cat, qty):
        self.cad, self.cat, self.qty = cad, cat, qty

    def lines(self, which, owner=False, second=(), extra=None, status=('required', 'filament')):
        """what goes into the basket: [(id, offer, packs, pieces needed)]"""
        out = []
        for i, d in self.cat.items():
            n = units(i, which, self.qty, self.cat, extra)
            if (d['status'] not in status and i not in (extra or {})) or not n or i in IN_THE_BOX:
                continue
            if owner:
                n -= OWNED.get(i, 0)
                if n <= 0:
                    continue
            if i in second and d.get('second'):
                if i == 'MO04':                                       # two sets and two loose blocks of the same maker
                    r = self.cad['rail']['mgn9_rail_150']['n']
                    out += [('MO04', d['second'], r, r), ('MO05', self.cat['MO05']['first'], n - r, n - r)]
                    continue
                out.append((i, d['second'], packs(i, d['second'], n), n))
            else:
                out.append((i, d['first'], packs(i, d['first'], n), n))
        return out

    def cost(self, which, owner=False, second=(), extra=None, status=('required', 'filament'), price='price', cheap=None):
        """{supplier: dict(goods, delivery, own currency)}, total, all in C$"""
        L = self.lines(which, owner, second, extra, status)
        basket = {}
        for i, o, p, n in L:                                          # one kit bought for several lines is paid once
            k = (o['supplier'], o['part_number'], o.get('option')) if o['supplier'] != 'JLCCNC' else (o['supplier'], i, None)
            basket[k] = (max(p, basket.get(k, (0, o))[0]), o, i)
        sup = {}
        for (s, *_), (p, o, i) in basket.items():
            sup.setdefault(s, []).append((p * (o.get(price) if o.get(price) is not None else o['price']), o, p, i))
        out = {}
        for s, rows in sup.items():
            own = sum(r[0] for r in rows)
            goods = round(sum(round(cad_of(r[0], r[1]['currency']), 2) for r in rows), 2)      # to the cent for every line, so that the lists add up
            dl, text = self.delivery(s, rows, own, goods, which, bool(second) if cheap is None else cheap)
            out[s] = dict(goods=goods, delivery=None if dl is None else round(dl, 2), delivery_text=text)
        tot = round(sum(v['goods'] + (v['delivery'] or 0) for v in out.values()), 2)
        return out, tot

    def delivery(self, s, rows, own, goods, which, cheap):
        if s == 'DigiKey.ca':
            return (0.0, 'free from US$100') if goods >= 100 * USD else (15.0, 'C$15 below US$100')
        if s == 'CubeMars':
            v = 0 if own >= 200 else 20 if own >= 100 else 30
            return v * USD, f'US${v}'
        if s == 'JLCPCB':
            return 1.50 * USD, 'US$1.50'
        if s == 'LCSC':
            return None, 'shown only at checkout, can travel with the JLCPCB boards'
        if s == 'JLCMC':
            return 8.0 * USD, 'about US$8 for one parcel'
        if s == 'JLCCNC':
            g = sum(self.weight(r[3], which) for r in rows)
            ups = 25.68 if g <= 500 else 30.60
            line = [(100, 5.41), (300, 8.58), (500, 12.10), (1000, 20.16)]
            if own <= 99:
                return next(v for k, v in line if g <= k) * USD, 'Global Standard Direct Line'
            if not cheap:
                return ups * USD, f'UPS, US${ups:.2f}'
            piece = sorted(((r[0] / r[2], self.weight(r[3], which) / r[2]) for r in rows for _ in range(r[2])), reverse=True)      # parcels below US$99
            if piece[0][0] > 99:                                      # a piece that costs more can not travel in a small parcel
                return ups * USD, f'UPS, US${ups:.2f}'
            box = []
            for v, w in piece:
                b = next((b for b in box if b[0] + v <= 99), None)
                if b:
                    b[0] += v; b[1] += w
                else:
                    box.append([v, w])
            t = sum(next(v for k, v in line if b[1] <= k) for b in box)
            return (t * USD, f'{len(box)} parcels below US$99, US${t:.2f}') if t < ups else (ups * USD, f'UPS, US${ups:.2f}')
        if s == 'AliExpress':
            pool, fee = 0.0, {}
            for c, o, p, i in rows:
                t = o.get('shipping_text') or ''
                m = re.match(r'C\$(\d+\.\d\d)', t)
                if m:
                    fee[o['part_number']] = max(fee.get(o['part_number'], 0), float(m.group(1)))
                elif re.search(r'over C\$|from C\$|Choice', t):
                    pool += c
                elif not t.startswith('free'):
                    raise Stop(f"{i}: AliExpress delivery text not understood: {t}")
            top = max(0.0, 10.0 - pool) if pool else 0.0
            return sum(fee.values()) + top, ('includes C$%.2f of small extras to reach the C$10 for free delivery' % top if top else 'fees of the single sellers' if fee else 'free from C$10')
        return None, 'shown only at checkout'

    def weight(self, i, which):
        t = 0.0
        for g in SETS[which]:
            for c in self.cat[i]['cad'].split(','):
                m = re.match(r'(.+?)(?: \((Link|Rail|Iris)\))?$', c.strip())
                if m.group(2) in (None, g.capitalize()):
                    p = self.cad[g].get(m.group(1))
                    t += p['n'] * p['g'] if p else 0
        return t or 194.0 * (i == 'CU09')

    def cheapest(self, which, owner, extra=None):
        """swap lines to the second choice, one and two at a time, as long as the sum with delivery gets smaller"""
        free = [i for i, d in self.cat.items() if d.get('second') and i not in KEEP_FIRST and i not in IN_THE_BOX and units(i, which, self.qty, self.cat, extra)
                and (d['status'] in ('required', 'filament') or i in (extra or {}))]
        def value(use):
            sup, t = self.cost(which, owner, use, extra, cheap=True)
            return t + sum(PARCEL.get(s, 0) for s in sup)
        best = None
        for start in (set(), set(free)):
            use = set(start)
            cur = value(use)
            while True:
                for n in (1, 2):                                      # pairs only when no single swap helps
                    moves = [use ^ set(c) for c in itertools.combinations(free, n)]
                    t, k = min(((value(m), n) for n, m in enumerate(moves)), default=(cur, 0))
                    if t < cur - 0.005:
                        break
                else:
                    break
                cur, use = t, moves[k]
            if best is None or cur < best[0] - 0.005:
                best = (cur, use)
        return best[1]



# ---------------------------------------------------------------- write
CASES = [('all', 'Buy everything', False, False), ('owner', 'You have a motor, a XIAO and filament', True, False), ('cheap', 'Cheapest way, buy everything', False, True), ('cheap_owner', 'Cheapest way, you have motor, XIAO and filament', True, True)]
ORDER = ['DigiKey.ca', 'McMaster-Carr', 'AliExpress', 'JLCMC', 'JLCCNC', 'JLCPCB', 'LCSC', 'CubeMars', 'RobotShop', 'West3D', 'Acxess Spring', 'Smalley', 'Bolt Depot', 'Bearings Canada', 'Newark', 'Prusa', 'NorthPrint3D']
SIGN = {'CAD': 'C$', 'USD': 'US$'}
MAKER = {'JLCCNC', 'JLCPCB'}


def money(v, cur='CAD'):
    return f'{SIGN[cur]}{v:,.2f}' if round(v, 2) == round(v, 4) else f'{SIGN[cur]}{v:.4f}'


def solve(shop):
    out = {}
    for w in SETS:
        for key, name, owner, cheap in CASES:
            use = shop.cheapest(w, owner) if cheap else set()
            sup, tot = shop.cost(w, owner, use, cheap=cheap)
            low, high = (shop.cost(w, owner, use, price=k, cheap=cheap)[1] for k in ('price_low', 'price_high'))
            out[w, key] = dict(suppliers=sup, total=tot, low=low, high=high, second=sorted(use), lines=shop.lines(w, owner, use))
    return out


def add_on(shop, extra, cheap=True, hands=GRIPS):
    """what an option costs on top, everything bought new, cheapest way or with the first choices"""
    r = {}
    for w in hands:
        if not cheap:
            r[w] = shop.cost(w, False, extra=extra)[1] - shop.cost(w, False)[1]
            continue
        a, b = shop.cheapest(w, True), shop.cheapest(w, True, extra)
        r[w] = shop.cost(w, True, b, extra, cheap=True)[1] - shop.cost(w, True, a, cheap=True)[1]
    return max(r.values())


def pieces(shop, i, w):
    """what a hand or a set needs, without the spares"""
    u = [g for g in SETS[w] if shop.qty[i][g]]
    return units(i, w, shop.qty, shop.cat) - SPARE.get(i, 0) * len(u) - (ONCE_MORE.get(i, 0) if u else 0)


def leftovers(shop, res):
    rows = []
    for i, d in shop.cat.items():
        if d['status'] != 'required':
            continue
        row = dict(id=i, name=d['name'], unit=d['unit'])
        for w in SETS:
            L = [(o, p, n) for j, o, p, n in res[w, 'all']['lines'] if j == i]
            if L:
                o, p, _ = L[0]
                need = pieces(shop, i, w)
                row[w] = dict(needed=need, bought=p * o['pack'] * PIECES.get(i, 1), left=p * o['pack'] * PIECES.get(i, 1) - need)
        if any(row[w]['left'] > 0 for w in SETS if w in row):
            rows.append(row)
    return rows


def offer_json(i, o, shop):
    if not o:
        return None
    r = {k: o.get(k) for k in ('supplier', 'part_number', 'description', 'option', 'link', 'price', 'currency', 'pack')}
    r['packs_to_buy'], r['line_cost'] = {}, {}
    for w in SETS:
        n = units(i, w, shop.qty, shop.cat)
        p = packs(i, o, n) if n else 0
        r['packs_to_buy'][w], r['line_cost'][w] = p, round(p * o['price'], 2)
    return r | {k: o[k] for k in ('price_low', 'price_high', 'price_kind', 'warning') if o.get(k) is not None} | dict(shipping_text=o.get('shipping_text'), stock_text=o.get('stock_text'), date=o.get('date'), seen=o.get('seen'))


def text(v):
    return ' '.join(v) if isinstance(v, list) else v or ''


def make_json(cad, board, cat, qty, printed, shop, res, left, addon, lists):
    items = []
    for i, d in cat.items():
        if not any(qty[i].values()) and d['status'] == 'required':
            continue                                                  # a size the CAD does not use any more
        items.append(dict(id=i, cad=d['cad'], group=d['group2'], name=d['name'], spec=d['spec'], use=text(d.get('use')), **{f'qty_{w}': qty[i][w] if w in GRIPS else pieces(shop, i, w) for w in SETS},
                          unit=d['unit'], status=d['status'], owner_has=bool(d['owner_has']), primary=offer_json(i, d['first'], shop), alternative=offer_json(i, d.get('second'), shop),
                          alternative_note=KEEP_FIRST.get(i, ''), other_options=d.get('other') or [], drawing=d.get('drawing'), notes=d['notes'] if isinstance(d['notes'], list) else [d['notes']] if d['notes'] else []))
    cases = [dict(gripper=w, id=k, name=n, suppliers=res[w, k]['suppliers'], total_cad=res[w, k]['total'], total_usd=round(res[w, k]['total'] / USD, 2), total_cad_metal_low=res[w, k]['low'], total_cad_metal_high=res[w, k]['high'],
                  second_choice_used=res[w, k]['second'], lines=[dict(id=i, supplier=o['supplier'], part_number=o['part_number'], packs=p, pieces=p * o['pack'], cost=round(p * o['price'], 2), currency=o['currency']) for i, o, p, _ in res[w, k]['lines']])
             for w in SETS for k, n, *_ in CASES]
    f = json.load(open(os.path.join(HERE, 'first_design', 'bom.json'), encoding='utf8'))
    bought = dict(name='Two fingers, 140 mm', stroke='140 mm', force='10 to 125 N', price=8680.10, currency='CAD', price_cad=8680.10, delivery='ships in 4 weeks', link=None, source_note='price read on a shop page on 2026-12-25. The makers are not named here')
    return dict(title='Bill of materials, OLGA Link, OLGA Rail and OLGA Iris', status='CAD and design complete, initial prototyping underway', date=DATE, scope='parts for one OLGA Link, one OLGA Rail and one OLGA Iris. "both" is one Link and one Rail in one order, "three" is one of each hand',
                exchange_rate=dict(usd_cad=USD, meaning='1 USD in CAD', date='2026-12-24', source='Bank of Canada, daily exchange rates', link=RATE_LINK),
                status_meaning=dict(required='needed, counted in the totals', optional='not needed for a basic build, not counted', filament='printed parts, whole spools', tool='tool, not counted, one does all three hands'),
                delivery={'DigiKey.ca': 'free from US$100, else C$15 (charge from the first list)', 'McMaster-Carr': 'shown only at checkout', 'AliExpress': 'Choice items ship together, free from C$10. Other sellers as listed',
                          'JLCMC': 'about US$8 for one parcel (estimate from the pages)', 'JLCCNC': 'by weight, 8 to 12 business days up to US$99 of goods, else UPS', 'JLCPCB': 'US$1.50, 8 to 12 business days', 'LCSC': 'shown only at checkout. LCSC and JLCPCB can send both orders in one parcel',
                          'CubeMars': 'US$20 from US$100, free from US$200', **{s: 'shown only at checkout' for s in ORDER[ORDER.index('West3D'):]}},
                counts_from=dict({g: f'mechanical/{g}/table.py' for g in GRIPS}, board=f"{board['file']}, revision {board['rev']}"),
                items=items, lists=lists, printed_parts=printed, cost_cases=cases, options=dict(camera=dict(lines=CAMERA, about_cad=round(addon['camera'], 2), about_cad_first_choice=round(addon['camera1'], 2)), ur20_ur30_adapter=dict(lines=ADAPTER, about_cad=round(addon['adapter'], 2), about_cad_first_choice=round(addon['adapter1'], 2))), leftovers=left,
                commercial_grippers=[bought] + [g for g in f['commercial_grippers'] if g['stroke'] not in ('140 mm', '160 mm')])      # sizes and prices only, no names of other makers


def make_csv(g, J, cat, shop):
    head = ('id,cad,group,name,spec,use,qty,unit,status,owner_has,primary_supplier,primary_part_number,primary_description,primary_option,primary_link,primary_price,primary_currency,primary_pack,primary_packs_to_buy,primary_line_cost,'
            'primary_shipping_text,primary_stock_text,primary_date,alternative_supplier,alternative_part_number,alternative_description,alternative_option,alternative_link,alternative_price,alternative_currency,alternative_pack,'
            'alternative_packs_to_buy,alternative_line_cost,alternative_shipping_text,alternative_stock_text,alternative_date,drawing,notes').split(',')
    f = io.StringIO()
    w = csv.writer(f, lineterminator='\n')
    w.writerow(head)
    for d in J['items']:
        if not d[f'qty_{g}'] and d['status'] not in ('optional', 'tool'):
            continue
        row = [d['id'], d['cad'], d['group'], d['name'], d['spec'], d['use'], d[f'qty_{g}'], d['unit'], d['status'], 'yes' if d['owner_has'] else 'no']
        for o in (d['primary'], d['alternative']):
            if not o:
                row += [''] * 13
                continue
            pn = f"item {o['part_number']}" if o['supplier'] == 'AliExpress' else o['part_number']
            row += [o['supplier'], pn, o['description'], o['option'], o['link'], o['price'], o['currency'], o['pack'], o['packs_to_buy'][g], o['line_cost'][g], o['shipping_text'], o['stock_text'], o['date']]
        w.writerow(row + [d['drawing'], ' '.join(d['notes'])])
    price = {'PET-CF': cat['K01']['first'], 'TPU 95A': cat['K04']['first']}
    for n, p in enumerate(J['printed_parts'][g], 1):
        o = price[p['material']]
        c = round(p['grams'] * WASTE * o['price'] / o['pack'], 2)
        w.writerow([f'PR{n:02d}', p['part'], 'printed', p['part'], f"{p['material']}, {p['grams_each']} g each", '', p['pieces'], 'pc', 'print it', 'yes', 'own printer', '', f"filament for {c:.2f} CAD, in the spools of K01 and K04"] + [''] * 25)
    return f.getvalue()


# ---------------------------------------------------------------- the lists
def shop_name(o):
    return o['supplier'].replace('.ca', '')


def row(i, cat, need, packs_, pay=None):
    """one line of a list: part, note, how many, what it costs, first and second shop"""
    d, o, a = cat[i], cat[i]['first'], cat[i].get('second') or next((q for q in cat[i].get('other') or [] if q.get('part_number') == SECOND.get(i, 0)), None)
    name = PART.get(i, d['name'])
    if d['unit'] == 'g':
        name, need = f'{name} (1 kg spool)', f'{need} g'
    elif o['pack'] > 1:
        name += f" ({f'{packs_} packs' if packs_ > 1 else 'pack'} of {o['pack']})"
    note = NOTE.get(i, '')
    note = re.sub(r'%(\w+)%', lambda m: cat[m[1]]['first']['link'], note)
    if len(re.sub(r'\]\(.*?\)|\[', '', note).split()) > 10:
        raise Stop(f'{i}: the note is longer than ten words')
    return dict(id=i, part=name, note=note, need=need, pay=round(cad_of(o['price'], o['currency']) * packs_, 2) if pay is None else pay, buy_here=dict(shop=shop_name(o), link=o['link']),
                or_here=dict(shop=shop_name(a), link=a['link']) if a and i not in KEEP_FIRST else None)


def group_name(i, w, places):
    n = max((len(s), k) for k, (_, starts) in enumerate(places) for s in starts if i.startswith(s))[1] if any(i.startswith(s) for _, q in places for s in q) else None
    if n is None:
        raise Stop(f'{i} has no group in the lists, add it to PLACE or ON_BOARD in make_bom.py')
    g = places[n][0]
    return g[w] if isinstance(g, dict) else g


def grouped(rows, w, places):
    """[{name, rows}], in the order of places"""
    out = {g[w] if isinstance(g, dict) else g: [] for g, _ in places}
    order = [s for _, q in places for s in q]
    for r in rows:
        out[group_name(r['id'], w, places)].append(r)
    for q in out.values():
        q.sort(key=lambda r: order.index(r['id']) if r['id'] in order else 0)       # a stable sort: the rest keeps the order of the catalogue
    return [dict(name=n, rows=q) for n, q in out.items() if q]


def total(groups):
    return round(sum(r['pay'] for g in groups for r in g['rows']), 2)


def carriage(sup, shops, w):
    """one line for the delivery that is known"""
    v = [(s, sup[s]['delivery']) for s in shops if sup.get(s, {}).get('delivery')]
    if not v:
        return []
    names = [s.replace('.ca', '') for s, _ in v]
    return [dict(id='delivery', part='From ' + ' and '.join(filter(None, [', '.join(names[:-1]), names[-1]])), note='', need='', pay=round(sum(c for _, c in v), 2), buy_here=None, or_here=None)]


def make_lists(shop, cat, qty, res):
    """the lists as they stand on the pages, {link, rail, iris, board, tools}, and "three": one of each hand in one order, only for the Excel file"""
    L = {}
    for w in (*GRIPS, 'three'):
        sup, rows, board = res[w, 'all']['suppliers'], [], []
        for i, o, p, n in res[w, 'all']['lines']:
            need = p if i in PIECES else n if o['pack'] == 1 or cat[i]['unit'] == 'g' else pieces(shop, i, w)
            (board if cat[i]['group2'] == 'board' else rows).append(row(i, cat, need, p))
        if w == 'three':                                              # three boards in one order, so they stand in the list itself
            for r in rows:
                who = [g for g in GRIPS if qty[r['id']][g]]
                r['part'] = r['part'].replace('one is for the print test', 'three are for the print tests') + (f', for {NAME[who[0]]}' if len(who) == 1 else '')
            L[w] = dict(title='Parts for one OLGA Link, one OLGA Rail and one OLGA Iris', groups=grouped(rows, w, PLACE) + grouped(board, w, ON_BOARD) + [dict(name='Delivery', rows=carriage(sup, ORDER, w))])
            L[w]['total'] = total(L[w]['groups'])
            continue
        G = grouped(board, w, ON_BOARD) + [dict(name='Delivery', rows=carriage(sup, ('JLCPCB',), w))]
        if L.get('board', {}).get('groups', G) != G:
            raise Stop('the hands have different boards, then they need more than one list')
        L['board'] = dict(title='Parts for the board', groups=G, total=total(G))
        G = grouped(rows, w, PLACE)
        next(g for g in G if g['name'] == 'Board and cables')['rows'].insert(0, dict(id='board', part='Parts for the board', note='', need=1, pay=L['board']['total'], buy_here=dict(shop='the list', link='BOARD.md'), or_here=None))
        G.append(dict(name='Delivery', rows=carriage(sup, [s for s in ORDER if s != 'JLCPCB'], w)))
        L[w] = dict(title=f'Parts for {NAME[w]}', groups=G, total=total(G))
    for w in (*GRIPS, 'three'):
        if abs(L[w]['total'] - res[w, 'all']['total']) > 0.004:
            raise Stop(f"the list of {NAME[w]} adds up to {L[w]['total']}, the total is {res[w, 'all']['total']}")
    some = [c for n in range(1, len(GRIPS)) for c in itertools.combinations(GRIPS, n)]
    rows = {k: [] for k in ('board', GRIPS, *some)}
    for i, d in cat.items():
        if d['group2'] == 'tools' and i not in AS_NEEDED:
            rows['board' if i in AT_THE_BOARD else tuple(g for g in GRIPS if qty[i][g])].append(alone(i, cat, max(qty[i].values()) or 1))
    rows[GRIPS].append(dict(alone(BENCH_CABLE, cat, 1), part='M8 cable with pins', note='The bench cable of the guides, between supply and hand'))
    G = [dict(name='To solder and test the board' if k == 'board' else 'To build a hand' if k == GRIPS else 'Only for ' + ' and '.join(NAME[g] for g in k), rows=v) for k, v in rows.items() if v]
    L['tools'] = dict(title='Tools', groups=G, total=total(G))
    return {k: L[k] for k in (*GRIPS, 'board', 'tools', 'three')}


def alone(i, cat, n):
    """a line outside the hands: its AliExpress delivery counts, because it may be ordered alone"""
    o = cat[i]['first']
    p = packs(i, o, n)
    fee = re.match(r'C\$(\d+\.\d\d)', o.get('shipping_text') or '') if o['supplier'] == 'AliExpress' else None
    return row(i, cat, n, p, round(cad_of(o['price'], o['currency']) * p + (float(fee[1]) if fee else 0), 2))


# ---------------------------------------------------------------- pages
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])


def shop_link(q):
    if not q:
        return '-'
    return f"[{q['shop']}]({q['link']})" + (', [settings](details.md#what-to-pick-on-the-page)' if q['shop'] in SETTINGS else '')


def list_table(groups, sum_=True):
    rows = []
    for g in groups:
        rows.append([f"**{g['name']}**" + (f': {WAIT}' if g['name'] == METAL else ''), '', '', '', ''] if '[' not in g['name'] else [re.sub(r'^([^\[]*)\[(.+?)\]\((.+?)\)', r'**\1[\2](\3)**', g['name']), '', '', '', ''])
        for r in g['rows']:
            link = f"[{r['part']}](BOARD.md)" if r['id'] == 'board' else r['part']
            rows.append([link + (f"<br>*{r['note']}*" if r['note'] else ''), r['need'], f"{r['pay']:,.2f}", shop_link(r['buy_here']), shop_link(r['or_here'])])
    if sum_:
        rows.append(['**Total**', '', f'**{total(groups):,.2f}**', '', ''])
    return table(['Part', 'You need', 'You pay (C$)', 'Buy here', 'Or here'], rows)


def pages(L, cat):
    """{file: text} of the lists"""
    F = {g: f'OLGA_{g.upper()}.md' for g in GRIPS} | {'board': 'BOARD.md', 'tools': 'TOOLS.md'}
    short = NAME | {'board': 'Board', 'tools': 'Tools'}
    perf = cat['E04']['first']
    state = '**CAD and design complete, initial prototyping underway.**'
    top = {g: f"Everything for one {NAME[g]}{', the three-finger hand' if g == 'iris' else ''}. {state} You can order the bought parts and print now." for g in GRIPS} | {
        'board': f'Everything for one controller board. All three hands use the same one, and it is already counted in each of their lists. {state}', 'tools': 'You need these once. They do all three hands and are not counted in the lists of the hands.'}
    end = {g: 'Metal prices are estimates, tax and some delivery come on top.' for g in GRIPS} | {
        'board': f"Tax comes on top. You solder on [perfboard](../electrical/olga_board/BUILD_PERFBOARD.md)? Then buy [this one]({perf['link']}) and not the bare board.",
        'tools': 'Tax and some delivery come on top. Not counted: the 3D printer with a hardened nozzle, a drill, and a filament dryer or a small oven for PET-CF, see [details](details.md#drill-and-dryer).'}
    out = {}
    for k, f in F.items():
        nav = ' · '.join(f'[{short[j]}]({F[j]})' for j in F if j != k) + ' · [Details](details.md)'
        late = any((cat[r['id']]['first'].get('date') or '') >= IRIS_READ for g in L[k]['groups'] for r in g['rows'] if r['id'] in cat)
        out[f] = f"<!-- made by make_bom.py, do not edit -->\n# {L[k]['title']}\n\n{top[k]}\n\n{nav}\n\n{list_table(L[k]['groups'])}\n\n{end[k]} Prices were read {f'between {READ_ON} and {READ_LAST}' if late else f'on {READ_ON}'}.\n"
    return out


def three(cat, qty, shop, L, c):
    """one of each hand in one order: the total, what is bought once, what for each hand"""
    alone_, n = sum(L[g]['total'] for g in GRIPS), lambda i: packs(i, cat[i]['first'], units(i, 'three', qty, cat))
    many = [PART.get(i, d['name']) for i, d in cat.items() if d['group2'] in ('screws', 'bearings') and d['first']['pack'] > 1 and sum(bool(v) for v in qty[i].values()) > 1 and n(i) > 1]
    left = [f"[Tools](TOOLS.md), {c(L['tools']['total'])} on top", 'Setup adapter for the motor', 'Glue, threadlocker, grease, hook-up wire and heat shrink tube',
            'One pack of each screw, pin and insert' + (f", but more of these: {', '.join(many)}" if many else ''), f"Filament: {n('K01')} spools of PET-CF ({units('K01', 'three', qty, cat) / 1000:.1f} kg), {n('K04')} of TPU ({units('K04', 'three', qty, cat)} g). One more of PET-CF for failed prints"]
    right = ['Motor', 'Board with its parts, robot cable and motor plug', 'Robot Plate, or only one for each robot if the hands take turns', 'Four Foot Strips, one more for the print test', 'All other metal parts, gears, bearings and springs']
    return (f"One OLGA Link, one OLGA Rail and one OLGA Iris cost about {c(L['three']['total'])} together, {c(alone_ - L['three']['total'])} less than one by one. [Tools](TOOLS.md) and [parts for the tests](details.md#only-for-the-tests) come on top. The sheet \"All three\" of the [Excel file](OLGA_bill_of_materials.xlsx) is this order, with the pieces of all hands added up.\n\n"
            + table(['Buy once, it does all three', 'Buy for each hand'], list(zip(left, right))))


def blocks(J, cat, qty, printed, shop, res, left, addon, L):
    """the made parts of README.md and details.md"""
    B = {}
    c = lambda v: f'C${v:,.0f}'
    each = lambda f: ', '.join(f(w) for w in GRIPS[:-1]) + ' and ' + f(GRIPS[-1])
    B['cost'] = f"All parts for one hand cost about {each(lambda w: c(L[w]['total']) + ' for ' + NAME[w])}, before tax and some delivery."
    metal = {w: res[w, 'all']['suppliers']['JLCCNC']['goods'] for w in GRIPS}
    B['range'] = '\n'.join([
        f"- **The metal parts are a guess, not a quote.** They are {each(lambda w: c(metal[w]) + ' of ' + NAME[w])}. With our lowest and highest guess a whole hand costs " + each(lambda w: f"{c(res[w, 'all']['low'])} to {res[w, 'all']['high']:,.0f}") + '.',
        f"- **One OLGA Link and one OLGA Rail** cost {c(res['both', 'all']['total'])} together, because many screws, glues and the filament come in packs that do both. With OLGA Iris: [all three hands at once](README.md#all-three-hands-at-once).",
        f"- **You have the motor (set up), a XIAO and filament?** Then the parts cost {each(lambda w: c(res[w, 'owner']['total']) + ' for ' + NAME[w])}."])
    B['three'] = three(cat, qty, shop, L, c)
    body = []
    for s in ORDER:
        r = [s.replace('.ca', '')]
        for w in GRIPS:
            for k in ('all', 'cheap'):
                v = res[w, k]['suppliers'].get(s)
                r.append('-' if not v else f"{v['goods']:,.2f}" + (' + ?' if v['delivery'] is None else f" + {v['delivery']:,.2f}" if v['delivery'] else ''))
        if set(r[1:]) != {'-'}:
            body.append(r)
    if not set().union(*(res[w, k]['suppliers'] for w in SETS for k, *_ in CASES)) <= set(ORDER):
        raise Stop('a shop is missing in ORDER')
    body.append(['**Total**'] + [f"**{res[w, k]['total']:,.2f}**" for w in GRIPS for k in ('all', 'cheap')])
    B['suppliers'] = table(['Shop'] + [NAME[w] + k for w in GRIPS for k in ('', ', cheapest')], body)
    name = lambda i: f"{PART.get(i, cat[i]['name'])} ({i})"
    B['cheapest'] = '\n'.join(f"- **{NAME[w]}:** " + '; '.join(PART.get(i, cat[i]['name']) for i in res[w, 'cheap']['second']) + '.' for w in GRIPS)
    B['kept'] = table(['Part', 'Why the second shop is not on the list'], [[f"{name(i)}, [{shop_name(cat[i]['second'])}]({cat[i]['second']['link']})", t[0].upper() + t[1:]] for i, t in sorted(KEEP_FIRST.items()) if any(qty[i].values()) and cat[i].get('second')])
    pick, ali = [], []
    for i, d in cat.items():
        if not any(qty[i].values()) or d['status'] not in ('required', 'filament', 'tool') or i in AS_NEEDED and d['group2'] != 'tests' or d['first']['supplier'] == 'JLCCNC':
            continue
        t = ['-' if not o or not o.get('option') or o['option'].startswith('no option') else o['option'] for o in (d['first'], d.get('second') if i not in KEEP_FIRST else None)]
        if d['first']['supplier'] != 'AliExpress' and t[0] != '-':
            pick.append([name(i), shop_name(d['first']), t[0]])
            t[0] = '-'
        if t != ['-', '-']:
            ali.append([name(i), *t])
    B['pick'] = table(['Part', 'Shop', 'Pick this'], pick)
    B['pick_ali'] = table(['Part', 'Buy here', 'Or here'], ali)
    B['options'] = list_table([dict(name=g, rows=[dict(alone(i, cat, CAMERA.get(i) or ADAPTER.get(i) or AS_NEEDED.get(i) or 1), note='') for i in q]) for g, q in OPTIONS], False)
    miss = [i for i, d in cat.items() if d['group2'] == 'options' and not any(i in q for _, q in OPTIONS)]
    if miss:
        raise Stop('add these options to OPTIONS in make_bom.py: ' + ', '.join(miss))
    B['options_cost'] = f"The camera with its screws costs about {c(addon['camera1'])} more, without the printed bracket. The adapter for UR20 and UR30 costs about {c(addon['adapter1'])} more, with OLGA Iris {c(addon['adapter_iris'])}, because its metal parts then need a dearer parcel. The price of the disc is a guess."
    extra = lambda g, skip=(): [alone(i, cat, max(qty[i].values()) or 1) for i, d in cat.items() if d['group2'] == g and i not in skip]
    B['drill'] = list_table([dict(name='Buy these only if you cannot borrow them', rows=[alone(i, cat, 1) for i in MAY_HAVE])], False)
    B['if_needed'] = list_table([dict(name='Not in the total', rows=[alone(i, cat, 1) for i, d in cat.items() if d['group2'] == 'tools' and i in AS_NEEDED and i not in MAY_HAVE])], False)
    B['tests'] = list_table([dict(name='On top of the tools', rows=extra('tests'))])
    grams = lambda i: [f'{qty[i][g]} g' for g in GRIPS]
    B['filament'] = table(['Filament, with 10 % for brims and supports'] + [NAME[w] for w in GRIPS], [['PET-CF', *grams('K01')], ['TPU 95A', *grams('K04')]])
    lr = lambda v: '-' if not v else f"{v['left']} of {v['bought']}"
    B['left'] = table(['Left over'] + [NAME[w] for w in GRIPS], [[name(r['id'])] + [lr(r.get(w)) for w in GRIPS] for r in left if any(r.get(w, {}).get('left') for w in GRIPS)])
    N = json.load(open(os.path.join(ROOT, 'dev', 'tools', 'numbers.json'), encoding='utf8'))
    v = lambda k: f"<!--={k}-->{N[k]['value']:.0f}<!--/-->"                      # dev/tools/text_numbers.py keeps the same number up to date
    force = lambda w: f"{v(w + '.grip_short_low_N')} to {v(w + '.grip_short_high_N')} N for a short time, {v(w + '.hours_low_N')} to {v(w + '.hours_high_N')} N for hours (calculated)"
    I = json.load(open(os.path.join(ROOT, 'mechanical', 'iris', 'motion.json'), encoding='utf8'))
    B['compare'] = table(['Gripper', 'Stroke', 'Force', 'Price in C$'], [
        ['**OLGA Link**, parts only', '140 mm', force('link'), f"{L['link']['total']:,.0f}"],
        ['**OLGA Rail**, parts only', '140 mm', force('rail'), f"{L['rail']['total']:,.0f}"],
        ['**OLGA Iris**, parts only', f"{I['opening'][1]:.0f} mm", f"{v('iris.hours_low_N')} to {v('iris.hours_high_N')} N from each of three fingers for hours (calculated)", f"{L['iris']['total']:,.0f}"]]
        + [[f"Ready-made gripper {k}", g['stroke'], g['force'], f"{g['price_cad']:,.0f}"] for k, g in zip('ABCDEFGH', J['commercial_grippers'])])
    dont = [(d, o) for d in cat.values() for o in d.get('other') or [] if str(o.get('note') or o.get('description') or '').startswith('DO NOT BUY') or 'NOT advised' in str(o.get('description') or '')]
    why = {'E07': 'maker not stated, and its input limit of 28 V is close to the 24 V supply', 'E32': 'maker not stated or data sheet copied, and this part has to take the whole brake heat', 'E33': 'a fuse resistor, body size not stated, it may not fit the board'}
    B['dont'] = table(['Do not buy', 'For', 'Why'], [[f"[{shop_name(o)} {o.get('part_number') or re.sub('[^0-9]', '', o['link'].split('/')[-1])}]({o['link']})".replace(' ]', ']'), name(d['id']), re.sub('^DO NOT BUY: ', '', o['note']) if o.get('note') else why[d['id']]] for d, o in dont])
    offers = [o for d in cat.values() for k in ('first', 'second') for o in [d.get(k)] if o]
    old, new = ([o for o in offers if ((o.get('date') or '') >= IRIS_READ) == late] for late in (False, True))
    B['links'] = (f"- **Read on a page:** the price of every line except the metal parts and the wave washer of OLGA Iris (SP35). {len({o['link'] for o in old})} product pages were read on {READ_ON}, {sum(bool(o.get('checked')) for o in old)} of the {len(old)} offers were opened a second time. "
                  f"The {len({o['link'] for o in new if o['supplier'] != 'JLCCNC'})} pages with parts only for OLGA Iris were read once, on 1 and 2 January 2027.")
    return B


def fill(old, B, used):
    """put the made parts into a page"""
    def put(m):
        if m[1] not in B:
            raise Stop(f'a page asks for {m[1]}, make_bom.py does not make it')
        used.add(m[1])
        return f'<!-- {m[1]} -->\n{B[m[1]]}\n<!-- /{m[1]} -->'
    return re.sub(r'<!-- (\w+) -->\n.*?<!-- /\1 -->', put, old, flags=re.S)


def read(f):
    p = os.path.join(HERE, f)
    return open(p, encoding='utf8').read() if os.path.exists(p) else None


def main(check):
    cad, board, cat, qty, printed, say = load()
    shop = Shop(cad, cat, qty)
    res = solve(shop)
    left = leftovers(shop, res)
    addon = dict(camera=add_on(shop, CAMERA, hands=TWO), adapter=add_on(shop, ADAPTER, hands=TWO), camera1=add_on(shop, CAMERA, False, TWO), adapter1=add_on(shop, ADAPTER, False, TWO), adapter_iris=add_on(shop, ADAPTER, False, ('iris',)))
    L = make_lists(shop, cat, qty, res)
    J = make_json(cad, board, cat, qty, printed, shop, res, left, addon, L)
    B, used = blocks(J, cat, qty, printed, shop, res, left, addon, L), set()
    out = {'olga.json': json.dumps(J, indent=1, ensure_ascii=False) + '\n', **{f'olga_{g}.csv': make_csv(g, J, cat, shop) for g in GRIPS}} | pages(L, cat)
    out |= {f: fill(read(f), B, used) for f in ('README.md', 'details.md')}
    if set(B) - used:
        raise Stop('README.md and details.md have no place for: ' + ', '.join(sorted(set(B) - used)))
    for t in say:
        print('note:', t)
    print(f"board {board['file']}, revision {board['rev']}")
    for w in SETS:
        print(f'{NAME[w]:12}', '  '.join(f"{k} C${res[w, k]['total']:.2f}" for k, *_ in CASES))
    print('lists      ' + '  '.join(f"{k} C${v['total']:.2f}" for k, v in L.items()))
    bad = [f for f, t in out.items() if read(f) != t]
    if check:
        print('out of date: ' + ', '.join(bad) + '. Run python bom/make_bom.py' if bad else 'all lists are up to date')
        return 1 if bad else 0
    for f in bad:
        open(os.path.join(HERE, f), 'w', encoding='utf8', newline='\n').write(out[f])
    print('written: ' + (', '.join(bad) or 'nothing, all lists were up to date'))
    return 0


if __name__ == '__main__':
    if '--worker' in sys.argv:
        print('@@' + json.dumps(worker(sys.argv[sys.argv.index('--worker') + 1])))
        sys.exit()
    try:
        sys.exit(main('--check' in sys.argv))
    except Stop as e:
        print('STOP:', e)
        sys.exit(2)
