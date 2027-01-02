# Fit check of OLGA Link

CAD and design complete, initial prototyping underway. Everything here is calculated, or taken from the CAD and from datasheets, not from real parts.

**Result: 120 joints checked. 80 fit, 38 are tight, 2 are wrong.** No part has to be thrown away. One wrong joint needs a small cut in a rubber strip, the other one shorter screws on an older UR5.

Checked against the CAD of 25 December 2026 after the [tolerance work](../../mechanical/tolerances/README.md), 19:39, and the parts list of the same evening. The long chains come from that work.

All rows with sizes and sources: [link.csv](link.csv). Gaps are the worst case, plus means air, minus means press or clash. "Usual" means 997 of 1000, calculated with random sizes and with a printer that was tuned with the coupon. Where a row says it, the usual gap decides between "fits" and "tight", because in the worst case every error is at its limit at the same time. Printed parts in the short rows are counted with +/-0.15 mm. Rows about board, cables and plugs agree with [electronics.csv](electronics.csv).

## Wrong

| No. | Step | Joint | Gap, mm | Needed | What to do |
|---|---|---|---|---|---|
| 51 | 6 | Rubber strip over a cam screw (1) | -1.30 to -0.50 | head must pass | Fix the cam with its three screws first, then glue the strips. Cut about 1.5 mm off the corner of this one strip, so that the head passes: the cam comes off again in step 13. The 1.5 mm key goes through (radius 0.87). |
| 96 | 14 | M6 x 10 low head into an older UR5 (CB3) (4) | -0.90 to +0.30 | 0.5 under the tip | Grind the four screws to 9.0 for this robot only. Then 4.9 to 5.7 go in. The same joint is no. 127 in [electronics.md](electronics.md) |

## Tight

| No. | Step | Joint | Gap, mm | Needed | What to do |
|---|---|---|---|---|---|
| 1 | 1 | Foot strip in the pocket of the shells (4) | -0.29 to +0.43 | flush or up to 0.3 below. Usual 0.13 proud to 0.27 below (99.7 %). Lengthwise front and rear strip together: usual 0.02 to 0.67 of air, worst case -0.44 to +1.12 | Glue all four with both shells closed on the robot plate, the four M4 x 10 lightly in, 24 hours. Keep glue off the parting line. About 4 of 100 strips stand out by more than 0.05 (calculated): sand them flush. |
| 3 | 1 | Iron at these 3 lugs | +0.50 to +0.70 | 0.3 beside the barrel | Measure the barrel of the bought tip. Over 10.5 mm it burns the wall. |
| 4 | 1 | Bearing 688 outside in its seat (4 rear, 4 front) | -0.05 to +0.21 | 0.02 to 0.15 for glue. Usual -0.03 to 0.18 (99.7 %) | Print the coupon first and correct the slicer. Then try every bearing dry in every seat: about 18 of 100 are too tight (calculated). Sand the seat until the bearing drops in by its own weight. |
| 6 | 1 | Rear inner 688 seats, wall round the bearing (2) | 82 % to 91 % | more than 50 %, so the bearing can not leave sideways | Look at the thin edges after printing. Glue all round, do not press with a vise. |
| 12 | 2 | Robot wires from the jacket to J1 | +15.00 to +55.00 | plug goes in with the board outside, no big loop inside | Take 45 mm of the jacket off and cut the leads to 40, as step 2 says. Lay the spare wire in one flat bend, away from the rear door. |
| 14 | 3 | M2.5 x 8 in the front ring of the motor, thread in use (3) | +1.28 to +2.00 | 1.5 (3.5 turns) | Count the turns by hand: 3.5 or more. 0.25 N m, never more. |
| 15 | 3 | M2.5 x 8 in the motor, room at the bottom of the hole (3) | -0.47 to +0.82 | 0.1 or more | Measure each hole and each screw. Depth in the motor = length minus 3.25. It must be 0.1 less than the hole. Grind the screw if not. A screw that touches the bottom feels tight and holds nothing. |
| 18 | 3 | Motor plate on the lugs, holes | +0.00 to +0.40 | takes the place error of the lugs | Put all three screws in loose, then center the motor (gap 0.7 all round), then tighten. |
| 20 | 3 | Rear end of the motor to the rear door | -0.15 to +1.10 | 0.1, or the door presses on the motor. Usual 0.07 to 0.84 (99.7 %) | Measure the motor: 45.3 or less is good. If it is longer sand the inside of the door. |
| 25 | 4 | Hex sleeve in the inner arm (6) | -0.20 to +0.68 | 0 to 0.5 glue gap. Usual -0.07 to 0.44 (99.7 %) | Try every sleeve dry before you mix glue, about 1 of 100 sticks (calculated). File the wall of the pocket, not the sleeve. |
| 26 | 4 | Hex sleeve flush with the bed | -0.30 to +0.40 | the plate should pull on the sleeve and lie on the bed. Usual -0.20 to 0.30 (99.7 %) | The lever plate must lie on its bed without rocking. File a sleeve that stands out more than 0.05. |
| 27 | 4 | Pin 8 x 24 in the arms (6) | -0.05 to +0.16 | 0.02 to 0.15 for epoxy. Usual -0.04 to 0.16 (99.7 %) | Run an 8 mm drill by hand through both pin holes of an arm in one pass. A pin that does not slide in by hand: turn the drill through once more. |
| 31 | 4 | Bearing 695-2RS in the arm tips (8) | 0.00 to +0.31 | 0.02 to 0.2 for epoxy. Usual 0.00 to 0.28 (99.7 %) | Try it in the test block. Use the 5 mm rod so both bearings stand in one line. |
| 33 | 5 | M5 flange nut in the slot of the knuckle (2) | +0.05 to +0.47 | 0.05 to 0.60, goes in and can not turn | Press it in from the front, flange toward the finger seat, until it snaps behind the two ribs. |
| 34 | 5 | Wall between nut slot and pin hole | +0.78 to +0.98 | 0.8 or more | Nothing. |
| 35 | 5 | Pin 5 x 36 in the knuckle (4) | -0.05 to +0.16 | 0.01 to 0.15 for epoxy. Usual -0.04 to 0.16 (99.7 %) | Turn the 5 mm drill through by hand. The pin must slide in by hand. |
| 37 | 5 | Shim 5 x 7 x 0.5 on the pin, beside the seal (4) | +0.00 to +0.15 | shim does not rub on the seal | Turn the bearing with the shim pressed on. If it drags sand the shim to 6.6. |
| 39 | 5 | Pin Cap in its pocket (4) | -0.70 to +0.46 | a light press on the disc, the plug itself is loose. Usual -0.52 to 0.29 (99.7 %) | One drop of super glue under the disc. |
| 41 | 12 | Spring beside the outer arm, shifted and pressed | -0.64 to +0.86 | 0, a light rub does no harm | Measure all six springs and take the two thinnest, 24.9 or less. Look for shiny marks after 100 grips. Round the edge of the arm if it rubs. |
| 44 | 12 | Cable tie round both flanges of the locked spring | +100.00 to +110.00 | loop must close | Only the long tie E99 goes round, the 2.5 x 99 tie is about 65 mm too short. Lay it beside the hole of the flanges, on the side that later points away from the middle of the hand, running from front to rear. There the seats of the arms leave room for it, in the middle the studs are in the way. |
| 45 | 12 | Locked spring between the arms of one set | -0.20 to +5.20 | 2.6: the tie is 1.3 thick at each end | Swing the outer arm away, lay the spring on its stud and swing the arm back. Do it with the arms 20 to 30 open, as step 12 says: at 60 there is only 0.1 of air and no room for the tie. |
| 47 | 5 | Ends of the pins 8 x 24 to the shells | -0.26 to +0.64 | 0 or more. Usual -0.04 to 0.41 (99.7 %) | Set the pins with the arm jig, one arm on the table and one on top. If an arm does not go to the rear, about 1 of 200 (calculated), file the end of its pin. |
| 48 | 5 | End play of the arms between front and rear 688 (4) | -0.78 to +1.66 | 0.1 to 0.6. Usual 0.01 to 0.80 for an outer, -0.03 to 0.83 for an inner arm (99.7 %) | Put the front shell on dry with its four bearings, then push and pull each arm. About 1 of 10 arms is outside (calculated). Over 0.6 lay paper rings, 12.5 inside and 15.8 outside, on the floor of the front seat, one sheet is 0.1. Under 0.1 sand the small round collar of that arm. No steel shim beside the bearing: over 9.6 outside it rubs on the rubber seal. |
| 54 | 6 | Cam disc to the shells and the board | -0.87 to +2.55 | 0.1 at the shells, 0.3 at the board. Usual 0.36 to 0.97 at the shells, 0.07 to 1.27 at the board (99.7 %) | In step 10 pass a 0.3 feeler between cam and board on the whole way. About 3 of 100 boards come too close (calculated), nearly always because the board is bent: lay the bare boards on glass and take the flattest one. |
| 56 | 7 | Roller 695ZZ in the cam groove (2) | -0.12 to +0.12 | 0.01 to 0.12. Usual -0.01 to 0.10 (99.7 %) | When the metal cam arrives roll one of the two rollers through both grooves. If it sticks anywhere, about 1 of 100 (calculated), send the cam back. |
| 57 | 7 | Roller to the floor of the groove | -1.43 to +2.00 | 0. Usual -0.13 to 0.85, after the check on the right 0.04 to 0.88 (99.7 %) | Push each arm to the rear and measure lever plate to cam with a feeler gauge, drawn 1.0. Below 0.5, about 1 of 5 arms (calculated), take one of the two shims off this roller pin. If the lever plate itself has less than about 0.4 lay a paper ring of 0.1 over the rear pin. |
| 67 | 8 | Post of the front shell in its socket (2) | -0.40 to +0.15 | centers the shells without force. Usual -0.33 to 0.05 at the ribs (99.7 %) | Scrape the three ribs if the shell does not close by hand. |
| 70 | 8 | Front pins in the 688 (4) | -0.003 to +0.014 | all four slide in while the glue is wet | Try the shell dry with the bearings on the pins before the glue. Seats 16.10 give 0.05 each side to find their place, so do not make them tighter. |
| 71 | 8 | Ends of pin 8 x 12 to the front shell and the cam (2) | -0.88 to +1.36 | 0 or more. Usual -0.33 to 0.81 in front, -0.20 to 0.75 at the cam (99.7 %) | Measure the pins: 12.1 or less. Grind one end of a longer one. Set them with the pin gauge. About 1 of 10 arms still touches in front (calculated): push each arm to the front, and grind the pin if it touches. |
| 75 | 10 | Board thickness between ribs and rail | -0.31 to +0.26 | light press on the ribs, -0.25 to 0.2. Usual -0.24 to 0.16 (99.7 %) | Scrape the ribs if the board needs more than thumb force. |
| 81 | 11 | M3 insert in the lug of the door (2) | -1.05 to -0.39 | 0.5 to 0.9 of melted press. Usual 0.44 to 1.01 (99.7 %). The wall is only 1.25 | Slowly, 250 C. Look for a bulge on the lug and sand it off. |
| 84 | 9 | Pad in the grooves of the finger (2) | -0.21 to +0.64 | slides in with a push, clicks. Usual -0.12 to 0.52 (99.7 %) | The coupon has this fit. A drop of soap water helps. Too loose: one thin drop of super glue at the lower end. |
| 85 | 9 | Key of the finger in the knuckle (2) | -0.20 to +0.40 | 0 to 0.2. Usual -0.10 to 0.31 (99.7 %) | File the key until it goes in without force, about 8 of 100 need it (calculated). It must not rattle, or the tips turn. |
| 89 | 9 | Two pads meet over their full length | -8.41 to +8.99 | 0.5 at the tip. Usual -1.1 to 1.1, with foil -0.15 to 0.15 (99.7 %) | Press the two pads together while you tighten the M5. Then measure at the tip with a feeler gauge. Over 0.5, about 1 of 6 hands (calculated), put foil under one end of the finger foot: 0.1 mm moves the tip by about 0.2. |
| 90 | 9 | Two fingertips at the same height | -3.70 to +3.67 | 0.5 closed. Usual -0.61 to 0.61 closed, up to 1.8 at 140 open (99.7 %) | Closed: over 0.5, about 1 of 100 hands (calculated), sand the top of the longer finger. More at 140 open is normal (calculated). |
| 92 | 14 | Robot plate on the CR3 and UR flange, centering ring | -0.07 to +0.37 | 0 to 0.35, it only helps to find the middle. Usual -0.01 to 0.31 (99.7 %) | Sand the ring until it goes in by hand. Do not press it into the robot. |
| 93 | 14 | Pin 6 x 12 in the robot flange | -0.015 to +0.014 | the pin must come out of the robot again | Do not press it into the robot, its hole has a floor. Press it into the plate (that hole goes through) until 5.0 to 5.5 stand out, rub it with 1000 grit paper until it slides into the flange, then put the plate on. |
| 110 | 8 | Lower tab of the shell against the end of its room | -0.25 to +0.65 | 0 or more, or the parting line stays open. Usual -0.10 to 0.50 (99.7 %) | Close the bare shells first. If a gap stays at the bottom, about 3 of 100 hands (calculated), file the end of the tab. |

## Look at these when you build

The build steps have most of the checks of the table above. These are not in them yet, so look here:

1. **Bearing seats, step 1.** (row 4) Try every 688 dry in every seat. Sand a tight one until the bearing drops in by its own weight.
2. **Motor length, step 3.** (row 20) 45.3 or less, else sand the inside of the door before you glue anything.
3. **Front shell dry, step 8.** (rows 48 and 67) An arm with less than 0.1 of end play: sand its small round collar. A shell that does not close by hand: scrape the three ribs in the sockets of the shoulder posts.
4. **Fingers, step 9.** (rows 85 and 90) File the key until it goes in without force. Closed fingertips that differ by more than 0.5 in height: sand the longer one.
5. **Bare board, step 10.** (row 75) Slide it in once before you solder. It needs more than your thumb: scrape the ribs.
6. **Rear door, step 11.** (rows 79 and 81) Melt its two inserts in slowly, the wall is only 1.25 there. Sand a bulge off, and the edge of the door if it does not drop in.

## Can it be put together, and taken apart again

Checked by moving the parts in the CAD:

| Step | Result |
|---|---|
| 3 Motor with plate from the front, plug from the side | free |
| 12 Locked spring between the arms | free when the outer arm swings away and back. Do it with the arms 20 to 30 mm open, at 60 mm there is no air left |
| 5 Both arm sets into the shell | free |
| 6 Cam | free, but the strips must come after the screws, and one of them needs a cut corner |
| 7 Lever plates, screws with a 4 mm wide driver | free. Grease holds the roller on its pin until it is in the groove |
| 8 Front shell with bearings | free |
| 6 Rim guard from the front, before the lever plates | free from 20 to 58 mm open |
| 10 Board from the rear | free |
| 11 Rear door | swings to 8 degrees, then goes down 1 to 2 mm. Take the hand off the robot plate first |
| Motor out for repair | free to the rear. The third ring screw needs the right lever plate off and the hand 69 to 70 mm open |

Glue on the pins is not a problem when the front shell comes off for the second spring: the front bearings stay in the shell and slide off the pins.

The parts were moved in the CAD once, before the last small changes of the sizes. The gaps were measured again after them, at 0, 50 and 140 mm open, the ways were not.

The wires were not moved in the CAD, only their lengths were compared.

## Measure these when they arrive

| Part | Measure | Good | If not |
|---|---|---|---|
| Motor | depth of the 3 holes in the ring | 5.0, and 0.1 more than the screw goes in | grind the screws. A screw goes in by its length minus 3.25 |
| Motor | turns of an M2.5 screw in these holes | 3.5 or more | do not use this joint, ask first |
| Motor | recess in the disc | 14.95 to 15.05 | give the shop the real size for the cam |
| Motor | length over all | 45.3 or less | sand the inside of the door |
| M2.5 x 8 screws | length | 8.1 or less | pick shorter ones or grind |
| 688 bearings | outside | 15.99 to 16.00 | print the coupon again |
| 695 bearings | outside and width | 12.99 to 13.00, 3.88 to 4.00 | take others |
| Metal cam | over all thickness | 11.2. A cam of 11.4 comes from an old file | send it back |
| Metal cam | a roller through both grooves | rolls everywhere, play up to 0.12 | send it back |
| Pins 8 mm | diameter and length | 7.986 to 7.995 (or up to 8.000 for h6), 24.0 +/-0.5, the short ones 12.1 or less | grind one end |
| End play of the arms, front shell on dry | push and pull each arm | 0.1 to 0.6 | over: paper rings 12.5 x 15.8 in the front seats. Under: sand the collar of the arm |
| Lever plate to cam, arm pushed to the rear | feeler gauge | 0.5 or more | take one shim off that roller |
| Shims 5 x 7 x 0.5 | outside, thickness | 7.0 or less, 0.45 to 0.55 | sand |
| Hex sleeves | length, width | 7.9 to 8.05, 7.0 or less | file |
| Lever plates | holes, distance of the holes | 8.01 to 8.05, 5.01 to 5.05, 26.85 +/-0.05 | send them back |
| Lever plates | look | one right and one left, three countersinks of 8.8 and one of 3.4 on the front face | send them back |
| Robot plate | outline | 70.3 to 70.5 x 57.9 to 58.1 | file |
| Rubber strip | thickness | 1.2 to 2.0 | above 2.0 the hand opens less |
| Spring | outside, inside | 24.9 or less, 19.4 or more | take another of the six. Usual limits are 24.26 to 25.28 |
| Motor plug, only if you use a ready cable | length of the head | at most 5 longer than the bare plug | bare XT30(2+2) plug with short sleeves |
| USB-C cable, if it is not E59 | plug body | 11.5 x 6.5 or less, straight for the first 7 mm | other cable |
| Insert tip of the iron | width of the barrel | 10.5 or less | slimmer tip |
| Robot flange | depth of the M6 threads | 7.4 or more | grind the screws. The makers say 8 for CR3, UR3e, UR5e and 6 for the older UR5 (CB3) |

## Parts list against the CAD

Every bought part of the CAD has a line, with the right number of pieces, and the packs are big enough. These points are open:

- **Threadlocker 243:** the list has the bottle. Steps 3, 6 and 7 lie on different days, and cam and plates come off again for the second spring, so capsules for one use do not do.
- **Paper rings** for the front bearings (row 48) you cut from normal paper. Steel shims beside the 688 are not needed, and 8 x 12 would rub on the seal.
- **Test print:** it uses up one 688, one pin 8 x 24, one foot strip, two M3 inserts and one M5 flange nut. The packs in the list are big enough, five foot strips are ordered.
- **Long hex bits E66:** the note says the finger screw lies in a hole of 6 mm. That is only true for the soft finger. In the hard finger the channel is 10.6 wide. The bit fits both.
- **Other order numbers:** M5 x 16 is 91290A232 in the CAD table and 95263A374 in the list, both fit. M3 x 50 is black from AliExpress in the CAD table and bright from McMaster in the list, both fit.

## What this check can not tell

- The sellers of the bearings, shims, sleeves and pins give no tolerance for some sizes. There the usual standard was used.
- The real hole sizes of your printer. The coupon decides.
- The insert tip and the bit holder have no drawing.
- Printed heights were rounded to layers of 0.2 mm. Another slicer or another first layer moves them by up to 0.1 mm.
- "Usual" stands on assumed spreads, they are listed in the [tolerance work](../../mechanical/tolerances/README.md). The test print shows the real ones.
- The two rear pins of the inner arms were measured (0.30 to the back shell), but their usual gap was not calculated.
