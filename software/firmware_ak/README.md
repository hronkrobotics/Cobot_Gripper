# Firmware for both grippers

For **OLGA Rail** (jaws on rails) and **OLGA Link** (arms), both with the CubeMars AK45-10 KV75 V3 motor and the [OLGA board](../../electrical/olga_board/README.md) with a Seeed XIAO ESP32-S3 or ESP32-C3. One firmware for both: homing tells the board which gripper it is in.

**Designed, not built.** It compiles for both boards and passes its tests against a simulated gripper. It has never run on a real board or moved a real motor. All forces, times and speeds here are simulated or calculated.

**Not a safety device.** The fingers can pinch, and the springs can close them without power. The force is calculated from the motor current, nothing measures it.

1. [Flash it](#1-flash-it)
2. [First start, in safe steps](#2-first-start-in-safe-steps)
3. [Text commands](#3-text-commands)
4. [Button and light](#4-button-and-light)
5. [Faults and what to do](#5-faults-and-what-to-do)
6. [What it never does](#6-what-it-never-does)
7. [Board and pins](#7-board-and-pins)
8. [Change the gripper, the board or the code](#8-change-the-gripper-the-board-or-the-code)

Robots talk to it with Modbus: see [software/registers](../registers/README.md). How the motor control works: [CONTROL.md](CONTROL.md).

## 1. Flash it

**Switch the 24 V off first, and take the part out.** While new firmware is loaded, nobody controls the motor.

1. Install [VS Code](https://code.visualstudio.com) and [Git](https://git-scm.com), then the extension `pioarduino IDE`.
2. File > Open Folder, pick `software/firmware_ak`. The first time it downloads the ESP32 tools, 1 to 4 GB on the disk.
3. Plug in the XIAO with a USB-C data cable. Is there already a firmware of ours on an ESP32-S3? Then first do "The second upload" below.
4. In the bar at the bottom pick `env:xiao_esp32s3` or `env:xiao_esp32c3`, then click the arrow (Upload).
5. Click the plug (Serial Monitor), type `version` and press Enter.

In a terminal (PowerShell, not Git Bash, which cannot install the ESP32 tools): `pio run -e xiao_esp32s3 -t upload`, then `pio device monitor -e xiao_esp32s3`. With an ESP32-C3 write `xiao_esp32c3` in both. Without the name the monitor takes the settings of the S3, and those are wrong for the C3.

**The second upload, and every later one**

On an **ESP32-S3**:

1. Take the part out and switch the 24 V off: the springs close the hand, only a parked OLGA Link stays open. Is the 5 V wire of your USB cable cut? Then the 24 V must stay on. Type `off` and wait until the hand is closed.
2. Type `flash` in the Serial Monitor. The board answers `ok` and restarts. With the 24 V on it refuses if the hand is open, moves or holds something, and if it does not know the opening it asks you to look first and to type `yes`.
3. Close the Serial Monitor and wait 5 s. The board now has another port, on Windows another COM number.
4. Click Upload. If it takes the wrong port, pick the new one in the bar at the bottom.
5. The new firmware starts by itself. If not, press the button R (RESET) on the XIAO.

On an **ESP32-C3**: hand closed and empty, or parked. Click Upload, it restarts the chip by itself.

Changed your mind after `flash`? Press R, or switch the power off and on: the old firmware runs again.

**This way always works,** also with a broken firmware: hold the small button B (BOOT) on the XIAO, press R (RESET) once, let B go. Or, with the 24 V off, hold B while you plug in the USB cable. Then click Upload. If the new firmware does not start, press R. The board does not look at the hand then, so close it first. On the ESP32-C3 the button of the gripper does the same as B.

Why so? The USB port that is built into both chips restarts the chip when a program on the PC toggles two lines, DTR and RTS. An upload needs that, but in a grip it is bad. **No bit switches it off,** not in the S3 and not in the C3. Only later chips have one (ESP32-C5, C6, H2 and P4). The S3 has a second USB port that runs in software. Our firmware uses that one and switches its restart off as the first thing after the start. So an S3 with our firmware takes no upload without `flash` or the buttons. The C3 has no second port. Compiled only, not tried on a real board yet.

Homing and settings survive an update. If the update brings new gripper numbers, it asks for a new homing.

**With 24 V and USB at the same time** the XIAO gets 5 V from both sides, which its maker does not allow. For the steps below use a USB cable with the 5 V wire cut. With a normal cable pull the robot plug J1 first.

## 2. First start, in safe steps

Use a bench supply with a current limit, a clear table, and keep one hand on the power switch. Hands away from the fingers. A plug of the motor or the robot goes in or out only with the 24 V off, after 10 seconds, except where a test says otherwise. The commands go over USB, with the cable from part 1 that has its 5 V wire cut.

**After every power on** the board is off, and `goto` and `grip` answer `not now`. Type `on` first. In A to D you do not need it. With the cut cable the board gets its power from the 24 V only, so its USB port is gone while they are off: open the Serial Monitor again each time. Do that with the hand closed or parked, see [USB](#6-what-it-never-does).

**The order counts.** It is the same as in the build guides of [OLGA Rail](../../mechanical/rail/BUILD.md) and [OLGA Link](../../mechanical/link/BUILD.md) and in the [test plan](../../tests/README.md):

| | What | Build step | Test |
|---|---|---|---|
| A | set up the motor | before step 1 | [T02](../../tests/protocols/1_before_power.md#t02-motor-alone) |
| B | only listen | as soon as the lead is on the motor (Rail: in step 6, before the hand is put together again. Link: in step 3, before the hand is built around the motor) | [T05](../../tests/protocols/1_before_power.md) |
| C | first run **without springs** | Rail: 6, "Trial without springs". Link: 11, "Rear door, USB flap, trial run", with the trial cam, and once more in step 12 with the metal one | |
| D | **weak springs, no power at all** | Rail: 7, "Springs". Link: spring in at 12, "Metal cam, first spring", test in 13, "First tests on the bench" | [T06](../../tests/protocols/2_brake_and_size.md#t06-closing-without-power), stage 1 |
| E | all springs, homing, first moves | 13, "First tests on the bench" | [T07](../../tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A |
| F | power cut with all springs | 13 | T06, stages 2 and 3 |
| G | grip, silent motor line, robot | 13, then the robot | T07, parts B and C |

**A. Motor, once, with the maker's PC tool**
1. **Phase current limit: 2.3 A**, bus current limit: 1.5 A. This is the second limit for the teeth, the cam and its rollers if the firmware is wrong: 2.3 A are about 2.6 N m (calculated), the parts are drawn for 2.43 N m.
2. Periodic feedback: 500 Hz. Timeout: about 100 ms. Any CAN id is fine, the board finds it.
3. Switch the 24 V off and on, and read all four values back.

**B. Only listen, no fingers mounted, 24 V limited to 0.5 A**

First do steps 1 to 6 on the [board page](../../electrical/olga_board/README.md#first-power-on-in-safe-steps). **Plus and minus swapped at the motor kills it.** Set the jumper JP3 as described there.

1. Switch the 24 V on. Nothing may move. The light blinks slowly.
2. Type `status`. The supply must read about 24 V and the brake 0.00 A. If the brake shows a current now, switch the 24 V off at once: its transistor is broken.
3. Type `listen`. It sends nothing. It must show about 500 messages/s. Turn the shaft by hand: the angle must follow.
4. If it says `coarse`, type `motor setup` and answer `yes` twice. This writes one setting to the flash of the motor. `listen` must say `fine` now, and still after the 24 V were off.
5. Turn the shaft by hand the way that **opens** the fingers. Look at its turning face, where the gear or the cam goes: **clockwise for OLGA Rail, counterclockwise for OLGA Link**. The angle must grow. If it falls, set `opens_with_positive_motor` to false in the `motion.json` of this gripper, and also in its `calc.py`, which writes that file. Run `tools/make_grippers.py`, load the firmware again and repeat this step. **Do not go on before this is right:** with the wrong direction homing pushes the wrong way.

**C. First run without springs, 24 V limited to 1 A.** OLGA Link does it with the printed trial cam, and once more with the metal one.
1. The springs are **not** in yet. With the 24 V off, move the hand by hand to about half open. Then nothing and no hand is between the jaws or arms. 24 V on.
2. Type `trial rail` or `trial link`. The hand **closes first, then it opens**, slowly, and pushes with at most 0.3 N m. It takes 7 to 13 s (simulated). `off` stops it. **If it opens first,** the direction is wrong: type `off` and go back to B5. The answer cannot tell you, it says `good` also then.
3. Read the answer. It must say `good`, and the tightest place must be 0.3 N m or less in both directions:

```
> trial rail
ok, it closes, then it opens, with at most 0.3 N m. Springs must not be in yet. off cancels it
turned 337 deg from end to end, the drawing says 337
tightest place: 0.18 N m closing, 0.21 N m opening
good, it runs over the whole way. The motor is off
```

`NOT GOOD` means that something stops the hand on the way: find it by hand, with the motor off. The numbers of the tightest place are what the motor pushed there, also against its own gears. A few degrees less than the drawing are right with fingers on: the pads meet before the stop. This is not a homing, that comes in E, with all springs in. A trial with springs that somebody forgot does no harm: the motor brakes them while the hand closes, then it cannot open, and the answer is `NOT GOOD` (simulated).

Type the trial once more, and `silent 1000` while it turns. As soon as the hand opens, the motor gets no command for 1 s, and the board says if it went on or stopped. It does that only while the hand opens: 0.3 N m cannot open a hand that has all its springs in. If the fingers close during the silence, a spring is in, and the board brakes at once. Write the answer down, test T07 C5 asks for it. `off` clears the fault. For example (from the simulation, with a motor that goes on):

```
> silent 1000
ok, the motor gets no command as soon as the hand opens evenly. off cancels it
silent for 1000 ms: the motor WENT ON, it moved 59.2 deg
It obeys its last command. Set its CAN timeout in the PC tool, then test again
The fault is the same as after a broken cable. off clears it
```

**D. Weak springs, no power at all.** OLGA Rail gets only the two thin springs, OLGA Link only one spring. The motor is plugged into the board, the robot cable is connected to **nothing**, USB is out. A stick holds the hand open, you pull it out with a string: stage 1 of T06. The hand must creep shut five times, never snap. Go on only when that is right.

There is nothing to type here. **Do not home with weak springs:** it fails, because it measures the springs and needs at least 0.6 of the force in the drawing (simulated).

**E. All springs in, home, 24 V limited to 1 A**
1. **24 V off.** Put the other springs in as the build guide says. Take everything out from between the fingers. The motor counts its turns only while it has power, so switching off makes it forget turns you made by hand.
2. Type `home rail` or `home link`. The fingers close gently, open slowly to the stop, close until the pads meet, and open again: OLGA Link fully, where it parks, OLGA Rail to about 90 mm. It takes 13 to 19 s. Any wrong move: type `stop` or switch the power off.
3. Type `status`. Springs should be 0.7 to 1.3 x the drawing. If not, something rubs or a spring is wrong.
4. Type `goto 0 10 20`. The pads must just touch, and the opening must read about 0. Soft pads may read up to 3 mm below 0.
5. Slow moves: `goto 100 20`, then `goto 20 20`.
6. OLGA Link: `goto 100 20`, put the foam between the fingers with pliers, `goto 140`, wait 3 s, then `status`. It must say `parked`. Switch the 24 V off: the fingers must stay open.

**F. Power cut with all springs**
1. 24 V on, `on`, `goto 100 20`. Put the foam between the fingers with pliers, in the first try of each stage.
2. `goto 140 20` (Rail) or `goto 130 20` (Link, at 140 it parks).
3. Pull the robot cable off the supply: stage 2 of T06. The page has the times to compare with.
4. The same with the switch of the supply: stage 3.

**G. Move and grip, 24 V limited to 1.5 A.** Take the foam out, 24 V on, `on`.
1. Faster: `goto 20 60`, `goto 140 125`.
2. Put a soft block between the fingers: `grip 20 30`, then `grip 40`. Type `status`.
3. While it holds, switch the 24 V off. The springs must keep the block. Switch on again: nothing may move. Type `on`: it takes the block over.
4. What does the motor do when its data line goes silent? Do not pull anything: the motor has one plug for 24 V and data together. Open to 100 mm, put 60 mm of foam between the fingers with pliers, type `silent 1000`, read the question, then `yes`. **If the motor lets go, the springs take the fingers, with the 24 V on.** Write the answer into T07, C5.
5. Then connect the robot, and follow the tuning list in [CONTROL.md](CONTROL.md).

This is how it looks (from the simulation):

```
> listen
motor id 1: 29.64 deg (fine), 0.00 rad/s, 0.00 A, 35 C, fault none, 500 messages/s
> home link
ok, the fingers close, open slowly, close until the pads meet, and open again. off cancels it
ready, arms
reached the target, 140.3 mm
> grip 40 50 30
ok
touched a part while closing and holds it, 29.0 mm. The force follows, type status
> status
  type      arms
  state     ready, holds a part
  opening   26.2 mm, tips 1.6 mm further out than closed
  force     about 40 N on each finger, from the motor current
  heat      64 % used, may stand for ever up to 58 mm
  can grip  with about 87 N at this opening
  last stop touched a part while closing and holds it
  fault     0, no fault
  motor     id 1, -0.24 A, driver 35 C, a message every 2.0 ms
  supply    24.0 V, about 0.13 A (calculated), brake 0.00 A
  homing    friction 0.156 N m, springs 1.00 x drawing, pads meet at -0.32 mm
```

The part is 30 mm wide and reads 26, because the simulated fingers bend by 2 mm each at 40 N.

## 3. Text commands

Over USB, one command per line.

| Command | What it does |
|---|---|
| `help` | list of commands |
| `version` | firmware, last start and its reason, longest control cycle, free stack, bus errors |
| `status` | state, opening, force, heat, fault and its reason, motor, supply, brake, homing |
| `listen` | what the motor says, twice a second. Sends nothing |
| `motor setup` | switches the fine angle of a new motor on. Asks twice, writes to the flash of the motor |
| `type` | shows which gripper this is. Only homing can set it |
| `trial rail`, `trial link` | first run of a new hand **without springs**: closes, then opens, very gently. Says if something stops it |
| `silent <ms>` | a test: no command to the motor for 200 to 3000 ms, then it says if the motor went on, held or let go. During a trial it does not ask, and starts when the hand opens. Else it asks first, then closes with 50 mm/s and 30 N. The hand must stand open, 80 mm or more, and hold nothing. A robot cannot start it, and a new command of the robot ends it |
| `flash` | before an upload to an ESP32-S3: the board restarts and waits for new firmware. Only after `off`, with a hand that is closed and empty, or parked. Without a homing it asks you. Any other command within 0.3 s stops it. See [part 1](#1-flash-it) |
| `home rail`, `home link` | learns both ends. **The fingers move** |
| `on` | activates, does not move the fingers. Waits until they have stood still for 0.1 s |
| `off` | no push, only a brake, clears faults. The springs close open fingers with 8 to 25 mm/s. A parked OLGA Link stays open |
| `goto <mm> [mm/s] [N]` | moves to an opening, 0 to 140. Without the other numbers 30 mm/s and 30 N. OLGA Link parks at 140 |
| `grip <N> [mm/s] [mm]` | closes until something stops the fingers. Last number: width of the part, if known |
| `stop` | stops. A grip stays a grip, a homing is canceled |
| `log <ms>` | a CSV line every so many ms, 0 = off |
| `set`, `set <name> <value>` | shows or changes `id`, `silence`, `current`, `scale`. Only after `off` |

Speeds are for each finger. The same port also takes Modbus requests with id 9, so the PC program works without a change of mode.

After a text command nobody has to keep talking. As soon as a robot or program sends Modbus, the 1.25 s rule counts again.

## 4. Button and light

| Button | |
|---|---|
| short | opens or closes with 50 mm/s and 30 N. Stops if it moves. Cancels a homing |
| 1.5 s | activates. It never homes |

| Light | |
|---|---|
| slow blinking | not active |
| fast blinking | moving |
| on | ready |
| on with two short gaps | holds a part |
| three flashes, pause | fault or too hot, type `status` |

## 5. Faults and what to do

A fault stays until somebody clears it: remove the cause, then `off` and `on` (robot: write 0, then 256 to register 1000). `status` names the reason in words.

| `status` says | What to do |
|---|---|
| 5, 7: not active yet, or a command says `error: not now` | wait, or type `on` |
| 8: too hot | let it cool. Opening still works |
| 9: no message for too long | the robot stopped talking. The next command goes on |
| 10: 24 V too low | supply, fuse, plug. Current limit of the supply too low? |
| 12 or 13, no messages from the motor | after power on the board waits 3 s for it. Plug of the motor (24 V and data together), its two CAN wires, 500 Hz feedback in the PC tool. After the command `silent` this fault is right |
| 12, motor started again | its supply dropped for a moment, or its angle jumped. The board brakes. Check the plugs, then `off` and `on` |
| 12, the motor does not go where it is told | the shaft was turned by hand by more than a turn, or it is another motor type. 24 V off and on |
| **12, THE BRAKE ON THE BOARD IS BROKEN** | **24 V off at once**, a resistor on the board gets very hot. Support the part. Change the brake transistor Q1 |
| 12 or 13, travel or springs do not fit | wrong type: home again as the other one, with empty fingers |
| 13, home it first | `home rail` or `home link` |
| 13, pads do not meet | take the part out, check the pads. In the first homing also the direction of the motor, part 2, B5 |
| 13, motor reports too seldom | 500 Hz in the PC tool |
| 14: too much current or stall | something is blocked |
| no fault, `a strong grip gets weaker` | the motor is warm. Grip with 60 N or less for long times. Let OLGA Rail wait at 90 mm or less, OLGA Link fully open |
| no fault, `less force than asked` | more is not allowed at this opening, or the motor is warm. `can grip` shows how much is possible |
| `flash held a damaged record` | standard settings are in use. Look at `set`, home again |
| `version`: started by CRASH or WATCHDOG | a mistake in the firmware. Write down what you did and report it |

| What happens | Simulated |
|---|---|
| 24 V cut while it holds 70 N on a 60 mm part | the springs keep about 32 N on each finger |
| 24 V cut with open fingers | they close by themselves, slowed down by the brake on the board. Cable pulled: <!--=rail.shut_time_s-->1.22<!--/--> s from 140 mm, a finger ends with <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s (Rail), or <!--=link.shut_time_s-->0.73<!--/--> s from 130 mm, <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s (Link). Supply switched off with the plug in: <!--=rail.shut_off_s-->0.82<!--/--> and <!--=link.shut_off_s-->0.49<!--/--> s. Calculated for test T06. **A parked OLGA Link stays open** |
| Motor fault or broken CAN cable with open fingers, 24 V still on | the brake works only above the 24 V. Without any motor force the hand snaps shut in <!--=rail.snap_time_s-->0.26<!--/--> s, <!--=rail.snap_speed_mm_s-->277<!--/--> mm/s for each finger (Rail) or <!--=link.snap_time_s-->0.18<!--/--> s, <!--=link.snap_speed_mm_s-->348<!--/--> mm/s (Link). Keep hands away |
| 100 N asked on a 60 mm part | at first 98 N (Rail) or 95 N (Link) on each finger. A warning after about 1 minute (Rail) or 3.5 minutes (Link), from a warm start. Then slowly less, down to 88 N (Rail) or 82 N (Link) |
| 24 V back | nothing moves, nothing is sent to the motor |
| Motor starts later than the board | `on` waits for it, up to 3 s after power on |
| CAN cable cut at 50 mm/s | stops after about 2 mm, if the motor lets go of its last command within 1 s |
| Link gripper homed as rail, or the other way round | noticed, also with a part between the fingers |

## 6. What it never does

- **Nothing moves after power on, a reset, a brown-out, a crash, flashing or a hanging program.** The board then sends the motor no command at all. What moves are the springs: open fingers close, unless OLGA Link is parked.
- It never homes by itself, not even when it is not homed.
- It never closes or lets go because the motor is warm. It only gets weaker, slowly, and says so.
- It never pushes when it should only brake, also when the CAN cable breaks in that moment.
- It never repeats an old CAN frame. After a broken bus only new commands go out.
- It never uses a damaged record from its flash.

**USB:** on an **ESP32-S3** no program on the PC can restart the board, that is switched off, see [part 1](#1-flash-it). It is compiled, not tried yet. Only a program that switches DTR on gets answers there. Ours and most terminal programs do. For a moment right after power on the switch is not set yet.

On an **ESP32-C3** opening or closing the port can restart it, and nothing in the chip can stop that. Uploads do it on purpose (PlatformIO, Arduino IDE, esptool). Any terminal program can do it by accident, when it sets RTS on and DTR off. What does not:

- `cobot-gripper` and the Python package: on Windows they keep both lines off, on Linux and macOS both on. When they close the port, RTS goes off first.
- the Serial Monitor of this project with `env:xiao_esp32c3` picked, on Windows. In a terminal that is `pio device monitor -e xiao_esp32c3`. On Linux and macOS delete the two lines `monitor_dtr` and `monitor_rts` of the C3 in `platformio.ini`.
- an adapter from USB to RS485. It is the better way for every C3 that holds something.

**What a restart does,** on both boards, also by the button R or a loose plug: the motor hears nothing any more and the springs take over. **Open fingers snap shut**, with <!--=rail.snap_speed_mm_s-->277<!--/--> mm/s for each finger of OLGA Rail and <!--=link.snap_speed_mm_s-->348<!--/--> mm/s of OLGA Link (calculated). A part has only the springs. Only a parked OLGA Link stays open. So plug USB in or out, and open a port on a C3, only with a hand that is closed or parked and holds nothing.

**Updates over the air** do not exist: Wi-Fi and Bluetooth are off. New firmware comes only over USB.

**Long uptime:** the internal clock starts again at 0 after 49.7 days. Tested in the simulation while homing, moving, and with a silent motor.

## 7. Board and pins

All in [src/board.h](src/board.h), the same as on the [board page](../../electrical/olga_board/README.md).

| Pin | Use | While the chip starts | On the board |
|---|---|---|---|
| D0 | current through the brake, 1 V for 1 A | input | 10 k to GND |
| D1 | 24 V of the robot, divided by 11 | input | in front of the diode, so it drops at once |
| D2 | RS485 send | floats | 10 k to GND, so it stays off the bus |
| D6 | RS485 out | the ESP32 prints its start text here | D2 low keeps it off the bus |
| D7 | RS485 in | input | |
| D8 | CAN out | floats | the CAN chip pulls it up, so the CAN bus stays quiet |
| D9 | button to GND, LED with 1 k to 3.3 V | input | ESP32-C3: pressed at power on = waits for new firmware |
| D10 | CAN in | input | |
| D3, D4, D5 | not used, never driven | input | D4 and D5 are for the sensor plug, 4.7 k to 3.3 V |

**Brake.** A transistor on the board takes the energy that the springs push back. It works without this firmware and without power. The firmware only watches its current:

- With the 24 V on, more than 2 A for 5 ms or a small current that does not end means that the transistor is broken. That is a fault at once, and bit 6 of register 2007 asks the robot to switch the tool power off.
- Without the 24 V a current is right: open fingers are closing.
- The firmware closes so slowly that the brake has almost nothing to do (1.37 s for the whole stroke of OLGA Rail, 1.10 s of OLGA Link). After all three stages of T06 you may set `BRAKE_WATTS` to 1. Then it takes about 1.0 and 0.85 s. Not more: the transistor has no heat sink.

**Two tasks.** The control task runs every millisecond and never waits for Modbus, USB or flash. If one of the tasks hangs for 2 s, the watchdog restarts the board. While the flash is written, both stop for some 10 ms. So it is only written when the gripper is off or stands still after a homing.

| | ESP32-S3 | ESP32-C3 |
|---|---|---|
| Flash | 449 of 3342 kB | 393 of 1311 kB |
| RAM | 65 of 328 kB | 24 of 328 kB |
| A PC program can restart it over USB | no, switched off. Upload with `flash` | yes |
| Longest control cycle | not measured. It calculates float in hardware | about 0.32 ms of 1 ms, counted in an emulator, without the voltage readings, CAN driver and flash waits |

The C3 works on paper, the **S3 has much more room**. `version` shows the real longest cycle. On a C3 it must stay below 800 us.

## 8. Change the gripper, the board or the code

| Folder | |
|---|---|
| `src/` | what touches the chip: pins, CAN, USB, flash, the two tasks |
| `lib/ak45_can` | CAN frames of the motor |
| `lib/grip_control` | motion, contact, force, heat, homing. `gripper_tables.h` is made from the motion files of the CAD |
| `lib/gripper_app` | registers, Modbus, text commands, stored data, button |
| `test/`, `study/` | tests and simulation, on a PC |

```
python tools/make_grippers.py      # after every change of the mechanics: curves, springs, limits and heat of BOTH grippers
python tools/run_tests.py          # 149 tests, 5 to 20 min. Needs g++, clang++ or "pip install ziglang"
pio run                            # builds for both boards
```

Set `PLATFORMIO_OFFLINE=1` before `pio run` if the tools are installed already. Else PlatformIO may first update its own Python packages. If that fails half way, `pio` does not start any more.

`make_grippers.py` reads `mechanical/rail/motion.json` and `mechanical/link/motion.json`, which the CAD writes. The format is described in `mechanical/design/MOTION_JSON.md`. It refuses numbers that cannot work, and `--check` says if something is out of date. No number of the mechanics is typed by hand. After new numbers the gripper asks for a new homing.

`gripper_registers.h` is a copy. Change `software/registers/registers.json` and run its `gen.py`.
