# Fit check of OLGA Rail

Calculated and measured in the CAD. Nothing is built yet, no real part was measured.

**Result: 182 joints checked. 127 fit, 52 are tight, 3 are wrong.** No metal part has to be thrown away. One wrong joint is a soldering iron with a thick barrel at the two rail inserts beside the closed end wall. One is only there if you take a ready motor cable instead of the bare plug of the list. The third one is only there on a UR5 of the older CB3 series. All three have a way out. Some points need a look before you order or print, they come right after the wrong ones.

All rows with sizes and sources: [rail.csv](rail.csv). 129 joints were checked here. 53 rows for cable, board and robot flange are taken over from [electronics.csv](electronics.csv), they were not measured a second time.

How to read it: gaps in mm, worst case. Plus is air, minus is press or clash. "Usual" means 997 of 1000, calculated with random sizes and with a printer that was tuned with the coupon. The long chains come from the [tolerance work](../../mechanical/tolerances/README.md) of 25 December 2026, the sizes from the CAD after it. Where a row says it, the usual gap decides between "fits" and "tight", because in the worst case every error is at its limit at the same time. "Tight" means: it can work, but look at it on the bench first.

## Wrong

| No. | Step | Joint | Smallest to largest gap | Needed | What to do |
|---|---|---|---|---|---|
| 7 | 1 | Iron at the two inserts beside the closed end wall (1 in each shell, x 70) | -1.85 to -0.55 | 0.3 beside the barrel | A barrel of 8 to 10 does not go straight in here. Take a slim tip: 5.7 thick or less over the first 20, measured from the insert. No such tip: set the insert on its hole, warm it with a thin pointed tip, then push it in with the cold flat bar. Practice this on the coupon. Never lean the iron on the wall. |
| 71 | 6 and 9 | ready motor cable with a molded plug, instead of the bare plug of the list | not known | head at most 1.5 past the bare housing | Use the bare plug, the parts list has it (E39). A cable that comes with the motor: measure its head first, at most 1.5 longer than the bare plug. |
| 144 | 14 | M6 x 10 in the flange, UR5 CB3 | -0.89 to 0.29 | 0.5 before the bottom | Do not use the M6 x 10 as it is. Grind the four screws to 9.0 long and break the edge: then 4.9 to 5.7 go in. Turn each one in by hand without the plate and count the turns first. |

## Look at these before you order or print

1. **Right length of the two shells.** (rows 17, 19 and 92) Print the bench tool Length Bar first and scale the print in x when it is more than 0.25 short over 140 mm, see [PRINT.md](../../mechanical/PRINT.md). Print both shells on one printer (row 65).
2. **Rails and blocks.** (rows 17, 18 and 140) Measure them before you print the shells: rails 150.5 at most, first hole 4.0 to 5.5 from the end, blocks 29.9 at most.
3. **M2.5 x 8 in the motor.** (rows 53 to 56) Only 0.25 is left below the ring screws and 0.20 below the hub screws. The CAD shows 0.1 more, because it draws these heads 0.1 above their seat. A long screw with a small head stands on the bottom and does not clamp. Measure holes and screws before you tighten them, grind the tip of a long one.
4. **Recess in the motor.** (row 58) Measure it before you order the hub, CubeMars gives no tolerance.
5. **Slim tip for the soldering iron.** (row 7) Two rail inserts sit 3.3 beside the closed end wall. The tip must be 5.7 thick or less over the first 20. Look for one before you print.
6. **Send the drawing with every metal part,** not the STEP file alone. The limits for the holes of jaw and hub stand only there, and rows 41, 47, 57 and 60 need them. The drawings must be newer than the CAD change of 25 December 2026, 19:39.

## Tight, and what to do

| No. | Step | Joint | Smallest to largest gap | Needed | What to do |
|---|---|---|---|---|---|
| 1 | 1 | Foot strip in the pocket of the shells (4) | -0.44 to +1.12 | 0 or more, front and rear strip together. Usual 0.02 to 0.67 (99.7 %) | Push each strip to the closed end of its pocket. One that stands past the parting line keeps the two halves apart, about 1 of 1000 (calculated): file that end. Keep glue off the parting line. |
| 2 | 1 | Foot strip flush with the outside (4) | -0.29 to +0.43 | 0 to 0.3 below. Usual 0.13 proud to 0.27 below (99.7 %) | Glue all four with both shells closed on the robot plate, 24 hours. About 4 of 100 stand out by more than 0.05 (calculated): sand them flush. |
| 5 | 1 | Rail insert flush with the rail seat (16) | -0.12 to +0.32 | 0 to 0.3 below, never proud. Usual -0.06 to 0.26 (99.7 %) | Push the last 0.2 with the cold bar. Check with the steel ruler on all eight. Scrape a proud one, about 3 of 100 (calculated), do not grind the plastic round it. |
| 6 | 1 | Plastic behind the rail inserts (16) | +1.25 to +1.55 | no bump outside | Practice on the test coupon, piece 5. Outside flat on the cold metal plate. |
| 12 | 1 | Plastic beside the nose inserts (4) | +0.80 to +1.10 | no bulge | Slowly, 240 C. The thin side is the top face, it runs 0.6 below the deck. Sand a bulge off. Print one spare nose. |
| 21 | 2 | Flatness of the rail seat (2) | 0.00 to +0.10 | 0.026 or less for 150 long, 0.013 for a rail with preload, or foil. Here the gap is the error | Lay a steel ruler on the seat, sand high spots, foil 0.015 under low ones, as step 2 says. Then the block test over the whole rail. |
| 45 | 3 | M3 x 8 in the block, room under the tip (16) | -0.09 to +0.99 | 0.1 | Usual +0.01 to +0.90. Put the screw through jaw and shim: 2.0 to 2.8 must stand out. Without shims 0.1 more goes in, so measure again when you take them out. The four shims of one block must have the same thickness: pick them with the caliper. |
| 46 | 3 | M3 x 8 in the block, thread in use (16) | +1.90 to +3.00 | 2.0 (4 turns) | With two shims count the turns: 4 or more. |
| 53 | 4 | M2.5 x 8 in the motor ring, room at the bottom (3) | -0.44 to +0.79 | 0.1 | Usual -0.30 to +0.65. Measure each hole and what stands out of the plate: it must be 0.1 less than the hole. Grind the screw if not. A screw on the bottom feels tight and holds nothing. |
| 54 | 4 | M2.5 x 8 in the motor ring, thread in use (3) | +1.30 to +2.00 | 1.5 (3.5 turns) | Count the turns by hand: 3.5 or more. 0.25 N m, not more. |
| 56 | 4 | M2.5 x 8 of the hub in the motor disc (3) | -0.49 to +0.74 | 0.1 to the end of the thread | Usual -0.35 to +0.60. Before you glue the gear: 5.9 at most may stand out of the hub. Later the gear holds the screws in. |
| 58 | 4 | Hub boss in the recess of the motor | -0.01 to +0.13 | 0.01 to 0.12. Usual 0.01 to 0.11 (99.7 %) | Measure the recess before you order the hub. |
| 61 | 4 | Gear runs true | 0.00 to +0.18 | 0.10 at most on the pointer. Usual 0.00 to 0.14 (99.7 %) | Turn it against a pointer. Try the hub in its three places on the motor, take the best one, push it to the middle, then tighten. Over 0.10 in all three places, about 5 of 100 (calculated): set the dry gear on the hub in another place too and measure again, before you glue it. |
| 65 | 6 | Dowel 3 x 12 in its hole, across (4) | -0.36 to +0.15 | -0.05 or more, light press by hand. Usual -0.12 to 0.07 (99.7 %) | Print both shells on one printer. Turn a 3.0 drill in by hand, 3.2 in the two upper holes of the rear shell, 6 deep, not deeper. About 8 of 100 hands are still too tight (calculated): turn the 3.2 drill into the two upper holes once more. Leave the two lower ones tight, they hold the place. |
| 66 | 6 | Dowel 3 x 12, length (4) | -0.30 to +1.50 | 0. Usual 0.02 to 1.18 (99.7 %) | Measure: 12.3 or less. Clean the holes, a chip at the bottom keeps the halves apart. |
| 67 | 6 | Play of the teeth of gear and rack, one side, one shim | -0.49 to +0.87 | 0 or more. Usual -0.01 to 0.42 (99.7 %) | Step 6: measure the free way of a jaw with the caliper, 0.10 to 0.50 is good. Less: take the eight shims of one jaw out. More than 0.50: one more shim under each screw of one jaw. More than 0.57: of both jaws. Never more than two shims on a screw. |
| 70 | 6 | Rubber stop at the closed end against the pads (2) | -0.87 to +2.17 | 0.34 or more, then the pads get the full grip before the jaw rests on the rubber. Usual 0.30 to 1.16 (99.7 %) | Put the stops in with tape for the trial in step 6 and try the fingers: the closed pads must hold a strip of paper. About 4 of 1000 hands do not get the full grip (calculated). Then sand both stops, wet, but not below 1.9. Print the stops from the CAD of today: old ones of 4.65 do not fit. |
| 72 | 7 | Thick spring on the plug (4) | -0.85 to +0.05 | holds by the ridge, turns on by hand. Core alone usual -0.24 to 0.26 (99.7 %) | Coupon: Spring Plug. Clean the thread with a file until it turns on by hand. Pull test as in the guide. |
| 73 | 7 | Thin spring on the plug (4) | -0.70 to +0.10 | holds by the ridge, turns on by hand. Core alone usual -0.28 to 0.22 (99.7 %) | The core is drawn 0.03 larger than the spring. File it if the spring does not turn on. |
| 74 | 7 | Thick spring above the turning gear (2) | -0.71 to +1.56 | 0.1. Usual 0.06 to 0.80 (99.7 %) | Push the rails toward the fingertips in step 2. Look from below with a lamp before the board goes in: air between spring and gear over the whole stroke. If not, turn the fixed plug a little and tighten again. |
| 75 | 7 | Thick spring below the deck (2) | -0.32 to +0.83 | 0, a light rub does no harm. Usual -0.04 to 0.55 (99.7 %) | Slide a strip of paper between them. Bend the deck flat by hand if it hangs down more than 0.2. |
| 85 | 7 | Rubber stop at the open end, does the hand open 140 (2) | -2.50 to +3.60 | 140 or more. Usual 139.6 to 141.5 (99.7 %), worst case 137.5 to 143.6 | Push both racks toward the thin end of the jaw in step 3. About 3 of 100 hands open a little less than 140 (calculated). The firmware learns the real ends: set the working limit to what the hand found, less 0.5. |
| 92 | 8 | Tongues of the deck in their notches (2) | -0.21 to +0.27 | 0 or more, or the tongue does not click | Usual -0.18 to +0.24. Try the deck in the empty shells. Widen one notch by 0.3 with a needle file. |
| 93 | 8 | Deck to the moving jaws and to the nose | -0.58 to +1.33 | 0. Usual -0.02 to 0.77 at the nose (99.7 %) | Bend the deck by hand until its middle stands 0 to 0.2 low, not high and not lower. |
| 95 | 8 | Cable tie in its tunnel before the motor goes in | -0.50 to +1.50 | the plate passes | Tape both ends flat and to the left side wall, not into the way of the plate. |
| 102 | 9 | 2.5 mm key at the rear left plate screw | -0.35 to +0.60 | 0.1 | Free in step 9, the tie is still open. For tightening again push the tie toward the side wall with the key. |
| 103 | 9 | Gear between the two racks, from side to side | -0.72 to +0.87 | 0 or more of play at the tightest tooth. Usual -0.10 to 0.38 with the plate half way (99.7 %) | Step 9: leave the four screws loose. While the springs hold both jaws on their closed stops push the plate to both ends of its play, hold it half way, then tighten. About 4 of 100 hands still have a tight tooth (calculated): watch the first slow run. |
| 122 | 12 | Key of the finger in the groove of the jaw (2) | +0.00 to +0.35 | 0 to 0.25. Usual 0.02 to 0.33 (99.7 %) | Coupon piece 1. File the key until it goes in without force. It must not rattle, or the finger turns. |
| 124 | 12 | M5 x 16, thread in use (2) | +4.80 to +5.40 | 5.0 at 0.55 N m | The first 0.6 of the thread is a chamfer. Turn by hand and count: 6 turns or more. 0.55 N m, not more. |
| 127 | 12 | Pad in the dovetail of the finger (2) | -0.21 to +0.64 | slides in by hand, does not fall out. Usual -0.12 to 0.52 (99.7 %) | Coupon piece 2. A drop of soap water helps. Too loose: one thin drop of super glue at the lower end. |
| 130 | 12 | Both fingertips at the same height | -1.18 to +1.18 | -0.3 to 0.3. Usual -0.34 to 0.33 with both rails pushed toward the fingertips (99.7 %) | Measure with the hand closed. Over 0.3, about 1 of 100 hands (calculated): sand the longer finger at its top. |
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
| 112 | 10 | M2 holes against the posts | -0.34 to 0.16 | -0.1 or more, so that the screw goes in straight. Usual -0.11 to 0.11 (99.7 %) | Put all four screws in loose, then tighten. If one stands off, open that hole of the board to 2.5. |
| 116 | 10 | wires of J1 to the robot cable | -0.05 to 0.35 | 0 | They may touch, nothing moves. Do not pinch them under the saddle. |
| 120 | 11 | USB flap in its step | -0.18 to 0.42 | flush, 0 to 0.4 | TPU can be cut: trim the edge with a sharp knife. The test coupon has this fit. |
| 121 | 11 | pin of the flap in its hole | -1.75 to -1.2 | press through, then hold | A drop of soap water, push with a blunt 2 mm rod. If it does not go, open the hole to 3.6. |
| 147 | 14 | 6 mm pin in the robot flange, across | -0.015 to 0.014 | slides in by hand | Do not press it into the robot, it is hard to pull out of a blind hole. Rub it down with 1000 paper until it slides. Press it into the plate, that hole goes through. |
| 149 | 14 | 6 mm pin, depth in the robot | -0.5 to 0.5 | 0.3 to the bottom | Set the pin 5.0 to 5.5 out of the plate. Then it can not lift the plate off the flange. |
| 150 | 14 | ring in the robot recess, across | -0.07 to 0.37 | slides in, 0.4 of play at most. Usual -0.01 to 0.31 (99.7 %) | Sand it until it goes in by hand. Do not press it into the robot. |
| 158 | 15 | bend of the robot cable outside | 5 x dia | 5 x dia for a cable that lies still | Do not bend it tighter than a 50 mm circle. No kink at the grommet. |
| 159 | 15 | length of the robot cable | 650 spare | no loose loop | Shorten it to about 450 before step 2 or tie the rest in a flat coil on the foot side. The port turns with the hand, so no loop for the last joint is needed. |
| 161 | 15 | right angle M8 plug beside the foot, UR5 CB3 | 3.2 to 10.8 | 2 | Plug the cable in before the hand goes on. The side screws are behind it: tighten them first. |
| 162 | 15 | right angle M8 plug beside the foot, UR5e | 7.9 to 18.2 | 2 | As CB3. Look that the cable does not lie on the heads of the side screws. |
| 182 | 10 | wires of the thermal fuse below the motor | 0.14 to 1.71 | 0.5. Usual 0.54 to 1.31 (own estimate) when nothing stands over 12 | Lay a ruler over the board before it goes in: nothing may stand higher than 12 above it. Tape down a wire that springs up. |

## The long chains

| What | Drawn | Worst case | Usual | Limit |
|---|---|---|---|---|
| Room between jaw and closed rubber stop when the pads touch, one side | 0.80 | -0.87 to 2.17 | 0.30 to 1.16 | 0.34 |
| Opening at the open rubber stop, both sides | 140.5 | 137.5 to 143.6 | 139.6 to 141.5 | 140 |
| Block of 29.9 to the thick corner of the closed end wall, no fingers | 1.05 | 0.15 to 1.71 | 0.54 to 1.32 | 0 |
| Rail end to the end wall | 0.79 | -0.65 to 1.27 | 0.02 to 1.08 | 0 |
| Outer rail screws in the rail holes | 0.29 | -0.14 to 0.29 | 0.03 to 0.26 | 0 |
| Heads of the motor ring screws under the moving rack | 0.55 | 0.15 to 1.45 | 0.52 to 1.09 | 0.1 |
| Nose above the gear | 0.60 | -0.27 to 1.65 | 0.34 to 1.04 | 0.1 |
| Nose below the deck | 0.60 | -0.58 to 1.33 | -0.02 to 0.77 | 0 |
| Play of the teeth, one side, one shim | 0.16 | -0.49 to 0.87 | -0.01 to 0.42 | 0 |
| Tightest tooth over the stroke, plate tightened half way | 0.16 | -0.72 to 0.87 | -0.10 to 0.38 | 0 |
| Gear runs out, pointer reading, best of three places | 0 | up to 0.18 | up to 0.14 | 0.10 |
| Thick spring above the gear | 0.50 | -0.71 to 1.56 | 0.06 to 0.80 | 0.1 |
| Tip of the finger screw above the deck | 0.50 | -0.49 to 1.94 | 0.23 to 1.23 | 0.1 |
| Motor plate screws, room at the end of the hole | 0.80 | 0.12 to 1.45 | 0.39 to 1.18 | 0.1 |
| Dowels in both shells, all four | 0 | -0.36 to 0.15 | -0.12 to 0.07 | -0.05 |
| Tongues of the deck in their notches | 0.30 | -0.21 to 0.27 | -0.18 to 0.24 | 0 |
| Foot over the robot plate, both sides together | 0.40 | -0.06 to 0.64 | 0.08 to 0.47 | 0 |
| Board holes against the posts, over both shells | 0.10 | -0.34 to 0.16 | -0.11 to 0.11 | -0.1 |
| Parting line, step | 0 | up to 0.54 | up to 0.24 | 0.3 |
| Pads parallel, gap at the tip | 0 | up to 1.26 | up to 0.39 | 0.5 |
| Fingertips, difference in height | 0 | up to 1.18 | up to 0.34 | 0.3 |
| Fingers meet, off the middle of the gear | 0 | up to 0.71 | up to 0.27 | 0.5 |
| Fingers meet, off the axis of the robot flange | 0 | up to 1.58 | up to 0.74 | measure on the robot |

"Usual" counts the builder's work of the steps: rails pushed toward the fingertips, racks toward the thin end of the jaw, four equal shims under each block.

* **Shims.** One 0.1 shim under each block screw takes about 0.07 of play from the teeth. Start with one. With it about 2 of 1000 meshes jam (calculated), without shims fewer than 1 of 10 000, with two about 5 of 100. These numbers stand on teeth that are 0.12 thinner together, which is assumed, the shop gives no figure. So the free way that you measure in step 6 decides, see row 67.
* **Robot axis.** The middle of the fingers is not the middle of the flange. Measure the tool point on the robot, do not take it from the CAD.

## Weak points that were named before

| Claim | Result |
|---|---|
| Thick spring has only 0.10 to both shells when open | Not a problem. The 0.10 is at the end of the last coil, which lies still on its plug. In the thicker end wall 0.55 is free round the spring, outside of it 1.5 or more at every opening. The real tight places of this spring are gear and deck, 0.50 each. |
| Finger screw M5 uses 5.9 of thread | It is less: 5.4 after the chamfer, 4.8 in the worst case. Enough for 0.55 N m, count 6 turns by hand. |
| M2.5 x 8 in the motor ring has only 1.6 of thread | About 1.75 when the head is seated, 1.3 in the worst case. The larger risk: the screw stands on the bottom of the hole. |
| Motor plate held by M3 nuts in printed slots | The nuts fit and can not turn. One washer under each head leaves 0.80 at the end of the hole. |

## Can it be put together, and taken apart again

Checked by moving the parts in the CAD, every 1 or 2 mm, and with a rod for every key.

| Step | Result |
|---|---|
| 1 Inserts | The iron reaches 26 of the 28. At the two rail inserts beside the closed end wall it must be 5.7 thick or less over the first 20, see row 7. |
| 2 and 3 Rails, jaw | Free. The jaw goes in between 20 and 100 mm of opening, not at the ends. |
| 4 Hub | The three screws hold the hub 5.2 off the disc at the start. Turn them in by turns, half a turn each. |
| 6 Trial | The closed rubber stops with tape, one finger pair and the 0.1 feeler under rack and nose belong here. Later the springs and the deck are in the way. |
| 7 Springs | Free. Hold the fixed plug while the M3 x 20 pulls it. |
| 8 Close the body | Free. The deck goes in from the side under the jaws. |
| 9 Motor unit | Free, 0.4 at the ledges of the foot. Three screws are free for a long key, the rear left one passes the cable tie. |
| 10 Board | Free from below. |
| 12 Fingers | Free. Use the long key or a bit of 100 mm. |
| Repair: board, finger, deck | Free. |
| Repair: motor | Free only when the robot cable is out of the way. As drawn its jacket reaches 21 mm over the motor plate, cut ties alone do not help. Pull the grommet and draw the cable back until the jacket is flush with the inside of the wall. Two new ties are needed. |
| Repair: spring, rail, block | Free in the order of the service text. |

The parts were moved before the last small changes of the sizes. The gaps were measured again after them, at 0, 70 and 140 mm open, the ways were not.

## Measure these when they arrive

| Part | Measure | Good | If not |
|---|---|---|---|
| Rails | length, before you print the shells | 150.5 or less | grind one end |
| Rails | first hole to both ends | 4.0 to 5.5, 8 holes | the longer end goes to the window. Over 5.5: grind that end |
| Blocks | length, depth of the M3 holes | 29.9 or less, 3.0 or more | shorter screws: 0.2 less than the hole |
| M3 x 8 countersunk | what stands out of jaw and shim | 2.0 to 2.8 | pick another one or grind |
| Motor | depth of the 3 holes in the ring | 5.0 or more | the screw must stand out of the plate 0.1 less than the hole is deep |
| Motor | turns of an M2.5 screw in the ring | 3.5 or more | do not use this joint, ask first |
| Motor | depth of the 3 threads in the disc | 6.0 or more | the screw must stand out of the hub 0.1 less |
| Motor | recess in the disc | 14.98 to 15.02 | give the shop the real size for the hub |
| Motor | length over all | 45.5 or less | then less than 1.0 is left above the board |
| Hub | boss and stem | 14.92 to 14.96, 11.94 to 11.98 | send it back |
| Gear | bore | 12.00 to 12.02, slides on the hub | |
| Racks | height, foot to top of the teeth | 12.0 +/-0.05, both the same within 0.03 | choose the shims for each jaw |
| Racks | three holes on the jaw threads | all three screws start by hand | open the holes in the soft foot of the rack |
| Shims | thickness, with the caliper | the four of one block the same | sort them |
| Jaw | plate, step to the neck, seat to rack face | 5.15 to 5.25, 2.90 to 3.00, 22.15 to 22.25 | send it back |
| Jaw | groove for the finger key | 6.05 to 6.10 | file the key |
| Motor plate, deck | flat, thickness | 0.1 and 0.3, 2.9 to 3.1 | bend it flat |
| M3 x 12 cap screws | length | 12.35 or less for the motor plate, one washer | pick a shorter one |
| M5 x 16 | how far the tip stands out under the seat, with washer and finger | 0.6 or less | grind the tip |
| M3 x 20 | length | 19.6 or more | |
| Dowels 3 x 12 | length | 12.3 or less | grind |
| Thick spring | outside, inside | 12.5 to 12.9, 10.2 to 10.5 | file the plug |
| Thin spring | outside, inside | 7.8 to 8.1, 6.1 to 6.3 | file the plug |
| Insert tip of the iron | width of the barrel | 10 or less. For the two rail inserts beside the closed end wall 5.7 or less over the first 20 | slimmer tip, or see row 7 |
| Front and Back Shell | outer inserts, 140 apart | 139.75 to 140.25 before the inserts go in. The Length Bar shows it before you print them | scale the print in x |
| Front and Back Shell | groove of the rail, end to end | longer than the rail, drawn 151.8 | grind the rail |
| Rubber stop, closed end | thickness | 1.9 to 2.15 | thicker: sand. Below 1.9: print it again |
| Robot plate | outline | 70.3 to 70.5 x 57.9 to 58.1 | file |
| Robot flange | depth of the M6 threads | 6.8 or more | grind the M6 x 10 |

## Parts list against the CAD

All 30 kinds of bought parts of the CAD have a line in the parts list, with the right number and large enough packs. All six metal parts and all eleven printed parts are there too, with the right number. Compared by a script. Notes:

- **M3 washers:** 4 in the list, one under each head of the motor plate. Right.
- **Foot strip:** 4 are needed, the test coupon uses one up, 5 are ordered. Right.
- **Cable ties:** 2 for the hand, none for a mistake, and each motor repair needs 2 more. Buy 10, as the note in the list says.
- **Inserts:** 28 in the hand, 5 in the test coupon, 2 in the spare nose, that is 35 of 50. Enough.
- **Shims:** 16 in the CAD, 32 if both jaws get two. The pack has 50. Take 3 x 6, not 3 x 7.
- **Rails:** four sets are ordered because each set has only one block. Two rails are left over. The first shop calls its preload "heavier than standard", the list asks for "not heavy". Ask the shop, or feel it: a block must run by its own weight or by a light push.
- **Motor plug:** the bare plug is the right one. The ready cable does not fit.
- **Drills:** 3.0 and 3.2 mm for the dowel holes are in the list. The 4.0 drill (line E104) is not needed any more, the holes of the long screw inserts are 4.7 deep now. Glass plate, kitchen foil, foam and wooden blocks are not in the list, most homes have them.
- **Rack from JLCMC:** its first tooth stands 1.57 from the end, the CAD has 1.30. Both racks are the same, so only the zero angle of the motor moves by 1.3 degrees. The fit does not change.
- **Names:** the motor plate is called "Motor Plate" in the CAD of both hands, but the two plates are different. Write "Rail" or "Link" on the order.

## What this check can not tell

- Tolerances of rails, blocks, springs, racks and shims are not published by the shops. The HIWIN catalog, the usual standards or a guess was used. The standards were used from memory. The STEP files of the six metal parts were compared with the CAD: same volume, same size.
- The real sizes of your printer. The coupon decides.
- The molded plug and the insert tip have no drawing.
- "Usual" stands on assumed spreads, they are listed in the [tolerance work](../../mechanical/tolerances/README.md).
- The springs were not bent in the CAD. Their sag of 0.1 to 0.16 is calculated by hand.
- The play of the gear depends on an assumed tooth thickness.
- Open wires and open cable ties were not moved in the CAD.
