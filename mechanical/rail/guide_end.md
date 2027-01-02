# Good to know

## Check by hand, before any power

Do this at the start of step 13. The board is plugged into the motor lead, the robot cable is connected to nothing, and no USB cable is in. Wear glasses. One "no" means: do not switch on.

To open the hand, lay a loop of string round each finger, close to the body, and pull the two strings slowly apart. Your own fingers never go between the pads.

- [ ] Closed, both fingers stand the same distance from the body. One wrong tooth makes 3 mm of difference.
- [ ] The hand closes by itself from 40 mm. Let the strings back slowly.
- [ ] The fingers move without a hard spot up to 40 mm. Do not pull them wider now.
- [ ] The two pads meet over their full length.
- [ ] No wire touches a spring, a rack or a jaw.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight. Paint a line across head and part, so you see later if one has turned.

<!-- source: 3 mm and 50 N: dev/tests/protocols/1_before_power.md, T01 B2 and B8 -->

## The first tests, in this order

Do not change the order. Each line makes the next one less dangerous. Every test has its own page with a sheet to fill in: [test plan](../../dev/tests/README.md).

| When | Test |
|---|---|
| Before step 1 | [Motor alone, T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part A, and [board alone, T05](../../dev/tests/protocols/1_before_power.md#t05-board-on-the-bench), parts A, C, D and E |
| Step 4b | T02, part B, and [how hard the motor pushes, T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) |
| Step 6c | T05, part G: motor on the board, no springs |
| Step 7c | [Brake test, T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), stage 1: thin springs, no power |
| Step 10c | T05, parts B and F: the robot cable |
| Step 13a | [T01, part B](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power): checks with all springs |
| Step 13b and c | [First run, T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A, then T06, stages 2 and 3, then T07, parts B and C |
| Before the robot | [Force](../../dev/tests/protocols/4_force.md), and [power cut with a part](../../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut) |

**Plugs:** switch the 24 V off, wait 10 seconds, then plug in or unplug, with the hand closed. Never connect a normal USB cable while the 24 V are on, use the one with its 5 V wire cut. Plugging USB in can restart the board, and then an open hand snaps shut.

## First run on the robot

**First a grip from your PC,** on the bench: [the first 10 minutes](../../software/README.md#the-first-10-minutes). Then the robot:

1. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
2. Set the speed of the robot to 10 % and its collision limit to the lowest force that it offers. 150 N from the side can crack a printed shell (calculated).
3. Everybody's hands are away. Switch the tool power on. Nothing moves, the hand never homes by itself. It keeps the homing from the bench.
4. If it says "home it first": close the hand, plug in the USB cable with its 5 V wire cut, and type `home rail`. **The fingers move for 13 to 19 seconds.** Then activate the hand.
5. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
6. Touch a soft block with 30 N or less, and lift it 50 mm.
7. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../dev/tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

**For a long wait,** close the hand, or let it wait open at <!--=rail.wait_opening_mm-->90<!--/--> mm or less. There the motor never gets too warm. Open to 140 mm only for the moment you need it.

<!-- source: 10 %, 30 N, 50 N: SAFETY.md. 150 N: mechanical/rail/DESIGN.md, Strength of the body, scaled from 100 N. Power on and homing: software/firmware_ak/README.md -->

## Five rules for the whole build

1. **Inserts: 240 °C, slow, and stop early.** Lay the shell with its outside flat on the thick metal plate, it keeps the outside from getting soft. Stop 0.2 mm before the brass is flush, then press it home with the cold steel bar. An insert that stands out under a rail bends the rail.
2. **Glue: only the gear, the foot strips and the rubber stops.** Clean both faces with alcohol. Try every glued part dry first. Loctite 638 opens again only with heat.
3. **Torque: use the value of the step, never more.** Plastic under a screw head slowly gives way. A tighter screw does not hold better, it breaks the part.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) on the screws of motor, hub, racks and blocks. Loctite 222 (purple) on the four side screws of the foot. None on screws in plastic inserts, also not on the four long ones: it can crack plastic.
5. **Dust: keep it out of the rail blocks.** Drill, sand and clean the printed parts before the first rail comes out of its bag. Sand PET-CF wet or wear a dust mask, the dust holds carbon fibers.

**One high torque:** 5 N m (robot plate) is a push of 50 N, 100 mm away from the screw. A luggage scale shows you this force.

## Print these bench tools first

The files are on the page [Print the parts](../PRINT.md#olga-rail).

| Tool | What it is for |
|---|---|
| **Length Bar** | 140.0 mm long, like the distance of the outer rail screws. Shows how much your plastic shrinks, before you print the shells |
| **Rack Gauge** | Lies under the far end of the jaw plate in step 3, so the teeth of both racks stand at the same height |
| **Spring Stretcher** | A flat bar with two notches. It holds the thick spring as long as the thin one while you turn the plugs in |

<!-- source: mechanical/rail/tools.py -->

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps, with the hand closed and the tool power off.

| When | What |
|---|---|
| After one day | Finger screws, four side screws of the foot, motor plate, fixed spring plugs |
| After one week | The same once more |
| After every crash | Look at the foot, its four side screws and the fingers. Search for cracks and white lines |

## Care and parts that wear

First put the part down, close the hand and switch the power off. Never reach between open jaws to clean them.

| Part | What to do | When |
|---|---|---|
| Springs | Change all four, also when they look good. Cut one spare set now | after 400,000 full strokes, about 400 working days with 1,000 grips a day |
| Pads | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Rails and racks | Deck out, a thin film of light grease in the two grooves of each rail and on both racks. Deck in, then let the motor move the hand ten times, hands away | once a year |
| Rubber stops | Look at them when the deck is out | once a year |
| Chips | Point the fingers down, then wipe the lips and the deck. Blow only outward, never into the slot | every day when you work with chips |
| Brake | Short brake test, see [T21](../../dev/tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |

The numbers are calculated, nobody has run this hand yet.

<!-- source: 400,000: calculated spring life, mechanical/rail/DESIGN.md. 10,000: dev/tests/protocols/7_wear_and_samples.md, T21 step 6 -->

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
| It snaps shut, even once | The brake does not work | Leave it closed. Springs out, see [Change a spring](DESIGN.md#service). Then test the [board](../../electrical/olga_board/README.md) again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Close the hand and switch off. Look at the springs, then type `home rail` with all hands away |
| The motor gets warm while the hand is open | It holds the springs all the time | Wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less, or closed |
| The board or the motor is new | The board does not know yet which way its motor turns. It would stop the first `home` with a fault | Teach it first: [A new board or a new motor in a finished hand](../../software/firmware_ak/DETAILS.md#a-new-board-or-a-new-motor-in-a-finished-hand) |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
