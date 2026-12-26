# Soft and hard finger: calculation and design study

Status: **designed, not built.** Every number here is calculated or simulated. Nothing was tested on hardware.

> **This is the study, not the final finger.** The fingers in the CAD came out of it and are different: a soft finger 62 mm high with three fins, and slimmer hard fingers of 62 and 80 mm. Their numbers are in [Fingers](../../../mechanical/common/FINGERS.md). The script for the final hard finger is `hard_final.py`.

## Question

1. Which soft finger holds round and flat things well, is slimmer than the current one, bolts on with one M5 screw and prints on its side without supports?
2. How does it compare with the current soft finger? That one is already printed: a hollow arch, 149 mm long, in a hard shell.
3. How thin can the hard finger be?

## Short answer

**Soft finger:** 75 mm high, 26.9 mm deep at the bottom, 8 mm at the tip, 27 mm wide, hollow, no ribs. The front face is flat for the lower 44 mm and has a 3 mm hollow above that. A hard shell, 55 mm high, stands behind it and holds its foot. No glue, one screw. It is the same idea as the current finger, an arch that leans on a hard shell, at half the height.

| At 20 N per finger if not said otherwise | New finger | Current finger |
|---|---|---|
| Height above the finger seat | **75 mm** | 154 mm |
| Depth, front to back with shell | **36 mm** | about 54 mm |
| Soft plastic, print time of the soft part | **15 g, 1.9 h** | 75 g, 8.8 h |
| Wrap angle on 20 / 40 / 80 mm bars | **14 / 45 / 7 deg** | 13 / 3 / 5 deg |
| Length of wall in contact | **2.4 / 11.5 / 4.8 mm** | 2.2 / 1.2 / 3.6 mm |
| Largest pull per finger, grip force kept | **16 / 15 / 13 N** | 11 / 12 / 12 N |
| Largest pull, gripper still, grip force up to 50 N | **30 / 30** / 15 N | 17 / 25 / **28 N** |
| Pull when the bar starts to slide, bar near the tip | **15** / 10 / 2 N | 11 / **12 / 10 N** |
| The same, mean over all bar heights | 6 / 3 / 2 N | **10 / 10 / 10 N** |
| Bar at the tip moves in by, at 10 / 20 / 40 N | 0.8 / 1.5 / 3.0 mm | 0.9 / 1.8 / 3.7 mm |
| Bar in the middle moves in by | 3.7 / 6.6 / 10.1 mm | 2.6 / 4.7 / 8.0 mm |
| Sideways stiffness at the tip | **4.8 N/mm** | 3.1 N/mm |
| Push down on the fingertip before it folds | **79 N** | 57 N |
| Largest strain at 40 N | 9.6 % | **4.0 %** |
| Grip force that folds a wall | none up to 80 N | none up to 80 N |

- **Better:** half as high, a fifth of the soft plastic and print time, stiffer at the tip and sideways. Bars of 10 to 40 mm held near the tip sit in the hollow and hold 15 to 16 N instead of 11 to 12 N.
- **Worse:** it does not hold evenly along its height. A bar with its center more than about 22 mm below the tip, and every bar thicker than about 45 mm, first slides toward the tip at a pull of 0 to 5 N. Only when it sits in the hollow does it hold. The current finger holds about 10 N from the start at every height.
- **So use it like this:** pick round things up to about 40 mm, with their center no more than about 22 mm below the tip. Use the hard finger for thick bars, thin parts and exact work. Set 40 N per finger at most, 50 N is the design limit.

**Hard finger:** a blade 4.5 mm thick at the tip and 6.5 mm at 42 mm height, then a straight gusset down to the foot, with a 3 mm TPU pad in a dovetail slot. At 50 N the tip gives 0.4 mm and the stress is 6 MPa in tension and 9 MPa in compression. 10 MPa is allowed for a long hold.

![Both soft fingers closed on five objects](figures/soft_shapes.png)

![Chosen finger against the current finger](figures/soft_compare.png)

## Method

- **Model.** `beamfe.py` treats every wall and rib as a chain of short beams that may turn by any angle (co-rotational beams with shear). It works on a cut through the finger in the x-z plane.
- **Contact.** Round bars, a flat block and the corner of a square bar are rigid. A stiff spring keeps them out of the wall. Friction is 0.3. The hard shell is a second rigid shape behind the back wall.
- **Loading.** The object moves toward the finger and we read the force. All forces are per finger.
- **Wrap angle** is the angle between the two outermost points that touch, seen from the middle of the bar. **Contact length** counts only wall that really touches.
- **Pull-out.** Grip with 20 N, then pull the bar toward the fingertip. Friction alone would give 6 N per finger. The result depends on what the gripper does, so there are three numbers:
  - *starts to slide*: the pull when the bar has moved 1 mm. Below zero means that the finger pushes the bar on by itself.
  - *grip force kept*: the largest pull with a gripper that gives way and always pushes with 20 N, like a motor that can be pushed back.
  - *gripper still*: the largest pull with a gripper that cannot be pushed back, like the lead screw in `DESIGN_SPEC.md`. The bar then wedges the fingers open and the grip force climbs, up to 82 N with a 40 mm bar. No gripper of this size can give that, so we stop counting at 50 N.
- **Material.** PEBA 90A with E = 75 MPa (data sheets say 71 to 100). A 27 mm wide wall is stiffer than a narrow strip. The study used a factor of 1.20 for this. Our own 3D check gives 1.14 to 1.15 for the final finger, so **the soft finger is 4 to 5 % too stiff in all tables**. That is the same as E = 78 to 79 MPa. "How sure is this" has a line with the right factor.

## Verification

Run `verify.py`. The tables are in `results/verify_*.csv`: 91 values with a limit, 83 pass, **8 fail**.

| Check | Against | Result |
|---|---|---|
| Cantilever with a large end load (up to P L2 / EI = 10) | exact elastica | pass. End position within 0.02 %, end angle within 0.01 % |
| Same, solid-element code | exact elastica | pass, within 0.03 % |
| Strip rolled into a full circle, buckling of a column | closed circle, Euler | pass, ends meet within 0.00001 mm, buckling within 0.02 % |
| Strip pulled around a drum | exact solution | pass. Pressure and end position within 0.1 %. Contact length is 1 mm too long, because the contact spring is soft |
| Friction, sum of all forces | set value 0.300, zero | pass |
| Element size 4, 2, 1, 0.5 mm | 0.25 mm | pass. The study uses 1 mm, that is within 0.8 % |
| **Width factor 1.20** | 3D solid elements | **2 of 2 fail.** 1.15 and 1.14, so 4 and 5 % off, 3 % allowed |
| **Second code:** 6-node solid elements on gmsh meshes, 5 load cases, 20 values | beam model | **19 of 20 pass.** New finger: travel within 2.9 %. Current finger: within 5.9 %, one value fails (tip movement with a bar in the middle at 40 N, 2.1 instead of 2.9 mm) |
| **Second code:** wrap, contact length and pull-out with the gripper still, 18 values | beam model | **15 of 18 pass.** New finger: pull-out on the 40 mm bar fails, 44 against 50 N (12 % low, 10 % allowed), the other two pull-outs are within 8 %. Current finger: 20 mm bar fails twice (wrap 13 against 10 deg, pull-out 17 against 15 N) |
| **Second code:** pull when a bar starts to slide, 11 grips at several heights | beam model | **11 of 11 pass**, within 1.3 N, 2 N allowed. It also finds that the finger pushes a 20 mm bar on by itself |
| Pull with the grip force kept, 7 values | friction on a flat block, same path walked again | pass. A script from another study with the same beam model gives 15.9 / 15.3 / 13.5 N, here 15.6 / 15.2 / 13.2 N. Not checked with solid elements |
| Published 3D study ([arXiv 2506.00494](https://arxiv.org/abs/2506.00494)), solid-element code | their force at 25 mm travel | **2 of 4 pass.** 11.2 / 11.1 N and 98 / 94 N agree. 74 / 61 N and 23 / 16 N do not. Those two have many ribs, and the paper does not give the rib positions |

Both codes use the same width factor, so comparing them does not test it.

![Checks of the solver](figures/verification.png)

## Design study

1. **Scan** (`soft_scan.csv`). 1,024 random designs over ten factors: front wall 1.3 to 2.9 mm, back wall 1.3 to 3.4, ribs 0.8 to 1.7, rib count 0 to 7, rib angle -35 to 35 deg, base width 18 to 28, tip width 5 to 12, length 70 to 100, shell height 20 to 80, hollow 0 to 5 mm. 319 cannot be built, 705 were solved, only 230 carry 50 N without a folding wall.
2. **Search** (`soft_zoom.csv`). From the best ones step by step to better neighbors, separately for 0 to 5 ribs, only with walls that are whole numbers of 0.42 mm lines: 1,790 designs.
3. **Score.** Nine marks between 0 and 1 (wrap, contact length, pull-out, tip and middle deflection, strain, sideways stiffness, push down on the tip, plastic), multiplied and averaged. A design that folds below 50 N gets 0. The limits of the marks are a judgment, see `GOALS` in `doe_soft.py`.
4. **Finalists** (`soft_robust.csv`). The best four per rib count that leave room for the sensor pocket, 23 designs, again with softer, stiffer and bent material, TPU 95A and other friction.
5. **Bars** (`soft_sizes.csv`, `soft_heights.csv`). The finalists hold bars of 10 to 80 mm, and bars at all heights.

What each factor does (rank correlation over the 705 designs in brackets):

| Factor | Main effect |
|---|---|
| Shell height | the main one for stiffness. Higher: stiffer tip (0.62), folds later (0.53), less wrap (0.34) |
| Back wall | thicker: folds later (0.53), holds more (0.43), stiffer tip (0.40) |
| Front wall | thicker: less wrap (0.45), stiffer sideways (0.48) |
| Rib count | more: less wrap (0.54), less strain (0.42), longer print (0.57) |
| Length | longer: much softer sideways (0.67), less wrap (0.37), longer print (0.59) |
| Rib thickness | thicker: less strain (0.42) |
| Hollow | small in the scan, but it decides how well a seated bar holds: 9 N flat, 12 N with 2 mm, 15 N with 3 mm |
| Base width, tip width, rib angle | weak |

![Main effects](figures/soft_main_effects.png)
![Trade between wrap and stiffness, hold and plastic](figures/soft_pareto.png)
![Best design for every rib count](figures/soft_rib_counts.png)

## The pick, in plain words

**It is not the design with the best score.** Fingers with 0, 1, 3 and 5 ribs score about the same (0.73 to 0.78), and the bar tests then decided. All pulls are N per finger at 20 N grip.

| Ribs, shell height | Score, mean and worst of 7 cases | Largest pull, force kept | Largest pull, up to 50 N | Starts to slide, 10 to 40 mm bars near the tip | Starts to slide, 20 / 40 mm bar, mean of all heights | No folding below |
|---|---|---|---|---|---|---|
| **0 ribs, 55 mm (the pick)** | 0.73 / 0.54 | 14.9 | **27.1** | 14.0 | 5.5 / 3.3 | 77 N |
| 0 ribs, 60 mm | 0.74 / 0.54 | 14.7 | 26.4 | **14.5** | 5.5 / 3.6 | 81 N |
| 0 ribs, 55 mm, walls 7 + 7 lines | 0.76 / 0.69 | 15.2 | 25.7 | 13.0 | 4.7 / 2.8 | 59 N |
| 1 rib, 45 mm | **0.78 / 0.64** | 15.3 | 24.0 | 10.1 | 5.1 / 4.0 | 70 N |
| 2 ribs, 65 mm | 0.68 / 0.55 | 12.1 | 18.6 | 8.6 | 5.4 / 4.2 | 78 N |
| 3 ribs, 45 mm | 0.76 / 0.60 | 15.0 | 25.3 | 10.1 | 5.1 / 3.8 | 54 N |
| 4 ribs, 60 mm | 0.68 / 0.48 | **16.1** | 20.5 | 9.4 | 4.5 / 4.0 | 81 N |
| 5 ribs, 40 mm | 0.75 / 0.71 | 11.9 | 13.1 | 7.7 | 5.6 / 5.1 | 80 N |
| Current finger | | 12.1 | 22.8 | 10.8 | **10.0 / 10.2** | 80 N |

- **No ribs.** Near the tip, bars of 10 to 40 mm start to slide later than with ribs, and the part is the simplest one to print. The hard shell does the work of the ribs.
- **55 mm shell.** Lower shells make the tip softer. 60 mm makes it stiffer still, but then the grip force climbs to 98 N when a bar is torn out of a gripper that stands still. With 55 mm it is 85 N, the same as with the current finger.
- **Back wall 8 lines, front wall 6 lines.** The back wall keeps the finger from folding. A 9-line back wall leaves too little room to turn the hex key.
- **75 mm.** The shortest one with room for the hex key below and the hollow above.
- **3 mm hollow.** It is the seat that holds the bar. Its lower edge leans 25 deg. That is steeper than friction can hold (17 deg at 0.3), so a bar on the edge slides into the hollow by itself.

**The weak spot, for all short designs.** Averaged over all heights no finalist starts to slide later than at about 6 N. The front wall is held at both ends, so a bar in its lower half is pushed toward the middle. The current finger is long enough that a bar near the tip never sits in the lower half.

| Grip force kept at 20 N | How far the bar slides before it holds 10 N |
|---|---|
| New finger, 20 mm bar, center 12 / 20 / 24 / 28 / 40 mm below the tip | 0.3 / 5 / 9 / 18 / 30 mm |
| New finger, 40 mm bar, center 22 / 26 / 30 / 42 mm below the tip | 4 / 7 / 12 / 24 mm |
| New finger, 50 / 60 / 70 / 80 mm bar, 2 mm of finger below it | 8 / 13 / 19 / 24 mm |
| Current finger, the same four bars | 0.3 / 0.3 / 10 / 14 mm, it holds 7 to 10 N on the way |

If bars must not move at all, make the hollow 2 mm deep (`scoop` in `make_geometry.py`). Then the finger never pushes a bar on by itself, but a seated bar holds 12 N instead of 15 N.

![Pull-out at several heights](figures/soft_pull_out.png)
![Bars of 10 to 80 mm](figures/soft_bar_size.png)
![One factor at a time, sizes](figures/soft_sweep_1.png)
![One factor at a time, shape](figures/soft_sweep_2.png)

The wrap angle jumps a lot with length and with the start of the hollow (8 deg at 70 mm length, 22 at 75, 14 at 80). It depends on whether the 40 mm bar meets the hollow. Do not read it as a smooth trend.

## How sure is this

New finger, one thing changed at a time:

| Case | Wrap, mean | Largest pull, force kept, 20 / 40 / 80 mm | Tip travel at 20 N | Strain at 40 N |
|---|---|---|---|---|
| PEBA 90A, E 75 | 22 deg | 15.6 / 15.2 / 13.2 N | 1.5 mm | 10 % |
| Width factor 1.15 of the 3D check | 22 deg | 15.6 / 15.1 / 13.1 N | 1.6 mm | 10 % |
| E 50 | 25 deg | 15.5 / 14.8 / 12.9 N | 2.2 mm | 13 % |
| E 110 | 19 deg | 15.5 / 15.5 / 13.7 N | 1.1 mm | 7 % |
| Material that gets softer with strain | 23 deg | 15.6 / 15.1 / 13.1 N | 1.6 mm | 14 % |
| TPU 95A, softer with strain | 24 deg | 15.6 / 15.1 / 13.3 N | 1.8 mm | 15 % |
| Friction 0.2 | 22 deg | 12.8 / 12.7 / 11.0 N | 1.6 mm | 10 % |
| Friction 0.4 | 22 deg | 18.6 / 17.9 / 15.8 N | 1.5 mm | 9 % |

No wall folds below 77 N in any of these cases. The stiffness of the plastic hardly changes the pull, friction does. **TPU 95A works as the cheaper plastic.** It is strained more, so expect a shorter life.

![Other materials and friction](figures/soft_material.png)

## The parts

All sizes are in `finger_geometry.json` (finger frame: x = distance behind the pad plane, z = height above the seat, y = width). Left and right fingers are the same part.

![Soft finger](figures/drawing_soft_finger.png)
![Hard shell](figures/drawing_shell.png)
![Assembly](figures/drawing_assembly.png)

**How it goes together**

1. Slide the soft finger sideways onto the shell until the two holes line up. The shell reaches over the soft toe with a 4.5 mm lip, and a small ridge in the shell keeps the back wall down.
2. Drop an M5 washer (10 mm outside) and an M5 x 16 socket head screw through the big hole of the soft foot. Now the soft finger cannot slide off any more.
3. Set the finger on the seat, cross key in the slot of the knuckle.
4. Tighten with a bent 4 mm hex key from the side, about 0.5 N m. The head presses on hard plastic only. The key can turn 60 deg per bite.

**Pre-touch position.** At gripper position 0 both types lie on the pad plane x = 0. The hard fingers meet over the whole pad. The soft ones meet on the flat lower part and on the last 4 mm of the tip. The hollow between them stays open until something fills it. The soft tip is 13 mm further out than the hard one, so the robot needs a second tool point.

**Room for a sensor.** The back of the shell has a pocket of 4.0 x 30 x 24.5 mm for a later 20 x 29 mm board, open on one side, with a notch for the wires. The sensor itself is not designed.

**Print**

| Part | Material | Settings | Time | Plastic |
|---|---|---|---|---|
| Soft finger | PEBA 90A, or TPU 95A | on its side, 0.4 mm nozzle, 0.2 mm layers, solid, 30 mm/s, dry filament | 115 min | 15 g |
| Shell | PET-CF, or PETG | on its side, closed pocket wall down, solid | 65 min | 19 g |
| Hard finger | PET-CF, 0.6 mm hard nozzle | on its side, solid | 70 min | 22 g |
| Pad | TPU 95A | grip face on the bed, solid | 46 min | 8 g |

Times come from a slicer (Bambu Studio command line, A1 profile, 0.4 mm nozzle for all four, PETG profile as a stand-in for PET-CF). No part needs supports.

**Checks of the parts** (`make_geometry.py`, `check_solid.py`, `check_parts.py`): all pass.

| What | Value | Limit |
|---|---|---|
| Gap around screw head / washer | 1.15 / 0.4 mm | 0.5 / 0.3 mm |
| Free swing of the bent key | 60.15 deg | 60 deg, no spare room |
| Thread in the insert | 6.5 mm | 6 mm |
| Overlap of soft finger, shell, screw, key and knuckle in 3D | none | none |
| Strain in the soft foot, worst case | 8 % | 15 % |
| Front of the foot lifts, worst case | 0.7 mm | 1 mm |
| Shell, long hold at 41 N | 7.5 MPa | 10 MPa |
| Shell, 40 mm bar torn out | 13.2 MPa | 16 MPa |

With the real foot instead of clamped walls the tip gives 12 to 18 % more (1.7 mm at 20 N) and a bar comes out at 2 to 8 % less force. The tables above use clamped walls.

![Strain in the foot](figures/stress_foot.png)
![Stress in the shell](figures/stress_shell.png)

## Hard finger

4,248 blade profiles were run with beam theory (`doe_hard.py`): thickness at the tip, thickness at the top of the gusset, gusset height, gusset depth. Load 50 N, 5 mm below the tip. PET-CF with E = 3500 MPa. Allowed in the print plane: 10 MPa for a long hold, 16 MPa for a short load.

![Thickness taper of the hard finger](figures/hard_taper.png)

- The tip thickness hardly matters, the bending moment there is small. The thickness at the top of the gusset does.
- 5 mm at the top of the gusset gives 10.9 MPa, too much. 6.5 mm gives 6.4 MPa. That leaves room for what beam theory misses: the solid model finds 8.7 MPa in the inside corner.
- Thicker brings little: 8 mm there saves 0.06 mm of deflection and adds 1 g.
- The pick: 4.5 mm at the tip, 6.5 mm at z = 42 mm, 16 mm at the foot, R4 in the corner. It is 4 g lighter than the first draft in the CAD model (27 g, 0.17 mm by beam theory), which is stiffer than it needs to be.

| At 50 N | Tip | Tension | Compression | Limit |
|---|---|---|---|---|
| Beam theory, foot held | 0.29 mm | 6.4 MPa (largest) | | 10 MPa |
| Solid elements, bolted to the seat, load at the tip | 0.41 mm | 6.0 MPa | 8.7 MPa | 10 MPa |
| Load in the middle | 0.07 mm | 2.4 MPa | 6.6 MPa | 10 MPa |
| Load at the tip from behind | 0.42 mm | 5.9 MPa | 5.9 MPa | 10 MPa |

Under a long hold PET-CF creeps and the deflection about doubles. Near 50 °C the limit for a long hold falls to 5 MPa, and this finger is above that at 50 N. Then use it at 25 N or less, or make it thicker. **It is not made for 100 N:** the stress would be 12 to 17 MPa.

![Hard finger](figures/drawing_hard_finger.png)
![Stress in the hard finger](figures/stress_hard.png)

## What this does not prove

- **Nothing was printed or gripped.** This is a calculation.
- **Friction is a guess.** No friction value for PEBA was found. 0.3 is a judgment for hard plastic, published TPU 95A values run from 0.2 on cardboard to 0.8 on steel. Pull-out goes up and down with it.
- **Stiffness of printed PEBA 90A** comes from data sheets (71 to 100 MPa), not from a printed strip.
- **The study ran with a wall 4 to 5 % too stiff** (width factor, see Method). A new run with the right factor was started and stopped after 200 of 1,025 designs to save time. The finalists were compared at E 50, 75 and 110 MPa, a far wider range, so we do not expect another pick, but this was not run.
- **Time and wear.** Creep, fatigue, heat, layer strength and wear are not in the model.
- **Straight, centerd and clean.** The object sits square and in the middle of the 27 mm width. No twisted parts, no parts gripped by one edge, no dust or oil.
- **Real grippers give a little** and will hold less than "gripper still". Published numbers point the same way: a Festo finger of 80 mm holds only about 8 to 14 N at about 100 N of total grip (read by eye from the graphs in their [data sheet](https://ftp.festo.com/Public/PNEUMATIC/SOFTWARE_SERVICE/Documentation/2024/IT/DHAS_EN.PDF)). That finger is much softer.
- **The current finger is modeled less well.** Three of its checks against the second code fail. Its column in the table is good to about 20 %.
- **Fingers with many thin ribs** are not proven either. Two published cases of that kind do not match.
- **Flat things.** A flat block bridges the hollow and touches only two thin lines. Use the hard finger.
- **Thin parts.** The soft fingers just touch at position 0. A 4 mm thick part then gets less than 20 N per finger at the tip. Use the hard finger, or let the gripper close a little past zero.
- **Fit.** The 0.1 mm squeeze of the soft toe, the 0.2 mm side play and the 10.8 mm hole printed sideways are first guesses. Print the foot alone first.

## The test that would confirm it

About two hours of work after printing. All expected values are for PEBA 90A with E = 75 MPa.

1. **Stiffness of the plastic.** Print a strip 2.5 mm thick (6 lines), 20 mm wide, 80 mm long, standing on its edge like the finger wall. Clamp it with 50 mm free and hang 30 g on the end. The end should sink by 6 mm. 9 mm means E = 50 MPa, 4 mm means 110 MPa.
2. **Finger stiffness.** Bolt one finger with its shell to a plate, front face up. Lay a 20 mm bar across it, 10 mm from the tip, and hang 1, 2 and 4 kg from the bar. Then the same at mid height (44 mm above the seat). Guide the bar so that it can only move down, not roll along the finger. Read the travel with a caliper.

| Load | Bar at the tip | Bar in the middle |
|---|---|---|
| 1 kg (10 N) | 0.8 to 1.0 mm | 3.7 to 3.8 mm |
| 2 kg (20 N) | 1.5 to 1.7 mm | 6.6 to 6.7 mm |
| 4 kg (39 N) | 3.0 to 3.5 mm | 10.0 to 10.4 mm |

3. **Contact.** Ink a 40 mm bar, press it on with 2 kg, center 22 mm from the tip, and measure the print. Expected 11 to 12 mm of wall in contact, about 45 to 48 deg around the bar.
4. **Friction.** Pull a flat block of the same plastic across the bar material with a luggage scale. Friction = pull / weight. Put this number into `cases.py` (`MU`) before judging the next steps.
5. **The weak spot.** Grip a 20 mm bar with 20 N per finger, once with its center 12 mm and once 28 mm below the tip. The first one should stay. The second one should creep a few mm toward the tip by itself. This is the quickest test of the whole model.
6. **Pull-out.** Set the grip to 20 N per finger with a kitchen scale between the fingers (2.0 kg). Grip a bar with 2 mm of finger below it, pull it straight out with the luggage scale, and note the pull at 1 mm and the peak. Expected for both fingers together:

| Bar | At 1 mm | Peak, gripper locked | Peak, gripper keeps 20 N |
|---|---|---|---|
| 20 mm | 31 N | 55 to 59 N | 31 N |
| 40 mm | 19 N | 81 to 88 N, less if the gripper gives | 30 N |
| 80 mm | 4 N | 30 N | 26 N |

7. **Creep.** Leave 4 kg on for one hour and read the travel again.
8. Do steps 2, 3, 5 and 6 on the current finger too. That checks the comparison.

The model is good enough if the travels agree within 25 % after step 1 and the pull-out within 25 % after step 4. If the real travel is larger, make the shell 5 mm higher first (`hs` in `make_geometry.py`). The soft part stays the same.

## Files

| File | What it does |
|---|---|
| `finger_geometry.json` | final outlines, holes, pockets, assembly steps |
| `beamfe.py`, `finger.py`, `cases.py` | beam model, both fingers, load cases |
| `solidfe.py`, `solid3d.py` | second code: 2D solid elements with contact, 3D solid elements |
| `verify.py` | all checks of the solvers |
| `doe_soft.py`, `doe_hard.py` | the design studies |
| `print_time.py` | slices parts and fits the print time formula (mean error 2 %, worst 6 %) |
| `parts.py`, `make_geometry.py`, `drawings.py` | the printed shapes, writes the JSON, the clearance table and the drawings |
| `check_solid.py`, `check_parts.py` | 3D overlaps; strain and stress in foot, shell and hard finger |
| `plots.py`, `style.py` | figures |
| `results/*.csv` | raw data, one row per design or check |

```
python verify.py closed          # also: mesh, solid, pull, slide, width, paper. Up to 3 minutes each
python doe_soft.py scan 1024     # 15 to 40 minutes on 4 cores
python doe_soft.py zoom          # about 1,800 designs, up to an hour
python doe_soft.py robust        # also: sizes, heights, sweep, material, place. 1 to 5 minutes each
python doe_hard.py scan
python print_time.py final       # also: fit, add
python make_geometry.py          # writes finger_geometry.json and the drawings
python check_solid.py
python check_parts.py foot       # also: shell, hard
python plots.py
```

Needs numpy, scipy, pandas, shapely, matplotlib, gmsh, and build123d for `check_solid.py`. `print_time.py` needs trimesh and Bambu Studio.
