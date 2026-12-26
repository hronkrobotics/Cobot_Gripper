# Which size matters on OLGA Link?

> **Status: calculated, nothing was measured.** These experiments ran in a computer. They show what our model believes. Only a real hand can say if the model is right.

**The question.** You want to change something on [OLGA Link](../../../../mechanical/link/DESIGN.md): a thicker arm, a stronger spring, a longer finger. What do you gain, what do you lose, and did we choose good values?

**The short answer**

- **The drive is well chosen.** The cam leaves room for about 70 N of grip for hours, hardly more.
- **Each size has its own job.** The cam slope decides the grip for hours. The spring decides the grip without power. The roller lever decides the short grip. The arms decide the strength.
- **The inner arms are the weak place.** With 100 N near the fingertips they see 20.8 MPa, our limit is 16. The plastic begins to yield at about 40. So nothing breaks at once, but the margin we want is not there.
- **One small change is worth it:** make the rear wall of the two inner arms 5.0 instead of 4.2 mm. It costs 1 g and takes 12 % off the stress. It does not solve everything, see [part 2](#2-strength-the-inner-arms).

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

A higher number for the cam slope means a flatter cam: more grip, slower stroke. Every run gets its own new cam. The front wall of the inner arm is 8.9 mm thick and stays as it is.

**The plan.** Trying every combination takes 128 runs. We took 16 well chosen ones, plus the hand as designed. Experts call it a 2^(7-3) fractional factorial of resolution IV: the effect of one size is never mixed up with another size or with a pair of sizes. Pairs are mixed with other pairs. All runs are in [data/all_runs.csv](data/all_runs.csv).

After that came finer steps for the two pairs that matter most: spring and cam slope for the drive, wall and width for the arms.

## What 10 % more of each size does

![Bars: a flatter cam adds 9 % grip for hours, a stiffer spring adds 12 % grip without power but 10 % stress in the spring shelf, wider arms take 13 % off the stress, a longer finger adds 10 % give from the side](chart_1_effects.png)

Average over the 16 runs, straight line between low and high.

<!-- table effects -->
| Answer | As designed | 10 % flatter cam | 10 % stiffer spring | 10 % longer roller lever | 10 % wider arm walls | 10 % thicker arm walls | 10 % thicker Lever Plate | 10 % longer finger |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Grip, short, weakest opening, N | 90 | +1 | +2 | +7 | +1 | 0 | 0 | 0 |
| Grip for hours, weakest opening, N | 68.1 | +6.3 | +0.5 | 0 | 0 | 0 | 0 | 0 |
| Grip without power, N | 25.3 | −0.5 | +3.1 | 0 | 0 | 0 | 0 | 0 |
| Torque to wait, worst opening, N m | 1.53 | −0.03 | +0.03 | 0 | 0 | 0 | 0 | 0 |
| Widest opening for waiting, mm | 58 | +25 | −25 | 0 | 0 | 0 | 0 | 0 |
| Fastest opening, s | 0.324 | +0.032 | −0.002 | 0 | 0 | 0 | 0 | 0 |
| Force on a roller, N | 235 | +5 | −11 | −18 | +1 | 0 | 0 | 0 |
| Wall between the cam grooves, mm | 1.63 | −0.72 | −0.48 | +0.93 | +0.15 | 0 | 0 | 0 |
| Play, springs not pressing, mm | 0.62 | −0.01 | −0.01 | −0.08 | 0 | 0 | 0 | +0.01 |
| Give at 50 N grip, all parts, mm | 1.68 | +0.01 | −0.01 | −0.19 | −0.03 | −0.02 | −0.05 | +0.06 |
| Give at 50 N sideways, open, mm | 1.60 | 0 | 0 | +0.01 | −0.01 | −0.01 | −0.01 | +0.16 |
| Spring shelf of the inner arm, always loaded (limit 10), MPa | 14.3 | 0 | +1.4 | −0.1 | −0.8 | −0.1 | 0 | 0 |
| Arms, 100 N grip near the fingertip (limit 16), MPa | 20.8 | 0 | +0.1 | −0.3 | −2.7 | −1.6 | +0.1 | +0.7 |
| Arms, 50 N sideways (limit 16), MPa | 16.0 | 0 | +0.7 | −0.2 | −0.2 | −0.1 | +0.1 | +0.8 |
| Shells, 100 N grip near the fingertip (limit 16), MPa | 7.1 | 0 | +0.5 | −0.6 | 0 | 0 | 0 | +0.7 |
| Shells, one finger alone, 100 N (limit 16), MPa | 19.0 | 0 | −0.3 | −3.9 | 0 | 0 | 0 | +0.1 |
| Smallest margin, normal use | 0.70 | +0.01 | −0.03 | +0.01 | +0.06 | +0.03 | 0 | −0.01 |
| Mass of the hand, g | 1268 | 0 | +3 | +3 | +6 | +2 | +2 | +10 |
<!-- end of table -->

- **Grip, short** is what the motor can do at the weakest opening before its torque limit stops it. The limit protects the small ball bearing on the cam. Friction can take a few newtons more or give them back.
- **Grip for hours** is what the motor can hold with 1.25 N m without getting too warm.
- **Widest opening for waiting:** up to there the hand can stand open for ever with 1.25 N m.
- **Smallest margin** is allowed stress divided by found stress, the worst of all parts and all loads with both fingers. Under 1.0 we are over our own limit. Our limits are careful: the plastic begins to yield at 2.5 times the short limit and 4 times the one for hours.
- **Play while the springs press** stays between 0.07 and 0.09 mm in every run.
- **Many of these runs cannot be built.** In 14 of the 16 the wall between the two cam grooves gets thinner than 1.25 mm, in some it is gone. They only show the direction.

## 1. Grip: spring and cam

![Map: a blue area shows which cams can be made. The design sits inside it at 68 N for hours. The line for 75 N lies outside](chart_2_spring_and_cam.png)

- **A flatter cam** gives more grip for hours, but the two grooves run into each other. At a slope of 80 N the wall between them is down to 1.24 mm.
- **A stiffer spring** than about 2.95 N/mm does not fit on this disc either.
- **The short grip is not 100 N everywhere.** The torque limit stops the motor at 90 N when the hand is closed and when it is 134 mm open. A flatter cam does not change that. A longer roller lever does: 2 mm more give 93 N, but then the wall in the cam is only 1.16 mm.
- **A softer spring is possible.** With 2.52 N/mm and a new cam the hand can wait 85 mm open instead of 58. It loses 3 N of grip without power and 3 N of short grip. Choose this if your robot waits with an open hand.

**You already have the cam and want another spring?** This works too:

| Spring | Grip for hours | Short grip | Grip without power | Torque to wait, worst opening |
|---|---:|---:|---:|---:|
| 20 % softer | 62 N | 86 N | 20 N | 1.23 N m |
| 10 % softer | 65 N | 88 N | 22 N | 1.38 N m |
| **as designed** | **68 N** | **90 N** | **25 N** | **1.53 N m** |
| 10 % stiffer | 71 N | 92 N | 28 N | 1.69 N m |

With the 20 % softer spring the hand can wait at any opening. A stiffer spring also loads its shelf in the arm all the time, and that shelf is already over our limit.

## 2. Strength: the inner arms

![Three lines: the stress in the inner arm falls with thicker and with wider walls, but stays above the limit of 16 MPa. As designed 20.8 MPa](chart_3_arm_walls.png)

The cam pushes 20 mm in front of the middle of the arm. That twists the arm, and the ball bearing in the front lets the pin tilt by about one degree. Two places suffer:

| Inner arm, highest pull along the layers | Found | Our limit |
|---|---:|---:|
| 100 N on each finger, near the fingertip | **20.8 MPa** | 16 |
| 100 N on each finger, middle of the pad | **18.3 MPa** | 16 |
| 70 N for hours, near the fingertip | **14.2 MPa** | 10 |
| only the springs, day and night, on their shelf | **14.3 MPa** | 10 |
| 50 N from the side at one fingertip | 16.0 MPa | 16 |

- **What to do today:** near the fingertips grip with 78 N at most, and with 50 N at most for hours. At the middle of the pads 85 N is fine for a short grip. The spring shelf cannot be spared, look at it from time to time for white lines or cracks.
- **Rear wall 5.0 mm:** 18.4 instead of 20.8 MPa. The safe grip near the fingertip goes from 78 to 87 N, for hours from 50 to 56 N. The wall grows inward. We moved the whole hand through its stroke in CAD: no clash. The outer arms gain nothing, leave them.
- **Wider arms do not fit.** With 0.9 mm more the inner and the outer arm touch at 140 mm open.
- **No wall helps the spring shelf.** It needs more plastic right at its corner. We did not try that here.

The outer arms stay inside: 14.4 MPa when gripping, 15.7 MPa with 50 N from the side.

**Print direction.** Print the arms as we say, lying on their side:

| Layers stacked | Highest pull across the layers, inner arm (limit 8) | Same, outer arm |
|---|---:|---:|
| across the thickness of the hand, as designed (`x`) | 5.1 MPa | 6.2 MPa |
| from front to rear (`y`) | **9.2 MPa** | **13.1 MPa** |
| along the arm, standing up (`z`) | **17.7 MPa** | 6.4 MPa |

Worst of 100 N near the fingertip, 50 N from the side, and the springs alone. Only the first one is inside the limit.

## 3. How much the fingertip gives way

At 50 N of grip each fingertip moves 1.7 mm, at 50 N from the side 1.6 mm. Most of it is the twist of the arms. No size in our plan makes the hand much stiffer:

| Lever Plate | Give of the arms at 50 N, closed | Stress in the plate |
|---|---:|---|
| 7075 aluminum, 4 mm, as designed | 1.24 mm | 134 of 200 MPa |
| steel, 4 mm | 1.07 mm | 162 of 160 MPa |
| steel, 3 mm | 1.12 mm | **246 of 160 MPa** |

So a plate of plain steel (S355) is not worth it, and 3 mm is too thin. With the 80 mm finger the tip moves about 0.5 mm more from the side, and the inner arm sees 22.6 instead of 20.8 MPa.

## 4. The shells: where the part sits

| Highest stress in the shells, limit 16 MPa | Middle of the pad | Near the fingertip |
|---|---:|---:|
| both fingers 100 N, closed | 4.4 MPa | 4.9 MPa |
| both fingers 100 N, 134 mm open | 4.8 MPa | 7.1 MPa |
| **one finger alone 100 N**, closed | **20.3 MPa** | **20.7 MPa** |
| **one finger alone 100 N**, 134 mm open | **18.6 MPa** | **19.0 MPa** |

- **Both fingers:** the shells are fine at every opening.
- **One finger alone** is the bad case. The motor then turns itself in the rear shell, and one of its screw lugs sees the stress. Keep it under 75 N. Let the robot center the part, so that both fingers carry the same.
- **50 N from the side** gives 11.3 MPa along the layers. Across the layers it is 8.7 MPa, our limit is 8.
- **Glue the steel rings in, as the plan says.** We tried the bearing seat in the front shell in three ways. Bare plastic would see 17.9 MPa. With the steel ring of the ball bearing it is 5 to 10 MPa.
- **Thicker shells help little.** Side walls of 3.2 instead of 2.6 mm take 9 % off the bad case with one finger, for 3 g. Thicker front and rear skins do nothing.

## 5. Bearings, groove and gearbox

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

1. **Rear wall of the inner arms 5.0 instead of 4.2 mm: yes, before you print them.** 12 % less stress, 1 g more for both arms, no clash in CAD.
2. **Spring shelf of the inner arms: yes, it needs more plastic at its corner.** None of our seven sizes solves it.
3. **Until then:** the grip limits from part 2.
4. **Cam, spring, lever, finger, arm width: keep them.** The metal parts can be ordered as they are.
5. **Steel Lever Plate: no.**

**What it costs.** We only know list prices of the parts as designed: Cam Disc about US$80, Lever Plate about US$17 each, six springs US$12. Every other spring rate with full grip needs a new cam. PET-CF costs about US$0.05 per gram.

## How far to trust this

- **Good for comparing, weaker for exact values.** With a finer or coarser mesh the grip stress of the inner arm changed by less than 1 %. The other pulls along the layers moved by up to 6 %, the one of the springs on the outer arm by 18 %. Pull across the layers in the outer arm is weaker still: 6 to 8 MPa from mesh to mesh, and the limit is 8.
- **We count stress only 2 mm away from sharp corners.** Closer to them a calculation finds more and more, and no true value. At 1 mm the spring shelf sees about 14 % more.
- **The tilt of the front bearing is an estimate.** No maker gives its play or stiffness. If the pin could tilt freely the inner arm would see 27.7 instead of 20.8 MPa. If it could not tilt at all, about 15.
- **The spring shelf** may see up to 10 % more than we say. A model with a finer mesh there found 15.6 MPa.
- **The shells did not change with the parameters.** A thicker plate or another cam disc needs more room in them. We did not draw that.
- **A longer finger** was only tried as one real step, 80 instead of 62 mm. The 10 % column is a straight line between the two.
- **Safe grip in newtons** comes from a straight line between 70 and 100 N. It is not a run of its own.
- **Not in the plan:** wear, impact, creep, gaps under screws, bad prints. The heat model is simple. PET-CF strength is a careful guess until test bars are pulled.

## Run it again

You need the Python packages of [dev/simulation/fea](../../fea/README.md). Start it in this folder:

```
python experiments.py strength
python experiments.py drive
python experiments.py fine_drive
python experiments.py play
python experiments.py report
```

The first line takes about two hours and 4 GB of memory. Finished rows are kept, so you can stop and start again. After the CAD has changed, delete the folder `data/` first. The files in `mechanical/` are only read.

| File | What is in it |
|---|---|
| `data/all_runs.csv` | all answers of the 17 runs |
| `data/effects.csv`, `data/pairs.csv` | effect of every size, and of pairs |
| `data/arms.csv`, `data/shells.csv`, `data/drive.csv` | the raw runs behind the first file |
| `data/fine_drive.csv`, `data/fine_lever.csv` | spring and cam slope in 35 steps, roller lever in 8 |
| `data/fine_arms.csv` | wall and width of the arms |
| `data/side_arms.csv` | print direction, mesh check, steel plate, 80 mm finger |
| `data/shell_openings.csv` | the shells at six openings, part at the middle or near the tip |
| `data/shell_seat.csv`, `data/shell_walls.csv` | bearing seat with and without its steel ring, thicker shells |
| `data/play.csv`, `data/spring_swap.csv` | play, and another spring in a finished cam |
