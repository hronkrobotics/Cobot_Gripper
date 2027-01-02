# 2. Brake, first run, size and mass (T06, T07)

## T06 Closing without power

**Why:** the springs always want to close the gripper. When the power goes, the brake on the board must turn a snap into a creep. It has no relay and no program: one transistor (Q1) switches on by itself.

**Do this test only when T02 A1, T05 E1 and T05 G2 were good.**

**You need:** gripper with the board, foam block 60 mm wide (for OLGA Iris a round one, a piece of a pool noodle does it), a wooden block, strong string 2 m long, a wooden stick 100 mm long, phone with slow motion video (240 pictures per second), 24 V supply, safety glasses.

| Danger | What to do |
|---|---|
| The brake does not work and the fingers hit with 0.3 to 0.5 m/s, or with up to 1 m/s if the motor does not feed its plug at all | Foam between the fingers in every first try. Hands stay one arm length away. Glasses on |
| OLGA Iris snaps shut | From wide open the blow comes close to what its printed arms can take. Look at the arms around the steel cores of the fingers and at every tooth before you go on |
| **24 V are on and the motor driver dies or loses its data cable.** The brake waits until the motor pushes above 24 V, so the open hand snaps shut in about a quarter of a second. **Nothing on the board stops that** | Never reach between open fingers while the 24 V are on. For work: block of wood in, 5 mm smaller than the opening, then power off |
| The stick flies away in stage 1 | It hangs on a string. Stand to the side, nobody in front |
| You reach in to put the stick or the foam in | Use pliers or a long stick. Hold the fingers from outside |

**"Pull the plug" on this page:** the plug of the board sits inside the closed body. Pull the robot cable off the supply instead: its plug, or the plus wire at the supply. Try with the supply off that it comes off with one hand.

**Stage 1, weak springs, no power at all.** The table below says which springs. Put them in as the build guide says. **For the Link the lock and glasses rules of [T01 part B, step 1](1_before_power.md#t01-checks-before-the-first-power) count here, too.** Homing does not work with weak springs, and it is not needed here.

OLGA Iris has three springs of one kind, and its build guide puts all of them in at once. So its first brake test is [step 8e of the guide](../../../mechanical/iris/BUILD.md#8e-first-brake-test-no-power): from 20 mm, then from 40 mm. Passed there? Then leave the five lines of stage 1 empty and go on with stage 2. The lines are for somebody who wants to begin with one spring only. Then no stick is needed: pull one finger outward on a string until the hand is 80 mm open, and let the string go.

For OLGA Rail and OLGA Link:
1. Board plugged to the motor, robot cable **not connected to anything**, USB out.
2. One person pulls the fingers apart with two loops of string, the other one puts the stick between the pads with pliers. OLGA Rail has no printed fingers on yet: the loops hang on two M5 x 16 screws in the metal finger seats, and the stick stands between these seats, see step 7 of the [build guide](../../../mechanical/rail/BUILD.md). No second person: tie one loop to a fixed hook.
3. Foam lies below, not between the pads: it would stop the stick. Glasses on. Start the video.
4. Pull the stick out with its string from 2 m away. The fingers must creep shut.
5. Too fast, even once: stop. Take the springs out (Link: lock them first) and go back to T05 part E.
6. Five times. Count the pictures from the first movement to closed: time = pictures / 240.

**Stage 2, all springs, plug pulled.**
1. Put the other springs in (T01 part B, glasses, lock of the Link). Do B6 of T01, for OLGA Link also B7, then home the gripper as in T07 A1. OLGA Rail does B7 when this stage has passed.
2. After every power on type `on` first, and home again if `status` asks for it. Open to 100 mm, put the foam between the fingers with pliers. Then open to the value in the sheet: `goto 140 20` for the Rail, `goto 130 20` for the Link, `goto 150 20` for OLGA Iris. The Link does **not** start at 140 mm: there it parks and stays open without power.
   OLGA Iris goes there in steps, a pulled plug each time: first `goto 40 20` without foam. Only if it creeps shut from there, `goto 80 20` with the foam, then `goto 150 20` with the foam.
3. Start the video, pull the plug as described above. Not the switch of the supply.
4. The foam stops the fingers at 60 mm, so this first time is shorter. Compare it with the line "First try with foam" below, not with the limits of the sheet, and do not write it into the sheet.
5. Good? Take the foam out with pliers, then five times without it. Those go into the sheet.

**Stage 3, all springs, supply switched off, plug stays in.** The same, but now with the switch of the supply, later once more on the robot with its tool power. A capacitor in the supply keeps the brake waiting, so this may be faster. That is expected. Foam in for the first try, compare it with the line for the switch below.

**One quick try is enough to stop.** The brake must work every time.

**When all three stages have passed:** `BRAKE_WATTS` in the firmware may go from 0 to 1. Fast closing then gets a little faster. Do the lines C1 to C4 of T07 again after that.

**Sheet:** `T06_brake_without_power.csv`. The order is not random: safety first.

<!-- values T06 -->
**Repeats:** 5 for each setting. If single readings scatter by 0.05 and a difference of 0.1 s matters, 5 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Weak springs, no power, from 100 mm (OLGA Iris 80 mm): time to close | s | 1.13 +/-0.31 | 0.7 +/-0.19 | 0.63 +/-0.18 | Rail below 0.5, Link below 0.3, Iris below 0.4 | Calculated. Rail and Link: expected_calc.py, brake Q1 starts at 2 to 4 V. Stop: half way to a hand without brake. Iris: from 80 mm with one spring, the other two places empty. One spring still wins against the friction, and the 40 mm of each finger are enough to see the brake. Stop: half way to a hand without brake |
| All springs, plug pulled: time to close | s | 1.22 +/-0.27 | 0.73 +/-0.17 | 1.13 +/-0.27 | Rail below 0.5, Link below 0.32, Iris below 0.46 | Calculated. Rail: from 140 mm. expected_calc.py, brake Q1 starts at 2 to 4 V. Stop: half way to a hand without brake. Link: from 130 mm. expected_calc.py, brake Q1 starts at 2 to 4 V. Stop: half way to a hand without brake. Iris: from 150 mm, because this hand cannot park and so may be fully open when the power goes. Stop: half way to a hand without brake |
| All springs, plug stays in and the supply is switched off: time to close | s | 0.82 +/-0.39 | 0.49 +/-0.23 | 0.75 +/-0.37 | Rail below 0.34, Link below 0.22, Iris below 0.31 | Calculated. Rail: from 140 mm. A capacitor of 10 to 1000 uF behind the plug keeps the brake waiting (size not known). Link: from 130 mm. A capacitor of 10 to 1000 uF behind the plug keeps the brake waiting (size not known). Iris: from 150 mm. A capacitor of 10 to 1000 uF behind the plug keeps the brake waiting (size not known) |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| Weak springs for the first try |  | only the thin spring (9664K17) in both jaws | the spring on one side only, the other side without | one spring only, the other two places without | Calculated. one thin spring in one jaw alone is too weak, friction would hold the Rail open |
| They push each finger with, 100 mm open | N | 16 | 21 | 5, 80 mm open | Calculated. springs of motion.json |
| If the brake does not work, weak springs close in only | s | 0.27 | 0.15 | 0.31 | Calculated. expected_calc.py |
| If the motor does not feed its plug, there is no brake at all. Weak springs then |  | 0.27 s, 286 mm/s | 0.14 s, 582 mm/s | 0.31 s, 216 mm/s | Calculated. T02 A1 and T05 G2 find this out before any spring is in |
| **First try with foam of 60 mm:** time until the pads touch it, plug pulled, brake works | s | 0.57 to 0.78 | 0.31 to 0.41 | 0.65 to 0.91 | Calculated. expected_calc.py. The limits of the first table count for the whole way, not for a try with foam |
| The same, supply switched off and plug left in, brake works | s | 0.27 to 0.60 | 0.16 to 0.30 | 0.30 to 0.69 | Calculated. expected_calc.py |
| The same, brake does not work | s | 0.15 | 0.09 | 0.16 | Calculated. expected_calc.py |
| All springs, brake works: speed of a finger at the end | mm/s | 41 to 60 | 58 to 81 | 62 to 92 | Calculated. expected_calc.py |
| All springs, Q1 does not work |  | 0.24 s, 304 mm/s | 0.16 s, 381 mm/s | 0.22 s, 482 mm/s | Calculated. only the diode D2 helps |
| **24 V still there, motor driver dead. Nothing stops this** |  | 0.26 s, 277 mm/s | 0.18 s, 348 mm/s | 0.24 s, 439 mm/s | Calculated. Q1 waits until the motor side is above 24 V |
<!-- end -->

## T07 First run, size and mass

**Why:** the first moves show if homing, parking, waiting and the heat account do what the software page says. The robot program needs the mass, the center of mass and the height of the fingertips.

**You need:** supply with the limit at 1 A (1.5 A for part C, full speed takes nearly 1 A), computer with USB (cable with cut 5 V wire), foam, Force Block, kitchen scale, caliper, steel rule, feeler gauge, thin temperature sensor, multimeter with peak hold or a scope, string.

**Steps**
1. **Part A, first moves.** Nothing between the fingers, hands away. Any wrong move: `stop` or power off. The commands are typed over USB ([list](../../../software/firmware_ak/README.md#3-text-commands)). If the board has learned the wrong direction, the homing presses the closed fingers together and stops after 2.5 s at most, with fault 13, detail 17. Nobody can reach the disc of the motor now, so teach the board again [as for a finished hand](../../../software/firmware_ak/DETAILS.md#a-new-board-or-a-new-motor-in-a-finished-hand).
2. **OLGA Rail:** do A5 only after stage 2 of T06. **OLGA Iris:** A5 is the first try of that stage. **OLGA Link, parking (A5 to A8).** At 140 mm the rollers sit on a round part of the cam, so the springs cannot turn it. Foam between the fingers in all tries. A parked hand may still close when somebody bumps it, so it is never a place for your fingers.
3. **Part B, waiting and heat.** Holding a hand open costs torque all the time, because the springs pull. Up to the opening in B1 it may stand for ever. The Link can also wait parked. OLGA Iris needs the [round force block](4_force.md) for B3, B4 and C2. The board counts the heat, warns first, then lets the force go down slowly. It must never let a part go. OLGA Rail also warns after about 17 minutes of waiting at 90 mm (simulated). It may stay there all the same.
4. **Part C, voltages and brake.** Only after all stages of T06. When the fingers stop hard, the motor pushes power back into the board. Read the highest voltage. The thermal fuse on R11 may get 80 °C at most in normal work, else it can open without a fault. So do C3 once more with the sensor on the fuse. Put the sensor on Q1 and the two thin wires on before you close the body, and lead them out through the cable opening. Bare ends must not touch anything.
5. C5, silent data line. The motor lead has one plug for power and data, so nothing is pulled here. The board does the test itself: after `silent 1000` it sends the motor no command for 1 s and then says what the motor did. Set the timeout of the motor to about 100 ms first (T02). Do the test twice. **Without springs,** in the trial of the build guide (Rail: step "Trial without springs", Link: step "Rear door, USB flap, trial run", Iris: step 7c, "Trial run"): type `trial rail`, `trial link` or `trial iris`. **The hand closes first, then it opens.** If it opens first, type `off` and do line G6 of T05 again, the board has learned the wrong direction. The answer of the trial does not tell you, only your eyes do. Is it right? Then the trial once more, and `silent 1000` while it turns. The silence starts when the hand opens. `WENT ON` means that the motor goes on with its last command. **Then here, with springs:** `on`, `goto 100 20`, foam between the fingers with pliers, glasses on, `silent 1000`, read the question, `yes`. **If the motor lets go, the springs take the fingers, with the 24 V on.** The board brakes them after some ms, but do not count on it. `off` clears the fault. Only do it after T02 B9.
6. **Part D, size and mass.** Center of mass: hang the gripper on a thin string from two different points and take photos. The two string lines cross in the center of mass. Compare with `python cad_values.py rail` (or link, iris). The robot program can take the numbers from `cobot-gripper load rail`.
   D6 of OLGA Iris: no part of the hand is 150 mm wide there, so measure the gap between two neighboring fingers with the inner jaws of the caliper. All three gaps are alike.

**What gets hot:** Q1 (up to 100 C), R11, the motor. Do not touch the board after fast strokes.

**Sheet:** `T07_first_run_and_size.csv`

<!-- values T07 -->
| Check | How | Good | Why this number |
|---|---|---|---|
| A1. Homing takes (Rail only) | `home rail`, hands away, nothing between the fingers | 9 to 20 s | simulated 13 s, at most 18.8 s (software/firmware_ak/CONTROL.md) |
| A2. `status`: springs, times the drawing (Rail only) | `status` | 0.7 to 1.3 x | software/firmware_ak/README.md |
| A3. `status`: friction (Rail only) | `status` | 0.07 to 0.21 N m | expected_sim.cpp, simulated. More: something rubs |
| A4. Opening after homing (Rail only) | `status` | 89 to 95 mm | it goes to a place where it may wait for ever |
| A5. Open at 90 mm, plug pulled: the hand closes slowly, as in T06 (Rail only) | foam between the fingers | yes | the Rail cannot park |
| B1. `status`: may stand for ever up to (Rail only) | `status` | 84 to 96 mm | motion.json gives 90 mm |
| B2. `status`: heat, right after power on (Rail only) | `status` | 62 to 66 % | the board assumes a motor that has worked for hours |
| B3. 100 N on the Force Block (40 mm), right after power on: minutes until the heat warning (Rail only) | first `grip 20 30 40`. Both pads touch? Then `grip 100`. `status` every half minute, warning at 85 %. Stop after 10 minutes | 0.6 to 1.7 min | expected_sim.cpp, simulated |
| B4. The same after 10 minutes: force that `status` shows (Rail only) | it must get weaker slowly and never let go | 76 to 90 N | expected_sim.cpp, simulated |
| A1. Homing takes (Link only) | `home link`, hands away, nothing between the fingers | 9 to 20 s | simulated 14 s, at most 18.2 s (software/firmware_ak/CONTROL.md) |
| A2. `status`: springs, times the drawing (Link only) | `status` | 0.7 to 1.3 x | software/firmware_ak/README.md |
| A3. `status`: friction (Link only) | `status` | 0.08 to 0.23 N m | expected_sim.cpp, simulated. More: something rubs |
| A4. Opening after homing (Link only) | `status` | 137 to 143 mm | it goes to a place where it may wait for ever |
| A5. `goto 140`, wait 3 s: `status` says parked (Link only) | `status` | yes | software/firmware_ak/CONTROL.md |
| A6. **Parked, plug pulled: the hand stays open** (Link only) | five times, foam between the fingers, wait 1 minute each | 5 of 5 | the last degrees of the cam are round. If it slides off, never reach into an open hand |
| A7. Parked, no power: push one fingertip inward until the hand leaves the parking place (Link only) | luggage scale with a flat hook, foam between the fingers, not more than 50 N. Write 50 if it stays | write it down (N) | shows how much of a bump a parked hand takes |
| A8. Parked, 24 V on again, `on`: nothing moves and `status` says parked (Link only) | `status` | yes | software/firmware_ak/CONTROL.md |
| B1. `status`: may stand for ever up to (Link only) | `status` | 54 to 66 mm | motion.json gives 60 mm |
| B2. `status`: heat, right after power on (Link only) | `status` | 62 to 66 % | the board assumes a motor that has worked for hours |
| B3. 100 N on the Force Block (40 mm), right after power on: minutes until the heat warning (Link only) | first `grip 20 30 40`. Both pads touch? Then `grip 100`. `status` every half minute, warning at 85 %. Stop after 10 minutes | 2.2 to 5.8 min | expected_sim.cpp, simulated |
| B4. The same after 10 minutes: force that `status` shows (Link only) | it must get weaker slowly and never let go | 76 to 90 N | expected_sim.cpp, simulated |
| A1. Homing takes (Iris only) | `home iris`, hands away, nothing between the fingers | 10 to 20 s | simulated 15 s, at most 19.5 s (software/firmware_ak/CONTROL.md) |
| A2. `status`: springs, times the drawing (Iris only) | `status` | 0.8 to 1.2 x | software/firmware_ak/README.md |
| A3. `status`: friction (Iris only) | `status` | 0.06 to 0.18 N m | expected_sim.cpp, simulated. More: something rubs |
| A4. Opening after homing (Iris only) | `status` | 9 to 15 mm | an empty hand should not stand wide open |
| A5. Open at 40 mm, plug pulled: the hand closes slowly, as in T06 (Iris only) | nothing between the fingers | yes | this hand cannot park. 40 mm is as far as it was open in step 8e of the guide |
| B1. `status`: may stand for ever up to (Iris only) | `status` | 144 to 156 mm | motion.json gives 150 mm |
| B2. `status`: heat, right after power on (Iris only) | `status` | 62 to 66 % | the board assumes a motor that has worked for hours |
| B3. 25 N on the round Force Block (50 mm), right after power on: minutes until the heat warning (Iris only) | first `grip 10 30 50`. All three fingers touch? Then `grip 25`. `status` every half minute, warning at 85 %. Stop after 10 minutes and write 10 if it has not come | 10 min or more | expected_sim.cpp, simulated: it does not come in 10 minutes |
| B4. The same after 10 minutes: force that `status` shows (Iris only) | it must never let go | 23 to 28 N | expected_sim.cpp, simulated |
| C1. Highest volts on J2 pin 6 while the hand closes at 100 % speed | multimeter with peak hold, or a scope. Before you close the body, solder two thin wires to J2 pins 6 and 3 | 22 to 28 V | the motor gives power back while it brakes. electrical/olga_board/README.md has a calculated value. **Above 28 V: stop** |
| C2. The same when the fingers hit the Force Block at 100 mm/s and stop dead (Rail and Link) | `goto 100`, then `grip 30 100`, not more than 30 N | 22 to 28 V | nobody has calculated this one well |
| C2. The same when the fingers hit the round Force Block at 100 mm/s and stop dead (Iris only) | `goto 100`, then `grip 20 100`, not more than 20 N | 22 to 28 V | nobody has calculated this one well |
| C3. Ten full strokes at 100 % one after the other: metal of Q1 | thin temperature sensor taped on Q1 before the body is closed | 100 C or less | electrical/olga_board/README.md, step 7 |
| C4. Current through the brake in these strokes | register 2103 or `log 10` | 0 to 0.6 A | electrical/olga_board/README.md. 0 is normal as long as BRAKE_WATTS is 0 |
| C5. `silent 1000`, then `yes`, hand open at 100 mm: what the board says. 0 = LET GO, 1 = HELD, but WENT ON in the trial run, 2 = HELD | foam of 60 mm between the fingers, see step 5 | write it down (0, 1 or 2) | open question in software/firmware_ak/CONTROL.md. Here the board brakes again at once. If the cable really breaks and the motor lets go, the hand snaps shut with about 272 (Rail), 360 (Link) or 387 mm/s (Iris) |
| C6. Motor plate after 60 minutes standing open at the opening of B1, nothing gripped (Rail and Link) | sensors as in T17, on the same day | 60 C or less | this is what "for ever" must mean. Hotter: for_ever_Nm in motion.json is too high |
| C6. Motor plate after 60 minutes standing open at the opening of B1, with a soft block of 130 mm between the fingers, not gripped (Iris only) | sensors as in T17, on the same day | 60 C or less | as for the other hands. The block is there because the fingers snap shut if the motor driver stops, and after a long free way the blow comes close to what the printed arms can take |
| D1. Mass with hard fingers, board and cable end, without camera (Rail only) | kitchen scale | 1320 to 1480 g | CAD (table.py through cad_values.py), 1399 g |
| D2. Center of mass over the robot face, closed (Rail only) | hang it on a string from two points, see step 6 | 67 to 75 mm | CAD, 70.9 mm. The other two are 0.1 and 0.4 from the middle |
| D3. Fingertip above the robot face, closed (Rail only) | caliper or steel rule | 167 to 170 mm | CAD, 168.5 mm |
| D4. Fingertip height over the stroke, highest minus lowest (Rail only) | indicator | 0 to 0.2 mm | CAD, 0.0 mm |
| D1. Mass with hard fingers, board and cable end, without camera (Link only) | kitchen scale | 1210 to 1360 g | CAD (table.py through cad_values.py), 1286 g |
| D2. Center of mass over the robot face, closed (Link only) | hang it on a string from two points, see step 6 | 80 to 88 mm | CAD, 83.8 mm. The other two are 0 and 0.9 from the middle |
| D3. Fingertip above the robot face, closed (Link only) | caliper or steel rule | 229.3 to 232.3 mm | CAD, 230.8 mm |
| D4. Fingertip height over the stroke, highest minus lowest (Link only) | steel rule | 19.9 to 22.9 mm | CAD, 21.4 mm |
| D1. Mass with hard fingers, board and cable end, without camera (Iris only) | kitchen scale | 1410 to 1580 g | CAD (table.py through cad_values.py), 1495 g |
| D2. Center of mass over the robot face, closed (Iris only) | hang it on a string from two points, see step 6 | 71 to 79 mm | CAD, 74.7 mm. The other two are 0.2 and 0.2 from the middle |
| D3. Fingertip above the robot face, closed (Iris only) | caliper or steel rule | 168.6 to 171.6 mm | CAD, 170.1 mm |
| D4. Fingertip height over the stroke, highest minus lowest (Iris only) | indicator | 0 to 0.2 mm | CAD, 0.0 mm |
| D5. Gap between the pads at the foot when the tips just touch (Rail and Link) | feeler gauge | 0 to 0.3 mm | pads parallel within 0.3 degrees |
| D5. Closed: widest gap between two fingers, close to the arms (Iris only) | feeler gauge, all three pairs | 0 to 0.3 mm | fingers parallel within 0.3 degrees |
| D6. Largest opening (Rail and Link) | caliper between the pads | 138 to 142 mm |  |
| D6. Largest opening: gap between fingers 1 and 2 (Iris only) | inner jaws of the caliper, at half height of the fingers | 125.9 to 129.4 mm | a round part of 148 to 152 mm fits between the three fingers then. They are 17 mm thick |
<!-- end -->
