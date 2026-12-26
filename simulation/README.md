# Simulation

> **Status: designed, not built, not tested.** Everything on this page is calculated or simulated. Nothing was measured on a real hand.

We calculated how strong the hands are, how the soft finger bends, and how well both hands pick parts out of a bin. The strength of both hands is calculated with the finished CAD. Other final runs are still to do. A **?** in a table means: not calculated yet.

[Front page](../README.md) · [How the hands work](../subsystems/README.md) · [What to measure on a real hand](../subsystems/simulation_and_tests.md) · [All results in charts](../docs/results/README.md) · [Test plan](../tests/README.md)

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
| 100 N grip with both fingers | <!--=fea.link_grip_100N_margin-->?<!--/--> | <!--=fea.rail_grip_100N_margin-->?<!--/--> |
| 50 N sideways at one fingertip | <!--=fea.link_side_50N_margin-->?<!--/--> | <!--=fea.rail_side_50N_margin-->?<!--/--> |
| 100 N sideways at one fingertip | <!--=fea.link_side_100N_margin-->?<!--/--> | <!--=fea.rail_side_100N_margin-->?<!--/--> |
| 100 N on one finger alone | <!--=fea.link_one_finger_100N_margin-->?<!--/--> | <!--=fea.rail_one_finger_100N_margin-->?<!--/--> |

**Link** is calculated with the finished CAD. Several printed parts are above our own limit. The weak place in daily use is a small corner in the inner arm, below the spring. The spring pushes there all the time, so it can creep or crack after weeks. From the side the front shell is the weak part when the hand is wide open, beside its shoulder screw: 100 N from the side can bend it for good. With 100 N on one finger alone the back shell is far above our limit, in the corner beside the screws of the motor plate. The arm results depend on how far a small ball bearing can tilt, and that is our estimate. The whole list, with all parts and pictures, is on the page [strength of OLGA Link](fea/olga/results/link.md).

**Rail** is calculated with the finished CAD, too. These four loads stay inside the limits. The end walls are thicker now, so the springs may also pull there for hours, at every opening. The reserve is about 20 %, so look at these walls now and then. 100 N sideways is above our limit for normal work, at the lower corner of the side window. The plastic there bends for good at about <!--=fea.rail_yield_side_N-->165<!--/--> N. The inserts behind the rails may give way a little earlier. A jaw without fingers that runs into the closed stop with full force is a little above our limit, too. The whole list is on the page [strength of OLGA Rail](fea/olga/results/rail.md).

From the side we say 50 N at most, for both hands. OLGA Link takes that only up to about 70 mm of opening. Wider open stay at 25 N.

<!-- source: simulation/fea/olga/results/link.json and rail.json -->

### Bin picking

A simulated CR3 arm takes 12 mixed parts out of a bin. Each number comes from 40 runs, 480 parts.

| | OLGA Link | OLGA Rail |
|---|---|---|
| Parts moved, bin 55 mm high | <!--=pick.link_bin55_percent-->?<!--/--> % | <!--=pick.rail_bin55_percent-->?<!--/--> % |
| Parts moved, bin 120 mm high | <!--=pick.link_bin120_percent-->?<!--/--> % | <!--=pick.rail_bin120_percent-->?<!--/--> % |
| Time for one pick, bin 55 mm high | <!--=pick.link_bin55_time_s-->?<!--/--> s | <!--=pick.rail_bin55_time_s-->?<!--/--> s |
| Small parts from a flat tray | not simulated | <!--=pick.rail_tray_percent-->?<!--/--> % |

Older runs with two study versions of the hands gave this: 82 % for Link and 84 % for Rail in the shallow bin, 25 % and 2.5 % in the deep bin. About 6 s for one pick. Rail took all 480 small parts from the tray.

The hands nearly never lost a part. Most parts stayed in the bin because a wall or another part left no room for the fingers. In a deep bin neither hand is good. The body of Rail is too wide to go in.

<!-- source: simulation/mujoco/README.md, study versions L4 and R2, seeds 360 to 399 -->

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
- **The CR3 is at its limit.** With a part of 0.7 kg held level, the study version of Link asked for 2.4 N m at the robot flange. The CR3 allows 2.35.
- **Two checks of the exported Link model fail.** When only the motor drives it against the springs, the model is up to 0.74 mm off the CAD. The grip force is up to 9.4 N off the command for some part sizes. Use the model to plan movements, not to choose a grip force.

<!-- source: simulation/fea/README.md; simulation/mujoco/README.md; simulation/robots/results/link_tests.csv -->
