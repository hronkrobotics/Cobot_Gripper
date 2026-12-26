<!-- written by python tools/results.py, do not edit by hand -->
# Results: what we calculated, and what came out

> **Status: designed, not built, not tested.** Everything here is calculated or simulated. Nothing was measured on a real hand.

[Front page](../../README.md) · [Simulation](../../simulation/README.md) · [Test plan](../../tests/README.md)

Every calculation and every simulation of the two hands has a record here. A record begins with the answer for a builder and a chart. Then it says how far to trust it. The settings, the raw data and the command are folded in below. OLGA Link is always orange, OLGA Rail always blue.

**51 records: 23 final, 28 with a run that is still to do.**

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

## Strength

| Question | Answer, calculated | State |
|---|---|---|
| [Do the parts of OLGA Rail hold?](strength.md#do-the-parts-of-olga-rail-hold) | smallest margin at work: 1.0. Too much: 7 loads from stops, mounting and accidents | final |
| [Does our strength program calculate correctly?](strength.md#does-our-strength-program-calculate-correctly) | 70 of 70 checks passed | final |
| [How far does a fingertip give way?](strength.md#how-far-does-a-fingertip-give-way) | OLGA Rail 0.21 mm in the grip and 1.1 mm from the side, at 50 N | Rail: final, Link: older parts |

Final run still to do: [Do the parts of OLGA Link hold?](strength.md#do-the-parts-of-olga-link-hold)

## Design experiments

| Question | Answer, calculated | State |
|---|---|---|
| [Which size decides what on OLGA Rail?](design_experiments.md#which-size-decides-what-on-olga-rail) | give from the side: the finger length and the size of the rail; grip for hours: the springs and the gear; margin of the jaw: the size of the rail | final |
| [What makes OLGA Rail stiffer and stronger?](design_experiments.md#what-makes-olga-rail-stiffer-and-stronger) | only a deeper body, 78 mm, not 72: 0.98 mm, as designed: 1.20 mm at 50 N from the side | final |
| [Did we choose the best gear and springs for OLGA Rail?](design_experiments.md#did-we-choose-the-best-gear-and-springs-for-olga-rail) | no spring that lasts grips more with this gear: 62 N for hours | final |
| [How hard does OLGA Rail hit its closed stop?](design_experiments.md#how-hard-does-olga-rail-hit-its-closed-stop) | 116 N at most with our firmware, the wall takes about 235 N | final |
| [Which size decides what on OLGA Link?](design_experiments.md#which-size-decides-what-on-olga-link) | older parts: grip for hours: the slope of the cam; grip without power: the spring; stress in the arms: the arm width and the arm walls; give from the side: the finger length | older parts |
| [Did we choose the best spring and cam for OLGA Link?](design_experiments.md#did-we-choose-the-best-spring-and-cam-for-olga-link) | older parts: no other cam that can be made grips more: 68 N for hours | older parts |
| [How thick must the arms of OLGA Link be?](design_experiments.md#how-thick-must-the-arms-of-olga-link-be) | older parts: thicker and wider arms help, but not enough: 18.3 MPa with the thickest wall, our limit is 16 MPa | older parts |
| [What makes the shells of OLGA Link strong enough?](design_experiments.md#what-makes-the-shells-of-olga-link-strong-enough) | older parts: both fingers 7.1 MPa, one finger alone 20.7 MPa, our limit is 16 MPa | older parts |

## Grip and motion

| Question | Answer, calculated | State |
|---|---|---|
| [How hard do the hands grip?](grip_and_motion.md#how-hard-do-the-hands-grip) | for hours: OLGA Link 65 to 70 N, OLGA Rail 62 to 80 N on each finger | final |
| [How far open may a hand wait for hours?](grip_and_motion.md#how-far-open-may-a-hand-wait-for-hours) | OLGA Link up to about 60 mm, or parked at 140 mm, OLGA Rail up to about 90 mm | final |

Final run still to do: [How fast do the hands open and close?](grip_and_motion.md#how-fast-do-the-hands-open-and-close) · [What happens when the power goes away?](grip_and_motion.md#what-happens-when-the-power-goes-away) · [How warm does a hand get?](grip_and_motion.md#how-warm-does-a-hand-get)

## Play and tolerances

| Question | Answer, calculated | State |
|---|---|---|
| [How much play does a fingertip have?](play_and_tolerances.md#how-much-play-does-a-fingertip-have) | with the springs OLGA Link 0.05 mm, OLGA Rail 0.02 mm. Without them 0.53 mm, 0.27 mm | final |
| [Does OLGA Link go together when no size is exact?](play_and_tolerances.md#does-olga-link-go-together-when-no-size-is-exact) | 11 of 14 places are right in 95 of 100 hands or more. Work by hand: Bearing 688 goes into its seat, Pin 8 x 12 free of the front shell and End play of an outer arm | final |
| [Does OLGA Rail go together when no size is exact?](play_and_tolerances.md#does-olga-rail-go-together-when-no-size-is-exact) | 11 of 12 places are right in 95 of 100 hands or more. Work by hand: Gear runs true | final |
| [Do body, foot and robot plate fit?](play_and_tolerances.md#do-body-foot-and-robot-plate-fit) | 7 of 9 places are right in 95 of 100 hands or more. Work by hand: Hand stands straight on the robot and Rail: four dowels go in | final |
| [Can a shop make the parts within the drawing?](play_and_tolerances.md#can-a-shop-make-the-parts-within-the-drawing) | 65 of 75 sizes come out right in 95 of 100 parts or more | final |
| [Does every joint go together?](play_and_tolerances.md#does-every-joint-go-together) | 269 fit, 139 are tight, 5 are wrong | final |

## Picking parts

No final result yet. Still to do: [How many parts do the hands take out of a container?](picking.md#how-many-parts-do-the-hands-take-out-of-a-container) · [How many parts come out of the low bin?](picking.md#how-many-parts-come-out-of-the-low-bin) · [How many parts come out of the deep bin?](picking.md#how-many-parts-come-out-of-the-deep-bin) · [How many parts come out of the small box?](picking.md#how-many-parts-come-out-of-the-small-box) · [How many parts come out of the large box?](picking.md#how-many-parts-come-out-of-the-large-box) · [Why do parts stay behind?](picking.md#why-do-parts-stay-behind) · [How many grips fail, and why?](picking.md#how-many-grips-fail-and-why) · [How long does one pick take?](picking.md#how-long-does-one-pick-take) · [Does the hand overload the robot flange?](picking.md#does-the-hand-overload-the-robot-flange) · [How well does OLGA Rail pick small parts from a tray?](picking.md#how-well-does-olga-rail-pick-small-parts-from-a-tray) · [Do longer fingers pick more?](picking.md#do-longer-fingers-pick-more) · [Does the simulated hand behave like the calculated one?](picking.md#does-the-simulated-hand-behave-like-the-calculated-one) · [Would other finger shapes pick more?](picking.md#would-other-finger-shapes-pick-more)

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
| [What does the brake on the board do when the power goes away?](control_and_electronics.md#what-does-the-brake-on-the-board-do-when-the-power-goes-away) | it slows the fingers from 969 to 63 mm/s | final |

Final run still to do: [How hard is the first touch?](control_and_electronics.md#how-hard-is-the-first-touch) · [Does the hand grip as hard as we ask?](control_and_electronics.md#does-the-hand-grip-as-hard-as-we-ask) · [Is the board drawn without a mistake?](control_and_electronics.md#is-the-board-drawn-without-a-mistake) · [Does the control program do what it should?](control_and_electronics.md#does-the-control-program-do-what-it-should) · [Does the software get through a whole day?](control_and_electronics.md#does-the-software-get-through-a-whole-day) · [Do the models for robot programs move like the hands?](control_and_electronics.md#do-the-models-for-robot-programs-move-like-the-hands)

## Words

| Word | Meaning |
|---|---|
| final | made with the parts of today |
| older parts | a part has changed since the run, or it was not the final run. The page shows no number from it. Only a study that explains a change is shown, with a clear mark |
| still to do | the run has no result file yet |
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
python tools/results.py
python tools/results.py --check
```

The first line reads all result files and writes these pages and charts. It starts no simulation. The second line changes nothing and says which page is older than its data. More: [tools](../../tools/README.md).

The same facts for programs, for example for the website: [records.json](records.json).

<!-- text 206fbf0e9484 -->
