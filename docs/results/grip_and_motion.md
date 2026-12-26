<!-- written by python tools/results.py, do not edit by hand -->
# Grip and motion

> **Status: designed, not built, not tested.** Everything here is calculated or simulated. Nothing was measured on a real hand.

[All results](README.md) · [Simulation](../../simulation/README.md) · [Test plan](../../tests/README.md)

How hard does a hand hold, how fast does it move, and what happens when the power goes away? The motor closes the fingers, and springs help it to hold. The curves come from the table `motion.json`. The control program of the hand uses the same table.

All forces are for one finger. 10 N is about the weight of 1 kg.

| Question | State |
|---|---|
| [How hard do the hands grip?](#how-hard-do-the-hands-grip) | final |
| [How far open may a hand wait for hours?](#how-far-open-may-a-hand-wait-for-hours) | final |
| [How fast do the hands open and close?](#how-fast-do-the-hands-open-and-close) | older parts |
| [What happens when the power goes away?](#what-happens-when-the-power-goes-away) | older parts |
| [How warm does a hand get?](#how-warm-does-a-hand-get) | older parts |

<!-- made from grip_over_opening.link=f43c0af5cbad:final grip_over_opening.rail=b2cd2b50bd48:final -->
## How hard do the hands grip?

State: **final.**

**For a builder:** Plan with the force that a hand may hold for hours: 65 to 70 N on each finger for OLGA Link (parts up to 134 mm) and 62 to 80 N on each finger for OLGA Rail.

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
| **State** | OLGA Link: Final. Checked in the history: after this run only the place of the bought 6 x 12 dowel in the robot plate changed. It does not change this result.<br>OLGA Rail: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2026-12-25, check number of the parts `aa5b82a8`<br>OLGA Rail: 2026-12-25, check number of the parts `88e248ba` |
| **Program** | [calc.py of OLGA Link](../../mechanical/link/calc.py) and [calc.py of OLGA Rail](../../mechanical/rail/calc.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json` |

</details>

More: [test: force against command](../../tests/protocols/4_force.md).

<!-- made from wait_open.link=f43c0af5cbad:final wait_open.rail=b2cd2b50bd48:final -->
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
| **State** | OLGA Link: Final. Checked in the history: after this run only the place of the bought 6 x 12 dowel in the robot plate changed. It does not change this result.<br>OLGA Rail: Final. Made with the parts of today. |
| **Result of** | OLGA Link: 2026-12-25, check number of the parts `aa5b82a8`<br>OLGA Rail: 2026-12-25, check number of the parts `88e248ba` |
| **Program** | [calc.py of OLGA Link](../../mechanical/link/calc.py) and [calc.py of OLGA Rail](../../mechanical/rail/calc.py) |
| **Raw data** | [mechanical/link/motion.json](../../mechanical/link/motion.json), [mechanical/rail/motion.json](../../mechanical/rail/motion.json) |
| **Make it again** | `python mechanical/link/calc.py --json`<br>`python mechanical/rail/calc.py --json` |

</details>

More: [heat in the control program](../../software/firmware_ak/CONTROL.md#heat).

<!-- made from speed=6d63b0d79ceb:older_parts -->
## How fast do the hands open and close?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: full stroke at three speeds.

Command: `python tests/update_expected.py`. Older run: [expected.json](../../tests/expected.json)

More: [test: speed and time](../../tests/protocols/5_speed_and_heat.md).

<!-- made from power_cut=6d63b0d79ceb:older_parts -->
## What happens when the power goes away?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: power cut while a hand is open, and while it holds a part of 40 mm.

Command: `python tests/update_expected.py`. Older run: [expected.json](../../tests/expected.json)

More: [test: brake](../../tests/protocols/2_brake_and_size.md), [the circuit of the brake](../../electrical/olga_board/README.md).

<!-- made from heat=6d63b0d79ceb:older_parts -->
## How warm does a hand get?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: a grip of 50 N for hours, and a grip of 100 N, both on a part of 40 mm.

Command: `python tests/update_expected.py`. Older run: [expected.json](../../tests/expected.json)

More: [test: heat](../../tests/protocols/5_speed_and_heat.md).

<!-- text 7cd188bab931 -->
