# Strength of OLGA Rail

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress more than 1 mm away from sharp edges. Above 1 is inside our limit. Accidents are compared with the yield point, where the part bends for good. All rows are in [rail.csv](rail.csv). A push such as 0/50/0 N there means: outward, toward the shell of this finger, up. Make them again with `python dev/simulation/fea/olga/rail.py`.

Nothing breaks in normal use. Smallest margins: grip 100 N 1.5, grip 70 N for hours 0.9, 50 N from the side 1.3, 100 N on one finger alone 1.5, 100 N from the side against yield 1.3. The next sections show the places that need care.

## The closed stop

With 30 rpm and 2.4 N m a jaw without fingers hits the closed stop with 280 N, because the springs push too and the rubber is only 2.0 mm thick. That gives 20 MPa along the layers (16 allowed, 40 is yield) and 9.2 across (8 allowed, 20 is yield). Up to about 225 N the wall is inside our limit, that is 1.7 N m at 30 rpm. With 1.0 N m it is 176 N and 12 MPa. The open stop gets 158 N and is fine. Full speed gives 680 N at both ends and is above yield.

## The end walls that hold the springs

The springs pull with 55 N on each wall when the hand is wide open. The wall then sees 5.1 MPa across the layers and 8.7 along. For hours we allow 5 and 10. It is inside this limit up to an opening of about 135 mm. Warm plastic creeps faster. So do not let the hand wait wide open, and look at these walls now and then. At the weakest place a third mesh with elements of 0.5 mm gives the same value. For a next version we tried a wall that is 0.5 mm thicker behind the springs, 5.0 instead of 4.5 mm. It gives 4.9 MPa, only 3 % less. The thick spring itself is at our limit for the wire when the hand is wide open.

## Grip for hours

Both fingers on a part, force of each finger. Our limits for hours are lower, because printed plastic creeps. The springs pull on the end walls all the time, so a part of the limit is used before the hand grips.

| Open | Each spring pulls | The springs alone use | The firmware holds | With this grip | The grip itself may be |
|---|---|---|---|---|---|
| 0 mm | 22 N | 41 %, Front Shell | 62 N | 48 %, Hard Finger 80 | 130 N, Hard Finger 80 |
| 70 mm | 39 N | 72 %, Front Shell | 78 N | 71 %, Front Shell | 130 N, Hard Finger 80 |
| 100 mm | 46 N | 85 %, Front Shell | 80 N | 85 %, Front Shell | 130 N, Hard Finger 80 |
| 140 mm | 55 N | 103 %, Front Shell | 80 N | 102 %, Front Shell | 130 N, Hard Finger 80 |

The springs alone use 41 % of the limit in the end walls that hold them when the hand is closed, and 103 % when it is wide open. A grip adds less than 1 % there. So with a part of more than about 135 mm these walls are over our limit for hours, by up to 3 %, with any force. They stay far from the yield point of 20 MPa. The places that carry the grip itself have more room. The weakest of them is the printed finger of 80 mm, and it may hold 130 N for hours. The firmware asks for 80 N at most.

## One finger alone

With all that the torque limit allows (208 N) the jaw sees 151 MPa beside a screw of the rack, 130 allowed, 276 is yield. Up to about 175 N every part is inside its limit. This counts for the 62 mm finger, which uses 95 % of its own limit with 208 N. The 80 mm finger uses 100 %, and with it the jaw reaches its limit at about 160 N ([experiments](../../../experiments/rail/README.md)).

The motor can give 7 N m. On a part between both fingers nothing yields, but the jaw is close: 235 of 276 MPa. On one finger alone it would be 665 N: the jaw bends for good from about 370 N, the printed finger from about 500 N. So the torque limit in the firmware protects the hand and must be tested.

## The side screws of the foot

The wall has 0.2 mm of air to the robot plate. A tight screw closes it and bends the wall as long as the hand is mounted: 23 MPa along the layers on the first day (16 allowed), and 16 after the plastic has crept (10 allowed). It is far from yield, and most of the screw force goes straight into the robot plate.

## What gives way first from the side

The melted-in inserts behind the rails. 100 N from the side pull with 362 N on one insert. We guess that it holds 500 N for a short time, that would be about 135 N from the side. Close behind it is the lower round corner of the side window in the end wall. It is inside our limit up to about 65 N and yields at about 165 N, hand wide open.

## How far a fingertip gives way

0.21 mm at 50 N of grip, 1.1 mm at 50 N from the side, at the worst opening, 5 mm below the tip. All parts together, without play.

## What is not covered

- Contact is simple. These joints count as glued although they are only pressed:
  - rails on the shells over their whole length
  - ears of the motor plate on the shells, motor on three rings round its screws
  - the shells to each other in rings round the four long screws and the two lower dowels. The two upper dowels have 0.1 mm of air and carry nothing here
  - jaw to blocks and rack in rings round the screws
- The foot on the robot plate and one shell on the other can only push, never pull. That is calculated for every load.
- Left out: the pull of the tightened screws (only the side screws of the foot have a case), friction at the foot, soldered inserts, the small screw holes in the model of the whole body, heat, wear, fatigue, a hit by a fast robot.
- The deck is calculated until it lies on the springs. What a thumb pushes above 4 N goes into the springs.
- Screws, inserts and glue are calculated by formula with forces from the model. The limits for inserts in plastic (250 N for hours, 500 N short) are not measured. A rail screw with 0.3 N m pulls with about 500 N on its insert. That is more than any load of the hand, and as much as we guess an insert can hold. Pull some in a test print, and tighten one until it gives way.
- Sharp corners and edges have no true stress in such a model. The table has the value beside them, the csv file has both.
- The thin edge of a foot strip under the screw head is not judged. It is squeezed there and may yield a little.
- Every part is calculated with two meshes, and the finer one counts. The weakest places of the two shells have models of their own, with elements of 0.7 to 1.4 mm. Where the margin is below 1.3, the finer mesh raised the stress by at most 18 % and lowered it by at most 16 %. Places with more reserve can differ more, see the column other_mesh_percent.
- The foot strips are glued to their pockets over 0.2 mm. The model joins them stiffly over this gap.

## Pictures

![Body, 100 N from the side](rail_side_100N_body.jpg)
![Jaw, 100 N from the side](rail_side_100N_jaw.jpg)
![Jaw, grip 100 N](rail_grip_100N_jaw.jpg)
![Finger alone](rail_one_finger_limit_finger62.jpg)
![Closed end wall, full speed](rail_stop_fast_closed.jpg)
![End wall, springs for hours](rail_springs_held_end_wall.jpg)

## Table

The five parts with the smallest margin of every load case. Margin = allowed divided by calculated, above 1 is inside our limit. All parts: [rail.csv](rail.csv).

| Load case | Part | Stress | Calculated | Allowed | Margin |
|---|---|---|---|---|---|
| grip_100N | Front Shell | across the layers | 5.09 MPa | 8 MPa | 1.57 |
| grip_100N | Back Shell | across the layers | 5 MPa | 8 MPa | 1.60 |
| grip_100N | Jaw | von Mises | 70.9 MPa | 130 MPa | 1.83 |
| grip_100N | Hard Finger 80 | along the layers | 7.67 MPa | 16 MPa | 2.09 |
| grip_100N | Hard Finger 62 | along the layers | 7.26 MPa | 16 MPa | 2.20 |
| grip_70N_held | Front Shell | across the layers | 5.09 MPa | 5 MPa | 0.98 |
| grip_70N_held | Back Shell | across the layers | 5 MPa | 5 MPa | 1.00 |
| grip_70N_held | Hard Finger 80 | along the layers | 5.37 MPa | 10 MPa | 1.86 |
| grip_70N_held | Hard Finger 62 | along the layers | 5.08 MPa | 10 MPa | 1.97 |
| grip_70N_held | Jaw | von Mises | 48.6 MPa | 130 MPa | 2.68 |
| springs_held | Front Shell | across the layers | 5.11 MPa | 5 MPa | 0.98 |
| springs_held | Back Shell | across the layers | 5.01 MPa | 5 MPa | 1.00 |
| springs_held | Spring K44, the thick one | shear | 697 MPa | 700 MPa | 1.00 |
| springs_held | Spring K17, the thin one | shear | 608 MPa | 700 MPa | 1.15 |
| springs_held | M3 of the Motor Plate in the slots | shear | 25.7 N | 200 N | 7.79 |
| one_finger_100N | Front Shell | across the layers | 5.11 MPa | 8 MPa | 1.57 |
| one_finger_100N | Back Shell | across the layers | 5.01 MPa | 8 MPa | 1.60 |
| one_finger_100N | Jaw | von Mises | 70.9 MPa | 130 MPa | 1.83 |
| one_finger_100N | Hard Finger 80 | along the layers | 7.67 MPa | 16 MPa | 2.09 |
| one_finger_100N | Hard Finger 62 | along the layers | 7.26 MPa | 16 MPa | 2.20 |
| one_finger_limit | Jaw | von Mises | 151 MPa | 130 MPa | 0.86 |
| one_finger_limit | Hard Finger 80 | along the layers | 15.9 MPa | 16 MPa | 1.00 |
| one_finger_limit | Hard Finger 62 | along the layers | 15.1 MPa | 16 MPa | 1.06 |
| one_finger_limit | Front Shell | across the layers | 5.96 MPa | 8 MPa | 1.34 |
| one_finger_limit | M3 between rack and jaw | shear | 435 N | 600 N | 1.38 |
| side_50N | Back Shell | across the layers | 6.08 MPa | 8 MPa | 1.32 |
| side_50N | Front Shell | across the layers | 6.04 MPa | 8 MPa | 1.33 |
| side_50N | M3 inserts behind the rails | pull | 187 N | 250 N | 1.34 |
| side_50N | Motor Plate | von Mises | 36.7 MPa | 90 MPa | 2.45 |
| side_50N | Jaw | von Mises | 48.3 MPa | 130 MPa | 2.69 |
| side_100N | M3 inserts behind the rails | pull | 362 N | 500 N | 1.38 |
| side_100N | Back Shell | across the layers | 12.1 MPa | 20 MPa | 1.65 |
| side_100N | Front Shell | across the layers | 11.9 MPa | 20 MPa | 1.67 |
| side_100N | Motor Plate | von Mises | 71.7 MPa | 193 MPa | 2.69 |
| side_100N | Blocks MGN9C | percent of the static load | 36.2 % | 100 % | 2.76 |
| side_50N_finger80 | M3 inserts behind the rails | pull | 228 N | 250 N | 1.10 |
| side_50N_finger80 | Back Shell | across the layers | 7.09 MPa | 8 MPa | 1.13 |
| side_50N_finger80 | Front Shell | across the layers | 7.04 MPa | 8 MPa | 1.14 |
| side_50N_finger80 | Motor Plate | von Mises | 42.5 MPa | 90 MPa | 2.12 |
| side_50N_finger80 | Blocks MGN9C | percent of the static load | 23 % | 50 % | 2.18 |
| grip_100N_finger80 | Front Shell | across the layers | 5.08 MPa | 8 MPa | 1.57 |
| grip_100N_finger80 | Back Shell | across the layers | 5 MPa | 8 MPa | 1.60 |
| grip_100N_finger80 | Jaw | von Mises | 81.1 MPa | 130 MPa | 1.60 |
| grip_100N_finger80 | Hard Finger 80 | along the layers | 7.67 MPa | 16 MPa | 2.09 |
| grip_100N_finger80 | M3 between rack and jaw | shear | 282 N | 600 N | 2.13 |
| table_100N | Front Shell | across the layers | 5.12 MPa | 8 MPa | 1.56 |
| table_100N | M3 inserts behind the rails | pull | 159 N | 250 N | 1.57 |
| table_100N | Back Shell | across the layers | 5.02 MPa | 8 MPa | 1.59 |
| table_100N | Hard Finger 80 | along the layers | 6.55 MPa | 16 MPa | 2.44 |
| table_100N | Hard Finger 62 | along the layers | 6.27 MPa | 16 MPa | 2.55 |
| stop_slow | Front Shell | along the layers | 19.9 MPa | 16 MPa | 0.80 |
| stop_slow | Back Shell | along the layers | 20.1 MPa | 16 MPa | 0.80 |
| stop_slow | M3 of the Motor Plate in the slots | shear | 121 N | 200 N | 1.65 |
| stop_slow | Glue between hub and gear | mean shear | 3 MPa | 5 MPa | 1.67 |
| stop_slow | M2.5 in the hub | shear | 153 N | 300 N | 1.96 |
| motor_7Nm | Back Shell | along the layers | 21.7 MPa | 40 MPa | 1.85 |
| motor_7Nm | Front Shell | along the layers | 21.5 MPa | 40 MPa | 1.86 |
| motor_7Nm | M3 of the Motor Plate in the slots | shear | 130 N | 400 N | 3.08 |
| motor_7Nm | Glue between hub and gear | mean shear | 3.22 MPa | 10 MPa | 3.11 |
| motor_7Nm | M2.5 in the hub | shear | 164 N | 600 N | 3.65 |
| motor_7Nm_grip | Jaw | von Mises | 235 MPa | 276 MPa | 1.17 |
| motor_7Nm_grip | Hard Finger 80 | along the layers | 25.5 MPa | 40 MPa | 1.57 |
| motor_7Nm_grip | Hard Finger 62 | along the layers | 24.1 MPa | 40 MPa | 1.66 |
| motor_7Nm_grip | M3 between rack and jaw | shear | 695 N | 1.2e+03 N | 1.73 |
| motor_7Nm_grip | M3 of the Motor Plate in the slots | shear | 184 N | 400 N | 2.18 |
| motor_7Nm_one_finger | Jaw | von Mises | 479 MPa | 276 MPa | 0.58 |
| motor_7Nm_one_finger | Hard Finger 80 | along the layers | 51 MPa | 40 MPa | 0.78 |
| motor_7Nm_one_finger | Hard Finger 62 | along the layers | 48.2 MPa | 40 MPa | 0.83 |
| motor_7Nm_one_finger | M3 between rack and jaw | shear | 1.41e+03 N | 1.2e+03 N | 0.85 |
| motor_7Nm_one_finger | Glue of a Foot Strip | shear | 11.1 MPa | 10 MPa | 0.90 |
| stop_fast | Front Shell | across the layers | 27.8 MPa | 20 MPa | 0.72 |
| stop_fast | Back Shell | across the layers | 27.4 MPa | 20 MPa | 0.73 |
| stop_fast | Glue between hub and gear | mean shear | 8.51 MPa | 10 MPa | 1.18 |
| stop_fast | M3 of the Motor Plate in the slots | shear | 306 N | 400 N | 1.31 |
| stop_fast | M2.5 in the hub | shear | 434 N | 600 N | 1.38 |
| deck | Deck | von Mises | 110 MPa | 90 MPa | 0.82 |
| lip | Front Shell | across the layers | 7.81 MPa | 8 MPa | 1.02 |
| foot_tightened | Front Shell | along the layers | 22.5 MPa | 16 MPa | 0.71 |
| foot_tightened | Back Shell | along the layers | 22.7 MPa | 16 MPa | 0.71 |
| foot_tightened_held | Front Shell | along the layers | 15.9 MPa | 10 MPa | 0.63 |
| foot_tightened_held | Back Shell | along the layers | 15.9 MPa | 10 MPa | 0.63 |
| spring_seats | Nose | across the layers | 2.06 MPa | 5 MPa | 2.42 |
| spring_seats | Spring Plug | across the layers | 1.43 MPa | 5 MPa | 3.50 |

Accident cases (side_100N, motor_7Nm, motor_7Nm_grip, motor_7Nm_one_finger, stop_fast) are compared with yield, all others with our own limits. Screws, inserts and glue get twice our normal limit there.

## Checked by hand

| What | By hand | Model |
|---|---|---|
| Deck as a beam on two ends, 50 N in the middle, not touching the springs: bend = F L^3 / (48 E I) | 50 x 151^3 / (48 x 69000 x 8.04) = 6.49 mm | 6.22 mm |
| Tongue of the Deck as a beam held at one end, bent by 0.45 mm: F = 3 E I d / L^3 | 3 x 69000 x 1.00 x 0.45 / 32^3 = 2.84 N, stress 6 F L / (b t^2) = 91 MPa | 2.81 N, 110 MPa |
| Balance of the hand, 50 N to the front at the right fingertip: the foot must hold the same force | 0, -50, 0 N | 0.0, -50.0, -0.0 N |
| Side screws, same load: moment 50 N x height, held by the screws 24 mm apart on both sides | 50 x 158 / 24 / 2 = 165 N | 170 N at the worst screw, more at the open end, because the push is 70 mm beside the middle |
| Jaw as a beam where the wall beside the rack meets the wide part, 100 N at the fingertip | bending 16 + sideways 17 + pull 1 = 35 MPa without the corner and the screw hole | 71 MPa beside the hole in the corner, so the corner doubles it |
| Glue of the gear, 2.43 N m: shear = T / (2 pi r^2 L) | 2430 / 2069 = 1.17 MPa | 1.18 MPa mean, up to 4.87 MPa at the ring next to the motor |
