> **You do not need this.** It belongs to the first design with a stepper motor. The firmware of OLGA Link and OLGA Rail is in [firmware_ak](../firmware_ak/README.md).

# Gripper firmware

For a XIAO ESP32-S3 or ESP32-C3. It finds both ends of the travel by itself, follows the screw with a magnetic encoder, estimates the grip force from the motor load, and answers Modbus RTU over RS485 and USB with the same first registers as common two-finger grippers with Modbus RTU.

This is for the first design: a NEMA 17 stepper, a Tr8x2 screw and a rack that turns two sector gears. The grippers with an AK45-10 motor use [firmware_ak](../firmware_ak).

The code compiles for both boards and passes its tests against a simulated motor, screw and fingers. It has never run on a real board. All speeds, forces and times on this page are simulated or calculated. [CHARACTERIZATION.md](CHARACTERIZATION.md) is the plan to measure them.

**Not a safety device.** The fingers can pinch. The force is an estimate from the motor load, nothing measures it.

1. [Flash it over USB](#1-flash-it-over-usb)
2. [First start](#2-first-start)
3. [Text commands](#3-text-commands)
4. [Button and light](#4-button-and-light)
5. [How it works](#5-how-it-works)
6. [Modbus](#6-modbus)
7. [Tuning](#7-tuning)
8. [Simulated results](#8-simulated-results)
9. [Limits](#9-limits)
10. [Tests and files](#10-tests-and-files)

## 1. Flash it over USB

Turn the 24 V off. The USB cable powers the board.

1. Install [VS Code](https://code.visualstudio.com) and [Git](https://git-scm.com).
2. In VS Code open Extensions (Ctrl+Shift+X), search for `pioarduino IDE` and install it. Restart VS Code when it asks.
3. File > Open Folder, pick `software/firmware`. The first time, it downloads the ESP32 tools. They take 1 to 4 GB on the disk, so give it a while.
4. Plug in the XIAO with a USB-C data cable.
5. In the bar at the bottom of the window pick `env:xiao_esp32s3` or `env:xiao_esp32c3`, then click the arrow (Upload).
6. When it says SUCCESS, click the plug (Serial Monitor), type `version` and press Enter.

**The upload does not start?** Hold the small button B on the XIAO while you plug in the USB cable, let go, upload again, then press R. With an ESP32-C3 the button of the gripper works like B.

In a terminal (the `>_` icon in the same bar) it is `pio run -e xiao_esp32s3 -t upload` and `pio device monitor`.

## 2. First start

Build and measure the board first, as the [board page](../../electrical/stepper_board/README.md) says.

### Driver

The firmware finds the microsteps by itself, so there is nothing to set for that. Only the current and two jumpers depend on the driver:

| Driver | Vref for 1.2 A peak | JP4 (RST and SLP) | JP3 (MS3) | Microsteps |
|---|---|---|---|---|
| DRV8825 | 0.60 V | on | 1-2, pull-up | 1/32 |
| A4988, with heat sink | 0.65 V if its two big resistors say R068, 0.96 V for R100, 0.48 V for R050 | on | 1-2, pull-up | 1/16 |
| TMC2209 (BTT V1.3) | 1.2 V | off | 2-3, to D10 | 1/16 |

1. Power off. Set both jumpers. Then put the driver in so that its EN and VMOT pins sit at the prints EN and VM of the board.
2. Leave the motor unplugged. Switch the 24 V on, measure between the small trimmer and GND, and turn the trimmer to the Vref in the table. Switch off.
3. Plug in the motor and the encoder. **Never plug or unplug the motor with the 24 V on.** It kills drivers.

With a TMC2209 type `set tmc 1` and `save`. Then the firmware sets the current over the UART pin, and the driver keeps it when the motor stands still. Without this setting the driver may lower the current by itself, and the force estimate is wrong.

### USB cable

With the 24 V on, about 4.6 V sits on the USB socket of the XIAO. Its maker allows outside power only while USB is not connected. So to type commands while the motor runs, use a USB cable or adapter with the 5 V wire cut. Data and ground stay connected.

### First moves

1. Take everything out from between the fingers. Switch the 24 V on. Nothing may move.
2. Type `status`. The supply must read about 24 V, the encoder must say `magnet ok`, and its gain should be near 64 of 128. If not, change the distance between magnet and encoder.
3. Check the direction of the encoder. Turn the release wheel by hand so that the fingers open a little, and type `status` again. The encoder number must get smaller (it runs from 0 to 4095 and starts over once per turn). If it gets larger, type `set encdir 1` and `save`.
4. If your motor is not 1.7 A, 0.35 N m, 2 ohm, type its data sheet values, for example `set rated 1500`, `set torque 420`, `set ohms 25`, then `save`.
5. Type `home`. **The fingers must open first, and end almost closed.** If they end wide open, the encoder direction is wrong, and the firmware takes open for closed. It cannot see this by itself. Type `off`, change `encdir`, `save`, and `home` again.
6. Type `open`, `goto 50`, `close`. Then put a part between the fingers and type `close` again.

This is how it looks (from the simulator):

```
> home
ok, opens fully, then closes
ready, 1/32 microsteps, closed at -0.46 mm
> open
ok
stopped at 140.0 mm
> speed 10
speed 10 %, 19 mm/s
> close
ok
holding a part at 44.7 mm, about 12 N
```

## 3. Text commands

115200 baud, one command per line. The same port also takes Modbus requests from a program.

| Command | What it does |
|---|---|
| `help` | list of commands |
| `status` | state, opening, force, motor, supply, encoder, fault |
| `home` | activates the gripper: **opens fully, then closes** |
| `open`, `close` | fully open, or close until the pads touch a part or each other |
| `goto <mm>` | move to an opening, 0 to 140 |
| `speed <%>` | speed of the next moves |
| `force <%>` | force limit of the next moves. 0 also turns re-grip off |
| `stop` | stop and hold |
| `off` | motor off, clears faults. The screw keeps holding |
| `release` | slow automatic release: opens, needs `home` afterwards |
| `set` | shows all settings. `set amps` shows one, `set amps 1200` changes it |
| `save` | keeps the settings after power off |
| `defaults` | standard settings, not saved yet |
| `log <ms>` | prints a CSV line every so many ms, 0 = off |
| `bench <plan> [n]` | test runs: `speed`, `position`, `grip [speed %]`, `cycle [n]`, `heat [min]`, `stop` |
| `r [reading]` | your measured value for the running test |
| `version` | firmware version and longest control cycle in the last second |
| `reboot` | restarts the board |

The `bench` tests and the CSV format are in [CHARACTERIZATION.md](CHARACTERIZATION.md).

## 4. Button and light

| Button | What it does |
|---|---|
| short press | opens or closes. It opens if the gripper holds something or is less than half open |
| short press while moving | stops |
| 1.5 s press | activates: opens fully, then closes |

Do not hold the button while you switch the power on. An ESP32-C3 then waits for new firmware. Nothing moves, just switch off and on again.

| Light | Meaning |
|---|---|
| slow blinking | not activated |
| fast blinking | moving |
| on | ready |
| on with two short gaps | holding something |
| three flashes, pause | fault, or motor too hot. `status` tells why |

## 5. How it works

**Position.** One screw turn is 4096 encoder counts and 2 mm of rack. The exact linkage equation turns that into the opening between the pads. A straight line would be up to 3.7 mm wrong. The speed setting is the real speed of the fingers, the same everywhere on the stroke.

**Force.** A stepper motor pulls with `holding torque x sin(90 deg x lead)`. The lead is how far its magnetic field runs ahead of the rotor, in full steps. The board knows the steps it sent and the angle of the screw, so it knows the lead. It never lets the lead grow above a limit, and that limits the torque and the force. The force setting picks the limit. If the rotor stops before the target, something is in the way: a part.

**Holding.** 0.4 s after a stop the motor goes off. The screw is self-locking and keeps the grip without current, also when the power or the messages fail.

**Lost parts.** With the motor off, a lost part goes unnoticed. So the gripper presses again for a moment every second. If the fingers move on by more than about 0.3 mm, the part moved or is gone, and they close again (re-grip). With force 0 they only report it.

**Activation** takes 5 to 10 s:

1. A few steps each way show the microsteps and the direction of the motor.
2. The fingers open slowly to the hard stop with half of the motor torque.
3. One screw turn back and forth measures the error of the encoder, the friction and the reading delay.
4. The fingers close until the pads meet with about 6 N, back off, touch again slowly, then press twice as hard. From this comes 0 mm for the fitted fingers.
5. They open by 1 mm. Ready.

Without a new activation nothing moves after power-up, whatever is stored in the board or sent by a master that just goes on talking.

```mermaid
stateDiagram-v2
    [*] --> Reset : power on, motor off
    Reset --> Activating : rACT 0 then 1, or home
    Activating --> Ready : both ends found
    Activating --> Fault : blocked, or no messages
    Ready --> Fault : 24 V, encoder or lost steps
    Ready --> Releasing : rATR, or release
    Releasing --> Released : end of travel

    state Ready {
        [*] --> Parked
        Parked --> Moving : new target
        Moving --> Holding : target reached, or part found
        Holding --> Parked : after 0.4 s, motor off
        Parked --> Checking : every 1 s with a part
        Checking --> Parked : part still there
        Checking --> Moving : part gone, close again
    }
```

From every state `rACT 0` or `off` leads back to Reset. After a fault or a release that is the only way out. `home` does both steps at once.

| What happens | What the gripper does |
|---|---|
| no messages for 1.25 s while moving | brakes, holds, fault 9. Waits for the next command |
| 24 V gone | motor off, the screw holds, fault 10 |
| encoder silent for more than 20 ms, magnet missing, too weak or too strong | motor off, fault 12 |
| motor loses steps, or a grip does not come loose | motor off, fault 14 |
| motor above 65 °C (calculated from current and time) | stops, holds, fault 8 until it is 10 °C cooler. This protects the printed motor plate |
| program hangs for 2 s | restart with the motor off |

It never opens by itself in any of these cases.

## 6. Modbus

RTU, slave id 9, 115200 baud, 8N1, on RS485 and on USB. Function codes 03 and 04 read, 06 and 16 write, 23 writes and then reads. The registers have the same places and meanings as on a common kind of two-finger gripper, so many drivers that already exist should work.

### Command and status

| Register | High byte | Low byte |
|---|---|---|
| 1000 (0x03E8) | bit 0 `rACT` activate, bit 3 `rGTO` go, bit 4 `rATR` automatic release, bit 5 `rARD` release direction (1 = open) | 0 |
| 1001 | 0 | `rPR` position, 3 = open to 230 = closed |
| 1002 | `rSP` speed, 0 = 10 mm/s to 255 = 100 mm/s | `rFR` force, 0 = 5 N without re-grip to 255 = about 22 N |
| 2000 (0x07D0) | bit 0 `gACT`, bit 3 `gGTO`, bits 4-5 `gSTA` (0 reset or fault, 1 activating, 3 ready), bits 6-7 `gOBJ` | 0 |
| 2001 | `gFLT` fault | `gPR` echo of the position request |
| 2002 | `gPO` position, 0 = not known yet | `gCU` motor current, 10 mA steps |

`gOBJ`: 0 moving, 1 stopped on something while opening, 2 while closing, 3 at the target. A part is only reported while `gGTO` is 1.

`mm = (230 - gPO) x 140 / 227`. One count is 0.62 mm.

Registers 1003 to 1007 and 2003 to 2007 are spare and read as 0.

### How to use it

1. Write action 0, then action 1. The gripper opens fully, then closes.
2. Read the status until `gSTA` is 3.
3. Write action 9 (activate and go), position, speed and force in one message.
4. Read the status until `gOBJ` is not 0. Keep asking at least once per second.

Rules:

* After power on, and after `off` by hand, a 1 in `rACT` alone does nothing. It must be 0 first. So a master that just repeats its last command cannot start a move.
* After a `stop` by hand or with the button, a command that the master sends again and again does nothing either. Another command counts, and so does the same one after a pause of 0.5 s.
* A new move starts when the position changes, or when `rGTO` goes from 0 to 1. Speed and force can change during a move. After a stop they wait for the next move.
* Registers that you do not write keep their value.
* Wrong requests get no answer and change nothing: bad CRC, unknown register, value out of range. With function 23 that is true for both halves. Messages to id 0 are ignored.
* If two requests arrive before the reply, both are done, and the reply belongs to the last one.
* The reply starts about 2 to 3 ms after the request.
* Every good request keeps the connection alive, if it comes on the port that sent the last command. The 1.25 s only count after a Modbus write with `rACT` 1.
* RS485 and USB work at the same time. The last command wins.
* If the gripper ends a move by itself (too hot, no messages), `rGTO` is 0 again.
* `rATR` moves slowly to the end of the travel, open or closed as `rARD` says. Afterwards the gripper needs a new activation.

| Request | Meaning |
|---|---|
| `09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30` | clear |
| `09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1` | activate |
| `09 04 07 D0 00 03 B1 CE` | read the status |
| `09 10 03 E8 00 03 06 09 00 00 FF FF FF 42 29` | close, full speed and force |
| `09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19` | open, full speed and force |

### Faults

| `gFLT` | Meaning | How to clear |
|---|---|---|
| 5 | move asked during activation | goes away, the move follows |
| 7 | not activated | `rACT` 0, then 1 |
| 8 | motor too hot | wait. If it came during the activation, it then turns into 7 |
| 9 | no messages, holding | next command |
| 10 | 24 V too low | `rACT` 0, then 1 |
| 11, 15 | automatic release running, done | `rACT` 0, then 1 |
| 12 | encoder, magnet or driver UART | `rACT` 0, then 1 |
| 13 | activation failed | `rACT` 0, then 1 |
| 14 | motor blocked | `rACT` 0, then 1 |

Register 3005 tells more. `status` prints it as text.

| 3005 | Reason | 3005 | Reason |
|---|---|---|---|
| 1 | encoder does not answer | 9 | TMC2209 does not answer |
| 2 | no magnet | 11 | motor does not turn |
| 3 | magnet too far | 12 | steps and encoder do not fit |
| 4 | magnet too close | 13 | no open stop found |
| 5 | 24 V too low | 14 | blocked while calibrating |
| 6 | master went silent | 15 | something between the fingers |
| 7 | motor lost steps | 16 | homing took too long |
| 8 | fingers do not let go | | |

### Diagnostics, read only

| Register | Value | Unit |
|---|---|---|
| 3000 | opening | 0.01 mm |
| 3001 | step lead, below 0 = closing | 0.01 full step, signed |
| 3002 | supply voltage | 0.01 V |
| 3003 | encoder angle | 0 to 4095 |
| 3004 | state: 0 reset, 1 activating, 2 ready, 3 releasing, 4 released, 5 fault | |
| 3005 | reason of the fault, table above | |
| 3006 | target | 0.01 mm |
| 3007 | speed, below 0 = closing | 0.1 mm/s, signed |
| 3008 | force, estimated | 0.1 N |
| 3009 | force limit of this move | 0.1 N |
| 3010 | largest force of the motor | 0.1 N |
| 3011 | motor temperature, calculated | 0.1 °C |
| 3012 | encoder gain, best near 64 of 128 | |
| 3013 | bit 0 motor on, 1 homed, 2 held a part when the power went off, 3 no messages, 4 too hot, 8 to 15 status byte of the AS5600 | |
| 3014 | microsteps, below 0 = motor turns the other way | signed |
| 3015 | friction | 0.001 full step |
| 3016 | encoder error that was removed | 0.01 deg of the screw |
| 3017 | difference between the two calibration passes | 0.001 full step |
| 3018 | where the pads meet, 0 = as drawn | 0.01 mm, signed |
| 3019 | grips since power on | |
| 3020 | re-grips since power on | |
| 3021 | lost steps, in groups of 4 full steps | |
| 3022, 3023 | good requests, bad messages | |
| 3024 | time since power on, stops at 65535 | s |
| 3025 | longest control cycle in the last second, must stay below 1000 | us |

Registers 500 to 502 hold the text `CG1.00`, 510 to 513 the serial number as 8 characters.

### Settings

Read and write, also with `set` over USB. They work at once, but are gone after power off without `save`. A value out of range changes nothing. `save` writes as soon as the motor is off, because a write stops the step pulses for a moment.

| Register | Name | Standard | Range | Meaning |
|---|---|---|---|---|
| 4000 | `id` | 9 | 1 to 247 | slave id |
| 4001 | `baud` | 1152 | 96 to 2304 | RS485 speed in 100 baud |
| 4002 | `parity` | 0 | 0 to 2 | 0 none, 1 even, 2 odd |
| 4003 | `timeout` | 1250 | 0 to 60000 | ms without a message before the gripper holds, 0 = never |
| 4004 | `vmin` | 10 | 2 to 100 | mm/s at speed 0 |
| 4005 | `vmax` | 100 | 10 to 150 | mm/s at speed 255. With 1/32 microsteps the step pulses reach about 120 mm/s, on an ESP32-C3 100 mm/s |
| 4006 | `accel` | 1000 | 100 to 3000 | mm/s2 |
| 4007 | `fmin` | 50 | 20 to 500 | 0.1 N at force 0 |
| 4008 | `fmax` | 0 | 0 to 500 | 0.1 N at force 255, 0 = all the motor can give |
| 4009 | `fscale` | 100 | 20 to 300 | % real force over estimated force |
| 4010 | `impact` | 0 | 0 to 200 | N on a hard block at 100 mm/s and force 0, 0 = off |
| 4011 | `amps` | 1200 | 100 to 3000 | mA peak, as set on the driver |
| 4012 | `rated` | 1700 | 200 to 5000 | mA per phase, motor data sheet |
| 4013 | `torque` | 350 | 50 to 1500 | mN m holding torque, motor data sheet |
| 4014 | `ohms` | 20 | 2 to 500 | 0.1 ohm per phase, motor data sheet |
| 4015 | `hold` | 400 | 100 to 60000 | ms the motor stays on after a stop |
| 4016 | `check` | 1000 | 0 to 60000 | ms between checks for a lost part, 0 = off |
| 4017 | `empty` | 100 | 10 to 1000 | 0.01 mm, a stop below this counts as closed, not as a part |
| 4018 | `hot` | 65 | 40 to 100 | C, motor temperature that stops the gripper |
| 4019 | `ambient` | 30 | 0 to 60 | C around the motor |
| 4020 | `encdir` | 0 | 0 to 1 | direction of the encoder, see [first moves](#first-moves) |
| 4021 | `magnet` | 1 | 0 to 1 | 1 = a too weak or too strong magnet is a fault |
| 4022 | `lowvolt` | 180 | 80 to 300 | 0.1 V, below this the supply counts as lost |
| 4023 | `vscale` | 1100 | 500 to 2000 | 0.01, ratio of the voltage divider |
| 4024 | `hspeed` | 60 | 10 to 100 | mm/s while homing. Homing gives up after 15 s + 300 mm / `hspeed` |
| 4025 | `hforce` | 60 | 20 to 200 | 0.1 N of the first press while homing |
| 4026 | `hmax` | 300 | 10 to 1200 | 0.1 mm, the pads must meet below this opening of the standard fingers |
| 4027 | `tmc` | 0 | 0 to 1 | 1 = set the current of a TMC2209 over its UART pin |
| 4028 | `speed` | 50 | 0 to 100 | % for text commands and the button |
| 4029 | `force` | 50 | 0 to 100 | % for text commands and the button |

`id`, `baud` and `parity` need `save` and `reboot`. `defaults` also sets `encdir` back to 0. If yours is 1, set it again before you type `home`.

Write 1 to register 4100 to save, 2 for the standard settings, 3 to restart.

## 7. Tuning

| You see | Do this |
|---|---|
| the estimated force is not what your gauge shows | `fscale` = 100 x measured / shown |
| a gentle grip is too hard | close at 10 % speed. Or measure the force on a hard block at 100 mm/s and force 0, and store it as `impact`: gentle moves then slow down by themselves |
| it needs more force | raise the driver current and `amps` together, see the table below |
| it stops in mid-air and reports a part | grease the screw and the gears, then `home`. If that is not enough, raise `fmin` |
| homing fails: blocked while calibrating | clear the fingers and grease the screw. Then lower `hspeed` to 40, or raise the current |
| fault 14 when it should let go of a hard part | the screw is jammed. Pull the part out or turn the release wheel by hand, then `home`. Grease the screw, and close slower on hard parts or set `impact` |
| homing fails: something between the fingers, but there is nothing | your fingertips meet early. Raise `hmax` |
| thin parts read as closed | lower `empty`, down to 10 (0.1 mm). Then an empty grip may read as a part |
| the motor gets hot (fault 8) | lower `amps`, or raise `check`, or lower `hold` |
| the supply reads wrong | `vscale` = 1100 x voltmeter / shown |
| fault 10 during fast moves | the supply drops. Lower `accel` or `vmax`, check the cable |
| other fingers fitted, or fresh grease | `home` again |

More current, more force, more heat. Simulated force, calculated temperature of a motor that is always on, for the standard motor (1.7 A, 0.35 N m) at 30 °C:

| Current, peak | 0.8 A | 1.0 A | 1.2 A | 1.5 A | 1.7 A | 2.0 A |
|---|---|---|---|---|---|---|
| largest force | 14 N | 18 N | 22 N | 28 N | 32 N | 38 N |
| motor, always on | 43 °C | 50 °C | 59 °C | 75 °C | 88 °C | 110 °C |

The motor is normally on for only a small part of the time, so it stays cooler. Without a heat sink an A4988 can do about 1 A, a TMC2209 V1.3 about 1.2 A and a DRV8825 about 1.5 A.

## 8. Simulated results

| What | Simulated |
|---|---|
| full stroke, 140 mm | 1.5 s at 100 mm/s, 2.6 s at 55 mm/s, 14 s at 10 mm/s |
| activation | 5 to 10 s |
| opening after homing | within 0.2 mm in 2000 random grippers with stiff fingers |
| stop at a target | within 0.12 mm in 96 stops |
| lost part noticed | after about 0.75 s, at most 1.5 s |

The simulated gears have no play in these runs. Real gears, nut and link pins do, see [limits](#9-limits).

Force on a 50 mm part, mean of 4 grips. Hard is 1000 N/mm, soft is 5 N/mm:

| Force setting | hard, 10 mm/s | hard, 55 mm/s | hard, 100 mm/s | soft, 10 mm/s | soft, 55 mm/s | soft, 100 mm/s |
|---|---|---|---|---|---|---|
| 0 % = 5 N | 8 N | 17 N | 25 N | 5 N | 7 N | 8 N |
| 25 % = 9 N | 10 N | 19 N | 26 N | 9 N | 9 N | 10 N |
| 50 % = 14 N | 13 N | 19 N | 26 N | 12 N | 13 N | 13 N |
| 75 % = 18 N | 17 N | 20 N | 27 N | 15 N | 18 N | 18 N |
| 100 % = 22 N | 20 N | 22 N | 29 N | 19 N | 23 N | 24 N |

**On hard parts the speed decides, not the force setting.** The moving parts carry energy, the screw turns it into force and keeps it. The estimate does not see this blow. It shows the force setting.

## 9. Limits

* The force is estimated. It depends on friction, motor and grease. In 354 simulated slow grips with random grippers and parts, 95 % ended within 6 N of the setting, the worst was 10 N above it. That is before `fscale` is set.
* Some gentle grips press harder than they should. Of 960 simulated grips with 5 N on a soft part (5 N/mm) at 10 mm/s, the worst ended at 9 N.
* The encoder sits on the screw, so it cannot see play in the gears, the nut and the link pins. The mechanical design calculates 2 to 4 mm of free movement at each fingertip. The pads end up right when they push or close, and lag behind after an opening move.
* Soft fingers bend. The opening shown is then smaller than the part, and 0 mm is less exact: with fingers that give 1 mm per 6 N, 95 % of 500 simulated homings were within 0.5 mm, the worst was 1.1 mm off.
* Parts thinner than 1 mm read as closed (setting `empty`).
* A motor cable that breaks after the activation looks like a grip until the next opening move.
* A dry screw can jam. In the simulation this happens at the open stop when it takes over 1.5 times more torque to start the screw than to keep it turning. After a full speed grip on steel 1.37 times is enough: 7 of 240 such grips did not open again (fault 14), and `home` did not free them.
* On an ESP32-C3 with 1/32 microsteps the step pulses take a calculated 40 to 60 % of the processor at 100 mm/s, with 1/16 half of that. Check the control cycle with `version` during a fast move. It must stay below 1000 us.
* The first part of a move away from a part uses the full torque, whatever the force setting is.

## 10. Tests and files

    python tools/run_tests.py               # all, about 30 s
    python tools/run_tests.py homing        # only tests with "homing" in the name

This needs Python 3 and a C++ compiler: `g++` or `clang++`, or `pip install ziglang`, which brings one along. `pio test -e native` runs the same tests inside PlatformIO.

The tests run the real code against a simulated stepper with its torque curve, ringing and uneven steps, screw friction, the linkage, soft fingers and parts, and an encoder with noise and a magnet off its center. They cover the Modbus frames byte by byte, homing from any start, grips, missed and dropped parts, lost messages and power, both microstep settings, the text commands and the accuracy over the stroke.

| Folder | What is in it |
|---|---|
| `lib/gripper_core/src` | everything that does not touch the hardware: `geometry`, `planner`, `encoder`, `motor` (torque and heat), `axis` (limits the step lead), `homing`, `gripper` (states, grips, faults), `modbus`, `registers`, `settings`, `console`, `bench`, `button`, `tmc2209` |
| `src` | the thin part for the XIAO: `board.h` (pins), `stepper` (pulses from a timer interrupt), `as5600`, `flash_store.h`, `usb_port`, `tmc_link`, `main` |
| `test/test_core` | tests, and the simulated gripper in `sim.h`. `test_regressions.cpp` has one test for each defect that a review found |
| `tools` | `run_tests.py`, `split_log.py` for the [test plan](CHARACTERIZATION.md), and `gen_params.py`, which writes `gripper_params.h` from `mechanical/design/params.py` before every build |

Size: 404 kB flash and 35 kB RAM on the ESP32-S3, 416 kB flash and 25 kB RAM on the ESP32-C3. No libraries besides the Arduino core.

Change a mechanical size only in `params.py`, never in `gripper_params.h`.
