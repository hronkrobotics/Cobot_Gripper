"""GD&T of the metal parts of OLGA Link, per ASME Y14.5-2018. How to write entries: cadkit/DRAWINGS.md, chapter "GD&T". Material, finish and notes stand in table.py.
Coordinates: axes of the part scripts. Cam Disc and Motor Plate: world frame, closed hand. Lever Plates: frame of the right inner arm, both have the same outline, the left one has its countersinks on the other face.
Every value = what the function allows, checked against the published figures in tolerances/process.json. Nothing is measured yet."""



def lever(left):
    """the two plates differ only in the face with the countersinks: y is turned over inside the thickness 23.2 to 27.2"""
    f = lambda y: round(50.4 - y, 2) if left else y
    back = ('face', (0.76, f(23.2), -14.37))
    return dict(
        datums=[
            dict(letter='A', on=back, what='Face WITHOUT countersinks. It lies on the bed of the arm and on the steel sleeves', how='Lay it on float glass'),
            dict(letter='B', on=('hole', (0, 25.2, 0), 8), what='Hole 8 for the pivot pin, the arm turns about it', how='The 8 mm pin in the hole'),
            dict(letter='C', on=('face', (-7.1, 25.2, 30.55)), what='Long straight edge, it lies beside the wall of the bed', how='Push it against a straight edge'),
        ],
        frames=[
            dict(on=back, char='flatness', zone=0.1, m=1, view='right'),
            dict(on=('hole', (0, 25.2, 0), 8), size='8 +0.05/+0.01', char='perpendicularity', zone=0.03, refs=['A'], m=[2, 3]),
            dict(on=('face', (-7.1, 25.2, 30.55)), char='profile', zone=0.2, refs=['A', 'B'], m=6),
            dict(on=('hole', (3.32, 25.2, -26.64), 5), size='5 +0.05/+0.01', char='position', zone=0.1, refs=['A', 'B', 'C'], also=dict(char='perpendicularity', zone=0.03, refs=['A']), m=[2, 3, 4, 5]),
            dict(on=('holes', [(-0.9, f(24.05), 27), (-0.9, f(24.05), 39.5), (-0.9, f(24.05), 52)], 4.4), n=3, size='4.4 +0.1/0', char='position', zone=0.2, refs=['A', 'B', 'C'], m=7),
            dict(on=('hole', (0, f(24.81), 13), 2.05), char='position', zone=0.3, refs=['A', 'B', 'C']),
            dict(on=('face', (5.3, 25.2, 31.69)), char='profile', zone=0.2, refs=['A', 'B', 'C'], m=6, note='whole outline, without edge C'),
        ],
        measure=LEVER_MEASURE)


# the roller presses with its whole width only when both pins stand square. 0.05 off at the hole 5 moves the finger by 0.19 at most
LEVER_MEASURE = [
    ('Back face', 'Float glass, 0.1 feeler, countersinks up', 'It does not rock, the feeler does not go under', 'Press it straight in a vise between two pieces of wood'),
    ('Pin holes 8 and 5', 'The real pins and a 0.05 feeler strip', 'The pins go in by hand. The strip beside the pin does not go in', 'Too tight: turn a hand reamer 8 H7 or 5 H7 through. Loose up to 0.1: Loctite 638 fills it, hold the pin square'),
    ('Pins square', 'Pin dry in its hole, small square on the plate', 'No light gap that takes a 0.05 feeler', 'Hold the pin square while the glue sets'),
    ('Distance of the pins', 'Caliper over both pins, once pushed apart, once together, take the middle', '33.29 to 33.39', 'Send it back. Or use it if both plates are equal within 0.05'),
    ('Left and right', 'Both plates, faces A together, one pin through both holes 8, one through both holes 5', 'Both pins go through', 'Measure both distances. Send back the one that is off'),
    ('Outline', 'The inner arm', 'The plate goes into its bed by hand', 'Sand the bed, not the plate'),
    ('Countersinks', 'One M4 screw in each hole, a ruler over it', 'The ruler does not touch the head', 'Turn the countersink a little deeper by hand'),
]

GDT = {
    # one finger moves 2.9 to 3.75 times as far as the line of the groove is off. 0.10 costs at most 0.19 mm there, the lever hole 0.19 too, 1.0 is allowed.
    # tolerances/link_drive.py counts with +/-0.05 for the groove line, that is this 0.10
    'Cam Disc': dict(
        basic=[dict(a=('face', (10.5, 12.4, 57.7)), b=('face', (1.42, 17.5, 69.34)), value=5.1, view='section')],
        datums=[
            dict(letter='A', on=('face', (10.5, 12.4, 57.7)), what='Ring face of the boss 34.8, it lies on the turning disc of the motor', how='Put the cam on the motor disc, boss down'),
            dict(letter='B', on=('shaft', (0, 11.7, 58.8), 14.9), what='Centering boss 14.90, it sits in the recess of the motor disc', how='The recess of the motor holds it. Alone: caliper over the boss'),
        ],
        frames=[
            dict(on=('face', (10.5, 12.4, 57.7)), char='flatness', zone=0.05, m=3),
            dict(on=('shaft', (0, 11.7, 58.8), 14.9), n=1, size='14.9 0/-0.05', char='perpendicularity', zone=0.05, refs=['A'], m=2),
            dict(on=('faces', [(-12.3, 20.1, 37.81), (-10.7, 20.1, 62.06)]), n=2, char='profile', zone=0.1, refs=['A', 'B'], around=True, also=dict(char='perpendicularity', zone=0.05, refs=['A']), m=[1, 5], view='front', note='both grooves, local width 13.10 +0.05/0. Lower frame: EACH ELEMENT'),
            dict(on=('faces', [(1.42, 17.5, 69.34), (-9.03, 17.5, 50.5)]), n=2, char='profile', zone=0.2, refs=['A'], note='groove floors'),
            dict(on=('holes', [(7.94, 13.92, 69.72), (-13.43, 13.92, 60.21), (5.49, 13.92, 46.47)], 2.8), n=3, size='2.8 +0.1/0', char='position', zone=0.1, refs=['A', 'B'], m=6),
            dict(on=('face', (-6.68, 22.2, 61.78)), char='circular_runout', zone=0.2, refs=['A', 'B'], m=4),
        ],
        measure=[
            ('Width of both grooves', '13.00 bearing (695) and a 0.15 feeler strip', 'The bearing rolls through both by hand. The strip beside it does NOT go in, at five places', 'Bearing jams: send it back, do not file the hard layer. Strip goes in: use it only if you accept more finger play'),
            ('Boss in the motor', 'The motor', 'Goes in by hand, moves sideways 0.1 at most', 'Loose: three equal strips of paper round the boss while you tighten the screws'),
            ('Ring face', 'Cam on the motor disc, no screws, 0.05 feeler', 'Press on the rim at four places: it does not rock. The feeler does not go under the ring', 'Look for a chip or a burr first, then send it back'),
            ('Wobble of the front', 'Cam screwed to the motor, a pointer 0.4 in front of it. Measure the bare motor disc the same way first', 'The gap changes by 0.2 at most, plus what the motor disc does alone', 'Clean the ring face. Turn the cam by one screw hole: if the high place goes with it, it is the cam'),
            ('Line of the grooves', 'Finished hand at 0, 35, 70, 105 and 140 mm, caliper from each finger to the middle of the shell', 'Left and right agree within 1.0', 'Same difference everywhere: move the motor plate. It changes: try other lever plates, then send the cam back'),
            ('Three screw holes', 'The three screws M2.5 x 8', 'All start by hand before one is tight', 'Do not drill the hard layer, ask the shop'),
        ]),
    'Lever Plate Right': lever(False), 'Lever Plate Left': lever(True),
    'Motor Plate': dict(
        datums=[
            dict(letter='A', on=('face', (-25.4, 11.4, 51.7)), what='Rear face, motor and back shell lie on it', how='Lay it on float glass, countersinks up'),
            dict(letter='B', on=('hole', (0, 12.9, 58.8), 38.6), size='38.6 +/-0.1', what='Large bore', how='Middle of the bore: caliper to both sides'),
            dict(letter='C', on=('hole', (0, 11.8, 96.5), 3.4), what='Upper hole for the back shell, it sets the turn of the plate', how='Its screw or a 3.4 mm drill shank'),
        ],
        frames=[
            dict(on=('face', (-25.4, 11.4, 51.7)), char='flatness', zone=0.1, m=1, note='after the buyer has pressed it flat'),
            dict(on=('holes', [(-13.62, 11.8, 39.35), (-10.04, 11.8, 80.32), (23.66, 11.8, 56.73)], 2.9), n=3, size='2.9 +/-0.1', char='position', zone=0.3, refs=['A', 'B', 'C'], m=[2, 3]),
            dict(on=('holes', [(40.2, 11.8, 46), (-40.2, 11.8, 46), (0, 11.8, 96.5)], 3.4), n=3, size='3.4 +/-0.1', char='position', zone=0.3, refs=['A', 'B'], m=4),
            dict(on=('face', (10.89, 12.9, 90.66)), char='profile', zone=0.2, refs=['A', 'B', 'C'], around=True, note='whole outline'),
        ],
        measure=[
            ('Rear face', 'Float glass, 0.1 feeler, countersinks up', 'The feeler does not go under anywhere', 'Bend it flat by hand over the edge of a table'),
            ('Three motor holes', 'The motor and three M2.5 x 8', 'All three screws start by hand before one is tight', 'Drill the hole that does not meet to 3.1 and turn its countersink again'),
            ('Motor screws, length and heads', 'Screw in the plate, caliper', '4.4 to 4.8 stand out of the rear face, and 0.1 less than the hole in the motor is deep. Heads 0.5 above the plate at most', 'Too long: grind the tip. Too short: turn the countersink a little deeper'),
            ('Three shell holes', 'Back shell with the motor, feeler gauge', 'Gap between motor and round opening equal all round within 0.1', 'Warm the insert that pulls the plate and let the plate move it'),
        ]),
}
