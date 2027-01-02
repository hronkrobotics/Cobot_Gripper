# Tubes that stand upright

OLGA Iris has three round fingers. OLGA Link and OLGA Rail have two flat ones. We think three fingers are better for round parts. Four tests check that, and they also show what the third finger costs.

Everything here is simulated with [MuJoCo](https://mujoco.org). Nothing was measured on hardware. How to check it with a real hand: [test T25](../../tests/protocols/8_standing_tubes.md).

## The plan

Written on 2 January 2027, before the runs that count. We had tried the programs before with other tables, so we had an idea of what would come out. The limits below were written down after those trials. All runs that count started one minute after the commit, `table` at the same time as the others. Since the first result nothing in this part was changed.

| Test | Question | What changes | Runs |
| --- | --- | --- | --- |
| 1. Off the middle | The hand comes down beside the tube. Where is the tube after the grip? | 5 tubes from 20 to 100 mm, 0 to 12 mm off the middle, 24 directions, 4 friction values, one grip or two | 10,860 |
| 2. Pull | How hard can something pull until the tube slips? | 5 tubes, 24 directions, at the middle of the grip or at the lower end of the tube. Friction 0.4, with the 40 mm tube also 0.2, 0.3 and 0.6 | 1,212 |
| 3. Room | How close together may tubes stand? | 4 tubes, in a row, in a square pattern, in a honeycomb pattern | 36 |
| 4. Robot | The robot takes six tubes from a table and puts each one on its mark. The camera sees every tube up to 6 mm beside its true place | 10, 15, 25 or 35 mm between the tubes, and three controls | 720 tables, 4,320 tubes |

**The same for every hand.** The tubes are aluminum, 80 mm tall, with a 2.5 mm wall. The fingers reach 42 mm down over the tube. All fingers together press with 60 N: 2 x 30 N or 3 x 20 N. The friction is 0.4, our value for metal in all picking tests. In test 4 every hand gets the same 30 tables, the same camera errors and the same robot program. The robot tries each tube at most twice. It tries again if the closed hand is 1.5 mm further open or closed than the tube is wide.

**What we count**

- Test 1: how far the tube is from the middle of the hand after the grip, on average and in the worst direction. 1 mm or less counts as centered.
- Test 2: the force in the weakest direction. The tube slips when it has moved 2 mm, sunk 2 mm or leaned 5 degrees. The bending of the fingers is part of the 2 mm. The pull grows by 40 N per second and waits while the tube creeps.
- Test 3: the smallest gap between the tubes that still lets the hand get down over the one in the middle. It stays 1.5 mm away from all the others.
- Test 4, the main result: the share of the tubes that stand on their mark and not more than 3 mm beside it, with 25 mm between the tubes. 3 mm is half of the largest camera error. We call a hand better only if the 95 % interval of the difference leaves out 0. For this we count tables and not tubes, because the tubes of one table depend on each other.

**What could speak against OLGA Iris**

- The third finger needs room. So test 4 also has tubes that stand only 10 and 15 mm apart.
- A tube far off the middle can jam between two fingers. More friction makes that worse, so test 1 runs with friction 0.2, 0.3, 0.4 and 0.6, and test 4 also with 0.2 and 0.6.
- A hand with two fingers can grip a second time from another side. If that centers the tube too, the third finger only saves time. This is a control in test 1 and in test 4 with 35 mm between the tubes.
- If the camera is right, every hand should be exact. This is the last control in test 4.

**A check of the simulation.** Pulled straight down, every tube has to slip at about friction x force, 24 N at friction 0.4, with all three hands. OLGA Iris may be a little lower: its fingers also press a little sideways, and that uses up part of the friction.

## Run it

In a fresh clone first [make the meshes](README.md#in-a-fresh-clone), then run `python from_cad.py link`, `rail` and `iris`.

```
python tubes.py off
python tubes.py pull
python tubes.py room
python tubes.py table
python tubes_report.py
```

With 4 processes `off` takes about 14 minutes, `pull` and `room` a few minutes and `table` about 45 minutes. `--quick` does a few runs into `results_quick/`. `tubes_report.py` writes the tables below. The charts are on the page about [round parts](../../../docs/results/round_parts.md).

We ran `table` twice with the same tables, because the first version of the program did not save where each tube stood. Every other number came out the same.

All tests with OLGA Iris ran three times, always with the same tables, tubes and directions. In the first runs its controller had the two numbers that the firmware uses for the flat fingers. The round fingers are stiffer, so the firmware got its own numbers for them, and we ran everything again. Then our tolerance study changed the play between motor and fingertip from 0.67 to 0.74 mm, and we ran everything a third time. The tables below use the third runs. The answers stayed the same: with 25 mm between the tubes 180, 180 and 179 of 180 tubes stood within 3 mm of their marks. With friction 0.6 it was 150, 148 and 158 tubes, so a difference of ten tubes there means nothing. The first results are in the commit `f2c23dc`, the plan is in `a06c274`.

The robot opens the hand 14 to 28 mm wider than the tube, because the camera can be 6 mm wrong. With a real OLGA Iris and a good camera open it only about 10 mm wider: if the motor driver stops, the springs shut the hand, and after a long way the blow comes close to what the printed arms can take.

## Results

<!-- results: written by tubes_report.py -->

### Test 4, the robot

Every line: 30 tables with six tubes each. In brackets the 95 % interval. Where it says 100 to 100, none of the 30 tables went wrong, and up to about one table in ten still could.

| Between the tubes | Hand | On the mark, 3 mm or less | On the mark, further off | Left on the table | Fallen | Share of 3 mm or less | Beside the mark, median | Time for six tubes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 mm | OLGA Link | **98** | 73 | 9 | 0 | 54 % (47 to 62) | 2.7 mm | 46 s |
| 10 mm | OLGA Rail | **99** | 72 | 9 | 0 | 55 % (47 to 62) | 2.7 mm | 44 s |
| 10 mm | OLGA Iris | **27** | 0 | 153 | 0 | 15 % (9 to 21) | 0.1 mm | no table done |
| 15 mm | OLGA Link | **105** | 75 | 0 | 0 | 58 % (50 to 66) | 2.7 mm | 46 s |
| 15 mm | OLGA Rail | **106** | 74 | 0 | 0 | 59 % (51 to 67) | 2.7 mm | 43 s |
| 15 mm | OLGA Iris | **113** | 0 | 66 | 1 | 63 % (49 to 76) | 0.1 mm | 43 s |
| 25 mm | OLGA Link | **111** | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 45 s |
| 25 mm | OLGA Rail | **111** | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 43 s |
| 25 mm | OLGA Iris | **179** | 0 | 1 | 0 | 99 % (98 to 100) | 0.1 mm | 43 s |
| 35 mm | OLGA Link | **98** | 82 | 0 | 0 | 54 % (49 to 60) | 2.8 mm | 44 s |
| 35 mm | OLGA Rail | **98** | 82 | 0 | 0 | 54 % (49 to 60) | 2.8 mm | 42 s |
| 35 mm | OLGA Iris | **178** | 0 | 2 | 0 | 99 % (97 to 100) | 0.1 mm | 43 s |

The same tables compared one by one. If the interval leaves out 0, we call the difference clear.

| Between the tubes | Compared | Difference in the share of 3 mm or less | Clear? |
| --- | --- | --- | --- |
| 10 mm | OLGA Iris against OLGA Link | -39 points (-49 to -30) | yes |
| 10 mm | OLGA Iris against OLGA Rail | -40 points (-49 to -31) | yes |
| 10 mm | OLGA Rail against OLGA Link | +1 points (+0 to +2) | no |
| 15 mm | OLGA Iris against OLGA Link | +4 points (-11 to +19) | no |
| 15 mm | OLGA Iris against OLGA Rail | +4 points (-11 to +18) | no |
| 15 mm | OLGA Rail against OLGA Link | +1 points (+0 to +2) | no |
| 25 mm | OLGA Iris against OLGA Link | +38 points (+30 to +46) | yes |
| 25 mm | OLGA Iris against OLGA Rail | +38 points (+30 to +46) | yes |
| 25 mm | OLGA Rail against OLGA Link | +0 points (+0 to +0) | no |
| 35 mm | OLGA Iris against OLGA Link | +44 points (+39 to +49) | yes |
| 35 mm | OLGA Iris against OLGA Rail | +44 points (+39 to +49) | yes |
| 35 mm | OLGA Rail against OLGA Link | +0 points (+0 to +0) | no |

The controls.

| Control | Hand | On the mark, 3 mm or less | On the mark, further off | Left on the table | Fallen | Share of 3 mm or less | Beside the mark, median | Time for six tubes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friction 0.2, 25 mm between the tubes | OLGA Link | **111** | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 46 s |
| Friction 0.2, 25 mm between the tubes | OLGA Rail | **111** | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 43 s |
| Friction 0.2, 25 mm between the tubes | OLGA Iris | **180** | 0 | 0 | 0 | 100 % (100 to 100) | 0.2 mm | 42 s |
| Friction 0.6, 25 mm between the tubes | OLGA Link | **111** | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 45 s |
| Friction 0.6, 25 mm between the tubes | OLGA Rail | **111** | 69 | 0 | 0 | 62 % (54 to 69) | 2.4 mm | 43 s |
| Friction 0.6, 25 mm between the tubes | OLGA Iris | **158** | 0 | 22 | 0 | 88 % (82 to 93) | 0.7 mm | 48 s |
| Every tube gripped twice, 35 mm between the tubes | OLGA Link | **174** | 6 | 0 | 0 | 97 % (93 to 99) | 0.2 mm | 69 s |
| Every tube gripped twice, 35 mm between the tubes | OLGA Rail | **174** | 6 | 0 | 0 | 97 % (93 to 99) | 0.2 mm | 65 s |
| Every tube gripped twice, 35 mm between the tubes | OLGA Iris | **178** | 0 | 2 | 0 | 99 % (97 to 100) | 0.1 mm | 67 s |
| The camera is right, 25 mm between the tubes | OLGA Link | **180** | 0 | 0 | 0 | 100 % (100 to 100) | 0.2 mm | 46 s |
| The camera is right, 25 mm between the tubes | OLGA Rail | **180** | 0 | 0 | 0 | 100 % (100 to 100) | 0.2 mm | 42 s |
| The camera is right, 25 mm between the tubes | OLGA Iris | **180** | 0 | 0 | 0 | 100 % (100 to 100) | 0.1 mm | 43 s |

### Test 1, off the middle

Friction 0.4. Beside the middle of the hand after the grip, mean and worst of 24 directions, in mm. "Lost" means that so many of the 24 tubes were not held at the end: they fell out or leaned by 10 degrees or more.

| Hand | Grips | Tube | Was 4 mm off | Was 8 mm off | Was 12 mm off | 1 mm or less from every side, up to |
| --- | --- | --- | --- | --- | --- | --- |
| OLGA Link | one | 20 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | one | 40 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | one | 60 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | one | 80 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | one | 100 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Link | two | 20 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 12 mm |
| OLGA Link | two | 40 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 | 12 mm |
| OLGA Link | two | 60 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 12 mm |
| OLGA Link | two | 80 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Link | two | 100 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | one | 20 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | one | 40 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | one | 60 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | one | 80 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | one | 100 mm | 2.5 / 4.0 | 5.1 / 8.0 | 7.6 / 12.0 | 0 mm |
| OLGA Rail | two | 20 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 12 mm |
| OLGA Rail | two | 40 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | two | 60 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | two | 80 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |
| OLGA Rail | two | 100 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 12 mm |
| OLGA Iris | one | 20 mm | 0.5 / 3.6 | 3.6 / 7.7 | 6.4 / 11.8, 3 lost | 2 mm |
| OLGA Iris | one | 40 mm | 0.0 / 0.1 | 3.2 / 7.4 | 5.9 / 11.3 | 6 mm |
| OLGA Iris | one | 60 mm | 0.0 / 0.1 | 1.0 / 7.6 | 5.0 / 11.7 | 6 mm |
| OLGA Iris | one | 80 mm | 0.0 / 0.1 | 0.0 / 0.1 | 3.9 / 11.3 | 8 mm |
| OLGA Iris | one | 100 mm | 0.0 / 0.1 | 0.1 / 0.2 | 4.5 / 34.1, 2 lost | 10 mm |
| OLGA Iris | two | 20 mm | 0.0 / 0.0 | 0.2 / 1.7 | 1.0 / 3.2, 1 lost | 6 mm |
| OLGA Iris | two | 40 mm | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 | 12 mm |
| OLGA Iris | two | 60 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 12 mm |
| OLGA Iris | two | 80 mm | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 12 mm |
| OLGA Iris | two | 100 mm | 0.0 / 0.1 | 0.0 / 0.1 | 0.0 / 0.1 | 12 mm |

How far off the tube may stand so that one grip still centers it to 1 mm or less from every side.

| Hand | Tube | Friction 0.2 | Friction 0.3 | Friction 0.4 | Friction 0.6 |
| --- | --- | --- | --- | --- | --- |
| OLGA Link | 20 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Link | 40 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Link | 60 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Link | 80 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Link | 100 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Rail | 20 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Rail | 40 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Rail | 60 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Rail | 80 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Rail | 100 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| OLGA Iris | 20 mm | 6 mm | 4 mm | 2 mm | 0 mm |
| OLGA Iris | 40 mm | 10 mm | 8 mm | 6 mm | 0 mm |
| OLGA Iris | 60 mm | 12 mm | 10 mm | 6 mm | 0 mm |
| OLGA Iris | 80 mm | 12 mm | 12 mm | 8 mm | 0 mm |
| OLGA Iris | 100 mm | 12 mm | 12 mm | 10 mm | 2 mm |

### Test 2, pull

Friction 0.4. Force at which the tube slips, in the weakest and in the strongest direction.

| Hand | Tube | Middle, weakest | Middle, strongest | Lower end, weakest | Lower end, strongest |
| --- | --- | --- | --- | --- | --- |
| OLGA Link | 20 mm | **26 N** | 70 N | **6 N** | 25 N |
| OLGA Link | 40 mm | **22 N** | 62 N | **5 N** | 28 N |
| OLGA Link | 60 mm | **19 N** | 64 N | **4 N** | 28 N |
| OLGA Link | 80 mm | **16 N** | 64 N | **4 N** | 30 N |
| OLGA Link | 100 mm | **14 N** | 67 N | **3 N** | 32 N |
| OLGA Rail | 20 mm | **28 N** | 76 N | **7 N** | 27 N |
| OLGA Rail | 40 mm | **26 N** | 76 N | **6 N** | 30 N |
| OLGA Rail | 60 mm | **24 N** | 63 N | **6 N** | 31 N |
| OLGA Rail | 80 mm | **26 N** | 64 N | **6 N** | 33 N |
| OLGA Rail | 100 mm | **26 N** | 63 N | **6 N** | 34 N |
| OLGA Iris | 20 mm | **53 N** | 68 N | **20 N** | 22 N |
| OLGA Iris | 40 mm | **54 N** | 67 N | **22 N** | 24 N |
| OLGA Iris | 60 mm | **55 N** | 67 N | **24 N** | 26 N |
| OLGA Iris | 80 mm | **56 N** | 70 N | **26 N** | 28 N |
| OLGA Iris | 100 mm | **56 N** | 72 N | **27 N** | 30 N |

The 40 mm tube with other friction, weakest direction, at the middle of the grip and at the lower end.

| Hand | Friction 0.2 | Friction 0.3 | Friction 0.4 | Friction 0.6 |
| --- | --- | --- | --- | --- |
| OLGA Link | 11 N / 2 N | 16 N / 4 N | 22 N / 5 N | 28 N / 7 N |
| OLGA Rail | 13 N / 3 N | 20 N / 4 N | 26 N / 6 N | 37 N / 9 N |
| OLGA Iris | 45 N / 18 N | 50 N / 20 N | 54 N / 22 N | 61 N / 26 N |

The check of the simulation: pulled straight down the tubes slip at 0.77 to 1.24 times friction x force. OLGA Link 0.96 to 1.24, OLGA Rail 1.02 to 1.07, OLGA Iris 0.77 to 1.01.

### Test 3, room

Smallest gap between the tubes that still lets the hand get down over the one in the middle.

| Hand | Tube | In a row | Square pattern | Honeycomb pattern |
| --- | --- | --- | --- | --- |
| OLGA Link | 20 mm | 0 mm | 21 mm | 31 mm |
| OLGA Link | 40 mm | 0 mm | 15 mm | 29 mm |
| OLGA Link | 60 mm | 0 mm | 9 mm | 27 mm |
| OLGA Link | 80 mm | 0 mm | 2 mm | 24 mm |
| OLGA Rail | 20 mm | 0 mm | 21 mm | 31 mm |
| OLGA Rail | 40 mm | 0 mm | 15 mm | 29 mm |
| OLGA Rail | 60 mm | 0 mm | 10 mm | 27 mm |
| OLGA Rail | 80 mm | 0 mm | 4 mm | 25 mm |
| OLGA Iris | 20 mm | 19 mm | 24 mm | 19 mm |
| OLGA Iris | 40 mm | 17 mm | 24 mm | 17 mm |
| OLGA Iris | 60 mm | 13 mm | 23 mm | 13 mm |
| OLGA Iris | 80 mm | 12 mm | 23 mm | 12 mm |

<!-- end of results -->
