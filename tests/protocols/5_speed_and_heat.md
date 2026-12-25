# 5. Speed, heat, false contacts (T13, T17, T18)

## T13 Speed and time

**Why:** the time for one stroke goes into every pick. It also shows if the 24 V of the robot port is strong enough.

**You need:** phone with slow motion video, multimeter with peak hold in the 24 V line (or the log of the board).

**Safety:** 100 % speed is quick. Start with 25 %. No hands near the fingers, glasses on. Set the current limit of the supply to 1.5 A. The gripper itself stays at 1 A or less, because the plug of the CR3 is made for 1 A and the maker publishes no limit for the port. Do T06 first. Not more than ten fast strokes in a row: each one warms the brake transistor Q1.

**Steps**
1. Film the fingers from the front. Send the full stroke, 0 to 140 mm, with the speed in the sheet.
2. Time = pictures from the first to the last movement / 240.
3. Write down the highest supply current.

**Sheet:** `T13_speed.csv`

<!-- values T13 -->
**Repeats:** 4 for each setting. If single readings scatter by 0.03 and a difference of 0.1 s matters, 3 are needed (80 % chance to see it).

| Expected, nothing is measured yet | Unit | Rail | Link | Stop, something is wrong | Where from |
|---|---|---|---|---|---|
| Full stroke, opening | s | 0.68 +/-0.19 | 0.63 +/-0.18 | Rail above 1.7, Link above 1.6 | Simulated. expected_sim.cpp, 1 A limit, BRAKE_WATTS 0 |
| Full stroke, closing | s | 1.4 +/-0.32 | 1.1 +/-0.27 | Rail above 3.4, Link above 2.7 | Simulated. expected_sim.cpp, 1 A limit, BRAKE_WATTS 0 |
| Highest supply current in a full stroke | A | 0.88 +/-0.15 | 0.94 +/-0.15 | above 1.3 | Simulated. expected_sim.cpp. The firmware keeps it at 1 A or less for the CR3 |

| Good to know before you start | Unit | Rail | Link | Where from |
|---|---|---|---|---|
| Closing once T06 has passed and BRAKE_WATTS is 1 | s | 1.1 | 0.92 | Simulated. expected_sim.cpp |
| Opening / closing at 25 and 50 % speed | s | 2.3 / 2.2, 1.2 / 1.4 | 2.3 / 2.4, 1.2 / 1.3 | Simulated. expected_sim.cpp |
<!-- end -->

## T17 Heat and supply current while holding

**Why:** the motor makes heat all the time while it holds. PET-CF gets soft when it is hot. The calculated value is a rough estimate, so this test matters.

**You need:** four cheap digital thermometers with a wire sensor (DS18B20 or a multimeter with K type), tape, multimeter in the 24 V line, Force Block (40 mm).

**Steps**
1. Tape sensors on the motor, on the part it is screwed to (`motor_plate_C`) and on the printed housing next to the motor. The motor sits inside the body, so tape them on before you close it and lead the wires out. `driver_C` is what the gripper itself reports. One more hangs free in the room, away from the gripper.
2. Grip the Force Block with 50 N. Read every 5 minutes for 90 minutes. Do not use a fan, keep doors closed.
3. Write into the note when `status` shows a heat warning. At 50 N there should be none.
4. If the motor is 35 K warmer than the room, switch off and look for the reason.
5. The gripper bolted to a robot gets cooler than on a wooden stand. Do it again on the robot later.

**Sheet:** `T17_heat.csv`. Here the order is not random, because time is what you look at.

<!-- values T17 -->
| Expected, nothing is measured yet | Unit | Rail | Link | Stop, something is wrong | Where from |
|---|---|---|---|---|---|
| Supply current while holding 50 N | A | 0.15 +/-0.05 | 0.15 +/-0.05 | above 0.6 | Simulated. expected_sim.cpp, 3 W for all electronics (assumed) |
| Motor warmer than the room in the end, 50 N, on the bench | K | 14 +/-7 | 13 +/-6 | above 35 | Calculated. Rail: heat model of the gripper: 1.05 N m end at 60 C, 50 N on 40 mm take 0.47 N m. Stop: 60 C at the plastic in a room of 25 C. Link: heat model of the gripper: 1.25 N m end at 60 C, 50 N on 40 mm take 0.58 N m. Stop: 60 C at the plastic in a room of 25 C |
| Hottest printed part | C | 39 +/-7 | 38 +/-6 | above 60 | Calculated. room 25 C + the line above. Stop: limit of motion.json |

| Good to know before you start | Unit | Rail | Link | Where from |
|---|---|---|---|---|
| Force that may stay for ever on a 40 mm part, each finger | N | 73 | 69 | Calculated. for_ever_Nm in motion.json |
| May stand open for ever up to | mm | 90 | 60, or parked | Calculated. motion.json |
<!-- end -->

## T18 False contacts

**Why:** the gripper stops when it feels a part. Friction and noise can feel like a part too.

**You need:** nothing but the gripper and the host tool. Nothing between the fingers.

**Steps**
1. 25 strokes for each line of the sheet. Closing: to 5 mm, not fully closed. Opening: to 135 mm.
2. Count how often it says "part found" or stops too early.
3. Pause at 60 mm between two lines of the sheet, two minutes. The motor may not stand far open for ever.
4. Do it once more after the wear test. Friction changes.

**Sheet:** `T18_false_contacts.csv`

<!-- values T18 -->
**Repeats:** 300 strokes in all. With no failure in 300 the true rate is below 1 % (95 % sure). With 50 it would only be below 6 %.

| Expected, nothing is measured yet | Unit | Rail | Link | Stop, something is wrong | Where from |
|---|---|---|---|---|---|
| Strokes that stop although nothing is there | % | 0 +/-1 | 0 +/-1 | above 2 | From a text. software/firmware_ak/CONTROL.md: none in the simulation as long as the noise stays below the limits of T03 |
<!-- end -->
