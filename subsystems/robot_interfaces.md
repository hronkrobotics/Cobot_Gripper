# Robot interfaces

Both hands use the same plate, the same cable and the same commands. This page brings you from a bare robot flange to the first grip.

> **Status: designed, not built, not tested. Masses, loads and forces are calculated. No robot has run this software yet.**

| | |
|---|---|
| Flange | four M6 on a 50 mm circle (ISO 9409-1-50-4-M6): Dobot CR3, UR3e, UR5e, UR10e, UR16e |
| UR20, UR30 | with an adapter disc |
| Plug | M8 with 8 pins, two variants |
| Language | Modbus RTU over RS485, id 9, 115200 baud, 8N1 |
| Programs | Lua and Python for the CR3, URScript and Python for UR, a PC program, ROS 2 |

<!-- source: software/registers/README.md section 1, software/robot/ -->

[CR3 in detail](../software/robot/dobot_cr3/README.md) · [UR in detail](../software/robot/ur/README.md) · [All registers](../software/registers/README.md) · [PC program](../software/host/README.md) · [Safety](../SAFETY.md)

**Home the hand on a PC first.** Robot programs never do that, because somebody has to look at the fingers.

## The flange

![The robot plate from above with its four low head screws](../docs/img/system_robot_plate.jpg)

The plate goes on the robot first, with four M6 x 10 low head screws and one 6 mm dowel pin. The hand slides over the plate, and four M4 screws from the sides hold it. So you can take the hand off and the plate stays.

1. Measure how deep the threads in your robot flange are. You need 7 mm or more. CR3, UR3e and UR5e have 8 mm by their manuals. **An older UR5 (CB3) has only 6 mm:** grind the four screws to 9 mm for it.
2. Tighten the M6 screws with 5 N m.
3. Tighten the four side screws with 1.0 N m. Tighten them again after one day and after one week, because plastic settles.

<!-- source: mechanical/common/OLGA_SHARED.md, tests/protocols/1_before_power.md T01 A4 -->

**UR20 and UR30 have a bigger flange**, with six M8 screws on an 80 mm circle. They need the adapter disc from the [options](../mechanical/options/README.md). It is 12 mm of aluminum, adds about 0.26 kg and moves the hand 12 mm away from the robot. It costs about C$<!--=option.ur20_ur30_adapter_cad-->95<!--/-->. Tighten its M8 screws with 10 N m.

![The adapter disc for UR20 and UR30 with six M8 screws](../docs/img/system_ur_adapter.jpg)

## Which plug does your robot have

Look at the wrist of your robot before you buy the cable.

| Robot | Plug at the wrist | Cable you need | Jumper JP1 on the board |
|---|---|---|---|
| Dobot CR3 | male pins | with female sockets | normal |
| UR e-Series, older | male pins | with female sockets | normal |
| UR e-Series, newer, and later arms | female sockets | with male pins | **swapped** |
| UR CB3 | male pins | with female sockets, power only | A and B come from a USB-RS485 adapter |

<!-- source: software/robot/ur/README.md section 1. First serial numbers with the female plug are listed there -->

The two cable types and their order numbers are in the [parts list](../bom/README.md). The UR page lists the first serial numbers with the newer plug.

## Wire by pin number

| Pin | Usual color | CR3 and older e-Series | Newer UR arms | On the board, J1 |
|---|---|---|---|---|
| 1 | white | RS485 + (A) | RS485 - (B) | 3 |
| 2 | brown | RS485 - (B) | RS485 + (A) | 4 |
| 5 | gray | +24 V | +24 V | 1 |
| 8 | **red** | **GND** | **GND** | 2 |
| 3, 4, 6, 7 | green, yellow, pink, blue | not used | not used | insulate each one |

**Red is GND.** Check with a multimeter that you have 24 V between pin 5 and pin 8 before you connect the hand. No answer from the hand? Then swap A and B with JP1 and try again.

## The commands in ten lines

Registers are numbered memory places. The robot writes some and reads others.

| Register | Read or write | What |
|---|---|---|
| 1000 | write | 0 = off and clear, 256 = activate |
| 1100 to 1103 | write all four | opening in 0.1 mm, speed in mm/s, force in 0.1 N, part width in 0.1 mm (0 = not known) |
| 1200, 1201 | write | homing: 4663, then 1 for Rail or 2 for Link |
| 2000 | read | status: ready, moving, holds a part, at the target |
| 2001 | read | fault number, 0 = none |
| 2003, 2004 | read | opening in 0.1 mm, force in 0.1 N |
| 2005, 2006 | read | why the last move stopped, detail of the fault |
| 2007 | read | flags: part held, part lost, limited, parked, motor warm, **switch 24 V off** |
| 2100 to 2102 | read | heat in %, opening for waiting, force that is possible |
| 4000 to 4003 | write | id, silence limit, current limit, force scale |

<!-- source: software/registers/README.md section 4 -->

The first move of 100 mm at 60 mm/s with 30 N is: write `1000, 60, 300, 0` to register 1100. Read the status every 0.1 to 0.5 s. After 1.25 s of silence the hand stops a move and keeps a grip.

## First grip with DobotStudio Pro

You need controller version V3.5.7 or newer. **`SetToolPower` is reversed in V3: 0 means ON.**

1. Enter mass, center of mass and tool center from the table on the [CR3 page](../software/robot/dobot_cr3/README.md#2-settings-in-dobotstudio-pro).
2. Set the baud rate once. Send `SetTerminal485(115200)` to the controller, or run the Python example on that page.
3. Make a script project. Copy [global.lua](../software/robot/dobot_cr3/lua/global.lua) and [src0.lua](../software/robot/dobot_cr3/lua/src0.lua) into its files with the same names.
4. Keep the arm still. Run these lines in `src0.lua`:

```lua
GripperConnect()           -- also switches the 24 V on
GripperActivate()
GripperOpen(100)           -- 100 mm open
GripperClose(60, 20)       -- a part about 60 mm wide, 20 N
if GripperHolding() then
  print("holds the part")
end
GripperPark()              -- when you are done and the hand is empty
```

## First grip with PolyScope

1. On a UR3e set the current limit to 0.6 A on the PC: `cobot-gripper off`, then `cobot-gripper settings peak_current 0.6`.
2. Installation > General > Tool I/O: controlled by User, Communication Interface, 115200 baud, no parity, 1 stop bit, RX idle 1.5, TX idle 3.5, 24 V.
3. Install the free RS485 URCap from Universal Robots. It passes the commands from your program to the wrist.
4. Enter payload and TCP from the table on the [UR page](../software/robot/ur/README.md#2-settings-on-the-teach-pendant-e-series).
5. In BeforeStart add Script > File > [cobot_gripper.script](../software/robot/ur/cobot_gripper.script).
6. Keep the arm still. Run these script lines:

```python
# BeforeStart
gripper_connect()
gripper_activate()

# Robot Program
gripper_open(100)
gripper_close(60, 20)       # a part about 60 mm wide, 20 N
if gripper_is_holding():
  textmsg("holds the part")
end
gripper_park()              # when you are done and the hand is empty
```

For the first moves with the arm: 10 % speed, the lowest collision limit that the robot offers, one hand at the stop button. Use 30 N or less if only one finger may touch.

## PC over USB, and ROS 2

You can start on the PC without any hardware:

```
pip install -e software/host
cobot-gripper sim link --part 60
```

With a real hand: `cobot-gripper -p COM5 home link` once, then `activate`, `open`, `close --force 20`, `status`, `park`. Use a USB cable with its 5 V wire cut, or a USB-RS485 adapter.

For ROS 2 Humble there is a driver with the usual `GripperCommand` action. The position is in meters. Try it with the simulated hand: `ros2 launch cobot_gripper_driver gripper.launch.py port:=sim:link view:=link`. The [ROS 2 page](../software/ros2/README.md) has the setup.

## Loads on the robot flange

**On a CR3 the hand uses up a large part of the load, and OLGA Link more than OLGA Rail.** The CR3 carries 3 kg, but only if the center of mass is at most 80 mm in front of the flange.

| Hand with 62 mm fingers | OLGA Link | OLGA Rail |
|---|---|---|
| Mass | <!--=link.mass_kg-->1.27<!--/--> kg | <!--=rail.mass_kg-->1.40<!--/--> kg |
| Its center of mass, from the flange | <!--=link.centre_mm-->83<!--/--> mm | <!--=rail.centre_mm-->71<!--/--> mm |
| Fingertips, from the flange | <!--=link.tip_closed_mm-->230.8<!--/--> mm | <!--=rail.tip_closed_mm-->168.5<!--/--> mm |
| Heaviest part by bending moment | <!--=link.part_moment_kg-->0.55<!--/--> kg | <!--=rail.part_moment_kg-->0.80<!--/--> kg |
| Heaviest part by the strict reading | <!--=link.part_strict_kg-->none<!--/--> | <!--=rail.part_strict_kg-->0.10<!--/--> kg |

<!-- source of the last two lines: software/host/cobot_gripper/geometry.py heaviest_part, table in software/robot/dobot_cr3/README.md -->

Why two answers? The manual says nothing about tools that are longer but lighter.

- **Bending moment** is mass times distance. 3 kg at 80 mm give 2.35 N m. Take away the moment of the hand itself. What is left, divided by the distance to the fingertips, is the part. This is our own reading, not a promise of Dobot.
- **The strict reading** takes the 80 mm for every load, also for a light one. OLGA Link alone is already past that line.

<!-- source: software/robot/dobot_cr3/README.md, 3 kg x 80 mm x 9.81 -->

Both count for a hand that is held level, the worst case. Ask Dobot before you go near the limit. A camera or longer fingers make the window smaller. The command `cobot-gripper load link --part 0.2` gives you mass and center for your robot.

**On a UR arm** open the payload diagram in the manual of your arm. It shows the allowed mass for each distance of the center of mass. Enter hand plus part.

**The tips of OLGA Link move.** Fully open they are about 20 mm closer to the robot than closed. So take the tool center for the width of your part, the tables on the robot pages have it. The tips of OLGA Rail stay at one height.

## What was only simulated

| Part | Ran with | Never ran with |
|---|---|---|
| Lua and Python for the CR3 | a fake controller made from the manual, a Lua interpreter | DobotStudio Pro, a CR3 |
| URScript | a small emulator made for this project | PolyScope, URSim, an arm |
| ROS 2 driver | stand-ins for the ROS functions | ROS itself |
| All of them | the real firmware with a simulated motor | a real board, motor or cable |

So expect small surprises on the first day. Start on a bench with a current limited supply, then with the arm standing still.
