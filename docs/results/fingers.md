<!-- written by python dev/tools/results.py, do not edit by hand -->
# Fingers

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

OLGA Link and OLGA Rail use the same fingers. The hard finger is stiff, for exact work. The soft finger bends around the part. We searched the sizes of both in the computer and calculated the winners again with a finer model. OLGA Iris has its own round fingers, they are on the page about [strength](strength.md).

| Question | State |
|---|---|
| [Does the hard finger hold?](#does-the-hard-finger-hold) | final |
| [How thick must the hard finger be?](#how-thick-must-the-hard-finger-be) | final |
| [How well does the soft finger hold a part?](#how-well-does-the-soft-finger-hold-a-part) | final |
| [How deep may a part sit in the soft finger?](#how-deep-may-a-part-sit-in-the-soft-finger) | final |
| [What if the plastic or the friction is different?](#what-if-the-plastic-or-the-friction-is-different) | final |
| [Which shape of the soft finger is best?](#which-shape-of-the-soft-finger-is-best) | final |
| [Which soft finger has the height of the hard one?](#which-soft-finger-has-the-height-of-the-hard-one) | final |
| [Does the finger program calculate correctly?](#does-the-finger-program-calculate-correctly) | final |

<!-- made from hard_finger=56df4c73beb9:final -->
## Does the hard finger hold?

State: **final.**

**For a builder:** With a grip of 100 N the hard fingers use 49 % of our limit and give way 0.22 mm at the point of the load. For a grip that lasts for hours, take 80 N or less. Printed plastic gives way slowly, so the limit for hours is lower, and 80 N already use 62 % of it.

**Do not use the 80 mm finger at 100 N: its foot lifts.** The screw pulls with 550 N, and 694 N are needed. By proportion the foot starts to lift at about 79 N. Stay below that with this finger, also for hours.

Tighten the screw with 0.55 N m, not more: the plastic under the washer is near its limit.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_hard_dark.svg">
  <img src="img/fingers_hard_light.svg" width="520" alt="Hard finger: every load is inside our limit. Used share of the limit: Grip 80 N for hours, 80 mm: 62%; Grip 80 N for hours, 62 mm: 62%; Grip 100 N, 80 mm: 49%; Grip 100 N, 62 mm: 49%; 60 N from behind, shell: 45%; 50 N from the side, 62 mm: 43%; 50 N from the side, 80 mm: 29%; 20 N from the side, shell: 15%.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_hard_bend_dark.svg">
  <img src="img/fingers_hard_bend_light.svg" width="520" alt="At 100 N the hard finger gives way 0.22 mm. Grip 100 N, 62 mm: 0.16 mm; Grip 100 N, 80 mm: 0.22 mm; 50 N from the side, 62 mm: 0.05 mm; 50 N from the side, 80 mm: 0.08 mm.">
</picture>
</p>

**How far to trust it:** Good for the grip, less sure from the side: there one sharp corner decides, and a coarser model gave a lower margin. We wanted a margin of 2 for short loads. The strength of the printed plastic is a careful guess until somebody breaks test bars. The rubber pad is not counted, and the seat counts as stiff.

<details><summary>All stresses</summary>

| Part | Load | Moves | Along the layers | In the corner | Across the layers | In the corner | Margin |
|---|---|---|---|---|---|---|---:|
| 80 mm | Grip 100 N | 0.217 mm | 7.7 MPa | 7.2 MPa | 3.7 MPa | 1.9 MPa | 2.06 |
| 62 mm | Grip 100 N | 0.155 mm | 7.7 MPa | 6.6 MPa | 3.3 MPa | 2.0 MPa | 2.07 |
| shell | 60 N from behind | 0.067 mm | 3.1 MPa | 7.2 MPa | 0.3 MPa | 1.2 MPa | 2.22 |
| 62 mm | 50 N from the side | 0.051 mm | 2.2 MPa | 2.7 MPa | 2.1 MPa | 3.4 MPa | 2.33 |
| 80 mm | 50 N from the side | 0.081 mm | 2.4 MPa | 3.5 MPa | 2.2 MPa | 2.3 MPa | 3.49 |
| shell | 20 N from the side | 0.011 mm | 0.6 MPa | 2.2 MPa | 0.7 MPa | 1.1 MPa | 7.12 |

</details>

<details><summary>The screw joint in the seat</summary>

|  | 62 mm finger | 80 mm finger |
|---|---|---|
| Screw torque | 0.55 N m | 0.55 N m |
| Pull of the tight screw | 550 N | 550 N |
| Needed so that the foot stays down at 100 N grip | 527 N | 694 N |
| Needed so that it does not turn at 50 N from the side | 250 N | 278 N |
| Pressure under the washer | 10 MPa | 10 MPa |
| Pressure on the cross key at 100 N | 2.65 MPa | 2.65 MPa |
| Shear around the insert | 3.13 MPa | 3.13 MPa |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Grip and side loads on the finger of 62 mm and of 80 mm, 5 mm below the tip. The hard shell behind the soft finger. The screw joint in the seat |
| **Settings** | Printed PET-CF: 16 MPa along the layers and 8 across them for a short time, 10 and 5 for hours |
| **Number of runs** | 6 loads. The grip of 80 N for hours comes from the run with 100 N, made smaller in proportion |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `f796dffb` |
| **Program** | [hard_final.py](../../dev/simulation/finray/hard_final.py) |
| **Raw data** | [hard_final.csv](../../dev/simulation/finray/results/hard_final.csv), [hard_final_joint.csv](../../dev/simulation/finray/results/hard_final_joint.csv) |
| **Make it again** | `python dev/simulation/finray/hard_final.py 62`<br>`python dev/simulation/finray/hard_final.py 80`<br>`python dev/simulation/finray/hard_final.py shell`<br>`python dev/simulation/finray/hard_final.py joint` |

</details>

More: [the fingers in the CAD](../../mechanical/common/FINGERS.md).

<!-- made from hard_finger_search=6171638b093c:final -->
## How thick must the hard finger be?

State: **final.**

**For a builder:** What counts is the thickness where the wide foot begins, not the thickness at the tip: tips of 4 to 6.5 mm change the stress by 0.0 MPa. The study took 4.5 mm at the tip and 6.5 mm there. 8 mm would save 0.07 mm of bending and make the finger wider in a full bin. The finger in the CAD came out of this study, but it has other sizes, so read its margin in the first record.

This chart is about 50 N. At 80 N for hours the same thickness would see 10.3 MPa, and the limit is 10 MPa.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_hard_sizes_dark.svg">
  <img src="img/fingers_hard_sizes_light.svg" width="520" alt="For 50 N for hours 6.5 mm is enough, 5 mm is too thin. The pick has 6.4 MPa at 50 N, the limit for hours is 10 MPa. A foot that begins lower gives more stress.">
</picture>
</p>

**How far to trust it:** Good for choosing, not for the final margin. The formula for a simple bar does not see the corners, where the stress is higher.

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Thickness at the tip and at the foot, height and depth of the foot |
| **Settings** | 50 N, 5 mm below the tip. The chart shows 4.5 mm at the tip and a foot of 16 mm |
| **Number of runs** | 4,248 shapes |
| **State** | Final. Does not depend on the parts. |
| **Result of** | 2026-12-25 |
| **Program** | [doe_hard.py](../../dev/simulation/finray/doe_hard.py) |
| **Raw data** | [hard_scan.csv](../../dev/simulation/finray/results/hard_scan.csv) |
| **Make it again** | `python dev/simulation/finray/doe_hard.py scan` |

</details>

More: [the study](../../dev/simulation/finray/README.md).

<!-- made from soft_finger_grip=6f5317cb830a:final -->
## How well does the soft finger hold a part?

State: **final.**

**For a builder:** Use the soft finger for round parts up to about 40 mm, and hold them near the tip, with their middle no more than about 22 mm below it: there, with 20 N of grip they start to slide at 12 to 13 N of pull. Bars of 70 mm and more rest on the hard foot and come loose at once. Take the hard finger for them. Lower on the finger the hold gets weak, see [the next record](#how-deep-may-a-part-sit-in-the-soft-finger). A bar of 40 mm that sits 42 mm below the tip rests on the foot too and comes loose at once. It wraps less than the version before: 9 instead of 26 degrees on a bar of 40 mm. When the gripper keeps pushing, it holds up to 13 to 14 N, but thick bars first move 16 mm. At 40 N the plastic is stretched by 12 %, so stay below 40 N.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_bend_dark.svg">
  <img src="img/fingers_soft_bend_light.svg" width="520" alt="The soft finger bends 1.9 to 2.4 mm at 20 N. At 40 N it is 4.0 mm near the tip and 4.9 mm in the middle. The version before: 3.5 and 6.6 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_hold_dark.svg">
  <img src="img/fingers_soft_hold_light.svg" width="520" alt="Near the tip: good for bars up to 40 mm. Pull at the start of sliding: bar 20 mm: 13.2 N; bar 40 mm: 11.5 N; bar 50 mm: 9.1 N; bar 60 mm: 6.9 N; bar 70 mm: 0.0 N; bar 80 mm: 0.0 N.">
</picture>
</p>

**How far to trust it:** The bending is quite sure. The hold is less sure: for the start of sliding a second program with solid blocks differs by up to 0.9 N, and friction and plastic come from tables. Real parts are not round bars. Nobody has tried how often the finger can bend before it breaks.

<details><summary>All numbers for the bars</summary>

| Finger | Bar | Center below the tip | Bends at 20 N | Rests on the foot | Starts to slide at | Largest pull, hand still, up to 50 N on the finger | Largest pull, grip kept at 20 N | Slides until it holds 10 N |
|---|---|---|---|---|---|---|---|---|
| today | 20 mm | 12 mm | 2.1 mm | no | 13.2 N | 25 N | 13.3 N | 0.5 mm |
| today | 40 mm | 22 mm | 2.4 mm | no | 11.5 N | 35 N | 13.6 N | 0.5 mm |
| today | 40 mm | 42 mm | 0.1 mm | yes | 0.0 N | 27 N | 13.6 N | 20.5 mm |
| today | 50 mm | 27 mm | 2.3 mm | no | 9.1 N | 34 N | 13.6 N | 4.5 mm |
| today | 60 mm | 32 mm | 1.9 mm | no | 6.9 N | 35 N | 13.8 N | 8 mm |
| today | 70 mm | 37 mm | 0.1 mm | yes | 0.0 N | 27 N | 13.8 N | 12.5 mm |
| today | 80 mm | 42 mm | 0.1 mm | yes | 0.0 N | 12 N | 13.9 N | 16.5 mm |
| version before | 40 mm | 22 mm | 3.1 mm | no | 6.2 N | 33 N | 13.7 N | 5 mm |
| version before | 80 mm | 42 mm | 0.5 mm | no | 2.1 N | 3 N | 13.3 N | 22.5 mm |

</details>

<details><summary>Bending</summary>

| Finger | Place | 10 N | 20 N | 40 N |
|---|---|---|---|---|
| today | near the tip | 1.00 mm | 1.94 mm | 4.04 mm |
| today | in the middle | 1.20 mm | 2.42 mm | 4.87 mm |
| version before | near the tip | 1.03 mm | 1.91 mm | 3.54 mm |
| version before | in the middle | 1.75 mm | 3.50 mm | 6.55 mm |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Round bars of 20 to 80 mm near the tip, pulled out toward the tip. And a push near the tip and in the middle |
| **Settings** | Grip 20 N on each finger, friction 0.3. Plastic PEBA 90A |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `f796dffb` |
| **Program** | [compare_final.py](../../dev/simulation/finray/compare_final.py) |
| **Raw data** | [compare_final_whole.csv](../../dev/simulation/finray/results/compare_final_whole.csv), [compare_final.csv](../../dev/simulation/finray/results/compare_final.csv), [compare_final_foot.csv](../../dev/simulation/finray/results/compare_final_foot.csv), [compare_final_solid.csv](../../dev/simulation/finray/results/compare_final_solid.csv) |
| **Make it again** | `python dev/simulation/finray/compare_final.py run`<br>`python dev/simulation/finray/compare_final.py whole`<br>`python dev/simulation/finray/compare_final.py foot`<br>`python dev/simulation/finray/compare_final.py solid` |

</details>

More: [the fingers in the CAD](../../mechanical/common/FINGERS.md).

<!-- made from soft_finger_depth=e0047bda7b3d:final -->
## How deep may a part sit in the soft finger?

State: **final.**

**For a builder:** Pick a round part so that its middle is no more than about 22 mm below the fingertip. There bars of 10 to 40 mm start to slide at 9 to 15 N of pull. From 38 mm on it is only 2 to 3 N, because the finger pushes the part toward its middle. The thickness of the bar matters much less than the place.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_depth_dark.svg">
  <img src="img/fingers_soft_depth_light.svg" width="520" alt="Hold it near the tip: lower down the hold falls to 2 N. Down to 22 mm below the tip every bar holds at least 9 N, from 38 mm on 3 N at most.">
</picture>
</p>

**How far to trust it:** Good for the shape of the curve. The numbers come from the simpler model, without the solid foot. Near the tip they are less than about 1 N away from the model of the whole finger. Deep down that model is worse: a thick bar rests on the hard foot and holds nothing. Friction and plastic come from tables.

<details><summary>All numbers of the chart</summary>

| Bar | Middle below the tip | Starts to slide at |
|---|---|---|
| 10 mm | 7 mm | 14.7 N |
| 10 mm | 11 mm | 12.0 N |
| 10 mm | 15 mm | 12.6 N |
| 10 mm | 19 mm | 9.4 N |
| 10 mm | 23 mm | 8.6 N |
| 10 mm | 27 mm | 6.9 N |
| 10 mm | 31 mm | 5.3 N |
| 10 mm | 35 mm | 3.9 N |
| 10 mm | 39 mm | 2.5 N |
| 20 mm | 12 mm | 13.6 N |
| 20 mm | 16 mm | 13.0 N |
| 20 mm | 20 mm | 11.0 N |
| 20 mm | 24 mm | 9.1 N |
| 20 mm | 28 mm | 7.9 N |
| 20 mm | 32 mm | 5.8 N |
| 20 mm | 36 mm | 3.9 N |
| 20 mm | 40 mm | 3.2 N |
| 30 mm | 17 mm | 12.5 N |
| 30 mm | 21 mm | 10.2 N |
| 30 mm | 25 mm | 9.5 N |
| 30 mm | 29 mm | 7.9 N |
| 30 mm | 33 mm | 6.3 N |
| 30 mm | 37 mm | 3.9 N |
| 30 mm | 41 mm | 3.4 N |
| 40 mm | 22 mm | 10.9 N |
| 40 mm | 26 mm | 8.7 N |
| 40 mm | 30 mm | 7.4 N |
| 40 mm | 34 mm | 5.8 N |
| 40 mm | 38 mm | 3.4 N |
| 40 mm | 42 mm | 2.6 N |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Round bars at different heights, pulled out toward the tip |
| **Settings** | Grip 20 N on each finger, friction 0.3. Plastic PEBA 90A. The hand does not move |
| **Number of runs** | 30 grips |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25 |
| **Program** | [compare_final.py](../../dev/simulation/finray/compare_final.py) |
| **Raw data** | [compare_final_heights.csv](../../dev/simulation/finray/results/compare_final_heights.csv) |
| **Make it again** | `python dev/simulation/finray/compare_final.py heights` |

</details>

More: [the study](../../dev/simulation/finray/README.md).

<!-- made from soft_finger_robust=01d5e8cf573a:final -->
## What if the plastic or the friction is different?

State: **final.**

**For a builder:** Clean, dry pads are worth more than the exact plastic: only friction changes the hold much. Softer plastic bends more and is stretched more, up to 18 % at 40 N (TPU 95A, cheaper) instead of 12 %, so expect a shorter life. A wall folds first at 61 N (TPU 95A, cheaper), when the load sits near the tip or in the middle. These numbers come from the simpler model, so the finger as planned holds 13.6 N here. The model of the whole finger gives 13.2 N.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_other_hold_dark.svg">
  <img src="img/fingers_soft_other_hold_light.svg" width="520" alt="Friction matters most: 12 N when slippery, not 14 N. As planned: 13.6 N; Softer plastic: 13.6 N; Harder plastic: 14.1 N; Gets softer when stretched: 13.5 N; TPU 95A, cheaper: 13.6 N; Slippery, friction 0.2: 11.5 N; Better grip, friction 0.4: 16.0 N; Stiffer because it is wide: 13.7 N.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_other_bend_dark.svg">
  <img src="img/fingers_soft_other_bend_light.svg" width="520" alt="Softer plastic: it bends 2.9 mm, not 1.9 mm. As planned: 1.9 mm; Softer plastic: 2.9 mm; Harder plastic: 1.4 mm; Gets softer when stretched: 2.1 mm; TPU 95A, cheaper: 2.3 mm; Slippery, friction 0.2: 2.0 mm; Better grip, friction 0.4: 1.9 mm; Stiffer because it is wide: 2.0 mm.">
</picture>
</p>

**How far to trust it:** Good for seeing what matters. The real stiffness of printed PEBA is not known to us, so print one finger and bend it before you trust the numbers.

<details><summary>All cases</summary>

| Case | Bends at 20 N | Bar 20 mm starts to slide at | Stretch at 40 N | A wall folds at, load near the tip or in the middle |
|---|---|---|---:|---|
| As planned | 1.94 mm | 13.6 N | 12 % | none up to 82 N |
| Softer plastic | 2.91 mm | 13.6 N | 17 % | 64 N |
| Harder plastic | 1.36 mm | 14.1 N | 8 % | none up to 84 N |
| Gets softer when stretched | 2.09 mm | 13.5 N | 16 % | 66 N |
| TPU 95A, cheaper | 2.35 mm | 13.6 N | 18 % | 61 N |
| Slippery, friction 0.2 | 1.97 mm | 11.5 N | 12 % | none up to 85 N |
| Better grip, friction 0.4 | 1.92 mm | 16.0 N | 12 % | none up to 83 N |
| Stiffer because it is wide | 2.02 mm | 13.7 N | 12 % | none up to 82 N |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The chosen shape with softer and harder plastic, with TPU 95A and with other friction. The soft finger of today has the same sizes |
| **Settings** | Grip 20 N, bar of 20 mm. As planned: PEBA 90A with a stiffness of 75 MPa, friction 0.3 |
| **Number of runs** | 8 cases |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25 |
| **Program** | [compare_final.py](../../dev/simulation/finray/compare_final.py) |
| **Raw data** | [compare_final_robust.csv](../../dev/simulation/finray/results/compare_final_robust.csv) |
| **Make it again** | `python dev/simulation/finray/compare_final.py robust` |

</details>

More: [the study](../../dev/simulation/finray/README.md).

<!-- made from soft_finger_search=f216779a4c4f:final -->
## Which shape of the soft finger is best?

State: **final.**

**For a builder:** No single size makes a good soft finger. The hold depends most on: back wall thicker (better), longer finger (worse) and higher shell (better). A longer finger is also much softer from the side (−0.67 on the same scale). 319 of the 1,024 first shapes cannot be built, and only 327 carry 40 N in all tests. The winner here is 75 mm long. It is not the finger of today: we wanted the same height as the hard finger, so a third search followed, see the next record. The 19 N are the largest pull while the hand stands still and the grip force climbs. The other records count the pull when a bar starts to slide, and that is less. Do not compare the two.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_search_dark.svg">
  <img src="img/fingers_soft_search_light.svg" width="520" alt="Largest pull: 19 N for the best shape, most first shapes reach less than 7 N. The best shape is stretched by 8 percent at 40 N.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_sizes_dark.svg">
  <img src="img/fingers_soft_sizes_light.svg" width="520" alt="Back wall thicker: this helps the hold most. Back wall thicker: +0.43; Longer finger: −0.30; Higher shell: +0.25; Wider at the foot: +0.19; More fins: +0.16; More hollow: +0.05; Fins steeper: +0.03; Wider at the tip: −0.02; Front wall thicker: −0.01; Fins thicker: +0.01.">
</picture>
</p>

**How far to trust it:** Good for seeing which size does what. What counts as best is our opinion: nine marks multiplied with each other. Another person can weigh them in another way.

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Ten sizes of a longer soft finger: walls, fins, length, shell |
| **Settings** | Bars of 20, 40 and 80 mm, grip 20 N, friction 0.3. Counted is the largest pull while the hand stands still, not the start of sliding |
| **Number of runs** | 1,024 shapes in the first search, 1,790 in the second |
| **State** | Final. Does not depend on the parts. |
| **Result of** | 2026-12-25 |
| **Program** | [doe_soft.py](../../dev/simulation/finray/doe_soft.py) |
| **Raw data** | [soft_scan.csv](../../dev/simulation/finray/results/soft_scan.csv), [soft_effects.csv](../../dev/simulation/finray/results/soft_effects.csv), [soft_zoom.csv](../../dev/simulation/finray/results/soft_zoom.csv), [soft_robust.csv](../../dev/simulation/finray/results/soft_robust.csv) |
| **Make it again** | `python dev/simulation/finray/doe_soft.py scan 1024`<br>`python dev/simulation/finray/doe_soft.py zoom`<br>`python dev/simulation/finray/doe_soft.py robust` |

</details>

More: [the study](../../dev/simulation/finray/README.md).

<!-- made from soft_finger_62=43bc6c31776a:final -->
## Which soft finger has the height of the hard one?

State: **final.**

**For a builder:** The soft finger of today is a compromise: 82 shapes hold more near the tip and 288 are stretched less, but none is better in everything together. The second best has nearly the same mark (13.91 against 13.93), so small changes of the sizes do no harm.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_soft_62_dark.svg">
  <img src="img/fingers_soft_62_light.svg" width="520" alt="The chosen shape has the best mark of 550. It holds 12.6 N near the tip and is stretched by 12 percent at 40 N.">
</picture>
</p>

**How far to trust it:** Good for choosing between shapes. The search used a faster model without the solid foot. The record of the finished finger has the better numbers.

<details><summary>The ten best shapes</summary>

| Mark | Front wall | Back wall | Fins | Fin thickness | Shell height | Hold near the tip | Hold, all places | Bends at 20 N | Stretch at 40 N | Side stiffness |
|---:|---|---|---:|---|---|---|---|---|---:|---|
| 13.93 | 2.52 mm | 2.52 mm | 3 | 1.26 mm | 34 mm | 12.6 N | 8.2 N | 1.9 mm | 12 % | 9.6 N per mm |
| 13.91 | 2.52 mm | 2.94 mm | 0 | 1.68 mm | 48 mm | 12.6 N | 7.7 N | 1.8 mm | 8 % | 9.9 N per mm |
| 13.85 | 2.1 mm | 3.36 mm | 0 | 1.68 mm | 48 mm | 13.8 N | 8.1 N | 1.6 mm | 8 % | 8.7 N per mm |
| 13.84 | 2.52 mm | 2.94 mm | 0 | 1.68 mm | 46 mm | 12.5 N | 7.7 N | 2.0 mm | 8 % | 9.5 N per mm |
| 13.79 | 2.52 mm | 2.52 mm | 3 | 1.26 mm | 34 mm | 12.1 N | 8.4 N | 2.1 mm | 12 % | 9.7 N per mm |
| 13.64 | 2.1 mm | 3.36 mm | 0 | 1.26 mm | 48 mm | 13.4 N | 8.1 N | 1.6 mm | 8 % | 8.8 N per mm |
| 13.64 | 2.1 mm | 3.78 mm | 0 | 1.26 mm | 46 mm | 12.7 N | 8.1 N | 1.6 mm | 8 % | 9.4 N per mm |
| 13.63 | 2.1 mm | 3.36 mm | 0 | 1.68 mm | 46 mm | 13.5 N | 8.0 N | 1.9 mm | 8 % | 8.7 N per mm |
| 13.62 | 2.1 mm | 2.94 mm | 0 | 1.68 mm | 46 mm | 13.7 N | 7.8 N | 2.1 mm | 8 % | 8.0 N per mm |
| 13.56 | 2.1 mm | 2.94 mm | 0 | 1.68 mm | 46 mm | 13.2 N | 7.7 N | 2.5 mm | 9 % | 8.2 N per mm |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Walls, fins, shell and foot of a soft finger that is 62 mm high |
| **Settings** | Bars of 10 to 80 mm at several heights, grip 20 N, friction 0.3 |
| **Number of runs** | 605 shapes, 550 of them could carry every load of the test |
| **State** | Final. Does not depend on the parts. |
| **Result of** | 2026-12-25 |
| **Program** | [search_62.py](../../dev/simulation/finray/search_62.py) |
| **Raw data** | [compare_final_search.csv](../../dev/simulation/finray/results/compare_final_search.csv) |
| **Make it again** | `python dev/simulation/finray/search_62.py random 7 60`<br>`python dev/simulation/finray/search_62.py near 8 60`<br>`python dev/simulation/finray/search_62.py show`<br>Repeat the second line as often as you like. New shapes are added to the file. The third line shows the best ones |

</details>

More: [the fingers in the CAD](../../mechanical/common/FINGERS.md).

<!-- made from finger_model_check=ea679987394e:final -->
## Does the finger program calculate correctly?

State: **final.**

**For a builder:** The finger program is good for comparing shapes, but not exact: 83 of 91 checks passed. 1 of the failed checks is about the soft finger that the first study chose.

These checks failed:

- Bending, solid blocks, first design, mid: tip moves back at 40 N: 0.8 mm off, 0.5 mm allowed.
- Pull-out, solid blocks, chosen finger, 40 mm bar at 20.0 N: pull-out force: 12 % off, 10 % allowed.
- Pull-out, solid blocks, first design, 20 mm bar at 20.0 N: wrap angle: 3.1° off, 3° allowed.
- Pull-out, solid blocks, first design, 20 mm bar at 20.0 N: pull-out force: 17 % off, 10 % allowed.
- Width of the finger, push at z 52: stiffness with its real width against the flat model: 4.1 % off, 3 % allowed.
- Width of the finger, push at z 63: stiffness with its real width against the flat model: 5.3 % off, 3 % allowed.
- Published paper, published ANSYS 3D, walls 3.31, ribs 1.6, gap 10: force at 25 mm: 20 % off, 10 % allowed.
- Published paper, published ANSYS 3D, walls 1.5, ribs 1.6, gap 10: force at 25 mm: 42 % off, 10 % allowed.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/fingers_model_check_dark.svg">
  <img src="img/fingers_model_check_light.svg" width="520" alt="8 of 91 checks failed. Published paper: 4 checks 417%; Width of the finger: 2 checks 177%; Pull-out, solid blocks: 25 checks 174%; Bending, solid blocks: 20 checks 159%; Sliding, solid blocks: 11 checks 61%; Finer model: 4 checks 27%; Known formulas: 25 checks 17%.">
</picture>
</p>

**How far to trust it:** This compares programs with each other. It does not show how a printed finger behaves. The paper also has only calculated values, not measured ones.

<details><summary>All checks with a limit</summary>

| Group | Check | Our program | Known answer | Unit | Uses of the limit | Result |
|---|---|---|---:|---|---:|---|
| Known formulas | elastica, 40 elements, PL2/EI 1: end rise / L | 0.3017 | 0.3017 |  | 2 % | passed |
| Known formulas | elastica, 40 elements, PL2/EI 1: end angle | 0.4614 | 0.4614 | rad | 2 % | passed |
| Known formulas | elastica, 40 elements, PL2/EI 2: end rise / L | 0.4935 | 0.4935 |  | 5 % | passed |
| Known formulas | elastica, 40 elements, PL2/EI 2: end angle | 0.7818 | 0.7817 | rad | 4 % | passed |
| Known formulas | elastica, 40 elements, PL2/EI 5: end rise / L | 0.7139 | 0.7138 |  | 11 % | passed |
| Known formulas | elastica, 40 elements, PL2/EI 5: end angle | 1.215 | 1.215 | rad | 7 % | passed |
| Known formulas | elastica, 40 elements, PL2/EI 10: end rise / L | 0.8107 | 0.8106 |  | 17 % | passed |
| Known formulas | elastica, 40 elements, PL2/EI 10: end angle | 1.43 | 1.43 | rad | 8 % | passed |
| Known formulas | elastica, solid code, PL2/EI 0.5: end rise / L | 0.1621 | 0.1621 |  | 8 % | passed |
| Known formulas | elastica, solid code, PL2/EI 1: end rise / L | 0.3017 | 0.3017 |  | 5 % | passed |
| Known formulas | elastica, solid code, PL2/EI 2: end rise / L | 0.4935 | 0.4935 |  | 2 % | passed |
| Known formulas | elastica, solid code, PL2/EI 3: end rise / L | 0.6033 | 0.6033 |  | 7 % | passed |
| Known formulas | elastica, solid code, PL2/EI 4: end rise / L | 0.6701 | 0.67 |  | 11 % | passed |
| Known formulas | elastica, solid code, PL2/EI 5: end rise / L | 0.714 | 0.7138 |  | 14 % | passed |
| Known formulas | strip rolled to a circle by an end moment: gap between ends | 5e-06 | 0 | mm | 0 % | passed |
| Known formulas | Euler column, one end held: buckling load | 0.04164 | 0.04164 | N | 7 % | passed |
| Known formulas | strip on a drum, 0.6 N on the end: end drops by | 82.19 | 82.16 | mm | 7 % | passed |
| Known formulas | strip on a drum, 0.6 N on the end: pressure per mm | 0.0167 | 0.0167 | N/mm | 1 % | passed |
| Known formulas | the same with a 100 times harder contact spring: length on the drum | 31 | 30.91 | mm | 15 % | passed |
| Known formulas | strip on a drum, 1.2 N on the end: end drops by | 82.5 | 82.44 | mm | 14 % | passed |
| Known formulas | strip on a drum, 1.2 N on the end: pressure per mm | 0.03639 | 0.03637 | N/mm | 1 % | passed |
| Known formulas | the same with a 100 times harder contact spring: length on the drum | 36 | 35.97 | mm | 4 % | passed |
| Known formulas | bar dragged over a strip with mu 0.3: drag / normal force | 0.3 | 0.3 |  | 0 % | passed |
| Known formulas | finger on a 40 mm bar: base reaction + contact forces, x | -0 | 0 | N | 0 % | passed |
| Known formulas | finger on a 40 mm bar: base reaction + contact forces, z | 0 | 0 | N | 0 % | passed |
| Finer model | element size 1 mm, tip: travel at 20 N | 1.536 | 1.528 | mm | 19 % | passed |
| Finer model | element size 1 mm, tip: travel at 40 N | 3.04 | 3.064 | mm | 27 % | passed |
| Finer model | element size 1 mm, b40: travel at 20 N | 4.594 | 4.626 | mm | 23 % | passed |
| Finer model | element size 1 mm, b40: travel at 40 N | 5.897 | 5.892 | mm | 3 % | passed |
| Bending, solid blocks | chosen finger, tip: travel at 20 N, beam against solid | 1.536 | 1.558 | mm | 14 % | passed |
| Bending, solid blocks | chosen finger, tip: tip moves back at 20 N | 1.281 | 1.256 | mm | 5 % | passed |
| Bending, solid blocks | chosen finger, tip: travel at 40 N, beam against solid | 3.04 | 3.132 | mm | 29 % | passed |
| Bending, solid blocks | chosen finger, tip: tip moves back at 40 N | 2.593 | 2.597 | mm | 1 % | passed |
| Bending, solid blocks | chosen finger, mid: travel at 20 N, beam against solid | 6.599 | 6.425 | mm | 27 % | passed |
| Bending, solid blocks | chosen finger, mid: tip moves back at 20 N | -0.8686 | -0.8404 | mm | 6 % | passed |
| Bending, solid blocks | chosen finger, mid: travel at 40 N, beam against solid | 10.07 | 10.16 | mm | 9 % | passed |
| Bending, solid blocks | chosen finger, mid: tip moves back at 40 N | -2.372 | -2.491 | mm | 24 % | passed |
| Bending, solid blocks | chosen finger, b40: travel at 20 N, beam against solid | 4.594 | 4.725 | mm | 28 % | passed |
| Bending, solid blocks | chosen finger, b40: tip moves back at 20 N | 0.07255 | 0.04277 | mm | 6 % | passed |
| Bending, solid blocks | chosen finger, b40: travel at 40 N, beam against solid | 5.897 | 6.067 | mm | 28 % | passed |
| Bending, solid blocks | chosen finger, b40: tip moves back at 40 N | 0.6864 | 0.6843 | mm | 0 % | passed |
| Bending, solid blocks | first design, tip: travel at 20 N, beam against solid | 1.826 | 1.862 | mm | 20 % | passed |
| Bending, solid blocks | first design, tip: tip moves back at 20 N | 1.701 | 1.652 | mm | 10 % | passed |
| Bending, solid blocks | first design, tip: travel at 40 N, beam against solid | 3.691 | 3.654 | mm | 10 % | passed |
| Bending, solid blocks | first design, tip: tip moves back at 40 N | 3.463 | 3.353 | mm | 22 % | passed |
| Bending, solid blocks | first design, mid: travel at 20 N, beam against solid | 4.724 | 5.022 | mm | 59 % | passed |
| Bending, solid blocks | first design, mid: tip moves back at 20 N | -0.7894 | -1.22 | mm | 86 % | passed |
| Bending, solid blocks | first design, mid: travel at 40 N, beam against solid | 8.041 | 8.346 | mm | 37 % | passed |
| Bending, solid blocks | first design, mid: tip moves back at 40 N | -2.057 | -2.853 | mm | 159 % | **FAILED** |
| Pull-out, solid blocks | chosen finger, 20 mm bar at 20.0 N: wrap angle | 13.72 | 13.49 | deg | 8 % | passed |
| Pull-out, solid blocks | chosen finger, 20 mm bar at 20.0 N: contact length | 2.389 | 2.513 | mm | 6 % | passed |
| Pull-out, solid blocks | chosen finger, 20 mm bar at 20.0 N: pull-out force | 29.52 | 32.05 | N | 79 % | passed |
| Pull-out, solid blocks | chosen finger, 40 mm bar at 20.0 N: wrap angle | 45.4 | 47.92 | deg | 84 % | passed |
| Pull-out, solid blocks | chosen finger, 40 mm bar at 20.0 N: contact length | 11.51 | 10.98 | mm | 27 % | passed |
| Pull-out, solid blocks | chosen finger, 40 mm bar at 20.0 N: pull-out force | 44.06 | 50.03 | N | 119 % | **FAILED** |
| Pull-out, solid blocks | chosen finger, 80 mm bar at 20.0 N: wrap angle | 6.915 | 6.712 | deg | 7 % | passed |
| Pull-out, solid blocks | chosen finger, 80 mm bar at 20.0 N: contact length | 4.826 | 4.99 | mm | 8 % | passed |
| Pull-out, solid blocks | chosen finger, 80 mm bar at 20.0 N: pull-out force | 15.23 | 16.12 | N | 55 % | passed |
| Pull-out, solid blocks | first design, 20 mm bar at 20.0 N: wrap angle | 12.87 | 9.752 | deg | 104 % | **FAILED** |
| Pull-out, solid blocks | first design, 20 mm bar at 20.0 N: contact length | 2.241 | 2.154 | mm | 4 % | passed |
| Pull-out, solid blocks | first design, 20 mm bar at 20.0 N: pull-out force | 17.09 | 14.56 | N | 174 % | **FAILED** |
| Pull-out, solid blocks | first design, 40 mm bar at 20.0 N: wrap angle | 3.376 | 6.352 | deg | 99 % | passed |
| Pull-out, solid blocks | first design, 40 mm bar at 20.0 N: contact length | 1.199 | 2.751 | mm | 78 % | passed |
| Pull-out, solid blocks | first design, 40 mm bar at 20.0 N: pull-out force | 24.85 | 22.65 | N | 97 % | passed |
| Pull-out, solid blocks | first design, 80 mm bar at 20.0 N: wrap angle | 5.168 | 5.047 | deg | 4 % | passed |
| Pull-out, solid blocks | first design, 80 mm bar at 20.0 N: contact length | 3.607 | 4.076 | mm | 23 % | passed |
| Pull-out, solid blocks | first design, 80 mm bar at 20.0 N: pull-out force | 38.49 | 37.79 | N | 19 % | passed |
| Pull-out, solid blocks | flat block, grip force kept at 20 N: pull | 6 | 6 | N | 0 % | passed |
| Pull-out, solid blocks | 20 mm bar, grip force kept, path walked again: grip force furthest from 20 N | 20 | 20 | N | 0 % | passed |
| Pull-out, solid blocks | 20 mm bar, grip force kept, path walked again: largest pull | 15.56 | 15.56 | N | 0 % | passed |
| Pull-out, solid blocks | 40 mm bar, grip force kept, path walked again: grip force furthest from 20 N | 20 | 20 | N | 0 % | passed |
| Pull-out, solid blocks | 40 mm bar, grip force kept, path walked again: largest pull | 15.19 | 15.19 | N | 0 % | passed |
| Pull-out, solid blocks | 80 mm bar, grip force kept, path walked again: grip force furthest from 20 N | 20 | 20 | N | 0 % | passed |
| Pull-out, solid blocks | 80 mm bar, grip force kept, path walked again: largest pull | 13.22 | 13.22 | N | 0 % | passed |
| Sliding, solid blocks | chosen finger, 20 mm bar, centre 12 mm below the tip: pull at 1 mm | 15.38 | 15.81 | N | 22 % | passed |
| Sliding, solid blocks | chosen finger, 20 mm bar, centre 20 mm below the tip: pull at 1 mm | 10.88 | 10.54 | N | 17 % | passed |
| Sliding, solid blocks | chosen finger, 20 mm bar, centre 28 mm below the tip: pull at 1 mm | -2.253 | -1.982 | N | 14 % | passed |
| Sliding, solid blocks | chosen finger, 20 mm bar, centre 40 mm below the tip: pull at 1 mm | 1.628 | 2.357 | N | 36 % | passed |
| Sliding, solid blocks | chosen finger, 40 mm bar, centre 22 mm below the tip: pull at 1 mm | 9.709 | 10.51 | N | 40 % | passed |
| Sliding, solid blocks | chosen finger, 40 mm bar, centre 26 mm below the tip: pull at 1 mm | -0.04859 | -0.5187 | N | 24 % | passed |
| Sliding, solid blocks | chosen finger, 40 mm bar, centre 40 mm below the tip: pull at 1 mm | 1.745 | 1.956 | N | 11 % | passed |
| Sliding, solid blocks | chosen finger, 80 mm bar, centre 42 mm below the tip: pull at 1 mm | 1.906 | 1.975 | N | 3 % | passed |
| Sliding, solid blocks | first design, 20 mm bar, centre 28 mm below the tip: pull at 1 mm | 9.523 | 10.74 | N | 61 % | passed |
| Sliding, solid blocks | first design, 40 mm bar, centre 40 mm below the tip: pull at 1 mm | 10.08 | 10.64 | N | 28 % | passed |
| Sliding, solid blocks | first design, 80 mm bar, centre 42 mm below the tip: pull at 1 mm | 10 | 10.57 | N | 28 % | passed |
| Width of the finger | push at z 52: 3D stiffness / plane stress stiffness | 1.151 | 1.2 |  | 137 % | **FAILED** |
| Width of the finger | push at z 63: 3D stiffness / plane stress stiffness | 1.136 | 1.2 |  | 177 % | **FAILED** |
| Published paper | published ANSYS 3D, walls 2, ribs 0.8, gap 16: force at 25 mm | 11.18 | 11.1 | N | 7 % | passed |
| Published paper | published ANSYS 3D, walls 4, ribs 1.6, gap 11.32: force at 25 mm | 98.17 | 94.1 | N | 43 % | passed |
| Published paper | published ANSYS 3D, walls 3.31, ribs 1.6, gap 10: force at 25 mm | 73.86 | 61.3 | N | 205 % | **FAILED** |
| Published paper | published ANSYS 3D, walls 1.5, ribs 1.6, gap 10: force at 25 mm | 22.68 | 16 | N | 417 % | **FAILED** |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Known answers, a second program with solid blocks, and tests from a published paper |
| **Settings** | Every check has its own allowed difference, written down in the program |
| **Number of runs** | 91 checks with a limit |
| **State** | Final. Does not depend on the parts. |
| **Result of** | 2026-12-25 |
| **Program** | [verify.py](../../dev/simulation/finray/verify.py) |
| **Raw data** | [verify_closed.csv](../../dev/simulation/finray/results/verify_closed.csv), [verify_mesh.csv](../../dev/simulation/finray/results/verify_mesh.csv), [verify_solid.csv](../../dev/simulation/finray/results/verify_solid.csv), [verify_pull.csv](../../dev/simulation/finray/results/verify_pull.csv), [verify_slide.csv](../../dev/simulation/finray/results/verify_slide.csv), [verify_width.csv](../../dev/simulation/finray/results/verify_width.csv), [verify_paper.csv](../../dev/simulation/finray/results/verify_paper.csv) |
| **Make it again** | `python dev/simulation/finray/verify.py closed`<br>`python dev/simulation/finray/verify.py mesh`<br>`python dev/simulation/finray/verify.py solid`<br>`python dev/simulation/finray/verify.py pull`<br>`python dev/simulation/finray/verify.py slide`<br>`python dev/simulation/finray/verify.py width`<br>`python dev/simulation/finray/verify.py paper` |

</details>

More: [the study](../../dev/simulation/finray/README.md).

<!-- text e0f5da10fe54 -->
