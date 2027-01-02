# 3. Play, stiffness, repeatability (T08 to T10)

**Setup for this page**
- Gripper on the bench stand (README), camera off.
- **OLGA Rail and OLGA Link:** the foot of the Indicator Post lies between the gripper and the wood, on the same four M6 screws, column on the front side. Dial indicator in the Indicator Arm, arm on the post. The arm has two slots: use the one that brings the indicator to the right height. For the left finger turn the arm with the indicator by half a turn (dial still to the front).
- **OLGA Iris:** the post does not fit this hand. Screw a steel plate under the wood beside the hand, hang a magnetic stand on it and put the dial indicator into that. Do not stand it on the table: the wooden frame gives way when you pull, and that would be in the reading. The indicator points to the middle of the hand.
- **Fingers of OLGA Iris:** finger 1 is on the arm opposite the robot cable. Look at the fingertips and count on counterclockwise: 2, then 3.
- The tip of the indicator touches the outside of the finger 5 mm from its end and is pressed in about 3 mm.
- **Hands:** you work close to the fingers with the 24 V on. Put a wooden block between the pads, 5 mm smaller than the opening, whenever you tie or move a string. Pull with the string, never with the hand.
- **Heat:** at 130 mm the springs pull hard, and the motor may not hold that for ever. Send the gripper to 60 mm for two minutes after every repeat at 130 mm, and look at `status`. OLGA Iris needs no break, it may stand open. The Link must not stand at 140 mm here: it would park and the motor would not hold it.
- To pull a finger inward, tie the string to a 60 mm stick, so that its two halves run past the other finger on both sides. With OLGA Iris one string is enough, it runs out between the other two fingers.

## T08 Play of the fingers

**Why:** play is the free movement you feel when you wiggle a finger. Low play was one main reason for this design.

**You need:** dial indicator 0.01 mm, Indicator Post and Arm (OLGA Iris: magnetic stand and steel plate), luggage scale with a loop of string, or two bags with 200 g and 500 g over a smooth rod.

**Steps**
1. Motor on, holding the opening of the sheet. Wait 5 seconds. Pull once with 5 N to each side without reading. This settles the motor, afterwards 5 N no longer turn it.
2. Loop of string round the fingertip. Pull with 5 N (0.51 kg) toward the closing side, read. Let go to 2 N (0.20 kg), read.
3. Now to the other side: 2 N, read, then 5 N, read. This is one line of the sheet. Do not set the indicator to zero in between.
4. Take the loop off and start again for the next repeat.

The script takes the give of the finger out: it carries the two straight parts on to zero force. What is left is the play.

The springs press the gears to one side with more than 5 N, so play between the gear teeth does not show here. That is right: it does not show when you use the gripper either. You see the play of the guides and joints.

**Sheet:** `T08_play.csv`

<!-- values T08 -->
**Repeats:** 6 for each setting. If single readings scatter by 0.012 and a difference of 0.02 mm matters, 6 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Play of one fingertip, worst place | mm | 0.04 +/-0.03 | 0.07 +/-0.04 | 0.39 +/-0.19 | Rail and Link above 0.3, Iris above 0.8 | Calculated. Rail: mechanical/rail/calc.py, 95 of 100 hands are better. The springs press the gears to one side. Link: mechanical/link/calc.py, 95 of 100 hands are better. The springs press the rollers against one side of the groove. Iris: mechanical/iris/calc.py, 95 of 100 hands are better. The springs press the teeth to one side. Stop: about the play without springs, so the springs do not press any more |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| Play if the springs did not press | mm | 0.34 | 0.62 | 0.93 | Calculated. calc.py of the gripper |
| Torque of the motor to hold 130 mm open. For ever it may give | N m | 1.27, 1.05 | 1.52, 1.25 | 0.88, 1.10 | Calculated. motion.json |
<!-- end -->

## T09 Stiffness

**Why:** a soft gripper lets the part move when the robot speeds up. This also finds joints that slip: then the finger does not come back.

**You need:** as T08, luggage scale up to 5.1 kg.

**Steps**
1. Hold the opening of the sheet. Pull once **inward** (closing side) to the highest force of the sheet and let go, so that everything has settled. Do not write this down.
2. Read the indicator at 0 N. Also write down the opening that the gripper itself shows (`says_at_0N_mm`, from the host tool: `cobot-gripper status`).
3. Pull inward to 10, 20, 30, 40, 50 N (1.02, 2.04, 3.06, 4.08, 5.10 kg) and read each time. At 50 N write down the opening the gripper shows again (`says_at_50N_mm`).
   **OLGA Iris:** pull with 5, 10, 15, 20 N (0.51, 1.02, 1.53, 2.04 kg), and read `says_at_20N_mm`. It cannot hold 50 N at every opening. The script multiplies the result by 2.5.
4. Let go, read again at 0 N.

**Why the gripper's own number:** the motor holds like a spring. With 50 N on one finger it gives way by the amount in the second table below. That is about as much as the parts bend. The script takes it out.

**Why inward:** outward, 50 N are more than the springs hold when the hand is nearly closed. The gears would change sides and their play would be in the result.

**Sheet:** `T09_stiffness.csv`

<!-- values T09 -->
**Repeats:** 4 for each setting. If single readings scatter by 0.02 and a difference of 0.05 mm matters, 4 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Bend of one fingertip from 0 to 50 N, hard 62 mm finger included, motor taken out (OLGA Iris: pulled with 20 N, times 2.5) | mm | 0.21 +/-0.07 | 1.46 +/-0.71 | 0.95 +/-0.32 | Rail above 0.42, Link above 4.3, Iris above 1.9 | Calculated. Rail: mechanical/rail/calc.py, jaw, rails, body, teeth and finger. Link: from 0.75 (mechanical/link/calc.py 0.67 + hard finger 0.08) to 2.17 (whole hand with bearings that tilt, dev/simulation/fea/olga/results/link.md). Iris: strength model of the whole hand, 50 N on all three fingers, worst opening, dev/simulation/fea/olga/results/iris.md. Stop: twice that, as for the Rail |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| The motor gives way under 50 N on one finger, at 10 / 70 / 130 mm | mm | 0.22 / 0.22 / 0.23 | 0.38 / 0.57 / 0.45 | 0.76 / 0.59 / 0.21 | Simulated. expected_sim.cpp |
<!-- end -->

## T10 Repeatability of the opening

**Why:** tells how exactly the gripper comes back to the same opening. The order is random, because a gripper that is sent to the same place ten times in a row always looks good.

**You need:** caliper 0.01 mm, or three blocks of known size and a feeler gauge.

**Steps**
1. Send the gripper to the opening in the sheet. "closing" means: come from an opening that is at least 20 mm larger. "opening": come from one at least 20 mm smaller.
2. Read the opening between the pads at the same marked spot, with light force. OLGA Iris: read the gap between fingers 1 and 2 with the inner jaws of the caliper, always at the same height. The script turns it into the opening.
3. Do not look at the last reading before you write the new one down.

**Sheet:** `T10_repeatability.csv`

<!-- values T10 -->
**Repeats:** 10 for each target and direction, 60 in all. A spread needs many readings: from 60 it is known to about 20 %, from 3 the true one could be six times as large.

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Repeatability of the opening, 3 x standard deviation | mm | 0.04 +/-0.03 | 0.06 +/-0.04 | 0.06 +/-0.04 | above 0.3 | Our guess. as much as 0.1 degree of the motor |
| Difference between closing and opening to the same target | mm | 0.11 +/-0.06 | 0.17 +/-0.08 | 0.13 +/-0.07 | Rail above 0.3, Link above 0.5, Iris above 0.4 | Simulated. expected_sim.cpp: friction keeps the motor a little short of its target |
<!-- end -->
