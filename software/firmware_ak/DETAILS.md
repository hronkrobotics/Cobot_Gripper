# Firmware, details

You do not need this page to use a hand. [Back to the firmware](README.md)

All values are calculated or simulated, nothing ran on a real board yet.

- [When something fails](#when-something-fails)
- [What it never does](#what-it-never-does)
- [A new board or a new motor in a finished hand](#a-new-board-or-a-new-motor-in-a-finished-hand)
- [USB and uploads](#usb-and-uploads)
- [Board and pins](#board-and-pins)
- [Change the gripper, the board or the code](#change-the-gripper-the-board-or-the-code)

## When something fails

| What happens | Simulated |
|---|---|
| 24 V cut while it holds 70 N on a 60 mm part | the springs keep about 32 N on each finger, those of OLGA Iris about 12 N |
| 24 V cut with open fingers | they close by themselves, slowed down by the brake on the board. Cable pulled: <!--=rail.shut_time_s-->1.22<!--/--> s from 140 mm, a finger ends with <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s (Rail), or <!--=link.shut_time_s-->0.73<!--/--> s from 130 mm, <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s (Link). Supply switched off with the plug in: <!--=rail.shut_off_s-->0.82<!--/--> and <!--=link.shut_off_s-->0.49<!--/--> s. Calculated for test T06. OLGA Iris: <!--=iris.shut_time_s-->1.13<!--/--> s from 150 mm, a finger ends with <!--=iris.shut_speed_low_mm_s-->62<!--/--> to <!--=iris.shut_speed_high_mm_s-->92<!--/--> mm/s, and <!--=iris.shut_off_s-->0.75<!--/--> s with the plug in. **A parked OLGA Link stays open** |
| Motor fault or broken CAN cable with open fingers, 24 V still on | the brake works only above the 24 V. Without any motor force the hand snaps shut in <!--=rail.snap_time_s-->0.26<!--/--> s, <!--=rail.snap_speed_mm_s-->277<!--/--> mm/s for each finger (Rail) or <!--=link.snap_time_s-->0.18<!--/--> s, <!--=link.snap_speed_mm_s-->348<!--/--> mm/s (Link). OLGA Iris: <!--=iris.snap_time_s-->0.24<!--/--> s from 150 mm, <!--=iris.snap_speed_mm_s-->439<!--/--> mm/s, and its printed teeth can break (calculated). Keep hands away |
| 100 N asked on a 60 mm part | at first 98 N (Rail) or 95 N (Link) on each finger. A warning after 1.3 minutes (Rail) or 3.3 minutes (Link), from a warm start. Then slowly less, down to 88 N (Rail) or 82 N (Link). OLGA Iris gives about 27 N and keeps them |
| 24 V back | nothing moves, nothing is sent to the motor |
| Motor starts later than the board | `on` waits for it, up to 3 s after power on |
| CAN cable cut at 50 mm/s | stops after about 2 mm, if the motor lets go of its last command within 1 s |
| A hand homed as another one | noticed: the homing ends with a fault, also with a part between the fingers |
| The board has learned the wrong direction of its motor | the homing notices it after at most 2.5 s and brakes. Until then it may press the closed fingers together with up to 1.0 N m (Rail), 1.4 N m (Link) or 0.8 N m (Iris). The trial without springs cannot notice it: the hand opens first and closes then |

## What it never does

- **Nothing moves after power on, a reset, a brown-out, a crash, flashing or a hanging program.** The board then sends the motor no command at all. What moves are the springs: open fingers close, unless OLGA Link is parked.
- It never homes by itself, not even when it is not homed.
- It never closes or lets go because the motor is warm. It only gets weaker, slowly, and says so.
- It never pushes when it should only brake, also when the CAN cable breaks in that moment.
- It never repeats an old CAN frame. After a broken bus only new commands go out.
- It never uses a damaged record from its flash.
- It never moves a hand before it knows which way the motor turns.

**Updates over the air** do not exist: Wi-Fi and Bluetooth are off. New firmware comes only over USB.

**Long uptime:** the internal clock starts again at 0 after 49.7 days. Tested in the simulation while homing, moving, and with a silent motor.

## A new board or a new motor in a finished hand

A new board knows nothing, and a new motor may count the other way round. The same is true after somebody has changed the direction in the PC tool of the motor. So the board has to learn the direction again.

In a finished hand nobody can reach the metal disc of the motor. There the springs turn it while they close the fingers, and the board knows which way each hand turns it. You need a piece of wood, 50 to 80 mm wide and at least 300 mm long.

1. 24 V off. Pull the fingers apart by hand and put the wood between them. It must stick out so far that you can pull it out with your hands away from the fingers. OLGA Link that is parked: put the wood in, then push the fingers with another piece of wood until they leave the parking place and close onto it.
2. 24 V on. Type `off`, then `direction rail`, `direction link` or `direction iris`. The motor now only brakes.
3. Pull the wood out by its far end. The springs close the fingers in 2 to 9 s, with at most 130 mm/s for each finger (simulated). The board answers a second later with `ok, stored`.
4. Do it once more. The answer must be `ok, the same as before`.
5. Type `home rail`, `home link` or `home iris`.

Without the command in step 2 nothing brakes, and the fingers snap shut with 280 to 430 mm/s (simulated). If you name the wrong hand, the board learns the wrong direction. Then the homing stops with a fault, see [When something fails](#when-something-fails).

## USB and uploads

Build for the ESP32-C3 with `xiao_esp32c3` instead of `xiao_esp32s3`, also for the monitor: the two boards need different settings.

### The second upload, and every later one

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

### Can a program on the PC restart the board?

On an **ESP32-S3** no program on the PC can restart the board, that is switched off, see above. It is compiled, not tried yet. Only a program that switches DTR on gets answers there. Ours and most terminal programs do. For a moment right after power on the switch is not set yet.

On an **ESP32-C3** opening or closing the port can restart it, and nothing in the chip can stop that. Uploads do it on purpose (PlatformIO, Arduino IDE, esptool). Any terminal program can do it by accident, when it sets RTS on and DTR off. What does not:

- `cobot-gripper` and the Python package: on Windows they keep both lines off, on Linux and macOS both on. When they close the port, RTS goes off first.
- the Serial Monitor of this project with `env:xiao_esp32c3` picked, on Windows. In a terminal that is `pio device monitor -e xiao_esp32c3`. On Linux and macOS delete the two lines `monitor_dtr` and `monitor_rts` of the C3 in `platformio.ini`.
- an adapter from USB to RS485. It is the better way for every C3 that holds something.

**What a restart does,** on both boards, also by the button R or a loose plug: the motor hears nothing any more and the springs take over. **Open fingers snap shut**, with <!--=rail.snap_speed_mm_s-->277<!--/--> mm/s for each finger of OLGA Rail and <!--=link.snap_speed_mm_s-->348<!--/--> mm/s of OLGA Link (calculated). OLGA Iris is the fastest with <!--=iris.snap_speed_mm_s-->439<!--/--> mm/s from 150 mm. A part has only the springs. Only a parked OLGA Link stays open. So plug USB in or out, and open a port on a C3, only with a hand that is closed or parked and holds nothing.

## Board and pins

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
- The firmware closes so slowly that the brake has almost nothing to do (1.38 s for the whole stroke of OLGA Rail, 1.09 s of OLGA Link). After all three stages of T06 you may set `BRAKE_WATTS` to 1. Then it takes 1.08 and 0.92 s (simulated). Not more: the transistor has no heat sink.

**Two tasks.** The control task runs every millisecond and never waits for Modbus, USB or flash. If one of the tasks hangs for 2 s, the watchdog restarts the board. While the flash is written, both stop for some 10 ms. So it is only written when the gripper is off or stands still after a homing.

| | ESP32-S3 | ESP32-C3 |
|---|---|---|
| Flash | 455 of 3342 kB | 400 of 1311 kB |
| RAM | 65 of 328 kB | 24 of 328 kB |
| A PC program can restart it over USB | no, switched off. Upload with `flash` | yes |
| Longest control cycle | not measured. It calculates float in hardware | about 0.32 ms of 1 ms, counted in an emulator, without the voltage readings, CAN driver and flash waits |

The C3 works on paper, the **S3 has much more room**. `version` shows the real longest cycle. On a C3 it must stay below 800 us.

## Change the gripper, the board or the code

| Folder | |
|---|---|
| `src/` | what touches the chip: pins, CAN, USB, flash, the two tasks |
| `lib/ak45_can` | CAN frames of the motor |
| `lib/grip_control` | motion, contact, force, heat, homing. `gripper_tables.h` is made from the motion files of the CAD |
| `lib/gripper_app` | registers, Modbus, text commands, stored data, button |
| `test/`, `study/` | tests and simulation, on a PC |

```
python tools/make_grippers.py      # after every change of the mechanics: curves, springs, limits and heat of ALL grippers
python tools/run_tests.py          # all tests, 2 to 20 min. Needs g++, clang++ or "pip install ziglang"
pio run                            # builds for both boards
```

Set `PLATFORMIO_OFFLINE=1` before `pio run` if the tools are installed already. Else PlatformIO may first update its own Python packages. If that fails half way, `pio` does not start any more.

`make_grippers.py` reads the three files `mechanical/<hand>/motion.json`, which the CAD writes. The format is described in [`mechanical/MOTION_JSON.md`](../../mechanical/MOTION_JSON.md). It refuses numbers that cannot work, and `--check` says if something is out of date. No number of the mechanics is typed by hand. After new numbers the gripper asks for a new homing.

`gripper_registers.h` is a copy. Change `software/registers/registers.json` and run its `gen.py`.
