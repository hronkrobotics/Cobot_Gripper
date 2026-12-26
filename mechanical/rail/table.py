"""OLGA Rail: the whole gripper. Drive half: table_drive.py, body half: table_body.py, fingers: common/fingers.py.   python ../cadkit/asm.py rail check"""
import olga_shared as S
import table_body as TB
import table_drive as TD
from joints import fusion

NAME, DOC = 'rail', 'OLGA Rail'
OPENINGS = (0, 35, 70, 105, 140)
groups = TD.groups
PARTS = dict(TD.PARTS) | TB.PARTS
PARTS.pop('ak45_plug_short', None)
_STEP = {2: TB.RAILS, 3: TB.JAWS, 4: TB.SPRINGS, 5: TB.CLOSE, 6: TB.UNIT, 7: TB.MOTOR_IN, 12: TB.FINGERS}                         # build order: motor unit before the springs, for the trial fit without springs. Rubber stops with the springs, else the jaw runs into the wall in the bench test
CH = list(TB.CH) + [(g, n, f, TB.SPRINGS if n.startswith('Stop') else _STEP.get(s, s)) for g, n, f, s in TD.CH if n in PARTS]
FITS = list(TB.FITS) + list(TD.FITS)
for _n in ('Motor Plate', 'Deck'):                                     # laser-cut parts get a drawing too, drawing.py looks for 'machined'
    PARTS[_n] = PARTS[_n] | {'kind': 'machined'}
for _n, _b in (('m5_washer', 'DigiKey H769-ND'), ('m5x16_cap', 'McMaster 95263A374 (zinc flake)'), ('nut_m3', 'McMaster 90592A085'), ('m3x40_csk', 'McMaster 92125A150 (stainless, bright: paint the heads black)'), ('dowel_6x12', 'McMaster 98380A149 (single)')):
    PARTS[_n] = PARTS[_n] | {'bom': _b}
DRAW = {
    'Robot Plate': S.DRAW['Robot Plate'], 'Foot Strip': S.DRAW['Foot Strip'],
    'Jaw': dict(finish='Bead blasted, anodised black', qty=2, notes=['Please quote 2 and 4 pieces. All pieces are equal.', 'All sizes are sizes after anodising. Tap the threads again after anodising.', 'Cross groove for the key of the finger: 6.05 +0.05/0 wide.',
                'Plate with the eight countersunk holes: 5.2 +/-0.05 thick. Its back is flat within 0.05 in each of the two areas with four holes, within 0.1 over all.',
                'Step between the two back faces, plate and neck: 2.95 +/-0.05.', 'Height from the finger seat to the face that carries the rack: 22.2 +/-0.05.', 'The eight countersinks are 6.0 at the face, not deeper: the heads stand 0.2 proud, meant.', 'The four countersunk holes A of each rail block: +/-0.1 to each other in both directions. Their middle lies 11.1 +/-0.1 below the finger seat.']),
    'Hub': dict(finish='As machined, no coating', tol={11.965: '+/-0.02', 14.94: '+/-0.02'}, notes=['Stem for the pinion: 11.94 to 11.98. It is glued.', 'Three countersunk holes 2.8 on circle 27: position dia 0.1 to the boss.', 'Boss at the lower end: 14.94 +/-0.02. For the buyer: measure the round recess in the motor disc before you order, the boss must be 0.04 to 0.08 smaller.', 'Stem and boss run true to each other within 0.03.']),
    'Motor Plate': dict(finish='As cut, edges broken', plain=[2.5], material='Aluminium 5052-H32 or 6061-T6, 3.0 sheet', notes=['OLGA Rail.', 'Laser cut, countersinks afterwards. One hole dia 2.5 is a spare, no thread.', 'The small round notch in one long edge is a mark for the motor plug.', 'Flat within 0.1.']),
    'Deck': dict(finish='Anodised black', material='Aluminium 5052, 1.5 sheet', notes=['Laser cut. The two tongues must stay springy: no burr in the slits.', 'Flat within 0.3.']),
} | dict(TD.DRAW)

# The springs get longer and shorter, so they are no rigid bodies: in Fusion each one is fixed to the group that holds its origin, at its first length
_SPR = [k for k in groups(0) if k.startswith('spr')]
JOINTS, LINKS, DRIVE = fusion(lambda o: {k: f for k, f in groups(o).items() if k not in _SPR}, OPENINGS)
JOINTS = JOINTS + [('slide', f'{k} fixed', k, 'body', groups(OPENINGS[0])[k][0], 'x', (0.0, 0.0)) for k in _SPR]
ROBOT = dict(motor='pinion', fingers=('finR', 'finL'), spring=((0, 21.8), (70, 38.6), (140, 55.4)))          # N on every finger, from motion.json (calc.py of RAIL DRIVE)
