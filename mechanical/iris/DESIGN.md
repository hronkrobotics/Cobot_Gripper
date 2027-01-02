# OLGA Iris

The three-finger gripper of the OLGA family (Open Low-cost Gripper for Arms). Three curved arms close round the middle like the iris of a camera, so a round part always ends up in the centre. Good for shafts, cans, rings, jars and bottles.

**Designed, not built, not tested.** Every number here is calculated or comes from a maker page. The CAD, the print files and the drawings are ready. The build guide with pictures, the firmware settings and the simulation still have to be made.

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

All numbers of the drive: `calc.py` and `motion.json`.

## Safety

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

### New bought parts

The rest is on the list of [OLGA Rail](../../bom/OLGA_RAIL.md): motor, board, cable, screws M2, M2.5, M3, M4 x 10 and M6 x 10, M3 inserts, dowel pin and glue. Prices read on 1 January 2027, without delivery. "Look first" means that the shop page could not be read on that day.

| Part | How many | First choice | Second choice |
|---|---|---|---|
| Torsion spring, right-hand wound, 24.6 mm outside, wire 1.93, free angle 72 degrees | 3 | [Acxess Spring PT076-970-8200-MW-RH-0750-N-IN](https://www.acxesspring.com/pt076-970-8200-mw-rh-0750-n-in.html), US$2.87 | none fits without a change. [McMaster 9271K581](https://www.mcmaster.com/9271K581/), US$9.61 for 6, needs a post of 13.4 mm |
| Gear, module 1.5, 18 teeth, 15 wide, bore 12 H7 | 1 | [JLCMC CCLE-C2E1-CJ-1.5-18-B15-A-P12](https://jlcmc.com/product/s/C02/CCLE/standard-spur-gear-pressure-angle-20-module-1.5), US$4.13 | [KHK SS1.5-18](https://catalog.khkgears.us/item/spur-gears/spur-gears-ss/ss1-5-18), US$15.07, bore it out to 12 H7 |
| Ball bearing 6805-2RS, 25 x 37 x 7 | 3 | [McMaster 5972K158](https://www.mcmaster.com/5972K158/), US$12.47 | [Bearings Canada](https://bearingscanada.com/products/6805-2rs-sealed-bearing-25x37x7), C$14.79, look first |
| Ball bearing 6802-2RS, 15 x 24 x 5 | 3 | [McMaster 5972K277](https://www.mcmaster.com/5972K277/), US$8.57 | [AliExpress 4000909595515](https://www.aliexpress.com/item/4000909595515.html), C$10.68 for 10, look first |
| Wave washer for a 24 mm bearing | 3 | [McMaster 9714K17](https://www.mcmaster.com/9714K17/), US$14.41 for 10 | [Smalley SSB-0095](https://www.smalley.com/wave-spring/ssb-0095), look first |
| Hexagon standoff M6 x 60, steel, 10 across flats | 6 | [DigiKey 732-10675-ND](https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/970600611/6174895), C$2.89 | [Newark and others, Würth 970600611](https://www.findchips.com/search/970600611), US$1.47 to 2.25 |
| M6 x 12 countersunk, black | 9 | [McMaster 91294A236](https://www.mcmaster.com/91294A236/), US$14.63 for 100 | [Bolt Depot 13279](https://boltdepot.com/Product-Details?product=13279), US$0.20 each |
| M4 x 35 countersunk, black | 3 | [McMaster 91294A202](https://www.mcmaster.com/91294A202/), US$11.59 for 50 | [Bolt Depot 13264](https://boltdepot.com/Product-Details?product=13264), US$0.27 each |
| M4 heat-set insert, 6.3 x 4.7 | 3 | [McMaster 94459A150](https://www.mcmaster.com/94459A150/), US$10.82 for 50 | none checked |

Everything for one hand, motor and filament included, costs about C$1,050.

## Open questions

- The press fits for bearings and steel cores need one test print on your printer first.
- The leg angle of the spring comes from the shop page. Measure one spring before you print the body.
- Tooth strength, heat and the snap-shut time are calculated only.
