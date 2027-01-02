# Universal Robots

For e-Series arms and later ones. An older arm without the "e" in its name? Read [CB3 arms](#cb3-arms-ur3-ur5-ur10) first.

> **Springs close the fingers without power: hands out, nobody under the hand. Red is GND, gray is +24 V.** This script ran only in a small emulator, not in PolyScope or on an arm yet. Not a safety device.

**Before you start:** the hand is tested and homed on a PC ([how to see that](../../host/README.md#with-a-hand)). **UR3e and all CB3 arms give only 600 mA at the tool.** For them set the limit of the hand on the PC. It then moves slower:

    cobot-gripper off
    cobot-gripper settings peak_current 0.6

## 1. Wire by pin number

Tool power off. Look at the wrist of your arm: does its round M8 plug have pins, or sockets?

| M8 pin | Wire color | Arm with **pins** (older e-Series) | Arm with **sockets** (newer) |
|---|---|---|---|
| 5 | gray | +24 V | +24 V |
| 8 | **red** | **GND** | **GND** |
| 1 | white | RS485 A (+) | RS485 B (-) |
| 2 | brown | RS485 B (-) | RS485 A (+) |
| 3, 4, 6, 7 | green, yellow, pink, blue | insulate each one | insulate each one |

- An arm with pins needs a cable with sockets, an arm with sockets needs a cable with pins.
- **Arm with sockets:** A and B are swapped. Turn the jumper JP1 on the board, see [Jumpers](../../../electrical/olga_board/README.md#jumpers).
- **Check with a meter:** +24 V from pin 5 to pin 8, before you plug the hand in.
- No answer later? Swap A and B once more. Other drawings show the pair the other way round.
- First serial numbers with sockets: UR3e 20245300905, UR5e 20245501103, UR10e 20245202450, UR16e 20245600129.
- UR20 and UR30 have a bigger flange and need the [adapter disc](../../../docs/how_it_works/robot_interfaces.md#the-flange).

## 2. Settings on the teach pendant (e-Series)

1. Install the free [RS485 URCap](https://github.com/UniversalRobots/Universal_Robots_ToolComm_Forwarder_URCap/releases) from Universal Robots and restart. It forwards the tool RS485 to TCP port 54321. PolyScope X needs the [URCapX version](https://github.com/UniversalRobots/Universal_Robots_ToolComm_Forwarder_URCapX).
2. Installation > General > Tool I/O: controlled by **User**, **Communication Interface**, 115200 baud, parity none, 1 stop bit, RX idle 1.5, TX idle 3.5, tool voltage **24 V**.
3. Installation > General > Payload and TCP: [the numbers for your hand](#load-and-tool-center).

Do not run it together with another gripper URCap that uses the tool port.

## 3. First grip, arm standing still

The first run is with nothing between the fingers: they open and close. After that put a soft block between the open pads, with pliers, and let them close on it.

**BeforeStart** > Script > **File** > `cobot_gripper.script`. Then script lines:

    # BeforeStart
    gripper_connect()
    gripper_activate()

    # Robot Program
    gripper_open(70)            # 10 mm wider than the part
    # ... move to the part
    gripper_close(60, 20)       # part about 60 mm wide, 20 N. Width not known: gripper_close()
    if gripper_is_holding():
      # ... carry it away
    end
    gripper_open(70)
    gripper_park()              # hand empty, before a long break or switching off

All functions are listed on top of the file. Order of the values: `gripper_move(mm, speed, force, width)`, `gripper_close(width, force, speed)`. Every function waits until the fingers stop.

## 4. First moves with the arm

1. Set the lowest force limit: Installation > Safety > Robot Limits > Factory Presets, slider all the way to Most Restricted. Even this can be more than the 50 N from the side that the hand is made for.
2. 10 % speed, one hand at the stop button, never under the hand.
3. First bumps against foam.

## If the board does not answer

The script asks again: three times at once, then every 0.2 s, or every 0.5 s if rubbish comes back. If no good answer comes for **4 s**, it switches the tool 24 V off, shows "No reply from the gripper board" and stops the program. The time is `gripper_patience` on top of the file. The script counts only the time it waits, so the real time is a little longer: 4.5 to 5 s, and up to about 10 s if the line is full of noise (simulated).

- **It only notices when it asks.** While the arm moves, nobody asks. So call `gripper_is_holding()` after each arm move with a part.
- **Why off:** nobody commands the motor any more, and with a broken brake a resistor on the board gets very hot.
- **A held part** then hangs in the springs alone. The motor has probably let go before, because it gets no commands. How much the springs keep: [how heavy a part may be](../../../SAFETY.md#how-heavy-a-part-may-be). Support the part, never stand under it.
- **An open hand** closes slowly by its springs. If the motor let go before the 24 V went off, it has already snapped shut. Only a parked OLGA Link stays open.
- **The script never switches the 24 V on again by itself.** Only `gripper_connect()` does, so only a person who starts the program again. A restart of the arm may do it too, because 24 V is set in the Installation. So leave the program off and find the reason first. Then start it: the springs still hold the part, and `gripper_activate()` takes it over.
- **Right after power on** the board needs a moment. `gripper_connect()` waits 1.5 s, and the first question may take 4 s more.
- **If the board restarted** and answers again within the 4 s, the 24 V stay on. The board does not move anything by itself then, and the program stops with "Not activated". Also then only the springs hold a part.

## Python on a PC

In the folder `software/robot/ur`:

    python ur_gripper.py socket://192.168.0.10:54321

This needs only the URCap. The program prints how long one status read takes. Universal Robots states 2 to 4 ms of extra delay for the tool port.

In your own code: `from ur_gripper import connect`, then `with connect('socket://192.168.0.10:54321') as g:`. It asks a silent board for 4 s, like the script, and then stops with `BoardSilent`. The same if the network or the adapter is gone for 4 s. **A PC cannot switch the 24 V off. When it says SWITCH THE 24 V OF THE GRIPPER OFF NOW, do it by hand:**

1. e-Series: tab I/O on the teach pendant, Tool Output, Voltage 0. The field works only when the tool output is controlled by User.
2. Not at hand, or the field is gray: press the emergency stop. On e-Series arms it cuts the tool 24 V.
3. CB3: tab I/O, or switch the arm off. With an own supply: switch that off.

`Gripper(port)` alone gives up after three tries with a normal error. Use it on a bench, not with an arm.

If a program insists on a serial device, make one (Linux):

    socat pty,link=/tmp/ttyUR,raw,ignoreeof,waitslave tcp:192.168.0.10:54321
    python ur_gripper.py /tmp/ttyUR

The UR ROS 2 driver makes the same device with `use_tool_communication:=true`.

## CB3 arms (UR3, UR5, UR10)

No RS485 in the wrist. Take 24 V and GND from pins 5 and 8 (tool voltage 24 V in the installation) and run A and B along the arm to a USB-RS485 adapter.

* Adapter on a PC: `python ur_gripper.py COM5` or `/dev/ttyUSB0`.
* URScript: let a Linux PC forward the adapter, set `gripper_host` in the script to the PC's address and delete the `set_tool_communication` line, which CB3 does not know:

      socat tcp-l:54321,reuseaddr,fork file:/dev/ttyUSB0,raw,echo=0,b115200

## Load and tool center

Z of the tool center depends on the opening for OLGA Link: take the width of your part.

<!-- numbers, written by make_geometry.py in software/host, do not edit -->
| Enter | Rail, 62 mm fingers | Rail, 80 mm fingers | Rail, soft fingers | Link, 62 mm fingers | Link, 80 mm fingers | Link, soft fingers | Iris, its own fingers |
|---|---|---|---|---|---|---|---|
| Mass, kg | 1.40 | 1.43 | 1.37 | 1.29 | 1.32 | 1.26 | 1.50 |
| Center of mass X, mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Center of mass Y, mm | 0 | 0 | 0 | -1 | -1 | -1 | 0 |
| Center of mass Z, mm | 71 | 73 | 70 | 84 | 87 | 81 | 75 |
| Tool center X, Y, mm | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| Tool center Rx, Ry, Rz | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |

| Opening, mm | 0 | 20 | 40 | 60 | 80 | 100 | 120 | 140 | 150 |
|---|---|---|---|---|---|---|---|---|---|
| Tool center Z, rail, 62 mm fingers, mm | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 | - |
| Tool center Z, rail, 80 mm fingers, mm | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 | - |
| Tool center Z, link, 62 mm fingers, mm | 230.8 | 232.3 | 232.4 | 231.3 | 228.8 | 224.9 | 219.1 | 211.1 | - |
| Tool center Z, link, 80 mm fingers, mm | 248.8 | 250.3 | 250.4 | 249.3 | 246.8 | 242.9 | 237.1 | 229.1 | - |
| Tool center Z, iris, its own fingers, mm | 170.1 | 170.1 | 170.1 | 170.1 | 170.1 | 170.1 | 170.1 | 170.1 | 170.1 |

When OLGA Link opens from closed to 140 mm, its tips move 19.7 mm TOWARD THE ROBOT: up, away from the table, if the gripper points down. On the way, up to about 65 mm, they are at most 1.7 mm farther from the robot. Closing goes the other way: from 140 mm the tips go down 19.7 mm.

Calculated from the file `table.py` of each hand in `mechanical`, not measured. Weigh yours.
<!-- end of numbers -->

X is the direction in which the fingers open, +Y the camera side, Z points to the fingertips. OLGA Iris: +Y is the side with its name. Its three fingers stand 120 degrees apart and travel around the part while they open. The first one stands 13 degrees from +X toward +Y on a 25 mm part, 18 at 40 mm, 33 at 80 mm (`cobot-gripper tips iris`). Each finger needs 22 mm of free room beside the part: 17 mm for itself and 5 mm to open. If you mount the gripper turned, turn X and Y too. With a part: `cobot-gripper load link --part 0.2`.

## Fingertips of OLGA Link

**Fully open they are about 20 mm nearer to the robot than closed.** With the gripper pointing down: opening lifts the tips, closing pushes them toward the table.

**Easy way:** use the TCP Z for the width of your part, teach the pose with it, let the arm stand still while the fingers close. The open tips are then higher than at the end, never lower, for parts of 40 mm and more. Thinner parts: keep 2 mm of air under them.

**Both at one height:** if the open fingers must reach the table too, the arm has to go back while the fingers close. `gripper_tip_move(140, 60)` says how far in mm: about -20 along the tool axis, minus = away from the table. In steps, the arm first:

    global d = gripper_tip_move(140, 100)
    movel(pose_trans(get_actual_tcp_pose(), p[0, 0, d / 1000, 0, 0, 0]), a=0.2, v=0.05)
    gripper_move(100)

OLGA Rail and OLGA Iris need none of this.

## Good to know

* An emergency stop switches the tool 24 V off on e-Series arms, a safeguard stop does not. For CB3 arms the manual does not say. Without power only the springs hold the part: [how heavy a part may be](../../../SAFETY.md#how-heavy-a-part-may-be).
* **Brake fault, detail 15:** the script switches the tool power off with `set_tool_voltage(0)` and stops the program.
* **Warm motor:** `gripper_heat()` gives the heat in %, `gripper_is_limited()` says if the grip is weaker than asked, `gripper_is_held_too_long()` if it is too strong for hours. How hard each hand may grip for hours: [the list](../README.md#holding-for-hours). A grip of 100 N gets weaker after one to five minutes. Parts wider than 80 mm: 15 N or more on OLGA Rail and OLGA Link, else the motor gets warm from holding the springs back.
* When the 24 V come back, the functions refuse to move until you call `gripper_activate()`. It does not open the fingers, so a held part is still held.
* **A protective stop longer than 1.25 s in the middle of a finger move ends the program.** Nobody asks the hand in that time, so it stops. When the program goes on, the script says "Stopped before the target, fault 9". Start the program again. A grip stays a grip.
* One status poll takes about 0.07 s (calculated).

## Messages

| Message | Meaning |
|---|---|
| No reply from the gripper board | no good answer for 4 s, the script has switched the tool 24 V off. Hands away, support the part. Then check plug, tool I/O settings, swap A and B |
| Not activated | after power on, or the board started again. Only the springs hold a part. Look why, then `gripper_activate()` |
| Fault 7 | not activated |
| Fault 8, or error 6 while closing | motor driver too hot, wait. Opening works |
| Fault 9 | no messages for 1.25 s |
| Fault 10 | supply voltage too low: lower `peak_current` |
| Fault 12, 14 | motor or its data cable, or too much current. Activate again. `cobot-gripper status` on a PC shows the reason |
| "not homed" | `cobot-gripper home rail`, `home link` or `home iris` on a PC |
| "no messages from the motor" | its plug (24 V and data together), then `gripper_activate()` |
| "BRAKE BROKEN" (detail 15) | the script has switched the tool 24 V off. Leave it off, support the part, repair the board |
| SWITCH THE 24 V OF THE GRIPPER OFF NOW (Python) | the same as "No reply", but a PC cannot switch: do it now, see [Python on a PC](#python-on-a-pc) |
| Any other fault with a detail number | [list of the details](../../registers/README.md) |
| Fault 15 | automatic release done, activate again |

## Files

| File | What it does |
|---|---|
| `cobot_gripper.script` | URScript functions for e-Series arms, through the RS485 pins of the tool connector |
| `ur_gripper.py` | Python on a PC, through the forwarded tool port or a USB-RS485 adapter |

Try it without a robot, in the main folder: `python software/robot/ur/ur_gripper.py --fake link`. Tests: `python software/test.py`.
