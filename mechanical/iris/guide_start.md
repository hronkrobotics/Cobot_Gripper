# Build OLGA Iris

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Iris, the three-finger gripper: a dark printed body with three curved arms and three orange fingers, half open](../../docs/img/iris_hero.jpg)

**{steps} steps, about {hours} hours of work without the board, plus {glue_days} days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Three springs close this hand, also without power. They go in at step 8. From then on: glasses on, never open the fingers with your hands, and the board stays plugged into the motor whenever a finger moves. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Print the test coupon first.** It is a small print with pieces of the real parts. [Try every piece](../print_coupon/README.md), then print the hand. Some round fits still need a little sandpaper after that, the steps say where.

![Test coupon of OLGA Iris: eleven small pieces of the real parts with numbers, five rings for the small bearing and a piece of a soft finger](../print_coupon/coupon_iris.jpg)

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_IRIS.md)
- [ ] [Printed parts](../PRINT.md#olga-iris), Body and Crown one after the other on the same printer
- [ ] [Metal parts](../ORDER_METAL.md#olga-iris)
- [ ] [Board](../../electrical/README.md), soldered and tested alone, with [firmware](../../software/firmware_ak/README.md) 2.11 or newer. Older firmware does not know OLGA Iris
- [ ] [Motor, turned by hand with a meter on its plug, plus contact marked](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first)
- [ ] From the house: strong string, tape, a rubber band, a towel, a pencil, dry cardboard, kitchen foil, a block of soft foam, a phone that films 240 pictures in a second, and a second person for step 8

**The plan:** you build the hand once without springs, and the motor moves it slowly (step 7). When it runs freely, you take it apart again and the springs go in (step 8). Do the gluing of steps 1 and 2 on the same day, then one day of waiting is enough. The leads of step 3 fit into that day.

**Front** has the words OLGA and IRIS on it, **rear** has the cable. The **window** is the hole for the USB plug. **Right** is always the side of the window. In pictures from the front it is on the left.

## Measure these things first

Ten minutes with a caliper. The makers do not publish these sizes, or they differ. Measure them before you print the body and order the metal parts.

| Measure | Good | If not |
|---|---|---|
| Angle between the two legs of a free spring, and its outside | 72 degrees, 15 more or less, and 24.6 mm outside | Ask for help: the slots for its legs must change |
| Width of the steel cores over two flat sides | 9.8 to 10.0 mm | Over 10.05 mm: sand the sockets of sectors and arms |
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the hub |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more | Grind the four screws. An older UR5 (CB3) has only 6 mm: 9.0 mm long for it |

<!-- source: motor and robot: dev/tests/protocols/1_before_power.md, T01 A2 to A4. Recess 15 mm: drawings/hub.pdf, the boss is 14.94 +/-0.02. Hexagon: the printed socket is 10.1. Spring: 15 degrees is the limit that mechanical/tolerances/iris_drive.py assumes -->
