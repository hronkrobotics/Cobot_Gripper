<!-- written by python dev/tools/results.py, do not edit by hand -->
# Results: what we calculated, and what came out

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[Front page](../../README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

Every calculation and every simulation of the two hands has a record here. A record begins with the answer for a builder and a chart. Then it says how far to trust it. The settings, the raw data and the command are folded in below. OLGA Link is always orange, OLGA Rail always blue.

**50 records: 29 final, 21 with older parts, earlier parts or a short trial.** The state is beside every answer. What was never run is one short list on the page about [picking](picking.md#not-run-yet).

All data and tests in one document, with every table: [data book, PDF](../report/OLGA_data_book.pdf).

## The most important charts

[Do the parts of OLGA Rail hold?](strength.md#do-the-parts-of-olga-rail-hold)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_daily_dark.svg">
  <img src="img/strength_rail_daily_light.svg" width="520" alt="OLGA Rail. Work: no part is over our limit. Smallest margins: Only the springs, always: thick spring 1.0, 50 N side, long finger: rail inserts 1.1, Grip 70 N for hours: front shell 1.2, 50 N from the side: back shell 1.3, 100 N onto the table: rail inserts 1.5, Grip 100 N, long finger: jaw 1.6, Grip 100 N: jaw 1.8, 100 N on one finger: jaw 1.8.">
</picture>
</p>

[How hard do the hands grip?](grip_and_motion.md#how-hard-do-the-hands-grip)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grip_over_opening_link_dark.svg">
  <img src="img/grip_over_opening_link_light.svg" width="520" alt="OLGA Link, force of each finger over the opening. For hours 65 to 70 N, for a short time 83 to 99 N (parts up to 134 mm). Without power the springs push with 29 N closed and 49 N open, and friction takes about 4 N of it.">
</picture>
</p>

[How hard do the hands grip?](grip_and_motion.md#how-hard-do-the-hands-grip)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grip_over_opening_rail_dark.svg">
  <img src="img/grip_over_opening_rail_light.svg" width="520" alt="OLGA Rail, force of each finger over the opening. For hours 62 to 80 N, for a short time 96 to 97 N. Without power the springs push with 22 N closed and 55 N open, and friction takes about 6 N of it.">
</picture>
</p>

[How much play does a fingertip have?](play_and_tolerances.md#how-much-play-does-a-fingertip-have)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/play_dark.svg">
  <img src="img/play_light.svg" width="520" alt="While the springs press: OLGA Link 0.05 mm, OLGA Rail 0.02 mm; Springs do not press: OLGA Link 0.53 mm, OLGA Rail 0.27 mm.">
</picture>
</p>

[How many parts do the hands take out of a bin?](picking.md#how-many-parts-do-the-hands-take-out-of-a-bin)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_moved_dark.svg">
  <img src="img/picking_moved_light.svg" width="520" alt="Parts moved: OLGA Link 25 to 78%, OLGA Rail 5 to 79%. Low bin, 55 mm high: OLGA Link 78 percent, OLGA Rail 79 percent; Deep bin, 120 mm high: OLGA Link 25 percent, OLGA Rail 5 percent.">
</picture>
</p>

[Does it help when the hand may lean?](picking.md#does-it-help-when-the-hand-may-lean)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_lean_dark.svg">
  <img src="img/picking_lean_light.svg" width="520" alt="A hand that leans takes more parts out. Low bin, 55 mm high: OLGA Link 73 percent straight, 96 percent leaning, OLGA Rail 78 percent straight, 96 percent leaning; Deep bin, 120 mm high: OLGA Link 27 percent straight, 68 percent leaning, OLGA Rail 5 percent straight, 7 percent leaning; Box 300 x 200 x 120 mm: OLGA Link 52 percent straight, 86 percent leaning, OLGA Rail 15 percent straight, 46 percent leaning; Box 400 x 300 x 120 mm: OLGA Link 80 percent straight, 97 percent leaning, OLGA Rail 62 percent straight, 86 percent leaning.">
</picture>
</p>

## Strength

| Question | Answer, calculated | State |
|---|---|---|
| [Do the parts of OLGA Rail hold?](strength.md#do-the-parts-of-olga-rail-hold) | smallest margin at work: 1.0. Too much: 7 loads from stops, mounting and accidents | final |
| [Do the parts of OLGA Link hold?](strength.md#do-the-parts-of-olga-link-hold) | smallest margin at work: 0.7, 6 loads are over our limit. Too much: 4 loads from stops, mounting and accidents | final |
| [How far does a fingertip give way?](strength.md#how-far-does-a-fingertip-give-way) | OLGA Rail 0.21 mm in the grip and 1.1 mm from the side, at 50 N, OLGA Link 2.2 mm in the grip and 1.7 mm from the side, at 50 N | final |
| [Does our strength program calculate correctly?](strength.md#does-our-strength-program-calculate-correctly) | 70 of 70 checks passed | final |

## Design experiments

| Question | Answer, calculated | State |
|---|---|---|
| [Which size decides what on OLGA Rail?](design_experiments.md#which-size-decides-what-on-olga-rail) | give from the side: the finger length and the size of the rail; grip for hours: the springs and the gear; margin of the jaw: the size of the rail | final |
| [What makes OLGA Rail stiffer and stronger?](design_experiments.md#what-makes-olga-rail-stiffer-and-stronger) | only a deeper body, 78 mm, not 72: 0.98 mm, as designed: 1.20 mm at 50 N from the side | final |
| [Did we choose the best gear and springs for OLGA Rail?](design_experiments.md#did-we-choose-the-best-gear-and-springs-for-olga-rail) | no spring that lasts grips more with this gear: 62 N for hours | final |
| [How hard does OLGA Rail hit its closed stop?](design_experiments.md#how-hard-does-olga-rail-hit-its-closed-stop) | 116 N at most with our firmware, the wall takes about 235 N | final |
| [Which size decides what on OLGA Link?](design_experiments.md#which-size-decides-what-on-olga-link) | grip for hours: the slope of the cam; grip without power: the spring; stress in the arms: the arm width and the arm walls; give from the side: the finger length | older parts |
| [Did we choose the best spring and cam for OLGA Link?](design_experiments.md#did-we-choose-the-best-spring-and-cam-for-olga-link) | no other cam that can be made grips more: 68 N for hours | older parts |
| [How thick must the arms of OLGA Link be?](design_experiments.md#how-thick-must-the-arms-of-olga-link-be) | thicker and wider arms help, but not enough: 18.3 MPa with the thickest wall, our limit is 16 MPa | older parts |
| [What makes the shells of OLGA Link strong enough?](design_experiments.md#what-makes-the-shells-of-olga-link-strong-enough) | both fingers 7.1 MPa, one finger alone 20.7 MPa, our limit is 16 MPa | older parts |

## Grip and motion

| Question | Answer, calculated | State |
|---|---|---|
| [How hard do the hands grip?](grip_and_motion.md#how-hard-do-the-hands-grip) | the motor holds for hours: OLGA Link 65 to 70 N, OLGA Rail 62 to 80 N on each finger | final |
| [How far open may a hand wait for hours?](grip_and_motion.md#how-far-open-may-a-hand-wait-for-hours) | OLGA Link up to about 60 mm, or parked at 140 mm, OLGA Rail up to about 90 mm | final |
| [How fast do the hands open and close?](grip_and_motion.md#how-fast-do-the-hands-open-and-close) | full stroke, open and close: OLGA Link 0.6 s and 1.1 s, OLGA Rail 0.7 s and 1.4 s | final |
| [What happens when the power goes away?](grip_and_motion.md#what-happens-when-the-power-goes-away) | an open hand closes in 0.7 s (OLGA Link), 1.2 s (OLGA Rail) when the brake works | final |
| [How warm does a hand get?](grip_and_motion.md#how-warm-does-a-hand-get) | after hours at 50 N: 38 °C (OLGA Link), 39 °C (OLGA Rail) | final |

## Play and tolerances

| Question | Answer, calculated | State |
|---|---|---|
| [Does OLGA Rail go together when no size is exact?](play_and_tolerances.md#does-olga-rail-go-together-when-no-size-is-exact) | 11 of 12 places are right in 95 of 100 hands or more. Work by hand: Gear runs true | final |
| [Can a shop make the parts within the drawing?](play_and_tolerances.md#can-a-shop-make-the-parts-within-the-drawing) | 65 of 75 sizes come out right in 95 of 100 parts or more | final |
| [How much play does a fingertip have?](play_and_tolerances.md#how-much-play-does-a-fingertip-have) | with the springs OLGA Link 0.05 mm, OLGA Rail 0.02 mm. Without them 0.53 mm, 0.27 mm | Link: older parts, Rail: final |
| [Does OLGA Link go together when no size is exact?](play_and_tolerances.md#does-olga-link-go-together-when-no-size-is-exact) | 11 of 14 places are right in 95 of 100 hands or more. Work by hand: Bearing 688 goes into its seat, Pin 8 x 12 free of the front shell and End play of an outer arm | older parts |
| [Do body, foot and robot plate fit?](play_and_tolerances.md#do-body-foot-and-robot-plate-fit) | 7 of 9 places are right in 95 of 100 hands or more. Work by hand: Hand stands straight on the robot and Rail: four dowels go in | older parts |
| [Does every joint go together?](play_and_tolerances.md#does-every-joint-go-together) | 272 fit, 137 are tight, 5 are wrong | older parts |

## Picking parts

| Question | Answer, calculated | State |
|---|---|---|
| [How many parts do the hands take out of a bin?](picking.md#how-many-parts-do-the-hands-take-out-of-a-bin) | OLGA Link 78 % (low bin) and 25 % (deep bin), OLGA Rail 79 % (low bin) and 5 % (deep bin) | earlier parts and program |
| [Does it help when the hand may lean?](picking.md#does-it-help-when-the-hand-may-lean) | yes in most containers: OLGA Link 27 to 68 % in the deep bin, OLGA Rail 5 to 7 % in the deep bin | short trial |
| [Which parts come out of the low bin?](picking.md#which-parts-come-out-of-the-low-bin) | OLGA Link 78 % of the parts, OLGA Rail 79 % of the parts | earlier parts and program |
| [Which parts come out of the deep bin?](picking.md#which-parts-come-out-of-the-deep-bin) | OLGA Link 25 % of the parts, OLGA Rail 5 % of the parts | earlier parts and program |
| [Why do parts stay behind?](picking.md#why-do-parts-stay-behind) | most often: the wall is in the way | earlier parts and program |
| [How many grips fail, and why?](picking.md#how-many-grips-fail-and-why) | OLGA Link 494 of 500 grips worked, OLGA Rail 403 of 407 grips worked | earlier parts and program |
| [How long does one pick take?](picking.md#how-long-does-one-pick-take) | 5.3 to 6.1 s for one pick, middle value | earlier parts and program |
| [Does the hand overload the robot flange?](picking.md#does-the-hand-overload-the-robot-flange) | OLGA Link 2.83 of 2.35 N m with the heaviest part, OLGA Rail 2.27 of 2.35 N m with the heaviest part | earlier parts and program |
| [How well does OLGA Rail pick small parts from a tray?](picking.md#how-well-does-olga-rail-pick-small-parts-from-a-tray) | 480 of 480 parts moved | earlier parts and program |
| [Do longer fingers pick more?](picking.md#do-longer-fingers-pick-more) | OLGA Link +1.2 parts per run (deep bin), OLGA Rail +1.6 parts per run (deep bin), OLGA Link +0.1 parts per run (400 x 300), OLGA Rail +1.1 parts per run (400 x 300) | short trial |
| [Does the simulated hand behave like the calculated one?](picking.md#does-the-simulated-hand-behave-like-the-calculated-one) | OLGA Link 11 of 13 checks and OLGA Rail 13 of 13 checks | older parts |
| [Would other finger shapes pick more?](picking.md#would-other-finger-shapes-pick-more) | OLGA Link +0.5 parts per run with v1, OLGA Link +0.8 parts per run with v2, OLGA Rail +0.8 parts per run with v1, OLGA Rail +0.2 parts per run with v2 | earlier parts and program |

## Fingers

| Question | Answer, calculated | State |
|---|---|---|
| [Does the hard finger hold?](fingers.md#does-the-hard-finger-hold) | smallest margin 1.6, bends 0.22 mm at 100 N. The foot of the 80 mm finger lifts at 100 N | final |
| [How thick must the hard finger be?](fingers.md#how-thick-must-the-hard-finger-be) | 6.5 mm where the foot begins, 6.4 MPa at 50 N | final |
| [How well does the soft finger hold a part?](fingers.md#how-well-does-the-soft-finger-hold-a-part) | near the tip, bars up to 40 mm hold at least 10 N of pull. Lower on the finger much less | final |
| [How deep may a part sit in the soft finger?](fingers.md#how-deep-may-a-part-sit-in-the-soft-finger) | its middle no more than about 22 mm below the tip. From 38 mm on it holds only 3 N at most | final |
| [What if the plastic or the friction is different?](fingers.md#what-if-the-plastic-or-the-friction-is-different) | a bar of 20 mm holds 12 to 16 N, friction matters most | final |
| [Which shape of the soft finger is best?](fingers.md#which-shape-of-the-soft-finger-is-best) | 2,814 shapes tried, the best one takes 19 N of largest pull, a different measure than in the other records | final |
| [Which soft finger has the height of the hard one?](fingers.md#which-soft-finger-has-the-height-of-the-hard-one) | three fins, 2.52 mm walls: 13 N near the tip | final |
| [Does the finger program calculate correctly?](fingers.md#does-the-finger-program-calculate-correctly) | 83 of 91 checks passed | final |

## Control and electronics

| Question | Answer, calculated | State |
|---|---|---|
| [How hard is the first touch?](control_and_electronics.md#how-hard-is-the-first-touch) | 10 N asked, closing with 100 mm/s: OLGA Link 21 N, OLGA Rail 24 N | final |
| [Does the hand grip as hard as we ask?](control_and_electronics.md#does-the-hand-grip-as-hard-as-we-ask) | 10 N asked: OLGA Link 10.4 N, OLGA Rail 10.5 N | final |
| [Is the board drawn without a mistake?](control_and_electronics.md#is-the-board-drawn-without-a-mistake) | 52 of 52 checks passed | final |
| [Do the programs do what they should?](control_and_electronics.md#do-the-programs-do-what-they-should) | 395 of 395 tests passed | final |
| [Does the software get through a whole day?](control_and_electronics.md#does-the-software-get-through-a-whole-day) | yes, both programs agree | final |
| [Do the models for robot programs move like the hands?](control_and_electronics.md#do-the-models-for-robot-programs-move-like-the-hands) | OLGA Link: 31 of 31 checks passed, OLGA Rail: 30 of 30 checks passed | final |
| [What does the brake on the board do when the power goes away?](control_and_electronics.md#what-does-the-brake-on-the-board-do-when-the-power-goes-away) | it slows the fingers from 969 to 63 mm/s | older parts |

## Words

| Word | Meaning |
|---|---|
| final | made with the parts of today |
| older parts | a part has changed since the run. The numbers are shown with a clear mark |
| earlier parts and program | picking runs from before the last change of the hands and of the picking program |
| short trial | a small sample. Good for an idea, not for a decision |
| not run yet | there is no result |
| margin | allowed stress divided by the calculated stress. Above 1 is inside our limit. We round it down |
| stress, MPa | how hard the material is loaded, 1 MPa is 1 N on each square millimeter |
| across the layers | the direction in which a print splits easily. It carries about half as much |
| von Mises | one number for a load from many directions, used for metal |
| N m | how hard the motor turns. 1 N m is 1 N on a lever of 1 m |
| creep | plastic gives way slowly under a load that stays for hours |
| finite elements | the computer cuts a part into small blocks and calculates how they bend |
| random hands | the computer builds a hand many times, each time with other small errors in its parts |

## Make the pages again

```
python dev/tools/results.py
python dev/tools/results.py --check
```

The first line reads all result files and writes these pages and charts. It starts no simulation. The second line changes nothing and says which page is older than its data. More: [tools](../../dev/tools/README.md).

The same facts for programs, for example for the website: [records.json](records.json).

<!-- text add9e1cf06e1 -->
