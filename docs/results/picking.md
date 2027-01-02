<!-- written by python dev/tools/results.py, do not edit by hand -->
# Picking parts

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

Can the hand take parts out of a container? A simulated robot arm (CR3) with the hand picks mixed parts from one container and puts them into another one. Every run has a number, the seed. It decides how the parts fall.

OLGA Iris was made for round parts that stand free. Its own tests are on the page about [round parts](round_parts.md). Here it gets the same bins as the other two hands, and you can see where it does not fit.

There are two sets of numbers, and they cannot be compared with each other, because the piles are not the same:

| | Runs of 2 January 2027 | Short trial |
|---|---|---|
| Hands | all three, with the parts of today | OLGA Link and OLGA Rail with earlier parts |
| Picking program | comes straight from above | may also lean the hand by up to 35° |
| Runs | 40 for each hand and bin, seeds 420 to 459 | 16 for each line, seeds 400 to 415. The program was tuned on the first eight |
| Good for | how many parts to expect in the two bins, straight from above | whether leaning helps |

The runs of 25 December had earlier parts and other piles. They gave nearly the same shares: OLGA Link 78 % in the low and 25 % in the deep bin, OLGA Rail 79 and 5 %.

## Not run yet

- The full run with a hand that may lean.
- Any run with the camera on the hand, or with a cable along the arm.

Nothing was picked with a real hand.

| Question | State |
|---|---|
| [How many parts do the hands take out of a bin?](#how-many-parts-do-the-hands-take-out-of-a-bin) | final |
| [Does it help when the hand may lean?](#does-it-help-when-the-hand-may-lean) | short trial |
| [Which parts come out of the low bin?](#which-parts-come-out-of-the-low-bin) | final |
| [Which parts come out of the deep bin?](#which-parts-come-out-of-the-deep-bin) | final |
| [Why do parts stay behind?](#why-do-parts-stay-behind) | final |
| [How many grips fail, and why?](#how-many-grips-fail-and-why) | final |
| [How long does one pick take?](#how-long-does-one-pick-take) | final |
| [Does the hand overload the robot flange?](#does-the-hand-overload-the-robot-flange) | final |
| [How well do the hands pick small parts from a tray?](#how-well-do-the-hands-pick-small-parts-from-a-tray) | final |
| [Do longer fingers pick more?](#do-longer-fingers-pick-more) | short trial |
| [Does the simulated hand behave like the calculated one?](#does-the-simulated-hand-behave-like-the-calculated-one) | final |
| [Would other finger shapes pick more?](#would-other-finger-shapes-pick-more) | earlier parts and program |

<!-- made from bins.link=6b1b0d77e49f:final bins.rail=3015f855e530:final bins.iris=4dc49632d95f:final -->
## How many parts do the hands take out of a bin?

State: **final.**

**For a builder:** Out of the low bin (55 mm high) OLGA Link took 80 % of the parts, OLGA Rail 76 % and OLGA Iris 17 %. Out of the deep bin (120 mm high) OLGA Link took 24 % of the parts, OLGA Rail 3 % and OLGA Iris 0.4 %. Plan for the parts that stay behind: even the best pair, OLGA Link and the low bin (55 mm high), ended with an empty bin in only 4 of 40 runs. Between OLGA Link and OLGA Rail the difference is larger than chance here: deep bin, 120 mm high (OLGA Link is better). OLGA Iris needs room on three sides of a part. In a bin that room is rarely there, so it is the wrong hand for this work. The hand of our first design, on the same seeds, still moves more parts here: low bin, 55 mm high.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_moved_dark.svg">
  <img src="img/picking_moved_light.svg" width="520" alt="Parts moved: OLGA Link 24 to 80%, OLGA Rail 3 to 76%, OLGA Iris 0 to 17%. Low bin, 55 mm high: OLGA Link 80 percent, OLGA Rail 76 percent, OLGA Iris 17 percent; Deep bin, 120 mm high: OLGA Link 24 percent, OLGA Rail 3 percent, OLGA Iris 0 percent.">
</picture>
</p>

<p>
<img src="../../dev/simulation/mujoco/results/link/media/grip.jpg" width="520" alt="OLGA Link closes on a part, simulated">
<br><sub>OLGA Link closes on a part, simulated</sub>
</p>

<p>
<img src="../../dev/simulation/mujoco/results/rail/media/grip.jpg" width="520" alt="OLGA Rail closes on a part, simulated">
<br><sub>OLGA Rail closes on a part, simulated</sub>
</p>

<p>
<img src="../../dev/simulation/mujoco/results/iris/media/grip.jpg" width="520" alt="OLGA Iris closes on a part, simulated">
<br><sub>OLGA Iris closes on a part, simulated</sub>
</p>

**How far to trust it:** Good for comparing hands and containers, weak for the exact share. The program knows the place of every part exactly. A real camera makes errors, so a real robot will move fewer parts. The range in the chart shows only the luck of the seeds. It does not know errors of the model. The robot program was first made with the hand of the first design, and that can favor that hand.

<details><summary>All numbers of the chart</summary>

| Container | Hand | Parts moved | Share | 95 % range | Empty at the end | Pushes to free a part | Runs ended by an arm stop |
|---|---|---|---:|---|---|---:|---:|
| Low bin, 55 mm high | OLGA Link | 382 of 480 | 79.6 % | 76 to 83 % | 4 of 40 | 324 | 0 |
| Low bin, 55 mm high | OLGA Rail | 364 of 480 | 75.8 % | 71 to 81 % | 1 of 40 | 357 | 0 |
| Low bin, 55 mm high | OLGA Iris | 83 of 480 | 17.3 % | 13 to 22 % | 0 of 40 | 466 | 2 |
| Deep bin, 120 mm high | OLGA Link | 116 of 480 | 24.2 % | 20 to 28 % | 0 of 40 | 316 | 0 |
| Deep bin, 120 mm high | OLGA Rail | 16 of 480 | 3.3 % | 2 to 5 % | 0 of 40 | 28 | 0 |
| Deep bin, 120 mm high | OLGA Iris | 2 of 480 | 0.4 % | 0 to 1 % | 0 of 40 | 9 | 0 |
| Low bin, 55 mm high | First design | 459 of 480 | 95.6 % | 91 to 99 % | 32 of 40 | 142 | 0 |
| Deep bin, 120 mm high | First design | 52 of 480 | 10.8 % | 8 to 14 % | 0 of 40 | 247 | 0 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 mixed parts in two bins: low bin, 55 mm high; deep bin, 120 mm high |
| **Settings** | Seeds 420 to 459, the same for all hands. The place, size, mass and friction of the parts change with the seed<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [link/deep](../../dev/simulation/mujoco/results/link/deep), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [rail/deep](../../dev/simulation/mujoco/results/rail/deep), [iris/shallow](../../dev/simulation/mujoco/results/iris/shallow), [iris/deep](../../dev/simulation/mujoco/results/iris/deep) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from lean_trial.link=e17360301359:short_trial lean_trial.rail=e17360301359:short_trial -->
## Does it help when the hand may lean?

State: **short trial, a small sample with earlier parts.**

> **This is a short trial.** The sample is small, the parts are earlier ones, and the program was tuned on half of these piles.

**For a builder:** Leaning the hand helps most where the walls are in the way: OLGA Link, deep bin, 120 mm high, went from 27 to 68 % of the parts. In the low bin both hands moved 96 % and 96 %. No clear change: OLGA Rail, deep bin, 120 mm high. OLGA Rail stays weak in the deep bin with 7 %. The trial is small, and no camera was in the way.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_lean_dark.svg">
  <img src="img/picking_lean_light.svg" width="520" alt="A hand that leans takes more parts out. Low bin, 55 mm high: OLGA Link 73 percent straight, 96 percent leaning, OLGA Rail 78 percent straight, 96 percent leaning; Deep bin, 120 mm high: OLGA Link 27 percent straight, 68 percent leaning, OLGA Rail 5 percent straight, 7 percent leaning; Box 300 x 200 x 120 mm: OLGA Link 52 percent straight, 86 percent leaning, OLGA Rail 15 percent straight, 46 percent leaning; Box 400 x 300 x 120 mm: OLGA Link 80 percent straight, 97 percent leaning, OLGA Rail 62 percent straight, 86 percent leaning.">
</picture>
</p>

**How far to trust it:** A first look, not a result to build on. The program was tuned on half of these piles, and two faults were found on the other half. There is no camera and only a short piece of cable in the model. In 28 of 406 leaned grips a camera at its place would have touched the bin.

<details><summary>All numbers of the chart. The program was tuned on seeds 400 to 407</summary>

| Container | Hand | Hand comes | Parts moved | Share | Seeds 400 to 407 | Seeds 408 to 415 | Empty at the end | Middle time of a pick | Grips that leaned |
|---|---|---|---|---:|---|---|---|---|---|
| Low bin, 55 mm high | OLGA Link | straight | 141 of 192 | 73 % | 70 of 96 | 71 of 96 | 2 of 16 | 6.0 s | 0 of 142 |
| Low bin, 55 mm high | OLGA Link | may lean | 184 of 192 | 96 % | 90 of 96 | 94 of 96 | 13 of 16 | 6.3 s | 57 of 187 |
| Low bin, 55 mm high | OLGA Rail | straight | 150 of 192 | 78 % | 78 of 96 | 72 of 96 | 1 of 16 | 6.0 s | 0 of 150 |
| Low bin, 55 mm high | OLGA Rail | may lean | 184 of 192 | 96 % | 91 of 96 | 93 of 96 | 10 of 16 | 6.1 s | 57 of 184 |
| Deep bin, 120 mm high | OLGA Link | straight | 52 of 192 | 27 % | 24 of 96 | 28 of 96 | 0 of 16 | 6.0 s | 0 of 52 |
| Deep bin, 120 mm high | OLGA Link | may lean | 131 of 192 | 68 % | 60 of 96 | 71 of 96 | 0 of 16 | 6.5 s | 61 of 133 |
| Deep bin, 120 mm high | OLGA Rail | straight | 10 of 192 | 5 % | 4 of 96 | 6 of 96 | 0 of 16 | 5.3 s | 0 of 10 |
| Deep bin, 120 mm high | OLGA Rail | may lean | 14 of 192 | 7 % | 6 of 96 | 8 of 96 | 0 of 16 | 5.5 s | 5 of 14 |
| Box 300 x 200 x 120 mm | OLGA Link | straight | 99 of 192 | 52 % | 52 of 96 | 47 of 96 | 0 of 16 | 6.4 s | 0 of 99 |
| Box 300 x 200 x 120 mm | OLGA Link | may lean | 166 of 192 | 86 % | 88 of 96 | 78 of 96 | 5 of 16 | 6.6 s | 74 of 167 |
| Box 300 x 200 x 120 mm | OLGA Rail | straight | 28 of 192 | 15 % | 14 of 96 | 14 of 96 | 0 of 16 | 5.6 s | 0 of 28 |
| Box 300 x 200 x 120 mm | OLGA Rail | may lean | 88 of 192 | 46 % | 47 of 96 | 41 of 96 | 0 of 16 | 5.9 s | 49 of 88 |
| Box 400 x 300 x 120 mm | OLGA Link | straight | 306 of 384 | 80 % | 161 of 192 | 145 of 192 | 0 of 16 | 7.0 s | 0 of 306 |
| Box 400 x 300 x 120 mm | OLGA Link | may lean | 372 of 384 | 97 % | 190 of 192 | 182 of 192 | 9 of 16 | 7.1 s | 92 of 372 |
| Box 400 x 300 x 120 mm | OLGA Rail | straight | 239 of 384 | 62 % | 126 of 192 | 113 of 192 | 0 of 16 | 6.7 s | 0 of 239 |
| Box 400 x 300 x 120 mm | OLGA Rail | may lean | 332 of 384 | 86 % | 169 of 192 | 163 of 192 | 0 of 16 | 6.9 s | 98 of 333 |

</details>

<details><summary>Parts per run, leaning minus straight, pile by pile</summary>

| Container | Hand | Parts per run | 95 % range |
|---|---|---:|---|
| Low bin, 55 mm high | OLGA Link | +2.7 | +1.2 to +4.2 |
| Low bin, 55 mm high | OLGA Rail | +2.1 | +1.4 to +2.9 |
| Deep bin, 120 mm high | OLGA Link | +4.9 | +3.9 to +5.9 |
| Deep bin, 120 mm high | OLGA Rail | +0.2 | 0.0 to +0.6 |
| Box 300 x 200 x 120 mm | OLGA Link | +4.2 | +3.2 to +5.2 |
| Box 300 x 200 x 120 mm | OLGA Rail | +3.8 | +3.1 to +4.5 |
| Box 400 x 300 x 120 mm | OLGA Link | +4.1 | +3.2 to +5.1 |
| Box 400 x 300 x 120 mm | OLGA Rail | +5.8 | +4.7 to +7.1 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The same piles twice: once the hand only comes straight from above, once it may lean by up to 35° when no straight grip is left |
| **Settings** | Seeds 400 to 415, the same piles for both sides of the comparison<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most |
| **Number of runs** | 16 for each line |
| **State** | OLGA Link: Short trial, a small sample with earlier parts. Seeds 400 to 415. The program was tuned on 400 to 407 and compared on 408 to 415 after that.<br>OLGA Rail: Short trial, a small sample with earlier parts. Seeds 400 to 415. The program was tuned on 400 to 407 and compared on 408 to 415 after that. |
| **Result of** | OLGA Link: 2026-12-25 and 2026-12-26<br>OLGA Rail: 2026-12-25 and 2026-12-26 |
| **Program** | The picking program that may lean the hand. It is a patch, [improved](../../dev/simulation/mujoco/improved/README.md), and not part of the main program |
| **Raw data** | [results/trial_leaning/summary.json](../../dev/simulation/mujoco/results/trial_leaning/summary.json), [results/trial_leaning/runs.csv](../../dev/simulation/mujoco/results/trial_leaning/runs.csv), [results/trial_leaning/summary.json](../../dev/simulation/mujoco/results/trial_leaning/summary.json), [results/trial_leaning/runs.csv](../../dev/simulation/mujoco/results/trial_leaning/runs.csv) |
| **Make it again** | Put in the patch as [improved](../../dev/simulation/mujoco/improved/README.md) says. Nobody has repeated the trial with it yet |

</details>

More: [the trial and its limits](../../dev/simulation/mujoco/results/trial_leaning/README.md).

<!-- made from bin_shallow.link=870ba5a32432:final bin_shallow.rail=8cce51343b90:final bin_shallow.iris=a91e1d5d6e98:final -->
## Which parts come out of the low bin?

State: **final.**

**For a builder:** With OLGA Link and OLGA Rail many parts come out of this container, but not all of them. The hardest parts are cube (59 %), roller (68 %) and rod (70 %), the easiest is slug (98 %), the mean of these two hands. OLGA Iris moved carton (42 %) and slug (32 %) most often.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_shallow_dark.svg">
  <img src="img/picking_shallow_light.svg" width="520" alt="Low bin, 55 mm high. OLGA Link moves 80%, OLGA Rail moves 76%, OLGA Iris moves 17% of the parts. cube: OLGA Link 60 percent, OLGA Rail 58 percent, OLGA Iris 18 percent; roller: OLGA Link 68 percent, OLGA Rail 68 percent, OLGA Iris 12 percent; rod: OLGA Link 72 percent, OLGA Rail 68 percent, OLGA Iris 8 percent; bottle: OLGA Link 70 percent, OLGA Rail 70 percent, OLGA Iris 12 percent; bar: OLGA Link 75 percent, OLGA Rail 70 percent, OLGA Iris 5 percent; block: OLGA Link 78 percent, OLGA Rail 72 percent, OLGA Iris 10 percent; tube: OLGA Link 85 percent, OLGA Rail 75 percent, OLGA Iris 28 percent; printed: OLGA Link 85 percent, OLGA Rail 82 percent, OLGA Iris 18 percent; ring: OLGA Link 82 percent, OLGA Rail 85 percent, OLGA Iris 8 percent; pin: OLGA Link 90 percent, OLGA Rail 80 percent, OLGA Iris 15 percent; carton: OLGA Link 90 percent, OLGA Rail 88 percent, OLGA Iris 42 percent; slug: OLGA Link 100 percent, OLGA Rail 95 percent, OLGA Iris 32 percent.">
</picture>
</p>

**How far to trust it:** Good for comparing kinds of parts, weak for the exact share, see above. Each bar comes from few parts, so look at the thin line before you compare two of them.

<details><summary>All numbers of the chart, with the 95 % range</summary>

| Part | Size, mm | Mass, g | Material | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---:|---|---|---|---|
| cube | 30 x 30 x 30 | 73 | metal | 24 of 40 (45 to 74 %) | 23 of 40 (42 to 71 %) | 7 of 40 (9 to 32 %) |
| roller | 25 x 40 | 28 | plastic | 27 of 40 (52 to 80 %) | 27 of 40 (52 to 80 %) | 5 of 40 (5 to 26 %) |
| rod | 18 x 62 | 43 | metal | 29 of 40 (57 to 84 %) | 27 of 40 (52 to 80 %) | 3 of 40 (3 to 20 %) |
| bottle | 38 x 84 | 90 | plastic | 28 of 40 (55 to 82 %) | 28 of 40 (55 to 82 %) | 5 of 40 (5 to 26 %) |
| bar | 15 x 15 x 55 | 33 | metal | 30 of 40 (60 to 86 %) | 28 of 40 (55 to 82 %) | 2 of 40 (1 to 17 %) |
| block | 50 x 25 x 20 | 68 | metal | 31 of 40 (62 to 88 %) | 29 of 40 (57 to 84 %) | 4 of 40 (4 to 23 %) |
| tube | 32 x 25 x 62 | 27 | plastic | 34 of 40 (71 to 93 %) | 30 of 40 (60 to 86 %) | 11 of 40 (16 to 43 %) |
| printed | 80 x 30 x 20 | 40 | plastic | 34 of 40 (71 to 93 %) | 33 of 40 (68 to 91 %) | 7 of 40 (9 to 32 %) |
| ring | 42 x 34 x 26 | 98 | metal | 33 of 40 (68 to 91 %) | 34 of 40 (71 to 93 %) | 3 of 40 (3 to 20 %) |
| pin | 28 x 50 | 242 | metal | 36 of 40 (77 to 96 %) | 32 of 40 (65 to 90 %) | 6 of 40 (7 to 29 %) |
| carton | 55 x 42 x 25 | 20 | cardboard | 36 of 40 (77 to 96 %) | 35 of 40 (74 to 95 %) | 17 of 40 (29 to 58 %) |
| slug | 45 x 56 | 700 | metal | 40 of 40 (91 to 100 %) | 38 of 40 (83 to 99 %) | 13 of 40 (20 to 48 %) |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 mixed parts, thrown into the container. Low bin, 55 mm high |
| **Settings** | Seeds 420 to 459, the same for all hands. The place, size, mass and friction of the parts change with the seed<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [iris/shallow](../../dev/simulation/mujoco/results/iris/shallow) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from bin_deep.link=28e45f317128:final bin_deep.rail=5affa9eace34:final bin_deep.iris=e6f07089e4ab:final -->
## Which parts come out of the deep bin?

State: **final.**

**For a builder:** This container does not work with these hands: most parts stay in it. The hardest parts are roller (6 %), bar (8 %) and rod (8 %), the easiest is carton (30 %), the mean of these two hands. OLGA Iris moved next to nothing.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_deep_dark.svg">
  <img src="img/picking_deep_light.svg" width="520" alt="Deep bin, 120 mm high. OLGA Link moves 24%, OLGA Rail moves 3%, OLGA Iris moves 0% of the parts. roller: OLGA Link 12 percent, OLGA Rail 0 percent, OLGA Iris 0 percent; bar: OLGA Link 12 percent, OLGA Rail 2 percent, OLGA Iris 0 percent; rod: OLGA Link 15 percent, OLGA Rail 0 percent, OLGA Iris 0 percent; cube: OLGA Link 15 percent, OLGA Rail 2 percent, OLGA Iris 2 percent; tube: OLGA Link 18 percent, OLGA Rail 0 percent, OLGA Iris 0 percent; ring: OLGA Link 15 percent, OLGA Rail 2 percent, OLGA Iris 0 percent; pin: OLGA Link 22 percent, OLGA Rail 0 percent, OLGA Iris 0 percent; bottle: OLGA Link 20 percent, OLGA Rail 2 percent, OLGA Iris 0 percent; block: OLGA Link 30 percent, OLGA Rail 2 percent, OLGA Iris 0 percent; printed: OLGA Link 30 percent, OLGA Rail 12 percent, OLGA Iris 2 percent; slug: OLGA Link 48 percent, OLGA Rail 8 percent, OLGA Iris 0 percent; carton: OLGA Link 52 percent, OLGA Rail 8 percent, OLGA Iris 0 percent.">
</picture>
</p>

**How far to trust it:** Good for comparing kinds of parts, weak for the exact share, see above. Each bar comes from few parts, so look at the thin line before you compare two of them.

<details><summary>All numbers of the chart, with the 95 % range</summary>

| Part | Size, mm | Mass, g | Material | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---:|---|---|---|---|
| roller | 25 x 40 | 28 | plastic | 5 of 40 (5 to 26 %) | 0 of 40 (0 to 9 %) | 0 of 40 (0 to 9 %) |
| bar | 15 x 15 x 55 | 33 | metal | 5 of 40 (5 to 26 %) | 1 of 40 (0 to 13 %) | 0 of 40 (0 to 9 %) |
| rod | 18 x 62 | 43 | metal | 6 of 40 (7 to 29 %) | 0 of 40 (0 to 9 %) | 0 of 40 (0 to 9 %) |
| cube | 30 x 30 x 30 | 73 | metal | 6 of 40 (7 to 29 %) | 1 of 40 (0 to 13 %) | 1 of 40 (0 to 13 %) |
| tube | 32 x 25 x 62 | 27 | plastic | 7 of 40 (9 to 32 %) | 0 of 40 (0 to 9 %) | 0 of 40 (0 to 9 %) |
| ring | 42 x 34 x 26 | 98 | metal | 6 of 40 (7 to 29 %) | 1 of 40 (0 to 13 %) | 0 of 40 (0 to 9 %) |
| pin | 28 x 50 | 242 | metal | 9 of 40 (12 to 38 %) | 0 of 40 (0 to 9 %) | 0 of 40 (0 to 9 %) |
| bottle | 38 x 84 | 90 | plastic | 8 of 40 (10 to 35 %) | 1 of 40 (0 to 13 %) | 0 of 40 (0 to 9 %) |
| block | 50 x 25 x 20 | 68 | metal | 12 of 40 (18 to 45 %) | 1 of 40 (0 to 13 %) | 0 of 40 (0 to 9 %) |
| printed | 80 x 30 x 20 | 40 | plastic | 12 of 40 (18 to 45 %) | 5 of 40 (5 to 26 %) | 1 of 40 (0 to 13 %) |
| slug | 45 x 56 | 700 | metal | 19 of 40 (33 to 63 %) | 3 of 40 (3 to 20 %) | 0 of 40 (0 to 9 %) |
| carton | 55 x 42 x 25 | 20 | cardboard | 21 of 40 (37 to 67 %) | 3 of 40 (3 to 20 %) | 0 of 40 (0 to 9 %) |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 mixed parts, thrown into the container. Deep bin, 120 mm high |
| **Settings** | Seeds 420 to 459, the same for all hands. The place, size, mass and friction of the parts change with the seed<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [link/deep](../../dev/simulation/mujoco/results/link/deep), [rail/deep](../../dev/simulation/mujoco/results/rail/deep), [iris/deep](../../dev/simulation/mujoco/results/iris/deep) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from left_over.link=a473c00172ef:final left_over.rail=ee5a84d80f0d:final left_over.iris=6bfaa656ddec:final -->
## Why do parts stay behind?

State: **final.**

**For a builder:** With OLGA Link and OLGA Rail a wall of the container is part of the problem in 91 % of the cases. So a wider container, or parts that do not lie at the wall, help more than another grip. With OLGA Iris other parts are in the way in 84 % of the cases, often a wall as well. Its three fingers close from three sides. 21 of these parts stayed because the arm had hit something and the run ended there.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_left_over_dark.svg">
  <img src="img/picking_left_over_light.svg" width="520" alt="Two fingers: a wall is in the way of 91% of the parts that stay. Three fingers: other parts, 84%. The wall is in the way: 215 parts; A wall and also other parts: 177 parts; Other parts are in the way: 162 parts; A wall on one side, a part on the other: 50 parts; A grip fits, but no way in, or given up: 4 parts; Moved, but together with another part: 3 parts.">
</picture>
</p>

<p>
<img src="../../dev/simulation/mujoco/results/link/media/left_over.jpg" width="520" alt="OLGA Link, end of the run that left the most parts behind, simulated">
<br><sub>OLGA Link, end of the run that left the most parts behind, simulated</sub>
</p>

**How far to trust it:** The reason is the opinion of our robot program. It looks only at the end of a run. A smarter program can find grips that ours does not see, and the short trial above shows that.

<details><summary>All numbers of the chart, in parts</summary>

| Reason | low bin, Link | low bin, Rail | low bin, Iris |
|---|---:|---:|---:|
| The wall is in the way | 76 | 75 | 64 |
| A wall and also other parts | 1 | 2 | 174 |
| Other parts are in the way | 4 | 16 | 142 |
| A wall on one side, a part on the other | 17 | 23 | 10 |
| A grip fits, but no way in, or given up | 0 | 0 | 4 |
| Moved, but together with another part | 0 | 0 | 3 |
| All parts in the container | 480 | 480 | 480 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Every part that was not moved by its own grip. For parts that were left we took away the walls, then the other parts, and asked the program again if a grip fits |
| **Settings** | Seeds 420 to 459, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand, low bin only |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [iris/shallow](../../dev/simulation/mujoco/results/iris/shallow) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from grips.link=fa1ae4a419e3:final grips.rail=86c703289b30:final grips.iris=08fdfb1db56d:final -->
## How many grips fail, and why?

State: **final.**

**For a builder:** When the hand can close on a part, it nearly always holds it: OLGA Link 498 of 499 grips and OLGA Rail 380 of 380 grips. Less sure is OLGA Iris 85 of 108 grips. In 2 failed grips the arm hit something and stopped. Look at these runs before you let a real robot do it. A grip that worked is not always clean: the worst one let the part slide 4 mm in the hand (OLGA Rail, low bin, 55 mm high).

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_grips_dark.svg">
  <img src="img/picking_grips_light.svg" width="520" alt="With two flat fingers 1 of 879 grips failed, with three round ones 23 of 108. Low bin, 55 mm high, OLGA Link: 382 of 382 worked; Low bin, 55 mm high, OLGA Rail: 364 of 364 worked; Low bin, 55 mm high, OLGA Iris: 83 of 106 worked; Deep bin, 120 mm high, OLGA Link: 116 of 117 worked; Deep bin, 120 mm high, OLGA Rail: 16 of 16 worked; Deep bin, 120 mm high, OLGA Iris: 2 of 2 worked.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_failed_grips_dark.svg">
  <img src="img/picking_failed_grips_light.svg" width="520" alt="Most frequent fault: wrong width. wrong width: 13; stuck on the way up: 3; blocked on the way down: 2; arm stopped, hit something: 2; slipped out: 2; slipped out, fell outside: 1; slipped out, fell into the second bin: 1.">
</picture>
</p>

**How far to trust it:** The friction of the pads comes from a table, not from our pads. Dust, oil or soft cardboard make real grips worse. The simulated pads are hard. Real rubber holds a wider strip of the part, and that helps.

<details><summary>All numbers of the charts</summary>

| Container | Hand | Worked | Failed | Worked, 95 % range | Slide in the hand, middle | 95 of 100 below | Most | Faults |
|---|---|---:|---:|---|---|---|---|---|
| Low bin, 55 mm high | OLGA Link | 382 | 0 | 99 to 100 % | 0.19 mm | 0.52 mm | 2.8 mm |  |
| Low bin, 55 mm high | OLGA Rail | 364 | 0 | 99 to 100 % | 0.19 mm | 0.51 mm | 3.6 mm |  |
| Low bin, 55 mm high | OLGA Iris | 83 | 23 | 70 to 85 % | 0.2 mm | 1.39 mm | 2.8 mm | wrong width: 13, blocked on the way down: 2, stuck on the way up: 2, arm stopped, hit something: 2, slipped out: 2, slipped out, fell outside: 1, slipped out, fell into the second bin: 1 |
| Deep bin, 120 mm high | OLGA Link | 116 | 1 | 95 to 100 % | 0.23 mm | 0.77 mm | 1.5 mm | stuck on the way up: 1 |
| Deep bin, 120 mm high | OLGA Rail | 16 | 0 | 81 to 100 % | 0.24 mm | 0.72 mm | 0.7 mm |  |
| Deep bin, 120 mm high | OLGA Iris | 2 | 0 | 34 to 100 % | 0.21 mm | 0.27 mm | 0.3 mm |  |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Every try to grip a part, good and bad |
| **Settings** | Seeds 420 to 459, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [link/deep](../../dev/simulation/mujoco/results/link/deep), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [rail/deep](../../dev/simulation/mujoco/results/rail/deep), [iris/shallow](../../dev/simulation/mujoco/results/iris/shallow), [iris/deep](../../dev/simulation/mujoco/results/iris/deep) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from pick_time.link=fa1ae4a419e3:final pick_time.rail=86c703289b30:final pick_time.iris=08fdfb1db56d:final -->
## How long does one pick take?

State: **final.**

**For a builder:** In the low bin (55 mm high) the robot moves 5.1 parts per minute with OLGA Link, 4.7 with OLGA Rail and 1.4 with OLGA Iris. Pushing and failed tries are counted, the time for the camera is not.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_time_dark.svg">
  <img src="img/picking_time_light.svg" width="520" alt="One pick takes 5.0 to 6.1 s, middle value. Low bin, 55 mm high, OLGA Link: 6.1 s; Low bin, 55 mm high, OLGA Rail: 6.1 s; Low bin, 55 mm high, OLGA Iris: 5.6 s; Deep bin, 120 mm high, OLGA Link: 6.0 s; Deep bin, 120 mm high, OLGA Rail: 5.0 s; Deep bin, 120 mm high, OLGA Iris: 5.4 s.">
</picture>
</p>

**How far to trust it:** The arm speed is our own rule, half of what the robot can do. The time for taking a picture, finding the parts and choosing the next grip is not in it.

<details><summary>All numbers of the chart, and where the time of one run goes</summary>

| Container | Hand | 1 of 10 is faster | Middle | 9 of 10 are faster | Slowest | Parts per minute | Run: down | close | carry | open | push | other |
|---|---|---|---|---|---|---:|---|---|---|---|---|---|
| Low bin, 55 mm high | OLGA Link | 5.06 s | 6.11 s | 7.02 s | 8.1 s | 5.1 | 28 s | 4 s | 26 s | 3 s | 27 s | 25 s |
| Low bin, 55 mm high | OLGA Rail | 5.02 s | 6.06 s | 6.88 s | 8 s | 4.7 | 27 s | 3 s | 24 s | 3 s | 31 s | 29 s |
| Low bin, 55 mm high | OLGA Iris | 4.88 s | 5.63 s | 6.59 s | 7.6 s | 1.4 | 8 s | 1 s | 6 s | 1 s | 41 s | 34 s |
| Deep bin, 120 mm high | OLGA Link | 4.98 s | 6 s | 7.09 s | 8.2 s | 2.6 | 8 s | 1 s | 8 s | 1 s | 26 s | 23 s |
| Deep bin, 120 mm high | OLGA Rail | 4.65 s | 5.03 s | 6.02 s | 6.4 s | 3.3 | 1 s | 0 s | 1 s | 0 s | 2 s | 3 s |
| Deep bin, 120 mm high | OLGA Iris | 4.94 s | 5.44 s | 5.94 s | 6.1 s | 1.4 | 0 s | 0 s | 0 s | 0 s | 1 s | 1 s |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Time from the plan to the release, only picks that worked |
| **Settings** | Seeds 420 to 459, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [link/deep](../../dev/simulation/mujoco/results/link/deep), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [rail/deep](../../dev/simulation/mujoco/results/rail/deep), [iris/shallow](../../dev/simulation/mujoco/results/iris/shallow), [iris/deep](../../dev/simulation/mujoco/results/iris/deep) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from flange_load.link=e1b6fcadb904:final flange_load.rail=47e5903a5df5:final flange_load.iris=53fb2631777d:final -->
## Does the hand overload the robot flange?

State: **final.**

**For a builder:** Held level, OLGA Link may carry about 550 g, OLGA Rail 800 g and OLGA Iris 750 g. With more than that the robot flange is over its limit of 2.35 N m. In the good picks the load is over the limit for 1.24 s at most. The limit is made for a steady load, and nobody told us if the robot takes such knocks. In 2 grips the arm hit something and stopped. The highest load there was 11 N m.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_flange_still_dark.svg">
  <img src="img/picking_flange_still_light.svg" width="520" alt="OLGA Link and OLGA Iris with the heaviest part: over the limit. Limit 2.35 N m. OLGA Link alone 1.06 N m, with the heaviest part 2.93 N m; OLGA Rail alone 0.97 N m, with the heaviest part 2.30 N m; OLGA Iris alone 1.10 N m, with the heaviest part 2.36 N m.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_flange_knocks_dark.svg">
  <img src="img/picking_flange_knocks_light.svg" width="520" alt="111 of 987 picks go over the limit for a moment. The worst pick has 12.7 N m. Low bin, 55 mm high, OLGA Link: 32 of 382 over, highest 5.4 N m; Low bin, 55 mm high, OLGA Rail: 25 of 364 over, highest 4.6 N m; Low bin, 55 mm high, OLGA Iris: 37 of 106 over, highest 11.4 N m; Deep bin, 120 mm high, OLGA Link: 15 of 117 over, highest 12.7 N m; Deep bin, 120 mm high, OLGA Rail: 1 of 16 over, highest 3.5 N m; Deep bin, 120 mm high, OLGA Iris: 1 of 2 over, highest 7.4 N m.">
</picture>
</p>

**How far to trust it:** The load that is held still is only mass and distance, so it is quite sure. The knocks are less sure: the simulated arm is stiffer than a real one, so real knocks can be lower.

<details><summary>All numbers of the charts, bending in N m</summary>

| Container | Hand | Middle pick | 95 of 100 below | Worst pick | Picks over the limit | Longest time over it, good picks | Heaviest part, held level | Highest twist, limit |
|---|---|---:|---:|---:|---|---|---:|---|
| Low bin, 55 mm high | OLGA Link | 0.63 | 2.65 | 5.42 | 32 of 382 | 0.4 s | 2.81 | 0.90 of 1.77 |
| Low bin, 55 mm high | OLGA Rail | 0.37 | 2.53 | 4.62 | 25 of 364 | 0.04 s | 2.20 | 1.40 of 1.77 |
| Low bin, 55 mm high | OLGA Iris | 1.68 | 6.78 | 11.44 | 37 of 106 | 1.24 s | 2.36 | 1.31 of 1.77 |
| Deep bin, 120 mm high | OLGA Link | 0.77 | 3.72 | 12.66 | 15 of 117 | 0.52 s | 2.93 | 1.08 of 1.77 |
| Deep bin, 120 mm high | OLGA Rail | 0.48 | 1.74 | 3.48 | 1 of 16 | 0.12 s | 2.30 | 0.22 of 1.77 |
| Deep bin, 120 mm high | OLGA Iris | 4.44 | 7.14 | 7.44 | 1 of 2 | 0.04 s | 1.21 | 0.94 of 1.77 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Bending moment at the robot flange: held still with the heaviest part, and the highest value in every pick |
| **Settings** | Seeds 420 to 459, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [link/deep](../../dev/simulation/mujoco/results/link/deep), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [rail/deep](../../dev/simulation/mujoco/results/rail/deep), [iris/shallow](../../dev/simulation/mujoco/results/iris/shallow), [iris/deep](../../dev/simulation/mujoco/results/iris/deep) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from tray.rail=ac6226d1d011:final tray.iris=612f6896647a:final -->
## How well do the hands pick small parts from a tray?

State: **final.**

**For a builder:** The parts weigh 0.4 to 5.3 g and lie apart from each other. OLGA Rail moved 100 % of them and left no kind of part behind. OLGA Iris moved 74 % of them, and the worst were clip (38 %), chip (40 %) and plate (48 %). OLGA Iris found no free grip for 123 of 480 parts. The parts lie about 45 mm apart, and three fingers often need more room than that. The grips that failed were all on the clip and the LED. For such trays take two flat fingers. The robot must know the place of the parts exactly, for example from a tray with fixed places.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_tray_dark.svg">
  <img src="img/picking_tray_light.svg" width="520" alt="OLGA Rail moves 100%, OLGA Iris moves 74% of the small parts. clip: OLGA Rail 100 percent, OLGA Iris 38 percent; chip: OLGA Rail 100 percent, OLGA Iris 40 percent; plate: OLGA Rail 100 percent, OLGA Iris 48 percent; nut: OLGA Rail 100 percent, OLGA Iris 78 percent; key: OLGA Rail 100 percent, OLGA Iris 80 percent; pin3: OLGA Rail 100 percent, OLGA Iris 82 percent; dowel: OLGA Rail 100 percent, OLGA Iris 82 percent; spacer: OLGA Rail 100 percent, OLGA Iris 82 percent; led: OLGA Rail 100 percent, OLGA Iris 82 percent; magnet: OLGA Rail 100 percent, OLGA Iris 88 percent; cube8: OLGA Rail 100 percent, OLGA Iris 90 percent; bushing: OLGA Rail 100 percent, OLGA Iris 100 percent.">
</picture>
</p>

**How far to trust it:** An easy test: the program knows the place of each part exactly, and nothing lies in the way. An error of 1 mm of a real robot matters much more for a part of 3 mm than for a large one.

<details><summary>All numbers of the chart</summary>

| Part | OLGA Rail | OLGA Iris |
|---|---|---|
| nut | 40 of 40 | 31 of 40 |
| pin3 | 40 of 40 | 33 of 40 |
| dowel | 40 of 40 | 33 of 40 |
| spacer | 40 of 40 | 33 of 40 |
| key | 40 of 40 | 32 of 40 |
| chip | 40 of 40 | 16 of 40 |
| cube8 | 40 of 40 | 36 of 40 |
| bushing | 40 of 40 | 40 of 40 |
| led | 40 of 40 | 33 of 40 |
| clip | 40 of 40 | 15 of 40 |
| magnet | 40 of 40 | 35 of 40 |
| plate | 40 of 40 | 19 of 40 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 small parts that lie apart from each other on a flat tray |
| **Settings** | Seeds 420 to 459. Grip 10 or 15 N. The fingertips stay 0.8 mm above the tray. OLGA Link is not in this test, because its fingertips move down while they close. The hand always comes straight from above |
| **Number of runs** | 40 for each hand, with 12 parts each |
| **State** | OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo |
| **Raw data** | in [rail/tray](../../dev/simulation/mujoco/results/rail/tray), [iris/tray](../../dev/simulation/mujoco/results/iris/tray) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper rail`<br>`python dev/simulation/mujoco/run_all.py --gripper iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from long_fingers.link=e17360301359:short_trial long_fingers.rail=e17360301359:short_trial -->
## Do longer fingers pick more?

State: **short trial, a small sample with earlier parts.**

> **This is a short trial.** The sample is small, the parts are earlier ones, and the program was tuned on half of these piles.

**For a builder:** What the longer fingers change: OLGA Link, deep bin, 120 mm high: no clear difference; OLGA Rail, deep bin, 120 mm high: 1.6 parts more per run; OLGA Link, box 400 x 300 x 120 mm: no clear difference; OLGA Rail, box 400 x 300 x 120 mm: 1.1 parts more per run. The longer finger bends more, see [fingers](fingers.md).

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_long_fingers_dark.svg">
  <img src="img/picking_long_fingers_light.svg" width="520" alt="Fingers of 80 mm help only in some cases. Deep bin, 120 mm high, OLGA Link: +1.2 parts per run; Deep bin, 120 mm high, OLGA Rail: +1.6 parts per run; Box 400 x 300 x 120 mm, OLGA Link: +0.1 parts per run; Box 400 x 300 x 120 mm, OLGA Rail: +1.1 parts per run.">
</picture>
</p>

**How far to trust it:** A small sample. That the longer finger bends more is in the model as a simple rule.

<details><summary>All numbers of the chart</summary>

| Container | Hand | Moved with 62 mm | Moved with 80 mm | Parts per run, difference | 95 % range |
|---|---|---|---|---:|---|
| Deep bin, 120 mm high | OLGA Link | 131 of 192, 68 % | 150 of 192, 78 % | +1.2 | −0.1 to +2.6 |
| Deep bin, 120 mm high | OLGA Rail | 14 of 192, 7 % | 39 of 192, 20 % | +1.6 | +0.9 to +2.2 |
| Box 400 x 300 x 120 mm | OLGA Link | 372 of 384, 97 % | 374 of 384, 97 % | +0.1 | −0.1 to +0.4 |
| Box 400 x 300 x 120 mm | OLGA Rail | 332 of 384, 86 % | 350 of 384, 91 % | +1.1 | +0.6 to +1.8 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Hard fingers of 80 mm against hard fingers of 62 mm, on the same piles. The hand may lean |
| **Settings** | Seeds 400 to 415, the same piles for both sides of the comparison<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most |
| **Number of runs** | 16 for each line |
| **State** | OLGA Link: Short trial, a small sample with earlier parts. Seeds 400 to 415. The program was tuned on 400 to 407 and compared on 408 to 415 after that.<br>OLGA Rail: Short trial, a small sample with earlier parts. Seeds 400 to 415. The program was tuned on 400 to 407 and compared on 408 to 415 after that. |
| **Result of** | OLGA Link: 2026-12-25 and 2026-12-26<br>OLGA Rail: 2026-12-25 and 2026-12-26 |
| **Program** | The picking program that may lean the hand. It is a patch, [improved](../../dev/simulation/mujoco/improved/README.md), and not part of the main program |
| **Raw data** | [results/trial_leaning/summary.json](../../dev/simulation/mujoco/results/trial_leaning/summary.json), [results/trial_leaning/runs.csv](../../dev/simulation/mujoco/results/trial_leaning/runs.csv), [results/trial_leaning/summary.json](../../dev/simulation/mujoco/results/trial_leaning/summary.json), [results/trial_leaning/runs.csv](../../dev/simulation/mujoco/results/trial_leaning/runs.csv) |
| **Make it again** | Put in the patch as [improved](../../dev/simulation/mujoco/improved/README.md) says. Nobody has repeated the trial with it yet |

</details>

More: [the trial and its limits](../../dev/simulation/mujoco/results/trial_leaning/README.md).

<!-- made from hand_model_checks.link=45aa1f21c967:final hand_model_checks.rail=2172e374f6e4:final hand_model_checks.iris=2fccab2b0523:final -->
## Does the simulated hand behave like the calculated one?

State: **final.**

**For a builder:** 2 checks failed. Read them before you use the numbers above:

- **OLGA Link:** Holds 0.7 kg without power while it is shaken (part moves 1.6 mm at most at 0.5 g); Load on the robot with 0.7 kg, held level (2.49 of 2.35 N m).

**How far to trust it:** This compares two calculations of ours. It shows that both say the same, not that a real hand does it.

<details><summary>All checks</summary>

| Check | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Opens over the whole range | passed, -0.12 to 136.03 mm | passed, -0.09 to 139.13 mm | passed, 2.83 to 146.76 mm |
| Opening for each motor angle, with play and springs | passed, 1.94 mm off at most | passed, 0.854 mm off at most | passed, 1.26 mm off at most |
| Height of the fingertips | passed, 0.012 mm off at most | passed, 0 mm off at most | passed, 0 mm off at most |
| Pivots stay together | passed, gap of 0.0005 mm | passed, gap of 0 mm | passed, gap of 0 mm |
| Pads stay parallel | passed, 0.0017° | passed, 0° | passed, 0° |
| Same movement as motion.json | passed, 0.052 mm off | passed, 0.001 mm off | passed, 0.004 mm off |
| Less than one turn of the motor | passed, 261.8° | passed, 334.2° | passed, 288° |
| Force that the controller reaches | passed, 0.54 to 3.37 N off | passed, -0.13 to 4.12 N off | passed, -0.21 to 1.49 N off |
| Force for a given motor torque | passed, 1.13 % off | passed, 0.02 % off | passed, 1.18 % off |
| Feels every part | passed | passed | passed |
| Holds 0.7 kg without power while it is shaken | **FAILED**, part moves 1.6 mm at most at 0.5 g | passed, part moves 0.18 mm at most at 0.5 g | passed, part moves 0.02 mm at most at 0.25 g, as the robot does |
| Load on the robot with 0.7 kg, held level | **FAILED**, 2.49 of 2.35 N m | passed, 1.98 of 2.35 N m | passed, 2.11 of 2.35 N m |
| Contact shapes follow the CAD | passed, 2.58 mm too big at most | passed, 1.89 mm too big at most | passed, 1.92 mm too big at most |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Stroke, force, tilt and springs of the simulated hand, compared with the calculation in motion.json |
| **Settings** | Each check has its own limit, written down in the program |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [olga_checks.py](../../dev/simulation/mujoco/olga_checks.py) |
| **Raw data** | [results/link/checks.json](../../dev/simulation/mujoco/results/link/checks.json), [results/rail/checks.json](../../dev/simulation/mujoco/results/rail/checks.json), [results/iris/checks.json](../../dev/simulation/mujoco/results/iris/checks.json) |
| **Make it again** | `python dev/simulation/mujoco/olga_checks.py link`<br>`python dev/simulation/mujoco/olga_checks.py rail`<br>`python dev/simulation/mujoco/olga_checks.py iris` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from other_fingers.link=6865583d0b91:earlier_parts_and_program other_fingers.rail=34597498d475:earlier_parts_and_program -->
## Would other finger shapes pick more?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** 2 of 4 comparisons show more parts than chance alone can explain: OLGA Link with v2 and OLGA Rail with v1.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_other_fingers_dark.svg">
  <img src="img/picking_other_fingers_light.svg" width="520" alt="Older finger shapes against the finger of that time: OLGA Link, v1: +0.5 parts per run; OLGA Link, v2: +0.8 parts per run; OLGA Rail, v1: +0.8 parts per run; OLGA Rail, v2: +0.2 parts per run.">
</picture>
</p>

**How far to trust it:** Same limits as for the other picking runs.

<details><summary>All numbers of the chart</summary>

| Hand | Finger | Parts per run, difference | 95 % range |
|---|---|---:|---|
| OLGA Link | v1 | +0.45 | −0.3 to +1.2 |
| OLGA Link | v2 | +0.75 | +0.2 to +1.3 |
| OLGA Rail | v1 | +0.80 | +0.2 to +1.4 |
| OLGA Rail | v2 | +0.23 | −0.4 to +0.8 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Two older shapes of the hard finger on the same seeds as the finger of that time |
| **Settings** | Low bin. Seeds 360 to 399. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and finger |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Seeds 360 to 399, made with the finger and the hands of 25 December.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Seeds 360 to 399, made with the finger and the hands of 25 December. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [what_if.py](../../dev/simulation/mujoco/what_if.py) |
| **Raw data** | [results/link/what_if_fingers_v1_shallow.json](../../dev/simulation/mujoco/results/link/what_if_fingers_v1_shallow.json), [results/link/what_if_fingers_v2_shallow.json](../../dev/simulation/mujoco/results/link/what_if_fingers_v2_shallow.json), [results/rail/what_if_fingers_v1_shallow.json](../../dev/simulation/mujoco/results/rail/what_if_fingers_v1_shallow.json), [results/rail/what_if_fingers_v2_shallow.json](../../dev/simulation/mujoco/results/rail/what_if_fingers_v2_shallow.json) |
| **Make it again** | `python dev/simulation/mujoco/what_if.py --gripper link --fingers fingers_v2`<br>`python dev/simulation/mujoco/what_if.py --gripper rail --fingers fingers_v2` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- text 740be3c6ebde -->
