# Bin picking simulation

![The simulated cell](results/link/media/overview.jpg)

A CR3 arm on the rolling cell takes mixed parts out of one small bin and puts them into a second one, with the two OLGA grippers. The physics engine is [MuJoCo](https://mujoco.org).

- **OLGA Link**: two swinging arms per finger, moved by one cam disc.
- **OLGA Rail**: two jaws on linear rails, moved by a pinion and two racks.
- **First design**: the older gripper with a NEMA 17 motor, kept only to compare with. Its own page is [results/first_design/README.md](results/first_design/README.md).

The grippers and the cell are designed, not built. Every number here is simulated or calculated. Nothing was measured on hardware.

**STUDY VERSIONS.** The numbers on this page were made with the design studies L4 and R2, because the final CAD was not finished. Each results part below says which CAD folder it used. They must be made again with the final CAD, one command per gripper.

## Run it

```
pip install -r requirements.txt
python run_all.py --gripper link
python run_all.py --gripper rail
```

Each command reads the CAD tables, builds the model, checks it, does 40 runs per bin, and writes tables, plots, pictures, a film and the results on this page. It uses 4 processes and takes about 30 minutes (Rail) to 50 minutes (Link).

| Command | What it does |
| --- | --- |
| `python run_all.py --gripper link --quick` | the same with 4 runs per bin into `results_quick/`, no film, about 5 to 10 minutes. The results on this page stay as they are |
| `python run_all.py --gripper link --folder PATH` | another CAD folder, for example a study |
| `python run_all.py --gripper link --fingers fingers_v2` | another finger file from `mechanical/common` |
| `python run_all.py --gripper first_design` | the first design on the same seeds, for the comparison |
| `python run_all.py --report` | only the comparison and this page again |
| `python what_if.py --gripper link --fingers fingers_v2` | other fingers on the same seeds, compared with the results |
| `python pick_place.py --gripper rail --bin tray --seed 3 --view` | one run in the live viewer |
| `python from_cad.py link` | only read the CAD, then look at `results/link/contact_shapes.png` |
| `python olga_checks.py link` | only the checks of the gripper |

### When the CAD changes

1. Run `python run_all.py --gripper link --quick`. Without `--folder` it takes `mechanical/link/` or `mechanical/rail/` as they are now. If the table there cannot be drawn yet, it says so and takes the study.
2. Read the lines that say `FAILED`. Look at `results_quick/<gripper>_quick/contact_shapes.png`: the colored outlines must follow the gray CAD.
3. Run the same command without `--quick`. It replaces the results and this page. Then run `what_if.py` again if you want that table, too.

Do not let the CAD files change between the run of one gripper and the other, the shared fingers in `mechanical/common` included. The page says `CAREFUL` if the results of one gripper do not come from the same drawing.

Everything comes from `table.py`, `params.py`, `calc.py` and `motion.json` of that folder. What they do not say is taken from `config/assume.json`, and `from_cad.py` says so. `config/<gripper>.json` names the source of each value under `motion.source`.

Tested on copies of the CAD: 100 g more in one part, a jaw of steel, the arm pivots moved by 2 mm, a thicker pad and fingertip. The model followed each time. With the moved pivot the check `motion_json` failed, as it should: `motion.json` was still the old one. So run `calc.py` of the CAD folder after such a change.

## Results

<!-- comparison: written by report.py -->

Every line: the same 40 seeds (360 to 399) with 12 parts each. In brackets the 95 % interval. For the parts it comes from drawing whole runs again, because parts of one run are not independent.

| Bin | Gripper | Parts moved | Bins emptied | Grips that worked | Median time per pick | Pushes | Arm stops |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bin 55 mm high | First design | 469 of 480, 97.7 % (96 to 99) | 35 of 40, 87.5 % (74 to 94) | 469 of 472 | 6.55 s | 149 | 0 |
| bin 55 mm high | OLGA Link | 376 of 480, 78.3 % (73 to 83) | 5 of 40, 12.5 % (6 to 26) | 376 of 376 | 6.1 s | 344 | 0 |
| bin 55 mm high | OLGA Rail R2 | 403 of 480, 84.0 % (80 to 88) | 6 of 40, 15.0 % (7 to 29) | 403 of 408 | 5.95 s | 317 | 0 |
| bin 120 mm high | First design | 55 of 480, 11.5 % (8 to 15) | 0 of 40, 0.0 % (0 to 9) | 55 of 56 | 6.21 s | 187 | 1 |
| bin 120 mm high | OLGA Link | 118 of 480, 24.6 % (20 to 29) | 0 of 40, 0.0 % (0 to 9) | 118 of 124 | 5.98 s | 295 | 3 |
| bin 120 mm high | OLGA Rail R2 | 12 of 480, 2.5 % (1 to 4) | 0 of 40, 0.0 % (0 to 9) | 12 of 12 | 5.36 s | 15 | 0 |

The same runs compared one by one. If the interval does not contain 0, the difference is probably more than chance. An interval that ends close to 0 is a weak sign, because several pairs are compared:

| Bin | Compared | Parts per run, more or fewer | 95 % interval | Bins emptied only by the first named, only by the second |
| --- | --- | --- | --- | --- |
| bin 55 mm high | OLGA Link against the first design | -2.33 | -2.9 to -1.8 | 1, 31 |
| bin 55 mm high | OLGA Link against OLGA Rail | -0.68 | -1.3 to +0.0 | 4, 5 |
| bin 55 mm high | OLGA Rail R2 against the first design | -1.65 | -2.1 to -1.2 | 1, 30 |
| bin 120 mm high | OLGA Link against the first design | +1.57 | +0.9 to +2.1 | 0, 0 |
| bin 120 mm high | OLGA Link against OLGA Rail | +2.65 | +2.0 to +3.2 | 0, 0 |
| bin 120 mm high | OLGA Rail R2 against the first design | -1.07 | -1.5 to -0.7 | 0, 0 |

**Why: the room beside the part.** Free room that a hand needs on each side of a 40 mm part before it can close on it, by height over the fingertips. First number: along the closing direction, from the side of the part outwards. Second number: across, from the middle of the part. A part that lies closer to a wall than that can only be gripped the other way round:

| Gripper | 10 mm high | 25 mm high | 50 mm high | 75 mm high | 100 mm high | 125 mm high |
| --- | --- | --- | --- | --- | --- | --- |
| First design | 14 / 14 mm | 16 / 14 mm | 23 / 14 mm | 60 / 20 mm | 60 / 26 mm | 60 / 26 mm |
| OLGA Link | 13 / 14 mm | 20 / 14 mm | 40 / 14 mm | 45 / 22 mm | 45 / 29 mm | 45 / 29 mm |
| OLGA Rail R2 | 13 / 14 mm | 20 / 14 mm | 40 / 14 mm | 64 / 35 mm | 64 / 35 mm | 64 / 35 mm |

**What if: other fingers.** The same gripper and the same seeds, only the finger file is another one (`what_if.py`):

| Bin | Gripper | Fingers | Parts moved | Bins emptied | Grips that worked | Arm stops | Parts per run against the line above |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bin 55 mm high | OLGA Link | `fingers` | 371 of 480, 77.3 % (71 to 83) | 5 of 40, 12.5 % (6 to 26) | 372 of 374 | 0 |  |
| bin 55 mm high | OLGA Link | `fingers_v1` | 406 of 480, 84.6 % (79 to 90) | 15 of 40, 37.5 % (24 to 53) | 406 of 408 | 0 | +0.88 (+0.3 to +1.4) |
| bin 55 mm high | OLGA Link | `fingers` | 371 of 480, 77.3 % (71 to 83) | 5 of 40, 12.5 % (6 to 26) | 372 of 374 | 0 |  |
| bin 55 mm high | OLGA Link | `fingers_v2` | 395 of 480, 82.3 % (76 to 88) | 7 of 40, 17.5 % (9 to 32) | 395 of 398 | 1 | +0.60 (-0.0 to +1.2) |
| bin 55 mm high | OLGA Rail R2 | `fingers` | 403 of 480, 84.0 % (80 to 88) | 6 of 40, 15.0 % (7 to 29) | 403 of 408 | 0 |  |
| bin 55 mm high | OLGA Rail R2 | `fingers_v1` | 401 of 480, 83.5 % (78 to 88) | 11 of 40, 27.5 % (16 to 43) | 401 of 406 | 0 | -0.05 (-0.8 to +0.6) |
| bin 55 mm high | OLGA Rail R2 | `fingers` | 403 of 480, 84.0 % (80 to 88) | 6 of 40, 15.0 % (7 to 29) | 403 of 408 | 0 |  |
| bin 55 mm high | OLGA Rail R2 | `fingers_v2` | 410 of 480, 85.4 % (81 to 89) | 10 of 40, 25.0 % (14 to 40) | 410 of 414 | 0 | +0.17 (-0.2 to +0.6) |

![All grippers and both bins](results/comparison.png)

<!-- end of comparison -->

### What the study versions show

This text was written by hand for the study versions L4 and R2 on 25 December 2026. Check it again after the runs with the final CAD.

- **The grip is not the problem.** 98 to 100 % of the grips worked with every gripper and in every bin. Almost all parts that stay behind stay because no finger fits beside them.
- **In the shallow bin the first design is still the best.** Its hand is narrow at the height of the rim: 23 mm beside the part at 50 mm over the tips, both OLGA grippers need 40 mm. The planner was made with the first design, so a part of the difference can come from there.
- **No gripper emptied the deep bin.** Its floor is only about 190 x 137 mm. OLGA Link gets in best, because its body stays 44 mm beside the part. OLGA Rail (64 mm) can hardly get in at all. A part in a bin this deep needs a wider bin or longer fingers.
- **The foot of the finger counts for OLGA Link.** With the first finger file it moved 406 of 480 parts, with the second 395, with the present one 371. The first two need 32 mm beside the part at 50 mm over the tips, the present one 40 mm. The slimmer tip of the present finger did not help here. For OLGA Rail the three finger files make no clear difference (401, 410 and 403).
- **The table test is easy for OLGA Rail**, with known positions: all 480 small parts were moved.
- **OLGA Link is just over the load limit of the CR3** with 0.7 kg at the fingertips and the hand held level (2.4 of 2.35 N m). Short knocks in the runs went up to 10.3 N m, for the first design up to 8.4 and for OLGA Rail up to 6.1. The limit is for a steady load. Whether the robot takes such knocks is not known.

### OLGA Link

<!-- link: written by report.py -->

**OLGA Link: design in mechanical/link as it was on 2026-12-25 16:20.** CAD folder `mechanical/link`, fingers from `mechanical/common/fingers.py`. All masses and forces are calculated.

40 and 40 runs, seeds 360 to 399, 122 minutes of simulated time.

|  | bin 55 mm high | bin 120 mm high |
| --- | --- | --- |
| Parts moved by their own grip | 376 of 480, 78.3 % (73 to 83) | 118 of 480, 24.6 % (20 to 29) |
| Grips that worked, every try counted | 376 of 376, 100.0 % (99 to 100) | 118 of 124, 95.2 % (90 to 98) |
| Bins emptied | 5 of 40, 12.5 % (6 to 26) | 0 of 40, 0.0 % (0 to 9) |
| Parts left in the bin, fell outside | 103, 0 | 361, 0 |
| Pushes to free a part | 344 | 295 |
| Runs ended by an arm stop | 0 | 3 |
| Time from plan to release, median, highest | 6.1 s, 8.2 s | 5.98 s, 8.0 s |
| Movement of the part in the hand, median, 95 % below, highest | 0.18, 0.52, 21.4 mm | 0.3, 0.7, 2.5 mm |
| Good picks in which the part turned by more than 3 degrees | 6 | 3 |
| Friction force divided by weight and inertia, lowest, median | 4.7, 61.0 | 4.8, 56.5 |
| Highest force on one pad | 67.4 N | 59.5 N |
| Highest joint speed (cap 90 deg/s) | 88.8 deg/s | 90.3 deg/s |
| Lowest margin against tipping of the cell | 3.1 | 3.6 |

**What went wrong**

| Bin | What | Cause | Count | Parts |
| --- | --- | --- | --- | --- |
| bin 55 mm high | part not moved | no free grip | 103 | bar 14, cube 14, block 13, roller 12, bottle 12, print 10, pin 7, rod 7, carton 6, tube 4, ring 4 |
| bin 55 mm high | double pick | came along with another part | 1 | bar |
| bin 120 mm high | pick failed | blocked on the way down | 1 | rod |
| bin 120 mm high | pick failed | stuck on the way up | 1 | pin |
| bin 120 mm high | pick failed | arm stopped, hit something | 3 | slug 2, tube |
| bin 120 mm high | pick failed | slipped out, fell into the second bin | 1 | print |
| bin 120 mm high | part not moved | no free grip | 331 | rod 30, ring 30, cube 30, block 29, bar 29, roller 29, tube 29, print 28, pin 28, bottle 25, carton 25, slug 19 |
| bin 120 mm high | part not moved | arm stopped, hit something | 30 | cube 3, block 3, print 3, slug 3, roller 3, rod 3, tube 3, ring 3, bar 2, pin 2, bottle, carton |
| bin 120 mm high | double pick | came along with another part | 1 | print |

What was in the way of the 103 parts that stayed in the shallow bin ([left_over.csv](results/link/shallow/left_over.csv)): 60 times the bin wall; 26 times a wall on one side, a part on the other, one of them gone would be enough; 9 times other parts; 8 times a wall and other parts, both must go.

**By part**

| Part | Mass, g | Moved, bin 55 mm high | Moved, bin 120 mm high | Force per pad, N | Movement in the hand, median, highest, mm |
| --- | --- | --- | --- | --- | --- |
| cube | 72 | 26 of 40 | 7 of 40 | 52.5 | 0.15, 0.46 |
| block | 68 | 27 of 40 | 8 of 40 | 52.4 | 0.24, 3.12 |
| print | 40 | 30 of 40 | 8 of 40 | 42.3 | 0.18, 6.82 |
| bar | 33 | 25 of 40 | 9 of 40 | 52.3 | 0.16, 0.5 |
| pin | 244 | 33 of 40 | 10 of 40 | 52.4 | 0.16, 0.73 |
| slug | 718 | 40 of 40 | 18 of 40 | 52.2 | 0.2, 15.4 |
| roller | 28 | 28 of 40 | 8 of 40 | 42.3 | 0.22, 0.56 |
| rod | 43 | 33 of 40 | 7 of 40 | 52.3 | 0.16, 0.86 |
| tube | 27 | 36 of 40 | 8 of 40 | 42.5 | 0.24, 21.44 |
| ring | 95 | 36 of 40 | 7 of 40 | 52.5 | 0.23, 0.7 |
| bottle | 92 | 28 of 40 | 14 of 40 | 42.4 | 0.21, 1 |
| carton | 20 | 34 of 40 | 14 of 40 | 32.1 | 0.19, 7.95 |

**Load on the robot**

|  | value | limit of the CR3 |
| --- | --- | --- |
| Gripper alone | 1.268 kg, centre of mass 84 mm ahead, 1 mm beside | 3 kg, 80 mm, 60 mm |
| With the heaviest part | 2.04 kg, 138 mm ahead | 3 kg, 80 mm |
| The same held level, bending moment | 2.76 N m | 2.35 N m |
| Part mass that reaches the limit when held level | 588 g |  |
| Highest bending moment in the runs, short knocks included | 6.25 N m (bin 55 mm high, 30 picks above, at most 0.4 s), 4.59 N m (bin 120 mm high, 11 picks above, at most 0.08 s) | 2.35 N m |

**Checks of the gripper model**

| Check | Result |  |
| --- | --- | --- |
| Contact shapes against the CAD | nothing of the CAD sticks out, extra size at most 0.55 mm in the last 30 mm at the tip (goal 0.5, limit 0.55) and 1.67 mm elsewhere (limit 2) | pass |
| Stroke, with springs pulling | -0.12 to 136.08 mm. Play and spring bend take 1.76 mm at the open end | pass |
| Motor turn for the stroke | 261.8 deg | pass |
| Height of the fingertips over the stroke | moves -17.9 to 1.7 mm, at most 0.013 mm off the CAD | pass |
| Loop closure, pad tilt | largest gap 0.0005 mm, tilt 0.0017 deg | pass |
| Pad force for a given motor torque | at most 1.12 % off motion.json | pass |
| Force that the controller reaches, 10 to 70 N asked | +0.6 to +3.4 N | pass |
| Motor without power, 0.7 kg part, shaken with 0.5 g (twice the robot) | 5 mm: 31.0 N, moved 1.99 mm, 45 mm: 32.3 N, moved 0.05 mm, 60 mm: 35.3 N, moved 0.07 mm, 130 mm: 51.4 N, moved 0.52 mm | **FAIL** |
| The same with 1 g, not required | 5 mm: moved 4.31 mm, 45 mm: moved 1.0 mm, 60 mm: moved 0.44 mm, 130 mm: moved 0.58 mm |  |
| Open and close over 140 mm, 1 A supply | 0.65 s, 0.98 s |  |
| Static load on the flange with 0.7 kg at the fingertips | 1.968 kg, 128.0 mm ahead, 2.47 of 2.35 N m. Heaviest part that stays inside: 0.64 kg | **FAIL** |

**[Film](results/link/media/picking.mp4)**

![The cell](results/link/media/overview.jpg)
![Closing on a part](results/link/media/grip.jpg)
![Carrying](results/link/media/carry.jpg)
![In the deep bin](results/link/media/deep.jpg)
![The run that left the most parts behind](results/link/media/left_over.jpg)

Plots: [contact shapes against the CAD](results/link/contact_shapes.png), [gripper checks](results/link/checks.png), [success, bin 55 mm high](results/link/shallow/plots/success.png), [time, bin 55 mm high](results/link/shallow/plots/time.png), [flange load, bin 55 mm high](results/link/shallow/plots/flange_load.png), [grip safety, bin 55 mm high](results/link/shallow/plots/grip_safety.png), [one pick, bin 55 mm high](results/link/shallow/plots/one_pick.png), [joints, bin 55 mm high](results/link/shallow/plots/joints.png), [success, bin 120 mm high](results/link/deep/plots/success.png), [time, bin 120 mm high](results/link/deep/plots/time.png), [flange load, bin 120 mm high](results/link/deep/plots/flange_load.png), [grip safety, bin 120 mm high](results/link/deep/plots/grip_safety.png), [one pick, bin 120 mm high](results/link/deep/plots/one_pick.png), [joints, bin 120 mm high](results/link/deep/plots/joints.png). Tables and logs of every run: `results/link/`.

<!-- end of link -->

### OLGA Rail

<!-- rail: written by report.py -->

**OLGA Rail R2: study version, not the final design.** CAD folder `mechanical/design/one_shape/R2`, fingers from `mechanical/common/fingers.py`. All masses and forces are calculated.

40 and 40 runs, seeds 360 to 399, 82 minutes of simulated time.

|  | bin 55 mm high | bin 120 mm high |
| --- | --- | --- |
| Parts moved by their own grip | 403 of 480, 84.0 % (80 to 88) | 12 of 480, 2.5 % (1 to 4) |
| Grips that worked, every try counted | 403 of 408, 98.8 % (97 to 100) | 12 of 12, 100.0 % (76 to 100) |
| Bins emptied | 6 of 40, 15.0 % (7 to 29) | 0 of 40, 0.0 % (0 to 9) |
| Parts left in the bin, fell outside | 77, 0 | 468, 0 |
| Pushes to free a part | 317 | 15 |
| Runs ended by an arm stop | 0 | 0 |
| Time from plan to release, median, highest | 5.95 s, 8.0 s | 5.36 s, 6.6 s |
| Movement of the part in the hand, median, 95 % below, highest | 0.18, 0.57, 3.9 mm | 0.28, 0.43, 0.5 mm |
| Good picks in which the part turned by more than 3 degrees | 8 | 0 |
| Friction force divided by weight and inertia, lowest, median | 4.6, 58.2 | 5.7, 39.8 |
| Highest force on one pad | 62.3 N | 53.2 N |
| Highest joint speed (cap 90 deg/s) | 88.8 deg/s | 88.8 deg/s |
| Lowest margin against tipping of the cell | 3.7 | 5.2 |

**What went wrong**

| Bin | What | Cause | Count | Parts |
| --- | --- | --- | --- | --- |
| bin 55 mm high | pick failed | stuck on the way up | 4 | slug 4 |
| bin 55 mm high | pick failed | slipped out | 1 | bottle |
| bin 55 mm high | part not moved | no free grip | 77 | bar 12, print 10, block 10, roller 9, rod 9, bottle 8, cube 7, tube 5, pin 3, carton 2, slug, ring |
| bin 120 mm high | part not moved | no free grip | 468 | block 40, print 40, roller 40, rod 40, ring 40, cube 39, bar 39, pin 39, tube 39, bottle 38, carton 37, slug 37 |

What was in the way of the 77 parts that stayed in the shallow bin ([left_over.csv](results/rail/shallow/left_over.csv)): 59 times the bin wall; 13 times a wall on one side, a part on the other, one of them gone would be enough; 2 times a wall and other parts, both must go; 2 times other parts; 1 times nothing at the part itself: no way in, no free place, or given up.

**By part**

| Part | Mass, g | Moved, bin 55 mm high | Moved, bin 120 mm high | Force per pad, N | Movement in the hand, median, highest, mm |
| --- | --- | --- | --- | --- | --- |
| cube | 72 | 33 of 40 | 1 of 40 | 51.9 | 0.12, 0.42 |
| block | 68 | 30 of 40 | 0 of 40 | 51.9 | 0.17, 0.61 |
| print | 40 | 30 of 40 | 0 of 40 | 41.6 | 0.27, 2.71 |
| bar | 33 | 28 of 40 | 1 of 40 | 51.8 | 0.17, 0.51 |
| pin | 245 | 37 of 40 | 1 of 40 | 52 | 0.13, 0.58 |
| slug | 719 | 39 of 40 | 3 of 40 | 52.1 | 0.21, 1.3 |
| roller | 28 | 31 of 40 | 0 of 40 | 41.6 | 0.13, 0.65 |
| rod | 43 | 31 of 40 | 0 of 40 | 51.7 | 0.16, 0.43 |
| tube | 27 | 35 of 40 | 1 of 40 | 41.1 | 0.16, 0.63 |
| ring | 95 | 39 of 40 | 0 of 40 | 51.8 | 0.21, 0.51 |
| bottle | 92 | 32 of 40 | 2 of 40 | 41.7 | 0.2, 2.05 |
| carton | 20 | 38 of 40 | 3 of 40 | 33.1 | 0.22, 3.88 |

**Load on the robot**

|  | value | limit of the CR3 |
| --- | --- | --- |
| Gripper alone | 1.304 kg, centre of mass 74 mm ahead, 1 mm beside | 3 kg, 80 mm, 60 mm |
| With the heaviest part | 2.07 kg, 111 mm ahead | 3 kg, 80 mm |
| The same held level, bending moment | 2.25 N m | 2.35 N m |
| Part mass that reaches the limit when held level | 863 g |  |
| Highest bending moment in the runs, short knocks included | 6.09 N m (bin 55 mm high, 33 picks above, at most 0.36 s), 0.99 N m (bin 120 mm high, 0 picks above, at most 0.0 s) | 2.35 N m |

**Table test: small parts lying free on a tray**

40 runs with 12 parts each, 0.4 to 5 g, 3 to 10 mm high, 10 to 15 N per pad, fingertips 0.8 mm over the tray. Moved: 480 of 480, 100.0 % (99 to 100). Grips that worked: 480 of 480, 100.0 % (99 to 100). Median 5.63 s per pick, 10.3 parts per minute. Movement in the hand: median 0.2 mm, highest 0.7 mm.

Every kind of part was moved in every run.

**Checks of the gripper model**

| Check | Result |  |
| --- | --- | --- |
| Contact shapes against the CAD | nothing of the CAD sticks out, extra size at most 0.56 mm in the last 30 mm at the tip (goal 0.5, limit 0.55) and 1.56 mm elsewhere (limit 2) | **FAIL** |
| Stroke, with springs pulling | -0.14 to 139.19 mm. Play and spring bend take 0.67 mm at the open end | pass |
| Motor turn for the stroke | 334.2 deg | pass |
| Height of the fingertips over the stroke | moves -0.0 to -0.0 mm, at most 0.0 mm off the CAD | pass |
| Loop closure, pad tilt | largest gap 0.0 mm, tilt 0.0 deg | pass |
| Pad force for a given motor torque | at most 0.02 % off calc.py, rack_force() without friction | pass |
| Force that the controller reaches, 10 to 70 N asked | +0.6 to +4.1 N | pass |
| Motor without power, 0.7 kg part, shaken with 0.5 g (twice the robot) | 5 mm: 30.7 N, moved 0.01 mm, 45 mm: 32.1 N, moved 0.01 mm, 60 mm: 37.1 N, moved 0.02 mm, 130 mm: 57.2 N, moved 0.08 mm | pass |
| The same with 1 g, not required | 5 mm: moved 0.04 mm, 45 mm: moved 0.04 mm, 60 mm: moved 0.04 mm, 130 mm: moved 0.12 mm |  |
| Open and close over 140 mm, 1 A supply | 0.66 s, 1.36 s |  |
| Static load on the flange with 0.7 kg at the fingertips | 2.004 kg, 100.2 mm ahead, 1.97 of 2.35 N m. Heaviest part that stays inside: 0.97 kg | pass |

**[Film](results/rail/media/picking.mp4)**

![The cell](results/rail/media/overview.jpg)
![Closing on a part](results/rail/media/grip.jpg)
![Carrying](results/rail/media/carry.jpg)
![In the deep bin](results/rail/media/deep.jpg)
![Table test](results/rail/media/tray.jpg)
![The run that left the most parts behind](results/rail/media/left_over.jpg)

Plots: [contact shapes against the CAD](results/rail/contact_shapes.png), [gripper checks](results/rail/checks.png), [success, bin 55 mm high](results/rail/shallow/plots/success.png), [time, bin 55 mm high](results/rail/shallow/plots/time.png), [flange load, bin 55 mm high](results/rail/shallow/plots/flange_load.png), [grip safety, bin 55 mm high](results/rail/shallow/plots/grip_safety.png), [one pick, bin 55 mm high](results/rail/shallow/plots/one_pick.png), [joints, bin 55 mm high](results/rail/shallow/plots/joints.png), [success, bin 120 mm high](results/rail/deep/plots/success.png), [time, bin 120 mm high](results/rail/deep/plots/time.png), [flange load, bin 120 mm high](results/rail/deep/plots/flange_load.png), [grip safety, bin 120 mm high](results/rail/deep/plots/grip_safety.png), [one pick, bin 120 mm high](results/rail/deep/plots/one_pick.png), [joints, bin 120 mm high](results/rail/deep/plots/joints.png), [success, tray](results/rail/tray/plots/success.png), [time, tray](results/rail/tray/plots/time.png), [flange load, tray](results/rail/tray/plots/flange_load.png), [grip safety, tray](results/rail/tray/plots/grip_safety.png), [one pick, tray](results/rail/tray/plots/one_pick.png), [joints, tray](results/rail/tray/plots/joints.png). Tables and logs of every run: `results/rail/`.

<!-- end of rail -->

## How the numbers were made

A seed is the number that decides how the parts fall into the bin. The same seed gives the same parts in the same places for every gripper.

- The results come from **seeds 360 to 399**. The planner, the models and the settings were fixed before anybody looked at them. All three grippers use the same planner.
- **Seeds 320 to 359 do not count.** They were meant to be the results. The first 40 runs with OLGA Link (374 of 480 parts, 7 of 40 bins) showed two faults in the robot program, so everything was stopped. (1) After a grip was lost low in the bin, the open fingers stood close to other parts, the planner found no way out, and it used up all its pushes without moving. Now the arm goes straight up, slowly, and plans again. Pushes that the arm cannot get to are no longer counted. (2) The program lifted as soon as the controller said "object". When one finger touches a heavy part first and pushes it, that comes too early. Twelve grips failed in these runs, eight of them on the 700 g slug. Now the program also waits until the fingers stand still.
- **OLGA Link ran twice on seeds 360 to 399.** The finger drawing changed between its first run and the run of OLGA Rail, so Link was run again with the new finger, for a fair comparison. Nothing else was changed. The first time it moved 395 of 480 parts (shallow bin) and 122 (deep bin), the second time 371 and 133. The new finger is thicker at its foot, just at the height of the bin rim. See "What if: other fingers". After the runs of both grippers, a rib inside the finger, under the pad, became 1 mm shorter in the drawing. It cannot touch a part, so nothing was run again.
- **The planner is the one of the first design, and that may favour it.** It was made with that gripper, on seeds 0 to 15, 100 to 139, 200 to 239 and 240 to 279. The OLGA grippers got much less tuning.
- The first design has two results. Its own page shows seeds 280 to 319 with the older planner: 448 of 480 parts. The table above shows seeds 360 to 399 with the planner of today: 469 of 480. How much of that comes from the planner and how much from the other seeds was not tested.
- What else was changed for the OLGA grippers was tried on seeds 0 to 7: the tips of OLGA Link move up and down while it closes, so the fingers start higher. A push is now checked against the walls over its whole way, because the wide body of OLGA Rail hit a wall in the deep bin. The tray got its own finger gaps. The other changes only save computer time.
- The contact pieces are now cut a second time, more finely, if they are too big. This came after the runs. The pieces of OLGA Link L4 stay exactly the same. For OLGA Rail R2 the one spot of 0.56 mm would go down to 0.41 mm, but the runs were not repeated for that.
- Before these changes the rearranged code repeated two published runs of the first design (seeds 280 and 285) step for step.
- Two limits of the gripper checks were set after the first results were seen. Force of the controller: 15 % or 2 N, it was 2.5 N before. The firmware page itself expects 10 to 14 % from the motor alone. Shaking without power: 0.5 g must hold, 1 g is only reported. The robot in this simulation reaches 0.25 g.

## What is taken from the CAD and what is assumed

| Calculated from the CAD | Assumed |
| --- | --- |
| Mass, centre of mass and inertia of every moving group, bought parts included, as the CAD kit adds them up | Friction of the pads: 0.40 on metal, 0.30 on plastic, 0.20 on cardboard, from published tests, not with these pads |
| Pivots, slides and the opening for every motor angle | Efficiency 93 % (Link) and 95 % (Rail) if the CAD folder gives none |
| Contact shapes: convex pieces that follow the outlines | Damping of the drive: 15 % of critical |
| Force of the closing springs | Stiffness and damping of the contacts |
| Motor torque limit, if `motion.json` gives it | Rubber of the pads: no give, one friction value |
| Free play at one fingertip without springs, typical: 0.53 mm (Link), 0.12 mm (Rail), from `calc.py` | |
| Stiffness from fingertip to motor at 50 N: 80 N/mm (Link), 235 N/mm (Rail), from `calc.py`. The bend of the printed finger is not in it | |
| Numbers of the controller, read from `software/firmware_ak` | |

Assumed values are in `config/assume.json` and `config/scene.json`. The play and stiffness in `assume.json` are only used for a CAD folder whose `calc.py` does not give them.

Finger files in `mechanical/common`: `fingers.py` is the current one (7 mm at the tip, foot in one line). `fingers_v2.py` is the one before it (same tip, the foot is a flat step, so it is slimmer 35 to 55 mm above the tip). `fingers_v1.py` is the first one (8 mm at the tip).

## What is modelled

- **Contact shapes.** They decide the result. `from_cad.py` cuts each group into convex pieces that lie around the CAD, about 0.5 mm bigger at most in the last 30 mm at the fingertip (0.55 mm still passes) and 2 mm elsewhere, and never smaller. It then compares them with the CAD solids and writes the largest difference. The springs and the posts and tubes in them are left out on purpose. They stand up to 2.9 mm out of the shapes, 70 mm or more above the fingertips. Hollows inside a part count as solid.
- **OLGA Link.** Inner arm, outer arm and knuckle of each side are a real closed loop. Both sides hang on one cam disc: the opening follows the motor angle by the cam table. The tips move up and down over the stroke.
- **OLGA Rail.** Two slides, two racks, one pinion.
- **Motor AK45-10.** Rotor inertia at the output, drag, torque limit, 1 A supply limit and speed limit. The closing springs keep pressing when the power is gone.
- **Controller.** Written after `software/firmware_ak`, with its numbers. `from_cad.py` reads the numbers from the firmware each time, the firmware was still being changed when the runs were made. If the way of working changes there, `ak45.py` must be changed by hand. Homing, parking, heat and faults are left out. It closes with a set speed, feels the part, raises the force, holds it, and reports "object" or "no object" from motor torque and angle only. Two things are different from the firmware: it does not slow down below 5 mm and at the open end, and moves are planned in opening, not in motor angle. Grip force 50 N on metal, 40 N on plastic, 30 N on cardboard.
- **Arm, cell, shallow bin and parts** are those of the first design, unchanged. CR3 with joint speed at or below 50 % (90 deg/s).
- **Deep bin.** 120 mm high, same floor as the shallow one, less lean, so that the rim is not much wider.
- **Table test for OLGA Rail.** 12 small parts of 0.4 to 5 g on a flat tray, picked with 10 or 15 N.

## What is not modelled

- **No camera.** The planner gets the exact pose and size of every part. Real runs will be worse. With the first design an error of 2 mm cost 14 of 100 parts.
- **Bending of the plastic parts** apart from one spring value between fingertip and motor.
- **Stiff pads.** Real rubber holds a wider strip of the part.
- **Friction is a table value**, on dusty cardboard it can be far off.
- **No force sensor on the real arm.** The simulation reads the force at the flange to stop a move at 30 N.
- Cables, dust, wear, temperature and the soft fingers.
- **The camera on the gripper.** The two OLGA grippers are modelled without it, because it is not in their CAD tables. The model of the first design has its camera. That is a small advantage for OLGA.

## Files

| File | What it is |
| --- | --- |
| `run_all.py` | the one command |
| `design.py` | remembers which drawing the results were made from |
| `from_cad.py` | CAD folder to `config/<gripper>.json` and `assets/<gripper>/` |
| `olga_model.py`, `ak45.py` | model of the OLGA grippers, motor and controller |
| `first_model.py`, `first_drive.py`, `first_kin.py` | the first design |
| `hands.py` | gives the planner one gripper with opening, tip height and contact shapes |
| `arm_model.py`, `motion.py`, `scene_model.py`, `make_assets.py` | arm, paths, cell, bins and parts |
| `grasping.py`, `pick_place.py` | planning and the pick and place cycle |
| `olga_checks.py`, `first_checks.py`, `first_pullout.py`, `first_studies.py` | tests of the grippers |
| `batch.py`, `analyze.py`, `compare.py`, `what_if.py`, `left_over.py`, `report.py` | many runs, tables, plots, comparison, this page |
| `render.py`, `make_media.py` | pictures and film |
| `config/` | everything that can be changed without touching code |
| `model/` | the grippers alone and the whole cell as MuJoCo files, written by the scripts |
| `results/<gripper>_<fingers>/` | the runs with other fingers, from `what_if.py` |
| `results/<gripper>/<bin>/` | `runs.csv` (one line per run), `picks.csv` (one line per pick), `by_part.csv`, `failures.csv`, `summary.json`, `logs/` (25 lines per second), plots |

Replay any run with `python pick_place.py --gripper link --bin shallow --seed N --view`.

Meshes of the arm: Dobot, MIT licence, see `assets/cr3/LICENSE`.
