# Firmware and control

The firmware is the program on the board. It finds the part, sets the force, watches the heat of the motor, and never starts a move by itself after power on. Both hands use the same firmware.

> **Status: CAD and design complete, initial prototyping underway. The firmware ran only on a PC with a simulated motor. Every number here is calculated.**

| | OLGA Link | OLGA Rail |
|---|---|---|
| Grip force without a time limit | <!--=link.grip_always_low_N-->65<!--/--> to <!--=link.grip_always_high_N-->70<!--/--> N, parts up to <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=rail.grip_always_low_N-->62<!--/--> to <!--=rail.grip_always_high_N-->80<!--/--> N |
| Force you can ask for | 5 to 100 N on each finger | 5 to 100 N on each finger |
| Speed of each finger | 10 to 125 mm/s | 10 to 125 mm/s |
| Motor turn for a full stroke | <!--=link.motor_turn_deg-->262<!--/--> degrees | <!--=rail.motor_turn_deg-->334<!--/--> degrees |
| Where the open hand waits | parked, or at <!--=link.wait_opening_mm-->60<!--/--> mm or less | at <!--=rail.wait_opening_mm-->90<!--/--> mm or less |

<!-- source: software/ros2/cobot_gripper_driver/config/gripper.yaml, speed and force -->

[Load the firmware](../../software/firmware_ak/README.md) · [How the control works, in detail](../../software/firmware_ak/CONTROL.md) · [Commands for the robot](../../software/registers/README.md) · [Electronics](electronics_and_power.md)

All forces on this page are for each finger, not for both together.

## The states

```mermaid
flowchart TB
  A[Start: motor off] -->|activate| B[Ready]
  A -->|home, once| C[Homing]
  C --> B
  B -->|go to| D[Moving]
  D -->|at target| B
  D -->|touches a part| E[Holding]
  E -->|open| D
  D --> F[Fault]
  E --> F
  F -->|clear, then activate| B
```

After power on the hand waits for you. It moves only after you activate it, and it holds only after it has touched something. A fault stops the pushing and stays until you clear it.

**Homing** means that the hand learns where closed and open are. It closes gently, opens to the stop, closes again and opens again. You start it yourself, once, with nothing between the fingers. The board remembers the result, so you do not repeat it after power off. Home again after you changed the motor, the fingers or the pads.

## How it finds a part without a force sensor

It watches the motor current.

1. The firmware knows how much torque a move should need at this opening, with springs and friction.
2. It compares that with the current the motor reports.
3. The pads touch a part. The motor suddenly needs more current than planned.
4. If the extra is worth more than 4 N on a finger for 2 ms, the firmware calls it a contact.

The motor then changes from "move" to "press" and raises the force to what you asked for. The grip is steady after about half a second. If the part slips away and the fingers close 1.5 mm further, the hand reports "part lost" and closes again gently.

**Tell the hand how wide your part is.** Then it moves fast and slows down shortly before the part. Without the width it closes slowly all the way. The faster the fingers touch, the higher the first peak:

| Speed at the touch, 10 N asked | Peak, OLGA Link | Peak, OLGA Rail |
|---|---|---|
| 25 mm/s | 10 N | 10 N |
| 50 mm/s | 13 N | 14 N |
| 100 mm/s | 21 N | 25 N |

<!-- source: dev/tests/expected.json peak_25, peak_50, peak_100 -->

Two limits of this method:

- **Friction hides small forces.** Below about 16 N (Rail) or 20 N (Link) do not trust the number.
- **It is only as good as the current signal.** If the real motor is noisier than expected, the hand may stop in the air. [T03](../../dev/tests/protocols/1_before_power.md#t03-noise-of-the-current-and-speed-signal) measures the noise and [T18](../../dev/tests/protocols/5_speed_and_heat.md#t18-false-contacts) counts false stops.

<!-- source: software/firmware_ak/CONTROL.md, contact rule and smallest useful force -->

## How the force follows the opening

You ask for 40 N. The motor adds only what the springs do not already give. Both change with the opening, so the firmware carries a table for each hand: opening for each motor angle, spring force, and the highest torque allowed. The table is made from the CAD.

| Opening | 0 / 40 / 70 / 100 / 140 mm |
|---|---|
| OLGA Link, no time limit | <!--=link.grip_always_curve_N-->68 / 69 / 70 / 70 / 49<!--/--> N |
| OLGA Rail, no time limit | <!--=rail.grip_always_curve_N-->62 / 71 / 78 / 80 / 80<!--/--> N |

**OLGA Rail** has gears, so its leverage is the same everywhere. **OLGA Link** has a curved cam. Near fully open the cam is round and the motor cannot press any more. Its motor grips parts up to <!--=link.grip_wide_mm-->134<!--/--> mm. On wider parts only the springs press, with about <!--=link.springs_open_N-->49<!--/--> N.

If you ask for more than is possible, the hand grips with what it has and sets the flag "limited". Read that flag before you lift something heavy.

## The heat account

The motor sits in a printed body, and the body must stay below 60 °C. The motor does not report the temperature of its winding over CAN, so the firmware keeps an account. Holding pays in, resting takes out.

- At 85 % it warns.
- From 90 % a strong grip slowly gets weaker. It falls to what the hand can hold without a time limit, at most about 1 N in 0.1 s.
- It never opens or closes because of heat.

For grips longer than a minute use 60 N or less. At 100 N on a 60 mm part the warning comes after about one minute on OLGA Rail and about 3.5 minutes on OLGA Link. In the end 88 N (Rail) or 82 N (Link) are left.

<!-- source: software/firmware_ak/CONTROL.md, section Heat. Room of 25 °C, simple model -->

## Waiting with open fingers

An open hand works against its springs all the time, and that warms the motor.

**OLGA Link can park.** Send it to 140 mm. The cam goes a few degrees past fully open. There its groove is round, so the springs cannot turn it back, and the motor switches off. A parked hand stays open, also without power. If it does not stay, the firmware tries three times and then holds the fingers with the motor.

**OLGA Rail cannot park.** Let it wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less. If the robot power goes, it closes.

Call `park` in your program before a long break, before you switch the robot off, and before you press the stop button on purpose. Nobody knows yet if a hard bump can close a parked hand. [T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass) checks it, so keep your hands out of a parked hand too.

## What it never does

- It never moves after power on, after a restart or when the 24 V come back. Only the springs can move the fingers then.
- It never homes by itself.
- It never lets go because the motor is warm.
- It never pushes when it should only brake.
- It never sends an old command again after a broken connection.
- It never uses a damaged record from its memory.

These rules are for your program. They do not make the hand a safety device: if the motor or its driver fails, the springs still close the fingers.

## Change the hand type

You move the board and the motor from one hand to the other, or you build the second hand:

1. Take everything out from between the fingers.
2. Type `home link` or `home rail` on the PC. **The fingers move.**
3. Watch it. The firmware compares the motor turn and the springs with the type you named. It refuses the wrong type with fault 13.
4. Change mass and tool center in the robot, see [robot interfaces](robot_interfaces.md#loads-on-the-robot-flange).

You do not load other firmware for this. If you only swap complete hands on one robot, each hand keeps its own homing. Then only step 4 is left.

Did you change the CAD of a drive? Run `calc.py --json` in the folder of the hand, then `python software/update_from_cad.py`, load the firmware and home again.

## Short peaks over the torque limit

In a wild mix of faults, restarts and commands the simulated motor passes its torque limit by up to about 0.9 N m, for a few milliseconds. So short a peak hardly turns the rotor, and the parts do not feel it. The tests accept it. See [what has only been simulated](../../software/README.md#what-has-only-been-simulated).
