# Registers: how to talk to the gripper

Every number that a robot, a PC or the firmware needs to talk to the OLGA grippers: OLGA Rail (jaws on rails), OLGA Link (arms) and OLGA Iris (three arms round the middle). It works with any Modbus RTU tool.

The registers are fixed here. Nothing on this page was tried on a real gripper. Forces, speeds and times are calculated or simulated. The force is calculated from the motor current, there is no force sensor. **This is not a safety device, and the fingers can pinch.**

The first registers have the same places and meanings as on a common kind of two-finger gripper, so many drivers that already exist should work.

1. [Connect](#1-connect)
2. [First time: homing](#2-first-time-homing)
3. [Pick something up](#3-pick-something-up)
4. [All registers](#4-all-registers)
5. [Faults](#5-faults)
6. [What happens when](#6-what-happens-when)
7. [Exact rules](#7-exact-rules)
8. [With a driver for another two-finger gripper](#8-with-a-driver-for-another-two-finger-gripper)
9. [In your own code, and how to change a register](#9-in-your-own-code-and-how-to-change-a-register)

## 1. Connect

<!-- serial -->
Modbus RTU, slave id **9**, **115200** baud, 8 data bits, no parity, 1 stop bit.
<!-- /serial -->
On RS485 (robot plug or a USB-RS485 adapter) and on the USB port of the board.

<!-- functions -->
| Function | What it does |
|---|---|
| 03 | read |
| 04 | read, the same registers as 03 |
| 06 | write one register |
| 16 | write several registers |
| 23 | write, then read |
<!-- /functions -->

Register numbers here are the ones that go over the wire. Some tools count from 1 or add 40001: for register 2000 they want 2001 or 42001. Test: read 2015. It must be between 200 and 299.

**Keep reading.** Set your tool to read the status every 0.1 to 0.5 s. When the gripper hears nothing for 1.25 s, it stops.

Messages to try. Numbers are decimal, the last column is for checking your own program:

<!-- examples -->
| What | Function | Register | Values | The bytes on the wire |
|---|---|---|---|---|
| off, clear faults | 16 | 1000 | 0, 0, 0 | `09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30` |
| activate | 16 | 1000 | 256, 0, 0 | `09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1` |
| read the status | 03 | 2000 | 4 registers | `09 03 07 D0 00 04 45 CC` |
| read the whole status | 03 | 2000 | 16 registers | `09 03 07 D0 00 10 45 C3` |
| go to 50 mm, 60 mm/s, 30 N | 16 | 1100 | 500, 60, 300, 0 | `09 10 04 4C 00 04 08 01 F4 00 3C 01 2C 00 00 45 E4` |
| the same for a part that is about 40 mm wide: close on it | 16 | 1100 | 0, 60, 300, 400 | `09 10 04 4C 00 04 08 00 00 00 3C 01 2C 01 90 30 1B` |
| close, full speed and force, in bytes | 16 | 1000 | 2304, 255, 65535 | `09 10 03 E8 00 03 06 09 00 00 FF FF FF 42 29` |
| open, full speed and force, in bytes | 16 | 1000 | 2304, 0, 65535 | `09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19` |
| stop | 16 | 1000 | 256 | `09 10 03 E8 00 01 02 01 00 E4 28` |
| home the rail gripper, **the fingers move** | 16 | 1200 | 4663, 1 | `09 10 04 B0 00 02 04 12 37 00 01 95 0D` |
| home the link gripper, **the fingers move** | 16 | 1200 | 4663, 2 | `09 10 04 B0 00 02 04 12 37 00 02 D5 0C` |
| home OLGA Iris, **the fingers move** | 16 | 1200 | 4663, 3 | `09 10 04 B0 00 02 04 12 37 00 03 14 CC` |
<!-- /examples -->

## 2. First time: homing

The gripper has to learn once where its ends are and which gripper it is: rail, link or iris. All have the same motor, so the board cannot see that by itself. Until then nothing else moves.

Do it after the assembly, and after a change of motor, fingers, pads or board. **Not after power off:** it is stored.

1. Take everything out from between the fingers. Hands away.
2. Write 0 to register 1000.
3. Write two values in one message to 1200: **4663 and 1 for OLGA Rail, 4663 and 2 for OLGA Link, 4663 and 3 for OLGA Iris**. The fingers move at once: gently closed, slowly fully open to the stop, closed until the pads meet, then open again: OLGA Link fully open, OLGA Rail to about 90 mm, OLGA Iris to 100 mm and back to 12 mm. This takes 13 to 20 s (simulated).
4. Keep reading 2000 to 2007. While it works, `gSTA` is 1. To cancel, write 0 to 1000.
5. Done when `gSTA` is 3 and bit 0 of 2007 is 0. The gripper is now active.
6. **Check it:** close slowly on nothing, write 0, 20, 200, 0 to 1100. The pads must touch, and 2003 must read below 10 (1 mm). On OLGA Iris it must read about 26, because its three round tips then leave 2.6 mm between them. If they do not touch, or fault 12 with detail 14 comes, the type was wrong or something was between them: home again.
7. Something thin between the pads, up to about 5 mm, is not noticed by itself, and then every opening is wrong by its thickness. So type `status` at the USB port: `pads meet at` must be between -3 and 1 mm.

If homing fails, `gFLT` is 13 and register 2006 says why. 0 means that the board could not store the homing: do it again. The old homing is deleted at the start, so a failed one has to be repeated.

**Wrong type?** Homing finds out in three ways (calculated and simulated). OLGA Link opens with the other turn of its motor than OLGA Rail and OLGA Iris. From stop to stop the motor turns 339 degrees in OLGA Rail, 273 in OLGA Link and 298 in OLGA Iris. And at the open end the springs of OLGA Rail still pull, while those of OLGA Link do not.

| Really | You wrote | Between the fingers | Result |
|---|---|---|---|
| link | rail or iris | nothing, or a part | fault 13, detail 17, after at most 2 s |
| rail or iris | link | nothing, or a part | fault 13, detail 17, after at most 2 s |
| rail | iris | nothing | fault 13, detail 14 |
| rail | iris | a part | fault 13, detail 14 or 17 |
| iris | rail | nothing | fault 13, detail 7 |
| iris | rail | a part | fault 13, detail 7 or 17 |
| any | the right one | a part thicker than about 5 mm | fault 13, detail 7 or 17 |

There is no separate setting for the type. It is part of the homing, so the two can never disagree.

## 3. Pick something up

1. **Activate.** Write 0 to 1000, then 256. The motor does not move the fingers. If springs already hold a part, the motor takes over. Read 2000 until `gSTA` is 3.
2. **Open.** Write opening, speed, force and part width to 1100 in one message, for example `500, 100, 300, 0` for 50 mm, 10 mm wider than the part.
3. Read 2000 to 2003 until `gOBJ` is not 0. Stop waiting if `gFLT` is not 0.
4. **Close on a part of about 40 mm:** `0, 60, 300, 400`. Opening 0 means: close until something stops the fingers. With the width they go fast and slow down just before the part. If you do not know the width, write 0: then they go gently all the way.
5. Read again until `gOBJ` or `gFLT` is not 0. `gOBJ` **2 = holds a part**, 3 = closed on nothing. Register 2003 is the width of the part. It reads a little less with much force, because the fingers bend (about 0.1 mm for each N, assumed, and 0.04 mm on OLGA Iris, calculated).
6. Let the grip settle for about 0.5 s, then lift. While you carry it, look now and then that `gOBJ` is still 2.
7. Open. Never write 0 to 1000 while a part is held: then only the springs hold it.

To change only the force on a held part, send the same four values with another force. To stop, write 256 to 1000.

**When something goes wrong,** look at `gSTA` first. With `gSTA` 3 the gripper still takes commands: `gFLT` 8 (hot) or 9 (robot was silent) is then only a warning. With `gSTA` 0, read `gFLT` and 2006, remove the cause, then write 0 and 256 to 1000.

A Dobot CR3 (V3) moves at most 4 registers per TCP command. That is why 1100 has four and the most useful status is in 2000 to 2003.

### Waiting with open fingers

Springs always want to close the fingers. Holding them open warms the motor, and it sits in a closed plastic body.

- **OLGA Link: open it fully (140 mm).** There it parks: the mechanism stays open by itself, the motor switches off, and bit 4 of 2007 is 1. It also stays open when the power goes. 
- **OLGA Rail cannot park.** Wait at 90 mm or less, that is free of worry for ever. At 90 mm bit 5 of 2007 (motor warm) comes after about 17 minutes, at 89 % of the heat (simulated). It may wait there all the same. Fully open is fine for some minutes at a time. After hours fully open the plastic at the motor would be about 75 °C warm instead of 60 (calculated).
- **OLGA Iris cannot park either.** Its motor may hold it open for ever at any opening. But if the motor driver stops, the springs shut the hand at once, and after a long way the printed teeth can break (calculated). Open it only about 10 mm wider than the next part, and let the empty hand wait at 12 mm or less.
- Register 2101 says up to which opening the motor stays cool. On OLGA Iris that is the whole way, so there the rule of 12 mm counts.
- The gripper never closes by itself because it is warm. If it stood open too long, bit 5 of 2007 comes, and **the next grip may be weaker** until the motor has cooled down. Look at 2100 and 2102 before a heavy part.

### Holding for a long time

This force holds for hours (calculated):

| Hand | Ask for this, or less |
|---|---|
| OLGA Rail | 60 N on every part |
| OLGA Link | 45 N on parts up to 100 mm, 35 N on wider parts |
| OLGA Iris | 20 N on every part |

Without power the springs of OLGA Link press a part wider than 100 mm with 43 to 49 N, a little more than our limit for the plastic for hours. So do not leave a wide part in the hand for many hours with the power off.

For a short time OLGA Rail reaches 96 to 97 N on each finger and OLGA Link 83 to 99 N, see the [table](../host/README.md#how-hard-does-it-grip-and-how-long). With 100 N the motor is warm after one to five minutes, and bit 5 of 2007 comes. Then the force goes down slowly, by about 1 N in 0.1 s at most, to what the motor can hold for ever: 63 N on a thin part to 97 N on the widest with OLGA Rail, 68 to 90 N with OLGA Link (calculated). In the simulation friction helps, and on a 60 mm part 88 and 82 N are left. Bit 3 of 2007 (less than asked) is then 1. The part is never let go because of heat.

OLGA Iris gives at most about 24 N on a thin part and 50 N on the widest, also for a short time (simulated), because its motor must not give one finger alone more than that finger can take.

A gentle grip on a wide part warms the motor too: it holds the springs back, as with an open hand. So hold parts wider than 80 mm with 15 N or more on OLGA Rail and OLGA Link (calculated). OLGA Iris has weaker springs, there every force is fine.

Plastic creeps too. After half an hour with more force than the printed parts or the motor take for hours, bit 7 of 2007 comes. It is only a warning, the grip stays as it is.

**Many picks in a row warm the motor too.** OLGA Rail stays cooler if it waits at 60 mm instead of 90 mm between two parts.

Very far open, OLGA Link grips mostly with its springs. Above about 134 mm the force is less exact.

### The tips of the link gripper move up and down

Its fingertips swing on arcs. Register 2008 tells how much farther from the robot flange they are now than when closed. Add it to the tool length you measured with closed fingers. To plan ahead, use this table (calculated from the drawing, it stays the same with longer fingers):

<!-- tip -->
| Opening, mm | 0 | 20 | 40 | 60 | 80 | 100 | 120 | 140 |
|---|---|---|---|---|---|---|---|---|
| Tip shift, mm | 0 | +1.5 | +1.6 | +0.5 | -2.0 | -5.9 | -11.7 | -19.7 |

Closing on a 40 mm part from fully open, the tips move about 21 mm away from the robot. **Leave that much room above the table.**
<!-- /tip -->

On OLGA Rail and OLGA Iris they do not move.

## 4. All registers

One register is 16 bits. Bit 0 is the lowest, so bits 8 to 15 are the high byte. A unit like "0.1 mm" means: 500 is 50 mm. Signed: values above 32767 are negative, subtract 65536.

### Command, 1000

<!-- command -->
Commands, the same as on common two-finger grippers with Modbus RTU. Registers that you do not write keep their value. 1003 to 1007 are spare: ignored, and read as 0.

| Register | Bits | Name | Meaning |
|---|---|---|---|
| 1000 | 8 | `rACT` | 1 = activate, 0 = off and clear faults |
| 1000 | 11 | `rGTO` | 1 = go to the target, 0 = stop |
| 1000 | 12 | `rATR` | 1 = automatic release: slowly to the end, stays there, then needs a new activation |
| 1000 | 13 | `rARD` | direction of the release, 1 = open, 0 = close |
| 1001 | 0 to 7 | `rPR` | target, 0 = open to 255 = closed. 3 and less is fully open, 230 and more is closed |
| 1002 | 8 to 15 | `rSP` | speed of each finger, 0 = 10 mm/s to 255 = 125 mm/s |
| 1002 | 0 to 7 | `rFR` | force on each finger, 0 = 5 N and do not close again if the part is lost, to 255 = 100 N |
<!-- /command -->

So 256 = active, 2304 = active and go, 0 = off.

`mm = (230 - count) x 140 / 227`, one count is 0.62 mm, on every hand. OLGA Iris opens farther than this scale: there count 3 means 140 mm or more. Use registers 1100 and 2003 for the last 10 mm.

### Move, 1100

<!-- move -->
Go to, in mm and N. Write all four in one message: that starts the move, like rGTO = 1. Works only when the gripper is ready. Reading gives the goal in force now, also after a command in 1000 to 1002.

| Register | Name | Unit | Range | Meaning |
|---|---|---|---|---|
| 1100 | `MOVE_OPENING` | 0.1 mm | 0 to 1500 | opening between the pads. 0 = close until something stops the fingers. More than 1400 only on OLGA Iris |
| 1101 | `MOVE_SPEED` | mm/s | 10 to 125 | speed of each finger, the opening changes twice as fast |
| 1102 | `MOVE_FORCE` | 0.1 N | 50 to 1000 | force on each finger |
| 1103 | `MOVE_PART_WIDTH` | 0.1 mm | 0 to 1500 | expected width of the part, for this move only: the fingers go fast and slow down just before it. 0 = not known |
<!-- /move -->

The smallest force that works well is about 16 N on OLGA Rail and 20 N on OLGA Link (calculated). OLGA Iris works from 5 N on (simulated). Below that, friction decides.

### Homing, 1200

<!-- home -->
Homing. Write both in one message, only while rACT is 0. The fingers move at once.

| Register | Name | Unit | Range | Meaning |
|---|---|---|---|---|
| 1200 | `HOME_KEY` |  | 4663 | always 4663 (HOME on a phone keypad) |
| 1201 | `HOME_TYPE` |  | 1 to 3 | which gripper this is: 1 = rail, 2 = link, 3 = iris |
<!-- /home -->

### Status, 2000

<!-- status -->
Status. The first three are the same as on common two-finger grippers with Modbus RTU. A Dobot V3 controller reads at most 4 registers at once over TCP, so they are sorted by use: 2000 to 2003 is enough for most programs.

| Register | Name | Unit | Meaning |
|---|---|---|---|
| 2000 | `GRIPPER_STATUS` | bits | see below |
| 2001 | `FAULT_ECHO` | bits | see below |
| 2002 | `POSITION_CURRENT` | bits | see below |
| 2003 | `OPENING` | 0.1 mm | opening between the pads, on OLGA Iris the diameter of a round part between its fingers: closed it reads about 26. 65535 = not known, activate first |
| 2004 | `FORCE` | 0.1 N | force on each finger, calculated from the motor current. 0 without a grip |
| 2005 | `STOP_REASON` |  | why the fingers stopped last |
| 2006 | `DETAIL` |  | why there is a fault |
| 2007 | `FLAGS` | bits | see below |
| 2008 | `TIP_SHIFT` | 0.1 mm, signed | how much farther from the robot flange the fingertips are than when closed, below 0 = nearer. Always 0 on the rail gripper and on OLGA Iris. Counts only when the opening is known |
| 2009 | `STATE` |  | state, finer than gSTA |
| 2010 | `SPEED` | mm/s, signed | speed of each finger, below 0 = closing |
| 2011 | `SUPPLY` | 0.1 V | supply voltage at the board |
| 2012 | `MOTOR_CURRENT` | 0.01 A, signed | motor current, below 0 = pushes to close. Not the current from the robot |
| 2013 | `DRIVER_TEMPERATURE` | C, signed | motor driver, not the winding |
| 2014 | `GRIPPER_TYPE` |  | stored by the last good homing |
| 2015 | `VERSION` |  | firmware version x 100. The hundreds are the version of this register map |

| Register | Bits | Name | Meaning |
|---|---|---|---|
| 2000 | 8 | `gACT` | echo of rACT. Homing sets it too |
| 2000 | 11 | `gGTO` | 1 = a go to command is active |
| 2000 | 12 to 13 | `gSTA` | 0 off or fault, 1 activating or homing, 3 ready |
| 2000 | 14 to 15 | `gOBJ` | 0 moving, 1 stopped while opening, 2 holds a part, 3 at the target |
| 2001 | 8 to 11 | `gFLT` | fault, see the table |
| 2001 | 0 to 7 | `gPR` | echo of the target, rPR |
| 2002 | 8 to 15 | `gPO` | position now, 3 = open to 230 = closed, 0 = not known |
| 2002 | 0 to 7 | `gCU` | motor current without sign, 10 mA steps, ends at 2.55 A |
| 2007 | 0 | `HOMING_NEEDED` | home it before anything else works |
| 2007 | 1 | `HOLDING` | holds a part. Unlike gOBJ also right after an activation |
| 2007 | 2 | `PART_LOST` | the part slipped away since the last command |
| 2007 | 3 | `LIMITED` | less force than asked: this opening, the supply or the temperature allow no more |
| 2007 | 4 | `PARKED` | stands fully open without power, only the link gripper can do that. It stays open when the power goes |
| 2007 | 5 | `HEAT_WARNING` | the motor is nearly as warm as it may get: a strong grip slowly gets weaker, see register 2100 |
| 2007 | 7 | `LONG_HOLD` | holds for more than 30 minutes with more force than the printed parts or the motor take for hours: hold softer. Always right: 60 N on rail, 45 N on link up to 100 mm and 35 N above, 20 N on iris. Only a warning |
| 2007 | 6 | `SWITCH_OFF_24V` | switch the 24 V off at once, the brake on the board is broken and gets very hot. Comes with detail 15 |
<!-- /status -->

**Stop reason, register 2005**

<!-- StopReason -->
| Value | Meaning |
|---|---|
| 0 | moving, or nothing has moved yet |
| 1 | reached the target |
| 2 | touched a part while closing and holds it |
| 3 | hit something while opening |
| 4 | the pads met, no part |
| 5 | stop command: rGTO went to 0 |
| 6 | the part is gone and closing again is off (rFR 0) |
| 7 | no message for too long |
| 8 | a fault, see gFLT and the detail |
| 9 | closing refused, too hot |
<!-- /StopReason -->

**State, register 2009**

<!-- State -->
| Value | Meaning |
|---|---|
| 0 | off |
| 1 | activating |
| 2 | ready |
| 3 | homing |
| 4 | automatic release running |
| 5 | automatic release done |
| 6 | stopped by a fault |
<!-- /State -->

### Reserve, 2100

<!-- reserve -->
What the gripper can do now, for programs that wait or grip for a long time.

| Register | Name | Unit | Meaning |
|---|---|---|---|
| 2100 | `HEAT_USED` | % | how much of the heat that the motor may take is in it, calculated. Above 90 a strong grip gets weaker, by about 1 N in 0.1 s at most |
| 2101 | `WAIT_OPENING` | 0.1 mm | up to this opening the motor stays cool while the fingers stand open. Farther open the motor gets warm, but the link gripper may also stay fully open, where it parks. 65535 = not known, home it first |
| 2102 | `POSSIBLE_FORCE` | 0.1 N | most force on each finger that this opening and the heat allow now. 65535 = not known, activate first |
| 2103 | `BRAKE_CURRENT` | 0.01 A | current through the brake on the board. Not 0 only for moments: while the springs close the fingers |
<!-- /reserve -->

### Settings, 4000

<!-- settings -->
Settings. Can be written only while rACT is 0. Stored at once, also over power off.

| Register | Name | Unit | Range | Default | Meaning |
|---|---|---|---|---|---|
| 4000 | `SET_SLAVE_ID` |  | 1 to 247 | 9 | Modbus id on RS485, works after the next power on. On USB the id is always 9 |
| 4001 | `SET_SILENCE` | ms | 0 to 60000 | 1250 | without a message for this long the gripper stops. 0 = never |
| 4002 | `SET_PEAK_CURRENT` | 0.1 A | 5 to 20 | 10 | most current from the robot, for a moment. CR3: leave it at 1.0 A, its limit is not published |
| 4003 | `SET_FORCE_SCALE` | % | 50 to 200 | 100 | 100 x force on your gauge / force shown in 2004 |
<!-- /settings -->

### Error replies

<!-- exceptions -->
| Error reply | Meaning |
|---|---|
| 02 | there is no such register, or it cannot be written |
| 03 | a value is out of range, or a block was not written as a whole. Nothing was changed |
| 06 | not possible in this state, for example a move before the activation. Nothing was changed |
<!-- /exceptions -->

## 5. Faults

**Fault, `gFLT`**

<!-- Fault -->
| Value | Meaning |
|---|---|
| 0 | no fault |
| 5 | activation or homing must finish first |
| 7 | not activated |
| 8 | too hot. If gSTA is 3: opening works, closing has to wait |
| 9 | no message for too long, stopped. A grip stays a grip |
| 10 | 24 V too low |
| 11 | automatic release running |
| 12 | motor, its data cable, or the board |
| 13 | activation or homing refused or failed |
| 14 | the motor reports too much current or a stall |
| 15 | automatic release done |
<!-- /Fault -->

**Detail, register 2006**

<!-- Detail -->
| Value | Meaning |
|---|---|
| 0 | nothing to add |
| 1 | no messages from the motor, check its plug and the 24 V |
| 2 | the motor started again, its supply was gone for a moment |
| 3 | the motor reports a fault that is not in this list |
| 4 | the motor angle does not fit the gripper: home it again |
| 5 | home it first |
| 6 | open stop not found, does the motor turn the fingers? |
| 7 | the pads do not meet where they should: is something between them, or is the gripper type wrong? If neither, do test T04 |
| 8 | homing took too long, do the fingers move freely? |
| 9 | check the 24 V and the fuse |
| 10 | motor driver too hot, let it cool down |
| 11 | wrong numbers in the firmware, report it |
| 12 | the motor reports too seldom, set 500 Hz periodic feedback in its PC tool |
| 13 | the motor does not go where it is told: is the motor type right? If it is, do test T04 |
| 14 | the travel or the springs do not fit this gripper type: home it as the type that it is. Else a spring is missing, or do test T04 |
| 15 | THE BRAKE ON THE BOARD IS BROKEN AND GETS VERY HOT: switch the 24 V off now, then change the board |
| 16 | the board does not know yet which way its motor turns: type direction at its USB port |
| 17 | the hand did not open, or it moved the wrong way: is it the type that you named, is something in its way, do the gears turn easily? Else type direction again |
| 21 | motor: winding too hot |
| 22 | motor: too much current |
| 23 | motor: voltage too high, check the brake resistor |
| 24 | motor: voltage too low |
| 25 | motor: position sensor fault |
| 26 | motor: driver too hot |
| 27 | motor: blocked |
<!-- /Detail -->

## 6. What happens when

The firmware does this in the simulation, see [CONTROL.md](../firmware_ak/CONTROL.md) and [../day](../day/day.py). "0, 1" means: write 0 and then 256 to register 1000.

| What happens | What the gripper does | What the robot program sees | What to do |
|---|---|---|---|
| Power on | Nothing. The motor gets no command until somebody activates. Closing springs press the fingers together or on the part | `gSTA` 0, `gFLT` 0, opening 65535 | 0, 1 |
| Activation | The motor takes over without moving the fingers. A parked OLGA Link stays parked. If the fingers stand open without motor force, the springs first close them slowly, up to about 7 s. Right after power on it waits up to 3 s for the motor to start | `gSTA` 1, then 3. Bit 1 of 2007 is 1 if a part is held | |
| Activation, but not homed | Refused, nothing moves. It never starts a homing by itself | `gSTA` 0, `gFLT` 13, detail 5 | home it, by hand |
| Go to | Moves | `gOBJ` 0, then 3 | |
| Contact while closing | Presses with the asked force and keeps it | `gOBJ` 2, stop reason 2 | |
| Closed on nothing | The motor lets go, the springs keep the pads pressed together | `gOBJ` 3, stop reason 4, opening about 0. Soft pads give way, then the real opening is up to 3 mm below 0 and reads as 0 | |
| Opened fully, OLGA Link | It parks and the motor switches off. If it does not stay there (dirt, wear), it tries three times and then holds the fingers with the motor | `gOBJ` 3, stop reason 1, bit 4 of 2007 | |
| More force asked than possible | Grips with what is allowed at this opening | `gOBJ` 2, bit 3 of 2007, the force in 2004 | |
| Part lost (closed 1.5 mm further) | Closes again gently. With `rFR` 0 it stops instead | bit 2 of 2007, `gGTO` 1, `gOBJ` 0 and then 2 or 3 | check before you go on |
| Robot silent for 1.25 s | A move stops, a grip stays a grip. Homing and release end with a fault | `gFLT` 9. If a move was stopped also `gGTO` 0, `gOBJ` 0 and stop reason 7 | the next command goes on. After homing or release: 0, 1 |
| Robot power cut | Only the springs hold the part, see the table below, friction can change that by several N. **Open fingers close by themselves**, slowed down by a brake on the board: in <!--=rail.shut_off_s-->0.82<!--/--> to <!--=rail.shut_time_s-->1.22<!--/--> s (Rail, from fully open), <!--=link.shut_off_s-->0.49<!--/--> to <!--=link.shut_time_s-->0.73<!--/--> s (Link, from 130 mm) or <!--=iris.shut_off_s-->0.75<!--/--> to <!--=iris.shut_time_s-->1.13<!--/--> s (Iris, from fully open). When the cable is pulled, each finger ends with <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s (Rail), <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s (Link) or <!--=iris.shut_speed_low_mm_s-->62<!--/--> to <!--=iris.shut_speed_high_mm_s-->92<!--/--> mm/s (Iris). All of this is calculated. A parked OLGA Link stays open | no answer | |
| Power back | As power on. The part stays in the springs | as power on. The program must activate again | 0, 1. The motor takes the part over |
| Short dip below 18 V | The motor stops pushing, the springs hold | `gSTA` 0, `gFLT` 10 | 0, 1 |
| Protective stop | The gripper does not know about it. On UR e-Series the tool keeps its 24 V, and it goes on as long as somebody talks. If the program stops talking, see "Robot silent" | nothing, or `gFLT` 9 | |
| Emergency stop | UR e-Series switches the tool power off, see "Robot power cut". The Dobot manual does not say, expect the same | no answer | |
| Motor data cable (CAN) lost while moving | The board asks the motor only to brake. What a motor does that hears nothing is not measured yet | `gSTA` 0, `gFLT` 12, detail 1 | fix the cable, then 0, 1 |
| The same while gripping | The board keeps asking for the same grip, so a returning motor holds on | the same | support the part first, then 0, 1 |
| Motor started again by itself | No command until somebody activates | `gFLT` 12, detail 2 | 0, 1 |
| Motor fault | Stops pushing, the springs hold. **Open fingers can snap shut**, only a parked OLGA Link stays open | `gSTA` 0, `gFLT` 8, 10, 12 or 14, detail 21 to 27 | remove the cause, then 0, 1 |
| Motor warm (calculated heat) | From 85 % a warning. From 90 % a strong grip slowly gets weaker, down to what it can hold for ever. It never closes or opens because of heat | bit 5 of 2007, later bit 3 | plan long grips with [the force for hours](#holding-for-a-long-time), wait parked (Link), at 90 mm or less (Rail) or at 12 mm or less (Iris) |
| Motor driver hot | Less force from 65 °C, slowly. No new closing from 85 °C until it is below 65 °C. Opening always works, a grip stays | `gSTA` 3, bit 3 of 2007, then `gFLT` 8. A close command gets error 06, or `gGTO` 0 and stop reason 9 if it came through 1000 | wait |
| **Brake on the board broken** | A resistor on the board gets very hot. The gripper stops moving, a grip stays | `gSTA` 0, `gFLT` 12, detail 15, bit 6 of 2007 is 1 | **switch the tool power off at once**, support the part. The board has to be repaired |
| Wrong type while homing | Stops, stays not homed | `gSTA` 0, `gFLT` 13, detail 17, 14 or 7 | 0 to 1000, then home with the right type |
| 0 written to 1000 | The motor lets go and only brakes. The springs hold the part, or slowly close open fingers | `gSTA` 0 | not while a heavy part is held |

**What the springs hold without power** (from the drawing):

<!-- springs -->
| Opening, mm | closed | 20 | 40 | 60 | 80 | 100 | 120 | 140 | 150 |
|---|---|---|---|---|---|---|---|---|---|
| Rail, N on each finger | 22 | 27 | 31 | 36 | 41 | 46 | 50 | 55 |  |
| Link, N on each finger | 29 | 31 | 34 | 36 | 39 | 43 | 46 | 49 |  |
| Iris, N on each finger | 7 | 8 | 9 | 11 | 14 | 17 | 22 | 33 | 47 |
<!-- /springs -->

## 7. Exact rules

For people who write a driver or the firmware.

**Activation**
- After power on, `rACT` 1 does nothing until it was 0 once. So a master that just repeats its last message cannot start anything.
- Homing starts only by the message to 1200, with the right key, a type of 1, 2 or 3, both registers at once, and `rACT` 0. No driver for other grippers writes there. A good homing sets `rACT` and leaves the gripper ready.
- A new homing deletes the stored one first. Type and homing are stored together.

**Moves**
- A move starts when `rPR` or `rFR` changes, when `rGTO` goes from 0 to 1, with the first command after fault 9, and with every write to 1100. A new `rSP` alone waits for the next move. It may start while another move runs.
- `rGTO`, `rPR`, `rSP` and `rFR` do nothing while `rACT` is 0.
- 1000 to 1002 and 1100 to 1103 are two ways to the same goal. Writing one changes the other to the nearest values: 1100 sets `rGTO` to 1, and a new goal in 1000 to 1002 sets the part width to 0.
- After a move through 1100 or an activation a lost part is always gripped again. Only a move with `rFR` 0 turns that off. If the last command was a stop or an activation, `rGTO` and `gGTO` go to 1 and `rPR` to 230 when that happens.
- After a fault the bit `HOLDING` is 0 and the force reads 0, because nothing is sure any more. The springs may still hold the part. A new activation finds out.
- While the force on a held part changes, `gOBJ` stays 2.
- After a command, the next read already shows the new move: `gOBJ` is 0, or 3 if the fingers are there already.
- When the gripper ends a move by itself (robot silent, too hot), `rGTO` and `gGTO` go to 0. So `gOBJ` never says "at the target" when that is not true. A held part keeps `gGTO` 1 and `gOBJ` 2.
- Closing more than 5 mm past the point where the pads should meet is a fault: 12, detail 14.
- `PARKED` is 1 only while the gripper is ready and stands on the parking place without motor force.
- `HEAT_USED` starts at about 64 after power on, because nobody knows how warm the motor is. The firmware assumes a motor that has worked for hours. A motor that is really hotter is only noticed by the temperature of its driver.
- Bit 6 of 2007 stays 1 until 0 is written to 1000. If the brake is still broken, the fault comes back within 10 ms.
- `gPO` is 0 only while the position is not known, else 3 to 230.

**Messages**
- Every good request to this gripper counts as "still there", also a read, and also on USB. The silence is watched while `rACT` is 1 and during homing. After fault 9, reading is not enough, it takes a command.
- RS485 and USB work at the same time. The last command wins.
- A refused write changes nothing at all, also not a part of it. If function 23 cannot write or cannot read, it does neither.
- 1000 to 1002 are never refused: a command that is not possible shows up as `gFLT` 5 or 7. **A move that comes there while the hand activates or homes is kept: it starts by itself as soon as the hand is ready.** All other writes are refused with an error reply.
- No reply to a wrong check sum, another id, id 0, or a function that is not in the table.
- The settings may only be written while `rACT` is 0, because storing them can hold up the motor control for a moment.

## 8. With a driver for another two-finger gripper

A driver for common two-finger grippers with Modbus RTU works as it is, with these differences:

- **Home the gripper once with section 2 before you use the driver.** Else its activation ends with fault 13, and some drivers wait for ever.
- Activation does not move the fingers. Other grippers open and close fully.
- Speed goes from 10 to 125 mm/s for each finger, force from 5 to 100 N, and fully open is 140 mm on every hand. The last 10 mm of OLGA Iris go only through register 1100.
- The driver sees only 2000 to 2002. Read 2006 with another tool to find the reason of a fault, over USB at the same time if you like.

## 9. In your own code, and how to change a register

| File | For |
|---|---|
| `registers.json` | the only source. Change this one |
| `gen.py` | checks it and writes the three below |
| `gripper_registers.h` | firmware, C++17, namespace `regs` |
| `gripper_registers.py` | Python 3.10 or newer, no other packages |
| `README.md` | only the tables between the markers |
| `test_registers.py` | proves that all of them agree, also with the numbers in `software/firmware_ak` |

```python
import gripper_registers as reg          # read(first, count) and write(first, values) come from your Modbus package

write(reg.HOME, reg.home(reg.GripperType.RAIL))              # once. THE FINGERS MOVE
write(reg.MOVE, reg.move(opening=0, speed=60, force=30, part_width=40))
s = reg.decode(reg.STATUS, read(reg.STATUS, reg.STATUS_COUNT))
print(s['OPENING'], 'mm,', reg.text(s['STOP_REASON']))
```

```cpp
#include "gripper_registers.h"

uint16_t out = regs::gSTA.put(0, 3);                                      // some bits
uint16_t mm = regs::OPENING.pack(49.8f);                                  // 498. NAN becomes 65535, not known
if (!regs::SET_SILENCE.allowed(value)) return regs::Reply::BAD_VALUE;     // settings and moves
```

To change something: edit `registers.json`, then

    python gen.py                        # writes the files, and every copy of them below software/
    python -m pytest test_registers.py   # needs pytest and a C++ compiler

If another folder needs one of the files, copy it there once. `gen.py` finds the copy by its name and keeps it up to date. If a register moves or gets another meaning, raise `map_version` too.
