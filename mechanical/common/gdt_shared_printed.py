"""GD&T of the printed parts that both hands share: fingers, pads, small shell parts, camera mount, the two rubber stops of OLGA Rail, print coupons.
ASME Y14.5-2018. How an entry is written: cadkit/DRAWINGS.md, chapter GD&T. Where the numbers come from: tolerances/PROCESS.md.

    python cadkit/drawing.py link inspect "Hard Finger 62"      -> common/drawings/inspect_hard_finger_62.pdf
    python cadkit/drawing.py options inspect                     -> options/drawings/inspect_*.pdf

cadkit/drawing.py merges GDT with DRAW of every table. area = folder that gets the sheet. Nothing is built or measured yet.
The words after # say why a zone has its size."""

ABC = ['A', 'B', 'C']
BOTH = 'Shared part: the same for OLGA Link and OLGA Rail.'
GLASS = 'Float glass and a feeler gauge'


def D(letter, on, what, how, **k):
    return dict(letter=letter, on=on, what=what, how=how, **k)


def F(on, char, zone, refs, m, mod=None, size=None, **k):
    """one frame. m = line in measure"""
    q = dict(on=on, char=char, zone=zone, refs=list(refs), m=m, **k)
    if mod:
        q['mod'] = mod
    if size:
        q['size'] = size
    return q


def B(a, b, value, along=None, **k):
    return dict(a=a, b=b, value=value, **({'along': along} if along else {}), **k)


# ================================================================ fingers
KEY, KEY_END, M5 = ('tab', (30, 0, -.7), 5.9), ('face', (30, 0, -1.9)), ('hole', (13.86, 0, 4), 5.5)
TRY_GROOVES = ('Grooves for the pad', 'The real pad', 'It goes in by hand and clicks', 'Too tight: scrape the groove with a knife')


def foot(x, name):
    """the foot of all fingers: datums, frames and the first four lines of measure. x = a point on the front strip"""
    A = ('faces', [(x, 10, 0), (34, 0, 0)])
    datums = [D('A', A, 'Underside of the foot, both strips', 'Two equal pieces of float glass with a gap of about 7 between them, the key hangs in the gap', with_frame=True),
              D('B', KEY, 'Middle of the cross key', 'Caliper over the key, half of the number is the middle'),
              D('C', M5, 'Hole for the M5 screw', 'A 5.4 or 5.5 drill shank in the hole')]
    frames = [F(A, 'profile', .15, [], 1, n=2, note='2 SURFACES'),                        # a foil of 0.1 under one end of the foot moves the tip by 0.2
              F(KEY, 'perpendicularity', 0, ['A'], 2, 'M', '5.9 +0.1/-0.1', view='-z'),                            # largest key 6.00 in the smallest groove 6.05
              F(KEY_END, 'profile', .3, ['A'], 3),                                                      # groove 2.1 deep at the least, key 2.05 at most
              F(M5, 'position', .25, ['A', 'B(M)'], 4, 'M', '5.5 +0.15/-0.05', note='run a 5.5 drill through')]         # 5.45 - 5.00 = 0.45 = finger 0.25 + seat 0.20
    measure = [('Foot, both strips', 'Two pieces of float glass with a gap for the key, feeler gauge', 'A 0.15 leaf goes under no strip', 'Sand it on glass with paper 240'),
               ('Key, width', 'Caliper at three places, then the real groove', '5.80 to 6.00, and it drops in', 'Too wide: file both sides. Too narrow: push both fingers inward while you tighten'),
               ('Key, end', 'Caliper from the foot to the end of the key. Then on the seat, feeler gauge', '1.75 to 2.05. No 0.05 leaf goes under the foot', 'File the end of the key, it stands on the floor of the groove'),
               ('M5 hole', '5.5 drill, run it through once. Then the screw on the seat', 'A 5.4 shank falls through, the screw starts by hand', f'Open the hole of the {name} to 5.8, never the seat')]
    return A, datums, frames, measure


SCREW = ('Washer face: how far the screw stands out below the foot', 'M5 x 16 and washer in place, caliper', 'Rail: at most 6.6. Link: at most 7.4', 'Take a shorter one of the pack or grind its tip')


def hard(L, z2, general):
    A, datums, frames, measure = foot(15, 'finger')
    pad, washer, tip, strip = ('face', (2, 8, 35)), ('face', (13.86, 3.2, 8.5)), ('face', (4, 0, L)), ('face', (15, 10, 0))
    grooves = ('faces', [q for z in (14.5, z2) for q in ((3.3, 8, z), (2.31, 8, z - 1.81), (2.31, 8, z + 1.81))])
    frames += [F(pad, 'perpendicularity', .25, ['A'], [5, 10], view='y=0'),                                               # two fingers use all of the 0.5 that is allowed between the tips
               F(pad, 'profile', .5, ['A', 'B(M)'], 6, view='y=0'),                                                 # 0.25 of the 0.70 per side at the closed end of the Rail
               F(washer, 'profile', .3, ['A'], 7, note='washer face'),                                                      # the M5 x 16 must not touch the deck of the Rail
               F(grooves, 'profile', .4, ['A', 'B(M)'], 8, n=6),                                        # both ribs of the pad go in at once, 0.12 play per side
               F(tip, 'profile', .4, ['A'], 9)]                                                         # both tips at one height within 0.3
    measure += [('Lean of the pad face', 'Finger screwed down, square on the seat, feeler gauge', 'A 0.25 leaf does not go between them', 'Foil under one end of the foot, 0.015 per layer'),
                ('Place of the pad face', 'Caliper from the pad face to the far side of the key', '30.70 to 31.20', 'Larger: sand the pad face. Smaller: use it, then try the paper strip in the closed Rail'),
                SCREW, TRY_GROOVES,
                ('Tips of the pair', 'Hand closed, flat plate across both tips, feeler gauge', 'A 0.3 leaf does not go under the plate', 'Sand the longer finger'),
                ('Gap at the tips', 'Pads on, hand closed, feeler gauge', 'A 0.5 leaf does not go between the pads at the tip', 'Foil under one end of the foot')]
    return dict(views=[('y=0', 'CUT Y = 0'), '-z'], notes=[BOTH, 'The cut is seen from +Y.', 'Print both fingers of a pair on one plate, lying on the side, never upright.', 'Cut the squeezed first layer off with a knife.'],
                gdt=dict(datums=datums, frames=frames, general=dict(zone=general, refs=ABC), measure=measure,
                         basic=[B(KEY, M5, 16.14, 'x', view='y=0', outside=True), B(KEY, pad, 28, view='-z'), B(strip, washer, 8.5), B(strip, tip, L), B(strip, KEY_END, 1.9, outside=True)]))


def pad(z2, general):
    back, ribs, grip = ('plane', (2, 8, 30)), ('faces', [(2.25, 8, z) for z in (12.92, 16.08, z2 - 1.58, z2 + 1.58)]), ('plane', (0, 8, 11.5))
    bumps = ('shafts', [(3.5, 0, 14.5), (3.5, 0, z2)], 3.0)
    return dict(views=['+y', '+x'], notes=[BOTH, 'Measure the pad clicked into its real finger and pressed flat by hand (restrained). The ribs stick out, so it does not lie on glass.', 'The two pads of a hand come from one plate. Dry the TPU before you print.'],
                gdt=dict(
        datums=[D('A', back, 'Back face, all parts between the ribs', 'Pad clicked into the real finger, pressed flat by hand'),
                D('B', ribs, 'The two ribs together, their slanted sides', 'The two grooves of the real finger', with_frame=True),
                D('C', bumps, 'The two click bumps', 'The dimples in the grooves of the real finger')],
        frames=[F(grip, 'profile', .6, ['A'], 1, note='between the grip grooves'),                                                       # part of the 0.70 per side at the closed end of the Rail
                F(grip, 'parallelism', .25, ['A'], [2, 5]),                                                  # 0.5 is allowed at the tip for the pair
                F(ribs, 'profile', .6, ['A'], 3, n=4, view='+y'),                                                  # finer than TPU holds: the real finger is the gauge
                F(bumps, 'position', .4, ['A', 'B'], 4, None, '3 +0.3/-0.3', n=2, view='+x')],
        general=dict(zone=general, refs=ABC),
        basic=[B(back, grip, 2), B(('shaft', (3.5, 0, 14.5), 3), ('shaft', (3.5, 0, z2), 3), z2 - 14.5, view='+y')],
        measure=[('Thickness from back to grip face', 'Caliper with almost no force, at the four corners between the grip grooves', '1.7 to 2.3', 'Print it again, look at the first layer'),
                 ('Even thickness', 'The same four numbers', 'Largest minus smallest: 0.25 at most', 'Pick the two pads that are closest to each other for one hand'),
                 ('Ribs', 'The real finger', 'Goes in by hand, stays in when you pull with two fingers', 'Too tight: cut thin slices off the rib. Too loose: one thin drop of super glue at the lower end'),
                 ('Click bumps', 'The real finger', 'Two clicks. Edge level with the side of the finger within 0.5', 'Trim the bump'),
                 ('Both pads in the closed hand', 'A lamp behind the pads', 'No light at the tip over more than a third of the width', 'Foil under one end of the foot of the finger')]))


def shell():
    A, datums, frames, measure = foot(20, 'shell')
    top, lip, back, strip = ('face', (20, 8, 8.5)), ('face', (6, 0, 4)), ('face', (26.6, 0, 20)), ('face', (20, 10, 0))
    frames += [F(top, 'profile', .3, ['A'], 5),                                                         # the M5 x 16 must not touch the deck of the Rail
               F(lip, 'profile', .3, ['A'], 6),                                                         # leaves 4.0 for the toe of 4.1
               F(back, 'profile', .4, ['A', 'B(M)'], 7)]                                                # takes the grip force, 0.1 air to the soft finger
    measure += [SCREW, ('Lip over the toe', 'Shell on the edge of float glass, key over the edge. Drill shanks 3.8 and 4.2', '3.8 slides between glass and lip, 4.2 does not', 'Scrape the lip, then try the real soft finger'),
                ('Support face', 'Soft finger pushed in, feeler gauge', 'A 0.3 leaf does not go between its rear wall and the shell', 'Use it, the soft finger leans on the shell a little later')]
    return dict(notes=[BOTH, 'The slot for the toe exists only when the shell stands on its seat or on glass.', 'Cut the squeezed first layer off under the lip and at the key.'],
                gdt=dict(datums=datums, frames=frames, general=dict(zone=.6, refs=ABC), measure=measure,
                         basic=[B(KEY, M5, 16.14, 'x'), B(KEY, back, 3.4), B(strip, lip, 4), B(strip, top, 8.5), B(strip, KEY_END, 1.9)]))


def soft():
    sole, rear, wide = ('face', (22, 8, 8.5)), ('face', (26.5, 0, 20)), ('tab', (7, 0, 11), 27)
    return dict(notes=[BOTH, 'Measure it lying on its side on glass, without load.', 'No published spread was found for PEBA 90A, the limits borrow the numbers of TPU.', 'Grip force 30 N usual, 40 N at most. Both fingers come from one plate.'],
                gdt=dict(
        datums=[D('A', sole, 'Underside of the sole', 'Lay the sole on the top face of the Finger Shell'),
                D('B', rear, 'Rear wall', 'Lean it on the support face of the Finger Shell'),
                D('C', wide, 'Middle of the width', 'Caliper over both sides, half of the number is the middle', size='27 +0.3/-0.3')],
        frames=[F(('faces', [(6, 0, 4.1), (5, 0, 0)]), 'profile', .6, ['A', 'B'], 1, n=2, note='toe, upper and lower face'),              # toe 4.1 in a room of 4.0
                F(('tabs', [(10, 8, 40.854), (9, 8, 47.419), (6.7, 8, 53.51)], 1.26), 'position', .6, ['A', 'B'], 2, 'M', '1.26 +0.15/-0.15', n=3),      # 0.15 thicker = 40 % stiffer
                F(('tabs', [(25.24, 8, 20), (7.26, 8, 17)], 2.52), 'parallelism', .3, ['B'], 3, None, '2.52 +0.2/-0.2', n=2),
                F(('hole', (13.86, 0, 10), 10.8), 'position', .5, ABC, 4, 'M', '10.8 +0.3/-0.3'),       # the washer stands on the shell, not on the soft sole
                F(('hole', (13.86, 0, 50), 6), 'position', 1.0, ABC, 5, 'M', '6 +0.3/-0.3'),            # hex key 4.6 over its corners
                F(('face', (3.514, 8, 45)), 'profile', .8, ['A', 'B'], 6)],
        general=dict(zone=1.0, refs=ABC),
        measure=[('Toe', 'The real shell on float glass or on its seat', 'The toe goes under the lip by hand and does not rattle', 'Too thick: sand its underside. Loose: use it, look again after the first day'),
                 ('Three fins, thickness', 'Caliper from the side, almost no force', '1.11 to 1.41', 'Correct the flow of the printer, print again'),
                 ('Front and rear wall, thickness', 'Caliper from the side, almost no force', '2.32 to 2.72', 'Correct the flow, print again'),
                 ('Hole for the washer', 'The real M5 washer', 'It falls through onto the shell', 'Cut the hanging roof of the hole off with a knife'),
                 ('Hole for the hex key', 'The long 4 mm hex key', 'It reaches the screw and does not rub', 'Cut the hole free'),
                 ('The pair', 'Kitchen scale: press each tip down by the same 5 mm', 'The two forces are within 20 % of each other (our choice)', 'Pair it with another finger')]))


# ================================================================ small parts of the shell
def ring():
    A = ('shaft', (0, 0, 0), 31.4)
    return dict(views=['+z', 'x=0'], notes=[BOTH, 'The size is the only control of the outside: no point stands outside a perfect cylinder of 31.48 (Rule 1 of the standard).', 'It only helps to find the middle. The 6 mm pin sets the place, four M6 screws hold the plate.', 'Never press the ring in with force, it must come out again. Put the seam of the slicer on one line.'],
                gdt=dict(datums=[D('A', A, 'Outside cylinder', 'The recess in the robot flange', size='31.4 +0.08/-0.2', m=[1, 2])], frames=[], general=dict(zone=.6, refs=['A'], m=3), basic=[B(('face', (14, 0, -3.8)), ('face', (14, 0, 2.8)), 6.6)],
                         measure=[('Outside', 'Caliper in four directions', '31.20 to 31.48', 'Larger: sand it. Smaller: use it with the 6 mm pin, or print again'),
                                  ('Fit in the robot', 'The recess in the robot flange', 'Slides in by hand, comes out with two fingers', 'Sand the seam and the lower edge first, then all round with paper 240'),
                                  ('Height', 'Ring in the robot, Robot Plate on top', 'The plate lies flat, no light under it', 'Sand one end face')]))


def ring80():
    A, T = ('shaft', (0, 0, 0), 49.9), ('tab', (23, 0, -1.35), 8.3)
    return dict(views=['+z', 'x=0'], notes=['For the UR Adapter (UR20 and UR30).', 'Measure how deep the recess of the robot is before you print. We found no figure for it.', 'The size is the only control of the outside: no point stands outside a perfect cylinder of 49.98 (Rule 1 of the standard).'],
                gdt=dict(datums=[D('A', A, 'Outside cylinder', 'The recess in the robot flange', size='49.9 +0.08/-0.2', m=1)],
                         frames=[F(T, 'perpendicularity', .2, ['A'], 2, None, '8.3 +0.2/-0.3')],        # the ring never lifts the adapter
                         general=dict(zone=.6, refs=['A']),
                         measure=[('Outside', 'Caliper in four directions, then the robot flange', '49.70 to 49.98, slides in by hand', 'Sand the seam, then the lower edge, then all round'),
                                  ('Height', 'Caliper at four places. Depth of the robot recess with the caliper', '8.0 to 8.5, and at least 0.2 less than the recess + 3.0', 'Sand one end face on glass')]))


def flap():
    under, wide, high, neck, out = ('plane', (-1.45, -7, 0)), ('tab', (-3, 0, 0), 12.9), ('tab', (-3, 0, 0), 7.7), ('shaft', (-2.4, 15.5, 0), 3), ('face', (0, 0, 0))
    return dict(views=['-x', '+z'], notes=[BOTH, 'Measure it closed in the shell or in the coupon (restrained).', 'Try the flap of the test coupon first.', 'The flap keeps dust out. It is no seal against water.'],
                gdt=dict(
        datums=[D('A', under, 'Underside of the flap', 'The step round the window of the shell'), D('B', wide, 'Middle of the plug, 12.9 wide', 'The window of the shell'), D('C', high, 'Middle of the plug, 7.7 high', 'The window of the shell')],
        frames=[F(wide, 'perpendicularity', .4, ['A'], 1, None, '12.9 +0.3/-0.3'),                      # 0.05 play per side, the hollow plug gives way
                F(high, 'perpendicularity', .4, ['A', 'B'], 1, None, '7.7 +0.3/-0.3'),
                F(('face', (-.7, 0, 5.08)), 'profile', .6, ABC, 2, around=True),                        # gap 0.12 is finer than TPU holds: trim it
                F(neck, 'position', .6, ABC, 3, 'M', '3 +0.3/-0.3'),
                F(out, 'profile', .6, ['A'], 4)],
        general=dict(zone=.6, refs=ABC, m=5), basic=[B(wide, neck, 15.5, 'y'), B(('face', (-1.45, 12.5, 3)), out, 1.45)],
        measure=[('Plug, width and height', 'The window in the shell or in the coupon', 'Goes in with one finger', 'Cut thin slices off its sides'),
                 ('Outline', 'Flap closed', 'Lies down by itself, stays closed when you shake the part', 'Cut 0.1 to 0.2 off the edge with a sharp knife'),
                 ('Neck and head of the anchor', 'The 3.4 hole in the shell or in the coupon', 'The head snaps through and holds when you pull with two fingers', 'Open the hole to 3.6'),
                 ('Outside face', 'Finger tip and a 0.3 leaf laid beside it', 'Stands out no more than the leaf', 'Sand the outside, never the hinge'),
                 ('Hinge, 0.8 thick', 'Bend it ten times', 'No white line, no crack', 'Print again, drier and 5 °C hotter')]))


def grommet():
    under, neck, collar, bore = ('face', (-5.2, 0, 1.2)), ('shaft', (0, 0, 2), 9), ('shaft', (0, 0, .6), 12), ('hole', (0, 0, 2), 5.1)
    return dict(views=['x=0', '+z'], notes=[BOTH, 'Measure it with the slit closed by hand (restrained).', 'Cut the slit open with a knife when the print closes it.', 'It guards the cable against the edge of the shell. The cable ties take the pull.'],
                gdt=dict(
        datums=[D('A', under, 'Underside of the collar', 'The floor of the counterbore in the shell'), D('B', neck, 'Neck', 'The 9 mm hole in the shell')],
        frames=[F(neck, 'perpendicularity', .4, ['A'], 1, None, '9 +0.3/-0.3'), F(collar, 'position', .4, ['A', 'B'], 2, 'M', '12 +0.3/-0.3'), F(bore, 'position', .6, ['A', 'B'], 3, 'M', '5.1 +0.3/-0.3', view='x=0')],
        general=dict(zone=.6, refs=['A', 'B']),
        measure=[('Neck', 'The real hole in the shell', 'The lip snaps behind the wall', 'Too tight: sand the neck. Loose: use it, the lip holds it'),
                 ('Collar', 'The counterbore of the shell', 'Lies flat, 0.3 above the shell at most', 'Cut its edge with a knife'),
                 ('Bore', 'The real cable', 'The cable is not squeezed flat', 'Turn a 5.5 drill through by hand')]))


# ================================================================ OLGA Rail: rubber stops
def stop_closed():
    glue, work = ('face', (-73.2, 17.9, 93)), ('face', (-71.2, 17.9, 93))
    return dict(area='rail', views=['+y', '+x'], notes=['OLGA Rail, two pieces per hand. Print six and pick two.', '2.0 is 10 full layers of 0.2.', 'The place on the wall may be 0.5 off.'],
                gdt=dict(datums=[D('A', glue, 'Glue face', 'Lay it on a flat plate')], frames=[F(work, 'profile', .2, ['A'], [1, 2])],      # 0.10 of the 0.70 per side after the pads
                         general=dict(zone=.6, refs=['A']), basic=[B(glue, work, 2.0)],
                         measure=[('Thickness at both ends', 'Caliper, almost no force', '1.9 to 2.1', 'Thicker: rub the glue face on paper 240 on glass. Thinner: take another one'),
                                  ('Paper test, before you glue', 'Stops held with tape, pads on, hand closed, two strips of paper', 'Paper moves freely between jaw and stop on both sides. The pads hold their strip', 'Sand the stop, not below 1.9')]))


def stop_open():
    glue, work = ('face', (76.3, 17.4, 76.7)), ('face', (74.742, 17.4, 76.7))
    return dict(area='rail', views=['+y', '-x'], notes=['OLGA Rail, two pieces per hand.', '1.56 prints as 1.6, that is 8 layers.', 'The pocket is only 0.1 larger all round, so trim the edge when it does not go in.'],
                gdt=dict(datums=[D('A', glue, 'Glue face', 'Lay it on a flat plate')], frames=[F(work, 'profile', .4, ['A'], 1), F(work, 'parallelism', .2, ['A'], [2, 4])],      # 0.30 per side after the full 140
                         general=dict(zone=.6, refs=['A'], m=3), basic=[B(glue, work, 1.56)],
                         measure=[('Thickness', 'Caliper, almost no force', '1.36 to 1.76', 'Thicker: rub the glue face on paper 240'),
                                  ('Even thickness', 'Caliper at both ends', 'Within 0.2', 'Sand the thick end'),
                                  ('Dry fit', 'Its pocket, without glue', 'Lies flat on the floor of the pocket', 'Cut the edge'),
                                  ('Full opening', 'Open the hand by hand to 140.0 between the pads', 'The rack does not touch the stop yet', 'Sand the stop')]))


# ================================================================ camera mount
CAM = 'Camera mount, fits OLGA Link and OLGA Rail.'
TWO = ('slots', [(3.2, 58, 15), (-3.2, 58, 15)], 3.3)


def bracket():
    xy = [(s * 40.5, y, 5.1) for s in (1, -1) for y in (12, -12)]
    holes, wide, bar, mast = ('holes', xy, 4.5), ('slot', (0, 6, 3), 80.3), ('face', (20, 36.4, 8)), ('face', (8, 47.1, 20))
    cones, rails, nut = ('faces', [(s * 39.35, y, 8.75) for s in (1, -1) for y in (12, -12)]), ('slot', (0, 48.8, 20), 24.4), ('slot', (0, 39, 20), 8.2)
    return dict(area='options', views=['-z', 'x=0 from -x'], notes=[CAM, 'These four screws also hold the gripper on the robot. Run a 4.5 drill through the four holes of this bracket, never through the holes of the Foot Strips.', 'The camera is aimed by hand and calibrated after mounting. What counts is that nothing moves later.'],
                gdt=dict(
        datums=[D('A', holes, 'The four M4 holes together', 'The four screws in the foot of the gripper, tightened crosswise'), D('B', wide, 'Middle between the two legs', 'Caliper between the legs, half of the number is the middle')],
        frames=[F(holes, 'position', .15, [], 1, 'M', '4.5 +0.15/-0.05', n=4, note='to each other, after a 4.5 drill'),      # 4.45 - 4.00 = 0.45 = 0.20 on purpose + 0.15 + threads 0.10
                F(cones, 'profile', .3, ['A'], 2, n=4, view='x=0 from -x', note='the four cones'),                                                 # all four touch, else the bracket rocks
                F(wide, 'perpendicularity', .3, ['A'], 3, None, '80.3 +0.2/-0.2'),
                F(bar, 'profile', .5, ['A', 'B'], 4),                                                   # 0.4 air to the body
                F(mast, 'flatness', .2, [], 5, view='-z'),
                F(rails, 'position', .2, ['A', 'B'], 6, 'M', '24.4 +0.1/-0.2'), F(nut, 'position', .2, ['A', 'B'], 7, 'M', '8.2 +0.1/-0.2')],      # rails and nut channel on one middle, else the M5 binds
        general=dict(zone=.8, refs=['A', 'B']),
        basic=[B(('hole', xy[0], 4.5), ('hole', xy[1], 4.5), 24), B(('hole', xy[0], 4.5), bar, 24.4)],
        measure=[('M4 holes', '4.5 drill, run it through. Then all four M4 x 16, loose', 'A 4.4 drill shank falls through. Each screw starts by hand', 'Open the hole that binds to 4.7 at most'),
                 ('Cones', 'Screws tight, feeler gauge', 'Nothing rocks. A 0.2 leaf does not go between a cone and its countersink', 'Scrape the cone that is too high'),
                 ('Width between the legs', 'Caliper, inside jaws. Then the foot', '80.1 to 80.5, goes over the foot by hand', 'Sand the insides of the legs'),
                 ('Front bar', 'Screws tight, a strip of paper', 'The paper passes between bar and body', 'Sand the bar'),
                 ('Front face of the mast', 'Steel ruler on edge, feeler gauge. Then clamp the slide', 'A 0.2 leaf goes under the ruler nowhere. The slide does not rock', 'Sand the face'),
                 ('Guide rails', 'The real slide with screw and nut', 'Moves by hand over the full height', 'Sand the sides of the slide'),
                 ('Nut channel', 'The real M5 lock nut and washer', 'They slide up by hand, the nut does not turn', 'File the channel')]))


def slide():
    rear, wide, clamp, tilt, pocket = ('face', (0, 47.1, 8)), ('tab', (0, 49.5, 8), 24), ('hole', (0, 49, 0), 5.5), ('axis', (0, 62.1, 15), 5.5), ('slot', (-9, 62.1, 15), 8.15)
    return dict(area='options', views=['-x', 'x=0', '+z'], notes=[CAM, 'The tilt is set by hand, so it has no tolerance.', 'Clean the first layer all round, it runs on the mast.'],
                gdt=dict(
        datums=[D('A', rear, 'Rear face', 'Lay it on float glass'), D('B', wide, 'Middle of the width', 'Caliper over both sides, half of the number is the middle'), D('C', clamp, 'Hole for the clamp screw', 'A 5.4 or 5.5 drill shank in the hole')],
        frames=[F(rear, 'flatness', .2, [], 1, view='+z'), F(wide, 'perpendicularity', .2, ['A'], 2, None, '24 +0.15/-0.15'),
                F(clamp, 'position', .3, ['A', 'B'], 3, 'M', '5.5 +0.15/-0.05', note='run a 5.5 drill through'),
                F(tilt, 'position', .6, ABC, 4, None, '5.5 +0.15/-0.05', note='drill all three in one pass', view='-x',      # height over the clamp hole: as the general profile
                  also=dict(char='position', zone=.45, mod='M', refs=['A', 'B'])),                      # 5.45 - 5.00
                F(TWO, 'position', .2, ['A', 'B'], 5, 'M', '3.3 +0.1/-0.2', n=2),                       # both prongs of a head go in at once
                F(pocket, 'position', .4, ['A', 'B'], 6, 'M', '8.15 +0.16/-0.4')],
        general=dict(zone=.6, refs=ABC), basic=[B(rear, tilt, 15, view='-x'), B(clamp, tilt, 15, 'z', view='x=0')],
        measure=[('Rear face', GLASS, 'A 0.2 leaf goes under it nowhere', 'Sand it'),
                 ('Width', 'Caliper, then the guide rails of the bracket', '23.85 to 24.15, moves by hand over the full way', 'Sand the sides'),
                 ('Clamp hole', '5.5 drill, run it through. Then screw, washer and nut on the bracket', 'They go together by hand, the slide still moves', 'Open this hole to 5.8'),
                 ('Tilt hole', '5.5 drill through all three prongs', 'The M5 x 20 goes through by hand', 'Drill again in one pass'),
                 ('Two gaps', 'The real camera head', 'Both prongs go in at once', 'File the prongs of the head'),
                 ('Pocket for the lock nut', 'The real M5 lock nut', 'Sits on the floor and does not turn', 'Too tight: file the flats. Too loose: a drop of glue')]))


TILT, SHELF = ('axis', (0, 0, 0), 5.5), ('tabs', [(3.2, 0, 4.5), (-3.2, 0, 4.5)], 3)


def head(face, prongs, flat, leaf_words, name, what_face, how_face, value, more=(), rows=(), general=.6, notes=(), basic=(), gm=None, views=None):
    """camera head: the face for the camera, two prongs, tilt hole"""
    return dict(area='options', notes=[CAM, *notes], **({'views': views} if views else {}),
                gdt=dict(datums=[D('A', face, what_face, how_face), D('B', prongs, 'Middle between the two prongs', 'Caliper over both prongs, half of the number is the middle'), D('C', TILT, 'Tilt hole', 'A 5.4 or 5.5 drill shank through both prongs')],
                         frames=[F(face, 'flatness', flat, [], 1), F(prongs, 'position', .2, ['A'], 2, 'M', '3 +0.15/-0.15', n=2),
                                 F(TILT, 'position', .45, ['A', 'B'], 3, 'M', '5.5 +0.15/-0.05', note='drill both in one pass'), *more],
                         general=dict(zone=general, refs=ABC, **({'m': gm} if gm else {})), basic=[B(face, TILT, value), *basic],
                         measure=[(what_face, GLASS, f'A {flat} leaf goes under it nowhere', leaf_words),
                                  ('Two prongs', 'Caliper, then the Camera Slide', '2.85 to 3.15, both go into the gaps at once', 'File them'),
                                  ('Tilt hole', '5.5 drill through both prongs, then the M5 screw', f'It goes through {name} and slide by hand', 'Drill again in one pass'), *rows]))


def adapter():
    pan, up = ('axis', (0, 0, 30), 5.5), ('tabs', [(0, 3.2, 25), (0, -3.2, 25)], 3)
    return dict(area='options', notes=[CAM, 'It stands on two very small flats. Print it with a brim, a tilted print shows at the lower prongs.'],
                gdt=dict(
        datums=[D('A', SHELF, 'Middle between the two lower prongs', 'Caliper over both prongs, half of the number is the middle'), D('B', TILT, 'Tilt hole', 'A 5.4 or 5.5 drill shank through both prongs'), D('C', pan, 'Pan hole', 'A 5.4 or 5.5 drill shank through both prongs')],
        frames=[F(SHELF, 'position', .2, [], 1, 'M', '3 +0.15/-0.15', n=2, note='to each other'),
                F(TILT, 'perpendicularity', .45, ['A'], 2, 'M', '5.5 +0.15/-0.05', note='drill both in one pass'),
                F(pan, 'position', .45, ['A', 'B'], 3, 'M', '5.5 +0.15/-0.05', note='drill both in one pass'),
                F(up, 'position', .2, ABC, 4, 'M', '3 +0.15/-0.15', n=2)],
        general=dict(zone=.6, refs=ABC), basic=[B(TILT, pan, 30, 'z')],
        measure=[('Lower prongs', 'Caliper, then the Camera Slide', '2.85 to 3.15, both go into the gaps at once', 'File them'),
                 ('Tilt hole', '5.5 drill through both prongs, then the M5 screw', 'It goes through adapter and slide by hand', 'Drill again in one pass'),
                 ('Pan hole', '5.5 drill through both prongs, then the M5 screw', 'It goes through adapter and accessory by hand', 'Drill again in one pass'),
                 ('Upper prongs', 'Caliper, then the accessory', '2.85 to 3.15, both go in at once', 'File them')]))


GDT = {
    'Hard Finger 62': dict(area='common', **hard(62, 56, .6)), 'TPU Pad 62': dict(area='common', **pad(56, .8)),
    'Hard Finger 80': dict(area='options', **hard(80, 74, .8)), 'TPU Pad 80': dict(area='options', **pad(74, 1.0)),
    'Soft Finger 62': dict(area='options', **soft()), 'Finger Shell': dict(area='options', **shell()),
    'Centring Ring': dict(area='common', **ring()), 'USB Flap': dict(area='common', **flap()), 'Cable Grommet': dict(area='common', **grommet()),
    'Centring Ring 80': dict(area='options', **ring80()),
    'Stop Closed': stop_closed(), 'Stop Open': stop_open(),
    'Camera Bracket': bracket(), 'Camera Slide': slide(), 'Prong Adapter': adapter(),
    'USB Camera Holder': head(('plane', (-15.5, 30, 15.5)), ('tabs', [(3.2, 4.5, 0), (-3.2, 4.5, 0)], 3), .2, 'Sand it', 'holder', 'Board face', 'Lay it on float glass', 15.5,
                              more=[F(('holes', [(s * 14, y, 13) for s in (1, -1) for y in (5.5, 33.5)], 1.6), 'position', .6, ABC, [4, 5], None, '1.6 +0.1/-0.05', n=4, lower=dict(zone=.3, refs=['A']))],
                              rows=[('Your camera board, before you print', 'Caliper from hole to hole', '27.7 to 28.3, both ways', 'Change the hole pattern in the CAD'),
                                    ('Four pilot holes', '1.6 drill, run it through. Then the board on the face', 'All four holes are seen through the slots of the board', 'Leave that screw out, three are enough. Stop when the head touches the board')],
                              basic=[B(('hole', (14, 5.5, 13), 1.6), ('hole', (14, 33.5, 13), 1.6), 28), B(('hole', (14, 33.5, 13), 1.6), ('hole', (-14, 33.5, 13), 1.6), 28), B(TILT, ('hole', (14, 5.5, 13), 1.6), 5.5, 'y')],
                              notes=['The 28 x 28 pattern comes from a photo of the camera, not from a maker drawing.']),
    'Tripod Shelf': head(('face', (0, 13.5, 0)), SHELF, .3, 'Sand it', 'shelf', 'Camera face', 'Lay it on float glass', 13.5,
                         more=[F(('face', (18, 8.5, -3)), 'profile', .3, ['A'], 4)],                    # the 3/8 in screw goes 4.35 to 4.65 into the camera
                         rows=[('Shelf thickness beside the slot', 'Caliper', '4.85 to 5.15. The screw stands out less than the thread of the camera is deep', 'Put a washer under the screw head'),
                               ('Slot, 6.8 wide', 'The 1/4-20 screw', 'Slides along the full slot by hand', 'File the slot')],
                         gm=5, views=['+x', '+z', '-y'], basic=[B(TILT, ('slot', (0, 11, 15), 6.8), 15, 'z', view='-y')], notes=['Read how deep the thread of your camera is. The screw goes about 4.5 in.']),
    'Strap Shelf': head(('face', (0, 13.5, 0)), SHELF, .6, 'Sand it, or lay 1 mm rubber under the camera', 'shelf', 'Camera face', 'Lay it on float glass', 13.5, general=1.0,
                        rows=[('Two strap slots', 'The real strap', 'It goes through both slots', 'File them')], gm=4, views=['+x', '+z', '-y'], notes=['Print it with a brim and let it cool on the bed, its ends lift.']),
}


# ================================================================ print coupons (DRAW in print_coupon/*/table.py). Only the key is judged, all other pieces are read
def coupon(rows, notes):
    key, bed = ('tab', (-.7, 4.7, 2.5), 5.9), ('plane', (0, 0, 0))
    return {'Key 1': dict(notes=['This piece is the key of the fingers. The other pieces of the coupon are read, not judged: see the table.', *notes, 'Write printer, spool, date and correction on the coupon.'],
                          gdt=dict(datums=[D('A', bed, 'Underside of the piece Key 1', 'Stand it on a flat plate')], frames=[F(key, 'perpendicularity', 0, ['A'], 1, 'M', '5.9 +0.1/-0.1')],
                                   general='No general tolerance. The coupon is a gauge for your printer.', measure=[('Key 1, width', 'Caliper, then the real groove', '5.80 to 6.00, and it drops in', 'Plan to file the fingers'), *rows]))}


TABLE = 'Correction for the slicer, it works on every side'
PADEND = ('Pad End and USB Flap', 'Their groove, window and hole', 'They click and hold', 'See their own sheets')
COUPON_LINK = coupon([
    ('Five rings 16.05 to 16.25', 'A real 688 bearing, one finger, no force, smallest ring first', 'The first ring it goes into', TABLE + ': 16.05 none, 16.10: 0.03, 16.15: 0.05, 16.20: 0.08, 16.25: 0.10, no ring: 0.12 and print the coupon again'),
    ('Lying holes 8.10, 8.20, 8.25', 'The 8 mm pin', 'Read which one fits', 'Do not change the slicer for them. Drill or ream the real part'),
    ('Post 10', 'Melt one insert in. Small square on the bar', 'It stands square, flush or up to 0.1 below', 'Try again with a guide on the soldering iron'), PADEND],
    ['Print the rings twice, turned on the bed, and take the middle of the two answers.'])
COUPON_RAIL = coupon([
    ('Seven tubes 2.95 to 3.25', 'A real 3 mm dowel pin, one finger, no force, smallest tube first', 'The first tube it goes into', TABLE + ': 2.95 to 3.10 none, 3.15: 0.05, 3.20: 0.08, 3.25 or no tube: 0.10, and drill the dowel holes 3.0 by hand'),
    ('Groove for the rail, piece 5', 'The real rail, feeler gauge', 'Drops in by hand. A 0.05 leaf goes under it nowhere', 'Scrape the groove. It does not show if the long seat is flat'),
    ('Two inserts in piece 5', 'Two M3 screws, caliper', '19.7 to 20.3 apart', 'Use a guide on the soldering iron'),
    ('Nut slot, piece 6', 'The real M3 nut', 'Goes in by hand and does not turn', 'File the slot'), PADEND],
    ['Print the row of tubes twice and take the middle of the two answers.'])
