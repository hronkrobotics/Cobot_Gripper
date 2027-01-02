<!-- written by python dev/tools/results.py, do not edit by hand -->
# Results: what we calculated, and what came out

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[Front page](../../README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

Every calculation and every simulation of the three hands has a record here. A record begins with the answer for a builder and a chart. Then it says how far to trust it. The settings, the raw data and the command are folded in below. OLGA Link is always orange, OLGA Rail always blue, OLGA Iris always purple.

**63 records: 51 final, 12 with older parts, earlier parts or a short trial.** The state is beside every answer. What was never run is one short list on the page about [picking](picking.md#not-run-yet).

All data and tests in one document, with every table: [data book, PDF](../report/OLGA_data_book.pdf).

## The most important charts

[Does the robot put round parts on their marks?](round_parts.md#does-the-robot-put-round-parts-on-their-marks)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_marks_dark.svg">
  <img src="img/round_marks_light.svg" width="520" alt="Three squares seen from above, one for each hand, with the mark in the middle. OLGA Link: 111 of 180 tubes inside the ring of 3 mm, the furthest 5.9 mm off. OLGA Rail: 111 of 180 tubes inside the ring of 3 mm, the furthest 5.9 mm off. OLGA Iris: 179 of 180 tubes inside the ring of 3 mm, the furthest 0.4 mm off.">
</picture>
</p>

[Does the grip pull a round part to the middle of the hand?](round_parts.md#does-the-grip-pull-a-round-part-to-the-middle-of-the-hand)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/round_centre_dark.svg">
  <img src="img/round_centre_light.svg" width="520" alt="Two rows of three squares, seen from above. Tube 4 mm off the middle before the grip, worst place after it: OLGA Link 4.0 mm, OLGA Rail 4.0 mm, OLGA Iris 0.1 mm. Tube 8 mm off the middle before the grip, worst place after it: OLGA Link 8.0 mm, OLGA Rail 8.0 mm, OLGA Iris 7.4 mm.">
</picture>
</p>

[Do the parts of OLGA Rail hold?](strength.md#do-the-parts-of-olga-rail-hold)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/strength_rail_daily_dark.svg">
  <img src="img/strength_rail_daily_light.svg" width="520" alt="OLGA Rail. Work: 2 of 31 parts are over our limit. Used share of the limit: front shell 103% (only the springs, always), back shell 101% (only the springs, always), thick spring 100% (only the springs, always), inserts behind the rails 92% (50 N side, long finger), thin spring 87% (only the springs, always), jaw 63% (grip 100 N, long finger), 80 mm finger 54% (grip 70 N for hours), 62 mm finger 51% (grip 70 N for hours).">
</picture>
</p>

[Which hand grips how hard, and which one is gentle to a thin tube?](grip_and_motion.md#which-hand-grips-how-hard-and-which-one-is-gentle-to-a-thin-tube)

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

[How much play does a fingertip have?](play_and_tolerances.md#how-much-play-does-a-fingertip-have)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/play_dark.svg">
  <img src="img/play_light.svg" width="520" alt="While the springs press: OLGA Link 0.05 mm, OLGA Rail 0.02 mm, OLGA Iris 0.32 mm; Springs do not press: OLGA Link 0.53 mm, OLGA Rail 0.27 mm, OLGA Iris 0.74 mm.">
</picture>
</p>

[How many parts do the hands take out of a bin?](picking.md#how-many-parts-do-the-hands-take-out-of-a-bin)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/picking_moved_dark.svg">
  <img src="img/picking_moved_light.svg" width="520" alt="Parts moved: OLGA Link 24 to 80%, OLGA Rail 3 to 76%, OLGA Iris 0 to 17%. Low bin, 55 mm high: OLGA Link 80 percent, OLGA Rail 76 percent, OLGA Iris 17 percent; Deep bin, 120 mm high: OLGA Link 24 percent, OLGA Rail 3 percent, OLGA Iris 0 percent.">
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
| [Do the parts of OLGA Rail hold?](strength.md#do-the-parts-of-olga-rail-hold) | at work the weakest part, the front shell, uses 103 % of our limit, and 2 loads are over it. Too much: 7 loads from stops, mounting and accidents | final |
| [Do the parts of OLGA Link hold?](strength.md#do-the-parts-of-olga-link-hold) | at work the weakest part, the outer arm at its pins, uses 129 % of our limit, and 6 loads are over it. Too much: 4 loads from stops, mounting and accidents | final |
| [Do the parts of OLGA Iris hold?](strength.md#do-the-parts-of-olga-iris-hold) | at work the weakest part, the arm, uses 172 % of our limit, and 3 loads are over it. Too much: 11 loads from stops, mounting and accidents | final |
| [How far does a fingertip give way?](strength.md#how-far-does-a-fingertip-give-way) | OLGA Rail 0.21 mm in the grip and 1.1 mm from the side, at 50 N, OLGA Link 2.2 mm in the grip and 1.7 mm from the side, at 50 N, OLGA Iris 0.95 mm in the grip and 1.6 mm from the side, at 50 N | final |
| [Does our strength program calculate correctly?](strength.md#does-our-strength-program-calculate-correctly) | 70 of 70 checks passed | final |

## Design experiments

| Question | Answer, calculated | State |
|---|---|---|
| [Which size decides what on OLGA Rail?](design_experiments.md#which-size-decides-what-on-olga-rail) | give from the side: the finger length and the size of the rail; grip for hours: the springs and the gear; margin of the jaw: the size of the rail | final |
| [What makes OLGA Rail stiffer and stronger?](design_experiments.md#what-makes-olga-rail-stiffer-and-stronger) | only a deeper body, 78 mm, not 72: 0.98 mm, as designed: 1.20 mm at 50 N from the side | final |
| [Did we choose the best gear and springs for OLGA Rail?](design_experiments.md#did-we-choose-the-best-gear-and-springs-for-olga-rail) | no spring that lasts grips more with this gear: 62 N for hours | final |
| [How hard does OLGA Rail hit its closed stop?](design_experiments.md#how-hard-does-olga-rail-hit-its-closed-stop) | 116 N at most with our firmware, the wall takes about 224 N | final |
| [Was OLGA Iris drawn with good sizes?](design_experiments.md#was-olga-iris-drawn-with-good-sizes) | teeth 18 mm wide would give each finger 5 N more. In the same width no other gears hold more than 25 N for hours, the chosen ones hold 24 N | final |
| [Which springs should OLGA Iris have?](design_experiments.md#which-springs-should-olga-iris-have) | as designed 4.9 N on each finger without power, wound further 6.3 N, a softer and longer one 9.0 N | final |
| [Which size decides what on OLGA Link?](design_experiments.md#which-size-decides-what-on-olga-link) | grip for hours: the slope of the cam; grip without power: the spring; stress in the arms: the arm width and the arm walls; give from the side: the finger length | older parts |
| [Did we choose the best spring and cam for OLGA Link?](design_experiments.md#did-we-choose-the-best-spring-and-cam-for-olga-link) | no other cam that can be made grips more: 68 N for hours | older parts |
| [How thick must the arms of OLGA Link be?](design_experiments.md#how-thick-must-the-arms-of-olga-link-be) | thicker and wider arms help, but not enough: 18.3 MPa with the thickest wall, our limit is 16 MPa | older parts |
| [What makes the shells of OLGA Link strong enough?](design_experiments.md#what-makes-the-shells-of-olga-link-strong-enough) | both fingers 7.1 MPa, one finger alone 20.7 MPa, our limit is 16 MPa | older parts |
| [Which size decides what on OLGA Iris?](design_experiments.md#which-size-decides-what-on-olga-iris) | grip: the width of the teeth and the module of the teeth; grip without power: how far the springs are wound; largest opening: the distance of the pivots from the middle; width of the hand: the distance of the pivots from the middle; stress in the arms: the height of the arms and the thickness of the fingers | older parts |

## Grip and motion

| Question | Answer, calculated | State |
|---|---|---|
| [Which hand grips how hard, and which one is gentle to a thin tube?](grip_and_motion.md#which-hand-grips-how-hard-and-which-one-is-gentle-to-a-thin-tube) | all fingers together, for hours on a part of 80 mm: OLGA Link 97 N, OLGA Rail 160 N, OLGA Iris 81 N. Three fingers bend a thin tube 2.5 times less than two | final |
| [How hard do the hands grip?](grip_and_motion.md#how-hard-do-the-hands-grip) | each finger for hours on a part of 80 mm: OLGA Link 48 N, OLGA Rail 80 N, OLGA Iris 27 N | final |
| [How far open may a hand wait for hours?](grip_and_motion.md#how-far-open-may-a-hand-wait-for-hours) | OLGA Link up to about 60 mm, or parked at 140 mm, OLGA Rail up to about 90 mm, OLGA Iris at 12 mm or less, because it can snap shut and not because of the heat | final |
| [How fast do the hands open and close?](grip_and_motion.md#how-fast-do-the-hands-open-and-close) | full stroke, open and close: OLGA Link 0.6 s and 1.1 s, OLGA Rail 0.7 s and 1.4 s, OLGA Iris 1.1 s and 1.1 s | final |
| [What happens when the power goes away?](grip_and_motion.md#what-happens-when-the-power-goes-away) | an open hand closes in 0.7 s (OLGA Link), 1.2 s (OLGA Rail) when the brake works | final |
| [How warm does a hand get?](grip_and_motion.md#how-warm-does-a-hand-get) | after hours at 50 N: 38 °C (OLGA Link), 39 °C (OLGA Rail) | final |
| [How long can OLGA Iris hold, and what does it do without power?](grip_and_motion.md#how-long-can-olga-iris-hold-and-what-does-it-do-without-power) | for hours, the motor stays cool enough. Without power an open hand shuts in 1.0 to 1.4 s | final |

## Play and tolerances

| Question | Answer, calculated | State |
|---|---|---|
| [How much play does a fingertip have?](play_and_tolerances.md#how-much-play-does-a-fingertip-have) | with the springs OLGA Link 0.05 mm, OLGA Rail 0.02 mm, OLGA Iris 0.32 mm. Without them 0.53 mm, 0.27 mm, 0.74 mm | final |
| [Can the teeth of OLGA Iris jam, and how much play is left?](play_and_tolerances.md#can-the-teeth-of-olga-iris-jam-and-how-much-play-is-left) | the teeth jam in fewer than 1 of 1000 hands. A fingertip has 0.31 mm of play while its spring presses | final |
| [Do the three fingers of OLGA Iris close together?](play_and_tolerances.md#do-the-three-fingers-of-olga-iris-close-together) | the last finger touches 0.4 mm after the first. A held part lies 0.3 mm beside the axis of the hand | final |
| [Does OLGA Rail go together when no size is exact?](play_and_tolerances.md#does-olga-rail-go-together-when-no-size-is-exact) | 11 of 12 places are right in 95 of 100 hands or more. Work by hand: Gear runs true | final |
| [Does OLGA Iris go together when no size is exact?](play_and_tolerances.md#does-olga-iris-go-together-when-no-size-is-exact) | work by hand in a typical hand: 14 places straight from the printer, 1 place after the test coupon | final |
| [Can a shop make the parts within the drawing?](play_and_tolerances.md#can-a-shop-make-the-parts-within-the-drawing) | 81 of 95 sizes come out right in 95 of 100 parts or more | final |
| [Does OLGA Link go together when no size is exact?](play_and_tolerances.md#does-olga-link-go-together-when-no-size-is-exact) | 11 of 14 places are right in 95 of 100 hands or more. Work by hand: Bearing 688 goes into its seat, Pin 8 x 12 free of the front shell and End play of an outer arm | older parts |
| [Do body, foot and robot plate fit?](play_and_tolerances.md#do-body-foot-and-robot-plate-fit) | 7 of 9 places are right in 95 of 100 hands or more. Work by hand: Hand stands straight on the robot and Rail: four dowels go in | older parts |
| [Does every joint go together?](play_and_tolerances.md#does-every-joint-go-together) | 272 fit, 137 are tight, 5 are wrong | older parts |

## Picking parts

| Question | Answer, calculated | State |
|---|---|---|
| [How many parts do the hands take out of a bin?](picking.md#how-many-parts-do-the-hands-take-out-of-a-bin) | OLGA Link 80 % (low bin) and 24 % (deep bin), OLGA Rail 76 % (low bin) and 3 % (deep bin), OLGA Iris 17 % (low bin) and 0 % (deep bin) | final |
| [Which parts come out of the low bin?](picking.md#which-parts-come-out-of-the-low-bin) | OLGA Link 80 % of the parts, OLGA Rail 76 % of the parts, OLGA Iris 17 % of the parts | final |
| [Which parts come out of the deep bin?](picking.md#which-parts-come-out-of-the-deep-bin) | OLGA Link 24 % of the parts, OLGA Rail 3 % of the parts, OLGA Iris 0 % of the parts | final |
| [Why do parts stay behind?](picking.md#why-do-parts-stay-behind) | most often: the wall is in the way | final |
| [How many grips fail, and why?](picking.md#how-many-grips-fail-and-why) | OLGA Link 498 of 499 grips worked, OLGA Rail 380 of 380 grips worked, OLGA Iris 85 of 108 grips worked | final |
| [How long does one pick take?](picking.md#how-long-does-one-pick-take) | 5.0 to 6.1 s for one pick, middle value | final |
| [Does the hand overload the robot flange?](picking.md#does-the-hand-overload-the-robot-flange) | OLGA Link 2.93 of 2.35 N m with the heaviest part, OLGA Rail 2.30 of 2.35 N m with the heaviest part, OLGA Iris 2.36 of 2.35 N m with the heaviest part | final |
| [How well do the hands pick small parts from a tray?](picking.md#how-well-do-the-hands-pick-small-parts-from-a-tray) | OLGA Rail 480 of 480 parts moved, OLGA Iris 356 of 480 parts moved | final |
| [Does the simulated hand behave like the calculated one?](picking.md#does-the-simulated-hand-behave-like-the-calculated-one) | OLGA Link 11 of 13 checks, OLGA Rail 13 of 13 checks and OLGA Iris 13 of 13 checks | final |
| [Does it help when the hand may lean?](picking.md#does-it-help-when-the-hand-may-lean) | yes in most containers: OLGA Link 27 to 68 % in the deep bin, OLGA Rail 5 to 7 % in the deep bin | short trial |
| [Do longer fingers pick more?](picking.md#do-longer-fingers-pick-more) | OLGA Link +1.2 parts per run (deep bin), OLGA Rail +1.6 parts per run (deep bin), OLGA Link +0.1 parts per run (400 x 300), OLGA Rail +1.1 parts per run (400 x 300) | short trial |
| [Would other finger shapes pick more?](picking.md#would-other-finger-shapes-pick-more) | OLGA Link +0.5 parts per run with v1, OLGA Link +0.8 parts per run with v2, OLGA Rail +0.8 parts per run with v1, OLGA Rail +0.2 parts per run with v2 | earlier parts and program |

## Round parts

| Question | Answer, calculated | State |
|---|---|---|
| [Does the robot put round parts on their marks?](round_parts.md#does-the-robot-put-round-parts-on-their-marks) | With 25 mm between the tubes: Iris 179, Link 111, Rail 111 of 180 within 3 mm of the mark | final |
| [Does the grip pull a round part to the middle of the hand?](round_parts.md#does-the-grip-pull-a-round-part-to-the-middle-of-the-hand) | Iris yes, up to 6 mm off (40 mm tube). Link and Rail only in one direction | final |
| [How hard can you pull before a round part slips?](round_parts.md#how-hard-can-you-pull-before-a-round-part-slips) | Weakest direction, 40 mm tube: Link 22 N, Rail 26 N, Iris 54 N | final |
| [How close together may round parts stand?](round_parts.md#how-close-together-may-round-parts-stand) | 40 mm tubes in a square pattern: Iris 24 mm, Link and Rail 15 mm. In a honeycomb Iris needs less | final |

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
| [How hard is the first touch?](control_and_electronics.md#how-hard-is-the-first-touch) | 10 N asked, closing with 100 mm/s: OLGA Link 21 N, OLGA Rail 24 N, OLGA Iris 24 N | final |
| [Does the hand grip as hard as we ask?](control_and_electronics.md#does-the-hand-grip-as-hard-as-we-ask) | 10 N asked: OLGA Link 10.4 N, OLGA Rail 10.5 N, OLGA Iris 10.3 N | final |
| [Is the board drawn without a mistake?](control_and_electronics.md#is-the-board-drawn-without-a-mistake) | 52 of 52 checks passed | final |
| [Do the programs do what they should?](control_and_electronics.md#do-the-programs-do-what-they-should) | 776 of 776 tests passed | final |
| [Does the software get through a whole day?](control_and_electronics.md#does-the-software-get-through-a-whole-day) | yes, 11,649 comparisons and no difference | final |
| [Do the models for robot programs move like the hands?](control_and_electronics.md#do-the-models-for-robot-programs-move-like-the-hands) | OLGA Link: 32 of 32 checks passed, OLGA Rail: 31 of 31 checks passed, OLGA Iris: 32 of 32 checks passed | final |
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

<!-- text 913883740159 -->
