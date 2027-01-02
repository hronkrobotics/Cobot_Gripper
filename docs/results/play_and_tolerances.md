<!-- written by python dev/tools/results.py, do not edit by hand -->
# Play and tolerances

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

No part has exactly the size of the drawing. A printed hole comes out smaller, a bearing is a little thinner. We built up to 200,000 hands in the computer, each one with other random errors, and counted how many miss what they need.

Every place in a hand is counted on its own. A real hand must get all of them right at the same time, so more hands need some work than one line alone says. For OLGA Iris we also counted [how many places one hand has](#does-olga-iris-go-together-when-no-size-is-exact).

| Question | State |
|---|---|
| [How much play does a fingertip have?](#how-much-play-does-a-fingertip-have) | final |
| [Can the teeth of OLGA Iris jam, and how much play is left?](#can-the-teeth-of-olga-iris-jam-and-how-much-play-is-left) | final |
| [Do the three fingers of OLGA Iris close together?](#do-the-three-fingers-of-olga-iris-close-together) | final |
| [Does OLGA Link go together when no size is exact?](#does-olga-link-go-together-when-no-size-is-exact) | older parts |
| [Does OLGA Rail go together when no size is exact?](#does-olga-rail-go-together-when-no-size-is-exact) | final |
| [Does OLGA Iris go together when no size is exact?](#does-olga-iris-go-together-when-no-size-is-exact) | final |
| [Do body, foot and robot plate fit?](#do-body-foot-and-robot-plate-fit) | older parts |
| [Can a shop make the parts within the drawing?](#can-a-shop-make-the-parts-within-the-drawing) | final |
| [Does every joint go together?](#does-every-joint-go-together) | older parts |

<!-- made from play.link=bed098a5bfca:final play.rail=70ec3ad0b490:final play.iris=fcc4de400ed0:final -->
## How much play does a fingertip have?

State: **final.**

**For a builder:** In normal work the springs press everything to one side, and a fingertip has little play: 0.05 mm on OLGA Link, 0.02 mm on OLGA Rail, 0.32 mm on OLGA Iris. OLGA Iris has more, because the lower bearing of each arm must slide in its printed seat. When you grip about as hard as the springs push, or pull a finger harder than that, the play of gear or cam appears: 0.53 mm on OLGA Link, 0.27 mm on OLGA Rail, 0.74 mm on OLGA Iris. So stay away from that force for exact work. For OLGA Link our two calculations do not agree: the short one gives 0.53 mm, the random hands give 0.40 mm in the middle. Plan with the larger one.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/play_dark.svg">
  <img src="img/play_light.svg" width="520" alt="While the springs press: OLGA Link 0.05 mm, OLGA Rail 0.02 mm, OLGA Iris 0.32 mm; Springs do not press: OLGA Link 0.53 mm, OLGA Rail 0.27 mm, OLGA Iris 0.74 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/play_range_dark.svg">
  <img src="img/play_range_light.svg" width="520" alt="Play without the springs in random hands. OLGA Link, closed: 0.21 to 0.52 mm, middle 0.36, goal 0.6 or less, <0.01 % outside; OLGA Link, 70 mm open: 0.20 to 0.49 mm, middle 0.34, goal 0.6 or less, <0.01 % outside; OLGA Link, 130 mm open: 0.23 to 0.57 mm, middle 0.40, goal 0.6 or less, 0.014 % outside; OLGA Rail, one shim: 0.08 to 0.51 mm, middle 0.29, goal 0.3 or less, 43 % outside; OLGA Iris, 80 mm open: 0.36 to 1.28 mm, middle 0.80, goal 0.6 or less, 91 % outside.">
</picture>
</p>

**How far to trust it:** The play inside the motor comes from its data sheet, the play of the bearings from their class. The gap of printed and milled parts is a guess until somebody has measured the first hand. The bend under load is not in it: see [how far a fingertip gives way](strength.md#how-far-does-a-fingertip-give-way).

<details><summary>All numbers of the charts</summary>

| Play of one fingertip | With the springs, mm | Without, mm |
|---|---:|---:|
| OLGA Link | 0.05 | 0.53 |
| OLGA Rail | 0.02 | 0.27 |
| OLGA Iris | 0.32 | 0.74 |

</details>

<details><summary>Random hands without the springs, OLGA Link</summary>

| Place | Middle, mm | Usual, 997 of 1000 | Worst case | Goal | Outside the goal |
|---|---:|---|---|---|---|
| OLGA Link, closed | 0.36 | 0.21 to 0.52 | 0.14 to 0.59 | 0.6 or less | <0.01 % |
| OLGA Link, 70 mm open | 0.34 | 0.20 to 0.49 | 0.12 to 0.57 | 0.6 or less | <0.01 % |
| OLGA Link, 130 mm open | 0.40 | 0.23 to 0.57 | 0.15 to 0.64 | 0.6 or less | 0.014 % |

</details>

<details><summary>Random hands without the springs, OLGA Rail</summary>

| Place | Middle, mm | Usual, 997 of 1000 | Worst case | Goal | Outside the goal |
|---|---:|---|---|---|---:|
| OLGA Rail, one shim | 0.29 | 0.08 to 0.51 | 0.05 to 0.97 | 0 to 0.3 | 43 % |

</details>

<details><summary>Random hands without the springs, OLGA Iris</summary>

| Place | Middle, mm | Usual, 997 of 1000 | Worst case | Goal | Outside the goal |
|---|---:|---|---|---|---:|
| OLGA Iris, 80 mm open | 0.80 | 0.36 to 1.28 | 0.10 to 2.38 | 0.6 or less | 91 % |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | One fingertip, pushed one way and pulled back, without bending anything |
| **Settings** | The bars: usual play of bearings, gear or cam and gearbox, added up. The ranges: random hands from the tolerance work |
| **Number of runs** | Random hands: 200,000 for OLGA Link and OLGA Iris, 60,000 for OLGA Rail |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [calc.py of OLGA Link](../../mechanical/link/calc.py), [of OLGA Rail](../../mechanical/rail/calc.py) and [of OLGA Iris](../../mechanical/iris/calc.py), [link_drive.py](../../mechanical/tolerances/link_drive.py), [rail_drive.py](../../mechanical/tolerances/rail_drive.py), [iris_drive.py](../../mechanical/tolerances/iris_drive.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json), [mechanical/iris/motion.json](../../mechanical/iris/motion.json)<br>Shared with another record: [link_drive.csv](../../mechanical/tolerances/results/link_drive.csv), [rail_drive.csv](../../mechanical/tolerances/results/rail_drive.csv), [iris_drive.csv](../../mechanical/tolerances/results/iris_drive.csv) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json`<br>`python mechanical/iris/calc.py --json`<br>`python mechanical/tolerances/link_drive.py`<br>`python mechanical/tolerances/rail_drive.py`<br>`python mechanical/tolerances/iris_drive.py` |

</details>

More: [test: play](../../dev/tests/protocols/3_play_and_stiffness.md).

<!-- made from iris_teeth=400c46550e6a:final -->
## Can the teeth of OLGA Iris jam, and how much play is left?

State: **final.**

**For a builder:** Before the four screws of the motor unit are tight, open the hand 20 mm on a string and let it close again, five times ([step 8](../../mechanical/iris/BUILD.md#step-8-springs)): then the gear finds the middle of the three sectors, and the teeth run free.

In the first drawings the teeth had 0.20 mm of play, and the motor unit was tightened where it happened to lie. In 10 of 100 hands they would have pressed on each other at one place. Centering the motor unit brings that to 5 of 100 hands, and 0.30 mm of play to 6 of 1000 hands. OLGA Iris has both now: fewer than 1 of 1000 hands. Print the test coupon first. Without it the teeth come out too thick, and 14 of 100 hands jam again.

The larger play costs nothing while the springs press, because they push every sector to one side of its teeth. A fingertip then moves by 0.31 mm in a typical hand (half of the hands are better, half are worse), and by 0.51 mm or less in 95 of 100. With the first drawings it was 0.41 and 0.67 mm. The glue around the big bearings ([step 1](../../mechanical/iris/BUILD.md#step-1-everything-that-melts-or-needs-glue)) brought a typical hand down to 0.22 mm. Then the small bearing under each sector got more air, so that it goes together without sandpaper more often, and that took 0.09 mm back. Only when something pulls a finger outward harder than its spring, teeth and gearbox add their play: 0.80 mm in a typical hand. That is more than our goal of 0.6 mm in 91 of 100 hands. In use it grows by 0.03 mm at most.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_teeth_dark.svg">
  <img src="img/iris_teeth_light.svg" width="520" alt="The teeth jam in fewer than 1 of 1000 hands, before it was 10 of 100. Hands in which the teeth press on each other at one place: First drawings, teeth with 0.20 mm of play: 10%; Motor unit put in the middle before it is tight: 5.2%; Teeth with 0.30 mm of play: 0.62%; Both, as OLGA Iris is now: 0.057%; The same, but without the test coupon: 14%.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_play_dark.svg">
  <img src="img/iris_play_light.svg" width="520" alt="While its spring presses, a fingertip has less play than our goal. 95 of 100 hands have less than: Spring presses, first drawings: 0.67 mm; Spring presses, as OLGA Iris is now: 0.51 mm; A pull that is stronger than the spring: 1.07 mm. Our goal is 0.6 mm.">
</picture>
</p>

**How far to trust it:** How thick a printed tooth comes out decides it, and for printed PET-CF there are few published errors. So try the sectors of your own printer on the gear. That three printed parts of one print job are alike is not counted for bearings and ribs, it would make the hand better.

<details><summary>One change after the other</summary>

| What is done | Hands with a place where the teeth jam | Play of a fingertip while its spring presses, half of the hands below, mm | 95 of 100 below, mm |
|---|---:|---:|---:|
| First drawings, play 0.20 | 10 % | 0.41 | 0.67 |
| Motor unit centered | 5.2 % | 0.41 | 0.67 |
| Play 0.30 | 0.62 % | 0.41 | 0.67 |
| Play 0.30 and motor unit centered | 0.26 % | 0.41 | 0.67 |
| The same, and the big bearings glued | 0.28 % | 0.22 | 0.40 |
| The same, and every arm pushed outward | 0.084 % | 0.22 | 0.40 |
| The same, and more air at the bearings: our pages today | 0.057 % | 0.31 | 0.51 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The steel gear in three printed sectors, over the whole stroke, and one fingertip, pushed and pulled lightly |
| **Settings** | Errors of printing, of bought parts and of metal parts, [each with its source](../../mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon. The parts are those of 2 January 2027 |
| **Number of runs** | 200,000 random hands |
| **State** | Final. After this run only the hexagon socket in the arm was turned by 30 degrees (2 January 2027). It does not enter this calculation. |
| **Result of** | 2027-01-02, check number of the parts `af865f23` |
| **Program** | [iris_drive.py](../../mechanical/tolerances/iris_drive.py) |
| **Raw data** | [iris_drive.csv](../../mechanical/tolerances/results/iris_drive.csv), [iris_drive_steps.csv](../../mechanical/tolerances/results/iris_drive_steps.csv) |
| **Make it again** | `python mechanical/tolerances/iris_drive.py` |

</details>

More: [the whole calculation](../../mechanical/tolerances/iris_drive.md).

<!-- made from iris_together=fcd024687f2a:final -->
## Do the three fingers of OLGA Iris close together?

State: **final.**

**For a builder:** Measure where OLGA Iris really holds a round bar and tell it to the robot, because the three fingers do not touch at exactly the same moment.

At 80 mm the last finger comes 0.4 mm after the first one in a typical hand (half of the hands are better, half are worse). In 8 of 100 hands it is more than our goal of 0.8 mm. A loose round part does not feel it: the fingers push it until all three touch, and then all three press with the same force. It only lies a little beside the axis of the hand, 0.3 mm in a typical hand and 0.6 mm or less in 95 of 100. The robot can learn this distance. But it changes a little with the size of the part, by 0.3 mm in a typical hand.

A part that cannot move, for example a tube in a clamp, gets three different forces. When 30 N per finger are asked for, the strongest finger of a typical hand presses with 40 N and the weakest with 19 N. So let the part or the robot give way while the hand closes.

Most of it comes from the play of the arms in their ribs, from the crown on its noses and from the place of the motor unit. To push every arm outward while you tighten it ([step 8](../../mechanical/iris/BUILD.md#step-8-springs)) helps a little, 8.5 of 100 hands miss the goal without it and 8.1 with it. A round gauge that stands in the middle of the crown would help much more: fewer than 1 of 1000 hands would miss it, and a part would lie 0.2 mm beside the axis. This gauge is a proposal. It is not in the drawings and not in the guide, and it has a weak point: only friction under one screw holds an arm in the place where the gauge put it, so a hard grip can move it again.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_last_dark.svg">
  <img src="img/iris_last_light.svg" width="520" alt="The last finger touches up to 0.95 mm after the first one. From the first to the last finger that touches. 95 of 100 hands stay below the bar. Gray: with a gauge, a proposal. Closed: 0.95 mm, with a gauge 0.35 mm; 80 mm open: 0.88 mm, with a gauge 0.38 mm; 150 mm open: 0.75 mm, with a gauge 0.66 mm. Our goal is 0.8 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_middle_dark.svg">
  <img src="img/iris_middle_light.svg" width="520" alt="A held round part lies up to 0.59 mm beside the axis. Distance from the axis of the hand. 95 of 100 hands stay below the bar. Gray: with a gauge, a proposal. Closed: 0.59 mm, with a gauge 0.32 mm; 80 mm open: 0.57 mm, with a gauge 0.34 mm; 150 mm open: 0.49 mm, with a gauge 0.45 mm. Our goal is 1 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_forces_dark.svg">
  <img src="img/iris_forces_light.svg" width="520" alt="A part that cannot move feels 40 N from one finger and 19 N from another. A part that can move gets 30 N from each of the three.">
</picture>
</p>

**How far to trust it:** The arms, the crown and the motor unit are counted anywhere inside their play. How a builder really sets them is not known. The bend of the arms comes from our strength calculation, the friction at the part is left out.

<details><summary>What moves the middle of a held part, 80 mm open. One group of errors at a time, 95 of 100 hands are below the number</summary>

| What is a little off | Now, mm | With a gauge, mm |
|---|---:|---:|
| Arms turned in the play of their ribs | 0.28 | 0.06 |
| Crown pushed or turned on its three noses | 0.26 | 0.20 |
| Motor unit off the middle | 0.25 | 0.17 |
| Fingers and sectors not straight | 0.22 | 0.07 |
| Places of the six bearing seats | 0.21 | 0.10 |
| Air in and around the bearings | 0.18 | 0.13 |
| Teeth of the three sectors not equal | 0.03 | 0.06 |

</details>

<details><summary>One change after the other, 80 mm open. Half of the hands are below the first number, 95 of 100 below the one in brackets</summary>

| What is done | Last finger behind the first, mm | Hands over 0.8 mm | Held part beside the axis, mm |
|---|---|---:|---|
| First drawings, play 0.20 | 0.42 (0.89) | 8.7 % | 0.28 (0.58) |
| Motor unit centered | 0.42 (0.88) | 8.1 % | 0.28 (0.58) |
| Play 0.30 | 0.42 (0.89) | 8.7 % | 0.28 (0.58) |
| Play 0.30 and motor unit centered | 0.42 (0.88) | 8.2 % | 0.28 (0.58) |
| The same, and the big bearings glued | 0.42 (0.88) | 8.5 % | 0.27 (0.57) |
| The same, and every arm pushed outward | 0.42 (0.87) | 8.1 % | 0.27 (0.56) |
| The same, and more air at the bearings: our pages today | 0.42 (0.88) | 8.4 % | 0.27 (0.57) |
| Our pages today, if the three arms come out of the printer alike | 0.38 (0.79) | 4.7 % | 0.24 (0.51) |
| Arms set with the gauge instead | 0.17 (0.38) | 0.042 % | 0.16 (0.34) |

</details>

<details><summary>The springs, wound more or less</summary>

| Wound in the closed hand | Each finger without power, closed | Hands below 5 N | Torque to wait at 150 mm | Hands above 1.10 N m, the most the motor can hold for hours | 99 of 100 hands can wait at |
|---|---|---:|---|---:|---|
| 80° | 4.9 N | 56 % | 1.02 N m | 1.2 % | 145 mm |
| 84° | 5.2 N | 38 % | 1.04 N m | 4.4 % | 145 mm |
| 88° | 5.6 N | 22 % | 1.06 N m | 12 % | 140 mm |
| 92° | 5.9 N | 10 % | 1.08 N m | 26 % | 140 mm |
| 96° | 6.3 N | 3.6 % | 1.10 N m | 46 % | 135 mm |

</details>

<details><summary>All questions of this calculation. Outside means outside the need</summary>

| What | Need, mm | Half of the hands are below | 90 of 100 hands | Outside with the first drawings | Outside now | Outside with a gauge, springs wound 88° |
|---|---|---:|---|---|---|---|
| Teeth, play at the tightest place of the whole stroke | 0 or more | 0.22 | 0.10 to 0.33 | 10 % | 0.06 % | 0.3 % |
| Play of a fingertip while its spring presses, 80 mm open | 0.6 or less | 0.31 | 0.14 to 0.51 | 12 % | 0.77 % | 0.77 % |
| Play of a fingertip without spring force, 80 mm open | 0.6 or less | 0.80 | 0.55 to 1.07 | 80 % | 91 % | 88 % |
| Middle of a held round part, distance from the axis of the hand, closed | 1 or less | 0.29 | 0.08 to 0.59 | 0.03 % | 0.02 % | <0.01 % |
| Middle of a held round part, distance from the axis of the hand, 80 mm open | 1 or less | 0.28 | 0.07 to 0.57 | 0.02 % | 0.01 % | <0.01 % |
| Middle of a held round part, distance from the axis of the hand, 150 mm open | 1 or less | 0.23 | 0.06 to 0.49 | <0.01 % | <0.01 % | <0.01 % |
| The same middle moves between closed and 150 mm | 0.5 or less | 0.28 | 0.08 to 0.59 | 14 % | 11 % | 3.4 % |
| Last finger behind the first one, part that cannot move, closed | 0.8 or less | 0.46 | 0.13 to 0.95 | 13 % | 12 % | 0.04 % |
| Last finger behind the first one, part that cannot move, 80 mm open | 0.8 or less | 0.42 | 0.11 to 0.88 | 8.8 % | 8.4 % | 0.04 % |
| Last finger behind the first one, part that cannot move, 150 mm open | 0.8 or less | 0.35 | 0.10 to 0.75 | 3.7 % | 3.3 % | 1.4 % |
| Strongest finger on a part that cannot move, 80 mm open, mean 30 N | no limit | 40.4 | 32.9 to 52.8 |  |  |  |
| Weakest finger on a part that cannot move, 80 mm open, mean 30 N | no limit | 19.1 | 13.2 to 27.1 |  |  |  |
| Opening when the first sector meets its rubber stop | 150 or more | 151.6 | 151.1 to 152.1 | 0.01 % | <0.01 % | 0.01 % |
| Highest fingertip above the lowest one, closed | 0.5 or less | 0.23 | 0.06 to 0.48 | 3.4 % | 3.8 % | 3.8 % |
| Force of each finger without power, closed | 5 or more N | 4.89 | 3.74 to 6.06 |  | 56 % | 22 % |
| Torque to keep the hand open at 150 mm | 1.1 or less N m | 1.02 | 0.96 to 1.08 |  | 1.2 % | 12 % |
| Spring, degrees left to its limit when the hand is fully open | 0 or more deg | 46.3 | 30.3 to 62.2 |  | <0.01 % | <0.01 % |
| Teeth, change of the play after the build (warm, damp, settled) | −0.04 or more | 0.02 | 0.01 to 0.03 |  | <0.01 % |  |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Three fingers that close on a round part, once on one that can move and once on one that cannot |
| **Settings** | Errors of printing, of bought parts and of metal parts, [each with its source](../../mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon. The parts are those of 2 January 2027 |
| **Number of runs** | 200,000 random hands |
| **State** | Final. After this run only the hexagon socket in the arm was turned by 30 degrees (2 January 2027). It does not enter this calculation. |
| **Result of** | 2027-01-02, check number of the parts `af865f23` |
| **Program** | [iris_drive.py](../../mechanical/tolerances/iris_drive.py) |
| **Raw data** | [iris_drive.csv](../../mechanical/tolerances/results/iris_drive.csv), [iris_drive_steps.csv](../../mechanical/tolerances/results/iris_drive_steps.csv), [iris_drive_shares.csv](../../mechanical/tolerances/results/iris_drive_shares.csv), [iris_drive_springs.csv](../../mechanical/tolerances/results/iris_drive_springs.csv) |
| **Make it again** | `python mechanical/tolerances/iris_drive.py` |

</details>

More: [the whole calculation](../../mechanical/tolerances/iris_drive.md).

<!-- made from link_fits=f1d597efc1cf:older_parts -->
## Does OLGA Link go together when no size is exact?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** After the steps of the build guide most places fit, but 3 of 14 still miss too often and need more work by hand. Without the new sizes and these steps the worst place was "End play of an outer arm": 93 % missed. Now it is 8.1 %.

- Bearing 688 goes into its seat: 18 % of the bearings still miss. What to do: try every bearing dry, sand until it drops in by its own weight.
- Pin 8 x 12 free of the front shell: 11 % of the arms still miss. What to do: [Step 4](../../mechanical/link/BUILD.md#step-4-pins-and-bearings-into-the-arms): measure the pins, 12.1 long or less. Longer pins: grind one end.
- End play of an outer arm: 8.1 % of the arms still miss. What to do: [Step 8](../../mechanical/link/BUILD.md#step-8-front-shell), dry: over 0.6 paper rings, under 0.1 sand the collars.

Tight, look at them on the bench: "Pin 8 x 12 free of the cam" (4.3 %), "Roller rolls and is not loose" (1 %) and "Rear pin free of the back shell" (0.58 %).

7 more places also need work. They are not in the chart, because the hand works without them. The worst:

- Wide open one fingertip can stand 1.77 mm higher than the other. That is normal, so grip thin parts with the hand nearly closed. 39 % of the hands miss our goal.
- With the long fingers the pads stand open by up to 1.41 mm at one end. Set them with foil too, see [step 9](../../mechanical/link/BUILD.md#step-9-fingers-first-check-by-hand). 27 % of the hands miss our goal.
- Fully open the hand measures 138.0 to 140.7 mm, not always the 139 mm that we want. Measure it in [step 9](../../mechanical/link/BUILD.md#step-9-fingers-first-check-by-hand) and tell the program your number. 20 % of the hands miss our goal.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/link_fits_dark.svg">
  <img src="img/link_fits_light.svg" width="520" alt="OLGA Link: 9 of 14 places missed too often, now 3. Bearing 688 goes into its seat: before 18%, now 18%; Pin 8 x 12 free of the front shell: before 42%, now 11%; End play of an outer arm: before 93%, now 8.1%; Pin 8 x 12 free of the cam: before 77%, now 4.3%; Roller rolls and is not loose: before 1%, now 1%; Rear pin free of the back shell: before 54%, now 0.58%; Lever plate free of the cam: before 12%, now 0.014%; Knuckles turn freely: before 8%, now <0.01%; Pin 5 x 10 free of the groove: before 88%, now <0.01%; Pads touch all along: before 16%, now <0.01%. 4 other places miss in less than 1 of 100.">
</picture>
</p>

**How far to trust it:** Good for finding the places that need care, weaker for the exact share. For printed PET-CF there are few published errors, so many limits are our own estimate. Print the test coupon and measure: your own numbers are better.

<details><summary>All numbers, and what the builder does. A number under "Now" counts only when this work is done</summary>

| What must fit | Need, mm | As first drawn | Now | Usual, 997 of 1000 | Worst case | Verdict | What the builder does |
|---|---|---:|---|---|---|---|---|
| Bearing 688 goes into its seat | 0.02 to 0.15 | 18 % | 18 % of the bearings | −0.03 to 0.18 | −0.05 to 0.21 | does not fit without fitting | Try every bearing dry, sand until it drops in by its own weight |
| Pin 8 x 12 free of the front shell | 0 or more | 42 % | 11 % of the arms | −0.33 to 0.81 | −0.88 to 1.36 | does not fit without fitting | [Step 4](../../mechanical/link/BUILD.md#step-4-pins-and-bearings-into-the-arms): measure the pins, 12.1 long or less. Longer pins: grind one end |
| End play of an outer arm | 0.1 to 0.6 | 93 % | 8.1 % of the arms | 0.01 to 0.80 | −0.53 to 1.43 | does not fit without fitting | [Step 8](../../mechanical/link/BUILD.md#step-8-front-shell), dry: over 0.6 paper rings, under 0.1 sand the collars |
| Pin 8 x 12 free of the cam | 0 or more | 77 % | 4.3 % of the arms | −0.20 to 0.75 | −1.08 to 1.57 | tight | [Step 4](../../mechanical/link/BUILD.md#step-4-pins-and-bearings-into-the-arms): measure the pins, 12.1 long or less |
| Roller rolls and is not loose | 0.01 to 0.12 | 1 % | 1 % of the arms | −0.01 to 0.10 | −0.12 to 0.12 | tight | Roll a bearing through both grooves of the metal cam. It sticks: send the cam back |
| Rear pin free of the back shell | 0 or more | 54 % | 0.58 % of the arms | −0.04 to 0.41 | −0.26 to 0.64 | tight | [Step 4](../../mechanical/link/BUILD.md#step-4-pins-and-bearings-into-the-arms): set the pins with the arm jig |
| Knuckles stand in the middle | −1 to 1 | 0.13 % | 0.13 % of the hands | −0.94 to 0.93 | −5.55 to 5.55 | fits in practice | [Step 7](../../mechanical/link/BUILD.md#step-7-lever-plates-with-rollers): half open, left and right may differ by 2 mm at most |
| Springs alone grip hard enough | 21.3 or more N | 0.068 % | 0.068 % of the hands | 21.52 to 29.07 | 18.80 to 32.13 | fits in practice | Test T01 measures it |
| Cam free of the board | 0.1 or more | 0.042 % | 0.042 % of the hands | 0.17 to 1.51 | −0.87 to 2.55 | fits in practice | Pass a 0.3 mm feeler between board and cam |
| Roller free of the groove floor | 0 or more | 2.6 % | 0.034 % of the arms | 0.04 to 0.88 | −0.93 to 1.99 | fits in practice | [Step 7](../../mechanical/link/BUILD.md#step-7-lever-plates-with-rollers): under 0.5 mm take one of the two shims off |
| Lever plate free of the cam | 0 or more | 12 % | 0.014 % of the arms | 0.11 to 1.04 | −0.99 to 1.98 | fits in practice | [Step 7](../../mechanical/link/BUILD.md#step-7-lever-plates-with-rollers): push each arm to the rear and measure with a feeler gauge |
| Knuckles turn freely | 0 or more | 8 % | <0.01 % of the hands | 0.07 to 0.54 | −0.31 to 1.07 | fits in practice | [Step 4](../../mechanical/link/BUILD.md#step-4-pins-and-bearings-into-the-arms): try each knuckle dry, with its shim |
| Pin 5 x 10 free of the groove | 0 or more | 88 % | <0.01 % of the arms | 0.17 to 1.17 | −1.14 to 2.33 | fits in practice | [Step 4](../../mechanical/link/BUILD.md#step-4-pins-and-bearings-into-the-arms): set it with the gauge, 4.6 mm out at the rear |
| Pads touch all along | −0.5 to 0.5 | 16 % | <0.01 % of the hands | −0.15 to 0.15 | −0.19 to 0.19 | fits, also at the worst case | [Step 9](../../mechanical/link/BUILD.md#step-9-fingers-first-check-by-hand): over 0.5 mm open at one end, lay foil under one end of the finger foot |

</details>

<details><summary>7 more places that need work</summary>

| Place | Need | Usual, 997 of 1000 | Miss | What it means |
|---|---|---|---:|---|
| Lean of one pad over its length | −0.5 to 0.5 | −0.82 to 0.83 | 6.4 % | One pad leans by −0.82 to 0.83 mm over its length, we want 0.5 at most. Foil under the finger foot sets it, see [step 9](../../mechanical/link/BUILD.md#step-9-fingers-first-check-by-hand). |
| Pads parallel, closed, long fingers of 80 mm | −0.5 to 0.5 | −1.42 to 1.41 | 27 % | With the long fingers the pads stand open by up to 1.41 mm at one end. Set them with foil too, see [step 9](../../mechanical/link/BUILD.md#step-9-fingers-first-check-by-hand). |
| Pads parallel, 140 mm open, set with foil while closed | −0.5 to 0.5 | −0.82 to 0.82 | 6.1 % | The foil is set with a closed hand. Wide open the pads can still stand 0.82 mm out of parallel. |
| Right fingertip higher than the left, 140 mm open | −0.5 to 0.5 | −1.71 to 1.77 | 39 % | Wide open one fingertip can stand 1.77 mm higher than the other. That is normal, so grip thin parts with the hand nearly closed. |
| Opening fully open | 139 to 142 | 138.0 to 140.7 | 20 % | Fully open the hand measures 138.0 to 140.7 mm, not always the 139 mm that we want. Measure it in [step 9](../../mechanical/link/BUILD.md#step-9-fingers-first-check-by-hand) and tell the program your number. |
| End play of an inner arm, with the change | 0.1 to 0.6 | −0.03 to 0.83 | 10 % | An inner arm can move −0.03 to 0.83 mm along its pin, we want 0.1 to 0.6. Use paper rings or sandpaper, see [step 8](../../mechanical/link/BUILD.md#step-8-front-shell). |
| Right knuckle minus left knuckle, as step 7 asks, 0 mm open | −1 to 1 | −1.87 to 1.87 | 12 % | The two knuckles can stand 1.87 mm apart from equal when the hand is closed. Up to 2 mm is fine, see [step 7](../../mechanical/link/BUILD.md#step-7-lever-plates-with-rollers). |

</details>

<details><summary>4 ways of building that we calculated but do not use</summary>

| Way | Need | Usual, 997 of 1000 | Miss |
|---|---|---|---:|
| Pads parallel, closed, all parts from ONE printer | −0.5 to 0.5 | −1.07 to 1.08 | 15 % |
| Pads parallel, 140 mm open | −0.5 to 0.5 | −1.23 to 1.23 | 21 % |
| Pads parallel, closed, arms glued without the jig | −0.5 to 0.5 | −1.14 to 1.13 | 19 % |
| Pads parallel, closed, no jig, inner and outer arm from different printers | −0.5 to 0.5 | −1.43 to 1.45 | 30 % |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | All sizes that add up to a gap, a play or a force |
| **Settings** | Errors of printing, of bought parts and of metal parts, [each with its source](../../mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon |
| **Number of runs** | Up to 200,000 random hands for each place, 60,000 where the arms move |
| **State** | Made with older parts. The result is older than the last change of: parts of OLGA Link. |
| **Result of** | 2026-12-26 |
| **Program** | [link_arms.py](../../mechanical/tolerances/link_arms.py), [link_drive.py](../../mechanical/tolerances/link_drive.py) |
| **Raw data** | [link_arms.csv](../../mechanical/tolerances/results/link_arms.csv), [link_drive.csv](../../mechanical/tolerances/results/link_drive.csv) |
| **Make it again** | `python mechanical/tolerances/link_arms.py`<br>`python mechanical/tolerances/link_drive.py` |

</details>

More: [all pages of this work](../../mechanical/tolerances/README.md).

<!-- made from rail_fits=91e16bd7c199:final -->
## Does OLGA Rail go together when no size is exact?

State: **final.**

**For a builder:** After the steps of the build guide most places fit, but 1 of 12 still misses too often and needs more work by hand. Without the new sizes and these steps the worst place was "Gear runs true": 49 % missed. Now it is 5.1 %.

- Gear runs true: 5.1 % of the hands still miss. What to do: [Step 4](../../mechanical/rail/BUILD.md#step-4-motor-unit): pointer on the teeth, 0.10 at most, best of three places. The limit was 0.05.

Tight, look at them on the bench: "Jaw slides, rail with preload" (4.7 %), "Teeth never press on each other" (4.2 %), "Opens 140 mm or more" (3 %), "Fingertips at the same height" (0.78 %), "Closed stop leaves room to grip" (0.37 %) and "Thick spring free of the gear" (0.34 %).

5 more places also need work. They are not in the chart, because the hand works without them. The worst:

- For a rail with preload the maker wants a seat flat within 0.013 mm, and a printed one bends by up to 0.09 mm. Take the light rail without preload. 96 % of the hands miss our goal.
- The printed seat of a rail bends by up to 0.09 mm, the maker of the rail wants 0.026 at most. Use ruler, sandpaper and foil, see [step 2](../../mechanical/rail/BUILD.md#step-2-rails). 78 % of the hands miss our goal.
- When the springs do not press, a fingertip has 0.08 to 0.51 mm of play, and we want 0.3 at most. See [the play of a fingertip](#how-much-play-does-a-fingertip-have). 43 % of the hands miss our goal.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rail_fits_dark.svg">
  <img src="img/rail_fits_light.svg" width="520" alt="OLGA Rail: 5 of 12 places missed too often, now 1. Gear runs true: before 49%, now 5.1%; Jaw slides, rail with preload: before 17%, now 4.7%; Teeth never press on each other: before 37%, now 4.2%; Opens 140 mm or more: before 45%, now 3%; Closed stop leaves room to grip: before 11%, now 0.37%. 7 other places miss in less than 1 of 100.">
</picture>
</p>

**How far to trust it:** Good for finding the places that need care, weaker for the exact share. For printed PET-CF there are few published errors, so many limits are our own estimate. Print the test coupon and measure: your own numbers are better.

<details><summary>All numbers, and what the builder does. A number under "Now" counts only when this work is done</summary>

| What must fit | Need, mm | As first drawn | Now | Usual, 997 of 1000 | Worst case | Verdict | What the builder does |
|---|---|---:|---|---|---|---|---|
| Gear runs true | 0 to 0.1 | 49 % | 5.1 % of the hands | 0.00 to 0.14 | 0.00 to 0.18 | does not fit without fitting | [Step 4](../../mechanical/rail/BUILD.md#step-4-motor-unit): pointer on the teeth, 0.10 at most, best of three places. The limit was 0.05 |
| Jaw slides, rail with preload | 7.9 or less N | 17 % | 4.7 % of the jaws | 2.67 to 10.40 | 2.10 to 38.86 | tight | Take the light rail without preload if you can choose |
| Teeth never press on each other | 0 or more | 37 % | 4.2 % of the hands | −0.10 to 0.38 | −0.72 to 0.87 | tight | [Step 9](../../mechanical/rail/BUILD.md#step-9-motor-unit-into-the-body): hold the motor plate half way, then tighten. Watch the first slow run |
| Opens 140 mm or more | 140 or more | 45 % | 3 % of the hands | 139.60 to 141.50 | 137.50 to 143.63 | tight | [Step 3](../../mechanical/rail/BUILD.md#step-3-jaws-with-rack-and-nose): push both racks toward the thin end of the jaw |
| Fingertips at the same height | −0.3 to 0.3 | 3.1 % | 0.78 % of the hands | −0.34 to 0.33 | −1.18 to 1.18 | tight | Sand the top of the longer finger |
| Closed stop leaves room to grip | 0.34 or more | 11 % | 0.37 % of the hands | 0.30 to 1.16 | −0.87 to 2.17 | tight | [Step 6](../../mechanical/rail/BUILD.md#step-6-trial-without-springs): the closed pads must hold a strip of paper |
| Thick spring free of the gear | 0.1 or more | 0.34 % | 0.34 % of the hands | 0.06 to 0.80 | −0.71 to 1.56 | tight | [Step 2](../../mechanical/rail/BUILD.md#step-2-rails): push the rails toward the fingertips while you tighten |
| Teeth have play, one shim | 0 or more | 0.21 % | 0.21 % of the meshes | −0.01 to 0.42 | −0.49 to 0.87 | fits in practice | [Step 6](../../mechanical/rail/BUILD.md#step-6-trial-without-springs): measure the free way, 0.10 to 0.50 is good, else change shims |
| Rail fits between the end walls | 0 or more | 0.42 % | 0.11 % of the rails | 0.02 to 1.08 | −0.65 to 1.27 | fits in practice | Measure the rail before you print: 150.5 at most, first hole 4.0 to 5.5 |
| Pads touch all along | −0.5 to 0.5 | 0.05 % | 0.011 % of the hands | −0.39 to 0.39 | −1.26 to 1.26 | fits in practice | Print one of the two fingers turned by 90 degrees on the plate |
| Jaw slides easily | 7.9 or less N | 0.69 % | <0.01 % of the jaws | 1.50 to 6.53 | 1.50 to 26.65 | fits in practice | [Step 2](../../mechanical/rail/BUILD.md#step-2-rails): ruler on the rail seat, sand and foil. [Step 6](../../mechanical/rail/BUILD.md#step-6-trial-without-springs): pull with a luggage scale |
| Block screws sit in their cones | 0 or more | 1.2 % | <0.01 % of the blocks | 0.03 to 0.18 | −0.14 to 0.20 | fits in practice | Look at the heads: 0.2 proud, all four the same |

</details>

<details><summary>5 more places that need work</summary>

| Place | Need | Usual, 997 of 1000 | Miss | What it means |
|---|---|---|---:|---|
| Rail seat flat enough for HIWIN, no preload | 0.026 or less | 0.00 to 0.09 | 78 % | The printed seat of a rail bends by up to 0.09 mm, the maker of the rail wants 0.026 at most. Use ruler, sandpaper and foil, see [step 2](../../mechanical/rail/BUILD.md#step-2-rails). |
| Rail seat flat enough for HIWIN, preload | 0.013 or less | 0.00 to 0.09 | 96 % | For a rail with preload the maker wants a seat flat within 0.013 mm, and a printed one bends by up to 0.09 mm. Take the light rail without preload. |
| Most loaded corner of a block, rail with preload | 50 or less % | 6.1 to 72.9 | 5.4 % | A bent seat loads the corner of a block with preload with up to 72.9 % of what we allow. Another reason for the light rail. |
| Distance of gear and rack, error of one side, one shim | −0.055 to 0.234 | −0.13 to 0.39 | 13 % | The distance of gear and rack is wrong by −0.13 to 0.39 mm. Measure the play and change shims, see [step 6](../../mechanical/rail/BUILD.md#step-6-trial-without-springs). |
| Free play at one fingertip, springs do not press, 1 shim | 0 to 0.3 | 0.08 to 0.51 | 43 % | When the springs do not press, a fingertip has 0.08 to 0.51 mm of play, and we want 0.3 at most. See [the play of a fingertip](#how-much-play-does-a-fingertip-have). |

</details>

<details><summary>2 ways of building that we calculated but do not use</summary>

| Way | Need | Usual, 997 of 1000 | Miss |
|---|---|---|---:|
| Tightest tooth over the whole stroke, 1 shim, motor plate tightened | 0 or more | −0.06 to 0.35 | 6.1 % |
| Gear runs out over one turn, pointer reading, hub not moved to the middle | 0 to 0.05 | 0.01 to 0.32 | 88 % |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | All sizes that add up to a gap, a play or a force |
| **Settings** | Errors of printing, of bought parts and of metal parts, [each with its source](../../mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon |
| **Number of runs** | 100,000 random hands for each place, 60,000 for the teeth |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [rail_guides.py](../../mechanical/tolerances/rail_guides.py), [rail_drive.py](../../mechanical/tolerances/rail_drive.py) |
| **Raw data** | [rail_guides.csv](../../mechanical/tolerances/results/rail_guides.csv), [rail_drive.csv](../../mechanical/tolerances/results/rail_drive.csv) |
| **Make it again** | `python mechanical/tolerances/rail_guides.py`<br>`python mechanical/tolerances/rail_drive.py` |

</details>

More: [all pages of this work](../../mechanical/tolerances/README.md).

<!-- made from iris_fits=7e255a9c03d6:final -->
## Does OLGA Iris go together when no size is exact?

State: **final.**

**For a builder:** Print the test coupon first and keep sandpaper and a file ready: after the coupon one place of a typical hand still needs some work, straight from the printer it is 14.

Of 100 hands 34 need no work at all. These places need it most often:

- Lower end of a sector too thick for its bearing: 35 of 100 hands. Sand it until the bearing slides on by hand.
- Seat in the body too small for its bearing: 16 of 100 hands. Scrape or sand the bore until the bearing drops in.
- Seat in the crown too small for its bearing: 15 of 100 hands. Scrape or sand the bore.
- Neck of an arm too thick for its bearing: 13 of 100 hands. Sand it until the bearing slides on by hand.
- Ribs of an arm too thick for the grooves: 9 of 100 hands. Scrape the sides of the ribs.

A better printer would not change much, because what is left differs from part to part. A size in the middle of its limits helps more, so five sizes of bearings and sleeves were changed on 2 January 2027. Before that a typical hand had 4 places to work on, and 1 of 100 hands had none. In return a fingertip has a little more play, [see above](#can-the-teeth-of-olga-iris-jam-and-how-much-play-is-left).

The steel core of each finger is glued into its arm ([step 1](../../mechanical/iris/BUILD.md#step-1-everything-that-melts-or-needs-glue)). The film of glue is 0.08 mm thick on each side in a typical arm.

The long chains are fine. Crown and body differ by 0.15 mm or less at the seam in 95 of 100 hands. The wave washer under each pivot gets 1.2 to 2.0 mm of height and always presses, and no steel core is too long for its pivot.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_work_dark.svg">
  <img src="img/iris_work_light.svg" width="520" alt="The test coupon takes the work by hand from 14 places to 1. A typical hand: Straight from the printer: 14 places; After the coupon, before five sizes were changed: 4 places; After the coupon, as OLGA Iris is now: 1 place.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/iris_fits_dark.svg">
  <img src="img/iris_fits_light.svg" width="520" alt="After the coupon five kinds of places still need work in many hands. Hands that need work there: Lower end of a sector too thick for its bearing: straight from the printer 93%, after the coupon 35%; Seat in the body too small for its bearing: straight from the printer 100%, after the coupon 16%; Seat in the crown too small for its bearing: straight from the printer 100%, after the coupon 15%; Neck of an arm too thick for its bearing: straight from the printer 85%, after the coupon 13%; Ribs of an arm too thick for the grooves: straight from the printer 97%, after the coupon 9.3%; Soft sleeve sits loose: straight from the printer 3.6%, after the coupon 3.6%; Crown does not go on its three noses: straight from the printer 77%, after the coupon 3%; Pocket of a pivot too small for its steel core: straight from the printer 81%, after the coupon 0.27%; Socket of an arm too small for the steel core of its finger: straight from the printer 56%, after the coupon 0.12%; The teeth jam at one place: straight from the printer 14%, after the coupon 0.057%.">
</picture>
</p>

**How far to trust it:** Good for finding the places that need care, weaker for the exact share. For printed PET-CF there are few published errors, so many limits are our own estimate. Print the test coupon and measure: your own numbers are better.

<details><summary>How often each place needs work, in percent of the hands</summary>

| What does not fit | Places in a hand | Straight from the printer | After the coupon | After the coupon, sizes before the change | What to do |
|---|---:|---:|---:|---:|---|
| Lower end of a sector too thick for its bearing | 3 | 93 % | 35 % | 76 % | sand it until the bearing slides on by hand |
| Seat in the body too small for its bearing | 3 | 100 % | 16 % | 40 % | scrape or sand the bore until the bearing drops in |
| Seat in the crown too small for its bearing | 3 | 100 % | 15 % | 38 % | scrape or sand the bore |
| Neck of an arm too thick for its bearing | 3 | 85 % | 13 % | 46 % | sand it until the bearing slides on by hand |
| Ribs of an arm too thick for the grooves | 3 | 97 % | 9.3 % | 9.3 % | scrape the sides of the ribs |
| Soft sleeve sits loose | 3 | 3.6 % | 3.6 % | 73 % | print it again with a smaller hole |
| Crown does not go on its three noses | 1 | 77 % | 3 % | 3 % | file the noses |
| The four M3 of the motor unit do not all find their inserts | 1 | 0.36 % | 0.36 % | 0.36 % | widen one hole of the plate to 3.8 |
| Pocket of a pivot too small for its steel core | 6 | 81 % | 0.27 % | 0.27 % | file the six flats, or warm the steel a little and press it in |
| Socket of an arm too small for the steel core of its finger | 3 | 56 % | 0.12 % | 0.12 % | file the six flats until the steel goes in by hand, with room for the glue |
| The teeth jam at one place | 1 | 14 % | 0.057 % | 0.084 % | find the tooth with a marker, file it |

</details>

<details><summary>The five sizes that were changed on 2 January 2027</summary>

| Size | Before, mm | Now, mm | Parts that went together before | And now |
|---|---:|---:|---:|---:|
| Seat of the big bearing in the crown | 37.10 | 37.12 | 85 % | 95 % |
| Seat of the small bearing in the body | 24.10 | 24.12 | 84 % | 94 % |
| Neck of an arm | 24.95 | 24.91 | 81 % | 96 % |
| Lower end of a sector | 14.98 | 14.94 | 63 % | 87 % |
| Hole of a soft sleeve, across flats | 9.8 | 9.6 | 65 % | 99 % |

</details>

<details><summary>All places of this calculation, for single parts. Outside means too tight or too loose</summary>

| What | Need, mm | Half of the hands are below | 90 of 100 hands | Outside straight from the printer | Outside after the coupon | The same before the change |
|---|---|---:|---|---|---|---:|
| Big bearing 6805 in the crown, gap for the glue | 0.02 to 0.15 | 0.08 | 0.02 to 0.16 | 97 % | 12 % | 17 % |
| Small bearing 6802 in the body, it has to slide | 0.02 to 0.2 | 0.08 | 0.02 to 0.15 | 97 % | 5.8 % | 16 % |
| Neck of the arm in the big bearing | 0 to 0.15 | 0.09 | 0.00 to 0.17 | 52 % | 14 % | 20 % |
| Lower end of the sector in the small bearing | 0 to 0.15 | 0.06 | −0.03 to 0.14 | 61 % | 16 % | 38 % |
| Steel core of a pivot in its hexagon pocket | 0 to 0.35 | 0.17 | 0.08 to 0.26 | 24 % | 0.09 % | 0.09 % |
| Steel core of a finger in the socket of its arm, gap for the glue | 0 to 0.5 | 0.17 | 0.08 to 0.26 | 24 % | 0.04 % | 0.04 % |
| Ribs of the arm in the grooves of the sector | 0.02 to 0.35 | 0.15 | 0.03 to 0.27 | 70 % | 3.4 % | 3.4 % |
| Soft sleeve on its steel core, stretched by | 0.05 to 0.6 | 0.29 | 0.12 to 0.47 | 1.4 % | 1.4 % | 35 % |
| Three noses of the crown in their holes, room that is left | 0 or more | 0.08 | 0.01 to 0.14 | 77 % | 3 % |  |
| Four M3 of the motor unit find their inserts, room that is left | 0 or more | 0.12 | 0.05 to 0.18 | 0.36 % | 0.36 % |  |
| Edge at the outside, crown beside the body | 0.3 or less | 0.07 | 0.03 to 0.15 | <0.01 % | <0.01 % |  |
| Height left for the wave washer | 0.4 to 3.3 | 1.57 | 1.35 to 1.79 |  | <0.01 % |  |
| Steel core in a pivot, air at its ends | 0 or more | 0.79 | 0.57 to 1.02 |  | <0.01 % |  |
| Air between an arm and the crown | 0.1 or more | 0.88 | 0.75 to 1.00 |  | <0.01 % |  |
| Air between a sector and the body | 0.1 or more | 0.57 | 0.41 to 0.74 |  | <0.01 % |  |
| M4 x 35 of the crown, length of thread in its insert | 4 or more | 5.90 | 5.55 to 6.25 |  | <0.01 % |  |
| M6 x 12 in a steel core, length of thread | 6 or more | 6.80 | 6.53 to 7.07 |  | <0.01 % |  |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Every place where a bearing, a steel core or a soft sleeve meets a print, and where two prints go into each other |
| **Settings** | Errors of printing, of bought parts and of metal parts, [each with its source](../../mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon. The parts are those of 2 January 2027 |
| **Number of runs** | 200,000 random hands |
| **State** | Final. After this run only the hexagon socket in the arm was turned by 30 degrees (2 January 2027). It does not enter this calculation. |
| **Result of** | 2027-01-02, check number of the parts `af865f23` |
| **Program** | [iris_fits.py](../../mechanical/tolerances/iris_fits.py) |
| **Raw data** | [iris_fits.csv](../../mechanical/tolerances/results/iris_fits.csv), [iris_fits_work.csv](../../mechanical/tolerances/results/iris_fits_work.csv), [iris_fits_hands.csv](../../mechanical/tolerances/results/iris_fits_hands.csv), [iris_fits_sizes.csv](../../mechanical/tolerances/results/iris_fits_sizes.csv) |
| **Make it again** | `python mechanical/tolerances/iris_fits.py` |

</details>

More: [the whole calculation](../../mechanical/tolerances/iris_fits.md), [all pages of this work](../../mechanical/tolerances/README.md).

<!-- made from both_fits=0b5ddaf3745f:older_parts -->
## Do body, foot and robot plate fit?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** After the steps of the build guide most places fit, but 2 of 9 still miss too often and need more work by hand. Without the new sizes and these steps the worst place was "Side screws meet their threads": 76 % missed. Now it is <0.01 %.

- Hand stands straight on the robot: 28 % of the hands still miss. What to do: measure the angle too, and again when the plate was off.
- Rail: four dowels go in: 7.5 % of the hands still miss. What to do: print both shells on one printer. Step 1: drill 3.0, the upper two rear holes 3.2.

Tight, look at them on the bench: "Foot strips do not stand out" (3.8 %) and "Link: tool point is in place" (0.85 %).

2 more places also need work. They are not in the chart, because the hand works without them. They are:

- From the parts alone the camera points up to 10.7 mm beside the fingertips. Calibrate it against the robot. 78 % of the hands miss our goal.
- The two shells of OLGA Link stand on ledges that differ by −0.23 to 0.23 mm in height. File the one that does not carry, see [step 1](../../mechanical/link/BUILD.md#step-1-get-the-back-shell-ready). 5.4 % of the hands miss our goal.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/both_fits_dark.svg">
  <img src="img/both_fits_light.svg" width="520" alt="Body and foot: 5 of 9 places missed too often, now 2. Hand stands straight on the robot: before 28%, now 28%; Rail: four dowels go in: before 31%, now 7.5%; Foot strips do not stand out: before 39%, now 3.8%; Side screws meet their threads: before 76%, now <0.01%; Link: USB-C plug fits through: before 6.6%, now <0.01%. 4 other places miss in less than 1 of 100.">
</picture>
</p>

**How far to trust it:** Good for finding the places that need care, weaker for the exact share. For printed PET-CF there are few published errors, so many limits are our own estimate. Print the test coupon and measure: your own numbers are better.

<details><summary>All numbers, and what the builder does. A number under "Now" counts only when this work is done</summary>

| What must fit | Need, mm | As first drawn | Now | Usual, 997 of 1000 | Worst case | Verdict | What the builder does |
|---|---|---:|---|---|---|---|---|
| Hand stands straight on the robot | −0.3 to 0.3° | 28 % | 28 % of the hands | −0.80 to 0.80 | −1.71 to 1.71 | does not fit without fitting | Measure the angle too, and again when the plate was off |
| Rail: four dowels go in | −0.05 or more | 31 % | 7.5 % of the hands | −0.12 to 0.07 | −0.36 to 0.15 | does not fit without fitting | Print both shells on one printer. Step 1: drill 3.0, the upper two rear holes 3.2 |
| Foot strips do not stand out | −0.35 to 0.05 | 39 % | 3.8 % of the strips | −0.27 to 0.13 | −0.43 to 0.29 | tight | Step 1: sand a strip that stands out before the camera bracket goes on |
| Link: tool point is in place | −1 to 1 | 0.85 % | 0.85 % of the hands | −1.14 to 1.15 | −2.14 to 2.14 | tight | Measure the tool point with the robot |
| UR20, UR30: depth of the M8 | 5 to 7 | 0.41 % | <0.01 % of the screws | 5.95 to 6.85 | 5.65 to 7.15 | fits in practice | 6.8 at most may stand out of the adapter |
| Metal rests on metal | 0 or more | 0.91 % | <0.01 % of the hands | 0.15 to 0.65 | −0.08 to 0.88 | fits in practice | Look for light under the skirt |
| Side screws meet their threads | −0.15 to 0.15 | 76 % | <0.01 % of the hands | −0.06 to 0.06 | −0.08 to 0.08 | fits, also at the worst case | Step 1: glue all strips with both shells closed on the robot plate |
| Link: USB-C plug fits through | 0 or more | 6.6 % | <0.01 % of the hands | 0.27 to 1.01 | 0.01 to 1.27 | fits, also at the worst case | Use a cable with a plug body of 11.5 x 6.5 or less |
| Rail: motor plate screws have air | 0.1 or more | 1.5 % | <0.01 % of the hands | 0.39 to 1.18 | 0.12 to 1.45 | fits, also at the worst case | Never leave the washers out |

</details>

<details><summary>2 more places that need work</summary>

| Place | Need | Usual, 997 of 1000 | Miss | What it means |
|---|---|---|---:|---|
| Ledges of front and back shell at one height, OLGA Link | −0.15 to 0.15 | −0.23 to 0.23 | 5.4 % | The two shells of OLGA Link stand on ledges that differ by −0.23 to 0.23 mm in height. File the one that does not carry, see [step 1](../../mechanical/link/BUILD.md#step-1-get-the-back-shell-ready). |
| Camera aim at the fingertips, from the parts alone | −1 to 1 | −10.7 to 10.7 | 78 % | From the parts alone the camera points up to 10.7 mm beside the fingertips. Calibrate it against the robot. |

</details>

<details><summary>3 ways of building that we calculated but do not use</summary>

| Way | Need | Usual, 997 of 1000 | Miss |
|---|---|---|---:|
| Screw hole of the strip above the thread, strips glued WITHOUT the plate as gauge | 0 to 0.3 | −0.14 to 0.35 | 13 % |
| Four dowels go into both shells, OLGA Rail (upper rear holes 3.2, not drilled) | −0.05 or more | −0.15 to 0.05 | 16 % |
| Four dowels go into both shells, OLGA Rail (one printer, as drawn) | −0.05 or more | −0.11 to 0.04 | 16 % |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The bodies of OLGA Link and OLGA Rail, the foot and the robot plate |
| **Settings** | Errors of printing, of bought parts and of metal parts, [each with its source](../../mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon |
| **Number of runs** | Up to 100,000 random hands for each place |
| **State** | Made with older parts. Changed after the run: parts of OLGA Link, parts of OLGA Rail. |
| **Result of** | 2026-12-25 |
| **Program** | [body_foot.py](../../mechanical/tolerances/body_foot.py) |
| **Raw data** | [body_foot.csv](../../mechanical/tolerances/results/body_foot.csv) |
| **Make it again** | `python mechanical/tolerances/body_foot.py` |

</details>

More: [all pages of this work](../../mechanical/tolerances/README.md).

<!-- made from made_parts=236064e9caa7:final -->
## Can a shop make the parts within the drawing?

State: **final.**

**For a builder:** Print the test coupon first, and try each of these 14 sizes before you glue or screw. The others come out right in 95 of 100 parts or more.

- Rail: thickness of the rack gauge, a tool: 71 % miss, on a printer that was tuned.
- Rail: flat seat of a rail: 59 % miss, after sanding, with foil under it.
- Link: seat of bearing 688 in a shell: 18 % miss, after the test coupon.
- Link: seat of bearing 695 in an arm: 16 % miss, after the test coupon.
- Iris: lower end of a sector in its bearing: 16 % miss, after the coupon, with the new size.
- Link: slot for the key of the finger: 16 % miss, after the test coupon.
- Iris: neck of an arm in its bearing: 14 % miss, after the coupon, with the new size.
- Iris: seat of the big bearing in the crown: 12 % miss, after the coupon, with the new size.
- Link: hole for the 8 mm pins: 12 % miss, drilled with 8.0.
- Link: depth of the sleeve pocket: 11 % miss, after the test coupon.
- Link: holes for the 5 mm pins: 7.8 % miss, drilled with 5.0.
- Shared: foot strip does not stand out: 7.1 % miss, with the deeper pocket.
- Shared: key of the finger in the jaw: 6.9 % miss, after the test coupon.
- Iris: seat of the small bearing in the body: 5.6 % miss, after the coupon, with the new size.

Send the drawing with every metal part, not the 3D file alone. Without the mark on the drawing up to 13 % of the parts miss (Hub: three countersunk holes 2.8 on circle 27, place), with it 0.16 %.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/made_parts_dark.svg">
  <img src="img/made_parts_light.svg" width="520" alt="81 of 95 sizes come out right, 14 need work by hand. The worst ones, share of parts that miss: Rail: thickness of the rack gauge, a tool: 71%; Rail: flat seat of a rail: 59%; Link: seat of bearing 688 in a shell: 18%; Link: seat of bearing 695 in an arm: 16%; Iris: lower end of a sector in its bearing: 16%; Link: slot for the key of the finger: 16%; Iris: neck of an arm in its bearing: 14%; Iris: seat of the big bearing in the crown: 12%; Link: hole for the 8 mm pins: 12%; Link: depth of the sleeve pocket: 11%; Link: holes for the 5 mm pins: 7.8%; Shared: foot strip does not stand out: 7.1%; Shared: key of the finger in the jaw: 6.9%; Iris: seat of the small bearing in the body: 5.6%.">
</picture>
</p>

**How far to trust it:** The errors of milled and cut parts are the ones that the shop publishes. For printed PET-CF there are few published errors, so many limits are our own estimate. Your printer decides.

<details><summary>All 95 sizes</summary>

| Hand | Part and size | Need, mm | First | Miss | At the end | Miss | Pieces in a hand | Hands with one that misses |
|---|---|---|---|---|---|---|---:|---|
| Rail | Rack Gauge (tool): thickness | 2.92 to 2.98 | as printed | 71 % | as printed, tuned | 71 % | 1 | 71 % |
| Rail | Front and Back Shell: flatness of the rail seat | 0.035 or less | as printed | 94 % | sanded, foil under it | 59 % | 2 | 83 % |
| Link | Front and Back Shell: seat of the 688 bearing | 0.02 to 0.15 | as printed | 99 % | after coupon | 18 % | 8 | 79 % |
| Link | Inner and Outer Arm: seat of the 695 bearing | 0.02 to 0.2 | as printed | 35 % | after coupon | 16 % | 8 | 76 % |
| Iris | Sector: lower end in the 6802 bearing | 0 to 0.15 | as printed | 74 % | after the change: lower end 14.94 | 16 % | 3 | 41 % |
| Link | Knuckle Seat: slot for the key of the finger | 0 to 0.2 | as printed | 79 % | after coupon | 16 % | 2 | 29 % |
| Iris | Arm: neck in the 6805 bearing | 0 to 0.15 | as printed | 64 % | after the change: neck 24.91 | 14 % | 3 | 37 % |
| Iris | Crown: seat of the 6805 bearing | 0.02 to 0.15 | as printed | 99 % | after the change: seat 37.12 | 12 % | 3 | 33 % |
| Link | Inner and Outer Arm: hole for the 8 mm pins | 0.02 to 0.15 | not drilled | 54 % | drilled with 8.0 | 12 % | 6 | 54 % |
| Link | Inner Arm: depth of the sleeve pocket | -0.05 to 0.4 | as printed | 5.9 % | after coupon | 11 % | 6 | 52 % |
| Link | Knuckle Seat: holes for the 5 mm pins | 0.01 to 0.15 | not drilled | 100 % | drilled with 5.0 | 7.8 % | 4 | 28 % |
| shared | Shells: Foot Strip, how much it stands out | -0.4 to 0 | as printed | 34 % | after the change: pocket 3.15 deep (body_foot.md also makes it 0.1 longer) | 7.1 % | 1 | 7.1 % |
| shared | Hard Finger 62: key in the milled groove of the Jaw (Rail) | 0 to 0.25 | as printed | 20 % | after coupon | 6.9 % | 2 | 13 % |
| Iris | Body: seat of the 6802 bearing | 0.02 to 0.2 | as printed | 99 % | after the change: seat 24.12 | 5.6 % | 3 | 16 % |
| Link | Pin Gauge (tool): notch 0.30 | 0.2 to 0.4 | as printed | 42 % | after coupon | 4.5 % | 1 | 4.5 % |
| Link | Rear Door: lug, hole for the M3 insert | 0.5 to 0.9 | as printed | 20 % | after the change: hole 4.1, like the Nose of OLGA Rail | 3.9 % | 2 | 7.6 % |
| Link | Motor Plate: three countersunk M2.5 on circle 47.5 | 0.1 or less | as cut | 3.5 % | as cut, tightened in turns | 3.5 % | 1 | 3.5 % |
| Rail | Motor Plate: three countersunk M2.5 on circle 47.5 | 0.1 or less | as cut | 3.5 % | as cut, tightened in turns | 3.5 % | 1 | 3.5 % |
| Iris | Motor Plate: three countersunk M2.5 on circle 47.5 | 0.1 or less | as cut | 3.5 % | as cut, tightened in turns | 3.5 % | 1 | 3.5 % |
| Iris | Arm: ribs in the grooves of the sector | 0.02 to 0.35 | as printed | 70 % | after coupon | 3.5 % | 3 | 10 % |
| Link | Cam Trial (tool): boss in the motor recess 15.0 | 0 to 0.25 | as printed | 45 % | after coupon | 3.1 % | 1 | 3.1 % |
| Rail | Nose: holes for the two inserts | 0.4 to 0.9 | as printed | 2.8 % | after coupon | 2.8 % | 4 | 11 % |
| Rail | Front and Back Shell: depth of the holes for the rail inserts | 0 to 0.35 | as printed | 2.7 % | after coupon | 2.7 % | 16 | 36 % |
| Iris | Finger Sleeve: hexagon hole on the steel core, stretched by | 0.05 to 0.6 | as printed | 35 % | after the change: hole 9.6 across flats | 1.3 % | 3 | 4 % |
| Rail | Front and Back Shell: holes for the dowels 3 m6 | -0.08 to 0.12 | not drilled | 100 % | drilled with 3.0 | 1.3 % | 8 | 9.7 % |
| Link | Inner Arm: six-sided pocket for the M4 sleeve | 0 to 0.5 | as printed | 42 % | after the change: pocket 7.35 across flats | 1.1 % | 6 | 6.3 % |
| Link | Arm Jig (tool): depth of the holes for the rear pins | 5.7 to 6 | as printed | 0.59 % | after coupon | 0.59 % | 1 | 0.59 % |
| Link | Front Shell: shoulder post in the ribs of its socket | -0.35 to 0.03 | as printed | 46 % | after coupon | 0.5 % | 2 | 1 % |
| Link | Motor Plate: three countersunk M3 over the inserts of the Back Shell | 0.2 or less | as printed | 0.7 % | after coupon | 0.31 % | 1 | 0.31 % |
| shared | TPU Pad 62: ribs in the grooves of the finger | -0.1 to 0.55 | as printed | 6.1 % | after coupon | 0.3 % | 4 | 1.2 % |
| Rail | Stop Closed: thickness | 1.85 to 2.15 | as printed | 0.3 % | after coupon | 0.3 % | 1 | 0.3 % |
| Rail | Hub: boss in the motor recess | 0.01 to 0.12 | recess not measured | 42 % | recess measured | 0.29 % | 1 | 0.29 % |
| Iris | Hub: boss in the motor recess | 0.01 to 0.12 | recess not measured | 42 % | recess measured | 0.29 % | 1 | 0.29 % |
| shared | Centring Ring: outside, in the robot recess 31.5 H7 | 0 to 0.35 | as printed | 21 % | after coupon | 0.24 % | 1 | 0.24 % |
| Link | Knuckle Seat: height, between the bearings of an arm tip | 0.02 to 0.6 | as printed | 64 % | after the change: height 26.4 = 132 full layers | 0.21 % | 4 | 0.83 % |
| Link | Cam Disc: three countersunk holes 2.8 on circle 27, place | 0.1 or less | as drawn today | 9.8 % | with the mark proposed | 0.16 % | 1 | 0.16 % |
| Rail | Hub: three countersunk holes 2.8 on circle 27, place | 0.1 or less | as drawn today | 13 % | with the mark proposed | 0.16 % | 1 | 0.16 % |
| Iris | Hub: three countersunk holes 2.8 on circle 27, place | 0.1 or less | as drawn | 0.16 % | as drawn | 0.16 % | 1 | 0.16 % |
| shared | Centring Ring 80 (UR20, UR30): outside, in the robot recess 50 | 0 to 0.4 | as printed | 14 % | after coupon | 0.13 % | 1 | 0.13 % |
| Rail | Front and Back Shell: holes for the M2 screws of the board | 1.6 to 1.85 | not drilled | 59 % | drilled with 1.7 | 0.13 % | 4 | 0.52 % |
| Iris | Body: holes for the M2 screws of the board | 1.6 to 1.85 | not drilled | 98 % | drilled with 1.7 | 0.13 % | 4 | 0.52 % |
| Link | Pin Cap: disc in the pocket 8.0 of the arm | -0.6 to 0.3 | as printed | 0.12 % | after coupon | 0.12 % | 4 | 0.48 % |
| shared | Shells: room for the board between ribs and rails | -0.25 to 0.2 | as printed | 13 % | after coupon | 0.089 % | 1 | 0.09 % |
| Iris | Arm and Sector: hexagon pocket for the steel core of a pivot | 0 to 0.35 | as printed | 24 % | after coupon | 0.089 % | 6 | 0.53 % |
| Link | Inner Arm: bed of the lever plate, wall beside the shank | 0 or more | as printed | 21 % | after the change: wall at 7.40 = 8 full layers from the bed | 0.087 % | 2 | 0.17 % |
| Iris | Motor Plate: four holes 3.4 over the inserts of the Body | 0.23 or less | as cut | 0.079 % | as cut, all four loose at first | 0.079 % | 1 | 0.08 % |
| Rail | Spring Plug: thin core in the spring | -0.3 to 0.4 | as printed | 4.7 % | after coupon | 0.057 % | 4 | 0.23 % |
| Iris | Arm: socket for the steel core of a finger | 0 to 0.5 | as printed | 24 % | after coupon | 0.049 % | 3 | 0.15 % |
| Rail | Front and Back Shell: groove for the rail 9.0 | 0.02 to 0.35 | as printed | 14 % | after coupon | 0.029 % | 2 | 0.06 % |
| Link | Rim Guard: height between the two shells | 0 or more | as printed | 0.016 % | after coupon | 0.028 % | 1 | 0.03 % |
| Rail | Spring Plug: thick core in the spring | -0.3 to 0.4 | as printed | 1.9 % | after coupon | 0.019 % | 4 | 0.08 % |
| shared | Shells: USB window, room for the soft plug | -0.6 to 0.5 | as printed | 0.013 % | after coupon | 0.013 % | 1 | 0.01 % |
| Link | Knuckle Seat: slot for the M5 flange nut | 0.05 to 0.6 | as printed | 7.9 % | after coupon | 0.012 % | 2 | 0.02 % |
| Link | Lever Cover: skin, upright wall | 1.2 or more | as printed | <0.01 % | after coupon | <0.01 % | 2 | 0.01 % |
| Link | Cam Disc: boss in the motor recess | 0.03 to 0.2 | size before the layer | 2.7 % | size after the layer | <0.01 % | 1 | <0.01 % |
| Link | Lever Plate: hole for the 5 mm pin | 0.01 to 0.1 | as drawn today | 0.44 % | with the mark proposed | <0.01 % | 2 | 0.01 % |
| shared | Shells: hole for the anchor of the USB Flap | -0.3 to 1 | as printed | <0.01 % | after coupon | <0.01 % | 1 | <0.01 % |
| Link | Spring Tube: outside, in the spring | 0.05 or more | as printed | 0.032 % | after coupon | <0.01 % | 2 | <0.01 % |
| shared | Cable Grommet: disc in the counterbore 12.2 | -0.4 to 0.6 | as printed | 0.024 % | after coupon | <0.01 % | 1 | <0.01 % |
| Link | Spring Post: lower face of the lugs, over the bed | 37.2 to 38 | as printed | <0.01 % | after coupon | <0.01 % | 2 | <0.01 % |
| Link | Spring Tube: bore for the post 13.5 | 0.15 to 1 | as printed | 0.3 % | after coupon | <0.01 % | 2 | <0.01 % |
| Link | Front and Back Shell: depth of the 688 seat | -0.25 to 0.5 | as printed | <0.01 % | after the change: seat 4.90: its floor lies on a full layer, the arms get less end play (link_arms.md) | <0.01 % | 8 | <0.01 % |
| Link | Front Shell: skin in front of the inner pins | 0.55 or more | as printed | <0.01 % | after the change: skin 0.85, comes with the seats 4.90. It still prints 0.80 | <0.01 % | 2 | <0.01 % |
| Link | Front Shell: lip along the parting line, room for it | 0 to 0.6 | as printed | <0.01 % | after coupon | <0.01 % | 1 | <0.01 % |
| Link | Front Shell: lip, upright wall | 0.7 or more | as printed | <0.01 % | after coupon | <0.01 % | 1 | <0.01 % |
| Link | Back Shell: three holes for the inserts of the motor plate | 0.5 to 0.95 | as printed | 50 % | after coupon | <0.01 % | 3 | <0.01 % |
| Link | Rear Door: width in its opening | 0.05 to 0.9 | as printed | 5 % | after coupon | <0.01 % | 1 | <0.01 % |
| shared | Shells: pocket of the foot for the Robot Plate, long side | 0 to 0.6 | as printed | 5.4 % | after coupon | <0.01 % | 1 | <0.01 % |
| Rail | Front and Back Shell: holes for the rail inserts | 0.5 to 0.95 | as printed | 50 % | after coupon | <0.01 % | 16 | <0.01 % |
| Rail | Front and Back Shell: plastic behind the rail inserts | 1.2 or more | as printed | <0.01 % | after coupon | <0.01 % | 16 | <0.01 % |
| Rail | Front and Back Shell: slot for the M3 nut | 0.05 to 0.6 | as printed | 2.4 % | after coupon | <0.01 % | 4 | <0.01 % |
| Rail | Spring Plug: hole for the insert, open on the bed | 0.5 to 0.95 | as printed | 50 % | after coupon | <0.01 % | 4 | <0.01 % |
| Rail | Stop Open: thickness | 1.3 to 1.9 | as printed | <0.01 % | after coupon | <0.01 % | 1 | <0.01 % |
| Iris | Sector: groove for the upper leg of the spring | 0.1 to 0.9 | as printed | <0.01 % | after coupon | <0.01 % | 3 | <0.01 % |
| Iris | Sector and Body: hole for the drill that holds a wound spring | 0.05 to 0.6 | not drilled | 78 % | drilled with 3.2 | <0.01 % | 6 | <0.01 % |
| Iris | Body: holes for the three long M4 inserts | 0.5 to 0.95 | as printed | 19 % | after coupon | <0.01 % | 3 | <0.01 % |
| Iris | Body: holes for the four M3 inserts of the motor plate | 0.5 to 0.95 | as printed | 50 % | after coupon | <0.01 % | 4 | <0.01 % |
| Iris | Stop Pad: neck in the slot of the crown | -0.3 to 0.7 | as printed | 0.17 % | after coupon | <0.01 % | 3 | <0.01 % |
| Link | Cam Trial (tool): groove for the roller | 0.05 to 0.45 | as printed | 5.9 % | after coupon | <0.01 % | 1 | <0.01 % |
| Link | Spring Block (tool): width | 76.5 to 87 | as printed | <0.01 % | after coupon | <0.01 % | 1 | <0.01 % |
| Link | Cam Disc: finished groove | 0.01 to 0.13 | layer not specified | <0.01 % | layer 0.05 as ordered | <0.01 % | 1 | <0.01 % |
| Link | Lever Plate: hole for the 8 mm pin | 0.01 to 0.1 | as drawn today | 0.21 % | with the mark proposed | <0.01 % | 2 | <0.01 % |
| Rail | Hub: stem in the bore of the gear 12 H7 | 0.01 to 0.12 | as drawn today | <0.01 % | with the mark proposed | <0.01 % | 1 | <0.01 % |
| Iris | Hub: stem in the bore of the gear 12 H7 | 0.01 to 0.12 | as drawn | <0.01 % | as drawn | <0.01 % | 1 | <0.01 % |
| Rail | Jaw: four countersinks of a block, place | 0.1 or less | as drawn today | 1.3 % | with the mark proposed | <0.01 % | 4 | <0.01 % |
| Rail | Jaw: three threads for the rack, place | 0.25 or less | as drawn today | 0.065 % | with the mark proposed | <0.01 % | 2 | <0.01 % |
| shared | Robot Plate: four holes 6.6 for the M6 | 0.3 or less | as drawn today | <0.01 % | with the mark proposed | <0.01 % | 1 | <0.01 % |
| shared | UR Adapter: six holes 9.0 for the M8 | 0.5 or less | as drawn today | <0.01 % | with the mark proposed | <0.01 % | 1 | <0.01 % |
| shared | UR Adapter: slot 8.08 for the 8 mm dowel | 0.03 to 0.15 | as drawn today | <0.01 % | with the mark proposed | <0.01 % | 1 | <0.01 % |
| shared | Robot Plate: dowel hole, distance from the middle 25.0 | -0.15 to 0.15 | as drawn today | 2.9 % | with the mark proposed | <0.01 % | 1 | <0.01 % |
| shared | Robot Plate: dowel hole 6 H7 | -0.016 to 0.01 | as printed | <0.01 % | after coupon | <0.01 % | 1 | <0.01 % |
| Link | Motor Plate: flat | 0.11 or less | as cut | 76 % | pressed flat by hand | <0.01 % | 1 | <0.01 % |
| Rail | Motor Plate: flat | 0.11 or less | as cut | 76 % | pressed flat by hand | <0.01 % | 1 | <0.01 % |
| Iris | Motor Plate: flat | 0.11 or less | as cut | 76 % | pressed flat by hand | <0.01 % | 1 | <0.01 % |
| Rail | Deck: flat | 0.35 or less | as cut | 69 % | bent by hand | <0.01 % | 1 | <0.01 % |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Every size that matters for a fit, on every part that is printed, milled or cut |
| **Settings** | Errors of printing, of bought parts and of metal parts, [each with its source](../../mechanical/tolerances/PROCESS.md). Printed parts come from a printer that was tuned with the test coupon |
| **Number of runs** | 95 sizes, 100,000 random parts for each |
| **State** | Final. After this run only the hexagon socket in the arm was turned by 30 degrees (2 January 2027). It does not enter this calculation. |
| **Result of** | 2027-01-02, check number of the parts `dba88656` |
| **Program** | [made_parts.py](../../mechanical/tolerances/made_parts.py) |
| **Raw data** | [made_parts.csv](../../mechanical/tolerances/results/made_parts.csv) |
| **Make it again** | `python mechanical/tolerances/made_parts.py` |

</details>

More: [every size with its verdict](../../mechanical/tolerances/made_parts.md).

<!-- made from joint_fit=17228f32a233:older_parts -->
## Does every joint go together?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** 5 of 414 joints do not go together as they are, and each one has a way out. Read them before you order:

- Rubber strip over a cam screw (1) (OLGA Link). Fix the cam with its three screws first, then glue the strips. Cut about 1.5 mm off the corner of this one strip, so that the head passes: the cam comes off again in step 13. The 1.5 mm key goes through (radius 0.87).
- Iron at the two inserts beside the closed end wall (1 in each shell, x 70) (OLGA Rail). A barrel of 8 to 10 does not go straight in here. Take a slim tip: 5.7 thick or less over the first 20, measured from the insert. No such tip: set the insert on its hole, warm it with a thin pointed tip, then push it in with the cold flat bar. Practice this on the coupon. Never lean the iron on the wall.
- ready made plug (molded, not in the list any more) in OLGA Rail (Board, cables, robot side). A molded head is almost surely longer. Take the bare plug XT30(2+2)-F and solder the wires on.
- M6 x 10 in the flange, UR5 CB3 (Board, cables, robot side). Do not use the M6 x 10 as it is. Grind the four screws to 9.0 long and break the edge: then 4.9 to 5.7 go in. Turn each one in by hand without the plate and count the turns first.
- OAK-D on the Tripod Shelf (Board, cables, robot side). Do not order an OAK-D for this shelf. It needs a plate for its two M4 holes in the back, 75 apart.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/joint_fit_dark.svg">
  <img src="img/joint_fit_light.svg" width="520" alt="272 of 414 joints fit, 137 are tight, 5 are wrong. OLGA Link: 82 fit, 36 tight, 1 wrong; OLGA Rail: 96 fit, 32 tight, 1 wrong; Board, cables, robot side: 94 fit, 69 tight, 3 wrong.">
</picture>
</p>

**How far to trust it:** Every size comes from the CAD, a drawing or a data sheet, and nothing was put together yet. Where a maker gives no size, the joint counts as tight.

<details><summary>The counts</summary>

| List | Joints | Fit | Tight | Wrong |
|---|---:|---:|---:|---:|
| OLGA Link | 119 | 82 | 36 | 1 |
| OLGA Rail | 129 | 96 | 32 | 1 |
| Board, cables, robot side | 166 | 94 | 69 | 3 |

</details>

<details><summary>All 142 joints that are tight or wrong</summary>

| List | Step | Joint | Gap in mm, minus means press | Needed |
|---|---|---|---|---|
| OLGA Link | 1 | Foot strip in the pocket of the shells (4) | −0.29 to +0.43 | flush or up to 0.3 below. Usual 0.13 proud to 0.27 below (99.7 %). Lengthwise front and rear strip together: usual 0.02 to 0.67 of air, worst case -0.44 to +1.12 |
| OLGA Link | 1 | Iron at these 3 lugs | +0.50 to +0.70 | 0.3 beside the barrel |
| OLGA Link | 1 | Bearing 688 outside in its seat (4 rear, 4 front) | −0.05 to +0.21 | 0.02 to 0.15 for glue. Usual -0.03 to 0.18 (99.7 %) |
| OLGA Link | 1 | Rear inner 688 seats, wall round the bearing (2) | 82 % to 91 % | more than 50 %, so the bearing can not leave sideways |
| OLGA Link | 2 | Robot wires from the jacket to J1 | +15.00 to +55.00 | plug goes in with the board outside, no big loop inside |
| OLGA Link | 3 | M2.5 x 8 in the front ring of the motor, thread in use (3) | +1.28 to +2.00 | 1.5 (3.5 turns) |
| OLGA Link | 3 | M2.5 x 8 in the motor, room at the bottom of the hole (3) | −0.47 to +0.82 | 0.1 or more |
| OLGA Link | 3 | Motor plate on the lugs, holes | 0.00 to +0.40 | takes the place error of the lugs |
| OLGA Link | 3 | Rear end of the motor to the rear door | −0.15 to +1.10 | 0.1, or the door presses on the motor. Usual 0.07 to 0.84 (99.7 %) |
| OLGA Link | 4 | Hex sleeve in the inner arm (6) | −0.20 to +0.68 | 0 to 0.5 glue gap. Usual -0.07 to 0.44 (99.7 %) |
| OLGA Link | 4 | Hex sleeve flush with the bed | −0.30 to +0.40 | the plate should pull on the sleeve and lie on the bed. Usual -0.20 to 0.30 (99.7 %) |
| OLGA Link | 4 | Pin 8 x 24 in the arms (6) | −0.05 to +0.16 | 0.02 to 0.15 for epoxy. Usual -0.04 to 0.16 (99.7 %) |
| OLGA Link | 4 | Bearing 695-2RS in the arm tips (8) | 0.00 to +0.31 | 0.02 to 0.2 for epoxy. Usual 0.00 to 0.28 (99.7 %) |
| OLGA Link | 5 | Pin 5 x 36 in the knuckle (4) | −0.05 to +0.16 | 0.01 to 0.15 for epoxy. Usual -0.04 to 0.16 (99.7 %) |
| OLGA Link | 5 | Shim 5 x 7 x 0.5 on the pin, beside the seal (4) | 0.00 to +0.15 | shim does not rub on the seal |
| OLGA Link | 5 | Pin Cap in its pocket (4) | −0.70 to +0.46 | a light press on the disc, the plug itself is loose. Usual -0.52 to 0.29 (99.7 %) |
| OLGA Link | 12 | Spring beside the outer arm, shifted and pressed | −0.64 to +0.86 | 0, a light rub does no harm |
| OLGA Link | 12 | Cable tie round both flanges of the locked spring | +100.00 to +110.00 | loop must close |
| OLGA Link | 12 | Locked spring between the arms of one set | −0.20 to +5.20 | 2.6: the tie is 1.3 thick at each end |
| OLGA Link | 5 | Ends of the pins 8 x 24 to the shells | −0.26 to +0.64 | 0 or more. Usual -0.04 to 0.41 (99.7 %) |
| OLGA Link | 5 | End play of the arms between front and rear 688 (4) | −0.78 to +1.66 | 0.1 to 0.6. Usual 0.01 to 0.80 for an outer, -0.03 to 0.83 for an inner arm (99.7 %) |
| OLGA Link | 6 | Rubber strip over a cam screw (1) | −1.30 to −0.50 | head must pass |
| OLGA Link | 6 | Cam disc to the shells and the board | −0.87 to +2.55 | 0.1 at the shells, 0.3 at the board. Usual 0.36 to 0.97 at the shells, 0.07 to 1.27 at the board (99.7 %) |
| OLGA Link | 7 | Roller 695ZZ in the cam groove (2) | −0.12 to +0.12 | 0.01 to 0.12. Usual -0.01 to 0.10 (99.7 %) |
| OLGA Link | 7 | Roller to the floor of the groove | −1.43 to +2.00 | 0. Usual -0.13 to 0.85, after the check on the right 0.04 to 0.88 (99.7 %) |
| OLGA Link | 8 | Post of the front shell in its socket (2) | −0.40 to +0.15 | centers the shells without force. Usual -0.33 to 0.05 at the ribs (99.7 %) |
| OLGA Link | 8 | Front pins in the 688 (4) | 0.00 to +0.01 | all four slide in while the glue is wet |
| OLGA Link | 8 | Ends of pin 8 x 12 to the front shell and the cam (2) | −0.88 to +1.36 | 0 or more. Usual -0.33 to 0.81 in front, -0.20 to 0.75 at the cam (99.7 %) |
| OLGA Link | 10 | Board thickness between ribs and rail | −0.31 to +0.26 | light press on the ribs, -0.25 to 0.2. Usual -0.24 to 0.16 (99.7 %) |
| OLGA Link | 11 | M3 insert in the lug of the door (2) | −1.05 to −0.39 | 0.5 to 0.9 of melted press. Usual 0.44 to 1.01 (99.7 %). The wall is only 1.25 |
| OLGA Link | 9 | Pad in the grooves of the finger (2) | −0.21 to +0.64 | slides in with a push, clicks. Usual -0.12 to 0.52 (99.7 %) |
| OLGA Link | 9 | Key of the finger in the knuckle (2) | −0.20 to +0.40 | 0 to 0.2. Usual -0.10 to 0.31 (99.7 %) |
| OLGA Link | 9 | Two pads meet over their full length | −8.41 to +8.99 | 0.5 at the tip. Usual -1.1 to 1.1, with foil -0.15 to 0.15 (99.7 %) |
| OLGA Link | 9 | Two fingertips at the same height | −3.70 to +3.67 | 0.5 closed. Usual -0.61 to 0.61 closed, up to 1.8 at 140 open (99.7 %) |
| OLGA Link | 14 | Robot plate on the CR3 and UR flange, centering ring | −0.07 to +0.37 | 0 to 0.35, it only helps to find the middle. Usual -0.01 to 0.31 (99.7 %) |
| OLGA Link | 14 | Pin 6 x 12 in the robot flange | −0.01 to +0.01 | the pin must come out of the robot again |
| OLGA Link | 8 | Lower tab of the shell against the end of its room | −0.25 to +0.65 | 0 or more, or the parting line stays open. Usual -0.10 to 0.50 (99.7 %) |
| OLGA Rail | 1 | Foot strip in the pocket of the shells (4) | −0.44 to +1.12 | 0 or more, front and rear strip together. Usual 0.02 to 0.67 (99.7 %) |
| OLGA Rail | 1 | Foot strip flush with the outside (4) | −0.29 to +0.43 | 0 to 0.3 below. Usual 0.13 proud to 0.27 below (99.7 %) |
| OLGA Rail | 1 | Rail insert flush with the rail seat (16) | −0.12 to +0.32 | 0 to 0.3 below, never proud. Usual -0.06 to 0.26 (99.7 %) |
| OLGA Rail | 1 | Plastic behind the rail inserts (16) | +1.25 to +1.55 | no bump outside |
| OLGA Rail | 1 | Iron at the two inserts beside the closed end wall (1 in each shell, x 70) | −1.85 to −0.55 | 0.3 beside the barrel |
| OLGA Rail | 1 | Plastic beside the nose inserts (4) | +0.80 to +1.10 | no bulge |
| OLGA Rail | 2 | Flatness of the rail seat (2) | 0.00 to +0.10 | 0.026 or less for 150 long, 0.013 for a rail with preload, or foil. Here the gap is the error |
| OLGA Rail | 3 | M3 x 8 in the block, room under the tip (16) | −0.09 to +0.99 | 0.1 |
| OLGA Rail | 3 | M3 x 8 in the block, thread in use (16) | +1.90 to +3.00 | 2.0 (4 turns) |
| OLGA Rail | 4 | M2.5 x 8 in the motor ring, room at the bottom (3) | −0.44 to +0.79 | 0.1 |
| OLGA Rail | 4 | M2.5 x 8 in the motor ring, thread in use (3) | +1.30 to +2.00 | 1.5 (3.5 turns) |
| OLGA Rail | 4 | M2.5 x 8 of the hub in the motor disc (3) | −0.49 to +0.74 | 0.1 to the end of the thread |
| OLGA Rail | 4 | Hub boss in the recess of the motor | −0.01 to +0.13 | 0.01 to 0.12. Usual 0.01 to 0.11 (99.7 %) |
| OLGA Rail | 4 | Gear runs true | 0.00 to +0.18 | 0.10 at most on the pointer. Usual 0.00 to 0.14 (99.7 %) |
| OLGA Rail | 6 | Dowel 3 x 12 in its hole, across (4) | −0.36 to +0.15 | -0.05 or more, light press by hand. Usual -0.12 to 0.07 (99.7 %) |
| OLGA Rail | 6 | Dowel 3 x 12, length (4) | −0.30 to +1.50 | 0. Usual 0.02 to 1.18 (99.7 %) |
| OLGA Rail | 6 | Play of the teeth of gear and rack, one side, one shim | −0.49 to +0.87 | 0 or more. Usual -0.01 to 0.42 (99.7 %) |
| OLGA Rail | 6 | Rubber stop at the closed end against the pads (2) | −0.87 to +2.17 | 0.34 or more, then the pads get the full grip before the jaw rests on the rubber. Usual 0.30 to 1.16 (99.7 %) |
| OLGA Rail | 7 | Thick spring on the plug (4) | −0.85 to +0.05 | holds by the ridge, turns on by hand. Core alone usual -0.24 to 0.26 (99.7 %) |
| OLGA Rail | 7 | Thin spring on the plug (4) | −0.70 to +0.10 | holds by the ridge, turns on by hand. Core alone usual -0.28 to 0.22 (99.7 %) |
| OLGA Rail | 7 | Thick spring above the turning gear (2) | −0.71 to +1.56 | 0.1. Usual 0.06 to 0.80 (99.7 %) |
| OLGA Rail | 7 | Thick spring below the deck (2) | −0.32 to +0.83 | 0, a light rub does no harm. Usual -0.04 to 0.55 (99.7 %) |
| OLGA Rail | 7 | Rubber stop at the open end, does the hand open 140 (2) | −2.50 to +3.60 | 140 or more. Usual 139.6 to 141.5 (99.7 %), worst case 137.5 to 143.6 |
| OLGA Rail | 8 | Tongues of the deck in their notches (2) | −0.21 to +0.27 | 0 or more, or the tongue does not click |
| OLGA Rail | 8 | Deck to the moving jaws and to the nose | −0.58 to +1.33 | 0. Usual -0.02 to 0.77 at the nose (99.7 %) |
| OLGA Rail | 8 | Cable tie in its tunnel before the motor goes in | −0.50 to +1.50 | the plate passes |
| OLGA Rail | 9 | 2.5 mm key at the rear left plate screw | −0.35 to +0.60 | 0.1 |
| OLGA Rail | 9 | Gear between the two racks, from side to side | −0.72 to +0.87 | 0 or more of play at the tightest tooth. Usual -0.10 to 0.38 with the plate half way (99.7 %) |
| OLGA Rail | 12 | Key of the finger in the groove of the jaw (2) | 0.00 to +0.35 | 0 to 0.25. Usual 0.02 to 0.33 (99.7 %) |
| OLGA Rail | 12 | M5 x 16, thread in use (2) | +4.80 to +5.40 | 5.0 at 0.55 N m |
| OLGA Rail | 12 | Pad in the dovetail of the finger (2) | −0.21 to +0.64 | slides in by hand, does not fall out. Usual -0.12 to 0.52 (99.7 %) |
| OLGA Rail | 12 | Both fingertips at the same height | −1.18 to +1.18 | -0.3 to 0.3. Usual -0.34 to 0.33 with both rails pushed toward the fingertips (99.7 %) |
| OLGA Rail | repair | Motor unit down past the robot cable | −21.40 to −21.40 | free way |
| Board, cables, robot side | board | Z1 zener 1N5245B: legs in the holes | +0.46 to +0.67 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | R1 resistor 1/4 W: legs in the holes | +0.42 to +0.63 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | R4 resistor 1/4 W: legs in the holes | +0.42 to +0.63 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | R6 resistor 1/4 W: legs in the holes | +0.42 to +0.63 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | R9 resistor 1/8 W: legs in the holes | +0.52 to +0.73 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | C1 capacitor 100 uF: legs in the holes | +0.42 to +0.63 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | Q1 transistor FQP27P06: legs in the holes | +0.06 to +0.27 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | SW1 button B3F-1000: legs in the holes | +0.22 to +0.43 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | J1 header B4B-XH-A: legs in the holes | +0.03 to +0.24 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | J2 header B6B-XH-A: legs in the holes | −0.04 to +0.17 | 0.05 of air, legs reach the holes without force |
| Board, cables, robot side | board | legs in the perfboard | −0.06 to +0.09 | 0.05 of air |
| Board, cables, robot side | board | M2 holes of the perfboard on the posts | −0.20 to +0.40 | M2 goes through |
| Board, cables, robot side | board | XIAO pins in the low sockets | −0.15 to −0.15 | pin 2.2 to 2.9 long |
| Board, cables, robot side | board | XIAO rows against the socket rows | −0.20 to +0.20 | both rows go in by hand |
| Board, cables, robot side | board | C2 between U2 and U4 | −0.03 to +0.17 | no force on the disc |
| Board, cables, robot side | board | C3, R4 and R5 beside U1 | −0.03 to +0.20 | XIAO goes in and out |
| Board, cables, robot side | electric | fuse F1: what it protects | −2.10 to −1.20 | the fuse would have to trip below the port limit |
| Board, cables, robot side | electric | R11: first pulse | not proved to not proved | survives each unplugging |
| Board, cables, robot side | electric | D2: steady voltage | +0.50 to +4.50 | more than 0 |
| Board, cables, robot side | electric | ESD | not proved to not proved | no damage |
| Board, cables, robot side | 2 or 5 | motor plug: which contact is plus | red wire of its cable to not measured | plus on plus |
| Board, cables, robot side | 3 | ready made plug (molded, not in the list any more) in OLGA Link | not known to not known | head at most 15.5 x 7.5, and at most 5 longer than the bare housing, so that the wires still bend |
| Board, cables, robot side | 6 and 9 | ready made plug (molded, not in the list any more) in OLGA Rail | not known to not known | head at most 1.5 past the bare housing |
| Board, cables, robot side | 2 or 5 | wire gauge in the motor lead | no fit without a joint to  | a joint in every wire |
| Board, cables, robot side | 5 | joints inside the motor lead | +10.00 to +19.00 | 12 for a joint and all of them side by side |
| Board, cables, robot side | 3 | drawn motor plug to the cable tie at the wedge | +0.29 to +0.89 | 0.2 |
| Board, cables, robot side | 9 | drawn motor plug to the wall | +0.08 to +0.58 | 0.2 |
| Board, cables, robot side | 10 | length of the motor lead, board below the hand | −3.00 to +7.00 | housing of J2 reachable from below |
| Board, cables, robot side | 10 | rest of the motor lead when the board is in | +0.50 to +1.50 | one bend, no wire over the middle of the board |
| Board, cables, robot side | electric | current in the cable pins | −1.00 to +0.50 | steady current below the limit |
| Board, cables, robot side | electric | port current: CR3 | not known to not known |  |
| Board, cables, robot side | electric | port current: UR3e, CB3 | 0.00 to 0.00 | at or below 0.6 |
| Board, cables, robot side | 10 | robot wires in the room above J1 | +0.20 to +1.00 | no wire between board and motor |
| Board, cables, robot side | 2 and 10 | robot wires in the room above J1 | +0.20 to +0.80 | no wire between door and motor |
| Board, cables, robot side | 10 | robot cable beside the motor | −0.22 to +0.38 | 0 or more, both stand still |
| Board, cables, robot side | 2 | pull of 50 N on the cable | +6.00 to +62.00 | more than 0 |
| Board, cables, robot side | 15 | bend of the robot cable outside | 5 x dia to  | 5 x dia for a cable that lies still |
| Board, cables, robot side | 15 | length of the robot cable | 650 spare to 650 spare | no loose loop |
| Board, cables, robot side | 15 | right angle M8 plug beside the foot, UR5 CB3 | +3.20 to +10.80 | 2.0 |
| Board, cables, robot side | 15 | right angle M8 plug beside the foot, UR5e | +7.90 to +18.20 | 2.0 |
| Board, cables, robot side | 10 | board between rear door and front bar | −0.27 to +1.02 | 0 to 0.8. Usual 0.00 to 0.71 (99.7 %) |
| Board, cables, robot side | 10 | board in its rails, thickness | −0.31 to +0.26 | press 0.25 to play 0.2. Usual -0.24 to 0.16 (99.7 %) |
| Board, cables, robot side | 10 | board on its way in, past the robot cable | −0.25 to −0.05 | cable moves aside |
| Board, cables, robot side | 10 | M2 holes against the posts | −0.34 to +0.16 | -0.1 or more, so that the screw goes in straight. Usual -0.11 to 0.11 (99.7 %) |
| Board, cables, robot side | 10 | Q1 to the Cam Disc | −0.08 to +1.46 | 0.3 when it turns. Usual 0.28 to 1.10 (99.7 %) |
| Board, cables, robot side | 10 | board edge to the Cam Disc | −0.47 to +1.80 | 0.3 when it turns. Usual 0.07 to 1.27 (99.7 %) |
| Board, cables, robot side | 10 | wires of J1 to the Rear Door | +0.20 to +0.80 | 0.2 |
| Board, cables, robot side | 10 | wires of J1 to the robot cable | −0.05 to +0.35 | 0.0 |
| Board, cables, robot side | repair | motor plug out for repair |  to  | motor unit out |
| Board, cables, robot side | 11 | USB flap in its step | −0.18 to +0.42 | flush, 0 to 0.4 |
| Board, cables, robot side | 11 | pin of the flap in its hole | −1.75 to −1.20 | press through, then hold |
| Board, cables, robot side | 14 | M6 x 10 in the flange, UR5 CB3 | −0.89 to +0.29 | 0.5 before the bottom |
| Board, cables, robot side | 14 | 6 mm pin in the robot flange, across | −0.01 to +0.01 | slides in by hand |
| Board, cables, robot side | 14 | 6 mm pin, depth in the robot | −0.50 to +0.50 | 0.3 to the bottom |
| Board, cables, robot side | 14 | ring in the robot recess, across | −0.07 to +0.37 | slides in, 0.4 of play at most. Usual -0.01 to 0.31 (99.7 %) |
| Board, cables, robot side | option | 8 mm pin, across | −0.01 to +0.12 | slides in by hand |
| Board, cables, robot side | option | 8 mm pin, depth | −0.20 to +1.20 | 0.2 |
| Board, cables, robot side | option | ring in the UR recess | −0.05 to +0.43 | slides in |
| Board, cables, robot side | camera | M4 x 16 through the bracket | −0.41 to +1.18 | 0 to the end of the thread. The screw goes 6.95 to 7.77 in (99.7 %), the thread is 7.75 deep |
| Board, cables, robot side | camera | M5 lock nut in the channel of the mast | 0.00 to +0.57 | slides, does not turn |
| Board, cables, robot side | camera | M5 x 20 for the tilt, lock nut | −0.37 to +0.97 | end of the screw level with the nut or more |
| Board, cables, robot side | camera | M5 lock nut in the pocket of the slide | −0.05 to +0.52 | goes in by hand, does not turn |
| Board, cables, robot side | camera | head prongs in the slide | 0.00 to +0.60 | 0.1 to 0.6 |
| Board, cables, robot side | camera | GoPro in the slide | +0.10 to +0.50 | 0.1 to 0.6 |
| Board, cables, robot side | camera | Prong Adapter to a GoPro accessory | 0.00 to +0.40 | 0.1 |
| Board, cables, robot side | camera | USB camera FIT0892 on the holder, holes | −0.40 to +0.40 | M2 goes in straight |
| Board, cables, robot side | camera | USB plug of the FIT0892 | not known to not known | plug goes in with the board on |
| Board, cables, robot side | camera | 1/4-20 x 3/8 through the Tripod Shelf | +3.60 to +4.70 | 4.0 to 4.8 |
| Board, cables, robot side | camera | OAK-D on the Tripod Shelf | blocked to blocked | USB plug must be free |
| Board, cables, robot side | camera | cable tie for the camera cable | −0.05 to +0.25 | tie lies below the foot side |
| Board, cables, robot side | 10 | folded lead of the thermal fuse to the Cam Disc | −0.37 to +2.17 | 0.3 when it turns, the fold carries 24 V. Usual about 0.29 to 1.59 (own estimate) |
| Board, cables, robot side | 10 | wires of the thermal fuse below the motor | +0.14 to +1.71 | 0.5. Usual 0.54 to 1.31 (own estimate) when nothing stands over 12 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Every screw, bearing, seal, plug and glued joint, in the order of the assembly |
| **Settings** | Worst case of both parts. Where it is tight, also the usual case (997 of 1000) |
| **Number of runs** | 414 joints. 53 rows of the list of OLGA Rail are taken over from the electronics list, they are counted once. A few joints of board, cables and robot stand in the list of OLGA Link and in the electronics list, so the total is a little too high. The 5 wrong ones are all different |
| **State** | Made with older parts. The result is older than the last change of: parts of OLGA Link, parts of OLGA Rail. |
| **Result of** | 2026-12-26 |
| **Program** | Lists made by hand from the CAD and the data sheets. The long chains come from the tolerance work |
| **Raw data** | [link.csv](../../bom/fit/link.csv), [rail.csv](../../bom/fit/rail.csv), [electronics.csv](../../bom/fit/electronics.csv) |
| **Make it again** | No program. By hand, see the pages under More |

</details>

More: [OLGA Link](../../bom/fit/link.md), [OLGA Rail](../../bom/fit/rail.md), [electronics](../../bom/fit/electronics.md).

<!-- text 64da23d8c313 -->
