<!-- written by python tools/results.py, do not edit by hand -->
# Control and electronics

> **Status: designed, not built, not tested.** Everything here is calculated or simulated. Nothing was measured on a real hand.

[All results](README.md) · [Simulation](../../simulation/README.md) · [Test plan](../../tests/README.md)

The real control program ran against a calculated hand in the computer. So we could try things that would hurt a real one: hard contact, a power cut, a broken wire.

| Question | State |
|---|---|
| [How hard is the first touch?](#how-hard-is-the-first-touch) | older parts |
| [Does the hand grip as hard as we ask?](#does-the-hand-grip-as-hard-as-we-ask) | older parts |
| [What does the brake on the board do when the power goes away?](#what-does-the-brake-on-the-board-do-when-the-power-goes-away) | final |
| [Is the board drawn without a mistake?](#is-the-board-drawn-without-a-mistake) | still to do |
| [Does the control program do what it should?](#does-the-control-program-do-what-it-should) | still to do |
| [Does the software get through a whole day?](#does-the-software-get-through-a-whole-day) | still to do |
| [Do the models for robot programs move like the hands?](#do-the-models-for-robot-programs-move-like-the-hands) | older parts |

<!-- made from contact_peak=6d63b0d79ceb:older_parts -->
## How hard is the first touch?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: a hard block of 40 mm between the fingers, three closing speeds.

Command: `python tests/update_expected.py`. Older run: [expected.json](../../tests/expected.json)

More: [the control program](../../software/firmware_ak/CONTROL.md), [test: force](../../tests/protocols/4_force.md).

<!-- made from force_asked=6d63b0d79ceb:older_parts -->
## Does the hand grip as hard as we ask?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: the asked force, on a hard block of 40 mm.

Command: `python tests/update_expected.py`. Older run: [expected.json](../../tests/expected.json)

More: [the control program](../../software/firmware_ak/CONTROL.md), [test: force](../../tests/protocols/4_force.md).

<!-- made from brake=2ea55fd82980:final -->
## What does the brake on the board do when the power goes away?

State: **final.**

**For a builder:** With the brake an open hand closes in 1.0 to 1.4 s. That is slower, but it can still pinch you. Without it the hand shuts in 0.13 s.

**The weak point:** when the robot power stays on and only the motor driver is dead, the brake does not work. The fingers then still reach 289 mm/s, and the hand is closed after 0.25 s. Never put a finger into an open hand that has power.

This study uses springs of 60 N open and 25 N closed. The springs of today push with 49 N (OLGA Link) and 55 N (OLGA Rail) when the hand is wide open. So take the times of this chart only as a rough guide. The numbers for each hand are on the page [grip and motion](grip_and_motion.md#what-happens-when-the-power-goes-away).

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/brake_speed_dark.svg">
  <img src="img/brake_speed_light.svg" width="520" alt="Speed of a finger at the end: No brake, no clamp diode 969 mm/s; Only the clamp diode helps 307 mm/s; Brake works, switches early 44 mm/s; Brake works, switches late 63 mm/s; 24 V stay on, motor driver dead 289 mm/s.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/brake_voltage_dark.svg">
  <img src="img/brake_voltage_light.svg" width="520" alt="Highest voltage on the board: No brake, no clamp diode 101 V; Only the clamp diode helps 31 V; Brake works, switches early 3 V; Brake works, switches late 5 V; 24 V stay on, motor driver dead 29 V.">
</picture>
</p>

**How far to trust it:** Weak until somebody has tested it. We guess that the dead motor feeds its own plug like a simple rectifier. If it does not, there is no brake at all. A multimeter shows it in some minutes.

<details><summary>All numbers of the charts</summary>

| Case | Closed after | Speed at the end | Highest current | Highest voltage | Heat in the switch | Heat in the resistor |
|---|---|---|---|---|---|---|
| No brake, no clamp diode | 0.13 s | 969 mm/s | 0.00 A | 101.4 V | 0.00 J | 0.00 J |
| Only the clamp diode helps | 0.24 s | 307 mm/s | 0.97 A | 30.6 V | 0.00 J | 0.00 J |
| Brake works, switches early | 1.37 s | 44 mm/s | 1.04 A | 2.6 V | 1.68 J | 0.73 J |
| Brake works, switches late | 1.00 s | 63 mm/s | 1.04 A | 4.6 V | 2.64 J | 0.54 J |
| 24 V stay on, motor driver dead | 0.25 s | 289 mm/s | 0.98 A | 28.6 V | 4.30 J | 0.11 J |

</details>

<details><summary>The moment when the robot cable is pulled</summary>

| Capacitors on the board | Highest current | Highest power in the resistor | Heat in the resistor |
|---|---|---|---|
| 100 uF, the one on the board | 21 A | 460 W, for less than 1 ms | 25 mJ |
| 320 uF, with a guess for the motor | 21 A | 460 W, for less than 2 ms | 81 mJ |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Hand wide open, strong springs, motor driver without power. Then the springs turn the motor, and the motor makes current |
| **Settings** | Round numbers for the springs, not the parts of today:  60 N open and 25 N closed for each finger. Brake resistor 1 ohm. The switch of the brake starts at 2 V (early) or 4 V (late), as its data sheet says |
| **Number of runs** | 5 cases |
| **State** | Final. Does not depend on the parts. |
| **Result of** | 2026-12-25 |
| **Program** | [brake_sim.py](../../electrical/olga_board/design/brake_sim.py). It is fast, so this page runs it itself |
| **Raw data** | [brake_sim.py](../../electrical/olga_board/design/brake_sim.py) |
| **Make it again** | `python electrical/olga_board/design/brake_sim.py` |

</details>

More: [the circuit](../../electrical/olga_board/README.md), [test: brake](../../tests/protocols/2_brake_and_size.md).

<!-- made from board_checks=none:still_to_do -->
## Is the board drawn without a mistake?

State: **still to do.**

What will be tried: distances, connections and the rules of the board maker. The check prints its result and writes no file.

Command: `python electrical/olga_board/design/check.py`

More: [the board](../../electrical/olga_board/README.md).

<!-- made from firmware_tests=none:still_to_do -->
## Does the control program do what it should?

State: **still to do.**

What will be tried: every function of the control program, also with random messages and lost messages. The tests print their result and write no file.

Command: `python software/firmware_ak/tools/run_tests.py`

More: [the tests](../../software/firmware_ak/README.md).

<!-- made from working_day=none:still_to_do -->
## Does the software get through a whole day?

State: **still to do.**

What will be tried: a long working day with faults, robot program and hand together. The program prints its result and writes no file.

Command: `python software/day/day.py`

More: [what has only been simulated](../../software/README.md#what-has-only-been-simulated).

<!-- made from robot_models.link=e97bafbef782:older_parts robot_models.rail=59c41b0bf96c:older_parts -->
## Do the models for robot programs move like the hands?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: mass, stroke, grip force and tool point of the model files.

Command: `python mechanical/cadkit/export_robot.py link`<br>`python mechanical/cadkit/export_robot.py rail`. Older run: [link_tests.csv](../../simulation/robots/results/link_tests.csv), [link_force.csv](../../simulation/robots/results/link_force.csv), [link_frames.csv](../../simulation/robots/results/link_frames.csv), [rail_tests.csv](../../simulation/robots/results/rail_tests.csv), [rail_force.csv](../../simulation/robots/results/rail_force.csv), [rail_frames.csv](../../simulation/robots/results/rail_frames.csv)

More: [the models](../../simulation/robots/README.md).

<!-- text 9be229755fb7 -->
