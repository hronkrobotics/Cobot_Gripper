"""OLGA Link: the whole gripper. Drive half: table_drive.py, body half: table_body.py, fingers: common/fingers.py.   python ../cadkit/asm.py link check
Openings above 140 mm mean parked: the arms stay at 140, the cam is that much further (143 = 3 degrees)."""
import gdt_link_printed
import gdt_metal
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
_JOIN = ('Knuckle Seat', 'nut_m5_flange', 'shim_5x7x0.5', 'dowel_5x36', 'Pin Cap', 'spring_9657k517', 'Spring Post', 'Spring Tube')      # step 4 fills the arms, step 5 joins them
CH = list(TB.CH) + [(g, n, f, 5 if n in _JOIN and k == 4 else k) for g, n, f, k in TD.CH] + [(g, n, f, 12) for g, n, f, k in _f[1]]
FITS = list(TB.FITS) + list(TD.FITS) + list(_f[2])
# order numbers read on the maker pages 2026-12-25, used where a half of the table names none. Main pull of the arms for the print check
_BOM = {'m2.5x5_csk': 'McMaster 91294A012', 'm2.5x8_csk': 'McMaster 91294A035', 'm4x10_csk': 'McMaster 91294A190',
        'm5x16_cap': 'McMaster 91290A232', 'm5_washer': 'DigiKey H769-ND', 'nut_m5_flange': 'McMaster 90374A111', 'standoff_m4_8': 'hex sleeve M4 x 8, 7 across flats, steel',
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
DRAW = {                                                               # the GD&T of these parts: gdt_metal.py, common/gdt_shared.py
    'Robot Plate': S.DRAW['Robot Plate'], 'Foot Strip': S.DRAW['Foot Strip'],
    'Motor Plate': dict(material='Aluminium 5052-H32 or 6061-T6, 3.0 sheet', finish='As cut, edges broken', threads={2.5: 'M3'},
                        notes=['OLGA Link. This plate is not the same as the Motor Plate of OLGA Rail.', 'Laser cut, all holes in one run with the outline. The countersinks and the M3 thread may be made by hand after cutting.',
                               'Countersinks: 5.0 +/-0.2 (motor), 6.6 +/-0.3 (shell).', 'The shop need not straighten the sheet: 0.45 out of flat as cut is accepted. The buyer presses it flat to 0.1.', 'Cut walls may slope about 2 degrees, hole sizes count on the narrow side.']),
    'Cam Disc': dict(material='Aluminium 7075-T6', finish='Hard anodised black, layer 0.05 +/-20 %, half of it grows outward', plain=[2.0], tol={14.9: '0/-0.05'},
                     notes=['Hard anodise per MIL-A-8625 Type III. It moves every face outward by about 0.025. The frames count before and after it.',
                            f'Both grooves {D.GROOVE_W:.2f} +0.05/0 wide BEFORE anodising, 13.04 to 13.11 when finished. A 13.00 bearing must roll through the whole groove without jamming.', 'Boss: 14.90 0/-0.05 is the size AFTER anodising. Turn it about 0.05 smaller.',
                            'The two grooves are different curves. Take them from the STEP file, not from this drawing.', 'Grooves and the three screw holes have the same datums: they are one pattern (simultaneous requirement). Cut them in one clamping, else tell us.',
                            'Countersinks 5.7 0/-0.3. Their cutter must not touch the groove walls.', 'Groove walls Ra 1.6 or better, groove edges broken 0.2 to 0.3, not more.', 'The blind dot dia 2 x 0.5 on the front is needed: it marks the closed hand.']),
    **{'Lever Plate ' + q: dict(material='Aluminium 7075-T6', finish='Bead blasted, anodised black. Pin holes 5 and 8: masked, or reamed after anodising', threads={2.05: 'M2.5'}, plain=[5.0], tol={8.0: '+0.05/+0.01', 5.0: '+0.05/+0.01'},
                                notes=[f'{q.upper()} part, one piece. The {o.upper()} part has the same outline and its countersinks on the other face, do not mix them up. A tag {q[0]} is welcome.', 'All sizes count after anodising.', 'All four countersinks on the face opposite of datum A: three 8.8 +/-0.3, one 3.4 +0.2/0.',
                                       'Drill and ream the holes 5 and 8 in one clamping, datum A down.', 'Thickness 4 +/-0.1.']) for q, o in (('Right', 'Left'), ('Left', 'Right'))},
}
for _n, _g in gdt_metal.GDT.items():
    DRAW[_n] = {**DRAW[_n], 'gdt': _g}
DRAW |= gdt_link_printed.GDT                                           # GD&T of the printed parts
# for printing.py: parts that must shrink the same way. Reasons: tolerances/README.md
TOGETHER = [('Hard Finger 62',), ('Inner Arm Right', 'Outer Arm Right'), ('Inner Arm Left', 'Outer Arm Left')]
ONE_PRINTER = ('Back Shell', 'Front Shell')
DRAW.update(getattr(TD, 'DRAW', {}))
