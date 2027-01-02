"""Makes OLGA_bill_of_materials.xlsx, the lists for Excel, from olga.json. The sheet "All three" is one of each hand in one order.

    python bom/make_sheet.py            write the file and test it
    python bom/make_sheet.py --check    write nothing, say if the file is out of date (exit code 1)

Run it after make_bom.py. It needs openpyxl, no CAD.
The test opens the finished file, adds up every sheet and compares the sum with olga.json. A new file has no ticks, so note yours first.
"""
import datetime
import io
import json
import os
import re
import sys
import zipfile

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'OLGA_bill_of_materials.xlsx')
PAGE = 'https://github.com/hronkrobotics/Cobot_Gripper/blob/main/bom/'
SHEETS = {'link': 'OLGA Link', 'rail': 'OLGA Rail', 'iris': 'OLGA Iris', 'board': 'Board', 'tools': 'Tools', 'three': 'All three'}
MAKE = sorted(SHEETS, key=lambda k: k != 'board')      # the hands need the row of the board total, so the board comes first
UNDER = {k: 'Metal prices are estimates, tax and some delivery come on top.' for k in ('link', 'rail', 'iris')} | {'board': 'Already counted in every hand. Tax comes on top.',
         'tools': 'You need these once, for all hands. Tax and some delivery come on top.', 'three': 'One of each hand in one order, boards too, no tools. Metal prices are estimates, tax and some delivery come on top.'}
HEAD = [('Got it', 8), ('Part', 66), ('You need', 11), ('You pay (C$)', 14), ('Buy here', 17), ('Or here', 17)]
TOP = 3                                              # row of the header
GRAY, DARK, BLUE = '8A8A8A', '333333', '1F5FA8'
LINE = Side(style='thin', color='D9D9D9')
BOX = Border(*[Side(style='thin', color='A6A6A6')] * 4)
CAD = '#,##0.00'


def plain(t):
    return re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t).replace('**', '')


def to(cell, link, inside=None):
    cell.hyperlink = Hyperlink(ref=cell.coordinate, location=inside) if inside else link
    cell.font = Font(color=BLUE, underline='single')


def sheet(w, L, key, last):
    """one list on one sheet, returns the row of its total"""
    G = L[key]['groups']
    w['B1'], w['B1'].font = L[key]['title'], Font(size=16, bold=True, color=DARK)
    w['B2'], w['B2'].font = 'CAD and design complete, initial prototyping underway. ' + UNDER[key], Font(color=GRAY)
    for c, (name, wide) in enumerate(HEAD, 1):
        q = w.cell(TOP, c, name)
        q.font, q.fill, q.border = Font(bold=True, color='FFFFFF'), PatternFill('solid', fgColor='4A4A4A'), Border(bottom=LINE)
        q.alignment = Alignment(horizontal='center' if c == 1 else 'right' if c in (3, 4) else 'left', vertical='center', indent=1 if c == 5 else 0)
        w.column_dimensions[q.column_letter].width = wide
    w.row_dimensions[TOP].height = 22
    n = TOP
    for g in G:
        n += 1
        w.cell(n, 2, plain(g['name']) + (', order these last, when the printed trial fits' if g['name'] == 'Metal parts' else ''))
        for c in range(1, len(HEAD) + 1):
            w.cell(n, c).fill, w.cell(n, c).font = PatternFill('solid', fgColor='EFEFEF'), Font(bold=True, color=DARK)
        for r in g['rows']:
            n += 1
            w.cell(n, 2, r['part'] + (f"\n{plain(r['note'])}" if r['note'] else ''))
            if r['note']:
                w.row_dimensions[n].height = 31
            m = re.fullmatch(r'(\d+) g', str(r['need']))
            w.cell(n, 3, int(m[1]) if m else r['need'] or None).number_format = '0" g"' if m else '0'
            w.cell(n, 4, f"=Board!D{last['board']}" if r['id'] == 'board' else r['pay']).number_format = CAD
            for c, k in ((5, 'buy_here'), (6, 'or_here')):
                q = w.cell(n, c, r[k]['shop'] if r[k] else '-' if r['id'] != 'delivery' else None)
                if r[k]:
                    to(q, r[k]['link'], "'Board'!A1" if r['id'] == 'board' else None)
                    q.value = 'see Board' if r['id'] == 'board' else r[k]['shop']
            for c in range(1, len(HEAD) + 1):
                w.cell(n, c).alignment = Alignment(horizontal='center' if c == 1 else 'right' if c in (3, 4) else 'left', vertical='center', wrap_text=c == 2, indent=1 if c == 5 else 0)
                w.cell(n, c).border = Border(bottom=LINE)
            if r['id'] != 'delivery':
                w.cell(n, 1).border = BOX
    end = n
    n += 1
    w.cell(n, 2, 'Total')
    w.cell(n, 4, f'=SUM(D{TOP + 1}:D{end})').number_format = CAD
    for c in range(1, len(HEAD) + 1):
        w.cell(n, c).font, w.cell(n, c).border = Font(bold=True, size=12, color=DARK), Border(top=Side(style='medium', color='4A4A4A'))
    w.row_dimensions[n].height = 22
    w.cell(n + 2, 2, 'Which size to pick on the AliExpress and JLCMC pages')
    to(w.cell(n + 2, 2), PAGE + 'details.md#what-to-pick-on-the-page')
    tick = DataValidation(type='list', formula1='"x"', allow_blank=True, showErrorMessage=False)
    w.add_data_validation(tick)
    tick.add(f'A{TOP + 1}:A{end}')
    w.conditional_formatting.add(f'A{TOP + 1}:F{end}', FormulaRule(formula=[f'AND($A{TOP + 1}<>"",$C{TOP + 1}<>"")'], font=Font(color='B0B0B0')))      # a row that is done turns gray
    w.freeze_panes = f'C{TOP + 1}'
    w.sheet_view.showGridLines = False
    w.page_setup.orientation, w.page_setup.fitToWidth, w.page_setup.fitToHeight = 'landscape', 1, 0
    w.sheet_properties.pageSetUpPr.fitToPage = True
    w.print_title_rows = f'{TOP}:{TOP}'
    return n


def book(J):
    """the finished file as bytes, the same bytes for the same olga.json"""
    L, wb, last = J['lists'], Workbook(), {}
    wb.remove(wb.active)
    W = {k: wb.create_sheet(n) for k, n in SHEETS.items()}
    for k in MAKE:
        last[k] = sheet(W[k], L, k, last)
    day = datetime.datetime.fromisoformat(J['date'])
    wb.properties.creator, wb.properties.title, wb.properties.created = 'Haroon Khalid', 'OLGA parts lists', day
    wb.calculation.fullCalcOnLoad = True
    raw, out = io.BytesIO(), io.BytesIO()
    wb.save(raw)
    result = {f'xl/worksheets/sheet{n}.xml': k for n, k in enumerate(SHEETS, 1)}
    with zipfile.ZipFile(raw) as a, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as b:
        for f in a.namelist():
            d = a.read(f)
            if f in result:                                           # write the results beside the formulas, so that a preview shows them too
                s = d.decode('utf8')
                for formula, v in ((f"Board!D{last['board']}", L['board']['total']), (f'SUM(D{TOP + 1}:D{last[result[f]] - 1})', L[result[f]]['total'])):
                    s = re.sub(rf'<f>{re.escape(formula)}</f><v ?/?>(</v>)?', f'<f>{formula}</f><v>{v}</v>', s)
                d = s.encode('utf8')
            if f == 'docProps/core.xml':
                d = re.sub(rb'(<dcterms:modified[^>]*>)[^<]*', rb'\g<1>' + day.strftime('%Y-%m-%dT%H:%M:%SZ').encode(), d)
            i = zipfile.ZipInfo(f, day.timetuple()[:6])
            i.compress_type = zipfile.ZIP_DEFLATED
            b.writestr(i, d)
    return out.getvalue()


def test(data, J):
    """open the file again and add it up by hand"""
    bad, wb, shown = [], load_workbook(io.BytesIO(data)), load_workbook(io.BytesIO(data), data_only=True)
    if wb.sheetnames != list(SHEETS.values()):
        bad.append(f'sheets: {wb.sheetnames}')
    sums = {}
    for k in MAKE:
        w = wb[SHEETS[k]]
        total = next(r for r in range(TOP + 1, w.max_row + 1) if w.cell(r, 2).value == 'Total')
        a, b = map(int, re.fullmatch(r'=SUM\(D(\d+):D(\d+)\)', w.cell(total, 4).value).groups())
        v = [w.cell(r, 4).value for r in range(a, b + 1)]
        sums[k] = round(sum(sums['board'] if isinstance(q, str) else q for q in v if q is not None), 2)
        links = [w.cell(r, c).hyperlink for r in range(a, b + 1) for c in (5, 6) if w.cell(r, c).value not in (None, '-')]
        good = sum(bool(q and (str(q.target).startswith('https://') or q.location)) for q in links)
        if (a, b) != (TOP + 1, total - 1) or sums[k] != J['lists'][k]['total'] or shown[SHEETS[k]].cell(total, 4).value != sums[k]:
            bad.append(f"{SHEETS[k]}: {sums[k]}, olga.json has {J['lists'][k]['total']}")
        if good != len(links):
            bad.append(f'{SHEETS[k]}: {len(links) - good} shops without a link')
        print(f"{SHEETS[k]:10} C${sums[k]:9,.2f}   {sum(q is not None for q in v)} lines, {good} links")
    return bad


def main(check):
    J = json.load(open(os.path.join(HERE, 'olga.json'), encoding='utf8'))
    data = book(J)
    bad = test(data, J)
    old = open(OUT, 'rb').read() if os.path.exists(OUT) else b''
    if check:
        bad += ['the file is out of date, run python bom/make_sheet.py'] if old != data else []
    elif not bad:
        open(OUT, 'wb').write(data)
        print('written:', os.path.basename(OUT))
    for t in bad:
        print('WRONG:', t)
    return 1 if bad else 0


if __name__ == '__main__':
    try:
        sys.exit(main('--check' in sys.argv))
    except PermissionError as e:
        print('STOP:', e, '(is the file open in Excel?)')
        sys.exit(2)
