# OLGA board

The controller board inside all three hands. It feeds the motor, talks to the robot, and brakes the motor when the power goes away. 70 x 50 mm, and you can solder it yourself: all parts have legs.

> **Design complete, initial prototyping underway.** Voltages, currents and times are calculated or come from datasheets. The board is not a safety device.

**Build it:** [on a PCB](BUILD_PCB.md) (easier) or [on perfboard](BUILD_PERFBOARD.md) (no board to order). You can order the parts now.

![The board from the parts side](docs/board_top.png)

[Schematic](docs/schematic.png) · [3D model](3d/README.md) · [Parts and prices](../../bom/BOARD.md) · [Load the firmware](../../software/firmware_ak/README.md#1-flash-it) · [How it works, sizes, files](docs/REFERENCE.md)

## Plugs

**The red robot wire is GND, not plus. The gray wire is +24 V.** Go by the pin numbers and measure. Pin 1 is the square pad, the lowest one on both plugs, so the motor plug counts from the bottom.

<!-- connectors -->
| Plug | Pin | Print | Hole | Net | Goes to |
|---|---|---|---|---|---|
| J1, robot, 4 pins | 1 (square pad) | 24V | A5 | 24V_IN | robot cable, M8 pin 5, gray wire |
|  | 2 | GND | A6 | GND | robot cable, M8 pin 8, **red** wire |
|  | 3 | A | A7 | A_BUS | robot cable, M8 pin 1, white wire |
|  | 4 | B | A8 | B_BUS | robot cable, M8 pin 2, brown wire |
| J2, motor, 6 pins | 1 (square pad) | CH | A10 | CANH | motor CAN H |
|  | 2 | CL | A11 | CANL | motor CAN L |
|  | 3 | GND | A12 | GND | motor minus, **measure first** |
|  | 4 | GND | A13 | GND | motor minus, **measure first** |
|  | 5 | 24V | A14 | 24V | motor plus, **measure first** |
|  | 6 | 24V | A15 | 24V | motor plus, **measure first** |
| J3, sensor, 4 pads | 1 (square pad) | 3V3 | R15 | 3V3 | AS5600 board VCC |
|  | 2 | SCL | S15 | SCL | AS5600 board SCL |
|  | 3 | SDA | T15 | SDA | AS5600 board SDA |
|  | 4 | GND | U15 | GND | AS5600 board GND and DIR |
<!-- /connectors -->

* **Motor plug: measure first.** CubeMars does not publish which contact is plus. Plus and minus swapped kills the motor. Step 6 below shows how to find out.
* Cut back and insulate the other robot wires (green, yellow, pink, blue).
* Push J1 and J2 in while the board is still outside the hand. Later there is no room.

Wire sizes and lengths, cable ties and the sensor: [plugs and wires](docs/REFERENCE.md#plugs-and-wires).

## Jumpers

<!-- jumpers -->
| Jumper | Setting | When |
|---|---|---|
| JP1 | 1-2 (G6-H6) and 3-4 (G7-H7) | normal, A to A and B to B |
| JP1 | 1-3 (G6-G7) and 2-4 (H6-H7) | A and B swapped, for a port that has them the other way around |
| JP2 | off | normal, short cable to the robot |
| JP2 | on (J9-J8) | 120 ohm between RS485 A and B. Only when the gripper is the last device on a long bus |
| JP3 | on (J6-J5) | normal, 120 ohm between CAN H and CAN L |
| JP3 | off | when the motor already has about 60 ohm, see below |
<!-- /jumpers -->

Leave both JP1 shunts off until step 2 below has passed. Then a wrong cable cannot reach the RS485 chip.

**JP3:** the maker does not say if the motor has its own end resistor. Measure between the two CAN pins of the motor, without power. Open or about 120 ohm: JP3 on. About 60 ohm: JP3 off.

## First power-on, step by step

**Flash the XIAO first**, on the desk, before it goes into the board: see [Flash it](../../software/firmware_ak/README.md#1-flash-it). Later you can also flash it in the board, but then with J1 unplugged.

XIAO, U2 and U4 out of their sockets. No shunts on JP1 and JP3. Motor and sensor unplugged. Do the steps in this order and stop when a number is wrong.

**Step 1, no power.** Meter on ohms, black probe on GND (J1 pin 2) if nothing else is written.

| Measure | Expect |
|---|---|
| J1 pin 1 (24V) to GND | 3 to 6 k. Never below 1 k |
| J2 pin 6 (24V) to GND | climbs while C1 charges, ends above 1 k |
| U1 socket 5V to GND, and 3V3 to GND | no short, above 1 k |
| U1 socket 3V3 to J2 pin 6 | no beep. A beep means 24 V would reach the logic |
| U1 socket D0 to GND, and D2 to GND | 10 k each |
| U1 socket D1 to GND | 430 to 500 ohm |
| U1 socket D4 to 3V3, and D5 to 3V3 | 4.7 k each |
| J2 pin 1 to pin 2 with a shunt on JP3 | 120 ohm. Take the shunt off again |
| Q1 middle leg to GND | about 1 ohm |
| each pin of U1, U2 and U4 to the pin next to it | no beep. Exceptions: U4 pins 2 and 3 |
| J3: each pad to J2 pin 6 | no beep |

**Step 2, the robot plug alone.** Plug not in the board. First without power: beep from pin 1 of this plug to the gray wire, or to pin 5 of the round plug. No beep means that the [thermal fuse](#the-thermal-fuse-in-the-robot-lead) is open. Then switch the 24 V on and measure in the plug, red probe on pin 1, black probe on pin 2.

| Measure | Expect |
|---|---|
| pin 1 to pin 2 | **23 to 26.5 V**. If it shows minus, stop: the two wires are swapped. If it shows 0 V, the thermal fuse is open or the robot gives no power. More than 28 V is too much for this board. Write the number down for step 3 |
| pin 3 to pin 2, and pin 4 to pin 2 | between 0 and 5 V. Never 24 V |

**Step 3, 24 V on the board, modules still out.** Switch off, plug in, switch on. Better with a bench supply: 24 V, 0.1 A limit.

| Measure to GND | Expect |
|---|---|
| J2 pins 5 and 6 | 0.1 to 0.4 V less than the number of step 2 |
| U3 pin 3, and U2 socket pin 3 | 4.9 to 5.1 V |
| U1 socket 5V | 4.6 to 5.0 V |
| U1 socket D1 | the number of step 2 divided by 11, 10 % more or less. 24 V gives 2.0 to 2.4 V |
| U1 socket D0 | 0.0 V. If it shows more and the supply sits in its current limit, Q1 is broken or turned around |
| all other pins of the U1 socket and all pads of J3 | 0 V. The XIAO makes the 3.3 V, and it is not in yet |
| Q1 | stays cold |

**Step 4, one module at a time.** Always switch off, wait 10 seconds, plug in, switch on.

1. XIAO in. 3V3 reads 3.2 to 3.4 V.
2. U4 in. Pin 8 reads 3.3 V, pin 3 reads below 0.4 V.
3. U2 in, shunt on JP3. Pin 3 reads 5 V, pin 5 reads 3.3 V, pin 8 reads 0 V. J2 pins 1 and 2 read about 2.5 V each.
4. Both JP1 shunts on.

**Step 5, the brake, without a motor.** Robot plug out, motor unplugged. Connect a bench supply to the motor header, plus to J2 pin 6 and minus to J2 pin 3. The easy way: plug the board end of the motor lead into J2 and clip the supply to its free end. Set **0.3 A** first, start at 0 V and turn the voltage up slowly to 8 V at most. It takes a few seconds, not minutes.

| Watch | Expect |
|---|---|
| supply | goes into its current limit somewhere between 2 and 5 V and stays there |
| U1 socket D0 to GND | about 0.3 V |
| Q1 | gets warm (about 1 W) |

If the supply reaches 8 V without current, the brake does not work: check Q1, R9 and Z1.

**Step 6, the motor lead.** Plug only the board end of the lead into J2. The motor end stays free. Switch 24 V on and measure in the free plug.

1. Find which contact of this lead carries plus. Then find plus on the motor itself: turn the bare motor by hand and measure at its plug, test [T02 A1](../../dev/tests/protocols/1_before_power.md#t02-motor-alone) shows how. If the motor gives no voltage, compare with the markings on the motor and with the maker's drawing, or ask CubeMars. **Do not go by the wire colors alone, and do not plug in until you are sure.**
2. Check that the two CAN contacts show about 2.5 V and never 24 V.
3. Switch off, wait 10 seconds, set JP3 as in the table above, plug the motor in.
4. Feed the board from the bench supply instead of the robot, 24 V and 1 A limit, plus to J1 pin 1 and minus to J1 pin 2. First only listen, with the limit at 0.5 A, and check the direction. Then do the trial without springs, with the limit at 1 A. These are parts B and C of the [first start](../../software/firmware_ak/README.md#2-first-start-step-by-step).

**Step 7, the brake with springs.** This is test [T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), and you do it when the hand is built. Follow that page, it has the times to compare with. No hands near the fingers, safety glasses on. The fingers must creep shut every time, never snap. One snap is enough to stop.

1. Weak springs, no power at all. This comes before the first homing, because homing does not work with weak springs. The motor is plugged into the board, the robot cable is connected to nothing. A stick holds the fingers open, you pull it out with a string.
2. All springs. First home the hand and do the first slow moves ([T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A). Then the hand is open, then you pull the robot cable off the supply.
3. All springs. The cable stays in and the supply is switched off. This may be faster, see [How the brake works](#how-the-brake-works).

At the end close fast ten times in a row and measure the metal of Q1 with a thermometer: 100 °C is the most. Measure the body of the thermal fuse, too: 80 °C is the most (our own limit, 9 °C below the value of the maker). Is it warmer, close less often.

## USB

**Never a normal USB cable together with 24 V.** Unplug the robot cable (J1) before you plug in USB, or use a USB cable with its 5 V wire cut. The 5 V pin of the XIAO is wired straight to its USB socket, so with both supplies on the board pushes current into the computer. USB alone is fine for flashing.

## How the brake works

The springs close the hand without power. The brake slows that down, to about a second, and needs no power and no program for it. **With 24 V on and a dead motor driver nothing slows it:** an open hand snaps shut in about 0.2 s. Hands out. [How it works, in numbers](docs/BRAKE.md)

## The thermal fuse in the robot lead

A one-time fuse sits in the gray 24 V wire and is bound onto the resistor R11. It should cut the power for good if the brake breaks and R11 gets hot. Too long with the soldering iron opens it, so [make the lead and lay it on R11 in these steps](docs/THERMAL_FUSE.md).

## Known limits and the next board version

* An open hand can snap shut while the 24 V are on. Nothing on this board stops it.
* A dead brake does not show in normal use. Repeat the [brake test](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power) every 10,000 cycles, after a repair and after a hard knock.
* The thermal fuse works once and only for R11.

[More about the limits, and what the next version changes](docs/BRAKE.md#known-limits-and-the-next-board-version)

## All parts, holes and wires

`design/make.py` writes these tables from the layout.

<details>
<summary>Open the tables: parts, places, wires, heights</summary>

<!-- count -->
31 soldered parts, 8 wires on top, 114 solder joints (16 of them wire ends). Without the brake group: 26 parts and 103 joints.
<!-- /count -->

**Parts.** The prices here are US$ from DigiKey. The list to order from is the [parts list](../../bom/BOARD.md).

<!-- parts -->
| Ref | Part | Maker part (DigiKey link) | Qty | USD each | Other source |
|---|---|---|---|---|---|
| U1 | Low socket strip 1 x 7, 4.6 mm high | [Samtec SLW-107-01-T-S](https://www.digikey.ca/en/products/detail/samtec-inc/SLW-107-01-T-S/1104829) | 2 | 0.97 | a normal 8.5 mm high socket also fits the holes, but the board is then 15.5 mm high |
| U2 | CAN transceiver with 3.3 V logic pin, DIP-8 | [Microchip MCP2562-E/P](https://www.digikey.ca/en/products/detail/microchip-technology/MCP2562-E-P/4079966) | 1 | 1.31 | MCP2562FD-E/P, 1.54 USD, same pins [link](https://www.digikey.ca/en/products/detail/microchip-technology/MCP2562FD-E-P/4842807) . Not the MCP2561 or MCP2551 |
| U3 | 24 V to 5 V converter, 1 A, SIP-3 | [Traco Power TSR 1-2450](https://www.digikey.ca/en/products/detail/traco-power/TSR-1-2450/9383780) | 1 | 6.28 | LCSC C22371890, YLPTEC R-78E5.0-1.0, same size and pins. Only from YLPTEC, it takes 36 V: parts of other makers with this name end at 28 V. The K7805-1000R3 from AliExpress is 17.5 mm tall and does not fit |
| U4 | RS485 transceiver, 3.3 V, DIP-8 | [Texas Instruments SN75HVD12P](https://www.digikey.ca/en/products/detail/texas-instruments/SN75HVD12P/522599) | 1 | 8.89 | LCSC C3231887, MAX3485EPA+, same pins. AliExpress, option MAX3485CPA [link](https://www.aliexpress.com/item/33025227461.html) |
| J1 | JST XH header, 4 pins, straight, plug from above | [JST B4B-XH-A](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B4B-XH-A/1651047) | 1 | 0.17 | any JST XH 2.5 mm header with 4 straight pins. Not the side entry type S4B |
| J2 | JST XH header, 6 pins, straight, plug from above | [JST B6B-XH-A](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B6B-XH-A/1000381) | 1 | 0.23 | any JST XH 2.5 mm header with 6 straight pins. Not the side entry type S6B |
| F1 | Resettable fuse, 30 V, holds 1.35 A at 20 °C | [Littelfuse RUEF135](https://www.digikey.ca/en/products/detail/littelfuse-inc/RUEF135/5016005) | 1 | 0.54 | any 30 V fuse for 1.1 to 1.35 A, 5 mm legs, disc up to 9 mm wide |
| D1 | Schottky diode 60 V 2 A, DO-15 | [Vishay SB260-E3/54](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198) | 1 | 0.79 | SR260, 60 V 2 A in DO-15: AliExpress, option SR260, not the SR240 beside it [link](https://www.aliexpress.com/item/4000208639579.html) |
| D2 | TVS diode, one-way, 25.6 V stand-off, DO-15 | [Littelfuse P6KE30A](https://www.digikey.ca/en/products/detail/littelfuse-inc/P6KE30A/285938) | 1 | 0.66 | another maker's P6KE30A, not P6KE30CA (two-way) |
| D3 | Schottky diode 40 V 1 A, DO-41 | [Taiwan Semiconductor 1N5819](https://www.digikey.ca/en/products/detail/taiwan-semiconductor-corporation/1N5819/7357079) | 1 | 0.32 | AliExpress, option 1N5819 [link](https://www.aliexpress.com/item/1005001552094086.html) |
| C1 | Electrolytic capacitor 100 uF 50 V, 8 x 11.5 mm, low ESR | [Panasonic EEU-FR1H101](https://www.digikey.ca/en/products/detail/panasonic-electronic-components/EEU-FR1H101/2433588) | 1 | 0.71 | any 100 uF 50 V low ESR type of 8 x 11.5 or 8 x 13 mm. Not a 10 mm can, it is too high |
| C2, C3 | Ceramic capacitor 100 nF 50 V X7R, 2.5 mm legs | [Vishay K104K15X7RF53L2](https://www.digikey.ca/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506) | 2 | 0.27 | AliExpress, option 100NF [link](https://www.aliexpress.com/item/32973259342.html) |
| Q1 | P-channel MOSFET 60 V 27 A, TO-220 | [onsemi FQP27P06](https://www.digikey.ca/en/products/detail/onsemi/FQP27P06/965349) | 1 | 4.06 | SparkFun COM-10349, 1.75 USD in stock on sparkfun.com on 2026-12-25. IRF9Z34N also has the same legs |
| R11 | Resistor 1 ohm, 1 W, **wirewound**, 9 x 3.5 mm body | [Yageo KNP1WSJT-52-1R](https://www.digikey.ca/en/products/detail/yageo/KNP1WSJT-52-1R/9119596) | 1 | 0.19 | any **wirewound** 1 ohm 1 W axial with a body up to 9.5 x 3.8 mm. No film resistor: the first pulse of the brake is above its limit |
| Z1 | Zener diode 15 V 0.5 W, DO-35 | [onsemi 1N5245B](https://www.digikey.ca/en/products/detail/onsemi/1N5245B/977604) | 1 | 0.17 | BZX79C15 or BZX55C15, same size |
| R3, R9, R10 | Resistor 10 k, 1/8 W, 5 % | [Stackpole CF18JT10K0](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT10K0/1741566) | 3 | 0.10 | any 1/8 W axial with a body up to 3.6 mm long |
| R1, R4, R5 | Resistor 4.7 k, 1/4 W, 5 % | [Stackpole CF14JT4K70](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428) | 3 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R2 | Resistor 470 ohm, 1/4 W, 5 % | [Stackpole CF14JT470R](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT470R/1741440) | 1 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R6 | Resistor 1 k, 1/4 W, 5 % | [Stackpole CF14JT1K00](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT1K00/1741314) | 1 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R7, R8 | Resistor 120 ohm, 1/8 W, 5 % | [Stackpole CF18JT120R](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT120R/1741576) | 2 | 0.10 | any 1/8 W axial with a body up to 3.6 mm long |
| SW1 | Push button 6 x 6 mm | [Omron B3F-1000](https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150) | 1 | 0.35 | AliExpress, option 6x6x5mm [link](https://www.aliexpress.com/item/4001166999847.html) |
| LED1 | LED red 3 mm, 2 mA type | [Vishay TLLR4400](https://www.digikey.ca/en/products/detail/vishay-semiconductor-opto-division/TLLR4400/4074716) | 1 | 0.56 | any red, yellow or green 3 mm LED, not blue or white: AliExpress, option 3mm Box [link](https://www.aliexpress.com/item/1005005708510866.html) |
| | Seeed Studio XIAO ESP32-S3 (without camera board) | [113991114](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991114/19285530) | 1 | 7.49 |  |
| | DIP-8 socket, 7.62 mm rows (for U2 and U4) | [1-2199298-2](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/1-2199298-2/5022039) | 2 | 0.27 | AliExpress, option 8 PIN [link](https://www.aliexpress.com/item/32917069084.html) |
| | Pin strip 1 x 40, for the jumpers and the XIAO | [PREC040SAAN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PREC040SAAN-RC/2774814) | 1 | 0.49 | AliExpress, option 1X20Pin (10PCS) [link](https://www.aliexpress.com/item/4000988113226.html) |
| | Shunt for jumpers (JP1 takes 2) | [QPC02SXGN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/QPC02SXGN-RC/2618262) | 4 | 0.10 | AliExpress, option Shut up + Black [link](https://www.aliexpress.com/item/1005008466085991.html) |
| | JST XH housing, 4 pins, robot | [XHP-4](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-4/683353) | 1 | 0.10 |  |
| | JST XH housing, 6 pins, motor | [XHP-6](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-6/1651016) | 1 | 0.10 |  |
| | JST XH contact, pack of 100 (needs a crimp tool) | [SXH-001T-P0.6](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/SXH-001T-P0-6/26213115) | 1 | 4.71 | no tool needed: JST ASXHSXH22K305 leads, crimped at both ends, cut in half gives two each [link](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/ASXHSXH22K305/6684932) |
| | **Total for one board without the bare board** | | | **about 43** | |
<!-- /parts -->

Every lead goes through a 1.1 mm hole. Do not swap D1 for an SB340 or 1N5822: their leads are 1.3 mm thick.

**Places.** Holes: letters A to X from left to right, numbers 1 to 18 from the bottom, seen from the parts side. `A1` is the lower left hole. A hole has the same name on both sides of the board. "Step 2" is step 2 of the build pages.

<!-- places -->
| Ref | Value | First pin in hole | Other pins | Mind |
|---|---|---|---|---|
| U1 | XIAO ESP32-S3 | X13 | row to R13, second row R7 to X7 | low sockets for the XIAO, USB to the right. D0 is X13, 5V is X7 |
| U2 | MCP2562-E/P | P1 | P2 P3 P4 M4 M3 M2 M1 | notch looks to row 1 |
| U3 | TSR 1-2450 | F12 | F11 F10 | marked face looks to column A, pin 1 = input |
| U4 | SN75HVD12P | P6 | P7 P8 P9 M9 M8 M7 M6 | notch looks to row 1 |
| J1 | JST XH 4 upright | A5 | A6 A7 A8 | stands upright, the side with the two slots looks to column A |
| J2 | JST XH 6 upright | A10 | A11 A12 A13 A14 A15 | stands upright, the side with the two slots looks to column A |
| J3 | 4 wire pads | R15 | S15 T15 U15 | no part, pads for sensor wires |
| F1 | RUEF135 | C1 | C3 | lies flat, body to column X |
| D1 | SB260 | A17 | F17 | band at the first hole |
| D2 | P6KE30A | D15 | D11 | band at the first hole |
| D3 | 1N5819 | W10 | S10 | band at the first hole |
| C1 | 100uF 50V | I13 | I11 | plus (long leg) at the first hole, lies flat, body to column X |
| C2 | 100nF | O5 | N5 |  |
| C3 | 100nF | V6 | W6 |  |
| Q1 | FQP27P06 | O17 | O16 O15 | lies flat, **metal side up**, plastic side on the board, body to column A. The first pin is the left leg when you read the print |
| R11 | 1R 1W | P17 | P12 | body 2 mm above the board, see step 2 |
| Z1 | 15 V zener | G14 | E14 | band at the first hole |
| R9 | 10k | G16 | E16 |  |
| R10 | 10k | S17 | X17 |  |
| R1 | 4k7 | T18 | W18 |  |
| R2 | 470R | W16 | S16 |  |
| R3 | 10k | R8 | W8 |  |
| R4 | 4k7 | Q14 | T14 |  |
| R5 | 4k7 | W12 | S12 |  |
| R6 | 1k | S2 | S5 |  |
| R7 | 120R | K7 | K10 |  |
| R8 | 120R | K2 | K6 |  |
| JP1 | 2 x 2 pins | G6 | H6 G7 H7 | pins 1 to 4 in this order |
| JP2 | 2 pins | J9 | J8 |  |
| JP3 | 2 pins | J6 | J5 |  |
| SW1 | B3F-1000 | T5 | W5 T3 W3 | fits only this way round or turned by 180 degrees |
| LED1 | red 3 mm | T2 | U2 | short leg at the first hole, stands upright |
| TP1 | spare pad | U14 |  | no part, spare pad of pin D3 |
<!-- /places -->

**Wires on the parts side**

<!-- wires -->
| Wire | From | To | Net | Length |
|---|---|---|---|---|
| W1 | C4 | C16 | 24V_F | 30 mm |
| W2 | L1 | L9 | GND | 20 mm |
| W3 | D5 | D9 | CANH | 10 mm |
| W4 | I5 | I9 | CANL | 10 mm |
| W5 | F6 | F8 | A | 5 mm |
| W6 | L10 | O10 | 5V_REG | 8 mm |
| W7 | Q1 | Q5 | CAN_TX | 10 mm |
| W8 | Q11 | V11 | 3V3 | 13 mm |
<!-- /wires -->

**Height above the top face of the board.** The limit is 12.0 mm.

<!-- heights -->
| Part | Height, mm | Where the number comes from |
|---|---|---|
| U1 | 11.6 | socket 4.6 (Samtec) + plastic of the pin strip 2.5 + XIAO to the top of its USB shell 4.4 (maker's 3D model) |
| U3 | 10.2 | Traco drawing 10.1 |
| J1, J2 | 9.8 | with the plug in, JST drawing. The header alone is 7.0 |
| C1 | 9.0 | can 8 mm with sleeve, legs bent (estimated) |
| JP1, JP2, JP3 | 8.6 | pin strip with shunt, as on the stepper board |
| U2, U4 | 8.5 | chip in its socket, as on the stepper board |
| LED1 | 6.0 | standing on its flange (estimated) |
| R11 | 5.8 | 2 mm air + body up to 3.8 (Yageo) |
| C2, C3 | 5.7 | Vishay part, 2.5 mm legs |
| Q1 | 5.2 | body 4.6 to 4.7, plus air (estimated) |
| SW1 | 4.6 | Omron 4.3 to the top of the button |
| D1, D2 | 3.8 | body 3.6 |
| F1 | 3.6 | Littelfuse 3.0, plus air |
| D3 | 2.8 | body 2.7 |
| R1, R2, R4, R5, R6 | 2.6 | body 2.5 |
| Z1 | 2.1 | body 2.0 |
| R3, R7, R8, R9, R10 | 2.0 | body 1.9 |
| J3, TP1 | 0.5 | solder only |
| W1 to W8 | 1.6 | insulated 22 AWG wire (estimated) |
<!-- /heights -->

</details>
