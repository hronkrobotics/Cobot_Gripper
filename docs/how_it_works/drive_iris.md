# The drive of OLGA Iris

> **Status: CAD and design complete, initial prototyping underway.** Every force, time and play on this page is calculated.

One small gear on the motor stands in the middle of three toothed sectors. It turns all three at the same time. Each sector carries an arm with a round finger at its end, so the three fingers swing in together and meet in the middle.

| | |
|---|---|
| Opening | 3 to <!--=iris.opening_mm-->150<!--/--> mm in diameter, always the same height |
| Grip force for hours, per finger | <!--=iris.hours_low_N-->22<!--/--> N closed to <!--=iris.hours_high_N-->46<!--/--> N open |
| Springs alone, per finger | <!--=iris.springs_closed_N-->7<!--/--> N closed, <!--=iris.springs_open_N-->47<!--/--> N open |
| Play at a fingertip | <!--=iris.play_mm-->0.32<!--/--> mm |
| Open hand | needs motor power to stay open |

[How it works](README.md) · [Build it](../../mechanical/iris/BUILD.md) · [Every detail of the design](../../mechanical/iris/DESIGN.md) · [Body and foot](body_and_foot.md)

![OLGA Iris without its crown and arms: one small gear in the middle turns three toothed sectors](../img/iris_gears.jpg)

## How it works

```mermaid
flowchart LR
  motor[Motor] --> hub[Hub with gear]
  hub --> sectors[Three sectors]
  sectors --> arms[Three arms]
  springs[Three springs] -->|turn closed| sectors
  bearings[Two bearings each] -->|guide| sectors
  arms --> fingers[Three fingers]
```

- **Gear.** It has 18 teeth and is glued onto a hub on the motor.
- **Three sectors.** A sector is a piece of a gear with 42 teeth, printed in one piece with its shaft. The motor turns <!--=iris.motor_turn_deg-->289<!--/--> degrees for the full stroke, a sector turns 124.
- **Arms.** Each arm sits on its sector on a hexagon bar of steel. A screw holds it down. The same kind of steel bar stands in the finger.
- **Springs.** A torsion spring round each pivot turns the arm closed. Without power the hand still holds a light part.
- **Bearings.** Every sector turns in two ball bearings, one above the teeth and one below the spring.

![OLGA Iris cut through the middle: the motor in the stem, one arm with its steel bar, two bearings and the spring](../img/iris_cut.jpg)

## Why a round part ends up in the middle

Two flat fingers push a round part to the middle in one direction. Across it the part can lie anywhere, and the fingers hold it there. Three fingers touch from three sides. A part that lies off the middle is touched by one or two fingers first, and they push it until the third one meets it.

For that the part has to slide along the fingers. In the simulation a tube of 40 mm comes to within 1 mm of the middle when it stands up to <!--=tubes.iris_centres_40_mm-->6<!--/--> mm off, a tube of 80 mm up to <!--=tubes.iris_centres_80_mm-->8<!--/--> mm off. Further out it can jam between two fingers, and on a rough surface it jams sooner. Then open the hand, move it and grip again. All results are on the page about [round parts](../results/round_parts.md).

The third finger also takes room. Between tubes that stand close together, or in a bin, a hand with two fingers gets in where OLGA Iris does not.

## The formulas that matter

**Opening.** The pivots stand on a circle of 45 mm radius, and the arms are 45 mm long. So every fingertip moves on an arc through the middle of the hand. With the angle a of the arm, 12.5 degrees when the hand is closed:

opening = 180 mm x sin(a / 2) - 17 mm

The 17 mm are the thickness of a finger. The motor turns 42 / 18 = 2.33 times as far as an arm.

**Grip force.** One of the three fingers presses with

```
F = 1000 x T x 0.95 x 2.33 / (3 x 45 x cos(a / 2)) + S - friction

T     motor torque in N m
3     three fingers share the torque
S     what the spring adds at this opening, in N
0.95  is the share that is left after friction in the teeth
```

Example, a part of 80 mm with the torque that the motor may hold without a time limit:

- a is 65 degrees, so cos(a / 2) is 0.84. T is 1.1 N m, and S is 13.6 N.
- The motor gives 1100 x 0.95 x 2.33 / (3 x 45 x 0.84) = 21.4 N.
- Together that is 35 N, and friction takes up to 2 N of it.

The firmware asks for less than that, see [limits](#limits-and-what-gives-way-first).

**Play.** The springs press the teeth on one side, so the air between the teeth does not show. What is left, <!--=iris.play_mm-->0.32<!--/--> mm at a fingertip, comes from the bearings in their printed seats. Without springs it is <!--=iris.play_no_springs_mm-->0.74<!--/--> mm.

## Grip force over the opening

Force of each finger in N, motor and springs together. All three fingers touch:

| Part | For hours | Springs alone, no power |
|---|---|---|
| closed | <!--=iris.hours_0_N-->22<!--/--> | <!--=iris.springs_0_N-->7<!--/--> |
| 40 mm | <!--=iris.hours_40_N-->23<!--/--> | <!--=iris.springs_40_N-->9<!--/--> |
| 80 mm | <!--=iris.hours_80_N-->27<!--/--> | <!--=iris.springs_80_N-->14<!--/--> |
| 120 mm | <!--=iris.hours_120_N-->37<!--/--> | <!--=iris.springs_120_N-->22<!--/--> |
| 150 mm | <!--=iris.hours_150_N-->46<!--/--> | <!--=iris.springs_150_N-->47<!--/--> |

There is no stronger short grip. OLGA Link and OLGA Rail press harder: at 80 mm each of their two fingers gives <!--=link.hours_80_N-->48<!--/--> and <!--=rail.hours_80_N-->80<!--/--> N for hours. So they hold more weight. OLGA Iris is for light round parts that have to sit in the middle.

## Key numbers

| | |
|---|---|
| Motor | CubeMars AK45-10, upright in line with the robot wrist |
| Full stroke with our firmware | opens in <!--=iris.open_time_s-->1.1<!--/--> s, closes in <!--=iris.close_time_s-->1.1<!--/--> s |
| Pulling the hand open | 0.55 N m closed to 1.2 N m wide open |
| Wait open for a long time | The motor stays cool enough at every opening. But let an empty hand wait at 12 mm, because a hand that stands wide open can snap shut |
| Fingertip gives way under 50 N of grip | <!--=fea.iris_give_grip_50N_mm-->0.95<!--/--> mm |
| From inside, for example in a ring | 37 to 184 mm, but weak, and the firmware has no function for it |
| Springs | change all three after 200,000 full strokes |

<!-- source: mechanical/iris/calc.py, MOVING, MOVEMENT of one fingertip, SPRINGS -->

## Limits, and what gives way first

- **One finger that touches alone gets the whole motor.** That is three times the force that you asked for. On the other two hands it is twice. The firmware cannot see how many fingers touch. So it keeps the torque so low that one arm alone does not bend for good: 1.05 N m closed, 0.85 N m at 80 mm, 0.3 N m at 150 mm. This is still more than our own limit for the plastic, 1.5 times at 80 mm and 2.4 times wide open. Never close the hand on a fixed part that only one finger can reach.
- **The arms and the teeth are printed.** When the motor driver dies while the hand is wide open, the springs shut it in 0.24 s. The blow puts 34 to 38 MPa on the arms around the steel cores of the fingers, and 30 MPa on the teeth (calculated). The plastic bends for good at about 40, and nobody has measured the strength of our print yet. So look at the arms and at every tooth after such a snap. A new arm is a print of 50 g, a new sector one of 30 g.
- **Open it only about 10 mm wider than the part.** Then the blow on the arms is 23 MPa with a part of 80 mm and 28 MPa with a part of 120 mm.
- **The ends of the stroke** have rubber stops. The firmware moves with 30 rpm in the last 6 mm.
- **From the side:** at most 50 N at a fingertip. When the hand is wide open, a round corner of the crown is then 11 % over our limit. The first part bends for good at about <!--=fea.iris_yield_side_N-->130<!--/--> N.
- **Without power it holds little:** about 0.2 kg at 40 mm and 0.3 kg at 80 mm. [How heavy a part may be](../safety_details.md#heaviest-part-after-a-power-cut).

<!-- source: mechanical/iris/calc.py ONE FINGER ALONE, INTO THE RUBBER STOPS, POWER LOST, DRIVER STOPS beside a round part -->

## How to change it

| You want | Change this in [params.py](../../mechanical/iris/params.py) |
|---|---|
| other stroke | `R` and `L`, the circle of the pivots and the length of the arms |
| more grip, slower hand | `ZP`, fewer teeth on the gear in the middle |
| other springs | `SPRING` |

Then make everything new in [the order of the tools page](../../dev/tools/README.md#the-order). How to set up the CAD tools: [mechanical/cadkit/README.md](../../mechanical/cadkit/README.md).
