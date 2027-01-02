# Build OLGA Link

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Link, the arm gripper: a black printed body with two slim fingers on parallel arms, half open](../../docs/img/link_hero.jpg)

**{steps} steps, about {hours} hours of work, plus {glue_days} days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Two strong springs close this hand, also without power. They go in at step 12. From then on: glasses on, no fingers between the arms, and the board stays plugged into the motor. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_LINK.md)
- [ ] [Printed parts and bench tools](../PRINT.md#olga-link)
- [ ] [Metal parts](../ORDER_METAL.md#olga-link), without the cam disc. That one comes last
- [ ] [Board](../../electrical/README.md), soldered and tested alone
- [ ] [Motor, turned by hand with a meter on its plug](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first)

**The plan:** you build the hand once with a printed trial cam and no springs. When it runs freely, the metal cam and the springs go in, in steps 12 and 13.

**Right** is always the side of the USB window. The **front** has the word OLGA on it, the **rear** has the cable.
