# Firmware

The program on the [OLGA board](../../electrical/olga_board/README.md). It is the same for OLGA Link and OLGA Rail.

> **Ready for the first prototype.** It compiles and passes its tests against a simulated hand. It has not run on a real board or moved a real motor yet. All forces, times and speeds here are calculated or simulated. Not a safety device.

- [1. Flash it](#1-flash-it)
- [2. First start](#2-first-start-step-by-step), only for the builder of a new hand
- Commands and faults: [3. Text commands](#3-text-commands), [4. Button and light](#4-button-and-light), [5. Faults](#5-faults-and-what-to-do)
- [DETAILS.md](DETAILS.md): USB, pins, how to change the code. [CONTROL.md](CONTROL.md): how the motor control works

## 1. Flash it

**24 V off, no part in the hand, hand closed.** While new firmware is loaded, nobody controls the motor.

1. Install [VS Code](https://code.visualstudio.com) and [Git](https://git-scm.com), then the extension `pioarduino IDE`.
2. File > Open Folder, pick `software/firmware_ak`. The first time it downloads 1 to 4 GB of tools.
3. Plug the XIAO in with a normal USB-C data cable.
4. In the bar at the bottom pick `env:xiao_esp32s3`, then click the arrow (Upload).
5. Click the plug (Serial Monitor), type `version` and press Enter. The board answers with its firmware.

The same in a terminal. On Windows use PowerShell, not Git Bash:

    cd software/firmware_ak
    pio run -e xiao_esp32s3 -t upload
    pio device monitor -e xiao_esp32s3

**Our firmware is on it already?** Then a second upload needs one more command:

1. Type `flash` in the Serial Monitor. The board answers `ok` and restarts.
2. Close the Serial Monitor and wait 5 s. The board now has another COM port.
3. Upload. If the new firmware does not start by itself, press the button R on the XIAO.

**Nothing works?** Hold the small button B on the XIAO, press R once, let B go, then upload. This also works with a broken firmware.

Homing and settings survive an update. If the update brings new gripper numbers, the hand asks for a new homing. The ESP32-C3, the reasons and all special cases: [USB and uploads](DETAILS.md#usb-and-uploads).

> [!WARNING]
> **Never 24 V together with a normal USB cable.** It can damage the board. When the 24 V are on, use a USB cable with its 5 V wire cut, or a USB to RS485 adapter.

## 2. First start, step by step

**Only for a new hand.** Is it homed already? Skip this part. Parts A to C also come in the build guides of [OLGA Link](../../mechanical/link/BUILD.md) and [OLGA Rail](../../mechanical/rail/BUILD.md), at the step where you need them.

> [!WARNING]
> Bench supply with a current limit, clear table, one hand on the power switch, the other one away from the fingers. Plugs go in and out only with the 24 V off, after 10 seconds, except where a test says otherwise. Use the USB cable with its 5 V wire cut.

- **After every power on** type `on` first, else `goto` and `grip` answer `not now`. In A to D you do not need it.
- With the cut cable the USB port is gone while the 24 V are off. Open the Serial Monitor again each time, with the hand closed or parked.

**The order counts:**

| | What | Build step | Test |
|---|---|---|---|
| A | set up the motor | Link: 3, "Motor, motor plate, motor plug". Rail: 4, "Motor unit" | [T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone) |
| B | only listen | as soon as the lead is on the motor (Rail: in step 6, before the hand is put together again. Link: in step 3, before the hand is built around the motor) | [T05](../../dev/tests/protocols/1_before_power.md) |
| C | first run **without springs** | Rail: 6, "Trial without springs". Link: 11, "Rear door, USB flap, trial run", with the trial cam, and once more in step 12 with the metal one | |
| D | **weak springs, no power at all** | Rail: 7, "Springs". Link: spring in at 12, "Metal cam, first spring", test in 13, "First tests on the bench" | [T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), stage 1 |
| E | all springs, homing, first moves | 13, "First tests on the bench" | [T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A |
| F | power cut with all springs | 13 | T06, stages 2 and 3 |
| G | grip, silent motor line, robot | 13, then the robot | T07, parts B and C |

**A. Motor, once, with its setup adapter (RUBIK LINK) and the maker's PC tool**
1. **Phase current limit: 2.3 A**, bus current limit: 1.5 A. This is the second limit for the teeth, the cam and its rollers if the firmware is wrong: 2.3 A are about 2.6 N m (calculated), the parts are drawn for 2.43 N m.
2. Periodic feedback: 500 Hz. Timeout: about 100 ms. Any CAN id is fine, the board finds it.
3. Switch the 24 V off and on, and read all four values back.

**B. Only listen, no fingers mounted, 24 V limited to 0.5 A**

First do steps 1 to 6 on the [board page](../../electrical/olga_board/README.md#first-power-on-step-by-step). **Plus and minus swapped at the motor kills it.** Set the jumper JP3 as described there.

1. Switch the 24 V on. Nothing may move. The light blinks slowly.
2. Type `status`. The supply must read about 24 V and the brake 0.00 A. If the brake shows a current now, switch the 24 V off at once: its transistor is broken.
3. Type `listen`. It sends nothing. It must show about 500 messages/s. Turn the shaft by hand: the angle must follow.
4. If it says `coarse`, type `motor setup` and answer `yes` twice. This writes one setting to the flash of the motor. `listen` must say `fine` now, and still after the 24 V were off.
5. Turn the shaft by hand the way that **opens** the fingers. Look at its turning face, where the gear or the cam goes: **clockwise for OLGA Rail, counterclockwise for OLGA Link**. The angle must grow. If it falls, set `opens_with_positive_motor` to false in the `motion.json` of this gripper, and also in its `calc.py`, which writes that file. Run `python software/firmware_ak/tools/make_grippers.py` in the main folder, load the firmware again and repeat this step. **Do not go on before this is right:** with the wrong direction homing pushes the wrong way.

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
| `flash` | before an upload to an ESP32-S3: the board restarts and waits for new firmware. Only after `off`, with a hand that is closed and empty, or parked. Without a homing it asks you. Any other command within 0.3 s stops it. See [Flash it](#1-flash-it) |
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

What the hand does when the power, the motor or a cable fails: [table](DETAILS.md#when-something-fails).
