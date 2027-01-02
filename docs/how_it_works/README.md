# How the hands work, part by part

For everybody who wants to understand a hand. These pages explain, the files are in [mechanical](../../mechanical/README.md), [electrical](../../electrical/README.md) and [software](../../software/README.md).

> **Status: CAD and design complete, initial prototyping underway.** Every number on these pages is calculated or simulated.

```mermaid
flowchart LR
  robot[Robot or PLC] -->|24 V and commands| board[OLGA board]
  board -->|power and CAN| motor[Motor]
  motor --> drive[Drive: cam or gear]
  springs[Springs] -->|always close| drive
  drive --> fingers[Fingers]
  fingers --> part[Part]
  motor -->|angle and current| board
```

Only the drive and the body around it are different. Motor, board, programs and robot plate are the same in all three hands. OLGA Link and OLGA Rail also share their fingers, OLGA Iris has three round ones of its own. To change from one hand to another you take out four screws and one plug.

| Page | What it explains | Its files |
|---|---|---|
| [Drive of OLGA Link](drive_link.md) | a cam disc swings two arms per finger, and holds the open hand without power | [mechanical/link](../../mechanical/link) |
| [Drive of OLGA Rail](drive_rail.md) | one gear pushes two jaws apart on ball bearing rails | [mechanical/rail](../../mechanical/rail) |
| [Drive of OLGA Iris](drive_iris.md) | one gear turns three arms, each with a round finger, and they close like the iris of a camera | [mechanical/iris](../../mechanical/iris) |
| [Body and foot](body_and_foot.md) | holds everything, carries the force to the robot, takes the heat of the motor away | [mechanical](../../mechanical/README.md) |
| [Fingers](fingers.md) | touch the part: hard, long or soft, one screw each (Link and Rail) | [mechanical/common](../../mechanical/common) |
| [Electronics and power](electronics_and_power.md) | board, brake, cable, 24 V | [electrical/olga_board](../../electrical/olga_board/README.md) |
| [Firmware and control](firmware_and_control.md) | grips with a chosen force, watches for faults | [software/firmware_ak](../../software/firmware_ak/README.md) |
| [Robot interfaces](robot_interfaces.md) | how a robot, a PLC or a computer talks to the hand | [software](../../software/README.md) |
| [Camera](camera.md) | optional camera on the foot | [mechanical/options](../../mechanical/options/README.md) |
| [Simulation and tests](simulation_and_tests.md) | what was calculated, and how to measure a real hand | [simulation](../../dev/simulation/README.md), [tests](../../dev/tests/README.md) |

## Which hand for what

**Take OLGA Link for bins.** It is the slimmer one and reaches deeper. Parked fully open, it should stay open without power. In return its fingertips move on an arc, so your robot program must follow in height. It gives way more, and the widest parts are held by the springs only.

**Take OLGA Rail for work on a table, for trays and for exact places.** Its fingertips stay at one height, and it is shorter, which is easier on the wrist of the robot. It is also easier to build, nearly everything is screwed. In return its body is too wide for deep bins, and an open hand closes when the power goes.

**Take OLGA Iris for tubes, cans, shafts and other round parts that stand free.** Its three fingers push a round part to the middle of the hand from every side. So the part ends up where you want it, even if your camera was a few millimeters wrong. It also holds a round part better against a push from the side. In return the fingers need <!--=tubes.iris_row_from_mm-->12<!--/--> to <!--=tubes.iris_square_to_mm-->24<!--/--> mm of room around the part, and it holds the least weight of the three. Do not take it for mixed parts in a bin.

All three hands miss parts that lie close to the wall of a bin, see [bin picking](../../dev/simulation/README.md#bin-picking). All are for light parts only: [how heavy a part may be](../../SAFETY.md#how-heavy-a-part-may-be).

## The three hands in numbers

| | OLGA Link | OLGA Rail | OLGA Iris |
| --- | --- | --- | --- |
| Fingers | 2 flat | 2 flat | 3 round |
| Opening | 0 to <!--=link.opening_mm-->140<!--/--> mm | 0 to <!--=rail.opening_mm-->140<!--/--> mm | 3 to <!--=iris.opening_mm-->150<!--/--> mm |
| Grip force on each finger for hours | <!--=link.hours_0_N-->60<!--/--> N closed, <!--=link.hours_80_N-->48<!--/--> N at 80 mm, <!--=link.hours_wide_N-->35<!--/--> N at <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=rail.hours_0_N-->62<!--/--> N closed, <!--=rail.hours_80_N-->80<!--/--> N at 80 mm | <!--=iris.hours_0_N-->22<!--/--> N closed, <!--=iris.hours_80_N-->27<!--/--> N at 80 mm, <!--=iris.hours_150_N-->46<!--/--> N wide open |
| Short grip, for about four minutes on OLGA Link and one on OLGA Rail | <!--=link.grip_short_low_N-->83<!--/--> to <!--=link.grip_short_high_N-->99<!--/--> N, for parts up to <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=rail.grip_short_low_N-->96<!--/--> N | no stronger short grip |
| Grip without power, springs only | <!--=link.springs_closed_N-->29<!--/--> N closed, <!--=link.springs_open_N-->49<!--/--> N open | <!--=rail.springs_closed_N-->22<!--/--> N closed, <!--=rail.springs_open_N-->55<!--/--> N open | <!--=iris.springs_closed_N-->7<!--/--> N closed, <!--=iris.springs_open_N-->47<!--/--> N open |
| Mass | <!--=link.mass_kg-->1.29<!--/--> kg | <!--=rail.mass_kg-->1.40<!--/--> kg | <!--=iris.mass_kg-->1.50<!--/--> kg |
| Width closed, at 60 mm, open | <!--=link.width_closed_mm-->119<!--/-->, <!--=link.width_60_mm-->139<!--/-->, <!--=link.width_open_mm-->219<!--/--> mm | <!--=rail.width_closed_mm-->160<!--/-->, <!--=rail.width_60_mm-->160<!--/-->, <!--=rail.width_open_mm-->212<!--/--> mm | <!--=iris.width_closed_mm-->147<!--/-->, <!--=iris.width_60_mm-->147<!--/-->, <!--=iris.width_open_mm-->167<!--/--> mm |
| Height, robot flange to fingertip | <!--=link.tip_closed_mm-->230.8<!--/--> mm closed, <!--=link.tip_open_mm-->211.1<!--/--> mm open | <!--=rail.tip_closed_mm-->168.5<!--/--> mm, always | <!--=iris.tip_closed_mm-->170.1<!--/--> mm, always |
| Play at the fingertip while the springs pull | <!--=link.play_mm-->0.05<!--/--> to <!--=link.play_high_mm-->0.07<!--/--> mm | <!--=rail.play_mm-->0.02<!--/--> to <!--=rail.play_high_mm-->0.04<!--/--> mm | <!--=iris.play_mm-->0.32<!--/--> to <!--=iris.play_high_mm-->0.48<!--/--> mm |
| A fingertip gives way at 50 N of grip | <!--=fea.link_give_grip_50N_mm-->2.17<!--/--> mm at most | <!--=fea.rail_give_grip_50N_mm-->0.21<!--/--> mm at most | <!--=fea.iris_give_grip_50N_mm-->0.95<!--/--> mm at most |

<!-- source: four minutes and one: software/firmware_ak/CONTROL.md, section Heat, 100 N on a 60 mm part -->

10 N is about the weight of 1 kg. On OLGA Link and OLGA Rail the firmware stops at 100 N, because the printed fingers are made for that, and for 80 N in a long hold. On OLGA Iris one arm may have to take the force of all three fingers, so the firmware gives much less torque. On OLGA Link the plastic round its glued pins sets the limit for hours: [why](../../dev/simulation/README.md#strength). Hold longer than that with more force, and the hand sets a warning after 30 minutes. It does not let go.

<!-- source: 100 N short, 80 N long: mechanical/common/FINGERS.md. For hours: the smaller one of motor and plastic, grip_for_ever() in software/host/cobot_gripper/geometry.py and dev/simulation/fea/olga/results/numbers_fea_*.json -->

A UR20 or UR30 needs an [adapter plate](../../mechanical/options/README.md#adapter-for-ur20-and-ur30). What the arm can carry: [loads on the robot flange](robot_interfaces.md#loads-on-the-robot-flange). Every calculation and chart: [results](../results/README.md). Why it is made this way: [decisions](../decisions.md).
