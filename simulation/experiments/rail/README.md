# Which size matters on OLGA Rail?

> **Status: calculated, nothing was measured.** These experiments ran in a computer. They show what our model believes. Only a real hand can say if the model is right.

**The question.** You want to change something on [OLGA Rail](../../../mechanical/rail/DESIGN.md): a thicker jaw, a bigger rail, a stronger spring. What do you gain, what do you lose, and did we choose good values?

**The short answer**

- **Keep the design as it is.** We found no change that is worth a new layout before the first hand is built.
- **Finger length and body depth** decide how much the fingertip gives way from the side. A bigger rail helps mostly because the body gets deeper with it. Jaw and block spacing matter much less.
- **Gear and springs** decide grip and heat. A smaller gear is better for both, but it does not fit into this jaw.
- **The springs sit right at their wear limit** (margin 1.03). Cut them one coil too long, never too short.

## What we changed

| What | Low | As designed | High |
|---|---:|---:|---:|
| Jaw plate, thickness | 4.6 mm | 5.2 mm | 5.8 mm |
| Distance between the two rail blocks | 36 mm | 40 mm | 44 mm |
| Rail and blocks (MGN12C makes the hand 6 mm deeper and 7 mm taller) | MGN9C | MGN9C | MGN12C |
| Finger length | 62 mm | 62 mm | 80 mm |
| Body depth, front to rear | 70 mm | 72 mm | 74 mm |
| Gear, teeth | 22 | 24 | 26 |
| Springs, coils of the thick one | 49 | 54 | 59 |

The thin spring gets longer or shorter in the same proportion.

**The plan.** Trying every combination takes 128 runs. We took 16 well chosen ones, plus the hand as designed. Experts call it a 2^(7-3) fractional factorial of resolution IV: the effect of one size is never mixed up with another size or with a pair of sizes. Pairs are mixed with other pairs. The runs are in [data/drive.csv](data/drive.csv).

## What each change does

Average over the 16 runs. "10 % more" is the straight line between low and high. Rail, finger and body show a real step.

<!-- table effects -->
| Answer | As designed | 10 % thicker jaw plate | 10 % more block spacing | MGN12C instead of MGN9C | 80 mm finger instead of 62 | 2 mm deeper body | 10 % more gear teeth | 10 % more spring coils |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Grip for hours, hand closed, N | 61.9 | 0 | 0 | 0 | 0 | 0 | −4.2 | −5.0 |
| Grip without power, closed, N | 21.8 | 0 | 0 | 0 | 0 | 0 | 0 | −5.0 |
| Torque to wait wide open, N m | 1.33 | 0 | 0 | 0 | 0 | 0 | +0.13 | −0.21 |
| Widest opening to wait for ever, mm | 91 | 0 | 0 | 0 | 0 | 0 | −18 | +31 |
| Time for the full stroke, motor at 120 rpm, s | 0.49 | 0 | 0 | 0 | 0 | 0 | −0.04 | 0 |
| Play in the grip direction, springs not counted, mm | 0.23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Play from the side, mm | 0.089 | 0 | −0.001 | −0.019 | +0.018 | 0 | 0 | 0 |
| Give at 50 N grip, mm | 0.211 | −0.008 | −0.005 | −0.025 | +0.086 | −0.003 | +0.001 | 0 |
| Give at 50 N from the side, mm | 1.20 | −0.03 | −0.01 | −0.32 | +0.48 | −0.12 | 0 | 0 |
| Margin of the shells | 1.29 | 0 | +0.01 | +0.29 | −0.19 | +0.15 | 0 | 0 |
| Margin of the jaw | 1.15 | +0.15 | −0.02 | +0.46 | −0.15 | 0 | 0 | 0 |
| Margin of the springs | 1.03 | 0 | 0 | 0 | 0 | 0 | 0 | +0.14 |
| Mass, g | 1399 | +6 | +3 | +246 | +30 | +24 | +7 | 0 |
<!-- /table -->

- **Margin** is the allowed stress divided by the calculated one. Above 1 is inside our limits. The worst load counts.
- **Shells:** 100 N grip, 50 N from the side in both directions, both together, and one finger alone with 208 N. The worst one is always 50 N from the side.
- **Jaw:** 100 N grip with 50 N from the side, and one finger alone with 208 N. That is what `torque_limit_one_printed_finger` in [motion.json](../../../mechanical/rail/motion.json) allows. One finger alone is always the worst.
- **Springs:** wear, and 45 % of the tensile strength.
- **Grip for hours** is what the motor can hold with 1.05 N m without getting too warm.
- **Give from the side** counts jaw, blocks, body and finger, hand wide open.
- **Play in the grip direction** is with one shim. Two shims take 0.08 mm away. While the springs press on the teeth you feel only about 0.02 mm.
- The 80 mm finger still grips with 100 N. Its own margin stays 2.1.
- A value of ±0.02 in a margin is smaller than the error of the method.

## 1. Stiff from the side: finger and body

![Bars: a finger of 80 instead of 62 mm adds 0.48 mm of give, MGN12C rails with a deeper hand take 0.32 mm away, a body of 74 instead of 70 mm takes 0.24 mm away, everything else less than 0.1 mm](side_stiffness.png)

About 60 % of the movement comes from the printed body, 35 % from jaw and blocks. The bars are averages of both finger lengths.

**Bigger rail or only a deeper body?** An MGN12C rail is 3 mm higher, so the hand gets 6 mm deeper. We compared two hands of the same depth:

| Hand with 62 mm fingers | Depth | Give at 50 N from the side | More mass |
|---|---:|---:|---:|
| As designed, MGN9C | 72 mm | 1.20 mm | |
| Deeper body, MGN9C | 78 mm | 0.98 mm | 66 g |
| MGN12C | 78 mm | 0.95 mm | 246 g |

So the plastic does the work. The bigger rail alone brings 0.03 mm.

![Two lines: the give and the stress fall when the body gets deeper from 70 to 80 mm](body_depth.png)

The first millimeters help most. With the 62 mm finger a body of 76 mm gives 1.04 mm instead of 1.20, and the stress at the lower corner of the side window drops by 20 %.

**Long finger:** with 80 mm and 50 N from the side the tip moves 1.74 mm. Our goal is 1.5 at most. The corner of the window is then at 7.2 to 8.1 of the 8 MPa we allow. Stay below about 43 N from the side with this finger.

## 2. Grip and heat: gear and springs

![Three lines, one for each gear: a smaller gear gives more grip and lets the hand wait wider open](gear_and_springs.png)

- **Springs** move you along a line. Shorter springs grip more without power, but the motor must fight them when the hand is open. With 52 coils or fewer they are over the limit for endless use. With 50 or fewer they may also stay longer for good.
- **Gear** moves you to another line. 20 teeth would hold 70 N for hours when closed, instead of 62, and could wait 128 mm open instead of 91.
- **What does the smaller gear cost?** With the motor at 120 rpm the stroke would take 0.58 s instead of 0.49. But our firmware moves a finger with 125 mm/s at most and starts softly. That takes about 0.7 s with both gears. The hit on the open stop in the slow zone grows from 158 to 188 N, so the slow zone would have to be slower.
- **Why not 20 teeth then?** Both racks would have to move 2 mm inward. The rack screws would then miss the metal of the jaw plate, and the springs are in the way of moving the plate too. That is a new jaw, not a new gear.

## 3. Single questions

| Question | Answer (calculated) |
|---|---|
| Front and rear wall 3.0 instead of 2.4 mm? | No. 7 g more, give and stress change by 1 % or less |
| Rounder corner of the side window, 3.5 instead of 2.5 mm? | Stress there 10 % lower, but the jaw passes with only about 0.4 mm of air instead of 0.7. Not needed for 50 N |
| Blocks with a little more preload (Z1 instead of Z0)? | 0.04 mm less give from the side, no extra weight. They run a bit heavier and want flatter seats |
| 1 mm more rubber on the open stop? | The hit in the slow zone drops from 158 to 136 N. At full speed from 681 to 523 N, still far too much. There is no room for it: the wall behind the rubber is only 2.4 mm at its thinnest place. So the slow zone stays necessary |
| 1 mm more rubber on the closed stop? | Nearly nothing: 261 to 258 N. There the push of motor and springs counts, not the speed |

**The closed stop.** The wall behind it is inside our limits up to 168 N. The jaw arrives with 30 rpm, that alone gives about 85 N. Then the firmware raises its force slowly, up to about 104 N at the wall. That is fine. A motor that pushes with 2.4 N m in the very first moment would give 261 N. So if you write your own firmware: 1.2 N m at most near the closed stop until the hand stands still.

## Should the design change?

No. For the hand as designed all margins we looked at are above 1. The smallest are the springs (1.03), the jaw when one finger is blocked alone (1.1) and the shells with 50 N from the side (1.1 to 1.3). Loads that are over our limits, like 100 N from the side, are in the [strength table](../../../mechanical/rail/DESIGN.md#strength-of-the-body). If somebody draws a new version:

1. Make the **body** deeper first: 76 mm costs about 44 g of plastic. It needs longer screws through both halves, and the camera bracket and OLGA Link share the 72 mm.
2. Then look at a **gear with 20 teeth**, together with a new place for racks and springs. It would reach 70 N for hours with a closed hand.
3. Do not spend money on bigger rails or a wider block spacing.
4. Do not make the **jaw plate** thinner than 5.2 mm. At 4.6 one finger alone brings the jaw to its limit (margin 0.96 to 1.03).

**What it costs**

| Change | Extra cost |
|---|---|
| Bigger rails | about C$20 for four sets of rail and block. We only know the price of the longer MGN12H |
| Deeper body, 4 mm | about C$3 of filament |
| 80 mm finger | about C$2 of filament for two |
| Jaw, gear, springs | nearly the same price |

## How far to trust this

- **Good for comparing, weaker for exact values.** With a finer mesh the corner of the window got 3 to 7 % more stress, the jaw stayed within 7 %. The give changed by less than 1 %.
- **The body is a simplified model.** Small holes, nut slots and the cable saddle are left out. It gives 1.20 mm from the side, the [bigger model](../../../mechanical/rail/DESIGN.md#strength-of-the-body) of the design 1.24. The bigger model also has 12 % more stress at the window corner. So read a margin of 1.29 as 1.15.
- **Only the open hand** was calculated for the body, because the design found it the worst position. The jaw was calculated closed and open.
- **MGN12C was drawn only as far as needed:** jaw, rail seat, lip, window and outside. It touches nothing between closed and open. Screws, deck and springs were not worked out.
- **A wider block spacing** makes the hand 2 mm wider for every millimeter. That plastic is not in the model and not in the mass.
- **Another gear** needs another body depth or other places for the racks. We only calculated force, heat, speed and the weight of the gear.
- **A jaw of 4.6 or 5.8 mm does not fit without other screws.** At 4.6 the M3 x 8 would go 3.2 mm into the block, 3.0 is the limit. At 5.8 the plate comes within 0.2 mm of the spring.
- **Not in the plan:** loads that are held for hours in the plastic, pressing the hand on a table, a hard hit on a stop, wear, gaps under screws, bad prints.
- **Weak inputs:** the heat model is simple, and PET-CF strength is a careful guess until test bars are pulled.
- **One surprise:** a 10 % deeper body looked far better than it is when we drew a straight line through two points. The finer steps showed the curve. That is why the table shows 2 mm.

## Run it again

You need the Python packages of [simulation/fea](../../fea/README.md). Start it in this folder:

```
python experiments.py jaw body fine side
python experiments.py drive report
```

The first line takes about 40 minutes and 3 GB of memory. No model has more than 299,000 unknowns. Finished rows are kept, so you can stop and start again. After the CAD has changed, delete the folder `data/` first. The files in `mechanical/` are only read.

| File | What is in it |
|---|---|
| `data/drive.csv` | all answers of the 17 runs |
| `data/effects.csv` | effect of every size, also what pairs do |
| `data/fine_drive.csv`, `data/stops.csv` | gears and spring lengths, rubber stops |
| `data/jaw.csv`, `data/body.csv` | strength of 9 jaws and 14 bodies |
| `data/side_jaw.csv`, `data/side_body.csv` | the single questions and the mesh check |
