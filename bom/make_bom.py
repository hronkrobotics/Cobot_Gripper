"""Makes the shopping lists of OLGA Link and OLGA Rail: olga_link.csv, olga_rail.csv, olga.json and the tables in README.md.

    python bom/make_bom.py            write everything
    python bom/make_bom.py --check    write nothing, say what is out of date (exit code 1)

How many    from the CAD tables, mechanical/<gripper>/table.py, and from the board, electrical/olga_board*/design/board.py (the newest revision)
What to buy from catalogue/*.json: links, prices and stock, keyed by the CAD part name
Filament    from first_design/bom.json, grams from mechanical/<gripper>/print/parts.csv or from the CAD
It stops when a bought or milled CAD part or a board part has no catalogue line, and when a line has no link or no price.
Run it with the Python that has build123d (the one for mechanical/cadkit).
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
GRIPS = ('link', 'rail')
SETS = {'link': ('link',), 'rail': ('rail',), 'both': GRIPS}
NAME = {'link': 'OLGA Link', 'rail': 'OLGA Rail', 'both': 'Both'}
DATE = '2026-12-25'
USD = 1.4339                                       # C$ for US$1, Bank of Canada, 24 December 2026
RATE_LINK = 'https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/'

# ---------------------------------------------------------------- rules a table can not know
BOARD = dict(xiao_socket='E05', can='E06', buck='E07', rs485='E08', xh4='E09', xh6='E10', ptc='E16', schottky2='E17', tvs='E18', schottky1='E19', bulk='E20', cer='E21',
             r4k7='E25', r470='E26', r1k='E27', r10k='E28', r120='E29', button='E30', led='E31', pfet='E32', r1w='E33', zener15='E34')                 # kind in board.py: line
BOARD_EXTRA = {'113991114': 'E01', '1-2199298-2': 'E22', 'PREC040SAAN-RC': 'E23', 'QPC02SXGN-RC': 'E24', 'XHP-4': 'E12', 'XHP-6': 'E13', 'SXH-001T-P0.6': 'E15'}
PIECES = {'SP14': 914 // 64, 'SP15': 914 // 83, 'SP16': 100}      # CAD pieces out of one length or strip: 64 and 83 mm of spring, 4.4 x 7 mm of rubber
SPARE = {'CU10': 1, 'SP01': 1, 'SP03': 1, 'E38': 4}        # pieces more of a line for every hand that needs it. The first three are used up in the test coupon, cable ties: two for a repair, two for a slip
ONE_FOR_BOTH = ('MO02', 'E40', 'E41', 'SP17', 'SP19', 'SP20', 'SP21', 'SP22')     # one spool, tube or bottle does both hands. All tools too
OWNED = {'MO01': 1, 'E01': 99, 'MO03': 99, 'K01': 1e6, 'K04': 1e6}          # what the owner has: one motor, some XIAO boards, filament
IN_THE_BOX = {}                                    # {'E39': 'MO01'} would mean: comes with the motor, so it is never bought
KEEP_FIRST = {                                     # the cheapest way does not use the second choice of these lines
    'SP04': 'the AliExpress pin is soft and has no stated tolerance', 'SP10': 'the hex width of the AliExpress sleeve is not stated', 'SP13': 'the AliExpress spring has no stated rate',
    'SP14': 'the AliExpress spring has no stated preload', 'SP15': 'the AliExpress spring has no stated preload', 'SP19': 'this glue carries the grip force, so no copy', 'SP22': 'the AliExpress bottle is a copy brand',
    'SP23': 'the AliExpress bottle is a copy brand', 'E10': 'wire gauge of the AliExpress set not stated, this plug carries the motor current', 'E13': 'see E10', 'E15': 'the AliExpress set covers only one of the two plugs',
    'MO06': 'the AliExpress rack has no holes and is hardened'}
WASTE = 1.10                                       # filament for brims, supports and purge, assumed
AS_NEEDED = {'E02': 1, 'E37': 1, 'E49': 1, 'E50': 1, 'E51': 1, 'E63': 1, 'MO03': 1, 'SP18': 1, 'MO05': 2,
             'SP26': 1, 'E86': 1, 'E87': 1, 'E88': 1, 'E89': 1, 'E90': 1, 'E96': 1, 'S39': 3, 'SP31': 2, 'E100': 1, 'E101': 1, 'E102': 1, 'E103': 1}          # pieces of an option or tool, if you want it
MAY_HAVE = ('E102', 'E103')                          # dear tools that many builders have already. Also in AS_NEEDED, their price is told apart
CAMERA = {'E42': 1, 'S13': 4, 'S18': 1, 'S19': 1, 'S22': 4, 'S24': 2, 'S25': 2, 'E38': 2}
ADAPTER = {'CU09': 1, 'S21': 6, 'SP09': 1}         # UR20 and UR30
GROUPS = [('drive', 'Motor and drive'), ('custom', 'Metal parts made to order'), ('bearings', 'Bearings, pins, springs and small parts'), ('screws', 'Screws, washers and inserts'), ('glue', 'Grease and glue'),
          ('board', 'Controller board'), ('cables', 'Cables'), ('options', 'Options'), ('tools', 'Tools'), ('tests', 'Only for the tests'), ('filament', 'Filament')]
# short text for the tables where the catalogue text is long
SHORT = {('MO01', 1): 'with driver, motor cable and serial cable', ('MO04', 1): 'one stainless rail 150 mm with one MGN9C block', ('MO04', 2): 'one rail 150 mm with one MGN9C block, no class stated', ('MO05', 1): 'one block',
         ('MO05', 2): 'two blocks, another maker than MO04', ('MO06', 2): 'hardened bar 500 mm without holes, must be cut and drilled', ('MO07', 2): 'bore 12 with keyway, tolerance not stated',
         ('SP03', 1): 'hardened shaft, hard chrome, g6, cut to 24 mm', ('SP04', 1): 'hardened shaft, hard chrome, g6, cut to 12 mm', ('SP05', 1): 'hardened shaft, hard chrome, g6, cut to 36 mm',
         ('SP06', 1): 'hardened shaft, hard chrome, g6, cut to 10 mm', ('SP06', 2): 'hardened bearing steel rollers, tolerance class not stated', ('SP10', 1): 'Wuerth 970080471, 7 mm hex', ('SP10', 2): 'hex width not stated',
         ('SP17', 1): 'Lubriplate 630-AA, 1.75 fl oz', ('SP17', 2): '60 g, grade not stated', ('SP20', 1): 'Loctite 1C, two tubes, 4 fl oz', ('SP22', 1): 'bottle, 10 ml', ('SP23', 1): 'capsule 0.6 ml, for one use',
         ('SP12', 1): 'DIN 988, 304 stainless', ('SP13', 2): 'same size, rate not stated', ('SP14', 2): '1.2 x 13 x 1000 mm, preload not stated', ('SP15', 2): '0.9 x 8 x 1000 mm, preload not stated',
         ('SP16', 1): 'neoprene 60A, 1 in x 36 in x 1/16 in', ('SP16', 2): '1.5 mm thick, hardness not stated', ('SP19', 1): 'Loctite 638, 0.34 fl oz', ('SP18', 1): 'Loctite 641, 0.34 fl oz', ('SP01', 2): '688-2RS, play class not stated',
         ('SP02', 1): '695ZZ, chrome steel stated', ('SP02', 2): '695ZZ, play class not stated', ('SP01', 1): '688-2RS, black seals', ('SP25', 1): '695-2RS, black seals', ('SP25', 2): '695-2RS, 20 pieces', ('SP21', 1): 'Loctite 495, 0.1 fl oz', ('SP19', 2): 'copy brand, do not use for the pinion',
         ('SP22', 2): 'copy brand, 10 ml', ('SP23', 2): 'copy brand, 10 ml', ('E24', 1): 'Sullins QPC02SXGN-RC', ('E61', 1): 'holder and six tips M2 to M6', ('E61', 2): 'holder and six tips M2 to M8',
         ('E39', 1): 'bare plug, solder your own wires', ('E44', 2): 'class 12.9, black', ('MO03', 2): 'power and CAN cable only, 50 cm', ('MO02', 1): 'for AK V3.0 motors', ('SP07', 1): '416 stainless, m6, sold singly'}
SPEC = {'SP01': '8 x 16 x 5 mm, rubber seals', 'SP25': '5 x 13 x 4 mm, rubber seals', 'SP02': '5 x 13 x 4 mm, metal shields, chrome steel', 'MO01': '24 V, gear 10:1, driver with CAN inside', 'MO04': '9 mm rail, 150 mm long',
        'MO06': 'module 1, 10 x 12 x 78 mm, hardened, holes at 7, 39 and 71 mm', 'MO07': 'module 1, 24 teeth, 10 mm wide, bore 12 H7, hardened', 'SP13': '24.8 mm outside, 2.44 mm wire, 101.6 mm long, 2.80 N/mm',
        'E07': '1 A, SIP-3, low body', 'E32': 'brake switch, TO-220', 'SP20': 'for metal in printed parts', 'E36': '1 m. Dobot CR3, UR CB3 and older UR e-Series', 'E37': '2 m, instead of E36, for newer UR arms with a female port. With E36 a second cable with pins joins the bench supply to the finished hand in the first tests',
        'SP03': 'g6 or h6, hardened', 'SP04': 'g6 or h6, hardened', 'SP05': 'g6 or h6, hardened', 'SP06': 'g6 or h6, hardened', 'MO02': 'sets the CAN number of a new motor'}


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
        m = re.match(r'(.+?)(?: \((Link|Rail)\))?$', c)
        for g in ([m.group(2).lower()] if m.group(2) else ['link', 'rail', 'options']):
            p = os.path.join(ROOT, 'mechanical', g, 'drawings', 'machining.csv')
            for r in csv.DictReader(open(p, encoding='utf-8-sig')) if os.path.exists(p) else ():
                if r['part'] not in (m.group(1), re.sub(' (Left|Right)$', '', m.group(1)), f"{m.group(1)} {g.capitalize()}") or (files and m.group(1) == d['cad']):
                    continue                                          # one drawing is enough for a part that both hands share
                f = f"mechanical/{g}/drawings/{r['drawing']}"
                if f in files:
                    continue
                files.append(f)
                al = ' or '.join(dict.fromkeys(re.findall(r'\b(?:6061|7075|5052)\b', r['material']))) or r['material']
                size = ' x '.join(f'{float(v):g}' for v in r['size mm'].split(' x '))
                gr = [cad[k][q]['g'] for k in GRIPS for q in (m.group(1), r['part']) if q in cad[k]] if g != 'options' else []
                w = f'{gr[0]:.1f} g' if gr else re.search(r'[\d.]+ g', d['spec']).group(0)
                d['spec'] = f"{al}, {size} mm, {w}" + (' each' if ',' in d['cad'] else '')
                black = 'anodi' in r['finish'].lower()
                if black != ('anodi' in (d['first'].get('option') or '').lower()):
                    say.append(f"{d['id']} {d['name']}: the drawing says \"{r['finish']}\", the catalogue orders \"{d['first'].get('option')}\"")
    if files:
        d['drawing'] = ', '.join(files)
    else:
        say.append(f"{d['id']} {d['name']}: no drawing found")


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
            if p['kind'] == 'printed':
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
            qty[i] = {g: d.get(f'qty_{g}') or 0 for g in GRIPS}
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
    t = max(n) if i in ONE_FOR_BOTH or cat[i]['status'] == 'tool' else sum(n)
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
            goods = round(sum(cad_of(r[0], r[1]['currency']) for r in rows), 2)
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
                m = re.match(r'(.+?)(?: \((Link|Rail)\))?$', c.strip())
                if m.group(2) in (None, g.capitalize()):
                    p = self.cad[g].get(m.group(1))
                    t += p['n'] * p['g'] if p else 0
        return t or 194.0 * (i == 'CU09')

    def cheapest(self, which, owner, extra=None):
        """swap lines to the second choice, one and two at a time, as long as the sum with delivery gets smaller"""
        free = [i for i, d in self.cat.items() if d.get('second') and i not in KEEP_FIRST and i not in IN_THE_BOX and units(i, which, self.qty, self.cat, extra)
                and (d['status'] in ('required', 'filament') or i in (extra or {}))]
        best = None
        for start in (set(), set(free)):
            use = set(start)
            cur = self.cost(which, owner, use, extra, cheap=True)[1]
            while True:
                for n in (1, 2):                                      # pairs only when no single swap helps
                    moves = [use ^ set(c) for c in itertools.combinations(free, n)]
                    t, k = min(((self.cost(which, owner, m, extra, cheap=True)[1], n) for n, m in enumerate(moves)), default=(cur, 0))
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
ORDER = ['DigiKey.ca', 'McMaster-Carr', 'AliExpress', 'JLCMC', 'JLCCNC', 'JLCPCB', 'LCSC', 'CubeMars', 'West3D', 'NorthPrint3D']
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


def add_on(shop, extra, cheap=True):
    """what an option costs on top, everything bought new, cheapest way or with the first choices"""
    r = {}
    for w in GRIPS:
        if not cheap:
            r[w] = shop.cost(w, False, extra=extra)[1] - shop.cost(w, False)[1]
            continue
        a, b = shop.cheapest(w, True), shop.cheapest(w, True, extra)
        r[w] = shop.cost(w, True, b, extra, cheap=True)[1] - shop.cost(w, True, a, cheap=True)[1]
    return max(r.values())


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
                need = units(i, w, shop.qty, shop.cat) - (SPARE.get(i, 0) * len([g for g in SETS[w] if shop.qty[i][g]]))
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


def make_json(cad, board, cat, qty, printed, shop, res, left, addon):
    items = []
    for i, d in cat.items():
        if not any(qty[i].values()) and d['status'] == 'required':
            continue                                                  # a size the CAD does not use any more
        items.append(dict(id=i, cad=d['cad'], group=d['group2'], name=d['name'], spec=d['spec'], use=text(d.get('use')), qty_link=qty[i]['link'], qty_rail=qty[i]['rail'], qty_both=units(i, 'both', qty, cat) - SPARE.get(i, 0) * sum(1 for g in GRIPS if qty[i][g]),
                          unit=d['unit'], status=d['status'], owner_has=bool(d['owner_has']), primary=offer_json(i, d['first'], shop), alternative=offer_json(i, d.get('second'), shop),
                          alternative_note=KEEP_FIRST.get(i, ''), other_options=d.get('other') or [], drawing=d.get('drawing'), notes=d['notes'] if isinstance(d['notes'], list) else [d['notes']] if d['notes'] else []))
    cases = [dict(gripper=w, id=k, name=n, suppliers=res[w, k]['suppliers'], total_cad=res[w, k]['total'], total_usd=round(res[w, k]['total'] / USD, 2), total_cad_metal_low=res[w, k]['low'], total_cad_metal_high=res[w, k]['high'],
                  second_choice_used=res[w, k]['second'], lines=[dict(id=i, supplier=o['supplier'], part_number=o['part_number'], packs=p, pieces=p * o['pack'], cost=round(p * o['price'], 2), currency=o['currency']) for i, o, p, _ in res[w, k]['lines']])
             for w in SETS for k, n, *_ in CASES]
    f = json.load(open(os.path.join(HERE, 'first_design', 'bom.json'), encoding='utf8'))
    robotiq = dict(name='Robotiq 2F-140 kit for UR', stroke='140 mm', force='10 to 125 N', price=8680.10, currency='CAD', price_cad=8680.10, delivery='ships in 4 weeks', link='https://robotiq.com/products/2f85-140-adaptive-robot-gripper',
                   source_note='price of a Canadian reseller, its page was opened on 2026-12-25; the link goes to the maker, who shows no price')
    return dict(title='Bill of materials, OLGA Link and OLGA Rail', status='designed, not built', date=DATE, scope='parts for one OLGA Link, one OLGA Rail, and one of each',
                exchange_rate=dict(usd_cad=USD, meaning='1 USD in CAD', date='2026-12-24', source='Bank of Canada, daily exchange rates', link=RATE_LINK),
                status_meaning=dict(required='needed, counted in the totals', optional='not needed for a basic build, not counted', filament='printed parts, whole spools', tool='tool, not counted, one does both hands'),
                delivery={'DigiKey.ca': 'free from US$100, else C$15 (charge from the first list)', 'McMaster-Carr': 'shown only at checkout', 'AliExpress': 'Choice items ship together, free from C$10. Other sellers as listed',
                          'JLCMC': 'about US$8 for one parcel (estimate from the pages)', 'JLCCNC': 'by weight, 8 to 12 business days up to US$99 of goods, else UPS', 'JLCPCB': 'US$1.50, 8 to 12 business days', 'LCSC': 'shown only at checkout. LCSC and JLCPCB can send both orders in one parcel',
                          'CubeMars': 'US$20 from US$100, free from US$200', 'West3D': 'shown only at checkout', 'NorthPrint3D': 'shown only at checkout'},
                counts_from=dict(link='mechanical/link/table.py', rail='mechanical/rail/table.py', board=f"{board['file']}, revision {board['rev']}"),
                items=items, printed_parts=printed, cost_cases=cases, options=dict(camera=dict(lines=CAMERA, about_cad=round(addon['camera'], 2), about_cad_first_choice=round(addon['camera1'], 2)), ur20_ur30_adapter=dict(lines=ADAPTER, about_cad=round(addon['adapter'], 2), about_cad_first_choice=round(addon['adapter1'], 2))), leftovers=left,
                commercial_grippers=[robotiq] + [g for g in f['commercial_grippers'] if g['link']])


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


# ---------------------------------------------------------------- README tables
def cell(i, k, o, cat):
    if not o:
        return 'none'
    pn = '' if o['part_number'] in ('own drawing', 'own Gerber file') else ' ' + o['part_number']
    if len(pn) > 34:
        pn = ' ' + o['part_number'].split('-')[0]
    name = {'JLCCNC': 'JLCCNC quote page', 'JLCPCB': 'JLCPCB online quote'}.get(o['supplier'], o['supplier'].replace('.ca', '') + pn)
    d = SHORT.get((i, k)) or re.split(r'\. |;| \(', o['description'] or '')[0]
    t = f"[{name}]({o['link']})<br>{d}"
    if o.get('option') and o['supplier'] in ('AliExpress', 'JLCMC', 'JLCCNC', 'CubeMars', 'West3D', 'JLCPCB') and not o['option'].startswith('no option'):
        opt = re.sub(r' \((?:[^() ]+ ){4,}[^()]*\)$', '', o['option']).rstrip('.')          # only a whole sentence in brackets goes, sizes and packs stay
        t += f'<br>{opt}' if o['supplier'] in MAKER else f'<br>option "{opt}"'
    if o.get('price_low'):
        return t + f"<br>**estimate** US${o['price']} each, US${o['price_low']} to {o['price_high']}"
    pk = {1: ' each' if cat[i]['unit'] == 'pc' else ''}.get(o['pack'], ' for a 1 kg spool' if o['pack'] == 1000 else f" for {o['pack']}")
    t += f"<br>{money(o['price'], o['currency'])}{pk}"
    s = o.get('shipping_text') or ''
    m = re.match(r'C\$\d+\.\d\d', s)
    if o['supplier'] == 'AliExpress':
        t += f' + {m.group(0)} delivery' if m else ', free delivery' if s.startswith('free') and 'over' not in s else ', Choice'
    st = re.split(r';|\. | \(|, no (?:stock|count)|, count| for this|, max', o['stock_text'] or '')[0]
    return t + ('' if o['pack'] == 1000 and not st else f'<br>{st}')


def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])


def parts_table(group, cat, qty):
    rows = []
    for i, d in cat.items():
        if d['group2'] != group:
            continue
        a, b = (qty[i][g] for g in GRIPS)
        opt = CAMERA.get(i) or ADAPTER.get(i) or AS_NEEDED.get(i) or 0
        if d['status'] == 'required' and not a + b:
            continue
        if group == 'options':
            q = [opt or max(a, b) or 1]
        elif d['status'] == 'tool':
            q = ['if you have none' if i in MAY_HAVE else 'as needed' if i in AS_NEEDED else max(a, b) or 1]
        else:
            q = [f'{n} g' if d['unit'] == 'g' else n if n else '-' for n in (a, b)]
            if i in ONE_FOR_BOTH and a and b:
                q = ['1 for both', '1 for both'] if a == b == 1 else q
        rows.append([i, f"**{d['name']}**<br>{SPEC.get(i, d['spec'])}", *q, cell(i, 1, d['first'], cat), cell(i, 2, d.get('second'), cat)])
    return table(['ID', 'Part'] + (['Qty'] if group in ('options', 'tools', 'tests') else ['Link', 'Rail']) + ['First choice', 'Second choice'], rows)


def blocks(J, cat, qty, printed, shop, res, left, addon):
    B = {}
    both = lambda v: f'**C${v:,.0f}**<br>US${v / USD:,.0f}'
    B['total'] = table(['', 'OLGA Link', 'OLGA Rail', 'One of each'], [[n] + [both(res[w, k]['total']) for w in SETS] for k, n, *_ in CASES])
    metal = {w: res[w, 'all']['suppliers']['JLCCNC'] for w in SETS}
    r = lambda w, k: f"C${res[w, k]['low']:,.0f} to {res[w, k]['high']:,.0f}"
    both_owner = shop.cost('both', True)[0]['CubeMars']
    B['range'] = '\n'.join([
        f"* **The metal parts are an estimate, not a quote.** They are C${metal['link']['goods']:,.0f} of the Link and C${metal['rail']['goods']:,.0f} of the Rail. With the lowest and the highest guess, \"Buy everything\" is {r('link', 'all')} for the Link, {r('rail', 'all')} for the Rail and {r('both', 'all')} for one of each.",
        f"* **One of each with one motor of your own:** a second motor is in the sum (C${both_owner['goods'] + both_owner['delivery']:,.0f} with delivery), so that both hands can stay built. If you move your motor from hand to hand, take it off.",
        f"* **Filament:** \"Buy everything\" has whole spools in it, C${cat['K01']['first']['price']:.0f} for PET-CF and C${cat['K04']['first']['price']:.0f} for TPU. The Link needs {qty['K01']['link']} g and {qty['K04']['link']} g of them, the Rail {qty['K01']['rail']} g and {qty['K04']['rail']} g."])
    rows = []
    for w in SETS:
        sup = [s for s in ORDER if any(s in res[w, k]['suppliers'] for k, *_ in CASES)]
        assert set().union(*(res[w, k]['suppliers'] for k, *_ in CASES)) <= set(ORDER)
        body = []
        for s in sup:
            line = [s.replace('.ca', '')]
            for k, *_ in CASES:
                v = res[w, k]['suppliers'].get(s)
                line.append('-' if not v else f"C${v['goods']:,.2f}" + ('' if v['delivery'] is None else ', free delivery' if not v['delivery'] else f" + C${v['delivery']:,.2f} delivery") + (' + delivery at checkout' if v['delivery'] is None else ''))
            body.append(line)
        body.append(['**Total in C$**'] + [f"**C${res[w, k]['total']:,.2f}**" for k, *_ in CASES])
        body.append(['**Total in US$**'] + [f"**US${res[w, k]['total'] / USD:,.2f}**" for k, *_ in CASES])
        rows += [f"### {'One of each' if w == 'both' else NAME[w]}", '', table(['Supplier', 'Buy everything', 'You have motor, XIAO, filament', 'Cheapest, buy everything', 'Cheapest, you have motor, XIAO, filament'], body), '']
    B['suppliers'] = '\n'.join(rows).rstrip()
    B['cheapest'] = '\n'.join(f"* {NAME[w] if w != 'both' else 'One of each'}: second choice for " + ', '.join(res[w, 'cheap_owner']['second']) + '. First choice for the rest.' for w in SETS)
    B['kept'] = '\n'.join(f'* {i}: {t}.' for i, t in sorted(KEEP_FIRST.items()) if any(qty[i].values()))
    for g, _ in GROUPS:
        B[g] = parts_table(g, cat, qty)
    rows, tot = [], {}
    names = list(dict.fromkeys(p['part'] for g in GRIPS for p in printed[g]))
    P = {g: {p['part']: p for p in printed[g]} for g in GRIPS}
    price = {'PET-CF': cat['K01']['first']['price'] / 1000, 'TPU 95A': cat['K04']['first']['price'] / 1000}
    for n in names:
        a, b = (P[g].get(n) for g in GRIPS)
        m = (a or b)['material']
        if a and b and abs(a['grams_each'] - b['grams_each']) > 0.15:
            each = f"{a['grams_each']:.1f} / {b['grams_each']:.1f}"
        else:
            each = f"{(a or b)['grams_each']:.1f}"
        rows.append([n, m, a['pieces'] if a else '-', b['pieces'] if b else '-', each] + [f"{p['grams']:.1f}" if p else '-' for p in (a, b)])
    for m in price:
        s = [sum(p['grams'] for p in printed[g] if p['material'] == m) for g in GRIPS]
        rows.append([f'**{m}, all parts**', '', *[sum(p['pieces'] for p in printed[g] if p['material'] == m) for g in GRIPS], '', *[f'**{v:.0f} g**' for v in s]])
        rows.append([f'{m} with 10 % for brims, supports and purge', '', '', '', '', *[f'{v * WASTE:.0f} g = C${v * WASTE * price[m]:.2f}' for v in s]])
    B['printed'] = table(['Part', 'Material', 'Link', 'Rail', 'Grams each', 'Link, grams', 'Rail, grams'], rows)
    B['custom'] = table(['ID', 'Part', 'For', 'Material and size', 'Pieces', 'Low', 'Likely', 'High', 'If you order more'], [
        [i, d['name'], ' and '.join(NAME[g][5:] for g in GRIPS if qty[i][g]) or 'UR20, UR30', d['spec'], max(qty[i].values()) or 1, *[f"US${d['first'][k] * (max(qty[i].values()) or 1):.0f}" for k in ('price_low', 'price', 'price_high')], (d['first'].get('price_more_pieces') or '').replace(' (estimate)', '')]
        for i, d in cat.items() if i.startswith('CU')])
    lr = lambda v: '-' if not v else f"{v['needed']} of {v['bought']}, {v['left']} left"
    B['left'] = table(['ID', 'Part', 'OLGA Link', 'OLGA Rail', 'One of each'], [[r['id'], r['name'], *[lr(r.get(w)) for w in SETS]] for r in left])
    B['compare'] = table(['Gripper', 'Stroke', 'Force', 'Price', 'In C$', 'Delivery'], [
        ['**OLGA Link**', '140 mm', '100 N for up to 5 minutes, 70 N all the time (calculated)', 'parts, everything bought', f"C${res['link', 'all']['total']:,.0f}", 'not built yet'],
        ['**OLGA Rail**', '140 mm', '116 to 150 N for a short time, 62 to 95 N all the time (calculated)', 'parts, everything bought', f"C${res['rail', 'all']['total']:,.0f}", 'not built yet']]
        + [[f"[{g['name']}]({g['link']})", g['stroke'], g['force'], money(g['price'], g['currency']), f"C${g['price_cad']:,.0f}", g['delivery']] for g in J['commercial_grippers']])
    rob = J['commercial_grippers'][0]['price']
    q = lambda w, k: f"{100 * res[w, k]['total'] / rob:.0f} %"
    B['ratio'] = (f"* Parts for one OLGA Link cost about {q('link', 'all')} of the Robotiq 2F-140 kit, for one OLGA Rail about {q('rail', 'all')}. With the highest guess for the metal parts it is {100 * res['link', 'all']['high'] / rob:.0f} and {100 * res['rail', 'all']['high'] / rob:.0f} %. "
                  f"One of each costs about {q('both', 'all')} of one kit.")
    tools = lambda g, skip=(): sum(cad_of(d['first']['price'], d['first']['currency']) * packs(i, d['first'], max(qty[i].values()) or 1) for i, d in cat.items() if d['group2'] == g and i not in AS_NEEDED and i not in skip)
    def price(i, k):                                   # with the delivery that stands on the page
        o = cat[i][k]
        m = re.match(r'C\$(\d+\.\d\d)', o.get('shipping_text') or '')
        return f"C${cad_of(o['price'], o['currency']) + (float(m.group(1)) if m else 0):,.0f}"
    B['toolcost'] = (f"**Needed to build:** all of them together cost about C${tools('tools'):,.0f}, or C${tools('tools', ('E58',)):,.0f} without the bench supply. The lines marked \"as needed\" are not counted. Not in the totals above.\n\n"
                     f"**You may have these already, so they are not counted:** a drill press or a hand drill (E102, {price('E102', 'first')} or {price('E102', 'second')}) and a filament dryer or a small oven that holds 90 to 100 °C (E103, {price('E103', 'first')} or {price('E103', 'second')}). "
                     "Borrow the drill. You can do without it if you order the foot strips and the motor plates with the countersinks made. The dryer is only for PET-CF.\n\n"
                     "**From home, not in the list:** black marker, rubber bands, tape, a glass plate, strong string, two wooden blocks and a flat stick, kitchen foil, a block of foam, a towel, dry cardboard, a little grease, soft cloth for the vise, a sharp knife and a phone to film the tests.")
    B['testcost'] = f"**Only for the tests:** all of them together cost about C${tools('tests'):,.0f} on top of the tools, without the lines marked \"as needed\". Not in the totals above."
    B['options_cost'] = f"* **Camera** (E42, S13, S18, S19, S22, S24, S25): about C${math.ceil(addon['camera'])} more the cheapest way, C${math.ceil(addon['camera1'])} with the first choices, without the printed bracket.\n* **UR20 or UR30 adapter** (CU09, S21, SP09): about C${math.ceil(addon['adapter'])} more the cheapest way, C${math.ceil(addon['adapter1'])} with the first choices. The disc is an estimate, US${cat['CU09']['first']['price_low']} to {cat['CU09']['first']['price_high']}."
    dont = [(d, o) for d in cat.values() for o in d.get('other') or [] if str(o.get('note') or o.get('description') or '').startswith('DO NOT BUY') or 'NOT advised' in str(o.get('description') or '')]
    why = {'E07': 'R-78E5.0-1.0 without a stated maker, and its input limit of 28 V is close to the 24 V supply', 'E32': 'maker not stated or data sheet copied, and this part has to take the whole brake heat', 'E33': 'a fuse resistor, body size not stated, it may not fit the board'}
    B['dont'] = table(['Item', 'Instead of', 'Why'], [[f"[{o['supplier']} {o.get('part_number') or re.sub(chr(92) + 'D', '', o['link'].split('/')[-1])}]({o['link']})".replace(' ]', ']'), f"{d['id']} {d['name']}", re.sub('^DO NOT BUY: ', '', o['note']) if o.get('note') else why[d['id']]] for d, o in dont])
    offers = [o for d in cat.values() for k in ('first', 'second') for o in [d.get(k)] if o]
    B['links'] = (f"* {len({o['link'] for o in offers})} different product pages stand behind the first and second choices, all read on 25 December 2026. {sum(bool(o.get('checked')) for o in offers)} of the {len(offers)} offers were opened again by a second reader. "
                  'At the end eleven pages drawn at random, the motor page and the rail page were opened once more: the prices were the same.')
    return B


def fill(old, B):
    used = set()

    def put(m):
        k = m.group(1)
        if k not in B:
            raise Stop(f'README.md asks for a table {k}, make_bom.py does not make it')
        used.add(k)
        return f'<!-- {k} -->\n{B[k]}\n<!-- /{k} -->'
    new = re.sub(r'<!-- (\w+) -->\n.*?<!-- /\1 -->', put, old, flags=re.S)
    if set(B) - used:
        raise Stop('README.md has no place for: ' + ', '.join(sorted(set(B) - used)))
    return new


def main(check):
    cad, board, cat, qty, printed, say = load()
    shop = Shop(cad, cat, qty)
    res = solve(shop)
    left = leftovers(shop, res)
    addon = dict(camera=add_on(shop, CAMERA), adapter=add_on(shop, ADAPTER), camera1=add_on(shop, CAMERA, False), adapter1=add_on(shop, ADAPTER, False))
    J = make_json(cad, board, cat, qty, printed, shop, res, left, addon)
    readme = os.path.join(HERE, 'README.md')
    out = {'olga.json': json.dumps(J, indent=1, ensure_ascii=False) + '\n', 'olga_link.csv': make_csv('link', J, cat, shop), 'olga_rail.csv': make_csv('rail', J, cat, shop),
           'README.md': fill(open(readme, encoding='utf8').read(), blocks(J, cat, qty, printed, shop, res, left, addon))}
    for t in say:
        print('note:', t)
    print(f"board {board['file']}, revision {board['rev']}")
    for w in SETS:
        print(f'{NAME[w]:10}', '  '.join(f"{k} C${res[w, k]['total']:.2f}" for k, *_ in CASES))
    bad = []
    for f, t in out.items():
        p = os.path.join(HERE, f)
        old = open(p, encoding='utf8', newline='').read().replace('\r\n', '\n') if os.path.exists(p) else None
        if old != t:
            bad.append(f)
            if not check:
                open(p, 'w', encoding='utf8', newline='\n').write(t)
    if check:
        print('out of date: ' + ', '.join(bad) + '. Run python bom/make_bom.py' if bad else 'all lists are up to date')
        return 1 if bad else 0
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
