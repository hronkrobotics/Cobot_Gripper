"""Everything you buy for one OLGA Iris, as one page.

    python mechanical/iris/buy_list.py

Takes the parts that Iris shares with OLGA Rail from bom/olga.json, adds the new ones from the table below and writes bom/OLGA_IRIS.md.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
J = json.loads((ROOT / 'bom/olga.json').read_text(encoding='utf8'))
FX = J['exchange_rate']['usd_cad']
RAIL = {r['id']: r for g in J['lists']['rail']['groups'] for r in g['rows']}
GRAMS = {'K01': 588, 'K04': 29}                                                      # from print/PLATES.md
JLC_TURNED, JLC_SHEET = 'https://jlccnc.com/cnc-machining-quote', 'https://jlccnc.com/sheet-metal-quote'


def old(i, need=None):
    """a part of OLGA Rail, with the number that Iris needs"""
    r = RAIL[i]
    if need is not None and isinstance(r['need'], int) and need > r['need']:
        raise SystemExit(f'{i}: Iris needs more than Rail, look at the packs')
    return dict(part=r['part'], note=r['note'], need=f'{GRAMS[i]} g' if i in GRAMS else need or r['need'], pay=r['pay'], a=r['buy_here'] and (r['buy_here']['shop'], r['buy_here']['link'], ''), b=r['or_here'] and (r['or_here']['shop'], r['or_here']['link'], ''))


def new(part, need, usd, a, b=None, note=''):
    return dict(part=part, note=note, need=need, pay=round(usd * FX, 2), a=a + ('',) * (3 - len(a)), b=b and b + ('',) * (3 - len(b)))


MC, LOOK = 'McMaster-Carr', 'look first'
GROUPS = [
    ('**Motor**', [old('MO01'), old('MO02')]),
    ('**Metal parts**: order these last, when your printed parts fit', [
        old('CU01'),
        new('Hub, turned, [drawing](../mechanical/iris/drawings/hub.pdf) and [STEP](../mechanical/iris/drawings/hub.step)', 1, 30, ('JLCCNC', JLC_TURNED)),
        new('Motor Plate, 3 mm, [drawing](../mechanical/iris/drawings/motor_plate.pdf) and [DXF](../mechanical/iris/drawings/motor_plate.dxf)', 1, 12, ('JLCCNC', JLC_SHEET), note='Not the plate of OLGA Link or OLGA Rail'),
        old('CU10')]),
    ('**Gear, bearings and springs**', [
        new('Gear, module 1.5, 18 teeth, 15 wide, bore 12 H7', 1, 4.13, ('JLCMC', 'https://jlcmc.com/product/s/C02/CCLE/standard-spur-gear-pressure-angle-20-module-1.5'), ('KHK SS1.5-18', 'https://catalog.khkgears.us/item/spur-gears/spur-gears-ss/ss1-5-18', 'bore it out to 12 H7'), 'Number CCLE-C2E1-CJ-1.5-18-B15-A-P12'),
        new('Torsion spring, 24.6 mm outside, wire 1.93', 3, 2.87 * 3, ('Acxess Spring', 'https://www.acxesspring.com/pt076-970-8200-mw-rh-0750-n-in.html'), (MC, 'https://www.mcmaster.com/9271K581/', 'needs posts of 13.4 mm in the body'), 'Wound to the right, free angle 72 degrees'),
        new('Ball bearing 6805-2RS, 25 x 37 x 7', 3, 12.47 * 3, (MC, 'https://www.mcmaster.com/5972K158/'), ('Bearings Canada', 'https://bearingscanada.com/products/6805-2rs-sealed-bearing-25x37x7', LOOK)),
        new('Ball bearing 6802-2RS, 15 x 24 x 5', 3, 8.57 * 3, (MC, 'https://www.mcmaster.com/5972K277/'), ('AliExpress', 'https://www.aliexpress.com/item/4000909595515.html', LOOK)),
        new('Wave washer for a 24 mm bearing (pack of 10)', 3, 14.41, (MC, 'https://www.mcmaster.com/9714K17/'), ('Smalley SSB-0095', 'https://www.smalley.com/wave-spring/ssb-0095', LOOK))]),
    ('**Screws, pins and steel cores**', [
        new('Hexagon standoff M6 x 60, steel, 10 across flats', 6, 2.89 * 6 / FX, ('DigiKey', 'https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/970600611/6174895'), ('Newark and others', 'https://www.findchips.com/search/970600611'), 'The steel cores of pivots and fingers'),
        new('M6 x 12 countersunk hex socket screw (pack of 100)', 9, 14.63, (MC, 'https://www.mcmaster.com/91294A236/'), ('Bolt Depot', 'https://boltdepot.com/Product-Details?product=13279')),
        new('M4 x 35 countersunk hex socket screw (pack of 50)', 3, 11.59, (MC, 'https://www.mcmaster.com/91294A202/'), ('Bolt Depot', 'https://boltdepot.com/Product-Details?product=13264')),
        new('M4 heat-set insert, brass, 4.7 mm long (pack of 50)', 3, 10.82, (MC, 'https://www.mcmaster.com/94459A150/')),
        old('S03', 6), old('S11', 4), old('S15', 4), old('S20', 4), old('S22', 4), old('S26', 4), old('SP07', 1)]),
    ('**Glue and small stuff**', [old('SP19'), old('SP20'), old('SP22'), old('SP23'), old('E38')]),
    ('**Board and cables**', [dict(old('board'), part='[Parts for the board](BOARD.md)'), old('E36'), old('E39')]),
    ('**Filament for the [printed parts](../mechanical/iris/print/PLATES.md)**', [old('K01'), old('K04')]),
    ('**Delivery**', [dict(old('delivery'), a=None, b=None)])]


def shop(q):
    return '-' if not q else f'[{q[0]}]({q[1]})' + (f', {q[2]}' if q[2] else '')


def main():
    L = ['| Part | You need | You pay (C$) | Buy here | Or here |', '|---|---|---|---|---|']
    for name, rows in GROUPS:
        L.append(f'| {name} |  |  |  |  |')
        L += [f"| {r['part']}" + (f"<br>*{r['note']}*" if r['note'] else '') + f" | {r['need']} | {r['pay']:,.2f} | {shop(r['a'])} | {shop(r['b'])} |" for r in rows]
    total = round(sum(r['pay'] for _, rows in GROUPS for r in rows), 2)
    L.append(f'| **Total** |  | **{total:,.2f}** |  |  |')
    text = f"""<!-- made by mechanical/iris/buy_list.py, do not edit -->
# Parts for OLGA Iris

Everything for one OLGA Iris, the three-finger hand. **CAD and design complete, initial prototyping underway.** What each part is: [the page of OLGA Iris](../mechanical/iris/DESIGN.md).

[OLGA Link](OLGA_LINK.md) · [OLGA Rail](OLGA_RAIL.md) · [Board](BOARD.md) · [Tools](TOOLS.md) · [Details](details.md)

{chr(10).join(L)}

You also need three pins of 3 mm, 40 mm or longer, to hold the springs while you build. Drill shanks will do. And a drop of light oil and safety glasses.

Metal prices are estimates. Tax and the delivery from McMaster-Carr, Acxess Spring and NorthPrint3D come on top. "Look first" means that the page could not be read on that day. Prices were read on 1 January 2027, the shared parts on 25 December 2026.
"""
    (ROOT / 'bom/OLGA_IRIS.md').write_text(text, encoding='utf8', newline='\n')
    print(f'bom/OLGA_IRIS.md, {sum(len(r) for _, r in GROUPS)} lines, C${total:,.2f}')


if __name__ == '__main__':
    main()
