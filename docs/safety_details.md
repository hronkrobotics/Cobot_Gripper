# Safety, the details

The numbers and the rarer dangers behind [SAFETY.md](../SAFETY.md), for the person who builds the hand or puts it on a robot. Read the short page first.

> **Status: CAD and design complete, initial prototyping underway.** All forces, speeds and times here are calculated. OLGA is not a safety device.

## What can hurt you

- **Pinching.** The motor presses with up to 100 N on each finger, on OLGA Iris with up to about 50 N. The springs alone press with <!--=link.springs_closed_N-->29<!--/--> to <!--=link.springs_open_N-->49<!--/--> N on OLGA Link, <!--=rail.springs_closed_N-->22<!--/--> to <!--=rail.springs_open_N-->55<!--/--> N on OLGA Rail and <!--=iris.springs_closed_N-->7<!--/--> to <!--=iris.springs_open_N-->47<!--/--> N on OLGA Iris.
- **One finger that is stopped alone** gets the force of all fingers together. Ask for 30 N per finger, and your hand between one finger and the body gets 60 N on OLGA Link and OLGA Rail, and 90 N on OLGA Iris. Never close OLGA Iris on a fixed part that only one finger can reach. That finger gets the whole motor and all three springs, up to 178 N. That is up to 2.4 times our limit for a printed arm, and wide open almost enough to bend it for good. A loose part is fine, because it moves until all three fingers touch it.
- **Between each inner arm and the middle post of OLGA Link** it is worse than between the pads. The gap is more than 25 mm wide when the hand is open and 1.5 mm when it is closed. The arm presses there with about three times the force at the pads.
- **Between the arms of OLGA Iris and its crown** there is 1 mm of air, and two neighboring arms come close to each other when the hand closes. Keep cables and sleeves away from there.
- **Springs under load.** The spring cartridge of OLGA Link has a lock. Locked, it stores about 140 N, in the hand it pushes with up to 170 N. On OLGA Rail a stretched spring can slip off its plug and fly. The three springs of OLGA Iris are wound up while you build it, and an arm that slips out of your hand hits hard.
- **Heat.** The plastic next to the motor can reach 60 °C in long, strong grips, and the motor plate too. The brake transistor on the board may reach 100 °C. If it breaks, a small resistor in the printed foot gets very hot. A thermal fuse against it should then cut the 24 V, once. Nobody has tested that yet.
- **Wrong wiring.** Swapped wires can destroy the board, the motor and the tool port of the robot.
- **Glue on your skin.** Epoxy and Loctite can cause an allergy that stays. Wear nitrile gloves and open the window. Wipe glue off your skin with soap, never with alcohol. Take the gloves off before you use a drill, they can catch in it.
- **Dust and fumes.** Sand PET-CF wet or with a dust mask. Solder with fresh air.
- **The robot itself.** It moves the hand with far more force than the hand has.

<!-- source: 100 N: software/registers/README.md. 60 °C: mechanical/link/motion.json and mechanical/rail/motion.json, heat. 100 °C and the resistor: electrical/olga_board/README.md. 0.2 s: dev/tests/protocols/2_brake_and_size.md, T06. 140 and 170 N: mechanical/link/steps.json, spring lock, and mechanical/link/calc.py, SPRING -->

## What the hand does when power is lost

| What happens | An open hand | A held part |
| --- | --- | --- |
| **The robot switches its 24 V off**, or the robot cable comes out. Every emergency stop does this on a UR e-Series | The board brakes the motor. The hand closes slowly, in <!--=link.shut_off_s-->0.49<!--/--> to <!--=link.shut_time_s-->0.73<!--/--> s (OLGA Link), <!--=rail.shut_off_s-->0.82<!--/--> to <!--=rail.shut_time_s-->1.22<!--/--> s (OLGA Rail) or <!--=iris.shut_off_s-->0.75<!--/--> to <!--=iris.shut_time_s-->1.13<!--/--> s (OLGA Iris) | The springs keep holding, weaker than the motor. On OLGA Iris a very soft grip gets stronger |
| The same, but OLGA Link is parked fully open | It should stay open. A knock may release it | Does not apply, a parked hand is empty |
| **24 V are there, but the motor driver is dead**, or the board restarts | **Snaps shut in about 0.2 s. Nothing stops that** | The springs keep holding |
| The 24 V go off and the brake is broken, or the motor plug is loose | **Snaps shut in about 0.2 s or less** | The springs keep holding |
| The robot stops, but keeps its 24 V on, like a safeguard stop on a UR | Stays where it is | Stays held |
| The 24 V come back | Does not open. It waits until your program activates it | Stays held by the springs |

<!-- source: times: dev/tests/protocols/2_brake_and_size.md, T06, and electrical/olga_board/README.md, How the brake works. Stops of the UR: software/robot/ur/README.md. Restart by USB: software/firmware_ak/README.md, part 6 -->

These times count from fully open. The short time counts when the plug stays in, the long one when it is pulled. Then a finger ends with <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s (OLGA Link), <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s (OLGA Rail) or <!--=iris.shut_speed_low_mm_s-->62<!--/--> to <!--=iris.shut_speed_high_mm_s-->92<!--/--> mm/s (OLGA Iris).

**After every snap of OLGA Iris** look at its three arms, above all around the steel cores of the fingers, and at the teeth of its sectors. They are printed. By calculation a snap from wide open stays just below the load that bends the arms for good. A new arm is a print of 50 g, a new sector one of 30 g.

Dobot does not say if an emergency stop of the CR3 cuts the tool power. Expect it, and find out with an empty hand.

**A known limit of this board:** it cannot switch its own 24 V off. If it gives no answer for about 4 s, the scripts for UR and for the Dobot (Lua) switch the tool power off and stop. They notice it only when they ask, so ask after each arm move with a part. A Python program on a PC cannot switch: it tells you to do it at once. The next version gets a switch that opens when the controller or the motor data line goes silent. First the bench test must show that a motor without power feeds its own plug.

## Heaviest part after a power cut

When the 24 V go off, only the springs hold the part. In the same moment the arm brakes hard. This is the heaviest part that should then still stay in the hand:

| Size and surface of the part | OLGA Link | OLGA Rail | OLGA Iris |
| --- | --- | --- | --- |
| under 40 mm, smooth, oily or cardboard | 0.5 kg | 0.3 kg | 0.1 kg |
| under 40 mm, dry plastic | 0.7 kg | 0.4 kg | 0.2 kg |
| 40 mm and more, smooth, oily or cardboard | 0.6 kg | 0.5 kg | 0.2 kg |
| 40 mm and more, dry plastic | 0.9 kg | 0.7 kg | 0.3 kg |
| 80 mm and more, smooth, oily or cardboard | 0.6 kg | 0.5 kg | 0.3 kg |
| 80 mm and more, dry plastic | 0.9 kg | 0.7 kg | 0.5 kg |

<!-- source: our own sum, rounded down: kg = friction x force on each finger / 9.81. Two pads hold, three on OLGA Iris, and the load is the weight plus 1 g of braking on the way down. Friction 0.2 and 0.3: dev/simulation/README.md, a guess from tables. Force: spring_N in the motion.json of each hand minus the drag of the drive (loss/drag_Nm): Link 25.2 N at 0 mm and 30.5 N at 40 mm, Rail 16.1 N and 25.7 N, Iris 4.7 N at 3 mm, 7.4 N at 40 mm and 11.0 N at 80 mm. The springs alone give 28.6, 33.6, 21.8, 31.3, 6.8, 9.4 and 13.4 N -->

- The numbers have no reserve. Try your own part first, see [T15](../dev/tests/protocols/6_slip_and_bin.md) and [T16](../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut).
- **A strong grip of OLGA Iris on a thin part lets go for a moment.** When the motor stops, the bent fingers spring open, and the weak springs need up to 16 ms to press again. In the simulation this happens from 20 N on parts up to 40 mm. Ask for 15 N or less if such a part must not move when the power goes.
- An arm that brakes harder than 1 g loses lighter parts, too.
- **For a heavier part** use fingers that hold it by its shape, so that it cannot slide out. Or put a fence round the robot.

## More rules at the bench

1. Keep a cable tie round a locked spring of OLGA Link until it lies between its arms.
2. The current limit of the supply for each step is on the [board page](../electrical/olga_board/README.md#first-power-on-step-by-step).
3. On an ESP32-C3 a program on the PC can restart the board, too, when it opens the USB port. Then an open hand can snap shut.
4. The first [brake test](../dev/tests/protocols/2_brake_and_size.md) goes with weak springs, without any power, with foam below and nobody near. Then put all springs in, home the hand, and pull the power. OLGA Iris has only one kind of spring, so its first brake test starts only 20 mm open.
5. The brake works only while the motor turns and feeds it. This is not proven until [T02, line A1](../dev/tests/protocols/1_before_power.md#t02-motor-alone) and [T06](../dev/tests/protocols/2_brake_and_size.md) are done. So open sprung arms or jaws with a block, a stick or string loops, with weak springs or one spring first.
6. The motor has one plug for 24 V and data together. Never pull it to test a broken data line. Use the command `silent`, see [move and grip](../software/firmware_ak/README.md#g-move-and-grip).

## More rules on the robot

1. Enter the mass and the tool point of the hand into the robot. The values are on the pages for the [Dobot CR3](../software/robot/dobot_cr3/README.md) and for [Universal Robots](../software/robot/ur/README.md).
2. Stay away from an open hand while it has power. Open it only as far as you need.
3. Before a break, put the part down and close the hand. The command `park` does this on OLGA Rail and OLGA Iris, but it leaves OLGA Link wide open.
4. After a broken brake repair the board before you use the hand again.
5. After the first soft touch with 30 N or less, 20 N on OLGA Iris, the hand may grip harder.
6. Do not let OLGA Iris wait wide open beside a part. If the motor driver stops, the blow of the fingers comes close to what its printed arms can take. Open it about 10 mm wider than the part.

<!-- source: 10 %: dev/tests/README.md, Safety first. 50 N: mechanical/link/DESIGN.md, Strength of the body. Broken brake: software/firmware_ak/README.md, part 5 -->

## The lowest force limit

| Robot | Where to set it | What we know about it |
| --- | --- | --- |
| Universal Robots e-Series | Installation, Safety, Robot Limits, Factory Presets. Move the slider all the way to **Most Restricted**. You need the safety password of the robot | Read the number beside Tool Force on your screen. The manual does not print it for this step, its picture shows a higher step with 150 N. In the older UR5 manual the lowest value is 100 N |
| Dobot CR3 | Collision detection on **level 5**, the most sensitive one. Level 0 switches it off | Dobot names no force for the levels. With a load at high speed level 5 may stop without a bump. Then go slower, not to a lower level |

Even the lowest limit can be more than the printed body is made for, and then a shell can crack. The body is made for 50 N from the side at a fingertip. By our strength calculation a printed part starts to bend for good at about <!--=fea.link_yield_side_N-->125<!--/--> N on OLGA Link, <!--=fea.rail_yield_side_N-->165<!--/--> N on OLGA Rail and <!--=fea.iris_yield_side_N-->130<!--/--> N on OLGA Iris. At 150 N it can crack. A fast arm can hit harder than its limit, because it needs a moment to stop. So a low speed helps as much as a low limit.

<!-- source: Universal Robots, PolyScope 5 Software Handbook SW 5.25, 2.6.1 Robot Limits, and UR5/CB3 User Manual, safety limits: 100 to 250 N. Dobot, DobotStudio Pro User Guide V4.7.0, 10.11.1 Safety limits and SetCollisionLevel: 1 to 5, the larger the more sensitive. All read on 2026-12-25. Yield: dev/simulation/fea/olga/results/link.md and rail.md -->

## When to stop building

Stop and find the reason first when

- the motor shows 0 V when you turn it by hand,
- you are not sure which motor contact is plus,
- the holes in the front ring of the motor are less than 4.5 mm deep,
- one number in the board test is wrong,
- something rubs or jams in the run without springs,
- the hand snaps shut in the brake test, even once. Take the springs out,
- `status` shows a brake current while the hand stands still. Switch the 24 V off at once,
- the plastic next to the motor gets warmer than 60 °C.

Never turn a limit up to get past one of these. If you cannot find the reason, open an [issue](https://github.com/hronkrobotics/Cobot_Gripper/issues) with a photo and your numbers.

<!-- source: dev/tests/protocols/1_before_power.md T01 A2, A4 and T02 A1, software/firmware_ak/README.md part 2, mechanical/rail/motion.json heat -->

## What the hand is not

- **Not a safety device.** It has no safety function and no second channel.
- **Not a scale.** It works out its force from the motor current. Nothing measures it.
- **Not finished.** The brake, the strength and the heat exist only as calculations until somebody has worked through the [tests](../dev/tests/README.md).
