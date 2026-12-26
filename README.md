# OLGA: Open Low-cost Gripper for Arms

Two robot grippers for small robot arms that you can print and build at home, both open 0 to 140 mm, both with the motor inside one smooth body.

![OLGA Link on the left, OLGA Rail on the right](docs/img/both_hero.jpg)

> **Status: designed, not built, not tested.** The pictures come from the CAD. Every force, play, strength, time and simulation number in this repository is calculated. Prices are from December 2026, and the metal parts are an estimate.
>
> **Work in progress, December 2026.** Do not order yet. The last picking simulations are running, and the fit coupon, the build pictures of OLGA Link and the Fusion files get their last changes. A **?** means: not calculated yet.

| | OLGA Link | OLGA Rail |
| --- | --- | --- |
| How the fingers move | Two swinging arms per finger keep it parallel | Straight, on steel rails |
| Opening | 0 to <!--=link.opening_mm-->140<!--/--> mm | 0 to <!--=rail.opening_mm-->140<!--/--> mm |
| Grip force on each finger, without a time limit | <!--=link.grip_always_low_N-->65<!--/--> to <!--=link.grip_always_high_N-->70<!--/--> N, for parts up to <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=rail.grip_always_low_N-->62<!--/--> to <!--=rail.grip_always_high_N-->80<!--/--> N |
| Short grip, for about four minutes on OLGA Link and one on OLGA Rail | <!--=link.grip_short_low_N-->83<!--/--> to <!--=link.grip_short_high_N-->99<!--/--> N, for parts up to <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=rail.grip_short_low_N-->96<!--/--> N |
| Grip without power, springs only | <!--=link.springs_closed_N-->29<!--/--> N closed, <!--=link.springs_open_N-->49<!--/--> N open | <!--=rail.springs_closed_N-->22<!--/--> N closed, <!--=rail.springs_open_N-->55<!--/--> N open |
| Mass | <!--=link.mass_kg-->1.27<!--/--> kg | <!--=rail.mass_kg-->1.40<!--/--> kg |
| Width closed, at 60 mm, open | <!--=link.width_closed_mm-->119<!--/-->, <!--=link.width_60_mm-->139<!--/-->, <!--=link.width_open_mm-->219<!--/--> mm | <!--=rail.width_closed_mm-->160<!--/-->, <!--=rail.width_60_mm-->160<!--/-->, <!--=rail.width_open_mm-->212<!--/--> mm |
| Height, robot flange to fingertip | <!--=link.tip_closed_mm-->230.8<!--/--> mm closed, <!--=link.tip_open_mm-->211.1<!--/--> mm open | <!--=rail.tip_closed_mm-->168.5<!--/--> mm, always |
| Play at the fingertip while the springs pull | <!--=link.play_mm-->0.05<!--/--> to <!--=link.play_high_mm-->0.07<!--/--> mm | <!--=rail.play_mm-->0.02<!--/--> to <!--=rail.play_high_mm-->0.04<!--/--> mm |
| Parts, if you have the motor, the XIAO and filament | C$<!--=link.cost_owner_cad-->696<!--/--> | C$<!--=rail.cost_owner_cad-->849<!--/--> |
| Parts, if you buy everything | C$<!--=link.cost_all_cad-->1,057<!--/--> | C$<!--=rail.cost_all_cad-->1,210<!--/--> |
| Robots | Dobot CR3, Universal Robots e-Series | the same |

<!-- source: 100 N: software/registers/README.md, register 1002, and mechanical/common/FINGERS.md. Four minutes and one: software/firmware_ak/CONTROL.md, section Heat, 100 N on a 60 mm part -->

10 N is about the weight of 1 kg. After a short grip the force slowly falls to the value without a time limit. For grips of many hours OLGA Link should get less than it can do, 50 N, or 35 N for parts wider than 70 mm: the plastic round some glued pins is 18 % over our own limit at 70 N. The firmware stops at 100 N because the printed fingers are made for that, and for 80 N in a long hold. A UR20 or UR30 needs an extra adapter plate.

<!-- source: 100 N short, 80 N long: mechanical/common/FINGERS.md. Adapter: mechanical/common/OLGA_SHARED.md -->

**Build this: [START_HERE.md](START_HERE.md)** · **Read first:** [SAFETY.md](SAFETY.md) · **Shopping:** [parts and prices](bom/README.md) · **How it works:** [subsystems](subsystems/README.md) · **All results in charts:** [tests and results](docs/results/README.md) · **Why it is like this:** [decisions](docs/decisions.md) · **Project page, in 3D:** [hronkrobotics.github.io/Cobot_Gripper](https://hronkrobotics.github.io/Cobot_Gripper/)

---

## Which hand for which job

**Take OLGA Link for bins.** At 60 mm opening it is <!--=link.width_60_mm-->139<!--/--> mm wide, OLGA Rail is <!--=rail.width_60_mm-->160<!--/--> mm. Its fingertips also reach deeper. It can park: fully open, it should stay open without power. The limits:

- The fingertips move on an arc. They are about 20 mm nearer to the robot when the hand is open, and your robot program must follow that.
- Parts wider than <!--=link.grip_wide_mm-->134<!--/--> mm are held by the springs only.
- It gives way more: a fingertip moves <!--=link.give_grip_50N_mm-->0.62<!--/--> mm at 50 N of grip, on OLGA Rail <!--=rail.give_grip_50N_mm-->0.21<!--/--> mm.

**Take OLGA Rail for work on a table.** The fingertips stay at one height, so thin parts and exact places are easier to program. The hand is shorter, which is easier on the wrist of the robot. The limits:

- The body is never narrower than <!--=rail.width_closed_mm-->160<!--/--> mm, so deep or narrow bins are hard.
- It cannot park. When the power goes, an open hand closes.

**Both hands miss parts that lie close to the wall of a bin.** In our picking simulation OLGA Link moved <!--=pick.link_bin55_percent-->?<!--/--> % of the parts out of a bin 55 mm high and <!--=pick.link_bin120_percent-->?<!--/--> % out of a bin 120 mm high. OLGA Rail moved <!--=pick.rail_bin55_percent-->?<!--/--> % and <!--=pick.rail_bin120_percent-->?<!--/--> %. See [simulation](simulation/README.md).

**Heavy parts are limited by the springs and by the arm, not by the motor.** An emergency stop of a UR e-Series cuts the power of the hand. Then only the springs hold the part, while the arm brakes hard. By our calculation OLGA Link should then keep a part of 0.5 to 0.9 kg at most, and OLGA Rail one of 0.3 to 0.7 kg at most. It depends on the size and the surface of the part: [how heavy a part may be](SAFETY.md#how-heavy-a-part-may-be).

The arm can allow less. The Dobot CR3 carries 3 kg, but only with the center of mass up to 80 mm in front of its flange. By our own reading of that rule OLGA Link can carry about <!--=link.part_moment_kg-->0.55<!--/--> kg there and OLGA Rail about <!--=rail.part_moment_kg-->0.80<!--/--> kg. Read strictly it is close to nothing. Ask the robot maker before you go near the limit: [loads on the robot flange](subsystems/robot_interfaces.md#loads-on-the-robot-flange).

<!-- source: 3 kg at 80 mm: software/robot/dobot_cr3/README.md, section 2. 20 mm: the two tip heights in the table above. Which hand misses parts at the wall: simulation/mujoco/README.md -->

---

## How it works

The robot sends 24 V and commands through the plug at its wrist. The OLGA board inside the hand turns a command like "close with 30 N" into messages for the motor. The motor turns one part: a flat disc with two spiral grooves in OLGA Link, a small gear between two toothed racks in OLGA Rail. That part moves both fingers by the same amount. Springs pull the hand closed all the time, so it keeps its grip when the power is gone.

```mermaid
flowchart LR
  R[Robot plug] -- 24 V and RS485 --> B[OLGA board]
  B -- 24 V and CAN --> M[Motor]
  M -- OLGA Link --> C[Cam disc]
  M -- OLGA Rail --> G[Gear and racks]
  C --> F[Two fingers]
  G --> F
  S[Springs] -- always pull closed --> F
```

The chart shows both hands at once: only the box between motor and fingers is different. RS485 and CAN are two kinds of data cable, one to the robot and one to the motor.

| OLGA Link without its front shell | OLGA Rail without its front shell |
| --- | --- |
| ![OLGA Link: a round cam disc with two spiral grooves sits between the four arms, the green board lies above the robot plate](docs/img/front_link_inside.jpg) | ![OLGA Rail: a steel rail with two blocks and a spring runs across the body, the motor stands below it, the green board lies above the robot plate](docs/img/front_rail_inside.jpg) |

Motor, board, robot plate, cable, fingers, camera bracket and firmware are the same in both hands. The robot plate stays on the robot. To change from one hand to the other you take out four screws and one plug.

---

## What it costs

| | Opening | Price |
| --- | --- | --- |
| **OLGA Link**, all parts | <!--=link.opening_mm-->140<!--/--> mm | C$<!--=link.cost_all_cad-->1,057<!--/-->, with cheap or expensive metal parts C$<!--=link.cost_all_low_cad-->904<!--/--> to <!--=link.cost_all_high_cad-->1,392<!--/--> |
| **OLGA Rail**, all parts | <!--=rail.opening_mm-->140<!--/--> mm | C$<!--=rail.cost_all_cad-->1,210<!--/-->, with cheap or expensive metal parts C$<!--=rail.cost_all_low_cad-->1,041<!--/--> to <!--=rail.cost_all_high_cad-->1,562<!--/--> |
| Inspire EG2-4C2, bought | 70 mm | C$1,293 |
| DH-Robotics AG-105-145, bought | 145 mm | C$4,600 |
| Robotiq 2F-140 kit for UR, bought | 140 mm | C$<!--=robotiq.price_cad-->8,680<!--/--> |

<!-- source: Inspire and DH-Robotics: bom/README.md, Compared with bought grippers -->

Tax, some delivery and your tools come on top. This is not a fair comparison: a bought gripper is assembled, tested and has a warranty. Ours has none of that, and your hours are not counted. All prices, shops and dates: [bom](bom/README.md).

---

## What nobody knows yet

The first hand has to answer these. The [test plan](tests/README.md) says how.

- **Does the brake work?** When the power goes, the closing springs turn the motor, and the motor must feed the brake on the board. If it does not, an open hand snaps shut. You can check the main point with a multimeter on the day the motor arrives.
- **Which motor contact is plus?** The maker does not publish it. Plus and minus swapped kill the motor, so measure.
- **How deep are the threads** in the front ring of the motor and in the flange of the Dobot CR3?
- **Do printed seats, pins and bearings fit** on your printer? That is why you print a test coupon first.
- **What do the metal parts really cost?** We have no quote yet.
- **How strong, how warm, how exact** is a real hand? Until somebody has measured it, treat our numbers as a plan.

---

## What is in each folder

| Folder | What you find there |
| --- | --- |
| [subsystems](subsystems/README.md) | How each part of the hands works, one short page each |
| [mechanical](mechanical/README.md) | CAD, print files, drawings, and the build steps for [OLGA Link](mechanical/link/BUILD.md) and [OLGA Rail](mechanical/rail/BUILD.md) |
| [electrical](electrical/README.md) | The controller board, as a PCB or on perfboard |
| [software](software/README.md) | Firmware, a program for the PC, programs for Dobot, Universal Robots and ROS 2 |
| [bom](bom/README.md) | Bill of materials: every part with shop, price and date |
| [simulation](simulation/README.md) | Strength of the parts, soft fingers, bin picking |
| [tests](tests/README.md) | What to measure on the first hand, and what to expect |
| [docs](docs/decisions.md) | Decisions with their reasons, pictures |
| [tools](tools/README.md) | Scripts that keep numbers and pictures up to date |

---

## Credits

Design: **Haroon Khalid**, [HRONK Robotics](https://haroon.hronk.ca). Sister project: [CR3 Robot Cell](https://github.com/hronkrobotics/CR3_Robot_Cell), a rolling cell for a Dobot CR3.

North Print 3D sponsored the PET-CF filament. PET-CF is a stiff plastic with short carbon fibers.

OLGA Link is inspired by the shape of the Robotiq 2F-140. This project is not affiliated with Robotiq, CubeMars, Dobot, Universal Robots or Seeed. All names belong to their owners.

## License

[MIT](LICENSE)
