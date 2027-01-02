"""OLGA Iris: the whole gripper, every part with its place.   python ../cadkit/asm.py iris check
Groups: body (fixed), pinion (motor side), arm1 front, arm2 left rear, arm3 right rear. All arms turn together."""
import math
import gdt_metal
import olga_shared as S
import params as D
import params_body as P
from frames import XM, XP, YP, ZM, ZP, at, frame, mul, rot_z
from joints import fusion

NAME, DOC = 'iris', 'OLGA Iris'
OPENINGS = (3, 40, 80, 115, 150)
ARMS = ('arm1', 'arm2', 'arm3')
_piv = [P.polar(D.R, a) for a in D.PIVOTS]
_u = lambda r, a, z: (*P.polar(r, a), z)


def groups(o):
    g = {'body': at(), 'pinion': rot_z(-D.motor_deg(o))}
    for n, a, (x, y) in zip(ARMS, D.PIVOTS, _piv):
        g[n] = mul(at(x, y, 0), rot_z(a + 180 + D.phi(o)))
    return g


# steps of the build, see steps.json
INSERTS, UNIT, LEADS, LEVERS, ARMS_ON, MOTOR_IN, SPRINGS, BOARD, PLATE, ON_ROBOT = 1, 2, 3, 5, 6, 7, 8, 9, 12, 13

own = lambda f, mat, kind='printed', bom='', **k: dict(make=f, kind=kind, mat=mat, bom=bom or 'print it: ' + mat.upper(), **k)
buy = lambda f, mat='steel', bom='', **k: dict(step=f + '.step', kind='bought', mat=mat, bom=bom or f, **k)
GREY, BLACK, DARK, ZINC = (.24, .25, .27), (.10, .10, .11), (.17, .17, .18), (.72, .73, .75)

PARTS, CH, FITS = S.shared(P.BOARD_Y, cable=P.CABLE, gripper='iris', y_out=-P.FOOT_Y, wall=2.6, below=False, step=PLATE, late=BOARD, out='down')
CH = [(g, n, f, ON_ROBOT if n == 'm4x10_csk' else s) for g, n, f, s in CH]
_p, _c, _f = S.foot_strips(INSERTS, INSERTS)
PARTS |= _p
CH += _c
FITS += _f
PARTS |= {
    'Body': own('parts_body.body', 'petcf', up='-z', load='z', col=GREY),
    'Crown': own('parts_body.crown', 'petcf', up='-z', load='x', col=GREY),
    'Stop Pad': own('parts_body.stop_pad', 'tpu', up='z', col=BLACK),
    'Arm': own('parts_drive.arm', 'petcf', up='-z', load='x', film=True, col=(.20, .21, .23)),
    'Sector': own('parts_drive.sector', 'petcf', up='-z', load='x', col=(.33, .34, .36)),
    'Finger Sleeve': own('parts_drive.finger_sleeve', 'tpu', up='-z', col=(.93, .42, .08)),
    'Hub': own('parts_drive.hub', '6061', 'machined', 'JLCCNC 6061, turned, 4 mm longer than the hub of OLGA Rail'),
    'Motor Plate': own('parts_drive.motor_plate', '6061', 'machined', 'JLCCNC sheet metal, aluminium 3.0, laser cut, countersunk'),
    'ak45_10': buy('ak45_10', '6061', 'CubeMars AK45-10 V3.0 KV75', g=262, col=(.33, .34, .37)),
    'plug_iris': buy('plug_iris', bom='XT30(2+2)-F with wires, in the box of the motor or AliExpress 1005008255764206', g=9, col=(.75, .25, .10)),
    'pinion_m15_18_b12': buy('pinion_m15_18_b12', col=(.20, .20, .21)),
    'b6805': buy('b6805', g=21), 'b6802': buy('b6802', g=7),
    'spring_low': buy('spring_low', bom='torsion spring, one piece with spring_up', col=(.45, .46, .48)),
    'spring_up': buy('spring_up', bom='torsion spring, one piece with spring_low', col=(.45, .46, .48)),
    'wave_washer_24': buy('wave_washer_24', 'stainless', g=.3),
    'standoff_m6_60': buy('standoff_m6_60', col=ZINC), 'm6x12_csk': buy('m6x12_csk', col=DARK),
    'insert_m3': buy('insert_m3', 'brass', 'McMaster 94459A130'), 'insert_m4_long': buy('insert_m4_long', 'brass', 'McMaster 94459A170, 8.2 long'),
    'm2.5x8_csk': buy('m2.5x8_csk', col=DARK), 'm3x6_cap': buy('m3x6_cap', col=DARK), 'm4x35_csk': buy('m4x35_csk', col=DARK),
}
B = lambda n, f=at(), s=1: CH.append(('body', n, f, s))

# ---- body
B('Body', at(), INSERTS)
for r, a in D.MP_EARS:
    B('insert_m3', frame(_u(r, a, D.MP_TOP), ZP), INSERTS)
    B('m3x6_cap', frame(_u(r, a, D.M_RING), ZP), MOTOR_IN)
for a in P.SCREW_A:
    B('insert_m4_long', frame(_u(P.SCREW_R, a, P.INSERT_Z), ZM), INSERTS)
    B('m4x35_csk', frame(_u(P.SCREW_R, a, P.TOP - .1), ZM), LEVERS)

# ---- motor unit
MF = mul(at(0, 0, D.M_DISC), rot_z(D.MOTOR_TURN))
B('ak45_10', MF, UNIT)
B('Motor Plate', at(), UNIT)
for a in D.RING_A:
    B('m2.5x8_csk', frame(_u(D.RING_R, a, D.MP_TOP + .35), ZM), UNIT)
B('plug_iris', mul(MF, ((0.0, -23.97, -36.05), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))), LEADS)
CLOCK = rot_z(D.HUB_CLOCK)
CH.append(('pinion', 'Hub', CLOCK, UNIT))
CH.append(('pinion', 'pinion_m15_18_b12', at(0, 0, D.PIN_Z[0]), UNIT))
for a in D.DISC_A:
    CH.append(('pinion', 'm2.5x8_csk', mul(CLOCK, frame(_u(D.DISC_R, a, D.HUB_Z[1] + .1), ZM)), UNIT))

# ---- three times: lower bearing, spring, sector, upper bearing, arm, finger
mid = lambda z: sum(z) / 2
for n, a, (x, y) in zip(ARMS, D.PIVOTS, _piv):
    J = lambda q, f=at(), s=LEVERS, n=n: CH.append((n, q, f, s))
    B('wave_washer_24', at(x, y, D.LEDGE), LEVERS)
    B('b6802', at(x, y, mid(D.LOW_BRG)), LEVERS)
    B('spring_low', mul(at(x, y, 0), rot_z(a)), SPRINGS)
    J('spring_up', s=SPRINGS)
    J('Sector')
    J('standoff_m6_60', at(0, 0, D.PIVOT_Z))
    J('m6x12_csk', frame((0, 0, D.SLEEVE_Z + .1), ZP))
    B('b6805', at(x, y, mid(D.TOP_BRG)), INSERTS)
    B('Stop Pad', mul(at(x, y, 0), rot_z(a + P.STOP_A)), LEVERS)
    J('standoff_m6_60', mul(at(D.L, 0, D.CORE_Z), rot_z(D.CORE_TURN)), ARMS_ON)
    J('m6x12_csk', frame((D.L, 0, D.ARM_Z[0] + .1), ZP), ARMS_ON)
    J('Finger Sleeve', at(), ARMS_ON)
    J('Arm', at(), ARMS_ON)
    J('m6x12_csk', frame((0, 0, D.ARM_Z[1] - .1), ZM), ARMS_ON)
B('Crown', at(), INSERTS)

FITS += [
    ('m2.5x*', 'ak45_10', 'thread M2.5'), ('plug_iris', 'ak45_10', 'plug in its socket'), ('Hub', 'ak45_10', 'screwed onto the turning disc'),
    ('insert_*', 'Body', 'melted into plastic'), ('m3x6_cap', 'insert_m3', 'thread'), ('m4x35_csk', 'insert_m4_long', 'thread'),
    ('m6x12_csk', 'standoff_m6_60', 'thread M6'), ('Finger Sleeve', 'standoff_m6_60', 'soft, 0.2 tight'),
]
JOINTS, LINKS, DRIVE = fusion(groups, OPENINGS)
STOPS = ('arm1 turn',)                                                  # one end stop is enough, the gear carries it to the others
ROBOT = dict(motor='pinion', fingers=ARMS, spring=((3, 7.0), (40, 9.5), (80, 13.6), (120, 22.1), (150, 47.1)))      # N on every finger, from motion.json (calc.py)
DRAW = {
    'Robot Plate': S.DRAW['Robot Plate'], 'Foot Strip': S.DRAW['Foot Strip'],
    'Hub': dict(finish='As machined, no coating', tol={11.965: '+/-0.02', 14.94: '+/-0.02'}, notes=['OLGA Iris. 4 mm longer than the hub of OLGA Rail.', 'The pinion is glued on the stem.',
                'For the buyer: measure the round recess in the motor disc before you order, the boss must be 0.04 to 0.08 smaller.', 'Turn boss, datum A and stem in one clamping if you can.', 'Countersinks 5.5 +/-0.2.']),
    'Motor Plate': dict(finish='As cut, edges broken', material='Aluminium 5052-H32 or 6061-T6, 3.0 sheet', notes=['OLGA Iris. Not the same as the Motor Plates of OLGA Link and OLGA Rail.', 'Laser cut, countersinks 5.0 +/-0.2 afterwards, all three on the same side.', 'The half round notch in the edge is a mark: the motor plug goes to this side.',
                'The shop need not straighten the sheet: 0.35 out of flat as cut is accepted. The buyer presses it flat to 0.1.']),
}
for _n, _g in gdt_metal.GDT.items():                                  # GD&T: gdt_metal.py, common/gdt_shared.py
    DRAW[_n] = {**DRAW[_n], 'gdt': _g}
TOGETHER = [('Arm', 'Sector')]
ONE_PRINTER = ('Body', 'Crown')

_UP = {'Crown': 150, 'm4x35_csk': 178, 'b6805': 124, 'Stop Pad': 100, 'Sector': 66, 'spring_low': 34, 'spring_up': 34, 'b6802': 27, 'wave_washer_24': 20, 'insert_m4_long': 12, 'Arm': 196, 'Finger Sleeve': 262,
       'pinion_m15_18_b12': -98, 'Hub': -108, 'Motor Plate': -124, 'ak45_10': -138, 'plug_iris': -138, 'm2.5x8_csk': -112, 'Board': -172, 'm2x6_plastic': -184, 'Robot Plate': -206, 'm6x10_low': -192, 'Centring Ring': -222, 'dowel_6x12': -222}
_OUT = {'Foot Strip': 22, 'm4x10_csk': 38}


def explode(g, part, f, step):
    """where a part goes in a picture of the hand pulled apart, mm"""
    if part == 'standoff_m6_60':
        return 0, 0, 92 if f[0][2] < D.ARM_Z[0] else 228
    if part == 'm6x12_csk':
        return 0, 0, 52 if f[0][2] < P.SEAM else 182 if f[0][2] < D.ARM_Z[0] + 5 else 214
    if part in ('USB Flap', 'Cable Grommet'):
        return (26, 0, 0) if part == 'USB Flap' else (0, -26, 0)
    if part in _OUT:
        return math.copysign(_OUT[part], f[0][0]), 0, 0
    return 0, 0, _UP.get(part, 0)
