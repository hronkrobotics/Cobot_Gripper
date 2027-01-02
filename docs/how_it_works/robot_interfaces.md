# Robot interfaces

How a hand is fixed to a robot, which cable it needs, and what the robot has to carry. All three hands use the same plate, cable and commands.

> **Status: CAD and design complete, initial prototyping underway.** Masses, loads and forces are calculated. No robot has run this software yet.

**Hand is built and you want to use it?** Go to [software](../../software/README.md). Wiring by pin number and the first grip are on the page of your robot: [Dobot CR3](../../software/robot/dobot_cr3/README.md) · [Universal Robots](../../software/robot/ur/README.md) · [ROS 2](../../software/ros2/README.md) · [any other robot with Modbus RTU](../../software/registers/README.md)

| | |
|---|---|
| Flange | four M6 on a 50 mm circle (ISO 9409-1-50-4-M6): Dobot CR3, UR3e, UR5e, UR10e, UR16e |
| UR20, UR30 | with an adapter disc |
| Plug | M8 with 8 pins, two variants |
| Language | Modbus RTU over RS485 |

<!-- source: software/registers/README.md section 1, software/robot/ -->

## The flange

![The robot plate from above with its four low head screws](../img/system_robot_plate.jpg)

The plate goes on the robot first, with four M6 x 10 low head screws and one 6 mm dowel pin. The hand slides over the plate, and four M4 screws from the sides hold it. So you can take the hand off and the plate stays.

1. Measure how deep the threads in your robot flange are. You need 7 mm or more. CR3, UR3e and UR5e have 8 mm by their manuals. **An older UR5 (CB3) has only 6 mm:** grind the four screws to 9 mm for it.
2. Tighten the M6 screws with 5 N m.
3. Tighten the four side screws with 1.0 N m. Tighten them again after one day and after one week, because plastic settles.

<!-- source: mechanical/common/OLGA_SHARED.md, dev/tests/protocols/1_before_power.md T01 A4 -->

**UR20 and UR30 have a bigger flange**, with six M8 screws on an 80 mm circle. They need the adapter disc from the [options](../../mechanical/options/README.md). It is 12 mm of aluminum, adds about 0.26 kg and moves the hand 12 mm away from the robot. It costs about C$<!--=option.ur20_ur30_adapter_cad-->95<!--/-->. Tighten its M8 screws with 10 N m.

![The adapter disc for UR20 and UR30 with six M8 screws](../img/system_ur_adapter.jpg)

## Which plug does your robot have

Look at the wrist of your robot before you buy the cable.

| Robot | Plug at the wrist | Cable you need | Jumper JP1 on the board |
|---|---|---|---|
| Dobot CR3 | male pins | with female sockets | normal |
| UR e-Series, older | male pins | with female sockets | normal |
| UR e-Series, newer, and later arms | female sockets | with male pins | **swapped** |
| UR CB3 | male pins | with female sockets, power only | A and B come from a USB-RS485 adapter |

<!-- source: software/robot/ur/README.md section 1. First serial numbers with the female plug are listed there -->

The two cable types and their order numbers are in the [parts list](../../bom/README.md).

**In this cable red is GND and gray is +24 V.**

## Loads on the robot flange

**On a CR3 the hand uses up a large part of the load, and OLGA Link more than OLGA Rail.** The CR3 carries 3 kg, but only if the center of mass is at most 80 mm in front of the flange.

| | OLGA Link, 62 mm fingers | OLGA Rail, 62 mm fingers | OLGA Iris |
|---|---|---|---|
| Mass | <!--=link.mass_kg-->1.29<!--/--> kg | <!--=rail.mass_kg-->1.40<!--/--> kg | <!--=iris.mass_kg-->1.50<!--/--> kg |
| Its center of mass, from the flange | <!--=link.centre_mm-->84<!--/--> mm | <!--=rail.centre_mm-->71<!--/--> mm | <!--=iris.centre_mm-->75<!--/--> mm |
| Fingertips, from the flange | <!--=link.tip_closed_mm-->230.8<!--/--> mm | <!--=rail.tip_closed_mm-->168.5<!--/--> mm | <!--=iris.tip_closed_mm-->170.1<!--/--> mm |
| Heaviest part by bending moment | <!--=link.part_moment_kg-->0.55<!--/--> kg | <!--=rail.part_moment_kg-->0.80<!--/--> kg | <!--=iris.part_moment_kg-->0.75<!--/--> kg |
| Heaviest part by the strict reading | <!--=link.part_strict_kg-->none<!--/--> | <!--=rail.part_strict_kg-->0.10<!--/--> kg | <!--=iris.part_strict_kg-->0.05<!--/--> kg |

<!-- source of the last two lines: software/host/cobot_gripper/geometry.py heaviest_part, table in software/robot/dobot_cr3/README.md -->

Why two answers? The manual says nothing about tools that are longer but lighter.

- **Bending moment** is mass times distance. 3 kg at 80 mm give 2.35 N m. Take away the moment of the hand itself. What is left, divided by the distance to the fingertips, is the part. This is our own reading, not a promise of Dobot.
- **The strict reading** takes the 80 mm for every load, also for a light one. OLGA Link alone is already past that line.

<!-- source: software/robot/dobot_cr3/README.md, 3 kg x 80 mm x 9.81 -->

Both count for a hand that is held level, the worst case. Ask Dobot before you go near the limit. A camera or longer fingers make the window smaller. The command `cobot-gripper load link --part 0.2` gives you mass and center for your robot.

**On a UR arm** open the payload diagram in the manual of your arm. It shows the allowed mass for each distance of the center of mass. Enter hand plus part.

**The tips of OLGA Link move.** Fully open they are about 20 mm closer to the robot than closed. So take the tool center for the width of your part, the tables on the robot pages have it: [CR3](../../software/robot/dobot_cr3/README.md#load-and-tool-center), [UR](../../software/robot/ur/README.md#load-and-tool-center). The tips of OLGA Rail and OLGA Iris stay at one height.
