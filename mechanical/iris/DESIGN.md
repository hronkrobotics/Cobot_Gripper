# OLGA Iris

The three-finger gripper of the OLGA family (Open Low-cost Gripper for Arms). Three curved arms close round the middle like the iris of a camera and push a round part to the center from three sides. Good for tubes, cans, rings, light jars and bottles.

**CAD and design complete, initial prototyping underway.** Every number here is calculated or comes from a maker page. To build one, start with the [build guide](BUILD.md).

![OLGA Iris, half open: a dark body with three curved arms and three orange fingers](../../docs/img/iris_hero.jpg)

![Seen from above: closed, half open and wide open](../../docs/img/iris_open_close.jpg)

## How it works

| Without the crown and the arms | Cut through the middle |
|---|---|
| ![One small gear in the middle turns three toothed sectors](../../docs/img/iris_gears.jpg) | ![The motor stands in the stem, one arm with its steel core, two bearings and spring](../../docs/img/iris_cut.jpg) |

- The motor stands in the middle. Its gear with 18 teeth turns three toothed sectors at the same time, and each sector carries one arm. So one motor moves three fingers, always by the same amount.
- A torsion spring round each pivot pulls the arm closed. Without power the hand still holds a light part.
- The same hexagon bar of steel stands in every pivot and in every finger. The printed parts only hold it in place.
- Each arm turns in two ball bearings, a big one above the gear and a small one below the spring.
- Motor, board, gears and springs are inside. On top of each arm you see one flat black screw.
- The motor and its gear come out through the foot. The springs can stay in while you do that.

The motor, the board, the robot plate, the foot and the robot cable are the same as in OLGA Link and OLGA Rail.

## Key numbers

| | OLGA Iris |
|---|---|
| Opening, outside grip | 3 to 150 mm in diameter |
| Opening, inside grip | 37 to 184 mm, but the firmware has no function for it. It would be weak: 4 to 10 N per finger for hours |
| Force of each finger for hours | <!--=iris.hours_0_N-->22<!--/--> N closed, <!--=iris.hours_80_N-->27<!--/--> N at 80 mm, <!--=iris.hours_120_N-->37<!--/--> N at 120 mm, <!--=iris.hours_150_N-->46<!--/--> N at 150 mm |
| Force of each finger without power | <!--=iris.springs_0_N-->7<!--/--> N closed and <!--=iris.springs_80_N-->14<!--/--> N at 80 mm from the springs, about 5 and 11 N are left after friction |
| Mass with fingers, board, plug and cable | <!--=iris.mass_kg-->1.50<!--/--> kg |
| Size | 147 x 140 mm, fingertips 170 mm above the robot |
| Time at full speed | <!--=iris.open_time_s-->1.1<!--/--> s to open, <!--=iris.close_time_s-->1.1<!--/--> s to close |
| Play at the fingertip | <!--=iris.play_mm-->0.32<!--/--> mm while the springs press, <!--=iris.play_no_springs_mm-->0.74<!--/--> mm when they do not |

One motor moves all three fingers, so a finger that touches alone takes the force of all three. The firmware keeps the torque so low that one arm alone does not bend for good: 0.85 N m at the motor at 80 mm. That is still over our own limit for the plastic, 1.5 times at 80 mm and 2.4 times wide open.

Without power the hand holds light parts only: about 0.2 kg at 40 mm and 0.3 kg at 80 mm, when the part is not slippery (friction 0.2).

All numbers of the drive: `calc.py` and `motion.json`, with the formulas explained in [the drive of OLGA Iris](../../docs/how_it_works/drive_iris.md). Strength of the whole hand: [results](../../docs/results/strength.md#do-the-parts-of-olga-iris-hold). The three files `fem_*.py` here are the first quick models of single parts. How the parts fit: [fits of OLGA Iris](../tolerances/iris_fits.md). The simple models of the bought parts come from `make_step.py`.

## Safety

- Keep fingers and hands out. The springs pull all the time, also without power. This is not a safety device, see [SAFETY.md](../../SAFETY.md).
- Open only about 10 mm wider than the part. If the motor driver stops, the springs shut the hand in 0.05 to 0.25 s. From wide open the blow puts 34 to 38 MPa on the printed arms, and at about 40 they bend for good. So look at the arms around the steel cores of the fingers and at every tooth before you go on.
- When the power is lost, the board brakes the motor. From 150 mm the hand then closes in 1.0 to 1.4 s.
- In your own program stay below 1.05 N m of motor torque closed, 0.85 at 80 mm and 0.3 at 150 mm. The firmware does the same, because it cannot see if one finger touches or all three.
- The motor lead stays plugged into the board whenever a finger can move. Without the board there is no brake: from 150 mm the hand shuts in 0.15 s, and the printed arms and teeth can break.
- Set two limits in the motor itself: phase current 1.4 A, and Motor ERPM limit Min -8400, Max 8400. That is 60 rpm at the output. It is not shown yet that the speed limit works in force control mode, [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone) has to show it.
- Near the ends the firmware goes slowly: 30 rpm in the last 6 mm, with at most 1.5 N m when it opens and 1.2 when it closes. Homing has 10 rpm. Do the same when you write your own program.

## Print

First the [test coupon](../print_coupon/README.md). Then five plates, about 38 hours and 620 g, no supports: [plates, settings and times](print/PLATES.md). Print Body and Crown one after the other on the same printer, so both shrink the same way.

## All parts

![Every part with its name, pulled apart](../../docs/img/iris_parts.jpg)

The whole hand for your own CAD program: [olga_iris.step](cad/olga_iris.step), or [olga_iris.f3d](cad/olga_iris.f3d) for Fusion. The folder `cad/step` has one file for each part that you print or order. Motor, screws and bearings are our own simple models.

[Metal parts made for you](../ORDER_METAL.md#olga-iris): Hub, Motor Plate, Robot Plate and Foot Strip. Robot Plate and Foot Strip are the same as in the other two hands.

[Everything to buy](../../bom/OLGA_IRIS.md), with prices: about C$1,040, motor and filament included.

## Open questions

- Bearings and steel cores need the right hole size from your printer. The test coupon shows it.
- The angle between the legs of the spring comes from the shop page. Measure one spring before you print the body.
- Strength, heat and the time to snap shut are calculated only.
