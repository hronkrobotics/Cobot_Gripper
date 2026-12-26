"""OLGA Link: the whole gripper. Drive half: table_drive.py, body half: table_body.py, fingers: common/fingers.py.   python ../cadkit/asm.py link check
Openings above 140 mm mean parked: the arms stay at 140, the cam is that much further (143 = 3 degrees)."""
import olga_camera
import olga_shared as S
import params as D
import table_body as TB
import table_drive as TD
from fingers import finger_parts
from joints import fusion

NAME, DOC = 'link', 'OLGA Link'
OPENINGS = (0, 35, 70, 105, 140)
groups = TD.groups
_f = finger_parts('hard', 62, step=12)
PARTS = dict(_f[0]) | TD.PARTS | TB.PARTS
_JOIN = ('Knuckle Seat', 'insert_m5', 'shim_5x7x0.5', 'dowel_5x36', 'Pin Cap', 'spring_9657k517', 'Spring Post', 'Spring Tube')      # step 4 fills the arms, step 5 joins them
CH = list(TB.CH) + [(g, n, f, 5 if n in _JOIN and k == 4 else k) for g, n, f, k in TD.CH] + [(g, n, f, 12) for g, n, f, k in _f[1]]
FITS = list(TB.FITS) + list(TD.FITS) + list(_f[2])
# order numbers read on the maker pages 2026-12-25, used where a half of the table names none. Main pull of the arms for the print check
_BOM = {'m2.5x5_csk': 'McMaster 91294A012', 'm2.5x8_csk': 'McMaster 91294A035', 'm4x10_csk': 'McMaster 91294A190',
        'm5x16_cap': 'McMaster 91290A232', 'm5_washer': 'DigiKey H769-ND', 'insert_m5': 'McMaster 94459A775', 'standoff_m4_8': 'hex sleeve M4 x 8, 7 across flats, steel',
        'Hard Finger 62': 'print it: PETCF', 'TPU Pad 62': 'print it: TPU'}
for _n, _b in _BOM.items():
    if _n in PARTS and PARTS[_n].get('bom') in (None, '', _n, _b.split()[-1]):
        PARTS[_n] = dict(PARTS[_n]) | {'bom': _b}
for _n in ('Inner Arm Right', 'Inner Arm Left', 'Outer Arm Right', 'Outer Arm Left', 'Hard Finger 62'):
    PARTS[_n] = {'load': 'z'} | PARTS[_n]


# Springs change their length, Fusion cannot do that: it shows a spring of the right length for 0, 70 and 140 mm (cadkit/springs.py).
# Posts turn on the inner arm, tubes on the outer arm, and both slide in each other.
JOINTS, LINKS, DRIVE = fusion(lambda o: {k: f for k, f in groups(o).items() if k not in ('sprR', 'sprL')}, OPENINGS)

# simulation: python ../cadkit/export_robot.py link
ROBOT = dict(motor='cam', fingers=('finR', 'finL'), spring=tuple((o, round(D.spring_pad(o), 1)) for o in range(0, 141, 20)),
             camera=olga_camera.eye(*olga_camera.AIM[('link', 62)]), motor_data=dict(efficiency=D.EFF))

# workshop drawings: python ../cadkit/drawing.py link
FINISH = 'Break all sharp edges 0.2 to 0.4. No scratches on the outside faces.'
_DISTANCE = 'Distance of the two pin holes (5 and 8): {:.2f} +/-0.05.'.format(D.LEV_R)
DRAW = {
    'Robot Plate': S.DRAW['Robot Plate'], 'Foot Strip': S.DRAW['Foot Strip'],
    'Motor Plate': dict(material='Aluminium 5052-H32 or 6061-T6, 3.0 sheet', finish='As cut, edges broken', threads={2.5: 'M3'},
                        notes=['OLGA Link. This plate is not the same as the Motor Plate of OLGA Rail.', 'Laser cut. The countersinks and the M3 thread may be made by hand after cutting.', 'Flat within 0.1.']),
    'Cam Disc': dict(material='Aluminium 7075-T6', finish='Hard anodised black, layer 0.05 (0.025 per side grows outward)', plain=[2.0], tol={14.9: '0/-0.05'},
                     notes=[f'Both grooves {D.GROOVE_W:.2f} +0.05/0 wide BEFORE anodising, 13.05 to 13.10 when finished. A 13.00 bearing must roll through the whole groove without jamming.',
                            'The two grooves are different curves. Take them from the STEP file, not from this drawing. Groove center lines within 0.05 of the STEP file, measured from dia 14.9.',
                            'Groove walls: roughness Ra 1.6 or better, square to the rear face within 0.05.', 'Front face runs flat within 0.05 to the rear boss.', 'Rear boss: 14.90 0/-0.05 is the size AFTER anodising.', 'Three countersunk holes 2.8 on circle 27: position dia 0.1 to the rear boss.', 'The blind dot dia 2 x 0.5 on the front is needed: it marks the closed hand.']),
    **{'Lever Plate ' + q: dict(material='Aluminium 7075-T6', finish='Bead blasted, anodised black. Pin holes 5 and 8: masked, or reamed after anodising', threads={2.05: 'M2.5'}, plain=[5.0],
                        tol={8.0: '+0.01/+0.05', 5.0: '+0.01/+0.05'}, notes=[_DISTANCE, 'Pin holes square to the faces within 0.03 on the thickness.', f'This is the {q.upper()} part. The other one is its mirror image: order one of each.',
                               'Countersinks 90 degrees on one face only. The other face stays flat, steel sleeves stand on it.']) for q in ('Right', 'Left')},
}
DRAW.update(getattr(TD, 'DRAW', {}))
