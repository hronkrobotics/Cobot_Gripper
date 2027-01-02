# Build OLGA Link

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Link, the arm gripper: a black printed body with two slim fingers on parallel arms, half open](../../docs/img/link_hero.jpg)

**{steps} steps, about {hours} hours of work without the board, plus {glue_days} days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Two strong springs close this hand, also without power. They go in at step 12. From then on: glasses on, no fingers between the arms, and the board stays plugged into the motor. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_LINK.md)
- [ ] [Printed parts and bench tools](../PRINT.md#olga-link)
- [ ] [Metal parts](../ORDER_METAL.md#olga-link), without the cam disc. That one comes last
- [ ] [Board](../../electrical/README.md), soldered and tested alone
- [ ] [Motor, turned by hand with a meter on its plug, plus contact marked](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first)
- [ ] From the house: strong string, strong rubber bands, two wood blocks 50 mm high, foam 60 mm wide, a stick 100 mm long, a paint marker, a phone that films in slow motion, and a second person for step 13

**The plan:** you build the hand once with a printed trial cam and no springs. When it runs freely, the metal cam and the springs go in, in steps 12 and 13. The hand comes apart three times for that.

**Right** is always the side of the USB window. In pictures from the front it is on the left. The **front** has the word OLGA on it, the **rear** has the cable.

## Measure these things first

Ten minutes with a caliper, before you order the metal parts. The makers do not publish these sizes, or they differ.

| Measure | Good | If not |
|---|---|---|
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the cam disc |
| Length of the whole motor | 45.3 mm or less | Sand the inside of the rear door |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more | Grind the four screws. An older UR5 (CB3) has only 6 mm: 9.0 mm long for it |
| Your 688 bearings, outside | 16.0 mm | Print the [coupon](../PRINT.md#print-the-test-coupon-first) again with your bearing |

<!-- source: dev/tests/protocols/1_before_power.md, T01 A2 to A4. Recess 15 mm: drawings/cam_disc.pdf, the boss is 14.90 0/-0.05 -->
