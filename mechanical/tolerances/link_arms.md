# OLGA Link, arms and fingertips: do the pads meet?

> **Status: calculated.** Nothing is built and nothing is measured yet. Written by [link_arms.py](link_arms.py), do not edit by hand.

This page adds up the errors of all parts from the shell to the pads: shells, bearings, pins, arms, knuckles, fingers, pads, left and right. The drive (motor, cam, rollers) has its own page, [link_drive.md](link_drive.md). How it works: [README.md](README.md#how-the-calculation-works). Limits and sources: [PROCESS.md](PROCESS.md).

**Result:** the arms swing freely between the shells. Four things need care:

1. **The pads do not come out parallel by themselves.** Closed, one end can stand 1.1 mm apart while the other end touches. 16 % of the hands miss the 0.5 mm. Foil under a finger foot repairs it: then 0.2 mm.
2. **The knuckle is half a layer too high.** It prints 26.6 mm, and in 8 % of the hands one of the four places jams. With 26.4 mm: under 0.01 %.
3. **The arms have too much play to front and rear.** 93 % of them need paper rings. With bearing seats 0.15 mm less deep it is 6.9 %.
4. **The ends of the axle pins have no room.** When an arm is pushed fully to the rear or to the front, a pin can touch the rear door (54 % of the arms), the cam (77 %) or the front shell (42 %). With the changes: 0.58 %, 4.3 % and 11 %.

## All gaps

Usual = 99.7 % of all hands, with parts tuned on the coupon. "Outside" = share of hands that miss the need. Lengths in mm.

| What | Need | As drawn | Usual | Worst case | Outside, printed without tuning | Outside, after the coupon | Verdict |
|---|---|---|---|---|---|---|---|
| Pads parallel, closed: tips against lower ends | -0.5 to 0.5 | 0.00 | -1.10 to 1.09 | -8.41 to 8.99 | 15 % | 16 % | fits, with a check while building |
| Pads parallel, closed, all parts from ONE printer | -0.5 to 0.5 | 0.00 | -1.07 to 1.08 | -7.75 to 7.99 | 14 % | 15 % | fits, with a check while building |
| Pads parallel, 140 mm open | -0.5 to 0.5 | 0.00 | -1.23 to 1.23 | -10.30 to 10.24 | 20 % | 21 % | fits, with a check while building |
| Pads parallel, closed, arms glued without the jig | -0.5 to 0.5 | 0.00 | -1.14 to 1.13 | -8.20 to 8.49 | 18 % | 19 % | fits, with a check while building |
| Pads parallel, closed, no jig, inner and outer arm from different printers | -0.5 to 0.5 | 0.00 | -1.43 to 1.45 | -9.93 to 10.34 | 32 % | 30 % | fits, with a check while building |
| Lean of one pad over its length | -0.5 to 0.5 | 0.00 | -0.82 to 0.83 | -4.65 to 4.82 | 5.8 % | 6.4 % | fits, with a check while building |
| Pads parallel, closed, long fingers of 80 mm | -0.5 to 0.5 | 0.00 | -1.42 to 1.41 | -10.86 to 11.62 | 26 % | 27 % | fits, with a check while building |
| Pads parallel, closed, set with foil | -0.5 to 0.5 | 0.00 | -0.15 to 0.15 | -0.19 to 0.19 |  | under 0.01 % | fits |
| Pads parallel, 140 mm open, set with foil while closed | -0.5 to 0.5 | -0.00 | -0.82 to 0.82 | -5.36 to 5.19 |  | 6.1 % | fits, with a check while building |
| Pads turned: front edge against rear edge | -0.5 to 0.5 | 0.00 | -0.44 to 0.44 | -1.27 to 1.27 | 0.033 % | 0.033 % | fits, with a check while building |
| Pads turned, screws tightened with the pads pressed together | -0.5 to 0.5 | 0.00 | -0.28 to 0.27 | -0.97 to 0.97 | under 0.01 % | under 0.01 % | fits |
| Right fingertip higher than the left, closed | -0.5 to 0.5 | 0.00 | -0.61 to 0.61 | -3.70 to 3.67 | 4.3 % | 1.3 % | fits, with a check while building |
| Right fingertip higher than the left, closed, ONE printer | -0.5 to 0.5 | 0.00 | -0.60 to 0.59 | -3.45 to 3.44 | 3.8 % | 1.1 % | fits, with a check while building |
| Right fingertip higher than the left, 140 mm open | -0.5 to 0.5 | 0.00 | -1.71 to 1.77 | -6.06 to 6.02 | 46 % | 39 % | fits, with a check while building |
| Fingertips over the flange, closed | no limit | 230.78 | 230.32 to 230.82 | 228.79 to 232.30 |  |  | fits |
| Right fingertip beside the left (y), as drawn | -1 to 1 | 0.00 | -1.05 to 1.07 | -2.89 to 2.89 | 0.5 % | 0.55 % | fits, with a check while building |
| Right fingertip beside the left (y), with the changes | -1 to 1 | 0.00 | -0.88 to 0.88 | -2.69 to 2.69 | 0.097 % | 0.063 % | fits |
| Middle of the pads against the middle of the hand, closed | -1 to 1 | 0.00 | -1.02 to 1.03 | -5.65 to 5.64 | 1.1 % | 0.37 % | fits, with a check while building |
| Middle of the pads against the middle of the hand, 140 mm open | -1 to 1 | 0.00 | -1.09 to 1.10 | -6.57 to 6.56 | 1.5 % | 0.62 % | fits, with a check while building |
| Middle of the pads, closed, arms and fingers alone | -1 to 1 | 0.00 | -0.61 to 0.60 | -4.79 to 4.78 | under 0.01 % | under 0.01 % | fits |
| Opening fully open | 139 to 142 | 139.76 | 138.05 to 140.69 | 128.98 to 150.13 | 54 % | 20 % | fits, with a check while building |
| Opening fully open, by hand with the printed trial cam (step 9) | 138 to 142 | 139.76 | 137.88 to 141.33 | 127.91 to 150.83 | 2.7 % | 0.27 % | fits, with a check while building |
| Opening closed: how far the pads miss or press | -2.5 to 2.5 | -0.24 | -1.60 to 0.73 | -9.51 to 8.70 | under 0.01 % | under 0.01 % | fits |
| 688 bearing in the shell, gap for the glue | 0.02 to 0.15 | 0.10 | -0.03 to 0.18 | -0.05 to 0.21 | 99 % | 18 % | fits, with a check while building |
| End play of an outer arm, as drawn | 0.1 to 0.6 | 0.40 | 0.41 to 1.20 | -0.13 to 1.83 | 81 % | 93 % | change |
| End play of an inner arm, as drawn | 0.1 to 0.6 | 0.40 | 0.37 to 1.23 | -0.38 to 2.06 | 60 % | 90 % | change |
| Knuckle and shim between the bearings of one arm, as drawn | 0.02 or more | 0.10 | -0.10 to 0.51 | -0.51 to 0.87 | 2.1 % | 3.5 % | change |
| Tightest of the four knuckle places of a hand, as drawn | 0 or more | 0.10 | -0.13 to 0.34 | -0.51 to 0.87 | 5.1 % | 8 % | change |
| End play of an outer arm, with the change | 0.1 to 0.6 | 0.00 | 0.01 to 0.80 | -0.53 to 1.43 | 11 % | 8.1 % | fits, with a check while building |
| End play of an inner arm, with the change | 0.1 to 0.6 | 0.00 | -0.03 to 0.83 | -0.78 to 1.66 | 24 % | 10 % | fits, with a check while building |
| Knuckle and shim between the bearings of one arm, with the change | 0.02 or more | 0.30 | 0.10 to 0.71 | -0.31 to 1.07 | under 0.01 % | under 0.01 % | fits |
| Tightest of the four knuckle places of a hand, with the change | 0 or more | 0.30 | 0.07 to 0.54 | -0.31 to 1.07 | under 0.01 % | under 0.01 % | fits |
| Pin 5 x 36 to the front wall of the arm, set 2.9 mm deep | 0.1 or more | 1.00 | 0.29 to 1.72 | -0.15 to 2.15 | under 0.01 % | under 0.01 % | fits, with a check while building |
| M5 screw in the hole of the finger, key in its slot: air left | 0 or more | 0.30 | 0.19 to 0.37 | 0.10 to 0.40 | under 0.01 % | under 0.01 % | fits |
| Front pin of the inner arm to the front shell, as drawn | 0 or more | 0.10 | -0.53 to 0.61 | -1.08 to 1.16 | 28 % | 42 % | change |
| Pins of the outer arm to the shells, as drawn | 0 or more | 0.25 | -0.04 to 0.41 | -0.26 to 0.64 | 0.28 % | 0.58 % | fits, with a check while building |
| Rear pin of the inner arm to the rear door, as drawn | 0 or more | 0.05 | -0.37 to 0.35 | -0.79 to 0.77 | 42 % | 54 % | change |
| Pin 8 x 12 over the front face of the cam, as drawn | 0 or more | 0.30 | -0.60 to 0.35 | -1.48 to 1.17 | 63 % | 77 % | change |
| Front pin of the inner arm to the front shell, with the change | 0 or more | 0.30 | -0.33 to 0.81 | -0.88 to 1.36 | 5.9 % | 11 % | fits, with a check while building |
| Pins of the outer arm to the shells, with the change | 0 or more | 0.25 | -0.04 to 0.41 | -0.26 to 0.64 | 0.28 % | 0.58 % | fits, with a check while building |
| Rear pin of the inner arm to the back shell, with the change | 0 or more | 0.25 | -0.04 to 0.41 | -0.26 to 0.64 | 0.28 % | 0.58 % | fits |
| Pin 8 x 12 over the front face of the cam, with the change | 0 or more | 0.70 | -0.20 to 0.75 | -1.08 to 1.57 | 2.7 % | 4.3 % | fits, with a check while building |
| Inner arm to outer arm, hubs, 140 mm | 0.1 or more | 0.51 | 0.21 to 0.81 | -0.24 to 1.26 | under 0.01 % | under 0.01 % | fits |
| Outer arm to the shoulder of the back shell, 140 mm | 0.1 or more | 0.60 | 0.38 to 0.82 | 0.14 to 1.06 | under 0.01 % | under 0.01 % | fits |
| Lever plate to the crown of the front shell, 140 mm | 0.1 or more | 0.52 | 0.31 to 0.73 | 0.04 to 1.00 | under 0.01 % | under 0.01 % | fits |
| Knuckle to the back of the outer arm, closed | 0.1 or more | 0.48 | 0.21 to 0.71 | -0.02 to 0.94 | 0.024 % | under 0.01 % | fits |
| Knuckle to the side wall of an arm, collar on the bearing | 0.1 or more | 0.70 | 0.44 to 0.82 | 0.35 to 0.90 | under 0.01 % | under 0.01 % | fits |
| Arm to the cheek of the shell, collar on the bearing, as drawn | 0.1 or more | 0.50 | 0.21 to 0.59 | 0.02 to 0.78 | under 0.01 % | under 0.01 % | fits |
| Arm to the cheek of the shell, collar on the bearing, with the change | 0.1 or more | 0.70 | 0.41 to 0.79 | 0.22 to 0.98 | under 0.01 % | under 0.01 % | fits |
| Play of one fingertip from the bearings alone, 0 mm | 0.6 or less | 0.00 | 0.06 to 0.31 | 0.03 to 0.34 |  | under 0.01 % | fits |
| Play of one fingertip from the bearings alone, 70 mm | 0.6 or less | 0.00 | 0.06 to 0.31 | 0.03 to 0.34 |  | under 0.01 % | fits |
| Play of one fingertip from the bearings alone, 140 mm | 0.6 or less | 0.00 | 0.08 to 0.39 | 0.04 to 0.43 |  | under 0.01 % | fits |

The worst case has every error at its limit at the same time. For the fingertips that is up to 99 errors in one chain, so no real hand gets near it. The needs of 0.5 mm come from the fit list, 1 mm and 139 to 142 mm from the build guide. The need for "beside" (y) is our estimate: 1 mm, like the middle.

"As drawn" counts whole print layers. So it can differ from the CAD by some tenths.

## What matters most

### 1. The pads against each other

The four-bar turns small errors into a lean of the finger: the two pins of the knuckle stand only 19 mm apart, the pad is 62 mm long. So 0.1 mm at a pin is 0.3 mm at the pad.

![Wedge between the pads](results/link_arms_wedge.png)

- **Biggest causes:** pin holes of the knuckle (19 %), play of the pins in the arm jig (13 %), places of the 688 seats (9 %), pins 5 in their glue (9 %). No single drawing size makes the wedge, so a tighter drawing does not help.
- **One printer or two:** all parts from one printer give 1.1 mm, two printers 1.1 mm. Shrinkage cancels as long as inner and outer arm shrink the same.
- **Inner and outer arm of one side must come from the same printer.** Without the jig, two printers here give 1.4 mm, and 30 % miss the need. The plates are planned right.
- **How much of the pad touches** (simple model, our estimate, the pads are hard and only 2 mm thick): half of the hands touch over less than 13 of 62 mm at 50 N. Set with foil: 62 mm.
- **Let the tips touch first.** The grip bends the tips open a little. So a small gap at the lower end is good when the pads touch lightly: about 0.1 mm for a grip of 20 N, 0.4 mm for 50 N.
- **Over the way:** a hand that was set closed is off by up to 0.8 mm at 140 mm (6.1 % over 0.5). The foil cannot change this. Do you always grip the same width? Then set the pads there, on a straight block.
- **Longer fingers:** with the fingers of 80 mm the same angles make up to 1.4 mm.
- **On a part:** each pad leans up to 0.8 mm over its length before the foil.

### 2. Knuckle and arms, play to front and rear

![Play](results/link_arms_play.png)

| Size in `link/params.py` | Now | New |
|---|---|---|
| `KN_BED`, flat side of the knuckle | 13.0 | 12.9 |
| Height of the knuckle | 26.5, prints 26.6 | 26.4, prints 26.4 |
| `BRG_D` (in `params_body.py`), depth of the 688 seats | 5.05 | 4.9 |
| Floor of the seats over the bed | 1.45, prints 1.4 | 1.60, prints 1.6 |
| Skin of the rear door behind the two inner bearings (`parts_body.py`) | 1.25, prints 1.2 | 1.05, prints 1.0 |

`python changed_sizes.py` shows which of the two values the CAD holds now. The front face of the cam (22.4 to 22.2) is a change of [link_drive.md](link_drive.md) and counts here for the pins.

- **Knuckle:** 26.5 mm is 132.5 layers. Our slicer goes up to 133, checked with our own settings. 26.4 mm is 132 full layers.
- **Bearing seats:** the floors of the bearing seats lie 1.45 mm over the bed and print 1.4 mm, on both sides. This and the play inside the bearings add up to 0.80 mm on average instead of 0.3 mm.
- With the change 6.9 % of the arms still need paper, and 1.1 % have less than 0.1 mm. Then sand the collars a little. Without the coupon 21 % of the inner arms would be too tight, so tune the printer first.
- **Why the seats and not the collars:** higher collars do the same, but they need new holes, a deeper jig and new numbers in the build guide. The seats are one number, and the thin skins of the shells get thicker.
- Less play also holds the fingertips better beside each other: 1.1 mm before, 0.9 mm after.

### 3. The ends of the pins

- **Pin 8 x 12:** it stands 0.3 mm out behind the lever plate, right in front of the cam, and the front shell has only 0.8 mm of plastic before its other end. There are only 0.5 mm of air on each side in the CAD, and the arm uses most of it.
- **Its length** is the biggest unknown (ISO 8734 allows 0.5 mm up or down, the maker of our pin states nothing). Measure the two pins. 12.1 or less is good. With the length option LD of the maker (0.03 mm) 0.47 % would touch the front shell.
- **Rear door:** the skin behind the two inner bearings gets thinner, 1.0 mm. The shells already have places with 0.8 mm.
- **Pin 5 x 36:** the bore in the arm ends 1.0 mm behind the pin. "Home" has no stop, so a pin that is pushed to the end rubs on the arm. Set its rear end 2.9 mm deep: then 0.3 mm of air or more stay in practice.

### 4. Height and middle

- **Closed**, one fingertip stands up to 0.6 mm higher than the other.
- **Wide open** it can be 1.8 mm. The fingers move on a circle: if the cam sits a little to one side, one arm lies lower. This only matters when both tips must touch a table.
- **Middle:** up to 1.1 mm, but only 0.6 mm of it come from arms and fingers. The rest is the drive. A pivot that sits 0.1 mm beside its place also turns the arm, because the groove holds the roller: 0.4 mm at the pad.
- **Fully open** the hand measures 138.0 to 140.7 mm. 20 % of the hands are below 139 mm, but 0.11 % below 138 mm. In step 9 the printed trial cam is still in and has more play: 137.9 to 141.3 mm. So 138 to 142 mm is the better check in the build guide.

### 5. Moving gaps

The smallest gap between inner and outer arm is 0.21 mm or more in practice, arm to shell 0.38 mm, lever plate to front shell 0.31 mm, knuckle to arm 0.21 mm. One blob of glue or a brim that was not cut can still close them.

## What the builder has to do

1. **Print** both arms of one side in one job on one printer.
2. **688 seats:** try every bearing dry. 16 % of the seats leave less than 0.02 mm for the glue. Sand until the bearing drops in by its own weight, not more: a loose seat makes the pads lean.
3. **Pin holes of the knuckle:** drill with the 5 mm drill held upright, by hand. Do not make them wider.
4. **Knuckle pins:** push each pin 5 x 36 in until its rear end lies 2.9 mm deep in the arm. Measure with the depth rod of the caliper.
5. **Lever pins:** measure the two pins 8 x 12. Longer than 12.1 mm: take another one. Step 7, arm to the rear: with less than 0.4 mm between lever plate and cam the pin can touch the cam. Then lay one paper ring for each 0.1 mm over the rear pin, between arm and bearing. Step 8, arm to the front: the pin must not touch the shell.
6. **Arm jig:** use it for all four arms. Push the pins of all arms to the same side of their jig holes while the glue sets.
7. **Finger screws:** close the hand, press the pads together, and only then tighten the M5 screws. The play of the key turns the pad otherwise.
8. **Foil:** close the hand until the pads touch lightly. Measure the gap at the end that is open. One sheet of aluminum foil (0.1 mm) under one end of a finger foot moves its tip by 0.18 mm. Tips apart: foil under the outer end of the foot. Lower ends apart: under the inner end. Half of the hands need 2 sheets or fewer, the worst about 7, then split them on both fingers. Measure again after one day, when the screws are tightened again.

## What is not in the numbers

- **Heat:** a shell 35 °C warmer than the arms changes the wedge by 0.04 mm and the opening by 0.15 mm. That is small.
- **Creep:** the foot of the finger settles under its screw. So tighten again after one day.
- **Bending under load** is in the design page. Wear of pads and bearings is not counted.
