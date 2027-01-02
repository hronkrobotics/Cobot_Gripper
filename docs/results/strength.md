<!-- written by python dev/tools/results.py, do not edit by hand -->
# Strength

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

Do the parts hold? A computer cuts each part into many small blocks and calculates how the blocks bend. This is called finite elements. The number to look at is the **margin**: allowed stress divided by the highest stress. Above 1 is inside our limit.

We use two limits. Work and handling are compared with our own limit. It lies far below the point where the part bends for good. Accidents have a higher limit, because after an accident the part only has to be whole. For metal and printed plastic it is the point where the part bends for good. For screws and glue it is a limit of our own, about twice the daily one.

| Question | State |
|---|---|
| [Do the parts of OLGA Rail hold?](#do-the-parts-of-olga-rail-hold) | final |
| [Do the parts of OLGA Link hold?](#do-the-parts-of-olga-link-hold) | final |
| [How far does a fingertip give way?](#how-far-does-a-fingertip-give-way) | final |
| [Does our strength program calculate correctly?](#does-our-strength-program-calculate-correctly) | final |

<!-- made from strength_rail=8245c320afd2:final -->
## Do the parts of OLGA Rail hold?

State: **final.**

**For a builder:** At work every part stays inside our limit, but the reserve is small: the thick spring has a margin of 1.0 (load: only the springs, always). The [design experiments](design_experiments.md#did-we-choose-the-best-gear-and-springs-for-olga-rail) judge the same spring with a formula for many strokes and get nearly the same number. Both say: there is no reserve.

These loads are too much. Avoid them:

- **Side screw, after weeks:** front shell (0.6) and back shell (0.6). The margin to bending for good is 2.5. The wall stays bent as long as the hand is mounted. Look at it now and then.
- **Side screw, first day:** front shell (0.7) and back shell (0.7). The margin to bending for good is 1.7. The screw closes the small gap to the robot plate and bends the wall.
- **Deck clicks in:** deck (0.8). The margin to bending for good is 1.7. This lasts only for the moment when the deck clicks in.
- **Slow stop, motor pushes on:** front shell (0.8) and back shell (0.8). The margin to bending for good is 2.0. This is a hand without fingers and a program that keeps pushing with 2.4 N m. Our own firmware lets go earlier, see [the closed stop](design_experiments.md#how-hard-does-olga-rail-hit-its-closed-stop). With fingers the pads meet first.
- **One finger, full force:** jaw (0.8). The margin to bending for good is 1.8. Let the part stand free between both fingers, then both carry the same.
- **Motor 7 N m, one finger:** jaw (0.5), hard finger 80 (0.7), hard finger 62 (0.8) and 3 more. One time is enough to bend or break: jaw, hard finger 80, hard finger 62 and glue of a foot strip. The torque limit in the firmware must keep the motor away from this. Test the limit before the first real grip.
- **Stop at full speed:** front shell (0.6) and back shell (0.7). One time is enough to bend or break: front shell and back shell. The slow zone before both ends must keep the fingers away from this. It works only after homing.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_daily_dark.svg">
  <img src="img/strength_rail_daily_light.svg" width="520" alt="OLGA Rail. Work: no part is over our limit. Smallest margins: Only the springs, always: thick spring 1.0, 50 N side, long finger: rail inserts 1.1, Grip 70 N for hours: front shell 1.2, 50 N from the side: back shell 1.3, 100 N onto the table: rail inserts 1.5, Grip 100 N, long finger: jaw 1.6, Grip 100 N: jaw 1.8, 100 N on one finger: jaw 1.8.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_special_dark.svg">
  <img src="img/strength_rail_special_light.svg" width="520" alt="OLGA Rail. Stops, screws and handling: 5 of 7 loads are over our limit. Smallest margins: Side screw, after weeks: front shell 0.6, Side screw, first day: front shell 0.7, Deck clicks in: deck 0.8, Slow stop, motor pushes on: front shell 0.8, One finger, full force: jaw 0.8, Thumb on the lip: front shell 1.0, Spring seats, always: nose 2.4.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_accident_dark.svg">
  <img src="img/strength_rail_accident_light.svg" width="520" alt="OLGA Rail. Accidents: 2 of 5 are too much for a part. Smallest margins: Motor 7 N m, one finger: jaw 0.5, Stop at full speed: front shell 0.6, Motor 7 N m, both fingers: jaw 1.1, 100 N from the side: rail inserts 1.3, Motor 7 N m, stop: front shell 1.9.">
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

**How far to trust it:** Good for finding the weak place, weaker for the exact value. We compared the stress with a second model that has blocks of another size. For the weakest parts the largest difference was 33 % (front shell), over all parts 68 %. Beside a sharp edge the calculated stress grows with finer blocks and is no true value. We leave the last 1 mm out and list it below. A few of these values are true ones. With them more places are over the limit: front shell with 0.84 instead of 1.07 (motor 7 N m, one finger) and back shell with 0.99 instead of 1.23 (only the springs, always). The strength of the printed plastic is a careful guess until somebody breaks test bars. Many screwed joints count as glued. Heat, wear, bad prints and a hit by a fast robot are not in it.

<details><summary>All numbers of the charts, and every part that is over its limit</summary>

| Load | Part | Stress | Open | Calculated | Allowed | Margin |
|---|---|---|---|---|---|---:|
| only the springs, all the time | Spring K44, the thick one | shear | 140 mm | 697 MPa | 700 MPa | 1.00 |
| only the springs, all the time | Spring K17, the thin one | shear | 140 mm | 608 MPa | 700 MPa | 1.15 |
| only the springs, all the time | Front Shell | across the layers | 140 mm | 4.18 MPa | 5 MPa | 1.20 |
| only the springs, all the time | Back Shell | across the layers | 140 mm | 4.17 MPa | 5 MPa | 1.20 |
| only the springs, all the time | M3 of the Motor Plate in the slots | shear | 140 mm | 25.7 N | 200 N | 7.79 |
| 50 N at one fingertip of the long finger 80 across the grip | M3 inserts behind the rails | pull | 140 mm | 228 N | 250 N | 1.10 |
| 50 N at one fingertip of the long finger 80 across the grip | Back Shell | across the layers | 140 mm | 7.05 MPa | 8 MPa | 1.14 |
| 50 N at one fingertip of the long finger 80 across the grip | Front Shell | across the layers | 140 mm | 6.96 MPa | 8 MPa | 1.15 |
| 50 N at one fingertip of the long finger 80 across the grip | Motor Plate | von Mises | 0 mm | 42.5 MPa | 90 MPa | 2.12 |
| 50 N at one fingertip of the long finger 80 across the grip | Blocks MGN9C | percent of the static load | 0 mm | 23 % | 50 % | 2.18 |
| grip 70 N at both fingertips for hours | Front Shell | across the layers | 140 mm | 4.15 MPa | 5 MPa | 1.21 |
| grip 70 N at both fingertips for hours | Back Shell | across the layers | 140 mm | 4.14 MPa | 5 MPa | 1.21 |
| grip 70 N at both fingertips for hours | Hard Finger 80 | along the layers | 0 mm | 5.37 MPa | 10 MPa | 1.86 |
| grip 70 N at both fingertips for hours | Hard Finger 62 | along the layers | 0 mm | 5.08 MPa | 10 MPa | 1.97 |
| grip 70 N at both fingertips for hours | Jaw | von Mises | 0 mm | 48.6 MPa | 130 MPa | 2.68 |
| 50 N at one fingertip across the grip: front, rear, up, down | Back Shell | across the layers | 140 mm | 5.98 MPa | 8 MPa | 1.34 |
| 50 N at one fingertip across the grip: front, rear, up, down | M3 inserts behind the rails | pull | 140 mm | 187 N | 250 N | 1.34 |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | across the layers | 140 mm | 5.9 MPa | 8 MPa | 1.36 |
| 50 N at one fingertip across the grip: front, rear, up, down | Motor Plate | von Mises | 0 mm | 36.7 MPa | 90 MPa | 2.45 |
| 50 N at one fingertip across the grip: front, rear, up, down | Jaw | von Mises | 140 mm | 48.3 MPa | 130 MPa | 2.69 |
| 100 N presses the hand onto the table, on both tips or on one | M3 inserts behind the rails | pull | 140 mm | 159 N | 250 N | 1.57 |
| 100 N presses the hand onto the table, on both tips or on one | Front Shell | across the layers | 140 mm | 4.31 MPa | 8 MPa | 1.86 |
| 100 N presses the hand onto the table, on both tips or on one | Back Shell | across the layers | 140 mm | 4.3 MPa | 8 MPa | 1.86 |
| 100 N presses the hand onto the table, on both tips or on one | Hard Finger 80 | along the layers | 0 mm | 6.55 MPa | 16 MPa | 2.44 |
| 100 N presses the hand onto the table, on both tips or on one | Hard Finger 62 | along the layers | 0 mm | 6.27 MPa | 16 MPa | 2.55 |
| grip 100 N at both fingertips of the long fingers 80 | Jaw | von Mises | 0 mm | 81.1 MPa | 130 MPa | 1.60 |
| grip 100 N at both fingertips of the long fingers 80 | Front Shell | across the layers | 140 mm | 4.16 MPa | 8 MPa | 1.92 |
| grip 100 N at both fingertips of the long fingers 80 | Back Shell | across the layers | 140 mm | 4.12 MPa | 8 MPa | 1.94 |
| grip 100 N at both fingertips of the long fingers 80 | Hard Finger 80 | along the layers | 0 mm | 7.67 MPa | 16 MPa | 2.09 |
| grip 100 N at both fingertips of the long fingers 80 | M3 between rack and jaw | shear | 140 mm | 282 N | 600 N | 2.13 |
| grip 100 N at both fingertips | Jaw | von Mises | 0 mm | 70.9 MPa | 130 MPa | 1.83 |
| grip 100 N at both fingertips | Front Shell | across the layers | 140 mm | 4.15 MPa | 8 MPa | 1.93 |
| grip 100 N at both fingertips | Back Shell | across the layers | 140 mm | 4.13 MPa | 8 MPa | 1.94 |
| grip 100 N at both fingertips | Hard Finger 80 | along the layers | 0 mm | 7.67 MPa | 16 MPa | 2.09 |
| grip 100 N at both fingertips | Hard Finger 62 | along the layers | 0 mm | 7.26 MPa | 16 MPa | 2.20 |
| 100 N at the tip of one finger, the other one touches nothing | Jaw | von Mises | 0 mm | 70.9 MPa | 130 MPa | 1.83 |
| 100 N at the tip of one finger, the other one touches nothing | Front Shell | across the layers | 140 mm | 4.16 MPa | 8 MPa | 1.92 |
| 100 N at the tip of one finger, the other one touches nothing | Back Shell | across the layers | 140 mm | 4.15 MPa | 8 MPa | 1.93 |
| 100 N at the tip of one finger, the other one touches nothing | Hard Finger 80 | along the layers | 0 mm | 7.67 MPa | 16 MPa | 2.09 |
| 100 N at the tip of one finger, the other one touches nothing | Hard Finger 62 | along the layers | 0 mm | 7.26 MPa | 16 MPa | 2.20 |
| the same after weeks: the plastic has crept to half of its stiffness | Front Shell | along the layers |  | 15.9 MPa | 10 MPa | 0.63 |
| the same after weeks: the plastic has crept to half of its stiffness | Back Shell | along the layers |  | 15.9 MPa | 10 MPa | 0.63 |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Front Shell | along the layers |  | 22.5 MPa | 16 MPa | 0.71 |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Back Shell | along the layers |  | 22.7 MPa | 16 MPa | 0.71 |
| tongue of the deck while it clicks in, bent as far as its bump stands out | Deck | von Mises |  | 110 MPa | 90 MPa | 0.82 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Front Shell | along the layers | 0 mm | 19.1 MPa | 16 MPa | 0.84 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Back Shell | across the layers | 0 mm | 9.52 MPa | 8 MPa | 0.84 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | M3 of the Motor Plate in the slots | shear | 0 mm | 121 N | 200 N | 1.65 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Glue between hub and gear | mean shear | 0 mm | 3 MPa | 5 MPa | 1.67 |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | M2.5 in the hub | shear | 0 mm | 153 N | 300 N | 1.96 |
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
| full speed into a stop, the motor pushes on (accident) | Front Shell | across the layers | 140 mm | 28.9 MPa | 20 MPa | 0.69 |
| full speed into a stop, the motor pushes on (accident) | Back Shell | across the layers | 140 mm | 28.2 MPa | 20 MPa | 0.71 |
| full speed into a stop, the motor pushes on (accident) | Glue between hub and gear | mean shear | 140 mm | 8.51 MPa | 10 MPa | 1.18 |
| full speed into a stop, the motor pushes on (accident) | M3 of the Motor Plate in the slots | shear | 0 mm | 306 N | 400 N | 1.31 |
| full speed into a stop, the motor pushes on (accident) | M2.5 in the hub | shear | 140 mm | 434 N | 600 N | 1.38 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Jaw | von Mises | 140 mm | 235 MPa | 276 MPa | 1.17 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 80 | along the layers | 140 mm | 25.5 MPa | 40 MPa | 1.57 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 62 | along the layers | 140 mm | 24.1 MPa | 40 MPa | 1.66 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | M3 between rack and jaw | shear | 140 mm | 695 N | 1200 N | 1.73 |
| 7 N m of the motor and the springs on a part between both fingers (accident) | M3 of the Motor Plate in the slots | shear | 0 mm | 184 N | 400 N | 2.18 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | M3 inserts behind the rails | pull | 140 mm | 362 N | 500 N | 1.38 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Back Shell | across the layers | 140 mm | 12 MPa | 20 MPa | 1.66 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Front Shell | across the layers | 140 mm | 11.9 MPa | 20 MPa | 1.68 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Motor Plate | von Mises | 0 mm | 71.7 MPa | 193 MPa | 2.69 |
| 100 N at one fingertip across the grip: front, rear, up, down (accident) | Blocks MGN9C | percent of the static load | 0 mm | 36.2 % | 100 % | 2.76 |
| 7 N m of the motor against a stop (accident) | Front Shell | along the layers | 0 mm | 20.6 MPa | 40 MPa | 1.94 |
| 7 N m of the motor against a stop (accident) | Back Shell | across the layers | 0 mm | 10.3 MPa | 20 MPa | 1.95 |
| 7 N m of the motor against a stop (accident) | M3 of the Motor Plate in the slots | shear | 0 mm | 130 N | 400 N | 3.08 |
| 7 N m of the motor against a stop (accident) | Glue between hub and gear | mean shear | 140 mm | 3.22 MPa | 10 MPa | 3.11 |
| 7 N m of the motor against a stop (accident) | M2.5 in the hub | shear | 140 mm | 164 N | 600 N | 3.65 |

</details>

<details><summary>Sharp edges: 52 values over the limit that the margin leaves out, 6 of them are real</summary>

| Load | Part | Stress | At the edge | Allowed | Margin beside it | What it means |
|---|---|---|---|---|---:|---|
| full speed into a stop, the motor pushes on (accident) | Back Shell | across the layers | 33.4 MPa | 20 MPa | 0.71 | real, about the same as beside it |
| full speed into a stop, the motor pushes on (accident) | Front Shell | across the layers | 32.2 MPa | 20 MPa | 0.69 | real, about the same as beside it |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Back Shell | across the layers | 11.9 MPa | 8 MPa | 0.84 | real, about the same as beside it |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Front Shell | across the layers | 11.7 MPa | 8 MPa | 0.84 | real, about the same as beside it |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Front Shell | across the layers | 23.5 MPa | 20 MPa | 1.07 | real, about the same as beside it |
| only the springs, all the time | Back Shell | along the layers | 10 MPa | 10 MPa | 1.23 | real, about the same as beside it |
| the same after weeks: the plastic has crept to half of its stiffness | Front Shell | along the layers | 54.6 MPa | 10 MPa | 0.63 | no true value, grows with finer blocks |
| the same after weeks: the plastic has crept to half of its stiffness | Back Shell | along the layers | 52.6 MPa | 10 MPa | 0.63 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Jaw | von Mises | 1001 MPa | 276 MPa | 0.58 | no true value, grows with finer blocks |
| the same after weeks: the plastic has crept to half of its stiffness | Front Shell | across the layers | 17 MPa | 5 MPa | 0.75 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Front Shell | across the layers | 26.5 MPa | 8 MPa | 0.74 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 80 | along the layers | 125 MPa | 40 MPa | 0.78 | no true value, grows with finer blocks |
| the same after weeks: the plastic has crept to half of its stiffness | Back Shell | across the layers | 15.4 MPa | 5 MPa | 0.73 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 80 | across the layers | 60.8 MPa | 20 MPa | 0.85 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Back Shell | across the layers | 24.2 MPa | 8 MPa | 0.72 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 62 | along the layers | 108 MPa | 40 MPa | 0.83 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Front Shell | along the layers | 41.7 MPa | 16 MPa | 0.71 | no true value, grows with finer blocks |
| a side screw with 1.0 N m pulls the wall over 0.2 mm of air onto the robot plate, first day | Back Shell | along the layers | 39.8 MPa | 16 MPa | 0.71 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 80 | along the layers | 39 MPa | 16 MPa | 1.00 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Jaw | von Mises | 309 MPa | 130 MPa | 0.86 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 80 | across the layers | 19 MPa | 8 MPa | 1.09 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 62 | along the layers | 33.9 MPa | 16 MPa | 1.06 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Front Shell | along the layers | 73.9 MPa | 40 MPa | 0.78 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Back Shell | along the layers | 72.2 MPa | 40 MPa | 0.79 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Jaw | von Mises | 489 MPa | 276 MPa | 1.17 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Front Shell | along the layers | 28.2 MPa | 16 MPa | 0.84 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Back Shell | along the layers | 27.6 MPa | 16 MPa | 0.85 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Hard Finger 62 | across the layers | 33.8 MPa | 20 MPa | 0.95 | no true value, grows with finer blocks |
| only the springs, all the time | Front Shell | across the layers | 8.31 MPa | 5 MPa | 1.20 | no true value, grows with finer blocks |
| only the springs, all the time | Back Shell | across the layers | 8.26 MPa | 5 MPa | 1.20 | no true value, grows with finer blocks |
| grip 70 N at both fingertips for hours | Back Shell | across the layers | 7.97 MPa | 5 MPa | 1.21 | no true value, grows with finer blocks |
| grip 70 N at both fingertips for hours | Front Shell | across the layers | 7.96 MPa | 5 MPa | 1.21 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 80 | along the layers | 62.4 MPa | 40 MPa | 1.57 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 80 | across the layers | 30.4 MPa | 20 MPa | 1.70 | no true value, grows with finer blocks |
| full speed into a stop, the motor pushes on (accident) | Motor Plate | von Mises | 287 MPa | 193 MPa | 2.80 | no true value, grows with finer blocks |
| 50 N at one fingertip of the long finger 80 across the grip | Back Shell | across the layers | 11.3 MPa | 8 MPa | 1.14 | no true value, grows with finer blocks |
| 50 N at one fingertip of the long finger 80 across the grip | Front Shell | across the layers | 11.1 MPa | 8 MPa | 1.15 | no true value, grows with finer blocks |
| 7 N m of the motor and the springs on a part between both fingers (accident) | Hard Finger 62 | along the layers | 54.2 MPa | 40 MPa | 1.66 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Hard Finger 62 | across the layers | 10.6 MPa | 8 MPa | 1.21 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Rack | von Mises | 769 MPa | 600 MPa | 3.70 | no true value, grows with finer blocks |
| slowly into an end stop with 30 rpm, and the program keeps pushing with 2.4 N m | Motor Plate | von Mises | 115 MPa | 90 MPa | 3.29 | no true value, grows with finer blocks |
| grip 100 N at both fingertips of the long fingers 80 | Jaw | von Mises | 161 MPa | 130 MPa | 1.60 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Front Shell | across the layers | 9.4 MPa | 8 MPa | 1.36 | no true value, grows with finer blocks |
| 50 N at one fingertip across the grip: front, rear, up, down | Back Shell | across the layers | 9.35 MPa | 8 MPa | 1.34 | no true value, grows with finer blocks |
| grip 100 N at both fingertips | Jaw | von Mises | 144 MPa | 130 MPa | 1.83 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Jaw | von Mises | 144 MPa | 130 MPa | 1.83 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Front Shell | across the layers | 8.85 MPa | 8 MPa | 1.86 | no true value, grows with finer blocks |
| 100 N presses the hand onto the table, on both tips or on one | Back Shell | across the layers | 8.85 MPa | 8 MPa | 1.86 | no true value, grows with finer blocks |
| 7 N m of the motor and both springs on one finger alone, if the torque limit of the firmware fails (accident) | Back Shell | across the layers | 22 MPa | 20 MPa | 1.21 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Front Shell | across the layers | 8.18 MPa | 8 MPa | 1.92 | no true value, grows with finer blocks |
| 100 N at the tip of one finger, the other one touches nothing | Back Shell | across the layers | 8.12 MPa | 8 MPa | 1.93 | no true value, grows with finer blocks |
| one finger alone gets all that the torque limit of the firmware and both springs give, about 208 N | Front Shell | across the layers | 8.02 MPa | 8 MPa | 1.34 | no true value, grows with finer blocks |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 20 loads: 8 from work, 7 from stops, screws and handling, 5 accidents. The table under the charts describes each one |
| **Settings** | Hand 0, 70, 100, 140 mm open, the worst one counts<br>Stress nearer than 1 mm to a sharp edge does not count for the margin. The table of the sharp edges lists it<br>Printed PET-CF: 16 MPa along the layers and 8 across them for a short time<br>Printed PET-CF: 10 MPa along the layers and 5 across them for hours<br>Printed PET-CF: 40 MPa along the layers and 20 across them before it bends for good |
| **Number of runs** | 481 results for 34 parts. One model has 43,986 to 287,760 numbers to find |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [rail.py](../../dev/simulation/fea/olga/rail.py) with our own [finite element program](../../dev/simulation/fea/README.md) |
| **Raw data** | [rail.json](../../dev/simulation/fea/olga/results/rail.json), [numbers_fea_rail.json](../../dev/simulation/fea/olga/results/numbers_fea_rail.json) |
| **Make it again** | `python dev/simulation/fea/olga/rail.py` |

</details>

More: [all parts, and what is not covered](../../dev/simulation/fea/olga/results/rail.md), [how the stress is judged](../../dev/simulation/fea/README.md#how-the-stress-is-judged).

<!-- made from strength_link=893bf75f1920:final -->
## Do the parts of OLGA Link hold?

State: **final.**

**For a builder:** At work 6 of 11 loads go over our limit. The weakest place is the outer arm with a margin of 0.7 (load: 70 N for hours, long finger).

These loads are too much. Avoid them:

- **70 N for hours, long finger:** outer arm (0.7). The margin to bending for good is 3.1.
- **Grip 70 N for hours:** outer arm (0.8). The margin to bending for good is 3.3.
- **Grip 100 N, long finger:** front bearing (0.8). The margin to bending for good is 1.7.
- **100 N on one long finger:** front bearing (0.8). The margin to bending for good is 1.7.
- **Grip 100 N:** front bearing (0.9). The margin to bending for good is 1.9.
- **100 N on one finger:** front bearing (0.9). The margin to bending for good is 1.9.
- **Screws tightened:** M3 insert with 0.4 N m (0.3), M3 insert with 0.2 N m (front posts) (0.7) and lever cover under its M2.5 head (0.9). The margin to bending for good is 0.7, so it bends for good.
- **Stop at full speed:** motor plate slips (0.1). One time is enough to bend or break: motor plate slips.
- **Motor 7 N m, stop:** motor plate slips (0.7). One time is enough to bend or break: motor plate slips.
- **One finger, full force:** front bearing (0.7) and M4 screws of the foot (0.9). One time is enough to bend or break: front bearing and M4 screws of the foot.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_link_daily_dark.svg">
  <img src="img/strength_link_daily_light.svg" width="520" alt="OLGA Link. Work: 6 of 11 loads are over our limit. Smallest margins: 70 N for hours, long finger: outer arm 0.7, Grip 70 N for hours: outer arm 0.8, Grip 100 N, long finger: front bearing 0.8, 100 N on one long finger: front bearing 0.8, Grip 100 N: front bearing 0.9, 100 N on one finger: front bearing 0.9, Grip 70 N + 50 N side: front bearing 1.0, Only the springs, always: outer arm 1.1, 50 N side, long finger: inner arm 1.1, 50 N from the side: inner arm 1.2, 100 N onto the table: back shell 1.7.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_link_special_dark.svg">
  <img src="img/strength_link_special_light.svg" width="520" alt="OLGA Link. Stops, screws and handling: 1 of 6 loads are over our limit. Smallest margins: Screws tightened: M3 insert with 0.4 N m 0.3, Slow stop, motor pushes on: motor plate slips 1.0, Finger screw, always: knuckle seat 1.0, Thumb on the rear door: rear door 1.0, Spring locked, assembly: spring tube 1.2, Spring at work, always: spring post 1.2.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_link_accident_dark.svg">
  <img src="img/strength_link_accident_light.svg" width="520" alt="OLGA Link. Accidents: 3 of 5 are too much for a part. Smallest margins: Stop at full speed: motor plate slips 0.1, Motor 7 N m, stop: motor plate slips 0.7, One finger, full force: front bearing 0.7, 100 N side, long: knuckle seat 1.6, 100 N from the side: front bearing 1.7.">
</picture>
</p>

**How far to trust it:** Good for finding the weak place, weaker for the exact value. We compared the stress with a second model that has blocks of another size. For the weakest parts the largest difference was 19 % (outer arm), over all parts 103 %. Beside a sharp edge the calculated stress grows with finer blocks and is no true value. We leave the last 2 mm out and list it below. A few of these values are true ones. With them more places are over the limit: outer arm with 0.68 instead of 1.21 (grip 70 N for hours), outer arm with 0.72 instead of 1.01 (70 N for hours, long finger), outer arm with 0.79 instead of 1.13 (grip 70 N for hours), outer arm with 0.82 instead of 1.12 (only the springs, always), outer arm with 0.84 instead of 1.20 (only the springs, always), knuckle seat with 0.85 instead of 1.06 (finger screw, always), spring tube with 0.87 instead of 1.22 (spring locked, assembly), outer arm with 0.90 instead of 1.10 (70 N for hours, long finger), outer arm with 0.91 instead of 1.01 (grip 100 N, long finger) and outer arm with 0.91 instead of 1.01 (100 N on one long finger). The strength of the printed plastic is a careful guess until somebody breaks test bars. Many screwed joints count as glued. Heat, wear, bad prints and a hit by a fast robot are not in it.

<details><summary>All numbers of the charts, and every part that is over its limit</summary>

| Load | Part | Stress | Open | Calculated | Allowed | Margin |
|---|---|---|---|---|---|---:|
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm, skin on its glued pins | across the layers | 134 mm | 6.43 MPa | 5 MPa | 0.78 |
| hard finger 80: grip 70 N at both fingertips for hours | Inner Arm | along the layers | 0 mm | 9.86 MPa | 10 MPa | 1.01 |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm | along the layers | 134 mm | 9.89 MPa | 10 MPa | 1.01 |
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
| screws_tight | M3 insert with 0.4 N m | pull |  | 667 N | 250 N | 0.38 |
| screws_tight | M3 insert with 0.2 N m (front posts) | pull |  | 333 N | 250 N | 0.75 |
| screws_tight | Lever Cover under its M2.5 head, 0.1 N m | pressure |  | 10.3 MPa | 10 MPa | 0.97 |
| screws_tight | M2.5 x 8 in the motor ring, 0.25 N m | shear of the thread |  | 73.8 MPa | 75 MPa | 1.02 |
| screws_tight | Flange nut M5 in the knuckle, 0.55 N m | pressure |  | 9.12 MPa | 10 MPa | 1.10 |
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

<details><summary>Sharp edges: 164 values over the limit that the margin leaves out, 12 of them are real</summary>

| Load | Part | Stress | At the edge | Allowed | Margin beside it | What it means |
|---|---|---|---|---|---:|---|
| grip 70 N at both fingers for hours | Outer Arm | across the layers | 7.35 MPa | 5 MPa | 1.21 | real, about the same as beside it |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm, skin on its glued pins | across the layers | 7.09 MPa | 5 MPa | 0.78 | real, about the same as beside it |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm | along the layers | 13.9 MPa | 10 MPa | 1.01 | real, about the same as beside it |
| grip 70 N at both fingers for hours | Outer Arm, skin on its glued pins | across the layers | 6.5 MPa | 5 MPa | 0.85 | real, about the same as beside it |
| grip 70 N at both fingers for hours | Outer Arm | along the layers | 12.6 MPa | 10 MPa | 1.13 | real, about the same as beside it |
| only the springs, all the time | Outer Arm, skin on its glued pins | across the layers | 6.03 MPa | 5 MPa | 1.12 | real, about the same as beside it |
| only the springs, all the time | Outer Arm | across the layers | 5.92 MPa | 5 MPa | 1.20 | real, about the same as beside it |
| M5 of the finger at 0.55 N m, 550 N for ever | Knuckle Seat | along the layers | 11.7 MPa | 10 MPa | 1.06 | real, about the same as beside it |
| spring locked short for the assembly, 138 N on the two lugs | Spring Tube | along the layers | 18.2 MPa | 16 MPa | 1.22 | real, about the same as beside it |
| hard finger 80: grip 70 N at both fingertips for hours | Outer Arm, skin on its glued pins | along the layers | 11 MPa | 10 MPa | 1.10 | real, about the same as beside it |
| hard finger 80: grip 100 N at both fingertips | Outer Arm, skin on its glued pins | across the layers | 8.76 MPa | 8 MPa | 1.01 | real, about the same as beside it |
| hard finger 80: 100 N at the tip of one finger | Outer Arm, skin on its glued pins | across the layers | 8.76 MPa | 8 MPa | 1.01 | real, about the same as beside it |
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

More: [the run on the older parts](../../dev/simulation/fea/olga/results/link.md).

<!-- made from fingertip_give.rail=c2fac232b873:final fingertip_give.link=43f5ee1e22d2:final -->
## How far does a fingertip give way?

State: **final.**

**For a builder:** Under 50 N of grip a fingertip of OLGA Rail moves 0.21 mm, under 50 N from the side 1.1 mm. Under 50 N of grip a fingertip of OLGA Link moves 2.2 mm, under 50 N from the side 1.7 mm. So do not push parts sideways with the fingers when the place must be exact.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingertip_give_dark.svg">
  <img src="img/fingertip_give_light.svg" width="520" alt="Grip, 50 N on each finger: OLGA Rail 0.21 mm, OLGA Link 2.2 mm; 50 N from the side, one finger: OLGA Rail 1.1 mm, OLGA Link 1.7 mm.">
</picture>
</p>

**How far to trust it:** The shape and the metal parts are known well. The printed plastic can be softer than our guess, and then the hand gives way more. Play comes on top: see [play and tolerances](play_and_tolerances.md).

<details><summary>All numbers of the chart</summary>

| Load | OLGA Rail | OLGA Link |
|---|---|---|
| Grip, 50 N on each finger | 0.21 mm | 2.17 mm |
| 50 N from the side, one finger | 1.10 mm | 1.68 mm |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 50 N on both fingertips in the grip direction, and 50 N on one fingertip from the side |
| **Settings** | All parts together: finger, arms or jaw, bearings, body and foot. Without play. The worst opening counts |
| **State** | OLGA Rail: Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same<br>OLGA Link: Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | OLGA Rail: 2026-12-25, check number of the parts `457e2ebc`<br>OLGA Link: 2026-12-26, check number of the parts `c4ac09be` |
| **Program** | [link.py and rail.py](../../dev/simulation/fea/olga) |
| **Raw data** | [numbers_fea_rail.json](../../dev/simulation/fea/olga/results/numbers_fea_rail.json), [rail.json](../../dev/simulation/fea/olga/results/rail.json), [numbers_fea_link.json](../../dev/simulation/fea/olga/results/numbers_fea_link.json), [link.json](../../dev/simulation/fea/olga/results/link.json) |
| **Make it again** | `python dev/simulation/fea/olga/rail.py`<br>`python dev/simulation/fea/olga/link.py` |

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

<!-- text d10ad0d62f5f -->
