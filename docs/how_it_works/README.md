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

Only the drive in the middle is different. Fingers, motor, board, programs and robot plate are the same in both hands. To change from one hand to the other you take out four screws and one plug.

| Page | What it explains | Its files |
|---|---|---|
| [Drive of OLGA Link](drive_link.md) | a cam disc swings two arms per finger, and holds the open hand without power | [mechanical/link](../../mechanical/link) |
| [Drive of OLGA Rail](drive_rail.md) | one gear pushes two jaws apart on ball bearing rails | [mechanical/rail](../../mechanical/rail) |
| [Body and foot](body_and_foot.md) | holds everything, carries the force to the robot, takes the heat of the motor away | [mechanical](../../mechanical/README.md) |
| [Fingers](fingers.md) | touch the part: hard, long or soft, one screw each | [mechanical/common](../../mechanical/common) |
| [Electronics and power](electronics_and_power.md) | board, brake, cable, 24 V | [electrical/olga_board](../../electrical/olga_board/README.md) |
| [Firmware and control](firmware_and_control.md) | grips with a chosen force, watches for faults | [software/firmware_ak](../../software/firmware_ak/README.md) |
| [Robot interfaces](robot_interfaces.md) | how a robot, a PLC or a computer talks to the hand | [software](../../software/README.md) |
| [Camera](camera.md) | optional camera on the foot | [mechanical/options](../../mechanical/options/README.md) |
| [Simulation and tests](simulation_and_tests.md) | what was calculated, and how to measure a real hand | [simulation](../../dev/simulation/README.md), [tests](../../dev/tests/README.md) |

## Which hand for what

**Take OLGA Link for bins.** It is the slimmer one and reaches deeper. Parked fully open, it should stay open without power. In return its fingertips move on an arc, so your robot program must follow in height. It gives way more, and the widest parts are held by the springs only.

**Take OLGA Rail for work on a table, for trays and for exact places.** Its fingertips stay at one height, and it is shorter, which is easier on the wrist of the robot. It is also easier to build, nearly everything is screwed. In return its body is too wide for deep bins, and an open hand closes when the power goes.

Both hands miss parts that lie close to the wall of a bin, see [bin picking](../../dev/simulation/README.md#bin-picking). Both are for light parts only: [how heavy a part may be](../../SAFETY.md#how-heavy-a-part-may-be).

## The two hands in numbers

| | OLGA Link | OLGA Rail |
| --- | --- | --- |
| Opening | 0 to <!--=link.opening_mm-->140<!--/--> mm | 0 to <!--=rail.opening_mm-->140<!--/--> mm |
| Grip force on each finger, without a time limit | <!--=link.grip_always_low_N-->65<!--/--> to <!--=link.grip_always_high_N-->70<!--/--> N, for parts up to <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=rail.grip_always_low_N-->62<!--/--> to <!--=rail.grip_always_high_N-->80<!--/--> N |
| Short grip, for about four minutes on OLGA Link and one on OLGA Rail | <!--=link.grip_short_low_N-->83<!--/--> to <!--=link.grip_short_high_N-->99<!--/--> N, for parts up to <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=rail.grip_short_low_N-->96<!--/--> N |
| Grip without power, springs only | <!--=link.springs_closed_N-->29<!--/--> N closed, <!--=link.springs_open_N-->49<!--/--> N open | <!--=rail.springs_closed_N-->22<!--/--> N closed, <!--=rail.springs_open_N-->55<!--/--> N open |
| Mass | <!--=link.mass_kg-->1.29<!--/--> kg | <!--=rail.mass_kg-->1.40<!--/--> kg |
| Width closed, at 60 mm, open | <!--=link.width_closed_mm-->119<!--/-->, <!--=link.width_60_mm-->139<!--/-->, <!--=link.width_open_mm-->219<!--/--> mm | <!--=rail.width_closed_mm-->160<!--/-->, <!--=rail.width_60_mm-->160<!--/-->, <!--=rail.width_open_mm-->212<!--/--> mm |
| Height, robot flange to fingertip | <!--=link.tip_closed_mm-->230.8<!--/--> mm closed, <!--=link.tip_open_mm-->211.1<!--/--> mm open | <!--=rail.tip_closed_mm-->168.5<!--/--> mm, always |
| Play at the fingertip while the springs pull | <!--=link.play_mm-->0.05<!--/--> to <!--=link.play_high_mm-->0.07<!--/--> mm | <!--=rail.play_mm-->0.02<!--/--> to <!--=rail.play_high_mm-->0.04<!--/--> mm |
| A fingertip gives way at 50 N of grip | <!--=fea.link_give_grip_50N_mm-->2.17<!--/--> mm at most | <!--=fea.rail_give_grip_50N_mm-->0.21<!--/--> mm at most |

<!-- source: four minutes and one: software/firmware_ak/CONTROL.md, section Heat, 100 N on a 60 mm part -->

10 N is about the weight of 1 kg. After a short grip the force slowly falls to the value without a time limit. The firmware stops at 100 N because the printed fingers are made for that, and for 80 N in a long hold. For grips of many hours give OLGA Link 50 N at most, or 35 N for parts wider than 70 mm: [why](../../dev/simulation/README.md#strength).

<!-- source: 100 N short, 80 N long: mechanical/common/FINGERS.md. 50 and 35 N: dev/simulation/README.md, Strength -->

A UR20 or UR30 needs an [adapter plate](../../mechanical/options/README.md#adapter-for-ur20-and-ur30). What the arm can carry: [loads on the robot flange](robot_interfaces.md#loads-on-the-robot-flange). Every calculation and chart: [results](../results/README.md). Why it is made this way: [decisions](../decisions.md).
