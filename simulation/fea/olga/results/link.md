# Strength of OLGA Link

> **Status: not built, not tested.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress more than 1 mm away from sharp edges. Above 1 is inside our limit. Accidents are compared with the yield point, where the part bends for good. All 510 rows are in [link.csv](link.csv), the largest value of every part in every case.

**Nothing breaks in normal use, but several printed parts are above our own limit.** Smallest margins with the hard finger 62: grip 100 N 0.7, grip 70 N for hours 0.5, 50 N from the side 0.5, 100 N on one finger alone 0.6, 100 N from the side against yield 0.9. The hard finger 80 is longer and gives up to 20 % more stress in the arms and the front shell.

- **The spring shelf of the inner arm** is loaded all the time, also when the hand rests. In the corner where the shelf meets the wall the plastic sees 18 MPa along the layers (allowed for a long time: 10) and 10 MPa across (allowed: 5). The place is only about 3 mm large, 2 mm from the edge it is still 16 MPa along. It will not break at once. It can creep or crack after weeks. It decides the margin for the grip of 70 N held.
- **A push from the side with the hand wide open** goes into the front shell, into the corner between the seat of the outer arm and the post of the shoulder screw. 50 N give 14 MPa across the layers, 8 allowed. This plastic breaks at 20 to 25 across the layers, that is reached at about 90 N. Up to 70 mm of opening the same push stays at our limit there. The inner arm sees 25 MPa along the layers, 16 allowed.
- **One finger alone** pulls hard at the back shell, in the corner where the lug of the motor plate meets the side wall: 27 MPa at 100 N, 22 MPa 2 mm from the edge, 16 allowed. That limit is reached at about 54 N, and at only 14 N when it stays for hours with the hand wide open. If one finger ever gets all that the torque limit allows, 180 to 280 N, it is 61 MPa. The plastic bends for good at 40.
- **A locked spring** pulls at two small lugs of the post, 20 MPa across the layers and 13 MPa 2 mm from the edge. This plastic breaks at 20 to 25. Keep the cable tie on and your eyes protected.
- **Full speed into the end of a groove** is above yield at the same lugs of the back shell: 56 MPa, 46 MPa 2 mm from the edge, yield is 40. 7 N m of the motor against the open end gives 44 MPa. The motor program must stay away from the ends.
- **The front bearing of each inner arm** (688) gets tilted by the arm. At 100 N one of its balls carries about 436 N by our estimate, its rating is 394 N. Expect a little more play there after many hard grips.

**What yields first when the load grows** (straight line, so only a guide): from the side the front shell at about 90 N, one finger alone the back shell at about 140 N, both fingers together the steel sleeves of the lever plate at about 150 N. The hand never grips harder than 100 N.

**How far the fingertip gives way:** 2.4 mm at 50 N of grip, 1.85 mm at 50 N from the side, at the worst opening. All parts together. Most of it is the bending of the two arms round their pins. The small tilt that the 688 bearings allow is in it. The play of the rollers in their grooves is not.

## What is not covered

- **The weakest guess is the 688 bearing.** Nobody gives its stiffness against tilting. We let it tilt 0.3 degrees to each side freely, then it pushes back. With 0.17 or 0.46 degrees instead, the stress in arms, sleeves and lever plate changes by up to 7 %. With bearings that do not tilt at all the fingertip would give only about half as much, and the arms would see up to a third less stress.
- Contact is simple. These joints count as glued although they are only pressed:
  - posts of the front shell in their sockets, and the ring round each shoulder screw
  - motor plate on its three rings, motor on its three rings
  - outer rings of the 688 bearings in their seats, steel sleeves and pins in the arms
  - foot strips in their pockets (they are glued in the real hand, too)
- The steel sleeves see their highest stress right at such a joint, so read their margin as a warning, not as a value.
- The foot on the robot plate and the front shell on the back shell can only push, never pull. That is calculated for every load. The arms can slide 0.1 mm along their pins, that is in it, too.
- Left out: the small lip between the shells, the rear door as a stiffener, the pull of the tightened screws, friction at the four M4 screws, soldered inserts, heat, wear, fatigue, a hit by a fast robot.
- Sharp corners and edges have no true stress in such a model. The table has the value beside them, the csv file has both.
- Print quality. Values across the layers depend on it most.
- A third, still finer mesh was made for the worst places. 1 mm from the edge the stress still grew by 10 % at the spring shelf, 14 % at the back shell and 19 % at the foot. 2 mm from the edge it grew by 10 %, 3 % and 15 %. Read margins at these places as "about". The spring tube was only done with two meshes, there the finer one gave 40 to 52 % more.

## Pictures

![Back shell](link_1_one_finger_back_shell.jpg)
![Front shell at the foot](link_2_one_finger_foot.jpg)
![Inner arm](link_3_side_inner_arm.jpg)
![Outer arm](link_4_side_outer_arm.jpg)
![Front shell beside the shoulder screw](link_5_side_front_shell.jpg)
![Lever plate](link_6_one_finger_lever.jpg)

## Table

The five parts with the smallest margin in every case, without those above 10. Accidents (side_100N, stop_fast, motor_7Nm, one_finger_cap, finger80_side_100N) are compared with yield. Names that start with finger80 are the same loads with the hard finger 80.

| Load case | Part | Stress | Calculated | Allowed | Margin |
|---|---|---|---|---|---|
| grip_100N | Inner Arm | across the layers | 11.1 MPa | 8.0 MPa | 0.72 |
| grip_100N | Sleeves | von Mises | 151 MPa | 110 MPa | 0.73 |
| grip_100N | Front Shell | along the layers | 18.6 MPa | 16 MPa | 0.86 |
| grip_100N | Outer Arm | along the layers | 17.8 MPa | 16 MPa | 0.90 |
| grip_100N | Bearing 688, front pivot of the inner arm | load of one ball | 436 N | 394 N | 0.90 |
| grip_70N_held | Inner Arm | across the layers | 9.8 MPa | 5.0 MPa | 0.51 |
| grip_70N_held | Outer Arm | along the layers | 11.9 MPa | 10 MPa | 0.84 |
| grip_70N_held | Front Shell | along the layers | 9.5 MPa | 10 MPa | 1.05 |
| grip_70N_held | Sleeves | von Mises | 96.8 MPa | 110 MPa | 1.13 |
| grip_70N_held | Bearing 688, front pivot of the inner arm | load of one ball | 237 N | 394 N | 1.66 |
| springs_held | Inner Arm | across the layers | 9.7 MPa | 5.0 MPa | 0.52 |
| springs_held | Front Shell | across the layers | 5.7 MPa | 5.0 MPa | 0.88 |
| springs_held | Outer Arm | across the layers | 4.5 MPa | 5.0 MPa | 1.12 |
| springs_held | Spring 9657K517 | shear | 767 MPa | 874 MPa | 1.13 |
| springs_held | Back Shell | along the layers | 7.8 MPa | 10 MPa | 1.28 |
| one_finger_100N | Back Shell | along the layers | 26.9 MPa | 16 MPa | 0.60 |
| one_finger_100N | Inner Arm | across the layers | 11.1 MPa | 8.0 MPa | 0.72 |
| one_finger_100N | Sleeves | von Mises | 151 MPa | 110 MPa | 0.73 |
| one_finger_100N | Front Shell | across the layers | 10.1 MPa | 8.0 MPa | 0.80 |
| one_finger_100N | Outer Arm | along the layers | 17.8 MPa | 16 MPa | 0.90 |
| side_50N | Front Shell | across the layers | 13.6 MPa | 8.0 MPa | 0.59 |
| side_50N | Inner Arm | along the layers | 25.1 MPa | 16 MPa | 0.64 |
| side_50N | Back Shell | along the layers | 21.1 MPa | 16 MPa | 0.76 |
| side_50N | Outer Arm | along the layers | 19.8 MPa | 16 MPa | 0.81 |
| side_50N | Sleeves | von Mises | 103 MPa | 110 MPa | 1.06 |
| side_100N | Front Shell | across the layers | 21.4 MPa | 20 MPa | 0.93 |
| side_100N | Inner Arm | along the layers | 35.4 MPa | 40 MPa | 1.12 |
| side_100N | Back Shell | along the layers | 34.5 MPa | 40 MPa | 1.15 |
| side_100N | Outer Arm | along the layers | 32.4 MPa | 40 MPa | 1.24 |
| side_100N | Bearing 688, front pivot of the inner arm | load of one ball | 541 N | 788 N | 1.46 |
| grip_70N_side_50N | Inner Arm | along the layers | 25.7 MPa | 16 MPa | 0.62 |
| grip_70N_side_50N | Sleeves | von Mises | 143 MPa | 110 MPa | 0.77 |
| grip_70N_side_50N | Outer Arm | along the layers | 17.3 MPa | 16 MPa | 0.92 |
| grip_70N_side_50N | Bearing 688, front pivot of the inner arm | load of one ball | 372 N | 394 N | 1.06 |
| grip_70N_side_50N | Back Shell | along the layers | 14.4 MPa | 16 MPa | 1.11 |
| table_100N | Back Shell | along the layers | 20.4 MPa | 16 MPa | 0.78 |
| table_100N | Inner Arm | across the layers | 9.7 MPa | 8.0 MPa | 0.83 |
| table_100N | Front Shell | across the layers | 8.2 MPa | 8.0 MPa | 0.98 |
| table_100N | Bearing 688, front pivot of the inner arm | load of one ball | 234 N | 394 N | 1.68 |
| table_100N | Outer Arm | across the layers | 4.5 MPa | 8.0 MPa | 1.79 |
| stop_slow | Inner Arm | along the layers | 17.0 MPa | 16 MPa | 0.94 |
| stop_slow | Friction under the motor plate | torque | 5.1 N m | 5.3 N m | 1.05 |
| stop_slow | Back Shell | along the layers | 14.2 MPa | 16 MPa | 1.12 |
| stop_slow | Front Shell | across the layers | 6.8 MPa | 8.0 MPa | 1.18 |
| stop_slow | Sleeves | von Mises | 86.2 MPa | 110 MPa | 1.28 |
| stop_fast | Friction under the motor plate | torque | 31.3 N m | 5.3 N m | 0.17 |
| stop_fast | Back Shell | along the layers | 56.2 MPa | 40 MPa | 0.71 |
| stop_fast | Sleeves | von Mises | 283 MPa | 235 MPa | 0.83 |
| stop_fast | Front Shell | across the layers | 20.1 MPa | 20 MPa | 0.99 |
| stop_fast | M4 x 10 at the side of the foot | bending | 807 MPa | 940 MPa | 1.17 |
| motor_7Nm | Friction under the motor plate | torque | 7.6 N m | 5.3 N m | 0.70 |
| motor_7Nm | Back Shell | along the layers | 44.3 MPa | 40 MPa | 0.90 |
| motor_7Nm | Sleeves | von Mises | 230 MPa | 235 MPa | 1.02 |
| motor_7Nm | Front Shell | across the layers | 15.8 MPa | 20 MPa | 1.27 |
| motor_7Nm | Bearing 688, front pivot of the inner arm | load of one ball | 481 N | 788 N | 1.64 |
| one_finger_cap | Bearing 688, front pivot of the inner arm | load of one ball | 1231 N | 788 N | 0.64 |
| one_finger_cap | Back Shell | along the layers | 61.4 MPa | 40 MPa | 0.65 |
| one_finger_cap | Inner Arm | along the layers | 50.5 MPa | 40 MPa | 0.79 |
| one_finger_cap | M4 x 10 at the side of the foot | bending | 1175 MPa | 940 MPa | 0.80 |
| one_finger_cap | Front Shell | across the layers | 24.1 MPa | 20 MPa | 0.83 |
| finger80_grip_100N | Sleeves | von Mises | 165 MPa | 110 MPa | 0.67 |
| finger80_grip_100N | Inner Arm | across the layers | 11.2 MPa | 8.0 MPa | 0.71 |
| finger80_grip_100N | Outer Arm | along the layers | 19.9 MPa | 16 MPa | 0.80 |
| finger80_grip_100N | Bearing 688, front pivot of the inner arm | load of one ball | 484 N | 394 N | 0.81 |
| finger80_grip_100N | Front Shell | along the layers | 18.7 MPa | 16 MPa | 0.86 |
| finger80_grip_70N_held | Inner Arm | across the layers | 9.9 MPa | 5.0 MPa | 0.50 |
| finger80_grip_70N_held | Outer Arm | along the layers | 13.3 MPa | 10 MPa | 0.75 |
| finger80_grip_70N_held | Sleeves | von Mises | 106 MPa | 110 MPa | 1.04 |
| finger80_grip_70N_held | Front Shell | along the layers | 9.2 MPa | 10 MPa | 1.09 |
| finger80_grip_70N_held | Knuckle Seat | along the layers | 7.0 MPa | 10 MPa | 1.42 |
| finger80_one_finger_100N | Back Shell | along the layers | 26.6 MPa | 16 MPa | 0.60 |
| finger80_one_finger_100N | Sleeves | von Mises | 165 MPa | 110 MPa | 0.67 |
| finger80_one_finger_100N | Inner Arm | across the layers | 11.2 MPa | 8.0 MPa | 0.71 |
| finger80_one_finger_100N | Front Shell | across the layers | 10.4 MPa | 8.0 MPa | 0.77 |
| finger80_one_finger_100N | Outer Arm | along the layers | 19.9 MPa | 16 MPa | 0.80 |
| finger80_side_50N | Front Shell | across the layers | 14.5 MPa | 8.0 MPa | 0.55 |
| finger80_side_50N | Inner Arm | along the layers | 27.1 MPa | 16 MPa | 0.59 |
| finger80_side_50N | Outer Arm | along the layers | 23.5 MPa | 16 MPa | 0.68 |
| finger80_side_50N | Back Shell | along the layers | 21.1 MPa | 16 MPa | 0.76 |
| finger80_side_50N | Sleeves | von Mises | 110 MPa | 110 MPa | 1.00 |
| finger80_side_100N | Front Shell | across the layers | 23.2 MPa | 20 MPa | 0.86 |
| finger80_side_100N | Inner Arm | along the layers | 39.7 MPa | 40 MPa | 1.01 |
| finger80_side_100N | Outer Arm | along the layers | 39.8 MPa | 40 MPa | 1.01 |
| finger80_side_100N | Back Shell | along the layers | 34.5 MPa | 40 MPa | 1.15 |
| finger80_side_100N | Sleeves | von Mises | 167 MPa | 235 MPa | 1.41 |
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
| Lift on the two left side screws, 100 N at one fingertip, closed | 345.2 | 354.2 | balance about the line where the foot presses (x = 13 mm): (100 N x 221 mm -168 N at the right screws x 25 mm) / 52 mm |
| Torque of the cam on the body, N m, grip 100 N, opening 70 | 2.2 | 2.2 | work: 2 fingers x (100 - 37.8 N of the springs) x 18.0 mm per radian of the cam |
| Push along the outer arm at half height, N, grip 100 N at the tips, closed | -363.5 | -367.9 | balance: sum of the two forces at the tip bearings of the arm |
| Roller pin 5 at the lever plate, grip 100 N, opening 70 | 43.9 | 40.1 | bending: 180 N x 3.0 mm x 32 / (pi x 5^3) |
| Spring post locked, pull along the post at half height | 2.1 | 2.1 | pull: 138 N / (pi x (6.75^2 - 5^2)) |

## Small changes that were tried

Highest stress in MPa, more than 1 mm and more than 2 mm away from sharp edges. The CAD was not changed.

| Part | Change | Stress | 1 mm: before, after | 2 mm: before, after |
|---|---|---|---|---|
| Inner Arm | spring shelf runs into both walls up to x = 7.4 instead of 5.4, corner at 10.0 instead of 8.2 | along | 17.7, 16.2 | 15.6, 15.3 |
| Inner Arm | spring shelf runs into both walls up to x = 7.4 instead of 5.4, corner at 10.0 instead of 8.2 | across | 9.7, 7.5 | 4.4, 4.1 |
| Inner Arm | the same, and both walls wider below the shelf, x = 8.4 instead of 7 from z = 54 to the shelf | along | 17.7, 15.3 | 15.6, 13.5 |
| Inner Arm | the same, and both walls wider below the shelf, x = 8.4 instead of 7 from z = 54 to the shelf | across | 9.7, 6.7 | 4.4, 4.2 |
| Back Shell | lugs of the motor plate about 4 mm longer along the wall at both ends | along | 26.8, 23.6 | 21.7, 19.5 |
| Back Shell | lugs of the motor plate about 4 mm longer along the wall at both ends | across | 9.6, 11.7 | 9.0, 5.9 |
| Spring Post | bore 6 instead of 10 up to the lugs | along | 23.1, 17.8 | 18.2, 11.5 |
| Spring Post | bore 6 instead of 10 up to the lugs | across | 19.5, 14.7 | 12.9, 6.9 |
| Inner Arm | 100 N of the spring on one line of the seat instead of the whole seat | along | 9.3, 9.3 | 7.4, 7.5 |
| Inner Arm | 100 N of the spring on one line of the seat instead of the whole seat | across | 5.2, 4.3 | 2.3, 1.9 |
