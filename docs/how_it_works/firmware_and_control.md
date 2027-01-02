# Firmware and control

The firmware is the program on the board. It finds the part, sets the force, watches the heat of the motor, and never starts a move by itself after power on. All three hands use the same firmware.

> **Status: CAD and design complete, initial prototyping underway. The firmware ran only on a PC with a simulated motor. Every number here is calculated.**

| | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Force you can ask for, each finger | 5 to 100 N | 5 to 100 N | 5 to 100 N, but it gives 22 N at most on a thin part and 50 N on the widest |
| Force it may hold for hours | <!--=link.hours_wide_N-->35<!--/--> to <!--=link.hours_high_N-->60<!--/--> N | <!--=rail.hours_low_N-->62<!--/--> to <!--=rail.hours_high_N-->80<!--/--> N | <!--=iris.hours_low_N-->22<!--/--> to <!--=iris.hours_high_N-->46<!--/--> N |
| Speed of each finger | 10 to 125 mm/s | 10 to 125 mm/s | 10 to 99 mm/s, at most 63 at 120 mm |
| Motor turn for a full stroke | <!--=link.motor_turn_deg-->262<!--/--> degrees | <!--=rail.motor_turn_deg-->334<!--/--> degrees | <!--=iris.motor_turn_deg-->289<!--/--> degrees |
| Where the open hand waits | parked, or at <!--=link.wait_opening_mm-->60<!--/--> mm or less | at <!--=rail.wait_opening_mm-->90<!--/--> mm or less | at 12 mm or less, or about 10 mm wider than the next part |

<!-- source: software/ros2/cobot_gripper_driver/config/gripper.yaml, speed and force. Speed of OLGA Iris: its motor turns at 50 rpm at most, software/firmware_ak/CONTROL.md -->

[Load the firmware](../../software/firmware_ak/README.md) · [How the control works, in detail](../../software/firmware_ak/CONTROL.md) · [Commands for the robot](../../software/registers/README.md) · [Electronics](electronics_and_power.md)

All forces on this page are for each finger, not for all of them together.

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

| Speed at the touch, 10 N asked | Peak, OLGA Link | Peak, OLGA Rail | Peak, OLGA Iris |
|---|---|---|---|
| 25 mm/s | <!--=link.touch_25_N-->10<!--/--> N | <!--=rail.touch_25_N-->10<!--/--> N | <!--=iris.touch_25_N-->10<!--/--> N |
| 50 mm/s | <!--=link.touch_50_N-->12<!--/--> N | <!--=rail.touch_50_N-->14<!--/--> N | <!--=iris.touch_50_N-->13<!--/--> N |
| 100 mm/s | <!--=link.touch_100_N-->21<!--/--> N | <!--=rail.touch_100_N-->24<!--/--> N | <!--=iris.touch_100_N-->24<!--/--> N |

OLGA Iris reaches only 88 mm/s on the 60 mm part of this test.

<!-- source: dev/tests/expected.json peak_25, peak_50, peak_100: simulated, hard block, mean of six touches -->

Two limits of this method:

- **Friction hides small forces.** Below about 16 N (Rail) or 20 N (Link) do not trust the number. OLGA Iris works from 5 N on.
- **It is only as good as the current signal.** If the real motor is noisier than expected, the hand may stop in the air. [T03](../../dev/tests/protocols/1_before_power.md#t03-noise-of-the-current-and-speed-signal) measures the noise and [T18](../../dev/tests/protocols/5_speed_and_heat.md#t18-false-contacts) counts false stops.

<!-- source: software/firmware_ak/CONTROL.md, contact rule and smallest useful force -->

## How the force follows the opening

You ask for 40 N. The motor adds only what the springs do not already give. Both change with the opening, so the firmware carries a table for each hand: opening for each motor angle, spring force, and the highest torque allowed. The table is made from the CAD.

| Opening | 0 / 40 / 70 / 100 / 140 mm |
|---|---|
| OLGA Link, for hours | <!--=link.hours_curve_N-->60 / 54 / 50 / 45 / 35<!--/--> N |
| OLGA Rail, for hours | <!--=rail.hours_curve_N-->62 / 71 / 78 / 80 / 80<!--/--> N |
| OLGA Iris, for hours | <!--=iris.hours_curve_N-->22 / 23 / 26 / 31 / 41<!--/--> N |

**OLGA Rail** has a gear and racks, so its leverage is the same everywhere. **OLGA Iris** has a gear and swinging arms, so its leverage changes only a little. The more it opens, the more its springs help, and it grips wide parts hardest. **OLGA Link** has a curved cam. Near fully open the cam is round and the motor cannot press any more. Its motor grips parts up to <!--=link.grip_wide_mm-->134<!--/--> mm. On wider parts only the springs press, with about <!--=link.springs_open_N-->49<!--/--> N.

If you ask for more than is possible, the hand grips with what it has and sets the flag "limited". Read that flag before you lift something heavy.

## The heat account

The motor sits in a printed body, and the body must stay below 60 °C. The motor does not report the temperature of its winding over CAN, so the firmware keeps an account. Holding pays in, resting takes out.

- At 85 % it warns.
- From 90 % a strong grip slowly gets weaker. It falls to what the hand can hold without a time limit, at most about 1 N in 0.1 s.
- It never opens or closes because of heat.

At 100 N on a 60 mm part the warning comes after 1.3 minutes on OLGA Rail and 3.3 minutes on OLGA Link (simulated). In the end 88 N (Rail) or 82 N (Link) are left. The grip of OLGA Iris stays as strong as it was.

A stronger grip than the plastic or the motor can take in the long run sets a second flag after 30 minutes. So for hours ask for:

| | Each finger, for hours |
|---|---|
| OLGA Rail | 60 N or less |
| OLGA Link, parts up to 100 mm | 45 N or less |
| OLGA Link, wider parts | 35 N or less |
| OLGA Iris | 20 N or less |

Without power the springs of OLGA Link press a part wider than 100 mm with 43 to 49 N, a little more than our limit for the plastic for hours. So do not leave a wide part in the hand for many hours with the power off.

**On parts wider than 80 mm ask for 15 N or more** on OLGA Link and OLGA Rail. A weaker grip sounds gentle, but then the motor has to hold back the springs all the time and gets warm.

<!-- source: software/firmware_ak/CONTROL.md, section Heat. Room of 25 °C, simple model -->

## Waiting with open fingers

An open hand works against its springs all the time, and that warms the motor.

**OLGA Link can park.** Send it to 140 mm. The cam goes a few degrees past fully open. There its groove is round, so the springs cannot turn it back, and the motor switches off. A parked hand stays open, also without power. If it does not stay, the firmware tries three times and then holds the fingers with the motor.

**OLGA Rail and OLGA Iris cannot park.** Let OLGA Rail wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less. The motor of OLGA Iris stays cool at every opening, but a hand that stands wide open can snap shut, and that comes close to what its printed arms can take. So let it wait at 12 mm or less, or about 10 mm wider than the next part. If the robot power goes, both close.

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

You move the board and the motor from one hand to another, or you build a second hand:

1. Take everything out from between the fingers.
2. Type `home link`, `home rail` or `home iris` on the PC. **The fingers move.**
3. Watch it. The firmware compares the motor turn and the springs with the type you named. It refuses the wrong type with fault 13.
4. Change mass and tool center in the robot, see [robot interfaces](robot_interfaces.md#loads-on-the-robot-flange).

You do not load other firmware for this. If you only swap complete hands on one robot, each hand keeps its own homing. Then only step 4 is left.

Did you change the CAD of a drive? Run `calc.py --json` in the folder of the hand, then `python software/update_from_cad.py`, load the firmware and home again.

## Short peaks over the torque limit

In a wild mix of faults, restarts and commands the simulated motor passes its torque limit by up to about 0.9 N m, for a few milliseconds. So short a peak hardly turns the rotor, and the parts do not feel it. The tests accept it. See [what has only been simulated](../../software/README.md#what-has-only-been-simulated).
