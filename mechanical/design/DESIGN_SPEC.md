# Design spec (locked interfaces)

This is the first design. OLGA replaced it, and the page is kept to read. Numbers come from `params.py`, maker drawings, or are marked as calculated.

## What it is
A low-cost two-finger parallel gripper for the Dobot CR3 and UR arms with the ISO 9409-1-50-4-M6 flange.
One NEMA 17 stepper turns a Tr8x2 lead screw. The nut carries a double rack, and the rack turns two sector gears that are part of the driver links. Each finger hangs on a parallelogram (driver link + follower link), so the pads stay parallel. A magnetic encoder on the end of the screw closes the loop. The screw is self-locking, so the grip holds with the motor off.

## Frame
Origin at the center of the robot flange face. +Z to the fingertips, X = opening direction, +Y = front (camera), -Y = back (electronics box).

## Main numbers
| Item | Value |
|---|---|
| Stroke (pad to pad) | 0 to 140 mm |
| Rack travel for the full stroke | 22.90 mm = 11.45 screw turns |
| Links | 84 mm pin to pin, closed -13.07 deg, open +37.38 deg from +Z |
| Sector gear | module 2, 26 teeth full circle, 6 cut, 26 mm face width |
| Opening from link angle | `opening = 2 (42 + 84 sin(theta) - 23)` |
| Link angle from rack lift s | `theta = -13.073 deg + (s / 26) rad` |
| Fingertip height above flange (62 mm hard finger) | 258.7 closed, 260.9 highest, 243.6 open |
| Finger seat height | 196.7 closed, 198.9 highest, 181.6 open |
| Pad force from screw thrust F_s | `F_pad = 0.9 F_s x 26 / (2 x 84 cos(theta))`, about 0.14 to 0.17 F_s |
| Calculated pad force | about 35 N at 0.25 N m motor torque, 49 N at 0.35 N m (screw friction 0.18) |
| Screw thrust limit | 342 N (608 bearing, 0.25 C0) |

## Finger interface
Seat plane faces +Z. One M5 x 16 screw along Z into an M5 insert, axis 13.86 mm behind the pad plane, on the finger center line. A cross key 6 mm wide x 2 mm high along Y at 30 mm behind the pad plane stops the finger turning. Finger foot is 8.5 mm thick under the screw head and up to 36 mm long (X), 27 mm wide (Y). Clear height for a 4 mm hex key above the screw.

## Electronics box
* Sits on the back cheek at y = -26.5 to -54.7, z = 11 to 66, x = -37.5 to 37.5. Comes off with 2 screws.
* Board 70 x 50 x 1.6 mm, four M2 holes on 66.0 x 46.4 mm centers.
* Board frame, looking at the component side: x to the right (= -X of the gripper), y up (= +Z). Board origin at its lower left corner.
* Component side faces the gripper. Tallest part above the board: 20 mm. Solder side has 3.5 mm.
* XIAO at the right edge with its USB-C facing right, through a window in the box wall. Status LED at the right edge.
* Robot cable enters through the left wall. Motor and encoder wires arrive at the middle of the bottom edge through a window in the back cheek.

## Pin map (same for XIAO ESP32-S3, S3 Sense without its camera board, and ESP32-C3)
| XIAO pin | S3 GPIO | C3 GPIO | Net | Notes |
|---|---|---|---|---|
| D0 | 1 | 2 (strap, must be high) | EN_N | driver enable, active low, 10 k pull-up to 3V3, motor is off during boot |
| D1 | 2 | 3 | VSENSE | 24 V divider 100 k / 10 k with 100 nF, 24 V reads 2.18 V |
| D2 | 3 | 4 | DE | RS485 driver enable, tied to /RE, 10 k pull-down, bus quiet during boot |
| D3 | 4 | 5 | STEP | |
| D4 | 5 | 6 | SDA | AS5600 |
| D5 | 6 | 7 | SCL | AS5600 |
| D6 | 43 | 21 | TX | to RS485 D |
| D7 | 44 | 20 | RX | from RS485 R |
| D8 | 7 | 8 (strap, must be high) | DIR | 10 k pull-up |
| D9 | 8 | 9 (strap, high = run) | BTN_LED | push button to GND and LED + 1 k to 3V3 on the same pin |
| D10 | 9 | 10 | DRV_UART | only used with a TMC2209, through a jumper |

## Driver socket
StepStick 2 x 8, rows 12.70 mm apart. Default DRV8825. A4988 and TMC2209 (BTT V1.3) also fit.
* MS1/M0 and MS2/M1: 10 k pull-ups. MS3/M2/UART: jumper between 10 k pull-up (A4988, DRV8825) and D10 through 1 k (TMC2209).
* RST and SLP tied together, jumper to 3V3 through 4.7 k: fitted for A4988 and DRV8825, removed for TMC2209 (its CLK pin sits there and must never be pulled up).
* Right side pin 7 (VDD / FAULT / VIO) to 3V3.

## Power
24 V from the robot tool port. Order: connector, PTC fuse, series Schottky (SB340), TVS (P6KE33A), 220 uF 50 V at the driver. 24 to 5 V with a SIP-3 converter (Traco TSR 1-2450 or same pinout), then a 1N5819 to the XIAO 5V pin. Keep average current at or below 0.6 A.
Red in the robot cable is GND and gray is +24 V. Wire by pin number.

## Motor and control
* 200 step motor, 40 mm class, 1.5 to 2 A phase, 0.35 N m or more. Current limit 1.2 A peak to start.
* AS5600 at 0x36 on I2C, one screw turn = 4096 counts = 2 mm of rack.
* No motion at boot. Homing only on an activation command, by opening to the hard stop.
* Same Modbus registers as common two-finger grippers with Modbus RTU (id 9, 115200 8N1), so existing robot drivers work. Extra registers for diagnostics sit elsewhere.
* Lost comms or power: hold, never open.

## Repo folders and who writes them
`mechanical/` CAD, `electrical/` board, `software/firmware`, `software/host`, `software/ros2`, `software/robot`, `dev/simulation/finray`, `dev/simulation/mujoco`, `bom/`, `docs/how_it_works/`, `dev/site/`.
