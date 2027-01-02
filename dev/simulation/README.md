# Simulation

What the computer says about the three hands: how hard they grip, how strong they are, how the soft finger bends, how well they hold upright tubes, and how well they pick parts out of a bin. You do not need this folder to build a hand. It is for people who check our numbers or want a model for their own simulation.

> **Status: CAD and design complete, initial prototyping underway.** Everything on this page is calculated or simulated. Measurements on a real hand come next.

**[All results in charts](../../docs/results/README.md)** · [Robot models, MuJoCo and URDF](robots/README.md) · [Measure a real hand](../tests/README.md)

The picking runs and the robot tests use the CAD of 2 January 2027, the strength runs the finished CAD of each hand. The [result pages](../../docs/results/README.md) say for each hand what was calculated and with which parts.

## What was calculated with what

| Question | Tool | Folder |
|---|---|---|
| How hard does it grip, how much play, how warm, how fast? | formulas in Python | `calc.py` in [mechanical/link](../../mechanical/link/), [mechanical/rail](../../mechanical/rail/) and [mechanical/iris](../../mechanical/iris/) |
| Does it go together when no part is exact? | 200,000 random hands in Python | [mechanical/tolerances](../../mechanical/tolerances/README.md) |
| Do the parts hold, how far do they bend? | finite elements | [fea](fea/README.md) |
| Which size matters, and did we choose good values? | designed experiments with both tools above | [experiments/link](experiments/link/README.md), [experiments/rail](experiments/rail/README.md), [experiments/iris](experiments/iris/README.md) |
| How does the soft finger bend round a part? | beam model | [finray](finray/README.md) |
| How many parts can it pick out of a bin? | MuJoCo, a physics engine | [mujoco](mujoco/README.md) |
| Which hand holds round parts best? | MuJoCo | [mujoco, tubes that stand upright](mujoco/TUBES.md) |
| Where do I get a model of the hand for my own simulation? | MuJoCo and URDF files | [robots](robots/README.md) |

Finite elements means: the computer cuts a part into many small blocks and calculates how each one bends.

```mermaid
flowchart LR
  cad[CAD of the hand] --> calc[Forces and play]
  cad --> fea[Strength]
  cad --> robots[Robot models]
  cad --> pick[Bin picking and tubes]
  calc --> fea
  calc --> pick
```

Everything starts from the CAD. When a part changes, you run the commands again and get new numbers. Most numbers go from one program to the next in a file. A few strength results of OLGA Link and OLGA Iris are typed into `calc.py` by hand after a run.

## Main results

### Strength

The number is the margin: allowed stress divided by the highest stress. Above 1 is inside our limit. The printed plastic bends for good at about 2.5 times our limit. 100 N sideways is an accident. There the margin is counted against the point where the plastic bends for good, not against our limit.

| Load | OLGA Link, 2 mm | OLGA Link, 1 mm | OLGA Rail, 1 mm | OLGA Iris, 1 mm |
|---|---|---|---|---|
| Hard grip: 100 N on each finger, on OLGA Iris 22 to 50 N | <!--=fea.link_grip_100N_margin-->1.1<!--/--> | <!--=fea.link_grip_100N_margin_1mm-->0.7<!--/--> | <!--=fea.rail_grip_100N_margin-->1.5<!--/--> | <!--=fea.iris_grip_limit_margin-->1.3<!--/--> |
| Grip for hours: 70 N on each finger, on OLGA Iris 22 to 46 N | <!--=fea.link_grip_70N_held_margin-->0.8<!--/--> | <!--=fea.link_grip_70N_held_margin_1mm-->0.7<!--/--> | <!--=fea.rail_grip_70N_held_margin-->0.9<!--/--> | <!--=fea.iris_grip_held_margin-->0.8<!--/--> |
| 50 N sideways at one fingertip | <!--=fea.link_side_50N_margin-->1.2<!--/--> | <!--=fea.link_side_50N_margin_1mm-->0.8<!--/--> | <!--=fea.rail_side_50N_margin-->1.3<!--/--> | <!--=fea.iris_side_50N_margin-->1.0<!--/--> |
| 100 N on one finger alone | <!--=fea.link_one_finger_100N_margin-->1.1<!--/--> | <!--=fea.link_one_finger_100N_margin_1mm-->0.6<!--/--> | <!--=fea.rail_one_finger_100N_margin-->1.5<!--/--> | <!--=fea.iris_one_finger_100N_margin-->0.5<!--/--> |
| Accident: 100 N sideways at one fingertip | <!--=fea.link_side_100N_margin-->1.9<!--/--> | <!--=fea.link_side_100N_margin_1mm-->1.2<!--/--> | <!--=fea.rail_side_100N_margin-->1.3<!--/--> | <!--=fea.iris_side_100N_margin-->1.3<!--/--> |

Right at a sharp corner the calculated stress has no end, so it is read a little beside it, 2 mm or 1 mm away. Compare the hands only in the columns with 1 mm.

**OLGA Link.** After the first run the inner arms, the outer arms and both shells were made stronger. Read 2 mm beside the corners, all parts now stay inside the limits in short loads. The front bearing of each inner arm is an exception: at 100 N one of its balls carries 4 % more than its rating, and 16 % more with the 80 mm finger. A grip of 70 N that lasts for hours is too much for the plastic round the glued pins of the outer arms. For such long grips stay at 45 N, or at 35 N for parts wider than 100 mm. The whole list: [strength of OLGA Link](fea/olga/results/link.md).

**OLGA Rail.** The springs pull on the two end walls of the body all the time. For hours these walls hold that up to an opening of about 135 mm. Wide open they are up to 3 % over our limit, no matter how hard the hand grips. So look at them now and then. 100 N sideways is above our limit for normal work, at the lower corner of the side window. The plastic there bends for good at about <!--=fea.rail_yield_side_N-->165<!--/--> N. The inserts behind the rails may give way a little earlier. A jaw without fingers that runs into the closed stop with full force is above our limit, too. The whole list: [strength of OLGA Rail](fea/olga/results/rail.md).

**OLGA Iris.** The first run changed the build: epoxy holds the steel core of each finger, its screw gets only 0.5 N m, the core is turned by 30 degrees, and the crown is thicker beside its stops. In a grip for hours only the soft sleeve is over its limit, and only on a thin rod: it can keep a dent. The printed parts reach <!--=fea.iris_grip_held_printed_margin-->1.0<!--/-->. With 50 N from the side on the wide open hand, a round corner of the crown is 11 % over our limit. One finger alone is still too much for the arm of this hand. Even with the torque limit of the firmware the arm sees 1.1 to 2.4 times our limit. Wide open that is 39 MPa, and at about 40 the plastic bends for good. So never close the hand on a fixed part that only one finger can reach. The whole list: [strength of OLGA Iris](fea/olga/results/iris.md).

From the side we say 50 N at most on a fingertip, for all three hands and at every opening.

<!-- source: dev/simulation/fea/olga/results/link.json, rail.json and iris.json. Front bearing: link.md, 409 N on a ball against 394 N, 116 % with the 80 mm finger -->

### Round parts that stand upright

A simulated robot takes six tubes from a table and puts each one on its mark. The camera sees every tube up to 6 mm beside its true place. Each number comes from 30 tables, 180 tubes.

| | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Within 3 mm of the mark, 25 mm between the tubes | <!--=tubes.link_near-->111<!--/--> | <!--=tubes.rail_near-->111<!--/--> | <!--=tubes.iris_near-->179<!--/--> |
| The same with only 10 mm between the tubes | <!--=tubes.link_gap10_near-->98<!--/--> | <!--=tubes.rail_gap10_near-->99<!--/--> | <!--=tubes.iris_gap10_near-->27<!--/--> |
| Weakest pull from the side before a 40 mm tube slips | <!--=tubes.link_pull_middle_40_low_N-->22<!--/--> N | <!--=tubes.rail_pull_middle_40_low_N-->26<!--/--> N | <!--=tubes.iris_pull_middle_40_low_N-->54<!--/--> N |

Three fingers pull a round part to the middle of the hand, two flat fingers only do that in one direction. The third finger needs its own room, so OLGA Iris leaves most tubes standing when they are close together. All four tests are on the page [round parts](../../docs/results/round_parts.md).

### Bin picking

A simulated CR3 arm takes 12 mixed parts out of a bin. Each number comes from 40 runs, 480 parts.

| | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Parts moved, bin 55 mm high | <!--=pick.link_bin55_percent-->80<!--/--> % | <!--=pick.rail_bin55_percent-->76<!--/--> % | <!--=pick.iris_bin55_percent-->17<!--/--> % |
| Parts moved, bin 120 mm high | <!--=pick.link_bin120_percent-->24<!--/--> % | <!--=pick.rail_bin120_percent-->3.3<!--/--> % | <!--=pick.iris_bin120_percent-->0.4<!--/--> % |
| Time for one pick, bin 55 mm high | <!--=pick.link_bin55_time_s-->6.1<!--/--> s | <!--=pick.rail_bin55_time_s-->6.1<!--/--> s | <!--=pick.iris_bin55_time_s-->5.6<!--/--> s |
| Small parts from a flat tray | not simulated | <!--=pick.rail_tray_percent-->100<!--/--> % | <!--=pick.iris_tray_percent-->74<!--/--> % |

OLGA Link and OLGA Rail nearly never lost a part. Most parts stayed in the bin because a wall or another part left no room for the fingers. In a deep bin no hand is good. The body of Rail is too wide to go in, so deep bins are not for OLGA Rail. OLGA Iris is not a hand for bins at all: three fingers need free room on three sides of a part.

A better picking program that lets the hand lean away from the wall moved more parts in a [short trial](mujoco/results/trial_leaning/README.md) with Link and Rail. It waits as a [patch](mujoco/improved/README.md) for somebody with a free computer and some hours.

<!-- source: dev/simulation/mujoco/README.md, seeds 420 to 459; dev/simulation/mujoco/TUBES.md -->

### Fingers

The hard finger bends by 0.16 mm at 100 N and keeps a factor of 2 to our limit. The soft finger bends by 1.9 mm at 20 N. More on the page [Fingers](../../docs/how_it_works/fingers.md).

<!-- source: mechanical/common/FINGERS.md, dev/simulation/finray/results/hard_final.csv -->

## Run it yourself

You need Python 3.12. Each folder has its own page with the setup. Start with the short ones.

| What | Command, from the top folder | Time |
|---|---|---|
| Forces, play, heat | `python mechanical/link/calc.py` | seconds |
| Check the strength program itself | `python dev/simulation/fea/validate.py` | 3 minutes |
| Strength of every part of Link | `python dev/simulation/fea/olga/link.py` | about one and a half hours, needs 4 GB of memory |
| Strength of every part of Rail | `python dev/simulation/fea/olga/rail.py` | about one hour, needs 4 GB of memory |
| Strength of every part of Iris | `python dev/simulation/fea/olga/iris.py` | about one and a half hours, needs 5 GB of memory |
| Play and tolerances of OLGA Iris | `python mechanical/tolerances/iris_drive.py` | 4 minutes, needs 2 GB of memory |
| Strength of a body | `python mechanical/link/fem_body.py body` or `python mechanical/rail/fem_body.py side 140` | some minutes |
| Hard finger | `python dev/simulation/finray/hard_final.py 62` | some minutes |
| Bin picking, quick look | `python dev/simulation/mujoco/run_all.py --gripper link --quick` | 5 to 10 minutes |
| Bin picking, all runs | `python dev/simulation/mujoco/run_all.py --gripper link` | about an hour |
| Tubes that stand upright | `python dev/simulation/mujoco/tubes.py table` | 45 minutes, the three other tests are quicker |
| Models for your own simulation | `python mechanical/cadkit/export_robot.py link` | some minutes |
| Look at the hand, move it with the slider under Control | `python dev/simulation/robots/gripper_sim.py rail` | at once |

For forces, bin picking and robot models you can write `link`, `rail` or `iris`, whichever hand you want.

## How far you can trust it

- **The strength program** was compared with formulas and published examples: 70 checks, the largest difference is 1.45 %. This shows that it calculates correctly. It does not show that our loads and our plastic are right.
- **Printed plastic varies.** Your printer, your filament and wet filament change the strength. Print a few bars and break them, the [test plan](../tests/README.md) shows how.
- **Screws in plastic** are the weak point of the calculation. Close to a screw hole two of our models do not agree.
- **The picking robot knows too much.** It gets the exact place of every part. A real camera makes errors, so real picking will be worse.
- **Friction is a guess** from tables: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Dust, wear, cables and soft fingers are not in the picking simulation.
- **The CR3 is at its limit.** With the heaviest part of 0.7 kg held level, OLGA Link asked for up to 2.9 N m at the robot flange. The CR3 allows 2.35. About 0.55 kg is the heaviest part that Link may hold level, about 0.75 kg for Iris. OLGA Rail stays inside.
- **The models for your own simulation agree with our CAD, not with a real hand.** Driven by the motor against the springs they stay within 0.2 mm of the CAD, and the grip force is within 10 % or 2 N of the command.

<!-- source: dev/simulation/fea/README.md; dev/simulation/mujoco/README.md; dev/simulation/robots/results/link_tests.csv -->
