# 1. Before power, motor alone, board alone (T01 to T05)

Read the safety part of the [README](../README.md) first. Do part A of T01, then T02, T03, T04, T05. **No springs are needed on this page, so nothing can snap shut.** Part B of T01 comes later, when the springs go into the gripper.

T04 comes before the first homing. Nobody knows yet how much one ampere of this motor really pushes, and all limits of the firmware are made with the number of its maker. This counts most for OLGA Iris: its teeth are printed, and a motor that pushes harder than that number says could break them.

## T01 Checks before the first power

**Why:** a wrong plug or a loose nut is found in ten minutes here. After the first power it can cost the motor.

**You need:** multimeter, bench supply with a current limit, luggage scale, caliper, thin rod, hex keys, phone for photos, safety glasses.

**Part A, before you build**
1. Open `T01_before_power.csv` and go down the list, power off, nothing plugged in.
2. Lines A2 to A4: the depth of these threads is not published, or not sure. Measure before you order or print the plates.
3. Line A6, robot port: the robot cable hangs on the robot, its other end is free, the gripper is not connected. Red probe on pin 5 (gray), black probe on pin 8 (red). On this cable **red is GND**. Count the pin numbers. If the meter shows minus 24 V, the plug is wired the wrong way.

**Part B, when the springs go in**
1. **OLGA Link: each spring sits in a cartridge with a lock.** These rules count for every spring, also for the single one in stage 1 of T06.
   - Glasses on. Never look along the spring, never carry it unlocked.
   - Lock it in a vise, as in step 12 of the [build guide](../../../mechanical/link/BUILD.md). The tube has an arrow between one line and two lines, the post has a single line. The place of this single line counts: over the **two lines** is LOCK, over the **one line** is WORK. Put the parts together with the single line two notches beyond the two lines, close the vise until the parts stop, and turn the post along the arrow to the two lines (LOCK). Leave the vise closed and put a long cable tie round both flanges, with 12 mm of slack in the loop. Only then open the vise slowly. Pull the tie tight before you take the spring out of the vise.
   - Unlock it only when it lies between its two arms, the tested board is plugged into the motor, the robot cable is connected to nothing, and the spring block holds the hand 78 mm open. The front shell is still off, else no screwdriver reaches the lower flange. Hold the lower flange and turn the upper one along the arrow, two notches, until its line stands over the **one line** (WORK). Put the front shell on. Pull the block out slowly by its handle, the hand should creep shut.
   - Taking a spring out goes the other way: block in, front shell off, turn the line of the post to the two lines, then as under "Change a spring" in [Service](../../../mechanical/link/DESIGN.md#service). The pictures are in the [build guide](../../../mechanical/link/BUILD.md).
2. **OLGA Rail:** pull every spring plug once with the force in line B1, on a screw and without a spring. A bad plug then breaks on the bench and not in the gripper. Do not pull the springs that hard, they would stay long. Glasses on.
3. **OLGA Iris:** three drills of 3 mm hold the springs while you build, as in step 8 of the [build guide](../../../mechanical/iris/BUILD.md). Line B1 asks if all three are out again.
4. Line B5 comes **before** any spring is in. With springs in, never move the fingers by hand from the inside.
5. Do lines B6 and B7 only after stage 1 of T06 has passed (OLGA Iris: after step 8e of its guide), with the board plugged to the motor and the robot cable not connected to anything. The fingers then creep shut if the string slips.
6. For B6 and B7 the gripper lies loose on the table. Tie one fingertip to a fixed hook, hang the luggage scale on the other one, pull the two apart slowly. The scale then shows the force of **one** finger. Do not bolt the gripper down for this: the scale would show twice as much. Hold the scale, never the finger. Let the fingers back slowly.
   OLGA Iris needs no hook: hold its body with one hand and pull one finger outward, with a loop of string close to the arm. The other two follow through the gear, so this one pull works against all three springs.
7. One "no" in the list means: do not switch on.

**Sheet:** `T01_before_power.csv`

<!-- values T01 -->
| Check | How | Good | Why this number |
|---|---|---|---|
| A1. Motor label says AK45-10 V3.0 KV75 and 24 V | read it, take a photo | yes |  |
| A2. Depth of the threaded holes in the outer ring of the motor | thin rod and caliper | 4.9 mm or more | the M2.5 x 8 go 4.75 mm in (calc.py). Shorter hole: do not order the Motor Plate yet |
| A3. Turns of an M2.5 screw in this hole, by hand, until it stops | count, one turn is 0.45 mm | 3.5 turns or more | only about 1.6 mm of thread in the maker model, we need all of it |
| A4. Depth of the M6 threads in the flange of your robot | thin rod and caliper | 7 mm or more | our screws go 6.3 mm in, a long one 6.9. The manuals give 8 for CR3, UR3e and UR5e, and only 6 for an older UR5 CB3: grind the screws to 9.0 there (mechanical/common/OLGA_SHARED.md) |
| A5. Supply voltage, nothing connected | multimeter | 23.5 to 24.5 V | more than 28 V is too much for the board |
| A6. Robot port: pin 5 (gray) to pin 8 (red), tool power on, gripper not connected | multimeter at the free wire ends of the robot cable, red probe on pin 5. **RED IS GND on this cable.** Count the pins, do not trust colors | 23 to 26.5 V | mechanical/common/OLGA_SHARED.md and electrical/olga_board/README.md |
| A7. Supply: current limit set to 0.1 A, checked with the leads touching | look | yes |  |
| B1. Every spring of the Link locked before it goes in: line of the post over the TWO lines, cable tie round both flanges (Link only) | look, safety glasses on. Never look along the spring | yes | each one pushes with 117 to 169 N |
| B2. Cable ties off, line of the post over the ONE line at each spring (WORK), gripper shut (Link only) | look, safety glasses on | yes | mechanical/link/BUILD.md, steps 12 and 13 |
| B1. Every spring plug pulled once with 80 N on a screw, **without a spring on it** (Rail only) | luggage scale, safety glasses on | yes | mechanical/rail/steps.json. Never pull the springs themselves that hard, they would stay long: thick 40 N at most, thin 22 N, both together 60 N |
| B2. Closed, both fingers stand the same distance from the body (Rail only) | steel rule | yes | one tooth wrong is 3 mm |
| B1. The three drills that held the sectors are out, nothing else stands in the small holes under the pivots (Iris only) | look from below | yes | mechanical/iris/BUILD.md, step 8d. A drill that is left in stops the hand |
| B2. Closed, all three fingertips touch each other (Iris only) | look | yes | mechanical/iris/BUILD.md: one tooth wrong puts a finger 6 to 7 mm off |
| B3. No loose screw, all nuts and screws marked with paint | hex key, by hand | yes |  |
| B4a. Finger screws M5 x 16 (Rail and Link) | torque key, or two fingers on the short leg | 0.45 to 0.55 N m | mechanical/common/FINGERS.md: more would press the plastic flat. Again after one day |
| B4a. The three M6 x 12 on top of the arms (Iris only) | torque key, or two fingers on the short leg | 0.45 to 0.55 N m | mechanical/iris/BUILD.md, step 8. More would press the plastic under the head flat (mechanical/iris/calc.py). Again after one day |
| B4b. The four side screws of the foot, each through its glued metal strip | torque key. Again after one day and after one week, the plastic gives way a little | 0.9 to 1.1 N m | mechanical/common/OLGA_SHARED.md |
| B5. Fingers move over the whole stroke without a hard spot | **before the springs go in**, power off, slowly by hand | yes | with springs in, an open hand can snap shut on your hand |
| B6. Pull that opens the fingers from closed, power off (Rail only) | gripper loose on the table. One fingertip tied to a fixed hook, luggage scale on the other one, pull apart slowly | 18 to 36 N | springs 22 N (15 % off is fine), friction about 7 N (motion.json) |
| B7. Pull that holds the fingers 140 mm open, power off (Rail only) | gripper loose on the table. One fingertip tied to a fixed hook, luggage scale on the other one, pull apart slowly | 38 to 72 N | springs 55 N (15 % off is fine), friction about 8 N (motion.json) |
| B6. Pull that opens the fingers from closed, power off (Link only) | gripper loose on the table. One fingertip tied to a fixed hook, luggage scale on the other one, pull apart slowly | 24 to 42 N | springs 29 N (15 % off is fine), friction about 5 N (motion.json) |
| B7. Pull that holds the fingers 135 mm open, power off (Link only) | gripper loose on the table. One fingertip tied to a fixed hook, luggage scale on the other one, pull apart slowly | 34 to 63 N | springs 48 N (15 % off is fine), friction about 6 N (motion.json) |
| B6. Pull on one finger that starts to open the closed hand, power off (Iris only) | the hand lies loose on the table. A loop of string round one finger, close to the arm, pull it outward slowly with the luggage scale | 21 to 37 N | mechanical/iris/BUILD.md, step 11a. All three springs and the friction sit behind this one finger: 3 x 7 N and more |
| B8. Pull on the robot cable once | luggage scale, 5 seconds. The plug on the board must not move | 48 to 52 N | mechanical/common/OLGA_SHARED.md: the margin is thin |
<!-- end -->

## T02 Motor alone

**Why:** the software and the brake are made for this motor from its manual. Here you find out if the real motor does the same. **Part A answers the most important open question of the whole design in one minute, without power and without danger.**

**The question:** when the power is gone, the springs turn the motor, and the motor works like a bicycle dynamo. The brake on the board can only work if this power comes out of the motor's own 24 V plug. Nobody has tested that.

**You need for part A:** the motor and a multimeter. Hold the motor in your hand. The printed [Torque Lever](../README.md#printed-helpers-rigs) makes it easier to turn, and line A4 needs it. **Do part A on the day the motor arrives, before you order any metal.**

**You need for part B:** also the motor plate with the motor screwed on, a vise that holds the plate, a kitchen scale, the setup adapter of the motor (RUBIK LINK) with the maker's PC tool, and a 24 V supply with the limit at 1 A. Lines B1 to B4 also work with the motor lying on the table.

**Part A, nothing plugged in**
1. Multimeter on 20 V DC, probes on the two big contacts of the motor plug. Do not let the probes touch each other or a CAN pin.
2. Turn the disc of the motor as evenly as you can, about one turn in a second, and read the highest steady value.
3. Write down which contact is plus. **This is also the answer to the question which contact is +24 V**, because the parts inside let current out in one direction only. Turn the other way: the same contact must stay plus.
4. If the meter stays at 0 V: stop here. Do not put springs in. Ask the maker, and tell the person who designed the board.

**Part B, with the PC tool**
1. Plug in the adapter and the supply as [Motor settings](../../../software/firmware_ak/README.md#a-motor-settings) shows. Plus of the supply goes to the contact that was plus in part A. Start with the 1 A limit.
2. Set the limits of lines B1 to B3 first. The current limit of the motor is the last thing that protects the gears if the software makes a mistake. OLGA Iris has a lower one than the other two hands, and a speed limit. A motor that moves to another hand needs the limits of that hand.
3. Turn the lever by hand and compare the angle with a set square. Plus or minus does not matter here, the board learns that later.
4. Rest the nose of the lever on the scale **before** you give any torque command. A free lever at 0.5 N m turns fast. Hand and face away from its circle.
5. Data wire test (B9, B10): let the motor push 0.5 N m on the scale, film the scale, pull the two CAN wires off the adapter. The motor has only one plug for power and data, so do not pull that one: the 24 V must stay on.
6. Go down the rest of the list. In line B8b (OLGA Iris only) the lever turns free, once in a second or faster: nothing within its reach, hands and face away.

**Danger:** plus and minus swapped kills the motor. A free lever hits fingers. The motor gets warm at more than 1 N m.

**Sheet:** `T02_motor_alone.csv`

<!-- values T02 -->
| Check | How | Good | Why this number |
|---|---|---|---|
| A1. **Nothing connected.** Turn the output by hand, one turn in a second: volts on the two big contacts of the motor plug | multimeter, DC. The most important minute of this whole plan | 2.6 to 13.2 V | calculated 6.6 V. **0 V means: a dead motor does not feed its own plug, so the brake of the board cannot work.** Then stop and do not fit springs |
| A2. Which contact was plus? 1 = the one far from the two CAN pins, 2 = the one next to them | the red probe is on plus when the meter shows no minus. Mark it with paint | write it down (1 or 2) | the manual of the maker shows 1, with a red wire, for two bigger boards of this series. Plus and minus swapped kills the motor, so measure it |
| A3. Turned the other way round, the same contact is plus | as A1 | yes | the driver works as a rectifier. If the sign changes, ask the maker before you go on |
| A4. Torque that turns the output, no power | lever and kitchen scale, 1 N m = 1020 g at 100 mm | 0 to 0.25 N m | maker 0.1 |
| A5. Ohms between the two CAN pins of the motor | multimeter, no power | write it down (ohm) | open or 120: shunt on JP3. About 60: no shunt (electrical/olga_board/README.md) |
| A6. Answer of CubeMars: allowed side load on the output | write to the maker | write it down (N) | we need 84 N (Link) in normal work, and 215 N (Rail) when one finger takes the whole motor |
| B1. Phase current limit in the PC tool (Rail and Link) | set it, switch off and on, read it back | 2.2 to 2.3 A | software/firmware_ak/README.md: second limit for gears and cam |
| B1. Phase current limit in the PC tool (Iris only) | set it, switch off and on, read it back | 1.3 to 1.4 A | software/firmware_ak/README.md: second limit for the printed teeth, 1.4 A are 1.58 N m |
| B2. Bus current limit in the PC tool | the same | 1.4 to 1.5 A | software/firmware_ak/README.md |
| B2b. Motor ERPM limit in the PC tool: Min -8400, Max 8400 (Iris only) | the same | yes | the tool counts electrical turns. 8400 is 60 rpm at the disc, 60 would be 0.43 rpm |
| B3. Messages of the motor each second | PC tool: set 500, read back | 480 to 520 Hz | software/firmware_ak/README.md |
| B4. CAN id of the motor | PC tool. The board finds it alone | write it down (id) |  |
| B5. 90 degrees by hand shows this angle, leave a minus out | set square on the lever | 88 to 92 deg | plus or minus does not matter here, the board learns it in T05 G6 |
| B6. Angle before minus angle after 24 V off and on | note both | -0.3 to 0.3 deg | the firmware relies on it within one turn |
| B7. The same, but turned by 180 degrees while it was off: angle seen | turn by hand | 178 to 182 deg | the firmware knows a parked hand by it |
| B8. Send 12.0 rad and read the angle back | PC tool, MIT mode, lever free, hands away | 11.9 to 12.1 rad | 12.56 or 12.5 for the full range: open question in software/firmware_ak/CONTROL.md |
| B8b. Does the speed limit work in this mode? Send 10 rad/s with kp 0, kd 1 and torque 0: turns of the lever in 10 s (Iris only) | PC tool, MIT mode, lever free, hands and face away. Film it | 9 to 11 turns | B2b should hold it at 60 rpm, 10 turns. About 16 turns: the limit does nothing in the mode that the hand uses. Then no springs go in, ask the person who looks after the firmware |
| B9. Data wires (CAN) pulled while the motor pushes 0.5 N m on the scale: 0 = lets go, 1 = keeps pushing, 2 = brakes | film the scale. Decides if a part survives a broken cable | write it down (0, 1 or 2) | open question in software/firmware_ak/CONTROL.md |
| B10. Time from pulling the data wires until the motor reacts | from the film | 0 to 300 ms | timeout set to about 100 ms |
| B11. A motor fault can be cleared without switching off: 1 = yes, 0 = no | cause one with a very low current limit, then set the limit back | write it down (0 or 1) | open question in software/firmware_ak/CONTROL.md |
<!-- end -->

## T03 Noise of the current and speed signal

**Why:** the gripper feels a part only by the motor current and speed. If the signals shake too much, it "feels" parts that are not there.

**You need:** motor or gripper, a computer with USB. Easiest after part A of T07: "holding" and "moving" need a gripper that has done its homing.

**Steps**
1. Bring the gripper into the state of the sheet, nothing between the fingers. Still, motor off: `off`, with the hand closed. Still, holding: `on`, `goto 60 20`, wait until it stands. Moving: `goto 10 20`, wait, then `goto 100 10`. That takes about 4.5 seconds, hands away.
2. Type `log 10`. The board now writes 100 lines each second. After 3 seconds type `log 0`. For "moving" all 3 seconds must lie inside the move. Do not stay at 100 mm: `goto 60 20`.
3. Copy the lines, with the first one that begins with `ms,state`, into a text file next to the sheet, for example `noise_1.csv`. Write its name into `log_file`. The script works out the scatter and leaves out lines that are no data. Or write the standard deviation in yourself.

**Sheet:** `T03_signal_noise.csv`

<!-- values T03 -->
**Repeats:** 5 for each setting. If single readings scatter by 0.15 and a difference of 0.3 of the value matters, 5 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Noise of the motor current signal, standard deviation | A | not known | not known | not known | above 0.05 | From a text. not known. software/firmware_ak/CONTROL.md: works up to 0.05 A, false stops at twice that |
| Noise of the motor speed signal, standard deviation | rad/s | not known | not known | not known | above 0.02 | From a text. not known. software/firmware_ak/CONTROL.md: works up to 0.02 rad/s, false stops at twice that |
<!-- end -->

## T04 Torque of the motor against its current

**Why:** the force of the gripper is calculated from the motor current. This test gives the real number, and the friction inside the motor. It also shows if the motor takes the torque of a command in N m, as its manual says, or in ampere.

**You need:** motor in the vise, Torque Lever, kitchen scale 5 kg, multimeter in the 24 V line.

**Steps**
1. Lever level, nose resting on the scale, 100 mm from the motor axis. Set the scale to zero with the motor off.
2. Send the torque with the PC tool of the maker, in MIT mode, with position, speed, kp and kd at 0. The board talks to the motor in the same way. For "up", start at zero torque and go up to the value in the sheet. For "down", go 0.4 N m above the value first, then come down. The difference between the two is the friction.
3. Wait 3 seconds, read scale, motor current and supply current.
4. Not longer than 20 seconds at 2 N m, then 1 minute pause. The sheet of OLGA Iris ends at 1.5 N m, because its motor is limited to 1.58.
5. Run `python analyse.py data/rail` (or link, iris). If one of the two lines about ampere is not `as calculated`, the program gives you two numbers, `torquePerAmp` and `fieldPerNm`. They belong into the line `AK45_10` of `software/firmware_ak/lib/ak45_can/src/ak45_can.h`: `torquePerAmp` in the place of the 1.1286, `fieldPerNm` behind the last number. Then upload the firmware again, before the first homing.

**Sheet:** `T04_motor_torque.csv`

<!-- values T04 -->
**Repeats:** 4 for each setting. If single readings scatter by 0.02 and a difference of 0.05 N m matters, 4 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Torque of the motor for each ampere of motor current | N m/A | 1.1286 +/-0.15 | 1.1286 +/-0.15 | 1.1286 +/-0.15 | outside 0.8 to 1.5 | From the maker or published tests. the CAN table of the maker says 1.1286, his product page 1.27 |
| Motor current for each N m that was commanded | A/(N m) | 0.905 +/-0.035 | 0.905 +/-0.035 | 0.905 +/-0.035 | outside 0.63 to 1.18 | From the maker or published tests. 1 / 1.1286 = 0.89 if the motor counts its torque in N m, as its manual says. About 1.00: it counts in ampere. About 0.79: its driver works with 1.27 |
| Friction inside the motor | N m | 0.1 +/-0.05 | 0.1 +/-0.05 | 0.1 +/-0.05 | above 0.25 | From the maker or published tests. back-drive torque on the product page |
| Current from the 24 V supply at 1 N m, standing still | A | 0.153 +/-0.05 | 0.153 +/-0.05 | 0.153 +/-0.05 | above 0.35 | Calculated. winding loss from the motor constant + 1.5 W (mechanical/common/hand_calc.py). 1.5 times as much if the maker counts the winding for each phase |
<!-- end -->

## T05 Board on the bench

**Why:** a mistake on the board shows here with a tenth of an ampere, and not later with a broken motor. The steps follow the [board page](../../../electrical/olga_board/README.md#first-power-on-step-by-step), which has the pictures and the pin numbers. Keep it open.

**You need:** board, bench supply, multimeter, USB cable with its 5 V wire cut, USB to RS485 adapter. **Never plug in a normal USB cable while the robot cable is in: the board would push current into the computer.**

**Steps**
1. **A, no power.** The three small modules (XIAO, U2, U4) are out. Measure the ohms.
2. **B, the plug of the robot cable alone,** not in the board yet. First without power: beep from pin 1 of this plug to pin 5 (gray) of the round plug. No beep means that the thermal fuse in the lead is open.
3. **C, first power,** modules still out, 24 V with a limit of 0.1 A. If the supply goes into its limit, switch off and look for the short. Q1 must stay cold.
4. **D, modules one after the other.** Switch off and wait 10 seconds before each one.
5. **E, brake without a motor.** Robot plug out, motor plug out. Plus of the supply on J2 pin 6, minus on J2 pin 3, limit 0.3 A. Turn the voltage up from 0, not above 8 V. The transistor Q1 must switch on by itself. It gets warm, about 1 W, so only a few seconds.
6. **F, robot connection.** Adapter A to pin 1 (white), B to pin 2 (brown), GND to pin 8 (red). In `dev/tests`: `python count_answers.py COM5` asks 1000 times and counts what got lost. `COM5` is your adapter, `cobot-gripper ports` lists them. Once wired like a CR3, once like a newer UR (A and B swapped).
7. **G, motor on the board, no springs.** Measure the free end of the motor lead before you plug it into the motor. Then switch off, wait 10 seconds, and only then plug it in.
   **G6:** type `direction`. Then turn the metal disc of the motor clockwise by hand, about a quarter turn, as you look at its face. You have 30 seconds. It is the same turn for all three hands, and the motor gets no command in this step. The board answers `ok, stored: clockwise, the angle of this motor grows`, or `falls`, both are right. Do the same once more. Now the answer must begin with `ok, the same as before`. If it does not, one of the two turns went the wrong way round: do it again. Without this step the board refuses `trial` and `home`.
8. **G2 is the second half of the test from T02.** The motor hangs on the board, the robot plug is out. Turn the output by hand, once slowly, once fast. Turned slowly it is easy. Turned fast it must feel clearly heavier, as if in thick oil. That is the brake.

**If G2 does not feel heavier, do not put springs into the gripper.**

**What gets hot:** Q1 in part E. If Q1 is broken, the resistor R11 gets very hot and the board goes dark. Then switch off, do not touch.

**Once, away from the board: open a thermal fuse on purpose.** You need a spare fuse (E105), a second resistor R11 (E33) and polyimide tape (E95). Glasses on, window open, work on a ceramic tile. Bind the fuse onto the resistor as the [board page](../../../electrical/olga_board/README.md#the-thermal-fuse-in-the-robot-lead) shows. Connect both in series to the bench supply, 24 V with a limit of 2 A. The fuse must open and stay open when it is cold. Write down the time. Not open after 2 minutes: switch off, the test has failed. Let everything cool for 10 minutes before you touch it.

**Sheet:** `T05_board_on_bench.csv`

<!-- values T05 -->
| Check | How | Good | Why this number |
|---|---|---|---|
| A1. J1 pin 1 (24V) to GND | no power, XIAO, U2 and U4 out, ohms | 3 to 6 kohm | electrical/olga_board/README.md, step 1 |
| A2. J2 pin 6 (24V) to GND, when it has stopped climbing | ohms | 1 kohm or more | step 1 |
| A3. U1 socket 5V to GND, and 3V3 to GND, the smaller one | ohms | 1 kohm or more | step 1 |
| A4. No beep: 3V3 to J2 pin 6, every pad of J3 to J2 pin 6, neighbor pins of U1, U2, U4 (only U4 pins 2 and 3 may beep) | beeper | yes | step 1 |
| A5. U1 socket D0 to GND, and D2 to GND | ohms | 9 to 11 kohm | step 1 |
| A6. U1 socket D1 to GND | ohms | 430 to 500 ohm | step 1 |
| A7. U1 socket D4 to 3V3, and D5 to 3V3 | ohms | 4.4 to 5 kohm | step 1 |
| A8. J2 pin 1 to pin 2 with a shunt on JP3 | ohms | 114 to 126 ohm | step 1 |
| A9. Q1 middle leg to GND, leads of the meter taken off | ohms | 0.8 to 1.5 ohm | step 1, R11 (1 ohm) |
| B1. Free plug of the robot cable: pin 1 to pin 2 | multimeter, red probe on pin 1 | 23 to 26.5 V | step 2. More than 28 V is too much |
| B2. Free plug: pin 3 to pin 2, and pin 4 to pin 2 | multimeter | 0 to 5 V | step 2. Never 24 V |
| C1. Supply minus J2 pin 6, bench supply 24 V, limit 0.1 A | multimeter | 0.1 to 0.4 V | step 3, modules still out |
| C2. U3 pin 3 | multimeter | 4.9 to 5.1 V | step 3 |
| C3. U1 socket 5V | multimeter | 4.6 to 5 V | step 3 |
| C4. U1 socket D1 | multimeter | 2 to 2.4 V | step 3, a divider by 11 |
| C5. U1 socket D0 (current of the brake) | multimeter | 0 to 0.02 V | step 3. More, and the supply in its limit: Q1 is broken or turned round |
| C6. Reversed supply, 0.1 A limit, modules out: current | swap plus and minus at J1 for a moment | 0 to 0.01 A | diode D1 blocks |
| D1. XIAO in: 3V3 | switch off and wait 10 s before every module | 3.2 to 3.4 V | step 4 |
| D2. U4 in: its pin 3 | multimeter | 0 to 0.4 V | step 4 |
| D3. U2 in, shunt on JP3: J2 pin 1 and pin 2 | multimeter | 2.1 to 2.9 V | step 4 |
| D4. Current of the finished board at 24 V, no motor | bench supply | 0.01 to 0.1 A | the 0.1 A limit of step 3 must be enough |
| D5. `status` says, with the supply at 18 V | multimeter on the plug. USB cable with its 5 V wire cut | 17.5 to 18.5 V | the firmware stops pushing below 18 V |
| D5. `status` says, with the supply at 20 V | multimeter on the plug. USB cable with its 5 V wire cut | 19.5 to 20.5 V | the firmware stops pushing below 18 V |
| D5. `status` says, with the supply at 22 V | multimeter on the plug. USB cable with its 5 V wire cut | 21.5 to 22.5 V | the firmware stops pushing below 18 V |
| D5. `status` says, with the supply at 24 V | multimeter on the plug. USB cable with its 5 V wire cut | 23.5 to 24.5 V | the firmware stops pushing below 18 V |
| D5. `status` says, with the supply at 26 V | multimeter on the plug. USB cable with its 5 V wire cut | 25.5 to 26.5 V | the firmware stops pushing below 18 V |
| E1. **Brake without a motor.** Robot plug out, motor out. Supply 0.3 A limit, plus to J2 pin 6, minus to J2 pin 3, turn up from 0: it goes into its limit at | a few seconds. Never above 8 V | 2 to 5 V | step 5. No current up to 8 V: the brake does not work, check Q1, R9, Z1 |
| E2. D0 at the same time | multimeter | 0.24 to 0.36 V | step 5, 1 V for each ampere |
| F1. Modbus over a CR3 cable (A on pin 1), JP1 on 1-2 and 3-4: lost answers of 1000 | `python count_answers.py COM5` | 0 to 1 lost |  |
| F2. Modbus over a cable of a newer UR (A and B swapped), JP1 on 1-3 and 2-4: lost answers of 1000 | `python count_answers.py COM5` | 0 to 1 lost | electrical/olga_board/README.md |
| F3. 24 V switched off and on 20 times: board starts again | count | 20 of 20 |  |
| G1. **Motor lead.** Only its board end is in J2: plus of the free end is the contact that was plus in T02 A2 | multimeter | yes | step 6. Swapped wires kill the motor |
| G2. **Motor in, robot plug out, no power.** Turn the output by hand, one turn in a second: volts on J2 pin 6 | multimeter. The output must feel much heavier than without the board | 2.2 to 5.1 V | calculated 2.8 to 4.6 V instead of 6.6: the brake works on a real motor, and nothing can snap shut here |
| G3. 24 V on, 0.5 A limit, `listen`: messages each second | nothing may move | 480 to 520 1/s | software/firmware_ak/README.md |
| G4. The same while the board sends commands | `status`: a message every 2.0 ms. Here: 1000 / that time | 480 to 520 1/s | open question in software/firmware_ak/CONTROL.md |
| G5. Time from 24 V on to the first message of the motor | type `listen` as soon as the serial monitor is back, stopwatch. Five times, the longest | 0 to 3 s | the firmware does not wait longer |
| G6. `direction` twice, each time a quarter turn **clockwise**, as you look at the turning face | console | yes | the second answer begins with `ok, the same as before`. Without this step the board refuses `trial` and `home` |
| G7. `status`: current through the brake at rest | `status` | 0 to 0.02 A | more: switch the 24 V off at once |
| G8. `listen` says `fine`, also after 24 V off and on | if it says `coarse`: type `motor setup`, answer `yes` twice | yes | software/firmware_ak/README.md, part 2, B4 |
<!-- end -->
