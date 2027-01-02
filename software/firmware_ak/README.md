# Firmware

The program on the [OLGA board](../../electrical/olga_board/README.md). It is the same for OLGA Link, OLGA Rail and OLGA Iris.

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

**Only for a new hand.** Is it homed already? Skip this part. The build guides of [OLGA Link](../../mechanical/link/BUILD.md), [OLGA Rail](../../mechanical/rail/BUILD.md) and [OLGA Iris](../../mechanical/iris/BUILD.md) send you to each part at the step where you need it. The order counts.

> [!WARNING]
> Bench supply with a current limit, clear table, one hand on the power switch, the other one away from the fingers. Plugs go in and out only with the 24 V off, after 10 seconds, except where a test says otherwise. Use the USB cable with its 5 V wire cut.

- **After every power on** type `on` first, else `goto` and `grip` answer `not now`. In A to D you do not need it.
- With the cut cable the USB port is gone while the 24 V are off. Open the Serial Monitor again each time, with the hand closed or parked.

### A. Motor settings

Link step 3, Rail step 4, Iris step 2. Sheet: [T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone).

Once for each motor, with its setup adapter (RUBIK LINK) and the maker's Windows program, CubeMarsTool. You find it on the [page of the motor](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) under "Downloads", with its manual: V4 for a motor with CAN FD, the only one on sale now, V3 for an older one with CAN.

![Motor settings: bench supply to the red and black wire of the motor cable, serial cable to the RUBIK LINK, USB to a Windows PC. Nothing else is connected](../../docs/img/motor_setup.jpg)

1. Part A of T02 has shown you which big contact of the motor is plus. On the power cable from the box of the motor this should be the red wire. If it is the black one, trust your meter and ask the maker.
2. Supply off. Clip plus to the red wire and minus to the black one, 24 V, limit 1 A. Put tape round the bare ends of the white and the blue wire.
3. Serial cable from the same box: the small plug into the white 3 pin socket of the motor, the wide plug into the RUBIK LINK. Its switch stays at 3.3 V. Then USB into the PC.
4. 24 V on. In the program: Refresh, 921600, your COM port, Connect.
5. CONFIGURATION, Basic: press **Read** in the lower box. Set CAN Mode to periodic feedback, CAN Bitrate to 1 Mbps, CAN Fdb Rate to 500 Hz and Timeout to 100 ms. Press **Write**. Any CAN ID is fine.
6. CONFIGURATION, Advanced: press **Read**, then Save to file, so that you can go back. Change only these lines, then press **Write**:

| Line (Min and Max) | Link and Rail | Iris |
|---|---|---|
| Phase Current Limit | -2.3 and 2.3 A | -1.4 and 1.4 A |
| Bus Current Limit | -1.5 and 1.5 A | -1.5 and 1.5 A |
| Motor ERPM limit | leave it | -8400 and 8400 |

7. Switch the 24 V off and on, connect again and **Read** both pages. They must show your values.

**Always Read before you Write,** else other values of the motor can get wrong (a warning of the maker). Leave the two Identification buttons alone.

These limits protect the gears and the cam if the firmware is wrong. 2.3 A are about 2.6 N m (calculated), and the parts are drawn for 2.43 N m. OLGA Iris gets 1.4 A, about 1.6 N m, and 60 rpm at the disc (8400 electrical turns), because more could break its printed teeth at the end of the way.

### B. Listen, and teach the direction

Link step 3, Rail step 6, Iris step 4. Sheet: [T05](../../dev/tests/protocols/1_before_power.md).

No fingers mounted, 24 V limited to 0.5 A. Board and motor lead have passed steps 1 to 6 on the [board page](../../electrical/olga_board/README.md#first-power-on-step-by-step), and the jumper JP3 is set as described there. **Plus and minus swapped at the motor kills it.**

1. Switch the 24 V on. Nothing may move. The light blinks slowly.
2. Type `status`. The supply must read about 24 V and the brake 0.00 A. If the brake shows a current now, switch the 24 V off at once: its transistor is broken.
3. Type `listen`. It sends nothing. It must show about 500 messages/s. Turn the shaft by hand: the angle must follow. No messages? 24 V off, then swap wires 1 and 2 in the 6 pin board plug: press the small tongue of each contact with a needle and pull it out.
4. If it says `coarse`, type `motor setup` and answer `yes` twice. This writes one setting to the flash of the motor. `listen` must say `fine` now, and still after the 24 V were off.
5. Type `direction`. Then turn the metal disc of the motor **clockwise** by hand, about a quarter turn, as you look at its face, and let go. It is the same turn for all three hands. A second later the board says what it has learned. `grows` and `falls` are both right, because nobody knows yet which way a real motor counts:

```
> direction
Turn the metal disc of the motor CLOCKWISE by hand, about a quarter turn, as you look at its face. You have 30 s
ok, stored: clockwise, the angle of this motor grows. Once for each motor is enough
```

6. Do it once more, to be sure. The answer must be `ok, the same as before`. If it is another one, one of the turns went the wrong way: do it again. The board keeps the direction when the power is off. Without it, it refuses `trial` and `home`.

### C. First run without springs

Link step 11 with the printed trial cam and step 12 with the metal one, Rail step 6, Iris step 7. 24 V limited to 1 A.

1. The springs are **not** in yet. With the 24 V off, move the hand by hand to about half open. Then nothing and no hand is between the jaws or arms. 24 V on.
2. Type `trial rail`, `trial link` or `trial iris`. The hand **closes first, then it opens**, slowly, and pushes with at most 0.3 N m. It takes 7 to 13 s (simulated). `off` stops it. **If it opens first,** the board has learned the wrong direction: type `off` and do B5 again. The answer cannot tell you, it says `good` also then.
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

### D. First brake test, no power

Link step 13 with one spring, Rail step 7 with the two thin ones: [T06, stage 1](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power). OLGA Iris has three springs of one kind, all go in together: [step 8e of its guide](../../mechanical/iris/BUILD.md#8e-first-brake-test-no-power).

The hand must creep shut five times, never snap. Go on only when that is right. **Do not home with weak springs:** it fails, because homing measures the springs and needs at least 0.6 of the force in the drawing (simulated).

### E. All springs in, home

Step 13, Iris step 11. 24 V limited to 1 A. Sheet: [T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A.

1. **24 V off.** Put the other springs in as the build guide says. Take everything out from between the fingers. The motor counts its turns only while it has power, so switching off makes it forget turns you made by hand.
2. Type `home rail`, `home link` or `home iris`. The fingers close gently, open slowly to the stop, close until the pads meet, and open again: OLGA Link fully, where it parks, OLGA Rail to about 90 mm, OLGA Iris to 100 mm. OLGA Iris then closes to 12 mm and waits there, because an empty OLGA Iris should not stand wide open. It takes 13 to 20 s. Any wrong move: type `stop` or switch the power off. If the board has the wrong direction, it presses the closed fingers together for up to 2 s, with at most 1.5 N m, and stops with the fault `the hand did not open` (simulated).
3. Type `status`. `springs` should be 0.7 to 1.3 x the drawing, on OLGA Iris 0.8 to 1.2, and `pads meet at` between -3 and 1 mm. If not, something rubs, or a spring or a pad is wrong.
4. Type `goto 0 10 20`. The pads must just touch, and the opening must read about 0, on OLGA Iris 2 to 3. Soft pads may read up to 3 mm below 0.
5. Slow moves: `goto 100 20`, then `goto 20 20`.
6. OLGA Link: `goto 100 20`, put the foam between the fingers with pliers, `goto 140`, wait 3 s, then `status`. It must say `parked`. Switch the 24 V off: the fingers must stay open.

### F. Power cut with all springs

[T06, stages 2 and 3](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power): first the robot cable comes off the supply, then the supply is switched off. Foam between the fingers in the first try of each stage. Start at 140 mm with Rail and at 130 mm with Link, which would park at 140. Iris starts at 40 mm, and only if it creeps shut from there at 80, then at 150.

### G. Move and grip

Sheet: T07, parts B and C. 24 V limited to 1.5 A. Take the foam out, 24 V on, `on`.

1. Faster: `goto 20 60`, `goto 140 125`. OLGA Iris stays slower than you ask when it is wide open: its firmware never turns the motor faster than 48 rpm.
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
  direction clockwise, the angle of the motor grows
  state     ready, holds a part
  opening   26.0 mm, tips 1.6 mm further out than closed
  force     about 40 N on each finger, from the motor current
  heat      64 % used, may stand for ever up to 58 mm
  can grip  with about 87 N at this opening
  last stop touched a part while closing and holds it
  fault     0, no fault
  motor     id 1, -0.23 A, driver 35 C, a message every 2.0 ms
  supply    24.0 V, about 0.13 A (calculated), brake 0.00 A
  homing    friction 0.156 N m, springs 1.00 x drawing, pads meet at -0.15 mm, position range 12.56 rad
```

The part is 30 mm wide and reads 26, because the simulated fingers bend by 2 mm each at 40 N. The current of the motor is minus when it closes the hand and plus when it opens it.

## 3. Text commands

Over USB, one command per line.

| Command | What it does |
|---|---|
| `help` | list of commands |
| `version` | firmware, last start and its reason, longest control cycle, free stack, bus errors |
| `status` | state, opening, force, heat, fault and its reason, motor, supply, brake, homing |
| `listen` | what the motor says, twice a second. Sends nothing |
| `motor setup` | switches the fine angle of a new motor on. Asks twice, writes to the flash of the motor |
| `direction` | teaches the board which way its motor counts: you turn the metal disc of the motor clockwise by hand. Once for each motor, only after `off`. Another direction than before erases the homing |
| `direction rail`, `direction link`, `direction iris` | the same for a finished hand with a new board or a new motor, where you cannot reach the disc. Its springs turn the motor, [step by step](DETAILS.md#a-new-board-or-a-new-motor-in-a-finished-hand) |
| `type` | shows which gripper this is. Only homing can set it |
| `trial rail`, `trial link`, `trial iris` | first run of a new hand **without springs**: closes, then opens, very gently. Says if something stops it |
| `silent <ms>` | a test: no command to the motor for 200 to 3000 ms, then it says if the motor went on, held or let go. During a trial it does not ask, and starts when the hand opens. Else it asks first, then closes with 50 mm/s and 30 N. The hand must stand open, 80 mm or more, and hold nothing. A robot cannot start it, and a new command of the robot ends it |
| `flash` | before an upload to an ESP32-S3: the board restarts and waits for new firmware. Only after `off`, with a hand that is closed and empty, or parked. Without a homing it asks you. Any other command within 0.3 s stops it. See [Flash it](#1-flash-it) |
| `home rail`, `home link`, `home iris` | learns both ends. **The fingers move** |
| `on` | activates, does not move the fingers. Waits until they have stood still for 0.1 s |
| `off` | no push, only a brake, clears faults. The springs close open fingers with 8 to 25 mm/s. A parked OLGA Link stays open |
| `goto <mm> [mm/s] [N]` | moves to an opening, 0 to 140, on OLGA Iris 0 to 150. Without the other numbers 30 mm/s and 30 N. OLGA Link parks at 140 |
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
| 12 or 13, no messages from the motor | after power on the board waits 3 s for it. Plug of the motor (24 V and data together), its two CAN wires (swap them once), 500 Hz feedback in the PC tool. After the command `silent` this fault is right |
| 12, motor started again | its supply dropped for a moment, or its angle jumped. The board brakes. Check the plugs, then `off` and `on` |
| 12 or 13, the motor does not go where it is told | the shaft was turned by hand by more than a turn, or it is another motor type. 24 V off and on. If it comes back, do test T04 |
| **12, THE BRAKE ON THE BOARD IS BROKEN** | **24 V off at once**, a resistor on the board gets very hot. Support the part. Change the brake transistor Q1 |
| 12 or 13, travel or springs do not fit | wrong type: home it again as the hand that it is, with empty fingers. Else a spring is missing, or test T04 finds why |
| 13, home it first | `home rail`, `home link` or `home iris` |
| 13, it does not know which way its motor turns | type `direction`, see part 2, B5 |
| 13, the hand did not open, or it moved the wrong way | take everything out from between the fingers and look if the gears turn easily. Is it the hand that you named? Else do part 2, B5 again, then home it |
| 13, pads do not meet | take the part out, check the pads. Is it the hand that you named? If all that is right, do [test T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) |
| 13, motor reports too seldom | 500 Hz in the PC tool |
| 14: too much current or stall | something is blocked |
| no fault, `a strong grip gets weaker` | the motor is warm. For long times hold with [the force for hours](../registers/README.md#holding-for-a-long-time) or less. Let OLGA Rail wait at 90 mm or less, OLGA Link fully open, OLGA Iris nearly closed |
| no fault, `less force than asked` | more is not allowed at this opening, or the motor is warm. `can grip` shows how much is possible |
| `flash held a damaged record` | standard settings are in use. Look at `set`, home again |
| `version`: started by CRASH or WATCHDOG | a mistake in the firmware. Write down what you did and report it |

What the hand does when the power, the motor or a cable fails: [table](DETAILS.md#when-something-fails).
