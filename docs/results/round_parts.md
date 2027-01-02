<!-- written by python dev/tools/results.py, do not edit by hand -->
# Round parts

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

OLGA Iris has three round fingers, OLGA Link and OLGA Rail have two flat ones. What does the third finger do for round parts, and what does it cost? Here every hand grips tubes that stand upright on a table.

The tubes are aluminum, 80 mm tall, with a 2.5 mm wall. The fingers reach 42 mm down over them. All fingers of a hand press with 60 N together, so 2 x 30 N or 3 x 20 N. The friction is 0.4, our value for metal. The plan was written down [before the runs](../../dev/simulation/mujoco/TUBES.md), with the limits and with what could speak against OLGA Iris.

Round parts in a bin, mixed with other parts, are on the page about [picking](picking.md).

| Question | State |
|---|---|
| [Does the robot put round parts on their marks?](#does-the-robot-put-round-parts-on-their-marks) | final |
| [Does the grip pull a round part to the middle of the hand?](#does-the-grip-pull-a-round-part-to-the-middle-of-the-hand) | final |
| [How hard can you pull before a round part slips?](#how-hard-can-you-pull-before-a-round-part-slips) | final |
| [How close together may round parts stand?](#how-close-together-may-round-parts-stand) | final |

<!-- made from round_table=3d89504da80c:final -->
## Does the robot put round parts on their marks?

State: **final.**

**For a builder:** With 25 mm between the tubes OLGA Iris put 179 of 180 tubes within 3 mm of their mark, OLGA Link 111 and OLGA Rail 111. Two flat fingers push a tube to the middle in one direction only. In the other direction the error of the camera stays. That is why their dots lie on two lines: the robot turned the hand in one of two ways, to where it had the most room.

The price is room. With 10 mm between the tubes the three fingers fit around few of them, and OLGA Iris left 153 of 180 behind. The two others left 9 and 9.

A hand with two fingers can do it too, when it grips every tube twice from two sides: 174 (Link) and 174 (Rail) of 180 tubes, with 35 mm between them. Six tubes then take 69 and 65 s. OLGA Iris needs 43 s with one grip.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_marks_dark.svg">
  <img src="img/round_marks_light.svg" width="520" alt="Three squares seen from above, one for each hand, with the mark in the middle. OLGA Link: 111 of 180 tubes inside the ring of 3 mm, the furthest 5.9 mm off. OLGA Rail: 111 of 180 tubes inside the ring of 3 mm, the furthest 5.9 mm off. OLGA Iris: 179 of 180 tubes inside the ring of 3 mm, the furthest 0.4 mm off.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_gaps_dark.svg">
  <img src="img/round_gaps_light.svg" width="520" alt="Bars for 35, 25, 15 and 10 mm between the tubes. 35 mm: Link 98 near, 0 not on a mark, Rail 98 near, 0 not on a mark, Iris 178 near, 2 not on a mark. 25 mm: Link 111 near, 0 not on a mark, Rail 111 near, 0 not on a mark, Iris 179 near, 1 not on a mark. 15 mm: Link 105 near, 0 not on a mark, Rail 106 near, 0 not on a mark, Iris 113 near, 67 not on a mark. 10 mm: Link 98 near, 9 not on a mark, Rail 99 near, 9 not on a mark, Iris 27 near, 153 not on a mark.">
</picture>
</p>

**How far to trust it:** The robot knows the width of every tube, and the friction is one number. Real friction changes from place to place. The soft pads, the bend of the printed fingers and the cables are not in the model. Two fingers with a V-shaped jaw would center a tube as well. We have not made such jaws, so they are not in this comparison. All numbers of this test come from 30 tables. When none of 30 goes wrong, up to about one table in ten could still go wrong.

<details><summary>Every line: 30 tables with six tubes</summary>

| Between the tubes | Hand | 3 mm or less off | further off | left standing | fallen | share of 3 mm or less (95 %) | median off the mark | six tubes take |
|---|---|---:|---:|---:|---:|---|---|---|
| 10 mm | OLGA Link | 98 | 73 | 9 | 0 | 54 % (47 to 62) | 2.7 mm | 46 s |
| 10 mm | OLGA Rail | 99 | 72 | 9 | 0 | 55 % (47 to 62) | 2.7 mm | 44 s |
| 10 mm | OLGA Iris | 27 | 0 | 153 | 0 | 15 % (9 to 21) | 0.1 mm |  |
| 15 mm | OLGA Link | 105 | 75 | 0 | 0 | 58 % (50 to 66) | 2.7 mm | 46 s |
| 15 mm | OLGA Rail | 106 | 74 | 0 | 0 | 59 % (51 to 67) | 2.7 mm | 43 s |
| 15 mm | OLGA Iris | 113 | 0 | 66 | 1 | 63 % (49 to 76) | 0.1 mm | 43 s |
| 25 mm | OLGA Link | 111 | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 45 s |
| 25 mm | OLGA Rail | 111 | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 43 s |
| 25 mm | OLGA Iris | 179 | 0 | 1 | 0 | 99 % (98 to 100) | 0.1 mm | 43 s |
| 35 mm | OLGA Link | 98 | 82 | 0 | 0 | 54 % (49 to 60) | 2.8 mm | 44 s |
| 35 mm | OLGA Rail | 98 | 82 | 0 | 0 | 54 % (49 to 60) | 2.8 mm | 42 s |
| 35 mm | OLGA Iris | 178 | 0 | 2 | 0 | 99 % (97 to 100) | 0.1 mm | 43 s |

</details>

<details><summary>The controls</summary>

| Control | Hand | 3 mm or less off | further off | left standing | fallen | share of 3 mm or less (95 %) | median off the mark | six tubes take |
|---|---|---:|---:|---:|---:|---|---|---|
| friction 0.2, 25 mm | OLGA Link | 111 | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 46 s |
| friction 0.2, 25 mm | OLGA Rail | 111 | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 43 s |
| friction 0.2, 25 mm | OLGA Iris | 180 | 0 | 0 | 0 | 100 % (100 to 100) | 0.2 mm | 42 s |
| friction 0.6, 25 mm | OLGA Link | 111 | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 45 s |
| friction 0.6, 25 mm | OLGA Rail | 111 | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 43 s |
| friction 0.6, 25 mm | OLGA Iris | 158 | 0 | 22 | 0 | 88 % (82 to 93) | 0.7 mm | 48 s |
| gripped twice, 35 mm | OLGA Link | 174 | 6 | 0 | 0 | 97 % (93 to 99) | 0.2 mm | 69 s |
| gripped twice, 35 mm | OLGA Rail | 174 | 6 | 0 | 0 | 97 % (93 to 99) | 0.2 mm | 65 s |
| gripped twice, 35 mm | OLGA Iris | 178 | 0 | 2 | 0 | 99 % (97 to 100) | 0.1 mm | 67 s |
| camera right, 25 mm | OLGA Link | 180 | 0 | 0 | 0 | 100 % (100 to 100) | 0.2 mm | 46 s |
| camera right, 25 mm | OLGA Rail | 180 | 0 | 0 | 0 | 100 % (100 to 100) | 0.2 mm | 42 s |
| camera right, 25 mm | OLGA Iris | 180 | 0 | 0 | 0 | 100 % (100 to 100) | 0.1 mm | 43 s |

</details>

<details><summary>The same tables compared one by one</summary>

| Between the tubes | Compared | Difference in the share of 3 mm or less | 95 % interval | Leaves out 0? |
|---|---|---|---|---|
| 10 mm | OLGA Iris against OLGA Link | −39 points | −49 to −30 | yes |
| 10 mm | OLGA Iris against OLGA Rail | −40 points | −49 to −31 | yes |
| 10 mm | OLGA Rail against OLGA Link | +1 points | 0 to +2 | no |
| 15 mm | OLGA Iris against OLGA Link | +4 points | −11 to +19 | no |
| 15 mm | OLGA Iris against OLGA Rail | +4 points | −11 to +18 | no |
| 15 mm | OLGA Rail against OLGA Link | +1 points | 0 to +2 | no |
| 25 mm | OLGA Iris against OLGA Link | +38 points | +30 to +46 | yes |
| 25 mm | OLGA Iris against OLGA Rail | +38 points | +30 to +46 | yes |
| 25 mm | OLGA Rail against OLGA Link | 0 points | 0 to 0 | no |
| 35 mm | OLGA Iris against OLGA Link | +44 points | +39 to +49 | yes |
| 35 mm | OLGA Iris against OLGA Rail | +44 points | +39 to +49 | yes |
| 35 mm | OLGA Rail against OLGA Link | 0 points | 0 to 0 | no |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Six tubes of 25, 40 and 55 mm on a table, 10 to 35 mm apart. The camera sees each one up to 6 mm beside its true place |
| **Settings** | CR3 arm at half of its top speed at most. Every hand gets the same tables, the same camera errors and the same program. Each tube is tried twice at most. Friction 0.4, in two controls 0.2 and 0.6 |
| **Number of runs** | 720 tables, 4320 tubes |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `fce1fac1` |
| **Program** | [`tubes.py`](../../dev/simulation/mujoco/tubes.py) in MuJoCo, tables from [`tubes_report.py`](../../dev/simulation/mujoco/tubes_report.py) |
| **Raw data** | [summary.json](../../dev/simulation/mujoco/results/tubes/summary.json), [table.csv](../../dev/simulation/mujoco/results/tubes/table.csv) |
| **Make it again** | `python dev/simulation/mujoco/tubes.py table --jobs 4`<br>`python dev/simulation/mujoco/tubes_report.py` |

</details>

More: [the plan, the limits and all tables](../../dev/simulation/mujoco/TUBES.md).

<!-- made from round_centre=d0343955b64e:final -->
## Does the grip pull a round part to the middle of the hand?

State: **final.**

**For a builder:** OLGA Iris centers a 40 mm tube from every side as long as it stands at most 6 mm off the middle. Further off it can jam between two fingers. The hand notices that, because its fingers stop too early or too late for the width of the tube, and can try again. Of the 24 tubes that stood 8 mm off, none fell out of the hand.

The size of the tube and the friction change this limit: it is 2 to 10 mm for tubes from 20 to 100 mm at friction 0.4, 6 to 12 mm at 0.2 and 0 to 2 mm at 0.6. There 0 mm means that even 2 mm off was too much from one of the 24 sides. OLGA Link and OLGA Rail center only in the direction in which they close. Across it the tube stays where it was, up to 12 mm off in this test. Nothing jams there.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_centre_dark.svg">
  <img src="img/round_centre_light.svg" width="520" alt="Two rows of three squares, seen from above. Tube 4 mm off the middle before the grip, worst place after it: OLGA Link 4.0 mm, OLGA Rail 4.0 mm, OLGA Iris 0.1 mm. Tube 8 mm off the middle before the grip, worst place after it: OLGA Link 8.0 mm, OLGA Rail 8.0 mm, OLGA Iris 7.4 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_centre_far_dark.svg">
  <img src="img/round_centre_far_light.svg" width="520" alt="Lines: how far off the tube is after the grip, over how far off it was before. OLGA Link and OLGA Rail: the same as before. OLGA Iris: close to 0 up to 6 mm, then up to 11.3 mm.">
</picture>
</p>

**How far to trust it:** The robot knows the width of every tube, and the friction is one number. Real friction changes from place to place. The soft pads, the bend of the printed fingers and the cables are not in the model. Two fingers with a V-shaped jaw would center a tube as well. We have not made such jaws, so they are not in this comparison.

<details><summary>Every tube: mean and worst distance from the middle after the grip, in mm, friction 0.4. "Lost": not held at the end, of 24</summary>

| Hand | Grips | Tube | 4 mm off before | 6 mm | 8 mm | 12 mm | 1 mm or less from every side, up to |
|---|---:|---|---|---|---|---|---|
| OLGA Link | 1 | 20 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | 1 | 40 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | 1 | 60 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | 1 | 80 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | 1 | 100 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | 2 | 20 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 12 mm |
| OLGA Link | 2 | 40 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 | 12 mm |
| OLGA Link | 2 | 60 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 12 mm |
| OLGA Link | 2 | 80 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Link | 2 | 100 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | 1 | 20 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | 1 | 40 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | 1 | 60 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | 1 | 80 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | 1 | 100 mm | 2.5 / 4.0 | 3.8 / 6.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | 2 | 20 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 12 mm |
| OLGA Rail | 2 | 40 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | 2 | 60 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | 2 | 80 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | 2 | 100 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 12 mm |
| OLGA Iris | 1 | 20 mm | 0.5 / 3.6 | 1.8 / 5.7 | 3.6 / 7.7 | 6.4 / 11.8, 3 lost | 2 mm |
| OLGA Iris | 1 | 40 mm | 0.0 / 0.1 | 0.0 / 0.1 | 3.2 / 7.4 | 5.9 / 11.3 | 6 mm |
| OLGA Iris | 1 | 60 mm | 0.0 / 0.1 | 0.0 / 0.1 | 1.0 / 7.6 | 5.0 / 11.7 | 6 mm |
| OLGA Iris | 1 | 80 mm | 0.0 / 0.1 | 0.0 / 0.1 | 0.0 / 0.1 | 3.9 / 11.3 | 8 mm |
| OLGA Iris | 1 | 100 mm | 0.0 / 0.1 | 0.0 / 0.1 | 0.1 / 0.2 | 4.5 / 34.1, 2 lost | 10 mm |
| OLGA Iris | 2 | 20 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.2 / 1.7 | 1.0 / 3.2, 1 lost | 6 mm |
| OLGA Iris | 2 | 40 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 | 12 mm |
| OLGA Iris | 2 | 60 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 12 mm |
| OLGA Iris | 2 | 80 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 12 mm |
| OLGA Iris | 2 | 100 mm | 0.0 / 0.1 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |

</details>

<details><summary>Friction: how far off OLGA Iris still centers a tube from every side</summary>

| Tube | friction 0.2 | friction 0.3 | friction 0.4 | friction 0.6 |
|---|---|---|---|---|
| 20 mm | 6 mm | 4 mm | 2 mm | 0 mm |
| 40 mm | 10 mm | 8 mm | 6 mm | 0 mm |
| 60 mm | 12 mm | 10 mm | 6 mm | 0 mm |
| 80 mm | 12 mm | 12 mm | 8 mm | 0 mm |
| 100 mm | 12 mm | 12 mm | 10 mm | 2 mm |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The hand comes down 0 to 12 mm beside the tube, in 24 directions. Tubes of 20 to 100 mm |
| **Settings** | Friction 0.2, 0.3, 0.4 and 0.6. One grip, or two with the hand turned in between |
| **Number of runs** | 10,860 grips |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `fce1fac1` |
| **Program** | [`tubes.py`](../../dev/simulation/mujoco/tubes.py) in MuJoCo, tables from [`tubes_report.py`](../../dev/simulation/mujoco/tubes_report.py) |
| **Raw data** | [summary.json](../../dev/simulation/mujoco/results/tubes/summary.json), [off.csv](../../dev/simulation/mujoco/results/tubes/off.csv) |
| **Make it again** | `python dev/simulation/mujoco/tubes.py off --jobs 4`<br>`python dev/simulation/mujoco/tubes_report.py` |

</details>

More: [the plan, the limits and all tables](../../dev/simulation/mujoco/TUBES.md).

<!-- made from round_pull=153251b3bd19:final -->
## How hard can you pull before a round part slips?

State: **final.**

**For a builder:** Pull a 40 mm tube sideways between the two fingers of OLGA Link or OLGA Rail, across the way they close, and it slips at 22 or 26 N. Between the fingers of OLGA Iris it takes 54 N in the weakest direction. All hands press with 60 N in total.

A bump at the lower end of the tube is worse, because it also tips the tube: 5, 6 and 22 N. For a tube that is pushed into a hole or a machine the third finger helps most there.

Straight up and down the number of fingers makes little difference. There only the friction and the total force count.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_pull_dark.svg">
  <img src="img/round_pull_light.svg" width="520" alt="Six shapes seen from above: the force until a 40 mm tube slips, in every direction. Weakest direction at the height of the fingers: OLGA Link 22 N, OLGA Rail 26 N, OLGA Iris 54 N. At the lower end: OLGA Link 5 N, OLGA Rail 6 N, OLGA Iris 22 N.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_pull_sizes_dark.svg">
  <img src="img/round_pull_sizes_light.svg" width="520" alt="Lines over the diameter of the tube, weakest direction. OLGA Link: 14 to 26 N. OLGA Rail: 24 to 28 N. OLGA Iris: 53 to 56 N.">
</picture>
</p>

**How far to trust it:** The robot knows the width of every tube, and the friction is one number. Real friction changes from place to place. The soft pads, the bend of the printed fingers and the cables are not in the model. Two fingers with a V-shaped jaw would center a tube as well. We have not made such jaws, so they are not in this comparison.

<details><summary>Every tube, friction 0.4: weakest and strongest direction</summary>

| Hand | Tube | at the fingers, weakest | at the fingers, strongest | at the lower end, weakest | at the lower end, strongest |
|---|---|---|---|---|---|
| OLGA Link | 20 mm | 26 N | 70 N | 6 N | 25 N |
| OLGA Link | 40 mm | 22 N | 62 N | 5 N | 28 N |
| OLGA Link | 60 mm | 19 N | 64 N | 4 N | 28 N |
| OLGA Link | 80 mm | 16 N | 64 N | 4 N | 30 N |
| OLGA Link | 100 mm | 14 N | 67 N | 3 N | 32 N |
| OLGA Rail | 20 mm | 28 N | 76 N | 7 N | 27 N |
| OLGA Rail | 40 mm | 26 N | 76 N | 6 N | 30 N |
| OLGA Rail | 60 mm | 24 N | 63 N | 6 N | 31 N |
| OLGA Rail | 80 mm | 26 N | 64 N | 6 N | 33 N |
| OLGA Rail | 100 mm | 26 N | 63 N | 6 N | 34 N |
| OLGA Iris | 20 mm | 53 N | 68 N | 20 N | 22 N |
| OLGA Iris | 40 mm | 54 N | 67 N | 22 N | 24 N |
| OLGA Iris | 60 mm | 55 N | 67 N | 24 N | 26 N |
| OLGA Iris | 80 mm | 56 N | 70 N | 26 N | 28 N |
| OLGA Iris | 100 mm | 56 N | 72 N | 27 N | 30 N |

</details>

<details><summary>Other friction, 40 mm tube: weakest direction at the fingers / at the lower end</summary>

| Hand | friction 0.2 | friction 0.3 | friction 0.4 | friction 0.6 |
|---|---|---|---|---|
| OLGA Link | 11 N / 2 N | 16 N / 4 N | 22 N / 5 N | 28 N / 7 N |
| OLGA Rail | 13 N / 3 N | 20 N / 4 N | 26 N / 6 N | 37 N / 9 N |
| OLGA Iris | 45 N / 18 N | 50 N / 20 N | 54 N / 22 N | 61 N / 26 N |

</details>

<details><summary>The check: pulled straight down, force at the slip divided by friction x force</summary>

| Hand | lowest | highest |
|---|---:|---:|
| OLGA Link | 0.96 | 1.25 |
| OLGA Rail | 1.02 | 1.07 |
| OLGA Iris | 0.77 | 1.01 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | A sideways pull that grows by 40 N per second until the tube slips, in 24 directions, at the height of the fingers or at the lower end of the tube |
| **Settings** | Slip: 2 mm moved, 2 mm sunk or 5 degrees leaned. Tubes of 20 to 100 mm. Friction 0.4, for the 40 mm tube also 0.2, 0.3 and 0.6 |
| **Number of runs** | 1,212 pulls |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `fce1fac1` |
| **Program** | [`tubes.py`](../../dev/simulation/mujoco/tubes.py) in MuJoCo, tables from [`tubes_report.py`](../../dev/simulation/mujoco/tubes_report.py) |
| **Raw data** | [summary.json](../../dev/simulation/mujoco/results/tubes/summary.json), [pull.csv](../../dev/simulation/mujoco/results/tubes/pull.csv) |
| **Make it again** | `python dev/simulation/mujoco/tubes.py pull --jobs 4`<br>`python dev/simulation/mujoco/tubes_report.py` |

</details>

More: [the plan, the limits and all tables](../../dev/simulation/mujoco/TUBES.md).

<!-- made from round_room=782398067895:final -->
## How close together may round parts stand?

State: **final.**

**For a builder:** Between tubes in a row, or in a square pattern, OLGA Iris needs more room than the two others: 17 mm against 0 mm, and 24 mm against 15 mm for 40 mm tubes. In a honeycomb pattern it is the other way round, 17 mm against 29 mm, because its three fingers fit into the three gaps.

So a rack for OLGA Iris should have a honeycomb pattern.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_room_dark.svg">
  <img src="img/round_room_light.svg" width="520" alt="Bars: smallest gap between 40 mm tubes. In a row: Link 0 mm, Rail 0 mm, Iris 17 mm. In a square pattern: Link 15 mm, Rail 15 mm, Iris 24 mm. In a honeycomb pattern: Link 29 mm, Rail 29 mm, Iris 17 mm.">
</picture>
</p>

**How far to trust it:** This is geometry from the CAD shapes, so it is the most certain result on this page. It counts only the open fingers at the height where they hold, not a camera or a cable beside the hand.

<details><summary>All tubes</summary>

| Hand | Tube | in a row | in a square pattern | in a honeycomb pattern |
|---|---|---|---|---|
| OLGA Link | 20 mm | 0 mm | 21 mm | 31 mm |
| OLGA Link | 40 mm | 0 mm | 15 mm | 29 mm |
| OLGA Link | 60 mm | 0 mm | 9 mm | 27 mm |
| OLGA Link | 80 mm | 0 mm | 2 mm | 24 mm |
| OLGA Rail | 20 mm | 0 mm | 21 mm | 31 mm |
| OLGA Rail | 40 mm | 0 mm | 15 mm | 29 mm |
| OLGA Rail | 60 mm | 0 mm | 10 mm | 27 mm |
| OLGA Rail | 80 mm | 0 mm | 4 mm | 25 mm |
| OLGA Iris | 20 mm | 19 mm | 24 mm | 19 mm |
| OLGA Iris | 40 mm | 17 mm | 24 mm | 17 mm |
| OLGA Iris | 60 mm | 13 mm | 23 mm | 13 mm |
| OLGA Iris | 80 mm | 12 mm | 23 mm | 12 mm |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Tubes of 20 to 80 mm in a row, in a square pattern and in a honeycomb pattern |
| **Settings** | The open hand stays 1.5 mm away from every other tube. It may turn to the side that has the most room |
| **Number of runs** | 36 patterns |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `fce1fac1` |
| **Program** | [`tubes.py`](../../dev/simulation/mujoco/tubes.py) in MuJoCo, tables from [`tubes_report.py`](../../dev/simulation/mujoco/tubes_report.py) |
| **Raw data** | [summary.json](../../dev/simulation/mujoco/results/tubes/summary.json), [room.csv](../../dev/simulation/mujoco/results/tubes/room.csv) |
| **Make it again** | `python dev/simulation/mujoco/tubes.py room --jobs 4`<br>`python dev/simulation/mujoco/tubes_report.py` |

</details>

More: [the plan, the limits and all tables](../../dev/simulation/mujoco/TUBES.md).

<!-- text a7e406c79faf -->
