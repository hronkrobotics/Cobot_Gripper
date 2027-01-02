# Simulation and tests

Every number of OLGA starts as a calculation. This page shows how it becomes a test, and what you should measure first.

> **Status: CAD and design complete, initial prototyping underway. Everything on this page is calculated or simulated.**

| | |
|---|---|
| Tests | 25, called T01 to T25, in eight protocols |
| The most important ones | one free day |
| First of all | turn the bare motor by hand with a multimeter on its plug, 10 minutes |

[All results in charts](../results/README.md) · [Paper, a draft (PDF)](../report/OLGA_report.pdf) · [Data book (PDF)](../report/OLGA_data_book.pdf) · [Test plan](../../dev/tests/README.md) · [Simulation](../../dev/simulation/README.md) · [Strength calculation](../../dev/simulation/fea/README.md) · [Bin picking](../../dev/simulation/mujoco/README.md) · [Standing tubes](../../dev/simulation/mujoco/TUBES.md) · [Safety](../../SAFETY.md)

## From a claim to a test

```mermaid
flowchart LR
  A[CAD] --> B[Calculation or simulation]
  B --> C[Expected value]
  C --> D[Stop limit]
  D --> E[You measure]
  E --> F[Compare]
  F -->|different| A
```

The expected value and the stop limit are written down before you measure. So nobody can bend the goal afterwards. If your number is different, the design or the calculation gets corrected.

A calculation checked against a formula is only a good calculation. It does not know your printer, your filament or your screws.

## The main claims

| Claim | OLGA Link | OLGA Rail | OLGA Iris | How it was calculated | Test |
|---|---|---|---|---|---|
| An open hand closes slowly when you pull the plug | <!--=link.shut_time_s-->0.73<!--/--> s | <!--=rail.shut_time_s-->1.22<!--/--> s | <!--=iris.shut_time_s-->1.13<!--/--> s | circuit and springs, step by step in time | [T06](../../dev/tests/protocols/2_brake_and_size.md) |
| A 40 mm part stays when the power goes | 34 N | 31 N | 9 N | spring force from the CAD | [T16](../../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut) |
| You get the force you ask for | slope 1.0 | slope 1.0 | slope 1.0 | firmware with a simulated motor | [T11](../../dev/tests/protocols/4_force.md#t11-force-against-command) |
| Highest force at the first touch, 10 N asked, 50 mm/s | <!--=link.touch_50_N-->12<!--/--> N | <!--=rail.touch_50_N-->14<!--/--> N | <!--=iris.touch_50_N-->13<!--/--> N | the same | [T14](../../dev/tests/protocols/4_force.md#t14-contact-peak) |
| Full stroke, open / close | <!--=link.open_time_s-->0.6<!--/--> / <!--=link.close_time_s-->1.1<!--/--> s | <!--=rail.open_time_s-->0.7<!--/--> / <!--=rail.close_time_s-->1.4<!--/--> s | <!--=iris.open_time_s-->1.1<!--/--> / <!--=iris.close_time_s-->1.1<!--/--> s | the same, with a 1 A limit | [T13](../../dev/tests/protocols/5_speed_and_heat.md#t13-speed-and-time) |
| Play of one fingertip, typical | <!--=link.play_mm-->0.05<!--/--> mm | <!--=rail.play_mm-->0.02<!--/--> mm | <!--=iris.play_mm-->0.32<!--/--> mm | sum of all gaps, many thousand random hands | [T08](../../dev/tests/protocols/3_play_and_stiffness.md#t08-play-of-the-fingers) |
| Play, 95 of 100 hands are better than | <!--=link.play_high_mm-->0.07<!--/--> mm | <!--=rail.play_high_mm-->0.04<!--/--> mm | <!--=iris.play_high_mm-->0.48<!--/--> mm | the same | T08 |
| A fingertip gives way at 50 N of grip | up to <!--=fea.link_give_grip_50N_mm-->2.17<!--/--> mm | <!--=fea.rail_give_grip_50N_mm-->0.21<!--/--> mm | <!--=fea.iris_give_grip_50N_mm-->0.95<!--/--> mm | strength run of the whole hand | [T09](../../dev/tests/protocols/3_play_and_stiffness.md#t09-stiffness) |
| Hottest plastic after hours in a room of 25 °C, calculated with 50 N on OLGA Link and OLGA Rail and 20 N on OLGA Iris | <!--=link.plastic_C-->38<!--/--> °C | <!--=rail.plastic_C-->39<!--/--> °C | <!--=iris.plastic_C-->40<!--/--> °C | simple heat model | [T17](../../dev/tests/protocols/5_speed_and_heat.md#t17-heat-and-supply-current-while-holding) |
| Parked OLGA Link stays open without power | yes | cannot park | cannot park | shape of the cam and friction | [T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass) |
| A 40 mm tube that stands 4 mm off ends up at most this far from the middle | <!--=tubes.link_off4_40_worst_mm-->4.0<!--/--> mm | <!--=tubes.rail_off4_40_worst_mm-->4.0<!--/--> mm | <!--=tubes.iris_off4_40_worst_mm-->0.1<!--/--> mm | physics simulation, 24 directions | [T25](../../dev/tests/protocols/8_standing_tubes.md#t25-tubes-that-stand-upright) |
| The hand comes back to its place after a bump of 50 N | no lasting shift | no lasting shift | no lasting shift | goal of the design | [T19](../../dev/tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall) |

<!-- source: dev/tests/expected.json, keys shut_time, cut_soft, force_slope, peak_50, stroke_open, stroke_close, plastic_max, bump_shift. Play and stiffness: mechanical/link/calc.py, mechanical/rail/calc.py -->

Much of the give of OLGA Link is the small tilt of the ball bearings in its arms, and that tilt is an estimate. Without it the middle of the pad moves only <!--=link.give_grip_50N_mm-->0.67<!--/--> mm. So T09 accepts a wide range.

Three guesses sit under many of these numbers. They get their own tests:

- **Friction** of the pads: 0.4 on dry steel, 0.3 on plastic, 0.2 on cardboard. [T15](../../dev/tests/protocols/6_slip_and_bin.md#t15-slip-with-different-fingers-pads-and-materials)
- **Strength of your prints:** we allow 16 MPa along the layers and 8 MPa across them. Your own bars should break at about three times that. [T22](../../dev/tests/protocols/7_wear_and_samples.md#t22-bending-bars)
- **Noise of the motor current.** Nobody knows it yet. [T03](../../dev/tests/protocols/1_before_power.md#t03-noise-of-the-current-and-speed-signal)

<!-- source: dev/tests/expected.json mu_steel, mu_plastic, mu_card, bend_flat, bend_up. dev/simulation/fea/materials.py -->

## Which program answers which question

Strength, soft finger, bin picking, standing tubes and the results: [simulation](../../dev/simulation/README.md). It also says how far you can trust each program.

One more program is not on that page. It runs the real firmware with all robot programs through a whole simulated working day: [what has only been simulated](../../software/README.md#what-has-only-been-simulated). It does not know the noise and the timing of the real motor.

## What to measure first

**Before you build**

1. **[T02, line A1](../../dev/tests/protocols/1_before_power.md#t02-motor-alone).** Turn the bare motor by hand and measure the voltage at its power plug. We expect about 6.6 V. If you read 0 V, the brake cannot work. Stop there and open an issue on GitHub.
2. **[T01, part A](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power).** Check plugs and thread depths, also at the flange of your robot.
3. **[T22](../../dev/tests/protocols/7_wear_and_samples.md#t22-bending-bars).** Break some printed bars from your filament.

**While you build and after it:** follow the order in the building guide of [OLGA Link](../../mechanical/link/BUILD.md#the-first-tests-in-this-order), [OLGA Rail](../../mechanical/rail/BUILD.md#the-first-tests-in-this-order) or [OLGA Iris](../../mechanical/iris/BUILD.md#the-first-tests-in-this-order). It starts with the board alone and with weak springs.

Do not change this order. Each step makes the next one less dangerous. Read the safety part of the [test plan](../../dev/tests/README.md#safety-first) first: an open hand is a loaded trap, with and without power.

## How to write it down

In the folder `tests`:

```
python plan.py link
python analyse.py data/link
```

The first line makes sheets with a random order. You fill them in. The second line compares them with the expected values and tells you "as calculated", "better", "differs", "not clear" or "STOP". A STOP means: switch off, find the reason, then go on.

Please share your sheets, also the bad ones. A number that is wrong helps the next builder more than a number that nobody checked.
