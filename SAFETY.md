# Safety

**The springs always pull the hand closed, with and without power. Never put a hand between the fingers.**

> **Status: CAD and design complete, initial prototyping underway.** All forces, times and weights here are calculated. OLGA is not a safety device.

## Always

- **Fingers out.** An open hand can snap shut in about 0.2 s, faster than you can pull away. The worst places are between an inner arm and the middle post (OLGA Link), between the metal finger seats and at the side windows (OLGA Rail), and between the three fingers and under the arms, where they pass over the crown with a gap of 1 mm (OLGA Iris).
- **A parked or open hand is not locked.** A knock can release it.
- **Work between the fingers only with a block of wood in there.** Put it in with pliers, 5 mm smaller than the opening. Switch off, then reach in. Afterwards take your hands out first, then pull the block out with pliers. The hand closes at once.
- **Nobody under the hand** or under a part that it carries. The foot is printed plastic, and nothing catches the hand if it breaks.

## At the bench

- **Glasses on** when a spring goes in or out, and in every brake test. Never look along a spring. Lock both spring cartridges of OLGA Link before you put them in or take them out.
- **Board first, then springs.** Plug the tested board into the motor before you release a spring or pull the fingers open, and connect it to nothing else. Without the board nothing slows the hand down. With it the hand should creep shut, but nobody has proven that yet.
- **Red is GND, gray is +24 V** in the robot cable. Wire by pin number, never by color: +24 V is pin 5, GND is pin 8. Measure, switch off, wait 10 seconds, then plug in. Do the same with the motor lead, where it is the other way round: red is plus.
- **Never 24 V together with a normal USB cable.** Take a cable with its 5 V wire cut, or a USB to RS485 adapter.
- **Close the hand before you plug in USB.** The board can restart, and then an open hand can snap shut.
- **Use a supply with a current limit.** The first run is without springs, the first brake test with weak springs. Only then all springs go in. OLGA Iris has no weak springs: its first brake test starts only 20 mm open.
- **Board dark and the hand warm?** Switch the 24 V off and pull the robot plug, hands away from the fingers. Do not look for the fault with the power on.

## On the robot

- **First make your own risk assessment,** for robot, hand, part and place together.
- Switch the tool power off before you put the hand on, take it off or change a finger. Put the part down and close the hand first.
- Set [the lowest force limit that your robot offers](docs/safety_details.md#the-lowest-force-limit). Begin at 10 % speed against soft foam, one hand on the stop button, nobody else in reach.
- Touch a part with **30 N or less** when only one finger may touch it first, with OLGA Iris **20 N or less**. One finger that touches alone gets twice the force you ask for, on OLGA Iris three times. Never close OLGA Iris on a fixed part that only one finger can reach. Load a fingertip with at most 50 N from the side.
- After every bump look at the foot, its four side screws and the printed body. With a crack or a white line the hand comes off the robot.
- Open OLGA Iris only about 10 mm wider than the part. If it ever snaps shut, look at its three arms and at the teeth of all three sectors before you go on.
- If the hand reports a broken brake, or the board gives no answer for about 4 s, switch the 24 V off at once. Support the part from below, hands away from the fingers.

## How heavy a part may be

Every emergency stop of a UR e-Series cuts the power of the hand. Then only the springs hold the part. OLGA Link should keep 0.5 to 0.9 kg at most, OLGA Rail 0.3 to 0.7 kg and OLGA Iris only 0.1 to 0.5 kg, it depends on [size and surface](docs/safety_details.md#heaviest-part-after-a-power-cut). Plan with half of that until you have tried your own part. Your arm may [allow less](docs/how_it_works/robot_interfaces.md#loads-on-the-robot-flange).

## What it is not

Not certified, not sealed against liquids, and not rated for work near people, also not on a robot that is. The rules of the robot maker come first.

[All dangers, numbers and rarer cases](docs/safety_details.md) · [Start here](START_HERE.md)

<!-- source: docs/safety_details.md -->
