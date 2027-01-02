# Electronics and power

One small board sits in the foot of every hand. It takes 24 V and commands from the robot plug, drives the motor, and brakes the fingers when the power goes away.

> **Status: CAD and design complete, initial prototyping underway. Every number on this page is calculated or taken from a datasheet.**

| | |
|---|---|
| Supply | 24 V from the robot plug, 28 V at most |
| Board | 70 x 50 mm, parts on one side, the same layout as PCB or perfboard |
| Processor | Seeed XIAO ESP32-S3 |
| Motor | CubeMars AK45-10 V3.0 KV75, its driver is built in |
| Current limit when new | 1.0 A |
| Holding 50 N on each finger | about 0.15 A |

<!-- source: electrical/olga_board/README.md, dev/tests/expected.json hold_current -->

[Board page](../../electrical/olga_board/README.md) · [Build the PCB](../../electrical/olga_board/BUILD_PCB.md) · [Build the perfboard](../../electrical/olga_board/BUILD_PERFBOARD.md) · [Firmware](firmware_and_control.md) · [Robot plugs](robot_interfaces.md)

![The board lies on the robot plate, under the motor. The rear shell and the door are left out](../img/system_board_in_foot.jpg)

## Three rules before you plug anything in

1. **Wire by pin number, never by color.** Red is GND in the robot cable. Gray is +24 V.
2. **Never use 24 V and a normal USB cable at the same time.** The board pushes about 4.6 V into the cable, and that can damage the board or your computer. Unplug the 24 V, or use a USB cable with its 5 V wire cut. The ground wire still joins robot and computer, so run a laptop from its battery, or put a USB isolator between them.
3. **Measure plus and minus at the motor plug first.** On the cable of the maker red is plus, but check it on your motor. Swapped wires kill it.

## The way of the power

```mermaid
flowchart LR
  A[Robot plug 24 V] --> T[Thermal fuse on R11]
  T --> B[Fuse F1]
  B --> C[Diode D1]
  C --> D[24 V on the board]
  D --> E[Motor]
  D --> F[5 V converter]
  F --> G[Processor and CAN chip]
  E --> H[Brake Q1 and R11]
```

Read it from left to right. The last arrow is only used when the springs turn the motor: then the motor makes current, and the brake turns it into heat.

## The way of the signals

```mermaid
flowchart LR
  A[Robot program] --> B[RS485 chip]
  B --> C[Processor]
  D[PC over USB] --> C
  C --> E[CAN chip]
  E --> F[Motor driver]
```

The robot says what it wants, for example "close with 20 N". The processor works out the torque and tells the motor. RS485 and CAN are both two-wire connections that stand electrical noise well.

## What the plug gives and what the motor takes

| Robot | Current at the tool plug | Set the limit to |
|---|---|---|
| Dobot CR3 | not published. The connector of the cable that Dobot names is rated 1 A | 1.0 A |
| UR3e, all UR CB3 arms | 0.6 A | 0.6 A |
| Other UR arms | look it up in the manual of your arm | not more than the manual says, 1.0 A at most |

<!-- source: software/robot/dobot_cr3/README.md, software/robot/ur/README.md -->

| What the hand does | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Holds 25 N on each finger | 0.14 A | 0.13 A | 0.17 A |
| Holds 50 N | 0.15 A | 0.15 A | cannot, only on its widest part |
| Holds 100 N | 0.56 A | 0.36 A | cannot |
| Highest current in a full stroke | <!--=link.stroke_A-->0.94<!--/--> A | <!--=rail.stroke_A-->0.88<!--/--> A | <!--=iris.stroke_A-->0.45<!--/--> A |

<!-- source: dev/tests/expected.json hold_current and peak_supply, software/firmware_ak/CONTROL.md. Simulated on a 60 mm part, with 3 W for the electronics -->

Holding is cheap because the springs do a part of the work. Fast moves need the most current. With a limit of 0.6 A the hand gets slower. The limit is the setting `peak_current`, and it lives in the firmware.

## Fuse and protection

| Part | What it does | What it does not do |
|---|---|---|
| F1, fuse that resets itself | limits the damage after a short circuit on the board. It holds 1.35 A in a cool room, about 0.9 A at 60 °C | it does not protect the robot plug. It trips only above about 2.7 A. The firmware limit protects the plug |
| Thermal fuse in the robot lead | lies on R11 and opens for good at about 111 °C, when a broken Q1 heats R11. The brake keeps working | it works only once. It does not notice a Q1 that only leaks, and it does not protect the robot plug |
| D1, diode | blocks a reversed supply, and keeps motor current out of the robot | |
| D2, clamp | keeps short voltage peaks near 30 V | it cannot take a supply above 28 V |
| Voltage watch | below 18 V the motor stops pushing | the springs still push |

<!-- source: electrical/olga_board/README.md, parts F1 D1 D2, software/registers/README.md section 6 -->

## The brake with one transistor

**Without the brake an open hand would snap shut when the power goes.** The springs always pull the fingers closed, and in normal use the motor holds against them.

You know the effect from a bicycle dynamo: turn it and it makes voltage, connect a lamp and it gets hard to turn. The motor in this hand can do the same.

1. The 24 V go away. The springs start to close the fingers, and the fingers turn the motor.
2. The motor is now a generator. The voltage on its side of the board rises.
3. The transistor Q1 compares both sides of the diode D1. The motor side is now 2 to 4 V higher than the robot side, so Q1 opens a path through the resistor R11.
4. Current flows, the motor gets hard to turn, and the fingers creep. The motion becomes heat, mostly in Q1.

So Q1 works like a damper on a door: the faster the door, the harder it brakes. It needs no program, no processor and no robot power.

| From wide open to closed | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Plug pulled, brake works | <!--=link.shut_time_s-->0.73<!--/--> s | <!--=rail.shut_time_s-->1.22<!--/--> s | <!--=iris.shut_time_s-->1.13<!--/--> s |
| Robot switches off, plug stays in | <!--=link.shut_off_s-->0.49<!--/--> s | <!--=rail.shut_off_s-->0.82<!--/--> s | <!--=iris.shut_off_s-->0.75<!--/--> s |
| **24 V on, motor driver dead** | **<!--=link.snap_time_s-->0.18<!--/--> s** | **<!--=rail.snap_time_s-->0.26<!--/--> s** | **<!--=iris.snap_time_s-->0.24<!--/--> s** |

<!-- source: dev/tests/expected.json shut_time and shut_off, dev/tests/protocols/2_brake_and_size.md -->

The second line is faster because parts inside the robot can hold some voltage for a moment. The brake then starts later.

**The last line is the dangerous one.** While 24 V are on, Q1 waits until the motor side is above 24 V. That is too late, so nothing stops the fingers. Keep your hands away from an open hand that has power.

The whole brake rests on one thing that nobody has measured: a dead motor must feed its own plug. You can check that with a multimeter before you build anything, see [T02, line A1](../../dev/tests/protocols/1_before_power.md#t02-motor-alone).

## What happens at a fault

| Fault | What the hand does | What you do |
|---|---|---|
| 24 V gone, hand holds a part | the springs keep the part with <!--=link.springs_closed_N-->29<!--/--> to <!--=link.springs_open_N-->49<!--/--> N (Link) or <!--=rail.springs_closed_N-->22<!--/--> to <!--=rail.springs_open_N-->55<!--/--> N (Rail) or <!--=iris.springs_closed_N-->7<!--/--> to <!--=iris.springs_open_N-->47<!--/--> N (Iris) on each finger, more for wide parts | support a heavy part |
| 24 V gone, hand is open | it closes slowly. A parked OLGA Link stays open | keep hands out |
| 24 V come back | nothing moves | activate again. A held part stays held |
| Supply below 18 V | the motor stops pushing, the springs hold | check supply, fuse and plug |
| Robot stops talking for 1.25 s | a move stops, a grip stays | the next command goes on |
| Motor data cable breaks | the board asks the motor to brake. **An open hand can snap shut** | hands away, support the part, repair the cable |
| Motor driver dies with 24 V on | the springs take over. **An open hand snaps shut** | hands away, 24 V off |
| Brake stuck on | R11 or Q1 gets very hot. The board reports fault 12, detail 15, or goes dark and silent. The thermal fuse on R11 should cut the 24 V, nobody has tested that yet | **24 V off at once**, replace Q1, R11 and the thermal fuse |
| Brake never opens | you see nothing in normal use, but the hand snaps at the next power cut | repeat the brake check on the [board page](../../electrical/olga_board/README.md#first-power-on-step-by-step) after every hard knock. Do stage 2 of [T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power) every 10,000 cycles and before the first use after a repair |
| USB cable plugged in while the hand is open | the processor can restart. **The fingers can snap shut** | park or close first |

<!-- source: software/registers/README.md section 6, software/firmware_ak/README.md section 5, electrical/olga_board/README.md -->

This board is not a safety device. A UR e-Series arm switches the tool power off at every emergency stop. The CR3 manual does not say what happens, so expect the same.

## Known limits and the next board version

- **An open hand can snap shut in about 0.2 to 0.3 s while the 24 V are on.** A restart of the board, a broken CAN wire or a dead motor driver can cause it. Nothing on this board stops it. Keep your hands out.
- The next version gets a switch in the 24 V line. It opens when the processor or the motor data line goes silent, and then the brake works. First test T02, line A1, must show that a dead motor feeds its own plug.
- A dead brake does not show in normal use. Only the brake test finds it.

The [board page](../../electrical/olga_board/README.md#known-limits-and-the-next-board-version) has the details.

<!-- source: electrical/olga_board/README.md -->

## Pins

The robot plug on the board is J1:

| J1 pin | Signal | Pin of the M8 robot cable | Usual color |
|---|---|---|---|
| 1 | +24 V | 5 | gray |
| 2 | GND | 8 | **red** |
| 3 | RS485 A | 1 | white |
| 4 | RS485 B | 2 | brown |

The motor plug, the jumpers and the sensor pads are on the [board page](../../electrical/olga_board/README.md#plugs). The [wiring table](../../electrical/olga_board/docs/wiring_table.csv) lists every single connection.

## What to do next

1. Do line A1 of [T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone) with the bare motor.
2. Build the board: [PCB](../../electrical/olga_board/BUILD_PCB.md) if you order one, [perfboard](../../electrical/olga_board/BUILD_PERFBOARD.md) if you want to start today.
3. Follow the [first power-on step by step](../../electrical/olga_board/README.md#first-power-on-step-by-step). Use a supply with a current limit.
