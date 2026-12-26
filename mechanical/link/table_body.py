"""Body half of the table of OLGA Link, owner BODY: shells, door, crown guard, pivot bearings, inserts, screws, shared parts. Joined in table.py"""
import params as D
import params_body as P
import olga_shared as S
from frames import XM, XP, YM, YP, ZM, ZP, at, frame, mul

own = lambda f, mat='petcf', **k: dict(make='parts_body.' + f, kind='printed', mat=mat, bom='print it: ' + mat.upper(), **k)
buy = lambda f, mat='steel', bom='', **k: dict(step=f + '.step', kind='bought', mat=mat, bom=bom or f, **k)
BLACK, STEEL = (.12, .12, .13), (.62, .64, .67)

PARTS = {
    'Back Shell': own('back_shell', up='y', load='x'), 'Front Shell': own('front_shell', up='-y', load='x'), 'Rear Door': own('rear_door', up='y'),
    'Rim Guard': own('rim_guard', 'tpu', up='y', col=(.10, .10, .11)),
    'b688_2rs': buy('b688', g=4.0, bom='AliExpress 1005008537901204, option 688-2RS, pack of 10 (8 are used)', col=BLACK), 'insert_m3': buy('insert_m3', 'brass', 'McMaster 94459A130'),
    'm3x50_csk': buy('m3x50_csk', bom='AliExpress 32800975883, option 10.9 class steel, M3 x 50, black (or McMaster 92125A151, stainless: paint the head black)', col=BLACK), 'm3x8_csk': buy('m3x8_csk', bom='McMaster 91294A128', col=BLACK),
}
CH, FITS = [], []
B = lambda n, f, s: CH.append(('body', n, f, s))
SC = 0.1                                                                # flat of a countersunk head below the face
B('Back Shell', at(), 1)
B('Front Shell', at(), 8)
B('Rim Guard', at(), 9)
B('Rear Door', at(), 11)
for x, z in P.PIV:
    B('b688_2rs', frame((x, P.CB - P.BRG_D + 2.5, z), YP), 1)
    B('b688_2rs', frame((x, P.CF + P.BRG_D - 2.5, z), YP), 8)
for x, z in P.LUGS:
    B('insert_m3', frame((x, D.YR, z), YM), 1)
for s, y, z in P.DOOR_SCREWS:
    B('insert_m3', frame((s * P.LUG_X[1], y, z), XM if s > 0 else XP), 11)
    B('m3x8_csk', frame((s * (P.FOOT_X - SC), y, z), XM if s > 0 else XP), 11)
for x, z in P.SHOULDER:
    B('insert_m3', frame((x, P.POST_Y, z), YP), 8)
    B('m3x50_csk', frame((x, P.YB + SC, z), YP), 8)
# motor plug with its wires, seen from the motor: 36.05 behind the turning face, 23.97 from the axis
MF = frame((0, D.YM, D.MZ), YP, D.MOTOR_X)
PLUG = 'the motor cable from the motor box (XT30 2+2 plug), or LCSC C19268028, XT30(2+2)-F.G.B, with 4 wires of your own. Shrink sleeves 5 mm long'
PARTS['plug_link'] = buy('plug_link', bom=PLUG, g=9, col=(.75, .25, .10))
B('plug_link', mul(MF, ((0.0, -23.97, -36.05), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))), 3)
a, b, c = S.shared(P.BOARD_Y, cable=P.CABLE, gripper='link', y_out=P.YB, wall=P.SKIN, step=14, late=10)      # no resistor: the board has its own brake
PARTS |= a
B('olga_cable_tie', ((P.WIRES['x'] + 3.1, P.WIRES['y'] - 7.45, sum(P.WIRES['z']) / 2), (0., 0., 1.), (0., 1., 0.), (-1., 0., 0.)), 3)      # third tie: motor wires
_CABLES = ('olga_robot_cable', 'Cable Grommet', 'olga_cable_tie')                       # the robot cable goes into the empty shell (2), the board late (10), then door and flap (11), fingers (12), tests on the bench (13, no parts), robot plate (14), side screws (15)
CH += [(g, n, f, 15 if n == 'm4x10_csk' else 2 if n in _CABLES else s) for g, n, f, s in b]
a, b, c2 = S.foot_strips(front=1, rear=1)                               # aluminum round every side screw, glued in with both shells closed on the robot plate
PARTS |= a
CH += b
FITS += c2 + [q for q in c if not q[2].startswith('cone seat')] + [                    # no excuse for screws in shells: a hole that is too narrow must show as a clash
    ('Back Shell', 'Front Shell', 'crush ribs on the posts'),
    ('b688_2rs', '* Shell', 'bearing bonded in its seat'), ('insert_m3', '*', 'insert melted into plastic, thread'), ('Robot Plate', '* Shell', 'the body rests on the plate'),
    ('plug_link', 'ak45_10', 'plug in its socket'), ('Rim Guard', '* Shell', 'soft guard pressed between the two halves of the crown'),
]
