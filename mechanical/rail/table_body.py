"""Body half of the table of OLGA Rail, owner RAIL BODY: shells, inserts, dowels, long screws, motor plug, shared parts. Joined in table.py"""
import params as D
import params_body as P
import olga_shared as S
from frames import FLIP, XM, XP, YM, YP, ZM, ZP, at, frame, mul, rot_z

own = lambda f, mat='petcf', **k: dict(make='parts_body.' + f, kind='printed', mat=mat, bom='print it: ' + mat.upper(), **k)
buy = lambda f, mat='steel', bom='', **k: dict(step=f + '.step', kind='bought', mat=mat, bom=bom or f, **k)
BLACK, STEEL = (.12, .12, .13), (.62, .64, .67)
# assembly steps. table_drive.py has its own numbers, table.py translates them (the motor unit is needed for the trial without springs)
INSERTS, RAILS, JAWS, UNIT, LEADS, TRIAL, SPRINGS, CLOSE, MOTOR_IN, WIRES, FLAP, FINGERS, TESTS, PLATE, ON_ROBOT = range(1, 16)     # TESTS: first tests on the bench, no new parts

PARTS = {
    'Front Shell': own('front_shell', up='-y', load='z'), 'Back Shell': own('back_shell', up='y', load='z'),
    'insert_m3': buy('insert_m3', 'brass', 'McMaster 94459A130'),
    'nut_m3': buy('nut_m3', bom='M3 hexagon nut, ISO 4032, 5.5 across flats', col=STEEL),
    'dowel_3x12': buy('dowel_3x12', bom='AliExpress 1005003729421711 (10), measure them first, or McMaster 91595A112 (50)', col=STEEL), 'm3x40_csk': buy('m3x40_csk', bom='AliExpress 32800975883, class 10.9, black (McMaster 92125A150 is stainless and bright: paint the heads black)', col=BLACK),
    'plug_rail': buy('plug_rail', bom='XT30(2+2)-F with wires, in the box of the motor or AliExpress 1005008255764206', g=9, col=(.75, .25, .10)),
}
CH, FITS = [], []
B = lambda n, f, s: CH.append(('body', n, f, s))
B('Front Shell', at(), INSERTS)
B('Back Shell', at(), INSERTS)
for T in (at(), FLIP):
    for x in P.RAIL_X:
        B('insert_m3', mul(T, frame((x, P.RAIL_Y, P.RAIL_Z), YP)), INSERTS)
for x, y in D.MP_SCREWS:                                               # nut in its slot, a flat to each side wall
    B('nut_m3', frame((x, y, D.MP_NUT['z']), ZP, YP), INSERTS)
a, b, c = S.foot_strips(INSERTS, INSERTS)
PARTS |= a
CH += b
FITS += c
for s in (1, -1):
    for x, z in P.COLS:
        B('insert_m3', frame((s * x, 0.2, z), YP), INSERTS)
        B('m3x40_csk', frame((s * x, -P.YO + .1, z), YP), CLOSE)
    for x, z in P.PINS:
        B('dowel_3x12', frame((s * x, 0, z), YP), INSERTS)
# motor plug with its wires, seen from the motor: 36.05 behind the turning face, 23.97 from the axis
MF = mul(at(0, 0, D.M_DISC), rot_z(D.MOTOR_TURN))
B('plug_rail', mul(MF, ((0.0, -23.97, -36.05), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))), LEADS)
a, b, c = S.shared(P.BOARD_Y, cable=P.CABLE, gripper='rail', y_out=-P.YO, wall=P.SKIN, step=PLATE, late=WIRES, below=False, out='down')
PARTS |= a
CH += [(g, n, f, ON_ROBOT if n in ('m4x10_csk', 'm4x12_csk') else s) for g, n, f, s in b if n != 'olga_cable_tie']
PARTS.pop('olga_cable_tie')
PARTS['tie_saddle'] = buy('tie_saddle', 'pom', 'DigiKey PLT1M-C0 (Panduit, 2.5 x 99)', g=.3, col=BLACK)
B('tie_saddle', frame((P.CABLE[0], -P.Y_IN + P.SADDLE['tie'], P.CABLE[1]), YP, XP), CLOSE)
PARTS['tie_stop'] = buy('tie_stop', 'pom', 'DigiKey PLT1M-C0 (Panduit, 2.5 x 99)', g=.3, col=BLACK)
B('tie_stop', frame((P.CABLE[0], -P.Y_IN + P.SADDLE['stop'], P.CABLE[1]), YP, (.70710678, 0.0, .70710678)), WIRES)    # head toward side wall and foot: straight to the wall it cuts into the shell, toward the middle it is in the way of the hex key
FITS += [q for q in c if q[0] != 'USB Flap'] + [                         # the flap has air all round: every overlap is a real mistake (a filled anchor hole was hidden here once)
    ('m4x10_csk', 'Robot Plate', 'M4 thread in the plate'), ('m3x12_cap', 'nut_m3', 'thread'), ('insert_m3', '* Shell', 'melted into plastic'), ('dowel_3x12', '* Shell', 'dowel, light press fit'), ('m3x40_csk', 'insert_m3', 'thread'), ('m3x40_csk', 'Back Shell', 'cone seat'),
    ('tie_*', 'olga_robot_cable', 'pulled tight'), ('plug_rail', 'ak45_10', 'plug in its socket'), ('Robot Plate', '* Shell', 'the body rests on the plate'),
]
