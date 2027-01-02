<!-- written by python dev/tools/results.py, do not edit by hand -->
# Grip and motion

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

How hard does a hand hold, how fast does it move, and what happens when the power goes away? The motor closes the fingers, and springs help it to hold. The curves come from the table `motion.json`. The control program of the hand uses the same table.

Forces are for one finger, unless a chart says all fingers together. 10 N is about the weight of 1 kg.

| Question | State |
|---|---|
| [Which hand grips how hard, and which one is gentle to a thin tube?](#which-hand-grips-how-hard-and-which-one-is-gentle-to-a-thin-tube) | final |
| [How hard do the hands grip?](#how-hard-do-the-hands-grip) | final |
| [How far open may a hand wait for hours?](#how-far-open-may-a-hand-wait-for-hours) | final |
| [How fast do the hands open and close?](#how-fast-do-the-hands-open-and-close) | final |
| [What happens when the power goes away?](#what-happens-when-the-power-goes-away) | final |
| [How warm does a hand get?](#how-warm-does-a-hand-get) | final |
| [How long can OLGA Iris hold, and what does it do without power?](#how-long-can-olga-iris-hold-and-what-does-it-do-without-power) | final |

<!-- made from three_hands.link=bed098a5bfca:final three_hands.rail=70ec3ad0b490:final three_hands.iris=be5a4d7af86b:final -->
## Which hand grips how hard, and which one is gentle to a thin tube?

State: **final.**

**For a builder:** Take OLGA Iris for round parts and thin tubes, and one of the other two hands when a grip has to be hard.

For hours each finger of OLGA Iris gives 22, 23, 27 and 37 N on parts of 10, 40, 80 and 120 mm. A finger of OLGA Rail gives 64, 71, 80 and 80 N, one of OLGA Link 59, 54, 48 and 39 N. OLGA Iris has three fingers, so on a part of 80 mm all of them together hold with 81 N, OLGA Link with 97 N and OLGA Rail with 160 N.

Two weak points of OLGA Iris show here. Up to 144 mm it has no stronger short grip: the control program cannot see if one finger touches the part or all three, so it stays below the torque that would bend one arm alone for good. For a short time motor and teeth could give about 51 N on each finger at 80 mm. The program allows 27 N there. And without power it holds least of all: 5 N on each finger when it is almost closed, 11 N at 80 mm. OLGA Rail has 35 N there, OLGA Link 37 N.

A thin tube is the other side. What bends its wall is the largest bending moment, and that sits under each finger. With two fingers it is 0.318 x force of one finger x radius, with three fingers 0.189. Friction carries the part, and friction depends on the force of all fingers together. So at the same hold three fingers bend the wall 2.5 times less. An example: a plastic pipe of 80 mm with a wall of 2 mm, held with 100 N in all over 30 mm of its length. Two fingers load its wall with 32 MPa, three with 13 MPa.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/three_hands_hours_dark.svg">
  <img src="img/three_hands_hours_light.svg" width="520" alt="All fingers together, for hours: OLGA Link 117 N at 10 mm, 97 N at 80 mm, 70 N at 134 mm; OLGA Rail 128 N at 10 mm, 160 N at 80 mm, 160 N at 140 mm; OLGA Iris 66 N at 10 mm, 81 N at 80 mm, 138 N at 150 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/three_hands_80_dark.svg">
  <img src="img/three_hands_80_light.svg" width="520" alt="Part of 80 mm. For hours: OLGA Link 2 times 48 N, OLGA Rail 2 times 80 N, OLGA Iris 3 times 27 N. Short grip: OLGA Link 2 times 96 N, OLGA Rail 2 times 96 N, OLGA Iris 3 times 27 N. Without power, springs only: OLGA Link 2 times 37 N, OLGA Rail 2 times 35 N, OLGA Iris 3 times 11 N.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/thin_tube_dark.svg">
  <img src="img/thin_tube_light.svg" width="520" alt="The same total force on a thin tube. Three fingers bend its wall 2.5 times less than two and push it in 7 times less.">
</picture>
</p>

**How far to trust it:** The levers of the fingers are exact geometry. The springs may be 10 % off, friction and the torque of the motor more, so expect 10 to 20 % on every force. The two numbers of the ring are textbook mechanics for a thin elastic ring, and three ways of calculating agree. They are not a promise for every part. A thick wall, a bottom or a lid make a part stiffer, a dent or a seam weaker. The numbers compare fingers, not materials. And they say nothing about boxes: a flat side wants a flat pad, and only the other two hands have that.

<details><summary>Grip of the three hands, all numbers</summary>

| Part | Hand | For hours, each finger, N | all fingers, N | Short grip, each finger, N | all fingers, N | No power, friction off, each finger, N | all fingers, N |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 mm | OLGA Link | 60.0 | 120 | 83.5 | 167 | 25.3 | 51 |
| 0 mm | OLGA Rail | 61.8 | 124 | 97.3 | 195 | 16.1 | 32 |
| 3 mm | OLGA Iris | 22.0 | 66 | 22.0 | 66 | 4.9 | 15 |
| 20 mm | OLGA Link | 57.1 | 114 | 87.6 | 175 | 27.8 | 56 |
| 20 mm | OLGA Rail | 66.6 | 133 | 97.1 | 194 | 20.9 | 42 |
| 20 mm | OLGA Iris | 22.4 | 67 | 22.4 | 67 | 5.9 | 18 |
| 40 mm | OLGA Link | 54.2 | 108 | 90.9 | 182 | 30.5 | 61 |
| 40 mm | OLGA Rail | 71.4 | 143 | 96.8 | 194 | 25.7 | 51 |
| 40 mm | OLGA Iris | 23.4 | 70 | 23.4 | 70 | 7.3 | 22 |
| 60 mm | OLGA Link | 51.4 | 103 | 95.5 | 191 | 33.5 | 67 |
| 60 mm | OLGA Rail | 76.1 | 152 | 96.6 | 193 | 30.5 | 61 |
| 60 mm | OLGA Iris | 24.9 | 75 | 24.9 | 75 | 9.0 | 27 |
| 80 mm | OLGA Link | 48.3 | 97 | 95.8 | 192 | 36.7 | 73 |
| 80 mm | OLGA Rail | 80.0 | 160 | 96.4 | 193 | 35.2 | 70 |
| 80 mm | OLGA Iris | 27.2 | 81 | 27.2 | 81 | 11.1 | 33 |
| 100 mm | OLGA Link | 45.0 | 90 | 98.8 | 198 | 39.8 | 80 |
| 100 mm | OLGA Rail | 80.0 | 160 | 96.2 | 192 | 40.0 | 80 |
| 100 mm | OLGA Iris | 30.7 | 92 | 30.7 | 92 | 14.2 | 42 |
| 120 mm | OLGA Link | 39.1 | 78 | 92.5 | 185 | 43.0 | 86 |
| 120 mm | OLGA Rail | 80.0 | 160 | 96.0 | 192 | 44.8 | 90 |
| 120 mm | OLGA Iris | 37.0 | 111 | 37.0 | 111 | 19.0 | 57 |
| 140 mm | OLGA Rail | 80.0 | 160 | 95.8 | 192 | 49.5 | 99 |
| 140 mm | OLGA Iris | 41.1 | 123 | 41.1 | 123 | 29.1 | 87 |
| 150 mm | OLGA Iris | 46.0 | 138 | 52.7 | 158 | 41.5 | 125 |

</details>

<details><summary>A thin ring under two and under three fingers</summary>

| F = force of one finger, S = force of all fingers, R = radius, E I = stiffness of the wall | Two fingers | Three fingers |
|---|---|---|
| Largest bending moment, same force on each finger | 0.3183 F R | 0.1888 F R |
| Largest bending moment, same total force | 0.1592 S R | 0.0629 S R |
| The wall moves in under a finger, same force on each finger | 0.0744 F R³ / (E I) | 0.0159 F R³ / (E I) |
| The wall moves in, same total force | 0.0372 S R³ / (E I) | 0.0053 S R³ / (E I) |
| Checked with 720 beams: moment, way of the wall | 0.3183, 0.0744 | 0.1888, 0.0159 |
| Stress in the wall of the example, MPa | 32 | 13 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The size of the part, from closed to fully open. Three cases: a grip for hours, a short grip, and no power. Then a thin ring under two and under three fingers |
| **Settings** | For hours: the smaller one of what the motor can hold and what the plastic can hold. OLGA Link: 60 N at 0 mm, 50 N at 70 mm, 45 N at 100 mm, 35 N at 134 mm for the plastic round the glued pins. OLGA Rail: 80 N for the printed finger. OLGA Iris: the torque that one blocked finger may get, 16 MPa in the print. Friction helps to hold, so it is not counted there. Short grip: what the control program allows, less friction. No hand can hold more for hours than it can build up this way. Up to 144 mm that is the limit of OLGA Iris, so the table shows the same number twice. Without power: springs less the friction of motor and gear |
| **Number of runs** | One calculation for each size. The ring in three ways: formula, sum over waves, 720 straight beams |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. After this run only the hexagon socket in the arm was turned by 30 degrees (2 January 2027). It does not enter this calculation. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | calc.py of [OLGA Link](../../mechanical/link/calc.py), [OLGA Rail](../../mechanical/rail/calc.py) and [OLGA Iris](../../mechanical/iris/calc.py), and [ring.py](../../dev/simulation/experiments/iris/ring.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json), [mechanical/iris/motion.json](../../mechanical/iris/motion.json), [ring.csv](../../dev/simulation/experiments/iris/data/ring.csv) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json`<br>`python mechanical/iris/calc.py --json`<br>`python dev/simulation/experiments/iris/ring.py` |

</details>

More: [how well the three fingers meet](../../mechanical/tolerances/iris_drive.md).

<!-- made from grip_over_opening.link=bed098a5bfca:final grip_over_opening.rail=70ec3ad0b490:final grip_over_opening.iris=fcc4de400ed0:final -->
## How hard do the hands grip?

State: **final.**

**For a builder:** For hours each finger can press this hard: OLGA Link 35 to 60 N (parts up to 134 mm), OLGA Rail 62 to 80 N and OLGA Iris 22 to 46 N. The motor must not get too hot and the plastic must not creep, the smaller of the two counts.

For OLGA Link it is the plastic. Its motor could hold 63 to 83 N, but around the glued pins of the outer arms our limit for hours is reached at about 60 N at 0 mm, 50 N at 70 mm and 35 N at 134 mm. See [strength](strength.md#do-the-parts-of-olga-link-hold).

- **OLGA Link:** a short grip gives 83 to 99 N (parts up to 134 mm). The program allows 1.3 to 2.4 N m for it, less when the hand is open wide, so that one finger alone is not overloaded. That is only for a short time: at 2.43 N m a warm motor has 275 s until the force goes down. Without power the springs push with 28.6 N when the hand is closed, and friction in motor and gear takes about 3.4 N of it. So count on about 25 N.
- **OLGA Rail:** a short grip gives 96 to 97 N. The program allows 1.2 to 2.1 N m for it, less when the hand is open wide, so that one finger alone is not overloaded. That is only for a short time: at 2.43 N m a warm motor has 45 s until the force goes down. Without power the springs push with 21.8 N when the hand is closed, and friction in motor and gear takes about 5.7 N of it. So count on about 16 N.
- **OLGA Iris:** a short grip is no harder than one for hours. The program cannot see whether one finger touches the part or all three, so it allows only 0.30 to 1.05 N m. With that one arm alone does not bend for good. Without power the springs push with 7.0 N on each finger when the hand is nearly closed, friction takes about 2.1 N of it, and about 5 N stay.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grip_over_opening_link_dark.svg">
  <img src="img/grip_over_opening_link_light.svg" width="520" alt="OLGA Link, force of each finger over the opening. For hours 35 to 60 N, for a short time 83 to 99 N (parts up to 134 mm). Without power the springs push with 29 N closed and 49 N open, and friction takes about 4 N of it.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grip_over_opening_rail_dark.svg">
  <img src="img/grip_over_opening_rail_light.svg" width="520" alt="OLGA Rail, force of each finger over the opening. For hours 62 to 80 N, for a short time 96 to 97 N. Without power the springs push with 22 N closed and 55 N open, and friction takes about 6 N of it.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grip_over_opening_iris_dark.svg">
  <img src="img/grip_over_opening_iris_light.svg" width="520" alt="OLGA Iris, force of each finger over the opening. For hours 22 to 46 N, for a short time 22 to 53 N. Without power the springs push with 7 N closed and 47 N open, and friction takes about 6 N of it.">
</picture>
</p>

**How far to trust it:** The lever of cam and gear is known well, and the springs come from a catalog. Not sure: the torque for each ampere (two pages of the motor maker do not agree) and the friction. The time limits come from a simple heat model. Nobody has put a hand on a scale yet.

<details><summary>OLGA Link, all numbers</summary>

| Opening, mm | For hours, N | Short grip, N | Torque for the short grip, N m | Springs, N | No power, friction off, N |
|---:|---:|---|---|---:|---|
| 0 | 60.0 | 83.5 | 1.95 | 28.6 | 25.3 |
| 20 | 57.1 | 87.6 | 2.06 | 31.0 | 27.8 |
| 40 | 54.2 | 90.9 | 2.21 | 33.6 | 30.5 |
| 60 | 51.4 | 95.5 | 2.42 | 36.4 | 33.5 |
| 80 | 48.3 | 95.8 | 2.43 | 39.4 | 36.7 |
| 100 | 45.0 | 98.8 | 2.37 | 42.6 | 39.8 |
| 120 | 39.1 | 92.5 | 1.88 | 46.0 | 43.0 |
| 134 | 35.0 | 84.0 | 1.27 | 48.3 | 44.7 |
| 140 | 49.2 | springs only | none | 49.2 | not calculated |

</details>

<details><summary>OLGA Rail, all numbers</summary>

| Opening, mm | For hours, N | Short grip, N | Torque for the short grip, N m | Springs, N | No power, friction off, N |
|---:|---:|---:|---:|---:|---:|
| 0 | 61.8 | 97.3 | 2.07 | 21.8 | 16.1 |
| 20 | 66.6 | 97.1 | 1.95 | 26.6 | 20.9 |
| 40 | 71.4 | 96.8 | 1.83 | 31.4 | 25.7 |
| 60 | 76.1 | 96.6 | 1.71 | 36.1 | 30.5 |
| 80 | 80.0 | 96.4 | 1.59 | 40.9 | 35.2 |
| 100 | 80.0 | 96.2 | 1.47 | 45.7 | 40.0 |
| 120 | 80.0 | 96.0 | 1.35 | 50.4 | 44.8 |
| 140 | 80.0 | 95.8 | 1.23 | 55.2 | 49.5 |

</details>

<details><summary>OLGA Iris, all numbers</summary>

| Opening, mm | For hours, N | Short grip, N | Torque for the short grip, N m | Springs, N | No power, friction off, N |
|---:|---:|---:|---:|---:|---:|
| 0 | 21.8 | 21.8 | 1.05 | 6.8 | 4.7 |
| 20 | 22.4 | 22.4 | 1.00 | 8.0 | 5.9 |
| 40 | 23.4 | 23.4 | 0.95 | 9.5 | 7.3 |
| 60 | 24.9 | 24.9 | 0.90 | 11.3 | 9.0 |
| 80 | 27.2 | 27.2 | 0.85 | 13.6 | 11.1 |
| 100 | 30.7 | 30.7 | 0.80 | 16.9 | 14.2 |
| 120 | 37.0 | 37.0 | 0.75 | 22.2 | 19.0 |
| 140 | 41.1 | 41.1 | 0.40 | 33.3 | 29.1 |
| 150 | 46.0 | 52.7 | 0.30 | 47.1 | 41.5 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The opening, from closed to fully open. Three cases: a grip for hours, a short grip, and no power |
| **Settings** | OLGA Link: motor 1.25 N m for hours. For a short grip the control program allows 1.27 to 2.43 N m, by opening. The motor could give 2.43 N m. 7 % and 0.1 N m are lost by friction<br>OLGA Rail: motor 1.05 N m for hours. For a short grip the control program allows 1.23 to 2.07 N m, by opening. The motor could give 2.43 N m. 5 % and 0.136 N m are lost by friction<br>OLGA Iris: motor 1.1 N m for hours. For a short grip the control program allows 0.30 to 1.05 N m, by opening. The motor could give 2.25 N m. 5 % and 0.119 N m are lost by friction |
| **Number of runs** | One calculation for each opening |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | calc.py of [OLGA Link](../../mechanical/link/calc.py), [OLGA Rail](../../mechanical/rail/calc.py) and [OLGA Iris](../../mechanical/iris/calc.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json), [mechanical/iris/motion.json](../../mechanical/iris/motion.json) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json`<br>`python mechanical/iris/calc.py --json` |

</details>

More: [test: force against command](../../dev/tests/protocols/4_force.md).

<!-- made from wait_open.link=bed098a5bfca:final wait_open.rail=70ec3ad0b490:final wait_open.iris=fcc4de400ed0:final -->
## How far open may a hand wait for hours?

State: **final.**

**For a builder:** Between two jobs do not let a hand wait wider open than this: OLGA Link up to about 60 mm, or parked at 140 mm, OLGA Rail up to about 90 mm, OLGA Iris at 12 mm or less, because it can snap shut and not because of the heat. OLGA Link asks for the most torque near 125 mm. Parked it needs none. The dot of OLGA Link lies a little above the line (102 %), because the limit in the table is rounded down. So take a few millimeters less for many hours. OLGA Rail cannot park. Fully open the springs ask for 126 % of what the motor can hold for ever, so the motor gets too warm after some time. The motor of OLGA Iris never gets too warm, wide open the springs ask for 92 % of what it can hold for ever. But when a motor driver dies, the springs shut a wide open hand so hard that the blow comes close to what its printed arms can take. So let it wait nearly closed, or about 10 mm wider than the next part.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/wait_open_dark.svg">
  <img src="img/wait_open_light.svg" width="520" alt="OLGA Link: the springs ask for 68 percent of the torque for ever when it is closed and 123 percent at most. It may wait up to 60 mm. OLGA Rail: the springs ask for 50 percent of the torque for ever when it is closed and 126 percent at most. It may wait up to 90 mm. OLGA Iris: the springs ask for 36 percent of the torque for ever when it is closed and 92 percent at most.">
</picture>
</p>

**How far to trust it:** The springs are known well. The limit comes from a simple heat model of a motor in a closed plastic body, and nobody has measured it. The motor reports its own temperature, so look at that first.

<details><summary>All numbers of the chart</summary>

| Torque to stay open | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| 0 mm open | 0.84 N m, 68 % | 0.52 N m, 50 % | 0.39 N m, 36 % |
| 20 mm open | 0.96 N m, 77 % | 0.64 N m, 61 % | 0.46 N m, 41 % |
| 40 mm open | 1.10 N m, 88 % | 0.75 N m, 72 % | 0.52 N m, 47 % |
| 60 mm open | 1.27 N m, 102 % | 0.87 N m, 83 % | 0.59 N m, 54 % |
| 80 mm open | 1.44 N m, 115 % | 0.98 N m, 93 % | 0.66 N m, 60 % |
| 100 mm open | 1.52 N m, 122 % | 1.10 N m, 104 % | 0.74 N m, 67 % |
| 120 mm open | 1.53 N m, 123 % | 1.21 N m, 115 % | 0.83 N m, 76 % |
| 140 mm open | 0.00 N m, 0 % | 1.33 N m, 126 % | 0.94 N m, 86 % |
| For ever | 1.25 N m | 1.05 N m | 1.10 N m |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The opening. The springs push, the motor holds against them |
| **Settings** | Limit: the torque that the motor can hold for ever without getting too hot, OLGA Link 1.25 N m, OLGA Rail 1.05 N m, OLGA Iris 1.1 N m. Friction would help, it is not counted |
| **Number of runs** | One calculation for each opening |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | calc.py of [OLGA Link](../../mechanical/link/calc.py), [OLGA Rail](../../mechanical/rail/calc.py) and [OLGA Iris](../../mechanical/iris/calc.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json), [mechanical/iris/motion.json](../../mechanical/iris/motion.json) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json`<br>`python mechanical/iris/calc.py --json` |

</details>

More: [heat in the control program](../../software/firmware_ak/CONTROL.md#heat).

<!-- made from speed=d669cef67eab:final -->
## How fast do the hands open and close?

State: **final.**

**For a builder:** Plan 1.7 s for OLGA Link, 2.0 s for OLGA Rail and 2.2 s for OLGA Iris to open and close once at full speed. The program keeps the hand slow enough, so that it takes no more than 0.94 A from the robot. Closing takes longer than opening, because the springs push along and the motor must hold them back. When nobody tells the program how wide the part is, it closes more slowly, so that the first touch stays gentle.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/speed_dark.svg">
  <img src="img/speed_light.svg" width="520" alt="Opening at 100 % speed: OLGA Link 0.63 s, OLGA Rail 0.68 s, OLGA Iris 1.08 s; Closing at 100 % speed: OLGA Link 1.08 s, OLGA Rail 1.35 s, OLGA Iris 1.13 s; Opening at 50 % speed: OLGA Link 1.18 s, OLGA Rail 1.18 s, OLGA Iris 1.37 s; Closing at 50 % speed: OLGA Link 1.25 s, OLGA Rail 1.35 s, OLGA Iris 1.35 s; Opening at 25 % speed: OLGA Link 2.32 s, OLGA Rail 2.27 s, OLGA Iris 2.66 s; Closing at 25 % speed: OLGA Link 2.44 s, OLGA Rail 2.24 s, OLGA Iris 2.66 s.">
</picture>
</p>

**How far to trust it:** The control program is the real one, the motor, the gears and the friction are calculated. More friction makes the hand slower.

<details><summary>All numbers of the chart</summary>

| Stroke | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Opening at 100 % speed | 0.63 s | 0.68 s | 1.08 s |
| Closing at 100 % speed | 1.08 s | 1.35 s | 1.13 s |
| Opening at 50 % speed | 1.18 s | 1.18 s | 1.37 s |
| Closing at 50 % speed | 1.25 s | 1.35 s | 1.35 s |
| Opening at 25 % speed | 2.32 s | 2.27 s | 2.66 s |
| Closing at 25 % speed | 2.44 s | 2.24 s | 2.66 s |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Full stroke at three speeds |
| **Settings** | At most 1 A from the robot. The motor gives nothing back to the brake |
| **Number of runs** | 6 strokes for each hand |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `01f00e5d` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [test: speed and time](../../dev/tests/protocols/5_speed_and_heat.md).

<!-- made from power_cut=d669cef67eab:final -->
## What happens when the power goes away?

State: **final.**

**For a builder:** A hand that holds a part keeps 25 to 36 N after a power cut, but a hand that is open closes by itself, so keep your fingers out. The brake makes this slow (OLGA Link 0.73 s, OLGA Rail 1.22 s). It cannot help when the 24 V stay on and only the motor driver is dead: then the hand is closed after 0.18 s (OLGA Link) and 0.26 s (OLGA Rail). OLGA Link that is parked stays open.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/power_cut_time_dark.svg">
  <img src="img/power_cut_time_light.svg" width="520" alt="Time until an open hand is closed. Plug pulled, brake works: OLGA Link 0.73 s, OLGA Rail 1.22 s; Switched off, plug stays in: OLGA Link 0.49 s, OLGA Rail 0.82 s; Plug pulled, brake broken: OLGA Link 0.16 s, OLGA Rail 0.24 s; 24 V on, motor driver dead: OLGA Link 0.18 s, OLGA Rail 0.26 s.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/power_cut_force_dark.svg">
  <img src="img/power_cut_force_light.svg" width="520" alt="Force that stays on a part of 40 mm after a power cut. 15 N asked before: OLGA Link 36 N, OLGA Rail 31 N; 25 N asked before: OLGA Link 28 N, OLGA Rail 25 N; 45 N asked before: OLGA Link 36 N, OLGA Rail 32 N; 70 N asked before: OLGA Link 30 N, OLGA Rail 27 N.">
</picture>
</p>

**How far to trust it:** Weak until somebody has tested it. The brake works only if the motor feeds its own plug when it is turned without power. That is a guess. Check it with a multimeter before any spring goes in.

<details><summary>All numbers of the charts</summary>

| Case | OLGA Link | OLGA Rail |
|---|---|---|
| Plug pulled, brake works | 0.73 s | 1.22 s |
| Switched off, plug stays in | 0.49 s | 0.82 s |
| Plug pulled, brake broken | 0.16 s | 0.24 s |
| 24 V on, motor driver dead | 0.18 s | 0.26 s |
| Speed of a finger, brake works | 58 to 81 mm/s | 41 to 60 mm/s |
| Time and speed, brake broken | 0.16 s, 381 mm/s | 0.24 s, 304 mm/s |
| Time and speed, 24 V on, motor driver dead | 0.18 s, 348 mm/s | 0.26 s, 277 mm/s |
| Force left, 15 N asked before | 36.2 N | 31.1 N |
| Force left, 25 N asked before | 28.0 N | 25.4 N |
| Force left, 45 N asked before | 36.3 N | 31.9 N |
| Force left, 70 N asked before | 29.6 N | 27.4 N |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Power cut while a hand is open, and while it holds a part of 40 mm |
| **Settings** | All springs in. OLGA Link starts at 130 mm, because at 140 mm it is parked and stays open. OLGA Rail starts at 140 mm |
| **Number of runs** | 4 cases with an open hand, 4 with a part |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `d5e9e5fb` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [test: brake](../../dev/tests/protocols/2_brake_and_size.md), [the circuit of the brake](../../electrical/olga_board/README.md).

<!-- made from heat=d669cef67eab:final -->
## How warm does a hand get?

State: **final.**

**For a builder:** 50 N may stay for hours: the hottest plastic then has 38 °C (OLGA Link) and 39 °C (OLGA Rail) in a room of 25 °C, and the limit is 60 °C. 100 N is only for a short grip. After ten minutes the program has taken the force down to 83 N (OLGA Link) and 83 N (OLGA Rail).

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/heat_hold_dark.svg">
  <img src="img/heat_hold_light.svg" width="520" alt="Plastic beside the motor after hours of holding 50 N: OLGA Link 13 °C warmer than the room, OLGA Rail 14 °C warmer than the room. The limit is 35 °C warmer.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/heat_minutes_dark.svg">
  <img src="img/heat_minutes_light.svg" width="520" alt="Time at 100 N until the hand warns: OLGA Link 3.6 minutes, OLGA Rail 1.1 minutes.">
</picture>
</p>

**How far to trust it:** A simple heat model with a few bodies and guessed air gaps. Expect a real hand to be some degrees off, up or down. The motor reports the temperature of its driver, not of its winding.

<details><summary>All numbers of the charts</summary>

|  | OLGA Link | OLGA Rail |
|---|---|---|
| Hottest plastic at 50 N, room of 25 °C | 38 °C | 39 °C |
| Limit | 60 °C | 60 °C |
| Current from the robot at 50 N | 0.15 A | 0.15 A |
| Minutes at 100 N until the warning | 3.6 | 1.1 |
| Force after ten minutes, 100 N asked | 83 N | 83 N |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | A grip of 50 N for hours, and a grip of 100 N, both on a part of 40 mm |
| **Settings** | Room of 25 °C, closed plastic body, still air |
| **Number of runs** | One calculation for each hand and grip |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `d5e9e5fb` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [test: heat](../../dev/tests/protocols/5_speed_and_heat.md).

<!-- made from iris_motion=fcc4de400ed0:final -->
## How long can OLGA Iris hold, and what does it do without power?

State: **final.**

**For a builder:** A grip has no time limit: the program asks for 1.05 N m at most, and 1.10 N m may stay for hours. Only on the largest parts, 145 mm and more, stay at 46 N on each finger when the grip lasts for hours, because of the printed arms. The heat lets the motor hold the hand open at any opening. Wide open the springs ask for 92 % of what it can hold for ever, and in [a few hands](../../mechanical/tolerances/iris_drive.md#springs) a little too much. But a hand that waits wide open can snap shut, see below. So let an empty hand wait at 12 mm or less.

When the plug is pulled, a part of 40 mm keeps 7 N from each finger. An open hand shuts by itself in 1.0 to 1.4 s, so keep your fingers out. The brake on the board makes it slow.

Two faults are fast. If the motor driver dies while the 24 V stay on, the springs shut the hand in 0.24 s. If the lead to the motor breaks, in 0.15 s. The printed arms then get 34 and 86 MPa, and the plastic bends for good at about 40. So the hand should survive a dead driver, but not by much. With a broken lead the arms can break. Open the hand only 10 mm wider than the part: then a dead driver puts 23 MPa on the arms with a part of 80 mm.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_shuts_dark.svg">
  <img src="img/iris_shuts_light.svg" width="520" alt="Without power an open OLGA Iris shuts in 1.0 to 1.4 s, with a fault in 0.15 s. Time from wide open to closed. Plug pulled, brake works: 1.0 to 1.4 s; 24 V on, motor driver dead: 0.24 s; Lead to the motor broken, no brake: 0.15 s.">
</picture>
</p>

**How far to trust it:** Weak until somebody has tested it. The brake works only if the motor feeds its own plug when it is turned without power. That is a guess. Check it with a multimeter before any spring goes in.

<details><summary>All numbers</summary>

| From wide open to closed, nothing in the way | Time | Speed of a finger, mm/s | On the printed teeth, MPa | On the printed arms, MPa |
|---|---|---|---:|---:|
| Plug pulled, brake works | 0.96 to 1.37 s | 62 to 92 |  |  |
| 24 V on, motor driver dead | 0.24 s | 439 | 30 | 34 |
| Lead to the motor broken, no brake | 0.15 s | 1113 | 77 | 86 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | A grip for hours, and a hand that stands wide open when the power or a part fails |
| **Settings** | From 150 mm to closed, all three springs in. Brake of our board, its switch begins to conduct at 2 to 4 V. Room of 25 °C |
| **Number of runs** | One calculation for each case |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `af865f23` |
| **Program** | [calc.py of OLGA Iris](../../mechanical/iris/calc.py) |
| **Raw data** | [motion.json](../../mechanical/iris/motion.json) |
| **Make it again** | `python mechanical/iris/calc.py --json` |

</details>

More: [test: brake](../../dev/tests/protocols/2_brake_and_size.md), [the circuit of the brake](../../electrical/olga_board/README.md).

<!-- text 4e838d4e70dc -->
