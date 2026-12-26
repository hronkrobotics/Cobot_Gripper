# Gripper on a Dobot CR3 (controller firmware V3)

For OLGA Rail and OLGA Link. Designed, not built. The code here ran only against a fake controller with a simulated gripper on a PC, also with the real firmware ([../../day](../../day/day.py)), never on a robot.

| File | What it does |
|---|---|
| `dobot_gripper.py` | Python on a PC, through the controller's text commands on TCP port 29999 |
| `lua/global.lua`, `lua/src0.lua` | the same as a script project for DobotStudio Pro |
| `fake_dobot.py` | fake controller, to try the Python code without a robot |

Try it without a robot:

    pip install -e ../../host
    python dobot_gripper.py --fake
    python dobot_gripper.py --fake link

## First grip

1. On a PC, over a USB to RS485 adapter or a USB cable with its 5 V wire cut: home the gripper, set the current limit (section 3), try it. See [../../host](../../host/README.md).
2. Wire it (section 1), enter load and tool center (section 2).
3. Switch the tool power on (section 3).
4. `python dobot_gripper.py 192.168.5.1` (section 4). Only the fingers move, the arm stands still.
5. Write your program with Python or Lua (section 5). First runs: 10 % speed, one hand at the stop button. Before that set the collision detection to level 5, the most sensitive one. Even this can be more than the 50 N from the side that the hand is made for. Do the first bumps against foam and never stand under the hand.

## 1. Wire by pin number

**Red is GND and gray is +24 V in this cable.** Check 24 V between pins 5 and 8 with a meter before the gripper is connected.

| M8 pin | Wire color | Robot signal | Gripper |
|---|---|---|---|
| 1 | white | 485A | bus A |
| 2 | brown | 485B | bus B |
| 5 | gray | +24 V | +24 V in |
| 8 | **red** | **GND** | GND |
| 3, 4, 6, 7 | green, yellow, pink, blue | digital I/O | not used, insulate each one |

The robot port has male pins, so the cable needs female sockets. If the gripper does not answer, swap A and B first.

## 2. Settings in DobotStudio Pro

1. Controller version: V3.5.7 or newer (`SetTerminal485`). Modbus alone needs V3.5.2.
2. **Load:** Settings > Load parameters. Enter gripper plus part.
3. **Tool center:** Settings > Coordinate System > Tool Coordinate System > Add > Input settings. Tool 0 is the bare flange, so use tool 1. Z depends on the opening for the link gripper: take the width of your part.

<!-- numbers, written by make_geometry.py in software/host, do not edit -->
| Enter | Rail, 62 mm fingers | Rail, 80 mm fingers | Rail, soft fingers | Link, 62 mm fingers | Link, 80 mm fingers | Link, soft fingers |
|---|---|---|---|---|---|---|
| Mass, kg | 1.40 | 1.43 | 1.37 | 1.28 | 1.31 | 1.26 |
| Center of mass X, mm | 0 | 0 | 0 | 0 | 0 | 0 |
| Center of mass Y, mm | 0 | 0 | 0 | -1 | -1 | -1 |
| Center of mass Z, mm | 71 | 73 | 70 | 84 | 87 | 81 |
| Tool center X, Y, mm | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| Tool center Rx, Ry, Rz | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |

| Opening, mm | 0 | 20 | 40 | 60 | 80 | 100 | 120 | 140 |
|---|---|---|---|---|---|---|---|---|
| Tool center Z, rail, 62 mm fingers, mm | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 | 168.5 |
| Tool center Z, rail, 80 mm fingers, mm | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 | 186.5 |
| Tool center Z, link, 62 mm fingers, mm | 230.8 | 232.3 | 232.4 | 231.3 | 228.8 | 224.9 | 219.1 | 211.1 |
| Tool center Z, link, 80 mm fingers, mm | 248.8 | 250.3 | 250.4 | 249.3 | 246.8 | 242.9 | 237.1 | 229.1 |

When OLGA Link opens from closed to 140 mm, its tips move 19.7 mm TOWARD THE ROBOT: up, away from the table, if the gripper points down. On the way, up to about 65 mm, they are at most 1.7 mm farther from the robot. Closing goes the other way: from 140 mm the tips go down 19.7 mm.

Calculated from `mechanical/rail/table.py` and `mechanical/link/table.py`, not measured. Weigh yours.
<!-- end of numbers -->

X is the direction in which the fingers open, +Y the camera side, Z points to the fingertips. This fits the flange of the robot only if the camera side shows to its +Y at J6 = 0 degrees. If you mount the gripper turned by 90 degrees, turn X and Y too.

With a part: `cobot-gripper load link --part 0.2` gives mass and center of mass with a 0.2 kg part, also for `--finger 80` and `--finger soft`.

<!-- numbers, written by make_geometry.py in software/host, do not edit -->
The CR3 manual allows 3 kg with the center of mass up to 80 mm in front of the flange and 60 mm beside it. It says nothing about a longer but lighter tool. We compare the bending moment: 3 kg at 80 mm is 2.35 N m. **That is our own reading, not a promise of Dobot.** The strict reading takes the 80 mm for every load.

| Gripper | Its own center of mass | Heaviest part, by bending moment | Heaviest part, strict reading |
|---|---|---|---|
| Rail, 62 mm fingers | 71 mm | 0.80 kg | 0.10 kg |
| Rail, 80 mm fingers | 73 mm | 0.70 kg | 0.05 kg |
| Rail, soft fingers | 70 mm | 0.85 kg | 0.15 kg |
| Link, 62 mm fingers | 84 mm | 0.55 kg | none |
| Link, 80 mm fingers | 87 mm | 0.50 kg | none |
| Link, soft fingers | 81 mm | 0.55 kg | none |

This is a part held at the fingertips with the gripper level, the worst case. Calculated, not tried. Gripper and part together must stay below 3 kg in every position. Ask Dobot before you go to the limit.
<!-- end of numbers -->

## 3. Tool power and current

`SetToolPower` is **reversed** in V3: `SetToolPower(0)` is ON and `SetToolPower(1)` is OFF. In V4 it is 0 off, 1 on.
The V3 TCP guide has no tool power command. If the gripper has no power, run a one line Lua project first: `SetToolPower(0)`.

**Start with 1 A.** Dobot publishes no current limit for this port. The connector of the cable it names is rated 1 A. The gripper keeps its own supply current below its setting `peak_current`, and that is 1.0 A when it is new. Check it on the PC:

    cobot-gripper off
    cobot-gripper settings peak_current 1.0

If the 24 V drop under load (`cobot-gripper status` shows the supply), use a smaller value, for example 0.6. The gripper is then slower, not weaker once it holds.

## 4. Python over TCP

1. Settings > Remote Control > Current mode: **TCP/IP secondary development** > Apply.
2. Give the PC an address in the same network, for example 192.168.5.100. The controller is 192.168.5.1 by default.
3. `python dobot_gripper.py 192.168.5.1`

In your own code:

```python
from cobot_gripper import Gripper
from dobot_gripper import DobotBus

with Gripper(DobotBus('192.168.5.1')) as g:
    g.activate()
    g.open(100)
    if g.close(width=60, force=20).holding:
        ...
    g.park()                              # before a long break or switching off
```

What goes over the wire (gripper id 9, at most 4 registers per command):

    SetTerminal485(115200)
    ModbusCreate(127.0.0.1,60000,9,1)            -> 0,{0},...    link number 0
    SetHoldRegs(0,1000,3,{0,0,0},U16)            clear, needed before every activation
    SetHoldRegs(0,1000,3,{256,0,0},U16)          activate
    GetHoldRegs(0,2000,4,U16)                    -> 0,{12544,0,58880,0},...    ready, 0.0 mm open
    SetHoldRegs(0,1100,4,{1000,60,300,0},U16)    move: 100.0 mm, 60 mm/s, 30.0 N, width not known
    SetHoldRegs(0,1100,4,{0,60,200,600},U16)     close with 20.0 N on a part of about 60.0 mm
    ModbusClose(0)

## 5. Lua in DobotStudio Pro

1. Run the Python example once, or send `SetTerminal485(115200)` to port 29999. The guide says the value stays after leaving TCP mode. The V3 Lua guide has no baud rate command.
2. Back to online mode, new script project, copy `lua/global.lua` and `lua/src0.lua` into the files with the same names.
3. Run it.

| Function | |
|---|---|
| `GripperConnect()`, `GripperActivate()` | once at the start |
| `GripperOpen(mm)`, `GripperClose(width, force, speed)` | everything in brackets can be left out |
| `GripperMove(mm, speed, force, width)` | |
| `GripperHolding()`, `GripperStatus()` | |
| `GripperPark()` | to where the hand may wait. true = stays open without power |
| `GripperWarnings()`, `GripperReserve()` | texts for the operator. Heat in %, waiting opening, possible force |
| `GripperTipMove(from, to)` | see "Fingertips" |

Arm moves are queued and Modbus is not. `GripperMove` calls `Sync()` first, so the arm has stopped before the fingers move.

## If the board does not answer

Lua and Python ask again: three times at once, then every 0.2 s. If no good answer comes for **4 s**, that counts as a silent board. A normal answer takes some ms, and a board that hangs restarts by itself after 2 s and gets 1.5 s to start: so one bad message or a restart is over before the 4 s end, and a longer silence is a real fault. If the controller itself waits long for each answer, it can take some seconds more.

**They only notice it when they ask.** While the arm moves, nobody asks. So call `GripperHolding()` or `g.is_holding()` after each arm move with a part. In Python `False` can also mean that the board has started again, then `g.status().ready` is false too.

| | Lua | Python on a PC |
|---|---|---|
| What it does | `SetToolPower(1)`, that is OFF in V3, then an error that stops the program | stops with `BoardSilent`, every later call fails at once. **It cannot switch the power off** |
| What you do | look that the power is really off, support the part | **switch the power off now**, see below |

**When Python says SWITCH THE 24 V OF THE GRIPPER OFF NOW:**

1. Hands away from the fingers.
2. In DobotStudio Pro leave the TCP/IP mode (Settings > Remote Control) and run a script with the one line `SetToolPower(1)`. Make this script before the first run, so that it is ready.
3. Not ready, or in doubt: switch the robot controller off. The emergency stop counts only if you have tried that it cuts the tool power.

- **Why off:** nobody commands the motor any more, and with a broken brake a resistor on the board gets very hot.
- **A held part** then hangs in the springs alone. The motor has probably let go before, because it gets no commands. How much the springs keep: [how heavy a part may be](../../../SAFETY.md#how-heavy-a-part-may-be). Support the part, never stand under it.
- **An open hand** closes slowly by its springs. If the motor let go before the 24 V went off, it has already snapped shut. Only a parked OLGA Link stays open.
- **Nothing switches the power on again by itself.** In Lua only `GripperConnect()` does, and after such a fault it refuses until a person starts the program again. Find the reason first. Then the springs still hold the part, and `GripperActivate()` takes it over.
- **Right after power on** the board needs a moment. `GripperConnect()` waits 1.5 s, and the first question may take 4 s more.
- **If the board restarted** and answers again within the 4 s, the power stays on. The board does not move anything by itself then. Lua stops at the next `GripperHolding()` or move with "not activated". In Python the next move fails, and `g.status().ready` is false. Also then only the springs hold a part.

## Fingertips of the link gripper

**Fully open they are about 20 mm nearer to the robot than closed.** With the gripper pointing down: opening lifts the tips, closing pushes them toward the table.

**Easy way:** use the tool center Z for the width of your part, teach the pose with it, let the arm stand still while the fingers close. The open tips are then higher than at the end, never lower, for parts of 40 mm and more. Thinner parts: keep 2 mm of air under them.

**Both at one height:** if the open fingers must reach the table too, the arm has to go back while the fingers close. `GripperTipMove(140, 60)` in Lua and `tip_move('link', 140, 60)` in Python say how far: about -20 mm along the tool axis, minus = away from the table. The functions here do not start arm and fingers together. Do it in steps: close to 100, move the arm by `GripperTipMove(140, 100)`, close to 80 and so on. The arm first when it goes back.

The rail gripper needs none of this.

## Good to know

* Without power only the springs hold the part, more for wide parts than for thin ones ([table](../../host/README.md)). When the arm brakes hard at the same time, OLGA Rail keeps only 0.3 to 0.7 kg and OLGA Link 0.5 to 0.9 kg: [how heavy a part may be](../../../SAFETY.md#how-heavy-a-part-may-be). If the 24 V go away, **open fingers close**: a brake on the board slows them down. OLGA Rail takes <!--=rail.shut_off_s-->0.82<!--/--> to <!--=rail.shut_time_s-->1.22<!--/--> s from fully open, and OLGA Link <!--=link.shut_off_s-->0.49<!--/--> to <!--=link.shut_time_s-->0.73<!--/--> s from 130 mm, because fully open it parks. The long time counts when the cable is pulled, then a finger ends with <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s (Rail) or <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s (Link). Calculated, the board is not built yet. Keep hands out. When the 24 V come back, the fingers do not open. Call activate, then a held part is still held.
* **Park before you switch the robot off or press the stop button on purpose:** `GripperPark()` in Lua, `g.park()` in Python. OLGA Link then stays open, also without power. OLGA Rail closes when the power goes.
* **Brake fault, detail 15:** a resistor on the gripper board gets very hot, the tool power must go off at once. The Lua functions do that themselves, with `SetToolPower(1)`. The V3 text commands cannot do it: the Python program stops with `BrakeBroken` and asks you. Press the emergency stop only if you know that it cuts the tool power, else switch the controller off.
* **No answer for 4 s:** the power must go off too, see [If the board does not answer](#if-the-board-does-not-answer).
* **Warm motor:** `GripperWarnings()` or `g.warnings()` say when. Grips of 60 N or less can stay for hours, stronger ones get weaker after one to five minutes.
* The Dobot manual does not say whether an emergency stop cuts the tool power, so expect it.
* The V3 Lua guide lists slave ids 0 to 4. Dobot's own [plugin example](https://toadyokai.github.io/dobotplus/examples/Basic/grip) uses id 9 with the same call. Not tried on a real controller yet.
* This gripper is not a safety device.

| Problem | Try |
|---|---|
| `no full reply` or `cannot connect` | TCP/IP mode, IP address, network cable |
| `command does not exist (-10000)` | controller firmware too old |
| **SWITCH THE 24 V OF THE GRIPPER OFF NOW** (Python), `no reply from the board` (Lua) | power off, see [If the board does not answer](#if-the-board-does-not-answer). Then check the plug, swap A and B, id 9, 115200 baud, and that somebody had switched the tool power on (section 3) |
| `The gripper answers, but it refused this` | the command does not fit now: `g.details()` says why |
| `not activated` | after power on, or the board started again. Look why, then activate |
| `not homed`, `home it first` | home it on a PC: `cobot-gripper home rail` or `home link` |
| `no messages from the motor` | its plug (24 V and data together), then activate again |
| **SWITCH THE 24 V OFF** (detail 15) | do it now, support the part. The board has to be repaired |
| any other fault with a detail number | [list of the details](../../registers/README.md) |
| `stopped before the target` | the program did not ask for the status for 1.25 s (fault 9), or the motor is too hot (fault 8) |
| `did not take the move` (Lua) | too hot to close (fault 8), or the RS485 line is disturbed |
| fault 10 | 24 V too low: lower `peak_current` |

Tests: `python -m pytest`. The Lua tests need `lua` or `texlua` on the PATH, or its full path in the variable `LUA`.

Sources: [Dobot TCP/IP guide V3](https://github.com/Dobot-Arm/TCP-IP-Protocol-6AXis-V3), [DobotStudio Pro guide, CR series](https://a.storyblok.com/f/298593/x/aee4a96ab1/software-user-guide.pdf).
