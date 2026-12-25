# 4. Force (T11, T12, T14, T16)

**Setup for this page:** the gripper hangs on the bench stand with the fingers down. The Force Block stands under it, screwed to a board. The pads push 20 mm above the fingertips: right pad on the round nose, left pad on the wall. The foot screw of the lever stands on the kitchen scale. Put a thin steel strip on each pad where it touches.

**Both fingers must touch.** Leave the board with the Force Block loose on the table until the first soft grip (20 N) has pushed it to the middle, then clamp it. If one finger alone touches, it gets the whole force of the motor, and a printed finger or the foot of the gripper can break. So the first touch is always with 30 N or less. **No hands between the pads:** put strips and spacers on with the gripper open and a wooden block in, or with pliers.


- The lever turns 3 N of the pads into 1 N on the scale. `force in N = grams / 1000 x 9.81 x 3`. The script does this. A 5 kg scale is good up to 147 N.
- The lever is level when the scale plate is 39 mm above the table of the block. Put a board under the scale or under the block, then use the foot screw for the last millimetres. Set the scale to zero with the gripper open.
- **Check the ratio once:** put a string with a knot through the small hole in the lever head and out through the hole in the wall, without a spacer. Pull level with the luggage scale at 20 N (2.04 kg) and compare. The hole is 30 mm above the axle, not 40 mm like the pads, so here the ratio is 4, not 3: the kitchen scale should show 510 g. If it differs by more than 5 %, look for rubbing.
- The kitchen scale needs 2 to 3 seconds to settle. Some go to sleep: tap them.

## T11 Force against command

**Why:** the most important curve of a gripper. It shows if you get the force you ask for, and the smallest force that is possible.

**You need:** Force Block, kitchen scale 5 kg, thin steel strips. Optional: load cell 50 kg with an HX711 board instead of the scale.

**Steps**
1. Close 10 mm before the block. Touch with 20 N first, look if both pads touch, then grip with the force in the sheet.
2. "from below": start from open. "from above": grip with 20 N more first, then go down to the force of the sheet without opening.
3. Wait 3 seconds, read the scale. Also write down the force the gripper shows.
4. Open to 60 mm between two readings, not further: there the motor may rest. If `status` shows a heat warning, wait until it is gone. A warm motor gives less force on purpose, and that would spoil the test.

**Sheet:** `T11_force_against_command.csv`

<!-- values T11 -->
**Repeats:** 4 for each setting. If single readings scatter by 2 and a difference of 5 N matters, 4 are needed (80 % chance to see it).

| Expected, nothing is measured yet | Unit | Rail | Link | Stop, something is wrong | Where from |
|---|---|---|---|---|---|
| Measured force divided by commanded force, slope of the line |  | 1 +/-0.15 | 1 +/-0.15 | outside 0.6 to 1.4 | From a text. software/firmware_ak/CONTROL.md: 9 to 13 % off if the torque constant is 11 % off |
| Scatter of the force, 2 x standard deviation | N | 4.9 +/-3.7 | 3.9 +/-2.9 | above 15 | Our guess. Rail: a good half of the friction between motor and pad, 8.2 N (expected_calc.py). Link: a good half of the friction between motor and pad, 6.5 N (expected_calc.py) |
| Force that comes out when 10 N are asked for | N | 10.5 +/-6 | 10.4 +/-4 | above 40 | Simulated. expected_sim.cpp. Accepted: the friction between motor and pad |

| Good to know before you start | Unit | Rail | Link | Where from |
|---|---|---|---|---|
| Most force when one finger alone touches. The firmware does not know this case | N | 30 | 30 | From a text. decision of the design (mechanical/link/TALK.md) |
<!-- end -->

## T12 Force over the opening

**Why:** the springs pull harder when the gripper is open, and the arms of the Link change their angle. The software should correct both. Here you see if it does.

**You need:** as T11, plus Spacer 35 and Spacer 80. The block alone is 40 mm wide, with a spacer 75 or 120 mm.

**Steps**
1. Hang the spacer of the sheet over the wall. Touch with 20 N, then always 50 N, from below.
2. Three readings, then change the spacer in the order of the sheet. Every width comes two times, so that a slow drift does not look like an effect of the opening.

**Sheet:** `T12_force_over_opening.csv`

<!-- values T12 -->
**Repeats:** 6 for each side of the comparison. If single readings scatter by 2 and a difference of 4 N matters, 6 are needed (80 % chance to see it).

| Expected, nothing is measured yet | Unit | Rail | Link | Stop, something is wrong | Where from |
|---|---|---|---|---|---|
| Largest difference of the force between the openings | % | 10 +/-8 | 10 +/-8 | above 40 | Our guess. the firmware takes springs and leverage out by a table, 10 % tolerance of the springs is left |
<!-- end -->

## T14 Contact peak

**Why:** when the fingers hit a part, the moving mass pushes harder than the force you asked for. An egg cares about the peak, not about the force after it.

**You need:** load cell with HX711 set to 80 readings each second, in place of the kitchen scale. A kitchen scale is too slow. Without a load cell use the peak hold of a luggage scale and write that into the notes.

**Steps**
1. Ask for 10 N, drive onto the Force Block with the speed in the sheet, from 60 mm further open. The firmware slows down by itself when it does not know the width of the part. So use `cobot-gripper bench`, which tells it a wrong width on purpose. Otherwise all three speeds give the same peak.
2. Highest reading of the first second: `peak_N`. Reading after 3 seconds: `settled_N`. Both as force between the pads, so **reading of the load cell in N times 3**.
3. The lever of the block itself has mass and makes the peak a little lower and longer. This is the same for all speeds.

**Sheet:** `T14_contact_peak.csv`

<!-- values T14 -->
**Repeats:** 6 for each setting. If single readings scatter by 2.5 and a difference of 4 N matters, 6 are needed (80 % chance to see it).

| Expected, nothing is measured yet | Unit | Rail | Link | Stop, something is wrong | Where from |
|---|---|---|---|---|---|
| Contact peak, 10 N asked, 25 mm/s | N | 10.4 +/-4 | 10.3 +/-4 | above 40 | Simulated. expected_sim.cpp, hard block, mean of six touches |
| Contact peak, 10 N asked, 50 mm/s | N | 14 +/-5 | 12.4 +/-4 | above 40 | Simulated. expected_sim.cpp, hard block, mean of six touches |
| Contact peak, 10 N asked, 100 mm/s | N | 24.4 +/-7 | 20.9 +/-6 | Rail above 70, Link above 60 | Simulated. expected_sim.cpp, hard block, mean of six touches |
<!-- end -->

## T16 Is the part held after a power cut?

**Why:** the springs hold the part when the power goes. They give the same force, whatever the motor gave before. This must be true before the gripper carries something over a person's desk, and even then nobody stands under it.

**You need:** Force Block and scale, later a smooth 1 kg part (a full 1 litre carton does it, write its width into the note), a box with foam under it.

**Steps**
1. Lines with "force block": grip with the force in the sheet, read the scale (`before_g`), pull the robot cable off the supply (the plug of the board is inside the body), read after 5 seconds (`after_g`) and after 10 minutes (`after_10min_g`).
2. It is right that a soft grip gets **stronger** without power: the springs take over. A soft part can be damaged by that.
3. The sheet means the pulled cable. Do three tries more where the supply is switched off instead, and write that into the note.
4. Lines with "1 kg part": feet and hands away, grip at 25 N, lift 5 cm above the foam. The arm stands still. Pull the plug, wait 10 seconds. When an arm brakes hard in the same moment, the hand keeps less: [how heavy a part may be](../../SAFETY.md#how-heavy-a-part-may-be). Write 0 = held, 1 = dropped.

**Sheet:** `T16_power_cut.csv`

<!-- values T16 -->
**Repeats:** 5 for each setting. If single readings scatter by 2.5 and a difference of 5 N matters, 5 are needed (80 % chance to see it). For the 1 kg part 30 tries: with no drop in 30 the true rate is below 10 % (95 % sure).

| Expected, nothing is measured yet | Unit | Rail | Link | Stop, something is wrong | Where from |
|---|---|---|---|---|---|
| Force left on the part after a power cut, 15 N asked before, 40 mm part | N | 31 +/-10 | 34 +/-9 | Rail below 15, Link below 16 | Calculated. Rail: the springs give 31 N at 40 mm, friction can hold 7 N more or less, and springs may be 10 % off. Link: the springs give 34 N at 40 mm, friction can hold 5 N more or less, and springs may be 10 % off |
| Force left on the part after a power cut, 70 N asked before, 40 mm part | N | 31 +/-10 | 34 +/-9 | Rail below 15, Link below 16 | Calculated. Rail: the springs give 31 N at 40 mm, friction can hold 7 N more or less, and springs may be 10 % off. Link: the springs give 34 N at 40 mm, friction can hold 5 N more or less, and springs may be 10 % off |
| 1 kg part dropped after a power cut, share of the tries | % | 0 +/-10 | 0 +/-10 | above 10 | Calculated. Rail: 1 kg needs 12 N on each finger with a friction of 0.4, the springs give more than 21 N. Link: 1 kg needs 12 N on each finger with a friction of 0.4, the springs give more than 25 N |
<!-- end -->
