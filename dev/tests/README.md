# Measure a real hand

What to measure on the first hand, what to expect, and when to stop. The tests are for all three hands: OLGA Rail, OLGA Link and OLGA Iris. You need part A of T01 and T02 before you build, part B of T02 and T04 while you build, the rest when the hand is built. For the tests of the software see [CONTRIBUTING.md](../../CONTRIBUTING.md#test-it).

> **Status: CAD and design complete, initial prototyping underway.** Every number here is calculated or simulated, until somebody has filled in a sheet.

**The day before (10 minutes, please do not skip):** T02 line A1. Motor in your hand, nothing plugged in, multimeter on its plug, turn it. It tells you if the brake of the whole design can work at all.

## You have one free day? Do these

| | Test | Time | What you know after it |
|---|---|---|---|
| 1 | [T01 part A](protocols/1_before_power.md), T02 part A | 45 min | plugs and threads fit, the brake can work |
| 2 | [T04](protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) | 45 min | the motor pushes as hard as the firmware believes |
| 3 | [T05](protocols/1_before_power.md#t05-board-on-the-bench) | 2 h | the board is good and knows which way the motor counts |
| 4 | [T06 stage 1](protocols/2_brake_and_size.md), then all springs in, T01 part B | 1.5 h | the hand creeps shut and does not snap |
| 5 | [T07 parts A and B](protocols/2_brake_and_size.md#t07-first-run-size-and-mass), T06 stages 2 and 3 | 1.5 h | it homes, parks, waits and closes slowly |
| 6 | [T11](protocols/4_force.md) | 45 min | you get the force you ask for |
| 7 | [T16](protocols/4_force.md#t16-is-the-part-held-after-a-power-cut), only the 10 force block lines with 15 and 70 N (OLGA Iris 5 and 15 N) | 1 h | the part stays when the power goes |

The motor needs its settings from T02 part B first. Lines 1 to 3 are done with the motor and the board alone, the others with a built gripper. Lines 1 to 5 always come first and in this order. The rest can wait.

## Safety first

1. **An open gripper is a loaded trap, with and without power.** The springs always want to close it. Never put a hand between the fingers. For work there, first put a wooden block in with pliers or a stick, 5 mm smaller than the opening, then switch off.
2. **The worst case:** 24 V are on and the motor driver dies or loses its data cable. The open hand then snaps shut in about a quarter of a second, and nothing on the board stops it. A parked OLGA Link should stay open. That is calculated, T07 tests it. OLGA Iris cannot park, and a snap from wide open comes close to what its printed arms can take. Do not leave it wide open and empty longer than a test needs.
3. **The brake is not proven yet.** First try with weak springs, foam and glasses (T06). OLGA Iris has no weak springs, so its first try starts only 20 mm open.
4. **Springs of OLGA Link:** each one pushes with up to 170 N. Lock the cartridge (two lines at the arrow) before you take it out or put it in, glasses on, never look along it.
5. **Red is GND on the robot cable, gray is +24 V.** Count the pin numbers. Swapped wires at the motor plug kill the motor.
6. **Always a supply with a current limit:** 0.1 A for a new board, 0.5 A to listen to the motor, 1 A for homing, 1.5 A for normal tests.
7. First touch of a part with 30 N or less, with OLGA Iris 20 N or less. A finger that touches alone gets twice the force you ask for, on OLGA Iris three times. Not more than 50 N from the side on a fingertip. Soft Finger 30 N, never over 40 N.
8. On the robot: 10 % speed, the lowest collision limit that the robot offers, somebody at the stop button, foam below. Nobody stands under a carried part.
9. A stop limit in a table means: switch off, find the reason, then go on. Do not turn the limit up.

## How to use it

Python 3 with numpy, scipy and matplotlib. In this folder:

```
python plan.py rail                 sheets in random order, into data/rail/     (or link, iris)
python analyse.py data/rail         results, figures and answers in data/rail/results/
```

Between the two you measure and fill in the empty columns, in Excel or on paper. Empty lines are left out, so you can run the analysis at any time. Without Python: copy the ready sheets from `sheets/rail`, `sheets/link` or `sheets/iris`. For T10 to T14, T17 and T18 the host tool does the moves in the order of the sheet and asks you for the readings: `cobot-gripper -p COM5 bench data/rail/T11_force_against_command.csv` ([how](../../software/host/README.md)).

This is what comes out for [OLGA Rail](example_made_up/rail/results/results.md), [OLGA Link](example_made_up/link/results/results.md) and [OLGA Iris](example_made_up/iris/results/results.md). **Those numbers are made up.** The script refuses to mix made up and measured sheets, and prints MADE UP DATA over every made up figure.

| Answer | Meaning |
|---|---|
| STOP | past the stop limit |
| as calculated | the whole 95 % interval is within the accepted distance |
| better | further away, but on the good side |
| differs | clearly outside. Find out why, or correct the calculation |
| not clear | the interval is too wide or sits on the edge. Measure more |
| measured | there is no calculated value to compare with |

T25 checks a simulation and has [its own rule](protocols/8_standing_tubes.md#when-is-the-simulation-right).

## All tests, in this order

| | Test | Time | Protocol |
|---|---|---|---|
| T22 | Bending bars, no gripper needed | printing, then 2 h | [7](protocols/7_wear_and_samples.md) |
| T23 | Insert pull-out, no gripper needed | 1 h | [7](protocols/7_wear_and_samples.md) |
| T24 | Bearing seats, no gripper needed (not for the Rail) | 1 h, then 24 h load | [7](protocols/7_wear_and_samples.md) |
| **T01 A** | **Checks before you build** | 30 min | [1](protocols/1_before_power.md) |
| **T02** | **Motor alone: brake question, plus and minus, limits, data cable pulled** | 1.5 h | [1](protocols/1_before_power.md) |
| T03 | Noise of current and speed signal. Easiest after T07 part A | 30 min | [1](protocols/1_before_power.md) |
| **T04** | **Torque against current.** Before the first homing | 45 min | [1](protocols/1_before_power.md) |
| **T05** | **Board on the bench, then with the motor** | 2 h | [1](protocols/1_before_power.md) |
| **T06, stage 1** | **Closing without power, weak springs.** OLGA Iris: step 8e of its guide | 45 min | [2](protocols/2_brake_and_size.md) |
| **T01 B** | **Springs in, forces by hand** | 45 min | [1](protocols/1_before_power.md) |
| **T07** | **First run: homing, parking, waiting, heat, voltage, size and mass** | 2.5 h | [2](protocols/2_brake_and_size.md) |
| **T06, stages 2, 3** | **Closing without power, all springs.** After T07 part A | 30 min | [2](protocols/2_brake_and_size.md) |
| T08 | Play of the fingers | 1.5 h | [3](protocols/3_play_and_stiffness.md) |
| T09 | Stiffness | 1 h | [3](protocols/3_play_and_stiffness.md) |
| T10 | Repeatability of the opening | 45 min | [3](protocols/3_play_and_stiffness.md) |
| **T11** | **Force against command** | 45 min | [4](protocols/4_force.md) |
| T12 | Force over the opening | 30 min | [4](protocols/4_force.md) |
| T13 | Speed and time | 30 min | [5](protocols/5_speed_and_heat.md) |
| T14 | Contact peak | 45 min | [4](protocols/4_force.md) |
| T15 | Slip: finger x pad x material | 2 h | [6](protocols/6_slip_and_bin.md) |
| **T16** | **Part held after a power cut** | 3.5 h, mostly waiting | [4](protocols/4_force.md) |
| T17 | Heat and supply current while holding | 1.5 h | [5](protocols/5_speed_and_heat.md) |
| T18 | False contacts | 40 min | [5](protocols/5_speed_and_heat.md) |
| T19 | Bump against a bin wall. First test on the robot | 30 min | [6](protocols/6_slip_and_bin.md) |
| T20 | Bin picking: finger x pad x speed | 1 day | [6](protocols/6_slip_and_bin.md) |
| T21 | Wear, 1,000 to 100,000 cycles | 3.5 days running, 1 h per check | [7](protocols/7_wear_and_samples.md) |
| T25 | Standing tubes: is the simulation of round parts right? Part 2 needs the robot | 1 day | [8](protocols/8_standing_tubes.md) |

The times are guesses. Bold = needed before anybody else uses the gripper, about 13.5 hours in all.

## Questions nobody can answer yet

| Question | Line |
|---|---|
| Does a dead motor feed its own 24 V plug? Without that there is no brake | T02 A1, T05 G2, T06 |
| Which contact of the motor plug is plus | T02 A2 |
| How deep are the threads in the front ring of the motor. Does your robot flange have the depth of its manual | T01 A2 to A4 |
| What does the motor do when its data cable goes silent | T02 B9, B10, T07 C5 |
| How much side load may the motor output take. A question to the maker | T02 A6 |
| Does the motor take the torque of a command in N m or in ampere | T04 |
| Does the speed limit of the motor hold. OLGA Iris needs it | T02 B8b |
| How noisy is the current signal | T03 |
| How much play is there really | T08 |
| How high does the voltage jump when the fingers stop hard | T07 C1, C2 |
| Does a parked OLGA Link stay open without power, also after a bump | T07 A6, A7 |
| Does OLGA Iris push a round part to the middle from every side | T25 |

## When the CAD, the board or the firmware changes

```
python dev/tests/update_expected.py             works out all expected values, writes the protocol tables, sheets and the made up example again. About a minute
python dev/tests/update_expected.py --check     changes nothing, says what would change, ends with exit code 1 if something would
```

It reads the CAD tables, `calc.py` and `motion.json` of all three hands, the board page and the firmware, and runs the real control code on a simulated gripper (needs g++, or `pip install ziglang`). Nothing is typed in by hand, except what we decided for OLGA Iris. Those values stand in one table at the top of the script, each with its reason. If a sentence that it reads a number from is gone, or `motion.json` is older than its `calc.py`, it says `LOOK`. After a CAD change first run `python software/update_from_cad.py`, so that the simulation has the new gripper, too.

**Run it before you measure, never after.** An expected value that was changed after the measurement is no check any more. The values and limits of OLGA Rail and OLGA Link are fixed since 26 December 2026, those of OLGA Iris since 2 January 2027. The script leaves them as they are, and only says where the files of today would give another number. Every line of `expected.json` says where its number comes from. `"kind": "text"` means: read from a sentence, no file holds it as a number.

## Tools, cheap ones first

| Tool | Used in | About |
|---|---|---|
| Kitchen scale 5 kg, 1 g steps | T02, T04, T07, T11, T12, T16, T22 | 10 to 15 $ |
| Luggage scale 50 kg, 10 g steps, peak hold | T01, T07, T08, T09, T15, T19, T25 | 10 $ |
| Dial indicator 0.01 mm, 8 mm stem, 10 mm travel | T07, T08, T09, T19, T21 | 15 to 25 $ |
| OLGA Iris only: magnetic stand for the indicator, and a steel plate of about 80 x 60 mm, 3 mm or thicker | T08, T09, T19, T21 | 15 to 20 $ |
| Caliper 0.01 mm | T01, T07, T10, T22, T24 | 20 $ |
| Multimeter, best with peak hold | T01, T02, T04, T05, T07, T13, T17 | 20 $ |
| Bench supply 30 V, 5 A with current limit | all | 50 to 70 $ |
| 4 temperature sensors | T07, T17 | 10 $ |
| Phone with 240 pictures per second | T06, T07, T13 | you have one |
| Safety glasses, foam, wooden blocks, string, two round pencils | T01, T06, T07, T11 to T17, T22, T23, T25 | 10 $ |
| Load cell 50 kg with HX711 board (optional, better) | T11, T14 | 10 to 15 $ |

Prices are rough. Check a scale with a known weight before the first use. A scale that is 3 % wrong makes every force 3 % wrong, and no number of repeats will show it.

**Bench stand:** plywood 18 mm, 300 x 150, with four 6.5 mm holes on a 50 mm circle (the holes of the robot flange), on two side boards 320 mm high. Turn the hand so that the open sides of the stand are left and right of it: the kitchen scale needs that room. Bolt the robot plate of the gripper under it, with the foot of the Indicator Post in between (OLGA Iris: without the foot): 4 x M6 x 40 with a low head (DIN 7984), washers and nuts on top. Then slide the gripper over the plate and put its four side screws in. Fingers point down. Put boards under the Force Block until the fingers touch it 20 mm above their tips. OLGA Link hangs about 60 mm lower than the other two, and no board fits under the block. Put a piece of plywood under each side of the stand first.

## Printed helpers (`rigs/`)

| ![Indicator holder on OLGA Link](rigs/indicator_on_link.png) | ![Force Block](rigs/force_block.png) | ![Force Block with Round Half 50](rigs/round_force_block.png) |
|---|---|---|
| Indicator Post and Arm on OLGA Link | Force Block | Force Block with Round Half 50, for OLGA Iris |

| Helper | What it does | Hardware |
|---|---|---|
| Indicator Post, Indicator Arm | hold the dial indicator beside a fingertip of OLGA Rail or OLGA Link | M5 x 20, M5 washer, M5 nyloc, M3 x 20, M3 nyloc, the 4 x M6 x 40 of the stand |
| Force Base, Force Lever, Spacer 35, Spacer 80 | turn the squeeze of the pads into a push on a kitchen scale, 3 to 1 | 2 x 625 bearing, M5 x 45, M5 x 35, 3 x M5 nyloc, 4 wood screws |
| Round Half 50, Round Half 80 | make the Force Block round for OLGA Iris. One finger presses on the lever, two on the round half | none, they hang over the wall of the Force Base |
| Tube 20, 25, 40, 55, 60, 80, 100 | stand upright in T25. 25, 40 and 55 twice | none |
| `tube_cards.pdf` | paper cards for T25, they show where a tube stands | two pages of paper |
| Torque Lever | 100 mm lever for the motor alone | 3 x M2.5 x 10 |
| Bending Bar, Insert Block, Bearing Coupon | samples for T22 to T24 | M3 inserts, 688 or 625 bearing |

`python rigs/make_stl.py` writes the STL files in print direction. Print them solid, from the PET-CF of the gripper, without supports. Only the tubes may be any filament. `python rigs/fit.py rail` (or `link`, `iris`) checks that the Force Block fits between the fingers, that only its round nose touches the finger at the lever, and that the indicator holder fits in front of the gripper. Both need the CAD tools of the repo (build123d, trimesh, manifold3d, vtk). `python rigs/tube_cards.py` draws the paper cards.

The Force Lever changed on 2 January 2027. On an older one the tip of the finger touches the lever below its nose, and the scale then shows about half of the force. Print it again.

## Why so many repeats, and why in random order

- **One reading is no result.** You never know how far the next one would be away.
- **Rule of thumb:** repeats per side = 16 x (scatter / difference you care about)^2. Scatter 0.03 mm and a difference of 0.03 mm that matters: 16 on each side, not 3. The exact number: `python plan.py repeats 0.03 0.03`.
- The scatter in the plan is a guess. After ten readings put the real one into `REPEATS` in `plan.py` and look again.
- **Random order**, because the room gets warmer, the pads wear and you get tired. In a sorted order that looks like a result. Only T06 is sorted, because safety comes first there, and T17 and T21, where time is what you look at.
- **Change two or three things in one plan** (finger x pad x speed) and not one after the other. Every reading then counts for every question.
- Write down strange readings and why. Empty a reading only if you know what went wrong, for example the scale fell asleep.

## Files

| File | |
|---|---|
| `update_expected.py` | the one command from above. Its text says where each number comes from |
| `expected.json` | every expected value, accepted distance, stop limit and source. Written by the script, do not edit |
| `expected_calc.py`, `expected_sim.cpp`, `cad_values.py` | formulas and the closing without power, the simulated gripper, mass and size from the CAD |
| `count_answers.py` | asks the gripper 1000 times and counts lost answers, for T05 |
| `plan.py`, `analyse.py` | sheets, repeats and protocol tables. Results with 95 % intervals and figures |
| `protocols/`, `sheets/` | how to do each test, empty sheets |
| `data/` | measured data only |
| `example_made_up/` | made up data to try the script, written by `make_example.py` |
