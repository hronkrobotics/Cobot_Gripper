## Check by hand, before any power

Do this in step 13, when both springs are in and before the first run T07. Power off, robot cable out, the motor plugged into the board. Wear glasses. Open the hand only with the two loops of string. One "no" means: do not switch on.

- [ ] On both springs the line of the upper flange stands over the ONE line (WORK). No cable tie is left on them.
- [ ] The hand creeps shut by itself from 50 mm when you let the string loops go. Nobody holds it.
- [ ] The fingers move over the whole way without a hard spot.
- [ ] The two pads meet over their full length.
- [ ] No wire touches the cam, the arms or the motor plate.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight and has a line of paint across head and part. Later you see at once if one has turned.

The two forces of the springs are lines B6 and B7 of [T01](../../tests/protocols/1_before_power.md#t01-checks-before-the-first-power). Measure them only after stage 1 of the brake test.

<!-- source: 50 N: tests/protocols/1_before_power.md, T01 B8 -->

## The first tests, in this order

The hand is not on the robot yet. The bench supply gives the 24 V.

Every test has its own page with steps, danger and a sheet to fill in: [test plan](../../tests/README.md). Do not change the order. Each line makes the next one less dangerous.

1. [Board and motor without springs](../../tests/protocols/1_before_power.md): T01 part A, T02 and T05. You did them before the springs came in, and part G of T05 in step 3.
2. [Brake test, stage 1](../../tests/protocols/2_brake_and_size.md): one spring, no power. The hand must creep shut.
3. Second spring in as step 13 says, then the lines of [T01 part B](../../tests/protocols/1_before_power.md) that need both springs.
4. [First run](../../tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass): supply limited to 1 A, then `home link`. The hand looks for both ends of its way and learns them. **The fingers move.**
5. [Brake test, stages 2 and 3](../../tests/protocols/2_brake_and_size.md): both springs, power cut.
6. [Force](../../tests/protocols/4_force.md): do you get the force you ask for?
7. [Power cut with a part](../../tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut): does the part stay?

Never connect a normal USB cable while the 24 V are on. Use a cable with its 5 V wire cut.

## First run on the robot

1. Switch the tool power on and check 24 V in the plug of the robot by pin number, before the cable of the hand goes in. **Red is GND in the robot cable.** Then switch the tool power off and wait 10 seconds.
2. Do steps 14 and 15 with the tool power off. The plug on the robot turns with the hand, so the robot cable needs no loop for the last joint. Never tie it to the arm behind that joint, it would wind up and tear.
3. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
4. Set the collision limit of the robot to the lowest force that it offers, and its speed to 10 %. The body is made for 50 N from the side at a fingertip. By calculation a printed shell starts to yield at about 125 N, and 150 N can crack it.
5. When the tool power comes on, nothing moves. The hand never looks for its ends by itself. Send the command for homing only when everybody's hands are away.
6. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
7. Remember that the tips move. They stand about 20 mm farther from the robot when closed than when fully open. Teach the pose for the width of the part.
8. Then touch a soft block with 30 N or less, and lift it 50 mm.
9. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

For a long wait with people near, close the hand. In a running program the hand can also wait fully open: it parks there and the motor rests. A knock can release a parked hand, so nobody reaches in. Not parked, let it wait at <!--=link.wait_opening_mm-->60<!--/--> mm or less.

**Before you reach between the fingers,** put a block between the knuckles, 5 mm smaller than the opening. Use long pliers for it. Then switch the tool power off. Only then reach in. When you are done, take your hands out first, then pull the block out with the pliers. A parked hand alone is not enough: it can close when something bumps it or when the motor gets a wrong command.

<!-- source: 20 mm: numbers link.tip_closed_mm and link.tip_open_mm. 10 %, 30 N, 50 N: SAFETY.md. 125 N: strength runs of the printed shells. No homing at power on: software/firmware_ak/README.md, part 6 -->

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps.

| When | What |
|---|---|
| After the first 100 grips | The three screws of the cam |
| After one day | Finger screws, four side screws of the foot, motor plate, rear door |
| After one week | The same once more |
| After every crash | Look at the foot, its four side screws and all arm joints. Search for cracks and white lines |

## Care and parts that wear

| Part | What to do | When |
|---|---|---|
| Pads | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Chips | Point the fingers down, then wipe or brush them away. Blow only outward, never into the body | every day in a bin with chips |
| Cam grooves and rollers | Look for dirt and marks, a thin film of light grease | every 10,000 grips |
| Brake | Short brake test, see [T21](../../tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |
| Bearings | Feel the play at the fingertip. Change a bearing that is rough or loose | when the play grows |

Nobody has run this hand yet, so nobody knows how long the parts live. Write down what you see.

<!-- source: 10,000: tests/protocols/7_wear_and_samples.md, T21 step 6. Grease and grooves: our guess, no test yet -->

How to change the board, the motor, a spring or a finger: [Service](DESIGN.md#service).

## When something is wrong

| What you see | Why | What to do |
|---|---|---|
| A pin or bearing does not go into its printed hole | The printer makes holes small | Drill by hand with the real size. Do not press with force, an arm splits between its layers |
| A bearing turns roughly after gluing | Glue inside, or the seat is too tight | Push it out at once while the glue is soft. Take a new one |
| The front shell leaves a gap | One bearing sits crooked, or a pin stands too far out | Take the shell off and look. Never pull the gap closed with the screws |
| One finger runs ahead of the other | The cam sits half a turn wrong, or a roller is not in its groove | Lever plates off, dot of the cam to the top, try again |
| The hand is hard to move at one place | A screw head or a wire touches the cam, or the groove has a burr | Turn slowly, find the place, look inside with a lamp |
| The hand does not close by itself | A spring is still on LOCK (its line stands over the TWO lines), or something rubs | Look at the lines from the front, with a lamp, no finger between the arms. Then take the springs out as in [Change a spring](DESIGN.md#service) and look for the hard spot |
| It snaps shut, even once | The brake does not work | Leave it closed. Take the springs out as in [Change a spring](DESIGN.md#service): the spring block opens the hand, never your fingers. Then go to [How the brake works](../../electrical/olga_board/README.md#how-the-brake-works) and test the board again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Look at the springs, then type `home link` |
| It does not stay parked | Dirt or wear at the cam | Clean the grooves. The motor holds the hand open until then, and without 24 V it closes |
| The fingertips have play | A finger screw is loose, or a bearing moves in its seat | Tighten the finger screw. If it stays, glue the bearing again |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
