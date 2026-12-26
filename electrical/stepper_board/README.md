> **You do not need this.** It belongs to the first design with a stepper motor. The board of OLGA Link and OLGA Rail is the [OLGA board](../olga_board/README.md).

# Controller board

One small board that runs the gripper: 70 x 50 mm, through-hole parts only, one copper layer.
The controller (XIAO ESP32) and the stepper driver plug into sockets.
You can order it as a PCB or build the same layout on a 5 x 7 cm perfboard. Parts sit in the same holes and the wires run the same way.

**Designed, not built.** All voltages and currents on this page are calculated or come from datasheets.

![Component side](docs/board_top.png)

## What it does

* Takes 24 V, GND and RS485 (A, B) from the robot tool cable.
* Protects the supply: resettable fuse, diode against reversed supply, spike clamp.
* Makes 5 V for the XIAO. The XIAO makes 3.3 V for the rest.
* Drives one stepper motor with a DRV8825, A4988 or TMC2209 module. Rev A has no CAN port, so it cannot drive a motor that is controlled over CAN.
* Reads the AS5600 encoder over I2C and the supply voltage.
* Has one button and one status LED.

```mermaid
flowchart LR
  J1["J1 robot cable<br/>24 V, GND, A, B"] --> P["Fuse F1, diode D1<br/>clamp D2, capacitor C1"]
  P -- 24 V --> U2["U2 stepper driver"]
  P -- 24 V --> U3["U3 converter"]
  U3 -- 5 V --> U1["U1 XIAO ESP32"]
  J1 <-- RS485 --> U4["Swap block JP1<br/>RS485 chip U4"]
  U4 <--> U1
  U1 -- STEP, DIR, EN --> U2
  U2 --> J2["J2 motor"]
  J3["J3 encoder"] -- I2C --> U1
  U1 --- S["Button SW1, LED1"]
```

![Schematic](docs/schematic.png)

## Files

| Folder | What is in it |
|---|---|
| `design/board.py` | the single source: parts, hole positions, nets, tracks, wires |
| `design/make.py` | writes everything below from `board.py` |
| `design/check.py` | reads the written files back and checks them. `--selftest` proves that it finds faults |
| `kicad/` | KiCad 8 project: schematic, board, own symbols and footprints |
| `jlcpcb/` | Gerber zip to upload, part list, positions, and [ORDER.md](jlcpcb/ORDER.md) with the options to pick |
| `docs/` | pictures and [wiring_table.csv](docs/wiring_table.csv) |

To change the board: edit `design/board.py`, then run `python make.py` and `python check.py` in `design/`. Used with Python 3.12 and these packages: `pip install numpy scipy shapely matplotlib gerbonara`.

Holes are named like the print on the Adafruit 4786 perfboard: letters A to X from left to right, numbers 1 to 18 from the bottom, seen from the component side. `A1` is the lower left hole. A hole has the same name on both sides of the board.

## Parts

DigiKey.ca prices in USD for one piece, read on 2026-12-25.

<!-- parts -->
| Ref | Part | Maker part (DigiKey link) | Qty | USD each | Other source |
|---|---|---|---|---|---|
| U1 | Female header 1 x 7, 2.54 mm | [Sullins PPTC071LFBN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PPTC071LFBN-RC/810146) | 2 | 0.54 | AliExpress, option 10pcs 1x7pin [link](https://www.aliexpress.com/item/4001198421663.html) |
| U2 | Female header 1 x 8, 2.54 mm | [Sullins PPTC081LFBN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PPTC081LFBN-RC/810147) | 2 | 0.58 | AliExpress, option 10pcs 1x8pin [link](https://www.aliexpress.com/item/4001198421663.html) |
| U3 | 24 V to 5 V converter, 1 A, SIP-3 | [Traco Power TSR 1-2450](https://www.digikey.ca/en/products/detail/traco-power/TSR-1-2450/9383780) | 1 | 6.28 | LCSC C22371890, YLPTEC R-78E5.0-1.0, same size and pins. The K7805-1000R3 sold on AliExpress is 9 mm deep and 17.5 mm tall, measure first |
| U4 | RS485 transceiver, 3.3 V, DIP-8 | [Texas Instruments SN75HVD12P](https://www.digikey.ca/en/products/detail/texas-instruments/SN75HVD12P/522599) | 1 | 8.89 | LCSC C3231887, MAX3485EPA+, same pins. AliExpress, option MAX3485CPA [link](https://www.aliexpress.com/item/33025227461.html) |
| J1, J2, J3 | JST XH header, 4 pins, upright | [JST B4B-XH-A](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B4B-XH-A/1651047) | 3 | 0.17 | LCSC C144395, same part. AliExpress set with plugs and wires, option XH 2.54mm + 30CM + 4P [link](https://www.aliexpress.com/item/1005009087160808.html) |
| F1 | Resettable fuse, 72 V, holds 1.1 A at 20 °C | [Littelfuse RXEF110](https://www.digikey.ca/en/products/detail/littelfuse-inc/RXEF110/1045810) | 1 | 0.65 | AliExpress, option 1.1A 72V (10pcs) [link](https://www.aliexpress.com/item/1005005271797254.html) |
| D1 | Schottky diode 60 V 2 A, DO-15 | [Vishay SB260-E3/54](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198) | 1 | 0.79 | SB240 or SR240, 40 V 2 A in DO-15: AliExpress, option SR240 [link](https://www.aliexpress.com/item/4000208639579.html) |
| D2 | TVS diode, one-way, 28.2 V stand-off, DO-15 | [Littelfuse P6KE33A](https://www.digikey.ca/en/products/detail/littelfuse-inc/P6KE33A/285942) | 1 | 0.70 | AliExpress, option P6KE33A (not P6KE33CA) [link](https://www.aliexpress.com/item/1005013117719269.html) |
| D3 | Schottky diode 40 V 1 A, DO-41 | [Taiwan Semiconductor 1N5819](https://www.digikey.ca/en/products/detail/taiwan-semiconductor-corporation/1N5819/7357079) | 1 | 0.32 | AliExpress, option 1N5819 [link](https://www.aliexpress.com/item/1005001552094086.html) |
| C1 | Electrolytic capacitor 220 uF 50 V, 10 x 16 mm, low ESR | [Panasonic EEU-FR1H221B](https://www.digikey.ca/en/products/detail/panasonic-industry/EEU-FR1H221B/2504092) | 1 | 1.20 | 220 uF 50 V low ESR, 10 mm wide, 5 mm legs, 18 mm tall at most: AliExpress, option 50V220UF 10PCS [link](https://www.aliexpress.com/item/1005006186858370.html) |
| C2, C3 | Ceramic capacitor 100 nF 50 V X7R, 2.5 mm legs | [Vishay K104K15X7RF53L2](https://www.digikey.ca/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506) | 2 | 0.27 | AliExpress, option 100NF [link](https://www.aliexpress.com/item/32973259342.html) |
| R1 | Resistor 100 k, 1/4 W, 5 % | [Stackpole CF14JT100K](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT100K/1741263) | 1 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R2, R3, R4, R9, R10, R11, R12 | Resistor 10 k, 1/4 W, 5 % | [Stackpole CF14JT10K0](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT10K0/1741265) | 7 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R5 | Resistor 4.7 k, 1/4 W, 5 % | [Stackpole CF14JT4K70](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428) | 1 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R6, R7 | Resistor 1 k, 1/4 W, 5 % | [Stackpole CF14JT1K00](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT1K00/1741314) | 2 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R8 | Resistor 120 ohm, 1/4 W, 5 % | [Stackpole CF14JT120R](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT120R/1741278) | 1 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| SW1 | Push button 6 x 6 mm | [Omron B3F-1000](https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150) | 1 | 0.35 | AliExpress, option 6x6x5mm [link](https://www.aliexpress.com/item/4001166999847.html) |
| LED1 | LED red 3 mm, 2 mA type | [Vishay TLLR4400](https://www.digikey.ca/en/products/detail/vishay-semiconductor-opto-division/TLLR4400/4074716) | 1 | 0.56 | any red, yellow or green 3 mm LED, not blue or white: AliExpress, option 3mm Box [link](https://www.aliexpress.com/item/1005005708510866.html) |
| | Seeed Studio XIAO ESP32-S3 (without camera board) | [113991114](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991114/19285530) | 1 | 7.49 | XIAO ESP32-C3, 113991054, 5.25 USD [link](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991054/16652880) |
| | Stepper driver DRV8825, StepStick size | [Pololu 2133](https://www.digikey.ca/en/products/detail/pololu/2133/10450427) | 1 | 15.95 | AliExpress, option Drv8825 + 1pcs, about 2 USD [link](https://www.aliexpress.com/item/1005008564878289.html) . A4988 Pololu 1182 [link](https://www.digikey.ca/en/products/detail/pololu/1182/10450403) |
| | DIP-8 socket, 7.62 mm rows (for U4) | [1-2199298-2](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/1-2199298-2/5022039) | 1 | 0.27 | AliExpress, option 8 PIN [link](https://www.aliexpress.com/item/32917069084.html) |
| | Pin strip 1 x 40, for the jumpers and the XIAO | [PREC040SAAN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PREC040SAAN-RC/2774814) | 1 | 0.49 | AliExpress, option 1X20Pin (10PCS) [link](https://www.aliexpress.com/item/4000988113226.html) |
| | Shunt for jumpers (JP1 takes 2) | [QPC02SXGN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/QPC02SXGN-RC/2618262) | 5 | 0.10 | AliExpress, option Shut up + Black [link](https://www.aliexpress.com/item/1005008466085991.html) |
| | JST XH housing, 4 pins | [XHP-4](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-4/683353) | 3 | 0.10 | in the AliExpress XH set above |
| | JST XH contact, pack of 100 (needs a crimp tool) | [SXH-001T-P0.6](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/SXH-001T-P0-6/26213115) | 1 | 4.71 | no tool needed: JST ASXHSXH22K152 leads, crimped at both ends, 6 pieces, cut in half [link](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/ASXHSXH22K152/6684931) |
| | **Total for one board without the bare board** | | | **53.94** | |
<!-- /parts -->

Every lead goes through a 1.0 mm hole. Do not swap D1 for an SB340 or 1N5822: their leads are 1.3 mm thick.
The bare board is about 3.50 USD for 5 at JLCPCB with the cheapest shipping, or 2.95 USD for 3 perfboards ([Adafruit 4786](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/4786/13617527)).

You also need solder, flux, insulated 22 AWG solid wire for W1 and up, a multimeter and a small screwdriver. For the perfboard add bare tinned 22 AWG wire.

## Jumpers

Set these **before** the driver goes in. Pin 1 has the square pad.

<!-- drivers -->
| Driver in U2 | JP3 | JP4 | Steps per full step at power-up |
|---|---|---|---|
| DRV8825 | 1-2 (J11-K11) | fitted (F12-E12) | 32 |
| A4988 | 1-2 (J11-K11) | fitted (F12-E12) | 16 |
| TMC2209 (BTT V1.3) | 2-3 (K11-L11) | **removed** | 16, UART address 3 |
<!-- /drivers -->

JP4 must stay off with a TMC2209. Its clock pin sits there and may never be pulled up.
Some TMC2209 modules have two more pins next to EN (INDEX and DIAG). They are not used. The board has no part under them, so they can stay.
For a TMC2209 use the BTT V1.3. Its clock pin has a pull-down on the module, and this board has none. This board also joins pins 5 and 6 of the driver socket. Some other TMC2209 modules have a second UART pin at pin 5 (so does a BTT when its R10 is bridged). Cut pin 5 off such a module, or its UART signal lands on the clock pin and the driver may not run.

<!-- bus -->
| Jumper | Setting | When |
|---|---|---|
| JP1 | 1-2 (D14-D13) and 3-4 (E14-E13) | normal, A to A and B to B |
| JP1 | 1-3 (D14-E14) and 2-4 (D13-E13) | A and B swapped, for a port that has them the other way around |
| JP2 | off | normal, short cable to the robot |
| JP2 | on (E16-E17) | adds 120 ohm. Only when the gripper is the last device on a long bus |
<!-- /bus -->

Leave both JP1 shunts off until the polarity test below has passed. Then a wrong cable cannot reach the RS485 chip.

## Connectors

All three are JST XH with 4 pins. The square pad is pin 1.

<!-- connectors -->
| Connector | Pin | Print | Hole | Net | Goes to |
|---|---|---|---|---|---|
| J1, robot cable | 1 (square pad) | 24V | B10 | 24V_IN | robot cable, M8 pin 5, gray wire |
|  | 2 | GND | B11 | GND | robot cable, M8 pin 8, **red** wire |
|  | 3 | A | B12 | A_BUS | robot cable, M8 pin 1, white wire |
|  | 4 | B | B13 | B_BUS | robot cable, M8 pin 2, brown wire |
| J2, motor | 1 (square pad) | 1B | H2 | M1B | motor coil 1 |
|  | 2 | 1A | I2 | M1A | motor coil 1 |
|  | 3 | 2A | J2 | M2A | motor coil 2 |
|  | 4 | 2B | K2 | M2B | motor coil 2 |
| J3, encoder | 1 (square pad) | 3V3 | N2 | 3V3 | encoder board VCC (3.3 V) |
|  | 2 | GND | O2 | GND | encoder board GND and DIR |
|  | 3 | SDA | P2 | SDA | encoder board SDA |
|  | 4 | SCL | Q2 | SCL | encoder board SCL |
<!-- /connectors -->

* **The red robot wire is GND, not plus.** The gray wire is +24 V. Another cable may use other colors, so go by the M8 pin numbers and measure.
* Cut back and insulate the other robot wires (green, yellow, pink, blue).
* Motor: the two wires of one coil go to 1A and 1B, the other coil to 2A and 2B. Two wires belong to the same coil when a meter shows a few ohms between them. If the motor turns the wrong way, swap 1A and 1B.
* **The three plugs fit into each other's sockets.** 24 V on the encoder socket destroys the encoder and the XIAO. Mark the robot plug and keep its wires short so that it only reaches J1.

## Build it

**Perfboard: find the parts side first.** Turn the board until row 01 is at the bottom. Column A must then be on the left. If A is on the right, turn the board over.
On the Adafruit 4786 the parts side is the one **without** the line that starts with "PY-5cmx7cm". Parts on the wrong side give a mirrored board, and that destroys the modules.

Solder the lowest parts first. The order is the same for the PCB and the perfboard.

<!-- places -->
| Ref | Value | First pin in hole | Other pins | Mind |
|---|---|---|---|---|
| U1 | XIAO ESP32 | X16 | row to R16, second row R10 to X10 | sockets for the XIAO, USB to the right. D0 is X16, 5V is X10 |
| U2 | StepStick | M9 | row to F9, second row M4 to F4 | sockets for the driver. EN is M9, VM is M4 |
| U3 | TSR 1-2450 | S5 | S4 S3 | marked face looks to column A, pin 1 = input |
| U4 | SN75HVD12P | J13 | J14 J15 J16 G16 G15 G14 G13 | notch at the first pin |
| J1 | JST XH 4 | B10 | B11 B12 B13 | slots look to column A |
| J2 | JST XH 4 | H2 | I2 J2 K2 | slots look to row 18 |
| J3 | JST XH 4 | N2 | O2 P2 Q2 | slots look to row 18 |
| F1 | RXEF110 | C8 | A8 |  |
| D1 | SB260 | A2 | A7 | band at the first hole |
| D2 | P6KE33A | M6 | G6 | band at the first hole, lies under the driver |
| D3 | 1N5819 | X9 | X5 | band at the first hole |
| C1 | 220uF 50V | C2 | E2 | plus (long leg) at the first hole |
| C2 | 100nF | W14 | W13 |  |
| C3 | 100nF | H17 | G17 |  |
| R1 | 100k | N6 | N11 |  |
| R2 | 10k | S13 | V13 |  |
| R3 | 10k | K14 | K18 |  |
| R4 | 10k | E7 | H7 |  |
| R5 | 4k7 | E11 | I11 |  |
| R6 | 1k | W2 | W7 |  |
| R7 | 1k | O12 | L12 |  |
| R8 | 120R | F17 | F13 |  |
| R9 | 10k | U12 | X12 |  |
| R10 | 10k | F10 | L10 |  |
| R11 | 10k | E8 | J8 |  |
| R12 | 10k | G12 | J12 |  |
| JP1 | 2 x 2 pins | D14 | D13 E14 E13 | pins 1 to 4 in this order |
| JP2 | 2 pins | E16 | E17 |  |
| JP3 | 3 pins | J11 | K11 L11 | pin 1 at the first hole |
| JP4 | 2 pins | F12 | E12 |  |
| SW1 | B3F-1000 | U9 | R9 U7 R7 |  |
| LED1 | red 3 mm | X3 | X2 | short leg at the first hole, bend the legs so that it looks out of the board |
<!-- /places -->

1. **Wires.** Fit the insulated wires on the component side, flat on the board.

<!-- wires -->
| Wire | From | To | Net | Length |
|---|---|---|---|---|
| W1 | B5 | N5 | 24V | 30 mm |
| W2 | B15 | E15 | B_BUS | 8 mm |
| W3 | C6 | E6 | 3V3 | 5 mm |
| W4 | O9 | O11 | EN_N | 5 mm |
| W5 | P4 | P17 | SDA | 33 mm |
| W6 | Q4 | Q15 | SCL | 28 mm |
| W7 | R11 | X11 | EN_N | 15 mm |
| W8 | V1 | V9 | 3V3 | 20 mm |
<!-- /wires -->

2. **Resistors** R1 to R12. Measure each one first, the color bands are easy to misread. Lay them flat and straight. R3, R5, R8, R10 and R12 have no room to spare, so a crooked one keeps a socket from sitting flat.
3. **Diodes** D1, D2, D3. The band goes to the square pad. D2 lies between the two driver sockets, under the driver.
4. **Small capacitors** C2 and C3. They have no polarity.
5. **Sockets.** U4 socket with its notch as printed. U1 and U2 are rows of female header. To get the rows parallel, push them onto the pins of the module, put the whole thing in the board and solder one pin per row. Check that it sits flat, then solder the rest. Take the modules out again.
6. **Pin strips** JP1 to JP4, cut from the 40-pin strip.
7. **Button** SW1 and **LED** LED1. Bend the LED legs by 90 degrees so that it looks out over the right edge. The short leg goes to the square pad.
8. **Connectors** J1, J2, J3. The two slots in the wall of the housing go to the side with the two printed slots.
9. **Converter** U3. The pins are closer to the marked face, and so is the row of pads in the printed outline. The table above says which way the face looks.
10. **Tall parts** F1 and C1. The long leg of C1 goes to the plus sign.

The XIAO comes without pins, so do U1 like this: cut two pin strips of 7, push them into the two female headers, lay the XIAO on top and solder the pins to it. Then put the whole thing in the board. This way everything lines up.

### Only for the perfboard

![Solder side of the perfboard](docs/perfboard_bottom.png)

* Use a board with a separate plated pad at every hole, 24 x 18 holes, 70 x 50 mm. Stripboard does not work. The oval pads along the two short edges are not used.
* Before the first part goes in, open the four corner holes to 2.2 mm for M2 screws.
* Work from [perfboard_top.png](docs/perfboard_top.png) and [perfboard_bottom.png](docs/perfboard_bottom.png). The second one is mirrored, as you see the board from below. [wiring_table.csv](docs/wiring_table.csv) lists every run from hole to hole.
* Solder all parts and top wires first, in the order above. Then lay the runs in the order of the table: 24 V, GND, 5 V, 3.3 V, motor, signals.
* Thick runs (24 V, GND, motor): lay bare tinned 22 AWG wire along the holes and flood it with solder.
* Thin runs (signals): use the cut-off legs of the resistors or thin bare wire, and solder it at every hole it passes.
* Runs with a white line in the picture ("insulated wire" in the table) pass right beside 24 V or a motor wire. Use thin insulated wire there and solder it only at its ends and at pins. One piece straight from C6 to G1 is fine, nothing else joins on the way.
* Holes that are not in the table stay empty. After each run, check with the meter that it does not touch its neighbors.
* The perfboard has no print. Mark the sockets with a pen: EN at M9, VM at M4, D0 at X16, 5V at X10.

### Only for the PCB

Order it as in [ORDER.md](jlcpcb/ORDER.md). The tracks are already there, so only the parts and the wires W1 and up are left to solder.

## Test before the modules go in

XIAO, driver and U4 out of their sockets. No shunts on JP1 to JP4. Motor and encoder unplugged.

**Step 1, no power.** Meter on ohms. Black probe on GND (J1 pin 2) if nothing else is written.

| Measure | Expect |
|---|---|
| J1 pin 1 (24V) to GND | no short. Climbs while C1 charges and ends above 1 k |
| plus of C1 to GND | the same |
| U1 socket 5V to GND | no short, above 1 k |
| U1 socket 3V3 to GND | open. Goes to about 1 k or more, or lights the LED, only while the button is pressed |
| U1 socket 3V3 to the plus of C1, and to each pin of J2 | open. A beep means 24 V would reach the logic |
| U1 socket 5V to the plus of C1 | no beep |
| U1 socket D2 (DE) to GND | 10 k |
| U1 socket D1 (VSENSE) to GND | 9 to 10 k |
| U1 socket D0 (EN) to 3V3, and D8 (DIR) to 3V3 | 10 k each |
| U2 socket pins 2 and 3 (MS1, MS2) to 3V3 | 10 k each |
| each pin of U1, U2 and U4 to the pin next to it | no beep. Exceptions: U2 pins 5 and 6, U4 pins 2 and 3. A short chirp from VM to GND is C1 charging |

**Step 2, the plug alone.** Robot cable not in the board. Switch the 24 V on and measure in the plug, red probe on pin 1, black probe on pin 2.

| Measure | Expect |
|---|---|
| pin 1 to pin 2 | **+24 V**. If it shows -24 V, stop: the two wires are swapped |
| pin 3 to pin 2, and pin 4 to pin 2 | between 0 and 5 V. Never 24 V |

**Step 3, 24 V on the board, modules still out.** Switch off, plug in, switch on. With a bench supply set 24 V and a 0.2 A limit.

| Measure to GND | Expect |
|---|---|
| J1 pin 1 | 24 V |
| plus of C1, and U2 socket VM | 23.6 to 23.9 V |
| U3 pin 3 | 4.9 to 5.1 V |
| U1 socket 5V | 4.6 to 5.0 V |
| U1 socket D1 | 1.9 to 2.4 V |
| all other pins of the U1 socket, also 3V3 | 0 V. The XIAO makes the 3.3 V, and it is not in yet. If a pin shows more, stop and look for a bridge |

**Step 4, one module at a time.** Always switch off, wait 10 seconds, plug in, switch on.

1. XIAO in. 3V3 reads 3.2 to 3.4 V. U2 socket EN reads 3.3 V, so the driver will start switched off.
2. U4 in. Pin 8 reads 3.3 V, pin 3 reads below 0.4 V.
3. Set JP3 and JP4, then plug the driver in without the motor. Set the current limit as below.
4. Switch off, plug in the motor and the encoder, fit both JP1 shunts, and switch on.

## Set the current limit

Start with 1.2 A peak. Power on, motor unplugged. Measure from the metal of the small trimmer to GND and turn it slowly.

| Driver | Vref for 1.2 A | Rule |
|---|---|---|
| DRV8825 | **0.60 V** | peak current = 2 x Vref |
| A4988, sense resistors R068 | **0.65 V** | peak current = Vref / (8 x R) |
| A4988, sense resistors R100 | **0.96 V** | the same |
| A4988, sense resistors R050 | **0.48 V** | the same |
| TMC2209 BTT V1.3 | **1.2 V** | peak current = Vref |

Cheap A4988 modules use different sense resistors. Read the number on the two big ones first.
A driver without a heat sink gets hot above about 1.2 A. A heat sink may be 5 mm tall at most, because only 20 mm is free above the board.

## USB

**Unplug the robot cable (J1) before you plug in USB.** The 5 V pin of the XIAO is wired straight to its USB socket. With both supplies on, the board pushes about 4.6 V into the computer.
If you need USB and 24 V at the same time, use a USB cable or adapter with the VBUS wire cut.

USB alone is safe for flashing and for tests without the motor. The diode D3 keeps USB power out of the converter, and the supply reading shows 0 V.

## Common mistakes

* **Red to plus.** On this robot cable red is GND. Measure first.
* **Parts on the wrong side of the perfboard.** Row 01 at the bottom, column A on the left, then you see the parts side.
* **XIAO turned around.** Its USB socket points to the right edge, D0 sits in X16 and 5V in X10. The wrong way round, 5 V reaches a signal pin and can destroy the XIAO.
* **Driver turned around.** Match the EN and VM print on the board with the labels on the module. On the perfboard EN is hole M9 and VM is hole M4. Do not go by the trimmer: it sits at the EN end on a DRV8825 and at the other end on an A4988.
* **Motor plugged or unplugged under power.** This kills the driver. Switch off first.
* **JP4 fitted with a TMC2209.** The driver does not run.
* **Current limit not set.** Too high overheats the driver, too low loses steps.
* **Diode or C1 the wrong way round.** Band to the square pad, plus to the plus sign.
* **LED stays dark.** Turn it around, the short leg goes to the square pad.
* **No answer on RS485.** Swap A and B with JP1. Check id 9 and 115200 baud.
* **Camera board left on a XIAO S3 Sense.** It is too tall for the box. Take it off.
* **Button held during power-up.** An ESP32-C3 then waits for new firmware instead of starting.
* **Solder bridge between neighbor holes.** The free gap is only 0.5 mm. Check with the meter.

## Design notes

Checked by calculation and by reading the files back, not by measurement.

* **At boot:** the driver is off (10 k pull-up on EN) and the bus is quiet (10 k pull-down on DE). The boot text of the ESP32 on TX does not reach the bus. The strap pins D0 and D8 of the C3 are held high.
* **Supply:** 24 V gives 2.18 V at D1, 28.8 V gives 2.62 V. The clamp D2 starts to conduct above about 31 V and sits right at the driver. In a strong spike (13 A) it still lets 45.7 V through. A DRV8825 stands that (47 V). An A4988 (35 V), a TMC2209 (28 V) and the converter (36 V) do not, so never plug the supply or the motor in or out under power.
* **24 V and logic:** no logic pad sits in the hole next to a 24 V supply pad. The smallest gap between the two on the PCB is 1.1 mm.
* **Fuse:** F1 holds 1.1 A at 20 C and about 0.8 A at 50 C. The design stays at or below 0.6 A on average.
* **Copper:** 1.5 mm tracks for 24 V, GND and motor (3.2 A for a 10 C rise), 0.8 mm for signals. Smallest gap 0.54 mm, between neighbor pads.
* **Height:** the tallest parts are F1 and C1 with 17.6 mm. The solder side needs 3.5 mm.
* **Encoder pull-ups:** this board has none for SDA and SCL. The encoder board must have them (Adafruit 6357: 10 k). On another AS5600 board measure SDA to VCC and SCL to VCC. If it is open, add 4.7 k from each to VCC on the encoder board.
* **For the box:** seen from the component side, measured from the lower left corner. The center of the USB socket is 33.9 mm up the right edge and 13.9 mm above the board. The socket ends about 1 mm inside the board edge, so the window must let the plug pass: about 13 x 8 mm. The LED is 7.2 mm up the right edge, lies on the board and stands 0.8 mm out over the edge. The button is at 52.8, 21.2 mm.
* **Reversed supply:** D1 blocks it. But the RS485 wires would then sit far below the board's GND, which can damage U4. That is why the JP1 shunts go on last.
* **RS485 receive line:** U4 lets RX float while it sends, so the firmware must switch on the internal pull-up of RX.
* **D9:** the button shorts this pin to GND, so the firmware may only pull it low or let it float.
