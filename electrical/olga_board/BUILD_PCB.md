# Build the OLGA board as a PCB

> **Designed, not built, not tested.** The numbers on this page are calculated or come from datasheets.

You order the bare board, then you solder 31 parts and 8 wires by hand. All parts have legs, nothing is smaller than a small resistor. The copper tracks are already on the board, so this is the easier way. No PCB service? Build the [same board on a perfboard](BUILD_PERFBOARD.md).

[What it does, plugs, jumpers](README.md) · [Parts list](../../bom/README.md#controller-board) · [Schematic](docs/schematic.png) · [3D model](3d/README.md)

![The bare board from the parts side](docs/board_top.png)

## What you need

<!-- parts -->
| List no. | Part | For one board | Order number |
|---|---|---|---|
| E01 | XIAO ESP32-S3, no header soldered | 1 | [DigiKey 1597-113991114-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991114/19285530), Seeed 113991114 |
| E03 | Bare controller board, 5 pieces | 1, sold as 5 | [JLCPCB](https://cart.jlcpcb.com/quote), see [below](#order-the-bare-board) |
| E05 | U1: low socket strip 1 x 7 | 2 | [DigiKey 612-SLW-107-01-T-S-ND](https://www.digikey.ca/en/products/detail/samtec-inc/SLW-107-01-T-S/1104829), Samtec SLW-107-01-T-S |
| E06 | U2: CAN chip MCP2562-E/P | 1 | [DigiKey MCP2562-E/P-ND](https://www.digikey.ca/en/products/detail/microchip-technology/MCP2562-E-P/4079966), Microchip MCP2562-E/P |
| E07 | U3: 24 V to 5 V converter, 1 A | 1 | [DigiKey 1951-2747-ND](https://www.digikey.ca/en/products/detail/traco-power/TSR-1-2450/9383780), Traco TSR 1-2450 |
| E08 | U4: RS485 chip, 3.3 V | 1 | [DigiKey 296-14047-5-ND](https://www.digikey.ca/en/products/detail/texas-instruments/SN75HVD12P/522599), Texas Instruments SN75HVD12P |
| E09 | J1: JST XH header, 4 pins, upright | 1 | [DigiKey 455-B4B-XH-A-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B4B-XH-A/1651047), JST B4B-XH-A |
| E10 | J2: JST XH header, 6 pins, upright | 1 | [DigiKey 455-B6B-XH-A-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B6B-XH-A/1000381), JST B6B-XH-A |
| E12 | JST XH plug housing, 4 pins | 1 | [DigiKey 455-2267-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-4/683353), JST XHP-4 |
| E13 | JST XH plug housing, 6 pins | 1 | [DigiKey 455-2218-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-6/1651016), JST XHP-6 |
| E15 | JST XH lead, contact crimped on both ends | 6 | [DigiKey 455-3241-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/ASXHSXH22K305/6684932), JST ASXHSXH22K305 |
| E16 | F1: resettable fuse | 1 | [DigiKey RUEF135HF-ND](https://www.digikey.ca/en/products/detail/littelfuse-inc/RUEF135/5016005), Littelfuse RUEF135 |
| E17 | D1: Schottky diode 60 V 2 A | 1 | [DigiKey SB260-E3/54GICT-ND](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198), Vishay SB260-E3/54 |
| E18 | D2: spike clamp P6KE30A | 1 | [DigiKey P6KE30ALFCT-ND](https://www.digikey.ca/en/products/detail/littelfuse-inc/P6KE30A/285938), Littelfuse P6KE30A |
| E19 | D3: Schottky diode 40 V 1 A | 1 | [DigiKey 1801-1N5819CT-ND](https://www.digikey.ca/en/products/detail/taiwan-semiconductor-corporation/1N5819/7357079), Taiwan Semiconductor 1N5819 |
| E20 | C1: capacitor 100 uF 50 V, low ESR | 1 | [DigiKey P14454-ND](https://www.digikey.ca/en/products/detail/panasonic-electronic-components/EEU-FR1H101/2433588), Panasonic EEU-FR1H101 |
| E21 | C2, C3: ceramic capacitor 100 nF 50 V | 2 | [DigiKey BC3324-ND](https://www.digikey.ca/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506), Vishay K104K15X7RF53L2 |
| E22 | DIP-8 socket | 2 | [DigiKey A120347-ND](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/1-2199298-2/5022039), TE 1-2199298-2 |
| E23 | Pin strip 1 x 40 | 1 | [DigiKey S1012EC-40-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PREC040SAAN-RC/2774814), Sullins PREC040SAAN-RC |
| E24 | Jumper shunt | 4 | [DigiKey S9337-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/QPC02SXGN-RC/2618262), Sullins QPC02SXGN-RC |
| E25 | R1, R4, R5: resistor 4.7 k | 3 | [DigiKey CF14JT4K70CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428), Stackpole CF14JT4K70 |
| E26 | R2: resistor 470 ohm | 1 | [DigiKey CF14JT470RCT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT470R/1741440), Stackpole CF14JT470R |
| E27 | R6: resistor 1 k | 1 | [DigiKey CF14JT1K00CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT1K00/1741314), Stackpole CF14JT1K00 |
| E28 | R3, R9, R10: resistor 10 k, small | 3 | [DigiKey CF18JT10K0CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT10K0/1741566), Stackpole CF18JT10K0 |
| E29 | R7, R8: resistor 120 ohm, small | 2 | [DigiKey CF18JT120RCT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT120R/1741576), Stackpole CF18JT120R |
| E30 | SW1: push button | 1 | [DigiKey SW400-ND](https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150), Omron B3F-1000 |
| E31 | LED1: red LED 3 mm | 1 | [DigiKey TLLR4400-ND](https://www.digikey.ca/en/products/detail/vishay-semiconductor-opto-division/TLLR4400/4074716), Vishay TLLR4400 |
| E32 | Q1: P-channel MOSFET 55 to 60 V, 19 A or more | 1 | [DigiKey FQP27P06-ND](https://www.digikey.ca/en/products/detail/onsemi/FQP27P06/965349), onsemi FQP27P06 |
| E33 | R11: resistor 1 ohm 1 W, wirewound | 1 | [DigiKey 13-KNP1WSJT-52-1RCT-ND](https://www.digikey.ca/en/products/detail/yageo/KNP1WSJT-52-1R/9119596), Yageo KNP1WSJT-52-1R |
| E34 | Z1: zener diode 15 V 0.5 W | 1 | [DigiKey 1N5245BFS-ND](https://www.digikey.ca/en/products/detail/onsemi/1N5245B/977604), onsemi 1N5245B |
| E40 | Hook-up wire, solid, 22 AWG | 1 roll | [DigiKey 1528-1752-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/290/6226989), Adafruit 290 |
<!-- /parts -->

You also need one part that does not sit on the board: the one-time thermal fuse E105 (SETfuse C2) for the robot lead. Order it with the board parts. To make this lead you also need long nose pliers, shrink sleeve and polyimide tape (E95).

Other shops and second choices are in the [parts list](../../bom/README.md#controller-board). Three warnings:

* **R11 must be wirewound.** The first pulse of the brake is too much for a film resistor.
* **U2 must be an MCP2562.** An MCP2551 or MCP2561 sends 5 V into the XIAO and destroys it.
* **C1 must be an 8 mm can.** A 10 mm can is too high for the hands.

**Tools:** soldering iron, solder **with lead** (63/37 or 60/40), flux, side cutters, tweezers, multimeter with beeper and diode test, a small screwdriver, a bench supply with a current limit, a USB-C data cable. Order numbers: E52 to E60 in the [parts list](../../bom/README.md).

* **Why solder with lead?** The low sockets of the XIAO do not stand the heat of lead-free solder. Open a window and wash your hands afterwards.
* **Why a bench supply?** Test 5 cannot be done without a current limit, and tests 3 and 4 are much safer with one.

## Order the bare board

JLCPCB sells five boards as the smallest order. With the cheapest delivery to Canada that was about US$3.50 before tax on 2026-12-25. <!-- source: jlcpcb/ORDER.md -->

1. Download [olga_board_gerbers.zip](jlcpcb/olga_board_gerbers.zip). Do not unpack it.
2. Open https://cart.jlcpcb.com/quote and add the file.
3. Check that the page reads **70 x 50 mm** and **2 layers**, and that the preview looks like the picture above.
4. Set these options and leave all others as they are:

| Option | Pick |
|---|---|
| Base material | FR-4 |
| Layers | 2 |
| Dimensions | 70 x 50 mm |
| PCB quantity | 5 |
| Delivery format | Single PCB |
| PCB thickness | 1.6 mm |
| PCB color | Green |
| Surface finish | **HASL (with lead)**. The form may start on another one |
| Outer copper weight | 1 oz |
| PCB assembly | **off** |

5. Pick the delivery, check the total and order.

**Nothing is assembled at the factory.** You solder all parts yourself. The part list and the position file in the `jlcpcb` folder are only for assembly, you do not need them. All prices and reasons are in [ORDER.md](jlcpcb/ORDER.md). There you also find how to get the 8 wires printed as copper. If you do that, leave step 1 out.

**When the boards arrive,** use the beeper on one of them: A5 to A6 and A14 to A6 must not beep.

## Before you solder

* **Names of the holes.** Letters A to X run from left to right, numbers 1 to 18 from the bottom to the top. You look at the parts side, the plugs J1 and J2 are on the left. `A1` is the lower left hole. The board carries most letters and numbers in white print. A hole has the same name on both sides.
* **Square pad** = pin 1, or the band of a diode, or plus.
* All parts sit on the side with the white print. You solder on the other side.
* Set the iron to about 330 °C, a usual value for solder with lead. Heat pad and leg together, 1 to 2 seconds, then add solder.
* **Cut every leg to 2 mm** below the board as you go. Only 3 mm are free there in the hands.
* Lowest parts first. So every part lies flat when the board is upside down.
* A pin does not go in? The end pins of J1 and J2 and the legs of Q1 are tight. Do not push hard. Open this hole to 1.1 mm with the drill bit between your fingers, then check that the copper ring still holds.
* Try the bare board in the gripper **before** you solder: it must slide or drop into its place without force. Outline 70 x 50 mm, thickness 1.6 mm.
* No strong closing springs in your gripper? Then leave out Q1, R9, R10, R11 and Z1. Both OLGA hands have such springs, so **fit them**.

In the pictures orange is new, gray is already there. The small picture shows the joints from below, so left and right are swapped.

## Step 1: Eight wires

Insulated solid wire, 22 AWG, on the parts side. Strip about 4 mm at each end. The wires lie flat and straight on the board. Keep W1 very straight: later J1 and J2 stand right beside it.

![Step 1: the eight wires W1 to W8 on the parts side](docs/pcb_step_1.png)

<!-- step 1 -->
| Wire | From | To | Length | Beep between |
|---|---|---|---|---|
| W1 | C4 | C16 | 30 mm | C3 and T18 |
| W2 | L1 | L9 | 20 mm | A6 and A12 |
| W3 | D5 | D9 | 10 mm | A10 and M2 |
| W4 | I5 | I9 | 10 mm | A11 and M3 |
| W5 | F6 | F8 | 5 mm | G6 and M8 |
| W6 | L10 | O10 | 8 mm | F10 and P3 |
| W7 | Q1 | Q5 | 10 mm | S7 and P1 |
| W8 | Q11 | V11 | 13 mm | M4 and V7 |
<!-- /step 1 -->

Put the probes on the two holes in the last column. They are joined only through this wire, so no beep means a bad joint.

## Step 2: Resistors

Measure every resistor before you solder it. The color rings are easy to misread. R3, R7, R8, R9 and R10 are the small size (1/8 W).

Solder **R11 last**. Its body stays **2 mm above the board**, because it gets warm. Put a strip of card, 2 mm thick, under it while you solder, then pull the card out. Keep this gap free: later a strip of tape goes through it and holds the thermal fuse.

![Step 2: places of the resistors R1 to R11](docs/pcb_step_2.png)

<!-- step 2 -->
| Part | Value | Holes | How it goes in | Meter |
|---|---|---|---|---|
| R1 | 4k7 | T18 and W18 | flat, no direction | T18 to W18: 4.7 k |
| R2 | 470R | W16 and S16 | flat, no direction | W16 to S16: 470 ohm |
| R3 | 10k | R8 and W8 | flat, no direction | R8 to W8: 10 k |
| R4 | 4k7 | Q14 and T14 | flat, no direction | Q14 to T14: 4.7 k |
| R5 | 4k7 | W12 and S12 | flat, no direction | W12 to S12: 4.7 k |
| R6 | 1k | S2 and S5 | flat, no direction | S2 to S5: 1 k |
| R7 | 120R | K7 and K10 | flat, no direction | K7 to K10: 120 ohm |
| R8 | 120R | K2 and K6 | flat, no direction | K2 to K6: 120 ohm |
| R9 | 10k | G16 and E16 | flat, no direction | G16 to E16: 10 k |
| R10 | 10k | S17 and X17 | flat, no direction | S17 to X17: 10 k |
| R11 | 1R 1W | P17 and P12 | body 2 mm above the board, solder it last | P17 to P12: about 1 ohm |
<!-- /step 2 -->

## Step 3: Diodes and fuse

A diode lets current through in one direction only. The **band** on its body goes to the hole with the red ring. Z1 and D3 are both small: read the print with a phone camera.

Use the diode test of the meter. A good diode shows a voltage one way and nothing the other way. The voltages in the table are what meters usually show, not values from a datasheet.

Measure the glass body of Z1 before you bend its legs. If it is longer than 4.1 mm, do not lay it flat, the glass can crack at the bends. Stand it upright in G14 instead, band down, and put a thin sleeve on the long leg that goes over to E14.

Bend the legs of the fuse F1 by 90 degrees and lay its disc flat on the board. It covers the holes D1 to H4.

![Step 3: places of Z1, D3, D1, D2 and F1, the bands are marked](docs/pcb_step_3.png)

<!-- step 3 -->
| Part | Value | Holes | How it goes in | Meter |
|---|---|---|---|---|
| Z1 | 15 V zener | G14 and E14 | band at G14. The smallest diode, glass, print 5245B | diode test, red on E14, black on G14: 0.5 to 0.8 V. Swapped: nothing |
| D3 | 1N5819 | W10 and S10 | band at W10. Black, print 1N5819 | diode test, red on S10, black on W10: 0.1 to 0.4 V. Swapped: nothing |
| D1 | SB260 | A17 and F17 | band at A17. Thick, print SB260 | diode test, red on F17, black on A17: 0.1 to 0.4 V. Swapped: nothing |
| D2 | P6KE30A | D15 and D11 | band at D15. Thick, print P6KE30A | diode test, red on D11, black on D15: 0.4 to 0.8 V. Swapped: nothing |
| F1 | RUEF135 | C1 and C3 | no direction. Bend the legs by 90 degrees, disc flat, towards column X | C1 to C3: beep |
<!-- /step 3 -->

## Step 4: Button, brake transistor, small capacitors, light

Solder in the order of the table.

**Q1, the brake transistor:**

1. Hold it with the print towards you and the legs down. Now the left leg is the one for O17.
2. Hold the legs with pliers beside the black body. Bend them by 90 degrees towards the **print**, about 3 mm from the body.
3. Lay it on its print. The **metal side looks up**, the body points to column A.
4. The edge of Q1 beside row 18 must not reach the middle of the holes in row 18. In OLGA Link the cam disc turns there, with only about 0.9 mm of air.
5. Later, let no metal touch the metal side. It is joined to the middle leg.

**C2** may be up to 2.6 mm thick. Its flat sides look at the two sockets that come next. **LED1** stands upright on the board.

![Step 4: places of SW1, Q1, C2, C3 and LED1](docs/pcb_step_4.png)

<!-- step 4 -->
| Part | Value | Holes | How it goes in | Meter |
|---|---|---|---|---|
| SW1 | B3F-1000 | T5, W5, T3, W3 | fits only this way round or turned by 180 degrees | T5 to T3: beep only while you press |
| Q1 | FQP27P06 | O17, O16, O15 | **metal side up**, body towards column A. Left leg in O17, middle leg in O16, right leg in O15 | diode test, red on O16, black on O15: 0.4 to 0.8 V. O17 to O16 and O17 to O15: no beep |
| C2 | 100nF | O5 and N5 | no direction. Upright, in the middle of the gap between U2 and U4 | O5 to N5: no beep |
| C3 | 100nF | V6 and W6 | no direction. Lean it 0.1 mm towards the button | V6 to W6: no beep |
| LED1 | red 3 mm | T2 and U2 | short leg in T2, stands upright | diode test, red on U2, black on T2: it glows a little |
<!-- /step 4 -->

## Step 5: Sockets, pin strips and plugs

1. **U2 and U4:** solder the two sockets, not the chips. The notch looks towards row 1 on both. Push the sockets 0.1 to 0.2 mm away from C2 before you solder.
2. **U1:** put both strips in and hold them with tape. Solder one pin of each, look from the side, then solder the rest. Not longer than 3 seconds per pin.
3. **JP1 to JP3:** cut the pieces from the 40 pin strip. JP1 is made of two pieces of 2 pins.
4. **J1 and J2:** only 0.3 mm of air is between them. Solder one pin of each, look from the side, then solder the rest. The side with the two slots looks to the left edge.

![Step 5: places of the sockets, the jumpers and the two plugs](docs/pcb_step_5.png)

<!-- step 5 -->
| Part | Value | Holes | How it goes in |
|---|---|---|---|
| U2 | MCP2562-E/P | P1, P2, P3, P4, M4, M3, M2, M1 | socket, notch towards row 1 |
| U4 | SN75HVD12P | P6, P7, P8, P9, M9, M8, M7, M6 | socket, notch towards row 1 |
| U1 | XIAO ESP32-S3 | R7 to X7, R13 to X13 | two low strips, holes R7 to X7 and R13 to X13 |
| JP1 | 2 x 2 pins | G6, H6, G7, H7 | block of 2 x 2 pins, short ends down |
| JP2 | 2 pins | J9 and J8 | 2 pins, short ends down |
| JP3 | 2 pins | J6 and J5 | 2 pins, short ends down |
| J1 | JST XH 4 upright | A5 to A8 | 4 pins, side with the two slots towards column A. Pin 1 is A5 |
| J2 | JST XH 6 upright | A10 to A15 | 6 pins, side with the two slots towards column A. Pin 1 is A10 |
<!-- /step 5 -->

**Check with the beeper:** each pin of U1, U2 and U4 with the pin next to it. No beep. The one exception is U4: P7 and P8 are joined on purpose. J3 (R15 to U15) and TP1 (U14) stay empty.

## Step 6: Converter and large capacitor

1. **U3, the converter:** the face with the print looks towards column A.
2. **C1, the large capacitor:** the long leg is plus and goes into I13. The stripe on the can marks minus. Bend the legs by 90 degrees and lay the can flat towards column X, between Q1 and the wire W6. **Turned round, it can burst.**

![Step 6: places of U3 and C1, pin 1 and plus are marked](docs/pcb_step_6.png)

<!-- step 6 -->
| Part | Value | Holes | How it goes in |
|---|---|---|---|
| U3 | TSR 1-2450 | F12, F11, F10 | marked face towards column A, pin 1 in F12 |
| C1 | 100uF 50V | I13 and I11 | long leg (plus) in I13, short leg in I11. Bend the legs by 90 degrees, can flat, towards column X |
<!-- /step 6 -->

## Step 7: Pins for the XIAO

The XIAO comes without pins. The low sockets need **short** pins below it.

1. Cut two pieces of 7 pins from the pin strip.
2. Push their **short** ends into the two strips of U1.
3. Lay the XIAO on the long ends. The USB socket looks to the **right edge**, D0 is over X13, 5V is over X7. Turned round, the XIAO is destroyed at the first power-on.
4. Solder the 14 pins on the top of the XIAO and cut the long ends flush.
5. The plastic of the pins must sit flat on the sockets. If not, cut 0.2 mm off the short ends. They are 3.05 mm long and the sockets take 2.2 to 2.9 mm.
6. **Pull the XIAO out again.** U2 and U4 stay out too. They go in during test 4.

If you have the XIAO S3 Sense, take its camera board off. It is too tall.

![Step 7: how the XIAO and the chips U2 and U4 sit on the board](docs/pcb_step_7.png)

## Make the two plugs

You need them for the tests, and later for the hand.

1. Cut five of the crimped leads (E15) in half. That gives ten wires with a contact on one end.
2. **Find pin 1.** Push the empty housing into its header on the board. It fits only one way round. Put a pen mark on the end that sits beside the square pad, that is the end close to row 1. Pull the housing off again.
3. Push four wires into the 4 pin housing (J1, robot) and six into the 6 pin housing (J2, motor) until they click. Pull each wire once.
4. All wires are black. Mark each one with its pin number at both ends.
5. Check with the beeper: every contact beeps with its own wire and with no other.
6. Put tape over the free ends. They must not touch each other.

| Plug | Pin 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| J1 robot | +24 V | GND | A | B | | |
| J2 motor | CAN H | CAN L | GND | GND | +24 V | +24 V |

**The motor plug counts from the bottom.** A mirrored plug puts 24 V on the data wires and can kill the motor. Leave the wires long now. The build guide of your hand says how long they must be and where they are soldered on. In the robot cable **red is GND**, so wire by pin number.

**The thermal fuse comes later.** For the bench tests you clip the supply straight to wire 1. When you make the robot lead for the hand, the one-time thermal fuse goes between wire 1 and the gray robot wire. It opens when you solder too long, so follow [The thermal fuse in the robot lead](README.md#the-thermal-fuse-in-the-robot-lead).

## Load the firmware

Do this on the desk, with the XIAO **out of the board**. Then a mistake in the board cannot reach your computer.

1. Follow [Flash it](../../software/firmware_ak/README.md#1-flash-it).
2. Type `version` in the serial monitor. The XIAO answers with its firmware.
3. Unplug the USB cable.

## First power-on, without the motor

> [!WARNING]
> Switch off and wait 10 seconds before you plug anything in or out. Never plug in a normal USB cable while J1 is connected: the board would push current into your computer.

XIAO, U2 and U4 are out. No shunts on the jumpers. The motor is not connected.

The tests have the same numbers as the steps on the [overview page](README.md#first-power-on-in-safe-steps). **Test 2** needs the robot cable, so it comes later. Here you use the bench supply:

1. Clip plus to wire 1 of the J1 plug and minus to wire 2.
2. Set 24 V and a limit of 0.1 A. Measure in the plug before you push it in: **+24 V from pin 1 to pin 2**. Minus means that the wires are swapped.
3. Write the voltage down. This is your number of test 2.

Stop when a number is wrong. Find the reason first, do not turn the limit up.

<!-- test 1 -->
### Test 1: no power

Meter on ohms, black probe on GND (J1 pin 2) if nothing else is written.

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
<!-- /test 1 -->

<!-- test 3 -->
### Test 3: 24 V on the board, modules still out

Switch off, plug in, switch on. Better with a bench supply: 24 V, 0.1 A limit.

| Measure to GND | Expect |
|---|---|
| J2 pins 5 and 6 | 0.1 to 0.4 V less than the number of test 2 |
| U3 pin 3, and U2 socket pin 3 | 4.9 to 5.1 V |
| U1 socket 5V | 4.6 to 5.0 V |
| U1 socket D1 | the number of test 2 divided by 11, 10 % more or less. 24 V gives 2.0 to 2.4 V |
| U1 socket D0 | 0.0 V. If it shows more and the supply sits in its current limit, Q1 is broken or turned around |
| all other pins of the U1 socket and all pads of J3 | 0 V. The XIAO makes the 3.3 V, and it is not in yet |
| Q1 | stays cold |
<!-- /test 3 -->

<!-- test 4 -->
### Test 4: one module at a time

Always switch off, wait 10 seconds, plug in, switch on.

1. XIAO in. 3V3 reads 3.2 to 3.4 V.
2. U4 in. Pin 8 reads 3.3 V, pin 3 reads below 0.4 V.
3. U2 in, shunt on JP3. Pin 3 reads 5 V, pin 5 reads 3.3 V, pin 8 reads 0 V. J2 pins 1 and 2 read about 2.5 V each.
4. Both JP1 shunts on.
<!-- /test 4 -->

<!-- test 5 -->
### Test 5: the brake, without a motor

Robot plug out, motor unplugged. Connect a bench supply to the motor header, plus to J2 pin 6 and minus to J2 pin 3. The easy way: plug the board end of the motor lead into J2 and clip the supply to its free end. Set **0.3 A** first, start at 0 V and turn the voltage up slowly to 8 V at most. It takes a few seconds, not minutes.

| Watch | Expect |
|---|---|
| supply | goes into its current limit somewhere between 2 and 5 V and stays there |
| U1 socket D0 to GND | about 0.3 V |
| Q1 | gets warm (about 1 W) |

If the supply reaches 8 V without current, the brake does not work: check Q1, R9 and Z1.
<!-- /test 5 -->

For this test the easy way is the 6 pin plug you made: clip plus to wire 6 and minus to wire 3. Then take it out again.

### Ask the board

For this you need a USB cable **with its 5 V wire cut**.

1. Leave the bench supply on J1, 24 V, limit 0.1 A. XIAO, U2 and U4 are in, nothing is on J2.
2. Connect the USB cable and open the serial monitor.
3. Type `status`. It must show about 24 V and a brake current of 0.00 A. A message about the missing motor is normal.

Write your numbers into the sheet of [test T05](../../tests/protocols/1_before_power.md#t05-board-on-the-bench).

## Still to do: robot, motor, springs

| Test | What | When |
|---|---|---|
| [Test 2](README.md#first-power-on-in-safe-steps) | the robot plug alone, before it goes into the board. First beep through the thermal fuse, pin 1 to gray | when the robot cable is soldered to its plug |
| [Test 6](README.md#first-power-on-in-safe-steps) | the motor lead: which contact is plus | **before the motor is plugged in for the first time.** Plus and minus swapped kills it |
| [Test 7](README.md#first-power-on-in-safe-steps) | the brake with springs, first with one weak spring | when the hand is built |

Nobody has run test 7 yet. Until it has passed, treat an open hand as if it had no brake. Even with a good brake an open powered hand can snap shut in about 0.2 s when the motor driver fails. Keep your hands away from it. The board page lists all [known limits](README.md#known-limits-and-the-next-board-version).
<!-- source: mechanical/link/DESIGN.md line 18 (0.1 to 0.3 s), README.md What the brake does not stop -->

Jumpers for normal use: JP1 with two shunts, G6 to H6 and G7 to H7. JP2 empty. JP3 as the [jumper table](README.md#jumpers) says.

## Put it into the hand

The USB socket looks to the window in the side of the foot. If you see no socket in the window, the board is turned round. In both hands the plugs go in **before** the board is in its place.

Then bind the thermal fuse onto R11, also while the board is still outside. The [board page](README.md#the-thermal-fuse-in-the-robot-lead) shows how. A fuse that hangs loose does not notice a hot R11. Its bent lead must not reach the middle of the holes in row 18: in OLGA Link the cam disc turns there.

![OLGA Link from the rear without its door, the board lies in its rails](../../docs/img/board_in_link.jpg)

**OLGA Link:** the board slides in from the rear and has no screws.

1. Cover plugs and sockets with tape. Spray clear varnish on a strip 10 mm wide along the edge beside row 18 and let it dry. The cam disc turns close to this edge.
2. Hold the board behind the shell. Push both plugs in, the robot plug is the one at the rear.
3. Bind the thermal fuse onto R11.
4. Slide the board into its rails and lay the wires flat above the plugs.
5. Put the rear door on last. Its ribs hold the board.

![OLGA Rail from below without the robot plate, the board is held by four small screws](../../docs/img/board_in_rail.jpg)

**OLGA Rail:** the board comes from below, through the foot.

1. Push both plugs in while the board is still outside. Later there is no room.
2. Bend the wires flat right above the plugs. Only about 5 mm are free there.
3. Bind the thermal fuse onto R11.
4. Push the board up onto its four posts.
5. Fix it from below with four M2 x 6 screws for plastic (list no. S22). Stop when they are snug.

The full steps are in [Build OLGA Link](../../mechanical/link/BUILD.md) and [Build OLGA Rail](../../mechanical/rail/BUILD.md), step "Board" and step "Cable and board".

## Common mistakes

* **Red to plus.** In the robot cable red is GND and gray is +24 V. Measure first.
* **XIAO turned round.** USB to the right edge, D0 in X13, 5V in X7.
* **U2 and U4 swapped or turned.** Both have 8 legs. U2 (CAN) is the lower one, U4 (RS485) sits above it. Both notches look towards row 1.
* **Q1 with the metal side down.** Then its legs are in the wrong order.
* **C1 or a diode turned round.** The red rings in the pictures show the marked side.
* **R2 and R1 mixed up.** R2 is 470 ohm, R1 is 4.7 k. Swapped, the XIAO gets far too much voltage on D1.
* **Solder bridge between two neighbor holes.** The gap is only 0.5 mm. Look with a phone camera, then use the beeper.
* **Thermal fuse opened by the soldering iron.** The board stays dark and pin 1 of the robot plug shows 0 V. Beep from pin 1 to the gray wire.
* **Motor plugged or unplugged under power.** Switch off first and wait 10 seconds.
* **No answer from the robot.** A and B may be the other way round. Turn both shunts on JP1, see the [jumper table](README.md#jumpers).
