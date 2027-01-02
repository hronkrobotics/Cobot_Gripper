"""GD&T of the two metal parts that only OLGA Iris has, per ASME Y14.5-2018. How to write entries: cadkit/DRAWINGS.md, chapter "GD&T". Material, finish and notes stand in table.py.
Coordinates: world frame of the hand. The Hub is the one of OLGA Rail with a stem that stands 4 mm higher, so its frames are the same too.
Every value = what the function allows, checked against the published figures in tolerances/process.json. Nothing is measured yet."""

_EARS = [(25.98, 15.0, 72), (-25.98, 15.0, 72), (-18.88, -23.31, 72), (18.88, -23.31, 72)]

GDT = {
    'Hub': dict(
        datums=[
            dict(letter='A', on=('face', (10.3, -5.1, 71.5)), what='Lower face of the flange, it lies on the motor disc', how='Put the hub on the motor'),
            dict(letter='B', on=('shaft', (0, 0, 70.9), 14.94), what='Lower boss, it sits in the recess of the motor disc', how='The recess of the motor holds it'),
        ],
        frames=[
            dict(on=('face', (10.3, -5.1, 71.5)), char='flatness', zone=0.05, m=1),
            dict(on=('shaft', (0, 0, 70.9), 14.94), size='14.94 +/-0.02', char='perpendicularity', zone=0.05, refs=['A'], m=1),
            dict(on=('shaft', (0, 0, 82.85), 11.965), size='11.965 +/-0.02', char='total_runout', zone=0.05, refs=['A', 'B'], view='right', m=[2, 4]),
            dict(on=('holes', [(5.71, -12.24, 71.93), (7.74, 11.06, 71.93), (-13.45, 1.18, 71.93)], 2.8), n=3, size='2.8 +0.1/0', char='position', zone=0.1, refs=['A', 'B'], m=[3, 5]),
        ],
        measure=[
            ('Boss and lower face', 'The motor, 0.05 feeler', 'The boss goes in by hand and moves sideways less than 0.1. The feeler does not go under the flange', 'Too loose: one turn of adhesive aluminum foil round the boss'),
            ('Stem', 'Caliper at three heights, then the gear', '11.95 to 11.98. The gear slides on by hand', 'Too tight: 400 paper while the hub turns in a drill'),
            ('Screws, length', 'Screw in its hole, caliper', '5.9 at most stand out of the lower face', 'Grind the tip'),
            ('Runs true', 'Pointer in a block. First the bare motor disc, then hub and dry gear, at both ends of the teeth', 'Hub and gear add 0.1 at most', 'Loosen the three screws, tap the hub toward the middle, tighten in turns'),
            ('Three screw holes', 'The three screws M2.5 x 8', 'All start by hand before one is tight', 'Open the hole that does not meet to 3.0'),
        ]),
    # the four outer holes only hold the plate: the builder centres the whole motor unit between the three sectors before he tightens them
    'Motor Plate': dict(
        datums=[
            dict(letter='A', on=('face', (-22.3, -1.7, 70.5)), what='Lower face, the motor lies on it', how='Lay it on float glass, countersinks up'),
            dict(letter='B', on=('hole', (0, 0, 72), 38.4), size='38.4 +/-0.1', what='Large bore', how='Middle of the bore: caliper to both sides'),
            dict(letter='C', on=('hole', _EARS[0], 3.4), what='Outer hole at the right, it sets the turn of the plate', how='Its screw or a 3.4 mm drill shank'),
        ],
        frames=[
            dict(on=('face', (-22.3, -1.7, 70.5)), char='flatness', zone=0.1, m=1, note='after the buyer has pressed it flat'),
            dict(on=('holes', [(23.66, -2.07, 71.47), (-13.62, -19.45, 71.47), (-10.04, 21.52, 71.47)], 2.9), n=3, size='2.9 +/-0.1', char='position', zone=0.3, refs=['A', 'B', 'C'], m=[2, 3]),
            dict(on=('holes', _EARS, 3.4), n=4, size='3.4 +/-0.1', char='position', zone=0.3, refs=['A', 'B'], m=4),
            dict(on=('face', (0, -27.4, 72)), char='profile', zone=0.2, refs=['A', 'B', 'C'], around=True, m=5, note='whole outline with the notch'),
        ],
        measure=[
            ('Lower face', 'Float glass, 0.1 feeler, countersinks up', 'The feeler does not go under anywhere', 'Bend it flat by hand over the edge of a table'),
            ('Three motor holes', 'The motor and three M2.5 x 8', 'All three screws start by hand before one is tight', 'Drill the hole that does not meet to 3.1 and turn its countersink again'),
            ('Motor screws, length', 'Screw in the plate, caliper', '4.8 at most stand out below, and 0.1 less than the hole in the motor is deep', 'Grind the tip. Do not countersink deeper'),
            ('Four outer holes', 'The empty body, four M3 x 6 from below', 'All four start by hand, and the plate still moves a little to every side', 'Open the hole that does not meet to 3.8'),
            ('Outline', 'The empty body', 'The bare plate slides up through the foot and does not stick', 'File the edge that shines'),
        ]),
}
