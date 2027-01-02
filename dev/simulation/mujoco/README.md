# Bin picking simulation

![The simulated cell](results/link/media/overview.jpg)

A CR3 arm on the rolling cell takes mixed parts out of one small bin and puts them into a second one, with an OLGA hand. The physics engine is [MuJoCo](https://mujoco.org).

- **OLGA Link**: two swinging arms per finger, moved by one cam disc.
- **OLGA Rail**: two jaws on linear rails, moved by a pinion and two racks.
- **OLGA Iris**: three round fingers on swinging arms, all three geared to one pinion. It is made for round parts that stand free, so it also has its own tests: [tubes that stand upright](TUBES.md).
- **First design**: the older gripper with a NEMA 17 motor, kept only to compare with. Its own page is [results/first_design/README.md](results/first_design/README.md).

Every number here is simulated or calculated. Nothing was measured on hardware.

All runs on this page are from 2 January 2027, with the parts of that day. The runs of 25 December 2026 had earlier parts and other piles. They are in the history of this repository, and their result was nearly the same.

**Want better picking?** A program that lets the hand lean away from the wall is in [improved](improved/README.md). It was only tried in short runs with OLGA Link and OLGA Rail.

## Run it

```
pip install -r requirements.txt
python run_all.py --gripper link
python run_all.py --gripper rail
python run_all.py --gripper iris
```

Each command reads the CAD tables, builds the model, checks it, does 40 runs per bin, and writes tables, plots, pictures, a film and the results on this page. With 4 processes the runs of one hand took 9 to 34 minutes on our laptop. Reading the CAD, the checks and the film come on top, so plan an hour.

| Command | What it does |
| --- | --- |
| `python run_all.py --gripper link --quick` | the same with 4 runs per bin into `results_quick/`, no film, about 3 to 10 minutes. The results on this page stay as they are |
| `python run_all.py --gripper link --folder PATH` | another CAD folder, for example a study |
| `python run_all.py --gripper link --fingers fingers_v2` | another finger file from `mechanical/common` |
| `python run_all.py --gripper first_design` | the first design on the same seeds, for the comparison |
| `python run_all.py --report` | only the comparison and this page again |
| `python what_if.py --gripper link --fingers fingers_v2` | other fingers on the same seeds, compared with the results |
| `python pick_place.py --gripper rail --bin tray --seed 3 --view` | one run in the live viewer |
| `python from_cad.py link` | only read the CAD (it needs the tools of [mechanical/cadkit](../../../mechanical/cadkit/README.md)), then look at `results/link/contact_shapes.png` |
| `python olga_checks.py link` | only the checks of the gripper |
| `python tubes.py table --quick` | tubes that stand upright, a few trial runs. The plan and the full runs are in [TUBES.md](TUBES.md) |

### In a fresh clone

The folder `assets/` with the meshes is not in the repository, because it is large. Make it once:

1. Install the CAD tools: `pip install build123d numpy scipy matplotlib shapely trimesh manifold3d vtk ezdxf openpyxl pillow mujoco`. What they are for stands in [mechanical/cadkit](../../../mechanical/cadkit/README.md).
2. Clone two more repositories: [the files of the arm](https://github.com/Dobot-Arm/TCP-IP-ROS-6AXis) from Dobot (MIT license) and [the robot cell](https://github.com/hronkrobotics/CR3_Robot_Cell).
3. Run `python make_assets.py --arm PATH/TCP-IP-ROS-6AXis --step PATH/CR3_Robot_Cell/cad/CR3_Robot_Cell.step`.

`run_all.py` makes the meshes of the hands itself.

### When the CAD changes

1. Run `python run_all.py --gripper link --quick`. Without `--folder` it takes `mechanical/link/`, `mechanical/rail/` or `mechanical/iris/` as they are now. If the table there cannot be drawn, it says so and stops.
2. Read the lines that say `FAILED`. Look at `results_quick/<gripper>_quick/contact_shapes.png`: the colored outlines must follow the gray CAD.
3. Run the same command without `--quick`. It replaces the results and this page. Then run `what_if.py` again if you want that table, too.

Do not let the CAD files change between the run of one hand and the next, the shared fingers in `mechanical/common` included. The page says `CAREFUL` if the results of one gripper do not come from the same drawing.

Everything comes from `table.py`, `params.py`, `calc.py` and `motion.json` of that folder. What they do not say is taken from `config/assume.json`, and `from_cad.py` says so. `config/<gripper>.json` names the source of each value under `motion.source`.

Tested on copies of the CAD: 100 g more in one part, a jaw of steel, the arm pivots moved by 2 mm, a thicker pad and fingertip. The model followed each time. With the moved pivot the check `motion_json` failed, as it should: `motion.json` was still the old one. So run `calc.py` of the CAD folder after such a change.

## Results

<!-- comparison: written by report.py -->

Every line: the same 40 seeds (420 to 459) with 12 parts each. In brackets the 95 % interval. For the parts it comes from drawing whole runs again, because parts of one run are not independent.

| Bin | Gripper | Parts moved | Bins emptied | Grips that worked | Median time per pick | Pushes | Arm stops |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bin 55 mm high | First design | 459 of 480, 95.6 % (91 to 99) | 32 of 40, 80.0 % (65 to 90) | 459 of 463 | 6.63 s | 142 | 0 |
| bin 55 mm high | OLGA Link | 382 of 480, 79.6 % (76 to 83) | 4 of 40, 10.0 % (4 to 23) | 382 of 382 | 6.11 s | 324 | 0 |
| bin 55 mm high | OLGA Rail | 364 of 480, 75.8 % (71 to 81) | 1 of 40, 2.5 % (0 to 13) | 364 of 364 | 6.06 s | 357 | 0 |
| bin 55 mm high | OLGA Iris | 83 of 480, 17.3 % (13 to 22) | 0 of 40, 0.0 % (0 to 9) | 83 of 106 | 5.63 s | 466 | 2 |
| bin 120 mm high | First design | 52 of 480, 10.8 % (8 to 14) | 0 of 40, 0.0 % (0 to 9) | 52 of 53 | 5.94 s | 247 | 0 |
| bin 120 mm high | OLGA Link | 116 of 480, 24.2 % (20 to 28) | 0 of 40, 0.0 % (0 to 9) | 116 of 117 | 6.0 s | 316 | 0 |
| bin 120 mm high | OLGA Rail | 16 of 480, 3.3 % (2 to 5) | 0 of 40, 0.0 % (0 to 9) | 16 of 16 | 5.03 s | 28 | 0 |
| bin 120 mm high | OLGA Iris | 2 of 480, 0.4 % (0 to 1) | 0 of 40, 0.0 % (0 to 9) | 2 of 2 | 5.44 s | 9 | 0 |

The same runs compared one by one. If the interval does not contain 0, the difference is probably more than chance. An interval that ends close to 0 is a weak sign, because several pairs are compared:

| Bin | Compared | Parts per run, more or fewer | 95 % interval | Bins emptied only by the first named, only by the second |
| --- | --- | --- | --- | --- |
| bin 55 mm high | OLGA Link against the first design | -1.93 | -2.5 to -1.4 | 0, 28 |
| bin 55 mm high | OLGA Link against OLGA Rail | +0.45 | -0.1 to +1.1 | 3, 0 |
| bin 55 mm high | OLGA Rail against the first design | -2.38 | -3.1 to -1.6 | 0, 31 |
| bin 55 mm high | OLGA Iris against the first design | -9.40 | -10.1 to -8.6 | 0, 32 |
| bin 55 mm high | OLGA Iris against OLGA Link | -7.47 | -8.1 to -6.9 | 0, 4 |
| bin 55 mm high | OLGA Iris against OLGA Rail | -7.03 | -7.7 to -6.3 | 0, 1 |
| bin 120 mm high | OLGA Link against the first design | +1.60 | +1.0 to +2.1 | 0, 0 |
| bin 120 mm high | OLGA Link against OLGA Rail | +2.50 | +2.0 to +3.0 | 0, 0 |
| bin 120 mm high | OLGA Rail against the first design | -0.90 | -1.3 to -0.5 | 0, 0 |
| bin 120 mm high | OLGA Iris against the first design | -1.25 | -1.7 to -0.8 | 0, 0 |
| bin 120 mm high | OLGA Iris against OLGA Link | -2.85 | -3.4 to -2.4 | 0, 0 |
| bin 120 mm high | OLGA Iris against OLGA Rail | -0.35 | -0.6 to -0.2 | 0, 0 |

**Why: the room beside the part.** Free room that a hand needs on each side of a 40 mm part before it can close on it, by height over the fingertips. First number: along the closing direction, from the side of the part outwards. Second number: across, from the middle of the part. A part that lies closer to a wall than that can only be gripped the other way round:

| Gripper | 10 mm high | 25 mm high | 50 mm high | 75 mm high | 100 mm high | 125 mm high |
| --- | --- | --- | --- | --- | --- | --- |
| First design | 14 / 14 mm | 16 / 14 mm | 23 / 14 mm | 60 / 20 mm | 60 / 26 mm | 60 / 26 mm |
| OLGA Link | 13 / 14 mm | 20 / 14 mm | 40 / 14 mm | 45 / 22 mm | 45 / 29 mm | 45 / 29 mm |
| OLGA Rail | 13 / 14 mm | 21 / 14 mm | 40 / 14 mm | 60 / 36 mm | 60 / 36 mm | 60 / 36 mm |
| OLGA Iris | 20 / 42 mm | 20 / 42 mm | 38 / 63 mm | 54 / 78 mm | 54 / 78 mm | 54 / 78 mm |

**What if: other fingers.** Runs of 25 December 2026 with seeds 360 to 399, so do not compare them with the table above. The same hand and the same piles, only the finger file is another one (`what_if.py`):

| Bin | Gripper | Fingers | Parts moved | Bins emptied | Grips that worked | Arm stops | Parts per run against the line above |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bin 55 mm high | OLGA Link | `fingers` | 376 of 480, 78.3 % (73 to 83) | 5 of 40, 12.5 % (6 to 26) | 376 of 376 | 0 |  |
| bin 55 mm high | OLGA Link | `fingers_v1` | 394 of 480, 82.1 % (77 to 87) | 11 of 40, 27.5 % (16 to 43) | 394 of 396 | 1 | +0.45 (-0.3 to +1.2) |
| bin 55 mm high | OLGA Link | `fingers` | 376 of 480, 78.3 % (73 to 83) | 5 of 40, 12.5 % (6 to 26) | 376 of 376 | 0 |  |
| bin 55 mm high | OLGA Link | `fingers_v2` | 406 of 480, 84.6 % (80 to 88) | 9 of 40, 22.5 % (12 to 38) | 406 of 406 | 0 | +0.75 (+0.2 to +1.3) |
| bin 55 mm high | OLGA Rail | `fingers` | 380 of 480, 79.2 % (74 to 84) | 6 of 40, 15.0 % (7 to 29) | 380 of 383 | 0 |  |
| bin 55 mm high | OLGA Rail | `fingers_v1` | 412 of 480, 85.8 % (82 to 90) | 13 of 40, 32.5 % (20 to 48) | 412 of 414 | 1 | +0.80 (+0.2 to +1.4) |
| bin 55 mm high | OLGA Rail | `fingers` | 380 of 480, 79.2 % (74 to 84) | 6 of 40, 15.0 % (7 to 29) | 380 of 383 | 0 |  |
| bin 55 mm high | OLGA Rail | `fingers_v2` | 389 of 480, 81.0 % (76 to 86) | 10 of 40, 25.0 % (14 to 40) | 389 of 391 | 0 | +0.23 (-0.4 to +0.8) |

![All grippers and both bins](results/comparison.png)

<!-- end of comparison -->

### What the results show

Written by hand for the runs of 2 January 2027.

- **The grip is not the problem of the two-finger hands.** OLGA Link and OLGA Rail held all 746 parts that they gripped in the shallow bin, and 132 of 133 in the deep one. Parts stay behind because no finger fits beside them, and mostly the wall is in the way.
- **OLGA Iris does not belong in a bin.** It moved 17 % of the parts in the shallow bin and 0.4 % in the deep one. It needs free room on three sides of a part, and a part in a pile rarely has that. It also fails more often when it does grip: 83 of 106 tries worked. From the tray, where the small parts lie about 45 mm apart, it took 74 %. For a quarter of them even that was too close for three fingers. There it only failed with the spring clip and the LED, every other part came out at the first try. What it is good at is on the page about [tubes](TUBES.md).
- **In the shallow bin the first design is still the best:** 96 % of the parts, OLGA Link 80 %, OLGA Rail 76 %. Between Link and Rail there is no clear difference. The hand of the first design is narrow at the height of the rim: 23 mm beside the part at 50 mm over the tips, Link and Rail need 40 mm. The planner was made with the first design, so a part of the difference can come from there.
- **No hand emptied the deep bin.** Its floor is only about 190 x 137 mm. OLGA Link gets in best (24 % of the parts), because its body stays 45 mm beside the part. OLGA Rail needs 60 mm and can hardly get in at all (3 %). A part in a bin this deep needs a wider bin or longer fingers.
- **The arm stopped twice, both times with OLGA Iris in the shallow bin.** A gripped part got caught while the arm lifted it out. The run ends there, so the 21 parts that were still in these two bins count as not moved. In December OLGA Link stopped the arm three times in the deep bin: twice a finger pressed a block against the wall, once a long tube hit the rim. The planner has not changed since, so this can still happen.
- **A few good picks were not clean.** They count because the part landed in the second bin. The worst slid 3.6 mm in OLGA Rail, 2.8 mm in OLGA Link, 5.2 mm in OLGA Iris and 14 mm in the first design. In December one tube slid 21 mm in OLGA Link.
- **The table test is easy for OLGA Rail** with known places: all 480 small parts were moved. OLGA Link was not tested there, because its fingertips move down while they close.
- **The CR3 has its limit at 2.35 N m, and OLGA Link goes over it.** With the heaviest part of 0.7 kg held level it asks for 2.8 to 2.9 N m. About 0.55 kg is its limit on this arm. OLGA Iris ends up at 2.4 N m with the same part, about 0.75 kg is its limit. OLGA Rail stays inside. Short knocks in good picks went higher with every hand, up to 12.7 N m once with OLGA Link. The limit is for a steady load, and whether the robot takes such knocks is not known.
- **OLGA Link fails one check without power.** Shaken with 0.5 g, a 5 mm thick part of 0.7 kg moves 1.6 mm in the hand, because the finger moves inside its free play. At 0.25 g, about what the robot does, it moves 0.01 mm. OLGA Iris has weaker springs, so it is only asked to hold at 0.25 g, and it does. At 0.5 g it loses its hold on a 5 mm part.

### OLGA Link

<!-- link: written by report.py -->

**OLGA Link: design in mechanical/link as it was on 2027-01-02 07:34.** CAD folder `mechanical/link`, fingers from `mechanical/common/fingers.py`. All masses and forces are calculated.

40 and 40 runs, seeds 420 to 459, 120 minutes of simulated time.

|  | bin 55 mm high | bin 120 mm high |
| --- | --- | --- |
| Parts moved by their own grip | 382 of 480, 79.6 % (76 to 83) | 116 of 480, 24.2 % (20 to 28) |
| Grips that worked, every try counted | 382 of 382, 100.0 % (99 to 100) | 116 of 117, 99.1 % (95 to 100) |
| Bins emptied | 4 of 40, 10.0 % (4 to 23) | 0 of 40, 0.0 % (0 to 9) |
| Parts left in the bin, fell outside | 98, 0 | 364, 0 |
| Pushes to free a part | 324 | 316 |
| Runs ended by an arm stop | 0 | 0 |
| Time from plan to release, median, highest | 6.11 s, 8.1 s | 6.0 s, 8.2 s |
| Movement of the part in the hand, median, 95 % below, highest | 0.19, 0.52, 2.8 mm | 0.23, 0.77, 1.5 mm |
| Good picks in which the part turned by more than 3 degrees | 2 | 3 |
| Friction force divided by weight and inertia, lowest, median | 5.0, 60.3 | 5.0, 57.4 |
| Highest force on one pad | 61.6 N | 72.2 N |
| Highest joint speed (cap 90 deg/s) | 88.8 deg/s | 88.8 deg/s |
| Lowest margin against tipping of the cell | 5.1 | 4.8 |

**What went wrong**

| Bin | What | Cause | Count | Parts |
| --- | --- | --- | --- | --- |
| bin 55 mm high | part not moved | no free grip | 98 | cube 16, roller 13, bottle 12, rod 11, bar 10, block 9, ring 7, tube 6, print 6, pin 4, carton 4 |
| bin 120 mm high | pick failed | stuck on the way up | 1 | slug |
| bin 120 mm high | part not moved | no free grip | 364 | bar 35, roller 35, cube 34, rod 34, ring 34, tube 33, bottle 32, pin 31, block 28, print 28, slug 21, carton 19 |

What was in the way of the 98 parts that stayed in the shallow bin ([left_over.csv](results/link/shallow/left_over.csv)): 76 times the bin wall; 17 times a wall on one side, a part on the other, one of them gone would be enough; 4 times other parts; 1 times a wall and other parts, both must go.

**By part**

| Part | Mass, g | Moved, bin 55 mm high | Moved, bin 120 mm high | Force of each finger, N | Movement in the hand, median, highest, mm |
| --- | --- | --- | --- | --- | --- |
| cube | 72 | 24 of 40 | 6 of 40 | 52.5 | 0.19, 0.42 |
| block | 68 | 31 of 40 | 12 of 40 | 52.5 | 0.2, 2.49 |
| print | 40 | 34 of 40 | 12 of 40 | 42.4 | 0.21, 1.5 |
| bar | 33 | 30 of 40 | 5 of 40 | 52.3 | 0.14, 0.38 |
| pin | 240 | 36 of 40 | 9 of 40 | 52.5 | 0.15, 1.39 |
| slug | 695 | 40 of 40 | 19 of 40 | 52 | 0.24, 0.54 |
| roller | 27 | 27 of 40 | 5 of 40 | 42.4 | 0.19, 0.54 |
| rod | 43 | 29 of 40 | 6 of 40 | 52.4 | 0.17, 0.47 |
| tube | 27 | 34 of 40 | 7 of 40 | 42.5 | 0.14, 0.79 |
| ring | 97 | 33 of 40 | 6 of 40 | 52.5 | 0.21, 0.61 |
| bottle | 90 | 28 of 40 | 8 of 40 | 42.4 | 0.26, 2.8 |
| carton | 20 | 36 of 40 | 21 of 40 | 32 | 0.18, 0.66 |

**Load on the robot**

|  | value | limit of the CR3 |
| --- | --- | --- |
| Gripper alone | 1.286 kg, center of mass 84 mm ahead, 1 mm beside | 3 kg, 80 mm, 60 mm |
| With the heaviest part | 2.05 kg, 140 mm ahead | 3 kg, 80 mm |
| The same held level, bending moment | 2.81 N m | 2.35 N m |
| Part mass that reaches the limit when held level, with the part as far out as usual in the runs | 579 g |  |
| Highest bending moment in the runs, short knocks included | 5.42 N m (bin 55 mm high, 32 picks above, at most 0.4 s), 12.66 N m (bin 120 mm high, 14 picks above, at most 0.52 s) | 2.35 N m |

**Checks of the gripper model**

| Check | Result |  |
| --- | --- | --- |
| Contact shapes against the CAD | nothing of the CAD sticks out except the springs, which are left out. Extra size at most 0.55 mm in the last 30 mm at the tip (goal 0.5, limit 0.55) and 2.58 mm elsewhere (limit 2) | pass |
| Stroke, with springs pulling | -0.12 to 136.03 mm. Play and spring bend take 1.81 mm at the open end | pass |
| Motor turn for the stroke | 261.8 deg | pass |
| Height of the fingertips over the stroke | moves -17.9 to 1.7 mm, at most 0.012 mm off the CAD | pass |
| Loop closure, pad tilt | largest gap 0.0005 mm, tilt 0.0017 deg | pass |
| Pad force for a given motor torque | at most 1.13 % off motion.json | pass |
| Force that the controller reaches, 10 to 70 N asked | +0.5 to +3.4 N | pass |
| Motor without power, 0.7 kg part, shaken with 0.5 g (more than the robot does) | 5 mm: 31.1 N, moved 1.6 mm, 45 mm: 32.3 N, moved 0.06 mm, 60 mm: 35.4 N, moved 0.07 mm, 130 mm: 51.5 N, moved 0.52 mm | **FAIL** |
| The same with 1 g, not required | 5 mm: moved 3.4 mm, 45 mm: moved 0.71 mm, 60 mm: moved 0.48 mm, 130 mm: moved 0.59 mm |  |
| Open and close over 140 mm, 1 A supply | 0.65 s, 0.98 s |  |
| Static load on the flange with 0.7 kg, its middle 22 mm behind the fingertips | 1.986 kg, 127.9 mm ahead, 2.49 of 2.35 N m. Heaviest part that stays inside: 0.63 kg | **FAIL** |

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

**OLGA Rail: design in mechanical/rail as it was on 2027-01-02 07:36.** CAD folder `mechanical/rail`, fingers from `mechanical/common/fingers.py`. All masses and forces are calculated.

40 and 40 runs, seeds 420 to 459, 83 minutes of simulated time.

|  | bin 55 mm high | bin 120 mm high |
| --- | --- | --- |
| Parts moved by their own grip | 364 of 480, 75.8 % (71 to 81) | 16 of 480, 3.3 % (2 to 5) |
| Grips that worked, every try counted | 364 of 364, 100.0 % (99 to 100) | 16 of 16, 100.0 % (81 to 100) |
| Bins emptied | 1 of 40, 2.5 % (0 to 13) | 0 of 40, 0.0 % (0 to 9) |
| Parts left in the bin, fell outside | 116, 0 | 464, 0 |
| Pushes to free a part | 357 | 28 |
| Runs ended by an arm stop | 0 | 0 |
| Time from plan to release, median, highest | 6.06 s, 8.0 s | 5.03 s, 6.4 s |
| Movement of the part in the hand, median, 95 % below, highest | 0.19, 0.51, 3.6 mm | 0.24, 0.72, 0.7 mm |
| Good picks in which the part turned by more than 3 degrees | 2 | 0 |
| Friction force divided by weight and inertia, lowest, median | 4.9, 58.2 | 5.3, 53.1 |
| Highest force on one pad | 79.0 N | 53.4 N |
| Highest joint speed (cap 90 deg/s) | 88.8 deg/s | 88.8 deg/s |
| Lowest margin against tipping of the cell | 3.4 | 6.2 |

**What went wrong**

| Bin | What | Cause | Count | Parts |
| --- | --- | --- | --- | --- |
| bin 55 mm high | part not moved | no free grip | 116 | cube 17, rod 13, roller 13, bottle 12, bar 12, block 11, tube 10, pin 8, print 7, ring 6, carton 5, slug 2 |
| bin 120 mm high | part not moved | no free grip | 464 | pin 40, roller 40, rod 40, tube 40, cube 39, block 39, bar 39, ring 39, bottle 39, slug 37, carton 37, print 35 |

What was in the way of the 116 parts that stayed in the shallow bin ([left_over.csv](results/rail/shallow/left_over.csv)): 75 times the bin wall; 23 times a wall on one side, a part on the other, one of them gone would be enough; 16 times other parts; 2 times a wall and other parts, both must go.

**By part**

| Part | Mass, g | Moved, bin 55 mm high | Moved, bin 120 mm high | Force of each finger, N | Movement in the hand, median, highest, mm |
| --- | --- | --- | --- | --- | --- |
| cube | 73 | 23 of 40 | 1 of 40 | 52.1 | 0.16, 0.4 |
| block | 68 | 29 of 40 | 1 of 40 | 52 | 0.16, 3.59 |
| print | 40 | 33 of 40 | 5 of 40 | 42.4 | 0.16, 1.45 |
| bar | 33 | 28 of 40 | 1 of 40 | 51.8 | 0.12, 0.42 |
| pin | 240 | 32 of 40 | 0 of 40 | 52.1 | 0.2, 0.48 |
| slug | 696 | 38 of 40 | 3 of 40 | 53 | 0.16, 0.6 |
| roller | 28 | 27 of 40 | 0 of 40 | 41.6 | 0.2, 0.48 |
| rod | 43 | 27 of 40 | 0 of 40 | 51.8 | 0.28, 0.68 |
| tube | 27 | 30 of 40 | 0 of 40 | 41.7 | 0.15, 0.53 |
| ring | 97 | 34 of 40 | 1 of 40 | 51.9 | 0.21, 0.56 |
| bottle | 90 | 28 of 40 | 1 of 40 | 42.2 | 0.22, 2.74 |
| carton | 20 | 35 of 40 | 3 of 40 | 31 | 0.2, 0.76 |

**Load on the robot**

|  | value | limit of the CR3 |
| --- | --- | --- |
| Gripper alone | 1.399 kg, center of mass 71 mm ahead, 0 mm beside | 3 kg, 80 mm, 60 mm |
| With the heaviest part | 2.16 kg, 104 mm ahead | 3 kg, 80 mm |
| The same held level, bending moment | 2.2 N m | 2.35 N m |
| Part mass that reaches the limit when held level, with the part as far out as usual in the runs | 859 g |  |
| Highest bending moment in the runs, short knocks included | 4.62 N m (bin 55 mm high, 25 picks above, at most 0.04 s), 3.48 N m (bin 120 mm high, 1 picks above, at most 0.12 s) | 2.35 N m |

**Table test: small parts lying free on a tray**

40 runs with 12 parts each, 0.4 to 5 g, 3 to 10 mm high, 10 to 15 N at each finger, fingertips 0.8 mm over the tray. Moved: 480 of 480, 100.0 % (99 to 100). Grips that worked: 480 of 480, 100.0 % (99 to 100). Median 5.65 s per pick, 10.3 parts per minute. Movement in the hand: median 0.2 mm, highest 0.7 mm.

Every kind of part was moved in every run.

**Checks of the gripper model**

| Check | Result |  |
| --- | --- | --- |
| Contact shapes against the CAD | nothing of the CAD sticks out except the springs, which are left out. Extra size at most 0.47 mm in the last 30 mm at the tip (goal 0.5, limit 0.55) and 1.89 mm elsewhere (limit 2) | pass |
| Stroke, with springs pulling | -0.09 to 139.13 mm. Play and spring bend take 0.74 mm at the open end | pass |
| Motor turn for the stroke | 334.2 deg | pass |
| Height of the fingertips over the stroke | moves -0.0 to -0.0 mm, at most 0.0 mm off the CAD | pass |
| Loop closure, pad tilt | largest gap 0.0 mm, tilt 0.0 deg | pass |
| Pad force for a given motor torque | at most 0.02 % off motion.json | pass |
| Force that the controller reaches, 10 to 70 N asked | -0.1 to +4.1 N | pass |
| Motor without power, 0.7 kg part, shaken with 0.5 g (more than the robot does) | 5 mm: 25.6 N, moved 0.02 mm, 45 mm: 32.5 N, moved 0.18 mm, 60 mm: 32.4 N, moved 0.02 mm, 130 mm: 52.8 N, moved 0.12 mm | pass |
| The same with 1 g, not required | 5 mm: moved 0.05 mm, 45 mm: moved 0.2 mm, 60 mm: moved 0.04 mm, 130 mm: moved 0.19 mm |  |
| Open and close over 140 mm, 1 A supply | 0.66 s, 1.33 s |  |
| Static load on the flange with 0.7 kg, its middle 22 mm behind the fingertips | 2.099 kg, 96.1 mm ahead, 1.98 of 2.35 N m. Heaviest part that stays inside: 0.96 kg | pass |

**[Film](results/rail/media/picking.mp4)**

![The cell](results/rail/media/overview.jpg)
![Closing on a part](results/rail/media/grip.jpg)
![Carrying](results/rail/media/carry.jpg)
![In the deep bin](results/rail/media/deep.jpg)
![Table test](results/rail/media/tray.jpg)
![The run that left the most parts behind](results/rail/media/left_over.jpg)

Plots: [contact shapes against the CAD](results/rail/contact_shapes.png), [gripper checks](results/rail/checks.png), [success, bin 55 mm high](results/rail/shallow/plots/success.png), [time, bin 55 mm high](results/rail/shallow/plots/time.png), [flange load, bin 55 mm high](results/rail/shallow/plots/flange_load.png), [grip safety, bin 55 mm high](results/rail/shallow/plots/grip_safety.png), [one pick, bin 55 mm high](results/rail/shallow/plots/one_pick.png), [joints, bin 55 mm high](results/rail/shallow/plots/joints.png), [success, bin 120 mm high](results/rail/deep/plots/success.png), [time, bin 120 mm high](results/rail/deep/plots/time.png), [flange load, bin 120 mm high](results/rail/deep/plots/flange_load.png), [grip safety, bin 120 mm high](results/rail/deep/plots/grip_safety.png), [one pick, bin 120 mm high](results/rail/deep/plots/one_pick.png), [joints, bin 120 mm high](results/rail/deep/plots/joints.png), [success, tray](results/rail/tray/plots/success.png), [time, tray](results/rail/tray/plots/time.png), [flange load, tray](results/rail/tray/plots/flange_load.png), [grip safety, tray](results/rail/tray/plots/grip_safety.png), [one pick, tray](results/rail/tray/plots/one_pick.png), [joints, tray](results/rail/tray/plots/joints.png). Tables and logs of every run: `results/rail/`.

<!-- end of rail -->

### OLGA Iris

<!-- iris: written by report.py -->

**OLGA Iris: design in mechanical/iris as it was on 2027-01-02 13:56.** CAD folder `mechanical/iris`, fingers from `mechanical/common/fingers.py`. All masses and forces are calculated.

40 and 40 runs, seeds 420 to 459, 62 minutes of simulated time.

|  | bin 55 mm high | bin 120 mm high |
| --- | --- | --- |
| Parts moved by their own grip | 83 of 480, 17.3 % (13 to 22) | 2 of 480, 0.4 % (0 to 1) |
| Grips that worked, every try counted | 83 of 106, 78.3 % (70 to 85) | 2 of 2, 100.0 % (34 to 100) |
| Bins emptied | 0 of 40, 0.0 % (0 to 9) | 0 of 40, 0.0 % (0 to 9) |
| Parts left in the bin, fell outside | 394, 0 | 478, 0 |
| Pushes to free a part | 466 | 9 |
| Runs ended by an arm stop | 2 | 0 |
| Time from plan to release, median, highest | 5.63 s, 7.6 s | 5.44 s, 6.1 s |
| Movement of the part in the hand, median, 95 % below, highest | 0.2, 1.39, 2.8 mm | 0.21, 0.27, 0.3 mm |
| Good picks in which the part turned by more than 3 degrees | 4 | 0 |
| Friction force divided by weight and inertia, lowest, median | 3.4, 57.8 | 40.3, 52.5 |
| Highest force on one pad | 92.0 N | 111.0 N |
| Highest joint speed (cap 90 deg/s) | 88.8 deg/s | 88.8 deg/s |
| Lowest margin against tipping of the cell | 3.4 | 9.5 |

**What went wrong**

| Bin | What | Cause | Count | Parts |
| --- | --- | --- | --- | --- |
| bin 55 mm high | pick failed | wrong width | 13 | carton 5, print 3, tube 2, bottle 2, block |
| bin 55 mm high | pick failed | blocked on the way down | 2 | pin, roller |
| bin 55 mm high | pick failed | stuck on the way up | 2 | slug, block |
| bin 55 mm high | pick failed | arm stopped, hit something | 2 | block, slug |
| bin 55 mm high | pick failed | slipped out | 2 | carton, slug |
| bin 55 mm high | pick failed | slipped out, fell outside | 1 | block |
| bin 55 mm high | pick failed | slipped out, fell into the second bin | 1 | slug |
| bin 55 mm high | part not moved | no free grip | 373 | bar 36, rod 35, ring 35, block 33, bottle 33, roller 33, pin 32, print 31, cube 31, tube 27, slug 25, carton 22 |
| bin 55 mm high | part not moved | arm stopped, hit something | 21 | cube 2, block 2, print 2, bar 2, pin 2, roller 2, rod 2, tube 2, ring 2, bottle 2, carton |
| bin 55 mm high | double pick | came along with another part | 3 | slug 2, block |
| bin 120 mm high | part not moved | no free grip | 478 | block 40, bar 40, pin 40, slug 40, roller 40, rod 40, tube 40, ring 40, bottle 40, carton 40, cube 39, print 39 |

What was in the way of the 394 parts that stayed in the shallow bin ([left_over.csv](results/iris/shallow/left_over.csv)): 174 times a wall and other parts, both must go; 142 times other parts; 64 times the bin wall; 10 times a wall on one side, a part on the other, one of them gone would be enough; 4 times nothing at the part itself: no way in, no free place, or given up.

**By part**

| Part | Mass, g | Moved, bin 55 mm high | Moved, bin 120 mm high | Force of each finger, N | Movement in the hand, median, highest, mm |
| --- | --- | --- | --- | --- | --- |
| cube | 74 | 7 of 40 | 1 of 40 | 27.4 | 0.11, 0.5 |
| block | 71 | 4 of 40 | 0 of 40 | 33.4 | 0.17, 0.2 |
| print | 42 | 7 of 40 | 1 of 40 | 29.4 | 0.49, 2.82 |
| bar | 33 | 2 of 40 | 0 of 40 | 32.5 | 0.42, 0.43 |
| pin | 233 | 6 of 40 | 0 of 40 | 29.1 | 0.22, 2.69 |
| slug | 701 | 13 of 40 | 0 of 40 | 29.8 | 0.31, 1.47 |
| roller | 28 | 5 of 40 | 0 of 40 | 27.4 | 0.14, 0.38 |
| rod | 42 | 3 of 40 | 0 of 40 | 30.9 | 0.31, 1.92 |
| tube | 26 | 11 of 40 | 0 of 40 | 27.5 | 0.16, 1.91 |
| ring | 92 | 3 of 40 | 0 of 40 | 29.5 | 0.1, 0.1 |
| bottle | 92 | 5 of 40 | 0 of 40 | 31.2 | 0.09, 0.47 |
| carton | 20 | 17 of 40 | 0 of 40 | 23.5 | 0.18, 0.56 |

**Load on the robot**

|  | value | limit of the CR3 |
| --- | --- | --- |
| Gripper alone | 1.495 kg, center of mass 75 mm ahead, 0 mm beside | 3 kg, 80 mm, 60 mm |
| With the heaviest part | 2.26 kg, 106 mm ahead | 3 kg, 80 mm |
| The same held level, bending moment | 2.36 N m | 2.35 N m |
| Part mass that reaches the limit when held level, with the part as far out as usual in the runs | 764 g |  |
| Highest bending moment in the runs, short knocks included | 6.98 N m (bin 55 mm high, 21 picks above, at most 1.24 s), 7.44 N m (bin 120 mm high, 1 picks above, at most 0.04 s) | 2.35 N m |

**Table test: small parts lying free on a tray**

40 runs with 12 parts each, 0.4 to 5 g, 3 to 10 mm high, 10 to 15 N at each finger, fingertips 0.8 mm over the tray. Moved: 356 of 480, 74.2 % (70 to 78). Grips that worked: 356 of 412, 86.4 % (83 to 89). Median 5.84 s per pick, 5.5 parts per minute. Movement in the hand: median 0.19 mm, highest 5.2 mm.

Not always moved: nut 31 of 40, pin3 33 of 40, dowel 33 of 40, spacer 33 of 40, key 32 of 40, chip 16 of 40, cube8 36 of 40, led 33 of 40, clip 15 of 40, magnet 35 of 40, plate 19 of 40.

**Checks of the gripper model**

| Check | Result |  |
| --- | --- | --- |
| Contact shapes against the CAD | nothing of the CAD sticks out except the springs, which are left out. Extra size at most 0.23 mm in the last 30 mm at the tip (goal 0.5, limit 0.55) and 1.92 mm elsewhere (limit 2) | pass |
| Stroke, with springs pulling | 2.83 to 146.76 mm. Play and spring bend take 1.14 mm at the open end | pass |
| Motor turn for the stroke | 288.0 deg | pass |
| Height of the fingertips over the stroke | moves -0.0 to 0.0 mm, at most 0.0 mm off the CAD | pass |
| Loop closure, pad tilt | largest gap 0.0 mm, tilt 0.0 deg | pass |
| Pad force for a given motor torque | at most 1.18 % off motion.json | pass |
| Force that the controller reaches, 10 to 70 N asked | -0.2 to +1.5 N | pass |
| Motor without power, 0.7 kg part, shaken with 0.25 g, as the robot does | 5 mm: 7.1 N, moved 0.02 mm, 45 mm: 9.9 N, moved 0.0 mm, 60 mm: 11.3 N, moved 0.0 mm, 130 mm: 28.4 N, moved 0.0 mm | pass |
| The same with 0.5 g and with 1 g, not required of this hand | 5 mm: moved 12.35 mm, lost, 45 mm: moved 0.0 mm, moved 11.69 mm, 60 mm: moved 0.0 mm, moved 3.45 mm, 130 mm: moved 0.0 mm, moved 0.0 mm |  |
| Open and close over 140 mm, 1 A supply | 1.04 s, 1.34 s |  |
| Static load on the flange with 0.7 kg, its middle 22 mm behind the fingertips | 2.195 kg, 98.1 mm ahead, 2.11 of 2.35 N m. Heaviest part that stays inside: 0.87 kg | pass |

**[Film](results/iris/media/picking.mp4)**

![The cell](results/iris/media/overview.jpg)
![Closing on a part](results/iris/media/grip.jpg)
![Carrying](results/iris/media/carry.jpg)
![In the deep bin](results/iris/media/deep.jpg)
![Table test](results/iris/media/tray.jpg)
![The run that left the most parts behind](results/iris/media/left_over.jpg)

Plots: [contact shapes against the CAD](results/iris/contact_shapes.png), [gripper checks](results/iris/checks.png), [success, bin 55 mm high](results/iris/shallow/plots/success.png), [time, bin 55 mm high](results/iris/shallow/plots/time.png), [flange load, bin 55 mm high](results/iris/shallow/plots/flange_load.png), [grip safety, bin 55 mm high](results/iris/shallow/plots/grip_safety.png), [one pick, bin 55 mm high](results/iris/shallow/plots/one_pick.png), [joints, bin 55 mm high](results/iris/shallow/plots/joints.png), [success, tray](results/iris/tray/plots/success.png), [time, tray](results/iris/tray/plots/time.png), [flange load, tray](results/iris/tray/plots/flange_load.png), [grip safety, tray](results/iris/tray/plots/grip_safety.png), [one pick, tray](results/iris/tray/plots/one_pick.png), [joints, tray](results/iris/tray/plots/joints.png). Tables and logs of every run: `results/iris/`.

<!-- end of iris -->

## How the numbers were made

A seed is the number that decides how the parts fall into the bin. The same seed gives the same parts in the same places for every hand: the pile is made once, with the model of the first design, and copied.

- **The results come from seeds 420 to 459.** They were chosen before the runs, and nobody had used them. All four hands use the same planner, and it always comes straight from above. Nothing was changed after somebody looked at the results, with one exception, the next point.
- **OLGA Iris ran three times on these seeds.** In the first runs its controller had the two numbers that the firmware uses for the flat fingers of the other hands. The round fingers are stiffer, so the firmware got its own numbers for them. Then our tolerance study changed the play between motor and fingertip from 0.67 to 0.74 mm. The page shows the third runs. In the shallow bin the three gave 15.2, 14.6 and 17.3 % of the parts, in the deep one 0.4 % each time, and on the tray 74.6, 73.8 and 74.2 %.
- **The runs repeat exactly.** All runs that left parts in the shallow bin were done twice, with the same log each time.
- **The planner is the one of the first design, and that may favor it.** It was made with that gripper on other seeds. The OLGA hands got much less tuning. For them the fingers start higher, because the tips of OLGA Link move down while it closes, and a push is checked against the walls over its whole way, because the wide body of OLGA Rail hit a wall.
- **Small differences mean nothing.** With 40 runs you cannot see a difference of less than about 5 % of the parts.
- The checks of the hands have limits that were set by hand, two of them after the first results were seen. Force of the controller: 15 % or 2 N, it was 2.5 N before. Shaking without power: 0.5 g must hold, for OLGA Iris 0.25 g.

Earlier runs, for people who look into the history: seeds 360 to 399 were the results of 25 December 2026. Seeds 320 to 359 do not count, because they showed two faults in the robot program, and everything was stopped and run again. The [first design](results/first_design/README.md) has an older result of its own with seeds 280 to 319.

## What is taken from the CAD and what is assumed

| Calculated from the CAD | Assumed |
| --- | --- |
| Mass, center of mass and inertia of every moving group, bought parts included, as the CAD kit adds them up | Friction of the pads: 0.40 on metal, 0.30 on plastic, 0.20 on cardboard, from published tests, not with these pads |
| Pivots, slides and the opening for every motor angle | Efficiency 93 % (Link) and 95 % (Rail, Iris) if the CAD folder gives none |
| Contact shapes: convex pieces that follow the outlines | Damping of the drive: 15 % of critical |
| Force of the closing springs | Stiffness and damping of the contacts |
| Motor torque limit, if `motion.json` gives it | Rubber of the pads: no give, one friction value |
| Free play at one fingertip without springs, typical: 0.53 mm (Link), 0.27 mm (Rail), 0.74 mm (Iris), from `calc.py` | |
| Stiffness from fingertip to motor at 50 N: 75 N/mm (Link), 235 N/mm (Rail), 137 to 169 N/mm (Iris), from `calc.py`. The bend of the printed finger is not in it. With it OLGA Iris has about 50 N/mm | |
| Numbers of the controller, read from `software/firmware_ak`, for each hand its own | |

Assumed values are in `config/assume.json` and `config/scene.json`. The play and stiffness in `assume.json` are only used for a CAD folder whose `calc.py` does not give them.

OLGA Iris has its own round fingers. The flat ones of the other two hands are in `mechanical/common`: `fingers.py` is the current one (7 mm at the tip, foot in one line). `fingers_v2.py` is the one before it (same tip, the foot is a flat step, so it is slimmer 35 to 55 mm above the tip). `fingers_v1.py` is the first one (8 mm at the tip).

## What is modeled

- **Contact shapes.** They decide the result. `from_cad.py` cuts each group into convex pieces that lie around the CAD, about 0.5 mm bigger at most in the last 30 mm at the fingertip (0.55 mm still passes) and 2 mm elsewhere, and never smaller. It then compares them with the CAD solids and writes the largest difference. The springs and the posts and tubes in them are left out on purpose. They stand up to 2.9 mm out of the shapes, 70 mm or more above the fingertips. Hollows inside a part count as solid.
- **OLGA Link.** Inner arm, outer arm and knuckle of each side are a real closed loop. Both sides hang on one cam disc: the opening follows the motor angle by the cam table. The tips move up and down over the stroke.
- **OLGA Rail.** Two slides, two racks, one pinion.
- **OLGA Iris.** Three arms that turn on the crown, each with a piece of a gear, all on one pinion. The fingertips swing on a circle. The program grips flat parts with one finger on one side and two on the other.
- **Motor AK45-10.** Rotor inertia at the output, drag, torque limit, 1 A supply limit and speed limit. The closing springs keep pressing when the power is gone.
- **Controller.** Written after `software/firmware_ak`, with its numbers. `from_cad.py` reads the numbers from the firmware each time, the firmware was still being changed when the runs were made. If the way of working changes there, `ak45.py` must be changed by hand. Homing, parking, heat and faults are left out. It closes with a set speed, feels the part, raises the force, holds it, and reports "object" or "no object" from motor torque and angle only. Two things are different from the firmware: it does not slow down below 5 mm and at the open end, and moves are planned in opening, not in motor angle. All fingers ask for 50 N on metal, 40 N on plastic, 30 N on cardboard, or for the most that the hand can give.
- **Arm, cell, shallow bin and parts** are those of the first design, unchanged. CR3 with joint speed at or below 50 % (90 deg/s).
- **Deep bin.** 120 mm high, same floor as the shallow one, less lean, so that the rim is not much wider.
- **Table test for OLGA Rail and OLGA Iris.** 12 small parts of 0.4 to 5 g on a flat tray, picked with 10 or 15 N.

## What is not modeled

- **No camera.** The planner gets the exact pose and size of every part. Real runs will be worse. With the first design an error of 2 mm cost 14 of 100 parts.
- **Bending of the plastic parts** apart from one spring value between fingertip and motor.
- **Stiff pads.** Real rubber holds a wider strip of the part.
- **Friction is a table value**, on dusty cardboard it can be far off.
- **No force sensor on the real arm.** The simulation reads the force at the flange to stop a move at 30 N.
- Cables, dust, wear, temperature and the soft fingers.
- **The camera on the gripper.** The OLGA hands are modeled without it, because it is not in their CAD tables. The model of the first design has its camera. That is a small advantage for OLGA.

## Which results are kept

All results of the full runs stay in this repository:

| Kept | What it is |
| --- | --- |
| `results/link`, `results/rail`, `results/iris` | the 40 runs per bin of each hand: every pick, every run, every failure as csv, the summary as json, plots, pictures and the film |
| `results/tubes` | the tests with upright tubes, every single tube as csv, see [TUBES.md](TUBES.md) |
| `results/<hand>/<bin>/logs` | the log of every single run, packed, so that you can look at one pick again |
| `results/first_design` | the same for the first design, with its side studies |
| `what_if_*` and `results/link_fingers_v1` | tries of 25 December with one thing changed, for example older fingers |
| `results/comparison.csv`, `comparison.json` | the numbers of the comparison on this page |

Not kept: the short trials of `--quick`. They have only 4 runs per bin and say nothing about the hands. Make them again with one command.

## Files

| File | What it is |
| --- | --- |
| `run_all.py` | the one command |
| `design.py` | remembers which drawing the results were made from |
| `from_cad.py` | CAD folder to `config/<gripper>.json` and `assets/<gripper>/` |
| `olga_model.py`, `ak45.py` | model of the OLGA hands, motor and controller |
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

Meshes of the arm: Dobot, MIT license, see `assets/cr3/LICENSE`.
