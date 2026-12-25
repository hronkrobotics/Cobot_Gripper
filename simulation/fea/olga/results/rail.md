# Strength of OLGA Rail

> **Status: not built, not tested.** Everything here is calculated with finite elements on the final CAD.

The number to look at is the margin: allowed stress divided by the highest stress more than 1 mm away from sharp edges. Above 1 is inside our limit. Accidents are compared with the yield point, where the part bends for good. All rows are in [rail.csv](rail.csv). A push such as 0/50/0 N there means: outward, toward the shell of this finger, up. Make them again with `python simulation/fea/olga/rail.py`.

**Nothing breaks in normal use.** Smallest margins: grip 100 N 1.0, grip 70 N for hours 0.6, 50 N from the side 1.0, 100 N on one finger alone 1.0, 100 N from the side against yield 1.1. Four places need care:

- **The end walls that hold the springs.** The springs pull with 55 N on each wall when the hand is wide open. At the end of the slot for the deck the plastic then sees 14 MPa along the layers and 7 across. That is fine for a short time (16 and 8). For hours we allow 10 and 5, so the wall may creep. It stays inside that limit up to an opening of about 60 mm. This place, not the grip, sets the margin of every case with an open hand.
- **The closed stop.** With the rule for the last millimeters (30 rpm, 2.4 N m) a jaw without fingers hits it with 261 N, because the springs push too. That gives 27 MPa, 16 allowed, 40 is yield. With 1.0 N m and 10 rpm it is 129 N, inside the limit. The open stop gets 158 N and is fine. Full speed is above yield at both ends.
- **The foot when one finger is blocked alone.** With all that the torque limit allows (208 N) the wall at a side screw sees 11 MPa across the layers, 8 allowed, and the metal strip 119 MPa, 90 allowed for the weaker sheet 5052. The jaw gets 152 MPa, 130 allowed. All stay below yield. Up to about 145 N everything is inside the limits.
- **The side screws of the foot.** The wall has 0.2 mm of air to the robot plate. A tight screw closes it and bends the wall for as long as the hand is mounted: 12 to 25 MPa along the layers, 10 allowed. The strip can bend a little. These are rough numbers, the high ones belong to a strip that cannot tilt.

**What breaks first from the side:** the lower round corner of the side window in the end wall, hand wide open. It is inside our limit up to about 60 N and yields at about 150 N. The melted-in inserts behind the rails are close to it: 100 N from the side pull with 430 N on one insert, and we guess that it holds 500 N for a short time. That would be about 115 N from the side.

**How far the fingertip gives way:** 0.21 mm at 50 N of grip, 1.08 mm at 50 N from the side, at the worst opening, 5 mm below the tip. All parts together, without play.

## What is not covered

- Contact is simple. These joints count as glued although they are only pressed:
  - rails on the shells over their whole length
  - ears of the motor plate on the shells, motor on three rings round its screws
  - the shells to each other in rings round the four long screws and the four dowels
  - jaw to blocks and rack in rings round the screws
- The foot on the robot plate and one shell on the other can only push, never pull. That is calculated for every load.
- Left out: the pull of the tightened screws (one case for the side screws of the foot), friction at the foot, soldered inserts, the small screw holes in the model of the whole body, heat, wear, fatigue, a hit by a fast robot.
- The deck is calculated until it lies on the springs. What a thumb pushes above 4 N goes into the springs.
- Screws, inserts and glue are calculated by formula with forces from the model. The limits for inserts in plastic (250 N for hours, 500 N short) are not measured. Pull some in a test print.
- Sharp corners and edges have no true stress in such a model. The table has the value beside them, the csv file has both.
- In some places a finer mesh still changes the stress by 10 to 40 % (column other_mesh_percent). Where that decides a margin, a smaller and finer model of the place was used.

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
| grip_100N | Front Shell | across the layers | 7.42 MPa | 8 MPa | 1.1 |
| grip_100N | Back Shell | across the layers | 6.9 MPa | 8 MPa | 1.2 |
| grip_100N | Jaw | von Mises | 71.3 MPa | 130 MPa | 1.8 |
| grip_100N | Hard Finger 80 | along the layers | 7.67 MPa | 16 MPa | 2.1 |
| grip_100N | Hard Finger 62 | along the layers | 7.26 MPa | 16 MPa | 2.2 |
| grip_70N_held | Front Shell | across the layers | 7.42 MPa | 5 MPa | 0.7 |
| grip_70N_held | Back Shell | across the layers | 6.88 MPa | 5 MPa | 0.7 |
| grip_70N_held | Hard Finger 80 | along the layers | 5.37 MPa | 10 MPa | 1.9 |
| grip_70N_held | Hard Finger 62 | along the layers | 5.08 MPa | 10 MPa | 2.0 |
| grip_70N_held | Jaw | von Mises | 48.8 MPa | 130 MPa | 2.7 |
| springs_held | Front Shell | across the layers | 7.42 MPa | 5 MPa | 0.7 |
| springs_held | Back Shell | across the layers | 6.85 MPa | 5 MPa | 0.7 |
| springs_held | Spring K44, the thick one | shear | 697 MPa | 700 MPa | 1.0 |
| springs_held | Spring K17, the thin one | shear | 608 MPa | 700 MPa | 1.1 |
| springs_held | Glue between hub and gear | mean shear | 0.64 MPa | 5 MPa | 7.8 |
| one_finger_100N | Front Shell | across the layers | 7.42 MPa | 8 MPa | 1.1 |
| one_finger_100N | Back Shell | across the layers | 6.88 MPa | 8 MPa | 1.2 |
| one_finger_100N | Foot Strips | von Mises | 58.5 MPa | 90 MPa | 1.5 |
| one_finger_100N | Jaw | von Mises | 71.3 MPa | 130 MPa | 1.8 |
| one_finger_100N | Hard Finger 80 | along the layers | 7.67 MPa | 16 MPa | 2.1 |
| one_finger_limit | Back Shell | across the layers | 11.5 MPa | 8 MPa | 0.7 |
| one_finger_limit | Foot Strips | von Mises | 119 MPa | 90 MPa | 0.8 |
| one_finger_limit | Front Shell | across the layers | 10.4 MPa | 8 MPa | 0.8 |
| one_finger_limit | Jaw | von Mises | 152 MPa | 130 MPa | 0.8 |
| one_finger_limit | Hard Finger 80 | along the layers | 15.9 MPa | 16 MPa | 1.0 |
| side_50N | Front Shell | across the layers | 7.42 MPa | 8 MPa | 1.1 |
| side_50N | Back Shell | across the layers | 7.02 MPa | 8 MPa | 1.1 |
| side_50N | M3 inserts behind the rails | pull | 218 N | 250 N | 1.1 |
| side_50N | Motor Plate | von Mises | 35.9 MPa | 90 MPa | 2.5 |
| side_50N | Blocks MGN9C | percent of the static load | 18.3 % | 50 % | 2.7 |
| side_100N | M3 inserts behind the rails | pull | 431 N | 500 N | 1.2 |
| side_100N | Back Shell | across the layers | 13.2 MPa | 20 MPa | 1.5 |
| side_100N | Front Shell | across the layers | 13 MPa | 20 MPa | 1.5 |
| side_100N | Motor Plate | von Mises | 69.8 MPa | 193 MPa | 2.8 |
| side_100N | Blocks MGN9C | percent of the static load | 36.1 % | 100 % | 2.8 |
| side_50N_finger80 | M3 inserts behind the rails | pull | 267 N | 250 N | 0.9 |
| side_50N_finger80 | Back Shell | across the layers | 7.76 MPa | 8 MPa | 1.0 |
| side_50N_finger80 | Front Shell | across the layers | 7.66 MPa | 8 MPa | 1.0 |
| side_50N_finger80 | Motor Plate | von Mises | 41.5 MPa | 90 MPa | 2.2 |
| side_50N_finger80 | Blocks MGN9C | percent of the static load | 22.9 % | 50 % | 2.2 |
| grip_100N_finger80 | Front Shell | across the layers | 7.42 MPa | 8 MPa | 1.1 |
| grip_100N_finger80 | Back Shell | across the layers | 6.91 MPa | 8 MPa | 1.2 |
| grip_100N_finger80 | Jaw | von Mises | 81.1 MPa | 130 MPa | 1.6 |
| grip_100N_finger80 | Hard Finger 80 | along the layers | 7.67 MPa | 16 MPa | 2.1 |
| grip_100N_finger80 | M3 between rack and jaw | shear | 283 N | 600 N | 2.1 |
| table_100N | Front Shell | across the layers | 7.42 MPa | 8 MPa | 1.1 |
| table_100N | Back Shell | across the layers | 6.92 MPa | 8 MPa | 1.2 |
| table_100N | M3 inserts behind the rails | pull | 177 N | 250 N | 1.4 |
| table_100N | Hard Finger 80 | along the layers | 6.55 MPa | 16 MPa | 2.4 |
| table_100N | Hard Finger 62 | along the layers | 6.27 MPa | 16 MPa | 2.5 |
| stop_slow | Front Shell | along the layers | 27.4 MPa | 16 MPa | 0.6 |
| stop_slow | Back Shell | along the layers | 21.8 MPa | 16 MPa | 0.7 |
| stop_slow | M3 of the Motor Plate in the slots | shear | 111 N | 200 N | 1.8 |
| stop_slow | Glue between hub and gear | mean shear | 2.77 MPa | 5 MPa | 1.8 |
| stop_slow | M2.5 in the hub | shear | 142 N | 300 N | 2.1 |
| motor_7Nm | Front Shell | along the layers | 32.1 MPa | 40 MPa | 1.2 |
| motor_7Nm | Back Shell | along the layers | 25.6 MPa | 40 MPa | 1.6 |
| motor_7Nm | Glue between hub and gear | mean shear | 3.22 MPa | 10 MPa | 3.1 |
| motor_7Nm | M3 of the Motor Plate in the slots | shear | 128 N | 400 N | 3.1 |
| motor_7Nm | M2.5 in the hub | shear | 164 N | 600 N | 3.6 |
| stop_fast | Front Shell | across the layers | 30.2 MPa | 20 MPa | 0.7 |
| stop_fast | Back Shell | across the layers | 29.8 MPa | 20 MPa | 0.7 |
| stop_fast | Glue between hub and gear | mean shear | 8.51 MPa | 10 MPa | 1.2 |
| stop_fast | M2.5 in the hub | shear | 434 N | 600 N | 1.4 |
| stop_fast | M3 of the Motor Plate in the slots | shear | 225 N | 400 N | 1.8 |
| deck | Deck | von Mises | 110 MPa | 90 MPa | 0.8 |
| lip | Front Shell | across the layers | 8.07 MPa | 8 MPa | 1.0 |
| foot_tightened | Foot Strips | von Mises | 278 MPa | 90 MPa | 0.3 |
| foot_tightened | Back Shell | along the layers | 25.4 MPa | 10 MPa | 0.4 |
| foot_tightened | Front Shell | along the layers | 25.2 MPa | 10 MPa | 0.4 |
| spring_seats | Nose | across the layers | 2.06 MPa | 5 MPa | 2.4 |
| spring_seats | Spring Plug | across the layers | 1.43 MPa | 5 MPa | 3.5 |

Accident cases (side_100N, motor_7Nm, stop_fast) are compared with yield, all others with our own limits.

## Checked by hand

| What | By hand | Model |
|---|---|---|
| Deck as a beam on two ends, 50 N in the middle, not touching the springs: bend = F L^3 / (48 E I) | 50 x 151^3 / (48 x 69000 x 8.04) = 6.49 mm | 6.22 mm |
| Tongue of the Deck as a beam held at one end, bent by 0.45 mm: F = 3 E I d / L^3 | 3 x 69000 x 1.00 x 0.45 / 32^3 = 2.84 N, stress 6 F L / (b t^2) = 91 MPa | 2.81 N, 110 MPa |
| Balance of the hand, 50 N to the front at the right fingertip: the foot must hold the same force | 0, -50, 0 N | -0.0, -50.0, -0.0 N |
| Side screws, same load: moment 50 N x height, held by the screws 24 mm apart on both sides | 50 x 158 / 24 / 2 = 165 N | 172 N at the worst screw, more at the open end, because the push is 70 mm beside the middle |
| Glue of the gear, 2.43 N m: shear = T / (2 pi r^2 L) | 2430 / 2069 = 1.17 MPa | 1.18 MPa mean, up to 4.87 MPa at the ring next to the motor |
