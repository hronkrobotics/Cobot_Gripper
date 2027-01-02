# Build OLGA Rail

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Rail, the parallel gripper: a black printed body with two fingers that slide on steel rails, half open](../../docs/img/rail_hero.jpg)

**{steps} steps, about {hours} hours of work, plus {glue_days} days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Springs close this hand, also without power. They go in at step 7. From then on: glasses on, never open the jaws with your fingers, and the board stays plugged into the motor whenever a jaw moves. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_RAIL.md)
- [ ] [Printed parts and bench tools](../PRINT.md#olga-rail)
- [ ] [Metal parts](../ORDER_METAL.md#olga-rail)
- [ ] [Board](../../electrical/README.md), soldered and tested alone
- [ ] [Motor, turned by hand with a meter on its plug](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first), the rails before you print the shells

**The plan:** the hand first runs without springs (step 6), then with the thin springs only (step 7). When it creeps shut by itself, all springs go in.

**Front** has the word OLGA on it, **rear** has the word RAIL and the cable. The **window** is the hole for the USB plug.
