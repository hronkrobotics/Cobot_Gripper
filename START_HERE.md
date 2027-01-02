# Start here

**[Build a hand](#build-a-hand)** · **[My hand is built, connect it](#my-hand-is-built-connect-it)**

> **Status: CAD and design complete, initial prototyping underway.** Forces and times are calculated, so test every step on your own hand. Read [SAFETY.md](SAFETY.md) before you touch a motor or a spring: the springs close the hand even without power.

## Build a hand

Take OLGA Link for bins, OLGA Rail for work on a table and OLGA Iris for tubes and other round parts. If more than one would do, take OLGA Rail, it is the easiest to build. [Which hand for what](docs/how_it_works/README.md#which-hand-for-what)

1. **Buy** the parts, one motor first, also when you build [all three](bom/README.md#all-three-hands-at-once): [OLGA Link](bom/OLGA_LINK.md), [OLGA Rail](bom/OLGA_RAIL.md) or [OLGA Iris](bom/OLGA_IRIS.md).
2. **Print** a test piece, then the rest: [OLGA Link](mechanical/PRINT.md#olga-link), [OLGA Rail](mechanical/PRINT.md#olga-rail) or [OLGA Iris](mechanical/PRINT.md#olga-iris).
3. **Order the metal** when the test pieces fit: [OLGA Link](mechanical/ORDER_METAL.md#olga-link), [OLGA Rail](mechanical/ORDER_METAL.md#olga-rail) or [OLGA Iris](mechanical/ORDER_METAL.md#olga-iris).
4. **Solder the board**, the same one for every hand: [on a PCB](electrical/olga_board/BUILD_PCB.md) or [on perfboard](electrical/olga_board/BUILD_PERFBOARD.md).
5. **Assemble** it and test it on the bench: [OLGA Link](mechanical/link/BUILD.md), [OLGA Rail](mechanical/rail/BUILD.md) or [OLGA Iris](mechanical/iris/BUILD.md).
6. **Put it on the robot** and pick the first part: [Universal Robots](software/robot/ur/README.md) or [Dobot CR3](software/robot/dobot_cr3/README.md).

- **What you can do today:** order the bought parts, print the test coupon and the small parts.
- **What waits:** the metal parts. First the printed test pieces must fit. The motor must also pass [one check](dev/tests/protocols/1_before_power.md): turn it by hand with a multimeter on its plug. If it shows 0 V, stop, because the brake cannot work. To risk less money, order only the motor first and do this check. It costs about three weeks.
- **What comes last:** the metal disc of OLGA Link, the cam. Order it when the hand has run freely with a printed one.
- **How long it takes:** about <!--=link.build_h-->16<!--/--> hours of work for OLGA Link, <!--=rail.build_h-->11<!--/--> for OLGA Rail and <!--=iris.build_h-->11<!--/--> for OLGA Iris, and for the board about 5 hours with a PCB or a day on perfboard, all by our guess. With parcels and glue plan about three months for OLGA Link and two for each of the others.
- **What you need:** a 3D printer with a hardened nozzle, a soldering iron, a multimeter, hex keys and a bench supply with a current limit: [tools](bom/TOOLS.md).
- **When something is wrong:** see [when to stop](docs/safety_details.md#when-to-stop-building), then open an [issue](https://github.com/hronkrobotics/Cobot_Gripper/issues) with a photo.

<details>
<summary>The plan, week by week</summary>

- **Weeks 1 to 3:** order, print, solder the board.
- **Weeks 3 to 4:** the motor arrives. Turn it by hand, then order the metal.
- **Weeks 5 to 7:** set up the motor with the tested board. The metal arrives. OLGA Link makes its first run with the printed cam.
- **Weeks 7 to 9:** OLGA Rail and OLGA Iris: glue, build, brake test, robot. OLGA Link: the metal cam is on its way, glue the arms.
- **Weeks 10 to 12:** OLGA Link: build, brake test, robot.

This is the sum of the delivery times plus the glue, an estimate. The motor needs 7 to 15 business days, some bearings up to 25 days, and metal parts about a week to make and 8 to 12 business days to arrive. Customs and holidays are not in it.

</details>

<!-- source: hours: steps.json of each hand. Weeks and delivery: our own sum, bom/README.md. The shop showed 5 to 19 January 2027 for the bearings on 25 December 2026 -->

## My hand is built, connect it

Go to [software](software/README.md): the first 10 minutes, then Python, Universal Robots, Dobot, ROS 2 or another robot.
