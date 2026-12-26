"""GD&T of the metal parts of OLGA Rail, per ASME Y14.5-2018. How to write entries: cadkit/DRAWINGS.md, chapter "GD&T". Material, finish and notes stand in table.py.
Coordinates: axes of the part scripts = world frame, closed hand, right jaw.
Every value = what the function allows, checked against the published figures in tolerances/process.json. Nothing is measured yet."""

GDT = {
    # the eight holes hang the jaw on the rail. Their height below the finger seat D sets the height of the fingertip, a pattern that is tilted against D leans the finger: so both lines name D.
    # tolerances/rail_guides.py counts with 11.1 +/-0.1 below the seat, made_parts.py with 0.05 to each side inside a group
    'Jaw': dict(zero='C',                                              # X counts from the groove, Y from the lower face B
        basic=[dict(a=('face', (-36, 20.1, 95.4)), b=('face', (15.7, 23.05, 93.5)), value=2.95, view='right')],
        datums=[
            dict(letter='A', on=('face', (-36, 20.1, 95.4)), what='Back of the thin plate, it sits on the two rail blocks', how='Lay the plate on float glass, the neck hangs over the edge'),
            dict(letter='B', on=('face', (18.5, 18.8, 84.3)), what='Lower face, the rack is screwed to it', how='Caliper jaw or square against this face'),
            dict(letter='C', on=('slot', (30, -2.6, 105.4), 6.05), what='Middle of the cross groove for the key of the finger', how='A 6.0 mm drill shank in the groove'),
            dict(letter='D', on=('face', (5, 0, 106.5)), what='Finger seat, the foot of the finger stands on it', how='Lay it on float glass'),
        ],
        frames=[
            dict(on=('face', (-36, 20.1, 95.4)), char='flatness', zone=0.1, also=dict(char='flatness', zone=0.05), m=[1, 2], note='lower frame: EACH of the 2 areas with four holes'),
            dict(on=('face', (18.5, 18.8, 84.3)), char='perpendicularity', zone=0.1, refs=['A']),
            dict(on=('slot', (30, -2.6, 105.4), 6.05), size='6.05 +0.05/0', char='perpendicularity', zone=0.1, refs=['A', 'B'], m=8),
            dict(on=('holes', [(x, 18, z) for x in (-61, -51, -21, -11) for z in (87.9, 102.9)], 3.4), n=8, size='3.4 +0.1/0', char='position', zone=0.2, refs=['A', 'D', 'C'], lower=dict(zone=0.1, refs=['A', 'D']), m=[3, 4]),
            dict(on=('face', (15.7, 23.05, 93.5)), char='profile', zone=0.1, refs=['A'], m=5),
            dict(on=('holes', [(-66.56, 17.55, 87), (-34.56, 17.55, 87), (-2.56, 17.55, 87)], 2.5), n=3, char='position', zone=0.2, mod='P6.5', refs=['A', 'B', 'C'], m=6),
            dict(on=('face', (5, 0, 106.5)), char='profile', zone=0.2, refs=['A', 'B'], also=dict(char='parallelism', zone=0.05, refs=['A', 'B']), m=7, note='lower frame: EACH ELEMENT along X'),
            dict(on=('hole', (13.86, 0, 103.2), 4.2), char='position', zone=0.2, mod='P8.5', refs=['A', 'B', 'C'], view='top'),
            dict(on=('holes', [(32.5, 18, 87.7), (32.5, 18, 94.1)], 3.4), n=2, size='3.4 +0.1/0', char='position', zone=0.2, refs=['A', 'B', 'C']),
            dict(on=('face', (-70.4, 17.5, 93.4)), char='profile', zone=0.2, refs=['A', 'B', 'C']),
        ],
        measure=[
            ('Back of the plate', 'Float glass, feelers 0.05 and 0.1', '0.05 does not go under beside the four holes of one block, 0.1 nowhere', 'Up to 0.1: kitchen foil 0.015 under the shims of the low corner. Do not bend it. Over 0.1: send it back'),
            ('Run on the rail, the real test', 'Jaw on its two blocks, eight screws tight', 'Runs over the whole rail as light as the blocks alone', 'Loosen the four screws of one block. If it gets light, put foil under the shims there'),
            ('Eight block holes', 'All eight screws, loose', 'All start by hand. 2.0 to 2.8 stand out of jaw and shim. Heads 0.4 above the face at most', 'Head too high: open this countersink a little'),
            ('Tilt of the hole pattern', 'Bare jaw on the rail, caliper from the rail edge to both ends of the finger seat', 'Equal within 0.15', 'Loosen the eight screws, press the seat straight, tighten. Then foil under the finger'),
            ('Step from plate to neck', 'Glass under the neck, the 2.95 gauge under the far end of the plate, 0.05 feeler', 'The feeler does not go between plate and gauge, the neck lies flat', 'Change the shims under the blocks'),
            ('Three rack threads', 'The rack and its three screws', 'All start by hand', 'Open the hole in the soft foot of the rack to 3.8'),
            ('Finger seat to rack face', 'Caliper beside the neck', '22.1 to 22.3, both ends along X equal within 0.05', 'Foil under one end of the finger'),
            ('Cross groove', '6.0 and 6.2 mm drill shanks, depth rod', '6.0 goes in, 6.2 does not. At least 2.1 deep', 'Too narrow or not deep enough: file the key of the finger, not the groove'),
        ]),
    'Hub': dict(
        datums=[
            dict(letter='A', on=('face', (10.3, -5.1, 71.5)), what='Lower face of the flange, it lies on the motor disc', how='Put the hub on the motor'),
            dict(letter='B', on=('shaft', (0, 0, 70.9), 14.94), what='Lower boss, it sits in the recess of the motor disc', how='The recess of the motor holds it'),
        ],
        frames=[
            dict(on=('face', (10.3, -5.1, 71.5)), char='flatness', zone=0.05, m=1),
            dict(on=('shaft', (0, 0, 70.9), 14.94), size='14.94 +/-0.02', char='perpendicularity', zone=0.05, refs=['A'], m=1),
            dict(on=('shaft', (0, 0, 78.85), 11.965), size='11.965 +/-0.02', char='total_runout', zone=0.05, refs=['A', 'B'], view='right', m=[2, 4]),
            dict(on=('holes', [(5.71, -12.24, 71.93), (7.74, 11.06, 71.93), (-13.45, 1.18, 71.93)], 2.8), n=3, size='2.8 +0.1/0', char='position', zone=0.1, refs=['A', 'B'], m=[3, 5]),
        ],
        measure=[
            ('Boss and lower face', 'The motor, 0.05 feeler', 'The boss goes in by hand and moves sideways less than 0.1. The feeler does not go under the flange', 'Too loose: one turn of adhesive aluminum foil round the boss'),
            ('Stem', 'Caliper at three heights, then the gear', '11.95 to 11.98. The gear slides on by hand', 'Too tight: 400 paper while the hub turns in a drill'),
            ('Screws, length', 'Screw in its hole, caliper', '5.9 at most stand out of the lower face', 'Grind the tip'),
            ('Runs true', 'Pointer in a block. First the bare motor disc, then hub and dry gear, at both ends of the teeth', 'Hub and gear add 0.1 at most', 'Loosen the three screws, tap the hub toward the middle, tighten in turns'),
            ('Three screw holes', 'The three screws M2.5 x 8', 'All start by hand before one is tight', 'Open the hole that does not meet to 3.0'),
        ]),
    'Motor Plate': dict(
        datums=[
            dict(letter='A', on=('face', (-22.3, -1.7, 70.5)), what='Lower face, the motor lies on it', how='Lay it on float glass, countersinks up'),
            dict(letter='B', on=('hole', (0, 0, 72), 38.4), size='38.4 +/-0.1', what='Large bore', how='Middle of the bore: caliper to both sides'),
            dict(letter='C', on=('face', (35, 0, 72)), what='Straight side edge, it sets the turn of the plate', how='Push it against a straight edge'),
        ],
        frames=[
            dict(on=('face', (-22.3, -1.7, 70.5)), char='flatness', zone=0.1, m=1, note='after the buyer has pressed it flat'),
            dict(on=('face', (35, 0, 72)), char='profile', zone=0.2, refs=['A', 'B'], m=5, view='front'),
            dict(on=('holes', [(23.66, -2.07, 71.47), (-13.62, -19.45, 71.47), (-10.04, 21.52, 71.47)], 2.9), n=3, size='2.9 +/-0.1', char='position', zone=0.3, refs=['A', 'B', 'C'], m=[2, 3, 4]),
            dict(on=('face', (-35, 0, 72)), char='profile', zone=0.2, refs=['A', 'B', 'C'], m=5, note='whole outline with the notches, without edge C'),
        ],
        measure=[
            ('Lower face', 'Float glass, 0.1 feeler, countersinks up', 'The feeler does not go under', 'Bend it flat by hand over the edge of a table'),
            ('Three motor holes', 'The motor and three M2.5 x 8', 'All three screws start by hand before one is tight', 'Drill the hole that does not meet to 3.1 and turn its countersink again'),
            ('Motor screws, length', 'Screw in the plate, caliper', '4.8 at most stand out below, and 0.1 less than the hole in the motor is deep', 'Grind the tip. Do not countersink deeper'),
            ('Screw heads under the racks', '0.1 feeler, trial of step 6', 'It passes between heads and racks at every opening', 'Grind the head flatter'),
            ('Outline and notches', 'Empty closed shells', 'The bare plate slides through the foot and does not stick', 'File the edge that shines'),
        ]),
    'Deck': dict(
        datums=[dict(letter='A', on=('face', (0, 0, 99.5)), what='Upper face, the jaws pass over it', how='Lay it on float glass, do not press')],
        frames=[
            dict(on=('face', (0, 0, 99.5)), char='flatness', zone=0.3, m=[1, 3], note='after the buyer has bent it straight'),
            dict(on=('face', (0, 14.3, 98.7)), char='profile', zone=0.2, refs=['A'], around=True, m=2, note='whole outline with slits and bumps'),
        ],
        measure=[
            ('Flat, both faces', 'Float glass, 0.3 feeler, do not press', 'The feeler does not go under the middle', 'Bend it by hand. In the hand the middle stands 0.1 to 0.2 LOW, never high'),
            ('Outline', 'The empty shells', 'It slides in by hand, both tongues click', 'Sticks: file one long edge. Does not click: widen one notch in the shell by 0.3'),
            ('Air under the jaws', 'A strip of paper on the deck, jaws over the whole stroke', 'The paper stays free', 'Bend the middle lower'),
        ]),
}
