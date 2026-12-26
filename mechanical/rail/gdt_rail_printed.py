"""GD&T of the printed parts of OLGA Rail (ASME Y14.5-2018), for the inspection sheets. rail/table.py and rail/bench/table.py put it into DRAW.
    python cadkit/drawing.py rail inspect          python cadkit/drawing.py rail/bench "Rack Gauge" "Spring Stretcher" "Length Bar" out=<absolute path of rail/drawings>
Fields: cadkit/DRAWINGS.md. Coordinates: axes of the part script. Values are checked against tolerances/process.json. Nothing is built or measured yet.
Printed parts that both hands use (finger, pad, ring, flap, grommet) and the two rubber stops are in common/gdt_shared_printed.py."""

P = 'profile'


def D(letter, on, what, how, **k):
    return dict(letter=letter, on=on, what=what, how=how, **k)


def F(on, char, zone, refs='', size=None, mod=None, m=None, **k):
    """one frame: refs 'AB' = datums A, then B"""
    for key, v in (('refs', list(refs)), ('size', size), ('mod', mod), ('m', m)):
        if v:
            k[key] = v
    return dict(on=on, char=char, zone=zone, **k)


def B(a, b, along, value, **k):
    return dict(a=a, b=b, along=along, value=value, **k)


def G(zone, refs, **k):
    return dict(zone=zone, refs=list(refs), **k)


# ================================================================ the two shells. s = 1 Front Shell, -1 Back Shell (turned half a turn about Z)
def _measure(s):
    other = 'Back Shell' if s > 0 else 'Front Shell'
    a = [
        ('scale', 'Scale of the print', 'Two equal drill shanks that just fit (3.9 or 4.0) in the two outer rail insert holes. Caliper over both, then between both, add and divide by two', '139.75 to 140.25', 'Short: scale the print in the slicer and print again, or set the outer inserts with the rail as gauge'),
        ('flat', 'Parting face A, all three faces at once', 'Shell on float glass, parting face down, feeler gauge all round', 'A 0.2 leaf does not go under anywhere', 'Rub it on sandpaper 240 on the glass, long strokes. Then measure the rail seat depth again'),
        ('dowel', 'Four dowel holes', 'Pins 3 x 12 in all four, caliper over the upper pair and over the lower pair' + ('' if s > 0 else '. The upper pins are loose: once pushed apart, once together, take the middle'), '136.8 to 137.2 and 84.8 to 85.2. Both shells equal within 0.1',
         'Real check: Back Shell onto the four pins by hand. If it does not close, open the two UPPER holes of the Back Shell to 3.4, the lower two stay the guide'),
        ('seat', 'Rail seat, depth from A', 'Straight bar across the parting face, depth rod of the caliper to the seat, both ends and middle, minus the bar', '29.95 to 30.45', 'Shims for this jaw: 30.1 none, 30.2 one, 30.3 two, 30.4 three. The trial in build step 6 decides. Less: sand the seat. More: foil'),
        ('slope', 'Rail seat, slope', 'The same three numbers', 'Equal within 0.1', 'Sand the high end, or foil 0.015 per layer at the low end'),
        ('line', 'Rail seat, flat', 'Steel ruler on edge in the groove and a strip of paper (0.1). Then rail in, push both blocks over the whole length', 'No paper goes under. The blocks drag the same everywhere', 'Sand high spots, foil under low ones. Tighten again from the middle'),
        ('wall', 'Wall behind the blocks', 'Rail screwed on, feeler gauge between block and wall, above and below the rail, both ends of the stroke', 'A 0.15 leaf goes in everywhere (0.40 drawn)', 'Scrape or sand the wall, not the seat. Check again after each sanding of the seat'),
        ('groove', 'Groove for the rail', 'The rail and a feeler gauge', 'Rail goes in by hand, 0.1 to 0.35 of play', 'File one wall. Push the rail toward the fingertips when you tighten'),
        ('height', 'Height of the rail', 'Jaw and rack on the rail, feeler gauge between the rack and the floor under it (0.80 drawn)', '0.55 to 1.1', 'Less: loosen, push the rail toward the fingertips. Still less: file the upper wall of the groove'),
        ('insert', 'Rail inserts', 'Steel ruler over each one. Then all eight M3 through the rail by hand', 'Flush or up to 0.1 below. All eight start', 'Proud: press with the cold bar, scrape. Screw does not start: warm that insert, press the rail down again'),
        ('room', 'Room for the rail', 'Caliper inside, end wall to end wall', '151.4 or more, and 0.1 more than your rail', 'Grind one end of the rail. The longer end of the rail points to the window'),
        ('closed', 'Closed end wall', 'Trial without springs, closed stops in with tape, strip of paper between the pads', 'The pads hold the paper before the jaw meets the rubber', 'Sand the rubber thinner, not below 1.9'),
        ('pocket', 'Pocket of the open stop', 'Depth rod from the end wall into the pocket (0.8 drawn)', '0.6 to 1.0', 'Leave it, or sand the rubber. The largest opening changes by twice the error, the firmware learns the end'),
        ('plate', 'Motor plate', 'Drill 3.6 through both holes. Bare plate with four loose screws in the closed shells, feeler gauge', 'Lies on both shells: 0.15 does not go in. Moves 0.2 or more toward each rack', 'Step: sand the higher seat. No movement: drill again'),
        ('spring', 'Spring hole and floor of the deck slot', '3.4 drill shank turned by hand. Springs and deck in: 0.1 leaf over the gear, paper under the deck, whole stroke', 'The shank goes through, leaf and paper pass', 'Loosen, push the plug aside, tighten. Deck too low: one layer of foil on the floor of its slot'),
        ('foot', 'Foot', 'Closed shells on the robot plate on glass, feeler gauge at the four corners', 'Slides on by hand. A 0.2 leaf does not go under', 'Tight: sand the pocket (70.8 drawn, plate 70.4). Rocks: sand the higher ledge'),
        ('board', 'Two board posts', 'Board on the four posts, four M2 loose, then tight', 'All four start straight, the board lies on all four', 'Open that hole of the board to 2.5'),
        ('usb', 'USB window', 'Plug body 11.5 x 6.5 through the window, board in place', 'The plug goes in 7 mm', 'File the window'),
        ('deck', 'Notch for the deck', 'Deck in the closed empty shells', 'The tongues click at both ends', 'Widen one notch by 0.3 with a needle file'),
        ('long', 'Four long screws', f'Shells closed ({other} on), turn each M3 x 40 in by hand', 'All four start and turn freely',
         'Open that hole of the Back Shell to 3.6' if s > 0 else 'Turn a 3.6 drill into that hole by hand from the parting side, 28 deep, not deeper: the cone of the head starts at 34'),
        ('nuts', 'Nut slots and strip pockets', 'M3 nut into each slot, strip dry into its pocket', 'The nut stays when you shake it. The strip stays below the parting face', 'Loose nut: a drop of super glue. Long strip: file its end'),
    ]
    if s < 0:
        a += [('step', 'Line between the halves', 'Fingertip across the parting line outside', 'Step of 0.2 or less', 'Sand it before the springs go in'),
              ('cable', 'Cable hole 9.0, no frame', 'Grommet with the cable', 'Presses in by hand, lies flush', 'Open it with a round file')]
    return [q[1:] for q in a], {q[0]: i + 1 for i, q in enumerate(a)}


def shell(s):
    r = lambda x, y, z: (s * x, s * y, z)                                 # the drive of the Back Shell is turned: x and y change their sign
    lines, m = _measure(s)
    part3 = [r(72.73, 0, 74.85), r(-77.82, 0, 78.84), (37.84, 0, 12.57)]
    low, up = [(-41, s * 3, 42.8), (41, s * 3, 42.8)], [(-67, s * 3, 71.2), (67, s * 3, 71.2)]
    dow, UP = ('holes', low + up if s > 0 else low, 3.0), 3.0 if s > 0 else 3.2      # four tight pins are too many: the upper two have air in the Back Shell, the lower two set its place
    plate, seat, slot = ('face', (18, s * 31, 73.5)), ('face', r(20, 30.2, 92)), ('slot', r(20, 27, 95.4), 9.25)
    spring, deck = ('hole', r(-77, 7.75, 91.15), 3.4), ('face', r(-78, 8, 97.9))
    front, drive, usb = ('-y', 'x=30', 'x=0 from -x') if s > 0 else ('+y', 'x=-30 from -x', 'x=-26 from -x')      # into the open side, to the closed end, to the USB window
    return dict(
        views=[(front, 'INSIDE, SEEN FROM THE PARTING FACE'), (drive, 'CUT TOWARD THE CLOSED END'), (usb, 'CUT TOWARD THE USB WINDOW'),
               [('z=98.5', 'CUT AT Z = 98.5, FROM ABOVE'), ('z=77', 'CUT AT Z = 77')], ('-z', 'SEEN FROM THE ROBOT')],
        notes=['All limits are for a tuned print: coupon done, hole value typed in, scale set with the Length Bar.',
               'Drilled holes: the size counts after drilling. Positions count before the inserts go in.',
               'Rail seat: counts when finished, sanded, with the foil that stays under the rail. The rail asks for more (0.035 over 200): the drag of the blocks decides that.',
               'A drill step named in the table is allowed, also when the hole is then larger than its limit here.'],
        gdt=dict(
            datums=[
                D('A', ('faces', part3), 'Parting face, all 3 faces in one plane', 'Parting face down on float glass', with_frame=True),
                D('B', dow, 'All 4 dowel holes together, not one hole' if s > 0 else 'The 2 lower dowel holes together', 'Steel pins 3 x 12 in ' + ('all four holes' if s > 0 else 'both holes'), size='3.0 +0.15/-0.05'),
                D('C', plate, 'Seat of the motor plate, the large middle face', 'Bare motor plate held against it', view=drive),
                D('D', seat, 'Rail seat, the bottom of the groove', 'The rail itself, or a straight bar in the groove'),
            ],
            frames=[
                F(('faces', part3), P, .2, m=m['flat'], view=front, note='3 SURFACES'),
                F(dow, 'position', .3, 'A', '3.0 +0.15/-0.05', m=m['dowel']),
                *([] if s > 0 else [F(('holes', up, 3.2), 'position', .3, 'AB', '3.2 +0.15/-0.05', m=m['dowel'], note='after a 3.2 drill')]),
                F(plate, P, .3, 'AB', m=m['plate'], view=drive),
                F(seat, P, .5, 'A', view=drive, m=[m['seat'], m['slope'], m['line']], also=dict(char='parallelism', zone=.1, refs=['A'])),
                F(('faces', [r(0, 28.6, 103), r(0, 28.6, 88)]), P, .4, 'D', m=m['wall'], view='z=98.5'),
                F(slot, 'position', .3, 'AC', '9.25 +0.10/-0.15', view=drive, m=[m['groove'], m['height']]),
                F(('holes', [r(x, 32, 95.4) for x in range(-70, 71, 20)], 4.0), 'position', .3, 'ACB', '4.0 +0.10/-0.15', 'P3', m=[m['scale'], m['insert']]),
                F(('face', r(-73.3, 17.3, 95)), P, .4, 'AB', m=m['closed'], view='z=98.5', note='the closed rubber stop is glued here'),
                F(('faces', [r(76.3, 27.02, 95.4), r(-75.5, 15.94, 79.25)]), P, .4, 'AB', m=m['room'], view='z=98.5', note='both ends of the room for the rail'),
                F(('face', r(76.3, 17, 77)), P, .4, 'AB', m=m['pocket']),
                F(spring, 'position', .4, 'AC', '3.4 +0.2/-0.1', m=m['spring'], view=drive),
                F(deck, P, .4, 'AC', m=m['spring'], view=front),
                F(('holes', [(23, 28.1, 75), (-8.8, 29.55, 75)] if s > 0 else [(23, -28.1, 75), (-23, -28.1, 75)], 3.6), 'position', .3, 'ACB', '3.6 +0.15/-0.05', 'M', m=m['plate'], view='z=77'),
                F(('holes', [(x, s * 3, z) for x, z in ((43.6, 57), (-43.6, 57), (57, 67.6), (-57, 67.6))], 4.0 if s > 0 else 3.4), 'position', .3, 'AB',
                  '4.0 +0.10/-0.15' if s > 0 else '3.4 +0.25/-0.15', None if s > 0 else 'M', m=m['long']),
                F(('slot', (0, s * 3, 4), 70.8), 'position', .2, 'AB', '70.8 +0.2/-0.2', 'M', m=m['foot'], view='-z'),
                F(('faces', [(10, s * 27.8, 8), (30, s * 27.8, 8), (-32, s * 27.8, 8)]), P, .4, 'AC', m=m['foot'], note='3 SURFACES', view='-z'),
                F(('holes', [(33, s * 23.2, 16), (-33, s * 23.2, 16)], 1.7), 'position', .3, 'AB', '1.7 +0.08/-0.20', m=m['board']),
                F(('faces', [(34.5, s * 25, 13.2), (-34.5, s * 25, 13.2)]), P, .4, 'AB', m=[m['board'], m['usb']], view=usb),
                F(('faces', [(37.5, 7.78 if s > 0 else -5.22, 23.1), (37.5, s * 2, 19.23), (37.5, s * 2, 27.03)]), P, .4, 'AB', m=m['usb'], view=usb),
                F(('face', r(-76.7, 15.3, 98.7)), P, .4, 'AB', m=m['deck'], view='z=98.5'),
            ],
            basic=[
                B(('plane', r(75, 0, 70)), seat, 'y', 30.2, view=drive), B(plate, slot, 'z', 21.9, view=drive), B(plate, spring, 'z', 17.65, view=drive), B(plate, deck, 'z', 24.4, view=front),
                B(plate, ('face', (10, s * 27.8, 8)), 'z', 65.5, view=usb), B(seat, ('face', r(0, 28.6, 88)), 'y', 1.6, view='z=98.5'),
                B(plate, ('face', (34.5, s * 25, 13.2)), 'z', 60.3, view=usb),
                B(('hole', (-67, s * 3, 71.2), UP), ('hole', (67, s * 3, 71.2), UP), 'x', 134), B(('hole', (-41, s * 3, 42.8), 3.0), ('hole', (67, s * 3, 71.2), UP), 'z', 28.4),
                B(('face', r(-75.5, 15.94, 79.25)), ('face', r(76.3, 27.02, 95.4)), 'x', 151.8, view='z=98.5'),
            ],
            general=G(.6, 'AB'),
            measure=lines))


# ================================================================ small parts of the drive
_ins = ('holes', [(32.5, 12, 87.7), (32.5, 12, 94.1)], 4.1)
_nose_back, _nose_gear, _nose_spring = ('face', (34, 14.9, 91)), ('face', (11, 2.5, 84.9)), ('hole', (31, 7.75, 91.15), 3.4)
NOSE = dict(
    notes=['Two equal pieces, the same part left and right. Print one spare.', 'The cones of the jaw give nothing, the soft plastic gives. Put both screws in loose, then tighten.',
           'The insert holes lie on their side on the printer: turn a 4.0 drill in by hand, 4.6 deep. The size counts after that.'],
    gdt=dict(
        datums=[D('A', _nose_back, 'Face against the neck of the jaw', 'Lay it on float glass', m=1),
                D('B', _ins, 'Pattern of the 2 insert holes', 'A 4.0 drill shank in each hole', size='4.1 +0.1/-0.2')],
        frames=[F(_ins, 'position', .3, 'A', '4.1 +0.1/-0.2', m=[2, 3, 4]),
                F(_nose_gear, P, .3, 'AB', m=5),
                F(_nose_spring, 'position', .4, 'AB', '3.4 +0.1/-0.2', m=6)],
        basic=[B(_nose_gear, ('hole', (32.5, 12, 87.7), 4.1), 'z', 2.8, view='+y'), B(_nose_back, _nose_spring, 'y', 7.15), B(('hole', (32.5, 12, 87.7), 4.1), ('hole', (32.5, 12, 94.1), 4.1), 'z', 6.4, view='+y'),
               B(_nose_gear, _nose_spring, 'z', 6.25, view='-x')],
        general=G(.6, 'AB'),
        measure=[
            ('Face A', 'Float glass', 'Does not rock', 'Rub it on sandpaper on the glass'),
            ('Insert holes, distance', 'Two 4.0 drill shanks in the holes. Caliper over both, then between both, add and divide by two', '6.2 to 6.6', 'The jaw decides, see line 4'),
            ('Insert holes, square', 'A 4.0 drill shank turned in by hand, small square on the face', 'Goes in 4.6 deep and stands square by eye', 'Turn a 4.0 drill in by hand'),
            ('Screws', 'Nose on the jaw, both M3 x 12 by hand', 'Both start, no gap at the neck', 'Warm one insert and move it'),
            ('Air over the gear', 'In the trial of build step 6, rails pushed toward the fingertips: 0.1 leaf between nose and gear, whole stroke', 'Passes everywhere (0.6 drawn)', 'Sand the lower face, the one with this number'),
            ('Spring hole', 'Plug and springs on, strip of paper along the spring', 'The spring touches neither gear nor deck, the paper passes', 'Loosen, push the plug aside, tighten'),
        ]))

SPRING_PLUG = dict(
    notes=['Four equal pieces. Each plug stays with its spring.', 'Sizes of the two cores count after filing, between the ridges.', 'The ridges hold the spring: do not file them off. The pull test decides, not the caliper.'],
    gdt=dict(
        datums=[D('A', ('face', (3.3, 0, 0)), 'Face with the insert', 'Lay it on float glass'),
                D('B', ('hole', (0, 0, 2), 4.0), 'Hole for the insert', 'Drill shank that just fits (3.9 or 4.0), or a long M3 screw in the insert', size='4.0 +0.10/-0.15')],
        frames=[F(('hole', (0, 0, 2), 4.0), 'perpendicularity', .1, 'A', '4.0 +0.10/-0.15', m=2),
                F(('shaft', (0, 0, 2.5), 10.3), 'position', .4, 'AB', '10.3 0/-0.25', m=1),
                F(('shaft', (0, 0, 7), 6.2), 'position', .4, 'AB', '6.2 0/-0.25', m=1)],
        general=G(.4, 'AB'),
        measure=[
            ('Cores and ridges', 'The spring itself, turned on by hand', 'Goes on up to the shoulder and holds when you pull by hand', 'Clean the valleys with a file until it turns on'),
            ('Hole square to A', 'Long M3 screw in the insert, small square on the face', 'Stands square by eye', 'Warm the insert and set it straight, press with the cold bar'),
            ('Insert', 'Steel ruler over the face', 'Flush or up to 0.1 below', 'Press with the cold bar'),
            ('Strength', 'Screw in the insert, luggage scale', 'Bare plug: 80 N once. Finished pair: 60 N', 'Print a new plug, set the insert again'),
        ]))

# ================================================================ bench tools, rail/bench/table.py
RACK_GAUGE = dict(
    notes=['Bench tool. The frame counts for the finished tool: the print comes out 3.0, rub it to 2.95 on sandpaper on glass.', 'The outline 34 x 14 has no function.'],
    gdt=dict(
        datums=[D('A', ('face', (3, 7, 0)), 'Lower face', 'Lay it on float glass')],
        frames=[F(('face', (3, 3, 2.95)), P, .06, 'A', m=1)],
        basic=[B(('face', (3, 7, 0)), ('face', (3, 3, 2.95)), 'z', 2.95)],
        general=G(1.0, 'A'),
        measure=[('Thickness', 'Caliper at all four corners, beside the number', '2.92 to 2.98, corners equal within 0.03', 'Too thick: rub on. Too thin: one layer of kitchen foil (0.015), or print again')]))

SPRING_STRETCHER = dict(
    views=['y=0 from -y', '+z'],
    notes=['Bench tool, held by hand.'],
    gdt=dict(
        datums=[D('A', ('face', (0, 0, 0)), 'Lower face', 'Lay it on float glass')],
        frames=[F(('faces', [(40.45, 0, 4.9), (-40.45, 0, 4.9)]), P, .5, 'A', m=[1, 2])],
        basic=[B(('face', (40.45, 0, 4.9)), ('face', (-40.45, 0, 4.9)), 'x', 80.9)],
        general=G(.8, 'A'),
        measure=[
            ('Outside of the two lips', 'Caliper', '80.4 to 81.4', 'Print again'),
            ('It works', 'Thick spring in the channel, five coils outside each lip', 'Lies in the channel, both lips go between two coils, as long as the thin spring on its two plugs', 'Thin the lip with a file, or move by one coil'),
        ]))

LENGTH_BAR = dict(
    views=['+z', '-y'],
    notes=['Bench tool. No tolerance on purpose: the error of this bar IS the result.', 'Cut the squeezed first layer off both ends before you measure, it adds length.', 'Reject only a bar with a corner that lifted by more than 1 mm.'],
    gdt=dict(
        basic=[B(('face', (-70, 0, 1.5)), ('face', (70, 0, 1.5)), 'x', 140, m=1, view='+z')],
        general='No tolerance: this bar is a gauge for the printer. The number in the box is what the CAD says.',
        measure=[('Length', 'Bar cold and flat on the table. Caliper over both ends, three times, take the middle number', '139.75 to 140.25',
                  'Scale BOTH shells by 140 divided by your number, in x and y of the bed. Example: 139.6 gives 100.3 %')]))

GDT = {'Front Shell': shell(1), 'Back Shell': shell(-1), 'Nose': NOSE, 'Spring Plug': SPRING_PLUG}
GDT_BENCH = {'Rack Gauge': RACK_GAUGE, 'Spring Stretcher': SPRING_STRETCHER, 'Length Bar': LENGTH_BAR}
