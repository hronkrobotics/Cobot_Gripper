# Strength of OLGA Link

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress. Above 1 is inside our limit. We judge the stress **2 mm away** from sharp inside corners, joints and supports, because right at such an edge the calculation has no true value. The tables also give the value 1 mm away. Accidents are compared with the yield point, where the part bends for good. Allowed for printed PET-CF: 16 MPa along the layers and 8 across for a short load, 10 and 5 for a load that stays for hours, yield about 40 and 20. All 579 rows are in [link.csv](link.csv), the largest value of every part in every case.

**With the hard finger 62 every part stays inside our limits in normal use, except two small places:** the skin of plastic on the glued pins of the outer arm when a grip of 70 N stays for hours, and the skin round the brass inserts of the motor plate with 100 N on one finger alone. Both are explained below. Some hand formulas are above their limit as well: the ball load of the 688 bearings at 100 N, and the pull and pressure of three tightened screws, see the rows screws_tight.

| Load | Margin, 2 mm | Weakest place | Margin, 1 mm | Weakest place |
|---|---|---|---|---|
| springs alone, all the time | 1.12 | Outer Arm, skin on its glued pins, across the layers | 0.84 | Inner Arm, along the layers |
| grip 100 N, short | 1.11 | Outer Arm, skin on its glued pins, across the layers | 0.71 | Sleeves, von Mises |
| grip 70 N for hours | 0.85 | Outer Arm, skin on its glued pins, across the layers | 0.78 | Outer Arm, skin on its glued pins, across the layers |
| 50 N from the side at one fingertip | 1.25 | Inner Arm, across the layers | 0.87 | Back Shell, across the layers |
| 100 N at the tip of one finger alone | 1.11 | Outer Arm, skin on its glued pins, across the layers | 0.63 | Back Shell, across the layers |
| 100 N presses the hand onto a table | 1.75 | Back Shell, along the layers | 0.79 | Back Shell, across the layers |
| 100 N from the side, against yield | 1.95 | Front Shell, across the layers | 1.28 | Back Shell, across the layers |

## How much it takes

Largest force in N until the first place reaches the limit, 2 mm away from sharp edges. In brackets the same 1 mm away. Hard finger 62, push 5 mm below the tip. From the side is the worst of front, rear, up and down. The motor grips up to 134 mm. A straight line, so values far above 100 N are only a guide. A 0 in brackets means that the springs alone are above the limit there, 1 mm from the corner of the spring shelf.

| Opening mm | From the side, short | From the side, yield | Grip, short | Grip for hours | Grip for hours, without the skin on the pins | One finger alone, short | One finger alone, for hours | One finger alone, yield |
|---|---|---|---|---|---|---|---|---|
| 0 | 77 (69) | 198 (183) | 117 (117) | 64 (55) | 76 | 113 (62) | 64 (35) | 273 (150) |
| 35 | 78 (72) | 201 (187) | 121 (119) | 59 (0) | 76 | 112 (63) | 59 (0) | 275 (156) |
| 70 | 81 (75) | 209 (194) | 128 (105) | 53 (0) | 77 | 113 (65) | 53 (0) | 281 (168) |
| 100 | 85 (50) | 219 (203) | 124 (88) | 46 (0) | 79 | 116 (66) | 46 (0) | 285 (171) |
| 134 | 77 (33) | 220 (128) | 119 (73) | 38 (0) | 84 | 118 (53) | 38 (0) | 282 (149) |
| 140 | 76 (41) | 221 (133) |  |  |  |  |  |  |

The motor program asks for at most 100 N of grip. With the motor plate only on its brass inserts one finger alone may take about 85 N, see below. The hard finger 80 is longer and gives up to 20 % more stress in the arms. Its rows start with finger80.

## What to know

- **Skin on the pins of the outer arm.** The glue carries a part of the load at the sides of each 8 mm pin. The first 1 mm of plastic there sees 4.5 MPa from the springs alone and 5.9 MPa across the layers with 70 N of grip, 5 allowed for hours (6.4 with the finger 80). There is no room for a longer or thicker pin. If the glue lets go at the side, the pin only presses, and the value falls to 4.2 MPa. So a small crack there should not grow into a break by our calculation. By the strict limit the hand may hold about 35 N for hours when it is wide open. Look at these eight holes after the first long grip. Everything else has a margin of 1.08 or more, the inner arm is next.
- **The epoxy on the pins of the inner arms is needed.** With glue only on the pressed half of the pin the plastic sees 11 MPa along and 8 MPa across the layers at 70 N, 10 and 5 allowed.
- **The spring shelf of the inner arm** is loaded all the time, also when the hand rests: 7.6 MPa along the layers (10 allowed) and 4.2 across (5 allowed). 1 mm from the corner it is 11.9 and 5.8. It may creep a little in this small place.
- **One finger alone** loads the front shell at the foot most: 7.0 MPa across the layers at 100 N, 8 allowed. If one finger ever gets all that the torque limit allows, 180 to 280 N, it is 17 MPa there. The plastic bends for good at about 20.
- **The motor plate stands on three brass inserts.** The main results count the plate as glued to a ring round each screw, then the back shell sees 11 MPa at 100 N on one finger alone (19 at 1 mm). If only the inserts hold it, the skin of plastic round an insert sees 18 MPa, 16 allowed. That limit is reached at about 85 N. 50 N from the side give 12 MPa.
- **A locked spring** pulls at two small lugs of the post: 5.2 MPa across the layers, 11 at 1 mm, 8 allowed. Keep the cable tie on and your eyes protected.
- **Full speed into the end of a groove** gives 24 MPa in the back shell, 38 at 1 mm, 32 at the inserts. Yield is about 40. The motor program must stay away from the ends.
- **The M5 screw of a finger** pulls 3.6 MPa across the layers in the knuckle when it is tightened to 0.55 N m, 5 allowed for years. It goes into a steel flange nut in a slot, so the plastic between finger and nut is pressed together and nothing hangs on a melted-in thread. Along the layers it is 9.5 of 10 MPa, so do not tighten it more.
- **The cam disc** with its 1.9 mm groove floor is far from any limit: at most 43 MPa in normal use, 200 allowed.
- **The front bearing of each inner arm** (688) gets tilted by the arm. At 100 N one of its balls carries about 409 N by our estimate, its rating is 394 N. Expect a little more play there after many hard grips.

**How far the fingertip gives way:** 2.17 mm at 50 N of grip, 1.68 mm at 50 N from the side, at the worst opening. All parts together. Most of it is the bending of the two arms round their pins. The small tilt that the 688 bearings allow is in it. The play of the rollers in their grooves is not.

## Before and after the last change of the CAD

MPa, highest value of the part, 2 mm and 1 mm away from sharp edges.

| Load case | Part | Stress | 2 mm: before | after | 1 mm: before | after | Allowed |
|---|---|---|---|---|---|---|---|
| grip_70N_held | Outer Arm | across the layers | 4.9 | 5.9 | 5.8 | 6.4 | 5 |
| grip_70N_held | Inner Arm | along the layers | 14.9 | 9.2 | 14.9 | 9.8 | 10 |
| grip_70N_held | Outer Arm | along the layers | 10.5 | 8.8 | 11.9 | 10.1 | 10 |
| grip_70N_held | Inner Arm | across the layers | 4.1 | 4.3 | 9.8 | 5.0 | 5 |
| grip_70N_held | Back Shell | along the layers | 5.9 | 6.2 | 5.9 | 6.2 | 10 |
| grip_70N_held | Front Shell | along the layers | 7.4 | 5.1 | 9.5 | 5.4 | 10 |
| grip_70N_held | Front Shell | across the layers | 3.4 | 1.2 | 4.4 | 1.9 | 5 |
| springs_held | Outer Arm | across the layers | 4.0 | 4.5 | 4.5 | 5.0 | 5 |
| springs_held | Inner Arm | across the layers | 5.2 | 4.2 | 9.7 | 5.8 | 5 |
| springs_held | Inner Arm | along the layers | 15.6 | 7.6 | 17.7 | 11.9 | 10 |
| springs_held | Outer Arm | along the layers | 7.4 | 7.5 | 8.1 | 8.0 | 10 |
| springs_held | Front Shell | along the layers | 6.7 | 4.0 | 8.4 | 4.0 | 10 |
| springs_held | Front Shell | across the layers | 4.7 | 1.6 | 5.7 | 1.7 | 5 |
| springs_held | Back Shell | along the layers | 6.7 | 2.5 | 7.8 | 4.1 | 10 |
| springs_held | Back Shell | across the layers | 2.3 | 1.1 | 3.2 | 2.7 | 5 |
| one_finger_100N | Outer Arm | across the layers | 6.1 | 7.2 | 7.2 | 7.8 | 8 |
| one_finger_100N | Front Shell | across the layers | 7.4 | 7.0 | 10.1 | 8.3 | 8 |
| one_finger_100N | Inner Arm | across the layers | 5.2 | 6.7 | 11.1 | 6.7 | 8 |
| one_finger_100N | Inner Arm | along the layers | 20.6 | 12.7 | 20.6 | 13.6 | 16 |
| one_finger_100N | Outer Arm | along the layers | 15.8 | 11.3 | 17.8 | 11.8 | 16 |
| one_finger_100N | Back Shell | along the layers | 21.7 | 11.1 | 26.9 | 19.0 | 16 |
| one_finger_100N | Back Shell | across the layers | 8.9 | 5.2 | 9.6 | 12.7 | 8 |
| one_finger_100N | Front Shell | along the layers | 11.6 | 9.3 | 13.9 | 11.6 | 16 |
| side_50N | Inner Arm | across the layers | 6.1 | 6.4 | 11.3 | 7.0 | 8 |
| side_50N | Outer Arm | across the layers | 6.8 | 5.5 | 7.9 | 6.7 | 8 |
| side_50N | Front Shell | across the layers | 11.9 | 5.3 | 13.6 | 5.7 | 8 |
| side_50N | Inner Arm | along the layers | 22.6 | 10.1 | 25.1 | 16.4 | 16 |
| side_50N | Outer Arm | along the layers | 17.6 | 8.5 | 19.8 | 10.1 | 16 |
| side_50N | Back Shell | along the layers | 17.9 | 8.4 | 21.1 | 14.1 | 16 |
| side_50N | Front Shell | along the layers | 14.4 | 8.3 | 18.9 | 8.8 | 16 |
| side_50N | Back Shell | across the layers | 6.5 | 3.7 | 8.2 | 9.2 | 8 |
| side_100N | Front Shell | across the layers | 18.7 | 10.3 | 21.4 | 11.1 | 20 |
| side_100N | Inner Arm | across the layers | 9.7 | 9.9 | 13.1 | 10.3 | 20 |
| side_100N | Outer Arm | across the layers | 11.2 | 9.0 | 13.0 | 10.1 | 20 |
| side_100N | Back Shell | across the layers | 10.7 | 7.8 | 13.3 | 15.7 | 20 |
| side_100N | Back Shell | along the layers | 29.2 | 14.4 | 34.5 | 24.2 | 40 |
| side_100N | Front Shell | along the layers | 21.9 | 13.9 | 29.3 | 14.8 | 40 |
| side_100N | Outer Arm | along the layers | 28.9 | 13.8 | 32.4 | 15.1 | 40 |
| side_100N | Inner Arm | along the layers | 30.3 | 12.9 | 35.4 | 22.6 | 40 |

The outer arm did not get weaker at its pins. Its mesh is finer there now and sees more.

## Which tip bearing carries a push of 50 N from the side

A collar can only push. The arm slides on its pin until one of its two tip bearings touches. Force in N along the pins.

| Opening mm | Push to the | Arm | Touches | Front bearing | Rear bearing |
|---|---|---|---|---|---|
| 0 | front | Inner Arm | front | 36 | 0 |
| 0 | front | Outer Arm | front | 14 | 0 |
| 0 | rear | Inner Arm | rear | 0 | 20 |
| 0 | rear | Outer Arm | rear | 0 | 30 |
| 70 | front | Inner Arm | front | 50 | 0 |
| 70 | front | Outer Arm | none, floats | 0 | 0 |
| 70 | rear | Inner Arm | rear | 0 | 34 |
| 70 | rear | Outer Arm | rear | 0 | 16 |
| 100 | front | Inner Arm | front | 57 | 0 |
| 100 | front | Outer Arm | rear | 0 | 7 |
| 100 | rear | Inner Arm | rear | 0 | 39 |
| 100 | rear | Outer Arm | rear | 0 | 11 |
| 140 | front | Inner Arm | front | 64 | 0 |
| 140 | front | Outer Arm | rear | 0 | 14 |
| 140 | rear | Inner Arm | rear | 0 | 47 |
| 140 | rear | Outer Arm | rear | 0 | 3 |

## Glue on the pivot pins

Highest stress in MPa round the pins, 2 mm away from the ends of the glue.

| Part | Load case | Glue holds | Along the layers | Across the layers |
|---|---|---|---|---|
| Inner Arm | springs_held | all round | 1.5 of 10 | 1.4 of 5 |
| Inner Arm | springs_held | pressed half only | 3.3 of 10 | 1.9 of 5 |
| Inner Arm | grip_70N_held | all round | 8.4 of 10 | 3.9 of 5 |
| Inner Arm | grip_70N_held | pressed half only | 10.9 of 10 | 7.5 of 5 |
| Inner Arm | grip_100N | all round | 11.6 of 16 | 5.2 of 8 |
| Inner Arm | grip_100N | pressed half only | 14.9 of 16 | 10.2 of 8 |
| Outer Arm | springs_held | all round | 5.7 of 10 | 4.5 of 5 |
| Outer Arm | springs_held | pressed half only | 6.1 of 10 | 4.8 of 5 |
| Outer Arm | grip_70N_held | all round | 8.7 of 10 | 5.9 of 5 |
| Outer Arm | grip_70N_held | pressed half only | 9.0 of 10 | 4.2 of 5 |
| Outer Arm | grip_100N | all round | 11.1 of 16 | 7.2 of 8 |
| Outer Arm | grip_100N | pressed half only | 11.5 of 16 | 5.0 of 8 |

## Three meshes

Stress in MPa at the worst places in the mesh of the whole part, in the fine mesh and in a third, still finer mesh.

| Part | Load case | Stress | 1 mm | 2 mm |
|---|---|---|---|---|
| Front Shell | side_50N | along | 2.8 / 4.0 / 3.5 | 1.6 / 1.7 / 1.8 |
| Front Shell | side_50N | across | 5.7 / 5.3 / 5.5 | 4.1 / 4.4 / 4.4 |
| Front Shell | one_finger_100N | along | 7.2 / 9.4 / 9.0 | 4.2 / 4.4 / 3.9 |
| Front Shell | one_finger_100N | across | 7.7 / 9.3 / 9.3 | 7.0 / 6.5 / 6.9 |
| Back Shell | one_finger_100N | along | 17.4 / 19.0 / 19.7 | 4.5 / 4.8 / 5.9 |
| Back Shell | one_finger_100N | across | 11.5 / 12.7 / 13.2 | 5.0 / 5.0 / 5.6 |
| Inner Arm | springs_held | along | 11.5 / 11.9 / 12.0 | - / 7.0 / 8.1 |
| Inner Arm | springs_held | across | 4.7 / 4.4 / 4.1 | - / 1.5 / 1.9 |
| Outer Arm | side_50N | along | 7.2 / 8.6 / 8.9 | 6.2 / 7.7 / 7.9 |
| Outer Arm | side_50N | across | 4.6 / 5.8 / 6.0 | 4.1 / 5.1 / 5.2 |

## What is not covered

- **The weakest guess is the 688 bearing.** Nobody gives its stiffness against tilting. We let it tilt 0.3 degrees to each side freely, then it pushes back. With 0.17 or 0.46 degrees instead, the stress in arms, sleeves and lever plate changed by up to 7 % in the version before.
- Contact is simple. These joints count as glued although they are only pressed:
  - posts of the front shell in their sockets, and the ring round each shoulder screw
  - motor plate on its three rings, motor on its three rings
  - outer rings of the 688 bearings in their seats, steel sleeves in the arms
- The steel sleeves see their highest stress right at such a joint, so read their value at 1 mm as a warning, not as a value.
- The foot on the robot plate and the front shell on the back shell can only push, never pull. That is calculated for every load. The arms can slide 0.1 mm along their pins, that is in it, too.
- Left out: the small lip between the shells, the rear door as a stiffener, the pull of the tightened screws, friction at the four M4 screws, heat, wear, fatigue, a hit by a fast robot.
- Print quality. Values across the layers depend on it most.

## Pictures

![Back shell](link_1_one_finger_back_shell.jpg)
![Front shell at the foot](link_2_one_finger_foot.jpg)
![Inner arm](link_3_side_inner_arm.jpg)
![Outer arm](link_4_side_outer_arm.jpg)
![Front shell beside the shoulder screw](link_5_side_front_shell.jpg)
![Lever plate](link_6_one_finger_lever.jpg)
![Outer arm at its pins](link_7_hours_outer_arm.jpg)

## Table

The five parts with the smallest margin in every case, without those above 10. Accidents (side_100N, stop_fast, motor_7Nm, one_finger_cap, finger80_side_100N) are compared with yield. Names that start with finger80 are the same loads with the hard finger 80.

| Load case | Part | Stress | Calculated | Allowed | Margin, 2 mm | Margin, 1 mm |
|---|---|---|---|---|---|---|
| grip_100N | Bearing 688, front pivot of the inner arm | load of one ball | 409 N | 394 N | 0.96 | 0.96 |
| grip_100N | Outer Arm, skin on its glued pins | across the layers | 7.2 MPa | 8.0 MPa | 1.11 | 1.03 |
| grip_100N | Inner Arm | across the layers | 6.7 MPa | 8.0 MPa | 1.19 | 1.19 |
| grip_100N | Outer Arm | along the layers | 11.3 MPa | 16 MPa | 1.41 | 1.35 |
| grip_100N | Knuckle Seat | along the layers | 10.7 MPa | 16 MPa | 1.50 | 1.34 |
| grip_70N_held | Outer Arm, skin on its glued pins | across the layers | 5.9 MPa | 5.0 MPa | 0.85 | 0.78 |
| grip_70N_held | Inner Arm | along the layers | 9.2 MPa | 10 MPa | 1.08 | 1.02 |
| grip_70N_held | Outer Arm | along the layers | 8.8 MPa | 10 MPa | 1.13 | 0.99 |
| grip_70N_held | Inner Arm, skin on its glued pins | across the layers | 3.9 MPa | 5.0 MPa | 1.28 | 1.21 |
| grip_70N_held | Knuckle Seat | along the layers | 6.4 MPa | 10 MPa | 1.56 | 1.38 |
| springs_held | Outer Arm, skin on its glued pins | across the layers | 4.5 MPa | 5.0 MPa | 1.12 | 1.00 |
| springs_held | Spring 9657K517 | shear | 767 MPa | 874 MPa | 1.14 | 1.14 |
| springs_held | Inner Arm | across the layers | 4.2 MPa | 5.0 MPa | 1.18 | 0.87 |
| springs_held | Outer Arm | across the layers | 4.2 MPa | 5.0 MPa | 1.20 | 1.03 |
| springs_held | Knuckle Seat | across the layers | 2.5 MPa | 5.0 MPa | 2.04 | 2.04 |
| one_finger_100N | Bearing 688, front pivot of the inner arm | load of one ball | 409 N | 394 N | 0.96 | 0.96 |
| one_finger_100N | Outer Arm, skin on its glued pins | across the layers | 7.2 MPa | 8.0 MPa | 1.11 | 1.03 |
| one_finger_100N | Front Shell | across the layers | 7.0 MPa | 8.0 MPa | 1.13 | 0.97 |
| one_finger_100N | Inner Arm | across the layers | 6.7 MPa | 8.0 MPa | 1.20 | 1.20 |
| one_finger_100N | M4 x 10 at the side of the foot | bending | 457 MPa | 600 MPa | 1.31 | 1.31 |
| side_50N | Inner Arm | across the layers | 6.4 MPa | 8.0 MPa | 1.25 | 1.14 |
| side_50N | Bearing 688, front pivot of the inner arm | load of one ball | 281 N | 394 N | 1.40 | 1.40 |
| side_50N | Outer Arm, skin on its glued pins | across the layers | 5.5 MPa | 8.0 MPa | 1.45 | 1.20 |
| side_50N | Front Shell | across the layers | 5.3 MPa | 8.0 MPa | 1.51 | 1.40 |
| side_50N | Outer Arm | across the layers | 5.2 MPa | 8.0 MPa | 1.53 | 1.33 |
| side_100N | Bearing 688, front pivot of the inner arm | load of one ball | 459 N | 788 N | 1.72 | 1.72 |
| side_100N | M4 x 10 at the side of the foot | bending | 522 MPa | 940 MPa | 1.80 | 1.80 |
| side_100N | Front Shell | across the layers | 10.3 MPa | 20 MPa | 1.95 | 1.81 |
| side_100N | Inner Arm | across the layers | 9.9 MPa | 20 MPa | 2.01 | 1.94 |
| side_100N | Knuckle Seat | along the layers | 18.6 MPa | 40 MPa | 2.16 | 2.16 |
| grip_70N_side_50N | Bearing 688, front pivot of the inner arm | load of one ball | 373 N | 394 N | 1.06 | 1.06 |
| grip_70N_side_50N | Outer Arm, skin on its glued pins | across the layers | 7.1 MPa | 8.0 MPa | 1.12 | 1.02 |
| grip_70N_side_50N | Inner Arm | across the layers | 6.7 MPa | 8.0 MPa | 1.19 | 1.04 |
| grip_70N_side_50N | Knuckle Seat | along the layers | 12.0 MPa | 16 MPa | 1.34 | 1.19 |
| grip_70N_side_50N | Outer Arm | along the layers | 10.9 MPa | 16 MPa | 1.47 | 1.40 |
| table_100N | Back Shell | along the layers | 9.1 MPa | 16 MPa | 1.75 | 1.04 |
| table_100N | Inner Arm | across the layers | 4.5 MPa | 8.0 MPa | 1.78 | 1.39 |
| table_100N | Outer Arm, skin on its glued pins | across the layers | 4.5 MPa | 8.0 MPa | 1.79 | 1.60 |
| table_100N | Outer Arm | across the layers | 4.2 MPa | 8.0 MPa | 1.92 | 1.64 |
| table_100N | Bearing 688, front pivot of the inner arm | load of one ball | 191 N | 394 N | 2.06 | 2.06 |
| stop_slow | Friction under the motor plate | torque | 5.1 N m | 5.3 N m | 1.05 | 1.05 |
| stop_slow | Outer Arm, skin on its glued pins | across the layers | 4.5 MPa | 8.0 MPa | 1.76 | 1.60 |
| stop_slow | Lever Plate | von Mises | 101 MPa | 200 MPa | 1.97 | 1.97 |
| stop_slow | Outer Arm | along the layers | 7.5 MPa | 16 MPa | 2.14 | 1.98 |
| stop_slow | Inner Arm | along the layers | 7.4 MPa | 16 MPa | 2.16 | 1.48 |
| stop_fast | Friction under the motor plate | torque | 31.3 N m | 5.3 N m | 0.17 | 0.17 |
| stop_fast | Bearing 688, front pivot of the inner arm | load of one ball | 617 N | 788 N | 1.28 | 1.28 |
| stop_fast | M4 x 10 at the side of the foot | bending | 582 MPa | 940 MPa | 1.62 | 1.62 |
| stop_fast | Motor Plate | von Mises | 118 MPa | 193 MPa | 1.64 | 1.64 |
| stop_fast | Back Shell | along the layers | 24.3 MPa | 40 MPa | 1.65 | 1.06 |
| motor_7Nm | Friction under the motor plate | torque | 7.6 N m | 5.3 N m | 0.70 | 0.70 |
| motor_7Nm | Bearing 688, front pivot of the inner arm | load of one ball | 472 N | 788 N | 1.67 | 1.67 |
| motor_7Nm | Back Shell | along the layers | 19.1 MPa | 40 MPa | 2.09 | 1.33 |
| motor_7Nm | M3 insert, motor plate in the back shell | bearing pressure | 16.4 MPa | 40 MPa | 2.45 | 2.45 |
| motor_7Nm | Lever Plate | von Mises | 201 MPa | 503 MPa | 2.50 | 2.50 |
| one_finger_cap | Bearing 688, front pivot of the inner arm | load of one ball | 1100 N | 788 N | 0.72 | 0.72 |
| one_finger_cap | M4 x 10 at the side of the foot | bending | 1031 MPa | 940 MPa | 0.91 | 0.91 |
| one_finger_cap | Front Shell | across the layers | 17.2 MPa | 20 MPa | 1.16 | 0.99 |
| one_finger_cap | Inner Arm | along the layers | 30.9 MPa | 40 MPa | 1.29 | 1.24 |
| one_finger_cap | Knuckle Seat | along the layers | 29.6 MPa | 40 MPa | 1.35 | 1.20 |
| finger80_grip_100N | Bearing 688, front pivot of the inner arm | load of one ball | 457 N | 394 N | 0.86 | 0.86 |
| finger80_grip_100N | Outer Arm, skin on its glued pins | across the layers | 7.9 MPa | 8.0 MPa | 1.01 | 0.93 |
| finger80_grip_100N | Inner Arm | along the layers | 13.6 MPa | 16 MPa | 1.17 | 1.04 |
| finger80_grip_100N | Outer Arm | along the layers | 12.9 MPa | 16 MPa | 1.24 | 1.21 |
| finger80_grip_100N | Knuckle Seat | along the layers | 12.4 MPa | 16 MPa | 1.29 | 1.14 |
| finger80_grip_70N_held | Outer Arm, skin on its glued pins | across the layers | 6.4 MPa | 5.0 MPa | 0.78 | 0.72 |
| finger80_grip_70N_held | Inner Arm | along the layers | 9.9 MPa | 10 MPa | 1.01 | 0.91 |
| finger80_grip_70N_held | Outer Arm | along the layers | 9.9 MPa | 10 MPa | 1.01 | 0.93 |
| finger80_grip_70N_held | Inner Arm, skin on its glued pins | across the layers | 4.5 MPa | 5.0 MPa | 1.12 | 1.05 |
| finger80_grip_70N_held | Knuckle Seat | along the layers | 7.7 MPa | 10 MPa | 1.30 | 1.15 |
| finger80_one_finger_100N | Bearing 688, front pivot of the inner arm | load of one ball | 457 N | 394 N | 0.86 | 0.86 |
| finger80_one_finger_100N | Outer Arm, skin on its glued pins | across the layers | 7.9 MPa | 8.0 MPa | 1.01 | 0.93 |
| finger80_one_finger_100N | Front Shell | across the layers | 7.4 MPa | 8.0 MPa | 1.09 | 0.93 |
| finger80_one_finger_100N | Inner Arm | along the layers | 13.6 MPa | 16 MPa | 1.17 | 1.04 |
| finger80_one_finger_100N | Outer Arm | along the layers | 12.9 MPa | 16 MPa | 1.24 | 1.21 |
| finger80_side_50N | Inner Arm | across the layers | 6.9 MPa | 8.0 MPa | 1.15 | 1.06 |
| finger80_side_50N | Outer Arm | across the layers | 6.3 MPa | 8.0 MPa | 1.27 | 1.13 |
| finger80_side_50N | Knuckle Seat | along the layers | 12.4 MPa | 16 MPa | 1.29 | 1.22 |
| finger80_side_50N | Front Shell | across the layers | 5.7 MPa | 8.0 MPa | 1.40 | 1.29 |
| finger80_side_50N | Bearing 688, front pivot of the inner arm | load of one ball | 281 N | 394 N | 1.40 | 1.40 |
| finger80_side_100N | Knuckle Seat | along the layers | 24.2 MPa | 40 MPa | 1.65 | 1.65 |
| finger80_side_100N | M4 x 10 at the side of the foot | bending | 566 MPa | 940 MPa | 1.66 | 1.66 |
| finger80_side_100N | Bearing 688, front pivot of the inner arm | load of one ball | 459 N | 788 N | 1.72 | 1.72 |
| finger80_side_100N | Outer Arm | across the layers | 11.3 MPa | 20 MPa | 1.77 | 1.58 |
| finger80_side_100N | Inner Arm | across the layers | 11.2 MPa | 20 MPa | 1.79 | 1.74 |
| spring_work | Spring Post | across the layers | 4.0 MPa | 5.0 MPa | 1.24 | 1.10 |
| spring_work | Spring Tube | across the layers | 3.1 MPa | 5.0 MPa | 1.60 | 1.28 |
| spring_lock | Spring Tube | along the layers | 13.1 MPa | 16 MPa | 1.22 | 0.96 |
| spring_lock | Spring Post | along the layers | 12.8 MPa | 16 MPa | 1.25 | 0.90 |
| rear_door | Rear Door | along the layers | 14.8 MPa | 16 MPa | 1.08 | 0.92 |
| knuckle_screw | Knuckle Seat | along the layers | 9.5 MPa | 10 MPa | 1.06 | 0.98 |
| screws_tight | M3 insert with 0.4 N m | pull | 667 N | 250 N | 0.38 | 0.38 |
| screws_tight | M3 insert with 0.2 N m (front posts) | pull | 333 N | 250 N | 0.75 | 0.75 |
| screws_tight | Lever Cover under its M2.5 head, 0.1 N m | pressure | 10.3 MPa | 10 MPa | 0.97 | 0.97 |
| screws_tight | M2.5 x 8 in the motor ring, 0.25 N m | shear of the thread | 73.8 MPa | 75 MPa | 1.02 | 1.02 |
| screws_tight | Flange nut M5 in the knuckle, 0.55 N m | pressure | 9.1 MPa | 10 MPa | 1.10 | 1.10 |

## Checked by hand

| What | By hand | Finite elements | How |
|---|---|---|---|
| Lift on the two left side screws, 100 N at one fingertip, closed | 359.8 | 370.2 | balance about the line where the foot presses (x = 3 mm): (100 N x 221 mm -203 N at the right screws x 36 mm) / 41 mm |
| Torque of the cam on the body, N m, grip 100 N, opening 70 | 2.2 | 2.2 | work: 2 fingers x (100 - 37.8 N of the springs) x 18.0 mm per radian of the cam |
| Push along the outer arm at half height, N, grip 100 N at the tips, closed | -363.5 | -367.0 | balance: sum of the two forces at the tip bearings of the arm |
| Roller pin 5 at the lever plate, grip 100 N, opening 70 | 43.9 | 40.3 | bending: 180 N x 3.0 mm x 32 / (pi x 5^3) |
| Spring post locked, pull along the post at half height | 1.2 | 1.2 | pull: 138 N / (pi x (6.75^2 - 3^2)) |
