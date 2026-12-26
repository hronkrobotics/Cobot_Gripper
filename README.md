# OLGA: Open Low-cost Gripper for Arms

Two robot grippers that you can print and build at home, with one motor, one board and one program for both.

![OLGA Link on the left, OLGA Rail on the right](docs/img/both_hero.jpg)

> **Status: designed, not built, not tested.** The pictures come from the CAD, and every force and result is calculated or simulated. You would be the first to build one.

**[Build OLGA Link](mechanical/link/BUILD.md)** · **[Build OLGA Rail](mechanical/rail/BUILD.md)** · [Parts and prices](bom/README.md) · [olga.hronk.ca](https://olga.hronk.ca) · [Safety](SAFETY.md)

## How it works

![Both hands without their front cover, opening and closing](docs/img/olga_moving.gif)

The robot sends power and a command, like "close gently". The board inside the hand passes it on to the motor. The motor turns one part, and that part moves both fingers by the same amount. Springs always pull the fingers closed, so the hand should keep its grip when the power is gone.

| OLGA Link, for bins | OLGA Rail, for work on a table |
| --- | --- |
| A flat disc with two spiral grooves swings the arms. Two arms per finger keep it upright. | A small gear pushes two toothed bars apart. The fingers slide straight on steel rails. |
| [More about this drive](subsystems/drive_link.md) | [More about this drive](subsystems/drive_rail.md) |

```mermaid
flowchart LR
  R[Robot] -- power and commands --> B[OLGA board]
  B --> M[Motor]
  M --> D[Grooved disc or gear]
  D --> F[Two fingers]
  S[Springs] -- always pull closed --> F
```

Both hands open to <!--=link.opening_mm-->140<!--/--> mm and use the same motor, board, fingers and robot plate. [Every part explained](subsystems/README.md) · [Which hand for what](subsystems/README.md#which-hand-for-what)

## Build it

1. **Buy** the parts: [OLGA Link](bom/OLGA_LINK.md) or [OLGA Rail](bom/OLGA_RAIL.md).
2. **Print** the plastic parts: [print files and settings](mechanical/PRINT.md).
3. **Order** the metal parts: [drawings and how to order](mechanical/ORDER_METAL.md).
4. **Solder** the board: [on a PCB](electrical/olga_board/BUILD_PCB.md) or [on perfboard](electrical/olga_board/BUILD_PERFBOARD.md).
5. **Assemble** it, with a picture for every step: [OLGA Link](mechanical/link/BUILD.md) or [OLGA Rail](mechanical/rail/BUILD.md).

You can buy and print now. The metal parts wait until your printed test parts fit, and the metal disc of OLGA Link comes last. [START_HERE.md](START_HERE.md) shows the whole way on one page.

> [!WARNING]
> The springs close the hand even without power. Never put a hand between the fingers. Read [SAFETY.md](SAFETY.md) before you touch a motor or a spring.

## Use it

Try it now, without a gripper. The first block starts a simulated hand, the second one goes into a second window:

```
git clone https://github.com/hronkrobotics/Cobot_Gripper
cd Cobot_Gripper
pip install -e software/host
cobot-gripper sim link --part 60

cobot-gripper -p socket://127.0.0.1:5020 activate
cobot-gripper -p socket://127.0.0.1:5020 open
cobot-gripper -p socket://127.0.0.1:5020 close --force 20
```

With a real hand: [Dobot CR3](software/robot/dobot_cr3/README.md) · [Universal Robots](software/robot/ur/README.md) · [ROS 2](software/ros2/README.md) · [Python](software/host/README.md) · [all software](software/README.md)

## What it costs

All parts for one hand cost about C$<!--=link.cost_all_cad-->1,121<!--/--> for OLGA Link or C$<!--=rail.cost_all_cad-->1,261<!--/--> for OLGA Rail, before tax and some delivery, and with estimated prices for the metal: [parts and prices](bom/README.md).

## What is in the folders

| | Folder | What is in it |
| --- | --- | --- |
| **Build it** | [bom](bom/README.md) | Parts and prices |
| | [mechanical](mechanical/README.md) | Print files, drawings, build guides, CAD |
| | [electrical](electrical/README.md) | The controller board |
| **Use it** | [software](software/README.md) | Firmware, PC program, robot programs |
| **Background** | [subsystems](subsystems/README.md) | How each part works |
| | [docs](docs/README.md) | Results, report, decisions |
| | [simulation](simulation/README.md) | Strength, bin picking, robot models |
| | [tests](tests/README.md) | How to measure a real hand |
| | [tools](tools/README.md), [site](site/README.md) | For maintainers |

Built a part of it, or found a mistake? See [CONTRIBUTING.md](CONTRIBUTING.md).

## License and credits

[MIT](LICENSE). Design: **Haroon Khalid**, [HRONK Robotics](https://haroon.hronk.ca). Sister project: [CR3 Robot Cell](https://github.com/hronkrobotics/CR3_Robot_Cell). North Print 3D sponsored the PET-CF filament, a stiff plastic with short carbon fibers.

OLGA Link is inspired by the shape of the Robotiq 2F-140. This project is not affiliated with Robotiq, CubeMars, Dobot, Universal Robots or Seeed. All names belong to their owners.
