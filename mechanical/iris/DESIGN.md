# OLGA Iris

The three-finger gripper of the OLGA family (Open Low-cost Gripper for Arms). Three curved arms close round the middle like the iris of a camera, so a round part always ends up in the centre. Good for shafts, cans, rings, jars and bottles.

**CAD and design complete, initial prototyping underway.** Every number here is calculated or comes from a maker page. The CAD, the print files and the drawings are ready. The build guide with pictures, the firmware settings and the simulation still have to be made.

![OLGA Iris, half open: a dark body with three curved arms and three orange fingers](../../docs/img/iris_hero.jpg)

![Seen from above: closed, half open and wide open](../../docs/img/iris_open_close.jpg)

## How it works

| Without the crown and the arms | Cut through the middle |
|---|---|
| ![One small gear in the middle turns three toothed sectors](../../docs/img/iris_gears.jpg) | ![The motor stands in the stem, one arm with its steel core, two bearings and spring](../../docs/img/iris_cut.jpg) |

- **One gear, three sectors.** The motor stands in the middle. Its gear with 18 teeth turns three toothed sectors at the same time. Each sector carries one arm. So one motor moves three fingers, always by the same amount.
- **Springs.** A torsion spring round each pivot pulls the arm closed. Without power the hand still holds.
- **Steel where it counts.** The same hexagon bar of steel runs through every pivot and every finger. The printed parts only hold it in place.
- **Ball bearings.** Each arm turns in two, a big one above the gear and a small one below the spring.
- **Closed shape.** Motor, board, gears and springs are inside. On top of each arm you see one flat black screw.
- **Motor from below.** The motor with its gear goes in last, through the foot. You can take it out without touching the springs.

The motor, the board, the robot plate, the foot and the robot cable are the same as in OLGA Link and OLGA Rail.

## Key numbers

| | OLGA Iris |
|---|---|
| Opening, outside grip | 3 to 150 mm in diameter |
| Opening, inside grip | about 37 to 184 mm. Weak: 10 N per finger and less for long, about 33 N for a short time |
| Force of each finger for hours | 24 N closed, 34 N at 80 mm |
| Force of each finger for a short time | 47 N closed, 61 N at 80 mm |
| Force of each finger without power | 7 N closed, 13 N at 80 mm |
| Mass | 1.49 kg |
| Size | 147 x 140 mm, fingertips 170 mm above the robot |
| Time to open or close | 0.8 s at best, plan 1 s |
| Play at the fingertip | about 0.05 mm while the springs press |

All numbers of the drive: `calc.py` and `motion.json`. Strength: `fem_arm.py`, `fem_tooth.py` and `fem_house.py`. The simple models of the bought parts come from `make_step.py`.

## Safety

- **You can print and order now, but do not put the springs in yet.** The build guide and the firmware of this hand are still being written.
- **Keep fingers and hands out.** The springs pull all the time, also without power.
- **Set the speed limit of the motor to 60 rpm** in the tool of its maker. At full speed against the open stops the printed teeth can break.
- **Slow near the ends:** 30 rpm and 1.2 N m at most in the last 6 mm, homing with 10 rpm.
- **Only press hard when all three fingers touch.** One finger alone would get the whole motor: stay below 0.95 N m at 80 mm until all three touch.
- **Wait at 100 mm or less.** If the motor driver stops while the hand is wide open, the springs shut it in a quarter of a second.

## Print

Five plates, about 38 hours and 620 g, no supports: [plates, settings and times](print/PLATES.md). Print Body and Crown one after the other on the same printer, so both shrink the same way.

## All parts

![Every part with its name, pulled apart](../../docs/img/iris_parts.jpg)

The whole hand for your own CAD program: [STEP file, zipped](cad/olga_iris_step.zip). Motor, screws and bearings in it are our own simple models.

Metal parts made for you: [Hub](drawings/hub.pdf), [Motor Plate](drawings/motor_plate.pdf), [Robot Plate](drawings/robot_plate.pdf), [Foot Strip](drawings/foot_strip.pdf). Robot Plate and Foot Strip are the same as in the other two hands.

### Buy

**[Everything to buy for OLGA Iris](../../bom/OLGA_IRIS.md)**, with prices and two shops for nearly every part: about C$1,050, motor and filament included. Motor, adapter, board, cable and most small screws are the same as in the other two hands.

## Open questions

- The press fits for bearings and steel cores need one test print on your printer first.
- The leg angle of the spring comes from the shop page. Measure one spring before you print the body.
- Tooth strength, heat and the snap-shut time are calculated only.
