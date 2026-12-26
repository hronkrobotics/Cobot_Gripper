# Which size matters on OLGA Rail?

> **Status: calculated, nothing was measured.** These experiments ran in a computer. They show what our model believes. Only a real hand can say if the model is right.

All runs were repeated on December 25, 2026 with the final CAD: thicker closed end walls, thinner closed rubber stops. The effects in the table stayed the same, except for the last digit. The play in the grip direction now counts the tolerances of the parts, 0.27 mm instead of 0.23. New are the hit on the closed stop and what the wall behind it can take, see [single questions](#3-single-questions), and a closer look at the jaw [beside the rack screw](#the-rack-screw).

**The question.** You want to change something on [OLGA Rail](../../../../mechanical/rail/DESIGN.md): a thicker jaw, a bigger rail, a stronger spring. What do you gain, what do you lose, and did we choose good values?

**The short answer**

- **Keep the design as it is.** We found no change that is worth a new layout before the first hand is built.
- **Finger length and body depth** decide how much the fingertip gives way from the side. A bigger rail helps mostly because the body gets deeper with it. Jaw and block spacing matter much less.
- **Gear and springs** decide grip and heat. A smaller gear is better for both, but it does not fit into this jaw.
- **The springs sit right at their wear limit** (margin 1.028). Cut them one coil too long, never too short.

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
| Play in the grip direction, springs not counted, mm | 0.27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Play from the side, mm | 0.089 | 0 | −0.001 | −0.019 | +0.018 | 0 | 0 | 0 |
| Give at 50 N grip, mm | 0.211 | −0.008 | −0.005 | −0.025 | +0.087 | −0.003 | +0.001 | 0 |
| Give at 50 N from the side, mm | 1.20 | −0.03 | −0.01 | −0.32 | +0.48 | −0.12 | 0 | 0 |
| Margin of the shells | 1.30 | 0 | +0.01 | +0.30 | −0.19 | +0.16 | 0 | 0 |
| Margin of the jaw | 1.15 | +0.15 | −0.02 | +0.46 | −0.15 | 0 | 0 | 0 |
| Margin of the springs | 1.03 | 0 | 0 | 0 | 0 | 0 | 0 | +0.14 |
| Mass, g | 1399 | +6 | +3 | +245 | +30 | +24 | +7 | 0 |
<!-- /table -->

- **Margin** is the allowed stress divided by the calculated one. Above 1 is inside our limits. The worst load counts.
- **Shells:** 100 N grip, 50 N from the side in both directions, both together, and one finger alone with 208 N. The worst one is always 50 N from the side.
- **Jaw:** 100 N grip with 50 N from the side, and one finger alone with 208 N. That is what `torque_limit_one_printed_finger` in [motion.json](../../../../mechanical/rail/motion.json) allows. One finger alone is always the worst. This row leaves out everything closer than 1.8 mm to a screw joint. The [final strength run](../../fea/olga/results/rail.md) looks closer, from 1.0 mm on, and finds 151 MPa beside a screw of the rack, a margin of 0.9. So use this row to compare, not as the last word. More about it in [the rack screw](#the-rack-screw).
- **Springs:** wear, and 45 % of the tensile strength.
- **Grip for hours** is what the motor can hold with 1.05 N m without getting too warm.
- **Give from the side** counts jaw, blocks, body and finger, hand wide open.
- **Play in the grip direction** is the usual value when the shims are set as the building guide says. One more shim on all screws of a jaw takes 0.07 mm away. While the springs press on the teeth you feel only about 0.02 mm.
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
| MGN12C | 78 mm | 0.96 mm | 245 g |

So the plastic does the work. The bigger rail alone brings 0.03 mm.

![Two lines: the give and the stress fall when the body gets deeper from 70 to 80 mm](body_depth.png)

The first millimeters help most. With the 62 mm finger a body of 76 mm gives 1.04 mm instead of 1.20, and the stress at the lower corner of the side window drops by 20 %.

**Long finger:** with 80 mm and 50 N from the side the tip moves 1.74 mm. Our goal is 1.5 at most. Stay below about 43 N from the side with this finger, then it moves 1.5 mm. The stress is not the reason: at 50 N the corner of the window is at 7.1 of the 8 MPa we allow. The inserts behind the rails are closer to their limit, 228 of 250 N in the [final strength run](../../fea/olga/results/rail.md).

## 2. Grip and heat: gear and springs

![Three lines, one for each gear: a smaller gear gives more grip and lets the hand wait wider open](gear_and_springs.png)

- **Springs** move you along a line. Shorter springs grip more without power, but the motor must fight them when the hand is open. With 52 coils or fewer they are over the limit for endless use. With 50 or fewer they may also stay longer for good.
- **Gear** moves you to another line. 20 teeth would hold 70 N for hours when closed, instead of 62, and could wait 128 mm open instead of 91.
- **What does the smaller gear cost?** With the motor at 120 rpm the stroke would take 0.58 s instead of 0.49. But our firmware moves a finger with 125 mm/s at most and starts softly. That takes about 0.7 s with both gears. The hit on the open stop in the slow zone grows from 158 to 188 N. That is right at our limit for the wall behind it, so the slow zone would have to be slower.
- **Why not 20 teeth then?** Both racks would have to move 2 mm inward. The rack screws would then miss the metal of the jaw plate, and the springs are in the way of moving the plate too. That is a new jaw, not a new gear.

## 3. Single questions

| Question | Answer (calculated) |
|---|---|
| Front and rear wall 3.0 instead of 2.4 mm? | No. 7 g more, and with 50 N from the side give and highest stress change by 1 % or less |
| Rounder corner of the side window, 3.5 instead of 2.5 mm? | Stress there 9 % lower, but the jaw passes with only about 0.4 mm of air instead of 0.7. Not needed for 50 N |
| Blocks with a little more preload (Z1 instead of Z0)? | 0.04 mm less give from the side, no extra weight. They run a bit heavier and want flatter seats |
| 1 mm more rubber on the open stop? | The hit in the slow zone drops from 158 to 136 N. At full speed from 681 to 523 N, still far too much. There is no room for it: the wall behind the rubber is only 2.4 mm at its thinnest place. So the slow zone stays necessary |
| 1 mm more rubber on the closed stop? | Little: 280 to 268 N, with 2.4 N m. There the push of motor and springs counts more than the speed. And there is no room for it: the rubber already fills the gap to the thicker wall |

**The closed stop.** Only a hand without fingers hits it hard. With fingers the pads meet 0.8 mm earlier. The wall behind it is thicker now and stays inside our limits up to about 235 N ([final strength run](../../fea/olga/results/rail.md)). The rubber in front of it is thinner, 2.0 mm. A jaw that arrives with 30 rpm hits it like this:

| Torque from the first moment on | Hit | Inside our limit of 235 N? |
|---|---:|---|
| 0, only the springs push | 116 N | yes |
| 1.0 N m | 176 N | yes |
| 1.5 N m | 211 N | yes |
| 1.8 N m | 233 N | just |
| 2.4 N m, the most that `near_the_stops` in motion.json allows | 280 N | no, 1.2 times the limit |

**What our firmware does there.** It does not raise its force at this stop. When it touches something below 1 mm of opening, it takes that as "closed on nothing" and lets go. Then only the springs push. We let the real controller code close a simulated hand without fingers, 48 times, with softer and stiffer rubber and teeth. The hit was 24 to 116 N, then 16 N stayed. It made no difference if 20 or 100 N of grip were asked for. An earlier version of this page said that the force rises to 104 N there. That was wrong.

If you write your own firmware: 1.8 N m at most near the closed stop until the hand stands still, better 1.5.

### The rack screw

One finger alone with 208 N gives the highest stress of the jaw right beside a screw of the rack. We ran four jaws again and counted the stress from 1.0 mm beside the joint on, like the final strength run. Hand closed, 130 MPa are allowed, 276 is yield:

| Jaw | Stress, 62 mm finger | Margin | Stress, 80 mm finger | Margin |
|---|---:|---:|---:|---:|
| Plate 4.6 mm | 184 MPa | 0.71 | 206 MPa | 0.63 |
| Plate 5.2 mm, as designed | 147 MPa | 0.88 | 167 MPa | 0.78 |
| Plate 5.8 mm | 126 MPa | 1.03 | 144 MPa | 0.90 |
| Plate 5.2 mm with MGN12C | 100 MPa | 1.29 | 113 MPa | 1.15 |

So a thicker plate helps here as much as in the table above, about 0.14 for 10 %. The final strength run has 151 MPa for the jaw as designed, 3 % more than this model. It did not calculate 208 N with the 80 mm finger.

## Should the design change?

No. The repeated runs did not change this answer. In this model all margins of the hand as designed are above 1. The smallest are the springs (1.028), the jaw when one finger is blocked alone (1.15) and the shells with 50 N from the side (1.3). One margin is below 1 when we look closer: the jaw [beside the rack screw](#the-rack-screw), with 208 N on one finger alone. It is 0.9 with the 62 mm finger and 0.8 with the 80 mm finger. The jaw does not bend for good there, with the 62 mm finger that takes about 370 N. If you want this case inside our limit too, lower the torque limit until one finger gets 175 N, or about 160 N with the 80 mm finger. That needs no new part. A plate of 5.8 mm would bring it to 1.0 with the 62 mm finger, but it needs other screws and nearly touches the spring. Loads that are over our limits, like 100 N from the side, are in the [strength table](../../../../mechanical/rail/DESIGN.md#strength-of-the-body). If somebody draws a new version:

1. Make the **body** deeper first: 76 mm costs about 44 g of plastic. It needs longer screws through both halves, and the camera bracket and OLGA Link share the 72 mm.
2. Then look at a **gear with 20 teeth**, together with a new place for racks and springs. It would reach 70 N for hours with a closed hand.
3. Do not spend money on bigger rails or a wider block spacing.
4. Do not make the **jaw plate** thinner than 5.2 mm. At 4.6 one finger alone brings the jaw to its limit: margin 0.96 to 1.03 with the 62 mm finger, 0.87 to 0.93 with the 80 mm finger, both with MGN9C. Beside the rack screw it is only 0.7 and 0.6.

**What it costs**

| Change | Extra cost |
|---|---|
| Bigger rails | about C$20 for four sets of rail and block. We only know the price of the longer MGN12H |
| Deeper body, 4 mm | about C$3 of filament |
| 80 mm finger | about C$2 of filament for two |
| Jaw, gear, springs | nearly the same price |

## How far to trust this

- **Good for comparing, weaker for exact values.** With a finer mesh the corner of the window got 2 to 7 % more stress, the jaw stayed within 8 %. The give changed by less than 1 %.
- **The body is a simplified model.** Small holes, nut slots and the cable saddle are left out. The next table compares it with the final strength run.
- **Closer to joints the shells have less margin.** Counted from 1 mm on, 100 N grip and 50 N from the side together give 12.8 of the 16 MPa we allow along the layers, 15.0 with the 80 mm finger. The final strength run has no case with both loads together.
- **The pull of the springs is not in the body model.** It loads the closed end walls all the time. In the final strength run these walls have a margin of 1.2 for hours. The thicker wall is in the model here, but no load of these experiments tests it.
- **Only the open hand** was calculated for the body, because the design found it the worst position. The jaw was calculated closed and open.
- **MGN12C was drawn only as far as needed:** jaw, rail seat, lip, window and outside. The longer blocks do not fit into the final body as it is. We made the thicker end wall 2.6 mm narrower beside them. The rubber stop would have to get narrower too, and with a closed hand the upper corner of a block still cuts about 1 mm into the round shoulder. Screws, deck and springs were not worked out.
- **A wider block spacing** makes the hand 2 mm wider for every millimeter. That plastic is not in the model and not in the mass.
- **Another gear** needs another body depth or other places for the racks. We only calculated force, heat, speed and the weight of the gear.
- **A jaw of 4.6 or 5.8 mm does not fit without other screws.** At 4.6 the M3 x 8 would go 3.2 mm into the block, 3.0 is the limit. At 5.8 the plate comes within 0.2 mm of the spring.
- **Not in the plan:** loads that are held for hours in the plastic, pressing the hand on a table, the stress from a hard hit on a stop, wear, gaps under screws, bad prints.
- **Weak inputs:** the heat model is simple, and PET-CF strength is a careful guess until test bars are pulled.
- **One surprise:** a 10 % deeper body looked far better than it is when we drew a straight line through two points. The finer steps showed the curve. That is why the table shows 2 mm.

**Compared with the [final strength run](../../fea/olga/results/rail.md)**, hand as designed, 62 mm finger:

| What | Here | Final run | Why they differ |
|---|---:|---:|---|
| Give at 50 N grip | 0.21 mm | 0.21 mm | |
| Give at 50 N from the side | 1.20 mm | 1.1 mm | here at the tip, there 5 mm below it |
| Shells, 50 N from the side, across the layers | 6.2 MPa | 6.0 MPa | |
| Shells, 50 N from the side, along the layers | 5.9 MPa | 10.5 MPa | we leave out 3 mm beside joints and sharp corners, the final run 1 mm. With 1 mm we get 11.6 at the same place. 16 are allowed |
| Shells, one finger alone with 208 N, across | 6.1 MPa | 6.0 MPa | |
| Shells, one finger alone with 208 N, along | 7.5 MPa | 10.5 MPa | with 1 mm we get 8.2. The rest is not explained. It is near the foot, and the foot is held in another way there. 16 are allowed |
| Shells, 100 N grip, across | 1.5 MPa | 4.2 MPa | the springs are not in our body model. They alone give 4.2 |
| Jaw, 100 N grip | 54 MPa | 71 MPa | 1.8 mm against 1.0 mm beside the rack screw. With 1.0 we get 71 |

## Run it again

You need the Python packages of [dev/simulation/fea](../../fea/README.md). Start it in this folder:

```
python experiments.py jaw body fine side close
python experiments.py drive report
python experiments.py stop
```

The last line runs the real controller code against a simulated hand. It needs a C++ compiler, like the [tests of the firmware](../../../../software/firmware_ak/README.md). The first line takes about 40 minutes and 3 GB of memory. No model has more than 297,000 unknowns. Finished rows are kept, so you can stop and start again. After the CAD has changed, delete the folder `data/` first. The files in `mechanical/` are only read.

| File | What is in it |
|---|---|
| `data/drive.csv` | all answers of the 17 runs |
| `data/effects.csv` | effect of every size, also what pairs do |
| `data/fine_drive.csv`, `data/stops.csv` | gears and spring lengths, rubber stops |
| `data/closed_stop.csv` | the firmware closes a simulated hand without fingers, 48 runs of `closed_stop.cpp` |
| `data/jaw.csv`, `data/body.csv` | strength of 9 jaws and 14 bodies |
| `data/side_jaw.csv`, `data/side_body.csv` | the single questions and the mesh check |
| `data/close_jaw.csv`, `data/close_body.csv` | stress counted from 1.0 mm beside joints on |
