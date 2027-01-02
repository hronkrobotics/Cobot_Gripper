# Strength of OLGA Iris

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress more than 1 mm away from sharp edges and joints. Above 1 is inside our limit. Accidents are compared with the yield point, where the part bends for good. All rows are in [iris.csv](iris.csv). Outward means away from the middle of the hand. Left and right are seen from the middle toward this finger, fingertips up. Make the numbers again with `python dev/simulation/fea/olga/iris.py`.

The hand is calculated as the build guide builds it: 0.5 N m on the M6 x 12 of the arms, and epoxy round the steel core of each finger. Our first drawing had 1 N m, no epoxy, and a corner of each core where a part pushes. The section about the arm shows what we changed and why.

Smallest margins: grip with all that the firmware gives 1.3, grip for hours 1.0 (the soft sleeve on a thin rod 0.8), 50 N from the side 1.0, 100 N on one finger alone 0.5, 100 N from the side against yield 1.3. In normal use nothing bends for good. The next sections show the places that are over our own limit or close to it.

One more load is just over our short limit: a robot that swings a part of 1 kg with 20 m/s2 and grips it as hard as the firmware allows. Wide open, at 150 mm, one finger gets 79 N then, and the arm uses 103 % of the limit. With 16 m/s2 it is inside, and with a part of 120 mm or less also with 20.

## One finger alone

One motor moves all three fingers. When only one finger meets a part, it takes the whole motor and all three springs. The table shows this force, and how much the hand may carry inside our limits.

| Open | Springs alone | With the torque limit of the firmware | The hand may carry | As first drawn |
|---|---|---|---|---|
| 4 mm | 20 N | 72 N | 64 N, arm | 53 N, arm |
| 40 mm | 27 N | 77 N | 60 N, arm | 53 N, arm |
| 80 mm | 40 N | 89 N | 61 N, arm | 43 N, arm |
| 120 mm | 65 N | 122 N | 68 N, arm | 44 N, arm |
| 150 mm | 139 N | 178 N | 76 N, arm | 47 N, arm |

Even with the torque limit of the firmware one finger alone gets more than our short limit at every opening: 1.1 times when the hand is closed, 1.5 times at 80 mm and 2.4 times at 150 mm. Wide open that is 39 MPa in the arm, 1 mm beside a corner of the finger socket, and at about 40 the plastic bends for good. Right in the corner it is more, so a small dent can stay there. Of the 178 N at 150 mm the springs alone give 139, and no torque limit can change that. From about 125 mm on the springs alone are enough to go over our limit, also with the motor off.

A second, higher table in `motion.json` (`torque_limit`) is the torque that nothing may pass, also when a program is wrong. The firmware never gets there. With this torque one finger alone gets up to 238 N, and the arm beside its socket goes over the yield point: 1.3 times at 120 mm. It stays below it at 4 and 40 mm. On a part between all three fingers the same torque uses 104 % of our short limit.

So never close OLGA Iris on a fixed part that only one finger can touch. That finger then gets the whole motor and all three springs, up to 178 N, more than our limit for a printed arm. A loose part is fine, because it moves until all three fingers touch it.

## The arm and its steel cores

Each arm has two steel cores, one at its pivot and one that carries the finger. They are bought hexagon bars with an M6 at each end. The calculation found three faults in our first drawing, and each of them changed the hand:

1. The M6 were tightened with 1 N m. The tight screws alone press the plastic with 166 % of our limit for years. Now they get 0.5 N m, and it is 83 %.
2. Every side of both cores had 0.05 mm of air, or 0.15 mm with a bought core that is only 9.8 mm wide. So the arm bent before the steel touched the plastic and helped. Now a thin film of epoxy round the core of each finger fills this air.
3. A corner of the hexagon pointed the way a part pushes, both when the hand is closed and when it is wide open. Steel presses hardest at its corners. Our first model had only one force on each flat and did not show that. It gave 124 % of our limit for 100 N on one finger at 150 mm. A model with very small pieces under the rim of the socket gives 159 %. So the core is now turned by 30 degrees, a flat takes the push, and it is 132 %.

The third change is not better everywhere. With 100 N on one finger the arm uses up to 172 % now, at 40 mm, where it was 124 % before. But the firmware gives one finger only 77 N there, and 178 N at 150 mm.

The table has the used share of our limit in percent, with the part that uses most, and the movement of the fingertips at 50 N of grip. One finger alone gets the torque limit of the firmware, and 250 % is the yield point there.

| Arm | Only the tight M6, for years | Grip for hours | One finger alone | 50 N from the side | Fingertip |
|---|---|---|---|---|---|
| As first drawn: M6 with 1 N m, no epoxy | 166 %, arm | 144 %, arm | 335 %, arm | 126 %, arm | 1.1 mm |
| The same with bought cores that are only 9.8 mm wide | 166 %, arm | 144 %, arm | 391 %, arm | 124 %, arm | 1.6 mm |
| M6 with 0.5 N m, no epoxy | 83 %, arm | 151 %, arm | 348 %, arm | 133 %, arm | 1.2 mm |
| M6 with 0.5 N m and epoxy | 83 %, arm | 114 %, arm | 295 %, arm | 103 %, arm | 1.0 mm |
| As the guide builds it: M6 with 0.5 N m, core of the finger in epoxy, hexagon turned by 30 degrees | 83 %, arm | 94 %, arm | 242 %, arm | 92 %, arm | 1.0 mm |
| The same with bought cores that are only 9.8 mm wide, too | 83 %, arm | 94 %, arm | 242 %, arm | 98 %, sector | 1.1 mm |
| If the epoxy could also hold against pull | 83 %, arm | 81 %, arm | 204 %, arm | 61 %, sector | 0.9 mm |
| If the core of the pivot had epoxy, too | 83 %, arm | 94 %, arm | 242 %, arm | 92 %, arm | 0.8 mm |

Less torque helps only against the tight screws. The epoxy lets the steel carry from the start, and the turn takes a corner of the steel out of the way of the part. With cores of 9.8 mm the hand as it is now has the same values, only a push from the side is worse: 50 N use 98 % then, at the lower end of the sector, instead of 92 % in the arm.

The model counts the epoxy only where it is pressed. If it also had to hold against pull, it would need 3.2 MPa in the grip for hours and 6.3 MPa with 50 N from the side, and we allow 5 MPa for glue. So the epoxy may come off the steel without harm, as long as it stays in the gap.

The core of the pivot has only its M6, so the air round it stays. A thin one makes the hand a little softer: 1.12 mm at the fingertip instead of 0.95.

## Tight screws

A tight screw presses the plastic all the time, so it is compared with the limits for hours: 10 MPa along the layers and 5 across them. What is over them does not break. The plastic creeps there and the screw gets loose, so the guide tells you to tighten the screws again after a day.

The crown stands on three columns, each pulled down by an M4 x 35. The column stands on a narrow ring of the body, and the insert pulls the body up from below.

| Torque of the three M4 | Pull of each | Under its head | Ring under the column | Body above the insert | Ring, with 50 N from the side | Body, with 50 N from the side |
|---|---|---|---|---|---|---|
| 0.5 N m, as in the build guide | 625 N | 18.2 MPa | 11.3 MPa | 7.0 MPa | 13.2 MPa | 9.1 MPa |
| 0.25 N m | 312 N | 9.1 MPa | 5.7 MPa | 3.5 MPa | 10.5 MPa | 5.9 MPa |
| Allowed | 639 N | 10.0 MPa | 10.0 MPa | 5.0 MPa | 16.0 MPa | 8.0 MPa |

With 0.25 N m all of these places are inside our limits. But a tight crown also has to stay where it is. 50 N at one fingertip from the side push it with 186 N. Friction holds 344 N with 0.5 N m, and only 162 with 0.25. Then the crown would slip until its three round noses touch the body, and they have 0.15 mm of air. So the guide stays at 0.5 N m. Bench test T23 measures how much an insert holds.

The other screws:

- M6 of an arm, 0.5 N m: 8.3 MPa in the arm round the socket, 4.0 across the layers at the lower end of the sector. See the table above.
- M3 in an insert, 0.3 N m: 500 N. We allow 250 N for years and guess that an insert holds 500. OLGA Link and OLGA Rail have the same screws.
- Side screws of the foot, 1.0 N m: they close 0.2 mm of air to the robot plate and bend the wall, 24 MPa on the first day and 16 after the plastic has crept. It is the same foot as in the other two hands, with nearly the same result.

## End stops, and a motor driver that stops

Near both ends the firmware drives slowly, and a program should open the hand only 10 mm wider than the part. This is what happens when it does not:

- Into the open stops with 30 rpm and 1.5 N m, the slowest way: 127 N on each stop. The teeth have 19 MPa, 16 are allowed and 40 is yield. The crown has 9.5 MPa across the layers in the corner between a stop and the ring of a big bearing, 8 are allowed and 20 is yield. The sector turns right under this corner, so there is no room for more plastic.
- With the speed limit that is set in the motor: 276 N, 36 MPa in the teeth and 19 across the layers in the crown, both just below yield.
- At full speed: 583 N, 73 MPa in the teeth and 38 across the layers in the crown. That breaks both. So the speed limit must be set in the motor itself.
- The motor driver stops while the hand is wide open: the springs shut it, empty or on a part of any size. The fingers meet with 127 to 150 N. That puts 34 to 38 MPa on the printed arms beside the steel cores of the fingers, and less on the teeth. At about 40 the plastic bends for good, and the strength of our own print is not measured yet. So open the hand only about 10 mm wider than the part, and after a snap look at the arms around the finger cores and at the teeth.
- The same with a free way of only 10 mm in front of the part: 34 MPa on the arms at most, with a part of 140 mm.
- The motor lead is not in the board, so nothing brakes: the fingers meet with 323 N. That is close to 90 MPa in the arm and about 70 in the teeth. Both are far above yield. So the motor lead stays in the board whenever an arm can move with its spring.

The motor can give 7 N m. On a part between all three fingers the arm would have 79 MPa, and on one finger alone it would be 1063 N. Both bend the arm for good. The torque limit in the firmware protects the hand and must be tested.

## Grip for hours

All three fingers on a part, force of every finger. Our limits for hours are lower, because printed plastic creeps.

| Open | Springs alone | The firmware holds | The hand may hold | As first drawn |
|---|---|---|---|---|
| 4 mm | 7 N | 24 N | 32 N, crown | 32 N, crown |
| 40 mm | 9 N | 26 N | 35 N, crown | 35 N, crown |
| 80 mm | 13 N | 30 N | 39 N, arm | 28 N, arm |
| 120 mm | 22 N | 41 N | 43 N, arm | 29 N, arm |
| 150 mm | 46 N | 46 N | 48 N, arm | 31 N, arm |

The arms may hold 38 to 48 N for hours. Up to 40 mm the round roots of the crown are weaker, with 32 N when the hand is closed. The wave washers under the three arms press the bearings together with 82 N each, and this alone uses 82 % of the limit there, all the time.

The firmware asks for less than the hand may hold at every opening, 46 N at most. So a grip for hours is inside our limit. At 150 mm this is just what the springs give alone, the motor adds nothing there. The first simple model of an arm allowed 80 N at 150 mm. The small pieces at the socket of the finger corrected it, and then the table of the firmware was changed.

The soft sleeve of a finger gets a lasting dent from a thin part: 2.5 MPa on a rod of 4 mm, 2 are allowed for hours. Turn the sleeve from time to time.

## The crown

The crown stands on its three columns, and its wall only rests on the body and can slide. So a push from the side bends the columns, and the stress is highest in their round roots under the flat top. Our first drawing had a sharp corner there. A sharp corner has no true stress in such a model, so its value was read 1 mm beside it and looked better than it was. Now each root has a radius of 4.5 mm, and the table has its true stress. With 100 N on one finger the roots use 101 % of our limit, with 50 N from the side 95 %, and with one finger alone at 150 mm 11.6 MPa across the layers, where 8 is our limit and 20 is yield.

## How far a fingertip gives way

0.95 mm at 50 N of grip on every finger (4 mm open), and 1.61 mm at 50 N from the side on one finger (150 mm open). This is the worst opening, 5 mm below the tip, all parts together. The air round the steel cores of the pivots is in it, other play is not. In the grip: arm with its steel cores 0.59, crown, body and foot 0.31 mm. From the side: crown, body and foot 0.98, arm with its steel cores 0.58 mm.

Most of it comes from the arm that bends, and from the crown that twists on its three columns. `mechanical/iris/fem_house.py seam` has a crown with a wall that cannot slide, it is about six times stiffer.

## What is not covered

- Crown and body only push on each other at the seam, and so do the five parts of an arm. That is calculated for every load. Friction at the seam is left out, so the three noses of the crown take the side force alone, and without their air. The wall gets only a small part of the screw force, too little to count on its friction.
- The epoxy fills the air and passes the pressure on, as if it were as hard as steel.
- The stress of the tight M6 of an arm has a column of its own. Added to the other loads it does not raise the values of the weakest places.
- These joints count as glued although they are only screwed: the ears of the Motor Plate on the body, the motor on three rings round its screws.
- The Robot Plate has its own model with the forces of this hand. It is clamped at its four M6.
- Left out: small screw holes in the model of the body, heat, wear, fatigue, a hit by a fast robot, bad prints.
- Screws, inserts, glue, bearings, springs and the sleeve are calculated by formula with the forces from the models. The limits for inserts are not measured. Pull some in a test print.
- Sharp corners and edges have no true stress in such a model. The table has the value beside them, the csv file has both.
- Within 7 mm of a side screw of the foot the plastic is squeezed between the screw and the robot plate. This is not judged.

## Two meshes

Every part is calculated with two meshes, and the finer one counts. The weakest places of arm, sector and crown have models of their own, with elements of 0.3 mm round the weakest points, of 0.7 mm in the round roots of the crown, and of 0.5 mm in the thin edge of a foot strip under its screw head. The table compares both meshes at the same point. Where the margin is below 1.2, the finer mesh raised the stress by at most 25 % and lowered it by at most 6 %. Places with more reserve can differ more. The forces in the other joints of an arm come from its plain model. Both meshes of it give the same used share of the limit within 1 %.

The finger socket needs more than small elements. The steel presses on the last half millimetre under the rim and at the corners of the hexagon, and one force on a whole flat spreads that out. So the head of the arm is a model of its own. Its joint has 276 pieces and elements of 0.3 mm in the coarser mesh, and 348 pieces and 0.17 mm at the hardest corners in the one that counts. A corner without a radius has no true stress in such a model. The value is read 1 mm beside it, and right in the corner it is higher.

The round roots of the crown change most. In the CAD they are rows of flat rings, with a small kink of 15 degrees between two of them. Elements of 0.3 mm show these kinks: with one finger alone at 150 mm the stress is 12.6 MPa at a kink and 9.8 beside it. The mesh that counts here gives 11.6, between both, as in a true round.

| Part | Stress | Load case | Coarser mesh | Used here | Difference | Unknowns |
|---|---|---|---|---|---|---|
| Arm | along the layers | one_finger_limit | 37.3 MPa | 38.7 MPa | +4 % | 230,103 |
| Body | along the layers | foot_tightened_held | 16.2 MPa | 16.4 MPa | +1 % | 95,664 |
| Crown | across the layers | one_finger_limit | 10.6 MPa | 11.6 MPa | +10 % | 211,542 |
| Body | across the layers | screws_tight | 7.12 MPa | 6.98 MPa | -2 % | 200,898 |
| Sector, teeth | along the layers | one_finger_100N | 20.4 MPa | 20.8 MPa | +2 % | 132,939 |
| Sector | across the layers | one_finger_limit | 10.1 MPa | 10.1 MPa | +0 % | 177,693 |
| Crown | along the layers | screws_tight | 10.8 MPa | 11.7 MPa | +9 % | 181,332 |
| Arm | across the layers | one_finger_limit | 8.41 MPa | 8.97 MPa | +7 % | 186,462 |
| Foot Strips | von Mises | one_finger_limit | 66.7 MPa | 68 MPa | +2 % | 188,271 |
| Sector | along the layers | one_finger_limit | 11.3 MPa | 11.7 MPa | +3 % | 186,462 |
| Steel core of the finger | von Mises | one_finger_limit | 70.5 MPa | 70.3 MPa | -0 % | 186,462 |
| Robot Plate | von Mises | one_finger_limit | 59.7 MPa | 64.2 MPa | +8 % | 82,488 |
| Steel core of the pivot | von Mises | one_finger_limit | 54.4 MPa | 54.3 MPa | -0 % | 186,462 |

## Pictures

![Arm of a finger that is blocked alone](iris_one_finger_arm.jpg)
![Crown from below, one finger is blocked alone](iris_one_finger_crown.jpg)
![Body, one finger is blocked alone](iris_one_finger_body.jpg)
![Teeth of a sector, full torque on one finger](iris_one_finger_teeth.jpg)
![Arm and sector, grip for hours](iris_grip_held_arm.jpg)
![Crown from below, slowly into the open stops](iris_stop_slow_crown.jpg)
![Body with the screws of the crown tight](iris_tight_body.jpg)

## Table

The five parts with the smallest margin of every load case. Margin = allowed divided by calculated, above 1 is inside our limit. All parts: [iris.csv](iris.csv).

| Load case | Part | Stress | Calculated | Allowed | Margin |
|---|---|---|---|---|---|
| grip_limit | Arm | along the layers | 12.3 MPa | 16 MPa | 1.30 |
| grip_limit | Finger Sleeve | pressure on the part | 2.48 MPa | 4 MPa | 1.62 |
| grip_limit | Crown | across the layers | 4.64 MPa | 8 MPa | 1.73 |
| grip_limit | Sector | across the layers | 4.18 MPa | 8 MPa | 1.91 |
| grip_limit | Body | across the layers | 2.62 MPa | 8 MPa | 3.05 |
| grip_full | Arm | along the layers | 16.5 MPa | 16 MPa | 0.97 |
| grip_full | Finger Sleeve | pressure on the part | 3.35 MPa | 4 MPa | 1.19 |
| grip_full | Crown | across the layers | 5.62 MPa | 8 MPa | 1.42 |
| grip_full | Sector | across the layers | 4.58 MPa | 8 MPa | 1.75 |
| grip_full | Sector, teeth | along the layers | 8.23 MPa | 16 MPa | 1.94 |
| grip_held | Finger Sleeve | pressure on the part | 2.48 MPa | 2 MPa | 0.81 |
| grip_held | Arm | along the layers | 9.39 MPa | 10 MPa | 1.06 |
| grip_held | Crown | across the layers | 4.63 MPa | 5 MPa | 1.08 |
| grip_held | Sector | across the layers | 3.27 MPa | 5 MPa | 1.53 |
| grip_held | Body | across the layers | 2.62 MPa | 5 MPa | 1.91 |
| springs_held | Spring on a pivot | bending of the wire | 1195 MPa | 1407 MPa | 1.18 |
| springs_held | Crown | across the layers | 4.09 MPa | 5 MPa | 1.22 |
| springs_held | Body | across the layers | 2.38 MPa | 5 MPa | 2.10 |
| springs_held | Sector, teeth | along the layers | 3.95 MPa | 10 MPa | 2.53 |
| springs_held | Slot for the leg of a spring | pressure | 3.44 MPa | 10 MPa | 2.91 |
| inside_grip | Crown | across the layers | 4.46 MPa | 8 MPa | 1.79 |
| inside_grip | Body | across the layers | 2.85 MPa | 8 MPa | 2.81 |
| inside_grip | Sector, teeth | along the layers | 5.47 MPa | 16 MPa | 2.93 |
| inside_grip | Sector | across the layers | 2.42 MPa | 8 MPa | 3.30 |
| inside_grip | Arm | along the layers | 4.75 MPa | 16 MPa | 3.37 |
| one_finger_100N | Arm | along the layers | 27.5 MPa | 16 MPa | 0.58 |
| one_finger_100N | Sector, teeth | along the layers | 20.8 MPa | 16 MPa | 0.77 |
| one_finger_100N | Crown | across the layers | 8.05 MPa | 8 MPa | 0.99 |
| one_finger_100N | Three ribs between arm and sector | pressure on their sides | 14.8 MPa | 16 MPa | 1.08 |
| one_finger_100N | Glue round the steel core of a finger | pressure | 14 MPa | 16 MPa | 1.14 |
| one_finger_limit | Arm | along the layers | 38.7 MPa | 16 MPa | 0.41 |
| one_finger_limit | Crown | across the layers | 11.6 MPa | 8 MPa | 0.69 |
| one_finger_limit | Sector | across the layers | 10.1 MPa | 8 MPa | 0.79 |
| one_finger_limit | Round noses of the crown | pressure on their sides | 18.3 MPa | 16 MPa | 0.87 |
| one_finger_limit | Body | across the layers | 8.96 MPa | 8 MPa | 0.89 |
| one_finger_full | Arm | along the layers | 52.5 MPa | 40 MPa | 0.76 |
| one_finger_full | Crown | across the layers | 15.6 MPa | 20 MPa | 1.28 |
| one_finger_full | Sector, teeth | along the layers | 27.8 MPa | 40 MPa | 1.44 |
| one_finger_full | Glue round the steel core of a finger | pressure | 25.7 MPa | 40 MPa | 1.56 |
| one_finger_full | Sector | across the layers | 12.5 MPa | 20 MPa | 1.60 |
| side_50N | Crown | across the layers | 7.53 MPa | 8 MPa | 1.06 |
| side_50N | Arm | along the layers | 14.7 MPa | 16 MPa | 1.09 |
| side_50N | Sector, teeth | along the layers | 14.4 MPa | 16 MPa | 1.11 |
| side_50N | Sector | across the layers | 4.86 MPa | 8 MPa | 1.65 |
| side_50N | Round noses of the crown | pressure on their sides | 9.3 MPa | 16 MPa | 1.72 |
| side_100N | Arm | along the layers | 30.7 MPa | 40 MPa | 1.30 |
| side_100N | Sector, teeth | along the layers | 25.6 MPa | 40 MPa | 1.56 |
| side_100N | Crown | across the layers | 11.6 MPa | 20 MPa | 1.72 |
| side_100N | Round noses of the crown | pressure on their sides | 17.8 MPa | 40 MPa | 2.25 |
| side_100N | Body | across the layers | 8.71 MPa | 20 MPa | 2.30 |
| table_100N | Crown | across the layers | 6.1 MPa | 8 MPa | 1.31 |
| table_100N | Sector | across the layers | 4.56 MPa | 8 MPa | 1.76 |
| table_100N | Body | across the layers | 4.08 MPa | 8 MPa | 1.96 |
| table_100N | Round noses of the crown | pressure on their sides | 7.3 MPa | 16 MPa | 2.19 |
| table_100N | Arm | across the layers | 2.07 MPa | 8 MPa | 3.86 |
| robot_1kg | Arm | along the layers | 16.5 MPa | 16 MPa | 0.97 |
| robot_1kg | Finger Sleeve | pressure on the part | 3.35 MPa | 4 MPa | 1.20 |
| robot_1kg | Crown | across the layers | 5.79 MPa | 8 MPa | 1.38 |
| robot_1kg | Sector | across the layers | 4.57 MPa | 8 MPa | 1.75 |
| robot_1kg | Sector, teeth | along the layers | 8.21 MPa | 16 MPa | 1.95 |
| stop_slow | Crown | across the layers | 9.51 MPa | 8 MPa | 0.84 |
| stop_slow | Sector, teeth | along the layers | 18.9 MPa | 16 MPa | 0.85 |
| stop_slow | Sector | along the layers | 9.05 MPa | 16 MPa | 1.77 |
| stop_slow | Glue between hub and pinion | mean shear | 2.38 MPa | 5 MPa | 2.10 |
| stop_slow | M2.5 in the hub | shear | 120 N | 300 N | 2.50 |
| stop_limit | Crown | across the layers | 18.8 MPa | 20 MPa | 1.07 |
| stop_limit | Sector, teeth | along the layers | 36.5 MPa | 40 MPa | 1.10 |
| stop_limit | Glue between hub and pinion | mean shear | 4.59 MPa | 10 MPa | 2.18 |
| stop_limit | Sector | along the layers | 17.5 MPa | 40 MPa | 2.29 |
| stop_limit | M2.5 in the hub | shear | 232 N | 600 N | 2.59 |
| stop_fast | Crown | across the layers | 37.8 MPa | 20 MPa | 0.53 |
| stop_fast | Sector, teeth | along the layers | 72.7 MPa | 40 MPa | 0.55 |
| stop_fast | Glue between hub and pinion | mean shear | 9.14 MPa | 10 MPa | 1.09 |
| stop_fast | Sector | along the layers | 34.8 MPa | 40 MPa | 1.15 |
| stop_fast | M2.5 in the hub | shear | 462 N | 600 N | 1.30 |
| snap_shut | Arm | along the layers | 33.5 MPa | 40 MPa | 1.19 |
| snap_shut | Sector, teeth | along the layers | 26.8 MPa | 40 MPa | 1.49 |
| snap_shut | Crown | across the layers | 10.7 MPa | 20 MPa | 1.86 |
| snap_shut | Three ribs between arm and sector | pressure on their sides | 18.8 MPa | 40 MPa | 2.12 |
| snap_shut | Glue round the steel core of a finger | pressure | 17.3 MPa | 40 MPa | 2.31 |
| motor_7Nm | Crown | across the layers | 13.2 MPa | 20 MPa | 1.52 |
| motor_7Nm | Sector, teeth | along the layers | 25.9 MPa | 40 MPa | 1.55 |
| motor_7Nm | Glue between hub and pinion | mean shear | 3.25 MPa | 10 MPa | 3.07 |
| motor_7Nm | Sector | along the layers | 12.4 MPa | 40 MPa | 3.23 |
| motor_7Nm | M2.5 in the hub | shear | 164 N | 600 N | 3.65 |
| motor_7Nm_grip | Arm | along the layers | 78.9 MPa | 40 MPa | 0.51 |
| motor_7Nm_grip | Glue round the steel core of a finger | pressure | 32.2 MPa | 40 MPa | 1.24 |
| motor_7Nm_grip | Sector | across the layers | 15.8 MPa | 20 MPa | 1.27 |
| motor_7Nm_grip | Body | across the layers | 14.8 MPa | 20 MPa | 1.36 |
| motor_7Nm_grip | Crown | along the layers | 28.3 MPa | 40 MPa | 1.41 |
| motor_7Nm_one_finger | Arm | along the layers | 241 MPa | 40 MPa | 0.17 |
| motor_7Nm_one_finger | Crown | across the layers | 75.5 MPa | 20 MPa | 0.26 |
| motor_7Nm_one_finger | Body | across the layers | 62.2 MPa | 20 MPa | 0.32 |
| motor_7Nm_one_finger | Round noses of the crown | pressure on their sides | 112 MPa | 40 MPa | 0.36 |
| motor_7Nm_one_finger | Glue round the steel core of a finger | pressure | 97.5 MPa | 40 MPa | 0.41 |
| screws_tight | M3 inserts of the Motor Plate, 0.3 N m | pull | 500 N | 250 N | 0.50 |
| screws_tight | Crown under the heads of its M4, 0.5 N m | pressure | 18.2 MPa | 10 MPa | 0.55 |
| screws_tight | Body | across the layers | 6.98 MPa | 5 MPa | 0.72 |
| screws_tight | Crown | along the layers | 11.7 MPa | 10 MPa | 0.85 |
| screws_tight | Ring under a column of the crown, M4 0.5 N m | pressure | 11.3 MPa | 10 MPa | 0.88 |
| screws_tight | M4 inserts of the crown, 0.5 N m | pull | 625 N | 639 N | 1.02 |
| screws_tight | M2.5 x 8 in the motor ring, 0.25 N m | shear of the thread | 73.8 MPa | 75 MPa | 1.02 |
| screws_tight | Arm | along the layers | 8.27 MPa | 10 MPa | 1.21 |
| screws_tight | Sector | across the layers | 3.98 MPa | 5 MPa | 1.26 |
| screws_tight | Arm under the steel core of the finger, M6 0.5 N m | pressure | 7.95 MPa | 10 MPa | 1.26 |
| screws_tight | Arm and sector under the heads of the M6, 0.5 N m | pressure | 5.28 MPa | 10 MPa | 1.89 |
| screws_tight | Steel core of the finger | von Mises | 9.53 MPa | 110 MPa | 11.54 |
| crown_joint_50N | Body | across the layers | 9.15 MPa | 8 MPa | 0.87 |
| crown_joint_50N | Crown | along the layers | 14.5 MPa | 16 MPa | 1.11 |
| crown_joint_50N | Ring under a column of the crown | pressure | 13.2 MPa | 16 MPa | 1.21 |
| crown_joint_100N | Body | across the layers | 12.2 MPa | 20 MPa | 1.64 |
| crown_joint_100N | Crown | along the layers | 23 MPa | 40 MPa | 1.74 |
| crown_joint_100N | Ring under a column of the crown | pressure | 21.7 MPa | 40 MPa | 1.85 |
| foot_tightened | Body | along the layers | 23.9 MPa | 16 MPa | 0.67 |
| foot_tightened_held | Body | along the layers | 16.4 MPa | 10 MPa | 0.61 |

- grip_limit: all three fingers on a round part, the most that the firmware gives, 24 to 59 N each
- grip_full: all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each
- grip_held: all three fingers on a part for hours, 24 to 46 N each
- springs_held: only the springs, all the time
- inside_grip: part held from inside, the fingers push outward, 15 to 18 N each
- one_finger_100N: 100 N at the tip of one finger, the other two touch nothing
- one_finger_limit: one finger alone is blocked and gets the motor and all three springs, 72 to 178 N
- one_finger_full: the same with the torque that nothing may pass, 132 to 238 N (accident)
- side_50N: 50 N at one fingertip from any side, from above and from below
- side_100N: 100 N at one fingertip from any side, from above and from below (accident)
- table_100N: 100 N presses the hand onto the table, on all three tips or on one
- robot_1kg: the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows
- stop_slow: into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each
- stop_limit: into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident)
- stop_fast: into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident)
- snap_shut: the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident)
- motor_7Nm: 7 N m of the motor against the open stops (accident)
- motor_7Nm_grip: 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident)
- motor_7Nm_one_finger: 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident)
- screws_tight: all screws tight, as the build guide says, nothing else pushes
- crown_joint_50N: the three M4 of the crown tight with 625 N each, and 50 N at one fingertip from any side
- crown_joint_100N: the three M4 of the crown tight with 625 N each, and 100 N at one fingertip from any side
- foot_tightened: a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day
- foot_tightened_held: the same after weeks: the plastic has crept to half of its stiffness

Accident cases (one_finger_full, side_100N, stop_limit, stop_fast, snap_shut, motor_7Nm, motor_7Nm_grip, motor_7Nm_one_finger, crown_joint_100N) are compared with yield, all others with our own limits. Screws, inserts and glue get twice our normal limit there.

## Checked by hand

| What | By hand | Model |
|---|---|---|
| 50 N outward at the tip of the front finger, 80 mm open: the foot must hold the hand with the same force. The seats of the small bearings are made of flat pieces in the model, so their push points 1 % up or down | -42.1, -26.9, 0 N | -42.1, -26.9, -1.5 N |
| Grip with 0.85 N m at 80 mm: the three arms together must need this torque, less 5 % that the gears lose and the friction of the seals | 0.95 x 0.85 - 3 x 0.0064 = 0.788 N m | 0.790 N m |
| One tooth with 100 N at its tip, formula of Lewis: F / (width x module x form), thinner by 0.3 mm for the play | 100 / (14.7 x 1.5 x 0.302) = 15 MPa without the notch at the root | 21.8 MPa with the notch. 15.7 MPa where a tooth carries alone in a good gear |
| 50 N at a fingertip: force at the small bearing, without the part that comes from the teeth. 50 N x 68.0 mm / 37.4 mm between the bearings | 90.9 N | 90.9 N |
| Column of the crown, screw tight with 625 N, all of it on a ring of 66 mm2 | 625 / 66.3 = 9.4 MPa | 7.8 MPa mean and 11.3 at the worst of 24 pieces. The web and the wall beside the column take 106 N |
