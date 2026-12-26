# Simulation

> **Status: designed, not built, not tested.** Everything on this page is calculated or simulated. Nothing was measured on a real hand.

We calculated how strong the hands are, how the soft finger bends, and how well both hands pick parts out of a bin. The strength runs use the finished CAD. The picking runs use the CAD of 25 December 2026, before the last small changes of OLGA Link.

[Front page](../README.md) · [How the hands work](../subsystems/README.md) · [What to measure on a real hand](../subsystems/simulation_and_tests.md) · [All results in charts](../docs/results/README.md) · [Report (PDF)](../docs/report/OLGA_report.pdf) · [Data book (PDF)](../docs/report/OLGA_data_book.pdf) · [Test plan](../tests/README.md)

## What was calculated with what

| Question | Tool | Folder |
|---|---|---|
| How hard does it grip, how much play, how warm, how fast? | formulas in Python | `calc.py` in [mechanical/link](../mechanical/link/) and [mechanical/rail](../mechanical/rail/) |
| Do the parts hold, how far do they bend? | finite elements | [fea](fea/README.md) |
| Which size matters, and did we choose good values? | designed experiments with both tools above | [experiments/link](experiments/link/README.md), [experiments/rail](experiments/rail/README.md) |
| How does the soft finger bend round a part? | beam model | [finray](finray/README.md) |
| How many parts can it pick out of a bin? | MuJoCo, a physics engine | [mujoco](mujoco/README.md) |
| Where do I get a model of the hand for my own simulation? | MuJoCo and URDF files | [robots](robots/README.md) |

Finite elements means: the computer cuts a part into many small blocks and calculates how each one bends.

```mermaid
flowchart LR
  cad[CAD of the hand] --> calc[Forces and play]
  cad --> fea[Strength]
  cad --> robots[Robot models]
  cad --> pick[Bin picking]
  calc --> fea
  calc --> pick
```

Everything starts from the CAD. When a part changes, you run the commands again and get new numbers. Most numbers go from one program to the next in a file. A few strength results of Link are typed into `calc.py` by hand after a run.

## Main results

### Strength

The number is the margin: allowed stress divided by the highest stress. Above 1 is inside our limit. The printed plastic bends for good at about 2.5 times our limit. 100 N sideways is an accident. There the margin is counted against the point where the plastic bends for good, not against our limit.

| Load | OLGA Link | OLGA Rail |
|---|---|---|
| 100 N grip with both fingers | <!--=fea.link_grip_100N_margin-->1.1<!--/--> | <!--=fea.rail_grip_100N_margin-->1.8<!--/--> |
| 50 N sideways at one fingertip | <!--=fea.link_side_50N_margin-->1.2<!--/--> | <!--=fea.rail_side_50N_margin-->1.3<!--/--> |
| 100 N sideways at one fingertip | <!--=fea.link_side_100N_margin-->1.9<!--/--> | <!--=fea.rail_side_100N_margin-->1.3<!--/--> |
| 100 N on one finger alone | <!--=fea.link_one_finger_100N_margin-->1.1<!--/--> | <!--=fea.rail_one_finger_100N_margin-->1.8<!--/--> |

**Link** is calculated with the finished CAD. After the first run the inner arms, the outer arms and both shells were made stronger. Now all four loads stay inside the limits. One load does not: a grip of 70 N that lasts for hours puts the plastic round the glued pins of the outer arms 18 % over our limit. For such long grips stay at 50 N, or at 35 N for parts wider than 70 mm. The whole list is on the page [strength of OLGA Link](fea/olga/results/link.md).

**Rail** is calculated with the finished CAD, too. These four loads stay inside the limits. The end walls are thicker now, so the springs may also pull there for hours, at every opening. The reserve is about 20 %, so look at these walls now and then. 100 N sideways is above our limit for normal work, at the lower corner of the side window. The plastic there bends for good at about <!--=fea.rail_yield_side_N-->165<!--/--> N. The inserts behind the rails may give way a little earlier. A jaw without fingers that runs into the closed stop with full force is a little above our limit, too. The whole list is on the page [strength of OLGA Rail](fea/olga/results/rail.md).

From the side we say 50 N at most, for both hands and at every opening.

Do not compare the two columns with each other: Link is read 2 mm away from sharp edges, Rail 1 mm away. So Rail is judged more strictly.

<!-- source: simulation/fea/olga/results/link.json and rail.json -->

### Bin picking

A simulated CR3 arm takes 12 mixed parts out of a bin. Each number comes from 40 runs, 480 parts.

| | OLGA Link | OLGA Rail |
|---|---|---|
| Parts moved, bin 55 mm high | <!--=pick.link_bin55_percent-->78<!--/--> % | <!--=pick.rail_bin55_percent-->79<!--/--> % |
| Parts moved, bin 120 mm high | <!--=pick.link_bin120_percent-->25<!--/--> % | <!--=pick.rail_bin120_percent-->4.8<!--/--> % |
| Time for one pick, bin 55 mm high | <!--=pick.link_bin55_time_s-->6.1<!--/--> s | <!--=pick.rail_bin55_time_s-->6.0<!--/--> s |
| Small parts from a flat tray | not simulated | <!--=pick.rail_tray_percent-->100<!--/--> % |

The hands nearly never lost a part. Most parts stayed in the bin because a wall or another part left no room for the fingers. In a deep bin neither hand is good. The body of Rail is too wide to go in, so deep bins are not for OLGA Rail.

A better picking program that lets the hand lean away from the wall moved more parts in a [short trial](mujoco/results/trial_leaning/README.md). It waits as a [patch](mujoco/improved/README.md) for somebody with a free computer and some hours.

<!-- source: simulation/mujoco/README.md, seeds 360 to 399 -->

### Fingers

The hard finger bends by 0.16 mm at 100 N and keeps a factor of 2 to our limit. The soft finger bends by 1.9 mm at 20 N. More on the page [Fingers](../subsystems/fingers.md).

<!-- source: mechanical/common/FINGERS.md, simulation/finray/results/hard_final.csv -->

## Run it yourself

You need Python 3.12. Each folder has its own page with the setup. Start with the short ones.

| What | Command, from the top folder | Time |
|---|---|---|
| Forces, play, heat | `python mechanical/link/calc.py` | seconds |
| Check the strength program itself | `python simulation/fea/validate.py` | 3 minutes |
| Strength of every part of Link | `python simulation/fea/olga/link.py` | about two hours, needs 4 GB of memory |
| Strength of every part of Rail | `python simulation/fea/olga/rail.py` | about half an hour, needs 4 GB of memory |
| Strength of a body | `python mechanical/link/fem_body.py body` or `python mechanical/rail/fem_body.py side 140` | some minutes |
| Hard finger | `python simulation/finray/hard_final.py 62` | some minutes |
| Bin picking, quick look | `python simulation/mujoco/run_all.py --gripper link --quick` | 5 to 10 minutes |
| Bin picking, all runs | `python simulation/mujoco/run_all.py --gripper link` | about an hour |
| Models for your own simulation | `python mechanical/cadkit/export_robot.py link` | some minutes |
| Look at the moving hand | `python simulation/robots/gripper_sim.py rail` | at once |

Write `rail` instead of `link` for the other hand, and the other way round.

## How far you can trust it

- **The strength program** was compared with formulas and published examples: 70 checks, the largest difference is 1.45 %. This shows that it calculates correctly. It does not show that our loads and our plastic are right.
- **Printed plastic varies.** Your printer, your filament and wet filament change the strength. Print a few bars and break them, the [test plan](../tests/README.md) shows how.
- **Screws in plastic** are the weak point of the calculation. Close to a screw hole two of our models do not agree.
- **The picking robot knows too much.** It gets the exact place of every part. A real camera makes errors, so real picking will be worse.
- **Friction is a guess** from tables: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Dust, wear, cables and soft fingers are not in the picking simulation.
- **The CR3 is at its limit.** With a part of 0.7 kg held level, OLGA Link asks for 2.47 N m at the robot flange. The CR3 allows 2.35. About 0.6 kg is the heaviest part that Link may hold level. OLGA Rail stays inside.
- **Two checks of the exported Link model fail.** When only the motor drives it against the springs, the model is up to 0.74 mm off the CAD. The grip force is up to 9.4 N off the command for some part sizes. Use the model to plan movements, not to choose a grip force.

<!-- source: simulation/fea/README.md; simulation/mujoco/README.md; simulation/robots/results/link_tests.csv -->
