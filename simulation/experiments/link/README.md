# Which size matters on OLGA Link?

> **Status: calculated, nothing was measured.** These experiments ran in a computer. They show what our model believes. Only a real hand can say if the model is right.

**The question.** You want to change something on [OLGA Link](../../../mechanical/link/DESIGN.md): a thicker arm, a stronger spring, a longer finger. What do you gain, what do you lose, and did we choose good values?

**The short answer**

- **The seven sizes are well chosen.** The cam sits in a small window. Nearly every step away from it makes the cam worse or the grip smaller.
- **Cam slope** decides the grip. **Spring rate** decides the grip without power. **Finger length** decides how much the fingertip gives way from the side. **The arm walls** decide the stress in the arms.
- **Watch where the part sits on the finger.** Our strength table puts the 100 N at the middle of the pad. Near the fingertip, 134 mm open, the shells see 18.8 MPa. Our limit is 16. See [part 3](#3-the-surprise-where-the-part-sits).
- **One small change is worth it in the next version:** arm walls of 5.0 instead of 4.2 mm.

## What we changed

| What | Low | As designed | High |
|---|---:|---:|---:|
| Roller lever, length | 24.85 mm | 26.85 mm | 28.85 mm |
| Lever Plate, thickness | 3 mm | 4 mm | 5 mm |
| Arms, thickness of the side walls | 3.4 mm | 4.2 mm | 5.0 mm |
| Arms, width of the side walls | 15.1 mm | 16.0 mm | 16.9 mm |
| Spring rate | 2.52 N/mm | 2.80 N/mm | 3.08 N/mm |
| Cam slope, as the grip we aim for | 68.4 N | 76 N | 83.6 N |
| Finger length | 62 mm | 62 mm | 80 mm |

A higher number for the cam slope means a flatter cam: more grip, slower stroke. Every run gets its own new cam.

**The plan.** Trying every combination takes 128 runs. We took 16 well chosen ones, plus the hand as designed. Experts call it a 2^(7-3) fractional factorial of resolution IV: the effect of one size is never mixed up with another size or with a pair of sizes. Pairs are mixed with other pairs. All runs are in [data/all_runs.csv](data/all_runs.csv).

After that came finer steps for the two pairs that matter most: spring and cam slope for the drive, wall and width for the arms.

## What 10 % more of each size does

![Bars: a flatter cam adds 9 % grip, a stiffer spring adds 10 % grip without power, wider arm walls take 12 % off the stress, a longer finger adds 17 % give from the side](chart_1_effects.png)

Average over the 16 runs, straight line between low and high.

<!-- table effects -->
| Answer | As designed | 10 % flatter cam | 10 % stiffer spring | 10 % longer roller lever | 10 % wider arm walls | 10 % thicker arm walls | 10 % thicker Lever Plate | 10 % longer finger |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Grip, short, weakest opening, N | 101 | +10 | 0 | 0 | 0 | 0 | 0 | 0 |
| Grip for hours, weakest opening, N | 68.1 | +6.3 | +0.5 | 0 | 0 | 0 | 0 | 0 |
| Grip without power, N | 28.6 | 0 | +2.9 | 0 | 0 | 0 | 0 | 0 |
| Torque to wait, worst opening, N m | 1.53 | −0.03 | +0.03 | 0 | 0 | 0 | 0 | 0 |
| Widest opening for waiting, mm | 58 | +25 | −25 | 0 | 0 | 0 | 0 | 0 |
| Fastest opening, s | 0.324 | +0.032 | −0.002 | 0 | 0 | 0 | 0 | 0 |
| Force on a roller, N | 235 | +5 | −11 | −18 | +1 | 0 | 0 | 0 |
| Wall between the cam grooves, mm | 1.63 | −0.72 | −0.48 | +0.93 | +0.15 | 0 | 0 | 0 |
| Play, springs not pressing, mm | 0.62 | −0.01 | −0.01 | −0.08 | 0 | 0 | 0 | +0.01 |
| Give at 50 N grip, mm | 0.62 | 0 | 0 | −0.01 | −0.01 | 0 | −0.04 | +0.03 |
| Give at 50 N sideways, open, mm | 1.18 | 0 | 0 | 0 | −0.05 | −0.02 | −0.05 | +0.20 |
| Stress in the inner arm, 100 N, MPa | 12.2 | 0 | +0.5 | 0 | −1.5 | −0.9 | −0.3 | +0.3 |
| Stress in the inner arm, 100 N near the fingertip, MPa | 15.0 | 0 | +0.5 | 0 | −2.0 | −1.1 | −0.3 | +0.7 |
| Stress in the outer arm, 50 N sideways, MPa | 3.7 | 0 | 0 | 0 | −0.1 | +0.1 | −0.2 | +0.5 |
| Stress in the shells, 100 N, MPa | 13.6 | 0 | −0.2 | −1.1 | 0 | 0 | 0 | +0.4 |
| Stress in the shells, 100 N near the fingertip, MPa | 16.8 | 0 | −0.2 | −1.1 | 0 | 0 | 0 | +0.7 |
| Stress in the shells, one finger alone, MPa | 17.3 | 0 | −0.2 | −1.2 | 0 | 0 | 0 | +0.7 |
| Mass of the hand, g | 1268 | 0 | +3 | +3 | +6 | +2 | +2 | +10 |
<!-- end of table -->

- **Grip for hours** is what the motor can hold with 1.25 N m without getting too warm.
- **Widest opening for waiting:** up to there the hand can stand open for ever with 1.25 N m.
- **Play while the springs press** stays between 0.07 and 0.09 mm in every run.
- **Many of these runs cannot be built.** In 14 of the 16 the wall between the two cam grooves gets thinner than 1.25 mm, in some it is gone. They only show the direction.

## 1. Grip: spring and cam

![Map: a small blue area shows where 100 N of grip and a strong enough cam come together. The design sits near its lower edge](chart_2_spring_and_cam.png)

- A steeper cam than ours gives less than 100 N. A much flatter one has no room on the disc: the two grooves run into each other.
- A stiffer spring than about 2.9 N/mm does not fit on this disc either.
- A softer spring is possible. With 2.52 N/mm and a new cam the hand can wait 85 mm open instead of 58. It loses 3 N of grip without power. Same grip with the motor. Choose this if your robot waits with an open hand.
- The roller lever sits at its best length too. The wall between the grooves is thickest at 26.85 mm and falls on both sides.

**You already have the cam and want another spring?** This works too, within limits:

| Spring | Grip for hours | Short grip | Grip without power | Torque to wait, worst opening |
|---|---:|---:|---:|---:|
| 20 % softer | 62 N | 93 N | 23 N | 1.23 N m |
| 10 % softer | 65 N | 97 N | 26 N | 1.38 N m |
| **as designed** | **68 N** | **101 N** | **29 N** | **1.53 N m** |
| 10 % stiffer | 71 N | 104 N | 32 N | 1.69 N m |

With the 20 % softer spring the hand can wait at any opening. Never go above 100 N: the plastic is made for that.

## 2. Strength and give: the arms

![Three lines: the stress in the inner arm falls with thicker and with wider walls. As designed 12.2 of 16 MPa](chart_3_arm_walls.png)

- **Thicker walls grow inward and fit.** With 5.0 mm the inner arm sees 10.8 instead of 12.2 MPa. We moved the whole hand through its stroke in CAD: no clash. The hand gets 4 g heavier.
- **Wider walls do not fit.** With 0.85 mm more the inner and the outer arm touch at 140 mm open.
- **None of this makes the hand much stiffer.** Give at 50 N grip stays 0.61 to 0.62 mm.

**The Lever Plate** is what makes the hand stiffer:

| Lever Plate | Give at 50 N grip | Mass of the hand |
|---|---:|---:|
| 7075 aluminum, 4 mm, as designed | 0.62 mm | 1268 g |
| steel, 3 mm | 0.50 mm | about 1296 g |
| steel, 4 mm | 0.44 mm | about 1314 g |

A 5 mm aluminum plate helps less than steel, and the front cover would have to move out by 1 mm.

**Print direction.** Print the arms as we say, lying on their side:

| Layers stacked | Highest pull across the layers, inner arm (limit 8) | Same, outer arm |
|---|---:|---:|
| across the thickness of the hand, as designed (`x`) | 4.1 MPa | 2.4 MPa |
| from front to rear (`y`) | 6.0 MPa | 5.2 MPa |
| along the arm, standing up (`z`) | **12.6 MPa** | 5.6 MPa |

Worst of 100 N grip near the fingertip and 50 N from the side. An arm printed standing up is over the limit.

## 3. The surprise: where the part sits

The strength tables of the shells and arms press at the middle of the pad, 31 mm above the finger seat. A small part often sits near the tip. Then the finger is a longer lever:

| 100 N on both fingers, highest stress in the shells | Middle of the pad | Near the fingertip |
|---|---:|---:|
| closed | 11.4 MPa | 14.4 MPa |
| 70 mm open | 12.1 MPa | 14.8 MPa |
| 90 mm open | 12.7 MPa | 15.6 MPa |
| 110 mm open | 13.5 MPa | **16.7 MPa** |
| 134 mm open | 15.3 MPa | **18.8 MPa** |

Our limit is 16 MPa, the plastic begins to yield at about 40. So nothing breaks at once, but the margin we want is gone. The place is the edge of one bearing seat in the front shell. The glued steel ring there is not in the model, it should help.

One finger alone with 100 N near its tip: 14.7 MPa closed, **18.3 MPa** at 134 mm open. The arms stay inside the limit: 15.0 of 16 MPa.

**What to do:** if the hand is more than 90 mm open, hold the part at the middle of the pads, or grip with 85 N at most.

**Thicker shells do not solve it.** We tried side walls of 3.2 instead of 2.6 mm and front and rear skins of 3.4 instead of 2.6 mm. The stress near the fingertip fell by 1 and 3 % only. It is a local place at the bearing seat. More plastic right there, or a metal ring that is wider, could help. We did not try that.

## 4. Bearings, groove and gearbox

| Change | Play while the springs press | Play when they do not |
|---|---:|---:|
| **as designed** | **0.07 mm** | **0.62 mm** |
| ball bearings with half the clearance | 0.04 mm | 0.55 mm |
| ball bearings with double the clearance | 0.14 mm | 0.77 mm |
| ball bearings worn, 0.05 mm each | 0.38 mm | 1.40 mm |
| cam groove 0.05 mm narrower | 0.07 mm | 0.46 mm |
| cam groove 0.10 mm wider | 0.07 mm | 0.99 mm |
| gearbox with half the play | 0.07 mm | 0.59 mm |

The springs hide most of the play. When they do not press, **the groove width counts most**. A better gearbox changes almost nothing. Measure the groove when the cam arrives.

## Should the design change?

1. **Arm walls 5.0 instead of 4.2 mm: yes, in the next version.** 11 % less stress in the inner arm, 4 g more, about US$0.20 of filament. It is not urgent, the arms are inside the limit today.
2. **Strength table:** add the lines "part near the fingertip", and the 85 N rule for wide openings.
3. **Cam, spring, lever, finger, arm width: keep them.**
4. **Steel Lever Plate:** only if you need a stiffer grip. The hand is already 18 g above its goal. We have no price for it.

**What it costs.** We only know list prices of the parts as designed: Cam Disc about US$80, Lever Plate about US$17 each, six springs US$12. Every other spring rate with full grip needs a new cam. PET-CF costs about US$0.05 per gram.

## How far to trust this

- **Good for comparing, weaker for exact values.** With a finer or coarser mesh the inner arm changed by less than 2 %.
- **The shells in the big table are too low.** All 16 runs ran with a coarser mesh: 13.6 MPa where a finer one gives 15.3. Use the table in part 3 for real values.
- **The outer arm** is the weakest number. Its stress from gripping moves between 4 and 7 MPa from mesh to mesh. It stays far below the limit.
- **The body did not change with the parameters.** A thicker plate or another cam disc needs more room in the shells. We did not draw that.
- **A longer finger** was only tried as one real step, 80 instead of 62 mm. The 10 % column is a straight line between the two.
- **Thicker shells** looked 7 % better with the coarse mesh and 1 % better with the fine one. So the coarse mesh cannot judge small changes of the shells.
- **85 N** comes from the straight rule "half the force, half the stress". It is not a run of its own.
- **Not in the plan:** wear, impact, creep, gaps under screws, bad prints. The heat model is simple. PET-CF strength is a careful guess until test bars are pulled.

## Run it again

You need the Python packages of [simulation/fea](../../fea/README.md). Start it in this folder:

```
python experiments.py strength
python experiments.py drive
python experiments.py fine_drive
python experiments.py play
python experiments.py report
```

The first line takes about 40 minutes and 3 GB of memory. Finished rows are kept, so you can stop and start again. After the CAD has changed, delete the folder `data/` first. The files in `mechanical/` are only read.

| File | What is in it |
|---|---|
| `data/all_runs.csv` | all answers of the 17 runs |
| `data/effects.csv`, `data/pairs.csv` | effect of every size, and of pairs |
| `data/fine_drive.csv`, `data/fine_lever.csv` | spring and cam slope in 40 steps, roller lever in 9 |
| `data/fine_arms.csv` | wall and width of the arms |
| `data/shells.csv`, `data/shell_openings.csv` | strength of the shells, and the part at the middle or near the tip |
| `data/side_arms.csv`, `data/side_shells.csv`, `data/side_shells_fine.csv` | print direction, steel plate, mesh check, thicker shells |
| `data/play.csv`, `data/spring_swap.csv` | play, and another spring in a finished cam |
| `data/drive.csv`, `data/arms_inner.csv`, `data/arms_outer.csv` | the raw runs behind the first file |
