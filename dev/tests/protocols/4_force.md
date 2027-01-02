# 4. Force (T11, T12, T14, T16)

**Setup for this page:** the gripper hangs on the bench stand with the fingers down. The Force Block stands under it, screwed to a board. The kitchen scale stands on the same board, under the foot screw of the lever. The fingers push 20 mm above their tips. OLGA Link hangs lower than the other two: put a piece of plywood under each side of the stand.

| | On OLGA Rail and OLGA Link | On OLGA Iris |
|---|---|---|
| Between the fingers | Force Block alone: 40 mm. With Spacer 35: 75 mm. With Spacer 80: 120 mm | Force Block with Round Half 50: 50 mm. With Round Half 80: 80 mm |
| On the round nose of the lever | right pad | finger 1, on the arm opposite the robot cable |
| On the other side | left pad, on the wall | fingers 2 and 3, on the round half |
| Before you start | put a thin steel strip on each pad where it touches | turn the board until finger 1 meets the middle of the nose. 10 degrees off cost 1.5 % |

![Round Force Block between the fingers of OLGA Iris](../rigs/round_block_in_iris.png)

**All fingers must touch.** Lay two round pencils under the board, at right angles to the lever. Now the block rolls to the middle by itself, and every finger presses with the same force. Do not clamp it: the lever gives way more than the wall, so on a clamped board the finger at the lever would press about 10 % less than the others (calculated).

If one finger alone touches, it gets the whole force of the motor, and a printed finger or the foot of the gripper can break. So the first touch is always with 30 N or less, with OLGA Iris 20 N or less. **No hands between the fingers:** put strips, spacers and round halves on with the gripper open and a wooden block in, or with pliers.

- The lever turns 3 N of a finger into 1 N on the scale. `force in N = grams / 1000 x 9.81 x 3`. The script does this. A 5 kg scale is good up to 147 N.
- The lever is level when the scale plate is 39 mm above the table of the block. Put a board under the scale or under the block, then use the foot screw for the last millimeters. Set the scale to zero with the gripper open.
- **Check the ratio once:** put a string with a knot through the small hole in the lever head and out through the hole in the wall, without a spacer. Pull level with the luggage scale at 20 N (2.04 kg) and compare. The hole is 30 mm above the axle, not 40 mm like the pads, so here the ratio is 4, not 3: the kitchen scale should show 510 g. If it differs by more than 5 %, look for rubbing.
- The kitchen scale needs 2 to 3 seconds to settle. Some go to sleep: tap them.

## T11 Force against command

**Why:** the most important curve of a gripper. It shows if you get the force you ask for, and the smallest force that is possible.

**You need:** Force Block, kitchen scale 5 kg, thin steel strips. Optional: load cell 50 kg with an HX711 board instead of the scale.

**Steps**
1. Before the first line touch once with 20 N (OLGA Iris 10 N): `goto 60`, then `grip 20 30 40`. The last number is the width of the block, on OLGA Iris 50. Look if all fingers touch.
2. "from below": start from open. "from above": grip with 20 N more first, then go down to the force of the sheet without opening.
3. Wait 3 seconds, read the scale. Also write down the force the gripper shows.
4. Open to 60 mm between two readings, not further: there the motor may rest. If `status` shows a heat warning, wait until it is gone. A warm motor gives less force on purpose, and that would spoil the test.
5. Run `python analyse.py data/rail T11` (or link, iris). Then type `set scale` with 100 x measured / shown, before any other force test. The script works the number out from your sheet. `set` only works after `off`.

The sheet of OLGA Iris ends at 25 N. At 50 mm this hand gives no more, however much you ask for.

**Sheet:** `T11_force_against_command.csv`

<!-- values T11 -->
**Repeats:** 4 for each setting. If single readings scatter by 2 and a difference of 5 N matters, 4 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Measured force divided by commanded force, slope of the line |  | 1 +/-0.15 | 1 +/-0.15 | 1 +/-0.15 | outside 0.6 to 1.4 | From a text. software/firmware_ak/CONTROL.md: 9 to 13 % off if the torque constant is 11 % off |
| Scatter of the force, 2 x standard deviation | N | 4.9 +/-3.7 | 3.9 +/-2.9 | 2.8 +/-2.1 | Rail and Link above 15, Iris above 8 | Our guess. Rail: a good half of the friction between motor and pad, 8.2 N (expected_calc.py). Link: a good half of the friction between motor and pad, 6.5 N (expected_calc.py). Iris: a good half of the friction between motor and finger, 4.7 N (expected_calc.py). Stop: three times that, as for the Rail. 15 N would be more than half of what this hand gives |
| Force that comes out when 10 N are asked for | N | 10.5 +/-6 | 10.4 +/-4 | 10.3 +/-3 | Rail and Link above 40, Iris above 20 | Simulated. Rail and Link: expected_sim.cpp. Accepted: the friction between motor and pad. Iris: expected_sim.cpp. Accepted: the friction between motor and finger. Stop: twice what was asked, which is also the most for a first touch (SAFETY.md) |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| Most force when one finger alone touches. The firmware does not know this case | N | 30 | 30 | 20 | From a text. decision of the design (SAFETY.md) |
<!-- end -->

## T12 Force over the opening

**Why:** the springs pull harder when the gripper is open, and the arms of the Link change their angle. The software should correct both. Here you see if it does.

**You need:** as T11, plus Spacer 35 and Spacer 80, or Round Half 80 for OLGA Iris.

**Steps**
1. Hang the spacer of the sheet over the wall. Touch with 20 N, then always 50 N, from below. OLGA Iris: touch with 10 N, then always 20 N. Its fingers swing when it opens, so turn the board again after you have changed the round half.
2. Three readings, then change the spacer in the order of the sheet. Every width comes two times, so that a slow drift does not look like an effect of the opening.

**Sheet:** `T12_force_over_opening.csv`

<!-- values T12 -->
**Repeats:** 6 for each side of the comparison. If single readings scatter by 2 and a difference of 4 N matters, 6 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Largest difference of the force between the openings | % | 10 +/-8 | 10 +/-8 | 10 +/-8 | above 40 | Our guess. the firmware takes springs and leverage out by a table, 10 % tolerance of the springs is left |
<!-- end -->

## T14 Contact peak

**Why:** when the fingers hit a part, the moving mass pushes harder than the force you asked for. An egg cares about the peak, not about the force after it.

**You need:** load cell with HX711 set to 80 readings each second, in place of the kitchen scale. A kitchen scale is too slow. Without a load cell use the peak hold of a luggage scale and write that into the notes.

**Steps**
1. Ask for 10 N, drive onto the Force Block with the speed in the sheet, from 100 mm open. The firmware slows down by itself when it does not know the width of the part. So use `cobot-gripper bench`, which tells it a wrong width on purpose. Otherwise all three speeds give the same peak.
2. Highest reading of the first second: `peak_N`. Reading after 3 seconds: `settled_N`. Both as force of one finger, so **reading of the load cell in N times 3**.
3. The lever of the block itself has mass and makes the peak a little lower and longer. This is the same for all speeds.

**Sheet:** `T14_contact_peak.csv`

<!-- values T14 -->
**Repeats:** 6 for each setting. If single readings scatter by 2.5 and a difference of 4 N matters, 6 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Contact peak, 10 N asked, 25 mm/s | N | 10.4 +/-4 | 10.3 +/-4 | 10.2 +/-4 | above 40 | Simulated. expected_sim.cpp, hard block, mean of six touches |
| Contact peak, 10 N asked, 50 mm/s | N | 14 +/-5 | 12.4 +/-4 | 12.8 +/-5 | above 40 | Simulated. expected_sim.cpp, hard block, mean of six touches |
| Contact peak, 10 N asked, 100 mm/s | N | 24.4 +/-7 | 20.9 +/-6 | 24.5 +/-7 | Rail and Iris above 70, Link above 60 | Simulated. expected_sim.cpp, hard block, mean of six touches |
<!-- end -->

## T16 Is the part held after a power cut?

**Why:** the springs hold the part when the power goes. They give the same force, whatever the motor gave before. This must be true before the gripper carries something over a person's desk, and even then nobody stands under it.

**You need:** Force Block and scale, a box with foam, and a part to hold.
- OLGA Rail and OLGA Link: a smooth 1 kg part. A full 1 liter carton does it, write its width into the note.
- OLGA Iris: the printed 40 mm tube of T25, filled with screws until it weighs 0.2 kg, tape over the top. And a steel rod, 10 mm thick and 160 mm long, that is 0.1 kg.

**Steps**
1. Lines with "force block": grip with the force in the sheet, read the scale (`before_g`), pull the robot cable off the supply (the plug of the board is inside the body), read after 5 seconds (`after_g`) and after 10 minutes (`after_10min_g`).
2. It is right that a soft grip gets **stronger** without power: the springs take over. A soft part can be damaged by that. OLGA Iris has weaker springs than the other two, so there it happens only below about 10 N.
3. The sheet means the pulled cable. Do three tries more where the supply is switched off instead, and write that into the note.
4. Lines with "1 kg part": feet and hands away, grip at 25 N, lift 5 cm above the foam. The arm stands still. Pull the plug, wait 10 seconds. When an arm brakes hard in the same moment, the hand keeps less: [how heavy a part may be](../../../SAFETY.md#how-heavy-a-part-may-be). Write 0 = held, 1 = dropped.
5. OLGA Iris has two other kinds of lines. "0.2 kg part": grip the tube with 15 N. It must not move. "0.1 kg rod, 10 mm": grip the rod with 24 N. It may slip, but it must stay in the hand. Draw a line on the part level with the fingertips before you pull the plug, and write into `moved_mm` how far the line is below them afterwards. The reason: with a strong grip the motor bends the fingers more than the springs do. When it stops, the fingers let go for up to 16 ms, and a part falls 1.3 mm in that time (simulated). Ask for 15 N or less if the part must not move when the power goes.

**Sheet:** `T16_power_cut.csv`

<!-- values T16 -->
**Repeats:** 5 for each setting. If single readings scatter by 2.5 and a difference of 5 N matters, 5 are needed (80 % chance to see it). For the part that must not fall 30 tries: with no drop in 30 the true rate is below 10 % (95 % sure).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Force left on the part after a power cut, 15 N asked before, 40 mm part (OLGA Iris: 5 N, 50 mm) | N | 31 +/-10 | 34 +/-9 | 10 +/-4 | Rail below 15, Link below 16, Iris below 4.5 | Calculated. Rail: the springs give 31 N at 40 mm, friction can hold 7 N more or less, and springs may be 10 % off. Link: the springs give 34 N at 40 mm, friction can hold 5 N more or less, and springs may be 10 % off. Iris: the springs give 10 N at 50 mm, friction can hold 3 N more or less, and springs may be 10 % off. Stop: less than half of the springs is left |
| Force left on the part after a power cut, 70 N asked before, 40 mm part (OLGA Iris: 15 N, 50 mm) | N | 31 +/-10 | 34 +/-9 | 10 +/-4 | Rail below 15, Link below 16, Iris below 4.5 | Calculated. Rail: the springs give 31 N at 40 mm, friction can hold 7 N more or less, and springs may be 10 % off. Link: the springs give 34 N at 40 mm, friction can hold 5 N more or less, and springs may be 10 % off. Iris: as with the soft grip: the springs do not know how hard the motor has pressed |
| 1 kg part (OLGA Iris: 0.2 kg with 15 N, 0.1 kg with 24 N) dropped after a power cut, share of the tries | % | 0 +/-10 | 0 +/-10 | 0 +/-10 | above 10 | Calculated. Rail: 1 kg needs 12 N on each finger with a friction of 0.4, the springs give more than 21 N. Link: 1 kg needs 12 N on each finger with a friction of 0.4, the springs give more than 25 N. Iris: 0.2 kg needs 1.6 N on each finger with a friction of 0.4, the springs give more than 5 N |
| 0.2 kg part, 15 N asked: so far it moves down when the power goes (OLGA Iris only) | mm |  |  | 0 +/-0.5 | above 1 | Simulated. run with the real control code: after a grip of 15 N the force never goes below 5.8 N, and 1.6 N hold the part. Accepted: what can be read. Stop: 1 mm, docs/safety_details.md says that such a part does not move |
| 0.1 kg rod of 10 mm, 24 N asked: so far it slips down when the power goes (OLGA Iris only) | mm |  |  | 1.3 +/-1.3 | above 5 | Simulated. run with the real control code: from 20 N on the motor bends the fingers more than the springs do, so they let go for up to 16 ms when it stops. A part falls 1.3 mm in that time. Stop: after twice that time it has fallen 5 mm |
<!-- end -->
