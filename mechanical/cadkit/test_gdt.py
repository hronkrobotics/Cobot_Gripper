"""Tests of gdt.py on a small block: finds features, takes good entries, stops wrong ones with a clear message.
python cadkit/test_gdt.py            about 10 seconds
python cadkit/test_gdt.py page.pdf   also draws a page with all symbols, look at it after a change of symbol()"""
import sys
import drawing as D
import gdt
from build123d import Align, Axis, Box, Cylinder, Pos, Rot, chamfer
D.setup()

L = Align.CENTER, Align.CENTER, Align.MIN
B = Box(60, 40, 10, align=L)
for x, y in ((20, 10), (-20, 10), (20, -10), (-20, -10)):
    B -= Pos(x, y, 0) * Cylinder(1.7, 10, align=L)
B -= Pos(0, 0, 0) * Cylinder(8, 10, align=L)
B -= Pos(0, 17, 5) * Box(6, 6, 5, align=L)                                 # slot, open at the top and at y = 20
B += Pos(0, 0, 10) * (Cylinder(12, 6, align=L) - Cylinder(8, 6, align=L))
F = gdt.Finder(B)
TOP, BOT, SIDE = ('face', (25, 0, 10)), ('face', (25, 0, 0)), ('face', (30, 0, 5))
BORE, BOSS, SLOT = ('hole', (0, 0, 8), 16), ('shaft', (0, 0, 13), 24), ('slot', (0, 17, 7), 6)
FOUR = ('holes', [(20, 10, 5), (-20, 10, 5), (20, -10, 5), (-20, -10, 5)], 3.4)
DAT = [dict(letter='A', on=BOT), dict(letter='B', on=BORE, size='16 +0.02/0'), dict(letter='C', on=SLOT)]
n = 0


def S(frames=(), datums=DAT, **k):
    return gdt.Scheme(dict(datums=datums, frames=list(frames), **k), F, **({'printed': True} if 'general' in k else {}))


def ok(t, v):
    global n
    n += 1
    assert v, t


def stops(words, *a, **k):
    global n
    n += 1
    try:
        S(*a, **k)
    except gdt.GdtError as e:
        assert words in str(e), f'the message should say "{words}", it says: {e}'
        return
    raise AssertionError(f'this must stop: {words}')


# finding
for on, kind, size, count in ((BORE, 'cyl', 16, 1), (BOSS, 'cyl', 24, 1), (SLOT, 'width', 6, 1), (FOUR, 'cyl', 3.4, 4), (('tab', (0, 0, 5), 60), 'width', 60, 1), (('axis', (0, 0, 0), 16), 'cyl', 16, 1)):
    f = F.find(on)
    ok(on, (f.kind, f.n) == (kind, count) and abs(f.size - size) < 1e-3)
ok('faces', F.find(('faces', [TOP[1], SIDE[1]])).n == 2 and F.find('all').kind == 'face')
stops('datums[0] A', datums=[dict(letter='A', on=('face', (25, 0, 9)))])
stops('datums[0] B', datums=[dict(letter='B', on=('hole', (3, 0, 8), 16))])

# good frames, words as they stand on the sheet
P = dict(on=FOUR, char='position', zone=.2, mod='M', refs=['A', 'B(M)', 'C'])
s = S([P, dict(on=BORE, char='perpendicularity', zone=.02, refs=['A']), dict(on=BOSS, char='runout', zone=.05, refs=['B'], also=dict(char='circularity', zone=.02))],
      basic=[dict(a=('hole', (20, 10, 5), 3.4), b=('hole', (-20, 10, 5), 3.4), value=40), dict(a=BOT, b=TOP, value=10)])
ok('words', s.rows[0].words() == 'position Ø0.2(M) | A | B(M) | C')
ok('text', s.blocks[0].text == '4X Ø3.4')
ok('datum and frame in one block', any(b.letters == ['B'] and b.rows for b in s.blocks))
ok('projected', S([{**P, 'mod': 'M P 8'}]).rows[0].words().startswith('position Ø0.2(M)(P) 8'))
ok('composite', len(S([{**P, 'lower': dict(zone=.1, refs=['A'])}]).rows[0].lower) == 1)
ok('common datum', S([dict(on=BOSS, char='total runout', zone=.05, refs=['A-B'])]).rows[0].words().endswith('A-B'))
ok('all twelve', [S([dict(on=o, char=c, zone=.1, refs=[] if g == 'form' else ['A' if g != 'runout' else 'B'])]) for c, (g, _) in gdt.CHARS.items()
                  for o in [TOP if c in ('flatness', 'straightness', 'profile_line', 'profile_surface', 'parallelism', 'angularity') else BOSS]])
ok('warns about a datum without use', any('datum C' in w for w in S([dict(on=BORE, char='perpendicularity', zone=.02, refs=['A']), dict(on=BOSS, char='position', zone=.1, refs=['A', 'B'])]).warn))

# rules of the standard and slips of the pen
stops('has no datums', [dict(on=TOP, char='flatness', zone=.1, refs=['A'])])
stops('needs a datum', [dict(on=TOP, char='parallelism', zone=.1)])
stops('use profile_surface', [dict(on=TOP, char='position', zone=.1, refs=['A'])])
stops('refs name datum D', [{**P, 'refs': ['D']}])
stops('needs a datum of size', [{**P, 'refs': ['A(M)']}])
stops('at most three', datums=DAT + [dict(letter='D', on=SIDE)], frames=[{**P, 'refs': ['A', 'B', 'C', 'D']}])
stops('not I, O or Q', datums=[dict(letter='O', on=BOT)])
stops('there twice', datums=[DAT[0], DAT[0]])
stops('unknown field "zoen"', [dict(on=TOP, char='flatness', zoen=.1)])
stops('is missing', [dict(on=TOP, char='flatness')])
stops('n=3', [{**P, 'n': 3}])
stops('in the CAD it is 3.4', [{**P, 'size': '3.5 +0.1/0'}])
stops('in the CAD it is 40', basic=[dict(a=('hole', (20, 10, 5), 3.4), b=('hole', (-20, 10, 5), 3.4), value=41)])
stops('must be smaller', [{**P, 'lower': dict(zone=.3)}])
stops('belongs to the position', [dict(on=TOP, char='flatness', zone=.1, mod='P5')])
stops('not allowed with', [dict(on=BOSS, char='runout', zone=.1, mod='M', refs=['B'])])
stops('concentricity', [dict(on=BOSS, char='concentricity', zone=.1, refs=['B'])])
stops('measure has 0 lines', [{**P, 'm': 1}])
stops('general', general=dict(refs=['A']))
print(f'{n} checks passed')

if len(sys.argv) > 1:                                                     # all symbols on one page, letters 5 mm high
    from matplotlib.backends.backend_pdf import PdfPages
    Q = D.Sheet('A4')
    for i, c in enumerate(gdt.CHARS):
        x, y = 20 + 95 * (i % 3), 185 - 30 * (i // 3)
        g = gdt.CHARS[c][0]
        r = S([dict(on=TOP if c == 'flatness' else FOUR if g == 'location' else BOSS, char=c, zone=.1, mod='M' if g == 'location' else '', refs=[] if g == 'form' else ['A' if g != 'runout' else 'B', *(['B(M)'] if g == 'location' else [])])]).rows[0]
        gdt.draw_frame(Q, r, x, y, 5)
        Q.text(x, y + 2, gdt.TITLES[c], 3.5)
    for i, m in enumerate('MLPFT'):
        gdt.cell(Q, [('c', m)], 20 + 20 * i, 40, 15, 5)
    with PdfPages(sys.argv[1]) as pdf:
        Q.page(pdf)
