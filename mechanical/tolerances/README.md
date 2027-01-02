# Tolerances: do the parts fit when nothing is exact?

> **Status: calculated.** Nothing is measured yet. Print the [test coupon](../print_coupon/README.md) and measure the first parts. Your own numbers are better than this page.

No printer, mill or laser hits a size exactly. A printed hole comes out too small, a wall is made of whole 0.2 mm layers, a bought pin is a little long. This folder adds up these errors for the three hands: every moving part, every assembly, and each part that we print or order. The limits are published figures where we found one. For printed PET-CF there are few, so many of its limits are our estimate, and [they are marked](PROCESS.md).

## In short

- Tune the printer with the coupon first. Without it hardly any ball bearing fits its printed seat. All tables below count on it.
- OLGA Link got small changes behind the rollers, at the bearing seats and at the knuckles. Its pads are set parallel with foil by hand.
- OLGA Rail got a little more room at the closed stop. Its jaws run well only when you check the rail seat with a ruler and set the shims with a caliper.
- OLGA Iris got more play in its teeth, and its motor unit finds the middle before it is screwed tight. So the teeth no longer jam. Its bearings and sleeves got a little more room, and a third of the hands now goes together without any sandpaper. Its three fingers still do not touch at exactly the same moment.
- Some places need fitting by hand, whatever the drawing says. They are in the last column.

## Results

"As drawn" is the CAD before this work. "At the end" is after the [changes](#what-we-changed) and after the builder has done what the last column says, if a calculation can count it. "Usual" holds 99.7 % of the hands. Sizes in mm if nothing else is said. In a worst case every error is at its limit at the same time, which almost never happens.

### OLGA Link

<!-- table link -->
| What must fit | Need | Outside, as drawn | Usual at the end | Worst case at the end | Outside at the end | Verdict | What the builder does |
|---|---|---|---|---|---|---|---|
| Pads touch over their whole length, closed | -0.5 to 0.5 | 16 % | -0.15 to 0.15 | -0.19 to 0.19 | under 0.01 % of the hands | fits, also at the worst case | Step 9: over 0.5 mm open at one end, lay foil under one end of the finger foot |
| Knuckles turn freely | 0 or more | 8 % | 0.07 to 0.54 | -0.31 to 1.07 | under 0.01 % of the hands | fits in practice | Step 4: try each knuckle dry, with its shim |
| End play of an outer arm | 0.1 to 0.6 | 93 % | 0.01 to 0.80 | -0.53 to 1.43 | 8.1 % of the arms | does not fit without fitting | Step 8, dry: over 0.6 paper rings, under 0.1 sand the collars |
| Lever plate free of the cam | 0 or more | 12 % | 0.11 to 1.04 | -0.99 to 1.98 | 0.014 % of the arms | fits in practice | Step 7: push each arm to the rear and measure with a feeler gauge |
| Roller free of the groove floor | 0 or more | 2.6 % | 0.04 to 0.88 | -0.93 to 1.99 | 0.034 % of the arms | fits in practice | Step 7: under 0.5 mm take one of the two shims off |
| Pin 5 x 10 free of the groove floor | 0 or more | 88 % | 0.17 to 1.17 | -1.14 to 2.33 | under 0.01 % of the arms | fits in practice | Step 4: set it with the gauge, 4.6 mm out at the rear |
| Pin 8 x 12 free of the cam | 0 or more | 77 % | -0.20 to 0.75 | -1.08 to 1.57 | 4.3 % of the arms | tight | Step 4: measure the pins, 12.1 long or less |
| Pin 8 x 12 free of the front shell | 0 or more | 42 % | -0.33 to 0.81 | -0.88 to 1.36 | 11 % of the arms | does not fit without fitting | The same measurement. Longer pins: grind one end |
| Rear pin free of the back shell | 0 or more | 54 % | -0.04 to 0.41 | -0.26 to 0.64 | 0.58 % of the arms | tight | Step 4: set the pins with the arm jig |
| Roller rolls in the groove, not loose | 0.01 to 0.12 | 1 % | -0.01 to 0.10 | -0.12 to 0.12 | 1 % of the arms | tight | Roll a bearing through both grooves of the metal cam. It sticks: send the cam back |
| Middle between the knuckles, closed | -1 to 1 | 0.13 % | -0.9 to 0.9 | -5.5 to 5.5 | 0.13 % of the hands | fits in practice | Step 7: half open, left and right may differ by 2 mm at most |
| Cam free of the board | 0.1 or more | 0.042 % | 0.17 to 1.51 | -0.87 to 2.55 | 0.042 % of the hands | fits in practice | Pass a 0.3 mm feeler between board and cam |
| Grip without power, closed (N) | 21.3 or more | 0.068 % | 21.5 to 29.1 | 18.8 to 32.1 | 0.068 % of the hands | fits in practice | Test T01 measures it |
<!-- end link -->

More: [arms and fingertips](link_arms.md), [drive](link_drive.md).

### OLGA Rail

<!-- table rail -->
| What must fit | Need | Outside, as drawn | Usual at the end | Worst case at the end | Outside at the end | Verdict | What the builder does |
|---|---|---|---|---|---|---|---|
| Closed stop leaves room for the full grip | 0.34 or more | 11 % | 0.30 to 1.16 | -0.87 to 2.17 | 0.37 % of the hands | tight | Step 6: the closed pads must hold a strip of paper |
| Opens 140 or more | 140 or more | 45 % | 139.60 to 141.50 | 137.50 to 143.63 | 3 % of the hands | tight | Step 3: push both racks toward the thin end of the jaw |
| Jaw slides, drag from errors (N) | 7.9 or less | 0.69 % | 1.5 to 6.5 | 1.5 to 26.7 | under 0.01 % of the jaws | fits in practice | Step 2: ruler on the rail seat, sand and foil. Step 6: pull with a luggage scale |
| The same, rail with preload (N) | 7.9 or less | 17 % | 2.7 to 10.4 | 2.1 to 38.9 | 4.7 % of the jaws | tight | Take the light rail without preload if you can choose |
| Rail fits between the end walls | 0 or more | 0.42 % | 0.02 to 1.08 | -0.65 to 1.27 | 0.11 % of the rails | fits in practice | Measure the rail before you print: 150.5 at most, first hole 4.0 to 5.5 |
| Heads of the block screws sit in their cones | 0 or more | 1.2 % | 0.03 to 0.18 | -0.14 to 0.20 | under 0.01 % of the blocks | fits in practice | Look at the heads: 0.2 proud, all four the same |
| Teeth never press on each other | 0 or more | 37 % | -0.10 to 0.38 | -0.72 to 0.87 | 4.2 % of the hands | tight | Step 9: hold the motor plate half way, then tighten. Watch the first slow run |
| Play of one mesh, one shim | 0 or more | 0.21 % | -0.01 to 0.42 | -0.49 to 0.87 | 0.21 % of the meshes | fits in practice | Step 6: measure the free way, 0.10 to 0.50 is good, else change shims |
| Gear runs true | 0 to 0.1 | 49 % | 0.00 to 0.14 | 0.00 to 0.18 | 5.1 % of the hands | does not fit without fitting | Step 4: pointer on the teeth, 0.10 at most, best of three places. The limit was 0.05 |
| Four dowels go into both shells | -0.05 or more | 31 % | -0.12 to 0.07 | -0.36 to 0.15 | 7.5 % of the hands | does not fit without fitting | Print both shells on one printer. Step 1: drill 3.0, the upper two rear holes 3.2 |
| Motor plate screws have air at the tip | 0.1 or more | 1.5 % | 0.39 to 1.18 | 0.12 to 1.45 | under 0.01 % of the hands | fits, also at the worst case | Never leave the washers out |
| Pads touch over their whole length | -0.5 to 0.5 | 0.05 % | -0.39 to 0.39 | -1.26 to 1.26 | 0.011 % of the hands | fits in practice | Print one of the two fingers turned by 90 degrees on the plate |
| Fingertips at the same height | -0.3 to 0.3 | 3.1 % | -0.34 to 0.33 | -1.18 to 1.18 | 0.78 % of the hands | tight | Sand the top of the longer finger |
| Thick spring free of the turning gear | 0.1 or more | 0.34 % | 0.06 to 0.80 | -0.71 to 1.56 | 0.34 % of the hands | tight | Step 2: push the rails toward the fingertips while you tighten |
<!-- end rail -->

"As drawn" already has a seat that was sanded and laid out with foil. A gear that swings 0.10 is good enough, the old limit of 0.05 was too strict for the motor. More: [rails, jaws and fingertips](rail_guides.md), [drive](rail_drive.md).

### OLGA Iris

<!-- table iris -->
| What must fit | Need | Outside, as drawn | Usual at the end | Worst case at the end | Outside at the end | Verdict | What the builder does |
|---|---|---|---|---|---|---|---|
| Teeth never press on each other | 0 or more | 10 % | 0.01 to 0.42 | -0.69 to 0.79 | 0.06 % of the hands | fits in practice | Step 8: open the hand 20 mm and let it close, five times, before the four M3 of the motor unit are tight |
| Play of a fingertip, spring pressing | 0.6 or less | 12 % | 0.05 to 0.66 | 0.02 to 0.87 | 0.77 % of the hands | tight | Step 1: glue the three big bearings into the crown |
| Play of a fingertip, pulled outward | 0.6 or less | 80 % | 0.36 to 1.28 | 0.10 to 2.38 | 91 % of the hands | misses too often | Nothing. Teeth and gearbox have this play, it shows only when a pull is stronger than the spring |
| Middle of a held round part on the axis | 1 or less | 0.02 % | 0.01 to 0.85 | 0.00 to 5.10 | 0.01 % of the hands | fits in practice | Measure it with the robot and a round bar |
| The same middle, from closed to 150 mm | 0.5 or less | 14 % | 0.01 to 0.87 | 0.00 to 5.44 | 11 % of the hands | misses too often | Measure it at two openings |
| Three fingers touch a fixed part together | 0.8 or less | 8.8 % | 0.02 to 1.31 | 0.00 to 6.48 | 8.4 % of the hands | misses too often | Step 8: push every arm outward while you tighten it |
| Fingertips at the same height | 0.5 or less | 3.4 % | 0.01 to 0.72 | 0.00 to 2.35 | 3.8 % of the hands | tight | Trim the soft sleeve that stands out |
| Opens 150 or more | 150 or more | 0.01 % | 150.7 to 152.5 | 145.6 to 158.0 | under 0.01 % of the hands | fits in practice | Trim the rubber stop that is met first |
| Force of a finger without power, closed (N) | 5 or more | 56 % | 2.96 to 6.93 | 1.86 to 8.21 | 56 % of the hands | misses too often | Test T01 measures it |
| Torque to stay open at 150 mm (N m) | 1.1 or less | 1.2 % | 0.91 to 1.13 | 0.84 to 1.21 | 1.2 % of the hands | tight | Keep the hand fully open only while it is needed |
| 6805 bearing in the crown, room for glue | 0.02 to 0.15 | 17 % | -0.01 to 0.20 | -0.03 to 0.23 | 12 % of the bearings | does not fit without fitting | Try every bearing dry, sand the seat until it goes in by hand |
| 6802 bearing slides in the body | 0.02 to 0.2 | 16 % | -0.01 to 0.20 | -0.03 to 0.23 | 5.8 % of the bearings | does not fit without fitting | Push it down, the wave washer must push it up again. Else sand the seat |
| Neck of an arm in its bearing | 0 to 0.15 | 20 % | -0.07 to 0.23 | -0.07 to 0.24 | 14 % of the arms | does not fit without fitting | Sand the neck until it goes in by hand |
| Lower end of a sector in its bearing | 0 to 0.15 | 38 % | -0.09 to 0.20 | -0.10 to 0.21 | 16 % of the sectors | does not fit without fitting | Sand the end until the bearing slides on by hand |
| Steel core of a finger in its arm, room for glue | 0 to 0.5 | 0.04 % | 0.01 to 0.33 | -0.05 to 0.42 | 0.04 % of the cores | fits in practice | Step 1: try it dry, then glue it in with a thin film of epoxy |
| Soft sleeve sits tight on its steel core | 0.05 to 0.6 | 35 % | -0.03 to 0.61 | -0.12 to 0.70 | 1.4 % of the sleeves | tight | Pull at each sleeve. Print a loose one again with a smaller hole |
| Crown goes on its three noses | 0 or more | 3 % | -0.05 to 0.19 | -0.26 to 0.28 | 3 % of the hands | tight | File the nose that does not go in |
| Wave washer presses, height left for it | 0.4 to 3.3 | under 0.01 % | 1.20 to 1.95 | 0.80 to 2.39 | under 0.01 % of the pivots | fits, also at the worst case | Use the washer of the buy list, a flat one does not press |
<!-- end iris -->

"As drawn" are the drawings of 1 January 2027, after the coupon. The calculation counts the glue of the big bearings, the motor unit that finds its middle and the arms that are pushed outward. It does not count sandpaper, so the lines with a bearing or a sleeve show how often it is needed. A typical hand needs work at 1 place after the coupon, straight from the printer at 14. With the drawings of 1 January it was 4 places after the coupon. More: [drive, fingertips and springs](iris_drive.md), [bearings, cores, sleeves and the crown](iris_fits.md).

### Parts that hands share: foot, robot side, bought parts

The foot of OLGA Iris has the same skirt, strips, side screws, robot plate and plug window, so these lines count for it too, except where another hand is named.

<!-- table both -->
| What must fit | Need | Outside, as drawn | Usual at the end | Worst case at the end | Outside at the end | Verdict | What the builder does |
|---|---|---|---|---|---|---|---|
| Metal rests on metal, no plastic skirt on the robot | 0 or more | 0.91 % | 0.15 to 0.65 | -0.08 to 0.88 | under 0.01 % of the hands | fits in practice | Look for light under the skirt |
| Foot strips do not stand out | -0.35 to 0.05 | 39 % | -0.27 to 0.13 | -0.43 to 0.29 | 3.8 % of the strips | tight | Step 1: sand a strip that stands out before the camera bracket goes on |
| Side screws meet their threads | -0.15 to 0.15 | 76 % | -0.06 to 0.06 | -0.08 to 0.08 | under 0.01 % of the hands | fits, also at the worst case | Step 1: glue all strips with both shells closed on the robot plate |
| M8 screw in a UR20 or UR30, depth | 5 to 7 | 0.41 % | 5.95 to 6.85 | 5.65 to 7.15 | under 0.01 % of the screws | fits in practice | 6.8 at most may stand out of the adapter |
| 688 bearing in its printed seat, room for glue (Link) | 0.02 to 0.15 | 18 % | -0.03 to 0.18 | -0.05 to 0.21 | 18 % of the bearings | does not fit without fitting | Try every bearing dry, sand until it drops in by its own weight |
| USB-C plug through the window (Link) | 0 or more | 6.6 % | 0.27 to 1.01 | 0.01 to 1.27 | under 0.01 % of the hands | fits, also at the worst case | Use a cable with a plug body of 11.5 x 6.5 or less |
| Tool point along the opening, Link | -1 to 1 | 0.85 % | -1.14 to 1.15 | -2.14 to 2.14 | 0.85 % of the hands | tight | Measure the tool point with the robot |
| Turn of the hand on the robot flange (degrees) | -0.3 to 0.3 | 28 % | -0.80 to 0.80 | -1.71 to 1.71 | 28 % of the hands | does not fit without fitting | Measure the angle too, and again when the plate was off |
<!-- end both -->

More: [body, foot and robot side](body_foot.md), [every made part on its own](made_parts.md).

## What we changed

The pages below made proposals. We took a change only when it helps clearly in numbers and nothing else gets worse. `python changed_sizes.py` shows whether the CAD already holds the new values.

| Size | Before | After | What it does |
|---|---|---|---|
| **Link:** seats of the 688 bearings, depth | 5.05 | 4.90 | The floor ends on a full layer. Less end play, more air at the cam |
| Cam: front face, floor of the grooves | 22.4, 17.8 | 22.2, 17.5 | Room behind lever plate and roller. The cam is 11.2 thick, not 11.4 |
| Pin 5 x 10 | 1.0 out in front | 4.6 out at the rear | Its own length error no longer reaches the cam |
| Knuckle, height | 26.5 | 26.4 | 132 full layers. 26.5 prints 26.6 and jams |
| Room behind the inner rear bearings | 0.20 | 0.55 | The pin ends stay free of the door |
| Pocket of the hex sleeves, wall beside the lever plate, insert holes of the door | 7.25, 7.25, 4.0 | 7.35, 7.40, 4.1 | These places lie on their side in the print and come out small |
| Front of the soft rim guard | 22.5 | 22.1 | No rubbing on the lever plates |
| **Rail:** closed rubber stop | 0.7 behind the closed jaw | 0.8 | The wall behind it is 2.2 thicker now, so the rubber is 2.0, 10 full layers. The pads grip before the jaw meets it |
| Groove of the rail, end at the window | level with the end wall | 0.8 into it | Rails up to 150.5 fit, with the first hole 4.0 to 5.5 from the end |
| Thick corner of the closed end wall | -72.2 | -72.8 | Blocks of 29.9 fit |
| Upper two dowel holes, rear shell | 3.0 | 3.2 | Four tight dowels are too many |
| Holes for the tips of the motor plate screws | 8.9 | 9.3 | The screws clamp and do not stand on the floor |
| **Both:** lower edge of the skirt | 0.2 | 0.4 | Metal rests on metal |
| Pocket of the foot strips: depth, air at the ends | 3.05, 0.1 | 3.15, 0.2 | The strips do not stand out |
| UR Adapter: seat of the M8 heads | 5.4 | 5.6 | The screws go 6.4 deep into the robot, the maker allows 7 |
| **Iris:** play of the teeth | 0.20 | 0.30 | The teeth no longer jam, together with the next line |
| Motor unit | tightened where it lies | hand opened and closed five times first | The gear finds the middle of the three sectors |
| Big bearings 6805 | loose in their seats | a thin film of epoxy | Half the play at the fingertip |
| Seats of the bearings 6805 and 6802 | 37.10, 24.10 | 37.12, 24.12 | The bearings go in by hand [more often](iris_fits.md#bearing-seats-sleeves-and-cores) |
| Neck of an arm, lower end of a sector, both in their bearing | 24.95, 14.98 | 24.91, 14.94 | The same |
| Lower end of a sector, below its bearing | 14.98 | 14.80 | It finds its way through the bearing |
| Hole of the soft sleeve, across flats | 9.8 | 9.6 | Nearly no sleeve sits loose |
| Steel core of a finger | loose in the socket of its arm | a thin film of epoxy | The steel helps the plastic from the start, see the [strength calculation](../../dev/simulation/fea/olga/results/iris.md) |
| M6 x 12 at the steel cores | 1.0 N m | 0.5 N m | The plastic under them holds for years, from the same calculation |
| M4 inserts of the crown | 4.7 long | 8.2 long | They hold the screws for good |
| Wave washer under a pivot | 1.70 high when free | 3.56 high when free | It always presses. The flat one would be loose in 16 of 100 pivots |

The drawings of Cam Disc, Lever Plate, Hub, Jaw and Robot Plate got a few marks for the place of holes. Two marks got wider, because no shop publishes better: the pin holes of the Lever Plate are +0.01/+0.05, and their distance is +/-0.05.

Two proposals for OLGA Iris are open. Neither is in the drawings or in the build guide: [a gauge for setting the arms](iris_drive.md#arms-step-8) and [springs that are wound a little more](iris_drive.md#springs).

**What we did not change:** a wider groove for the roller (the fingertips would shake), a smaller key on the finger (it helps the Link and makes the Rail loose), higher collars on the arms (the shallower seats do the same with one number), and all four rear dowel holes at 3.2 (the halves could shift).

## Run it again

You need Python with numpy, scipy and matplotlib. No CAD program. Each script takes about half a minute to one minute, `iris_drive.py` takes about four.

```
cd mechanical/tolerances
python link_arms.py
python link_drive.py
python rail_guides.py
python rail_drive.py
python iris_drive.py
python iris_fits.py
python body_foot.py
python made_parts.py
python overview.py
python test_stack.py
```

Each script writes its page, its pictures and its tables in `results/`. `overview.py` fills the four tables above. `test_stack.py` checks the calculation itself against cases worked out by hand.

**Have you measured something?** Put your limits into [process.json](process.json), run all scripts again, and the pages follow.

## All pages

| Page | What is in it |
|---|---|
| [PROCESS.md](PROCESS.md) | What a printer, a mill, a laser and a bought part can hold, with sources |
| [link_arms.md](link_arms.md) | Link: shells, arms, knuckles, fingertips |
| [link_drive.md](link_drive.md) | Link: motor, cam, rollers, stops, springs |
| [rail_guides.md](rail_guides.md) | Rail: rails, blocks, jaws, stops, fingertips |
| [rail_drive.md](rail_drive.md) | Rail: motor, gear, racks, shims, springs |
| [iris_drive.md](iris_drive.md) | Iris: motor unit, teeth, three fingers, springs |
| [iris_fits.md](iris_fits.md) | Iris: bearing seats, steel cores, sleeves, crown, heights, and how often a hand needs work by hand |
| [body_foot.md](body_foot.md) | Shells of Link and Rail, foot, robot plate, board, camera, tool point |
| [made_parts.md](made_parts.md) | Every made part, feature by feature |
| Sources | [printed parts](sources_print.md), [metal parts](sources_metal.md), [bought parts](sources_bought.md) |

## How the calculation works

> **Status: calculated.** Nothing is measured yet. The figures are only as good as the limits that go in.

A gap in the hand depends on many sizes: a pocket, a bearing, a screw plate, the height of a printed wall. Each one is a little off. This calculation adds these errors up. The tool is [stack.py](stack.py), the limits come from [process.json](process.json).

**1. Write down the chain.** Start on one side of the gap and go from part to part to the other side. Every size on the way goes into the list, with the direction in which it moves the gap (its gain): plus 1 makes the gap larger, minus 1 makes it smaller. For the arms and the cam a small function calculates the position instead, because there the sizes do not simply add.

**2. Give every size its limits.** An error is the real size minus the drawn size. The limits fit the way the part is made: printed flat or standing, milled, laser cut or bought. Every limit has a source, or it is marked "our estimate". Three curves say how the errors are spread between the limits:

| Curve | Used for | Meaning |
|---|---|---|
| normal | most sizes | Most parts lie near the middle. The limits stand 3 standard deviations away unless the table says otherwise, so about 3 of 1000 parts lie outside. |
| uniform | play, whole layers, temperature | Every value between the limits comes equally often. |
| skewed | for example printed holes | The usual error is not in the middle: holes come out too small more often than too large. |

**3. Errors that belong together stay together.** One print shrinks as a whole, so all its lengths get shorter at the same time. Such errors share one key and count as one error. Too much plastic makes a wall thicker and a hole smaller at the same time: that is one error too, once with plus and once with minus.

**4. Four answers.**

| Answer | What it says |
|---|---|
| As drawn | All sizes exact. |
| Worst case | Every size at its worst limit at once. Very rare, but nothing inside the limits can be worse. For mechanisms it is searched by computer, not proved. |
| Root sum square | The usual spread, plus and minus 3 standard deviations. Good for simple chains. |
| Monte Carlo | The computer builds 200,000 hands with random errors and counts how many are outside the need. The range holds 99.7 % of them. |

**5. What it means for us.** These borders are our own choice:

| Verdict | Meaning |
|---|---|
| fits, also at the worst case | Nothing to do. |
| fits in practice | At most 0.3 % outside. |
| tight | Up to 5 % outside. Test on the bench, or change a size. |
| does not fit | More than 5 % outside. Change a size, the way of making it, or make it adjustable. |

**6. Where to act.** The "share of the spread" shows which size causes how much of the scatter. A better tolerance helps only on the size at the top of that list.

**Special rules for printed parts**

- Heights are made of whole layers. With 0.2 mm layers a drawn 5.75 becomes 5.8. This error is known before printing, so the real height goes in as the drawn size.
- Printed holes come out too small, small ones more than large ones.
- Printed faces under a screw have ridges. They get flatter with time, the pack gets thinner and the screw loses some force. How much is our estimate.
- Plastic grows more than steel when it gets warm. No figure for printed PET-CF was found, so we use printed PETG with glass fiber as a stand-in.

**What it leaves out:** bending under load, wear, moisture and creep, unless a line in the list says so. Errors of parts that nobody checked, such as a wrong drill, are not in it either.

**Check:** `python test_stack.py` compares the tool with cases worked out by hand, among them three parts in a row, a common shrinkage and a four-bar linkage. All must pass.
