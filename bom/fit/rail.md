# Fit check of OLGA Rail

Calculated and measured in the CAD. Nothing is built yet, no real part was measured.

**Result: 170 joints checked. 97 fit, 71 are tight, 2 are wrong.** No metal part has to be thrown away. One wrong joint is only there if you take a ready motor cable instead of the bare plug of the list. The other one is only there on a UR5 of the older CB3 series. Both have a simple way out. Eight of the tight ones need a look before you order or print, they come first below.

All rows with sizes and sources: [rail.csv](rail.csv). 119 joints were checked here. 51 rows for cable, board and robot flange are taken over from [electronics.csv](electronics.csv), they were not measured a second time.

How to read it: gaps in mm, worst case. Plus is air, minus is press or clash. "Usual" means 997 of 1000 hands, calculated with random sizes. Printed parts are counted with +/-0.15 and 0.3 to 0.4 % of shrinkage. "Tight" means: it can work, but look at it on the bench first.

## Wrong

| No. | Step | Joint | Smallest to largest gap | Needed | What to do |
|---|---|---|---|---|---|
| 71 | 6 and 9 | ready motor cable with a molded plug, instead of the bare plug of the list | not known | head at most 1.5 past the bare housing | Use the bare plug, the parts list has it (E39). A cable that comes with the motor: measure its head first, at most 1.5 longer than the bare plug. |
| 144 | 14 | M6 x 10 in the flange, UR5 CB3 | -0.89 to 0.29 | 0.5 before the bottom | Do not use the M6 x 10 as it is. Grind the four screws to 9.0 long and break the edge: then 4.9 to 5.7 go in. Turn each one in by hand without the plate and count the turns first. |

## Change these before you order or print

1. **Scale the two shells before anything else.** (row 19) Print, measure 140 mm between two far holes, and scale when they are more than 0.25 short. PRINT.md says so now. With 0.3 to 0.4 % of shrinkage the outer rail screws have -0.19 to 0.22 of air. Right scale gives 0.09 to 0.48. It also takes most of the trouble out of point 2 and gives the foot and the deck notches their room back.
2. **Closed rubber stops are too thick.** (row 70) Only 0.35 is left between jaw and rubber when the pads touch. Calculated 6 to 7 of 10 hands touch the rubber with one jaw first, and 2 of 10 when the shells have the right scale. Nothing breaks, but such a hand does not press on paper or thin sheet. With shells of the right scale: sand the two stops from 4.65 to 4.3, then fewer than 1 of 100 are left. Without scaling: 4.1, then 1 to 2 of 100. In the CAD that is `STOP_CLOSED_X` 0.35 or 0.55 nearer to the wall. The motion file and the table for the board come from the same number, so make them again. At 4.1 a block longer than 29.4 can meet the end wall first (row 140).
3. **M2.5 x 8 in the motor.** (rows 53 to 56) Only 0.25 is left below the ring screws and 0.20 below the hub screws. The CAD shows 0.1 more, because it draws these heads 0.1 above their seat. A long screw with a small head stands on the bottom and does not clamp. Measure holes and screws before you tighten them, grind the tip of a long one.
4. **Motor plate screws.** (row 97) Only 0.4 is left at the end of the hole. Use two M3 washers under each head, not one: 8 washers.
5. **Jaw drawing, two notes.** (rows 41 and 47) The three M3 threads for the rack have only the general tolerance, +/-0.3 over 64 mm. The rack holes give 0.26. The four countersinks of each block have +/-0.2, and a cone gives nothing. Write into the order: threads D1 to D3 +/-0.1 to each other, the four holes A of each block +/-0.1 to each other.
6. **Holes for the four long screw inserts.** (row 10) 4.2 deep for an insert of 4.3 that shall sit 0.2 below the face. Only a thin ring of plastic is in the way, a hot insert melts it. Clean way: 4.7 deep in the CAD, or drill 4.0 mm.
7. **Finger screws above the deck.** (row 123) 0.5 drawn, usual -0.45 to 1.08. Check it with a finger on the bare jaw before you close the body.
8. **Racks above two screw heads.** (row 55) Seated heads leave 0.55. Usual 0.15 to 0.94, the worst case just touches. Push both rails toward the fingertips while you tighten them: then 0.33 to 1.02. The same push keeps the nose off the gear and brings both fingers to the same height. Step 2 does not say it.

## Tight, and what to do

| No. | Step | Joint | Smallest to largest gap | Needed | What to do |
|---|---|---|---|---|---|
| 1 | 1 | Foot strip in the pocket of the shells (4) | -0.15 to +0.40 | 0 or more, the strip must not stand past the parting line | Try it dry, the strip pushed to the closed end of its pocket. If it stands past the parting line it keeps the two halves apart: file that end. Then glue. |
| 2 | 1 | Foot strip flush with the outside (4) | -0.20 to +0.30 | 0 to 0.1 below | Press it with a flat bar while the glue sets. Sand what stands out. |
| 3 | 1 | M4 holes of strip and robot plate in one line (4) | -0.10 to +0.50 | all four screws start by hand | Glue the strips with the robot plate and the four screws in place, as step 1 says. |
| 5 | 1 | Rail insert flush with the rail seat (16) | -0.10 to +0.30 | 0 to 0.1 below, never proud | Push the last 0.2 with the cold bar. Check with the steel ruler on all eight. Scrape a proud one, do not grind the plastic round it. |
| 6 | 1 | Plastic behind the rail inserts (16) | +1.25 to +1.55 | no bump outside | Practice on the test coupon, piece 5. Outside flat on the cold metal plate. |
| 7 | 1 | Iron at the two inserts beside the closed end wall (1 in each shell, x 70) | +0.30 to +1.60 | 0.3 beside the barrel | Measure the barrel of the tip: 10 or less. A thicker one burns the end wall. Then warm the insert with the tip only and push it in with a cold M3 screw. |
| 10 | 1 | Insert for the long screws, depth (4) | -0.25 to +0.15 | 0 to 0.2 below the parting line | The hole is 0.1 shorter than the insert. Turn a 4.0 drill in by hand until the hole is 4.7 deep (line E104), or press longer with the cold bar until the ruler lies flat. An insert that stands out keeps the two halves apart. |
| 12 | 1 | Plastic beside the nose inserts (4) | +0.80 to +1.10 | no bulge | Slowly, 240 C. The thin side is the top face, it runs 0.6 below the deck. Sand a bulge off. Print one spare nose. |
| 17 | 2 | Rail length between the end walls (2) | -0.25 to +1.20 | 0.1 or more | Hold the rail in the shell before the inserts go in. Too long: grind one end of the rail, 0.3 is enough. |
| 18 | 2 | First hole of the rail (2) | -0.90 to +1.40 | rail reaches its holes and does not touch the wall | Measure both ends: 4.8 to 5.2. If not, turn the rail round, else grind the long end. |
| 19 | 2 | Outer rail screws against their inserts (4) | -0.22 to +0.25 | more than 0, or the screw does not start | Usual -0.19 to +0.22. Set the inserts with the rail as a gauge: screw all eight loosely on the rail, warm the outer ones and press the rail down. Or measure a printed shell over 140 mm: more than 0.25 short, scale the print in x. |
| 20 | 2 | Rail in its groove, side play (2) | +0.08 to +0.40 | 0.05 to 0.3 | Push both rails against the wall toward the fingertips while you tighten. That gives the rack its air above the screw heads and both fingers the same height. |
| 21 | 2 | Flatness of the rail seat (2) | -0.20 to +0.00 | 0.03, or foil | As step 2 says: sand high spots, foil 0.015 under low ones. Then the block test over the whole rail. |
| 41 | 3 | Three rack holes against three threads (2 jaws) | -0.14 to +0.26 | more than 0, all three start by hand | Put all three in loosely first. Add to the jaw order: threads for the rack +/-0.1 to each other. |
| 45 | 3 | M3 x 8 in the block, room under the tip (16) | -0.09 to +0.99 | 0.1 | Usual +0.01 to +0.90. Put the screw through jaw and shim: 2.0 to 2.8 must stand out. Without shims 0.1 more goes in, so measure again when you take them out. |
| 46 | 3 | M3 x 8 in the block, thread in use (16) | +1.90 to +3.00 | 2.0 (4 turns) | With two shims count the turns: 4 or more. |
| 47 | 3 | Eight countersinks against four threads each block (16) | -0.20 to +0.00 | all heads seat | Add to the jaw order: the four countersinks of each block +/-0.1 to each other. A cone does not let the screw move aside. Put all eight in loosely, then tighten crosswise. A head may stand 0.4 proud, the spring is 0.6 away. |
| 53 | 4 | M2.5 x 8 in the motor ring, room at the bottom (3) | -0.44 to +0.79 | 0.1 | Usual -0.30 to +0.65. Measure each hole and what stands out of the plate: it must be 0.1 less than the hole. Grind the screw if not. A screw on the bottom feels tight and holds nothing. |
| 54 | 4 | M2.5 x 8 in the motor ring, thread in use (3) | +1.30 to +2.00 | 1.5 (3.5 turns) | Count the turns by hand: 3.5 or more. 0.25 N m, not more. |
| 55 | 4 | Heads in the motor plate below the moving racks (2, the third one is beside them) | -0.10 to +1.20 | 0.1 at every opening | Usual +0.15 to +0.94. Push both rails toward the fingertips when you tighten them, then usual +0.33 to +1.02. In the trial (step 6) push a 0.1 feeler between these two heads and the racks. If it does not pass, grind the head flatter. Do not countersink deeper: the thread hole in the motor is too short for that. |
| 56 | 4 | M2.5 x 8 of the hub in the motor disc (3) | -0.49 to +0.74 | 0.1 to the end of the thread | Usual -0.35 to +0.60. Before you glue the gear: 5.9 at most may stand out of the hub. Later the gear holds the screws in. |
| 58 | 4 | Hub boss in the recess of the motor | -0.01 to +0.13 | 0.04 to 0.08 | Measure the recess before you order the hub. |
| 61 | 4 | Gear runs true | +0.00 to +0.09 | 0.05 off the middle | Turn it against a pointer, tap the hub to the middle, then tighten. |
| 65 | 6 | Dowel 3 x 12 in its hole, across (4) | -0.16 to +0.02 | light press by hand | Coupon piece 7. Turn a 3.0 drill in by hand (it is in the parts list), 6 deep, not deeper. |
| 66 | 6 | Dowel 3 x 12, length (4) | -0.10 to +1.30 | 0.1 | Measure: 12.3 or less. Clean the holes, a chip at the bottom keeps the halves apart. |
| 67 | 6 | Distance of gear and rack, in or out per side | -0.34 to +0.54 | 0.05 to 0.25 | Usual -0.18 to +0.39 for one side with one shim. The gear stands in the middle, so both sides share: calculated 10 of 100 hands bind with one shim. A shim is worth 0.1. Expect to take shims out. If it still binds without shims, sand the rail seat by 0.1. |
| 70 | 6 | Rubber stop at the closed end against the pads (2) | -1.26 to +1.38 | more than 0, or the pads do not meet | Usual -0.66 to +0.78 for one jaw. Calculated 6 to 7 of 10 hands touch the rubber with one jaw first, by 0.2 or more in 1 to 3 of 10. Then the hand does not press on paper or thin sheet. Scale the shells right first (see the row of the outer rail screws). Then sand these two stops to 4.3 thick before you glue them. Shells not scaled: 4.1, but only with blocks up to 29.4 long. Put them in with tape for the trial and try the fingers: the closed pads must hold a strip of paper. |
| 72 | 7 | Thick spring on the plug (4) | -0.85 to +0.05 | holds by the ridge, turns on by hand | Coupon: Spring Plug. Clean the thread with a file until it turns on by hand. Pull test as in the guide. |
| 73 | 7 | Thin spring on the plug (4) | -0.70 to +0.10 | holds by the ridge, turns on by hand | The core is drawn 0.03 larger than the spring. File it if the spring does not turn on. |
| 74 | 7 | Thick spring above the turning gear (2) | -0.13 to +0.85 | 0.1 | Usual +0.01 to +0.71. Look from below with a lamp before the board goes in: air between spring and gear over the whole stroke. If not, turn the fixed plug a little and tighten again. |
| 75 | 7 | Thick spring below the deck (2) | +0.00 to +0.90 | 0, a light rub does no harm | Slide a strip of paper between them. Bend the deck flat by hand if it hangs down. |
| 85 | 7 | Rubber stop at the open end (2) | -0.81 to +0.82 | 0, else the hand opens a little less | Usual -0.57 to +0.59. The hand then opens 139 to 141 mm. The firmware learns the real ends. Set the working limit to what the hand found, less 0.5. |
| 92 | 8 | Tongues of the deck in their notches (2) | -0.21 to +0.27 | 0 or more, or the tongue does not click | Usual -0.18 to +0.24. Try the deck in the empty shells. Widen one notch by 0.3 with a needle file. |
| 93 | 8 | Deck below the moving jaws | +0.00 to +0.60 | 0.1 | Nothing holds the deck down between its ends. Bend it so that the middle stands low by 0.1 to 0.2, not high. |
| 94 | 8 | Parting line, step you can feel | +0.00 to +0.40 | 0.2 for the hand, only looks | Usual up to 0.31. Sand the step before you put the springs in. |
| 95 | 8 | Cable tie in its tunnel before the motor goes in | -0.50 to +1.50 | the plate passes | Tape both ends flat and to the left side wall, not into the way of the plate. |
| 97 | 9 | M3 x 12 of the motor plate, room at the end of the hole (4) | -0.28 to +1.02 | 0.1 | Usual -0.17 to +0.91. Put two washers under each head (the pack has 100). Then 0.9 is left, 0.17 in the worst case, and the nut is still full. The nut is hidden, a screw on the bottom feels tight. |
| 102 | 9 | 2.5 mm key at the rear left plate screw | -0.35 to +0.60 | 0.1 | Free in step 9, the tie is still open. For tightening again push the tie toward the side wall with the key. |
| 103 | 9 | Gear in the shell, from side to side | -0.45 to +0.45 | 0.3 | Close the hand. Measure on both sides from the finger seat to the end of the head. Push the plate until both are equal, then tighten. |
| 122 | 12 | Key of the finger in the groove of the jaw (2) | +0.00 to +0.35 | 0.05 to 0.2 | Coupon piece 1. File the key until it goes in without force. It must not rattle. |
| 123 | 12 | M5 x 16 above the deck (2) | -1.04 to +1.69 | 0.1 | Usual -0.45 to +1.08. Put screw, washer and finger on the jaw before you close the body: the tip may stand 0.6 out under the seat. More: grind the screw. Then push the jaws over the whole stroke with a strip of paper on the deck. |
| 124 | 12 | M5 x 16, thread in use (2) | +4.80 to +5.40 | 5.0 at 0.55 N m | The text says 5.9. The first 0.6 is a chamfer. Turn by hand and count: 6 turns or more. 0.55 N m, not more. |
| 127 | 12 | Pad in the dovetail of the finger (2) | -0.18 to +0.42 | slides in by hand, does not fall out | Coupon piece 2. A drop of soap water helps. Too loose: one thin drop of super glue at the lower end. |
| 129 | 12 | Pads touch over their full length | +0.00 to +1.77 | 0.5 at the tip, the soft pads take it | Usual 0 to 0.8. Measure at the tip with a feeler. Over 0.5: foil under one end of the finger foot, 0.1 there moves the tip by about 0.2. |
| 130 | 12 | Both fingertips at the same height | +0.00 to +1.23 | 0.3 | Usual 0 to 0.6. With both rails pushed toward the fingertips 0 to 0.6. Sand the longer finger at its top. |
| 131 | 12 | Fingers meet in the middle of the gear | -0.66 to +0.66 | 0.5 | Usual -0.37 to +0.37. To the robot axis usual -0.76 to +0.74, because the plate and the ring have play too. Measure the real tool point on the robot. |
| 135 | moving | Nose above the turning gear | -0.35 to +1.40 | 0.1 | Usual -0.03 to +1.09. Push both rails toward the fingertips when you tighten them. Check in the trial with a 0.1 feeler, sand the lower face of the nose. |
| 140 | moving | Block to the thick corner of the closed end wall (2) | -0.45 to +1.15 | 0 or more | Only an empty hand without fingers goes that far. Measure the blocks: longer than 29.4, sand the closed stops to 4.3 only. The plastic end caps of a block must never be the stop, they hold the balls. |
| 154 | 15 | Foot over the robot plate, side to side | -0.13 to +0.44 | 0 to 0.4 | Usual -0.10 to +0.40. Try the plate in each half in step 1. If it sticks, sand the pocket. It must slide in by hand. |
| 165 | repair | Motor unit down past the robot cable | -21.40 | free way | Cutting the ties is not enough, the plate is as wide as the room. Pull the grommet out and draw the cable out through the wall until the jacket is flush inside. Two new ties are needed. |

### Tight at cable, board and robot

| No. | Step | Joint | Smallest to largest gap | Needed | What to do |
|---|---|---|---|---|---|
| 30 | 2 or 5 | motor plug: which contact is plus | not known | plus on plus | Do test 6 of the board README with the lead before it goes on the motor. Mark plus with red tape. The wrong way round kills the board or the motor. |
| 31 | 2 or 5 | wire gauge in the motor lead | no fit without a joint | a joint in every wire | With the bare plug no joint is needed: two 22 AWG wires into each power cup, one into each small cup. |
| 64 | 5 | joints inside the motor lead | 10 to 19 | 12 for a joint and all of them side by side | Solder the E15 half leads straight to the bare plug. Then there is no joint in the 50 mm. |
| 104 | 9 | drawn motor plug to the wall | 0.08 to 0.58 | 0.2 | Sleeve on the plug at most 4 mm. If the wires rub on the wall, sand the shallow groove in the front shell 0.3 deeper. |
| 106 | 10 | length of the motor lead, board below the hand | -3 to 7 | housing of J2 reachable from below | Hold the board with the J2 corner up. 50 is enough until the white housing stands about 3 below the foot. Do not make it longer than 55. |
| 107 | 10 | rest of the motor lead when the board is in | 0.5 to 1.5 | one bend, no wire over the middle of the board | Bend the wires flat over J2 toward the wall. Look from below with a lamp that none lies on the converter. |
| 108 | 10 | robot wires in the room above J1 | 0.2 to 1 | no wire between board and motor | Cut the four spare cores to 10 mm and insulate each. Lay the rest in one flat bend along the left wall. |
| 109 | 10 | robot cable beside the motor | -0.22 to 0.38 | 0 or more, both stand still | A light touch is no danger, nothing moves here. Tie the cable tight up into the saddle. The jacket stands 80 C, the motor housing must stay below that. |
| 112 | 10 | M2 holes against the posts | -0.2 to 0.4 | screw goes in straight | Put all four screws in loose, then tighten. If one stands off, open that hole of the board to 2.5. |
| 116 | 10 | wires of J1 to the robot cable | -0.05 to 0.35 | 0 | They may touch, nothing moves. Do not pinch them under the saddle. |
| 117 | 10 or 11 | USB plug through the window, sideways | -0.3 to 0.8 | 0.05 a side | Buy a cable with a body of 11.5 x 6.5 or less (0.16 to the corners even when it is sharp). Measure E59 before you close the hand. |
| 119 | 10 or 11 | USB plug goes in all the way | 5.7 to 6.7 | plug body no wider than the window for the first 7 mm | A plug with a step or a thick grip right behind the metal does not go in. Test the cable before step 10. |
| 120 | 11 | USB flap in its step | -0.18 to 0.42 | flush, 0 to 0.4 | TPU can be cut: trim the edge with a sharp knife. The test coupon has this fit. |
| 121 | 11 | pin of the flap in its hole | -1.75 to -1.2 | press through, then hold | A drop of soap water, push with a blunt 2 mm rod. If it does not go, open the hole to 3.6. |
| 147 | 14 | 6 mm pin in the robot flange, across | -0.015 to 0.014 | slides in by hand | Do not press it into the robot, it is hard to pull out of a blind hole. Rub it down with 1000 paper until it slides. Press it into the plate, that hole goes through. |
| 149 | 14 | 6 mm pin, depth in the robot | -0.5 to 0.5 | 0.3 to the bottom | Set the pin 5.0 to 5.5 out of the plate. Then it can not lift the plate off the flange. |
| 150 | 14 | ring in the robot recess, across | -0.05 to 0.38 | slides in, 0.4 of play at most | Sand it until it goes in by hand. Do not press it into the robot. |
| 158 | 15 | bend of the robot cable outside | 5 x dia | 5 x dia for a cable that lies still | Do not bend it tighter than a 50 mm circle. No kink at the grommet. |
| 159 | 15 | length of the robot cable | 650 spare | no loose loop | Shorten it to about 450 before step 2 or tie the rest in a flat coil on the foot side. The port turns with the hand, so no loop for the last joint is needed. |
| 161 | 15 | right angle M8 plug beside the foot, UR5 CB3 | 3.2 to 10.8 | 2 | Plug the cable in before the hand goes on. The side screws are behind it: tighten them first. |
| 162 | 15 | right angle M8 plug beside the foot, UR5e | 7.9 to 18.2 | 2 | As CB3. Look that the cable does not lie on the heads of the side screws. |

## The long chains

| What | Drawn | Worst case | Usual | Limit |
|---|---|---|---|---|
| Room between jaw and closed rubber stop when the pads touch, one side | 0.35 | -1.26 to 1.38 | -0.66 to 0.78 | more than 0 |
| Rubber stop at the open end, one side | 0.30 | -0.81 to 0.82 | -0.57 to 0.59 | 0 |
| Heads of the motor ring screws under the moving rack | 0.55 | -0.10 to 1.20 | 0.15 to 0.94 | 0.1 |
| Nose above the gear | 0.60 | -0.35 to 1.40 | -0.03 to 1.09 | 0.1 |
| Gear and rack, one side, one shim, until the teeth jam | 0.21 | -0.34 to 0.54 | -0.18 to 0.39 | 0.05 |
| Thick spring above the gear | 0.50 | -0.13 to 0.85 | 0.01 to 0.71 | 0.1 |
| Tip of the finger screw above the deck | 0.50 | -1.04 to 1.69 | -0.45 to 1.08 | 0.1 |
| Motor plate screws, room at the end of the hole | 0.40 | -0.28 to 1.02 | -0.17 to 0.91 | 0.1 |
| Outer rail screws in the rail holes | 0.26 | -0.22 to 0.25 | -0.19 to 0.22 | more than 0 |
| Tongues of the deck in their notches | 0.30 | -0.21 to 0.27 | -0.18 to 0.24 | 0 |
| Foot over the robot plate, both sides together | 0.40 | -0.13 to 0.44 | -0.10 to 0.40 | 0 |
| Board holes against the posts, over both shells | 0.00 | -0.44 to 0.28 | -0.36 to 0.20 | +/-0.35 |
| Parting line, step | 0 | up to 0.40 | up to 0.31 | +/-0.2 to feel nothing |
| Pads parallel, gap at the tip | 0 | up to 1.77 | up to 0.81 | 0.5 |
| Fingertips, difference in height | 0 | up to 1.23 | up to 0.64 | 0.3 |
| Fingers meet, off the middle of the gear | 0 | up to 0.66 | up to 0.37 | 0.5 |
| Fingers meet, off the axis of the robot flange | 0 | up to 1.36 | up to 0.74 | measure on the robot |

* **Shims.** Measured in the CAD: 0.25, 0.18 and 0.10 of play at the teeth with 0, 1 and 2 shims, jam 0.21 nearer than drawn. These numbers stand on teeth that are 0.12 thinner together, which is assumed, the shop gives no figure. Calculated 10 of 100 hands bind with one shim, 48 with two, fewer than 1 with none. The print makes the two rail seats 0.09 to 0.12 lower each. So start with one, and take them out when it is heavy.
* **Robot axis.** The middle of the fingers is not the middle of the flange. Measure the tool point on the robot, do not take it from the CAD.

## Weak points that were named before

| Claim | Result |
|---|---|
| Thick spring has only 0.10 to both shells when open | Not a problem. The 0.10 is at the end of the last coil, which lies still on its plug. Beside the spring 1.5 or more is free at every opening. The real tight places of this spring are gear and deck, 0.50 each. |
| Finger screw M5 uses 5.9 of thread | It is less: 5.4 after the chamfer, 4.8 in the worst case. Enough for 0.55 N m, count 6 turns by hand. |
| M2.5 x 8 in the motor ring has only 1.6 of thread | About 1.75 when the head is seated, 1.3 in the worst case. The larger risk: the screw stands on the bottom of the hole. |
| Motor plate held by M3 nuts in printed slots | The nuts fit and can not turn. The hole above them is the tight part. |

## Can it be put together, and taken apart again

Checked by moving the parts in the CAD, every 1 or 2 mm, and with a rod for every key.

| Step | Result |
|---|---|
| 1 Inserts | The iron reaches all 28. Beside the closed end wall its barrel may be 10 wide at most. |
| 2 and 3 Rails, jaw | Free. The jaw goes in between 20 and 100 mm of opening, not at the ends. |
| 4 Hub | The three screws hold the hub 5.2 off the disc at the start. Turn them in by turns, half a turn each. |
| 6 Trial | Do three more things here: the closed rubber stops with tape, one finger pair, and the 0.1 feeler under rack and nose. Later the springs and the deck are in the way. |
| 7 Springs | Free. Hold the fixed plug while the M3 x 20 pulls it. |
| 8 Close the body | Free. The deck goes in from the side under the jaws. |
| 9 Motor unit | Free, 0.4 at the ledges of the foot. Three screws are free for a long key, the rear left one passes the cable tie. |
| 10 Board | Free from below. |
| 12 Fingers | Free. Use the long key or a bit of 100 mm. |
| Repair: board, finger, deck | Free. |
| Repair: motor | Free only when the robot cable is out of the way. As drawn its jacket reaches 21 mm over the motor plate, cut ties alone do not help. Pull the grommet and draw the cable back until the jacket is flush with the inside of the wall. The service text says so now. Two new ties are needed. |
| Repair: spring, rail, block | Free in the order of the service text. |

Three texts do not agree with this check:
* Step 14 says press the 6 mm pin into the robot flange. That hole has a floor and the pin is hard to get out again. Press it into the robot plate until 5.0 to 5.5 stands out, then put the plate on.
* Step 8 lists Loctite 222 as a tool. The four long screws go into brass inserts in plastic, and rule 4 of the guide says no threadlocker there.
* Step 4 says the heads in the motor plate stand 0.35 proud. Seated they stand 0.1 to 0.25. A head at 0.35 is not seated or its screw stands on the bottom of the hole.

## Measure these when they arrive

| Part | Measure | Good | If not |
|---|---|---|---|
| Rails | length | 149.5 to 150.2 | grind one end |
| Rails | first hole to both ends | 4.8 to 5.2, 8 holes | turn round, grind the long end |
| Blocks | length, depth of the M3 holes | 29.9 or less, 3.0 or more | shorter screws: 0.2 less than the hole |
| M3 x 8 countersunk | what stands out of jaw and shim | 2.0 to 2.8 | pick another one or grind |
| Motor | depth of the 3 holes in the ring | 5.0 or more | the screw must stand out of the plate 0.1 less than the hole is deep |
| Motor | turns of an M2.5 screw in the ring | 3.5 or more | do not use this joint, ask first |
| Motor | depth of the 3 threads in the disc | 6.0 or more | the screw must stand out of the hub 0.1 less |
| Motor | recess in the disc | 14.98 to 15.02 | give the shop the real size for the hub |
| Motor | length over all | 45.5 or less | then less than 1.0 is left above the board |
| Hub | boss and stem | 14.92 to 14.96, 11.95 to 11.98 | send it back |
| Gear | bore | 12.00 to 12.02, slides on the hub | |
| Racks | height, foot to top of the teeth | 12.0 +/-0.05, both the same within 0.03 | choose the shims for each jaw |
| Racks | three holes on the jaw threads | all three screws start by hand | open the holes in the soft foot of the rack |
| Jaw | plate, step to the neck, seat to rack face | 5.15 to 5.25, 2.90 to 3.00, 22.15 to 22.25 | send it back |
| Jaw | groove for the finger key | 6.05 to 6.10 | file the key |
| Motor plate, deck | flat, thickness | 0.1 and 0.3, 2.9 to 3.1 | bend it flat |
| M3 x 12 cap screws | length | 12.0 or less for the motor plate | two washers in any case |
| M5 x 16 | how far the tip stands out under the seat, with washer and finger | 0.6 or less | grind the tip |
| M3 x 20 | length | 19.6 or more | |
| Dowels 3 x 12 | length | 12.3 or less | grind |
| Thick spring | outside, inside | 12.5 to 12.9, 10.2 to 10.5 | file the plug |
| Thin spring | outside, inside | 7.8 to 8.1, 6.1 to 6.3 | file the plug |
| Insert tip of the iron | width of the barrel | 10 or less | slimmer tip |
| Front and Back Shell | outer inserts, 140 apart | 139.75 to 140.25 before the inserts go in | scale the print in x |
| Front and Back Shell | inside, wall to wall at the rail | 150.4 or more, and longer than the rail | grind the rail |
| Rubber stop, closed end | thickness after sanding | 4.2 to 4.4 with scaled shells, 4.0 to 4.2 without | sand |
| Blocks | length again, for the closed end | 29.4 or less when the stops are 4.1 | leave the stops at 4.3 |
| Robot plate | outline | 70.3 to 70.5 x 57.9 to 58.1 | file |
| Robot flange | depth of the M6 threads | 6.8 or more | grind the M6 x 10 |

## Parts list against the CAD

All 30 kinds of bought parts of the CAD have a line in the parts list, with the right number and large enough packs. All six metal parts and all eleven printed parts are there too, with the right number. Compared by a script. Notes:

- **M3 washers:** 4 in the list, 8 are better (see above). The pack of 100 covers it.
- **Foot strip:** 4 are needed, the test coupon uses one up, 5 are ordered. Right.
- **Cable ties:** 2 for the hand, none for a mistake, and each motor repair needs 2 more. Buy 10, as the note in the list says.
- **Inserts:** 28 in the hand, 5 in the test coupon, 2 in the spare nose, that is 35 of 50. Enough.
- **Shims:** 16 in the CAD, 32 if both jaws get two. The pack has 50. Take 3 x 6, not 3 x 7.
- **Rails:** four sets are ordered because each set has only one block. Two rails are left over. The first shop calls its preload "heavier than standard", the list asks for "not heavy". Ask the shop, or feel it: a block must run by its own weight or by a light push.
- **Motor plug:** the bare plug is the right one. The ready cable does not fit.
- **Drill 4.0 mm** (row 10) is line E104. Glass plate, kitchen foil, foam and wooden blocks are not in the list, most homes have them.
- **Rack from JLCMC:** its first tooth stands 1.57 from the end, the CAD has 1.30. Both racks are the same, so only the zero angle of the motor moves by 1.3 degrees. The fit does not change.
- **Names:** the motor plate is called "Motor Plate" in the CAD of both hands, but the two plates are different. Write "Rail" or "Link" on the order.

## What this check can not tell

- Tolerances of rails, blocks, springs, racks and shims are not published by the shops. The HIWIN catalog, the usual standards or a guess was used. The standards were used from memory. The STEP files of the six metal parts were compared with the CAD: same volume, same size.
- The real sizes of your printer. The coupon decides.
- The molded plug, the insert tip and the USB cable have no drawing.
- "Usual" counts every size in its tolerance as equally likely. That is on the careful side.
- The springs were not bent in the CAD. Their sag of 0.1 to 0.16 is calculated by hand.
- The play of the gear depends on an assumed tooth thickness.
- Open wires and open cable ties were not moved in the CAD.
