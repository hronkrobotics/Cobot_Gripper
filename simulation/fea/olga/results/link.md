# Strength of OLGA Link

> **Status: not built, not tested.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress more than 1 mm away from sharp edges. Above 1 is inside our limit. Accidents are compared with the yield point, where the part bends for good. All 340 rows are in [link.csv](link.csv), the largest value of every part in every case.

**Nothing breaks in normal use, but several printed parts are above our own limit.** Smallest margins: grip 100 N 0.8, grip 70 N for hours 0.5, 50 N from the side 0.7, 100 N on one finger alone 0.5, 100 N from the side against yield 1.2.

- **The spring shelf of the inner arm is the weak place.** The spring pushes all the time, also when the hand rests. In the corner where the shelf meets the front wall the plastic sees 17 MPa along the layers (allowed for a long time: 10) and 9 MPa across (allowed: 5). The place is only about 3 mm large and 2 mm from the edge it is still 14 MPa. It will not break at once. It can creep or crack after weeks. It decides the margin for the grip of 70 N held.
- **One finger alone** pulls hard at the back shell, in the corner where the lug of the motor plate meets the side wall: 31 MPa at 100 N, 25 MPa 2 mm from the edge, 16 allowed. Up to about 50 N for a short time and 30 N for hours it stays near the limit. If one finger ever gets all that the torque limit allows, 180 to 210 N, it is 57 MPa, and 44 MPa 2 mm from the edge. The plastic bends for good at 40.
- **A locked spring** pulls at two small lugs of the post, 20 MPa across the layers and 13 MPa 2 mm from the edge. This plastic breaks at 20 to 25. Keep the cable tie on and your eyes protected.
- **Full speed into the end of a groove** is above yield at the same lugs of the back shell: 68 MPa, 34 MPa 2 mm from the edge, yield is 40. The motor program must stay away from the ends.

**What yields first when the load grows** (straight line, so only a guide): from the side the front shell at about 125 N, one finger alone the back shell at about 125 N, both fingers together the steel sleeves of the lever plate at about 220 N. The hand never grips harder than 100 N.

**How far the fingertip gives way:** 1.16 mm at 50 N of grip, 1.53 mm at 50 N from the side, at the worst opening. All parts together, without play.

## What is not covered

- Contact is simple. These joints count as glued although they are only pressed:
  - posts of the front shell in their sockets, and the ring round each shoulder screw
  - motor plate on its three rings, motor on its three rings
  - outer rings of the 688 bearings in their seats, steel sleeves and pins in the arms
  - foot strips in their pockets (they are glued in the real hand, too)
- The foot on the robot plate and the front shell on the back shell can only push, never pull. That is calculated for every load.
- Left out: the small lip between the shells, the rear door as a stiffener, the pull of the tightened screws, friction at the four M4 screws, soldered inserts, heat, wear, fatigue, a hit by a fast robot.
- Sharp corners and edges have no true stress in such a model. The table has the value beside them, the csv file has both.
- Print quality. Values across the layers depend on it most.
- In thin places the finer mesh still gave more stress than the coarse one: 12 to 32 % at the spring shelf, about 30 % at the back shell, up to 66 % at the foot, 40 to 52 % at the spring tube (last columns of the csv file). A third, finer mesh was not calculated. Read those margins as "about".

## Pictures

![Back shell](link_1_one_finger_back_shell.jpg)
![Front shell at the foot](link_2_one_finger_foot.jpg)
![Inner arm](link_3_side_inner_arm.jpg)
![Outer arm](link_4_side_outer_arm.jpg)
![Front shell at the bearings](link_5_grip_front_shell.jpg)
![Lever plate](link_6_one_finger_lever.jpg)

## Table

The five parts with the smallest margin in every case, without those above 10. Accidents (side_100N, stop_fast, motor_7Nm, one_finger_cap) are compared with yield.

| Load case | Part | Stress | Calculated | Allowed | Margin |
|---|---|---|---|---|---|
| grip_100N | Inner Arm | across the layers | 9.3 MPa | 8.0 MPa | 0.86 |
| grip_100N | Sleeves | von Mises | 85.6 MPa | 110 MPa | 1.29 |
| grip_100N | Outer Arm | along the layers | 11.7 MPa | 16 MPa | 1.36 |
| grip_100N | Knuckle Seat | along the layers | 8.8 MPa | 16 MPa | 1.82 |
| grip_100N | Back Shell | across the layers | 4.1 MPa | 8.0 MPa | 1.95 |
| grip_70N_held | Inner Arm | across the layers | 9.1 MPa | 5.0 MPa | 0.55 |
| grip_70N_held | Outer Arm | along the layers | 7.7 MPa | 10 MPa | 1.30 |
| grip_70N_held | Knuckle Seat | along the layers | 6.5 MPa | 10 MPa | 1.53 |
| grip_70N_held | Back Shell | along the layers | 6.0 MPa | 10 MPa | 1.66 |
| grip_70N_held | Hard Finger 80 | along the layers | 5.4 MPa | 10 MPa | 1.85 |
| springs_held | Inner Arm | across the layers | 8.9 MPa | 5.0 MPa | 0.56 |
| springs_held | Spring 9657K517 | shear | 767 MPa | 874 MPa | 1.13 |
| springs_held | Back Shell | across the layers | 4.1 MPa | 5.0 MPa | 1.22 |
| springs_held | Outer Arm | across the layers | 4.1 MPa | 5.0 MPa | 1.23 |
| springs_held | Sleeves | von Mises | 44.3 MPa | 110 MPa | 2.48 |
| one_finger_100N | Back Shell | along the layers | 31.1 MPa | 16 MPa | 0.51 |
| one_finger_100N | Front Shell | across the layers | 9.9 MPa | 8.0 MPa | 0.81 |
| one_finger_100N | Inner Arm | across the layers | 9.3 MPa | 8.0 MPa | 0.86 |
| one_finger_100N | M4 x 10 at the side of the foot | bending | 546 MPa | 600 MPa | 1.10 |
| one_finger_100N | Sleeves | von Mises | 85.6 MPa | 110 MPa | 1.29 |
| side_50N | Inner Arm | along the layers | 21.3 MPa | 16 MPa | 0.75 |
| side_50N | Outer Arm | along the layers | 17.4 MPa | 16 MPa | 0.92 |
| side_50N | Front Shell | across the layers | 8.6 MPa | 8.0 MPa | 0.93 |
| side_50N | Back Shell | along the layers | 16.0 MPa | 16 MPa | 1.00 |
| side_50N | Sleeves | von Mises | 93.7 MPa | 110 MPa | 1.17 |
| side_100N | Front Shell | across the layers | 16.0 MPa | 20 MPa | 1.25 |
| side_100N | Outer Arm | along the layers | 31.1 MPa | 40 MPa | 1.29 |
| side_100N | Back Shell | along the layers | 28.6 MPa | 40 MPa | 1.40 |
| side_100N | Inner Arm | along the layers | 27.5 MPa | 40 MPa | 1.45 |
| side_100N | Sleeves | von Mises | 150 MPa | 235 MPa | 1.56 |
| grip_70N_side_50N | Inner Arm | along the layers | 22.2 MPa | 16 MPa | 0.72 |
| grip_70N_side_50N | Outer Arm | along the layers | 20.6 MPa | 16 MPa | 0.78 |
| grip_70N_side_50N | Back Shell | along the layers | 14.1 MPa | 16 MPa | 1.13 |
| grip_70N_side_50N | Front Shell | across the layers | 6.4 MPa | 8.0 MPa | 1.24 |
| grip_70N_side_50N | Knuckle Seat | along the layers | 12.6 MPa | 16 MPa | 1.27 |
| table_100N | Back Shell | along the layers | 27.1 MPa | 16 MPa | 0.59 |
| table_100N | Inner Arm | across the layers | 8.9 MPa | 8.0 MPa | 0.90 |
| table_100N | Front Shell | across the layers | 8.6 MPa | 8.0 MPa | 0.93 |
| table_100N | M4 x 10 at the side of the foot | bending | 389 MPa | 600 MPa | 1.54 |
| table_100N | Sleeves | von Mises | 56.8 MPa | 110 MPa | 1.94 |
| stop_slow | Back Shell | across the layers | 8.3 MPa | 8.0 MPa | 0.97 |
| stop_slow | Inner Arm | along the layers | 15.6 MPa | 16 MPa | 1.02 |
| stop_slow | Motor Plate | von Mises | 45.9 MPa | 90 MPa | 1.96 |
| stop_slow | Outer Arm | across the layers | 3.6 MPa | 8.0 MPa | 2.22 |
| stop_slow | Sleeves | von Mises | 44.0 MPa | 110 MPa | 2.50 |
| stop_fast | Back Shell | across the layers | 34.4 MPa | 20 MPa | 0.57 |
| stop_fast | Motor Plate | von Mises | 185 MPa | 193 MPa | 1.05 |
| stop_fast | M4 x 10 at the side of the foot | bending | 640 MPa | 940 MPa | 1.47 |
| stop_fast | M3 insert, motor plate in the back shell | bearing pressure | 24.2 MPa | 40 MPa | 1.65 |
| stop_fast | Front Shell | along the layers | 23.4 MPa | 40 MPa | 1.71 |
| motor_7Nm | Back Shell | across the layers | 27.1 MPa | 20 MPa | 0.74 |
| motor_7Nm | Motor Plate | von Mises | 146 MPa | 193 MPa | 1.33 |
| motor_7Nm | M4 x 10 at the side of the foot | bending | 505 MPa | 940 MPa | 1.86 |
| motor_7Nm | M3 insert, motor plate in the back shell | bearing pressure | 19.0 MPa | 40 MPa | 2.11 |
| motor_7Nm | Front Shell | along the layers | 18.5 MPa | 40 MPa | 2.16 |
| one_finger_cap | Back Shell | along the layers | 57.0 MPa | 40 MPa | 0.70 |
| one_finger_cap | M4 x 10 at the side of the foot | bending | 1144 MPa | 940 MPa | 0.82 |
| one_finger_cap | Front Shell | across the layers | 19.3 MPa | 20 MPa | 1.04 |
| one_finger_cap | Sleeves | von Mises | 202 MPa | 235 MPa | 1.15 |
| one_finger_cap | Friction under the motor plate | torque | 3.8 N m | 5.3 N m | 1.40 |
| spring_work | Spring Tube | across the layers | 7.6 MPa | 5.0 MPa | 0.66 |
| spring_work | Spring Post | across the layers | 4.8 MPa | 5.0 MPa | 1.03 |
| spring_lock | Spring Post | across the layers | 19.5 MPa | 8.0 MPa | 0.41 |
| spring_lock | Spring Tube | across the layers | 11.4 MPa | 8.0 MPa | 0.70 |
| rear_door | Rear Door | along the layers | 16.9 MPa | 16 MPa | 0.95 |
| knuckle_screw | Knuckle Seat | across the layers | 6.1 MPa | 5.0 MPa | 0.82 |
| screws_tight | Lever Cover under its M2.5 head, 0.3 N m | pressure | 31.0 MPa | 10 MPa | 0.32 |
| screws_tight | M3 insert with 0.4 N m | pull | 667 N | 250 N | 0.38 |
| screws_tight | M3 insert with 0.2 N m (front posts) | pull | 333 N | 250 N | 0.75 |
| screws_tight | M2.5 x 8 in the motor ring, 0.25 N m | shear of the thread | 73.8 MPa | 75 MPa | 1.02 |

## Checked by hand

| What | By hand | Finite elements | How |
|---|---|---|---|
| Lift on the two left side screws, 100 N at one fingertip, closed | 323.2 | 316.6 | balance about the line where the foot presses (x = 32 mm): (100 N x 221 mm +82 N at the right screws x 7 mm) / 70 mm |
| Roller pin 5 at the lever plate, grip 100 N, opening 70 | 43.9 | 40.3 | bending: 180 N x 3.0 mm x 32 / (pi x 5^3) |
| Spring post locked, pull along the post at half height | 2.1 | 2.1 | pull: 138 N / (pi x (6.75^2 - 5^2)) |

## Small changes that were tried

Highest stress in MPa, more than 1 mm and more than 2 mm away from sharp edges. The CAD was not changed.

| Part | Change | Stress | 1 mm: before, after | 2 mm: before, after |
|---|---|---|---|---|
| Inner Arm | spring shelf runs into both walls up to x = 7.4 instead of 5.4, corner at 10.0 instead of 8.2 | along | 16.8, 15.3 | 14.4, 14.1 |
| Inner Arm | spring shelf runs into both walls up to x = 7.4 instead of 5.4, corner at 10.0 instead of 8.2 | across | 8.9, 6.7 | 3.9, 3.7 |
| Inner Arm | the same, and both walls wider below the shelf, x = 8.4 instead of 7 from z = 54 to the shelf | along | 16.8, 14.9 | 14.4, 12.5 |
| Inner Arm | the same, and both walls wider below the shelf, x = 8.4 instead of 7 from z = 54 to the shelf | across | 8.9, 6.7 | 3.9, 3.8 |
| Back Shell | lugs of the motor plate about 4 mm longer along the wall at both ends | along | 31.1, 27.9 | 24.7, 23.2 |
| Back Shell | lugs of the motor plate about 4 mm longer along the wall at both ends | across | 11.0, 12.3 | 11.0, 7.0 |
| Spring Post | bore 6 instead of 10 up to the lugs | along | 23.1, 17.8 | 18.2, 11.5 |
| Spring Post | bore 6 instead of 10 up to the lugs | across | 19.5, 14.7 | 12.9, 6.9 |
| Inner Arm | 100 N of the spring on one line of the seat instead of the whole seat | along | 9.3, 9.2 | 7.4, 7.5 |
| Inner Arm | 100 N of the spring on one line of the seat instead of the whole seat | across | 5.1, 4.2 | 2.2, 1.8 |
