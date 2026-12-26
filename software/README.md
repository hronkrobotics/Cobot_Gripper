# Software for OLGA Rail and OLGA Link

**Designed, not built.** Everything here ran only on a PC, against a simulated motor and simulated fingers. No real board, motor or robot has seen it yet.

**Not a safety device.** The fingers can pinch, and the springs close them without power. Only OLGA Link that is parked, fully open, stays open.

## The map

```mermaid
flowchart LR
    PC["PC: host<br/>Python and cobot-gripper"]
    ROS["ROS 2: ros2"]
    CR3["Dobot CR3: robot/dobot_cr3<br/>Python or Lua"]
    UR["UR arm: robot/ur<br/>URScript or Python"]
    FW["Gripper board: firmware_ak"]
    M["AK45-10 motor"]
    ROS --> PC
    PC -- "USB, or USB to RS485" --> FW
    CR3 -- "RS485 at the wrist" --> FW
    UR -- "RS485 at the wrist" --> FW
    FW -- CAN --> M
```

All arrows into the board speak the same language: Modbus RTU, with the register list in `registers`. One firmware fits both grippers. Homing tells it which one it is in.

| Folder | What it is |
|---|---|
| [firmware_ak](firmware_ak/README.md) | the program on the gripper board. [CONTROL.md](firmware_ak/CONTROL.md) explains the motor control |
| [registers](registers/README.md) | the list of all numbers that go over the cable, with every fault and its reason |
| [host](host/README.md) | Python package, command line tool `cobot-gripper`, and a simulated gripper to try things |
| [robot/dobot_cr3](robot/dobot_cr3/README.md), [robot/ur](robot/ur/README.md) | the robot side |
| [ros2](ros2/README.md) | ROS 2 driver |
| [day](day/day.py) | test of everything together, see below |
| [update_from_cad.py](update_from_cad.py) | the one command after a change of the CAD, see below |
| [firmware](firmware/README.md) | older design with a stepper motor. Not for these two grippers |

## Install

| For | You need |
|---|---|
| Trying it, PC, homing | Python 3, then `pip install -e software/host` |
| Loading the firmware | VS Code with the extension `pioarduino IDE`, and Git |
| Motor, once | the maker's PC tool and its adapter |
| UR e-Series | the free RS485 URCap |

**No gripper yet?** `cobot-gripper sim link --part 60` plays one, see [host](host/README.md#first-grip).

## First grip

**On a bench.** Do this first, also if the gripper goes on a robot later. Take a 24 V supply with a current limit. Use a **USB cable with its 5 V wire cut**, or a USB to RS485 adapter: 24 V and a normal USB cable together can damage the board. Hands away from the fingers.

1. Load the firmware with the 24 V off: [firmware_ak, part 1](firmware_ak/README.md#1-flash-it).
2. Do the safe steps: [firmware_ak, part 2](firmware_ak/README.md#2-first-start-in-safe-steps). They set up the motor, check its direction before anything pushes, and home the gripper. **Do not skip the direction check.**
3. Put a soft block of about 60 mm between the open fingers, then on the PC:

       cobot-gripper -p COM5 activate
       cobot-gripper -p COM5 open
       cobot-gripper -p COM5 close --force 20
       cobot-gripper -p COM5 status

After that you only need `activate` after each power on. Home again after changing the motor, fingers, pads, springs or grease.

**Before you switch off, or press the stop button on purpose:** put the part down, then

       cobot-gripper -p COM5 park

OLGA Link then stays open without power. OLGA Rail cannot do that, its fingers close. Every robot program has the same function.

**Waiting for the next part?** Open OLGA Link fully, then it parks and needs no motor. Let OLGA Rail wait at 90 mm or less. Other places are fine for minutes, but warm the motor: [how long may it wait open](host/README.md#how-long-may-it-wait-open).

**On a CR3.** Bench first. Then [robot/dobot_cr3](robot/dobot_cr3/README.md): wire it by pin number (**red is GND, gray is +24 V**), enter load and tool center (both are in its table), switch the tool power on, set the controller to TCP/IP mode. Then, with the arm standing still:

    cd software/robot/dobot_cr3
    python dobot_gripper.py 192.168.5.1

**On a UR.** Bench first. On a UR3e or CB3 also set the current limit to 0.6 A on the PC. Then [robot/ur](robot/ur/README.md): find out which connector the arm has (newer arms swap A and B), wire it, install the URCap, set the tool I/O. Load `cobot_gripper.script` in BeforeStart and write:

    gripper_connect()
    gripper_activate()
    gripper_open(100)
    gripper_close(60, 20)

First moves with the arm: 10 % speed, one hand at the stop button, and first do what "First grip" on the page of your robot says about the force limit.

**If the board gives no answer for 4 s,** the UR and Lua scripts switch the tool 24 V off and stop. A Python program on a PC cannot, it tells you to do it at once: [rule 9](robot/README.md).

## What has only been simulated

All of it. This is how far each part got:

| Part | Checked with | Not checked |
|---|---|---|
| Motor control, forces, times | a simulated motor, gearbox, springs and fingers | the real motor, its noise, real friction |
| Parking, closing without power | the same, friction is a guess | if a parked hand really stays open, how fast an open one closes |
| Heat of the motor | a simple calculated model | a thermometer |
| Broken brake on the board | a simulated current | the real board |
| Mass, center of mass, tips | calculated from the CAD | a scale |
| Board: pins, CAN chip, flash, timing | compiles for both boards | never ran on a board |
| Python | the real firmware with the simulated motor | a real cable |
| Dobot | a fake controller written from the manual, and a Lua interpreter | DobotStudio Pro, a CR3 |
| UR | a small URScript emulator made here | PolyScope, URSim, an arm |
| ROS 2 | stand-ins for the ROS functions | ROS itself |

**A whole day, played on the PC.** `day/day.py` lets the real firmware talk to the Python package (RS485, USB, TCP), the Dobot program, the Lua script, the UR script and the ROS node. After each step it compares what the program believes with what the simulated fingers do. The day:

- power on, homing as the wrong type and as the right one, 50 picks
- a part that slips away, a robot stop, a cut data line of the motor, a hot board, low voltage, a noisy cable, two programs at once
- **parked:** open fully, 24 V off for half a minute, on again. OLGA Link must stay open, OLGA Rail must close slowly
- **24 V off at 100 mm:** the fingers close, the brake on the board slows them down
- **100 N for ten minutes:** the heat warning comes first, then the force gets slowly less, and the part stays
- **100 N on a part of 138 mm:** the program must say so if it gets less than it asked for
- **24 V off while it holds a part:** the board is silent, so every robot program must stop with a clear message
- **brake fault:** the robot scripts must switch the 24 V off themselves, the PC programs must stop and say it

    pip install pyserial pytest
    python software/day/day.py                  all programs, both grippers, 15 to 30 minutes
    python software/day/day.py rail python      only one

It needs a C++ compiler (g++ or clang++), and `lua` or `texlua` for the Lua script. The last line must be "Everything agrees." Run it after every change of the firmware, the registers or a robot script. The numbers below each line are only for reading.

## After a change of the CAD

    cd mechanical/link  and  python calc.py --json        the same in mechanical/rail
    python software/update_from_cad.py                    5 to 15 minutes

It writes the new numbers into the firmware, the register list, the PC package, the robot programs and their pages, runs the quick tests and prints what changed. If it finds a mistake it stops and says so. `--check` changes nothing and takes about a minute. `--all` also runs the long tests. **Then load the firmware again, home the gripper, and copy the new load and tool center into the robot.**

## First day with the real motor

Nobody knows these yet. Write the answers into [CONTROL.md](firmware_ak/CONTROL.md#needs-the-real-motor).

**Before anything turns**
- [ ] Steps 1 to 6 on the [board page](../electrical/olga_board/README.md#first-power-on-in-safe-steps). `status` shows about 24 V and a brake current of 0.00 A.
- [ ] Phase current limit 2.3 A and bus current limit 1.5 A in the maker's PC tool, and read back.

**Motor alone, no fingers**
- [ ] Plus and minus at the motor plug, measured before it is plugged in. Swapped wires kill the motor.
- [ ] Which way does the angle grow? See [firmware_ak, part 2, B5](firmware_ak/README.md#2-first-start-in-safe-steps). In the first trial the hand must close first.
- [ ] Do 500 messages per second arrive, also while the board sends?
- [ ] How long after power on does the motor start to talk? The firmware waits 3 s.
- [ ] Is the angle the same after 24 V off and on? The firmware relies on it within one turn of the output.
- [ ] Is the end of the position range 12.5 or 12.56 rad? The manual says both.
- [ ] What does the motor do when its data line goes silent: let go, hold, or go on? The motor has one plug for 24 V and data, so do not pull it. Type `silent 1000` in the trial without springs, and later on foam. **This decides if a part survives a broken cable.**
- [ ] How is a motor fault cleared? Does the motor brake without power?
- [ ] Longest control cycle, with `version`. On an ESP32-C3 it must stay below 800 us.

**With fingers, no hands near them**
- [ ] Noise of current and speed: `log 10`, standing still and moving slowly. This decides if it stops falsely.
- [ ] Homing: 13 to 19 s in the simulation. Does it find the springs between 0.7 and 1.3 x the drawing?
- [ ] OLGA Link: `goto 140`. Does `status` say `parked`, with no motor current? 24 V off: does it stay open, also when you knock on the table? On again and `on`: does it know that it is parked?
- [ ] Robot cable pulled at 100 mm, all springs in: do the fingers creep shut? This is stage 2 of [T06](../tests/protocols/2_brake_and_size.md#t06-closing-without-power). Stage 1, with weak springs and without any power, comes **before the first homing**: homing does not work with weak springs.
- [ ] 24 V off while holding a block, and `silent 1000` on foam (T07 C5).
- [ ] Highest voltage on the 24 V line when it closes fast or stops hard. Above 28 V brake more gently.
- [ ] Real force on a scale at 10, 30 and 70 N, then `set scale`.
- [ ] Peak at the first touch at 25, 50 and 100 mm/s, on a load cell.
- [ ] Supply current while closing and holding.
- [ ] Heat: 60 N for an hour, then 100 N until the force gets less. Housing temperature every five minutes, next to the heat in `status`. The housing must stay below 60 °C, else the heat numbers of the CAD are wrong.
- [ ] Waiting open: OLGA Rail one hour at the widest waiting opening (`status` shows it). Does it stay below the heat warning?
- [ ] Brake current in `status` while it moves and brakes: 0.00 A except for short moments. If the brake fault comes for no reason, do not switch it off. Tell the firmware people.

**Before it goes on a robot**
- [ ] Weigh the gripper with its robot plate, and balance it on an edge to find the center of mass. Compare with `cobot-gripper load link` or `rail`, then enter the measured numbers into the robot.
- [ ] Measure the tips closed and fully open. OLGA Link: they move about 20 mm toward the robot when it opens.
- [ ] With the real robot, arm standing still: `park`, then the stop button. Does the hand stay open (OLGA Link)? Does the tool power really go off when the program asks for it?

Then the measuring sheets in [../tests](../tests/README.md), and only then a robot.
