"""GD&T of the printed parts of OLGA Link (ASME Y14.5-2018), for the inspection sheets. link/table.py and link/bench/table.py put it into DRAW.
    python cadkit/drawing.py link inspect          python cadkit/drawing.py link/bench "Arm Jig" out=<folder of link/drawings>
Fields: cadkit/DRAWINGS.md. Coordinates: axes of the part script. Values are checked against tolerances/process.json. Nothing is built or measured yet.
Printed parts that both hands use (fingers, pad, ring, flap, grommet) are not here."""
P, Q, T, R = 'profile', 'perpendicularity', 'position', 'circular_runout'


def D(letter, on, what, how, **k):
    return dict(letter=letter, on=on, what=what, how=how, **k)


def F(on, char, zone, refs='', m=None, **k):
    """one frame: refs 'AB' = datums A, then B. m = key of the line in measure"""
    return dict(on=on, char=char, zone=zone, m=m, **({'refs': list(refs)} if isinstance(refs, str) and refs else {'refs': refs} if refs else {}), **k)


def B(a, b, along=None, value=None, **k):
    return dict(a=a, b=b, value=value, **({'along': along} if along else {}), **k)


def entry(views, datums, frames, general, measure, basic=(), notes=(), **k):
    """measure lines are (key, what, with what, limit, if it does not fit). m= names the key, here it becomes the number of the line"""
    no = {q[0]: i + 1 for i, q in enumerate(measure)}
    num = lambda q: {**q, 'm': [no[s] for s in q['m'].split()]} if isinstance(q.get('m'), str) else {a: b for a, b in q.items() if a != 'm'}
    g = dict(datums=[num(q) for q in datums], frames=[num(q) for q in frames], basic=[num(q) for q in basic], general=dict(zone=general[0], refs=list(general[1])), measure=[q[1:] for q in measure])
    return dict(views=list(views), gdt=g, **({'notes': list(notes)} if notes else {}), **k)


both = lambda x, y, z: [(x, y, z), (-x, y, z)]
SEAT = '16.1 +0.10/-0.08'
PAIR = 'inner and outer seat of this side'

# ================================================================ the two shells
DOOR = [(35.5, -34.45, 17.65), (34.984, -34.45, 37.372), (32.542, -34.45, 39.995), (29.412, -34.45, 43.485), (28.65, -34.45, 52.823), (20.262, -35.3, 79.062)]      # its edge, half of it. It is open below, so no all-around sign
BACK_SHELL = entry(
    ['+y', ['x=46.7', 'x=34.2'], ['+x', '-y']],
    [D('A', ('faces', both(58.05, 18.4, 72.35) + both(54.52, 18.4, 67.82) + both(36.56, 18.4, 29.6) + both(45.43, 18.4, 67.92)), 'Parting plane, 8 faces that count as one', 'Lay the shell with this side on float glass. Nothing stands higher', with_frame=True, view='x=46.7'),
     D('B', ('holes', both(49.4, 13.9, 64.6), 8.9), 'The two sockets for the posts of the Front Shell', 'A straight 8.5 drill shank in each one, between the crush ribs', size='8.9 +0.10/-0.15'),
     D('C', ('faces', both(34.2, -27.09, 13.3)), 'Under sides of the two rear board rails', 'The board is pressed up against them', view='x=34.2'),
     D('D', ('faces', both(29.44, -33.2, 42.61) + both(14.22, -33.2, 83.21)), 'Seat of the rear door, 4 faces that count as one', 'Lay the Rear Door or a straight bar on it', view='x=34.2')],
    [F(('faces', both(58.05, 18.4, 72.35) + both(54.52, 18.4, 67.82) + both(36.56, 18.4, 29.6) + both(45.43, 18.4, 67.92)), P, .3, m='plane', note='8 SURFACES', view='+y'),
     F(('holes', both(49.4, 13.9, 64.6), 8.9), T, .2, 'A', 'sockets', view='+y'),
     F(('holes', [(26.7, -32.03, 81.7), (46.7, -32.03, 78.5)], 16.1), T, .3, 'AB', 'pair pivots', size=SEAT, lower=dict(zone=.15, refs=['A', 'B']), note=PAIR, view='+y'),
     F(('holes', [(-26.7, -32.03, 81.7), (-46.7, -32.03, 78.5)], 16.1), T, .3, 'AB', 'pair pivots', size=SEAT, lower=dict(zone=.15, refs=['A', 'B']), note=PAIR, view='+y'),
     F(('faces', both(26.79, -34.4, 88.68) + both(47.15, -34.4, 85.44)), P, .5, 'A', 'floor', note='floors of the seats', view='+y'),
     F(('faces', [(0, 11.4, 88.39), (0, 11.4, 101.55), (45.02, 11.4, 49.78), (-45.02, 11.4, 49.78)]), P, .3, 'A', 'carry', note='faces under the motor plate', view='+y'),
     F(('holes', both(40.2, 7.4, 46) + [(0, 7.4, 96.5)], 4), T, .4, 'AB', 'insert', size='4 +0.10/-0.15', mod='P3', note='measured with the insert in', view='+y'),
     F(('faces', both(25.56, -31, 68.11) + both(27.2, -31, 53)), P, .3, 'AB', 'opening', note='opening round the motor', view='+y'),
     F(('faces', both(35.4, -15.73, 4.1)), P, .3, 'AB', 'pocket', note='pocket of the robot plate', view='+y'),
     F(('slot', (36.95, -5.62, 23.13), 13.0), T, .5, 'CA', 'usb', size='13 +0.2/-0.2', mod='M', view='+x'),
     F(('slot', (36.95, -5.62, 23.13), 7.8), T, .5, 'CA', 'usb', size='7.8 +0.2/-0.2', mod='M', view='+x'),
     F(('faces', DOOR + [(-x, y, z) for x, y, z in DOOR]), P, .3, 'DB', 'door', note='opening of the rear door, both sides and the round', view='-y'),
     F(('holes', both(36.85, -23.6, 29), 3.4), T, .2, 'DB', 'side', size='3.4 +0.15/0', mod='M', note='after a 3.4 drill', view='+x')],
    (.6, 'AB'),
    [('plane', 'Parting plane, all round', 'Float glass, 0.3 feeler gauge', 'The leaf goes in nowhere', 'Sand on the glass with 120 paper, 0.2 at most. More: print again with a cover over the printer'),
     ('sockets', 'Sockets to each other', 'Caliper over the far edges, then between the near edges, add and divide by two', '98.6 to 99.0. Both shells equal within 0.15', 'Off: correct the scale in the slicer. Posts too tight: scrape the three ribs'),
     ('pair', 'Inner to outer pivot, each side', 'Four 688 bearings dry in the seats, a pin 8 in each. Caliper over the pins minus 7.99, between the pins plus 7.99, take the middle', '20.1 to 20.4 (20 across and 3.2 up are 20.25 straight)', 'Off by up to 0.3: build on, put foil under the foot of that finger (0.1 at one end is about 0.2 at the tip). More: print again'),
     ('pivots', 'Seats, and pivots left to right', 'A 688 bearing by hand. Then the same pins and caliper', 'Bearing goes in with firm thumbs. 53.1 to 53.7 inner, 93.1 to 93.7 outer', 'Tight: sand the seat. More than 0.15 short: correct the scale'),
     ('floor', 'Floor of the four seats', 'Straight bar on A, depth rod down to the floor, minus the bar', '52.55 to 53.05', 'Deeper: one paper ring 12.5 x 15.8 for each 0.1. This is normal'),
     ('carry', 'Faces that carry the motor plate', 'Plate on, no screws. Straight bar over both side walls, caliper down to the plate at both lower ears', '3.85 to 4.15', 'Sand the high lug, or foil under the ear. Rocking tells nothing, three places never rock'),
     ('insert', 'Three M3 inserts', 'Steel ruler over brass and lug. A long M3 screw in each one, then drop the motor plate over them', 'Flush: the ruler touches brass and lug, not deeper, the plate must rest on the brass. Screws stand square by eye, the plate drops', 'Warm the insert and let the plate move it, or drill the holes of the plate to 3.8'),
     ('opening', 'Opening round the motor', 'Motor in, 0.5 drill shank at both sides and round the top', 'It passes, the gap is equal by eye (0.7 drawn)', 'Sand the shell there. Then tighten the plate'),
     ('pocket', 'Pocket of the robot plate', 'The Robot Plate itself, or caliper', 'Slides in by hand, 70.5 to 71.1', 'Sand the two walls'),
     ('usb', 'USB window', 'Board in its rails, your real USB plug', 'The plug goes in without force', 'File the window on the tight side'),
     ('door', 'Opening of the rear door', 'The Rear Door itself', 'Gap all round, no contact (0.25 drawn)', 'Sand the edge of the door, not the shell'),
     ('side', 'Holes of the two door screws', '3.4 drill shank, then the screws into the door', 'Both screws start by hand', 'Drill the holes of the shell to 3.8')],
    basic=[B(('hole', (26.7, -32.03, 81.7), 16.1), ('hole', (46.7, -32.03, 78.5), 16.1), 'x', 20, view='+y'), B(('hole', (-26.7, -32.03, 81.7), 16.1), ('hole', (26.7, -32.03, 81.7), 16.1), 'x', 53.4, view='+y'),
           B(('hole', (49.4, 13.9, 64.6), 8.9), ('hole', (-49.4, 13.9, 64.6), 8.9), 'x', 98.8, view='+y'),
           B(('hole', (-26.7, -32.03, 81.7), 16.1), ('hole', (-46.7, -32.03, 78.5), 16.1), 'z', 3.2, view='+y'), B(('hole', (-49.4, 13.9, 64.6), 8.9), ('hole', (-26.7, -32.03, 81.7), 16.1), 'z', 17.1, view='+y'), B(('face', (58.05, 18.4, 72.35)), ('face', (47.15, -34.4, 85.44)), 'y', 52.8, view='x=46.7')],
    notes=['Print the test coupon and the Rear Door first.', 'Glue the Foot Strips with both shells closed on the robot plate and its four M4 screws in place.', 'The motor plate and the door have countersunk screws: tighten step by step, in turns.'])

FRONT_SHELL = entry(
    ['-y', ['x=46.7', '-x']],
    [D('A', ('faces', both(58.19, 18.4, 72.33) + both(49.81, 18.4, 57.31) + both(36.72, 18.4, 28.23)), 'Parting plane, the 6 faces that touch the Back Shell. The bar in front of the board is not part of it', 'Close it on the Back Shell. Not on glass: the posts stand 8.8 over it', with_frame=True, view='x=46.7'),
     D('B', ('shafts', both(49.4, 17.9, 64.6), 8.6), 'The two posts', 'They sit in the sockets of the Back Shell', size='8.6 +0.10/-0.15')],
    [F(('faces', both(58.19, 18.4, 72.33) + both(49.81, 18.4, 57.31) + both(36.72, 18.4, 28.23)), P, .3, m='plane', note='6 SURFACES', view='-y'),
     F(('shafts', both(49.4, 17.9, 64.6), 8.6), T, .2, 'A', 'posts', view='-y'),
     F(('holes', [(26.7, 32.02, 81.7), (46.7, 32.02, 78.5)], 16.1), T, .3, 'AB', 'pair line', size=SEAT, mod='M', lower=dict(zone=.15, refs=['A', 'B'], mod='M'), note=PAIR, view='-y'),
     F(('holes', [(-26.7, 32.02, 81.7), (-46.7, 32.02, 78.5)], 16.1), T, .3, 'AB', 'pair line', size=SEAT, mod='M', lower=dict(zone=.15, refs=['A', 'B'], mod='M'), note=PAIR, view='-y'),
     F(('faces', both(26.79, 34.4, 74.76) + both(47.15, 34.4, 71.56)), P, .5, 'A', 'play', note='floors of the seats', view='-y'),
     F(('faces', both(35.4, 18.55, 4.1)), P, .3, 'AB', 'pocket', note='pocket of the robot plate', view='-y')],
    (.6, 'AB'),
    [('plane', 'Parting plane', 'Close both shells dry, empty, by hand. 0.3 feeler gauge', 'The leaf goes in nowhere', 'Sand the high spot of the outer rim with a small flat bar, not the lips'),
     ('posts', 'Posts to each other', 'Caliper over the far edges, then between the near edges, add and divide by two', '98.6 to 99.0. Both shells equal within 0.15', 'Correct the scale in the slicer. Print both shells from one spool'),
     ('pair', 'Inner to outer pivot, each side', '688 bearings dry, a pin 8 in each. Caliper over the pins minus 7.99, between the pins plus 7.99, take the middle', '20.1 to 20.4 (20 across and 3.2 up are 20.25 straight)', 'See the sheet of the Back Shell'),
     ('line', 'Front seats in line with the rear ones', 'Close both shells dry with bearings and arms, no springs', 'All four pins go in by hand, each arm falls by its own weight', 'Find the seat that presses, sand 0.1 on that side. The glue fills the other side'),
     ('play', 'End play of each arm', 'The same dry test, push and pull, feeler gauge at the collar', '0.1 to 0.6. Floor alone: 15.75 to 16.25 from A', 'More is normal: paper rings 12.5 x 15.8 on the floor of the front seat, 0.1 each. Less: take a ring out or sand the collar'),
     ('pocket', 'Pocket of the robot plate', 'Slide the Robot Plate into both closed shells', 'Slides in by hand, 70.5 to 71.1', 'Sand the two walls')],
    basic=[B(('hole', (26.7, 32.02, 81.7), 16.1), ('hole', (46.7, 32.02, 78.5), 16.1), 'x', 20, view='-y'), B(('hole', (-26.7, 32.02, 81.7), 16.1), ('hole', (26.7, 32.02, 81.7), 16.1), 'x', 53.4, view='-y'),
           B(('shaft', (49.4, 17.9, 64.6), 8.6), ('shaft', (-49.4, 17.9, 64.6), 8.6), 'x', 98.8, view='-y'),
           B(('hole', (-26.7, 32.02, 81.7), 16.1), ('hole', (-46.7, 32.02, 78.5), 16.1), 'z', 3.2, view='-y'), B(('shaft', (-49.4, 17.9, 64.6), 8.6), ('hole', (-26.7, 32.02, 81.7), 16.1), 'z', 17.1, view='-y'), B(('face', (58.19, 18.4, 72.33)), ('face', (47.15, 34.4, 71.56)), 'y', 16, view='x=46.7')],
    notes=['Glue the four front bearings only with the pins of the arms already in them.'])

# ================================================================ arms. The left ones are mirror images, table.py says so
TIP = '13.2 +0.15/-0.18'
JIG = 'Arm Jig, everything dry: pin 8, both 695 bearings, one 5 mm rod through both'
INNER_ARM = entry(
    ['x=0', '+y', 'z=78 from -z up x'],
    [D('A', ('hole', (0, -20, 0), 8.15), 'Hole of the rear pivot pin', 'The pin 8 x 24, or an 8 mm drill shank', size='8.15 +0.15/-0.15', note='after an 8 mm drill', m='pin', view='+y'),
     D('B', ('face', (0, -29.4, 4.45)), 'Face of the rear collar', 'The small ring round the pin hole touches the stop', view='x=0'),
     D('C', ('holes', [(0, -15.95, 78), (0, 15.95, 78)], 13.2), 'Axis of the two bearing seats at the tip', 'Both 695 bearings in, one 5 mm rod through both')],
    [F(('holes', [(0, -15.95, 78), (0, 15.95, 78)], 13.2), T, 0, ['A(M)'], 'tip', size=TIP, mod='M', note='after sanding', view='z=78 from -z up x'),
     F(('slot', (.08, 0, 78), 35.2), T, .3, 'AB', 'floors', size='35.2 +0.15/-0.15', view='x=0'),
     F(('face', (.47, 23.2, 44.5)), P, .3, 'AB', 'square bed', also=dict(char=Q, zone=.1, refs=['A']), note='bed of the lever plate', view='x=0'),
     F(('faces', [(1, 25.2, 58.15), (-6.492, 25.2, 57.242), (-7.4, 25.2, 40.27)]), P, .3, 'ABC', 'edge', view='+y'),
     F(('slots', [(-.9, 19.18, 27), (-.9, 19.18, 39.5), (-.9, 19.18, 52)], 7.35), T, .4, 'ABC', 'sleeve', size='7.35 +0.15/-0.10', mod='M', note='each pair of flats, after filing', view='+y')],
    (.5, 'ABC'),
    [('pin', 'Pivot hole', '8 mm drill by hand, then the pin 8 x 24', 'Slides in, rattle under 0.3', 'Looser: print again. Epoxy fills the play'),
     ('tip', 'Tip seats to pivot', JIG, 'Goes together without force, bearings by thumb', 'Sand the side of the seat that shows a shiny mark. About 1 arm of 4 needs it'),
     ('floors', 'Room between the two seat floors', 'Caliper inside. Or the Knuckle Seat with one shim between the dry bearings', '35.05 to 35.35', 'Tight: sand the flat side of the knuckle'),
     ('square', 'Bed square to the pivot', 'Lever plate on, 8 mm rod in paper through both holes, 0.1 feeler gauge', 'The leaf goes under neither end', 'Sand the bed'),
     ('bed', 'Place of the bed', 'Caliper: flat rear face to bed (51.9 drawn), add the height of the collar (0.7)', '52.45 to 52.75 together', 'Sand the bed. In the hand: 0.5 or more between lever plate and cam'),
     ('edge', 'Outline of the bed', 'The lever plate itself', 'Drops in by hand', 'Sand the bed, not the plate'),
     ('sleeve', 'Three pockets for the M4 sleeves', 'The sleeves', 'Go in by hand, not higher than the bed', 'File the pocket. File a sleeve that is too long'),
     ('glued', 'AFTER GLUING: length of the arm', 'Pin 8 and 5 mm rod, caliper over both', '84.3 to 84.7. Both arms of a finger equal within 0.05', 'Pair the arms that match best, or foil under the foot of the finger')],
    basic=[B(('hole', (0, -20, 0), 8.15), ('hole', (0, 15.95, 78), 13.2), value=78, view='x=0'), B(('face', (0, -29.4, 4.45)), ('face', (.47, 23.2, 44.5)), 'y', 52.6, view='x=0')],
    notes=['Position 0 with M: the dry arm must go together on the Arm Jig without force. A wider seat may be off by as much as it is wider.', 'The hole correction of the slicer does not reach these lying holes. Drill or sand them.'])

OUTER_ARM = entry(
    ['x=0', '+y', 'z=78 from -z up x'],
    [D('A', ('axis', (0, 0, 0), 8.15), 'Common axis of the two pivot holes', 'One straight 8 mm rod through both', size='8.15 +0.15/-0.15', view='+y'),
     D('B', ('face', (0, -29.4, 4.45)), 'Face of the rear collar', 'The small ring round the rear pin hole touches the stop', view='x=0'),
     D('C', ('axis', (0, 0, 78), 13.2), 'Axis of the two bearing seats at the tip', 'Both 695 bearings in, one 5 mm rod through both')],
    [F(('axis', (0, 0, 0), 8.15), T, 0, '', 'line', mod='M', note='to each other, after an 8 mm drill', view='+y'),
     F(('axis', (0, 0, 78), 13.2), T, 0, ['A(M)'], 'tip', size=TIP, mod='M', note='after sanding', view='z=78 from -z up x'),
     F(('slot', (-.08, 0, 78), 35.2), T, .3, 'AB', 'floors', size='35.2 +0.15/-0.15', view='x=0'),
     F(('face', (0, 29.4, 4.45)), P, .4, 'AB', 'collar', view='x=0')],
    (.5, 'ABC'),
    [('line', 'Two pivot holes in line', '8 mm drill through both in one pass by hand, then a straight 8 mm rod 70 long', 'The rod slides through both with one finger', 'Drill once more'),
     ('tip', 'Tip seats to pivot', JIG, 'Goes together without force, bearings by thumb', 'Sand the side of the seat that shows a shiny mark. About 1 arm of 4 needs it'),
     ('floors', 'Room between the two seat floors', 'Caliper inside. Or the Knuckle Seat with one shim between the dry bearings', '35.05 to 35.35', 'Tight: sand the flat side of the knuckle'),
     ('collar', 'Width over both collars', 'Caliper', '58.6 to 59.0', 'Wider: sand the front collar'),
     ('pins', 'How far the pins stand out', 'Pin Gauge, side 8x24, over each pin end', 'Pin and arm touch at the same time (5.85)', 'File the inner end of a pin that is too long. The stop in the hole is only a half moon, push gently'),
     ('glued', 'AFTER GLUING: length of the arm', 'Pin 8 and 5 mm rod, caliper over both', '84.3 to 84.7. Both arms of a finger equal within 0.05', 'Pair the arms that match best, or foil under the foot of the finger')],
    basic=[B(('hole', (0, -19.95, 0), 8.15), ('hole', (0, -15.54, 78), 13.2), value=78, view='x=0'), B(('face', (0, -29.4, 4.45)), ('face', (0, 29.4, 4.45)), 'y', 58.8, view='x=0')],
    notes=['Position 0 with M: a straight 8 mm rod goes through both pivot holes, and the dry arm goes together on the Arm Jig, both without force.', 'The hole correction of the slicer does not reach these lying holes. Drill or sand them.'])

KNUCKLE = entry(
    ['+y', '-x', '+z'],
    [D('A', ('faces', [(15.12, 7.98, 0), (34.03, .3, 0)]), 'Finger seat, two faces that count as one', 'Lay it on float glass', with_frame=True, view='+y'),
     D('B', ('slot', (30, .3, -1.1), 6.05), 'Middle of the key slot', 'The key of the finger', size='6.05 +0.10/-0.05', note='after filing', m='key', view='+y'),
     D('C', ('face', (21.17, -12.9, -9.29)), 'Flat side, it lay on the printer bed', 'Hold it against a square', view='-x')],
    [F(('faces', [(15.12, 7.98, 0), (34.03, .3, 0)]), P, .1, m='flat', note='2 SURFACES', view='+z'),
     F(('holes', [(10.4, .3, -10.8), (30.4, .3, -14)], 5.04), T, .2, 'ABC', 'height space', size='5.04 +0.06/-0.04', lower=dict(zone=.15, refs=['A']), note='after a 5.0 drill', view='+y'),
     F(('face', (21.17, -12.9, -9.29)), Q, .1, 'AB', 'side', view='-x'),
     F(('hole', (13.86, 0, -4), 6.4), T, .4, 'ABC', 'insert', size='6.4 +0.10/-0.20', mod='P9', note='measured with the insert in', view='+z'),
     F(('faces', [(7.5, 13.5, -10.8), (27.5, 13.5, -14)]), P, .4, 'C', 'width', mod='U0.1', note='the two small collars', view='-x')],
    (.5, 'ABC'),
    [('key', 'Key slot', 'The finger. Then depth rod of the caliper from the seat', 'Goes in by hand, no rattle. At least 2.1 deep', 'File the slot, or the end of the key'),
     ('flat', 'Finger seat', 'Float glass and a 0.1 feeler gauge', 'The leaf goes under nowhere', '120 paper on the glass, light circles'),
     ('height', 'Pins to the finger seat', 'Both pins 5 x 36 dry in, seat down on the glass. Caliper from the glass to the top of each pin, front and rear', '13.2 to 13.4, 16.4 to 16.6, difference 3.05 to 3.35', 'Only the difference is off: foil under the foot of the finger, 0.1 at one end'),
     ('space', 'Pin to pin', 'Caliper over both pins', '25.1 to 25.4', 'Print again'),
     ('side', 'Flat side square to the seat', 'Finger in dry, square on the flat side, look for light along the finger', '0.1 at most, one sheet of paper', 'Sand the flat side'),
     ('insert', 'M5 insert', 'A long M5 screw, then the finger over it', 'Flush or up to 0.1 below. Stands square by eye, the finger drops over it', 'Open the M5 hole of the finger to 6.0'),
     ('width', 'Collars to the flat side', 'Caliper over one collar and the flat side, both collars', '26.1 to 26.5', 'Wider: sand the flat side')],
    basic=[B(('hole', (10.4, .3, -10.8), 5.04), ('hole', (30.4, .3, -14), 5.04), 'x', 20, view='+y'), B(('face', (15.12, 7.98, 0)), ('hole', (10.4, .3, -10.8), 5.04), 'z', 10.8, view='+y'),
           B(('face', (15.12, 7.98, 0)), ('hole', (30.4, .3, -14), 5.04), 'z', 14, view='+y'), B(('face', (21.17, -12.9, -9.29)), ('face', (7.5, 13.5, -10.8)), 'y', 26.4, view='-x'),
           B(('slot', (30, .3, -1.1), 6.05), ('hole', (13.86, 0, -4), 6.4), 'x', 16.14, view='+z'), B(('face', (21.17, -12.9, -9.29)), ('hole', (13.86, 0, -4), 6.4), 'y', 12.9, view='+z')],
    notes=['Look in the slicer: the part must have 132 layers (26.4 high). With 133 layers sand 0.2 off the flat side.', 'Drill the pin holes after the insert is cold. Only 0.28 of plastic is between them.'])

# ================================================================ spring cartridge
SPRING_POST = entry(
    ['+x', '+z'],
    [D('A', ('face', (.44, -7.62, 0)), 'Under side of the flange', 'Stand it on float glass'), D('B', ('shaft', (0, 0, 25.03), 13.5), 'The post', 'It slides in the Spring Tube', size='13.5 +0.15/-0.30', view='+x')],
    [F(('shaft', (0, 0, 25.03), 13.5), Q, .2, 'A', 'slide square', mod='M', view='+x')],
    (.6, 'AB'),
    [('slide', 'Post in the tube', 'The Spring Tube, no spring, lugs in the WORK slot', 'The post falls through by its own weight', 'Sand the post, not the tube'),
     ('square', 'Post square to the flange', 'Square on the glass beside the post', '0.1 of light at the top at most, one sheet of paper', 'Sand the flange flat, or print again'),
     ('lock', 'Lock', 'No spring: push to the stop, turn to TWO lines, pull. Then turn to ONE line', 'It holds at TWO lines and slides free at ONE line', 'File the lugs a little lower. Only then use the spring')],
    notes=['The lugs hold a locked spring across the layers. Look for cracks at their root before each use.'])

SPRING_TUBE = entry(
    ['y=0', '+z'],
    [D('A', ('face', (.45, 7.67, 0)), 'Under side of the flange', 'Stand it on float glass', view='y=0'), D('B', ('hole', (0, 0, 21.75), 14.2), 'The bore', 'It guides the Spring Post', size='14.2 +0.20/-0.15')],
    [F(('hole', (0, 0, 21.75), 14.2), Q, .2, 'A', 'slide square', mod='M', view='+z'),
     F(('shaft', (0, 0, 20.9), 19.1), Q, .2, 'A', 'square spring', size='19.1 +0.15/-0.30', mod='M', view='y=0')],
    (.6, 'AB'),
    [('slide', 'Bore', 'The Spring Post, no spring, lugs in the WORK slot', 'The post falls through by its own weight', 'Sand the post, not the tube'),
     ('square', 'Tube square to the flange', 'Square on the glass beside the tube', '0.1 of light at the top at most, one sheet of paper', 'Sand the flange flat, or print again'),
     ('spring', 'Outside of the tube', 'The spring itself', 'Slides over the whole length without force', 'Sand the tube outside')])

# ================================================================ covers
LEVER_COVER = entry(
    ['+y', 'x=0', '-y'],
    [D('A', ('face', (-.92, 27.3, 37.22)), 'Rear face of the skin', 'Lay it on glass, the long rim over the edge, press with one finger', view='x=0'),
     D('B', ('hole', (0, 28.35, 0), 8.3), 'Round slot for the pivot pin', 'It sits on the pin 8 x 12', size='8.3 +0.15/-0.25', note='8.8 high, after filing', m='fit'),
     D('C', ('face', (7, 25.2, 36.57)), 'Outside of the long rim', 'It lies flush with the edge of the arm')],
    [F(('face', (-.92, 27.3, 37.22)), 'flatness', .2, m='flat', note='pressed down with one finger', view='-y'),
     F(('face', (1.9, 27.65, 13)), P, .4, 'ABC', 'fit', note='cone of the M2.5 screw', view='+y'),
     F(('face', (0, 29.4, 4.45)), P, .2, 'A', 'collar', view='x=0')],
    (.5, 'ABC'),
    [('flat', 'Rear face', 'Float glass, long rim over the edge, one finger on it, 0.2 feeler gauge', 'The leaf goes under nowhere', 'Print again, slower first layers and a brim'),
     ('fit', 'Fit on the arm', 'Hook it in at the top, swing it down over the pin, screw by hand', 'Screw starts, its head ends flush or a little below', 'File the round slot on the side that presses. Do not drill the cone'),
     ('collar', 'Collar to the rear face', 'Caliper', '2.0 to 2.2', 'Higher: sand it'),
     ('step', 'Step to the arm', 'Straight bar over arm and cover', '0.3 at most, in front and at the long rim', 'Look if the head of an M4 screw lifts the cover')],
    notes=['The cone stands 13 (basic) above the pin. It goes through the whole skin, 5.7 wide in front and 3.1 at the rear, there is no straight hole.', 'The M2.5 hole of the lever plate needs its countersink 3.4, else the head of this screw sits on the metal.'])

REAR_DOOR = entry(
    ['+y', '+x', 'x=25'],
    [D('A', ('face', (0, -33.3, 43.05)), 'Inner face of the plate', 'Its rim rests on the seat of the Back Shell', view='+x'),
     D('B', ('tab', (0, -34.5, 17.65), 70.5), 'Middle of the width', 'Caliper over both edges, half of it', size='[70.5]', view='+y'),
     D('C', ('face', (0, -34.65, .4)), 'Lower edge', 'Stand it on the glass', view='+y')],
    [F(('face', (0, -33.3, 43.05)), 'flatness', .3, m='flat', view='+y'),
     F(('face', (-35.25, -34.5, 17.65)), P, .3, 'A', 'size fit', around=True, view='+y'),
     F(('holes', both(32.5, -23.6, 29), 4.1), T, .4, 'ABC', 'insert', size='4.1 +0.10/-0.20', mod='P5', note='after a 4.0 drill, measured with the insert in', view='+x'),
     F(('faces', both(25, -32, 15.1)), P, .4, 'A', 'board', view='x=25')],
    (.5, 'ABC'),
    [('size', 'Width, and height with the tongue', 'Caliper', '70.2 to 70.8, and 87.95 to 88.45', 'More than 0.15 off 70.5 or 88.2: correct the scale, print the door again, only then the shells'),
     ('flat', 'Inner face', 'Straight bar from corner to corner, 0.3 feeler gauge', 'The leaf goes through nowhere', 'Print again with a cover over the printer'),
     ('fit', 'Fit in the Back Shell', 'Hook the tongue in and swing it shut', 'Gap all round, no contact (0.25 drawn)', 'Sand the edge of the door'),
     ('insert', 'Two M3 inserts', 'The two screws through the shell', 'Flush or up to 0.1 below. Both start by hand', 'Drill the holes of the shell to 3.8'),
     ('board', 'Ends of the two board ribs', 'Board in, door shut, shake it', 'The board moves a little (0.4). Ribs 1.1 to 1.5 high', 'Sand the ribs')],
    basic=[B(('face', (0, -34.65, .4)), ('hole', (32.5, -23.6, 29), 4.1), 'z', 28.6, view='+x'),
           B(('face', (0, -33.3, 43.05)), ('hole', (32.5, -23.6, 29), 4.1), 'y', 9.7, view='+x'), B(('face', (0, -33.3, 43.05)), ('face', (25, -32, 15.1)), 'y', 1.3, view='x=25')],
    notes=['Print this part first. It shows how much the shells will shrink.', 'Only 0.8 of plastic is behind each insert. Do not drill deeper than the hole.'])

RIM_GUARD = entry(
    ['+y', 'x=0'],
    [D('A', ('face', (0, 14.45, 105.1)), 'Rear face', 'It lies on the Back Shell', view='x=0'), D('B', ('face', (6.34, 19.23, 105.8)), 'Flat top', 'The two lips of the shells hold it down')],
    [F(('face', (0, 19.22, 104.3)), P, .6, 'AB', 'rub', view='+y')],
    (.6, 'AB'),
    [('rub', 'Inside of the arch', 'In the hand: turn the cam by hand over the whole way, a strip of paper between cam and arch', 'The paper slides, nothing rubs (0.8 drawn)', 'Cut it with a knife'),
     ('click', 'Fit', 'Press it in from above', 'It clicks under both lips and stays', 'Tight: cut it with a knife. Falls out: print again')],
    notes=['Inside radius 45.5, its middle lies 47 below B (both basic).', 'A soft part has no true shape when it lies free. Check it in the hand, held between the shells.'])

PIN_CAP = entry(
    ['+x', '+y'],
    [D('A', ('face', (.07, 0, 0)), 'Outer face of the disc', 'It lies flush in its pocket at the tip of the arm', view='+x')],
    [], (.6, 'A'),
    [('fit', 'Fit in the arm', 'Push it in', 'It holds by itself and stands out 0.2 at most', 'Tight: trim the edge with a knife. Loose: a drop of super glue under the disc')],
    basic=[B(('face', (.07, 0, 0)), ('face', (.2, 1.05, 3.26)), 'y', 1.05, view='+x')],
    notes=['Disc diameter 8, plug diameter 5.2, height over all 2.2 (all basic).', 'No tighter callout: the cap only closes a hole.'])

GDT = {'Back Shell': BACK_SHELL, 'Front Shell': FRONT_SHELL, 'Rear Door': REAR_DOOR, 'Rim Guard': RIM_GUARD, 'Inner Arm Right': INNER_ARM, 'Outer Arm Right': OUTER_ARM, 'Lever Cover Right': LEVER_COVER,
       'Knuckle Seat': KNUCKLE, 'Spring Post': SPRING_POST, 'Spring Tube': SPRING_TUBE, 'Pin Cap': PIN_CAP}
GDT |= {n + ' Left': dict(gdt=dict(mirror=n + ' Right')) for n in ('Inner Arm', 'Outer Arm', 'Lever Cover')}

# ================================================================ bench tools, not parts of the hand
CAM_SCREWS = [(-13.43, 13.92, 60.21), (5.49, 13.92, 46.47), (7.94, 13.92, 69.72)]
GROOVE = dict(lower=dict(zone=.2), around=True, note='this groove, 13.3 wide, all round', view='+y')
CAM_TRIAL = entry(
    ['+y', 'x=0', '-y'],
    [D('A', ('face', (10.53, 12.4, 57.69)), 'Boss face', 'Screw it to the turning disc of the motor', view='x=0'),
     D('B', ('shaft', (0, 11.7, 58.8), 14.9), 'Spigot', 'It sits in the 15.0 recess of the motor', size='14.9 +0.05/-0.15', note='after sanding', m='spigot', view='-y'),
     D('C', ('holes', CAM_SCREWS, 2.8), 'The three screw holes', 'The three M2.5 screws', size='2.8 +0.2/+0.1')],
    [F(('face', (-1.99, 20.1, 36.98)), P, .3, 'ABC', 'groove even', **GROOVE), F(('face', (4.64, 20.1, 79.32)), P, .3, 'ABC', 'groove even', **GROOVE),
     F(('face', (-6.72, 22.2, 61.86)), R, .4, 'AB', 'run', view='x=0'),
     F(('holes', CAM_SCREWS, 2.8), T, .2, ['A', 'B(M)'], 'screw', mod='M', note='after a 2.9 drill', view='-y')],
    (.6, 'ABC'),
    [('groove', 'Both grooves', 'Roll a 695 bearing (13.00) by hand from end to end', 'No place holds it. Groove 13.1 to 13.5 wide', 'Sand there and mark the place'),
     ('spigot', 'Spigot', 'The recess of the motor, 0.1 feeler gauge under the boss', 'Goes in by hand, the leaf goes in nowhere', 'Sand the spigot, then the boss face'),
     ('run', 'Front face runs true', 'Turn the motor disc by hand, a drill shank on a fixed block beside the front face near the rim', 'The gap changes by 0.4 at most', 'Sand the boss face'),
     ('screw', 'Three screw holes', 'The three M2.5 screws', 'All start by hand', 'Drill them to 3.0'),
     ('even', 'Both sides equal', 'In the hand, closed, 70 and 140 mm: ruler from each knuckle to the middle', 'Equal within 1 mm', 'Look at the dot (top = closed), then at the motor in its opening')],
    basic=[B(('face', (10.53, 12.4, 57.69)), ('face', (-6.72, 22.2, 61.86)), 'y', 9.8, view='x=0')],
    notes=['Only for the trial: no springs, 0.3 N m at most.', 'Boss face and rear side lie on supports and come out rough. Sand them.'], qty='1, bench tool')

def block(width, limit, what, x, z, top, notes, how):
    """a block that keeps the hand open: only its width and its height count"""
    return entry(
        ['+z', '-y'],
        [D('A', ('face', (0, x[1], 0)), 'Under side', 'Lay it on the table')], [], (.6, 'A'),
        [('size', f'Width {what} and height', 'Caliper', limit, how),
         ('corner', 'Corners', 'Look at them', 'No corner is loose, no layer is open', 'Print again. The knuckles press on this block')],
        basic=[B(('face', (-width / 2, x[0], z / 2)), ('face', (width / 2, x[0], z / 2)), 'x', width, view='+z', m='size'), B(('face', (0, x[1], 0)), ('face', top), 'z', z, view='-y', m='size')], notes=notes, qty='1, bench tool')


SPRING_BLOCK = block(79, '78.4 to 79.6, and 11.7 to 12.3', 'of the straight part', (0, 63.75), 12, (.06, 72.28, 12), ['It holds the hand 78 mm open while the springs push with their full force. Print it with 4 walls and 40 % fill.'],
                     'Print again. The springs can be turned from about 74 to 88 mm of opening, so this is not critical')
HOLD_BLOCK = block(54, '53.4 to 54.6, and 13.7 to 14.3', 'between the knuckles', (0, 0), 14, (-.12, -7.88, 14), ['It holds the hand 50 mm open while the springs are locked or not in yet.', 'Depth 27 (basic).'], 'Print again. A little less only opens the hand less')

ROD = '5.04 +0.05/-0.04'
PIN = '8.1 +0.10/-0.10'
_rod = lambda s, l: F(('hole', (s * 10.5, 78, 8.9), 5.04), T, .4, 'A' + l, 'length square', size=ROD, also=dict(char=Q, zone=.2, refs=['A'], mod='P42'), note='after a 5.0 drill', view='+z')
ARM_JIG = entry(
    ['+z', 'x=10.5'],
    [D('A', ('face', (.03, 0, 9)), 'Bed of the hubs', 'The arms lie here', view='x=10.5'),
     D('B', ('hole', (10.5, 0, 5.58), 8.1), 'Right pin hole', 'The pin 8 x 24', size=PIN, note='after an 8.0 drill', view='+z'), D('C', ('hole', (-10.5, 0, 5.58), 8.1), 'Left pin hole', 'The pin 8 x 24', size=PIN, note='after an 8.0 drill', view='+z')],
    [_rod(1, 'B'), _rod(-1, 'C'),
     F(('faces', [(10.77, 82.46, 16.8), (-10.23, 82.46, 16.8)]), P, .3, 'A', 'bed', view='x=10.5'), F(('faces', [(10.57, 0, 3.15), (-10.43, 0, 3.15)]), P, .3, 'A', 'floor', view='x=10.5')],
    (.6, 'ABC'),
    [('length', 'Pin to rod, each station', 'Two pins 8 x 24 and two straight 5 mm rods, a rubber band round each pair. Caliper over pin and rod, close to the beds', '84.3 to 84.7. Both stations equal within 0.05', 'Not equal: glue both arms of one finger on the SAME station, one after the other, the other one stays empty'),
     ('square', 'Rods square', 'Jig on float glass, square beside the rod, 42 above the tip bed, two directions', '0.1 of light at most', 'Turn the rod and look again. Then print again'),
     ('bed', 'Beds of the tips', 'Depth rod from the tip bed down to the hub bed. Then an arm on both', '7.65 to 7.95, the arm does not rock', 'Sand the higher bed'),
     ('floor', 'Floors under the pins', 'Depth rod from the hub bed. Or pin in, Pin Gauge 8x24 over it', '5.7 to 6.0, step at the gauge 0.15 at most', 'Scrape the floor, or paper under the pin')],
    basic=[B(('hole', (10.5, 0, 5.58), 8.1), ('hole', (10.5, 78, 8.9), 5.04), 'y', 78, view='+z'), B(('hole', (-10.5, 0, 5.58), 8.1), ('hole', (-10.5, 78, 8.9), 5.04), 'y', 78, view='+z'),
           B(('face', (.03, 0, 9)), ('face', (10.77, 82.46, 16.8)), 'z', 7.8, view='x=10.5'), B(('face', (.03, 0, 9)), ('face', (10.57, 0, 3.15)), 'z', 5.85, view='x=10.5')],
    notes=['This jig sets the length of all four arms. Equal is more important than exact.', 'Rubber band round hub and rod, when you measure and when you glue. Then the play goes to the same side.'], qty='1, bench tool')

PIN_GAUGE = entry(
    ['+z', '+x'],
    [D('A', ('faces', both(12.75, 15, 2)), 'Upper feet, two faces that count as one', 'They stand on the arm (8x24)', view='+z'), D('B', ('faces', [(-16.95, -15, 2), (1.2, -15, 2), (16.75, -15, 2)]), 'Lower feet, three faces that count as one', 'They stand on the rear face of the lever plate (8x12, 5x10)', view='+z')],
    [F(('face', (0, 9.15, 2)), P, .2, 'A', 'depth', view='+z'), F(('faces', [(-10, -14.7, 2), (11, -10.4, 2)]), P, .2, 'B', 'depth small', view='+z')],
    (.6, 'A'),
    [('depth', 'The three steps', 'Depth rod of the caliper over the feet', '5.75 to 5.95 (8x24), 0.2 to 0.4 (8x12), 4.5 to 4.7 (5x10)', 'Too shallow: file it. Too deep: print again'),
     ('small', 'The step for 8x12', 'A 0.3 feeler gauge laid into it', 'Flush with the feet', 'Not clean: use the feeler gauge instead of this step')],
    basic=[B(('face', (12.75, 15, 2)), ('face', (0, 9.15, 2)), 'y', 5.85, view='+z'), B(('face', (16.75, -15, 2)), ('face', (11, -10.4, 2)), 'y', 4.6, view='+z'), B(('face', (-16.95, -15, 2)), ('face', (-10, -14.7, 2)), 'y', .3, view='+z')],
    notes=['Cut the rough edge of the first layer off before you measure.'], qty='1, bench tool')

GDT_BENCH = {'Cam Trial': CAM_TRIAL, 'Spring Block': SPRING_BLOCK, 'Hold Block': HOLD_BLOCK, 'Arm Jig': ARM_JIG, 'Pin Gauge': PIN_GAUGE}
