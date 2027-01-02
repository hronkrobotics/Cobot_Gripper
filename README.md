# OLGA: Open Low-cost Gripper for Arms

Three robot grippers that you can print and build at home, with one motor, one board and one program for all of them.

![OLGA Link on the left, OLGA Rail in the middle, OLGA Iris on the right](docs/img/three_hands.jpg)

> **Status: CAD and design complete, initial prototyping underway.** The pictures come from the CAD, and every force and result is calculated or simulated. Measurements on the first prototype come next.

**[Build OLGA Link](mechanical/link/BUILD.md)** · **[Build OLGA Rail](mechanical/rail/BUILD.md)** · **[Build OLGA Iris](mechanical/iris/BUILD.md)** · [Parts and prices](bom/README.md) · [olga.hronk.ca](https://olga.hronk.ca) · [Safety](SAFETY.md)

## How it works

![All three hands without their cover, opening and closing](docs/img/olga_moving.gif)

The robot sends power and a command, like "close gently". The board inside the hand passes it on to the motor. The motor turns one part, and that part moves all fingers by the same amount. Springs always pull the fingers closed, so the hand should keep its grip when the power is gone.

| OLGA Link, for bins | OLGA Rail, for work on a table | OLGA Iris, for tubes and other round parts |
| --- | --- | --- |
| A flat disc with two spiral grooves swings the arms. Two arms per finger keep it upright. | A small gear pushes two toothed bars apart. The fingers slide straight on steel rails. | A small gear turns three toothed sectors. Each one swings an arm, and three fingers meet in the middle. |
| [More about this drive](docs/how_it_works/drive_link.md) | [More about this drive](docs/how_it_works/drive_rail.md) | [More about this drive](docs/how_it_works/drive_iris.md) |

```mermaid
flowchart LR
  R[Robot] -- power and commands --> B[OLGA board]
  B --> M[Motor]
  M --> D[Grooved disc or gear]
  D --> F[Two or three fingers]
  S[Springs] -- always pull closed --> F
```

OLGA Link and OLGA Rail open to <!--=link.opening_mm-->140<!--/--> mm, OLGA Iris to <!--=iris.opening_mm-->150<!--/--> mm. All three use the same motor, board and robot plate. OLGA Link and OLGA Rail also share their flat fingers. [Every part explained](docs/how_it_works/README.md) · [Which hand for what](docs/how_it_works/README.md#which-hand-for-what)

## Build it

1. **Buy** the parts: [OLGA Link](bom/OLGA_LINK.md), [OLGA Rail](bom/OLGA_RAIL.md) or [OLGA Iris](bom/OLGA_IRIS.md).
2. **Print** the plastic parts: [print files and settings](mechanical/PRINT.md).
3. **Order** the metal parts: [drawings and how to order](mechanical/ORDER_METAL.md).
4. **Solder** the board: [on a PCB](electrical/olga_board/BUILD_PCB.md) or [on perfboard](electrical/olga_board/BUILD_PERFBOARD.md).
5. **Assemble** it, with a picture for every step: [OLGA Link](mechanical/link/BUILD.md), [OLGA Rail](mechanical/rail/BUILD.md) or [OLGA Iris](mechanical/iris/BUILD.md).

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

All parts for one hand cost about C$<!--=link.cost_all_cad-->1,122<!--/--> for OLGA Link, C$<!--=rail.cost_all_cad-->1,261<!--/--> for OLGA Rail and C$<!--=iris.cost_all_cad-->1,037<!--/--> for OLGA Iris, before tax and some delivery, and with estimated prices for the metal. [Tools](bom/TOOLS.md) are C$<!--=tools.cost_cad-->791<!--/--> more, once: [parts and prices](bom/README.md).

## What is in the folders

| | Folder | What is in it |
| --- | --- | --- |
| **Build it** | [bom](bom/README.md) | Parts and prices |
| | [mechanical](mechanical/README.md) | Print files, drawings, build guides, CAD |
| | [electrical](electrical/README.md) | The controller board |
| **Use it** | [software](software/README.md) | Firmware, PC program, robot programs |
| **Background** | [docs](docs/README.md) | [How each part works](docs/how_it_works/README.md), results, report, decisions |
| **Change it** | [dev](dev/README.md) | Simulations, bench tests, scripts and the website. You do not need it to build a hand |

Built a part of it, or found a mistake? See [CONTRIBUTING.md](CONTRIBUTING.md).

## License and credits

[MIT](LICENSE). Design: [**Haroon Khalid**](https://haroon.hronk.ca). Sister project: [CR3 Robot Cell](https://github.com/hronkrobotics/CR3_Robot_Cell). [NorthPrint3D](https://northprint3d.ca) sponsored the PET-CF filament, a stiff plastic with short carbon fibers.

This project is not affiliated with CubeMars, Dobot, Universal Robots or Seeed. All names belong to their owners.
