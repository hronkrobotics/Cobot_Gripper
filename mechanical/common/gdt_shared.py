"""GD&T of the metal parts that both hands share, and of the UR Adapter, per ASME Y14.5-2018. How to write entries: cadkit/DRAWINGS.md, chapter "GD&T". olga_shared.py takes them into its DRAW.
Coordinates: axes of the part scripts. Every value = what the function allows, checked against the published figures in tolerances/process.json. Nothing is measured yet."""

_M6 = [(17.68, 17.68), (17.68, -17.68), (-17.68, 17.68), (-17.68, -17.68)]
_M8 = [(34.64, 20), (0, 40), (-34.64, 20), (-34.64, -20), (0, -40), (34.64, -20)]

GDT = {
    # no (M) behind B: no feature needs the extra room. Never behind C: the pin sits without play
    'Robot Plate': dict(
        datums=[
            dict(letter='A', on=('face', (0, -23, 0)), what='Back face, it sits on the robot flange', how='Lay it on float glass'),
            dict(letter='B', on=('hole', (0, 0, 1.5), 31.6), what='Recess 31.6, the ring in it finds the middle of the flange', how='The printed ring in the recess'),
            dict(letter='C', on=('hole', (25, 0, 4), 6), what='Hole for the 6 mm dowel pin, it sets the turn', how='The dowel pin in its hole'),
            dict(letter='D', on=('face', (19.6, -6, 8)), view='right', what='Front face, the shells and their strips are set from here', how='Lay it on float glass'),
        ],
        frames=[
            dict(on=('face', (0, -23, 0)), char='flatness', zone=0.05, m=1),
            dict(on=('hole', (0, 0, 1.5), 31.6), size='31.6 +0.1/0', char='perpendicularity', zone=0.05, refs=['A']),
            dict(on=('hole', (25, 0, 4), 6), char='position', zone=0.1, refs=['A', 'B'], also=dict(char='perpendicularity', zone=0.03, refs=['A']), m=[2, 3, 4]),
            dict(on=('holes', [(x, y, 1) for x, y in _M6], 6.6), n=4, size='6.6 +0.2/0', char='position', zone=0.3, mod='M', refs=['A', 'B', 'C'], m=5),
            dict(on=('faces', [(-17.41, -13.33, 3.7), (17.95, -13.33, 3.7), (-17.41, 13.33, 3.7), (17.95, 13.33, 3.7)]), n=4, char='profile', zone=0.2, refs=['A'], m=6, note='seats of the M6 heads, 3.7 BASIC from A'),
            dict(on=('face', (19.6, -6, 8)), char='parallelism', zone=0.1, refs=['A'], view='right'),
            dict(on=('face', (-35.2, 0, 4)), char='profile', zone=0.2, refs=['A', 'B', 'C'], around=True, m=7, view='back', note='whole outline'),
            dict(on=('holes', [(30, 12, 5), (30, -12, 5), (-30, 12, 5), (-30, -12, 5)], 3.3), n=4, char='position', zone=0.2, mod='P4.8', refs=['A', 'B', 'C'], also=dict(char='position', zone=0.1, mod='P4.8', refs=['D']), m=[8, 9], note='lower frame: 3.0 BASIC from D, and to each other'),      # a second plate must fit the strips of the same hand: +/-0.05 each
        ],
        measure=[
            ('Back face', 'Float glass, 0.05 feeler. Then on the robot, screws tight', 'The feeler does not go under. No light under the edge', 'Up to 0.1: rub it on 240 paper that lies on the glass. More: send it back'),
            ('Pin hole 6', 'The real 6 mm pin', 'Goes in with firm thumb pressure', 'Does not go in: turn a hand reamer 6 H7 through once, with a drop of oil. Falls through: Loctite 638'),
            ('Pin square', 'Pin in the plate, 5.5 out, small square beside it', 'No light', 'Hold the pin square in Loctite 638. Tight pin: send the plate back'),
            ('Pin to recess', 'Ring and pin in the back face, caliper over both, once ring pushed to the pin, once away, take the middle', 'Half of the measured ring + 28.0, within 0.1 (ring 31.4: 43.6 to 43.8)', 'Send it back'),
            ('Four M6 holes', 'Robot flange, pin and ring in', 'All four screws start by hand', 'Open the hole that does not meet to 7.0'),
            ('M6 seats', 'M6 x 10 in its hole, caliper', '5.9 to 6.7 stand out of the back face. Compare with the depth in your robot', 'Grind the tip of the screw'),
            ('Outline', 'Caliper, then the printed foot', '70.2 to 70.6 and 57.8 to 58.2. It goes into the foot by hand', 'Too big: file it'),
            ('Four M4 threads', 'The foot with its strips, four M4 screws', 'All start by hand', 'Glue the strips of both hands with this plate as the gauge. Second plate later: open the strip hole to 4.5'),
            ('Threads to each other and to the front face', 'M4 screws in both threads of one side, caliper over and between them, then from the front face', '23.9 to 24.1 apart, middle 2.95 to 3.05 below the front face', 'Use it for the first hand, its strips are glued to match. As a second plate: see line 8'),
        ]),
    'Foot Strip': dict(zero='BC',                                      # the hole counts from the middle planes, not from an edge
        datums=[
            dict(letter='A', on=('face', (-7, 0, 0)), what='Back face, it is glued to the floor of its pocket', how='Lay it on float glass, countersink up'),
            dict(letter='B', on=('tab', (0, 0, 1.5), 9.4), size='[9.4]', view='right', what='Middle of the height 9.4', how='Caliper to both long edges'),
            dict(letter='C', on=('tab', (0, 0, 1.5), 23.8), size='[23.8]', what='Middle of the length 23.8', how='Caliper to both ends'),
        ],
        frames=[
            dict(on=('face', (-7, 0, 0)), char='flatness', zone=0.1, m=1, note='after the buyer has pressed it flat'),
            dict(on=('face', (5, 4.7, 1.5)), char='profile', zone=0.2, refs=['A'], around=True, m=1, note='whole outline'),
            dict(on=('hole', (0, 0, 0.3), 4.3), size='4.3 +/-0.1', char='position', zone=0.3, refs=['A', 'B', 'C'], m=[2, 3]),
        ],
        measure=[
            ('Strip in its pocket, dry', 'The printed shell, a ruler', 'It drops in and lies flush or up to 0.3 below the face', 'Stands out: rub the back on 120 paper on glass. Too long: file the end at the parting line'),
            ('Hole in the middle', 'Caliper from the edge of the hole to both ends and both long edges', 'Left and right equal within 0.3', 'Turn the strip round and try again, else file'),
            ('Countersink', 'An M4 screw, a ruler over the strip', 'The ruler does not touch the head', 'Turn the countersink a little deeper by hand'),
        ]),
    'UR Adapter': dict(
        basic=[dict(a=('face', (0, 30, 0)), b=('face', (0.35, -45.81, 5.6)), value=5.6, view='section')],
        datums=[
            dict(letter='A', on=('face', (0, 30, 0)), what='Back face, it sits on the robot flange', how='Lay it on float glass'),
            dict(letter='B', on=('hole', (0, 0, 1.5), 50.1), what='Recess 50.1, the ring in it finds the middle of the flange', how='The 50 mm ring in the recess'),
            dict(letter='C', on=('slot', (40, 0, 4), 8.08), what='Slot for the 8 mm dowel pin, it sets the turn', how='The dowel pin in the slot'),
        ],
        frames=[
            dict(on=('face', (0, 30, 0)), char='flatness', zone=0.1, m=1),
            dict(on=('hole', (0, 0, 1.5), 50.1), size='50.1 +0.1/0', char='perpendicularity', zone=0.05, refs=['A']),
            dict(on=('slot', (40, 0, 4), 8.08), size='8.08 +0.05/0', char='position', zone=0.1, refs=['A', 'B'], m=3),
            dict(on=('face', (0, 24, 12)), char='parallelism', zone=0.1, refs=['A'], m=1),
            dict(on=('holes', [(x, y, 2) for x, y in _M8], 9), n=6, size='9 +0.2/0', char='position', zone=0.4, mod='M', refs=['A', 'B', 'C'], m=4),
            dict(on=('faces', [(x * 34.19 / 40, y * 34.19 / 40, 5.6) for x, y in _M8]), n=6, char='profile', zone=0.2, refs=['A'], m=2, view='front', note='seats of the M8 heads'),
            dict(on=('hole', (0, 0, 10), 31.6), size='31.6 +0.1/0', char='position', zone=0.2, refs=['A', 'B'], m=5),
            dict(on=('hole', (25, 0, 6), 6), char='position', zone=0.1, refs=['A', 'B', 'C'], also=dict(char='perpendicularity', zone=0.03, refs=['A']), m=5),
            dict(on=('holes', [(x, y, 6) for x, y in _M6], 5), n=4, char='position', zone=0.2, mod='P3.7', refs=['A', 'B', 'C'], m=5, view='front'),
        ],
        measure=[
            ('Back and front face', 'Float glass, 0.1 feeler, then caliper at four places of the rim', 'The feeler does not go under. Thickness equal within 0.1', 'Up to 0.2: rub it on 240 paper that lies on the glass. More: send it back'),
            ('M8 seats', 'M8 x 12 in its hole, caliper', '6.8 at most stand out of the back face', 'Grind the tip of the screw'),
            ('Slot', 'The real 8 mm pin', 'Slides along by hand, hardly moves sideways', 'Tight: 400 paper round a 7 mm rod'),
            ('Six M8 holes', 'Robot flange, pin and ring in', 'All six screws start by hand', 'Open the hole that does not meet to 9.5'),
            ('Front side', 'The Robot Plate with ring, pin and four M6', 'Pin and screws go in by hand, no light under the plate', 'Pin does not go in: ream both holes together with 6 H7'),
        ]),
}
