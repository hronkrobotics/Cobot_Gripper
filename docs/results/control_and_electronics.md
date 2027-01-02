<!-- written by python dev/tools/results.py, do not edit by hand -->
# Control and electronics

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

The real control program ran against a calculated hand in the computer. So we could try things that would hurt a real one: hard contact, a power cut, a broken wire.

| Question | State |
|---|---|
| [How hard is the first touch?](#how-hard-is-the-first-touch) | final |
| [Does the hand grip as hard as we ask?](#does-the-hand-grip-as-hard-as-we-ask) | final |
| [What does the brake on the board do when the power goes away?](#what-does-the-brake-on-the-board-do-when-the-power-goes-away) | older parts |
| [Is the board drawn without a mistake?](#is-the-board-drawn-without-a-mistake) | final |
| [Do the programs do what they should?](#do-the-programs-do-what-they-should) | final |
| [Does the software get through a whole day?](#does-the-software-get-through-a-whole-day) | final |
| [Do the models for robot programs move like the hands?](#do-the-models-for-robot-programs-move-like-the-hands) | final |

<!-- made from contact_peak=d669cef67eab:final -->
## How hard is the first touch?

State: **final.**

**For a builder:** Close with 25 mm/s or slower when a part breaks easily: then the first touch is not much harder than the force that you ask for. At 100 mm/s it reaches 21 N (OLGA Link), 24 N (OLGA Rail) and 24 N (OLGA Iris) instead of 10 N, because the turning motor cannot stop at once. The program sees the touch and lets the force down again.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/contact_peak_dark.svg">
  <img src="img/contact_peak_light.svg" width="520" alt="Highest force at the first touch when 10 N are asked. Fingers close with 25 mm/s: OLGA Link 10.3 N, OLGA Rail 10.4 N, OLGA Iris 10.2 N; Fingers close with 50 mm/s: OLGA Link 12.4 N, OLGA Rail 14.0 N, OLGA Iris 12.8 N; Fingers close with 100 mm/s: OLGA Link 20.9 N, OLGA Rail 24.4 N, OLGA Iris 24.5 N.">
</picture>
</p>

**How far to trust it:** The control program is the real one. The motor is calculated, and nobody knows yet how much noise its signals have. Soft pads make the peak smaller.

<details><summary>All numbers of the chart</summary>

| Speed of a finger | OLGA Link, middle | OLGA Rail, middle | OLGA Iris, middle | OLGA Link, worst | OLGA Rail, worst | OLGA Iris, worst |
|---|---|---|---|---|---|---|
| 25 mm/s | 10.3 N | 10.4 N | 10.2 N | 10.4 N | 10.5 N | 10.3 N |
| 50 mm/s | 12.4 N | 14.0 N | 12.8 N | 12.9 N | 14.7 N | 13.5 N |
| 100 mm/s | 20.9 N | 24.4 N | 24.5 N | 21.9 N | 25.3 N | 25.3 N |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | A hard block of 40 mm between the fingers, three closing speeds |
| **Settings** | The rule that slows the fingers for a small force is switched off here, to see the bare peak. Fingers of 20 N/mm, no noise on the signals |
| **Number of runs** | 6 touches for each speed and hand |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `01f00e5d` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [the control program](../../software/firmware_ak/CONTROL.md), [test: force](../../dev/tests/protocols/4_force.md).

<!-- made from force_asked=d669cef67eab:final -->
## Does the hand grip as hard as we ask?

State: **final.**

**For a builder:** In the simulation you get the force that you ask for: 10.4 N on OLGA Link, 10.5 N on OLGA Rail and 10.3 N on OLGA Iris for 10 N. On a real hand expect every grip to be up to 3.9 N (OLGA Link), 4.9 N (OLGA Rail) or 2.8 N (OLGA Iris) higher or lower, because friction holds back a part of the force. We measure no force: the hand works it out from the current of the motor.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/force_asked_dark.svg">
  <img src="img/force_asked_light.svg" width="520" alt="10 N asked: OLGA Link gives 10.4 N, OLGA Rail gives 10.5 N, OLGA Iris gives 10.3 N.">
</picture>
</p>

**How far to trust it:** Weak until a real hand has pressed on a scale. If the torque for each ampere is wrong, all forces are wrong by about the same share. One setting in the program corrects that after the first measurement.

<details><summary>All numbers, and where each one comes from</summary>

|  | OLGA Link | OLGA Rail | OLGA Iris | Kind |
|---|---|---|---|---|
| Force that comes out when 10 N are asked for | 10.4 N | 10.5 N | 10.3 N | simulated |
| Measured force divided by asked force, slope of the line | 1.00 | 1.00 | 1.00 | written in the description of the control program |
| Scatter of the force, 2 x standard deviation | 3.9 N | 4.9 N | 2.8 N | our guess |
| Largest difference of the force between the openings | 10 % | 10 % | 10 % | our guess |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The asked force, on a hard block of 40 mm |
| **Settings** | No noise on the signals. The torque for each ampere is the value from the motor maker |
| **Number of runs** | 6 touches for each hand |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `01f00e5d` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [the control program](../../software/firmware_ak/CONTROL.md), [test: force](../../dev/tests/protocols/4_force.md).

<!-- made from brake=cb2056dc0a1f:older_parts -->
## What does the brake on the board do when the power goes away?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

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
| **State** | Made with older parts. The springs in this study are round numbers, 60 N open and 25 N closed, not the springs of today |
| **Result of** | 2026-12-25 |
| **Program** | [brake_sim.py](../../electrical/olga_board/design/brake_sim.py). It is fast, so this page runs it itself |
| **Raw data** | [brake_sim.py](../../electrical/olga_board/design/brake_sim.py) |
| **Make it again** | `python electrical/olga_board/design/brake_sim.py` |

</details>

More: [the circuit](../../electrical/olga_board/README.md), [test: brake](../../dev/tests/protocols/2_brake_and_size.md).

<!-- made from board_checks=c2362b79e7f4:final -->
## Is the board drawn without a mistake?

State: **final.**

**For a builder:** All checks passed. The drawing, the parts list and the wiring table say the same. The board still has to be made and measured.

**How far to trust it:** The checks read the drawing of the board. They find a wrong connection or a too small distance. They do not show that the circuit works: no board was made yet.

<details><summary>All 52 checks</summary>

| Group | Check | Value | Result |
|---|---|---|---|
| gerber | every net joined, no shorts (wires fitted) | 29 of 29 nets | passed |
| gerber | each wire W1 to W8 is needed, none is missing | 8 gaps, 8 wires | passed |
| gerber | every plated hole has a pad on both sides | 119 holes | passed |
| drill | part holes match board.py and sit on the 2.54 mm grid | 119 holes, grid offset 5.79 / 3.41 mm | passed |
| drill | four M2 holes | 2.2 mm at 2/1.8, 68/1.8, 2/48.2, 68/48.2 | passed |
| rules | copper gap at least 0.50 mm | smallest 0.54 mm, 24 V nets to others 0.54 mm | passed |
| rules | 24 V supply at least 0.6 mm from logic copper, so never in the next hole | smallest 1.14 mm | passed |
| rules | copper ring at least 0.25 mm | smallest 0.45 mm | passed |
| rules | part holes are 1.1 mm | [1.1] mm | passed |
| rules | track width per net class | 0.8 mm x 81, 1.5 mm x 46 | passed |
| rules | outline is 70 x 50 mm | 70 x 50 mm | passed |
| rules | copper to board edge at least 0.5 mm | smallest 2.41 mm | passed |
| rules | copper clear of the 4.5 mm screw heads | closest copper 3.37 mm from a screw centre | passed |
| rules | hole to hole at least 0.5 mm | smallest 1.44 mm | passed |
| rules | solder mask open on pads only |  | passed |
| rules | silkscreen clear of pads and inside the board | closest 0.15 mm | passed |
| rules | no printed text over another text | 181 texts | passed |
| kicad_pcb | pads: position and net match board.py | 119 pads | passed |
| kicad_pcb | every net joined, no shorts (wires fitted) | 29 nets | passed |
| kicad_pcb | track nets match the copper they touch | 127 tracks | passed |
| kicad_pcb | outline and mounting holes |  | passed |
| kicad_pcb | same copper as the Gerbers | 1110 mm2 on the bottom | passed |
| kicad_sch | netlist matches board.py | 29 nets, 117 pins | passed |
| kicad_sch | no loose wires, labels or missing junctions | 110 wires | passed |
| kicad_sch | same parts, values and footprints as the board, and linked | 41 symbols | passed |
| kicad_sch | every footprint is in olga.pretty | 32 footprints | passed |
| kicad_sch | no text over text or wires, fits A4 | 317 texts | passed |
| parts | outlines do not overlap, only low parts under modules | 33 parts | passed |
| parts | clear of screw heads and inside the board | nothing looks over an edge | passed |
| parts | nothing taller than 12 mm | U1 11.6, U3 10.2, J2 9.8, J1 9.8, C1 9.0 | passed |
| parts | uncut legs stay below 3 mm under the board | SW1 1.9, J2 1.8, J1 1.8, all others are cut to 2 mm | passed |
| parts | the plugs have different pin counts, so none fits a wrong header | J1 4 pins, J2 6 pins | passed |
| parts | every lead fits a 1.1 mm hole | thickest 1.01 mm (J2) | passed |
| parts | wires are straight, cross nothing and run under no part body | 8 wires of 1.6 mm, 1 pass between the socket rows of a module. To pass a part, push: W1 0.05 mm to column A | passed |
| room | 0.8 mm air above every part, with its plug, in all three hands | least air: U1 1.5, J1 2.0, R1 2.2, U3 2.9, J2 3.3 | passed |
| room | 0.2 mm air beside every part, to all that is lower than its top | least: Q1 0.24, J2 0.44, D1 0.60, R10 0.60, counted to the edge of a 1 mm cell | passed |
| room | the board slides in: nothing low outside x 32.6, nothing at all outside 34.0 | widest low part: J2 at x 31.56 | passed |
| room | corners free for the rails and posts, 4.0 mm around each screw | closest: D1 4.98 mm | passed |
| room | nothing over the edges, no solder joint on the ledges below | joints reach x 30.2 and y 22.6 | passed |
| room | 15 mm free above the pins of J1 and J2, so the wires go straight up | lowest 15.2 mm at J1 A5 | passed |
| jlcpcb | zip holds the nine files of the folder | 35 kB | passed |
| jlcpcb | BOM and position files list every part once | 27 lines, 31 parts | passed |
| docs | the wiring table alone gives the same netlist as the board | 135 steps, 320 pieces between neighbour holes | passed |
| docs | tables in README.md are up to date | 7 tables | passed |
| electric | track current below 70 % of the 10 C limit | 1.5 mm: 3.2 A, 0.8 mm: 2.0 A | passed |
| electric | 24 V reads below 3.1 V and a 20 % high supply still fits | 24 V gives 2.18 V (1.99 to 2.39 with 5 % parts), 28.8 V gives 2.62 V | passed |
| electric | R1 stays below 60 % of its 0.25 W | 0.10 W at 24 V, 0.15 W at 28.8 V | passed |
| electric | sensor pull-ups inside the 3 mA of I2C | 0.7 mA each, fitted here only | passed |
| electric | motor plug: 2 A over two contacts of 3 A each (JST, 22 AWG) | 1.0 A per contact | passed |
| electric | RS485 driver stays off at boot | DE at most 0.32 V with 30 uA leakage, the chip needs over 2 V to send and calls below 0.8 V low | passed |
| electric | LED current inside the pin limit | 1.4 mA | passed |
| electric | 24 V drop in the copper below 0.1 V at 0.6 A | 25 mV over all 127 mm of 24 V track | passed |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Distances, connections, heat, room in all three hands and the rules of the board maker |
| **Number of runs** | 52 checks |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `131d054d` |
| **Program** | [check.py](../../electrical/olga_board/design/check.py) |
| **Raw data** | [software_tests.json](../../dev/tests/software_tests.json) |
| **Make it again** | `python electrical/olga_board/design/check.py` |

</details>

More: [the board](../../electrical/olga_board/README.md).

<!-- made from firmware_tests=c2362b79e7f4:final -->
## Do the programs do what they should?

State: **final.**

**For a builder:** 776 tests passed and 0 failed: 599 for the PC and robot programs and 177 for the firmware. That is every test there is. Run them again when you have changed something, before you load the program into a board.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/software_tests_dark.svg">
  <img src="img/software_tests_light.svg" width="520" alt="All 776 tests passed. registers: 26; Python and command line: 260; Universal Robots: 128; Dobot: 102; ROS 2 driver: 83; firmware: 177.">
</picture>
</p>

**How far to trust it:** The hand and the robot are calculated in these tests. They show that the programs follow their own rules. They do not show that a real motor, cable or robot does the same.

<details><summary>All groups</summary>

| Group | Programs | Passed | Failed | Time |
|---|---|---:|---:|---|
| registers | PC and robot programs | 26 | 0 | 6 s |
| Python and command line | PC and robot programs | 260 | 0 | 140 s |
| Universal Robots | PC and robot programs | 128 | 0 | 14 s |
| Dobot | PC and robot programs | 102 | 0 | 95 s |
| ROS 2 driver | PC and robot programs | 83 | 0 | 84 s |
| firmware | firmware | 177 | 0 | 258 s |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The control program of the hand, the register table, the PC program, the programs for Universal Robots and Dobot and the ROS 2 node, also with random messages and lost messages |
| **Number of runs** | 776 tests in 6 groups |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `1928d788` |
| **Program** | [test.py](../../software/test.py) |
| **Raw data** | [software_tests.json](../../dev/tests/software_tests.json) |
| **Make it again** | `python software/test.py --all` |

</details>

More: [the tests](../../software/firmware_ak/README.md).

<!-- made from working_day=c2362b79e7f4:final -->
## Does the software get through a whole day?

State: **final.**

**For a builder:** The day was played 21 times, each of the three hands with every program that can drive it: Python over three kinds of connection, both Dobot programs, Universal Robots and ROS 2. After each step we compared what the program believes with what the simulated fingers do, 11,649 times in all. The two always agreed.

**How far to trust it:** The day is made up, and the motor in it is calculated. A real day has dust, heat and people.

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | A simulated working day with 50 picks and many faults: power cuts, a part that slips away, a cut data line, a hot board, a broken brake, two programs at once |
| **Number of runs** | 21 days |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2027-01-02, check number of the parts `1928d788` |
| **Program** | [day.py](../../software/day/day.py) |
| **Raw data** | [software_tests.json](../../dev/tests/software_tests.json) |
| **Make it again** | `python software/day/day.py` |

</details>

More: [what was tested, and how](../../software/day/README.md).

<!-- made from robot_models.link=36e018b9aa82:final robot_models.rail=b27b85dd7c67:final robot_models.iris=579e068bdca4:final -->
## Do the models for robot programs move like the hands?

State: **final.**

**For a builder:** The model of OLGA Link passed all checks, so you can plan movements and grip forces with it.


The model of OLGA Rail passed all checks, so you can plan movements and grip forces with it.


The model of OLGA Iris passed all checks, so you can plan movements and grip forces with it.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/robot_models_link_dark.svg">
  <img src="img/robot_models_link_light.svg" width="520" alt="Model of OLGA Link: all 32 checks passed. Largest difference between asked and simulated force: part of 10 mm 1.2 N; part of 50 mm 0.4 N; part of 100 mm 0.3 N; part of 130 mm 0.3 N. Limit 5 N.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/robot_models_rail_dark.svg">
  <img src="img/robot_models_rail_light.svg" width="520" alt="Model of OLGA Rail: all 31 checks passed. Largest difference between asked and simulated force: part of 10 mm 0.0 N; part of 50 mm 0.0 N; part of 100 mm 0.0 N; part of 130 mm 0.0 N. Limit 5 N.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/robot_models_iris_dark.svg">
  <img src="img/robot_models_iris_light.svg" width="520" alt="Model of OLGA Iris: all 32 checks passed. Largest difference between asked and simulated force: part of 10 mm 0.0 N; part of 50 mm 0.0 N; part of 100 mm 0.0 N; part of 130 mm 0.0 N. Limit 5 N.">
</picture>
</p>

**How far to trust it:** This compares the model files with the CAD and with the table of forces, not with a real hand. Friction in the hand is only partly in the models.

<details><summary>All checks of OLGA Link</summary>

| Check | Value | Unit | Limit | Result |
|---|---|---|---|---|
| MuJoCo frames, joints on their curves, 21 openings | 3.39e-07 | mm | 0.02 | ok |
| same, angle | 2.82e-06 | deg | 0.02 | ok |
| MuJoCo frames, driven by the motor alone, tips down, springs on | 0.0792 | mm | 0.2 | ok |
| same, angle | 0.0737 | deg | 0.2 | ok |
| URDF frames, 21 openings | 3.65e-07 | mm | 0.02 | ok |
| same, angle | 2.82e-06 | deg | 0.02 | ok |
| URDF joints besides the leading one: with mimic / published by the driver | 5 / 5 |  |  | no limit |
| mass of the MuJoCo model | 1.29e+03 | g | 1286.0 in the table | ok |
| mass of the URDF | 1.29e+03 | g | 1286.0 in the table | ok |
| meshes missing for the ROS paths | 0 |  | 0.0 | ok |
| biggest mesh file | 253 | kB | 300.0 | ok |
| all mesh files of this hand, they are in the repository | 1.69e+03 | kB | 2000.0 | ok |
| at rest, open 70 mm, step 1 ms: finger moves | 3.84e-09 | um | 1.0 | ok |
| holds a block with 60 N, step 1 ms: finger moves | 0.000325 | um | 2.0 | ok |
| force changes by | 1.18e-06 | N | 0.5 | ok |
| at rest, open 70 mm, step 2 ms: finger moves | 4.92e-09 | um | 1.0 | ok |
| holds a block with 60 N, step 2 ms: finger moves | 0.000961 | um | 2.0 | ok |
| force changes by | 4.54e-06 | N | 0.5 | ok |
| run time, holding a block, 1 ms step: times faster than real | 57 | x | over 1 | ok |
| pad force on a 50 mm block, 15 N commanded | 15.1 | N | 15.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm block, 30 N commanded | 30 | N | 30.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm block, 60 N commanded | 59.8 | N | 60.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm block, 90 N commanded | 89.6 | N | 90.0 +/- 10 % or 2 N | ok |
| largest difference to the command, blocks 10 to 130 mm | 1.21 | N | 5.0 | ok |
| largest difference right to left | 8.2e-07 | N | 5.0 | ok |
| part seen in the jaws (flag 2) | 16 of 16 |  | all | ok |
| dry friction could shift the real force by, at 50 mm | 2.95 | N | + or - | no limit |
| strongest grip of the model at 50 mm, motor torque 2.43 N m | 105 | N |  | no limit |
| same with 7 % lost between motor and pads | 100 | N |  | no limit |
| 1 kg block, 60 N on every pad, shaken with 1 g for 6 s: moved | 0.234 | mm | 1.0 | ok |
| 1 kg block, 45 N on every pad, shaken with 1 g for 6 s: moved | 0.257 | mm |  | no limit |
| 1 kg block, 30 N on every pad, shaken with 1 g for 6 s: moved | 0.281 | mm |  | no limit |
| grip that simple friction asks for at 1 g up and down (0.35) | 28 | N |  | no limit |
| 1 kg block hangs still at 12 N, simple friction asks for 14.0 N: slides in 1 s | 22.6 | mm | over 2 | ok |
| power cut with 1 kg at 60 N: force left after 2 s | 34.2 | N | 35.0 from the spring, friction left out | ok |
| the block moved | 0.0772 | mm | 1.0 | ok |
| power cut when parked at 140 mm: opening after 4 s | 140 | mm | stays over 139 | ok |
| power cut at 130 mm, empty, brake works: closed after 0.73 s in the full calculation, this model differs by | 0.029 | s | 0.05 | ok |
| top speed of one finger | 110 | mm/s |  | no limit |
| power cut at 130 mm, empty, 24 V stay on, only the motor driver is dead: closed after 0.18 s in the full calculation, this model differs by | 0.017 | s | 0.05 | ok |
| top speed of one finger | 463 | mm/s |  | no limit |
| power cut at 130 mm, empty, no brake at all, the dead motor does not feed its plug: closed after | 0.14 | s |  | no limit |
| top speed of one finger | 876 | mm/s |  | no limit |

</details>

<details><summary>All checks of OLGA Rail</summary>

| Check | Value | Unit | Limit | Result |
|---|---|---|---|---|
| MuJoCo frames, joints on their curves, 21 openings | 0 | mm | 0.02 | ok |
| same, angle | 1.91e-06 | deg | 0.02 | ok |
| MuJoCo frames, driven by the motor alone, tips down, springs on | 0.0141 | mm | 0.2 | ok |
| same, angle | 1.92e-06 | deg | 0.2 | ok |
| URDF frames, 21 openings | 2.51e-07 | mm | 0.02 | ok |
| same, angle | 2.06e-07 | deg | 0.02 | ok |
| URDF joints besides the leading one: with mimic / published by the driver | 2 / 0 |  |  | no limit |
| mass of the MuJoCo model | 1.4e+03 | g | 1399.2 in the table | ok |
| mass of the URDF | 1.4e+03 | g | 1399.2 in the table | ok |
| meshes missing for the ROS paths | 0 |  | 0.0 | ok |
| biggest mesh file | 288 | kB | 300.0 | ok |
| all mesh files of this hand, they are in the repository | 1.64e+03 | kB | 2000.0 | ok |
| at rest, open 70 mm, step 1 ms: finger moves | 4.21e-09 | um | 1.0 | ok |
| holds a block with 60 N, step 1 ms: finger moves | 7.11e-12 | um | 2.0 | ok |
| force changes by | 1.89e-11 | N | 0.5 | ok |
| at rest, open 70 mm, step 2 ms: finger moves | 1.69e-08 | um | 1.0 | ok |
| holds a block with 60 N, step 2 ms: finger moves | 3.91e-11 | um | 2.0 | ok |
| force changes by | 7.95e-12 | N | 0.5 | ok |
| run time, holding a block, 1 ms step: times faster than real | 113 | x | over 1 | ok |
| pad force on a 50 mm block, 15 N commanded | 15 | N | 15.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm block, 30 N commanded | 30 | N | 30.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm block, 60 N commanded | 60 | N | 60.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm block, 90 N commanded | 90 | N | 90.0 +/- 10 % or 2 N | ok |
| largest difference to the command, blocks 10 to 130 mm | 0.00712 | N | 5.0 | ok |
| largest difference right to left | 7.3e-06 | N | 5.0 | ok |
| part seen in the jaws (flag 2) | 16 of 16 |  | all | ok |
| dry friction could shift the real force by, at 50 mm | 5.67 | N | + or - | no limit |
| strongest grip of the model at 50 mm, motor torque 2.43 N m | 135 | N |  | no limit |
| same with 5 % lost between motor and pads | 130 | N |  | no limit |
| 1 kg block, 60 N on every pad, shaken with 1 g for 6 s: moved | 0.124 | mm | 1.0 | ok |
| 1 kg block, 45 N on every pad, shaken with 1 g for 6 s: moved | 0.127 | mm |  | no limit |
| 1 kg block, 30 N on every pad, shaken with 1 g for 6 s: moved | 0.13 | mm |  | no limit |
| grip that simple friction asks for at 1 g up and down (0.35) | 28 | N |  | no limit |
| 1 kg block hangs still at 12 N, simple friction asks for 14.0 N: slides in 1 s | 10.7 | mm | over 2 | ok |
| power cut with 1 kg at 60 N: force left after 2 s | 33.7 | N | 33.8 from the spring, friction left out | ok |
| the block moved | 0.0431 | mm | 1.0 | ok |
| power cut at 140 mm, empty, brake works: closed after 1.22 s in the full calculation, this model differs by | 0.029 | s | 0.05 | ok |
| top speed of one finger | 67.6 | mm/s |  | no limit |
| power cut at 140 mm, empty, 24 V stay on, only the motor driver is dead: closed after 0.26 s in the full calculation, this model differs by | 0.002 | s | 0.05 | ok |
| top speed of one finger | 292 | mm/s |  | no limit |
| power cut at 140 mm, empty, no brake at all, the dead motor does not feed its plug: closed after | 0.14 | s |  | no limit |
| top speed of one finger | 872 | mm/s |  | no limit |

</details>

<details><summary>All checks of OLGA Iris</summary>

| Check | Value | Unit | Limit | Result |
|---|---|---|---|---|
| MuJoCo frames, joints on their curves, 21 openings | 2.97e-08 | mm | 0.02 | ok |
| same, angle | 2.85e-06 | deg | 0.02 | ok |
| MuJoCo frames, driven by the motor alone, tips down, springs on | 2.97e-08 | mm | 0.2 | ok |
| same, angle | 0.000179 | deg | 0.2 | ok |
| URDF frames, 21 openings | 2.97e-08 | mm | 0.02 | ok |
| same, angle | 6.32e-06 | deg | 0.02 | ok |
| URDF joints besides the leading one: with mimic / published by the driver | 3 / 0 |  |  | no limit |
| mass of the MuJoCo model | 1.5e+03 | g | 1495.0 in the table | ok |
| mass of the URDF | 1.5e+03 | g | 1495.0 in the table | ok |
| meshes missing for the ROS paths | 0 |  | 0.0 | ok |
| biggest mesh file | 287 | kB | 300.0 | ok |
| all mesh files of this hand, they are in the repository | 1.88e+03 | kB | 2000.0 | ok |
| at rest, open 76 mm, step 1 ms: finger moves | 8.88e-10 | um | 1.0 | ok |
| holds a round part with 28 N, step 1 ms: finger moves | 0.00072 | um | 2.0 | ok |
| force changes by | 0.0177 | N | 0.5 | ok |
| at rest, open 76 mm, step 2 ms: finger moves | 3.29e-09 | um | 1.0 | ok |
| holds a round part with 28 N, step 2 ms: finger moves | 0.000747 | um | 2.0 | ok |
| force changes by | 0.0154 | N | 0.5 | ok |
| run time, holding a round part, 1 ms step: times faster than real | 86.6 | x | over 1 | ok |
| pad force on a 50 mm round part, 10 N commanded | 10 | N | 10.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm round part, 15 N commanded | 15 | N | 15.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm round part, 20 N commanded | 20 | N | 20.0 +/- 10 % or 2 N | ok |
| pad force on a 50 mm round part, 25 N commanded | 25 | N | 25.0 +/- 10 % or 2 N | ok |
| largest difference to the command, round parts 10 to 130 mm | 0.00823 | N | 5.0 | ok |
| largest difference between the three fingers | 0.0312 | N | 5.0 | ok |
| part seen in the jaws (flag 2) | 16 of 16 |  | all | ok |
| dry friction could shift the real force by, at 50 mm | 1.86 | N | + or - | no limit |
| pad force on a 50 mm round part, 45 N commanded, more than the torque limit allows | 27.5 | N | 27.6 +/- 10 % | ok |
| strongest grip of the model at 50 mm, motor torque 0.925 N m | 27.6 | N |  | no limit |
| same with 5 % lost between motor and pads | 26.7 | N |  | no limit |
| 1 kg round part, 28 N on every pad, shaken with 1 g for 6 s: moved | 0.244 | mm | 1.0 | ok |
| 1 kg round part, 24 N on every pad, shaken with 1 g for 6 s: moved | 0.251 | mm |  | no limit |
| 1 kg round part, 20 N on every pad, shaken with 1 g for 6 s: moved | 0.262 | mm |  | no limit |
| grip that simple friction asks for at 1 g up and down (0.35) | 18.7 | N |  | no limit |
| 1 kg round part hangs still at 8 N, simple friction asks for 9.3 N: slides in 1 s | 2.67e+03 | mm | over 2 | ok |
| power cut with 1 kg at 28 N: force left after 2 s | 10.3 | N | 10.3 from the spring, friction left out | ok |
| the round part moved | 0.0907 | mm | 1.0 | ok |
| power cut at 150 mm, empty, brake works: closed after 1.13 s in the full calculation, this model differs by | 0.021 | s | 0.05 | ok |
| top speed of one finger | 77.7 | mm/s |  | no limit |
| power cut at 150 mm, empty, 24 V stay on, only the motor driver is dead: closed after 0.24 s in the full calculation, this model differs by | 0.003 | s | 0.05 | ok |
| top speed of one finger | 438 | mm/s |  | no limit |
| power cut at 150 mm, empty, no brake at all, the dead motor does not feed its plug: closed after | 0.14 | s |  | no limit |
| top speed of one finger | 1.13e+03 | mm/s |  | no limit |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Mass, stroke, grip force and tool point of the model files |
| **Settings** | Parts of 10, 50, 100 and 130 mm, four grip forces for each |
| **Number of runs** | OLGA Link: 32 checks with a limit<br>OLGA Rail: 31 checks with a limit<br>OLGA Iris: 32 checks with a limit |
| **State** | OLGA Link: Final. Made with the parts of today.<br>OLGA Rail: Final. Made with the parts of today.<br>OLGA Iris: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2027-01-02, check number of the parts `c4ac09be`<br>OLGA Rail: 2027-01-02, check number of the parts `457e2ebc`<br>OLGA Iris: 2027-01-02, check number of the parts `af865f23` |
| **Program** | [export_robot.py](../../mechanical/cadkit/export_robot.py) |
| **Raw data** | in [robots/results](../../dev/simulation/robots/results) |
| **Make it again** | `python mechanical/cadkit/export_robot.py link`<br>`python mechanical/cadkit/export_robot.py rail`<br>`python mechanical/cadkit/export_robot.py iris` |

</details>

More: [the models](../../dev/simulation/robots/README.md).

<!-- text 5e7e3e189fde -->
