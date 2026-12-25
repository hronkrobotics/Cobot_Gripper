"""Drive half of the table of OLGA Rail, owner RAIL DRIVE: motor unit, jaws with rack, blocks and nose, rails, springs, deck, rubber stops, fingers. Joined with the body in table.py.
Names: groups(o), PARTS, CH, FITS, DRAW (the same as PARTS_D, CH_D, FITS_D, DRAW_D).
The step numbers here are its own: 2 rails, 3 jaws, 4 springs, 5 deck, 6 motor unit, 7 motor unit into the body, 12 fingers. table.py turns them into the steps of steps.json (_STEP)."""
import params as P
from bought_rail_names import BUY
from fingers import finger_parts
from frames import FLIP, XM, XP, YM, YP, ZM, ZP, at, frame, mul, rot_z

X = (1, 0, 0)


def _spr(s, o, x0, l0):
    """a spring is drawn by stretching it along x. x0 = its fixed end (right jaw), l0 = its length when closed"""
    k = (l0 + o / 2) / l0
    return ((s * x0, 0.0, 0.0), (s * k, 0.0, 0.0), (0.0, s, 0.0), (0.0, 0.0, 1.0))


_IN = P.PLUG['l1']                                       # the inner spring starts behind the first step of the plug


def groups(o):
    h = o / 2
    g = {'body': at(), 'jawR': at(h), 'jawL': mul(at(-h), FLIP), 'finR': at(h, 0, P.SEAT_Z), 'finL': at(-h, 0, P.SEAT_Z), 'pinion': rot_z(-P.motor_deg(o))}
    for n, s in (('sprR', 1), ('sprL', -1)):
        g[n] = _spr(s, o, P.SPR_FIX_X, P.SPR_L)
        g[n + 'i'] = _spr(s, o, P.SPR_FIX_X + _IN, P.SPR_L - 2 * _IN)
    return g


PARTS_D, _ch, FITS_D = finger_parts('hard', 62, step=12)
CH_D = [(g, n, f, 12) for g, n, f, _ in _ch]
own = lambda f, mat, kind='printed', bom='', **k: dict(make='parts_drive.' + f, kind=kind, mat=mat, bom=bom or 'print it: ' + mat.upper(), **k)
buy = lambda f, mat='steel', bom='', **k: dict(step=f + '.step', kind='bought', mat=mat, bom=bom or BUY.get(f, f), **k)
ANO, BLACK, DARK = (.17, .175, .19), (.10, .10, .11), (.17, .17, .18)

PARTS_D |= {
    'Jaw': own('jaw', '6061', 'machined', 'JLCCNC 6061, milled, black anodised, 2 pieces', col=ANO),
    'Hub': own('hub', '6061', 'machined', 'JLCCNC 6061, turned'),
    'Motor Plate': own('motor_plate', '6061', 'sheet', 'JLCCNC sheet metal, aluminium 3.0, laser cut, countersunk'),
    'Deck': own('deck', '6061', 'sheet', f'JLCCNC sheet metal, aluminium {P.DECK_Z[1] - P.DECK_Z[0]:.1f}, laser cut, black', col=(.13, .135, .15)),
    'Nose': own('nose', 'petcf', up='-x', load='x', col=(.24, .25, .27)),
    'Spring Plug': own('spring_plug', 'petcf', up='+z', load='z', col=(.24, .25, .27)),
    'Stop Closed': own('stop_closed', 'tpu', up='+x', col=BLACK),
    'Stop Open': own('stop_open', 'tpu', up='+x', col=BLACK),
    'ak45_10': buy('ak45_10', '6061', 'CubeMars AK45-10 V3.0 KV75', g=262, col=(.33, .34, .37)),
    'pinion_m1_24_b12': buy('pinion_m1_24_b12', bom='JLCMC CCLD-C2E1-CJ-1.0-24-B10-A-P12'),
    'rack_m1_78': buy('rack_m1_78', col=(.15, .15, .16)),
    'mgn9_rail_150': buy('mgn9_rail_150', bom='MGN9 rail 150, 8 holes, first hole 5.0 from the end, West3D or HIWIN MGNR9', col=(.22, .22, .24)),
    'mgn9c': buy('mgn9c', bom='MGN9C block, West3D or HIWIN', g=16),
    'spring_k44': buy('spring_k44', col=(.45, .46, .48)),
    'spring_k17': buy('spring_k17', col=(.62, .63, .66)),
    'insert_m3': buy('insert_m3', 'brass', 'McMaster 94459A130'),
    'm3_washer': buy('m3_washer', bom='DigiKey H767-ND'),
    'm3x6_cap': buy('m3x6_cap', bom='McMaster 91290A111', col=DARK),
    'm3x12_cap': buy('m3x12_cap', bom='McMaster 91290A500', col=DARK),
    'shim_3x6x0.1': buy('shim_3x6x0.1', 'stainless'),
}
for _n in ('m2.5x8_csk', 'm3x8_csk', 'm3x12_csk', 'm3x20_csk'):
    PARTS_D[_n] = buy(_n, col=DARK)
for _n, _b in (('Hard Finger 62', 'print it: PETCF, 2 pieces'), ('TPU Pad 62', 'print it: TPU 95A, 2 pieces'), ('m5x16_cap', 'M5 x 16 cap screw, see common/bought_fasteners.py'), ('m5_washer', 'M5 washer, see common/bought_fasteners.py')):
    PARTS_D[_n] = dict(PARTS_D[_n]) | {'bom': PARTS_D[_n].get('bom') if PARTS_D[_n].get('bom') not in (None, _n) else _b}       # fingers.py gives no order text
B = lambda n, f, s: CH_D.append(('body', n, f, s))

# ---- motor unit
MF = mul(at(0, 0, P.M_DISC), rot_z(P.MOTOR_TURN))
B('ak45_10', MF, 6)
B('Motor Plate', at(), 6)
for a in P.RING_A:
    B('m2.5x8_csk', mul(rot_z(a), frame((P.RING_R, 0, P.MP_TOP + .35), ZM)), 6)
CLOCK = rot_z(P.HUB_CLOCK)
CH_D.append(('pinion', 'Hub', CLOCK, 6))
CH_D.append(('pinion', 'pinion_m1_24_b12', at(0, 0, P.RACK_Z[0]), 6))
for a in P.DISC_A:
    CH_D.append(('pinion', 'm2.5x8_csk', mul(CLOCK, rot_z(a), frame((P.DISC_R, 0, P.HUB_Z[1] + .1), ZM)), 6))
for q in P.MP_SCREWS:
    B('m3_washer', frame((*q, P.M_RING), ZM), 7)
    B('m3x12_cap', frame((*q, P.M_RING - .5), ZP), 7)
B('Deck', at(), 5)

# ---- two halves, the same things turned round
for T, J, S in ((at(), 'jawR', 'sprR'), (FLIP, 'jawL', 'sprL')):
    b = lambda n, f, s: B(n, mul(T, f), s)
    j = lambda n, f, s: CH_D.append((J, n, f, s))
    b('mgn9_rail_150', frame((0, P.RAIL_Y, P.RAIL_Z), YM, X), 2)
    for x in P.RAIL_HOLES:
        b('m3x6_cap', frame((x, P.RAIL_Y - 3.0, P.RAIL_Z), YP), 2)
    j('Jaw', at(), 3)
    for x in P.BLK_X:
        j('mgn9c', frame((x, P.RAIL_Y, P.RAIL_Z), YM, X), 2)
        for sx in (1, -1):
            for sz in (1, -1):
                q = (x + sx * P.BLK_HOLE[0], P.RAIL_Z + sz * P.BLK_HOLE[1])
                j('m3x8_csk', frame((q[0], P.JAW_Y[0] - P.BLK_PROUD, q[1]), YP), 3)
                j('shim_3x6x0.1', frame((q[0], P.JAW_Y[1], q[1]), YP), 3)
    j('rack_m1_78', frame((P.RACK_X, P.RACK_Y, sum(P.RACK_Z) / 2), YM, X), 3)
    for x in P.RACK_HOLES:
        j('m3x12_cap', frame((x, P.RACK_SCREW_Y, P.RACK_Z[0] + 3.5), ZP), 3)
    j('Nose', at(), 3)
    for z in P.NOSE_SCREW[1]:
        j('m3x12_csk', frame((P.NOSE_SCREW[0], P.NECK_Y1 - .1, z), YM), 3)
        j('insert_m3', frame((P.NOSE_SCREW[0], P.NOSE['y'][1], z), YM), 1)
    # springs
    y, z = P.SPR_Y, P.SPR_Z
    b('Spring Plug', frame((P.SPR_FIX_X, y, z), XP), 4)
    b('insert_m3', frame((P.SPR_FIX_X, y, z), XP), 1)
    b('m3x20_csk', frame((-P.HALF_W + .1, y, z), XP), 4)
    j('Spring Plug', frame((P.SPR_MOV_X, y, z), XM), 4)
    j('insert_m3', frame((P.SPR_MOV_X, y, z), XM), 1)
    j('m3x12_csk', frame((P.NOSE['x'][1] - .1, y, z), XM), 4)
    CH_D.append((S, 'spring_k44', frame((0, y, z), XP), 4))
    CH_D.append((S + 'i', 'spring_k17', frame((0, y, z), XP), 4))
    b('Stop Closed', at(), 5)
    b('Stop Open', at(), 5)

FITS_D += [
    ('TPU Pad*', 'TPU Pad*', 'pads touch when closed'), ('Jaw', 'Hard Finger*', 'finger sits on its seat'), ('m5x16_cap', 'Jaw', 'thread M5'),
    ('m3x12_cap', 'Jaw', 'thread M3'), ('m3x8_csk', 'mgn9c', 'thread M3 in the block'), ('m3x*', 'insert_m3', 'thread M3'), ('insert_m3', 'Nose', 'melted in'), ('insert_m3', 'Spring Plug', 'melted in'),
    ('m2.5x*', 'ak45_10', 'thread M2.5'), ('pinion_m1_24_b12', 'rack_m1_78', 'gear mesh'), ('mgn9c', 'mgn9_rail_150', 'rail guide'),
    ('Spring Plug', 'spring_k44', 'coil screwed on the plug'), ('Spring Plug', 'spring_k17', 'coil screwed on the plug'), ('m3x20_csk', 'spring_k17', 'drawn as a stack of rings'), ('m3x12_csk', 'spring_k17', 'drawn as a stack of rings'),
    ('Hub', 'ak45_10', 'screwed onto the turning disc'), ('Nose', 'spring_k44', 'the spring moves with the nose there'),
]

DRAW_D = {}
PARTS, CH, FITS, DRAW = PARTS_D, CH_D, FITS_D, DRAW_D
