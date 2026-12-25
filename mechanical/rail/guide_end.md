## Check by hand, before any power

Do this when step 11 and step 12 are done, before the hand goes on the robot. The board is plugged into the motor lead. The robot cable is connected to nothing, and no USB cable is in. Wear glasses. One "no" means: do not switch on.

To open the hand, lay a loop of string round each finger, close to the body. Pull the two strings slowly apart. Your own fingers never go between the pads.

- [ ] Closed, both fingers stand the same distance from the body. One wrong tooth makes 3 mm of difference.
- [ ] The hand closes by itself from 40 mm. Let the strings back slowly.
- [ ] The fingers move without a hard spot up to 40 mm. Do not pull them wider now. The luggage scale does it in T01, and later the motor.
- [ ] The two pads meet over their full length.
- [ ] No wire touches a spring, a rack or a jaw.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight and has a line of paint across head and part. Later you see at once if one has turned.

The two forces of the springs are lines B6 and B7 of [T01](../../tests/protocols/1_before_power.md#t01-checks-before-the-first-power). Measure them only after stage 1 of the brake test. A luggage scale pulls the hand open there, not your fingers, and the board stays plugged into the motor lead.

<!-- source: 3 mm and 50 N: tests/protocols/1_before_power.md, T01 B2 and B8 -->

## The first tests, in this order

The hand is not on the robot yet. The bench supply gives the 24 V.

Every test has its own page with steps, danger and a sheet to fill in: [test plan](../../tests/README.md). Do not change the order. Each line makes the next one less dangerous.

1. [Board and motor alone](../../tests/protocols/1_before_power.md): T01 part A, T02 and T05. You did them before step 1, and part G of T05 in step 6.
2. [Brake test, stage 1](../../tests/protocols/2_brake_and_size.md): thin springs only, no power. You did it in step 7.
3. All springs in: [T01 part B](../../tests/protocols/1_before_power.md).
4. [First run](../../tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass): supply limited to 1 A, then `home rail`, with everybody's hands away. The hand looks for both ends of its way and learns them. **The fingers move.**
5. [Brake test, stages 2 and 3](../../tests/protocols/2_brake_and_size.md): all springs, power cut.
6. [Force](../../tests/protocols/4_force.md): do you get the force you ask for?
7. [Power cut with a part](../../tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut): does the part stay?

Never connect a normal USB cable while the 24 V are on. Use a cable with its 5 V wire cut. Close the hand before you plug USB in, because that can restart the board. Then an open hand snaps shut.

**Plugs:** switch the 24 V off, wait 10 seconds, then plug in or unplug. The motor lead only comes off while the hand is closed.

## First run on the robot

1. Close the hand and switch the tool power off. Do steps 14 and 15. The plug on the robot turns with the hand, so the robot cable needs no loop for the last joint. Never tie it to the arm behind that joint, it would wind up and tear.
2. Plug the cable in only if line A6 of [T01](../../tests/protocols/1_before_power.md#t01-checks-before-the-first-power) was right for this robot, +24 V on pin 5 and GND on pin 8. The tool power is off, and you have waited 10 seconds. **Red is GND in the robot cable.**
3. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
4. Set the collision limit of the robot to the lowest force that it offers, and its speed to 10 %. [SAFETY.md](../../SAFETY.md#on-the-robot) says where. The printed body is made for 50 N from the side at a fingertip, and 150 N can crack it. So a collision can break the hand even at a low limit. Nobody stands under it.
5. Everybody's hands are away from the hand. Switch the tool power on. Nothing moves at power on, and the hand never homes by itself. It keeps the homing from the bench.
6. If it says "home it first", close the hand if it is open, then plug in the USB cable with its 5 V wire cut. Nothing is between the fingers and all hands are away. Then type `home rail`, see [first start](../../software/firmware_ak/README.md#2-first-start-in-safe-steps). **The fingers move for 13 to 19 seconds.** Then activate the hand. That does not move the fingers.
7. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
8. Then touch a soft block with 30 N or less, and lift it 50 mm.
9. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

For a long wait, close the hand. Or let it wait open at <!--=rail.wait_opening_mm-->90<!--/--> mm or less, there the motor never gets too warm. Open to 140 mm only for the moment you need it.

<!-- source: 10 %, 30 N, 50 N: SAFETY.md. 150 N: mechanical/rail/DESIGN.md, Strength of the body, scaled from 100 N. Power on and homing: software/firmware_ak/README.md, parts 2 and 6 -->

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps. The hand is closed and the tool power is off while you do this.

| When | What |
|---|---|
| After one day | Finger screws, four side screws of the foot, motor plate, fixed spring plugs |
| After one week | The same once more |
| After every crash | Look at the foot, its four side screws and the fingers. Search for cracks and white lines |

## Care and parts that wear

First put the part down, close the hand and switch the power off. All of this goes with closed jaws. Never reach between open jaws to clean them.

| Part | What to do | When |
|---|---|---|
| Springs | Change all four, also when they look good | after 400,000 full strokes |
| Pads | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Rails and racks | Deck out, a thin film of light grease in the two grooves of each rail and on both racks, as far as you reach. Deck in, then let the motor move the hand ten times, hands away | once a year |
| Chips | Point the fingers down, then wipe the lips and the deck. Blow only outward, never into the slot | every day when you work with chips |
| Brake | Short brake test, see [T21](../../tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |
| Rubber stops | Look at them when the deck is out | once a year |

400,000 strokes are about 400 working days with 1,000 grips a day. The number is calculated, nobody has run this hand yet.

<!-- source: 400,000: calculated spring life, mechanical/rail/DESIGN.md. 10,000: tests/protocols/7_wear_and_samples.md, T21 step 6 -->

How to change the board, the motor, a spring, a rail or a finger: [Service](DESIGN.md#service).

## When something is wrong

| What you see | Why | What to do |
|---|---|---|
| A jaw is heavy to push, with no spring in | The rails are not parallel, or the seat is not flat | Loosen the rail, look for the high spot with the steel ruler. Sand it, or put foil under the low spot. Tighten again from the middle outward |
| A jaw is heavy at one place only | A tooth has a burr, or an insert stands out under the rail | Find the place without the gear first. Then with it |
| The teeth rattle | Too much play between gear and rack | One more 0.1 mm shim on every screw between jaw and block |
| The teeth bind | Too little play | Take shims out. Choose them where the gear is tightest |
| The fingers are not in the middle when closed | One rack is a tooth off | Close the jaws first. Then motor unit out and try again as in step 9 |
| The two shells leave a gap | A wire, a dowel or the deck is in the way | Keep the jaws closed, take the halves apart and look. Never pull the gap closed with the long screws |
| An insert turns with its screw | It was too hot or went in crooked | Melt it out. Glue a new one in with epoxy |
| It snaps shut in the brake test | The brake does not work | Stop, and leave the hand closed. Springs out, see [Change a spring](DESIGN.md#service). Go to [How the brake works](../../electrical/olga_board/README.md#how-the-brake-works) and test the board again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Close the hand and switch off. Look at the springs, then type `home rail` with all hands away |
| The motor gets warm while the hand is open | It holds the springs all the time | Wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less, or closed |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
