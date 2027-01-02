# 6. Slip, bumps, bin picking (T15, T19, T20)

## T15 Slip with different fingers, pads and materials

**Why:** friction decides how heavy a part can be. `friction = pull / (2 x grip force)`, with the three fingers of OLGA Iris `pull / (3 x grip force)`. One plan answers three questions at once: finger, pad, and if the two together are more than each alone.

**You need:** luggage scale, hard and soft fingers, plain TPU pads and rubber pads, flat test pieces 30 to 40 mm wide with a hole for a string: steel, the same steel with a drop of oil, hard plastic (PLA or a cutting board), cardboard (three layers glued). For OLGA Iris round ones of about 40 mm: steel tube, the same tube with a drop of oil, a printed tube of T25, a cardboard tube.

**Steps**
1. Clean the pads and the dry pieces with alcohol, let them dry for 5 minutes. After an oily piece clean the pads again.
2. The Soft Finger is made for 40 N at most, better 30 N, and for parts up to about 60 mm. So this test uses 30 N. Finger screws M5 x 16 with 0.55 N m, not more.
3. The sheet has 8 blocks. In a block finger and pad stay the same. Every pair is fitted two times, on purpose: how you fit a pad also matters.
4. Grip the piece with 30 N (if T11 showed that 30 N asked gives another force, write the real one into `grip_N`), wait 5 seconds, pull straight down, slowly, with the luggage scale and a string. Hand below the part, never beside the fingers. Write the highest force before it slides.
5. A piece that is pulled below 6 N at 30 N grip counts as "not held".

**OLGA Iris** has one kind of finger with a soft sleeve, so nothing is swapped. Grip with 20 N. Between the two blocks of the sheet pull the sleeves off and push them on again.

**Plan:** 2 fingers x 2 pads x 4 materials, 4 pulls each = 64 pulls, about 2 hours. OLGA Iris: 4 materials, 8 pulls each = 32 pulls, about 1 hour.

**Sheet:** `T15_slip.csv`

<!-- values T15 -->
**Repeats:** 16 for each side of the comparison. If single readings scatter by 0.1 and a difference of 0.11 on a log scale, that is 11 % matters, 15 are needed (80 % chance to see it). OLGA Iris has one kind of finger, so nothing is compared: 8 pulls for each material.

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Friction of the plain TPU pad on dry steel |  | 0.4 +/-0.1 | 0.4 +/-0.1 | 0.4 +/-0.1 | below 0.1 | From the maker or published tests. dev/simulation/mujoco/config/parts.json: published tests, not our pads |
| Friction of the plain TPU pad on hard plastic |  | 0.3 +/-0.1 | 0.3 +/-0.1 | 0.3 +/-0.1 | below 0.1 | From the maker or published tests. dev/simulation/mujoco/config/parts.json: published tests, not our pads |
| Friction of the plain TPU pad on cardboard |  | 0.2 +/-0.1 | 0.2 +/-0.1 | 0.2 +/-0.1 | below 0.1 | From the maker or published tests. dev/simulation/mujoco/config/parts.json: published tests, not our pads |
| Friction of the plain TPU pad on oily steel |  | 0.2 +/-0.1 | 0.2 +/-0.1 | 0.2 +/-0.1 | below 0.1 | Our guess. half of dry steel, as in docs/studies/scripts/adaptive_calc.py |
<!-- end -->

## T19 Bump against a bin wall

**Why:** in bin picking the fingers touch the wall sooner or later. After a bump everything must still be where it was.

**You need:** dial indicator as in [T08](3_play_and_stiffness.md), luggage scale with a flat hook or a block of wood. First on the bench, never first with the robot.

**Steps**
1. The indicator reads the opening direction, for all four kinds of bumps. Do not touch it during the five bumps of one direction.
2. Open to 100 mm, close to 70 mm, wait 5 seconds, read (`before_mm`). Always come from the open side: friction lets the motor stop up to 0.1 mm away from its last place, and that is no damage.
3. Push the fingertip with 50 N (5.1 kg) in the direction of the sheet for one second, let go. **Never more than 50 N from the side:** the foot of the gripper is the weak point. Push with a block of wood, not with the hand. "from below" means pushing up along the finger.
4. Open to 100 mm, close to 70 mm, read again (`after_mm`). Five bumps in each direction, 20 in all.
5. Then look at every joint with a lamp: cracks, white lines, gaps. Look first at the four side screws of the foot and at the metal strips under them. A loose strip must be glued again before you go on. Write it into the notes.
6. On the robot, only when the bench part was good: robot speed 10 %, the lowest collision limit that the robot offers, soft foam on the bin wall for the first try.

**Sheet:** `T19_bump.csv`

<!-- values T19 -->
**Repeats:** 5 for each setting. If single readings scatter by 0.02 and a difference of 0.04 mm matters, 5 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Lasting shift of the fingertip after 5 bumps of 50 N, worst direction | mm | 0 +/-0.05 | 0 +/-0.05 | 0 +/-0.05 | above 0.1 | Our guess. goal of the design: everything comes back, 0.1 mm at most |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| Most force from the side on one fingertip | N | 50 | 50 | 50 | From a text. mechanical/common/OLGA_SHARED.md: the screws in the foot are the weak point |
| The fingertip bends that far while 50 N push from the side, and comes back | mm | 1.1 | 1.68 | 1.61 | Calculated. strength model of the whole hand, dev/simulation/fea/olga/results |
<!-- end -->

## T20 Bin picking with household parts

**Why:** this is what the gripper is for. A fixed set of parts makes two grippers, or a gripper before and after a change, comparable.

**The set, always these ten:** AA battery, marker pen, bolt M12 x 60, bar of soap (dry, in its box), deck of cards, empty paper tube, tennis ball, full 330 ml drink can, 500 g bag of rice, soup spoon. Take photos of your set. Buy a spare of the soft ones.

**You need:** bin about 400 x 300 x 150 mm, the robot at its speed limit for tests, a person at the stop button.

**Safety:** set the lowest collision limit that the robot offers. Nobody reaches into the bin or between the fingers while the 24 V are on. First touch with 30 N or less (OLGA Iris 20 N), because one finger may touch alone. Soft Finger 30 N.

**Steps**
1. Put the ten parts into a bucket, shake it, tip it into the bin. Do not sort anything by hand.
2. Pick one part after the other, the same person or the same program for all rounds. First try gets 1 when the part is lifted 200 mm, held for 5 seconds and put into the second bin. Otherwise 0. After a failed first try pick the part again so the bin gets empty, but it stays 0.
3. "slow" and "fast": fingers at 25 % and 100 %.
4. Between two parts the hand waits at 60 mm, or the Link parked at 140 mm. Wider openings only for the moment of the pick.
5. Change finger and pad in the order of the sheet. OLGA Iris has only one kind, and grips with 20 N.

**Plan:** 2 fingers x 2 pads x 2 speeds, three rounds = 24 bins with 240 parts. OLGA Iris: 2 speeds, twelve rounds, the same number of bins. Each effect is the difference between 12 and 12 bins. One bin counts as one result, because the parts in one bin are not independent. A day of work. If you have only half a day, do round 1 and 2.

**Sheet:** `T20_bin_picking.csv`, 1 or 0 for each part.

<!-- values T20 -->
**Repeats:** 12 for each side of the comparison. If single readings scatter by 0.08 and a difference of 0.1 of the parts matters, 12 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Parts picked at the first try | % | 99 +/-10 | 100 +/-10 | 78 +/-10 | Rail and Link below 75, Iris below 54 | Simulated. Rail: dev/simulation/mujoco, share of grips that worked, other parts, design in mechanical/rail as it was on 2026-12-25 17:21. A rough hint only. Link: dev/simulation/mujoco, share of grips that worked, other parts, design in mechanical/link as it was on 2026-12-25 16:20. A rough hint only. Iris: dev/simulation/mujoco, share of grips that worked, other parts, design in mechanical/iris as it was on 2027-01-02 13:56. A rough hint only |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| Parts that came out of the bin at all | % | 79 | 78 | 17 | Simulated. dev/simulation/mujoco. The program could not reach the others and did not try them. If you count such a part as 0, expect this number and not the one above |
<!-- end -->
