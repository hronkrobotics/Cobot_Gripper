# Good to know

## Check by hand, before any power

Do this at the start of step 11. The board is plugged into the motor lead, the robot cable is connected to nothing, and no USB cable is in. Wear glasses. One "no" means: do not switch on.

To open the hand, lay a loop of string round one finger, close to the arm, and pull it outward. The other two fingers follow. Your own fingers never go between them.

- [ ] Closed, all three fingertips touch. One wrong tooth puts a finger 6 to 7 mm off.
- [ ] The hand closes by itself from 40 mm. Let the string back slowly.
- [ ] The fingers move without a hard spot up to 40 mm. Do not pull them wider now.
- [ ] No arm touches the crown, the gap is the same all round.
- [ ] Seen from below, no wire is pinched between board and posts, and none touches the motor.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight. Paint a line across head and part, so you see later if one has turned.

<!-- source: 50 N: dev/tests/protocols/1_before_power.md, T01 B8. 6 to 7 mm: one tooth of the sector (8.6 degrees) at the fingertip, mechanical/iris/table.py -->

## The first tests, in this order

Do not change the order. Each line makes the next one less dangerous. Every test has its own page with a sheet to fill in: [test plan](../../dev/tests/README.md).

| When | Test |
|---|---|
| Before step 1 | [Motor alone, T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part A, and [board alone, T05](../../dev/tests/protocols/1_before_power.md#t05-board-on-the-bench), parts A, C, D and E |
| Step 2c | T02, part B, and [how hard the motor pushes, T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) |
| Step 4b and c | T05, part G: motor on the board, no springs |
| Step 7c | Trial run without springs, and line C5 of [T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass) |
| Step 8e | First brake test without power, from 20 and 40 mm. OLGA Iris has no weak springs, so it starts only 20 mm open |
| Step 9c | T05, parts B and F: the robot cable |
| Step 11a | [T01, part B](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power): checks with all springs |
| Step 11b and c | T07, part A, then [T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), stages 2 and 3, then T07, parts B and C |
| Before the robot | [Force](../../dev/tests/protocols/4_force.md), and [power cut with a part](../../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut) |

**Plugs:** switch the 24 V off, wait 10 seconds, then plug in or unplug, with the hand closed. Never connect a normal USB cable while the 24 V are on, use the one with its 5 V wire cut. Plugging USB in can restart the board, and then an open hand snaps shut.

## First run on the robot

**First a grip from your PC,** on the bench: [the first 10 minutes](../../software/README.md#the-first-10-minutes). Then the robot:

1. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md). OLGA Iris has 1.50 kg, its center of mass is 75 mm above the robot flange and its fingertips 170 mm (calculated).
2. Set the speed of the robot to 10 % and its collision limit to the lowest force that it offers.
3. Everybody's hands are away. Switch the tool power on. Nothing moves, the hand never homes by itself. It keeps the homing from the bench.
4. If it says "home it first": close the hand, plug in the USB cable with its 5 V wire cut, and type `home iris`. **The fingers move for up to 20 seconds.** Then activate the hand.
5. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
6. Grip a soft round block of 60 to 80 mm with 10 N for each finger, and lift it 50 mm.
7. Your first tube: empty, plastic, free on the table, with room all round, and at most 50 N from the side at a fingertip. See [test T25](../../dev/tests/protocols/8_standing_tubes.md).

<!-- source: 10 %, 50 N: SAFETY.md. 1.50 kg, 75 and 170 mm: mechanical/cadkit/asm.py iris mass. 10 N: our own start value, a third of what calc.py gives for hours -->

## Limits of this hand

The firmware keeps the limits of the motor by itself. You need this table for your grips, and when you write your own program.

| What | Limit |
|---|---|
| Opening before a grip | About 10 mm wider than the part. If the motor driver stops, the springs shut the hand in 0.05 to 0.25 s. From wide open the blow comes close to what the printed arms can take. Look at the arms around the steel cores of the fingers and at every tooth before you go on |
| Force of each finger, as long as you like | 22 N closed, 23 N at 40 mm, 27 N at 80 mm, 37 N at 120 mm, 46 N at 150 mm. Only on parts over 140 mm it can press a little harder for a short time, up to 50 N |
| One finger touches alone | At most 1.05 N m of motor torque closed, 0.85 at 80 mm and 0.3 at 150 mm, until all three touch. One motor moves all three fingers, so this finger takes the force of all three. Never close the hand on a fixed part that only one finger can reach |
| No power | The springs hold with 5 N closed and 11 N at 80 mm for each finger, after friction. That is enough for 0.1 kg below 40 mm, 0.2 kg at 40 mm and 0.3 kg at 80 mm, for a smooth part. Plan with half, see [SAFETY.md](../../SAFETY.md#how-heavy-a-part-may-be) |
| Last 6 mm before both ends | 30 rpm, 1.5 N m when it opens and 1.2 N m when it closes. Homing 10 rpm |

An empty hand waits at 12 mm or less, or about 10 mm wider than the next part. The motor does not get too warm at any opening (calculated), but if the motor driver stops, the springs shut the hand at once.

<!-- source: mechanical/iris/calc.py and motion.json -->

## Five rules for the whole build

1. **Inserts: 240 °C, slow, and stop early.** A sector turns right above the four M3 inserts. One that stands out stops the hand.
2. **Glue: only the gear, the foot strips, the big bearings and the steel cores of the fingers.** Clean both faces with alcohol. Try every glued part dry first. Loctite 638 opens again only with heat.
3. **Torque: use the value of the step, never more.** Plastic under a screw head slowly gives way. A tighter screw does not hold better, it breaks the part.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) on the screws of motor and hub, on the M6 x 12 under the sectors and on the M6 x 12 on top of the arms. Loctite 222 (purple) on the four side screws of the foot. None on screws in plastic inserts. Keep it off the plastic, it can crack it.
5. **Dust: keep it out of the bearings.** Drill, sand and clean the printed parts before the first bearing comes out of its bag. Sand PET-CF wet or wear a dust mask, the dust holds carbon fibers.

**One high torque:** 5 N m (robot plate) is a push of 50 N, 100 mm away from the screw. A luggage scale shows you this force.

## Service

Put the part down, close the hand, switch the power off and wait 10 seconds. Then take the gripper off its plate.

**Change a finger sleeve.** Pull the old one up and off. Wet the new one inside with a little alcohol and push it on until it lies on the arm. All three together, so they have the same grip.

**Take the motor out.** Arms, springs and crown stay as they are, the springs press the three fingers together.

1. Wrap tape round the three closed fingers. Then the board comes out: four screws, both plugs. Without the board there is no brake, so the tape stays on until the board is plugged in again.
2. Cut the two cable ties, pull the grommet out of the wall and draw the cable back until its jacket is flush with the inside of the wall.
3. Take the four M3 x 6 out from below and lower the motor unit.
4. Back in: first put two new, open cable ties into the saddle. Then go on as in step 8, part d, from the line where the motor unit goes up, and as in step 9, parts b and c.
5. Home again: `home iris`.

**Open the crown,** for a spring, a sector or a bearing.

1. Take the motor out as above.
2. Pull each finger 1 to 2 mm outward on a loop of string and push its 3 mm drill up into the small hole. Now no spring moves.
3. Take the three M6 x 12 and the arms off, then the three M4 x 35 and the crown.
4. To let a spring go: hold the steel core with the 10 mm wrench, pull the drill out and turn slowly back. Glasses on.
5. Back together as in step 8, parts b to e.

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps, with the hand closed and the tool power off.

| When | What |
|---|---|
| After one day | The three M4 of the crown (0.5 N m). The four side screws of the foot. The four M3 of the motor plate: they stand above the board, so wrap tape round the fingers and take the board out first |
| After one week | The crown and the side screws once more |
| After every crash | Look at the foot, its four side screws, the arms and every tooth. Search for cracks and white lines |

Never take two arms off at the same time while the springs are in. The last finger then moves 2 mm over the middle, and the other arms no longer go on.

## Care and parts that wear

| Part | What to do | When |
|---|---|---|
| Springs | Change all three, also when they look good | after 200,000 full strokes, about 200 working days with 1,000 grips a day |
| Finger sleeves | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Teeth | Motor out. Look at every tooth, wipe the old grease off and put a thin film of light grease on the gear | once a year, and after every snap |
| Rubber stops | Look at them when the crown is off | when the springs are changed |
| Chips | Point the fingers down, then wipe crown and arms. Blow only outward, never into the gap under the arms | every day when you work with chips |
| Brake | Short brake test, see [T21](../../dev/tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |

The numbers are calculated.

<!-- source: 200,000: calculated spring life, mechanical/iris/calc.py. 10,000: dev/tests/protocols/7_wear_and_samples.md, T21 step 6 -->

## When something is wrong

| What you see | Why | What to do |
|---|---|---|
| The crown does not lie flat on the body | A big bearing stands out, a sector is not all the way down, or the crown is turned | Look which pivot stands high. IRIS belongs on the side of the USB window. Still not flat: file the three round noses under the crown a little |
| A sector is heavy to turn, without gear | Glue or dust in a big bearing, or the small bearing stands crooked | Crown off. Turn each bearing alone |
| The motor unit does not go in | The teeth stand on the teeth of a sector | Look at the four screw holes and the gear once more, then use the pencil between the fingertips |
| One finger stands 6 to 7 mm off | Its sector is one tooth off | Motor unit out, push all three fingers together, and in again |
| The hand is heavy at one place | A tooth has a burr, or an insert stands out under a sector | Find the place without springs. Cut the burr off with a blade |
| A finger has no play of its own | The gear stands too near to one sector | Loosen the four M3 x 6 and do step 7, part b, again |
| An arm does not go all the way down | Its three ribs are too thick for the grooves of the sector | Scrape the sides of the ribs a little |
| One finger wobbles | The glue of its steel core did not hold | Take this arm off, only this one. Pull the steel core out, clean both faces and glue it again as in step 1, part d |
| The fingers do not open to 150 mm | A rubber stop stands out of its slot | Crown off, push it home |
| The fingers open when they should close | The motor turns the other way round than the board thinks | Type `off`. Then do step 4, part c, again |
| It snaps shut, even once | The brake does not work | Leave it closed. Look at every tooth. Then test the [board](../../electrical/olga_board/README.md) again |
| Homing stops with "travel or springs do not fit" | It was homed as another hand, a spring is missing, or a sector is one tooth off | Close the hand and switch off. Look at the fingertips and the springs, then type `home iris` with all hands away |
| The board or the motor is new | The board does not know yet which way its motor turns. It would stop the first `home` with a fault | Teach it first: [A new board or a new motor in a finished hand](../../software/firmware_ak/DETAILS.md#a-new-board-or-a-new-motor-in-a-finished-hand) |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
