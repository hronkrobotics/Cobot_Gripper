# Fit check: electronics, wires, robot side, camera

**166 joints checked: 94 fit, 69 are tight, 3 are wrong.** All 166 rows with sizes and sources are in [electronics.csv](electronics.csv).

> **Status: CAD and design complete, initial prototyping underway.** Every number here is calculated or comes from a datasheet, none from a real part on the bench. Sizes are in mm, currents in A. A minus in front of a gap means that the parts press. "Tight" means: it can work, but look at it on the bench first. It also stands for every number that no maker gives.

The board fits both hands. The three wrong ones have a simple way out, and none of them needs a new drawing of the hand.

## Wrong

| No. | Hand | Step | Joint | Smallest to largest gap | Needed | What to do |
|---|---|---|---|---|---|---|
| 65 | Rail | 6 and 9 | ready made plug (molded, not in the list any more) in OLGA Rail | not known | head at most 1.5 past the bare housing | A molded head is almost surely longer. Take the bare plug XT30(2+2)-F and solder the wires on. |
| 127 | both | 14 | M6 x 10 in the flange, UR5 CB3 | -0.89 to 0.29 | 0.5 before the bottom | Do not use the M6 x 10 as it is. Grind the four screws to 9.0 long and break the edge: then 4.9 to 5.7 go in. Turn each one in by hand without the plate and count the turns first. |
| 159 | both | camera | OAK-D on the Tripod Shelf | blocked | USB plug must be free | Do not order an OAK-D for this shelf. It needs a plate for its two M4 holes in the back, 75 apart. |

* **UR5 CB3 flange.** The manual (page 26, figure 6.2) gives M6 threads that are **6 deep**. Our M6 x 10 goes 6.3 in, 5.7 to 6.9 with all tolerances. The screw can stand on the bottom of the hole before the plate is tight. Ground to 9.0 long it goes 4.9 to 5.7 in, which is enough for the 5 N m of the step. A washer does not help: the head would stand 0.7 out of the plate. CR3, UR3e and UR5e have 8, there it fits.
* **Molded motor plug.** The parts list has the bare plug now, because a cable with a molded head does not fit both hands. In OLGA Rail only 3.0 are free behind the bare plug housing, and 1.5 for a head of 16 x 8. OLGA Link has 14.5, but the wires need most of it for their bend.
* **OAK-D.** Its USB-C plug sits on the same face as the tripod thread, so a solid shelf covers it. The thread is also far off the middle.

## Tight, and what to do

| No. | Hand | Step | Joint | Smallest to largest gap | Needed | What to do |
|---|---|---|---|---|---|---|
| 5 | both | board | Z1 zener 1N5245B: legs in the holes | 0.46 to 0.67 | 0.05 of air, legs reach the holes without force | Measure the glass. Up to 4.1 long: hold the leg with pliers beside the glass while you bend it. Longer: only 0.26 is left at each end and the glass can crack. Then stand the diode up in hole G14, ring down, and lead the long leg with a sleeve to E14. It is then about 7 high, 12.5 are free. |
| 6 | both | board | R1 resistor 1/4 W: legs in the holes | 0.42 to 0.63 | 0.05 of air, legs reach the holes without force | Only 0.6 is left at each end for the bend. Bend the legs close to the body over the tip of fine pliers. |
| 8 | both | board | R4 resistor 1/4 W: legs in the holes | 0.42 to 0.63 | 0.05 of air, legs reach the holes without force | Only 0.6 is left at each end for the bend. Bend the legs close to the body over the tip of fine pliers. |
| 10 | both | board | R6 resistor 1/4 W: legs in the holes | 0.42 to 0.63 | 0.05 of air, legs reach the holes without force | Only 0.6 is left at each end for the bend. Bend the legs close to the body over the tip of fine pliers. |
| 12 | both | board | R9 resistor 1/8 W: legs in the holes | 0.52 to 0.73 | 0.05 of air, legs reach the holes without force | Only 0.74 is left at each end for the bend. Bend the legs over the tip of fine pliers. A 1/4 W resistor (6.3 long) does not fit here. |
| 17 | both | board | C1 capacitor 100 uF: legs in the holes | 0.42 to 0.63 | 0.05 of air, legs reach the holes without force | Spread the legs with pliers, not by pushing them into the board. Minus stripe to the minus pad. |
| 23 | both | board | Q1 transistor FQP27P06: legs in the holes | 0.06 to 0.27 | 0.05 of air, legs reach the holes without force | Bend the three legs together over a flat edge before they go in. If a leg sticks, file its corners. On the perfboard drill 1.1. |
| 24 | both | board | SW1 button B3F-1000: legs in the holes | 0.22 to 0.43 | 0.05 of air, legs reach the holes without force | The legs are 0.6 off the grid. Bend them outward a little first, then press until the button clicks. |
| 29 | both | board | J1 header B4B-XH-A: legs in the holes | 0.03 to 0.24 | 0.05 of air, legs reach the holes without force | Do not press it in with force. If it sticks: turn a 1.1 drill by hand through the end holes. |
| 30 | both | board | J2 header B6B-XH-A: legs in the holes | -0.04 to 0.17 | 0.05 of air, legs reach the holes without force | As J1. On the perfboard open all six holes to 1.1, the holes there are about 1.0. |
| 33 | perfboard | board | legs in the perfboard | -0.06 to 0.09 | 0.05 of air | Drill these holes to 1.1 by hand (E89). The build page says so. |
| 34 | perfboard | board | M2 holes of the perfboard on the posts | -0.20 to 0.40 | M2 goes through | Open the four corner holes to 2.2 (E88). Measure the outline (70 x 50) and the thickness (1.6) too, the maker gives no tolerance. |
| 35 | both | board | XIAO pins in the low sockets | -0.15 | pin 2.2 to 2.9 long | Cut the 14 pins to 2.7. With 3.05 the board does not go down and stands 0.2 high. |
| 36 | both | board | XIAO rows against the socket rows | -0.20 to 0.20 | both rows go in by hand | Solder the strips to the XIAO while they sit in the sockets. Then they are parallel for sure. |
| 39 | both | board | C2 between U2 and U4 | -0.03 to 0.17 | no force on the disc | Solder C2 last of the three, upright. A light touch does no harm, there is no copper on the outside. |
| 40 | both | board | C3, R4 and R5 beside U1 | -0.03 to 0.20 | XIAO goes in and out | Put the XIAO in once before you solder these three. |
| 53 | both | electric | fuse F1: what it protects | -2.10 to -1.20 | the fuse would have to trip below the port limit | F1 only stops a hard short circuit. The current setting of the hand (peak_current) must do the rest: 1.0 A, on UR3e and CB3 0.6 A. Set it before the hand goes on the robot. |
| 58 | both | electric | R11: first pulse | not proved | survives each unplugging | Take the wirewound part only. After ten test unplugs measure it: 0.95 to 1.05 ohm. |
| 59 | both | electric | D2: steady voltage | 0.50 to 4.50 | more than 0 | Set the bench supply to 24.0 V. Never turn it above 28 V. |
| 60 | both | electric | ESD | not proved | no damage | Touch the metal of the robot plate or a heater before you touch the board. Fit XIAO and chips last. PET-CF has carbon in it: no bare solder joint may touch the shell (nearest 2.2 mm). |
| 63 | both | 2 or 5 | motor plug: which contact is plus | red wire of its cable, not measured | plus on plus | Do test 6 of the board README with the lead before it goes on the motor. Mark plus with red tape. The wrong way round kills the board or the motor. |
| 64 | Link | 3 | ready made plug (molded, not in the list any more) in OLGA Link | not known | head at most 15.5 x 7.5, and at most 5 longer than the bare housing, so that the wires still bend | Measure the head. More than 5 longer than the bare housing: the wires can not bend to the tie any more, use the bare plug. |
| 66 | both | 2 or 5 | wire gauge in the motor lead | no fit without a joint | a joint in every wire | With the bare plug no joint is needed: two 22 AWG wires into each power cup, one into each small cup. |
| 67 | Rail | 5 | joints inside the motor lead | 10.00 to 19.00 | 12 for a joint and all of them side by side | Solder the E15 half leads straight to the bare plug. Then there is no joint in the 50 mm. |
| 69 | Link | 3 | drawn motor plug to the cable tie at the wedge | 0.29 to 0.89 | 0.2 | Head of the tie to the rear as the step says, cut it flush. Pull the plug in and out once after you close the tie. |
| 70 | Rail | 9 | drawn motor plug to the wall | 0.08 to 0.58 | 0.2 | Sleeve on the plug at most 4 mm. If the wires rub on the wall, sand the shallow groove in the front shell 0.3 deeper. |
| 73 | Rail | 10 | length of the motor lead, board below the hand | -3.00 to 7.00 | housing of J2 reachable from below | Hold the board with the J2 corner up. 50 is enough until the white housing stands about 3 below the foot. Do not make it longer than 55. |
| 74 | Rail | 10 | rest of the motor lead when the board is in | 0.50 to 1.50 | one bend, no wire over the middle of the board | Bend the wires flat over J2 toward the wall. Look from below with a lamp that none lies on the converter. |
| 79 | both | electric | current in the cable pins | -1.00 to 0.50 | steady current below the limit | Leave peak_current at 1.0 A or lower. Steady current is 0.6 A. |
| 80 | both | electric | port current: CR3 | not known |  | Ask Dobot, or start with peak_current 0.6 A and go up while you watch the 24 V. |
| 81 | both | electric | port current: UR3e, CB3 | 0.00 | at or below 0.6 | Set peak_current 0.6 on the PC before the hand goes on. |
| 88 | Rail | 10 | robot wires in the room above J1 | 0.20 to 1.00 | no wire between board and motor | Cut the four spare cores to 10 mm and insulate each. Lay the rest in one flat bend along the left wall. |
| 89 | Link | 2 and 10 | robot wires in the room above J1 | 0.20 to 0.80 | no wire between door and motor | Take 45 of the jacket off and cut the half leads for J1 to 40, as step 2 says. That makes 85 for a way of 64 with the board 42 out. Lay the rest in one flat bend, away from the rear door. |
| 95 | Rail | 10 | robot cable beside the motor | -0.22 to 0.38 | 0 or more, both stand still | A light touch is no danger, nothing moves here. Tie the cable tight up into the saddle. The jacket stands 80 C, the motor housing must stay below that. |
| 96 | Link | 2 | pull of 50 N on the cable | 6.00 to 62.00 | more than 0 | Pull with the luggage scale, 5.1 kg. If it slips: rough up the jacket with sandpaper 120. |
| 98 | both | 15 | bend of the robot cable outside | 5 x dia | 5 x dia for a cable that lies still | Do not bend it tighter than a 50 mm circle. No kink at the grommet. |
| 99 | both | 15 | length of the robot cable | 650 spare | no loose loop | Shorten it to about 450 before step 2 or tie the rest in a flat coil on the foot side. The port turns with the hand, so no loop for the last joint is needed. |
| 101 | both | 15 | right angle M8 plug beside the foot, UR5 CB3 | 3.20 to 10.80 | 2 | Plug the cable in before the hand goes on. The side screws are behind it: tighten them first. |
| 102 | both | 15 | right angle M8 plug beside the foot, UR5e | 7.90 to 18.20 | 2 | As CB3. Look that the cable does not lie on the heads of the side screws. |
| 105 | Link | 10 | board between rear door and front bar | -0.27 to 1.02 | 0 to 0.8. Usual 0.00 to 0.71 (99.7 %) | Try the bare board with the door on, before you solder. Too tight: sand the two ribs of the door. Rattles: one layer of Kapton tape on the ribs. |
| 106 | Link | 10 | board in its rails, thickness | -0.31 to 0.26 | press 0.25 to play 0.2. Usual -0.24 to 0.16 (99.7 %) | Slide the bare board in first. File the four thin ribs until it goes in with a push of the thumb. Never press on the parts. |
| 107 | Link | 10 | board on its way in, past the robot cable | -0.25 to -0.05 | cable moves aside | Hold the robot cable to the left while the board goes in. |
| 109 | Rail | 10 | M2 holes against the posts | -0.34 to 0.16 | -0.1 or more, so that the screw goes in straight. Usual -0.11 to 0.11 (99.7 %) | Put all four screws in loose, then tighten. If one stands off, open that hole of the board to 2.5. |
| 113 | Link | 10 | Q1 to the Cam Disc | -0.08 to 1.46 | 0.3 when it turns. Usual 0.28 to 1.10 (99.7 %) | Solder Q1 back as far as the holes let it. With the board in, push the board to the rear and turn the cam once round: a 0.3 feeler must pass on the whole way. |
| 114 | Link | 10 | board edge to the Cam Disc | -0.47 to 1.80 | 0.3 when it turns. Usual 0.07 to 1.27 (99.7 %) | The same feeler, on the whole way. About 3 of 100 boards come too close (calculated), nearly always because the board is bent: lay the bare boards on glass and take the flattest one. Varnish the edge as the step says. |
| 115 | Link | 10 | wires of J1 to the Rear Door | 0.20 to 0.80 | 0.2 | Bend the wires of J1 away from the door before you close it. |
| 116 | Rail | 10 | wires of J1 to the robot cable | -0.05 to 0.35 | 0 | They may touch, nothing moves. Do not pinch them under the saddle. |
| 119 | Link | repair | motor plug out for repair |  | motor unit out | Unplug at J2, not at the motor. Give the motor lead its test before step 4. |
| 123 | both | 11 | USB flap in its step | -0.18 to 0.42 | flush, 0 to 0.4 | TPU can be cut: trim the edge with a sharp knife. The test coupon has this fit. |
| 124 | both | 11 | pin of the flap in its hole | -1.75 to -1.20 | press through, then hold | A drop of soap water, push with a blunt 2 mm rod. If it does not go, open the hole to 3.6. |
| 130 | both | 14 | 6 mm pin in the robot flange, across | -0.015 to 0.014 | slides in by hand | Do not press it into the robot, it is hard to pull out of a blind hole. Rub it down with 1000 paper until it slides. Press it into the plate, that hole goes through. |
| 132 | both | 14 | 6 mm pin, depth in the robot | -0.50 to 0.50 | 0.3 to the bottom | Set the pin 5.0 to 5.5 out of the plate. Then it can not lift the plate off the flange. |
| 133 | both | 14 | ring in the robot recess, across | -0.07 to 0.37 | slides in, 0.4 of play at most. Usual -0.01 to 0.31 (99.7 %) | Sand it until it goes in by hand. Do not press it into the robot. |
| 139 | UR20, UR30 | option | 8 mm pin, across | -0.015 to 0.12 | slides in by hand | As the 6 mm pin: rub it down, do not press it into the robot. |
| 140 | UR20, UR30 | option | 8 mm pin, depth | -0.20 to 1.20 | 0.2 | With the pin at the bottom it may stand out 8.2 at most. Longer: grind it. |
| 141 | UR20, UR30 | option | ring in the UR recess | -0.05 to 0.43 | slides in | Sand it until it goes in by hand. |
| 145 | both | camera | M4 x 16 through the bracket | -0.41 to 1.18 | 0 to the end of the thread. The screw goes 6.95 to 7.77 in (99.7 %), the thread is 7.75 deep | Try each screw in the bare plate: it must turn in 7.8 by hand. If not, cut 0.5 off. |
| 147 | both | camera | M5 lock nut in the channel of the mast | 0.00 to 0.57 | slides, does not turn | File the channel if the nut sticks. |
| 148 | both | camera | M5 x 20 for the tilt, lock nut | -0.37 to 0.97 | end of the screw level with the nut or more | No washer here, both washers belong to the height screw. |
| 149 | both | camera | M5 lock nut in the pocket of the slide | -0.05 to 0.52 | goes in by hand, does not turn | Pull it in with the screw if it sticks. |
| 150 | both | camera | head prongs in the slide | 0.00 to 0.60 | 0.1 to 0.6 | Sand the prongs until they move by hand. |
| 151 | both | camera | GoPro in the slide | 0.10 to 0.50 | 0.1 to 0.6 | Measure your camera or its frame first. |
| 152 | both | camera | Prong Adapter to a GoPro accessory | 0.00 to 0.40 | 0.1 | Sand it. It needs one more M5 screw and nut, or the screw of the accessory. |
| 153 | both | camera | USB camera FIT0892 on the holder, holes | -0.40 to 0.40 | M2 goes in straight | Measure the four holes of the real board before you print the holder. |
| 155 | both | camera | USB plug of the FIT0892 | not known | plug goes in with the board on | Plug it in before the four screws. Measure the cable, E43 makes it 3 m longer. |
| 156 | both | camera | 1/4-20 x 3/8 through the Tripod Shelf | 3.60 to 4.70 | 4.0 to 4.8 | Measure 4.0 to 4.8. A RealSense D405 takes 5.0 at most. |
| 161 | both | camera | cable tie for the camera cable | -0.05 to 0.25 | tie lies below the foot side | Scrape the groove with a knife if the tie holds the leg off. |
| 163 | Link | 10 | folded lead of the thermal fuse to the Cam Disc | -0.37 to 2.17 | 0.3 when it turns, the fold carries 24 V. Usual about 0.29 to 1.59 (own estimate) | Push the fuse toward row 1 until the fold does not reach the middle of the holes in row 18. Then the 0.3 feeler, as at Q1. One layer of polyimide tape must cover the fold. |
| 166 | Rail | 10 | wires of the thermal fuse below the motor | 0.14 to 1.71 | 0.5. Usual 0.54 to 1.31 (own estimate) when nothing stands over 12 | Lay a ruler over the board before it goes in: nothing may stand higher than 12 above it. Tape down a wire that springs up. |

## The long chains

Worst case adds every tolerance. "Likely" is the square root of the sum of squares: about what you see in most hands. Lines with a star come from the [tolerance work](../../mechanical/tolerances/README.md): there it is the range of 997 of 1000 hands. "Usual" in the tables means the same.

| Chain | Drawn | Worst case | Likely | Limit |
|---|---|---|---|---|
| Link: board between rear door and front bar * | 0.30 | -0.27 to 1.02 | 0.00 to 0.71 | 0 to 0.8 |
| Link: board thickness in its rails * | 0.00 | -0.31 to 0.26 | -0.24 to 0.16 | press 0.25 to play 0.2 |
| Link: Q1 to the turning cam * | 0.79 | -0.08 to 1.46 | 0.28 to 1.10, with the board pushed to the rear 0.50 to 1.18 | 0.3 |
| Link: front edge of the board to the turning cam * | 0.90 | -0.47 to 1.80 | 0.07 to 1.27 | 0.3 |
| USB plug of 12.5 in the window, worse side, OLGA Link * | 0.33 | -0.42 to 0.85 | -0.16 to 0.59 | 0 |
| The same in OLGA Rail * | 0.33 | -0.22 to 0.87 | 0.03 to 0.62 | 0 |
| Plug of 11.5, OLGA Link *. The cable of the list has 10.4 and 0.5 more air | 0.76 | 0.01 to 1.27 | 0.27 to 1.01 | 0 |
| M6 x 10 into the robot * | 6.30 | 5.71 to 6.89 | 5.94 to 6.67 | 7 at 8 deep, 5.5 at 6 deep |
| M8 x 12 into a UR20 (screw 0.35, seat 0.1) | 6.40 | 5.95 to 6.85 | 6.04 to 6.76 | 7 |

PET-CF gets 0.3 to 0.4 % smaller. On the 70.8 of the board room that is 0.25, on the 80.3 of the camera bracket 0.28. Set the shrink in the slicer with the test coupon.

## Measure these when they arrive

| Part | Measure | Good |
|---|---|---|
| M6 threads of your robot flange | depth with a thin rod | 7.0 or more for M6 x 10. UR5 CB3 has 6: grind the screws to 9.0 |
| Pin hole of the flange | depth | 6.0 or more, the pin stands 5.0 to 5.5 out of the plate |
| 6 mm pin | slides into the robot flange | by hand, no hammer |
| Tool port of the robot | pins or holes, 24 V between pin 5 and pin 8 | pins: cable E36. Holes: cable E37 and JP1 swapped |
| Robot cable | jacket | 5.1 to 5.5 |
| Robot cable | every core with the beeper | pin 1 white, 2 brown, 5 gray, 8 red |
| Right angle M8 plug | which way the cable leaves on your robot | not across the USB window |
| Motor plug, if you have a ready cable | head behind the bare housing | Rail: use the bare plug. Link: at most 15.5 x 7.5 and 5 long |
| Zener Z1 | length of the glass | 4.1 or less lies flat, longer stands upright |
| Motor plug | which contact is plus | test 6 of the board README, before it goes on the motor |
| USB cable, if it is not E59 | plastic body | 11.5 x 6.5 or less, straight for the first 7. A body of 12.5 x 6.6 with sharp corners touches the round corners of the window |
| Bare board | outline and thickness | 69.8 to 70.2, 49.8 to 50.2, 1.45 to 1.75 |
| Perfboard | outline, corner holes, small holes | 70 x 50, open to 2.2, open to 1.1 for J1, J2, Q1 and the pin strips |
| XIAO pins | length below the plastic | 2.2 to 2.9 |
| Board parts after soldering | highest part with the XIAO in, longest leg below | 12.0, 2.0 |
| R11 | ohms before the first unplug and after ten | 0.95 to 1.05 |
| M8 x 12 in the UR disc | how far it stands out | 6.8 or less |
| Tripod screw in the shelf | how far it stands out | 4.0 to 4.8 |
| USB camera | four holes | 28.0 +/-0.4 both ways |

## Robots

| Robot | Flange, thread deep | Pin hole deep | Recess deep | Port behind the face | Cable | RS485 on the port | Port current |
|---|---|---|---|---|---|---|---|
| Dobot CR3 (manual V1.3, page 11) | 4 x M6, 8 | 6.0 | 7.0 | 18.0 | E36 female | pin 1 A, 2 B | not published, the named plug takes 1 A |
| UR3e (page 100) | 4 x M6, 8 | 6.0 to 6.4 | 6.2 | 35.7 | E36, new ones E37 | pin 1 A, 2 B; new ones swapped | 0.6 A, 2 A for 1 s |
| UR5e (page 98) | 4 x M6, 8 | 6.0 to 6.4 | 6.2 | 29.6 | E36, new ones E37 | the same | 1 A, 1.5 A with dual pin |
| UR10e, UR16e | not in our folder, measure | | | | the same | the same | 1 A, 2 A with dual pin |
| UR5 CB3 (page 26) | 4 x M6, **6** | 6.2 | 6.5 | 19.5 | E36 female | none, adapter needed | 0.6 A |
| UR20, UR30 with the disc | 6 x M8, bolt 7 at most | 8 | 6.2 | 17.6 | E37 male | swapped | 1 A, 2 A with dual pin |

The port sits on the same body as the flange and turns with it. **The robot cable needs no loop for the last joint.** Only the USB cable of a camera, which runs along the arm, needs one.

Voltage at 2 A with 1 m of cable: 0.55 in the cable, 0.7 in D1, 0.24 in F1, 0.1 in the plugs. From 23.5 V at the port 21.9 V stay, the hand works down to 18 V.

## Joints of wires, one hand

| From | To | Wire | Plug pin |
|---|---|---|---|
| robot cable pin 5, gray | half lead E15 | 26 to 22 AWG | J1 pin 1, 24 V |
| robot cable pin 8, **red** | half lead E15 | 26 to 22 AWG | J1 pin 2, GND |
| robot cable pin 1, white | half lead E15 | 26 to 22 AWG | J1 pin 3, A |
| robot cable pin 2, brown | half lead E15 | 26 to 22 AWG | J1 pin 4, B |
| robot cable pins 3, 4, 6, 7 | nothing | cut to 10, one shrink tube each | |
| bare motor plug, CAN H | half lead E15, no joint | 22 AWG | J2 pin 1 |
| bare motor plug, CAN L | half lead E15, no joint | 22 AWG | J2 pin 2 |
| bare motor plug, minus | two half leads in one cup | 2 x 22 AWG | J2 pins 3 and 4 |
| bare motor plug, plus | two half leads in one cup | 2 x 22 AWG | J2 pins 5 and 6 |

Lengths: motor lead 105 for OLGA Link, 50 for OLGA Rail. Robot half leads 40 for both hands, with 45 of the jacket off.

## Parts list against the drawings

* **Enough and right:** all board parts, E15 (12 contacts, 10 needed), E38 (3 for Link, 2 for Rail, sold one by one), S20, S11, SP07.
* **E39:** done, the bare plug is first. The molded cable does not match the drawing or the board README, which asks for 22 AWG without joints.
* **E15:** the second choice of 152 mm gives halves of 76. That is too short for the motor lead of OLGA Link.
* **S22:** the USB camera needs four M2 x 6. The list counts none for OLGA Link and none for the camera in OLGA Rail. One pack of 25 is enough for everything.
* **Camera:** the two cable ties (E38) are in the camera set, the two straps of 20 mm for the Strap Shelf are line SP31, and the 3/16 inch key for the 1/4-20 screw is line E100.
* **SP09** stands at 0 while its six screws S21 stand at 6. Both belong to the UR20 and UR30 disc.
* **Not needed for a first hand:** E49, E50, E51 (sensor) have no place in the drawing.

## In and out

* **OLGA Link:** the board goes in from the rear with both plugs on, and comes out the same way when the door is off. The way was calculated without the plugs. The left corner of the board brushes the robot cable outside by 0.15: push the cable aside. The hand can stay on the robot. The motor plug can not be reached any more after step 3: unplug at the board.
* **OLGA Rail:** the board goes in from below. For a repair take the hand off the plate, four M2 out, let the board down, unplug the motor first. The path is free in the calculation, also with both plugs on.
* **USB:** the flap opens from outside in both hands. Never plug in USB while 24 V is on.

## Not calculated, or weak

* Never measured: the head of the molded plug, the direction of the M8 plug, plus and minus of the motor, the current of the CR3 port.
* From memory, not from a file in the project: length tolerance of inch screws, voltage limits of the bus chips, heat of a TO-220 without a heat sink, voltage of D1 at 2 A, the 0.1 rule for 24 V.
* The pull of 50 N rests on a guessed friction of 0.35 and 40 N in each tie. Only the test with the luggage scale shows it.
* The M8 plug was checked with the reference sizes of the maker sheet and with the robot sizes read from the flange drawings. How far the nut goes over the port (5 to 6.4) is a guess.
* The lengths of the motor lead come from the shortest free way in a grid of 1 mm. A real bend can take a few mm more.
* The life of the cable and of the solder joints under vibration.
* The rows of the thermal fuse stand on the sizes in the board README. The lead was laid by hand in the 3D model only, and the length of its wires was not checked on the way through the hand.
