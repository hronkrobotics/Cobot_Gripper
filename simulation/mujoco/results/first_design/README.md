# First design: pick and place results

**These are the published results of the first gripper design (NEMA 17 motor, screw, parallel linkages), kept for comparison. It is no longer the main design. The OLGA grippers are on the [main page](../../README.md).**

The scripts were renamed since: `gripper_model.py` is now `first_model.py`, `drive.py` is `first_drive.py`, `gripper_checks.py` is `first_checks.py`, `pullout_test.py` is `first_pullout.py`, `side_studies.py` is `first_studies.py`. The rearranged code gave the same runs step for step, checked with seeds 280 and 285. After that the planner was changed for all grippers, see the main page. The folders `shallow/` and `deep/` hold newer runs of this design on the seeds of the OLGA grippers.

![The simulated cell](media/overview.jpg)

A CR3 arm on the rolling cell takes 12 mixed parts out of one small bin and puts them into a second one, with this gripper. The physics engine is [MuJoCo](https://mujoco.org).

The gripper and the cell are designed, not built. Every number on this page is simulated or calculated. Nothing was measured on hardware.

The gripper here is the first design, from [mechanical/design/params.py](../../../../mechanical/design/params.py): a NEMA 17 motor, a Tr8x2 screw, one rack, two gear sectors and two parallel linkages, with the hard fingers. 

**[Watch the film](media/picking.mp4)**

| | |
| --- | --- |
| ![Closing on a part](media/grip.jpg) | ![View of the camera on the gripper](media/wrist_view.jpg) |
| Closing on a part | View of the camera on the gripper, for the picture only |
| ![Setting a part down](media/carry.jpg) | ![The first bin is empty](media/done.jpg) |
| Setting a part down | The end of a typical run: 12 of 12 parts |

## Results

40 runs (seeds 280 to 319), 480 parts, 69 minutes of simulated time.

|  | good | of | rate | 95 % interval |
| --- | --- | --- | --- | --- |
| Parts moved by their own grip | 448 | 480 | 93.3 % | 90.7 to 95.2 % |
| Grips that worked, every try counted | 448 | 449 | 99.8 % | 98.7 to 100.0 % |
| First tries that worked | 447 | 448 | 99.8 % | 98.7 to 100.0 % |
| Source bins emptied | 34 | 40 | 85.0 % | 70.9 to 92.9 % |

Parts of one run are not independent of each other. Resampling whole runs gives 87.1 to 98.3 % for the parts moved.

Parts left in the bin: 31. Parts that came along with another part, not counted as moved: 0. Parts that fell outside: 1. Runs ended by an arm stop: 0. Pushes to free a part: 171, in 35 of 40 runs.

| Good picks | median | 95 % are below | highest |
| --- | --- | --- | --- |
| Time from plan to release, s | 6.54 | 7.79 | 9.5 |
| Movement of the part in the hand, mm | 0.17 | 0.52 | 11.5 |
| Force at the flange, N | 16.1 | 23.2 | 31.5 |
| Bending moment at the flange, N m | 0.57 | 1.94 | 7.59 |

Friction force of the pads divided by weight and inertia of the part, while it hangs free: lowest value 3.4, middle value 38.8. In 6 good picks the part turned by more than 3 degrees in the hand, at most by 45 degrees.

After the grip the motor is off and the screw holds. If the part then settles between the pads, the force drops: below 90 % in 1 pick, at worst to 75 %. The second squeeze, 40 mm up, brings it back. So the real gripper should squeeze again after lifting, too.

Highest force on one pad 68.8 N. Highest joint speed 89.2 deg/s, the cap is 90 deg/s. Highest joint acceleration 300 deg/s2, the limit is 300 deg/s2. When the arm stops because it touches something, it brakes with up to 758 deg/s2. About 6.5 parts per minute, pushes and drives home included.

### What went wrong

| What | Cause | Count | Parts |
| --- | --- | --- | --- |
| pick failed | closed on nothing | 1 | pin |
| part not moved | no free grip | 31 | cube 4, bar 4, pin 4, bottle 4, roller 3, rod 3, block 3, print 2, carton 2, ring, tube |
| part not moved | not in the target bin at the end | 1 | rod |

Every case with its seed is in [failures.csv](failures.csv). Replay one with `python pick_place.py --gripper first_design --seed N --view`.

For the 31 parts that stayed in the bin the planner was asked again at the end of the run, with the other parts or the walls taken away. That shows what was in the way ([left_over.csv](left_over.csv)):

| In the way | Count | Parts |
| --- | --- | --- |
| a wall on one side, a part on the other. One of them gone would be enough | 14 | pin 4, rod 2, carton 2, ring, cube, roller, block, print, bar |
| other parts | 8 | cube 3, print, bar, block, roller, rod |
| the bin wall | 7 | bottle 4, roller, tube, bar |
| a wall and other parts, both must go | 2 | bar, block |

### By part

| Part | Mass, g | Grip width, mm | Good grips | 95 % interval | Not moved | Force per pad, N | Movement in the hand, median and highest, mm | Grip safety, lowest |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cube | 72 | 29 to 31 | 36 of 36 | 90 to 100 % | 4 | 36.0 | 0.21 / 0.75 | 31.3 |
| block | 68 | 20 to 51 | 37 of 37 | 91 to 100 % | 3 | 35.9 | 0.2 / 1.38 | 32.4 |
| print | 40 | 19 to 82 | 38 of 38 | 91 to 100 % | 2 | 28.5 | 0.16 / 11.46 | 33.5 |
| bar | 33 | 15 to 56 | 36 of 36 | 90 to 100 % | 4 | 35.8 | 0.24 / 0.57 | 67.1 |
| pin | 242 | 27 to 51 | 36 of 37 | 86 to 100 % | 4 | 35.6 | 0.15 / 9.21 | 9.9 |
| slug | 696 | 44 to 58 | 40 of 40 | 91 to 100 % | 0 | 35.2 | 0.21 / 1.56 | 3.4 |
| roller | 28 | 24 to 41 | 37 of 37 | 91 to 100 % | 3 | 28.2 | 0.15 / 0.38 | 48.5 |
| rod | 43 | 17 to 64 | 36 of 36 | 90 to 100 % | 4 | 35.7 | 0.15 / 5.85 | 53.4 |
| tube | 27 | 31 to 64 | 39 of 39 | 91 to 100 % | 1 | 28.4 | 0.16 / 0.43 | 51.1 |
| ring | 98 | 25 to 43 | 39 of 39 | 91 to 100 % | 1 | 35.8 | 0.15 / 0.51 | 22.2 |
| bottle | 90 | 37 to 39 | 36 of 36 | 90 to 100 % | 4 | 28.3 | 0.16 / 0.54 | 14.1 |
| carton | 20 | 24 to 56 | 38 of 38 | 91 to 100 % | 2 | 15.8 | 0.26 / 2.05 | 24.4 |

### Load on the robot

The CR3 may carry 3 kg with the centre of mass up to 80 mm ahead of the flange and 60 mm beside its middle. That is 2.35 N m of bending and 1.77 N m of twist.

|  | value | limit |
| --- | --- | --- |
| Gripper alone (calculated masses) | 1.4 kg, centre of mass 97 mm ahead of the flange | 3 kg, 80 mm |
| Gripper with the heaviest part | 2.16 kg, 153 mm ahead, 0 mm beside | 3 kg, 80 mm, 60 mm |
| Highest bending moment in the runs, tool pointing down | 7.59 N m. 12 of 448 picks went above the limit, for at most 0.64 s | 2.35 N m |
| Highest twist in the runs | 0.9 N m, 0 picks above the limit | 1.77 N m |
| Heaviest part held level (calculated) | 3.24 N m | 2.35 N m |
| Part mass that reaches the limit when held level | 408 g |  |

The centre of mass of the gripper alone is already further out than the 80 mm in the manual. Its bending moment held level is 1.33 N m, that is 57 % of the limit. We found no rule of the maker for lighter loads that are further out.

The short peaks are knocks: a finger or the part touches the bin or another part while the gripper closes or sets the part down. In the simulation the arm does not give way, so the real peaks should be lower.

Tipping of the cell with the logged forces: over the right edge, the weakest one, the holding moment is 240 N m at rest and never falls below 141 N m. The margin (holding moment divided by the largest tipping moment) is 2.4. These are the normal moves of the runs. An emergency stop with the arm stretched out is harder, the cell documents have their own table for that.

### Pull-out force

63 pulls on a 40 mm block with 7 grip forces and 3 friction values, compared with the simple formula 2 x friction x pad force. The friction values go in as an input, so this tests the gripper and not the friction.

| Pull | Against the formula with the pad force before the pull | With the pad force at the moment it slides |
| --- | --- | --- |
| Straight out | -4.5 to -0.3 % | -2.3 to -0.2 % |
| Sideways, level with the grip | +0.8 to +3.2 % | -0.2 to 0 % |

The pull changes the pad force a little, that is the difference between the two columns. A lever costs a lot: with a sideways pull 20 mm beside the grip only 44 to 49 % of the formula is left, because the part also wants to turn. So grip long parts near the middle.

| Material | Friction (table value) | Force per pad, N | Pull-out force, N | Largest part at safety 2 |
| --- | --- | --- | --- | --- |
| metal | 0.4 | 35.2 | 28.2 | 1.15 kg |
| plastic | 0.3 | 27.9 | 16.7 | 0.68 kg |
| cardboard | 0.2 | 15.3 | 6.1 | 0.25 kg |

### What if

One thing changed, 20 runs per line, always with seeds 280 to 299, so the parts are the same and fall from the same places. The first line is these runs taken from the results. The column "fewer, more" counts the runs in which the bin was emptied only without the change, and only with it. Small numbers can be chance. Every run is in [side_studies_runs.csv](side_studies_runs.csv).

| Changed | Parts moved | Good grips | Bins emptied | fewer, more | Runs ended by an arm stop | Pushes |
| --- | --- | --- | --- | --- | --- | --- |
| nothing, the same runs from the results | 222 of 240 (92.5 %) | 222 of 223 (99.6 %) | 17 of 20 |  | 0 | 100 |
| 30 pushes allowed instead of 12 | 229 of 240 (95.4 %) | 229 of 230 (99.6 %) | 17 of 20 | 0, 0 | 0 | 154 |
| fingertip 5.5 mm thick instead of 7.5 mm | 238 of 240 (99.2 %) | 238 of 243 (97.9 %) | 19 of 20 | 1, 3 | 0 | 86 |
| thicker finger like the one in mechanical/common/fingers.py: 8 mm at the tip, 12.6 mm 17 mm higher up, instead of 7.5 and 9.2 mm | 201 of 240 (83.8 %) | 201 of 202 (99.5 %) | 5 of 20 | 12, 0 | 0 | 171 |
| bin walls lean out by 20 degrees instead of 12, same size at the rim | 232 of 240 (96.7 %) | 232 of 235 (98.7 %) | 17 of 20 | 2, 2 | 0 | 86 |
| bin with straight walls and square corners, 200 x 150 mm | 199 of 240 (82.9 %) | 199 of 200 (99.5 %) | 5 of 20 | 12, 0 | 0 | 158 |
| part positions wrong by 2 mm, angle by 2 degrees | 189 of 240 (78.8 %) | 189 of 205 (92.2 %) | 9 of 20 | 8, 0 | 4 | 102 |
| part positions wrong by 4 mm, angle by 4 degrees | 136 of 240 (56.7 %) | 136 of 186 (73.1 %) | 2 of 20 | 15, 0 | 8 | 125 |

### Checks of the gripper model

| Check | Result |  |
| --- | --- | --- |
| Opening against the equation, 0 to 140 mm | largest difference 0.064 mm | pass |
| Loop closure of the linkage | largest gap 0.2 um, pad tilt 0.0003 deg | pass |
| Pad force against the equation, 5 widths, 3 screw forces | +0.6 to +3.7 %, at most 0.84 N | pass |
| Motor off for 20 s, 0.7 kg part, 1 g shaking | pad force 35.94 N before, 35.50 to 35.52 N while shaking, 35.92 N after. Part moved 0.06 mm at most | pass |
| Lowest screw friction that holds with the motor off | model 0.085 to 0.09, theory 0.0878 | pass |

### Why parts stay in the bin

![The run that left the most parts behind](media/left_over.jpg)

This is the run that left the most parts behind, at its end. There is free floor, but every part lies close to a wall or to another part. A finger with its pad is 7.5 mm thick at the tip and 9.5 mm thick 20 mm higher up. The planner also wants 1.5 mm of air on both sides of it, in tight places 0.6 mm. Where that room is missing there is no grip. The program then pushes parts apart with closed fingers, but parts along a wall often slide on together.

The runs under "What if" show what matters:

- **The fingertip.** The thicker finger of the newer grippers, put on this gripper, emptied 5 of 20 bins. The one here emptied 17, one that is 2 mm thinner 19. If the thinner one is strong enough was not checked here.
- **The bin.** With straight walls and square corners only 5 of 20 bins were emptied. The leaning walls and the cut corners let a finger get behind a part.
- **Not the number of pushes.** 30 instead of 12 did not empty one bin more.

### Plots

![Success rates](plots/success.png)
![Time](plots/time.png)
![Load on the flange](plots/flange_load.png)
![Grip safety and movement in the hand](plots/grip_safety.png)
![One pick over time](plots/one_pick.png)
![Pull-out test](plots/pullout.png)
![Gripper checks](plots/gripper_checks.png)
![Joints](plots/joints.png)

## How the numbers were made

A seed is the number that decides how the parts fall into the bin. The results come from seeds 280 to 319. They were run after the last change to the model and the planner, and nobody had looked at them before. A second run of all 40 on the same computer gave the same logs, number for number. Three earlier batches were meant to be the results. Each of them showed a fault that was then fixed, so they do not count any more:

- **Seeds 100 to 139** were stopped after 16 runs. In one run six parts had jammed along the walls, in another the arm stopped because a part came up together with its neighbours. Up to then 181 of 192 parts were moved and 14 of 16 bins were empty. The planner was changed after that.
- **Seeds 200 to 239** gave 465 of 480 parts and 36 of 40 bins. The logs then showed an error in the simulation: in 13 of 465 carries MuJoCo lost contact points between a flat part and the pads for single steps, and some parts slid up to 17 mm in the hand. The pads now touch flat parts along five thin lines, which cures it.
- **Seeds 240 to 279** gave 462 of 480 parts and 32 of 40 bins. In one run the arm drove closed fingers into the neck of a standing bottle and stopped, because the way had been checked with open fingers only. Two more faults came up while looking into it: many moves went over the chosen joint acceleration, at worst by 25 %, and the second squeeze was missing when the arm lifted a part only a little. All three are fixed.

Everything else was tried on seeds 0 to 15 and 100 to 116.

The repairs made the model more correct, they did not raise the rate: the four batches gave 94, 97, 96 and 93 % of the parts. The rate depends on how many bins jam, and that is chance.

## What is modelled

- **Gripper.** Built by a script from `params.py`. Both linkages are real four-bar loops, closed by constraints. Both gear sectors sit on the same rack. The screw has friction that grows with the load, so it holds by itself when the motor is off. The finger outline comes from the finger study in `simulation/finray`.
- **Gripper board.** A small copy of what the firmware will do: count steps, read the encoder, notice a stall, switch the motor off, report "object" or "no object". Whether a grip is good is decided only from these values: the motor must have stalled, and the encoder must read the width that this part should have, within 1.5 mm.
- **Arm.** Link lengths and shapes from the maker's own files. Their link masses add up to 9.42 kg, the real arm weighs 16.5 kg, so they are scaled up. Joint limits from the manual, joint speed at most 50 % (90 deg/s), joint acceleration 300 deg/s2 (chosen, the maker gives none).
- **Cell.** Worktop 900 x 600 mm at 750 mm height, robot axis 130 mm from the front and left edges, light meshes from the cell CAD. The task board sits one bed rail (100 mm) further left than in the cell CAD, so that both bins are well within reach.
- **Bins.** 210 x 160 mm at the rim, 55 mm high, STL and STEP in `simulation/mujoco/assets/parts`. The walls lean out by 12 degrees and the corners are cut, so that a finger fits behind a part that lies at the wall.
- **Parts.** 12 parts, 15 to 80 mm, 20 to 700 g: blocks, cylinders, tubes, a bottle, a carton. Dropped in at random and shaken level. Each run changes size (3 %), mass (10 %) and friction (15 %) of every part. The planner knows the changed sizes.
- **Contacts.** Pads as soft contacts, five upright lines per pad for flat parts and one box per pad for round parts. Friction 0.40 on metal, 0.30 on hard plastic and 0.20 on cardboard. These are design values based on published pin on disc tests, see `_media_in/research/materials.md`.

## What is not modelled

- **No camera.** The planner gets the exact pose and size of every part. It also gets them for the second look right before the fingers go down, and for how the part sits in the hand. A camera will be wrong by a millimetre or more, so real runs will be worse than these. How much 2 mm cost is under "What if".
- **No play.** The calculated free play at the fingertips of this design is about 1 to 4 mm (`mechanical/design/backlash.json`). Here it is zero, and the planner lets a finger pass other parts with a gap of 1.5 mm, in tight places 0.6 mm. The lines with wrong part positions under "What if" show roughly what play does: a fingertip that is 2 mm off has the same trouble as a part that is 2 mm off.
- **Stiff pads.** The pads hardly give way here, so a flat part is held along a line at its upper edge. Real rubber pads would hold a wider strip.
- **No force sensor on the real arm.** The simulation reads the force at the flange. It uses it to stop a move at 30 N and to stop the arm for good at 80 N. The cell documents list no such sensor. The arm's own collision detection may react later.
- **Ideal arm servo.** The arm follows its path to about 0.01 mm. Bending of the arm, the table and the printed parts is left out, except the side stiffness of the fingers (90 N/mm, calculated).
- **Friction is a table value.** It was not measured with these pads. Real values can be far off, above all on dusty cardboard.
- Cables, dust, wear, temperature, the soft fingers and the time for a camera picture are left out.

## How a pick works

1. **Plan.** List grips for every part from its pose. Drop those the arm cannot reach, those where any piece of the gripper comes closer than the allowed gap to a wall, the floor or another part, and parts with another part on top. Take the cheapest: high in the bin, near the middle of the part, little tilt. Check the way in, with the fingers as they are now and as they will be, a free place in the second bin and the way there.
2. **Approach.** Drive over the bin. Look again just before going down and plan again if a part has moved. The last centimetres are slow (45 mm/s) and stop at 30 N.
3. **Close.** Squeeze until the motor stalls, then switch it off. Too wide, too narrow or no stall: open and plan again.
4. **Carry.** Lift, squeeze once more 40 mm up to check that the part is still there, drive over, set down.
5. **Push.** If nothing can be gripped, push a part with closed fingers and plan again, at most 12 times per run.
6. A part is given up after 3 failed grips. An outside force above 80 N stops the arm and ends the run, because a person would have to look at it.

Meshes of the arm: Dobot, MIT licence, see `simulation/mujoco/assets/cr3/LICENSE`.
