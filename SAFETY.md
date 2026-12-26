# Safety

**The springs always want to close the hand, with and without power. Never put a hand between the fingers.** Everything else on this page follows from that.

> **Status: designed, not built, not tested.** All forces, speeds and times here are calculated. OLGA is not a safety device.

## What can hurt you

- **Pinching.** The motor presses with up to 100 N on each finger. The springs alone press with <!--=link.springs_closed_N-->29<!--/--> to <!--=link.springs_open_N-->49<!--/--> N on OLGA Link and <!--=rail.springs_closed_N-->22<!--/--> to <!--=rail.springs_open_N-->55<!--/--> N on OLGA Rail. Never put a finger into these places:
  - **OLGA Link: between each inner arm and the middle post of the body.** This is worse than between the pads. The gap is more than 25 mm wide when the hand is open and 1.5 mm when it is closed. The arm presses there with about three times the force at the pads.
  - **OLGA Rail: between the two metal finger seats, and at the side windows** where the jaws slide in and out.
- **A parked or open hand.** It is never a place for fingers. First put a wood block in, then switch the power off, then reach in.
- **Snapping shut.** In some faults an open hand closes in about 0.2 s, faster than you can pull your fingers out. The table below says when.
- **Springs under load.** The spring cartridge of OLGA Link has a lock. Locked, it stores about 140 N, in the hand it pushes with up to 170 N. On OLGA Rail a stretched spring can slip off its plug and fly.
- **Heat.** The plastic next to the motor can reach 60 °C in long, strong grips, and the motor plate too. The brake transistor on the board may reach 100 °C. If the brake transistor breaks, a small resistor in the printed foot gets very hot. A thermal fuse against it should then cut the 24 V, once. Nobody has tested that yet.
- **Wrong wiring.** Red is GND in the robot cable, gray is +24 V. Swapped wires can destroy the board, the motor and the tool port of the robot. Wire by pin number, never by color.
- **A falling hand.** The foot is printed plastic. If it breaks, nothing catches the hand. Never stand under it.
- **Glue on your skin.** Epoxy and Loctite can cause an allergy that stays. Wear nitrile gloves and open the window. Wipe glue off your skin with soap, never with alcohol. Take the gloves off before you use a drill, they can catch in it.
- **The robot itself.** It moves the hand with far more force than the hand has. The rules of the robot maker come first.

<!-- source: 100 N: software/registers/README.md. 60 °C: mechanical/link/motion.json and mechanical/rail/motion.json, heat. 100 °C and the resistor: electrical/olga_board/README.md. 0.2 s: tests/protocols/2_brake_and_size.md, T06. 140 and 170 N: mechanical/link/steps.json, spring lock, and mechanical/link/calc.py, SPRING -->

## What the hand does when power is lost

| What happens | An open hand | A held part |
| --- | --- | --- |
| **The robot switches its 24 V off**, or the robot cable comes out. Every emergency stop does this on a UR e-Series | The board brakes the motor. The hand closes slowly, in <!--=link.shut_off_s-->0.49<!--/--> to <!--=link.shut_time_s-->0.73<!--/--> s (OLGA Link) or <!--=rail.shut_off_s-->0.82<!--/--> to <!--=rail.shut_time_s-->1.22<!--/--> s (OLGA Rail) | The springs keep holding, weaker than the motor |
| The same, but OLGA Link is parked fully open | It should stay open. A knock may release it | Does not apply, a parked hand is empty |
| **24 V are there, but the motor driver is dead**, or the board restarts | **Snaps shut in about 0.2 s. Nothing stops that** | The springs keep holding |
| The 24 V go off and the brake is broken, or the motor plug is loose | **Snaps shut in about 0.2 s or less** | The springs keep holding |
| The robot stops, but keeps its 24 V on, like a safeguard stop on a UR | Stays where it is | Stays held |
| The 24 V come back | Does not open. It waits until your program activates it | Stays held by the springs |

<!-- source: times: tests/protocols/2_brake_and_size.md, T06, and electrical/olga_board/README.md, How the brake works. Stops of the UR: software/robot/ur/README.md. Restart by USB: software/firmware_ak/README.md, part 6 -->

These times are calculated, from fully open. The short time counts when the plug stays in, the long one when it is pulled. Then a finger ends with <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s (OLGA Link) or <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s (OLGA Rail).

Dobot does not say if an emergency stop of the CR3 cuts the tool power. Expect it, and find out with an empty hand.

**A known limit of this board:** it cannot switch its own 24 V off. If it gives no answer for about 4 s, the scripts for UR and for the Dobot (Lua) switch the tool power off and stop. They notice it only when they ask, so ask after each arm move with a part. A Python program on a PC cannot switch: it tells you to do it at once. The next version gets a switch that opens when the controller or the motor data line goes silent. First the bench test must show that a motor without power feeds its own plug.

## How heavy a part may be

When the 24 V go off, only the springs hold the part. In the same moment the arm brakes hard. This table shows the heaviest part that should then still stay in the hand:

| Size of the part between the pads | OLGA Link, smooth, oily or cardboard | OLGA Link, dry plastic | OLGA Rail, smooth, oily or cardboard | OLGA Rail, dry plastic |
| --- | --- | --- | --- | --- |
| under 40 mm | 0.5 kg | 0.7 kg | 0.3 kg | 0.4 kg |
| 40 mm and more | 0.6 kg | 0.9 kg | 0.5 kg | 0.7 kg |

<!-- source: our own sum, rounded down: kg = friction x force on each finger / 9.81. Two pads hold, and the load is the weight plus 1 g of braking on the way down. Friction 0.2 and 0.3: simulation/README.md, a guess from tables. Force: spring_N in mechanical/link/motion.json and mechanical/rail/motion.json minus the drag of the drive (loss/drag_Nm): Link 25.2 N at 0 mm and 30.5 N at 40 mm, Rail 16.1 N and 25.7 N. The springs alone give 28.6, 33.6, 21.8 and 31.3 N -->

- The numbers are calculated and have no reserve. Plan with half of them until you have tried your own part, see [T15](tests/protocols/6_slip_and_bin.md) and [T16](tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut).
- An arm that brakes harder than 1 g loses lighter parts, too.
- The arm may allow less than the table: [loads on the robot flange](subsystems/robot_interfaces.md#loads-on-the-robot-flange).
- **For a heavier part** use fingers that hold it by its shape, so that it cannot slide out. Or put a fence round the robot.
- Nobody stands under a part that the hand carries.

## At the bench

1. Wear glasses when a spring goes in or out, and in every brake test. Never look along a spring.
2. **OLGA Link:** lock both spring cartridges before you build them in or take them out. Keep a cable tie round the locked spring until it lies between its arms.
3. Use a supply with a current limit. The limits for each step are on the [board page](electrical/olga_board/README.md#first-power-on-in-safe-steps).
4. Measure before you plug in: +24 V on pin 5 and GND on pin 8 of the robot cable. Then switch the 24 V off, wait 10 seconds, and only then plug in. Do the same with the motor lead: find plus and minus first, switch off, wait, plug in. The maker of the motor does not publish which contact is plus.
5. Never connect 24 V and a normal USB cable at the same time. A cable with its 5 V wire cut works, or a USB to RS485 adapter.
6. Plugging in USB can restart the board. On an ESP32-C3 a program on the PC can do it too, when it opens the USB port. Then an open hand can snap shut. Close the hand first.
7. Do the first run without springs. Then do the first [brake test](tests/protocols/2_brake_and_size.md) with weak springs, without any power, with foam below and nobody near. Only then put all springs in, home the hand, and pull the power.
8. The motor has one plug for 24 V and data together. Never pull it to test a broken data line. Use the command `silent`, see [first start](software/firmware_ak/README.md#2-first-start-in-safe-steps).
9. To work between the fingers, put a block of wood in that is 5 mm smaller than the opening. Hold it with pliers. Then switch off. Then reach in. When you are done, take your hands out first. Then pull the block out with pliers. The hand closes when the block is gone.
10. Sand PET-CF wet or with a dust mask. Solder with fresh air.
11. Never open sprung arms or jaws by hand before the tested board is plugged into the motor lead. Connect the board to nothing else. The turning motor then feeds the brake, and the hand should move slowly. This is not proven until [T02, line A1](tests/protocols/1_before_power.md#t02-motor-alone) and [T06](tests/protocols/2_brake_and_size.md) are done. So wear glasses, use weak springs or one spring, and a block, a stick or string loops. Never put fingers between the arms or jaws.
12. **Board dark and the hand warm?** Switch the tool power off. Pull the robot plug, with your hands away from the fingers. Do not go on looking for the fault with the power on.

## On the robot

1. Before you take the hand off or change a finger, put the part down and close the hand. Then switch the tool power off. Also put the hand on only with the tool power off.
2. Enter the mass and the tool point of the hand into the robot. The values are on the pages for the [Dobot CR3](software/robot/dobot_cr3/README.md) and for [Universal Robots](software/robot/ur/README.md).
3. Set **the lowest force limit that your robot offers**. The table below says where. It can still be more than this body is made for, and then a printed shell can crack.
4. Touch a part with **30 N or less** when only one finger may touch it first. Then grip harder.
5. Load a fingertip with **at most 50 N from the side**. The foot of the hand is the weak place.
6. First moves: 10 % speed, one hand on the stop button, nobody else in reach. Do the first bumps against soft foam, also at 10 % speed.
7. Stay away from an open hand while it has power. Open it only as far as you need.
8. Before a break, put the part down and close the hand. The command `park` does this on OLGA Rail, but it leaves OLGA Link wide open. A knock can release a parked hand, so nobody reaches in.
9. If the hand reports a broken brake, switch the 24 V off at once. Support the part from below, with your hands away from the fingers. Repair the board before you use the hand again.
10. After every bump look at the foot, its four side screws and both shells. With a crack or a white line the hand comes off the robot.
11. Never stand under the hand. Nothing catches it if the foot breaks.

| Robot | The lowest force limit | What we know about it |
| --- | --- | --- |
| Universal Robots e-Series | Installation, Safety, Robot Limits, Factory Presets. Move the slider all the way to **Most Restricted**. You need the safety password of the robot | Read the number beside Tool Force on your screen. The manual does not print it for this step, its picture shows a higher step with 150 N. In the older UR5 manual the lowest value is 100 N |
| Dobot CR3 | Collision detection on **level 5**, the most sensitive one. Level 0 switches it off | Dobot names no force for the levels. With a load at high speed level 5 may stop without a bump. Then go slower, not to a lower level |

The body is made for 50 N from the side at a fingertip. By our strength calculation a printed shell starts to bend for good at about <!--=fea.link_yield_side_N-->125<!--/--> N on OLGA Link and <!--=fea.rail_yield_side_N-->150<!--/--> N on OLGA Rail. At 150 N it can crack. A fast arm can hit harder than its limit, because it needs a moment to stop. So a low speed helps as much as a low limit.

<!-- source: Universal Robots, PolyScope 5 Software Handbook SW 5.25, 2.6.1 Robot Limits, and UR5/CB3 User Manual, safety limits: 100 to 250 N. Dobot, DobotStudio Pro User Guide V4.7.0, 10.11.1 Safety limits and SetCollisionLevel: 1 to 5, the larger the more sensitive. All read on 2026-12-25. Yield: simulation/fea/olga/results/link.md and rail.md -->

<!-- source: 10 %: tests/README.md, Safety first. 50 N: mechanical/link/DESIGN.md, Strength of the body. Broken brake: software/firmware_ak/README.md, part 5 -->

## What the hand is not

- **Not a safety device.** It has no safety function, no certificate and no second channel.
- **Not rated for work near people.** A robot sold for work beside people does not change that. Robot, hand, part and place together need your own risk assessment.
- **Not a scale.** It works out its force from the motor current. Nothing measures it.
- **Not finished.** The brake, the strength and the heat exist only as calculations until somebody has worked through the [tests](tests/README.md).

Next: [START_HERE.md](START_HERE.md).
