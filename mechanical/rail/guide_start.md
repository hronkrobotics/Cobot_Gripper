# Build OLGA Rail

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Rail, the parallel gripper: a black printed body with two fingers that slide on steel rails, half open](../../docs/img/rail_hero.jpg)

**{steps} steps, about {hours} hours of work without the board, plus {glue_days} days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Springs close this hand, also without power. They go in at step 7. From then on: glasses on, never open the jaws with your fingers, and the board stays plugged into the motor whenever a jaw moves. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_RAIL.md)
- [ ] [Printed parts and bench tools](../PRINT.md#olga-rail)
- [ ] [Metal parts](../ORDER_METAL.md#olga-rail)
- [ ] [Board](../../electrical/README.md), soldered and tested alone
- [ ] [Motor, turned by hand with a meter on its plug, plus contact marked](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first), the rails before you print the shells
- [ ] From the house: a 4 mm drill bit, strong string, foam 60 mm wide, a stick 100 mm long, a flat piece of wood 40 x 20 mm and 5 to 6 mm thick, a towel, dry cardboard, a paint marker, a phone that films in slow motion, and a second person for steps 7 and 12

**The plan:** the hand first runs without springs (step 6), then with the thin springs only (step 7). When it creeps shut by itself, all springs go in. In steps 9 and 12 two loops of string move it, not the motor.

**Front** has the word OLGA on it, **rear** has the word RAIL and the cable. The **window** is the hole for the USB plug. **Right** is always the side of the window. In pictures from the front it is on the left.

## Measure these things first

Ten minutes with a caliper. The makers do not publish these sizes, or they differ. Measure the rails **before** you print the shells, the rest before you order the metal parts.

| Measure | Good | If not |
|---|---|---|
| Length of the rails | 149.5 to 150.5 mm | A little too long: grind one end. More than 151 mm: the rail seat in both shells must change |
| First hole of the rail to its end, at both ends | 4.0 to 5.5 mm, with 8 holes in all | Over 5.5 mm: grind that end. Under 4.0 mm: the drawing of the shells must change |
| Length Bar, printed and cold | 139.75 mm or more | Scale both shells in the slicer, for example by 100.3 % when 0.4 mm are missing |
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the hub |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more | Grind the four screws. An older UR5 (CB3) has only 6 mm: 9.0 mm long for it |

<!-- source: dev/tests/protocols/1_before_power.md, T01 A2 to A4. Rails: mechanical/rail/DESIGN.md, Parts to buy. Recess 15 mm: drawings/hub.pdf, the boss is 14.94 +/-0.02 -->
