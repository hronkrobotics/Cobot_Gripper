<!-- written by python dev/tools/results.py, do not edit by hand -->
# Picking parts

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

Can the hand take parts out of a container? A simulated robot arm (CR3) with the hand picks mixed parts from one container and puts them into another one. Every run has a number, the seed. It decides how the parts fall.

There are two sets of numbers, and they cannot be compared with each other, because the piles are not the same:

| | Runs of 25 December | Short trial |
|---|---|---|
| Hands | earlier parts of both hands | the parts of 25 December, 13:34, also earlier ones |
| Picking program | comes straight from above | may also lean the hand by up to 35° |
| Runs | 40 for each hand and bin, seeds 360 to 399 | 16 for each line, seeds 400 to 415. The program was tuned on the first eight |
| Good for | how many parts to expect in the two bins, straight from above | whether leaning helps |

## Not run yet

- The full run with the final parts and the leaning hand: 40 fresh piles for each hand and container, seeds 420 to 459.
- The tray with the final parts of OLGA Rail.
- Any run with the camera on the hand, or with a cable along the arm.

Nothing was picked with a real hand.

| Question | State |
|---|---|
| [How many parts do the hands take out of a bin?](#how-many-parts-do-the-hands-take-out-of-a-bin) | earlier parts and program |
| [Does it help when the hand may lean?](#does-it-help-when-the-hand-may-lean) | short trial |
| [Which parts come out of the low bin?](#which-parts-come-out-of-the-low-bin) | earlier parts and program |
| [Which parts come out of the deep bin?](#which-parts-come-out-of-the-deep-bin) | earlier parts and program |
| [Why do parts stay behind?](#why-do-parts-stay-behind) | earlier parts and program |
| [How many grips fail, and why?](#how-many-grips-fail-and-why) | earlier parts and program |
| [How long does one pick take?](#how-long-does-one-pick-take) | earlier parts and program |
| [Does the hand overload the robot flange?](#does-the-hand-overload-the-robot-flange) | earlier parts and program |
| [How well does OLGA Rail pick small parts from a tray?](#how-well-does-olga-rail-pick-small-parts-from-a-tray) | earlier parts and program |
| [Do longer fingers pick more?](#do-longer-fingers-pick-more) | short trial |
| [Does the simulated hand behave like the calculated one?](#does-the-simulated-hand-behave-like-the-calculated-one) | older parts |
| [Would other finger shapes pick more?](#would-other-finger-shapes-pick-more) | earlier parts and program |

<!-- made from bins.link=80ddcbb33d47:earlier_parts_and_program bins.rail=6960fdc836a9:earlier_parts_and_program -->
## How many parts do the hands take out of a bin?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** OLGA Link took 78 % of the parts out of the best container (low bin, 55 mm high) and 25 % out of the worst one (deep bin, 120 mm high). OLGA Rail took 79 % of the parts out of the best container (low bin, 55 mm high) and 5 % out of the worst one (deep bin, 120 mm high). No container was empty at the end of every run. The best was OLGA Rail with the low bin, 55 mm high: empty in 6 of 40 runs. So plan for the parts that stay behind. The difference between the two hands is larger than chance here: deep bin, 120 mm high (OLGA Link is better). The hand of our first design, on the same seeds, still moves more parts here: low bin, 55 mm high.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_moved_dark.svg">
  <img src="img/picking_moved_light.svg" width="520" alt="Parts moved: OLGA Link 25 to 78%, OLGA Rail 5 to 79%. Low bin, 55 mm high: OLGA Link 78 percent, OLGA Rail 79 percent; Deep bin, 120 mm high: OLGA Link 25 percent, OLGA Rail 5 percent.">
</picture>
</p>

**How far to trust it:** Good for comparing hands, fingers and containers, weak for the exact share. The parts of the hands and the program are older than the hands of today. The program knows the place of every part exactly. A real camera makes errors, so a real robot will move fewer parts. The range in the chart shows only the luck of the seeds. It does not know errors of the model. The robot program was first made with the hand of the first design, and that can favor that hand.

<details><summary>All numbers of the chart</summary>

| Container | Hand | Parts moved | Share | 95 % range | Empty at the end | Pushes to free a part | Runs ended by an arm stop |
|---|---|---|---:|---|---|---:|---:|
| Low bin, 55 mm high | OLGA Link | 376 of 480 | 78.3 % | 73 to 83 % | 5 of 40 | 344 | 0 |
| Low bin, 55 mm high | OLGA Rail | 380 of 480 | 79.2 % | 74 to 84 % | 6 of 40 | 319 | 0 |
| Deep bin, 120 mm high | OLGA Link | 118 of 480 | 24.6 % | 20 to 29 % | 0 of 40 | 295 | 3 |
| Deep bin, 120 mm high | OLGA Rail | 23 of 480 | 4.8 % | 3 to 6 % | 0 of 40 | 23 | 0 |
| Low bin, 55 mm high | First design | 469 of 480 | 97.7 % | 96 to 99 % | 35 of 40 | 149 | 0 |
| Deep bin, 120 mm high | First design | 55 of 480 | 11.5 % | 8 to 15 % | 0 of 40 | 187 | 1 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 mixed parts in two bins: low bin, 55 mm high; deep bin, 120 mm high |
| **Settings** | Seeds 360 to 399, the same for both hands. The place, size, mass and friction of the parts change with the seed<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [link/deep](../../dev/simulation/mujoco/results/link/deep), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [rail/deep](../../dev/simulation/mujoco/results/rail/deep) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail` |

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

<!-- made from bin_shallow.link=dee017c4919a:earlier_parts_and_program bin_shallow.rail=d2ac02c2dd69:earlier_parts_and_program -->
## Which parts come out of the low bin?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** Many parts come out of this container, but not all of them. The hardest parts are bar (64 %), cube (65 %) and roller (68 %), the easiest is slug (99 %), as the mean of the hands shown.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_shallow_dark.svg">
  <img src="img/picking_shallow_light.svg" width="520" alt="Low bin, 55 mm high. OLGA Link moves 78%, OLGA Rail moves 79% of the parts. bar: OLGA Link 62 percent, OLGA Rail 65 percent; cube: OLGA Link 65 percent, OLGA Rail 65 percent; roller: OLGA Link 70 percent, OLGA Rail 65 percent; block: OLGA Link 68 percent, OLGA Rail 75 percent; bottle: OLGA Link 70 percent, OLGA Rail 78 percent; printed: OLGA Link 75 percent, OLGA Rail 82 percent; rod: OLGA Link 82 percent, OLGA Rail 80 percent; carton: OLGA Link 85 percent, OLGA Rail 78 percent; pin: OLGA Link 82 percent, OLGA Rail 88 percent; ring: OLGA Link 90 percent, OLGA Rail 88 percent; tube: OLGA Link 90 percent, OLGA Rail 90 percent; slug: OLGA Link 100 percent, OLGA Rail 98 percent.">
</picture>
</p>

**How far to trust it:** Good for comparing kinds of parts, weak for the exact share, see above. Each bar comes from few parts, so look at the thin line before you compare two of them.

<details><summary>All numbers of the chart, with the 95 % range</summary>

| Part | Size, mm | Mass, g | Material | OLGA Link | OLGA Rail |
|---|---|---:|---|---|---|
| bar | 15 x 15 x 55 | 33 | metal | 25 of 40 (47 to 76 %) | 26 of 40 (50 to 78 %) |
| cube | 30 x 30 x 30 | 73 | metal | 26 of 40 (50 to 78 %) | 26 of 40 (50 to 78 %) |
| roller | 25 x 40 | 28 | plastic | 28 of 40 (55 to 82 %) | 26 of 40 (50 to 78 %) |
| block | 50 x 25 x 20 | 68 | metal | 27 of 40 (52 to 80 %) | 30 of 40 (60 to 86 %) |
| bottle | 38 x 84 | 90 | plastic | 28 of 40 (55 to 82 %) | 31 of 40 (62 to 88 %) |
| printed | 80 x 30 x 20 | 40 | plastic | 30 of 40 (60 to 86 %) | 33 of 40 (68 to 91 %) |
| rod | 18 x 62 | 43 | metal | 33 of 40 (68 to 91 %) | 32 of 40 (65 to 90 %) |
| carton | 55 x 42 x 25 | 20 | cardboard | 34 of 40 (71 to 93 %) | 31 of 40 (62 to 88 %) |
| pin | 28 x 50 | 242 | metal | 33 of 40 (68 to 91 %) | 35 of 40 (74 to 95 %) |
| ring | 42 x 34 x 26 | 98 | metal | 36 of 40 (77 to 96 %) | 35 of 40 (74 to 95 %) |
| tube | 32 x 25 x 62 | 27 | plastic | 36 of 40 (77 to 96 %) | 36 of 40 (77 to 96 %) |
| slug | 45 x 56 | 700 | metal | 40 of 40 (91 to 100 %) | 39 of 40 (87 to 100 %) |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 mixed parts, thrown into the container. Low bin, 55 mm high |
| **Settings** | Seeds 360 to 399, the same for both hands. The place, size, mass and friction of the parts change with the seed<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | [link/shallow/summary.json](../../dev/simulation/mujoco/results/link/shallow/summary.json), [link/shallow/by_part.csv](../../dev/simulation/mujoco/results/link/shallow/by_part.csv), [link/shallow/inputs.json](../../dev/simulation/mujoco/results/link/shallow/inputs.json), [rail/shallow/summary.json](../../dev/simulation/mujoco/results/rail/shallow/summary.json), [rail/shallow/by_part.csv](../../dev/simulation/mujoco/results/rail/shallow/by_part.csv), [rail/shallow/inputs.json](../../dev/simulation/mujoco/results/rail/shallow/inputs.json) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from bin_deep.link=d15ca8e5a777:earlier_parts_and_program bin_deep.rail=81ab47457253:earlier_parts_and_program -->
## Which parts come out of the deep bin?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** This container does not work with these hands: most parts stay in it. The hardest parts are rod (9 %), block (10 %) and roller (10 %), the easiest is slug (26 %), as the mean of the hands shown.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_deep_dark.svg">
  <img src="img/picking_deep_light.svg" width="520" alt="Deep bin, 120 mm high. OLGA Link moves 25%, OLGA Rail moves 5% of the parts. rod: OLGA Link 18 percent, OLGA Rail 0 percent; block: OLGA Link 20 percent, OLGA Rail 0 percent; roller: OLGA Link 20 percent, OLGA Rail 0 percent; ring: OLGA Link 18 percent, OLGA Rail 2 percent; cube: OLGA Link 18 percent, OLGA Rail 5 percent; bar: OLGA Link 22 percent, OLGA Rail 2 percent; pin: OLGA Link 25 percent, OLGA Rail 2 percent; tube: OLGA Link 20 percent, OLGA Rail 10 percent; printed: OLGA Link 20 percent, OLGA Rail 12 percent; bottle: OLGA Link 35 percent, OLGA Rail 5 percent; carton: OLGA Link 35 percent, OLGA Rail 10 percent; slug: OLGA Link 45 percent, OLGA Rail 8 percent.">
</picture>
</p>

**How far to trust it:** Good for comparing kinds of parts, weak for the exact share, see above. Each bar comes from few parts, so look at the thin line before you compare two of them.

<details><summary>All numbers of the chart, with the 95 % range</summary>

| Part | Size, mm | Mass, g | Material | OLGA Link | OLGA Rail |
|---|---|---:|---|---|---|
| rod | 18 x 62 | 43 | metal | 7 of 40 (9 to 32 %) | 0 of 40 (0 to 9 %) |
| block | 50 x 25 x 20 | 68 | metal | 8 of 40 (10 to 35 %) | 0 of 40 (0 to 9 %) |
| roller | 25 x 40 | 28 | plastic | 8 of 40 (10 to 35 %) | 0 of 40 (0 to 9 %) |
| ring | 42 x 34 x 26 | 98 | metal | 7 of 40 (9 to 32 %) | 1 of 40 (0 to 13 %) |
| cube | 30 x 30 x 30 | 73 | metal | 7 of 40 (9 to 32 %) | 2 of 40 (1 to 17 %) |
| bar | 15 x 15 x 55 | 33 | metal | 9 of 40 (12 to 38 %) | 1 of 40 (0 to 13 %) |
| pin | 28 x 50 | 242 | metal | 10 of 40 (14 to 40 %) | 1 of 40 (0 to 13 %) |
| tube | 32 x 25 x 62 | 27 | plastic | 8 of 40 (10 to 35 %) | 4 of 40 (4 to 23 %) |
| printed | 80 x 30 x 20 | 40 | plastic | 8 of 40 (10 to 35 %) | 5 of 40 (5 to 26 %) |
| bottle | 38 x 84 | 90 | plastic | 14 of 40 (22 to 50 %) | 2 of 40 (1 to 17 %) |
| carton | 55 x 42 x 25 | 20 | cardboard | 14 of 40 (22 to 50 %) | 4 of 40 (4 to 23 %) |
| slug | 45 x 56 | 700 | metal | 18 of 40 (31 to 60 %) | 3 of 40 (3 to 20 %) |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 mixed parts, thrown into the container. Deep bin, 120 mm high |
| **Settings** | Seeds 360 to 399, the same for both hands. The place, size, mass and friction of the parts change with the seed<br>Friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | [link/deep/summary.json](../../dev/simulation/mujoco/results/link/deep/summary.json), [link/deep/by_part.csv](../../dev/simulation/mujoco/results/link/deep/by_part.csv), [link/deep/inputs.json](../../dev/simulation/mujoco/results/link/deep/inputs.json), [rail/deep/summary.json](../../dev/simulation/mujoco/results/rail/deep/summary.json), [rail/deep/by_part.csv](../../dev/simulation/mujoco/results/rail/deep/by_part.csv), [rail/deep/inputs.json](../../dev/simulation/mujoco/results/rail/deep/inputs.json) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from left_over.link=e4eb540e08ef:earlier_parts_and_program left_over.rail=f126aedb1b6c:earlier_parts_and_program -->
## Why do parts stay behind?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** In 89 % of the cases a wall of the container is part of the problem. So a wider container, or parts that do not lie at the wall, help more than another grip. No run ended because the arm hit something.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_left_over_dark.svg">
  <img src="img/picking_left_over_light.svg" width="520" alt="The wall is in the way: 57% of the parts that stay. The wall is in the way: 117 parts; A wall on one side, a part on the other: 53 parts; Other parts are in the way: 19 parts; A wall and also other parts: 12 parts; Moved, but together with another part: 2 parts; A grip fits, but no way in, or given up: 1 parts.">
</picture>
</p>

**How far to trust it:** The reason is the opinion of our robot program. It looks only at the end of a run. A smarter program can find grips that ours does not see, and the short trial above shows that.

<details><summary>All numbers of the chart, in parts</summary>

| Reason | low bin, Link | low bin, Rail |
|---|---:|---:|
| The wall is in the way | 60 | 57 |
| A wall on one side, a part on the other | 26 | 27 |
| Other parts are in the way | 9 | 10 |
| A wall and also other parts | 8 | 4 |
| Moved, but together with another part | 1 | 1 |
| A grip fits, but no way in, or given up | 0 | 1 |
| All parts in the container | 480 | 480 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Every part that was not moved by its own grip. For parts that were left we took away the walls, then the other parts, and asked the program again if a grip fits |
| **Settings** | Seeds 360 to 399, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand, low bin only |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | [link/shallow/summary.json](../../dev/simulation/mujoco/results/link/shallow/summary.json), [link/shallow/inputs.json](../../dev/simulation/mujoco/results/link/shallow/inputs.json), [link/shallow/failures.csv](../../dev/simulation/mujoco/results/link/shallow/failures.csv), [link/shallow/left_over.csv](../../dev/simulation/mujoco/results/link/shallow/left_over.csv), [rail/shallow/summary.json](../../dev/simulation/mujoco/results/rail/shallow/summary.json), [rail/shallow/inputs.json](../../dev/simulation/mujoco/results/rail/shallow/inputs.json), [rail/shallow/failures.csv](../../dev/simulation/mujoco/results/rail/shallow/failures.csv), [rail/shallow/left_over.csv](../../dev/simulation/mujoco/results/rail/shallow/left_over.csv) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from grips.link=152f4a7f6190:earlier_parts_and_program grips.rail=6fb033027ca2:earlier_parts_and_program -->
## How many grips fail, and why?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** When the hand can close on a part, it nearly always holds it: OLGA Link 494 of 500 grips and OLGA Rail 403 of 407 grips. In 3 failed grips the arm hit something and stopped. Look at these runs before you let a real robot do it. A grip that worked is not always clean: the worst one let the part slide 21 mm in the hand (OLGA Link, low bin, 55 mm high).

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_grips_dark.svg">
  <img src="img/picking_grips_light.svg" width="520" alt="10 of 907 grips failed. Low bin, 55 mm high, OLGA Link: 376 of 376 worked; Low bin, 55 mm high, OLGA Rail: 380 of 383 worked; Deep bin, 120 mm high, OLGA Link: 118 of 124 worked; Deep bin, 120 mm high, OLGA Rail: 23 of 24 worked.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_failed_grips_dark.svg">
  <img src="img/picking_failed_grips_light.svg" width="520" alt="Most frequent fault: arm stopped, hit something. arm stopped, hit something: 3; stuck on the way up: 2; slipped out: 2; wrong width: 1; blocked on the way down: 1; slipped out, fell into the second bin: 1.">
</picture>
</p>

**How far to trust it:** The friction of the pads comes from a table, not from our pads. Dust, oil or soft cardboard make real grips worse. The simulated pads are hard. Real rubber holds a wider strip of the part, and that helps.

<details><summary>All numbers of the charts</summary>

| Container | Hand | Worked | Failed | Worked, 95 % range | Slide in the hand, middle | 95 of 100 below | Most | Faults |
|---|---|---:|---:|---|---|---|---|---|
| Low bin, 55 mm high | OLGA Link | 376 | 0 | 99 to 100 % | 0.18 mm | 0.52 mm | 21.4 mm |  |
| Low bin, 55 mm high | OLGA Rail | 380 | 3 | 98 to 100 % | 0.17 mm | 0.57 mm | 9 mm | wrong width: 1, stuck on the way up: 1, slipped out: 1 |
| Deep bin, 120 mm high | OLGA Link | 118 | 6 | 90 to 98 % | 0.3 mm | 0.7 mm | 2.5 mm | arm stopped, hit something: 3, blocked on the way down: 1, stuck on the way up: 1, slipped out, fell into the second bin: 1 |
| Deep bin, 120 mm high | OLGA Rail | 23 | 1 | 80 to 99 % | 0.3 mm | 0.84 mm | 1.5 mm | slipped out: 1 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Every try to grip a part, good and bad |
| **Settings** | Seeds 360 to 399, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | [link/shallow/summary.json](../../dev/simulation/mujoco/results/link/shallow/summary.json), [link/shallow/inputs.json](../../dev/simulation/mujoco/results/link/shallow/inputs.json), [link/deep/summary.json](../../dev/simulation/mujoco/results/link/deep/summary.json), [link/deep/inputs.json](../../dev/simulation/mujoco/results/link/deep/inputs.json), [rail/shallow/summary.json](../../dev/simulation/mujoco/results/rail/shallow/summary.json), [rail/shallow/inputs.json](../../dev/simulation/mujoco/results/rail/shallow/inputs.json), [rail/deep/summary.json](../../dev/simulation/mujoco/results/rail/deep/summary.json), [rail/deep/inputs.json](../../dev/simulation/mujoco/results/rail/deep/inputs.json) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from pick_time.link=152f4a7f6190:earlier_parts_and_program pick_time.rail=6fb033027ca2:earlier_parts_and_program -->
## How long does one pick take?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** With pushing and failed tries the robot moves 2.7 to 5 parts per minute, without the time for the camera. Where pushing takes the largest share, it is 24 s of a run.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_time_dark.svg">
  <img src="img/picking_time_light.svg" width="520" alt="One pick takes 5.3 to 6.1 s, middle value. Low bin, 55 mm high, OLGA Link: 6.1 s; Low bin, 55 mm high, OLGA Rail: 6.0 s; Deep bin, 120 mm high, OLGA Link: 6.0 s; Deep bin, 120 mm high, OLGA Rail: 5.3 s.">
</picture>
</p>

**How far to trust it:** The arm speed is our own rule, half of what the robot can do. The time for taking a picture, finding the parts and choosing the next grip is not in it.

<details><summary>All numbers of the chart, and where the time of one run goes</summary>

| Container | Hand | 1 of 10 is faster | Middle | 9 of 10 are faster | Slowest | Parts per minute | Run: down | close | carry | open | push | other |
|---|---|---|---|---|---|---:|---|---|---|---|---|---|
| Low bin, 55 mm high | OLGA Link | 5.02 s | 6.1 s | 7.13 s | 8.2 s | 4.8 | 28 s | 4 s | 25 s | 3 s | 29 s | 28 s |
| Low bin, 55 mm high | OLGA Rail | 5.03 s | 5.95 s | 6.9 s | 8 s | 5.0 | 28 s | 4 s | 25 s | 3 s | 27 s | 27 s |
| Deep bin, 120 mm high | OLGA Link | 4.86 s | 5.98 s | 6.8 s | 8 s | 2.7 | 8 s | 1 s | 9 s | 1 s | 24 s | 23 s |
| Deep bin, 120 mm high | OLGA Rail | 4.78 s | 5.35 s | 6.26 s | 7.1 s | 4.0 | 1 s | 0 s | 2 s | 0 s | 2 s | 3 s |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Time from the plan to the release, only picks that worked |
| **Settings** | Seeds 360 to 399, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | [link/shallow/summary.json](../../dev/simulation/mujoco/results/link/shallow/summary.json), [link/shallow/inputs.json](../../dev/simulation/mujoco/results/link/shallow/inputs.json), [link/deep/summary.json](../../dev/simulation/mujoco/results/link/deep/summary.json), [link/deep/inputs.json](../../dev/simulation/mujoco/results/link/deep/inputs.json), [rail/shallow/summary.json](../../dev/simulation/mujoco/results/rail/shallow/summary.json), [rail/shallow/inputs.json](../../dev/simulation/mujoco/results/rail/shallow/inputs.json), [rail/deep/summary.json](../../dev/simulation/mujoco/results/rail/deep/summary.json), [rail/deep/inputs.json](../../dev/simulation/mujoco/results/rail/deep/inputs.json) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from flange_load.link=6bf6556cc41f:earlier_parts_and_program flange_load.rail=ca5be7d9788e:earlier_parts_and_program -->
## Does the hand overload the robot flange?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** Held level, OLGA Link may carry about 550 g before the robot flange is at its limit of 2.35 N m. Held level, OLGA Rail may carry about 800 g before the robot flange is at its limit of 2.35 N m. In the good picks the load is over the limit for 0.4 s at most. The limit is made for a steady load, and nobody told us if the robot takes such knocks. In 3 grips the arm hit something and stopped. The highest load there was 24 N m.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_flange_still_dark.svg">
  <img src="img/picking_flange_still_light.svg" width="520" alt="OLGA Link with the heaviest part: over the limit. Limit 2.35 N m. OLGA Link alone 1.04 N m, with the heaviest part 2.83 N m; OLGA Rail alone 0.97 N m, with the heaviest part 2.27 N m.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_flange_knocks_dark.svg">
  <img src="img/picking_flange_knocks_light.svg" width="520" alt="78 of 907 picks go over the limit for a moment. The worst pick has 24.2 N m. Low bin, 55 mm high, OLGA Link: 30 of 376 over, highest 6.3 N m; Low bin, 55 mm high, OLGA Rail: 31 of 383 over, highest 8.3 N m; Deep bin, 120 mm high, OLGA Link: 16 of 124 over, highest 24.2 N m; Deep bin, 120 mm high, OLGA Rail: 1 of 24 over, highest 4.7 N m.">
</picture>
</p>

**How far to trust it:** The load that is held still is only mass and distance, so it is quite sure. The knocks are less sure: the simulated arm is stiffer than a real one, so real knocks can be lower.

<details><summary>All numbers of the charts, bending in N m</summary>

| Container | Hand | Middle pick | 95 of 100 below | Worst pick | Picks over the limit | Longest time over it, good picks | Heaviest part, held level | Highest twist, limit |
|---|---|---:|---:|---:|---|---|---:|---|
| Low bin, 55 mm high | OLGA Link | 0.63 | 2.68 | 6.25 | 30 of 376 | 0.4 s | 2.76 | 0.49 of 1.77 |
| Low bin, 55 mm high | OLGA Rail | 0.34 | 2.82 | 8.34 | 31 of 383 | 0.4 s | 2.27 | 2.06 of 1.77 |
| Deep bin, 120 mm high | OLGA Link | 0.74 | 4.20 | 24.20 | 16 of 124 | 0.08 s | 2.83 | 0.80 of 1.77 |
| Deep bin, 120 mm high | OLGA Rail | 0.41 | 1.95 | 4.74 | 1 of 24 | 0 s | 2.25 | 0.43 of 1.77 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Bending moment at the robot flange: held still with the heaviest part, and the highest value in every pick |
| **Settings** | Seeds 360 to 399, the same runs as in the [first record](#how-many-parts-do-the-hands-take-out-of-a-bin), with the same settings. The hand always comes straight from above |
| **Number of runs** | 40 for each hand and each container |
| **State** | OLGA Link: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it.<br>OLGA Rail: Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | in [link/shallow](../../dev/simulation/mujoco/results/link/shallow), [link/deep](../../dev/simulation/mujoco/results/link/deep), [rail/shallow](../../dev/simulation/mujoco/results/rail/shallow), [rail/deep](../../dev/simulation/mujoco/results/rail/deep) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper link`<br>`python dev/simulation/mujoco/run_all.py --gripper rail` |

</details>

More: [the simulation, its rules and its limits](../../dev/simulation/mujoco/README.md).

<!-- made from tray=c58f1ecfb4f4:earlier_parts_and_program -->
## How well does OLGA Rail pick small parts from a tray?

State: **made with earlier parts and an earlier picking program.**

> **Made with earlier parts and an earlier picking program.** The numbers do not describe the hand of today exactly.

**For a builder:** Small parts of 0.4 to 5.3 g that lie apart from each other are easy for OLGA Rail: 100 % were moved. No kind of part was left behind. The robot must know the place of the parts exactly, for example from a tray with fixed places.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_tray_dark.svg">
  <img src="img/picking_tray_light.svg" width="520" alt="480 of 480 small parts were moved. nut 100 percent, pin3 100 percent, dowel 100 percent, spacer 100 percent, key 100 percent, chip 100 percent, cube8 100 percent, bushing 100 percent, led 100 percent, clip 100 percent, magnet 100 percent, plate 100 percent.">
</picture>
</p>

**How far to trust it:** An easy test: the program knows the place of each part exactly, and nothing lies in the way. An error of 1 mm of a real robot matters much more for a part of 3 mm than for a large one.

<details><summary>All numbers of the chart</summary>

| Part | Moved |
|---|---|
| nut | 40 of 40 |
| pin3 | 40 of 40 |
| dowel | 40 of 40 |
| spacer | 40 of 40 |
| key | 40 of 40 |
| chip | 40 of 40 |
| cube8 | 40 of 40 |
| bushing | 40 of 40 |
| led | 40 of 40 |
| clip | 40 of 40 |
| magnet | 40 of 40 |
| plate | 40 of 40 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 12 small parts that lie apart from each other on a flat tray |
| **Settings** | Seeds 360 to 399. Grip 10 or 15 N. The fingertips stay 0.8 mm above the tray. The hand always comes straight from above |
| **Number of runs** | 40, with 12 parts each |
| **State** | Made with earlier parts and an earlier picking program. Run of 25 December 2026, seeds 360 to 399. The hands and the picking program changed after it. |
| **Result of** | 2026-12-25 |
| **Program** | [run_all.py](../../dev/simulation/mujoco/run_all.py), physics by MuJoCo. The programs of today make new numbers, not these |
| **Raw data** | [summary.json](../../dev/simulation/mujoco/results/rail/tray/summary.json), [inputs.json](../../dev/simulation/mujoco/results/rail/tray/inputs.json), [runs.csv](../../dev/simulation/mujoco/results/rail/tray/runs.csv), [by_part.csv](../../dev/simulation/mujoco/results/rail/tray/by_part.csv) |
| **Make it again** | `python dev/simulation/mujoco/run_all.py --gripper rail` |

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

<!-- made from hand_model_checks.link=07a4ffc5ed7c:older_parts hand_model_checks.rail=beed6013fba5:older_parts -->
## Does the simulated hand behave like the calculated one?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** 2 checks failed. Read them before you use the numbers above:

- **OLGA Link:** Holds 0.7 kg without power, shaken with 0.5 g (part moves 1.99 mm at most); Load on the robot with 0.7 kg, held level (2.47 of 2.35 N m).

**How far to trust it:** This compares two calculations of ours. It shows that both say the same, not that a real hand does it.

<details><summary>All checks</summary>

| Check | OLGA Link | OLGA Rail |
|---|---|---|
| Opens over the whole range | passed, -0.12 to 136.08 mm | passed, -0.17 to 139.27 mm |
| Opening for each motor angle, with play and springs | passed, 1.888 mm off at most | passed, 0.709 mm off at most |
| Height of the fingertips | passed, 0.013 mm off at most | passed, 0 mm off at most |
| Pivots stay together | passed, gap of 0.0005 mm | passed, gap of 0 mm |
| Pads stay parallel | passed, 0.0017° | passed, 0° |
| Same movement as motion.json | passed, 0.052 mm off | passed, 0.001 mm off |
| Less than one turn of the motor | passed, 261.8° | passed, 334.2° |
| Force that the controller reaches | passed, 0.55 to 3.36 N off | passed, -0.09 to 3.89 N off |
| Force for a given motor torque | passed, 1.12 % off | passed, 0.02 % off |
| Feels every part | passed | passed |
| Holds 0.7 kg without power, shaken with 0.5 g | **FAILED**, part moves 1.99 mm at most | passed, part moves 0.09 mm at most |
| Load on the robot with 0.7 kg, held level | **FAILED**, 2.47 of 2.35 N m | passed, 1.98 of 2.35 N m |
| Contact shapes follow the CAD | passed, 1.67 mm too big at most | passed, 1.92 mm too big at most |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Stroke, force, tilt and springs of the simulated hand, compared with the calculation in motion.json |
| **Settings** | Each check has its own limit, written down in the program |
| **State** | OLGA Link: Made with older parts. The result is older than the last change of: parts of OLGA Link.<br>OLGA Rail: Made with older parts. The result is older than the last change of: parts of OLGA Rail. |
| **Result of** | OLGA Link: 2026-12-25<br>OLGA Rail: 2026-12-25 |
| **Program** | [olga_checks.py](../../dev/simulation/mujoco/olga_checks.py) |
| **Raw data** | [results/link/checks.json](../../dev/simulation/mujoco/results/link/checks.json), [results/rail/checks.json](../../dev/simulation/mujoco/results/rail/checks.json) |
| **Make it again** | `python dev/simulation/mujoco/olga_checks.py link`<br>`python dev/simulation/mujoco/olga_checks.py rail` |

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

<!-- text d3a861073acb -->
