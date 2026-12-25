"""Makes OLGA_bill_of_materials.xlsx, the shopping workbook with live formulas, from olga.json and README.md.

    python bom/make_sheet.py            write the workbook and test it
    python bom/make_sheet.py --check    test only, write nothing
    python bom/make_sheet.py --boxes    also print the edits for the online spreadsheet (see README.md, Spreadsheet)

Run it after make_bom.py. It needs openpyxl, no CAD.
The test works out all formulas for the 12 cost cases of olga.json (by changing the inputs, as a person would) and compares goods, delivery and total
of every supplier. Exit code 1 when one of them differs: then the delivery rules here (sheet "Working") no longer match make_bom.py.
"""
import datetime
import io
import json
import math
import os
import re
import sys
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import make_bom as MB                                                          # only its lists of rules, nothing is run
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation

OUT = os.path.join(HERE, 'OLGA_bill_of_materials.xlsx')
SENSOR = ('E49', 'E50', 'E51')
ASIS, FIRST, HAVE = 'As on Start', 'First choice', 'I have it'
MODES = ('First choices', 'Cheapest way')
MIDDLE = ('Ordered', 'Arrived', 'Printed', 'Done', 'Date read')                    # headers over tick boxes and dates
CHECKOUT = ('McMaster-Carr', 'LCSC', 'West3D', 'NorthPrint3D')                          # delivery is shown only at checkout
ACCENT, SOFT, INPUT, GREY, LINE = 'B8500B', 'FBE9DA', 'FFF3D6', 'F3F3F3', 'D9D9D9'
CAD, USD = '"C$"#,##0.00;-"C$"#,##0.00;"-"', '"US$"#,##0.00##;-"US$"#,##0.00##;"-"'
PAD = '"\u00a0\u00a0"'                                                       # room between a number and the text right of it, the online spreadsheet has no indents
CHECKBOX = '"checkbox"0'                                                       # marks the cells that become tick boxes in finish()
S1, S2, S3, S4, S5, S6, S7, S8 = SHEETS = ('Start', 'Shopping list', 'Printed parts', 'Metal parts', 'Options and tools', 'Leftovers and notes', 'Prices', 'Working')


class Stop(Exception):
    pass


def q(sheet, cell):
    return f"'{sheet}'!{cell}" if ' ' in sheet else f'{sheet}!{cell}'


def name_of(s):
    return s.replace('.ca', '')


def roomy(f):
    """the same number format with a little room at the right"""
    f = '@' if f == 'General' else f
    p = [f, f'-{f}', f] if ';' not in f and f != '@' else f.split(';')[:3] if f != '@' else ['General', '-General', 'General']
    return ';'.join(x + PAD for x in p + ['@'])


def plain(t):
    """README text without links and stars, in our words"""
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t or '').replace('**', '').replace('`', '')
    return t.replace('a safety part', 'an important part').strip()


# ---------------------------------------------------------------- texts from README.md
def readme():
    t = open(os.path.join(HERE, 'README.md'), encoding='utf8').read()
    part = lambda head: (re.search(r'^## ' + re.escape(head) + r'\n(.*?)(?=^## |\Z)', t, re.S | re.M) or [None, ''])[1]
    checks = [(plain(a).rstrip('.'), plain(b)) for a, b in re.findall(r'^\d+\. \*\*(.+?)\*\* ?(.*)$', part('Check these before you order'), re.M)]
    dont = []
    for r in re.findall(r'^\| \[(.+?)\]\((.+?)\) \| (.+?) \| (.+?) \|$', part('Do not buy'), re.M):
        dont.append((plain(r[0]), r[1], plain(r[2]), plain(r[3])))
    if not checks or not dont:
        raise Stop('README.md has no list "Check these before you order" or no table "Do not buy"')
    notes, one = {}, r'(?:E|S|SP|MO|CU|K)\d\d'
    for line in re.sub(r'<!-- (\w+) -->.*?<!-- /\1 -->', '', t, flags=re.S).split('\n'):
        m = re.match(rf'\* ({one}(?:(?:, | and | to |, | and the pins ){one})*)(:| )\s*(.+)$', line)
        if not m:
            continue
        ids = []
        for a, b in re.findall(rf'({one})(?: to ({one}))?', m.group(1)):
            k = re.match(r'[A-Z]+', a).group()
            ids += [f'{k}{n:02d}' for n in range(int(a[len(k):]), int((b or a)[len(k):]) + 1)]
        text = plain(m.group(3)) if m.group(2) == ':' else plain(line[2:])
        for i in ids:
            notes.setdefault(i, []).append(text)
    return checks, dont, notes


# ---------------------------------------------------------------- texts of an offer
def short(i, k, o):
    return MB.SHORT.get((i, k)) or re.split(r'\. |;| \(', o['description'] or '')[0]


def pick(i, k, o):
    """what to pick on the page"""
    opt = re.sub(r' \((?:[^() ]+ ){4,}[^()]*\)$', '', o.get('option') or '').rstrip('.')
    d = short(i, k, o)
    if o['supplier'] in MB.MAKER:
        return f"{d[0].upper()}{d[1:]}. {opt}"
    t = '' if o['supplier'] == 'AliExpress' or o['part_number'] in d else o['part_number'] + ', '
    if opt and not opt.startswith('no option') and o['supplier'] in ('AliExpress', 'JLCMC', 'CubeMars', 'West3D'):
        return f'Pick "{opt}". ' + (t or d[:1].upper()) + (d if t else d[1:])
    return t + d if t else d[:1].upper() + d[1:]


def stock(o):
    t = re.split(r';|\. | \(|, no (?:stock|count)|, count| for this|, max|(?<=made to order),', o['stock_text'] or '')[0].replace('In-Stock: ', 'In stock: ')
    return t[:1].upper() + t[1:]


def fee(o):
    """AliExpress delivery: a fee in C$, 'pool' (free from C$10 together) or 'free'"""
    if o['supplier'] != 'AliExpress':
        return None
    t = o.get('shipping_text') or ''
    m = re.match(r'C\$(\d+\.\d\d)', t)
    return float(m.group(1)) if m else 'pool' if re.search(r'over C\$|from C\$|Choice', t) else 'free'


# ---------------------------------------------------------------- the workbook
class Book:
    def __init__(self, J):
        self.J, self.I = J, {d['id']: d for d in J['items']}
        self.checks, self.dont, self.notes = readme()
        self.wb = Workbook()
        self.ws = {s: self.wb.active if s == S1 else self.wb.create_sheet() for s in SHEETS}
        for s, w in self.ws.items():
            w.title = s
        case = {(c['gripper'], c['id']): c for c in J['cost_cases']}
        self.flag = {k: {w: set(case[w, k]['second_choice_used']) for w in MB.SETS} for k in ('cheap', 'cheap_owner')}
        # two loose blocks go with the AliExpress rails, see make_bom.py
        self.rails = self.I['MO04']['qty_rail'] - self.I['MO05']['qty_rail'] if 'MO04' in self.I and 'MO05' in self.I else 0
        self.main = [i for g, _ in MB.GROUPS for i, d in self.I.items() if d['status'] in ('required', 'filament') and d['group'] == g]
        if self.rails:
            self.main.insert(self.main.index('MO04') + 1, 'MO05')
        self.opt = [i for i in self.I if i not in self.main]
        lost = [i for i in self.opt if self.I[i]['status'] not in ('optional', 'tool')]
        if lost:
            raise Stop('these lines belong to no group: ' + ', '.join(lost))
        self.all = self.main + self.opt
        for i in self.all:
            for k in ('primary', 'alternative'):
                o = self.I[i][k]
                if o and o['supplier'] not in MB.ORDER:
                    raise Stop(f"{i}: supplier {o['supplier']} has no delivery rule here")
        self.metal = [i for i in self.all if self.I[i]['primary']['supplier'] == 'JLCCNC']
        self.P = {i: 6 + n for n, i in enumerate(self.all)}                     # rows on Prices and Working
        self.W = {i: 5 + n for n, i in enumerate(self.all)}
        self.M = {i: 5 + n for n, i in enumerate(self.metal)}
        self.row = {}                                                          # rows on Shopping list and on Options and tools
        self.start()
        self.lists()
        self.printed()
        self.metals()
        self.left()
        self.prices()
        self.working()
        for s, w in self.ws.items():
            w.sheet_view.showGridLines = False
            w.sheet_properties.tabColor = ACCENT if s == S1 else SOFT if s in SHEETS[:6] else LINE
            w.page_setup.orientation, w.page_setup.fitToWidth, w.page_setup.fitToHeight = 'landscape', 1, int(s == S1)
            w.sheet_properties.pageSetUpPr.fitToPage = True
        for s, c in ((S1, 'BF'), (S2, 'M'), (S5, 'M'), (S3, 'J'), (S4, 'L'), (S7, 'JS'), (S8, 'N')):
            for k in c:
                for (x,) in self.ws[s][f'{k}4:{k}{self.ws[s].max_row}']:
                    if x.value is not None and x.alignment.horizontal == 'right':
                        x.number_format = roomy(x.number_format)
        self.words()

    # ---- small helpers
    def put(self, s, cell, v, fmt=None, bold=False, color=None, fill=None, size=10, wrap=None, h=None, line=None, link=None, gap=0):
        c = self.ws[s][cell]
        c.value = v
        c.font = Font(name='Arial', size=size, bold=bold, color=ACCENT if link else color or '222222', underline='single' if link else None)
        if isinstance(link, str):
            c.hyperlink = link
            c.font = Font(name='Arial', size=size, color=ACCENT, underline='single')
        if fmt:
            c.number_format = fmt
        if fill:
            c.fill = PatternFill('solid', fgColor=fill)
        c.alignment = Alignment(horizontal=h or ('left' if gap else None), vertical='top', wrap_text=wrap)
        if line:
            c.border = Border(bottom=Side(style='thin', color=line))
        return c

    def widths(self, s, w):
        for n, v in enumerate(w, 1):
            self.ws[s].column_dimensions[col(n)].width = v

    def head(self, s, row, names, right=()):                                 # text right of a number gets a little room
        for n, t in enumerate(names, 1):
            self.put(s, f'{col(n)}{row}', t, bold=True, fill=GREY, wrap=True, h='center' if t in MIDDLE and not (t == 'Ordered' and n in right) else 'right' if n in right else None,
                     gap=int(n not in right and n - 1 in right and t not in MIDDLE))
        self.ws[s].row_dimensions[row].height = 14 * max(math.ceil(len(t) * 1.06 / self.ws[s].column_dimensions[col(n)].width) for n, t in enumerate(names, 1)) + 3

    def title(self, s, t, sub):
        self.put(s, 'A1', t, bold=True, size=16, color=ACCENT)
        self.ws[s].row_dimensions[1].height = 24
        self.put(s, 'A2', sub, color='666666')

    def tall(self, s, row, *cells):
        """row height for wrapped text, (letter, text): Excel does not find it for formulas"""
        n = 1
        for c, t in cells:
            w = self.ws[s].column_dimensions[c].width * 1.05
            n = max(n, sum(max(1, math.ceil((len(x) + 0.3 * sum(k.isupper() for k in x)) / w)) for x in str(t or '').split('\n')))
        self.ws[s].row_dimensions[row].height = 13.2 * n + 3

    def choice(self, s, cells, options):
        v = DataValidation(type='list', formula1='"' + ','.join(options) + '"', allow_blank=True, showErrorMessage=True)
        v.error, v.errorTitle = 'Please take one from the list.', 'Not in the list'
        self.ws[s].add_data_validation(v)
        for c in cells:
            v.add(c)

    def number(self, s, cells, whole):
        v = DataValidation(type='whole' if whole else 'decimal', operator='greaterThanOrEqual', formula1='0', allow_blank=True, showErrorMessage=True)
        v.error, v.errorTitle = 'Please type a number, 0 or more.', 'Not a number'
        self.ws[s].add_data_validation(v)
        for c in cells:
            v.add(c)

    # ---- 1 Start
    def start(self):
        s = S1
        self.widths(s, (33, 22, 15, 15, 14, 11, 44))
        self.put(s, 'A1', 'OLGA: what to buy', bold=True, size=20, color=ACCENT)
        self.ws[s].row_dimensions[1].height = 30
        for n, t in enumerate(('OLGA Link and OLGA Rail are two robot grippers for small robot arms: designed, not built.', 'This file says what to buy for them, where to buy it, and what it costs in Canada.',
                               'Change a yellow cell and every sheet follows. Four steps at the bottom of this page say how to use it.'), 2):
            self.put(s, f'A{n}', t)
        sec = lambda r, t: [self.put(s, f'{col(c)}{r}', t if c == 1 else None, bold=True, size=12, color=ACCENT, line=ACCENT) for c in range(1, 8)] and self.ws[s].row_dimensions.__getitem__(r).__setattr__('height', 20)
        rate = self.J['exchange_rate']
        day = datetime.date.fromisoformat(rate['date'])
        own = lambda i: self.I[i]['primary']
        rows = [('nl', 'OLGA Link, how many', 1, '0', 'Two swinging arms per finger'), ('nr', 'OLGA Rail, how many', 1, '0', 'Two jaws on linear rails'),
                ('mode', 'Which offers', MODES[0], None, '"Cheapest way" takes AliExpress where it saves money and the part is good enough. Worked out for one of each'),
                ('rate', 'C$ for one US$', rate['usd_cad'], '0.0000', f"Bank of Canada, {day.day} {day:%B %Y}"),
                ('MO01', 'I already have: motors', 0, '0', 'pieces'), ('E01', 'I already have: XIAO ESP32-S3', 0, '0', 'pieces'),
                ('K01', 'I already have: PET-CF', 0, '#,##0', f"grams. A new spool has {own('K01')['pack']:,}"), ('K04', 'I already have: TPU', 0, '#,##0', f"grams. A new spool has {own('K04')['pack']:,}")]
        sec(6, 'Your inputs')
        self.inp = {}
        for r, (k, t, v, f, more) in enumerate(rows, 7):
            self.put(s, f'A{r}', t)
            self.put(s, f'B{r}', v, f, bold=True, fill=INPUT, h='right', line=LINE)
            self.put(s, f'C{r}', more, color='666666', gap=1)
            self.inp[k] = f'B{r}'
        self.number(s, [self.inp[k] for k in ('nl', 'nr', 'MO01', 'E01')], True)
        self.number(s, [self.inp[k] for k in ('rate', 'K01', 'K04')], False)
        self.choice(s, [self.inp['mode']], MODES)
        self.NL, self.NR, self.RATE, self.MODE = (q(s, f'${self.inp[k][0]}${self.inp[k][1:]}') for k in ('nl', 'nr', 'rate', 'mode'))
        self.OWN = '+'.join(q(s, f'${self.inp[k][0]}${self.inp[k][1:]}') for k in ('MO01', 'E01', 'K01', 'K04'))
        r0 = 30                                                                # first supplier
        rt = r0 + len(MB.ORDER)
        self.sup = {n: r0 + k for k, n in enumerate(MB.ORDER)}
        sec(16, 'What it costs')
        R = self.inp['rate']
        cost = [('total', 'Total', f'=D{rt}', CAD, 'Parts and the delivery we know. Tax and duty are not in it'), ('usd', 'Total in US$', f'=ROUND(D{rt}/{R},2)', '"US$"#,##0.00', None),
                ('goods', 'Parts', f'=B{rt}', CAD, None), ('dl', 'Delivery', f'=C{rt}', CAD, 'Three shops show it only at checkout, see below'),
                ('low', 'Total with the lowest guess', None, CAD, 'The prices of the metal parts are guesses until you have a quote'), ('high', 'Total with the highest guess', None, CAD, None),
                ('opt', 'Options and tools in the total', None, CAD, 'Pick them on the sheet "Options and tools"'), ('left', 'Lines still to order', f'=E{rt}-F{rt}', '0', 'Tick "Ordered" on the shopping list')]
        self.tot = {}
        for r, (k, t, v, f, more) in enumerate(cost, 17):
            big = k == 'total'
            self.put(s, f'A{r}', t, bold=big, size=14 if big else 10)
            self.put(s, f'B{r}', v, f, bold=big, size=14 if big else 10, h='right', fill=SOFT if big else None)
            self.put(s, f'C{r}', more, color='666666', gap=1)
            self.tot[k] = f'B{r}'
        self.ws[s].row_dimensions[17].height = 21
        sec(r0 - 4, 'Cost by supplier')
        self.put(s, f'A{r0 - 3}', 'In C$. A dash means nothing to buy or nothing ordered yet.', color='666666')
        self.head(s, r0 - 1, ('Supplier', 'Parts', 'Delivery', 'Together', 'Lines to buy', 'Ordered', 'How delivery is counted'), right=(2, 3, 4, 5, 6))
        for n, r in self.sup.items():
            self.put(s, f'A{r}', name_of(n), line=LINE)
            for c, f in zip('BCDEFG', (CAD, CAD.rsplit(';', 1)[0] + ';"free"', CAD, '0;-0;"-"', '0;-0;"-"', None)):
                self.put(s, f'{c}{r}', None, f, h=None if c == 'G' else 'right', line=LINE, color='666666' if c == 'G' else None, gap=int(c == 'G'))
            self.ws[s][f'D{r}'] = f'=SUM(B{r}:C{r})'
        self.put(s, f'A{rt}', 'Total', bold=True)
        for c, f in zip('BCDEF', (CAD, CAD, CAD, '0', '0;-0;"-"')):
            self.put(s, f'{c}{rt}', f'=ROUND(SUM({c}{r0}:{c}{rt - 1}),2)', f, bold=True, h='right')
        r = rt + 2
        sec(r, 'Not in these numbers')
        for t in ('Sales tax and duty.', f"Delivery from {', '.join(CHECKOUT[:-1])} and {CHECKOUT[-1]}. Their pages show it only at checkout.",
                  f"The setup adapter that a new motor needs once ({self.I['MO02']['id']}, US${self.I['MO02']['primary']['price']:.2f}). Pick it on the sheet \"Options and tools\", under Tools.",
                  'All other options and tools, unless you pick them. Small things like tape and paper towels.', 'A second spool of PET-CF for test prints and failed prints.'):
            r += 1
            self.put(s, f'A{r}', t)
        r += 2
        sec(r, 'How to use this file')
        for n, t in enumerate(('Fill in the yellow cells at the top: how many hands you build and what you already have.', 'Read "Check before you order" on the sheet "Leftovers and notes".',
                               'Open the shopping list. The word in the column "Buy from" opens the page, the filter there shows one shop at a time. "Choice" changes one line.',
                               'Tick "Ordered" and "Arrived". Got a new price? Type it on "Prices", or on "Metal parts" for a quote.'), 1):
            r += 1
            self.put(s, f'A{r}', f'{n}.  {t}')
        self.ws[s].freeze_panes = None

    # ---- 2 and 5, the two buying lists
    def lists(self):
        self.widths(S2, (7, 34, 10, 10, 18, 16, 46, 8, 9, 9, 9, 12, 13, 24, 12, 54))
        self.title(S2, 'Shopping list', '"As on Start" follows "Which offers" on the sheet Start. Pick something else to change a single line. Grey lines cost nothing now.')
        self.head(S2, 4, ('ID', 'Part', 'Ordered', 'Arrived', 'Choice', 'Buy from', 'What to pick', 'Pieces needed', 'I already have', 'Pieces in a pack', 'Packs to buy', 'Price on the page', 'Cost in C$', 'Stock when read', 'Date read', 'Good to know'),
                  right=(8, 9, 10, 11, 12, 13))
        r = 5
        names = dict(MB.GROUPS)
        for g in dict.fromkeys(self.I[i]['group'] for i in self.main if i != 'MO05'):
            r = self.band(S2, r, names[g], 16)
            for i in self.main:
                if i == 'MO05' and g == 'drive' or i != 'MO05' and self.I[i]['group'] == g:
                    self.line(S2, r, i)
                    r += 1
        self.end2 = r - 1
        self.widths(S5, (7, 34, 10, 10, 18, 16, 46, 9, 9, 9, 9, 12, 13, 24, 12, 54))
        self.title(S5, 'Options and tools', 'Not needed for a basic build. A number in "How many" puts a line into the total on Start.')
        on2 = [i for i in self.J['options']['camera']['lines'] if i in self.main]
        self.kit = {}
        for r, k, t, more in ((4, 'camera', 'Cameras to add', f"The printed bracket is not in the price. {', '.join(on2)} come on top on the shopping list." if on2 else 'The printed bracket is not in the price.'),
                              (5, 'ur20_ur30_adapter', 'Adapters for UR20 or UR30', 'The price of the disc is a guess.')):
            self.put(S5, f'B{r}', t, bold=True)
            self.put(S5, f'C{r}', 0, '0', bold=True, fill=INPUT, h='right')
            self.put(S5, f'E{r}', more, color='666666')
            self.kit[k] = f'$C${r}'
        self.number(S5, ['C4', 'C5'], True)
        self.toolcost = 6
        self.put(S5, 'B6', 'One of every tool', bold=True)
        self.put(S5, 'E6', 'First choices, without the lines that the parts list marks "as needed", and without drill press and filament dryer: you may have those already. One set does both hands.', color='666666')
        self.put(S5, 'B7', 'Everything only for the tests', bold=True)
        self.put(S5, 'E7', 'First choices, without the load cell. You need the tools, too.', color='666666')
        self.head(S5, 8, ('ID', 'Part', 'Ordered', 'Arrived', 'Choice', 'Buy from', 'What to pick', 'One set needs', 'How many', 'Pieces in a pack', 'Packs to buy', 'Price on the page', 'Cost in C$', 'Stock when read', 'Date read', 'Good to know'),
                  right=(8, 9, 10, 11, 12, 13))
        r = 9
        inkit = lambda k: [i for i in self.J['options'][k]['lines'] if i in self.opt]
        a, b = inkit('camera'), inkit('ur20_ur30_adapter')
        rest = [i for i in self.opt if i not in a + b and i not in SENSOR and self.I[i]['status'] == 'optional']
        for t, ids in (('Camera set', a), ('Adapter for UR20 and UR30', b), ('Angle sensor, for later', [i for i in self.opt if i in SENSOR]), ('Other options', rest),
                       ('Tools', [i for i in self.opt if self.I[i]['group'] == 'tools']), ('Only for the tests', [i for i in self.opt if self.I[i]['group'] == 'tests'])):
            if ids:
                r = self.band(S5, r, t, 16)
            for i in ids:
                self.line(S5, r, i)
                r += 1
        self.end5 = r - 1
        for s, h, e in ((S2, 4, self.end2), (S5, 8, self.end5)):
            w = self.ws[s]
            w.freeze_panes = f'C{h + 1}'
            w.auto_filter.ref = f'A{h}:P{e}'
            w.print_title_rows = f'{h}:{h}'
            f, l = h + 1, e
            grey = Font(color='9A9A9A')
            if s == S2:
                w.conditional_formatting.add(f'A{f}:P{l}', FormulaRule(formula=[f'AND($K{f}=0,ISNUMBER($K{f}))'], font=grey))
            w.conditional_formatting.add(f'E{f}:E{l}', FormulaRule(formula=[f'$E{f}="{ASIS}"'], font=grey))

    def band(self, s, r, t, n):
        for c in range(1, n + 1):
            self.put(s, f'{col(c)}{r}', t if c == 1 else None, bold=True, size=11, color=ACCENT, fill=SOFT)
        self.ws[s].row_dimensions[r].height = 18
        return r + 1

    def line(self, s, r, i):
        d, W, P = self.I[i], self.W[i], self.P[i]
        self.row[i] = (s, r)
        w = lambda c: q(S8, f'{c}{W}')
        o1, o2 = d['primary'], d['alternative'] if i != 'MO05' else None
        two = lambda a, b: f"=IF({w('K')}=2,{q(S7, f'{b}{P}')},{q(S7, f'{a}{P}')})" if o2 else f'={q(S7, f"{a}{P}")}'
        self.put(s, f'A{r}', i, line=LINE)
        self.put(s, f'B{r}', d['name'], wrap=True, line=LINE)
        for c in 'CD':
            self.put(s, f'{c}{r}', False, CHECKBOX, h='center', line=LINE)
        label = ['First choice'] + ([name_of(o2['supplier']) + ' choice'] if o2 else [])
        std = ASIS if s == S2 and o2 else FIRST
        self.put(s, f'E{r}', HAVE if i in MB.IN_THE_BOX else std, fill=INPUT, line=LINE)
        self.choice(s, [f'E{r}'], ([ASIS] if std == ASIS else []) + label + [HAVE])
        self.lab2 = getattr(self, 'lab2', {})
        self.lab2[i] = label[-1] if o2 else None
        self.put(s, f'F{r}', f"=HYPERLINK({two('F', 'O')[1:]},{two('D', 'M')[1:]})", line=LINE, link=True)
        mates = self.mates(i)
        g = two('E', 'N')[1:]
        self.put(s, f'G{r}', f"=IF(AND({w('M')}>0,{w('N')}=0),\"Same pack as {', '.join(mates)}, already counted there. \",\"\")&{g}" if mates else '=' + g, wrap=True, line=LINE)
        if s == S2:
            self.put(s, f'H{r}', f"={w('G')}", '#,##0;-#,##0;"-"', h='right', line=LINE)
            linked = i in self.inp
            self.put(s, f'I{r}', f'={q(S1, self.inp[i])}' if linked else None, '#,##0;-#,##0;"-"', h='right', fill=None if linked else INPUT, line=LINE)
            if not linked:
                self.numbers = getattr(self, 'numbers', {S2: [], S5: []})
                self.numbers[S2].append(f'I{r}')
        else:
            kit = [k for k, v in self.J['options'].items() if i in v['lines']]
            n = MB.AS_NEEDED.get(i) or (self.J['options'][kit[0]]['lines'][i] if kit else max(d['qty_link'], d['qty_rail']) or 1)
            self.put(s, f'H{r}', n, '#,##0', h='right', line=LINE)
            self.put(s, f'I{r}', '=' + '+'.join(f"{self.kit[k]}*{self.J['options'][k]['lines'][i]}" for k in kit) if kit else 0, '#,##0;-#,##0;0', h='right', fill=None if kit else INPUT, line=LINE)
            if not kit:
                self.numbers = getattr(self, 'numbers', {S2: [], S5: []})
                self.numbers[S5].append(f'I{r}')
        self.put(s, f'J{r}', f"={w('L')}", '#,##0', h='right', line=LINE)
        self.put(s, f'K{r}', f"={w('N')}", '#,##0', h='right', bold=True, line=LINE)
        self.put(s, f'L{r}', f"=IF({w('Q')}=\"USD\",\"US$\",\"C$\")&TEXT({w('P')},\"#,##0.00\")", h='right', line=LINE)
        self.put(s, f'M{r}', f"={w('S')}", CAD, h='right', line=LINE)
        self.put(s, f'N{r}', two('K', 'T'), wrap=True, line=LINE, gap=1)
        self.put(s, f'O{r}', two('L', 'U'), 'yyyy-mm-dd', h='center', line=LINE)
        note = [re.sub(r'^Cut two pieces of 64 mm and two of 83 mm\.', f"Cut two pieces of {dict(SP14=64, SP15=83).get(i)} mm for each Rail.", n) for n in self.notes.get(i, [])]
        if d.get('alternative_note'):
            note.append('Keep the first choice: ' + re.sub(r'\bsee (E\d\d)', r'see \1', d['alternative_note']) + '.')
        if i in self.metal:
            note.append('Our guess, no quote yet. See the sheet "Metal parts".')
        if i == 'MO05':
            note = ['Only bought with the AliExpress rails (MO04).']
        if i == 'E03':
            note.append(f"How to order: {d['drawing']}")
        for k, v in self.J['options'].items():
            if s == S2 and i in v['lines']:
                note.append(f"{'A camera' if k == 'camera' else 'An adapter'} adds {v['lines'][i]}.")
        note = ' '.join(note)
        self.put(s, f'P{r}', note, wrap=True, line=LINE, color='555555')
        self.tall(s, r, ('B', d['name']), ('P', note), ('N', stock(o1)), ('G', max((pick(i, k, o) for k, o in ((1, o1), (2, o2)) if o), key=len)))

    def mates(self, i):
        """other lines that come out of the same AliExpress pack"""
        out = []
        for k in ('primary', 'alternative'):
            o = self.I[i][k]
            if o and o['supplier'] != 'JLCCNC':
                out += [j for j in self.all if j != i and any(p and (p['supplier'], p['part_number'], p['option']) == (o['supplier'], o['part_number'], o['option']) for p in (self.I[j]['primary'], self.I[j]['alternative']))]
        return out

    # ---- 3 Printed parts
    def printed(self):
        import csv
        s, P, X = S3, {g: {p['part']: p for p in self.J['printed_parts'][g]} for g in MB.GRIPS}, {}
        for g in MB.GRIPS:
            f = os.path.join(ROOT, 'mechanical', g, 'print', 'parts.csv')
            X[g] = {r['part']: r for r in csv.DictReader(open(f, encoding='utf8'))} if os.path.exists(f) else {}
        rows = []
        for n in dict.fromkeys(p for g in MB.GRIPS for p in P[g]):
            a, b = (P[g].get(n) for g in MB.GRIPS)
            if a and b and abs(a['grams_each'] - b['grams_each']) > 0.15:       # same name, two shapes
                rows += [(f'{n}, Link', n, a, None), (f'{n}, Rail', n, None, b)]
            else:
                rows.append((n, n, a, b))
        rows.sort(key=lambda r: ((r[2] or r[3])['material'], 0 if r[2] and r[3] else 1 if r[2] else 2))
        self.widths(s, (26, 10, 12, 9, 9, 10, 10, 11, 10, 9, 22, 48, 46))
        self.title(s, 'Printed parts', 'Print the fit coupon and all parts before you order metal. Files: STL and 3MF of every part.')
        self.head(s, 4, ('Part', 'Printed', 'Material', 'For one Link', 'For one Rail', 'Pieces to print', 'Grams each', 'Grams together', 'Nozzle in mm', 'Brim in mm', 'Size in mm', 'Hint', 'File in the project'), right=(4, 5, 6, 7, 8, 9, 10))
        r = 5
        for mat in dict.fromkeys((x[2] or x[3])['material'] for x in rows):
            r = self.band(s, r, mat, 13)
            for t, n, a, b in rows:
                p, g = (a, 'link') if a else (b, 'rail')
                if p['material'] != mat:
                    continue
                x = X[g].get(n, {})
                size = ' x '.join(f"{float(x[f'size_{k}_mm']):.0f}" for k in 'xyz') if x.get('size_x_mm') else ''
                hint = {'high': 'Corners may lift. Use the brim, a clean plate and a covered printer.', 'some': 'Corners may lift a little. Use the brim.'}.get(x.get('warp_risk'), '')
                path = f"mechanical/{g}/print/stl/{n.replace(' ', '_')}.stl"
                self.put(s, f'A{r}', t, line=LINE)
                self.put(s, f'B{r}', False, CHECKBOX, h='center', line=LINE)
                self.put(s, f'C{r}', mat, line=LINE)
                self.put(s, f'D{r}', a['pieces'] if a else 0, '0;-0;"-"', h='right', line=LINE)
                self.put(s, f'E{r}', b['pieces'] if b else 0, '0;-0;"-"', h='right', line=LINE)
                self.put(s, f'F{r}', f'=D{r}*{self.NL}+E{r}*{self.NR}', '0;-0;"-"', h='right', bold=True, line=LINE)
                self.put(s, f'G{r}', p['grams_each'], '0.0', h='right', line=LINE)
                self.put(s, f'H{r}', f'=F{r}*G{r}', '#,##0.0;-#,##0.0;"-"', h='right', line=LINE)
                self.put(s, f'I{r}', float(x['nozzle_mm']) if x.get('nozzle_mm') else None, '0.0', h='right', line=LINE)
                self.put(s, f'J{r}', float(x['brim_mm']) if x.get('brim_mm') else None, '0;-0;"-"', h='right', line=LINE)
                self.put(s, f'K{r}', size, line=LINE, gap=1)
                self.put(s, f'L{r}', hint, wrap=True, line=LINE, color='555555')
                self.put(s, f'M{r}', path if os.path.exists(os.path.join(ROOT, path)) else 'not made yet', line=LINE, color='555555')
                self.tall(s, r, ('L', hint))
                r += 1
        end = r - 1
        w = self.ws[s]
        w.auto_filter.ref = f'A4:M{end}'
        w.freeze_panes = 'B5'
        w.print_title_rows = '4:4'
        w.conditional_formatting.add(f'A5:M{end}', FormulaRule(formula=['AND($F5=0,ISNUMBER($F5))'], font=Font(color='9A9A9A')))
        r += 1
        self.head(s, r, ('Filament', '', 'Material', '', '', '', '', 'Parts, grams', 'With extra', 'Spools to buy'), right=(8, 9, 10))
        w.row_dimensions[r].height = 31
        for i, mat in (('K01', 'PET-CF'), ('K04', 'TPU 95A')):
            r += 1
            self.put(s, f'A{r}', self.I[i]['name'], line=LINE)
            self.put(s, f'C{r}', mat, line=LINE)
            self.put(s, f'H{r}', f'=SUMIFS(H5:H{end},C5:C{end},C{r})', '#,##0', h='right', line=LINE)
            self.put(s, f'I{r}', f"={q(S8, f'G{self.W[i]}')}", '#,##0', h='right', line=LINE)
            self.put(s, f'J{r}', f"={q(S8, f'N{self.W[i]}')}", '0', h='right', bold=True, line=LINE)
            for c in 'BDEFG':
                self.put(s, f'{c}{r}', None, line=LINE)
        self.put(s, f'A{r + 1}', '"With extra" is 10 % more for brims, supports and purge, a guess, rounded up for each gripper. Plan a second spool of PET-CF for test prints.', color='666666')
        from_cad = all(p['grams_from'] == 'CAD, solid' for g in MB.GRIPS for p in self.J['printed_parts'][g])
        if from_cad:
            self.put(s, f'A{r + 2}', 'The grams come from the CAD, for solid parts, until the parts are sliced.', color='666666')

    # ---- 4 Metal parts
    def metals(self):
        s = S4
        self.widths(s, (7, 28, 14, 34, 9, 11, 11, 11, 13, 12, 12, 16, 40, 40, 46))
        self.title(s, 'Metal parts made to order', 'These prices are our guesses, not quotes. No shop has seen our files yet. Type a real quote into the yellow column and the total follows.')
        self.head(s, 4, ('ID', 'Part', 'For', 'Material and size', 'Pieces', 'Low, US$ each', 'Likely, US$ each', 'High, US$ each', 'Your quote, US$ each', 'Low, C$', 'Likely, C$', 'High, C$', 'Drawing', 'STEP file', 'What to order'),
                  right=(5, 6, 7, 8, 9, 10, 11, 12))
        for i, r in self.M.items():
            d, o = self.I[i], self.I[i]['primary']
            grips = [g for g in MB.GRIPS if d[f'qty_{g}']]
            low, high = o.get('price_low') or o['price'], o.get('price_high') or o['price']
            f = {k: self.files(d, grips, k) for k in ('pdf', 'step')}
            self.put(s, f'A{r}', i, line=LINE)
            self.put(s, f'B{r}', d['name'], line=LINE, wrap=True)
            self.put(s, f'C{r}', ' and '.join(g.capitalize() for g in grips) or 'option', line=LINE)
            self.put(s, f'D{r}', d['spec'], line=LINE, wrap=True)
            self.put(s, f'E{r}', f"={q(S8, f'N{self.W[i]}')}", '0;-0;"-"', h='right', bold=True, line=LINE)
            for c, v in zip('FGH', (low, o['price'], high)):
                self.put(s, f'{c}{r}', v, '#,##0.00', h='right', line=LINE)
            self.put(s, f'I{r}', None, '#,##0.00', h='right', fill=INPUT, line=LINE)
            for c, v in zip('JKL', 'FGH'):
                self.put(s, f'{c}{r}', f'=IF($I{r}>0,$I{r},{v}{r})*$E{r}*{self.RATE}', CAD, h='right', line=LINE)
            for c, k in (('M', 'pdf'), ('N', 'step')):
                self.put(s, f'{c}{r}', f[k], line=LINE, wrap=True, color='555555', gap=int(c == 'M'))
            what = f"{short(i, 1, o)[0].upper()}{short(i, 1, o)[1:]}. {(o['option'] or '').rstrip('.')}."
            self.put(s, f'O{r}', what, line=LINE, wrap=True, color='555555')
            self.tall(s, r, ('B', d['name']), ('D', d['spec']), ('M', f['pdf']), ('N', f['step']), ('O', what))
        a, b = 5, 4 + len(self.M)
        self.number(s, [f'I{a}:I{b}'], False)
        r = b + 1
        self.put(s, f'B{r}', 'Together, estimate', bold=True)
        for c in 'JKL':
            self.put(s, f'{c}{r}', f'=SUM({c}{a}:{c}{b})', CAD, bold=True, h='right')
        w = self.ws[s]
        w.freeze_panes = 'C5'
        w.print_title_rows = '4:4'
        w.conditional_formatting.add(f'A{a}:O{b}', FormulaRule(formula=[f'$E{a}=0'], font=Font(color='9A9A9A')))
        r += 1
        for t in ('Order nothing here before the plastic parts are printed and fit together.', 'Mark the tight sizes on the 2D drawing, or ream the pin holes at home. JLCCNC promises no tight fits.',
                  'Finish: black anodised. Bead blasting must be picked extra. The Cam Disc gets a hard black layer, the Hub stays bare on its stem.', 'The two Motor Plates are different parts. Give them two names in the order.'):
            r += 1
            self.put(s, f'A{r}', t)

    def files(self, d, grips, kind):
        out = [re.sub(r'\.pdf$', '.' + kind, f) for f in (d.get('drawing') or '').split(', ') if f.startswith('mechanical/')]
        return '\n'.join(out) or 'not made yet'

    # ---- 6 Leftovers and notes
    def left(self):
        s = S6
        self.widths(s, (24, 90, 12, 12, 12))
        self.title(s, 'Leftovers and notes', 'What to look at before you order, what not to buy, and what stays in the packs.')
        r = 4
        self.head(s, r, ('Check before you order', 'Why and how', 'Done'))
        for a, b in self.checks:
            r += 1
            self.put(s, f'A{r}', a, bold=True, wrap=True, line=LINE)
            self.put(s, f'B{r}', b, wrap=True, line=LINE)
            self.put(s, f'C{r}', False, CHECKBOX, h='center', line=LINE)
            self.tall(s, r, ('A', a + '  '), ('B', b))
        r += 3
        self.put(s, f'A{r - 1}', 'Look alike, but do not buy', bold=True, size=12, color=ACCENT)
        self.head(s, r, ('Page', 'Why not'))
        for a, link, b, c in self.dont:
            r += 1
            i = b.split(' ')[0]
            t = f"For {i}, {self.I[i]['name'] if i in self.I else b}: {c[0].lower() + c[1:] if c[:2] != 'R-' else c}"
            self.put(s, f'A{r}', a.replace('.ca', '').replace(' ', '\n', 1) if len(a) > 24 else a, wrap=True, line=LINE, link=link)
            self.put(s, f'B{r}', t, wrap=True, line=LINE)
            self.tall(s, r, ('A', a), ('B', t))
        r += 3
        self.put(s, f'A{r - 1}', 'Left over from the packs', bold=True, size=12, color=ACCENT)
        self.head(s, r, ('ID', 'Part', 'Needed', 'Bought', 'Left over'), right=(3, 4, 5))
        f = r + 1
        for i in self.main:
            d = self.I[i]
            if d['status'] != 'required' or max(o['pack'] * MB.PIECES.get(i, 1) for o in (d['primary'], d['alternative']) if o) < 2:
                continue
            r += 1
            w = lambda c: q(S8, f'{c}{self.W[i]}')
            spare = f"-{w('E')}*(IF({w('C')}>0,{self.NL},0)+IF({w('D')}>0,{self.NR},0))" if i in MB.SPARE else ''
            self.put(s, f'A{r}', i, line=LINE)
            self.put(s, f'B{r}', d['name'], line=LINE)
            self.put(s, f'C{r}', f"={w('G')}{spare}", '#,##0;-#,##0;"-"', h='right', line=LINE)
            self.put(s, f'D{r}', f"={w('M')}*{w('L')}", '#,##0;-#,##0;"-"', h='right', line=LINE)
            self.put(s, f'E{r}', f"=IF(D{r}=0,0,MAX(0,D{r}+{w('H')}-C{r}))", '#,##0;-#,##0;"-"', h='right', bold=True, line=LINE)
        self.ws[s].conditional_formatting.add(f'A{f}:E{r}', FormulaRule(formula=[f'$E{f}=0'], font=Font(color='9A9A9A')))
        self.ws[s].freeze_panes = 'A5'
        self.leftrows = (f, r)

    # ---- 7 Prices
    def prices(self):
        s = S7
        self.widths(s, (7, 32, 34) + (15, 40, 12, 12, 9, 9, 11, 24, 12) + (15, 40, 12, 12, 9, 9, 11, 24, 12))
        self.title(s, 'Prices', 'Both offers for every part, as read on the product pages. Type a new price into a yellow cell and the totals follow.')
        for a, n, t in (('D', 9, 'First choice'), ('M', 9, 'Second choice (mostly AliExpress)')):
            b = col(self.ws[s][a + '1'].column)
            for c in range(self.ws[s][b + '1'].column, self.ws[s][b + '1'].column + n):
                self.put(s, f'{col(c)}4', t if col(c) == a else None, bold=True, size=11, color=ACCENT, fill=SOFT)
        side = ('Supplier', 'What to pick', 'Page', 'Price', 'Money', 'Pieces in a pack', 'AliExpress delivery', 'Stock when read', 'Date read')
        self.head(s, 5, ('ID', 'Part', 'Size and type') + side + side, right=(7, 8, 9, 10, 12, 16, 17, 18, 19, 21))
        for i, r in self.P.items():
            d = self.I[i]
            self.put(s, f'A{r}', i, line=LINE)
            self.put(s, f'B{r}', d['name'], line=LINE, wrap=True)
            self.put(s, f'C{r}', d['spec'], line=LINE, wrap=True, color='555555')
            tall = [('B', d['name']), ('C', d['spec'])]
            for k, key, c0 in ((1, 'primary', 4), (2, 'alternative', 13)):
                o = d[key]
                c = [col(c0 + n) for n in range(9)]
                if not o:
                    self.put(s, f'{c[0]}{r}', 'none', line=LINE, color='9A9A9A')
                    for x in c[1:]:
                        self.put(s, f'{x}{r}', None, line=LINE)
                    continue
                self.put(s, f'{c[0]}{r}', name_of(o['supplier']), line=LINE, gap=int(k == 2))
                self.put(s, f'{c[1]}{r}', pick(i, k, o), line=LINE, wrap=True)
                self.put(s, f'{c[2]}{r}', o['link'], line=LINE, link=True, wrap=False)
                if i in self.M and k == 1:
                    m = self.M[i]
                    self.put(s, f'{c[3]}{r}', f"=IF({q(S4, f'I{m}')}>0,{q(S4, f'I{m}')},{q(S4, f'G{m}')})", USD, h='right', line=LINE)
                else:
                    self.put(s, f'{c[3]}{r}', o['price'], USD if o['currency'] == 'USD' else CAD.replace('0.00', '0.00##'), h='right', fill=INPUT, line=LINE)
                self.put(s, f'{c[4]}{r}', o['currency'], line=LINE, h='right')
                self.put(s, f'{c[5]}{r}', o['pack'] * MB.PIECES.get(i, 1), '#,##0', h='right', line=LINE)
                f = fee(o)
                self.put(s, f'{c[6]}{r}', {'pool': 'from C$10', 'free': 'free', None: None}.get(f, f) if not isinstance(f, float) else f, CAD, h='right', line=LINE)
                self.put(s, f'{c[7]}{r}', stock(o), line=LINE, wrap=True, gap=1)
                self.put(s, f'{c[8]}{r}', datetime.date.fromisoformat(o['date']) if o.get('date') else None, 'yyyy-mm-dd', h='center', line=LINE)
                tall += [(c[1], pick(i, k, o)), (c[7], stock(o))]
            self.tall(s, r, *tall)
        self.number(s, [f'G6:G{max(self.P.values())}', f'P6:P{max(self.P.values())}'], False)
        w = self.ws[s]
        w.freeze_panes = 'C6'
        w.print_title_rows = '5:5'

    # ---- 8 Working
    def working(self):
        s, I = S8, self.I
        self.widths(s, (7, 30) + (9,) * 5 + (9, 17, 13, 9, 9, 9, 9, 16, 10, 8, 11, 12, 11, 11, 11, 9, 11))
        self.title(s, 'Working', 'The formulas behind the other sheets. Nothing to type here.')
        self.head(s, 4, ('ID', 'Part', 'For one Link', 'For one Rail', 'Spares per hand', 'One for both', 'Needed', 'I have', 'Choice', 'Cheaper at AliExpress', 'Used: 1, 2 or 0', 'Pieces in a pack', 'Packs alone', 'Packs to buy', 'Supplier', 'Price', 'Money',
                         'Cost', 'Cost in C$', 'Fee of this page', 'Counts to C$10', 'Fee counted', 'Ordered', 'First choice in C$'), right=[n for n in range(3, 25) if n != 15])
        W, P = self.W, self.P
        nl, nr = self.NL, self.NR
        off = lambda i, k: I[i]['primary' if k == 1 else 'alternative']
        for i, r in W.items():
            d = I[i]
            L, R = self.row[i]
            put = lambda c, v, f='0': self.put(s, f'{c}{r}', v, f, color='444444', h=None if c in 'ABO' else 'right')
            o2 = d['alternative'] if i != 'MO05' else None
            put('A', i), put('B', d['name'])
            one = i in MB.ONE_FOR_BOTH and d['status'] == 'required'
            if L == S2:
                a, b = (0, self.rails) if i == 'MO05' and self.rails else (d['qty_link'], d['qty_rail'])
                put('C', a), put('D', b), put('E', MB.SPARE.get(i, 0)), put('F', 1 if one else 0)
                if one:
                    need = f'MAX(IF({nl}>0,C{r},0),IF({nr}>0,D{r},0))'
                elif i in MB.SPARE:
                    need = f'IF(C{r}>0,(C{r}+E{r})*{nl},0)+IF(D{r}>0,(D{r}+E{r})*{nr},0)'
                else:
                    need = f'C{r}*{nl}+D{r}*{nr}'
                if self.rails and i == 'MO04':                                  # AliExpress: one set for every rail, the other blocks loose
                    need = f'IF(K{r}=2,{self.rails}*{nr},{need})'
                if self.rails and i == 'MO05':
                    d0, r0 = I['MO04']['qty_rail'], W['MO04']
                    self.ws[s][f'D{r}'] = d0 - self.rails
                    need = f'IF(K{r0}=2,D{r}*{nr},0)'
                for k, v in self.J['options'].items():
                    if i in v['lines']:
                        need += f"+{q(S5, self.kit[k])}*{v['lines'][i]}"
                put('G', '=' + need, '#,##0'), put('H', f'={q(L, f"I{R}")}+0', '#,##0')
            else:
                put('G', f'={q(L, f"I{R}")}', '#,##0'), put('H', 0)
            put('I', f'={q(L, f"E{R}")}', None)
            f = {k: tuple(int(i in self.flag[k][w]) for w in ('link', 'rail', 'both')) for k in self.flag}
            by = lambda t: str(t[0]) if len(set(t)) == 1 else f'IF({nr}=0,{t[0]},IF({nl}=0,{t[1]},{t[2]}))'
            put('J', 0 if L == S5 or not o2 or not any(f['cheap'] + f['cheap_owner']) else '=' + (by(f['cheap']) if f['cheap'] == f['cheap_owner'] else f"IF({self.OWN}>0,{by(f['cheap_owner'])},{by(f['cheap'])})"))
            if o2:
                put('K', f'=IF(I{r}="{HAVE}",0,IF(I{r}="{self.lab2[i]}",2,IF(AND(I{r}="{ASIS}",{self.MODE}="{MODES[1]}",J{r}=1),2,1)))')
            else:
                put('K', f'=IF(I{r}="{HAVE}",0,1)')
            two = lambda a, b: f'=IF(K{r}=2,{q(S7, f"{b}{P[i]}")},{q(S7, f"{a}{P[i]}")})' if o2 else f'={q(S7, f"{a}{P[i]}")}'
            put('L', two('I', 'R'), '#,##0')
            put('M', f'=IF(K{r}=0,0,ROUNDUP(MAX(0,G{r}-H{r})/L{r},0))')
            put('N', '=' + self.shared(i, r)), put('O', two('D', 'M'), None)
            put('P', two('G', 'P'), '#,##0.00##'), put('Q', two('H', 'Q'), None)
            put('R', f'=N{r}*P{r}', '#,##0.00'), put('S', f'=IF(Q{r}="USD",R{r}*{self.RATE},R{r})', '#,##0.00')
            ali = any(o and o['supplier'] == 'AliExpress' for o in (d['primary'], o2))
            rule = two('J', 'S')[1:]
            put('T', f'=IF(N{r}=0,0,MAX(0,{rule}))' if ali and any(isinstance(fee(o), float) for o in (d['primary'], o2) if o) else 0, '#,##0.00')
            put('U', f'=IF({rule}="from C$10",S{r},0)' if ali else 0, '#,##0.00')
            put('V', '=' + self.feeonce(i, r) if self.ws[s][f'T{r}'].value else 0, '#,##0.00')
            put('W', f'={q(L, f"C{R}")}', None)
            put('X', f'=IF({q(S7, f"H{P[i]}")}="USD",{q(S7, f"G{P[i]}")}*{self.RATE},{q(S7, f"G{P[i]}")})', '#,##0.00')
        a, b = min(W.values()), max(W.values())
        rng = lambda c: f'{q(S8, f"${c}${a}")}:${c}${b}'
        # ---- delivery rules
        self.r = b + 3
        self.put(s, f'A{self.r}', 'Delivery rules', bold=True, size=12, color=ACCENT)
        D = {}

        def rule(k, t, v, f='0.00'):
            self.r += 1
            self.put(s, f'A{self.r}', t, color='444444')
            self.put(s, f'H{self.r}', v, f, h='right', color='444444')
            D[k] = f'$H${self.r}'
        goods = {n: q(S1, f'$B${x}') for n, x in self.sup.items()}
        for n, x in self.sup.items():
            z = self.ws[S1]
            z[f'B{x}'] = f'=ROUND(SUMIFS({rng("S")},{rng("O")},A{x}),2)'
            z[f'E{x}'] = f'=COUNTIFS({rng("O")},A{x},{rng("N")},">0")'
            z[f'F{x}'] = f'=COUNTIFS({rng("O")},A{x},{rng("N")},">0",{rng("W")},TRUE)'
        rt = self.RATE
        rule('dk_free', 'DigiKey: free from, US$', 100), rule('dk_fee', 'DigiKey: below that, C$', 15)
        rule('ali_free', 'AliExpress: free from, C$ of the items marked "from C$10"', 10)
        rule('ali_pool', 'AliExpress: items marked "from C$10", C$', f'=SUM(U{a}:U{b})')
        rule('ali_top', 'AliExpress: small extras to reach it, C$', f"=IF({D['ali_pool']}>0,MAX(0,{D['ali_free']}-{D['ali_pool']}),0)")
        rule('ali_fee', 'AliExpress: fees of single sellers, C$', f'=SUM(V{a}:V{b})')
        rule('jm', 'JLCMC: one parcel, about US$', 8), rule('jp', 'JLCPCB: one parcel, US$', 1.5)
        rule('cm_own', 'CubeMars: goods, US$', f'=ROUND(SUMIFS(R{a}:R{b},O{a}:O{b},"CubeMars"),2)')
        rule('cm', 'CubeMars: free from US$200, US$20 from US$100, else US$30', f"=IF({D['cm_own']}>=200,0,IF({D['cm_own']}>=100,20,30))")
        self.jlc(D, rule)
        z, x = self.ws[S1], self.sup
        dl = {'DigiKey.ca': (f"IF(B{{0}}>={q(S8, D['dk_free'])}*{rt},0,{q(S8, D['dk_fee'])})", 'IF(C{0}=0,"Free from US$100","C$15 below US$100")'),
              'AliExpress': (f"ROUND({q(S8, D['ali_fee'])}+{q(S8, D['ali_top'])},2)", f"IF({q(S8, D['ali_top'])}>0,\"With small extras to reach C$10, then free\",IF({q(S8, D['ali_fee'])}>0,\"Fees of single sellers, the rest is free\",\"Free from C$10\"))"),
              'JLCMC': (f"ROUND({q(S8, D['jm'])}*{rt},2)", '"About US$8 for one parcel"'), 'JLCPCB': (f"ROUND({q(S8, D['jp'])}*{rt},2)", '"US$1.50, pick the cheap line"'),
              'CubeMars': (f"ROUND({q(S8, D['cm'])}*{rt},2)", 'IF(C{0}=0,"Free from US$200","US$20 from US$100, US$30 below")'),
              'JLCCNC': (f"ROUND({q(S8, D['dl_G'])}*{rt},2)", f"IF({q(S8, D['kind'])}=0,\"One parcel with UPS\",IF({q(S8, D['kind'])}=1,\"One small parcel\",{q(S8, D['kind'])}&\" small parcels below US$99\"))")}
        for n, y in x.items():
            if n in CHECKOUT:
                z[f'C{y}'] = f'=IF(B{y}=0,"-","at checkout")'
                z[f'G{y}'] = f'=IF(B{y}=0,"","Shown only at checkout, not in the total")'
            else:
                z[f'C{y}'] = f'=IF(B{y}=0,"-",{dl[n][0].format(y)})'
                z[f'G{y}'] = f'=IF(B{y}=0,"",{dl[n][1].format(y)})'
        j = x['JLCCNC']
        for k, c, m in (('low', 'F', 'J'), ('high', 'H', 'L')):
            total = f"ROUND({q(S4, f'{m}{5 + len(self.M)}')},2)"
            z[self.tot[k]] = f"=ROUND({self.tot['total']}-D{j}+IF(B{j}=0,0,{total}+ROUND({q(S8, D[f'dl_{c}'])}*{rt},2)),2)"
        o = [W[i] for i in self.opt]
        z[self.tot['opt']] = f"=ROUND(SUM({q(S8, f'S{min(o)}')}:S{max(o)}),2)"
        for g, y in (('tools', self.toolcost), ('tests', self.toolcost + 1)):
            t = [(f'X{W[i]}', MB.packs(i, I[i]['primary'], max(I[i]['qty_link'], I[i]['qty_rail']) or 1)) for i in self.opt if I[i]['group'] == g and i not in MB.AS_NEEDED]
            self.put(S5, f'C{y}', '=' + '+'.join(q(S8, c) + (f'*{n}' if n > 1 else '') for c, n in t), '"C$"#,##0', bold=True, h='right')
        self.ws[s].freeze_panes = 'C5'
        for sh, cells in self.numbers.items():
            self.number(sh, cells, True)
        base = Calc(self.wb).cell(S1, self.tot['total'])                       # what one set really adds, first choices
        for c in self.kit.values():
            c = c.replace('$', '')
            self.ws[S5][f'E{c[1:]}'].value = f"One adds about C${Calc(self.wb, {(S5, c): 1}).cell(S1, self.tot['total']) - base:.0f}. " + self.ws[S5][f'E{c[1:]}'].value

    def group(self, i, k, same):
        o = self.I[i]['primary' if k == 1 else 'alternative']
        return [(j, n) for j in self.all for n, c in ((1, 'primary'), (2, 'alternative')) if self.I[j][c] and not (j == 'MO05' and n == 2) and same(self.I[j][c], o)] if o else []

    def shared(self, i, r):
        """one pack that serves several lines is bought once, by the first of them"""
        if i in self.metal:
            return f'M{r}'
        f = f'M{r}'
        for k in (1, 2):
            G = self.group(i, k, lambda a, b: (a['supplier'], a['part_number'], a['option']) == (b['supplier'], b['part_number'], b['option']))
            if len(G) < 2 or (i, k) not in G:
                continue
            term = lambda j, n: f'IF(K{self.W[j]}={n},M{self.W[j]},0)'
            at = G.index((i, k))
            before, after = [term(*g) for g in G[:at]], [term(*g) for g in G[at + 1:]]
            first = f"MAX({','.join([f'M{r}'] + after)})" if after else f'M{r}'
            f = f"IF(OR(K{r}<>{k},M{r}=0),{f},{f'IF(MAX({chr(44).join(before)})>0,0,{first})' if before else first})"
        return f

    def feeonce(self, i, r):
        """one delivery fee for one AliExpress page, however many lines come from it"""
        f = '0'
        for k in (1, 2):
            o = self.I[i]['primary' if k == 1 else 'alternative']
            if not o or not isinstance(fee(o), float):
                continue
            G = self.group(i, k, lambda a, b: a['supplier'] == b['supplier'] == 'AliExpress' and a['part_number'] == b['part_number'] and isinstance(fee(a), float))
            term = lambda j, n: f'IF(K{self.W[j]}={n},T{self.W[j]},0)'
            at = G.index((i, k))
            before, after = [term(*g) for g in G[:at]], [term(*g) for g in G[at + 1:]]
            first = f"MAX({','.join([f'T{r}'] + after)})" if after else f'T{r}'
            f = f"IF(OR(K{r}<>{k},T{r}=0),{f},{f'IF(MAX({chr(44).join(before)})>0,0,{first})' if before else first})"
        return f

    def jlc(self, D, rule):
        """JLCCNC: by weight up to US$99, above that UPS, or on the cheapest way several parcels below US$99"""
        s, M, W = S8, self.M, self.W
        gram = {}
        for i in M:
            m = re.search(r'([\d.]+) g\b', self.I[i]['spec'])
            if not m:
                raise Stop(f'{i}: no grams in the text "{self.I[i]["spec"]}", they are needed for the delivery from JLCCNC')
            gram[i] = float(m.group(1))
        band = lambda g: f'IF({g}<=100,5.41,IF({g}<=300,8.58,IF({g}<=500,12.1,20.16)))'
        rule('max', 'JLCCNC: small parcel, goods up to US$', 99)
        rule('g', 'JLCCNC: weight of all metal parts, g', '=' + '+'.join(f'{gram[i]}*N{W[i]}' for i in M), '0')
        rule('ups', 'JLCCNC: UPS up to 500 g US$25.68, up to 1 kg US$30.60', f"=IF({D['g']}<=500,25.68,30.6)")
        n = 6                                                                  # six parcels cost more than UPS
        for c, t in (('G', 'likely'), ('F', 'low'), ('H', 'high')):            # columns on Metal parts
            price = {i: f"IF({q(S4, f'$I${M[i]}')}>0,{q(S4, f'$I${M[i]}')},{q(S4, f'${c}${M[i]}')})" for i in M}
            key = {'G': 'price', 'F': 'price_low', 'H': 'price_high'}[c]
            order = sorted(M, key=lambda i: (-(self.I[i]['primary'].get(key) or self.I[i]['primary']['price']), -gram[i]))
            rule(f'own_{c}', f'JLCCNC, {t} price: goods, US$', '=ROUND(' + '+'.join(f'N{W[i]}*{price[i]}' for i in M) + ',2)')
            top = self.r + 1
            self.put(s, f'B{top}', 'Fill small parcels, dearest part first', color='888888')
            for x, h in zip('CDEFGHIJ', ['US$ each', 'pieces'] + [f'parcel {k + 1}' for k in range(n)]):
                self.put(s, f'{x}{top}', h, color='888888', h='right')
            box = 'EFGHIJ'
            for m, i in enumerate(order, 1):
                y = top + m
                self.put(s, f'B{y}', self.I[i]['name'], color='888888')
                self.put(s, f'C{y}', '=' + price[i], '0.00', color='888888', h='right')
                self.put(s, f'D{y}', f'=N{W[i]}', '0', color='888888', h='right')
                for e, x in enumerate(box):
                    used = '+'.join(f'$C{top + v}*{x}{top + v}' for v in range(1, m))
                    left = f'$D{y}' + (f'-SUM($E{y}:{box[e - 1]}{y})' if e else '')
                    self.put(s, f'{x}{y}', f"=IF($D{y}=0,0,MIN({left},INT(({D['max']}{f'-({used})' if used else ''})/$C{y}+0.000001)))", '0;-0;"-"', color='888888', h='right')
            y0, y1 = top + 1, top + len(order)
            self.put(s, f'B{y1 + 1}', 'fee, US$', color='888888')
            for x in box:
                w = '+'.join(f'{gram[i]}*{x}{top + m}' for m, i in enumerate(order, 1))
                self.put(s, f'{x}{y1 + 1}', f'=IF(SUM({x}{y0}:{x}{y1})=0,0,{band(f"({w})")})', '0.00;-0.00;"-"', color='888888', h='right')
            self.r = y1 + 1
            fit = f'SUM(E{y0}:J{y1})=SUM(D{y0}:D{y1})'
            cheap = f'SUM(E{y1 + 1}:J{y1 + 1})'
            rule(f'split_{c}', f'JLCCNC, {t} price: several small parcels (cheapest way only), US$', f'=IF(AND({self.MODE}="{MODES[1]}",{fit}),{cheap},999)')
            rule(f'dl_{c}', f'JLCCNC, {t} price: delivery, US$', f"=IF({D[f'own_{c}']}<={D['max']},{band(D['g'])},MIN({D['ups']},{D[f'split_{c}']}))")
            if c == 'G':
                rule('kind', 'JLCCNC: 0 = UPS, else how many small parcels', f"=IF({D['own_G']}<={D['max']},1,IF({D['split_G']}<{D['ups']},COUNTIF(E{y1 + 1}:J{y1 + 1},\">0\"),0))", '0')

    # ---- words we do not use
    def words(self):
        for w in self.ws.values():
            for row in w.iter_rows():
                for c in row:
                    if isinstance(c.value, str):
                        t = c.value
                        for bad in ('\u2014', '\u2013'):
                            t = t.replace(f' {bad} ', ', ').replace(bad, '-')
                        if t != c.value:
                            c.value = t
                        if re.search(r'\bsafe', t, re.I) and not t.startswith('http'):
                            raise Stop(f'{w.title} {c.coordinate}: the word "safe" is in this text: {t[:120]}')


# ---------------------------------------------------------------- works out the formulas, only what this workbook uses
class Calc:
    TOK = re.compile(r'\s*(?:(?P<s>"(?:[^"]|"")*")|(?P<n>\d+\.?\d*)|(?P<r>(?:(?:\'[^\']+\'|[A-Za-z]\w*)!)?\$?[A-Z]{1,2}\$?\d+(?::\$?[A-Z]{1,2}\$?\d+)?)|(?P<f>[A-Z]+)(?=\()|(?P<b>TRUE|FALSE)|(?P<o><>|<=|>=|[-+*/&=<>(),]))')

    def __init__(self, wb, change=()):
        self.v = {w.title: {c.coordinate: c.value for row in w.iter_rows() for c in row if c.value is not None} for w in wb.worksheets}
        for (s, c), x in dict(change).items():
            self.v[s][c] = x
        self.done, self.trees = {}, {}

    def cell(self, s, c):
        if (s, c) not in self.done:
            x = self.v[s].get(c)
            if isinstance(x, str) and x.startswith('='):
                self.done[s, c] = None                                         # a loop would read this
                t, self.t, self.p = self.TOK, [], 0
                pos, src, toks = 1, x, []
                while pos < len(src):
                    m = t.match(src, pos)
                    if not m:
                        raise Stop(f'{s} {c}: formula not understood at {src[pos:pos + 30]}')
                    toks.append((m.lastgroup, m.group(m.lastgroup)))
                    pos = m.end()
                tree, end = self.expr(toks, 0, 0)
                if end != len(toks):
                    raise Stop(f'{s} {c}: formula has more than one end: {x[:200]}')
                x = self.run(tree, s)
            self.done[s, c] = x
        return self.done[s, c]

    RANK = {'=': 1, '<>': 1, '<': 1, '>': 1, '<=': 1, '>=': 1, '&': 2, '+': 3, '-': 3, '*': 4, '/': 4}

    def expr(self, t, p, rank):
        k, x = t[p]
        if k == 's':
            a, p = ('v', x[1:-1].replace('""', '"')), p + 1
        elif k == 'n':
            a, p = ('v', float(x) if '.' in x else int(x)), p + 1
        elif k == 'b':
            a, p = ('v', x == 'TRUE'), p + 1
        elif k == 'r':
            a, p = ('r', x), p + 1
        elif k == 'f':
            args, p = [], p + 2
            while t[p][1] != ')':
                y, p = self.expr(t, p, 0)
                args.append(y)
                p += t[p][1] == ','
            a, p = ('f', x, args), p + 1
        elif x == '(':
            a, p = self.expr(t, p + 1, 0)
            p += 1
        elif x == '-':
            y, p = self.expr(t, p + 1, 5)
            a = ('o', '-', ('v', 0), y)
        while p < len(t) and t[p][0] == 'o' and self.RANK.get(t[p][1], 0) > rank:
            o = t[p][1]
            y, p = self.expr(t, p + 1, self.RANK[o])
            a = ('o', o, a, y)
        return a, p

    def ref(self, x, s):
        if '!' in x:
            s, x = x.rsplit('!', 1)
            s = s.strip("'")
        x = x.replace('$', '')
        if ':' not in x:
            return [self.cell(s, x)]
        a, b = (re.match(r'([A-Z]+)(\d+)', y).groups() for y in x.split(':'))
        n = lambda c: sum((ord(h) - 64) * 26 ** k for k, h in enumerate(reversed(c)))
        return [self.cell(s, f'{col(c)}{r}') for r in range(int(a[1]), int(b[1]) + 1) for c in range(n(a[0]), n(b[0]) + 1)]

    def run(self, t, s):
        if t[0] == 'v':
            return t[1]
        if t[0] == 'r':
            x = self.ref(t[1], s)
            return x[0] if ':' not in t[1] else x
        if t[0] == 'o':
            a, b = self.run(t[2], s), self.run(t[3], s)
            o = t[1]
            if o == '&':
                return ''.join('' if x is None else f'{x:g}' if isinstance(x, (int, float)) else x for x in (a, b))
            if o in ('=', '<>'):
                if a is None or b is None:
                    a, b = (('' if isinstance(y, str) else 0) if x is None else x for x, y in ((a, b), (b, a)))
                return ((a.lower() if isinstance(a, str) else a) == (b.lower() if isinstance(b, str) else b)) == (o == '=')
            a, b = a or 0, b or 0
            if isinstance(a, str) or isinstance(b, str):
                raise Stop(f'number expected: {t}')
            return {'+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: a / b, '<': lambda: a < b, '>': lambda: a > b, '<=': lambda: a <= b, '>=': lambda: a >= b}[o]()
        f, A = t[1], t[2]
        if f == 'IF':
            return self.run(A[1], s) if self.run(A[0], s) else self.run(A[2], s)
        x = [self.run(a, s) for a in A]
        if f in ('SUMIFS', 'COUNTIFS', 'COUNTIF'):
            add, crit = (x[0], x[1:]) if f == 'SUMIFS' else (None, x)
            hit = [all(self.fits(crit[k][n], crit[k + 1]) for k in range(0, len(crit), 2)) for n in range(len(crit[0]))]
            return sum((add[n] or 0) if add else 1 for n, h in enumerate(hit) if h)
        rounded = lambda v, n, up: math.copysign((math.ceil if up else math.floor)(abs(v) * 10 ** n + (-1e-9 if up else 0.5 + 1e-9)) / 10 ** n, v) if v else 0
        flat = [z for y in x for z in (y if isinstance(y, list) else [y]) if isinstance(z, (int, float)) and not isinstance(z, bool)]
        return {'SUM': lambda: sum(flat), 'MAX': lambda: max(flat, default=0), 'MIN': lambda: min(flat, default=0), 'AND': lambda: all(x), 'OR': lambda: any(x), 'INT': lambda: math.floor(x[0]),
                'ROUND': lambda: rounded(x[0], x[1], False), 'ROUNDUP': lambda: rounded(x[0], x[1], True), 'HYPERLINK': lambda: x[1], 'TEXT': lambda: f'{rounded(x[0], 2, False):,.2f}',
                'ISNUMBER': lambda: isinstance(x[0], (int, float))}[f]()

    def fits(self, v, c):
        if isinstance(c, str) and c.startswith('>'):
            return isinstance(v, (int, float)) and v > float(c[1:])
        return (v.lower() if isinstance(v, str) else v) == (c.lower() if isinstance(c, str) else c) and type(v) is type(c)


def cases(B):
    """the inputs for every cost case of olga.json"""
    for c in B.J['cost_cases']:
        x = {(S1, B.inp['nl']): int(c['gripper'] != 'rail'), (S1, B.inp['nr']): int(c['gripper'] != 'link'), (S1, B.inp['mode']): MODES['cheap' in c['id']]}
        if 'owner' in c['id']:
            x.update({(S1, B.inp['MO01']): MB.OWNED['MO01'], (S1, B.inp['E01']): 2, (S1, B.inp['K01']): 3000, (S1, B.inp['K04']): 1000})
        yield c, x


def test(B):
    bad = 0
    print(f"{'case':18}{'olga.json':>12}{'workbook':>12}{'low':>20}{'high':>22}")
    for c, x in cases(B):
        C = Calc(B.wb, x)
        g = {k: C.cell(S1, v) for k, v in B.tot.items()}
        say = []
        for n, r in B.sup.items():
            a, d = c['suppliers'].get(n) or dict(goods=0, delivery=0), C.cell(S1, f'C{r}')
            d = 0 if d == '-' else d
            if abs(C.cell(S1, f'B{r}') - a['goods']) > 0.004:
                say.append(f"{n} goods {C.cell(S1, f'B{r}'):.2f}, olga.json {a['goods']:.2f}")
            if (None if isinstance(d, str) else round(d, 2)) != a['delivery']:
                say.append(f"{n} delivery {d}, olga.json {a['delivery']}")
        if abs(g['total'] - c['total_cad']) > 0.004 or abs(g['usd'] - c['total_usd']) > 0.011:
            say.append('the total differs')
        bad += bool(say)
        lh = [f"{g[k]:.2f}" + ('' if abs(g[k] - c[f'total_cad_metal_{k}']) < 0.004 else f" (json {c[f'total_cad_metal_{k}']:.2f})") for k in ('low', 'high')]
        print(f"{c['gripper'] + ' ' + c['id']:18}{c['total_cad']:12.2f}{g['total']:12.2f}{lh[0]:>20}{lh[1]:>22}  {'DIFFERS: ' + '; '.join(say) if say else 'same'}")
    C = Calc(B.wb)
    for row in B.J['leftovers']:
        for r in range(B.leftrows[0], B.leftrows[1] + 1):
            if B.ws[S6][f'A{r}'].value == row['id'] and 'both' in row and (C.cell(S6, f'C{r}'), C.cell(S6, f'E{r}')) != (row['both']['needed'], row['both']['left']):
                bad += 1
                print(f"leftovers {row['id']}: needed {C.cell(S6, f'C{r}')}, left {C.cell(S6, f'E{r}')}, olga.json {row['both']}")
    return bad


# ---------------------------------------------------------------- file
def finish(B):
    """openpyxl can not write tick boxes and results of formulas, so both go into the file here"""
    B.wb.properties.creator, B.wb.properties.title = 'OLGA project', B.J['title']
    B.wb.calculation.fullCalcOnLoad = True
    raw = io.BytesIO()
    B.wb.save(raw)
    C = Calc(B.wb)
    day = B.J['date'] + 'T12:00:00Z'
    out = io.BytesIO()
    with zipfile.ZipFile(raw) as zi, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
        def add(n, data):
            zo.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
        for n in zi.namelist():
            t = zi.read(n)
            m = re.fullmatch(r'xl/worksheets/sheet(\d+)\.xml', n)
            if m:
                s = SHEETS[int(m.group(1)) - 1]

                def value(k):
                    v = C.cell(s, k.group(1))
                    if isinstance(v, datetime.date):
                        v = (v - datetime.date(1899, 12, 30)).days
                    kind, v = ('b', int(v)) if isinstance(v, bool) else ('n', v or 0) if not isinstance(v, str) else ('str', v.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
                    return f'<c r="{k.group(1)}"{k.group(2) or ""} t="{kind}"><f>{k.group(3)}</f><v>{v}</v></c>'
                t = re.sub(r'<c r="([A-Z]+\d+)"( s="\d+")?(?: t="\w+")?><f>(.*?)</f><v ?/?>(?:</v>)?</c>', value, t.decode('utf8')).encode('utf8')
            elif n == 'xl/styles.xml':
                t = t.decode('utf8')
                k = re.search(r'<numFmt [^>]*?numFmtId="(\d+)"[^>]*checkbox[^>]*/>|<numFmt [^>]*checkbox[^>]*numFmtId="(\d+)"[^>]*/>', t)
                k = k.group(1) or k.group(2)
                ext = ('<extLst><ext xmlns:xfpb="http://schemas.microsoft.com/office/spreadsheetml/2022/featurepropertybag" uri="{C7286773-470A-42A8-94C5-96B5CB345126}"><xfpb:xfComplement i="0"/></ext></extLst>')
                a, b = t.index('<cellXfs'), t.index('</cellXfs>')
                xf = re.sub(rf'<xf numFmtId="{k}"((?:(?!</xf>|/>).)*?)(?:/>|>(.*?)</xf>)', lambda y: f'<xf numFmtId="0"{y.group(1)}>{y.group(2) or ""}{ext}</xf>', t[a:b], flags=re.S)
                t = (t[:a] + xf + t[b:]).encode('utf8')
            elif n == '[Content_Types].xml':
                t = t.replace(b'</Types>', b'<Override PartName="/xl/featurePropertyBag/featurePropertyBag.xml" ContentType="application/vnd.ms-excel.featurepropertybag+xml"/></Types>')
            elif n == 'xl/_rels/workbook.xml.rels':
                t = t.replace(b'</Relationships>', b'<Relationship Id="rIdBag" Type="http://schemas.microsoft.com/office/2022/11/relationships/FeaturePropertyBag" Target="featurePropertyBag/featurePropertyBag.xml"/></Relationships>')
            elif n == 'docProps/core.xml':
                t = re.sub(rb'(<dcterms:(created|modified)[^>]*>)[^<]*', lambda y: y.group(1) + day.encode(), t)
            add(n, t)
        add('xl/featurePropertyBag/featurePropertyBag.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<FeaturePropertyBags xmlns="http://schemas.microsoft.com/office/spreadsheetml/2022/featurepropertybag"><bag type="Checkbox"/>'
            '<bag type="XFControls"><bagId k="CellControl">0</bagId></bag><bag type="XFComplement"><bagId k="XFControls">1</bagId></bag><bag type="XFComplements" extRef="XFComplementsMapperExtRef"><a k="MappedFeaturePropertyBags"><bagId>2</bagId></a></bag></FeaturePropertyBags>')
    return out.getvalue()


def boxes(B):
    """the cells that need a tick box, as edits for the online spreadsheet: its import drops them"""
    out = []
    for w in B.wb.worksheets:
        runs = []
        for column in w.iter_cols():
            for c in column:
                if c.number_format == CHECKBOX:
                    if runs and runs[-1][0] == c.column_letter and runs[-1][2] == c.row - 1:
                        runs[-1][2] = c.row
                    else:
                        runs.append([c.column_letter, c.row, c.row])
        if runs:
            out.append({'kind': 'formatCells', 'sheet': w.title, 'ranges': [f'{x}{a}:{x}{b}' for x, a, b in runs], 'format': {'cellControl': {'kind': 'checkbox'}}})
    return out


def refresh(B):
    """all edits for the online spreadsheet: first the renames, then the import of the new file, then the rest"""
    old = [f'old {s}' for s in SHEETS]
    return [dict(kind='renameSheet', sheet=s, name=o) for s, o in zip(SHEETS, old)], boxes(B) + [dict(kind='deleteSheet', sheet=o) for o in old]


def main(check):
    J = json.load(open(os.path.join(HERE, 'olga.json'), encoding='utf8'))
    B = Book(J)
    bad = test(B)
    data = finish(B)
    n = sum(isinstance(c.value, str) and c.value.startswith('=') for w in B.wb.worksheets for r in w.iter_rows() for c in r)
    print(f"{len(B.main)} lines on the shopping list, {len(B.opt)} options and tools, {n} formulas")
    if '--boxes' in sys.argv:
        for t, e in zip(('edits before the import:', 'edits after the import:'), refresh(B)):
            print(t, json.dumps(e), sep='\n')
    if check:
        print('nothing written')
    else:
        open(OUT, 'wb').write(data)
        print('written:', os.path.relpath(OUT, ROOT))
    if bad:
        print(f'{bad} differences to olga.json, see above. The delivery rules on the sheet "Working" must follow make_bom.py')
    return 1 if bad else 0


if __name__ == '__main__':
    try:
        sys.exit(main('--check' in sys.argv))
    except (Stop, PermissionError) as e:
        print('STOP:', e, '(is the workbook open in Excel?)' if isinstance(e, PermissionError) else '')
        sys.exit(2)
