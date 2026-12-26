# Body, foot, robot side, board and options: does it all fit?

> **Status: calculated.** Nothing is built and nothing is measured. The page is written by [body_foot.py](body_foot.py): change a size in the CAD, run it, and all numbers follow. Sizes that this work changed always show both values, before and after ([changed_sizes.py](changed_sizes.py)).

We checked 62 gaps and lengths between parts. 22 are fine, 31 need a look while building, and 9 need a small change of a drawn size or of a build step.

**In short**

- **Print the coupon first.** Without it the posts of OLGA Link do not go in by hand in 81 % of all hands, the finger key in 79 %, and the robot plate sticks in 5.5 %. After the coupon it is 1.2 %, 8.0 % and under 0.01 %.
- **Glue the foot strips with the robot plate as a gauge, on both hands.** Without it the side screws lift the body or miss the thread in 13 % of all hands. With it: under 0.01 %. Both halves must be closed on the plate when the last strips are glued: with each half alone, the holes do not match the threads front to rear in 76 %.
- **Four tight dowels are too many for OLGA Rail.** In 31 % of all hands one of them must be forced. With the two upper rear holes at 3.2 it is 7.5 %, and 2.0 % when both shells come from one printer and one spool.
- **The fingertips are usually within 1.2 mm of the drawing.** Good enough for a first pick, not for a tight fit. Measure the tool point on the robot.

![Share of hands outside the limit, before and after the changes](results/body_foot_changes.png)

## Changes that the numbers ask for

| Change | What goes wrong today | Outside now | Outside then |
|---|---|---|---|
| Skirt of both hands and the Rear Door end 0.2 higher | The robot flange reaches under the skirt, the UR Adapter also under the door. Now a thin robot plate can let the plastic touch it | 0.91 %, 2.3 % | under 0.01 %, under 0.01 % |
| Pocket of the Foot Strip 0.1 deeper and 0.1 longer | Room for sheet that is 3.15 thick and for the glue | 39 %, 9.7 % | 3.8 %, 0.09 % |
| The two upper dowel holes in the rear shell of OLGA Rail 3.2 instead of 3.0 | Four tight dowels are too many: two shells never have the same distances. The two lower ones stay tight and hold the place | 31 % | 7.5 % |
| Holes for the tips of the motor plate screws 0.4 deeper, OLGA Rail | A long screw meets the plastic and the plate stays loose | 1.5 % | under 0.01 % |
| Head seat in the UR Adapter 0.2 higher | UR allows 7 mm of screw in its flange | 0.42 % | under 0.01 % |
| Drawing of the Robot Plate: side threads 3.0 +/-0.05 below the front face, 24.0 +/-0.05 apart | Only for a hand that moves between robots: the strips are set with one plate, the next plate has its threads elsewhere | 0.12 %, 11 % | under 0.01 %, under 0.01 % |
| Last pair of strips glued with both halves closed on the plate, both hands | Nothing sets a single shell front to rear, the side screws then pull at the parting line | 76 % | under 0.01 % |
| Foot strips of OLGA Link glued with the robot plate as gauge, as on OLGA Rail | The side screws lift the body or miss the thread | 13 % | under 0.01 % |

Two figures in one line, in this order: skirt over the flange (F1), door over the UR Adapter (F1d). Strip stands proud (F5), strips meet the ends of their pockets (F6). Second plate: height (F9z), front to rear (F9y). Width, depth and height of the hands stay as they are.

The figure for the dowels hangs on one estimate: that 0.05 mm of press on each side is still a push by hand. The coupon shows it. We do not open all four rear holes: then the shells can shift by 0.1 to 0.2 before a dowel carries. The larger holes need a drill too, 3.2 mm. Without it, after the coupon, it is 16 %. That drill is not in our parts list yet.

**Not changed on purpose.** The finger key stays 5.90. It is too tight in 8.0 % of the printed knuckles, but a file cures that in a minute. A thinner key would be loose in the milled jaw of OLGA Rail, and nothing cures that. The toe of the Soft Finger stays too: a tall toe can be cut, a loose one gets a layer of tape.

## What the builder has to do

- Print the coupon, set the hole value, then print the shells. Print both shells of a hand on the same printer and from the same spool.
- Foot strips: screw the shell to the robot plate with its M4 x 10 while the epoxy sets (a little grease on the screws and on the edges of the plate, no glue near the parting line), and press the body down on the plate. A sheet of paper must not go in between. Do not shim it. Glue the last pair with both halves closed.
- Before that, stand the closed body dry on the plate. If one ledge does not touch, file the other one. Without this the ledges differ by up to 0.23 mm, more than 0.15 in 5.4 % of the hands.
- Set the strips with the same robot plate that the hand will sit on. A second plate needs the marks on the drawing.
- A strip that stands out: sand it flat before the camera bracket goes on.
- OLGA Link: file the end of a post or of the lower tab when the parting line stays open. This happens in about 2.8 % of all hands at the tab.
- OLGA Rail: turn a 3.0 drill through the dowel holes by hand, and a 3.2 drill through the two upper ones of the rear shell. If the halves still do not close by hand, open one of the lower rear holes to 3.2 too.
- Finger key too tight: file the key, never the groove.
- Bare board: lay it on glass before you solder. If a 0.3 feeler goes under the middle, bend it back or take another one.
- OLGA Link: turn the cam by hand over the whole way with the board in place, and push a 0.3 feeler between board and cam. A bent board can come closer (3.3 %). Push the board to the rear.
- USB cable: take a plug body of 11.5 x 6.5 or less. The largest plug of the standard gets stuck in 6.6 % of all OLGA Link hands, a small one in under 0.01 %.
- Camera bracket: the M4 x 16 goes 7.0 to 7.8 mm into a thread of 7.75. When the head is tight and the bracket still moves, take 0.5 mm off the screw.
- M6 x 10 in the robot flange: fits CR3 and the UR e-series. An older UR5 (CB3) has threads only 6 deep. Grind the four screws to 9.0 for it, as the fit report says.
- M8 x 12 of the UR Adapter: measure how far each one stands out of the disc, 6.8 at most.
- Tighten the side screws again after one day and after one week. The layer peaks and the plastic under them settle, most of it in the first days.

## What the robot program must know

![Error of the fingertips in the three directions](results/body_foot_toolpoint.png)

1. Enter the drawn tool point first. It is in the README of your robot in software/robot.
2. Measure X, Y and Z of the tool point with the 4 point or 6 point method of the robot. Expected errors: OLGA Rail 0.7 in X, 0.7 in Y, 0.5 in Z. OLGA Link 1.2, 1.0, 0.6. The length of OLGA Link also changes with the opening, so measure it at the width of your part. The hand tilts up to 0.23 degrees against the flange, the 6 point method finds that too. With the UR Adapter add 12 mm, plus or minus 0.2.
3. Measure the angle about the axis of the flange too. The pin holds the plate at one point and the ring has air, so the hand can stand up to 0.8 degrees turned. Turn the plate clockwise until it stops, then tighten the four M6. So it comes back to nearly the same angle.
4. Hand off and on again on the same plate: the tips come back within 0.13 mm. Wipe the ledges. You need not measure again. After the plate itself was off the robot, measure again.
5. Camera: the picture has room, both fingertips stay 257 pixels or more inside at 0 and 140 mm. But from the parts alone the camera points up to 11 mm beside the drawn place at the tips. So the camera must be calibrated against the robot (hand-eye calibration) after every change of height or tilt.

## All results

"Usual" holds 99.7 % of all hands after the coupon. "Outside" is the share of hands that miss the need, first without the coupon, then with it. "Biggest" is the size that makes most of the scatter.

### Foot

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| F1 | Skirt of the shells over the robot flange | 0 or more mm | 0.20 | -0.05 to 0.45 | -0.28 to 0.68 | 11 % | 0.91 % | Robot Plate, thickness, 63 % | change needed |
| F1d | Rear Door over the UR Adapter, OLGA Link on UR20 and UR30 | 0 or more mm | 0.20 | -0.10 to 0.53 | -0.59 to 1.01 | 13 % | 2.3 % | Robot Plate, thickness, 40 % | change needed |
| F2 | Screw hole of the strip above the thread, strips glued WITHOUT the plate as gauge | 0 to 0.3 mm | 0.10 | -0.14 to 0.35 | -0.38 to 0.59 | 26 % | 13 % | Strip somewhere in its pocket, 45 % | change needed |
| F2g | The same, strips glued WITH the plate as gauge | -0.1 to 0.1 mm | 0.00 | -0.03 to 0.06 | -0.05 to 0.08 | under 0.01 % | under 0.01 % | Body not quite down while gluing, 61 % | fine |
| F3x | Robot Plate in the foot, across (x) | 0 to 0.8 mm | 0.40 | 0.08 to 0.47 | -0.06 to 0.64 | 5.5 % | under 0.01 % | Pocket between the side walls, 38 % | fine with a check |
| F3y | Robot Plate in the foot, front to rear (y), OLGA Rail | 0 to 0.9 mm | 0.40 | 0.21 to 0.83 | 0.00 to 1.10 | under 0.01 % | under 0.01 % | front shell, parting line to skirt, 46 % | fine with a check |
| F4L | Ledges of front and back shell at one height, OLGA Link | -0.15 to 0.15 mm | 0.00 | -0.23 to 0.23 | -0.61 to 0.61 | 13 % | 5.4 % | front shell, ledge to shoulder screw, 18 % | fine with a check |
| F4R | Ledges of front and rear shell at one height, OLGA Rail | -0.15 to 0.15 mm | 0.00 | -0.20 to 0.19 | -0.51 to 0.51 | 8.8 % | 2.2 % | shrinkage front, 19 % | fine with a check |
| F5 | Foot Strip stands proud of the side of the foot | -0.35 to 0.05 mm | -0.05 | -0.17 to 0.23 | -0.33 to 0.39 | 42 % | 39 % | Foot Strip, thickness, 56 % | change needed |
| F6 | Foot Strips between the outer ends of their two pockets (y), front and rear together | 0 or more mm | 0.20 | -0.18 to 0.47 | -0.64 to 0.92 | 12 % | 9.7 % | Threads in the plate, front to rear, 37 % | change needed |
| F7 | Front and rear screw holes of the strips against the threads in the plate (y) | -0.15 to 0.15 mm | 0.00 | -0.18 to 0.78 | -0.28 to 0.88 | 76 % | 76 % | front shell alone on the plate while gluing, 50 % | change needed |
| F8 | Air between front and rear Foot Strip at the parting line, OLGA Rail | 0 or more mm | 0.20 | -0.04 to 0.44 | -0.20 to 0.60 | 0.78 % | 0.78 % | Threads in the plate, front to rear, 67 % | fine with a check |
| F9z | Hand moves to another robot plate, height of the side threads | -0.15 to 0.15 mm | 0.00 | -0.14 to 0.14 | -0.20 to 0.20 | 0.12 % | 0.12 % | first plate, 50 % | fine with a check |
| F9y | Hand moves to another robot plate, front to rear of the side threads | -0.15 to 0.15 mm | 0.00 | -0.28 to 0.28 | -0.40 to 0.40 | 11 % | 11 % | first plate, 50 % | fine with a check |
| R1 | Centering Ring, air in height between plate and UR Adapter | 0.1 or more mm | 0.60 | 0.39 to 0.80 | 0.25 to 0.95 | under 0.01 % | under 0.01 % | Ring, 53 % | fine |

### Screws

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Side screw M4 x 10 in the Robot Plate | 4 to 7.75 mm | 5.30 | 4.99 to 5.76 | 4.56 to 6.19 | under 0.01 % | under 0.01 % | Screw 10, 57 % | fine |
| S2 | M4 x 16 of the camera bracket in the Robot Plate | 4 to 7.75 mm | 7.30 | 6.95 to 7.77 | 6.57 to 8.16 | 0.02 % | 0.21 % | Screw 16, 73 % | fine with a check |
| S3 | M6 x 10 in the robot flange (CR3, UR e-series) | 5 to 7.5 mm | 6.30 | 5.94 to 6.67 | 5.71 to 6.89 | under 0.01 % | under 0.01 % | Screw 10, 63 % | fine |
| S4 | M8 x 12 in the UR20 and UR30 flange | 5 to 7 mm | 6.60 | 6.15 to 7.05 | 5.85 to 7.35 | 0.42 % | 0.42 % | Screw 12, 60 % | change needed |
| S5 | M3 x 50 in the insert of the shoulder post, OLGA Link | 3 to 6 mm | 4.40 | 3.84 to 4.97 | 3.41 to 5.37 | under 0.01 % | under 0.01 % | Screw 50, 77 % | fine |
| S6 | M3 x 40 in the insert of the front shell, OLGA Rail | 3 to 6 mm | 4.00 | 3.45 to 4.55 | 3.12 to 4.85 | under 0.01 % | under 0.01 % | Screw 40, 81 % | fine |
| S7 | M3 x 12 of the motor plate, air at the end of the hole, OLGA Rail (one washer) | 0.1 or more mm | 0.40 | -0.01 to 0.78 | -0.28 to 1.05 | 1.6 % | 1.5 % | Screw 12, 78 % | change needed |

### Shells

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| J1L | Shoulder posts go into their sockets, OLGA Link | 0 or more mm | 0.15 | -0.03 to 0.18 | -0.27 to 0.28 | 81 % | 1.2 % | left post, 14 % | fine with a check |
| J1R | Four dowels go into both shells, OLGA Rail | -0.05 or more mm | 0.00 | -0.18 to 0.04 | -0.41 to 0.15 | 36 % | 31 % | scale, 37 % | change needed |
| J4L | Long screw finds its insert, M3 x 50 of OLGA Link | -0.3 or more mm | 0.20 | -0.09 to 0.24 | -0.52 to 0.29 | under 0.01 % | under 0.01 % | hole, 16 % | fine with a check |
| J4R | Long screw finds its insert, M3 x 40 of OLGA Rail | -0.3 or more mm | 0.20 | -0.10 to 0.24 | -0.55 to 0.29 | under 0.01 % | under 0.01 % | hole, 16 % | fine with a check |
| J2 | Step along the seam at the widest place, OLGA Rail | -0.3 to 0.3 mm | 0.00 | -0.24 to 0.24 | -0.54 to 0.54 | 0.35 % | 0.01 % | shrinkage front, 32 % | fine |
| J3a | Air at the end of the lower tab, OLGA Link | 0 or more mm | 0.20 | -0.10 to 0.50 | -0.25 to 0.65 | 2.8 % | 2.8 % | Back shell, room behind the parting line, 50 % | fine with a check |
| J3b | Air under the shoulder posts, OLGA Link | 0 or more mm | 0.20 | 0.03 to 0.37 | -0.04 to 0.44 | 0.02 % | 0.02 % | Back shell, depth of the socket, 50 % | fine with a check |
| J3c | Dowel against the bottom of both holes, OLGA Rail | 0 or more mm | 0.60 | 0.02 to 1.18 | -0.30 to 1.50 | 0.09 % | 0.09 % | Dowel 3 x 12, 76 % | fine with a check |
| D1 | Rear Door in its opening, both sides together, OLGA Link | 0.1 to 1 mm | 0.50 | 0.20 to 0.72 | -0.05 to 1.00 | 11 % | under 0.01 % | Door, 33 % | fine with a check |

### Motor

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| M1 | Motor to the Rear Door, OLGA Link | 0.1 or more mm | 0.40 | 0.07 to 0.84 | -0.15 to 1.10 | 0.27 % | 0.27 % | Motor, length, 60 % | fine with a check |
| M2 | Motor in the round opening of the back shell, OLGA Link | 0.2 or more mm | 0.70 | 0.42 to 0.88 | 0.27 to 1.04 | under 0.01 % | under 0.01 % | Middle of the motor, 77 % | fine |
| M3 | Highest part of the board under the motor, OLGA Rail | 0.5 or more mm | 1.57 | 1.11 to 1.88 | 0.71 to 2.28 | under 0.01 % | under 0.01 % | Motor, face to rear cover, 60 % | fine |

### Board

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| B1 | Board between front bar and door, OLGA Link | 0 to 0.8 mm | 0.30 | 0.00 to 0.71 | -0.27 to 1.02 | 0.15 % | 0.15 % | Back shell, parting line above the seat of the door, 37 % | fine with a check |
| B2 | Front edge of the board under the cam, OLGA Link | 0.3 or more mm | 0.80 | 0.07 to 1.27 | -0.47 to 1.80 | 3.9 % | 3.3 % | Board bent in the middle, 77 % | fine with a check |
| B5 | Cut legs under the board over the metal plate, OLGA Rail | 0.5 or more mm | 1.60 | 0.83 to 2.38 | 0.13 to 3.05 | under 0.01 % | under 0.01 % | Board bent in the middle, 48 % | fine with a check |
| B3 | Transistor Q1 behind the cam, OLGA Link | 0.3 or more mm | 0.79 | 0.28 to 1.10 | -0.08 to 1.46 | 0.26 % | 0.26 % | Board moved to the front, 58 % | fine with a check |
| B4 | Four M2 through the board into the posts, OLGA Rail | -0.1 or more mm | 0.10 | -0.11 to 0.11 | -0.34 to 0.16 | 0.36 % | 0.21 % | hole, 23 % | fine with a check |
| U1L | USB-C plug through its window, worse side, OLGA Link | 0 or more mm | 0.33 | -0.16 to 0.59 | -0.42 to 0.85 | 6.6 % | 6.6 % | Board moved in its room, 66 % | fine with a check |
| U1R | USB-C plug through its window, worse side, OLGA Rail | 0 or more mm | 0.33 | 0.03 to 0.62 | -0.22 to 0.87 | 0.03 % | 0.03 % | Socket on the board, 43 % | fine with a check |
| U1z | USB-C plug through its window, height | 0 or more mm | 0.65 | 0.28 to 0.90 | -0.05 to 1.27 | under 0.01 % | under 0.01 % | Socket above the board, 42 % | fine |
| G1 | Cable Grommet, play along the cable | -0.4 to 0.5 mm | 0.10 | -0.23 to 0.44 | -0.35 to 0.55 | 0.02 % | 0.02 % | Grommet, head to lip, 80 % | fine |

### Tool point

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| TAx | Tilt of the hand against the robot flange, along the opening | -0.3 to 0.3 deg | 0.00 | -0.14 to 0.15 | -0.25 to 0.25 | under 0.01 % | under 0.01 % | Right angle of the printer, mean of two shells, 35 % | fine |
| TAy | Tilt of the hand against the robot flange, front to rear | -0.3 to 0.3 deg | 0.00 | -0.23 to 0.22 | -0.38 to 0.38 | under 0.01 % | under 0.01 % | Front and rear ledge not at one height, 51 % | fine |
| TRz | Tool point, length, OLGA Rail | 167.5 to 169.5 mm | 168.50 | 168.01 to 168.81 | 167.38 to 169.42 | under 0.01 % | under 0.01 % | Robot Plate, thickness, 25 % | fine |
| TRx | Tool point, along the opening, OLGA Rail | -1 to 1 mm | 0.00 | -0.74 to 0.74 | -1.58 to 1.58 | under 0.01 % | under 0.01 % | Motor plate on its screws, 44 % | fine with a check |
| TRy | Tool point, front to rear, OLGA Rail | -1 to 1 mm | 0.00 | -0.72 to 0.73 | -1.71 to 1.71 | under 0.01 % | under 0.01 % | Front and rear ledge not at one height, 39 % | fine |
| TLz | Tool point, length, OLGA Link, closed | 229.8 to 231.8 mm | 230.78 | 230.16 to 231.02 | 229.29 to 231.86 | under 0.01 % | under 0.01 % | Robot Plate, thickness, 21 % | fine |
| TLx | Tool point, along the opening, OLGA Link, closed | -1 to 1 mm | 0.00 | -1.14 to 1.15 | -2.14 to 2.14 | 0.85 % | 0.85 % | Middle between the pads in the body, 74 % | fine with a check |
| TLy | Tool point, front to rear, OLGA Link, closed | -1 to 1 mm | 0.00 | -0.94 to 0.95 | -2.12 to 2.12 | 0.15 % | 0.15 % | Front and rear ledge not at one height, 44 % | fine with a check |
| TY | Turn of the hand about its axis, plate on the flange | -0.3 to 0.3 deg | 0.00 | -0.80 to 0.80 | -1.71 to 1.71 | 20 % | 28 % | Where the plate lies on the ring, 48 % | fine with a check |
| TS | Hand off and on again on the same plate, move at the tips, OLGA Link | -0.3 to 0.3 mm | 0.00 | -0.12 to 0.13 | -0.17 to 0.17 | under 0.01 % | under 0.01 % | Dirt or layer peaks under one ledge, 84 % | fine |

### Options

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| C2 | Camera Bracket over the foot, both sides together | -0.3 to 0.9 mm | 0.30 | -0.17 to 0.50 | -0.93 to 0.83 | 2.1 % | under 0.01 % | Foot, 80 wide, 20 % | fine |
| C1R | Fingertips inside the camera picture, 0 and 140 mm open, OLGA Rail | 20 or more px | 306 | 273 to 318 | 251 to 325 | under 0.01 % | under 0.01 % | lens angle, 36 % | fine |
| C1L | Fingertips inside the camera picture, 0 and 140 mm open, OLGA Link | 20 or more px | 292 | 257 to 327 | 237 to 343 | under 0.01 % | under 0.01 % | tilt, 79 % | fine |
| C3 | Camera aim at the fingertips, from the parts alone | -1 to 1 mm | 0.00 | -10.73 to 10.67 | -15.16 to 15.16 | 78 % | 78 % | Tilt set by hand, 79 % | fine with a check |

### Fingers

| No. | What | Needed | Drawn | Usual | Worst case | Outside, no coupon | Outside, coupon | Biggest | Result |
|---|---|---|---|---|---|---|---|---|---|
| P1R | Key of the finger in the groove of the metal jaw, OLGA Rail | 0 to 0.4 mm | 0.15 | 0.02 to 0.33 | 0.00 to 0.35 | 16 % | 0.03 % | Key, 97 % | fine |
| P1L | Key of the finger in the groove of the printed knuckle, OLGA Link | 0 to 0.4 mm | 0.15 | -0.10 to 0.31 | -0.20 to 0.40 | 79 % | 8.0 % | Groove in the knuckle, 50 % | fine with a check |
| P2 | TPU Pad in its dovetail, play along the finger | -0.2 to 0.7 mm | 0.34 | -0.05 to 0.62 | -0.16 to 0.74 | 0.05 % | 0.01 % | Rib of the pad, 80 % | fine |
| P2c | Click bump of the pad behind the edge of its dimple | 0.1 to 0.7 mm | 0.40 | 0.09 to 0.71 | 0.00 to 0.80 | 0.44 % | 0.44 % | Bump, 90 % | fine with a check |
| P3 | Soft Finger, squeeze of its toe in the Finger Shell | 0 to 0.5 mm | 0.10 | -0.18 to 0.48 | -0.30 to 0.60 | 3.1 % | 9.1 % | Toe, 80 % | fine with a check |

### Why these limits

- **F1:** The hand must stand on the metal plate. If the plastic skirt touches the flange first, the hand rocks.
- **F1d:** The adapter is 100 wide and reaches under the door. The flange of 63 does not.
- **F2:** Below 0 the side screws lift the body off its ledge. Above 0.3 the screw does not find its thread.
- **F2g:** The screws hold the strip while the glue sets, so only small errors stay.
- **F3x, F3y:** The foot must go over the plate by hand.
- **F4L, F4R:** Each shell stands on the plate with its own two screws. Our estimate: 0.15 is what the screws can still close, a step above it stays.
- **F5:** It must be flush or a little deep. Proud strips push the camera bracket off and show.
- **F6:** With the plate as gauge the screws say where the strips sit. Their ends must not meet the pockets first. The plate can move in the foot, so front and rear share the air.
- **F7:** Our estimate: a cone does not let a screw move aside. Above 0.15 the side screws pull the parting line open or bend the plastic.
- **F8:** If the strips meet, they keep the halves apart.
- **F9z, F9y:** Our estimate: the strips were set with the first plate. 0.15 is what the screws can still pull.
- **R1:** If the ring is too tall the plate does not lie flat. The recess of CR3 and UR e-series is 2 mm deeper than this one.
- **S1:** 1 x diameter in aluminum at least, full thread is 7.75 deep (drawing).
- **S2:** At 7.75 the full thread ends. Then the screw stops before the bracket is tight.
- **S3:** Thread 8 deep by the makers, 0.5 left for the bottom.
- **S4:** The maker allows 7 at most.
- **S5:** 1 x diameter at least. The hole behind the insert ends at 6.2.
- **S6:** 1 x diameter at least, the hole behind the insert is long.
- **S7:** If the tip meets the plastic, the plate stays loose.
- **J1L:** Air of the worse post. Ribs of 0.05 press on purpose and are not counted.
- **J1R:** Air of the worst dowel when the shells sit as well as they can, holes drilled by hand. Our estimate: 0.05 of press on each side is still a push by hand.
- **J4L:** Air of the screw in its hole at the parting line. Our estimate: below 0 it bends, 0.3 over 46 mm takes about 3 N, less than a hand has.
- **J4R:** Air of the screw in its hole at the parting line. Our estimate: below 0 it bends, 0.3 over 36 mm takes about 6 N, less than a hand has.
- **J2:** The chamfer of 0.3 on both edges hides a step up to 0.3.
- **J3a, J3b:** The parting line must meet first, not the tab.
- **J3c:** The parting line must meet first.
- **M1:** The door must not press on the rear cover of the motor.
- **M2:** Air of 0.2 or more all round, so that the shell does not carry the motor.
- **M3:** Air for cooling and for the wires.
- **D1:** It must swing in, and the line must look even.
- **B1:** Below 0 the door does not close. Above 0.8 the USB socket leaves its window.
- **B2, B3:** The cam turns there. 0.3 is our estimate: play and bending of the motor plate under load.
- **B5:** Our estimate: 0.5 of air, because metal on metal is a short circuit. The legs must be cut to 2.0 as the page of the board says.
- **B4:** Air of the worst screw. Our estimate: a thin M2 in plastic gives 0.1.
- **U1L, U1R, U1z:** The plug must reach the socket without force.
- **G1:** TPU gives 0.4. More than 0.5 of air rattles.
- **TAx, TAy:** Our estimate: 0.3 degrees is about 1 mm at the tips of OLGA Link.
- **TRz, TRx, TRy, TLz, TLx, TLy:** Our estimate: 1 mm is what a normal pick forgives without measuring the tool.
- **TY:** Our estimate: 0.3 degrees moves the end of a 100 mm part by 0.5.
- **TS:** Our estimate: below this nobody has to measure again after a change.
- **C2:** Our estimate: the legs bend 0.15 each. Proud strips are counted.
- **C1R, C1L:** Air to the nearest edge of the picture in pixels. Below 0 a tip is outside.
- **C3:** Error if the program trusts the drawn place of the camera.
- **P1R, P1L:** It must go in by hand and not turn much.
- **P2:** TPU gives 0.2 while it slides in. More than 0.7 of air lets the pad move.
- **P2c:** Less than 0.1 does not hold the pad, more than 0.7 does not go in.
- **P3:** Below 0 the soft finger rattles, the screw alone holds it.

## Material and printing

- **Layers.** Front to rear is the height of the print in every shell. Heights are whole layers of 0.2 mm, and the calculation counts that. It is why the tab of OLGA Link has 0.20 of air where 0.15 is drawn.
- **Shrinkage.** It makes the shells a little narrower. One shell has one shrinkage, so its holes keep their pattern. Two shells from two printers do not match so well. With one printer and one spool a dowel of OLGA Rail must be forced in 2.0 % of all hands, with two printers in 7.5 % (both with the upper rear holes at 3.2).
- **Heat.** At 60 °C around the motor the shell grows 0.08 mm more than the motor along its length, so the gap to the door gets larger. Across the foot plastic and plate grow almost the same (0.00 mm apart).
- **Creep.** PET-CF gives way slowly under a steady load. The side screws sit in metal strips, so only the thin wall behind them and the ledges can creep. That is why these screws are tightened again.
- **Glue.** The film of epoxy is 0.02 to 0.10 thick. It fills the deeper pocket and evens out sheet that is thin or thick.

## What we could not look up

All limits come from [process.json](process.json) or a drawing, except 39 that are our estimate. The estimates with the most weight: how a single shell sits on the plate while gluing, how much press on a dowel is still a push by hand, and the tilt of the camera set by hand. The middle between the fingers comes from the pages of the two drives and the arms. Every estimate stands with its reason in [results/body_foot_sizes.csv](results/body_foot_sizes.csv). All stacks: [results/body_foot.csv](results/body_foot.csv).

How the calculation works: [README.md](README.md#how-the-calculation-works). Limits of the processes: [PROCESS.md](PROCESS.md).
