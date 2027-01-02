<!-- written by python dev/tools/results.py, do not edit by hand -->
# Grip and motion

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

How hard does a hand hold, how fast does it move, and what happens when the power goes away? The motor closes the fingers, and springs help it to hold. The curves come from the table `motion.json`. The control program of the hand uses the same table.

All forces are for one finger. 10 N is about the weight of 1 kg.

| Question | State |
|---|---|
| [How hard do the hands grip?](#how-hard-do-the-hands-grip) | final |
| [How far open may a hand wait for hours?](#how-far-open-may-a-hand-wait-for-hours) | final |
| [How fast do the hands open and close?](#how-fast-do-the-hands-open-and-close) | final |
| [What happens when the power goes away?](#what-happens-when-the-power-goes-away) | final |
| [How warm does a hand get?](#how-warm-does-a-hand-get) | final |

<!-- made from grip_over_opening.link=00955618188a:final grip_over_opening.rail=2925e131f021:final -->
## How hard do the hands grip?

State: **final.**

**For a builder:** The motor can hold this for hours: 65 to 70 N on each finger for OLGA Link (parts up to 134 mm) and 62 to 80 N on each finger for OLGA Rail.

**The plastic of OLGA Link should hold less than its motor can.** Around the glued pins of the outer arms our limit for hours is reached at about 60 N at 0 mm, 50 N at 70 mm and 35 N at 134 mm. Below that a grip may stay. See [strength](strength.md#do-the-parts-of-olga-link-hold).

- **OLGA Link:** a short grip gives 83 to 99 N (parts up to 134 mm). The program allows 1.3 to 2.4 N m for it, less when the hand is open wide, so that one finger alone is not overloaded. That is only for a short time: at 2.43 N m a warm motor has 275 s until the force goes down. Without power the springs push with 28.6 N when the hand is closed, and friction in motor and gear takes about 3.4 N of it. So count on about 25 N.
- **OLGA Rail:** a short grip gives 96 to 97 N. The program allows 1.2 to 2.1 N m for it, less when the hand is open wide, so that one finger alone is not overloaded. That is only for a short time: at 2.43 N m a warm motor has 45 s until the force goes down. Without power the springs push with 21.8 N when the hand is closed, and friction in motor and gear takes about 5.7 N of it. So count on about 16 N.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grip_over_opening_link_dark.svg">
  <img src="img/grip_over_opening_link_light.svg" width="520" alt="OLGA Link, force of each finger over the opening. For hours 65 to 70 N, for a short time 83 to 99 N (parts up to 134 mm). Without power the springs push with 29 N closed and 49 N open, and friction takes about 4 N of it.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/grip_over_opening_rail_dark.svg">
  <img src="img/grip_over_opening_rail_light.svg" width="520" alt="OLGA Rail, force of each finger over the opening. For hours 62 to 80 N, for a short time 96 to 97 N. Without power the springs push with 22 N closed and 55 N open, and friction takes about 6 N of it.">
</picture>
</p>

**How far to trust it:** The lever of cam and gear is known well, and the springs come from a catalog. Not sure: the torque for each ampere (two pages of the motor maker do not agree) and the friction. The time limits come from a simple heat model. Nobody has put a hand on a scale yet.

<details><summary>OLGA Link, all numbers</summary>

| Opening, mm | For hours, N | Short grip, N | Torque for the short grip, N m | Springs, N | No power, friction off, N |
|---:|---:|---|---|---:|---|
| 0 | 68.1 | 83.5 | 1.95 | 28.6 | 25.3 |
| 20 | 68.5 | 87.6 | 2.06 | 31.0 | 27.8 |
| 40 | 68.9 | 90.9 | 2.21 | 33.6 | 30.5 |
| 60 | 69.5 | 95.5 | 2.42 | 36.4 | 33.5 |
| 80 | 70.0 | 95.8 | 2.43 | 39.4 | 36.7 |
| 100 | 70.0 | 98.8 | 2.37 | 42.6 | 39.8 |
| 120 | 65.0 | 92.5 | 1.88 | 46.0 | 43.0 |
| 134 | 65.0 | 84.0 | 1.27 | 48.3 | 44.7 |
| 140 | 49.2 | springs only | none | 49.2 | not calculated |

</details>

<details><summary>OLGA Rail, all numbers</summary>

| Opening, mm | For hours, N | Short grip, N | Torque for the short grip, N m | Springs, N | No power, friction off, N |
|---:|---:|---:|---:|---:|---:|
| 0 | 61.8 | 97.3 | 2.07 | 21.8 | 16.1 |
| 20 | 66.6 | 97.1 | 1.95 | 26.6 | 20.9 |
| 40 | 71.4 | 96.8 | 1.83 | 31.4 | 25.7 |
| 60 | 76.1 | 96.6 | 1.71 | 36.1 | 30.5 |
| 80 | 80.0 | 96.4 | 1.59 | 40.9 | 35.2 |
| 100 | 80.0 | 96.2 | 1.47 | 45.7 | 40.0 |
| 120 | 80.0 | 96.0 | 1.35 | 50.4 | 44.8 |
| 140 | 80.0 | 95.8 | 1.23 | 55.2 | 49.5 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The opening, from closed to fully open. Three cases: a grip for hours, a short grip, and no power |
| **Settings** | OLGA Link: motor 1.25 N m for hours. For a short grip the control program allows 1.27 to 2.43 N m, by opening. The motor could give 2.43 N m. 7 % and 0.1 N m are lost by friction<br>OLGA Rail: motor 1.05 N m for hours. For a short grip the control program allows 1.23 to 2.07 N m, by opening. The motor could give 2.43 N m. 5 % and 0.136 N m are lost by friction |
| **Number of runs** | One calculation for each opening |
| **State** | OLGA Link: Final. Calculated again on 26 December with the parts of today, the steel nut included: every number is the same<br>OLGA Rail: Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | OLGA Link: 2026-12-26, check number of the parts `c4ac09be`<br>OLGA Rail: 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [calc.py of OLGA Link](../../mechanical/link/calc.py) and [calc.py of OLGA Rail](../../mechanical/rail/calc.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json` |

</details>

More: [test: force against command](../../dev/tests/protocols/4_force.md).

<!-- made from wait_open.link=00955618188a:final wait_open.rail=2925e131f021:final -->
## How far open may a hand wait for hours?

State: **final.**

**For a builder:** Between two jobs do not let a hand wait wider open than this: OLGA Link up to about 60 mm, or parked at 140 mm, OLGA Rail up to about 90 mm. OLGA Link asks for the most torque near 125 mm. Parked it needs none. The dot of OLGA Link lies a little above the line (102 %), because the limit in the table is rounded down. So take a few millimeters less for many hours. OLGA Rail cannot park. Fully open the springs ask for 126 % of what the motor can hold for ever, so the motor gets too warm after some time.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/wait_open_dark.svg">
  <img src="img/wait_open_light.svg" width="520" alt="OLGA Link: the springs ask for 68 percent of the torque for ever when it is closed and 123 percent at most. It may wait up to 60 mm. OLGA Rail: the springs ask for 50 percent of the torque for ever when it is closed and 126 percent at most. It may wait up to 90 mm.">
</picture>
</p>

**How far to trust it:** The springs are known well. The limit comes from a simple heat model of a motor in a closed plastic body, and nobody has measured it. The motor reports its own temperature, so look at that first.

<details><summary>All numbers of the chart</summary>

| Torque to stay open | OLGA Link | OLGA Rail |
|---|---|---|
| 0 mm open | 0.84 N m, 68 % | 0.52 N m, 50 % |
| 20 mm open | 0.96 N m, 77 % | 0.64 N m, 61 % |
| 40 mm open | 1.10 N m, 88 % | 0.75 N m, 72 % |
| 60 mm open | 1.27 N m, 102 % | 0.87 N m, 83 % |
| 80 mm open | 1.44 N m, 115 % | 0.98 N m, 93 % |
| 100 mm open | 1.52 N m, 122 % | 1.10 N m, 104 % |
| 120 mm open | 1.53 N m, 123 % | 1.21 N m, 115 % |
| 140 mm open | 0.00 N m, 0 % | 1.33 N m, 126 % |
| For ever | 1.25 N m | 1.05 N m |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | The opening. The springs push, the motor holds against them |
| **Settings** | Limit: the torque that the motor can hold for ever without getting too hot, OLGA Link 1.25 N m, OLGA Rail 1.05 N m. Friction would help, it is not counted |
| **Number of runs** | One calculation for each opening |
| **State** | OLGA Link: Final. Calculated again on 26 December with the parts of today, the steel nut included: every number is the same<br>OLGA Rail: Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | OLGA Link: 2026-12-26, check number of the parts `c4ac09be`<br>OLGA Rail: 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [calc.py of OLGA Link](../../mechanical/link/calc.py) and [calc.py of OLGA Rail](../../mechanical/rail/calc.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json` |

</details>

More: [heat in the control program](../../software/firmware_ak/CONTROL.md#heat).

<!-- made from speed=cca65b6f3dcc:final -->
## How fast do the hands open and close?

State: **final.**

**For a builder:** Plan 1.7 s for OLGA Link and 2.0 s for OLGA Rail to open and close once at full speed. The program keeps the hand slow enough, so that it takes no more than 0.94 A from the robot. Closing takes longer than opening, because the springs push along and the motor must hold them back.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/speed_dark.svg">
  <img src="img/speed_light.svg" width="520" alt="Opening at 100 % speed: OLGA Link 0.63 s, OLGA Rail 0.68 s; Closing at 100 % speed: OLGA Link 1.08 s, OLGA Rail 1.35 s; Opening at 50 % speed: OLGA Link 1.18 s, OLGA Rail 1.18 s; Closing at 50 % speed: OLGA Link 1.25 s, OLGA Rail 1.35 s; Opening at 25 % speed: OLGA Link 2.32 s, OLGA Rail 2.27 s; Closing at 25 % speed: OLGA Link 2.44 s, OLGA Rail 2.24 s.">
</picture>
</p>

**How far to trust it:** The control program is the real one, the motor, the gears and the friction are calculated. More friction makes the hand slower.

<details><summary>All numbers of the chart</summary>

| Stroke | OLGA Link | OLGA Rail |
|---|---|---|
| Opening at 100 % speed | 0.63 s | 0.68 s |
| Closing at 100 % speed | 1.08 s | 1.35 s |
| Opening at 50 % speed | 1.18 s | 1.18 s |
| Closing at 50 % speed | 1.25 s | 1.35 s |
| Opening at 25 % speed | 2.32 s | 2.27 s |
| Closing at 25 % speed | 2.44 s | 2.24 s |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Full stroke at three speeds |
| **Settings** | At most 1 A from the robot. The motor gives nothing back to the brake |
| **Number of runs** | 6 strokes for each hand |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2026-12-26, check number of the parts `bd9df3fa` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [test: speed and time](../../dev/tests/protocols/5_speed_and_heat.md).

<!-- made from power_cut=cca65b6f3dcc:final -->
## What happens when the power goes away?

State: **final.**

**For a builder:** A hand that holds a part keeps 25 to 36 N after a power cut, but a hand that is open closes by itself, so keep your fingers out. The brake makes this slow (OLGA Link 0.73 s, OLGA Rail 1.22 s). It cannot help when the 24 V stay on and only the motor driver is dead: then the hand is closed after 0.18 s (OLGA Link) and 0.26 s (OLGA Rail). OLGA Link that is parked stays open.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/power_cut_time_dark.svg">
  <img src="img/power_cut_time_light.svg" width="520" alt="Time until an open hand is closed. Plug pulled, brake works: OLGA Link 0.73 s, OLGA Rail 1.22 s; Switched off, plug stays in: OLGA Link 0.49 s, OLGA Rail 0.82 s; Plug pulled, brake broken: OLGA Link 0.16 s, OLGA Rail 0.24 s; 24 V on, motor driver dead: OLGA Link 0.18 s, OLGA Rail 0.26 s.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/power_cut_force_dark.svg">
  <img src="img/power_cut_force_light.svg" width="520" alt="Force that stays on a part of 40 mm after a power cut. 15 N asked before: OLGA Link 36 N, OLGA Rail 31 N; 25 N asked before: OLGA Link 28 N, OLGA Rail 25 N; 45 N asked before: OLGA Link 36 N, OLGA Rail 32 N; 70 N asked before: OLGA Link 30 N, OLGA Rail 27 N.">
</picture>
</p>

**How far to trust it:** Weak until somebody has tested it. The brake works only if the motor feeds its own plug when it is turned without power. That is a guess. Check it with a multimeter before any spring goes in.

<details><summary>All numbers of the charts</summary>

| Case | OLGA Link | OLGA Rail |
|---|---|---|
| Plug pulled, brake works | 0.73 s | 1.22 s |
| Switched off, plug stays in | 0.49 s | 0.82 s |
| Plug pulled, brake broken | 0.16 s | 0.24 s |
| 24 V on, motor driver dead | 0.18 s | 0.26 s |
| Speed of a finger, brake works | 58 to 81 mm/s | 41 to 60 mm/s |
| Time and speed, brake broken | 0.16 s, 381 mm/s | 0.24 s, 304 mm/s |
| Time and speed, 24 V on, motor driver dead | 0.18 s, 348 mm/s | 0.26 s, 277 mm/s |
| Force left, 15 N asked before | 36.2 N | 31.1 N |
| Force left, 25 N asked before | 28.0 N | 25.4 N |
| Force left, 45 N asked before | 36.3 N | 31.9 N |
| Force left, 70 N asked before | 29.6 N | 27.4 N |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Power cut while a hand is open, and while it holds a part of 40 mm |
| **Settings** | All springs in. OLGA Link starts at 130 mm, because at 140 mm it is parked and stays open. OLGA Rail starts at 140 mm |
| **Number of runs** | 4 cases with an open hand, 4 with a part |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2026-12-26, check number of the parts `bd9df3fa` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [test: brake](../../dev/tests/protocols/2_brake_and_size.md), [the circuit of the brake](../../electrical/olga_board/README.md).

<!-- made from heat=cca65b6f3dcc:final -->
## How warm does a hand get?

State: **final.**

**For a builder:** 50 N may stay for hours: the hottest plastic then has 38 °C (OLGA Link) and 39 °C (OLGA Rail) in a room of 25 °C, and the limit is 60 °C. 100 N is only for a short grip. After ten minutes the program has taken the force down to 83 N (OLGA Link) and 83 N (OLGA Rail).

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/heat_hold_dark.svg">
  <img src="img/heat_hold_light.svg" width="520" alt="Plastic beside the motor after hours of holding 50 N: OLGA Link 13 °C warmer than the room, OLGA Rail 14 °C warmer than the room. The limit is 35 °C warmer.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/heat_minutes_dark.svg">
  <img src="img/heat_minutes_light.svg" width="520" alt="Time at 100 N until the hand warns: OLGA Link 3.6 minutes, OLGA Rail 1.1 minutes.">
</picture>
</p>

**How far to trust it:** A simple heat model with a few bodies and guessed air gaps. Expect a real hand to be some degrees off, up or down. The motor reports the temperature of its driver, not of its winding.

<details><summary>All numbers of the charts</summary>

|  | OLGA Link | OLGA Rail |
|---|---|---|
| Hottest plastic at 50 N, room of 25 °C | 38 °C | 39 °C |
| Limit | 60 °C | 60 °C |
| Current from the robot at 50 N | 0.15 A | 0.15 A |
| Minutes at 100 N until the warning | 3.6 | 1.1 |
| Force after ten minutes, 100 N asked | 83 N | 83 N |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | A grip of 50 N for hours, and a grip of 100 N, both on a part of 40 mm |
| **Settings** | Room of 25 °C, closed plastic body, still air |
| **Number of runs** | One calculation for each hand and grip |
| **State** | Final. Made with the parts of today. |
| **Result of** | 2026-12-26, check number of the parts `bd9df3fa` |
| **Program** | [update_expected.py](../../dev/tests/update_expected.py): the real control program runs on a calculated hand |
| **Raw data** | [expected.json](../../dev/tests/expected.json) |
| **Make it again** | `python dev/tests/update_expected.py` |

</details>

More: [test: heat](../../dev/tests/protocols/5_speed_and_heat.md).

<!-- text 0dcf6b37ea30 -->
