# Which size matters on OLGA Iris?

> **Status: calculated, nothing was measured.** These experiments ran in a computer. They show what our model believes. Only a real hand can say if the model is right.

[OLGA Iris](../../../../mechanical/iris/DESIGN.md) has many sizes that could be different: the place of the pivots, the length of the arms, the teeth, the springs. This page says what each of them does, whether we chose well, and what was given up.

## The short answer

- The hand is a good choice for its width. Of all hands with teeth 15 mm wide that could be built, the best one that is not wider than 147 mm holds 24.9 N with each finger for hours. The chosen one holds 24.4 N.
- The printed teeth decide how hard the program may press. Teeth 18 mm wide instead of 15 would give 36 instead of 31 N on a part of 80 mm. The hand would be 3 mm longer and about 40 g heavier, and it would need a wider steel gear. Before that the arm has to get stronger around the steel core of the finger, see [the arms](#3-the-arms).
- The springs can give a little more. Wound 88 instead of 80 degrees they press with 5.6 instead of 4.9 N on each finger, with the same part. A softer and longer spring would give 8 to 9 N.
- Force was given up. Closed, the motor could press with 47 N on each finger. The program allows 24 N, because it cannot see whether one finger touches the part or all three.

## What we changed

| What | Low | As designed | High |
|---|---:|---:|---:|
| Pivots, distance from the middle of the hand | 42 mm | 45 mm | 48 mm |
| Arms, shorter than this distance | 0 mm | 0 mm | 4 mm |
| Teeth, module | 1.5 | 1.5 | 2 |
| Gear ratio, full circle of the sector to the gear | 2.0 | 2.33 | 2.75 |
| Teeth, width | 12 mm | 15 mm | 18 mm |
| Arms, height | 15 mm | 17 mm | 19 mm |
| Springs, wound in the closed hand | 65° | 80° | 95° |
| Fingers, radius | 7.5 mm | 8.5 mm | 10 mm |

These were the sizes that were really open. The motor, the two ball bearings of each arm, the steel cores of 60 mm, the foot and the robot plate stay the same in every run. The levels are real parts: a gear always has a number of teeth that can be divided by 3, because three screws lie under it and a key has to reach each of them through a gap. So the gear ratio of a run is only near its level, and the effects are calculated with the ratio that the run really has. Every run turns its arms as far as the chosen hand. The largest opening is therefore a result.

### The plan

All combinations of the low and the high values are 256. An arm needs a strength calculation of several minutes, so we took 16 well chosen combinations plus the hand as designed. It is a 2^(8-4) fractional factorial of resolution IV: the effect of one size is never mixed up with another size or with a pair of sizes. Pairs are mixed with other pairs. Arm length follows ratio x module x tooth width, arm height follows pivots x module x tooth width, the springs follow pivots x ratio x module, and the fingers follow pivots x ratio x tooth width.

Forces, opening, width, time and play need no strength calculation of the arm. We calculated them for all 256 combinations. There nothing is mixed, and it shows how good the 16 runs are: their effects on the grip differ by 1.8 N at most from the effects of all 256.

## What each size does

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../../../docs/results/img/iris_sizes_dark.svg">
  <img src="../../../../docs/results/img/iris_sizes_light.svg" width="440" alt="Table of colors: wider teeth bring 40 % grip, springs wound more bring 57 % grip without power, pivots further out open the hand 15 % wider and make it 13 % wider, higher arms take 39 % off the stress in the arms">
</picture>

Average over all runs, from the low to the high value. 0 stands for less than 1.5 %.

<!-- table effects -->
| Answer | As designed | Pivots, distance from the middle, 42 to 48 mm | Arms, shorter than this distance, 0 to 4 mm | Teeth, module, 1.5 to 2 mm | Gear ratio, sector to gear, 2 to 2.75 | Teeth, width, 12 to 18 mm | Arms, height, 15 to 19 mm | Springs, wound in the closed hand, 65 to 95 degrees | Fingers, radius, 7.5 to 10 mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Grip for hours, weakest opening, each finger, N | 24.4 | −2.3 | +2.8 | +2.4 | +4.9 | +2.8 | 0 | +2.1 | 0 |
| Grip, short, weakest opening, each finger, N | 24.4 | 0 | +2.7 | +6.6 | +2.4 | +9.9 | +1.7 | +0.8 | +0.5 |
| What the motor could press, weakest opening, each finger, N | 46.8 | −7.1 | +5.2 | 0 | +13.6 | 0 | 0 | +2.7 | 0 |
| Grip without power, weakest opening, each finger, N | 4.9 | −0.7 | +0.7 | 0 | −0.6 | 0 | 0 | +2.8 | −0.1 |
| Largest opening, mm | 150 | +22 | −7 | 0 | 0 | 0 | 0 | 0 | −5 |
| Width of the hand, mm | 147.2 | +18.7 | 0 | 0 | +5.5 | 0 | 0 | 0 | 0 |
| Time to close from wide open, s | 1.03 | 0 | 0 | 0 | +0.33 | 0 | 0 | 0 | −0.03 |
| Torque to wait wide open (the motor holds 1.10), N m | 1.02 | 0 | 0 | +0.02 | −0.32 | 0 | 0 | +0.15 | −0.02 |
| Play at a fingertip, springs not pressing, mm | 0.67 | +0.02 | −0.03 | 0 | −0.06 | −0.04 | 0 | 0 | 0 |
| Root of a tooth, all three fingers touch, 2.43 N m (limit 16), MPa | 9.5 | −1.4 | 0 | −2.6 | +1.8 | −3.5 | 0 | 0 | 0 |
| Root of a tooth, one finger blocked alone, 1.10 N m (limit 16), MPa | 18.4 | −2.9 | 0 | −5.0 | +2.1 | −6.8 | 0 | +1.1 | 0 |
| Arm, 100 N at the finger (limit 16), MPa | 9.2 | +0.7 | −1.3 | −0.9 | −0.4 | −1.5 | −3.5 | 0 | −3.0 |
| Arm, across the layers, 100 N at the finger (limit 8), MPa | 4.7 | +0.6 | −0.5 | 0 | −0.1 | −0.2 | −2.0 | 0 | −0.8 |
| Give of a fingertip, 50 N of grip, mm | 0.34 | +0.06 | −0.04 | 0 | 0 | −0.02 | −0.08 | 0 | −0.02 |
| Give of a fingertip, 50 N from the side, mm | 0.29 | +0.03 | −0.02 | 0 | 0 | −0.01 | −0.08 | 0 | −0.01 |
| Mass of the hand, g | 1495 | +107 | 0 | 0 | 0 | +74 | +25 | 0 | +27 |
<!-- end of effects -->

Grip, short, is the most that the program allows on one finger. It is set by the root of a tooth when one finger is blocked alone. Grip for hours is the same, or what the motor can hold with 1.10 N m without getting too warm, whichever is less. In the chosen hand both are the same number, so OLGA Iris has no stronger short grip.

The stress in the arm counts from 2 mm beside an edge on. An effect below 1.6 MPa can be chance there.

Few pairs of sizes do more or less than their sum:

- For hours, coarse teeth and wide teeth together bring 2.5 N less than their two effects added. One of them is enough, then the heat of the motor is the limit.
- For the short grip, higher arms help only together with wider or coarser teeth (1.7 N). In the chosen hand the teeth give up first at nearly every opening. Only from 120 mm on is the arm the limit.
- Everything else is the sum of the single effects, within a few percent.

Six of the 16 runs cannot be built, and 96 of all 256:

<!-- table not buildable -->
| Run | Pivots, distance from the middle | Arms, shorter than this distance | Teeth, module | Gear ratio, sector to gear | Teeth, width | Arms, height | Springs, wound in the closed hand | Fingers, radius | Why it cannot be built |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 48 | 0 | 1.5 | 2 | 12 | 19 | 95 | 10 | no way for the key to the screws under the gear |
| 7 | 42 | 0 | 2 | 2.75 | 12 | 19 | 65 | 10 | gear with 12 teeth: cut away at the root |
| 8 | 48 | 0 | 2 | 2.75 | 12 | 15 | 95 | 7.5 | gear with 12 teeth: cut away at the root; motor turns 389 degrees |
| 10 | 48 | 4 | 1.5 | 2 | 18 | 15 | 95 | 7.5 | no way for the key to the screws under the gear |
| 15 | 42 | 4 | 2 | 2.75 | 18 | 15 | 65 | 7.5 | gear with 12 teeth: cut away at the root |
| 16 | 48 | 4 | 2 | 2.75 | 18 | 19 | 95 | 10 | gear with 12 teeth: cut away at the root; motor turns 380 degrees |
<!-- end of not buildable -->

A gear with 12 teeth is cut away at the root when it is made, and with 21 teeth no key reaches the three screws under it. These runs only show the direction.

## 1. Grip: gears, teeth and arms

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../../../docs/results/img/iris_every_hand_dark.svg">
  <img src="../../../../docs/results/img/iris_every_hand_light.svg" width="440" alt="Dots for every hand that could be built, width against force for hours. The chosen hand lies at the upper edge of the cloud: 147 mm wide, 24.4 N">
</picture>

`search` tries every pair of gears with 15 to 30 and 20 to 60 teeth, and arms up to 9 mm shorter than the distance of the pivots. 161 of these hands open 150 mm, can be printed and built, and can wait wide open. The chosen one stands at the upper edge. More grip needs a wider hand: about 2 N for every 5 mm.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../../../docs/results/img/iris_better_dark.svg">
  <img src="../../../../docs/results/img/iris_better_light.svg" width="440" alt="Bars: as designed 31 N, teeth 18 mm wide and arms 4 mm shorter 39 N, coarser teeth 38 N, teeth 18 mm wide 36 N, arms 4 mm shorter 33 N, thicker fingers, pivots further out and higher arms 31 N">
</picture>

| One change at a time | For hours, weakest opening | Short, part of 80 mm | Without power, closed | Width of the hand | Closes in | To wait wide open |
|---|---:|---:|---:|---:|---:|---:|
| As designed | 24.4 N | 30.6 N | 4.9 N | 147 mm | 1.03 s | 1.02 N m |
| Teeth 18 mm wide | 24.8 N | 36.0 N | 4.9 N | 147 mm | 1.03 s | 1.02 N m |
| Arms 4 mm shorter | 27.0 N | 32.9 N | 5.6 N | 151 mm | 1.16 s | 1.10 N m |
| Both | 27.8 N | 38.7 N | 5.6 N | 151 mm | 1.16 s | 1.10 N m |
| Teeth of module 2, 15 and 30 teeth | 20.9 N | 37.6 N | 3.8 N | 146 mm | 0.88 s | 1.10 N m |
| Opens only 120 mm | 24.4 N | 30.6 N | 4.9 N | 133 mm | 0.73 s | 0.83 N m |

These forces are not rounded, so that small differences can be seen. The firmware rounds its table of torques down to steps of 0.05 N m. So the hand as designed gets 24.0 N closed and 29.7 N at 80 mm. Friction in the motor takes 2 to 3 N of that, so 22 and 27 N reach the part.

- Wider teeth are the cheapest way to more grip: 3 mm more length and about 40 g more weight. The gear of our shop is 15 mm wide, so a wider one has to be found or made. Around the gear there is room for it, and everything above the sectors moves up by 3 mm.
- Shorter arms press harder because the sector then has the longer lever. But the motor turns 327 instead of 289 degrees, and it needs all of its torque for hours to hold the hand wide open.
- Coarse teeth of module 2 are stronger, but in this width only a gear ratio of 2.0 fits with them. So the hand holds less for hours and less without power.
- Thicker fingers, higher arms and pivots further out do nothing for the grip.

## 2. Which springs?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../../../docs/results/img/iris_springs_dark.svg">
  <img src="../../../../docs/results/img/iris_springs_light.svg" width="440" alt="Bars: as designed 4.9 N, the same spring wound further 6.3 N, a softer and longer spring 9.0 N, all can wait wide open. Stronger springs give 10 to 16 N, but then the motor cannot hold the hand wide open">
</picture>

The springs close the hand, and the motor has to push against them to keep it open. It can do that with 1.10 N m for hours. This leads to a simple rule: closed force = what the motor can hold, minus the stiffness of the spring times the turn of the arm. So the best spring is soft and wound far.

We read 49 springs of one shop on 2 January 2027 ([list](data/shop_springs.csv), from its [catalog](https://www.compressionspring.com/torsion-spring-stock-catalog.html)). All of them can be compared in [data/springs.csv](data/springs.csv).

| Spring | Wound, closed hand | Each finger, closed | Part of 80 mm | The motor can wait | Room |
|---|---:|---:|---:|---|---|
| PT076-970-8200-MW, as designed | 80° | 4.9 N | 11.1 N | wide open | fits |
| The same | 96° | 6.3 N | 12.8 N | wide open, nothing left | fits |
| PT075-985-10500-MW, US$3.05 | 178° | 9.0 N | 14.5 N | wide open, nothing left | 3.7 mm too long |
| The same | 161° | 7.9 N | 13.2 N | wide open, as much left as with the designed one | 3.6 mm too long |
| PT085-953-9750-MW, US$4.20 | 109° | 10.3 N | 19.1 N | up to 89 mm | 4.8 mm too long |
| PT092-936-9875-MW, US$4.60 | 86° | 11.3 N | 23.0 N | up to 58 mm | 7.0 mm too long |

- As the hand is drawn, no other spring of this list is better.
- Winding the same spring further costs nothing. At 96 degrees the motor has no reserve, and springs differ by 10 %. In [200,000 random hands](../../../../mechanical/tolerances/iris_drive.md#springs) 46 of 100 could then not wait wide open for hours. At 88 degrees it is 12 of 100, at 80 degrees 1 of 100.
- The softer spring needs a room that is 3.8 mm longer: the lower bearings move down from 57.2 to 53.4 mm, and with them the ledges below and the lower ends of the sectors. McMaster-Carr sells the same size as 9271K954, MW Components as TO-5216RCS.
- McMaster-Carr 9271K581 has nearly the same stiffness as the chosen spring, but when it is wound it is 1.2 mm too narrow for the sleeve of the sector. Do not buy it for this hand.

## 3. The arms

| 100 N at the finger, arm with sector and steel cores | As designed | Lowest of the 16 runs | Highest of the 16 runs | Our limit |
|---|---:|---:|---:|---:|
| Along the layers, from 2 mm beside an edge on | 9.2 MPa | 6.9 MPa | 17.4 MPa | 16 MPa |
| Along the layers, largest value anywhere | 12.3 MPa | 9.3 MPa | 19.3 MPa | 16 MPa |
| Across the layers | 4.7 MPa | 3.3 MPa | 7.2 MPa | 8 MPa |
| Fingertip gives way at 50 N of grip, no air in the joints | 0.34 mm | 0.24 mm | 0.46 mm | |
| The same, 50 N from the side | 0.29 mm | 0.22 mm | 0.38 mm | |

In this model arm, sector, steel cores and the inner ring of the big bearing are one piece. For the steel core of the finger that is close to the truth, because it is glued into the arm. The other joints can open a little, and crown and body bend too. The [strength calculation of the whole hand](../../fea/olga/results/iris.md) counts that: there a fingertip gives way by about 1 mm at 50 N.

It also has much finer blocks at the six corners of the steel core. Right there the arm gets more stress than this model shows, and a finger that is blocked alone goes over our limit, see [strength](../../../../docs/results/strength.md#do-the-parts-of-olga-iris-hold). Stronger teeth would allow the program more force, so this corner has to get stronger first.

The program allows 30 N on a part of 80 mm, so the arm sees about a third of this load. Arms of 15 mm would be enough for that. We keep 17 mm, because the arm also takes hits and a force from the side, and because it would be the next limit if the teeth ever get wider.

## 4. What was given up

- Force. One motor moves three printed arms. OLGA Rail presses with 80 N on each finger for hours, OLGA Iris with 27 N, both on a part of 80 mm. On a thin tube that is no loss, see [the three hands beside each other](../../../../docs/results/grip_and_motion.md).
- Half of the motor. Closed it could press with 47 N on each finger. With all three fingers on the part the teeth would see 9.5 MPa, far inside the limit of 16. A way to know that all three fingers touch would bring more than any size on this page.
- A narrow hand. It would be 133 instead of 147 mm wide and would close in 0.7 instead of 1.0 s, if 120 mm of opening were enough instead of 150. The force would be the same.

## Should the design change?

1. Springs wound 88 instead of 80 degrees: yes, if the hand waits for hours at 140 mm or less. It needs no new part, only the slot for the leg of the spring turned by 8 degrees.
2. Teeth and steel gear 18 mm wide: yes, if the hand is ever drawn again and such a gear can be bought. The arm gets a thicker wall around the steel core first. The hand can also be printed as it is.
3. Softer spring and a longer room for it: worth it for people who count on the grip without power.
4. Gears, pivots, arm length, arm height, finger diameter: keep them.

## How far to trust this

- Good for comparing, weaker for exact values. The effects are straight lines between two levels.
- The arm was calculated with a coarser and with a finer mesh too. Stress from 2 mm beside an edge on changed by 2.5 %, the movement by 1.5 %. The largest value anywhere moved by 23 %, so we do not use it for comparing.
- The hand as designed has the sizes of 2 January 2027. The other 16 runs of arm and mass are older: in them five sizes of bearing seats, round ends and soft sleeves differ by 0.02 to 0.2 mm. That changed the stress in the arm by 0.2 MPa at most and the mass of the hand by 1 g.
- The stress at the root of a tooth was calculated for ten pairs of gears. A pair between them gets the value of its neighbor. Between the pairs of one module it changes by 4 % only.
- The other hands of the search were not drawn. More may stand in the way than the program checks: the key for the screws, the root of the gear, the turn of the motor, the thinnest line of the printer, the spring and the steel core.
- The friction in the motor is a guess. It takes off a good part of the small force without power.
- Wear, hits, creep and bad prints are not in it.

## Run it again

You need the Python packages of [dev/simulation/fea](../../fea/README.md). Start it in this folder:

```
python experiments.py teeth
python experiments.py arm
python experiments.py mesh
python experiments.py parts
python experiments.py drive
python experiments.py springs
python experiments.py search
python experiments.py variants
python experiments.py report
python ring.py
```

The arms take about 40 minutes and 2 GB of memory, the parts about 20 minutes and 10 GB, all the others a few minutes together. Finished rows are kept, so you can stop and start again. After the CAD has changed, delete the files in `data/` first, except `shop_springs.csv`. The files in `mechanical/` are only read.

| File | What is in it |
|---|---|
| `data/all_runs.csv` | all answers of the 16 runs and of the hand as designed |
| `data/all_combinations.csv` | everything that needs no arm, for all 256 combinations |
| `data/effects.csv`, `data/pairs.csv` | effect of every size, and of every pair |
| `data/teeth.csv`, `data/arm.csv`, `data/mesh.csv`, `data/parts.csv` | the raw runs: root of a tooth, arm, arm with other meshes, mass |
| `data/search.csv`, `data/variants.csv` | every hand that could be built, and the chosen hand with one change at a time |
| `data/shop_springs.csv`, `data/springs.csv`, `data/spring_lines.csv` | the springs of the shop, each wound as far as it can, and in steps of 5 degrees |
| `data/ring.csv` | bending of a thin tube between two and three fingers, in three ways. Used by [grip and motion](../../../../docs/results/grip_and_motion.md) |
