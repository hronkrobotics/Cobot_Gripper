# Good to know

## Check by hand, before any power

Do this in step 13, when both springs are in and before the first run. Power off, robot cable out, the motor plugged into the board. Wear glasses. Open the hand only with the two loops of string. One "no" means: do not switch on.

- [ ] On both springs the line of the upper flange stands over the ONE line (WORK). No cable tie is left on them.
- [ ] The hand creeps shut by itself from 50 mm when you let the string loops go. Nobody holds it.
- [ ] The fingers move over the whole way without a hard spot.
- [ ] The two pads meet over their full length.
- [ ] No wire touches the cam, the arms or the motor plate.
- [ ] Every screw is tight and has a line of paint across head and part. Later you see at once if one has turned.

## The first tests, in this order

Do not change the order. Each line makes the next one less dangerous. Every test has its own page with a sheet to fill in: [test plan](../../dev/tests/README.md).

| When | Test |
|---|---|
| Before step 1 | [Motor alone, T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone) and [board alone, T05](../../dev/tests/protocols/1_before_power.md#t05-board-on-the-bench), parts A to F |
| Step 3 | T05, part G: motor on the board, no springs |
| Step 13a | [Brake test, T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), stage 1: one spring, no power |
| Step 13c | [T01, part B](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power): checks with both springs |
| Step 13d | [First run, T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A, then T06, stages 2 and 3, then T07, parts B and C |
| Before the robot | [Force](../../dev/tests/protocols/4_force.md), and [power cut with a part](../../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut) |

## First run on the robot

**First a grip from your PC,** on the bench: [the first 10 minutes](../../software/README.md#the-first-10-minutes). Then the robot:

1. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
2. Set the speed of the robot to 10 % and its collision limit to the lowest force that it offers. 150 N from the side can crack a printed shell (calculated).
3. Everybody's hands are away. Switch the tool power on. Nothing moves, the hand never looks for its ends by itself.
4. Send the command for homing. **The fingers move.**
5. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
6. Teach the pose for the width of the part. The tips stand about 20 mm farther from the robot when closed than when fully open.
7. Touch a soft block with 30 N or less, and lift it 50 mm.
8. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../dev/tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

**Before you reach between the fingers,** put a block between the knuckles with long pliers, 5 mm smaller than the opening. Switch the tool power off. Only then reach in. Take your hands out first, then the block, with the pliers.

**For a long wait** with people near, close the hand. In a running program it can also wait parked, fully open, or at <!--=link.wait_opening_mm-->60<!--/--> mm or less. A knock can release a parked hand, so nobody reaches in.

<!-- source: 20 mm: numbers link.tip_closed_mm and link.tip_open_mm. 10 %, 30 N, 50 N: SAFETY.md. 150 N: strength runs of the printed shells -->

## Measure these things first

Ten minutes with a caliper, before you order the metal parts. The makers do not publish these sizes, or they differ.

| Measure | Good | If not |
|---|---|---|
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the cam disc |
| Length of the whole motor | 45.3 mm or less | Sand the inside of the rear door |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more | Grind the four screws. An older UR5 (CB3) has only 6 mm: 9.0 mm long for it |
| Your 688 bearings, outside | 16.0 mm | Print the [coupon](../PRINT.md#print-the-test-coupon-first) again with your bearing |

<!-- source: dev/tests/protocols/1_before_power.md, T01 A2 to A4. Recess 15 mm: drawings/cam_disc.pdf, the boss is 14.90 0/-0.05 -->

## Five rules for the whole build

1. **Inserts: 250 °C or less, slow and straight.** Let the brass sink in by its own heat. Stop when it is flush, never deeper. Press a cold flat bar on it until the plastic is hard. An insert that stands out keeps two parts apart, one that sits too deep gets pulled out by its screw.
2. **Glue: only where the step says it, and thin.** Clean both faces with alcohol. In a bearing seat the glue goes on the outer ring only.
3. **Torque: use the value of the step, never more.** Plastic under a screw head slowly gives way. A tighter screw does not hold better, it breaks the part.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) on the screws of motor, cam and lever plates. Loctite 222 (purple) on the four side screws of the foot. None on screws in plastic inserts, it can crack plastic.
5. **Dust: keep it out of the bearings.** Drill, sand and clean the printed parts before the first bearing comes out of its bag. Carbon fiber dust grinds. Sand wet or with a dust mask.

**Two high torques:** 1.5 N m (lever plates) is a push of 15 N, 100 mm away from the screw. 5 N m (robot plate) is a push of 50 N there. A luggage scale shows you these forces.

## Build it in three rounds

The cam disc is the most expensive part, and strong springs hide every fault. So each round must be good before the next one starts.

1. **Printed trial cam, no springs:** steps 1 to 11. Then order the metal cam.
2. **Metal cam, one spring:** step 12 and the first brake test. The hand must creep shut, not snap.
3. **Both springs:** the rest of step 13.

Between the rounds the hand comes apart again. The pins of the arms are not glued into the bearings of the shells, they slide out.

**What holds a spring, at every moment:**

| When | Line of the post stands over | What holds it |
|---|---|---|
| From the vise until it lies between its arms | TWO lines, LOCK | the lock, and a long cable tie round both flanges |
| While its arms go into the shell | TWO lines, LOCK | the lock, and a long cable tie round both arms |
| Until the spring block is in | TWO lines, LOCK | the lock, and the hold block keeps the arms apart |
| Until the front shell is on | ONE line, WORK | the spring block, with its handle in front |
| After you pulled the spring block out | ONE line, WORK | nothing, the hand closes. The motor and the board should brake it |

**Why the cable tie needs 12 mm of slack:** the spring gets nearly 6 mm longer until the lock holds it, and the tie runs along it twice. A tie that is too short stops the spring in the one place where the lock can still turn open.

## Print these bench tools first

The files are on the page [Print the parts](../PRINT.md#olga-link).

| Tool | What it is for |
|---|---|
| **Cam Trial** | The trial cam for steps 6 to 11. Its grooves are a little wider than those of the metal cam. Never use it with springs or for work |
| **Spring Block** | A flat wedge with a long handle. It holds the hand 78 mm open while you turn the springs from LOCK to WORK or back. You hold it by the handle, so no hand comes between the knuckles |
| **Hold Block** | 54 mm wide. It holds the hand 50 mm open while there is no spring in it, or a locked one |
| **Arm Jig** | Holds both arms of one side while the glue sets, so the pins stand at the right distance and square |
| **Pin Gauge** | Shows how far each pin stands out of its part |

<!-- source: mechanical/link/tools.py -->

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
| Brake | Short brake test, see [T21](../../dev/tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |
| Bearings | Feel the play at the fingertip. Change a bearing that is rough or loose | when the play grows |

Nobody has run this hand yet, so nobody knows how long the parts live. Write down what you see.

<!-- source: 10,000: dev/tests/protocols/7_wear_and_samples.md, T21 step 6. Grease and grooves: our guess, no test yet -->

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
| It snaps shut, even once | The brake does not work | Leave it closed. Take the springs out as in [Change a spring](DESIGN.md#service): the spring block opens the hand, never your fingers. Then test the [board](../../electrical/olga_board/README.md) again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Look at the springs, then type `home link` |
| It does not stay parked | Dirt or wear at the cam | Clean the grooves. The motor holds the hand open until then, and without 24 V it closes |
| The fingertips have play | A finger screw is loose, or a bearing moves in its seat | Tighten the finger screw. If it stays, glue the bearing again |

All messages of the board: [Firmware](../../software/firmware_ak/README.md).
