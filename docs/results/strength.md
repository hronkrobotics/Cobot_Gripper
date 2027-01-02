<!-- written by python dev/tools/results.py, do not edit by hand -->
# Strength

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

Do the parts hold? A computer cuts each part into many small blocks and calculates how the blocks bend. This is called finite elements. The charts show how much of its limit a part uses. 100 % is the limit. What is over it is too much.

We use two limits. Work and handling are compared with our own limit. It lies far below the point where the part bends for good. Accidents have a higher limit, because after an accident the part only has to be whole. For metal and printed plastic it is the point where the part bends for good. For screws and glue it is a limit of our own, about twice the daily one.

The tables have the same numbers as a **margin**: allowed stress divided by the highest stress. A part that uses 80 % of its limit has a margin of 1.25.

| Question | State |
|---|---|
| [Do the parts of OLGA Rail hold?](#do-the-parts-of-olga-rail-hold) | final |
| [Do the parts of OLGA Link hold?](#do-the-parts-of-olga-link-hold) | final |
| [Do the parts of OLGA Iris hold?](#do-the-parts-of-olga-iris-hold) | final |
| [How far does a fingertip give way?](#how-far-does-a-fingertip-give-way) | final |
| [Does our strength program calculate correctly?](#does-our-strength-program-calculate-correctly) | final |

<!-- made from strength_rail=2c518a90fe2d:final -->
## Do the parts of OLGA Rail hold?

State: **final.**

**For a builder:** At work 2 of 8 loads go over our limit: the front shell uses 103 % of it (load: only the springs, always).

These loads are too much. Avoid them:

- **Only the springs, always:** front shell (103 %) and back shell (101 %). Lasting damage starts at about 3.9 times this load. These are the two end walls that hold the springs, and only while the hand is wide open. Close the hand when it has nothing to do.
- **Grip 70 N for hours:** front shell (102 %). Lasting damage starts at about 3.9 times this load. It comes from the springs, the grip adds nothing to it. So do not hold a very wide part for days.
- **Side screw, after weeks:** back shell (160 %) and front shell (159 %). Lasting damage starts at about 2.5 times this load. The wall stays bent as long as the hand is mounted. Look at it now and then.
- **Side screw, first day:** back shell (142 %) and front shell (141 %). Lasting damage starts at about 1.7 times this load. The screw closes the small gap to the robot plate and bends the wall.
- **Slow stop, motor pushes on:** back shell (126 %) and front shell (125 %). Lasting damage starts at about 1.9 times this load. This is a hand without fingers and a program that keeps pushing with 2.4 N m. Our own firmware lets go earlier, see [the closed stop](design_experiments.md#how-hard-does-olga-rail-hit-its-closed-stop). With fingers the pads meet first.
- **Deck clicks in:** deck (123 %). Lasting damage starts at about 1.7 times this load. This lasts only for the moment when the deck clicks in.
- **One finger, full force:** jaw (117 %). Lasting damage starts at about 1.8 times this load. Let the part stand free between both fingers, then both carry the same.
- **Motor 7 N m, one finger:** jaw (174 %), 80 mm finger (128 %), 62 mm finger (121 %) and 3 more. One time is enough to bend or break: jaw, 80 mm finger, 62 mm finger and glue of the foot strips. The torque limit in the firmware must keep the motor away from this. Test the limit before the first real grip.
- **Stop at full speed:** front shell (139 %) and back shell (137 %). One time is enough to bend or break: front shell and back shell. The slow zone before both ends must keep the fingers away from this. It works only after homing.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_daily_dark.svg">
  <img src="img/strength_rail_daily_light.svg" width="520" alt="OLGA Rail. Work: 2 of 31 parts are over our limit. Used share of the limit: front shell 103% (only the springs, always), back shell 101% (only the springs, always), thick spring 100% (only the springs, always), inserts behind the rails 92% (50 N side, long finger), thin spring 87% (only the springs, always), jaw 63% (grip 100 N, long finger), 80 mm finger 54% (grip 70 N for hours), 62 mm finger 51% (grip 70 N for hours).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_special_dark.svg">
  <img src="img/strength_rail_special_light.svg" width="520" alt="OLGA Rail. Stops, screws and handling: 5 of 7 loads are over our limit. Used share of the limit: back shell 160% (side screw, after weeks), back shell 142% (side screw, first day), back shell 126% (slow stop, motor pushes on), deck 123% (deck clicks in), jaw 117% (one finger, full force), front shell 98% (thumb on the lip), nose 42% (spring seats, always).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_accident_dark.svg">
  <img src="img/strength_rail_accident_light.svg" width="520" alt="OLGA Rail. Accidents: 2 of 5 loads are too much. Used share of the limit: jaw 174% (motor 7 N m, one finger), front shell 139% (stop at full speed), jaw 86% (motor 7 N m on a part), inserts behind the rails 73% (100 N from the side), back shell 55% (motor 7 N m, stop).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_body_dark.svg">
  <img src="img/strength_rail_body_light.svg" width="520" alt="Body of OLGA Rail with 100 N from the side. The stress is highest at the lower corner of the window for the jaw.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_finger_dark.svg">
  <img src="img/strength_rail_finger_light.svg" width="520" alt="Hard finger that takes all the force alone. The stress is highest in the thin blade over the foot.">
</picture>
</p>

**How far to trust it:** Good for finding the weak place, weaker for the exact value. We compared the stress with a second model that has blocks of another size. For the weakest parts the largest difference was 17 % (front shell), over all places that use more than a third of their limit 23 % (back shell). Beside a sharp edge the calculated stress grows with finer blocks and is no true value. We leave the last 1 mm out and list it below. One of these values is a true one. With it one more place is over the limit: foot strips with 0.78 instead of 1.00 (motor 7 N m, one finger). The strength of the printed plastic is a careful guess until somebody breaks test bars. Many screwed joints count as glued. Heat, wear, bad prints and a hit by a fast robot are not in it.

<details><summary>All numbers of the charts, and every part that is over its limit</summary>

| Load | Part | Stress | Open | Calculated | Allowed | Margin |
|---|---|---|---|---|---|---:|
| only the springs, all the time | Front Shell | across the layers | 140 mm | 5.11 MPa | 5 MPa | 0.98 |
| only the springs, all the time | Back Shell | across the layers | 140 mm | 5.01 MPa | 5 MPa | 0.99 |
| only the springs, all the time | Spring K44, the thick one | shear | 140 mm | 697 MPa | 700 MPa | 1.00 |
| only the springs, all the time | Spring K17, the thin one | shear | 140 mm | 608 MPa | 700 MPa | 1.15 |
| only the springs, all the time | M3 of the Motor Plate in the slots | shear | 140 mm | 25.7 N | 200 N | 7.79 |
| grip 70 N at both fingertips for hours | Front Shell | across the layers | 140 mm | 5.09 MPa | 5 MPa | 0.98 |
| grip 70 N at both fingertips for hours | Back Shell | across the layers | 140 mm | 5 MPa | 5 MPa | 1.00 |
| grip 70 N at both fingertips for hours | Hard Finger 80 | along the layers | 0 mm | 5.37 MPa | 10 MPa | 1.86 |
| grip 70 N at both fingertips for hours | Hard Finger 62 | along the layers | 0 mm | 5.08 MPa | 10 MPa | 1.97 |
| grip 70 N at both fingertips for hours | Jaw | von Mises | 0 mm | 48.6 MPa | 130 MPa | 2.68 |
| 50 N at one fingertip of the long finger 80 across the grip | M3 inserts behind the rails | pull | 140 mm | 228 N | 250 N | 1.10 |
| 50 N at one fingertip of the long finger 80 across the grip | Back Shell | across the layers | 140 mm | 7.09 MPa | 8 MPa | 1.13 |
| 50 N at one fingertip of the long finger 80 across the grip | Front Shell | across the layers | 140 mm | 7.04 MPa | 8 MPa | 1.14 |
| 50 N at one fingertip of the long finger 80 across the grip | Motor Plate | von Mises | 0 mm | 42.5 MPa | 90 MPa | 2.12 |
| 50 N at one fingertip of the long finger 80 across the grip | Blocks MGN9C | percent of the static load | 0 mm | 23 % | 50 % | 2.18 |
| 50 N at one fingertip across the grip: front, rear, up, down | Back Shell | across the layers | 140 mm | 6.08 MPa | 8 MPa | 1.32 |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | across the layers | 140 mm | 6.04 MPa | 8 MPa | 1.33 |
| 50 N at one fingertip across the grip: front, rear, up, down | M3 inserts behind the rails | pull | 140 mm | 187 N | 250 N | 1.34 |
| 50 N at one fingertip across the grip: front, rear, up, down | Motor Plate | von Mises | 0 mm | 36.7 MPa | 90 MPa | 2.45 |
| 50 N at one fingertip across the grip: front, rear, up, down | Jaw | von Mises | 140 mm | 48.3 MPa | 130 MPa | 2.69 |
| 100 N presses the hand onto the table, on both tips or on one | Front Shell | across the layers | 140 mm | 5.12 MPa | 8 MPa | 1.56 |
| 100 N presses the hand onto the table, on both tips or on one | M3 inserts behind the rails | pull | 140 mm | 159 N | 250 N | 1.57 |
| 100 N presses the hand onto the table, on both tips or on one | Back Shell | across the layers | 140 mm | 5.02 MPa | 8 MPa | 1.59 |
| 100 N presses the hand onto the table, on both tips or on one | Hard Finger 80 | along the layers | 0 mm | 6.55 MPa | 16 MPa | 2.44 |
| 100 N presses the hand onto the table, on both tips or on one | Hard Finger 62 | along the layers | 0 mm | 6.27 MPa | 16 MPa | 2.55 |
| grip 100 N at both fingertips | Front Shell | across the layers | 140 mm | 5.09 MPa | 8 MPa | 1.57 |
| grip 100 N at both fingertips | Back Shell | across the layers | 140 mm | 5 MPa | 8 MPa | 1.60 |
| grip 100 N at both fingertips | Jaw | von Mises | 0 mm | 70.9 MPa | 130 MPa | 1.83 |
| grip 100 N at both fingertips | Hard Finger 80 | along the layers | 0 mm | 7.67 MPa | 16 MPa | 2.09 |
| grip 100 N at both fingertips | Hard Finger 62 | along the layers | 0 mm | 7.26 MPa | 16 MPa | 2.20 |
| 100 N at the tip of one finger, the other one touches nothing | Front Shell | across the layers | 140 mm | 5.11 MPa | 8 MPa | 1.57 |
| 100 N at the tip of one finger, the other one touches nothing | Back Shell | across the layers | 140 mm | 5.01 MPa | 8 MPa | 1.60 |
| 100 N at the tip of one finger, the other one touches nothing | Jaw | von Mises | 0 mm | 70.9 MPa | 130 MPa | 1.83 |
| 100 N at the tip of one finger, the other one touches nothing | Hard Finger 80 | along the layers | 0 mm | 7.67 MPa | 16 MPa | 2.09 |
| 100 N at the tip of one finger, the other one touches nothing | Hard Finger 62 | along the layers | 0 mm | 7.26 MPa | 16 MPa | 2.20 |
| grip 100 N at both fingertips of the long fingers 80 | Front Shell | across the layers | 140 mm | 5.08 MPa | 8 MPa | 1.57 |
| grip 100 N at both fingertips of the long fingers 80 | Back Shell | across the layers | 140 mm | 5 MPa | 8 MPa | 1.60 |
| grip 100 N at both fingertips of the long fingers 80 | Jaw | von Mises | 0 mm | 81.1 MPa | 130 MPa | 1.60 |
| grip 100 N at both fingertips of the long fingers 80 | Hard Finger 80 | along the layers | 0 mm | 7.67 MPa | 16 MPa | 2.09 |
| grip 100 N at both fingertips of the long fingers 80 | M3 between rack and jaw | shear | 140 mm | 282 N | 600 N | 2.13 |
| a side screw after weeks: the plastic has crept to half of its stiffness | Back Shell | along the layers |  | 15.9 MPa | 10 MPa | 0.63 |
| a side screw after weeks: the plastic has crept to half of its stiffness | Front Shell | along the layers |  | 15.9 MPa | 10 MPa | 0.63 |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Back Shell | along the layers |  | 22.7 MPa | 16 MPa | 0.71 |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Front Shell | along the layers |  | 22.5 MPa | 16 MPa | 0.71 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Back Shell | along the layers | 0 mm | 20.1 MPa | 16 MPa | 0.80 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Front Shell | along the layers | 0 mm | 19.9 MPa | 16 MPa | 0.80 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | M3 of the Motor Plate in the slots | shear | 0 mm | 121 N | 200 N | 1.65 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Glue between hub and gear | mean shear | 0 mm | 3 MPa | 5 MPa | 1.67 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | M2.5 in the hub | shear | 0 mm | 153 N | 300 N | 1.96 |
| tongue of the deck while it clicks in, bent as far as its bump stands out | Deck | von Mises |  | 110 MPa | 90 MPa | 0.82 |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Jaw | von Mises | 0 mm | 151 MPa | 130 MPa | 0.86 |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 80 | along the layers | 140 mm | 15.9 MPa | 16 MPa | 1.00 |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 62 | along the layers | 140 mm | 15.1 MPa | 16 MPa | 1.06 |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Front Shell | across the layers | 140 mm | 5.96 MPa | 8 MPa | 1.34 |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | M3 between rack and jaw | shear | 70 mm | 435 N | 600 N | 1.38 |
| thumb presses 50 N on the lip beside the slot | Front Shell | across the layers |  | 7.81 MPa | 8 MPa | 1.02 |
| springs pull on the Nose, hand open for ever | Nose | across the layers |  | 2.06 MPa | 5 MPa | 2.42 |
| springs pull on the Spring Plug, hand open for ever | Spring Plug | across the layers |  | 1.43 MPa | 5 MPa | 3.50 |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Jaw | von Mises | 140 mm | 479 MPa | 276 MPa | 0.58 |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 80 | along the layers | 140 mm | 51 MPa | 40 MPa | 0.78 |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 62 | along the layers | 140 mm | 48.2 MPa | 40 MPa | 0.83 |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | M3 between rack and jaw | shear | 140 mm | 1411 N | 1200 N | 0.85 |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Glue of a Foot Strip | shear | 140 mm | 11.1 MPa | 10 MPa | 0.90 |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | M3 of the Motor Plate in the slots | shear | 140 mm | 409 N | 400 N | 0.98 |
| full speed into a stop, the motor pushes on (accident) | Front Shell | across the layers | 140 mm | 27.8 MPa | 20 MPa | 0.72 |
| full speed into a stop, the motor pushes on (accident) | Back Shell | across the layers | 140 mm | 27.4 MPa | 20 MPa | 0.73 |
| full speed into a stop, the motor pushes on (accident) | Glue between hub and gear | mean shear | 140 mm | 8.51 MPa | 10 MPa | 1.18 |
| full speed into a stop, the motor pushes on (accident) | M3 of the Motor Plate in the slots | shear | 0 mm | 306 N | 400 N | 1.31 |
| full speed into a stop, the motor pushes on (accident) | M2.5 in the hub | shear | 140 mm | 434 N | 600 N | 1.38 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Jaw | von Mises | 140 mm | 235 MPa | 276 MPa | 1.17 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 80 | along the layers | 140 mm | 25.5 MPa | 40 MPa | 1.57 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 62 | along the layers | 140 mm | 24.1 MPa | 40 MPa | 1.66 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | M3 between rack and jaw | shear | 140 mm | 695 N | 1200 N | 1.73 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | M3 of the Motor Plate in the slots | shear | 0 mm | 184 N | 400 N | 2.18 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | M3 inserts behind the rails | pull | 140 mm | 362 N | 500 N | 1.38 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Back Shell | across the layers | 140 mm | 12.1 MPa | 20 MPa | 1.65 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Front Shell | across the layers | 140 mm | 11.9 MPa | 20 MPa | 1.67 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Motor Plate | von Mises | 0 mm | 71.7 MPa | 193 MPa | 2.69 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Blocks MGN9C | percent of the static load | 0 mm | 36.2 % | 100 % | 2.76 |
| 7 N m of the motor against a stop (accident) | Back Shell | along the layers | 0 mm | 21.7 MPa | 40 MPa | 1.85 |
| 7 N m of the motor against a stop (accident) | Front Shell | along the layers | 0 mm | 21.5 MPa | 40 MPa | 1.86 |
| 7 N m of the motor against a stop (accident) | M3 of the Motor Plate in the slots | shear | 0 mm | 130 N | 400 N | 3.08 |
| 7 N m of the motor against a stop (accident) | Glue between hub and gear | mean shear | 140 mm | 3.22 MPa | 10 MPa | 3.11 |
| 7 N m of the motor against a stop (accident) | M2.5 in the hub | shear | 140 mm | 164 N | 600 N | 3.65 |

</details>

<details><summary>Sharp edges: 72 values over the limit that the margin leaves out, 1 of them is real</summary>

| Load | Part | Stress | At the edge | Allowed | Margin beside it | What it means |
|---|---|---|---|---|---:|---|
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Foot Strips | von Mises | 244 MPa | 193 MPa | 1.00 | real, about the same as beside it |
| a side screw after weeks: the plastic has crept to half of its stiffness | Front Shell | along the layers | 54.6 MPa | 10 MPa | 0.63 | no true value, grows with finer blocks |
| a side screw after weeks: the plastic has crept to half of its stiffness | Back Shell | along the layers | 52.6 MPa | 10 MPa | 0.63 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Jaw | von Mises | 1001 MPa | 276 MPa | 0.58 | no true value, grows with finer blocks |
| 50 N at one fingertip of the long finger 80 across the grip | Back Shell | across the layers | 28.4 MPa | 8 MPa | 1.13 | no true value, grows with finer blocks |
| a side screw after weeks: the plastic has crept to half of its stiffness | Front Shell | across the layers | 17 MPa | 5 MPa | 0.75 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Front Shell | across the layers | 26.5 MPa | 8 MPa | 0.74 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Back Shell | across the layers | 62.5 MPa | 20 MPa | 0.73 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 80 | along the layers | 125 MPa | 40 MPa | 0.78 | no true value, grows with finer blocks |
| a side screw after weeks: the plastic has crept to half of its stiffness | Back Shell | across the layers | 15.4 MPa | 5 MPa | 0.73 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Back Shell | across the layers | 24.5 MPa | 8 MPa | 0.87 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 80 | across the layers | 60.8 MPa | 20 MPa | 0.85 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Back Shell | across the layers | 24.2 MPa | 8 MPa | 0.72 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Front Shell | across the layers | 58.7 MPa | 20 MPa | 0.72 | no true value, grows with finer blocks |
| only the springs, all the time | Back Shell | across the layers | 14.6 MPa | 5 MPa | 1.00 | no true value, grows with finer blocks |
| only the springs, all the time | Front Shell | across the layers | 14.5 MPa | 5 MPa | 0.98 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Back Shell | across the layers | 22.9 MPa | 8 MPa | 1.32 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Front Shell | along the layers | 114 MPa | 40 MPa | 0.76 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Back Shell | along the layers | 114 MPa | 40 MPa | 0.76 | no true value, grows with finer blocks |
| grip 70 N at both fingertips for hours | Back Shell | across the layers | 14.2 MPa | 5 MPa | 1.00 | no true value, grows with finer blocks |
| grip 70 N at both fingertips for hours | Front Shell | across the layers | 14 MPa | 5 MPa | 0.98 | no true value, grows with finer blocks |
| 50 N at one fingertip of the long finger 80 across the grip | Front Shell | across the layers | 22.1 MPa | 8 MPa | 1.14 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Front Shell | along the layers | 43.6 MPa | 16 MPa | 0.80 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Back Shell | along the layers | 43.4 MPa | 16 MPa | 0.80 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 62 | along the layers | 108 MPa | 40 MPa | 0.83 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Front Shell | across the layers | 21.6 MPa | 8 MPa | 0.87 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Front Shell | along the layers | 41.7 MPa | 16 MPa | 0.71 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Back Shell | along the layers | 39.8 MPa | 16 MPa | 0.71 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 80 | along the layers | 39 MPa | 16 MPa | 1.00 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Jaw | von Mises | 309 MPa | 130 MPa | 0.86 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 80 | across the layers | 19 MPa | 8 MPa | 1.09 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Back Shell | across the layers | 47.2 MPa | 20 MPa | 1.65 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | across the layers | 17.9 MPa | 8 MPa | 1.33 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Back Shell | across the layers | 17.6 MPa | 8 MPa | 1.59 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 62 | along the layers | 33.9 MPa | 16 MPa | 1.06 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Front Shell | across the layers | 15.1 MPa | 8 MPa | 1.56 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Front Shell | across the layers | 36.7 MPa | 20 MPa | 1.67 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Back Shell | across the layers | 14.4 MPa | 8 MPa | 1.60 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Front Shell | across the layers | 14.3 MPa | 8 MPa | 1.57 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Jaw | von Mises | 489 MPa | 276 MPa | 1.17 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Back Shell | across the layers | 14.2 MPa | 8 MPa | 1.60 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Front Shell | across the layers | 14.1 MPa | 8 MPa | 1.34 | no true value, grows with finer blocks |
| grip 100 N at both fingertips | Back Shell | across the layers | 14 MPa | 8 MPa | 1.60 | no true value, grows with finer blocks |
| grip 100 N at both fingertips of the long fingers 80 | Back Shell | across the layers | 13.9 MPa | 8 MPa | 1.60 | no true value, grows with finer blocks |
| grip 100 N at both fingertips | Front Shell | across the layers | 13.8 MPa | 8 MPa | 1.57 | no true value, grows with finer blocks |
| grip 100 N at both fingertips of the long fingers 80 | Front Shell | across the layers | 13.7 MPa | 8 MPa | 1.57 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 62 | across the layers | 33.8 MPa | 20 MPa | 0.95 | no true value, grows with finer blocks |
| grip 70 N at both fingertips for hours | Front Shell | along the layers | 15.7 MPa | 10 MPa | 1.17 | no true value, grows with finer blocks |
| grip 70 N at both fingertips for hours | Back Shell | along the layers | 15.7 MPa | 10 MPa | 1.16 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 80 | along the layers | 62.4 MPa | 40 MPa | 1.57 | no true value, grows with finer blocks |
| only the springs, all the time | Front Shell | along the layers | 15.4 MPa | 10 MPa | 1.15 | no true value, grows with finer blocks |
| only the springs, all the time | Back Shell | along the layers | 15.4 MPa | 10 MPa | 1.15 | no true value, grows with finer blocks |
| 50 N at one fingertip of the long finger 80 across the grip | Back Shell | along the layers | 24.4 MPa | 16 MPa | 1.42 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 80 | across the layers | 30.4 MPa | 20 MPa | 1.70 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Motor Plate | von Mises | 287 MPa | 193 MPa | 2.80 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 62 | along the layers | 54.2 MPa | 40 MPa | 1.66 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 62 | across the layers | 10.6 MPa | 8 MPa | 1.21 | no true value, grows with finer blocks |
| 7 N m of the motor against a stop (accident) | Back Shell | across the layers | 26.3 MPa | 20 MPa | 2.02 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Rack | von Mises | 769 MPa | 600 MPa | 3.70 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Motor Plate | von Mises | 115 MPa | 90 MPa | 3.29 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Back Shell | along the layers | 20.1 MPa | 16 MPa | 1.64 | no true value, grows with finer blocks |
| grip 100 N at both fingertips of the long fingers 80 | Jaw | von Mises | 161 MPa | 130 MPa | 1.60 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Front Shell | across the layers | 23.5 MPa | 20 MPa | 1.07 | no true value, grows with finer blocks |
| 7 N m of the motor against a stop (accident) | Front Shell | along the layers | 46.9 MPa | 40 MPa | 1.86 | no true value, grows with finer blocks |
| 7 N m of the motor against a stop (accident) | Back Shell | along the layers | 46.8 MPa | 40 MPa | 1.85 | no true value, grows with finer blocks |
| 7 N m of the motor against a stop (accident) | Front Shell | across the layers | 23.4 MPa | 20 MPa | 2.00 | no true value, grows with finer blocks |
| 50 N at one fingertip of the long finger 80 across the grip | Front Shell | along the layers | 18.3 MPa | 16 MPa | 1.44 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | along the layers | 17.8 MPa | 16 MPa | 1.66 | no true value, grows with finer blocks |
| grip 100 N at both fingertips | Jaw | von Mises | 144 MPa | 130 MPa | 1.83 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Jaw | von Mises | 144 MPa | 130 MPa | 1.83 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Back Shell | across the layers | 22 MPa | 20 MPa | 1.21 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Back Shell | along the layers | 16.1 MPa | 16 MPa | 1.81 | no true value, grows with finer blocks |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 20 loads: 8 from work, 7 from stops, screws and handling, 5 accidents. The table under the charts describes each one |
| **Settings** | Hand 0, 70, 100, 140 mm open, the worst one counts<br>Stress nearer than 1 mm to a sharp edge does not count for the margin. The table of the sharp edges lists it<br>Printed PET-CF: 16 MPa along the layers and 8 across them for a short time<br>Printed PET-CF: 10 MPa along the layers and 5 across them for hours<br>Printed PET-CF: 40 MPa along the layers and 20 across them before it bends for good |
| **Number of runs** | 481 results for 34 parts. One model has 43,986 to 287,760 numbers to find |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `457e2ebc` |
| **Program** | [rail.py](../../dev/simulation/fea/olga/rail.py) with our own [finite element program](../../dev/simulation/fea/README.md) |
| **Raw data** | [rail.json](../../dev/simulation/fea/olga/results/rail.json), [numbers_fea_rail.json](../../dev/simulation/fea/olga/results/numbers_fea_rail.json) |
| **Make it again** | `python dev/simulation/fea/olga/rail.py` |

</details>

More: [all parts, and what is not covered](../../dev/simulation/fea/olga/results/rail.md), [how the stress is judged](../../dev/simulation/fea/README.md#how-the-stress-is-judged).

<!-- made from strength_link=893bf75f1920:final -->
## Do the parts of OLGA Link hold?

State: **final.**

**For a builder:** At work 6 of 11 loads go over our limit: the outer arm at its pins uses 129 % of it (load: 70 N for hours, long finger).

These loads are too much. Avoid them:

- **70 N for hours, long finger:** outer arm at its pins (129 %). Lasting damage starts at about 3.1 times this load.
- **Grip 70 N for hours:** outer arm at its pins (119 %). Lasting damage starts at about 3.3 times this load.
- **Grip 100 N, long finger:** front bearing (116 %). Lasting damage starts at about 1.7 times this load.
- **100 N on one long finger:** front bearing (116 %). Lasting damage starts at about 1.7 times this load.
- **Grip 100 N:** front bearing (104 %). Lasting damage starts at about 1.9 times this load.
- **100 N on one finger:** front bearing (104 %). Lasting damage starts at about 1.9 times this load.
- **Screws tightened:** M3 inserts, 0.4 N m (267 %), M3 inserts, 0.2 N m (134 %) and lever cover (104 %). This is enough for lasting damage. The plastic creeps under a tight screw. So tighten the screws again after a day and after a week, the guide lists which ones.
- **Stop at full speed:** motor plate slips (591 %). The plate slips on its screws, and the fingers lose their zero.
- **Motor 7 N m, stop:** motor plate slips (144 %). The plate slips on its screws, and the fingers lose their zero.
- **One finger, full force:** front bearing (140 %) and side screws of the foot (110 %). One time is enough to bend or break: front bearing and side screws of the foot.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_link_daily_dark.svg">
  <img src="img/strength_link_daily_light.svg" width="520" alt="OLGA Link. Work: 2 of 25 parts are over our limit. Used share of the limit: outer arm at its pins 129% (70 N for hours, long finger), front bearing 116% (grip 100 N, long finger), outer arm 99% (70 N for hours, long finger), inner arm 99% (70 N for hours, long finger), front shell 93% (100 N on one long finger), inner arm at its pins 90% (70 N for hours, long finger), spring 88% (only the springs, always), side screws of the foot 81% (100 N on one long finger).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_link_special_dark.svg">
  <img src="img/strength_link_special_light.svg" width="520" alt="OLGA Link. Stops, screws and handling: 1 of 6 loads is over our limit. Used share of the limit: M3 inserts, 0.4 N m 267% (screws tightened), motor plate slips 96% (slow stop, motor pushes on), knuckle seat 95% (finger screw, always), rear door 93% (thumb on the rear door), spring tube 83% (spring locked, assembly), spring post 81% (spring at work, always).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_link_accident_dark.svg">
  <img src="img/strength_link_accident_light.svg" width="520" alt="OLGA Link. Accidents: 3 of 5 loads are too much. Used share of the limit: motor plate slips 591% (stop at full speed), motor plate slips 144% (motor 7 N m, stop), front bearing 140% (one finger, full force), knuckle seat 61% (100 N side, long), front bearing 59% (100 N from the side).">
</picture>
</p>

**How far to trust it:** Good for finding the weak place, weaker for the exact value. We compared the stress with a second model that has blocks of another size. For the weakest parts the largest difference was 19 % (outer arm at its pins), over all places that use more than a third of their limit 63 % (sleeves). Beside a sharp edge the calculated stress grows with finer blocks and is no true value. We leave the last 2 mm out and list it below. A few of these values are true ones. With them more places are over the limit: outer arm with 0.79 instead of 1.13 (grip 70 N for hours), outer arm at its pins with 0.82 instead of 1.12 (only the springs, always), outer arm with 0.84 instead of 1.20 (only the springs, always), outer arm at its pins with 0.90 instead of 1.10 (70 N for hours, long finger), outer arm at its pins with 0.91 instead of 1.01 (grip 100 N, long finger) and outer arm at its pins with 0.91 instead of 1.01 (100 N on one long finger). The strength of the printed plastic is a careful guess until somebody breaks test bars. Many screwed joints count as glued. Heat, wear, bad prints and a hit by a fast robot are not in it.

<details><summary>All numbers of the charts, and every part that is over its limit</summary>

| Load | Part | Stress | Open | Calculated | Allowed | Margin |
|---|---|---|---|---|---|---:|
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm, skin on its glued pins | across the layers | 134 mm | 6.43 MPa | 5 MPa | 0.78 |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm | along the layers | 134 mm | 9.89 MPa | 10 MPa | 1.01 |
| hard finger 80: grip 70 N at both fingertips for hours | Inner Arm | along the layers | 0 mm | 9.86 MPa | 10 MPa | 1.01 |
| hard finger 80: grip 70 N at both fingertips for hours | Inner Arm, skin on its glued pins | across the layers | 134 mm | 4.47 MPa | 5 MPa | 1.12 |
| hard finger 80: grip 70 N at both fingertips for hours | Knuckle Seat | along the layers | 134 mm | 7.7 MPa | 10 MPa | 1.30 |
| grip 70 N at both fingers for hours | Outer Arm, skin on its glued pins | across the layers | 134 mm | 5.91 MPa | 5 MPa | 0.85 |
| grip 70 N at both fingers for hours | Inner Arm | along the layers | 0 mm | 9.22 MPa | 10 MPa | 1.08 |
| grip 70 N at both fingers for hours | Outer Arm | along the layers | 134 mm | 8.83 MPa | 10 MPa | 1.13 |
| grip 70 N at both fingers for hours | Inner Arm, skin on its glued pins | across the layers | 134 mm | 3.9 MPa | 5 MPa | 1.28 |
| grip 70 N at both fingers for hours | Knuckle Seat | along the layers | 134 mm | 6.43 MPa | 10 MPa | 1.56 |
| hard finger 80: grip 100 N at both fingertips | Bearing 688, front pivot of the inner arm | load of one ball |  | 457 N | 394 N | 0.86 |
| hard finger 80: grip 100 N at both fingertips | Outer Arm, skin on its glued pins | across the layers | 134 mm | 7.93 MPa | 8 MPa | 1.01 |
| hard finger 80: grip 100 N at both fingertips | Inner Arm | along the layers | 0 mm | 13.6 MPa | 16 MPa | 1.17 |
| hard finger 80: grip 100 N at both fingertips | Outer Arm | along the layers | 134 mm | 12.9 MPa | 16 MPa | 1.24 |
| hard finger 80: grip 100 N at both fingertips | Knuckle Seat | along the layers | 134 mm | 12.4 MPa | 16 MPa | 1.29 |
| hard finger 80: 100 N at the tip of one finger | Bearing 688, front pivot of the inner arm | load of one ball |  | 457 N | 394 N | 0.86 |
| hard finger 80: 100 N at the tip of one finger | Outer Arm, skin on its glued pins | across the layers | 134 mm | 7.93 MPa | 8 MPa | 1.01 |
| hard finger 80: 100 N at the tip of one finger | Front Shell | across the layers | 0 mm | 7.37 MPa | 8 MPa | 1.09 |
| hard finger 80: 100 N at the tip of one finger | Inner Arm | along the layers | 0 mm | 13.6 MPa | 16 MPa | 1.17 |
| hard finger 80: 100 N at the tip of one finger | Outer Arm | along the layers | 134 mm | 12.9 MPa | 16 MPa | 1.24 |
| grip 100 N at both fingers, middle of the pad or fingertip | Bearing 688, front pivot of the inner arm | load of one ball |  | 409 N | 394 N | 0.96 |
| grip 100 N at both fingers, middle of the pad or fingertip | Outer Arm, skin on its glued pins | across the layers | 134 mm | 7.19 MPa | 8 MPa | 1.11 |
| grip 100 N at both fingers, middle of the pad or fingertip | Inner Arm | across the layers | 0 mm | 6.72 MPa | 8 MPa | 1.19 |
| grip 100 N at both fingers, middle of the pad or fingertip | Outer Arm | along the layers | 134 mm | 11.3 MPa | 16 MPa | 1.41 |
| grip 100 N at both fingers, middle of the pad or fingertip | Knuckle Seat | along the layers | 134 mm | 10.7 MPa | 16 MPa | 1.50 |
| 100 N at the tip of one finger, the other one touches nothing | Bearing 688, front pivot of the inner arm | load of one ball |  | 409 N | 394 N | 0.96 |
| 100 N at the tip of one finger, the other one touches nothing | Outer Arm, skin on its glued pins | across the layers | 134 mm | 7.19 MPa | 8 MPa | 1.11 |
| 100 N at the tip of one finger, the other one touches nothing | Front Shell | across the layers | 0 mm | 7.05 MPa | 8 MPa | 1.13 |
| 100 N at the tip of one finger, the other one touches nothing | Inner Arm | across the layers | 0 mm | 6.65 MPa | 8 MPa | 1.20 |
| 100 N at the tip of one finger, the other one touches nothing | M4 x 10 at the side of the foot | bending |  | 457 MPa | 600 MPa | 1.31 |
| grip 70 N and 50 N across at one fingertip together | Bearing 688, front pivot of the inner arm | load of one ball |  | 373 N | 394 N | 1.06 |
| grip 70 N and 50 N across at one fingertip together | Outer Arm, skin on its glued pins | across the layers | 134 mm | 7.12 MPa | 8 MPa | 1.12 |
| grip 70 N and 50 N across at one fingertip together | Inner Arm | across the layers | 134 mm | 6.72 MPa | 8 MPa | 1.19 |
| grip 70 N and 50 N across at one fingertip together | Knuckle Seat | along the layers | 134 mm | 12 MPa | 16 MPa | 1.34 |
| grip 70 N and 50 N across at one fingertip together | Outer Arm | along the layers | 134 mm | 10.9 MPa | 16 MPa | 1.47 |
| only the springs, all the time | Outer Arm, skin on its glued pins | across the layers | 139.9 mm | 4.46 MPa | 5 MPa | 1.12 |
| only the springs, all the time | Spring 9657K517 | shear |  | 767 MPa | 874 MPa | 1.14 |
| only the springs, all the time | Inner Arm | across the layers | 100 mm | 4.23 MPa | 5 MPa | 1.18 |
| only the springs, all the time | Outer Arm | across the layers | 70 mm | 4.16 MPa | 5 MPa | 1.20 |
| only the springs, all the time | Knuckle Seat | across the layers | 139.9 mm | 2.45 MPa | 5 MPa | 2.04 |
| hard finger 80: 50 N at one fingertip across the grip | Inner Arm | across the layers | 139.9 mm | 6.93 MPa | 8 MPa | 1.15 |
| hard finger 80: 50 N at one fingertip across the grip | Outer Arm | across the layers | 139.9 mm | 6.3 MPa | 8 MPa | 1.27 |
| hard finger 80: 50 N at one fingertip across the grip | Knuckle Seat | along the layers | 100 mm | 12.4 MPa | 16 MPa | 1.29 |
| hard finger 80: 50 N at one fingertip across the grip | Front Shell | across the layers | 0 mm | 5.72 MPa | 8 MPa | 1.40 |
| hard finger 80: 50 N at one fingertip across the grip | Bearing 688, front pivot of the inner arm | load of one ball |  | 281 N | 394 N | 1.40 |
| 50 N at one fingertip across the grip: front, rear, up, down | Inner Arm | across the layers | 139.9 mm | 6.41 MPa | 8 MPa | 1.25 |
| 50 N at one fingertip across the grip: front, rear, up, down | Bearing 688, front pivot of the inner arm | load of one ball |  | 281 N | 394 N | 1.40 |
| 50 N at one fingertip across the grip: front, rear, up, down | Outer Arm, skin on its glued pins | across the layers | 139.9 mm | 5.51 MPa | 8 MPa | 1.45 |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | across the layers | 0 mm | 5.29 MPa | 8 MPa | 1.51 |
| 50 N at one fingertip across the grip: front, rear, up, down | Outer Arm | across the layers | 100 mm | 5.23 MPa | 8 MPa | 1.53 |
| 100 N presses the hand onto the table, on both tips or on one | Back Shell | along the layers | 139.9 mm | 9.14 MPa | 16 MPa | 1.75 |
| 100 N presses the hand onto the table, on both tips or on one | Inner Arm | across the layers | 0 mm | 4.49 MPa | 8 MPa | 1.78 |
| 100 N presses the hand onto the table, on both tips or on one | Outer Arm, skin on its glued pins | across the layers | 139.9 mm | 4.46 MPa | 8 MPa | 1.79 |
| 100 N presses the hand onto the table, on both tips or on one | Outer Arm | across the layers | 70 mm | 4.16 MPa | 8 MPa | 1.92 |
| 100 N presses the hand onto the table, on both tips or on one | Bearing 688, front pivot of the inner arm | load of one ball |  | 191 N | 394 N | 2.06 |
| all screws tight, as the build guide says, nothing else pushes | M3 insert with 0.4 N m | pull |  | 667 N | 250 N | 0.38 |
| all screws tight, as the build guide says, nothing else pushes | M3 insert with 0.2 N m (front posts) | pull |  | 333 N | 250 N | 0.75 |
| all screws tight, as the build guide says, nothing else pushes | Lever Cover under its M2.5 head, 0.1 N m | pressure |  | 10.3 MPa | 10 MPa | 0.97 |
| all screws tight, as the build guide says, nothing else pushes | M2.5 x 8 in the motor ring, 0.25 N m | shear of the thread |  | 73.8 MPa | 75 MPa | 1.02 |
| all screws tight, as the build guide says, nothing else pushes | Flange nut M5 in the knuckle, 0.55 N m | pressure |  | 9.12 MPa | 10 MPa | 1.10 |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Friction under the motor plate | torque |  | 5.06 N m | 5.3 N m | 1.05 |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Outer Arm, skin on its glued pins | across the layers | 139.9 mm | 4.55 MPa | 8 MPa | 1.76 |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Lever Plate | von Mises | 139.9 mm | 101 MPa | 200 MPa | 1.97 |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Outer Arm | along the layers | 139.9 mm | 7.48 MPa | 16 MPa | 2.14 |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Inner Arm | along the layers | 139.9 mm | 7.41 MPa | 16 MPa | 2.16 |
| M5 of the finger at 0.55 N m, 550 N for ever | Knuckle Seat | along the layers |  | 9.47 MPa | 10 MPa | 1.06 |
| M5 of the finger at 0.55 N m, 550 N for ever | Pin i | von Mises |  | 1.76 MPa | 600 MPa | 340.90 |
| M5 of the finger at 0.55 N m, 550 N for ever | Pin o | von Mises |  | 0.31 MPa | 600 MPa | 1922.07 |
| thumb presses 50 N on the lower edge of the door | Rear Door | along the layers |  | 14.8 MPa | 16 MPa | 1.08 |
| spring locked short for the assembly, 138 N on the two lugs | Spring Tube | along the layers |  | 13.1 MPa | 16 MPa | 1.22 |
| spring locked short for the assembly, 138 N on the two lugs | Spring Post | along the layers |  | 12.8 MPa | 16 MPa | 1.25 |
| spring at work, 169 N for ever, line of contact 1.3 mm off the middle | Spring Post | across the layers |  | 4.04 MPa | 5 MPa | 1.24 |
| spring at work, 169 N for ever, line of contact 0 mm off the middle | Spring Tube | across the layers |  | 3.12 MPa | 5 MPa | 1.60 |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Friction under the motor plate | torque |  | 31.3 N m | 5.3 N m | 0.17 |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Bearing 688, front pivot of the inner arm | load of one ball |  | 617 N | 788 N | 1.28 |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | M4 x 10 at the side of the foot | bending |  | 582 MPa | 940 MPa | 1.62 |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Motor Plate | von Mises | 0 mm | 118 MPa | 193 MPa | 1.64 |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Back Shell | along the layers | 139.9 mm | 24.3 MPa | 40 MPa | 1.65 |
| 7 N m of the motor against the end of the groove (accident) | Friction under the motor plate | torque |  | 7.6 N m | 5.3 N m | 0.70 |
| 7 N m of the motor against the end of the groove (accident) | Bearing 688, front pivot of the inner arm | load of one ball |  | 472 N | 788 N | 1.67 |
| 7 N m of the motor against the end of the groove (accident) | Back Shell | along the layers | 139.9 mm | 19.1 MPa | 40 MPa | 2.09 |
| 7 N m of the motor against the end of the groove (accident) | M3 insert, motor plate in the back shell | bearing pressure |  | 16.4 MPa | 40 MPa | 2.45 |
| 7 N m of the motor against the end of the groove (accident) | Lever Plate | von Mises | 139.9 mm | 201 MPa | 503 MPa | 2.50 |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Bearing 688, front pivot of the inner arm | load of one ball |  | 1100 N | 788 N | 0.72 |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | M4 x 10 at the side of the foot | bending |  | 1031 MPa | 940 MPa | 0.91 |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Front Shell | across the layers | 134 mm | 17.2 MPa | 20 MPa | 1.16 |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Inner Arm | along the layers | 134 mm | 30.9 MPa | 40 MPa | 1.29 |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Knuckle Seat | along the layers | 134 mm | 29.6 MPa | 40 MPa | 1.35 |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Knuckle Seat | along the layers | 100 mm | 24.2 MPa | 40 MPa | 1.65 |
| hard finger 80: 100 N at one fingertip across the grip (accident) | M4 x 10 at the side of the foot | bending |  | 566 MPa | 940 MPa | 1.66 |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Bearing 688, front pivot of the inner arm | load of one ball |  | 459 N | 788 N | 1.72 |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Outer Arm | across the layers | 139.9 mm | 11.3 MPa | 20 MPa | 1.77 |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Inner Arm | across the layers | 139.9 mm | 11.2 MPa | 20 MPa | 1.79 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Bearing 688, front pivot of the inner arm | load of one ball |  | 459 N | 788 N | 1.72 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | M4 x 10 at the side of the foot | bending |  | 522 MPa | 940 MPa | 1.80 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Front Shell | across the layers | 0 mm | 10.3 MPa | 20 MPa | 1.95 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Inner Arm | across the layers | 139.9 mm | 9.93 MPa | 20 MPa | 2.01 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Knuckle Seat | along the layers | 100 mm | 18.6 MPa | 40 MPa | 2.16 |

</details>

<details><summary>Sharp edges: 164 values over the limit that the margin leaves out, 8 of them are real</summary>

| Load | Part | Stress | At the edge | Allowed | Margin beside it | What it means |
|---|---|---|---|---|---:|---|
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm, skin on its glued pins | across the layers | 7.09 MPa | 5 MPa | 0.78 | real, about the same as beside it |
| grip 70 N at both fingers for hours | Outer Arm, skin on its glued pins | across the layers | 6.5 MPa | 5 MPa | 0.85 | real, about the same as beside it |
| grip 70 N at both fingers for hours | Outer Arm | along the layers | 12.6 MPa | 10 MPa | 1.13 | real, about the same as beside it |
| only the springs, all the time | Outer Arm, skin on its glued pins | across the layers | 6.03 MPa | 5 MPa | 1.12 | real, about the same as beside it |
| only the springs, all the time | Outer Arm | across the layers | 5.92 MPa | 5 MPa | 1.20 | real, about the same as beside it |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm, skin on its glued pins | along the layers | 11 MPa | 10 MPa | 1.10 | real, about the same as beside it |
| hard finger 80: grip 100 N at both fingertips | Outer Arm, skin on its glued pins | across the layers | 8.76 MPa | 8 MPa | 1.01 | real, about the same as beside it |
| hard finger 80: 100 N at the tip of one finger | Outer Arm, skin on its glued pins | across the layers | 8.76 MPa | 8 MPa | 1.01 | real, about the same as beside it |
| grip 70 N at both fingers for hours | Outer Arm | across the layers | 7.35 MPa | 5 MPa | 1.21 | not known, the stress right beside it was not read |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm | along the layers | 13.9 MPa | 10 MPa | 1.01 | not known, the stress right beside it was not read |
| M5 of the finger at 0.55 N m, 550 N for ever | Knuckle Seat | along the layers | 11.7 MPa | 10 MPa | 1.06 | not known, the stress right beside it was not read |
| spring locked short for the assembly, 138 N on the two lugs | Spring Tube | along the layers | 18.2 MPa | 16 MPa | 1.22 | not known, the stress right beside it was not read |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Foot Strip | von Mises | 989 MPa | 193 MPa | 1.79 | no true value, grows with finer blocks |
| spring locked short for the assembly, 138 N on the two lugs | Spring Post | across the layers | 38.4 MPa | 8 MPa | 1.55 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Foot Strip | von Mises | 426 MPa | 90 MPa | 1.95 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Foot Strip | von Mises | 408 MPa | 90 MPa | 2.04 | no true value, grows with finer blocks |
| only the springs, all the time | Inner Arm | across the layers | 20 MPa | 5 MPa | 1.18 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Inner Arm | across the layers | 19.9 MPa | 5 MPa | 1.20 | no true value, grows with finer blocks |
| grip 70 N at both fingers for hours | Inner Arm | across the layers | 19.8 MPa | 5 MPa | 1.17 | no true value, grows with finer blocks |
| thumb presses 50 N on the middle of the door, only screws and tongue hold | Rear Door | across the layers | 27.8 MPa | 8 MPa | 2.20 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Inner Arm | across the layers | 25.9 MPa | 8 MPa | 1.15 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Back Shell | across the layers | 25.7 MPa | 8 MPa | 2.02 | no true value, grows with finer blocks |
| thumb presses 50 N on the lower edge of the door | Rear Door | across the layers | 25.3 MPa | 8 MPa | 1.23 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Inner Arm | across the layers | 25.1 MPa | 8 MPa | 1.25 | no true value, grows with finer blocks |
| only the springs, all the time | Inner Arm | along the layers | 30.9 MPa | 10 MPa | 1.32 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Foot Strip | von Mises | 276 MPa | 90 MPa | 2.78 | no true value, grows with finer blocks |
| grip 70 N at both fingers for hours | Inner Arm | along the layers | 30.1 MPa | 10 MPa | 1.08 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Inner Arm | along the layers | 29.7 MPa | 10 MPa | 1.01 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Back Shell | across the layers | 23.7 MPa | 8 MPa | 2.17 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Inner Arm | across the layers | 23.6 MPa | 8 MPa | 1.19 | no true value, grows with finer blocks |
| a cable pulls 20 N on the door | Rear Door | across the layers | 14.7 MPa | 5 MPa | 2.38 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Inner Arm | across the layers | 22.8 MPa | 8 MPa | 1.21 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Inner Arm | across the layers | 22.8 MPa | 8 MPa | 1.21 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Inner Arm | across the layers | 22.7 MPa | 8 MPa | 1.19 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Inner Arm | across the layers | 22.7 MPa | 8 MPa | 1.20 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Foot Strip | von Mises | 254 MPa | 90 MPa | 3.02 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Back Shell | across the layers | 22.6 MPa | 8 MPa | 1.50 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Back Shell | across the layers | 22.5 MPa | 8 MPa | 1.54 | no true value, grows with finer blocks |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Foot Strip | von Mises | 532 MPa | 193 MPa | 3.08 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Inner Arm | along the layers | 44 MPa | 16 MPa | 1.56 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Back Shell | across the layers | 53.9 MPa | 20 MPa | 1.77 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Foot Strip | von Mises | 240 MPa | 90 MPa | 2.98 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Inner Arm | along the layers | 42.2 MPa | 16 MPa | 1.58 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Sleeves | von Mises | 285 MPa | 110 MPa | 1.48 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Sleeves | von Mises | 285 MPa | 110 MPa | 1.48 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 0 mm off the middle | Spring Tube | across the layers | 12.7 MPa | 5 MPa | 1.60 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Foot Strip | von Mises | 489 MPa | 193 MPa | 3.35 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Inner Arm | along the layers | 40.3 MPa | 16 MPa | 1.47 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Inner Arm | across the layers | 20 MPa | 8 MPa | 1.78 | no true value, grows with finer blocks |
| spring locked short for the assembly, 138 N on the two lugs | Spring Post | along the layers | 39.2 MPa | 16 MPa | 1.25 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Sleeves | von Mises | 263 MPa | 110 MPa | 1.62 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Sleeves | von Mises | 263 MPa | 110 MPa | 1.62 | no true value, grows with finer blocks |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Back Shell | across the layers | 47 MPa | 20 MPa | 2.03 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Sleeves | von Mises | 250 MPa | 110 MPa | 1.66 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Inner Arm | along the layers | 35.9 MPa | 16 MPa | 1.26 | no true value, grows with finer blocks |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Back Shell | across the layers | 44.6 MPa | 20 MPa | 2.41 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Inner Arm | along the layers | 35.6 MPa | 16 MPa | 1.26 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Inner Arm | along the layers | 35.4 MPa | 16 MPa | 1.17 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Inner Arm | along the layers | 35.4 MPa | 16 MPa | 1.17 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Back Shell | across the layers | 17.2 MPa | 8 MPa | 2.07 | no true value, grows with finer blocks |
| spring locked short for the assembly, 138 N on the two lugs | Spring Tube | across the layers | 17.1 MPa | 8 MPa | 1.39 | no true value, grows with finer blocks |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Sleeves | von Mises | 501 MPa | 235 MPa | 2.04 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Sleeves | von Mises | 493 MPa | 235 MPa | 1.58 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Foot Strip | von Mises | 186 MPa | 90 MPa | 4.58 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Back Shell | across the layers | 40.6 MPa | 20 MPa | 2.57 | no true value, grows with finer blocks |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Inner Arm | across the layers | 15.5 MPa | 8 MPa | 2.18 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Inner Arm | along the layers | 30.9 MPa | 16 MPa | 2.12 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Outer Arm | across the layers | 14.9 MPa | 8 MPa | 1.27 | no true value, grows with finer blocks |
| thumb presses 50 N on the lower edge of the door | Rear Door | along the layers | 29.8 MPa | 16 MPa | 1.08 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 1.3 mm off the middle | Spring Tube | across the layers | 9.31 MPa | 5 MPa | 1.61 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Back Shell | across the layers | 14.4 MPa | 8 MPa | 2.03 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Front Shell | across the layers | 14.4 MPa | 8 MPa | 1.40 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 1.3 mm off the middle | Spring Tube | along the layers | 17.9 MPa | 10 MPa | 1.79 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Sleeves | von Mises | 195 MPa | 110 MPa | 2.10 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 1.3 mm off the middle | Spring Post | across the layers | 8.78 MPa | 5 MPa | 1.24 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 1.3 mm off the middle | Spring Post | along the layers | 17.5 MPa | 10 MPa | 1.67 | no true value, grows with finer blocks |
| 7 N m of the motor against the end of the groove (accident) | Sleeves | von Mises | 408 MPa | 235 MPa | 2.52 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Foot Strip | von Mises | 156 MPa | 90 MPa | 4.15 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm | across the layers | 8.54 MPa | 5 MPa | 1.13 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 0 mm off the middle | Spring Post | across the layers | 8.4 MPa | 5 MPa | 1.33 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Back Shell | along the layers | 67 MPa | 40 MPa | 1.72 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Inner Arm | across the layers | 33.2 MPa | 20 MPa | 1.43 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Back Shell | along the layers | 26.5 MPa | 16 MPa | 1.31 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Back Shell | along the layers | 26.5 MPa | 16 MPa | 1.44 | no true value, grows with finer blocks |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Foot Strip | von Mises | 319 MPa | 193 MPa | 5.71 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | across the layers | 13.2 MPa | 8 MPa | 1.51 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Sleeves | von Mises | 181 MPa | 110 MPa | 1.92 | no true value, grows with finer blocks |
| grip 70 N at both fingers for hours | Sleeves | von Mises | 179 MPa | 110 MPa | 2.31 | no true value, grows with finer blocks |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Inner Arm | across the layers | 32.5 MPa | 20 MPa | 1.79 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Outer Arm | across the layers | 12.6 MPa | 8 MPa | 1.49 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Outer Arm | across the layers | 12.6 MPa | 8 MPa | 1.49 | no true value, grows with finer blocks |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Inner Arm | along the layers | 25.1 MPa | 16 MPa | 2.16 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Outer Arm | across the layers | 12.5 MPa | 8 MPa | 1.53 | no true value, grows with finer blocks |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Inner Arm | along the layers | 62.2 MPa | 40 MPa | 3.02 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Front Shell | across the layers | 12.4 MPa | 8 MPa | 1.09 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Sleeves | von Mises | 170 MPa | 110 MPa | 2.04 | no true value, grows with finer blocks |
| 7 N m of the motor against the end of the groove (accident) | Back Shell | across the layers | 30.7 MPa | 20 MPa | 2.58 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Inner Arm | across the layers | 30.5 MPa | 20 MPa | 2.01 | no true value, grows with finer blocks |
| thumb presses 50 N on the middle of the door, only screws and tongue hold | Rear Door | along the layers | 24.2 MPa | 16 MPa | 1.88 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Back Shell | across the layers | 11.9 MPa | 8 MPa | 3.20 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Outer Arm | across the layers | 29.7 MPa | 20 MPa | 1.78 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Foot Strip | von Mises | 133 MPa | 90 MPa | 4.84 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Front Shell | across the layers | 11.8 MPa | 8 MPa | 1.13 | no true value, grows with finer blocks |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Sleeves | von Mises | 161 MPa | 110 MPa | 2.81 | no true value, grows with finer blocks |
| against the end of the groove as the programs do it: 82 N closed, 74 N open at each roller | Back Shell | across the layers | 11.6 MPa | 8 MPa | 3.06 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Outer Arm | across the layers | 11.6 MPa | 8 MPa | 1.57 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Front Shell | across the layers | 28.8 MPa | 20 MPa | 1.16 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Front Shell | along the layers | 22.8 MPa | 16 MPa | 1.57 | no true value, grows with finer blocks |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Back Shell | along the layers | 57 MPa | 40 MPa | 1.65 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Back Shell | across the layers | 11.3 MPa | 8 MPa | 3.66 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Inner Arm | along the layers | 56.1 MPa | 40 MPa | 3.10 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 0 mm off the middle | Spring Tube | along the layers | 14 MPa | 10 MPa | 2.02 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Inner Arm | along the layers | 55.7 MPa | 40 MPa | 1.29 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Front Shell | along the layers | 21.9 MPa | 16 MPa | 1.73 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Knuckle Seat | along the layers | 21.8 MPa | 16 MPa | 1.29 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Knuckle Seat | along the layers | 21.8 MPa | 16 MPa | 1.29 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Outer Arm | across the layers | 10.9 MPa | 8 MPa | 1.61 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Outer Arm | across the layers | 10.9 MPa | 8 MPa | 1.61 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Knuckle Seat | along the layers | 13.6 MPa | 10 MPa | 1.30 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Front Shell | along the layers | 52.8 MPa | 40 MPa | 1.43 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Knuckle Seat | across the layers | 6.51 MPa | 5 MPa | 1.70 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Knuckle Seat | along the layers | 51.7 MPa | 40 MPa | 1.35 | no true value, grows with finer blocks |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Front Shell | across the layers | 25.8 MPa | 20 MPa | 1.80 | no true value, grows with finer blocks |
| only the springs, all the time | Back Shell | across the layers | 6.44 MPa | 5 MPa | 4.44 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Back Shell | along the layers | 20.6 MPa | 16 MPa | 1.75 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Knuckle Seat | along the layers | 20.5 MPa | 16 MPa | 1.34 | no true value, grows with finer blocks |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Outer Arm | across the layers | 25.5 MPa | 20 MPa | 1.77 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Foot Strip | von Mises | 114 MPa | 90 MPa | 5.66 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Inner Arm, skin on its glued pins | along the layers | 12.7 MPa | 10 MPa | 1.59 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Outer Arm | along the layers | 20.3 MPa | 16 MPa | 1.24 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Outer Arm | along the layers | 20.3 MPa | 16 MPa | 1.24 | no true value, grows with finer blocks |
| spring at work, 169 N for ever, line of contact 0 mm off the middle | Spring Post | along the layers | 12.6 MPa | 10 MPa | 1.84 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Knuckle Seat | along the layers | 20.1 MPa | 16 MPa | 1.29 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Knuckle Seat | across the layers | 10 MPa | 8 MPa | 1.67 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Knuckle Seat | across the layers | 10 MPa | 8 MPa | 1.67 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Outer Arm | along the layers | 19.3 MPa | 16 MPa | 1.67 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Front Shell | along the layers | 19.3 MPa | 16 MPa | 1.92 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Outer Arm | along the layers | 48 MPa | 40 MPa | 1.50 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit allows: 500 N at its roller (accident) | Knuckle Seat | across the layers | 23.8 MPa | 20 MPa | 1.72 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Back Shell | along the layers | 18.8 MPa | 16 MPa | 1.90 | no true value, grows with finer blocks |
| hard finger 80: 50 N at one fingertip across the grip | Back Shell | along the layers | 18.8 MPa | 16 MPa | 1.90 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Front Shell | across the layers | 23.5 MPa | 20 MPa | 1.95 | no true value, grows with finer blocks |
| hard finger 80: 100 N at one fingertip across the grip (accident) | Sleeves | von Mises | 273 MPa | 235 MPa | 2.75 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Knuckle Seat | along the layers | 18.6 MPa | 16 MPa | 1.50 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Knuckle Seat | along the layers | 18.6 MPa | 16 MPa | 1.50 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Front Shell | along the layers | 18.4 MPa | 16 MPa | 1.99 | no true value, grows with finer blocks |
| grip 70 N at both fingers for hours | Knuckle Seat | along the layers | 11.4 MPa | 10 MPa | 1.56 | no true value, grows with finer blocks |
| grip 70 N at both fingers for hours | Inner Arm, skin on its glued pins | along the layers | 11.3 MPa | 10 MPa | 1.81 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | along the layers | 17.9 MPa | 16 MPa | 1.92 | no true value, grows with finer blocks |
| grip 70 N and 50 N across at one fingertip together | Outer Arm | along the layers | 17.8 MPa | 16 MPa | 1.47 | no true value, grows with finer blocks |
| hard finger 80: grip 100 N at both fingertips | Inner Arm, skin on its glued pins | along the layers | 17.7 MPa | 16 MPa | 1.88 | no true value, grows with finer blocks |
| hard finger 80: 100 N at the tip of one finger | Inner Arm, skin on its glued pins | along the layers | 17.7 MPa | 16 MPa | 1.88 | no true value, grows with finer blocks |
| grip 70 N at both fingers for hours | Foot Strip | von Mises | 98.8 MPa | 90 MPa | 6.56 | no true value, grows with finer blocks |
| grip 70 N at both fingers for hours | Knuckle Seat | across the layers | 5.48 MPa | 5 MPa | 1.99 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Knuckle Seat | along the layers | 17.5 MPa | 16 MPa | 1.55 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Sleeves | von Mises | 256 MPa | 235 MPa | 2.97 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Outer Arm | along the layers | 17.3 MPa | 16 MPa | 1.41 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Outer Arm | along the layers | 17.3 MPa | 16 MPa | 1.41 | no true value, grows with finer blocks |
| grip 100 N at both fingers, middle of the pad or fingertip | Knuckle Seat | across the layers | 8.55 MPa | 8 MPa | 1.92 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Knuckle Seat | across the layers | 8.55 MPa | 8 MPa | 1.92 | no true value, grows with finer blocks |
| full speed into the end of the groove: 447 N closed, 422 N open at each roller (accident) | Front Shell | across the layers | 20.9 MPa | 20 MPa | 2.51 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Back Shell | across the layers | 5.17 MPa | 5 MPa | 2.67 | no true value, grows with finer blocks |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Outer Arm | across the layers | 20.7 MPa | 20 MPa | 2.23 | no true value, grows with finer blocks |
| hard finger 80: grip 70 N at both fingertips for hours | Back Shell | along the layers | 10 MPa | 10 MPa | 1.39 | no true value, grows with finer blocks |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 22 loads: 11 from work, 6 from stops, screws and handling, 5 accidents. The table under the charts describes each one |
| **Settings** | Hand 0, 70, 100, 134, 139.9 mm open, the worst one counts<br>Stress nearer than 2 mm to a sharp edge does not count for the margin. The table of the sharp edges lists it<br>Printed PET-CF: 16 MPa along the layers and 8 across them for a short time<br>Printed PET-CF: 10 MPa along the layers and 5 across them for hours<br>Printed PET-CF: 40 MPa along the layers and 20 across them before it bends for good |
| **Number of runs** | 579 results for 35 parts. One model has 62,214 to 290,925 numbers to find |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-26, check number of the parts `c4ac09be` |
| **Program** | [link.py](../../dev/simulation/fea/olga/link.py) with our own [finite element program](../../dev/simulation/fea/README.md) |
| **Raw data** | [link.json](../../dev/simulation/fea/olga/results/link.json), [numbers_fea_link.json](../../dev/simulation/fea/olga/results/numbers_fea_link.json) |
| **Make it again** | `python dev/simulation/fea/olga/link.py` |

</details>

More: [all parts, and what is not covered](../../dev/simulation/fea/olga/results/link.md).

<!-- made from strength_iris=ece6debcad28:final -->
## Do the parts of OLGA Iris hold?

State: **final.**

**For a builder:** At work 3 of 8 loads go over our limit: the arm uses 172 % of it (load: 100 N on one finger).

These loads are too much. Avoid them:

- **100 N on one finger:** arm (172 %), teeth of a sector (130 %) and crown (101 %). Lasting damage starts at about 1.4 times this load.
- **Grip for hours:** finger sleeve (124 %). Lasting damage starts at about 3.2 times this load. The printed PET-CF parts stay inside the limit. The soft sleeve gets a dent from a thin part, so turn it from time to time.
- **Robot swings a 1 kg part:** arm (103 %). Lasting damage starts at about 2.4 times this load. This is a wide part at the full acceleration of the robot. Start and stop a little slower with it.
- **One finger, full force:** arm (242 %), crown (146 %), sector (127 %) and 2 more. Lasting damage is close. Never close on a fixed part that only one finger can touch. A loose part is fine, because it moves until all three fingers touch it.
- **Screws tightened:** inserts of the motor plate (200 %), crown under its screws (182 %), body (140 %) and 2 more. Lasting damage is close. The plastic creeps under a tight screw. So tighten the screws again after a day and after a week, the guide lists which ones.
- **Side screw, after weeks:** body (165 %). Lasting damage starts at about 2.4 times this load. The wall stays bent as long as the hand is mounted. Look at it now and then.
- **Side screw, first day:** body (150 %). Lasting damage starts at about 1.6 times this load. The screw closes the small gap to the robot plate and bends the wall, as in the other two hands.
- **Slow stop, motor pushes on:** crown (119 %) and teeth of a sector (119 %). Lasting damage starts at about 2.1 times this load. Open the hand only a little wider than the part, then it never gets there.
- **Crown screws + 50 N side:** body (115 %). Lasting damage starts at about 2.1 times this load.
- **Grip, full motor limit:** arm (104 %). Lasting damage starts at about 2.4 times this load. This is the torque that nothing may pass. The firmware stays at a lower limit.
- **Motor 7 N m, one finger:** arm (603 %), crown (378 %), body (312 %) and 13 more. One time is enough to bend or break: arm, crown, body and noses of the crown. The same torque limit protects the hand here.
- **Motor 7 N m on a part:** arm (198 %). One time is enough to bend or break: arm. The torque limit in the firmware must keep the motor away from this. Test the limit before the first real grip.
- **Stop at full speed:** crown (189 %) and teeth of a sector (182 %). One time is enough to bend or break: crown and teeth of a sector. The speed limit must be set in the motor itself.
- **One finger, motor limit:** arm (132 %). One time is enough to bend or break: arm. This is the torque that nothing may pass. The firmware stays at a lower limit, so this needs a wrong program.

Even with the torque limit of the firmware one finger that is blocked alone gets 1.1 to 2.4 times our limit: 1.1 times when the hand is closed, 1.5 times at 80 mm and 2.4 times at 150 mm. Wide open that is 39 MPa beside the steel core of the finger, and at about 40 the plastic bends for good. This finger gets the whole motor and all three springs, 178 N at 150 mm. The torque limit cannot prevent it there, because the springs alone give 139 N.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_iris_daily_dark.svg">
  <img src="img/strength_iris_daily_light.svg" width="520" alt="OLGA Iris. Work: 4 of 31 parts are over our limit. Used share of the limit: arm 172% (100 N on one finger), teeth of a sector 130% (100 N on one finger), finger sleeve 124% (grip for hours), crown 101% (100 N on one finger), ribs under an arm 93% (100 N on one finger), glue of a steel core 88% (100 N on one finger), spring 85% (only the springs, always), body 84% (100 N on one finger).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_iris_special_dark.svg">
  <img src="img/strength_iris_special_light.svg" width="520" alt="OLGA Iris. Stops, screws and handling: all 7 loads are over our limit. Used share of the limit: arm 242% (one finger, full force), inserts of the motor plate 200% (screws tightened), body 165% (side screw, after weeks), body 150% (side screw, first day), crown 119% (slow stop, motor pushes on), body 115% (crown screws + 50 N side), arm 104% (grip, full motor limit).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_iris_accident_dark.svg">
  <img src="img/strength_iris_accident_light.svg" width="520" alt="OLGA Iris. Accidents: 4 of 9 loads are too much. Used share of the limit: arm 603% (motor 7 N m, one finger), arm 198% (motor 7 N m on a part), crown 189% (stop at full speed), arm 132% (one finger, motor limit), crown 94% (stop at the speed limit), arm 84% (driver dies, hand snaps shut), arm 77% (100 N from the side), crown 66% (motor 7 N m, stop), body 62% (crown screws + 100 N side).">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_iris_arm_dark.svg">
  <img src="img/strength_iris_arm_light.svg" width="520" alt="Head of the arm of a finger that takes all the force alone. The stress is highest at the rim of the hexagon socket, where a flat of the steel core of the finger presses.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_iris_crown_dark.svg">
  <img src="img/strength_iris_crown_light.svg" width="520" alt="Crown of OLGA Iris from below while all three arms push on their open stops. The stress is highest where the block of a stop meets the ring of a big bearing.">
</picture>
</p>

**How far to trust it:** Good for finding the weak place, weaker for the exact value. We compared the stress with a second model that has blocks of another size. For the weakest parts the largest difference was 22 % (crown), over all places that use more than a third of their limit 47 % (body). Beside a sharp edge the calculated stress grows with finer blocks and is no true value. We leave the last 1 mm out and list it below. One of these values is a true one. With it one more place is over the limit: crown with 0.89 instead of 1.06 (50 N from the side). Our first model of the finger socket was too coarse. For 100 N on one finger at 150 mm it gave 124 % of our limit, and a model with very small pieces at the rim of the socket gives 159 %. So the steel core was turned by 30 degrees, now a flat takes the push and not a corner, and it is 132 %. The first drawing of the crown had a sharp corner where its columns meet the top, so this place was read 1 mm beside the corner. Now the corner is round, and its true stress counts. The strength of the printed plastic is a careful guess until somebody breaks test bars. The joints of arms and crown can open and slide as in the real hand, the others count as glued. Heat, wear, bad prints and a hit by a fast robot are not in it.

<details><summary>All numbers of the charts, and every part that is over its limit</summary>

| Load | Part | Stress | Open | Calculated | Allowed | Margin |
|---|---|---|---|---|---|---:|
| 100 N at the tip of one finger, the other two touch nothing | Arm | along the layers | 40 mm | 27.5 MPa | 16 MPa | 0.58 |
| 100 N at the tip of one finger, the other two touch nothing | Sector, teeth | along the layers | 4 mm | 20.8 MPa | 16 MPa | 0.77 |
| 100 N at the tip of one finger, the other two touch nothing | Crown | across the layers | 80 mm | 8.05 MPa | 8 MPa | 0.99 |
| 100 N at the tip of one finger, the other two touch nothing | Three ribs between arm and sector | pressure on their sides | 4 mm | 14.8 MPa | 16 MPa | 1.08 |
| 100 N at the tip of one finger, the other two touch nothing | Glue round the steel core of a finger | pressure | 40 mm | 14 MPa | 16 MPa | 1.14 |
| all three fingers on a part for hours, 24 to 46 N each | Finger Sleeve | pressure on the part | 4 mm | 2.48 MPa | 2 MPa | 0.81 |
| all three fingers on a part for hours, 24 to 46 N each | Arm | along the layers | 150 mm | 9.39 MPa | 10 MPa | 1.06 |
| all three fingers on a part for hours, 24 to 46 N each | Crown | across the layers | 80 mm | 4.63 MPa | 5 MPa | 1.08 |
| all three fingers on a part for hours, 24 to 46 N each | Sector | across the layers | 150 mm | 3.27 MPa | 5 MPa | 1.53 |
| all three fingers on a part for hours, 24 to 46 N each | Body | across the layers | 4 mm | 2.62 MPa | 5 MPa | 1.91 |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Arm | along the layers | 150 mm | 16.5 MPa | 16 MPa | 0.97 |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Finger Sleeve | pressure on the part | 4 mm | 3.35 MPa | 4 MPa | 1.20 |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Crown | across the layers | 120 mm | 5.79 MPa | 8 MPa | 1.38 |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Sector | across the layers | 150 mm | 4.57 MPa | 8 MPa | 1.75 |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Sector, teeth | along the layers | 4 mm | 8.21 MPa | 16 MPa | 1.95 |
| 50 N at one fingertip from any side, from above and from below | Crown | across the layers | 150 mm | 7.53 MPa | 8 MPa | 1.06 |
| 50 N at one fingertip from any side, from above and from below | Arm | along the layers | 120 mm | 14.7 MPa | 16 MPa | 1.09 |
| 50 N at one fingertip from any side, from above and from below | Sector, teeth | along the layers | 120 mm | 14.4 MPa | 16 MPa | 1.11 |
| 50 N at one fingertip from any side, from above and from below | Sector | across the layers | 80 mm | 4.86 MPa | 8 MPa | 1.65 |
| 50 N at one fingertip from any side, from above and from below | Round noses of the crown | pressure on their sides | 150 mm | 9.3 MPa | 16 MPa | 1.72 |
| only the springs, all the time | Spring on a pivot | bending of the wire | 150 mm | 1195 MPa | 1407 MPa | 1.18 |
| only the springs, all the time | Crown | across the layers | 150 mm | 4.09 MPa | 5 MPa | 1.22 |
| only the springs, all the time | Body | across the layers | 150 mm | 2.38 MPa | 5 MPa | 2.10 |
| only the springs, all the time | Sector, teeth | along the layers | 150 mm | 3.95 MPa | 10 MPa | 2.53 |
| only the springs, all the time | Slot for the leg of a spring | pressure | 150 mm | 3.44 MPa | 10 MPa | 2.91 |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Arm | along the layers | 150 mm | 12.3 MPa | 16 MPa | 1.30 |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Finger Sleeve | pressure on the part | 4 mm | 2.48 MPa | 4 MPa | 1.62 |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Crown | across the layers | 80 mm | 4.64 MPa | 8 MPa | 1.73 |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Sector | across the layers | 150 mm | 4.18 MPa | 8 MPa | 1.91 |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Body | across the layers | 4 mm | 2.62 MPa | 8 MPa | 3.05 |
| 100 N presses the hand onto the table, on all three tips or on one | Crown | across the layers | 80 mm | 6.1 MPa | 8 MPa | 1.31 |
| 100 N presses the hand onto the table, on all three tips or on one | Sector | across the layers | 4 mm | 4.56 MPa | 8 MPa | 1.76 |
| 100 N presses the hand onto the table, on all three tips or on one | Body | across the layers | 80 mm | 4.08 MPa | 8 MPa | 1.96 |
| 100 N presses the hand onto the table, on all three tips or on one | Round noses of the crown | pressure on their sides | 80 mm | 7.3 MPa | 16 MPa | 2.19 |
| 100 N presses the hand onto the table, on all three tips or on one | Arm | across the layers | 150 mm | 2.07 MPa | 8 MPa | 3.86 |
| part held from inside, the fingers push outward, 15 to 18 N each | Crown | across the layers | 150 mm | 4.46 MPa | 8 MPa | 1.79 |
| part held from inside, the fingers push outward, 15 to 18 N each | Body | across the layers | 150 mm | 2.85 MPa | 8 MPa | 2.81 |
| part held from inside, the fingers push outward, 15 to 18 N each | Sector, teeth | along the layers | 80 mm | 5.47 MPa | 16 MPa | 2.93 |
| part held from inside, the fingers push outward, 15 to 18 N each | Sector | across the layers | 4 mm | 2.42 MPa | 8 MPa | 3.30 |
| part held from inside, the fingers push outward, 15 to 18 N each | Arm | along the layers | 150 mm | 4.75 MPa | 16 MPa | 3.37 |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Arm | along the layers | 150 mm | 38.7 MPa | 16 MPa | 0.41 |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Crown | across the layers | 150 mm | 11.6 MPa | 8 MPa | 0.69 |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Sector | across the layers | 150 mm | 10.1 MPa | 8 MPa | 0.79 |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Round noses of the crown | pressure on their sides | 150 mm | 18.3 MPa | 16 MPa | 0.87 |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Body | across the layers | 150 mm | 8.96 MPa | 8 MPa | 0.89 |
| all screws tight, as the build guide says, nothing else pushes | M3 inserts of the Motor Plate, 0.3 N m | pull |  | 500 N | 250 N | 0.50 |
| all screws tight, as the build guide says, nothing else pushes | Crown under the heads of its M4, 0.5 N m | pressure |  | 18.2 MPa | 10 MPa | 0.55 |
| all screws tight, as the build guide says, nothing else pushes | Body | across the layers |  | 6.98 MPa | 5 MPa | 0.72 |
| all screws tight, as the build guide says, nothing else pushes | Crown | along the layers |  | 11.7 MPa | 10 MPa | 0.85 |
| all screws tight, as the build guide says, nothing else pushes | Ring under a column of the crown, M4 0.5 N m | pressure |  | 11.3 MPa | 10 MPa | 0.88 |
| a side screw after weeks: the plastic has crept to half of its stiffness | Body | along the layers |  | 16.4 MPa | 10 MPa | 0.61 |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Body | along the layers |  | 23.9 MPa | 16 MPa | 0.67 |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Crown | across the layers | 150 mm | 9.51 MPa | 8 MPa | 0.84 |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Sector, teeth | along the layers | 150 mm | 18.9 MPa | 16 MPa | 0.85 |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Sector | along the layers | 150 mm | 9.05 MPa | 16 MPa | 1.77 |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Glue between hub and pinion | mean shear | 150 mm | 2.38 MPa | 5 MPa | 2.10 |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | M2.5 in the hub | shear | 150 mm | 120 N | 300 N | 2.50 |
| the three M4 of the crown tight with 625 N each, and 50 N at one fingertip from any side | Body | across the layers | 150 mm | 9.15 MPa | 8 MPa | 0.87 |
| the three M4 of the crown tight with 625 N each, and 50 N at one fingertip from any side | Crown | along the layers | 150 mm | 14.5 MPa | 16 MPa | 1.11 |
| the three M4 of the crown tight with 625 N each, and 50 N at one fingertip from any side | Ring under a column of the crown | pressure | 150 mm | 13.2 MPa | 16 MPa | 1.21 |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Arm | along the layers | 120 mm | 16.5 MPa | 16 MPa | 0.97 |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Finger Sleeve | pressure on the part | 4 mm | 3.35 MPa | 4 MPa | 1.19 |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Crown | across the layers | 80 mm | 5.62 MPa | 8 MPa | 1.42 |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Sector | across the layers | 150 mm | 4.58 MPa | 8 MPa | 1.75 |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Sector, teeth | along the layers | 4 mm | 8.23 MPa | 16 MPa | 1.94 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Arm | along the layers | 150 mm | 241 MPa | 40 MPa | 0.17 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Crown | across the layers | 150 mm | 75.5 MPa | 20 MPa | 0.26 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Body | across the layers | 150 mm | 62.2 MPa | 20 MPa | 0.32 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Round noses of the crown | pressure on their sides | 150 mm | 112 MPa | 40 MPa | 0.36 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Glue round the steel core of a finger | pressure | 150 mm | 97.5 MPa | 40 MPa | 0.41 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Glue of a Foot Strip | shear | 150 mm | 23.5 MPa | 10 MPa | 0.43 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Foot Strips | von Mises | 150 mm | 417 MPa | 193 MPa | 0.46 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Sector, teeth | along the layers | 150 mm | 85.2 MPa | 40 MPa | 0.47 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Steel core of the pivot | von Mises | 150 mm | 420 MPa | 235 MPa | 0.56 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Steel core of the finger | von Mises | 150 mm | 419 MPa | 235 MPa | 0.56 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Sector | along the layers | 150 mm | 64.9 MPa | 40 MPa | 0.62 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Small bearings 6802 | percent of the static load | 150 mm | 152 % | 100 % | 0.66 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Three ribs between arm and sector | pressure on their sides | 150 mm | 59.2 MPa | 40 MPa | 0.68 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Robot Plate | von Mises | 150 mm | 385 MPa | 276 MPa | 0.72 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | M3 of the Motor Plate | shear | 150 mm | 538 N | 400 N | 0.74 |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | M4 inserts of the crown | pull | 150 mm | 1714 N | 1278 N | 0.75 |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Arm | along the layers | 150 mm | 78.9 MPa | 40 MPa | 0.51 |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Glue round the steel core of a finger | pressure | 150 mm | 32.2 MPa | 40 MPa | 1.24 |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Sector | across the layers | 150 mm | 15.8 MPa | 20 MPa | 1.27 |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Body | across the layers | 150 mm | 14.8 MPa | 20 MPa | 1.36 |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Crown | along the layers | 150 mm | 28.3 MPa | 40 MPa | 1.41 |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Crown | across the layers | 150 mm | 37.8 MPa | 20 MPa | 0.53 |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Sector, teeth | along the layers | 150 mm | 72.7 MPa | 40 MPa | 0.55 |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Glue between hub and pinion | mean shear | 150 mm | 9.14 MPa | 10 MPa | 1.09 |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Sector | along the layers | 150 mm | 34.8 MPa | 40 MPa | 1.15 |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | M2.5 in the hub | shear | 150 mm | 462 N | 600 N | 1.30 |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Arm | along the layers | 120 mm | 52.5 MPa | 40 MPa | 0.76 |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Crown | across the layers | 150 mm | 15.6 MPa | 20 MPa | 1.28 |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Sector, teeth | along the layers | 4 mm | 27.8 MPa | 40 MPa | 1.44 |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Glue round the steel core of a finger | pressure | 120 mm | 25.7 MPa | 40 MPa | 1.56 |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Sector | across the layers | 150 mm | 12.5 MPa | 20 MPa | 1.60 |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | Crown | across the layers | 150 mm | 18.8 MPa | 20 MPa | 1.07 |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | Sector, teeth | along the layers | 150 mm | 36.5 MPa | 40 MPa | 1.10 |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | Glue between hub and pinion | mean shear | 150 mm | 4.59 MPa | 10 MPa | 2.18 |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | Sector | along the layers | 150 mm | 17.5 MPa | 40 MPa | 2.29 |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | M2.5 in the hub | shear | 150 mm | 232 N | 600 N | 2.59 |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Arm | along the layers | 4 mm | 33.5 MPa | 40 MPa | 1.19 |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Sector, teeth | along the layers | 4 mm | 26.8 MPa | 40 MPa | 1.49 |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Crown | across the layers | 4 mm | 10.7 MPa | 20 MPa | 1.86 |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Three ribs between arm and sector | pressure on their sides | 4 mm | 18.8 MPa | 40 MPa | 2.12 |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Glue round the steel core of a finger | pressure | 4 mm | 17.3 MPa | 40 MPa | 2.31 |
| 100 N at one fingertip from any side, from above and from below (accident) | Arm | along the layers | 120 mm | 30.7 MPa | 40 MPa | 1.30 |
| 100 N at one fingertip from any side, from above and from below (accident) | Sector, teeth | along the layers | 120 mm | 25.6 MPa | 40 MPa | 1.56 |
| 100 N at one fingertip from any side, from above and from below (accident) | Crown | across the layers | 150 mm | 11.6 MPa | 20 MPa | 1.72 |
| 100 N at one fingertip from any side, from above and from below (accident) | Round noses of the crown | pressure on their sides | 150 mm | 17.8 MPa | 40 MPa | 2.25 |
| 100 N at one fingertip from any side, from above and from below (accident) | Body | across the layers | 150 mm | 8.71 MPa | 20 MPa | 2.30 |
| 7 N m of the motor against the open stops (accident) | Crown | across the layers | 150 mm | 13.2 MPa | 20 MPa | 1.52 |
| 7 N m of the motor against the open stops (accident) | Sector, teeth | along the layers | 150 mm | 25.9 MPa | 40 MPa | 1.55 |
| 7 N m of the motor against the open stops (accident) | Glue between hub and pinion | mean shear | 150 mm | 3.25 MPa | 10 MPa | 3.07 |
| 7 N m of the motor against the open stops (accident) | Sector | along the layers | 150 mm | 12.4 MPa | 40 MPa | 3.23 |
| 7 N m of the motor against the open stops (accident) | M2.5 in the hub | shear | 150 mm | 164 N | 600 N | 3.65 |
| the three M4 of the crown tight with 625 N each, and 100 N at one fingertip from any side | Body | across the layers | 150 mm | 12.2 MPa | 20 MPa | 1.64 |
| the three M4 of the crown tight with 625 N each, and 100 N at one fingertip from any side | Crown | along the layers | 150 mm | 23 MPa | 40 MPa | 1.74 |
| the three M4 of the crown tight with 625 N each, and 100 N at one fingertip from any side | Ring under a column of the crown | pressure | 150 mm | 21.7 MPa | 40 MPa | 1.85 |

</details>

<details><summary>Sharp edges: 116 values over the limit that the margin leaves out, 3 of them are real</summary>

| Load | Part | Stress | At the edge | Allowed | Margin beside it | What it means |
|---|---|---|---|---|---:|---|
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Steel core of the pivot | von Mises | 453 MPa | 235 MPa | 0.56 | real, about the same as beside it |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Steel core of the finger | von Mises | 417 MPa | 235 MPa | 0.56 | real, about the same as beside it |
| 50 N at one fingertip from any side, from above and from below | Crown | across the layers | 8.9 MPa | 8 MPa | 1.06 | real, about the same as beside it |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Arm | along the layers | 1318 MPa | 40 MPa | 0.17 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Arm | across the layers | 330 MPa | 20 MPa | 0.32 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Arm | along the layers | 210 MPa | 16 MPa | 0.41 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Arm | along the layers | 430 MPa | 40 MPa | 0.51 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Arm | along the layers | 144 MPa | 16 MPa | 0.58 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Crown | along the layers | 358 MPa | 40 MPa | 0.32 | no true value, grows with finer blocks |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Crown | across the layers | 142 MPa | 20 MPa | 0.53 | no true value, grows with finer blocks |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Arm | along the layers | 284 MPa | 40 MPa | 0.76 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Arm | across the layers | 45.8 MPa | 8 MPa | 0.89 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Sector | across the layers | 114 MPa | 20 MPa | 0.64 | no true value, grows with finer blocks |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Arm | along the layers | 88.9 MPa | 16 MPa | 0.97 | no true value, grows with finer blocks |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Arm | along the layers | 88.6 MPa | 16 MPa | 0.97 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Sector | along the layers | 213 MPa | 40 MPa | 0.62 | no true value, grows with finer blocks |
| all three fingers on a part for hours, 24 to 46 N each | Arm | along the layers | 50.2 MPa | 10 MPa | 1.06 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Body | across the layers | 99.6 MPa | 20 MPa | 0.32 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Arm | across the layers | 98.4 MPa | 20 MPa | 1.06 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Crown | across the layers | 92 MPa | 20 MPa | 0.26 | no true value, grows with finer blocks |
| 50 N at one fingertip from any side, from above and from below | Arm | along the layers | 71 MPa | 16 MPa | 1.09 | no true value, grows with finer blocks |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Arm | along the layers | 173 MPa | 40 MPa | 1.19 | no true value, grows with finer blocks |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Crown | across the layers | 34.6 MPa | 8 MPa | 0.84 | no true value, grows with finer blocks |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Crown | along the layers | 171 MPa | 40 MPa | 0.68 | no true value, grows with finer blocks |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Arm | along the layers | 66.4 MPa | 16 MPa | 1.30 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Foot Strips | von Mises | 719 MPa | 193 MPa | 0.46 | no true value, grows with finer blocks |
| 100 N at one fingertip from any side, from above and from below (accident) | Arm | along the layers | 148 MPa | 40 MPa | 1.30 | no true value, grows with finer blocks |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | Crown | across the layers | 69.8 MPa | 20 MPa | 1.07 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Body | along the layers | 130 MPa | 40 MPa | 0.47 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Body | along the layers | 51.2 MPa | 16 MPa | 0.67 | no true value, grows with finer blocks |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Arm | across the layers | 63.8 MPa | 20 MPa | 1.62 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Body | along the layers | 50.4 MPa | 16 MPa | 0.67 | no true value, grows with finer blocks |
| a side screw after weeks: the plastic has crept to half of its stiffness | Body | along the layers | 31.4 MPa | 10 MPa | 0.61 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Arm | across the layers | 24.9 MPa | 8 MPa | 1.51 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Arm | across the layers | 15.2 MPa | 5 MPa | 1.67 | no true value, grows with finer blocks |
| a side screw after weeks: the plastic has crept to half of its stiffness | Body | along the layers | 30 MPa | 10 MPa | 0.62 | no true value, grows with finer blocks |
| a side screw after weeks: the plastic has crept to half of its stiffness | Body | across the layers | 14.6 MPa | 5 MPa | 1.35 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Crown | along the layers | 45.6 MPa | 16 MPa | 0.93 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Sector | across the layers | 22.6 MPa | 8 MPa | 0.79 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Body | across the layers | 22.5 MPa | 8 MPa | 1.22 | no true value, grows with finer blocks |
| 7 N m of the motor and all springs on one finger alone, if the torque limit of the firmware fails, 367 to 1063 N (accident) | Sector, teeth | along the layers | 109 MPa | 40 MPa | 0.47 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Body | across the layers | 21.8 MPa | 8 MPa | 1.26 | no true value, grows with finer blocks |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Crown | along the layers | 42.9 MPa | 16 MPa | 1.10 | no true value, grows with finer blocks |
| a side screw after weeks: the plastic has crept to half of its stiffness | Body | across the layers | 13.2 MPa | 5 MPa | 1.25 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Sector | across the layers | 20 MPa | 8 MPa | 1.25 | no true value, grows with finer blocks |
| 7 N m of the motor against the open stops (accident) | Crown | across the layers | 48.5 MPa | 20 MPa | 1.52 | no true value, grows with finer blocks |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Sector, teeth | along the layers | 93.4 MPa | 40 MPa | 0.55 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Sector | along the layers | 36.2 MPa | 16 MPa | 1.37 | no true value, grows with finer blocks |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Arm | across the layers | 17.1 MPa | 8 MPa | 2.33 | no true value, grows with finer blocks |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Arm | across the layers | 17.1 MPa | 8 MPa | 2.33 | no true value, grows with finer blocks |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | Crown | along the layers | 85 MPa | 40 MPa | 1.37 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Body | across the layers | 16.2 MPa | 8 MPa | 0.89 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Sector | across the layers | 40.1 MPa | 20 MPa | 1.27 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Sector | along the layers | 32 MPa | 16 MPa | 2.01 | no true value, grows with finer blocks |
| 50 N at one fingertip from any side, from above and from below | Arm | across the layers | 15.5 MPa | 8 MPa | 2.28 | no true value, grows with finer blocks |
| all three fingers on a part for hours, 24 to 46 N each | Arm | across the layers | 9.4 MPa | 5 MPa | 2.52 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Body | across the layers | 9.32 MPa | 5 MPa | 0.72 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Sector | along the layers | 73.3 MPa | 40 MPa | 1.72 | no true value, grows with finer blocks |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Sector | across the layers | 14.6 MPa | 8 MPa | 1.75 | no true value, grows with finer blocks |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Sector | across the layers | 14.5 MPa | 8 MPa | 1.75 | no true value, grows with finer blocks |
| only the springs, all the time | Body | across the layers | 9.01 MPa | 5 MPa | 2.10 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Crown | across the layers | 14.3 MPa | 8 MPa | 0.69 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Sector | across the layers | 8.96 MPa | 5 MPa | 1.26 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Body | across the layers | 13.8 MPa | 8 MPa | 1.20 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Sector, teeth | along the layers | 26.7 MPa | 16 MPa | 0.77 | no true value, grows with finer blocks |
| all three fingers on a part for hours, 24 to 46 N each | Body | across the layers | 8.22 MPa | 5 MPa | 1.91 | no true value, grows with finer blocks |
| 100 N at one fingertip from any side, from above and from below (accident) | Arm | across the layers | 32.3 MPa | 20 MPa | 2.81 | no true value, grows with finer blocks |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Crown | along the layers | 64.5 MPa | 40 MPa | 1.70 | no true value, grows with finer blocks |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Sector | across the layers | 31.7 MPa | 20 MPa | 1.60 | no true value, grows with finer blocks |
| 50 N at one fingertip from any side, from above and from below | Sector | across the layers | 12.6 MPa | 8 MPa | 1.65 | no true value, grows with finer blocks |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Arm | across the layers | 12.6 MPa | 8 MPa | 3.15 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Crown | along the layers | 24.9 MPa | 16 MPa | 1.39 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on all three tips or on one | Sector | across the layers | 12.4 MPa | 8 MPa | 1.76 | no true value, grows with finer blocks |
| the three M4 of the crown tight with 625 N each, and 50 N at one fingertip from any side | Body | across the layers | 12.3 MPa | 8 MPa | 0.87 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on all three tips or on one | Body | across the layers | 12.3 MPa | 8 MPa | 1.96 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Crown | along the layers | 15.3 MPa | 10 MPa | 0.85 | no true value, grows with finer blocks |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Sector, teeth | along the layers | 24.3 MPa | 16 MPa | 0.85 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Body | along the layers | 15.1 MPa | 10 MPa | 1.32 | no true value, grows with finer blocks |
| 50 N at one fingertip from any side, from above and from below | Body | across the layers | 12 MPa | 8 MPa | 1.74 | no true value, grows with finer blocks |
| all three fingers on a part for hours, 24 to 46 N each | Sector | across the layers | 7.51 MPa | 5 MPa | 1.53 | no true value, grows with finer blocks |
| 7 N m of the motor against the open stops (accident) | Crown | along the layers | 59.6 MPa | 40 MPa | 1.96 | no true value, grows with finer blocks |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Sector | across the layers | 11.8 MPa | 8 MPa | 1.91 | no true value, grows with finer blocks |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Arm | across the layers | 29.3 MPa | 20 MPa | 3.04 | no true value, grows with finer blocks |
| part held from inside, the fingers push outward, 15 to 18 N each | Arm | along the layers | 23.3 MPa | 16 MPa | 3.37 | no true value, grows with finer blocks |
| the three M4 of the crown tight with 625 N each, and 50 N at one fingertip from any side | Crown | across the layers | 11.6 MPa | 8 MPa | 2.02 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Arm | along the layers | 14.3 MPa | 10 MPa | 1.21 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Crown | across the layers | 7.16 MPa | 5 MPa | 1.92 | no true value, grows with finer blocks |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Sector | along the layers | 22.6 MPa | 16 MPa | 2.32 | no true value, grows with finer blocks |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Sector | along the layers | 22.5 MPa | 16 MPa | 2.33 | no true value, grows with finer blocks |
| 50 N at one fingertip from any side, from above and from below | Sector | along the layers | 21.9 MPa | 16 MPa | 2.32 | no true value, grows with finer blocks |
| part held from inside, the fingers push outward, 15 to 18 N each | Body | across the layers | 10.7 MPa | 8 MPa | 2.81 | no true value, grows with finer blocks |
| all screws tight, as the build guide says, nothing else pushes | Sector | along the layers | 13.3 MPa | 10 MPa | 1.44 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Foot Strips | von Mises | 117 MPa | 90 MPa | 1.32 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Body | along the layers | 20.4 MPa | 16 MPa | 1.14 | no true value, grows with finer blocks |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Sector | along the layers | 51 MPa | 40 MPa | 2.66 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on all three tips or on one | Sector | along the layers | 20.2 MPa | 16 MPa | 2.31 | no true value, grows with finer blocks |
| the three M4 of the crown tight with 625 N each, and 50 N at one fingertip from any side | Body | along the layers | 19.9 MPa | 16 MPa | 1.58 | no true value, grows with finer blocks |
| the robot swings a part of 1 kg with 20 m/s2, its weight on top, gripped as hard as the firmware allows | Body | across the layers | 9.83 MPa | 8 MPa | 2.22 | no true value, grows with finer blocks |
| 50 N at one fingertip from any side, from above and from below | Crown | along the layers | 19.5 MPa | 16 MPa | 1.47 | no true value, grows with finer blocks |
| all three fingers on a part for hours, 24 to 46 N each | Crown | across the layers | 5.93 MPa | 5 MPa | 1.08 | no true value, grows with finer blocks |
| the motor driver stops while the hand is open, the springs shut it: the fingers meet with 127 N (accident) | Sector | across the layers | 23.6 MPa | 20 MPa | 2.42 | no true value, grows with finer blocks |
| into the open stops with the speed limit of the motor, 60 rpm and 2.43 N m, 276 N on each (accident) | Sector, teeth | along the layers | 46.9 MPa | 40 MPa | 1.10 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other two touch nothing | Crown | across the layers | 9.35 MPa | 8 MPa | 0.99 | no true value, grows with finer blocks |
| all three fingers on a part for hours, 24 to 46 N each | Sector | along the layers | 11.7 MPa | 10 MPa | 2.69 | no true value, grows with finer blocks |
| one finger alone is blocked and gets the motor and all three springs, 72 to 178 N | Sector, teeth | along the layers | 18.7 MPa | 16 MPa | 1.10 | no true value, grows with finer blocks |
| 50 N at one fingertip from any side, from above and from below | Sector, teeth | along the layers | 18.6 MPa | 16 MPa | 1.11 | no true value, grows with finer blocks |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Sector | along the layers | 18.1 MPa | 16 MPa | 2.83 | no true value, grows with finer blocks |
| 100 N at one fingertip from any side, from above and from below (accident) | Sector | across the layers | 22.2 MPa | 20 MPa | 3.07 | no true value, grows with finer blocks |
| into the open stops as the programs do it, 30 rpm and 1.5 N m, 127 N on each | Body | across the layers | 8.86 MPa | 8 MPa | 3.27 | no true value, grows with finer blocks |
| into the open stops at the full speed of the motor, 138 rpm, 583 N on each (accident) | Sector | along the layers | 43 MPa | 40 MPa | 1.15 | no true value, grows with finer blocks |
| all three fingers on a round part with the torque that nothing may pass, 44 to 79 N each | Body | across the layers | 8.47 MPa | 8 MPa | 2.39 | no true value, grows with finer blocks |
| 100 N at one fingertip from any side, from above and from below (accident) | Crown | along the layers | 42.2 MPa | 40 MPa | 2.18 | no true value, grows with finer blocks |
| one finger alone with the torque that nothing may pass, 132 to 238 N (accident) | Body | across the layers | 20.9 MPa | 20 MPa | 1.64 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Body | across the layers | 20.6 MPa | 20 MPa | 1.36 | no true value, grows with finer blocks |
| all three fingers on a round part, the most that the firmware gives, 24 to 59 N each | Body | across the layers | 8.22 MPa | 8 MPa | 3.05 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between all three fingers, 122 to 354 N each (accident) | Crown | along the layers | 40.5 MPa | 40 MPa | 1.41 | no true value, grows with finer blocks |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 24 loads: 8 from work, 7 from stops, screws and handling, 9 accidents. The table under the charts describes each one |
| **Settings** | Hand 4, 40, 80, 120, 150 mm open, the worst one counts<br>Stress nearer than 1 mm to a sharp edge does not count for the margin. The table of the sharp edges lists it<br>Printed PET-CF: 16 MPa along the layers and 8 across them for a short time<br>Printed PET-CF: 10 MPa along the layers and 5 across them for hours<br>Printed PET-CF: 40 MPa along the layers and 20 across them before it bends for good |
| **Number of runs** | 659 results for 39 parts. One model has 82,488 to 230,103 numbers to find |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `af865f23` |
| **Program** | [iris.py](../../dev/simulation/fea/olga/iris.py) with our own [finite element program](../../dev/simulation/fea/README.md) |
| **Raw data** | [iris.json](../../dev/simulation/fea/olga/results/iris.json), [numbers_fea_iris.json](../../dev/simulation/fea/olga/results/numbers_fea_iris.json) |
| **Make it again** | `python dev/simulation/fea/olga/iris.py` |

</details>

More: [all parts, and what is not covered](../../dev/simulation/fea/olga/results/iris.md).

<!-- made from fingertip_give.rail=e1b16f88bc92:final fingertip_give.link=43f5ee1e22d2:final fingertip_give.iris=38237f318225:final -->
## How far does a fingertip give way?

State: **final.**

**For a builder:** Under 50 N of grip a fingertip of OLGA Rail moves 0.21 mm, under 50 N from the side 1.1 mm. Under 50 N of grip a fingertip of OLGA Link moves 2.2 mm, under 50 N from the side 1.7 mm. Under 50 N of grip a fingertip of OLGA Iris moves 0.95 mm, under 50 N from the side 1.6 mm. So do not push parts sideways with the fingers when the place must be exact.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingertip_give_dark.svg">
  <img src="img/fingertip_give_light.svg" width="520" alt="Grip, 50 N on every finger: OLGA Rail 0.21 mm, OLGA Link 2.2 mm, OLGA Iris 0.95 mm; 50 N from the side, one finger: OLGA Rail 1.1 mm, OLGA Link 1.7 mm, OLGA Iris 1.6 mm.">
</picture>
</p>

**How far to trust it:** The shape and the metal parts are known well. The printed plastic can be softer than our guess, and then the hand gives way more. Play comes on top: see [play and tolerances](play_and_tolerances.md).

<details><summary>All numbers of the chart</summary>

| Load | OLGA Rail | OLGA Link | OLGA Iris |
|---|---|---|---|
| Grip, 50 N on every finger | 0.21 mm | 2.17 mm | 0.95 mm |
| 50 N from the side, one finger | 1.10 mm | 1.68 mm | 1.61 mm |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 50 N on every fingertip in the grip direction, and 50 N on one fingertip from the side |
| **Settings** | All parts together: finger, arms or jaw, gear teeth, bearings, body and foot. Without play, only the air round the steel cores in the pivots of OLGA Iris is in it. The worst opening counts |
| **State** | OLGA Rail: Final. Made with the parts of today.<br>OLGA Link: Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Link: 2026-12-26, check number of the parts `c4ac09be`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [link.py, rail.py and iris.py](../../dev/simulation/fea/olga) |
| **Raw data** | [numbers_fea_rail.json](../../dev/simulation/fea/olga/results/numbers_fea_rail.json), [rail.json](../../dev/simulation/fea/olga/results/rail.json), [numbers_fea_link.json](../../dev/simulation/fea/olga/results/numbers_fea_link.json), [link.json](../../dev/simulation/fea/olga/results/link.json), [numbers_fea_iris.json](../../dev/simulation/fea/olga/results/numbers_fea_iris.json), [iris.json](../../dev/simulation/fea/olga/results/iris.json) |
| **Make it again** | `python dev/simulation/fea/olga/rail.py`<br>`python dev/simulation/fea/olga/link.py`<br>`python dev/simulation/fea/olga/iris.py` |

</details>

<!-- made from fea_check=aef2c513d9ed:final -->
## Does our strength program calculate correctly?

State: **final.**

**For a builder:** The program calculates correctly: 70 of 70 known answers came out right, and the largest difference was 1.4 % (cosine load on a hole, factor on the bearing stress, surface).

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fea_check_dark.svg">
  <img src="img/fea_check_light.svg" width="520" alt="All 70 checks passed. The worst check uses 62 percent of the allowed difference.">
</picture>
</p>

**How far to trust it:** This shows that the program solves the task that we give it. It does not show that the task is right: loads, plastic and screws of a real hand can be different.

<details><summary>All 70 checks</summary>

| Group | Check | Our program | Known answer | Unit | Difference | Allowed |
|---|---|---|---:|---|---:|---|
| Turned parts | printed bar placed with frame=, movement of the end | 2.004 | 2.004 | mm | 0.00 % | 0.1 % |
| Turned parts | printed bar placed with frame=, stress along it | 4.9379 | 4.9382 | MPa | -0.01 % | 0.5 % |
| Turned parts | printed bar not turned, stress along it | 4.9382 | 5 | MPa | -1.24 % | 2 % |
| Pin in a hole | cosine load on a hole, factor on the bearing stress, middle | 1.7369 | 1.7526 |  | -0.89 % | 3 % |
| Pin in a hole | cosine load on a hole, factor on the bearing stress, surface | 1.4173 | 1.4381 |  | -1.45 % | 3 % |
| Pin in a hole | pin on one side, bearing() against the pressure formula | 25.27 | 25.27 | MPa | 0.00 % | 0.2 % |
| Long beam | tip movement | 1.141 | 1.1521 | mm | -0.96 % | 2 % |
| Long beam | root stress, line through the stress at x = 30 and 60 | 5.998 | 6 | MPa | -0.03 % | 2 % |
| Loads far away, sums | force 30 mm beyond the end (remote), movement of the end | 0.3815 | 0.38392 | mm | -0.63 % | 2 % |
| Loads far away, sums | moment on the end (remote), turn of the end | 0.196 | 0.19644 | deg | -0.23 % | 2 % |
| Loads far away, sums | own weight x 100, movement of the end | 0.0234 | 0.023626 | mm | -0.96 % | 2 % |
| Loads far away, sums | two pieces bonded over a 0.05 mm gap (tie), force on the end | 0.2446 | 0.24678 | mm | -0.88 % | 2 % |
| Loads far away, sums | the same, force that arrives in the support | 50 | 50 | N | 0.00 % | 0.01 % |
| Loads far away, sums | two bars that only touch (loose), force on both | 0.9719 | 0.97821 | mm | -0.65 % | 2 % |
| Loads far away, sums | acceleration of 100 g against own weight x 100 | 0.09265 | 0.09265 | mm | 0.00 % | 0.001 % |
| Loads far away, sums | combined case 2 a - b | 1.853 | 1.8534 | mm | -0.02 % | 0.5 % |
| Loads far away, sums | screw ring between two bars, area that is joined | 16.49 | 16.493 | mm2 | -0.02 % | 3 % |
| Loads far away, sums | stiff block on a spring support, 500 N/mm | 0.2 | 0.2 | mm | 0.00 % | 0.1 % |
| Loads far away, sums | thick cylinder, hoop stress in the bore | 16.67 | 16.667 | MPa | 0.02 % | 1 % |
| Loads far away, sums | thick cylinder, outside gets bigger by | 0.001905 | 0.0019048 | mm | 0.01 % | 0.5 % |
| Round plate | clamped round plate, movement of the middle | 0.2414 | 0.2437 | mm | -0.94 % | 2 % |
| Round plate | clamped round plate, stress in the middle | 77.84 | 77.93 | MPa | -0.12 % | 2 % |
| Curved hook | pulled ring, hoop stress beside the load line, inside | 128.3 | 127.45 | MPa | 0.67 % | 1.5 % |
| Curved hook | pulled ring, hoop stress beside the load line, outside | -93.31 | -92.74 | MPa | 0.61 % | 1.5 % |
| Curved hook | quarter hook with an end force, hoop stress at 60 degrees, inside | 159.74 | 159.76 | MPa | -0.01 % | 0.5 % |
| Curved hook | quarter hook with an end force, hoop stress at 60 degrees, outside | -106.48 | -106.5 | MPa | -0.02 % | 0.5 % |
| Shafts and discs, twisted | round bar in torsion, turn of the end | 0.4182 | 0.41815 | deg | 0.01 % | 0.5 % |
| Shafts and discs, twisted | round bar in torsion, shear at the skin (with its sign) | 14.86 | 14.737 | MPa | 0.84 % | 2 % |
| Shafts and discs, twisted | round bar in torsion, shear half way in | 7.352 | 7.3683 | MPa | -0.22 % | 1 % |
| Shafts and discs, twisted | round bar in torsion, moment in the wall | -5000 | -5000 | N mm | -0.00 % | 0.01 % |
| Shafts and discs, twisted | moment on a tube (remote), stress on the +x side (pressed) | -10.79 | -10.783 | MPa | 0.07 % | 1 % |
| Shafts and discs, twisted | moment on a tube (remote), stress on the -x side (pulled) | 10.77 | 10.783 | MPa | -0.12 % | 1 % |
| Shafts and discs, twisted | moment on a tube (remote), sideways movement of the end | 0.03835 | 0.03851 | mm | -0.42 % | 1 % |
| Shafts and discs, twisted | disc held on its rim by cylinder(), turn of the bore | 0.00127 | 0.0012701 | deg | -0.01 % | 0.5 % |
| Shafts and discs, twisted | the same, moment in the rim | -5000 | -5000 | N mm | -0.00 % | 0.2 % |
| Bars and plates, bent | hanging bar, own weight, movement of the end | -0.022 | -0.022002 | mm | -0.01 % | 0.1 % |
| Bars and plates, bent | hanging bar, own weight, stress at 3/4 of its length | 11.55 | 11.551 | MPa | -0.01 % | 0.2 % |
| Bars and plates, bent | hanging bar, force in the ceiling | 1540.2 | 1540.2 | N | 0.00 % | 0.01 % |
| Bars and plates, bent | wide plate on two edges, movement of the middle | -1.558 | -1.5611 | mm | -0.20 % | 0.5 % |
| Bars and plates, bent | wide plate on two edges, stress along it | 234.2 | 234.38 | MPa | -0.07 % | 0.5 % |
| Bars and plates, bent | wide plate on two edges, stress across it | 77.29 | 77.344 | MPa | -0.07 % | 0.5 % |
| Bars and plates, bent | the same, force in one edge (its corners also belong to the sides) | 375 | 375 | N | 0.00 % | 0.1 % |
| Bars and plates, bent | the same, the sides must not carry any load: force + 1 | 1 | 1 | N | 0.00 % | 0.1 % |
| Bars and plates, bent | two metals glued, bent: steel, free side | -126.1 | -126.11 | MPa | -0.01 % | 0.5 % |
| Bars and plates, bent | two metals glued, bent: steel, at the joint | 1.116 | 1.116 | MPa | -0.00 % | 0.5 % |
| Bars and plates, bent | two metals glued, bent: aluminium, at the joint | 0.3906 | 0.39061 | MPa | -0.00 % | 0.5 % |
| Bars and plates, bent | two metals glued, bent: aluminium, free side | 74.61 | 74.606 | MPa | 0.01 % | 0.5 % |
| Bars and plates, bent | two metals glued, bent: turn of the end | 1.458 | 1.4579 | deg | 0.01 % | 0.5 % |
| Plate with a hole | stress factor at a hole in a thick plate, middle | 3.2193 | 3.2214 |  | -0.06 % | 2 % |
| Plate with a hole | stress factor at a hole in a thick plate, quarter | 3.1849 | 3.184 |  | 0.03 % | 2 % |
| Plate with a hole | stress factor at a hole in a thick plate, surface | 2.7821 | 2.7942 |  | -0.43 % | 3 % |
| Plate with a hole | thin strip, d/W = 0.2, factor on the full section | 3.157 | 3.14 |  | 0.54 % | 2.5 % |
| Printed layers | stiffness pulled at 0 degrees to the layers | 3500.1 | 3500 | MPa | 0.00 % | 0.1 % |
| Printed layers | stiffness pulled at 45 degrees to the layers | 1957.6 | 1958 | MPa | -0.02 % | 0.1 % |
| Printed layers | share of the strength across layers, 45 degrees | 0.5 | 0.5 |  | -0.00 % | 0.1 % |
| Printed layers | stiffness pulled at 90 degrees to the layers | 2000 | 2000 | MPa | -0.00 % | 0.1 % |
| Printed layers | share of the strength across layers, 90 degrees | 0.5 | 0.5 |  | 0.00 % | 0.1 % |
| Known traps | round seat bonded over a gap, coarse mesh: bonded area | 552.9 | 552.92 | mm2 | -0.00 % | 1 % |
| Known traps | support that touches a bond: its force | 100 | 100 | N | 0.00 % | 0.01 % |
| Known traps | support that touches a bond: false side force + 1 | 1 | 1 | N | 0.00 % | 0.1 % |
| Known traps | narrow ring on a coarse mesh: its area | 49.764 | 49.763 | mm2 | 0.00 % | 4 % |
| Known traps | 0.5 mm inside radius, standard size: found stress | 247.9 | 247.6 | MPa | 0.12 % | 3 % |
| Known traps | 0.5 mm inside radius, start size much too big: found stress | 248.8 | 247.6 | MPa | 0.48 % | 3 % |
| Volume of CAD parts | Motor Plate, volume of the mesh | 6709.2 | 6709.1 | mm3 | 0.00 % | 0.1 % |
| Volume of CAD parts | Motor Plate, volume with small chamfers and text left out | 6709.1 | 6709.1 | mm3 | 0.00 % | 1 % |
| Volume of CAD parts | Motor Plate, length of the box diagonal | 92.407 | 92.407 | mm | 0.00 % | 0.01 % |
| Volume of CAD parts | Motor Plate, worst of 55 faces chosen with the text from "fea.py faces": area | 0.99682 | 1 | share | -0.32 % | 3 % |
| Smallest test of the blocks | patch test, isotropic: largest error in stress | 9.3e-15 | 0 | share | 0.00 % | 1e-07 % |
| Smallest test of the blocks | patch test, printed, layers tilted: largest error in stress | 1.8e-14 | 0 | share | 0.00 % | 1e-07 % |
| Smallest test of the blocks | patch test, printed, with a round hole (curved elements): largest error in stress | 6.5e-06 | 0 | share | 0.00 % | 0.01 % |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Shapes with an answer that is known from a formula or a published paper |
| **Settings** | Every check has its own allowed difference, written down in the program |
| **Number of runs** | 70 checks in 13 groups |
| **State** | Final. Does not depend on the parts. |
| **Result of** | 2026-12-26 |
| **Program** | [validate.py](../../dev/simulation/fea/validate.py) |
| **Raw data** | [validation.json](../../dev/simulation/fea/results/validation.json) |
| **Make it again** | `python dev/simulation/fea/validate.py` |

</details>

More: [the program and its limits](../../dev/simulation/fea/README.md).

<!-- text fa6d2d1cec60 -->
