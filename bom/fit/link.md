# Fit check of OLGA Link

Calculated and measured in the CAD. Nothing is built yet, no real part was measured.

**Result: 102 joints checked. 60 fit, 40 are tight, 2 are wrong.** No part has to be thrown away. One wrong joint needs another order of work and a small cut in a rubber strip, the other one shorter screws on an older UR5.

Checked against the CAD of 25 December 2026, 15:11, and the parts list of 15:29. The big numbers were worked out twice, in two different ways.

All rows with sizes and sources: [link.csv](link.csv). Gaps are the worst case, plus means air, minus means press or clash. "Usual" means 997 of 1000 hands, calculated with random sizes. Printed parts are counted with +/-0.15 mm and up to 0.4 % of shrinkage, because the print guide corrects shrinkage only above 0.3 %. Rows about board, cables and plugs agree with [electronics.csv](electronics.csv).

## Wrong

| No. | Step | Joint | Gap, mm | Needed | What to do |
|---|---|---|---|---|---|
| 51 | 6 | Rubber strip over a cam screw (1) | -1.30 to -0.50 | head must pass | Fix the cam with its three screws first, then glue the strips. Cut about 1.5 mm off the corner of this one strip, so that the head passes: the cam comes off again in step 13. The 1.5 mm key goes through (radius 0.87). |
| 96 | 14 | M6 x 10 low head into an older UR5 (CB3) (4) | -0.90 to +0.30 | 0.5 under the tip | Grind the four screws to 9.0 for this robot only. Then 4.9 to 5.7 go in. |

## Tight

| No. | Step | Joint | Gap, mm | Needed | What to do |
|---|---|---|---|---|---|
| 1 | 1 | Foot strip in the pocket of the shells (4) | -0.25 to +0.30 | glue gap 0.05 to 0.2, flush or 0.1 below | Try it dry. File the strip or the pocket until it drops in, then glue. It must not stand out. |
| 3 | 1 | Iron at these 3 lugs | +0.50 to +0.70 | 0.3 beside the barrel | Measure the barrel of the bought tip. Over 10.5 mm it burns the wall. |
| 4 | 1 | Bearing 688 outside in its seat (4 rear, 4 front) | -0.05 to +0.16 | 0.02 to 0.15 for glue | Print the coupon first. Correct the slicer until 16.10 takes the bearing with firm thumbs. |
| 6 | 1 | Rear inner 688 seats, wall round the bearing (2) | 82 % to 91 % | more than 50 %, so the bearing can not leave sideways | Look at the thin edges after printing. Glue all round, do not press with a vise. |
| 12 | 2 | Robot wires from the jacket to J1 | +5.00 to +65.00 | plug goes in with the board outside, no big loop inside | 70 mm of jacket off and half leads of 152 leave far too much wire. Take 45 mm of the jacket off and cut the leads to 40. See electronics.csv, row 89. |
| 14 | 3 | M2.5 x 8 in the front ring of the motor, thread in use (3) | +1.05 to +2.00 | 1.5 (3.5 turns) | Count the turns by hand: 3.5 or more. 0.25 N m, never more. |
| 15 | 3 | M2.5 x 8 in the motor, room at the bottom of the hole (3) | -0.32 to +0.67 | 0.1 or more | Measure each hole and each screw. Depth in the motor = length minus 3.25. It must be 0.1 less than the hole. Grind the screw if not. A screw that touches the bottom feels tight and holds nothing. |
| 18 | 3 | Motor plate on the lugs, holes | +0.00 to +0.40 | takes the place error of the lugs | Put all three screws in loose, then center the motor (gap 0.7 all round), then tighten. |
| 20 | 3 | Rear end of the motor to the rear door | +0.00 to +1.00 | 0.2, or the door presses on the motor | Measure the motor: 45.3 or less is good. If it is longer sand the inside of the door. |
| 22 | 3 | Motor lead to J2 | -1.00 to +11.00 | 5, so that the plug goes in by hand | Make the lead 105 long, not 100. |
| 24 | 4 | Countersinks in the lever plates (6) | +0.00 to +0.40 | head 0 to 0.4 below the face, a cone under 8.2 touches the cover | Test with a screw: the head must lie below the face in all three holes. Cut the plates as a mirror pair. |
| 26 | 4 | Hex sleeve flush with the bed | -0.15 to +0.25 | the plate should pull on the sleeve and lie on the bed | The lever plate must lie on its bed without rocking. File a sleeve that stands out more than 0.05. |
| 30 | 4 | Lever plate in its bed in the arm | -0.15 to +0.35 | goes in by hand | Try it dry before the sleeves are glued. Sand the bed, not the plate. |
| 31 | 4 | Bearing 695-2RS in the arm tips (8) | -0.05 to +0.21 | 0.02 to 0.2 for epoxy | Try it in the test block. Use the 5 mm rod so both bearings stand in one line. |
| 32 | 4 | Distance of the two bearings in a tip to the knuckle with shims (4) | -0.51 to +0.95 | 0.02 to 0.3. Usual -0.12 to 0.52 (99.7 %) | About 3 to 5 of 100 will not go in (calculated). Try the knuckle with one shim in each arm tip before the pins are glued. If it is tight sand its flat side, or the two small round collars on its front side. Do not press it in. |
| 34 | 5 | Wall between M5 insert and pin hole | +0.18 to +0.38 | more than 0 | Turn a 5 mm drill through both pin holes after the insert is cold, as step 5 says. |
| 35 | 5 | Pin 5 x 36 in the knuckle (4) | -0.016 to +0.09 | 0.01 to 0.1 for epoxy | Drill with 5.0. The pin must slide in by hand. |
| 37 | 5 | Shim 5 x 7 x 0.5 on the pin, beside the seal (4) | +0.00 to +0.15 | shim does not rub on the seal | Turn the bearing with the shim pressed on. If it drags sand the shim to 6.6. |
| 39 | 5 | Pin Cap in its pocket (4) | -0.30 to +0.30 | a light press on the disc, the plug itself is loose | One drop of super glue under the disc. |
| 41 | 12 | Spring beside the outer arm, shifted and pressed | -0.13 to +0.60 | 0, a light rub does no harm | Look for shiny marks after 100 grips. Round the edge of the arm if it rubs. |
| 44 | 12 | Cable tie round both flanges of the locked spring | +100.00 to +110.00 | loop must close | Only the long tie E99 goes round, the 2.5 x 99 tie is about 65 mm too short. Lay it beside the hole of the flanges, on the side that later points away from the middle of the hand, running from front to rear. There the seats of the arms leave room for it, in the middle the studs are in the way. |
| 45 | 12 | Locked spring between the arms of one set | -0.20 to +5.20 | 2.6: the tie is 1.3 thick at each end | Swing the outer arm away, lay the spring on its stud and swing the arm back. Do it with the arms 20 to 30 open, as step 12 says: at 60 there is only 0.1 of air and no room for the tie. |
| 47 | 5 | Rear end of pin 8 x 24 to the shell | -0.10 to +0.95 | 0.1 | Set the pins with the gauge. Too long means the arm can not go to the rear: file the pin. |
| 48 | 5 | End play of the arms between front and rear 688 (4) | -0.19 to +1.33 | 0.1 to 0.6. Usual 0.13 to 0.96 (99.7 %) | Step 8 asks for 0.1 at most, nearly every hand has more (drawn 0.30). Put the front shell on dry with its four bearings and measure. Over 0.6 lay paper rings, 12.5 inside and 15.8 outside, on the floor of the front seats, one sheet is 0.1. No steel shim beside the bearing: over 9.6 outside it rubs on the rubber seal. |
| 57 | 7 | Roller to the floor of the groove | -0.75 to +1.30 | 0.1. Usual -0.21 to 0.45 with the arm pushed fully to the rear (99.7 %) | Push the arm to the rear and measure lever plate to cam with a feeler gauge. 0.5 or more is good (drawn 0.8, then 0.1 is left under the roller). Below 0.5 take one of the two shims off this roller pin, that gives 0.5 more. |
| 61 | 7 | M2.5 x 5 in the cover: cone on the plate (2) | -0.30 to +0.05 | head sits on the cover, not on the plate | Countersink the M2.5 hole to 3.4 wide on the bench, in the same face as the three M4 countersinks. Without it the screw gets tight on the metal and the cover stays loose. |
| 63 | 7 | Cover to the heads of the M4 screws | -0.20 to +0.40 | 0 | See the countersinks in step 4. A head that stands out lifts the cover. |
| 66 | 8 | M3 x 50, room under the tip (2) | -0.30 to +1.35 | 0.2. Usual 0.14 to 1.21 (99.7 %) | Measure the screws, 50.2 or less is good. Else grind the tip. A screw on the bottom pushes the shells apart. |
| 67 | 8 | Post of the front shell in its socket (2) | -0.20 to +0.15 | centers the shells without force | Scrape the three ribs if the shell does not close by hand. |
| 70 | 8 | Front pins in the 688 (4) | -0.003 to +0.014 | all four slide in while the glue is wet | Try the shell dry with the bearings on the pins before the glue. Seats 16.10 give 0.05 each side to find their place, so do not make them tighter. |
| 71 | 8 | Front end of pin 8 x 12 to the front shell (2) | -0.10 to +0.90 | 0.1 | Set the pin with the gauge. No contact when you push the arm to the front. |
| 75 | 10 | Board thickness between ribs and rail | -0.36 to +0.26 | light press on the ribs | Scrape the ribs if the board needs more than thumb force. |
| 78 | 10 | USB-C plug through the side window | -0.20 to +0.60 | goes in without force | Take a cable with a body of 11.5 x 6.5 or less, straight for the first 7 mm, or sand the plug. |
| 79 | 11 | Rear door in its opening | +0.00 to +0.50 | 0.1 | Sand the edge of the door if it does not drop in. Do not pull it in with the screws. |
| 81 | 11 | M3 insert in the lug of the door (2) | +1.15 to +1.35 | wall 1.6 is better | Go slowly, 250 C. Look for a bulge on the lug, sand it off. |
| 85 | 9 | Key of the finger in the knuckle (2) | -0.05 to +0.35 | 0.05 to 0.2 | File the key until it goes in without force. It must not rattle, or the tips turn. |
| 89 | 9 | Two pads meet over their full length | +0.00 to +2.10 | 0.5 at the tip. Usual 0 to 0.8 (99.7 %) | Measure at the tip with a feeler gauge. Over 0.5 put foil under one end of the finger foot: 0.1 mm moves the tip by about 0.2. |
| 93 | 14 | Pin 6 x 12 in the robot flange | -0.015 to +0.014 | the pin must come out of the robot again | Step 14 says press it into the robot. Do not, its hole has a floor. Press it into the plate (hole goes through) until 5.5 stands out, then put the plate on. |
| 98 | 15 | Foot over the robot plate, side to side | -0.13 to +0.65 | 0 to 0.4. Usual 0 to 0.5 (99.7 %) | Try the plate in the foot before the shells are glued. If it sticks sand the pocket. It must slide in by hand. |
| 102 | 15 | M4 holes of foot and plate in one line | -0.10 to +0.50 | all four screws start by hand | Glue the strips with the plate and the four screws in place as a gauge. |

## Change these in the drawings, the guide or the order

None of these needs a new shape of a metal part.

1. **Rubber strips, step 6.** Screw the cam on first, glue the strips after that, and cut about 1.5 mm off the corner of the strip that lies over a screw. The cam has to come off again for the second spring.
2. **Older UR5 (CB3), step 14.** Its threads are only 6 mm deep, our screws go 6.3 in. Grind them to 9.0 for this robot. CR3, UR3e and UR5e are 8 deep, there they fit.
3. **Pin 6 x 12, step 14.** The step presses it into the robot. Press it into the robot plate until 5.5 stands out, then slide the plate onto the robot.
4. **Lever plate, M2.5 hole, step 4.** Add this hole to the three countersinks you cut by hand: 90 degrees, 3.4 mm wide, same face. Without it the head of the cover screw gets tight on the metal and not on the cover. The ordered part stays as it is. A shop that cuts the countersinks must get two different plates, a left and a right one.
5. **Locked springs, step 12.** Name the long tie E99 in the step. Lay it beside the hole of the flanges, on the side away from the middle of the hand. Put the spring in with the arms 20 to 30 mm open, not 60.
6. **End play of the arms, step 8.** The guide asks for 0.1 mm at most. The CAD has 0.30, the usual hand 0.13 to 0.96. A good hand would fail this check. 0.6 is a better limit. About 4 of 10 hands need a paper ring in the front seats (calculated).
7. **Rollers, step 7.** Add a check: with the arm pushed to the rear, 0.5 mm or more between lever plate and cam. If there is less, take one of the two shims off the roller pin.
8. **Depth of the threaded holes in the motor ring, step 3 and test A2.** The limit 4.8 in the test is too low: a real screw goes 4.75 in, a long one 5.0. Compare each screw with its hole.
9. **Motor lead 105 mm, step 2,** not 100. Leads for the robot plug short, see row 12.
10. **Hole for the M3 x 50 in the posts of the front shell.** Only if you change the shell anyway: 6.2 deep instead of 5.2, then every screw fits. Else measure the two screws.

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

Before the second spring goes in, the rim guard has to come off too, as step 13 says. Glue on the pins is not a problem here: the front bearings stay in the front shell and slide off the pins.

The parts were moved once in the CAD, this was not done a second time.

The wires were not moved in the CAD, only their lengths were compared.

## Measure these when they arrive

| Part | Measure | Good | If not |
|---|---|---|---|
| Motor | depth of the 3 holes in the ring | 5.0, and 0.1 more than the screw goes in | grind the screws. A screw goes in by its length minus 3.25 |
| Motor | turns of an M2.5 screw in these holes | 3.5 or more | do not use this joint, ask first |
| Motor | recess in the disc | 14.95 to 15.05 | give the shop the real size for the cam |
| Motor | length over all | 45.3 or less | sand the inside of the door |
| M2.5 x 8 screws | length | 8.1 or less | pick shorter ones or grind |
| M3 x 50 screws | length | 50.2 or less | grind the tip |
| 688 bearings | outside | 15.99 to 16.00 | print the coupon again |
| 695 bearings | outside and width | 12.99 to 13.00, 3.88 to 4.00 | take others |
| Rollers in the cam | rolls through the whole groove | play 0.05 to 0.11 | send the cam back |
| Pins 8 mm | diameter and length | 7.986 to 7.995 (or up to 8.000 for h6), 24.0 +/-0.25 | file the length |
| End play of the arms, front shell on dry | push and pull each arm | 0.1 to 0.6 | paper rings 12.5 x 15.8 in the front seats |
| Lever plate to cam, arm pushed to the rear | feeler gauge | 0.5 or more | take one shim off that roller |
| Shims 5 x 7 x 0.5 | outside, thickness | 7.0 or less, 0.45 to 0.55 | sand |
| Hex sleeves | length, width | 7.9 to 8.05, 7.0 or less | file |
| Lever plates | holes, distance of the holes | 8.01 to 8.03, 5.01 to 5.03, 26.85 +/-0.03 | send them back |
| Robot plate | outline | 70.3 to 70.5 x 57.9 to 58.1 | file |
| Rubber strip | thickness | 1.2 to 2.0 | above 2.0 the hand opens less |
| Spring | outside, inside | 25.0 or less, 19.4 or more | take another one |
| Motor plug, only if you use a ready cable | length of the head | at most 5 longer than the bare plug | bare XT30(2+2) plug with short sleeves |
| USB-C cable | plug body | 11.5 x 6.5 or less, straight for the first 7 mm | other cable |
| Insert tip of the iron | width of the barrel | 10.5 or less | slimmer tip |
| Robot flange | depth of the M6 threads | 7.4 or more | grind the screws. The makers say 8 for CR3, UR3e, UR5e and 6 for the older UR5 (CB3) |

## Parts list against the CAD

Every bought part of the CAD has a line, with the right number of pieces, and the packs are big enough. These points are open:

- **Threadlocker 243:** the list has the bottle. Steps 3, 6 and 7 lie on different days, and cam and plates come off again for the second spring, so capsules for one use do not do.
- **Paper rings** for the front bearings (row 48) you cut from normal paper. Steel shims beside the 688 are not needed, and 8 x 12 would rub on the seal.
- **Test print:** it uses up one 688, one pin 8 x 24, one foot strip, two M3 inserts and one M5 insert. The packs in the list are big enough, five foot strips are ordered.
- **Long hex bits E66:** the note says the finger screw lies in a hole of 6 mm. That is only true for the soft finger. In the hard finger the channel is 10.6 wide. The bit fits both.
- **Other order numbers:** M5 x 16 is 91290A232 in the CAD table and 95263A374 in the list, both fit. M3 x 50 is black from AliExpress in the CAD table and bright from McMaster in the list, both fit.
- **Names:** "Cam Trial" in the print table is the "Trial Cam" of the text.

## What this check can not tell

- The sellers of the bearings, shims, sleeves and pins give no tolerance for some sizes. There the usual standard was used.
- The real hole sizes of your printer. The coupon decides.
- The USB cable, the insert tip and the bit holder have no drawing.
- Printed heights were rounded to layers of 0.2 mm. Another slicer or another first layer moves them by up to 0.1 mm.
- "Usual" stands on assumed spreads, 0.10 to 0.15 mm for a printed size. The test print shows the real ones.
- The hand-cut countersinks were counted with +/-0.15 mm, that is a guess.
