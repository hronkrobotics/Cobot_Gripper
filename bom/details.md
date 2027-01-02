# Parts and prices: the details

You do not need this page to order. The lists are here: [OLGA Link](OLGA_LINK.md) · [OLGA Rail](OLGA_RAIL.md) · [OLGA Iris](OLGA_IRIS.md) · [Board](BOARD.md) · [Tools](TOOLS.md).

**CAD and design complete, initial prototyping underway.** Prices come from shop pages and are in Canadian dollars, for delivery to Canada. The numbers in brackets, like CU04, are the line numbers in the spreadsheet files and in the build guides.

[Before you order](#check-these-before-you-order) · [What to pick](#what-to-pick-on-the-page) · [Where the money goes](#where-the-money-goes) · [Cheapest way](#the-cheapest-way) · [Options](#options) · [Tools and tests](#more-tools) · [Notes on single parts](#notes-on-single-parts) · [Left over](#what-is-left-over) · [Bought grippers](#compared-with-bought-grippers) · [How sure is this](#how-sure-is-this) · [Files](#files)

## Check these before you order

1. **The metal parts wait.** Print the [test coupon](../mechanical/print_coupon/README.md) and all plastic parts first. For OLGA Link order the Cam Disc (CU04) as the very last part, when the printed cam has run freely.
2. **Motor (MO01).** Take V3.0 and KV75. The old AK45-10 looks alike and is still sold. A new motor needs the setup adapter (MO02) once. Order both together, alone the adapter costs C$43 of delivery.
3. **The Motor Plate waits for the motor.** In the maker CAD the first 3 mm of the holes in the front ring have no thread. Measure yours first.
4. **Axle pins (SP03 to SP06).** Buy g6, not the usual m6 dowel pins. An m6 pin can be up to 0.023 mm too big for the bearing (calculated).
5. **Bearings (SP01, SP02, SP25, SP33, SP34).** Most sellers do not state the play. Turn each bearing by hand and measure the outside before you glue it in. The two cam bearings (SP02) must be 13.00 mm or a little less.
6. **Shims (SP11, SP12).** Only a few packs were left. If 5 x 7 x 0.5 is sold out, take 5 x 8 x 0.5 from the same page, press one on and turn the bearing. It must not rub.
7. **Loctite 638 (SP19).** It carries the grip force of OLGA Rail and OLGA Iris and holds the pins of OLGA Link, so buy the original.
8. **Rails (MO04).** Rail and block must come from one maker. The AliExpress page opens on a block without a rail.
9. **Robot cable (E36 or E37).** Look at the plug on your robot first. Wire by pin number, never by color: in the Same Sky cables **red is GND and gray is +24 V**.
10. **Bare board (E03).** The files and the order page are explained in [ORDER.md](../electrical/olga_board/jlcpcb/ORDER.md).
11. **Springs of OLGA Iris (SP32).** Order them early. Measure the free angle and the outside of one spring before you print the body, the slots for its legs depend on them.

### Metal parts made to order

Drawings, finish, price guess for each part and how to fill in the order page: [Order the metal parts](../mechanical/ORDER_METAL.md). Nobody has sent the files to a shop yet.

## What to pick on the page

The price on the list is for the choice named here.

<!-- pick -->
| Part | Shop | Pick this |
|---|---|---|
| Bare board, made from our files (E03) | JLCPCB | X 70, Y 50, quantity 5, 2 layers, 1.6 mm, HASL (with lead) |
| Motor CubeMars AK45-10, with driver (MO01) | CubeMars | Model AK45-10 V3.0; Driver Board: CAN FD (the button CAN is gray and cannot be picked, same price) |
| Linear rail MGN9, 150 mm, with one MGN9C block (MO04) | West3D | MGN9C, 1R, 150 mm |
| Rack, module 1, 78 mm long, three side holes (MO06) | JLCMC | S45C, Blackened, L Size Specification Type, HRC40~45, module 1.0, ZD, L 78, A 7, B 32, C 32 |
| Pinion, module 1, 24 teeth, bore 12 mm (MO07) | JLCMC | S45C, Blackened, Round Hole Type, HRC40~45, 1.0, 24, B10, shape A, P12 |
| Gear, module 1.5, 18 teeth, 15 mm wide, bore 12 mm (MO08) | JLCMC | S45C, Blackened, Round Hole Type, HRC40~45, 1.5, 18, B15, shape A, P12 |
| Axle pin 8 x 24 mm, hardened, g6 (not m6) (SP03) | JLCMC | Material SUJ2; Surface treatment Hard Chrome Plating; D 8; L 24 |
| Axle pin 8 x 12 mm, hardened, g6 (not m6) (SP04) | JLCMC | Material SUJ2; Surface treatment Hard Chrome Plating; D 8; L 12 |
| Axle pin 5 x 36 mm, hardened, g6 (not m6) (SP05) | JLCMC | Material SUJ2; Surface treatment Hard Chrome Plating; D 5; L 36 |
| Axle pin 5 x 10 mm, hardened, g6 (not m6) (SP06) | JLCMC | Material SUJ2; Surface treatment Hard Chrome Plating; D 5; L 10 |
| Rubber strip, 1.6 mm thick, self adhesive (SP16) | McMaster-Carr | Durometer 60A (Medium Hard) |
| Nitrile gloves (E106) | McMaster-Carr | your size, for example L (9) |
| Flat steel bar, 25 x 25 x 150 mm (E84) | McMaster-Carr | length 1/2 ft |
<!-- /pick -->

**AliExpress:** most pages open on another size or color. Pick the size and the pack that the list names. If you are not sure, look here:

<details>
<summary>Show the choice for every AliExpress part</summary>

<!-- pick_ali -->
| Part | Buy here | Or here |
|---|---|---|
| XIAO ESP32-S3, no header soldered (E01) | - | 1pc |
| U4: RS485 chip, 3.3 V (E08) | - | MAX3485CPA |
| J1: JST XH header, 4 pins, upright (E09) | - | XH 2.54mm + 30CM + 4P |
| JST XH plug housing, 4 pins (E12) | - | XH 2.54mm + 30CM + 4P |
| F1: resettable fuse, 30 V, 1.35 A (E16) | - | RUEF135 30V 1.35A |
| D1: Schottky diode 60 V 2 A (E17) | - | SR260 |
| D2: spike clamp P6KE30A (E18) | - | P6KE30A |
| D3: Schottky diode 40 V 1 A (E19) | - | 1N5819 |
| C1: capacitor 100 uF 50 V, low ESR (E20) | - | 20PCS |
| C2, C3: ceramic capacitor 100 nF 50 V (E21) | - | 100NF |
| Socket for U2 and U4, DIP-8 (E22) | - | 8 PIN |
| Pin strip 1 x 40, 2.54 mm (E23) | - | 1X20Pin (10PCS) |
| Jumper, 2.54 mm (E24) | - | Shut up + Black |
| R1, R4, R5: resistor 4.7 k, 1/4 W (E25) | - | 600pcs set |
| R2: resistor 470 ohm, 1/4 W (E26) | - | 600pcs set |
| R6: resistor 1 k, 1/4 W (E27) | - | 600pcs set |
| R3, R9, R10: resistor 10 k, 1/8 W, small (E28) | - | 10K |
| R7, R8: resistor 120 ohm, 1/8 W, small (E29) | - | 120R |
| SW1: push button, 6 x 6 mm (E30) | - | 6x6x5mm |
| LED1: red LED 3 mm (E31) | - | 3mm Box |
| Z1: zener diode 15 V 0.5 W (E34) | - | 0.5W 15V 50pcs |
| Robot cable, M8 8-pin, female, right angle, 1 m (E36) | - | Female-1M-Elbow + 8P + PVC Cable |
| Cable tie 2.5 x 99 mm, some are spares (E38) | - | Black 100pcs |
| Motor plug XT30(2+2), female, bare (E39) | XT30 Female | XT30(2-2)-F + 1pcs |
| Hook-up wire, solid, 22 AWG, 7.6 m (E40) | - | UL1007-Red-Hard + 5m + 22 AWG |
| Heat shrink tube, small sizes (E41) | Black-127pcs (bags) | - |
| Soldering iron, 60 W, adjustable (E52) | - | Blue Iron Only + US |
| Solder with flux core (E53) | - | 0.8mm + 50g |
| Flux paste (E54) | - | 1pcs + NC- 559 -ASM |
| Wire stripper 20 to 30 AWG (E56) | - | 1PK-3001E |
| Multimeter (E57) | Black | - |
| Bench supply 0 to 30 V, 5 A, with current limit (E58) | - | Entry-level + 110V + 30V 5A |
| USB to RS485 adapter (E60) | - | USB to RS485 |
| Heat-set tips, with one for M3 inserts (E61) | - | M2 M3 M4 M5 M6 M8 |
| Hex key set, metric, 9 keys (E64) | extra long ball | - |
| Linear rail MGN9, 150 mm, with one MGN9C block (MO04) | - | 150mm + MGN9C |
| Pinion, module 1, 24 teeth, bore 12 mm (MO07) | - | 1M24T Bore12-K4 |
| M2.5 x 5 countersunk hex socket screw (S01) | - | M2.5 (100pcs) + 5mm |
| M2.5 x 8 countersunk hex socket screw (S03) | - | M2.5 (100pcs) + 8mm |
| M3 x 8 countersunk hex socket screw (S05) | - | 10.9 class steel + M3 50pcs + 8mm |
| M3 x 12 countersunk hex socket screw (S07) | - | 10.9 class steel + M3 50pcs + 12mm |
| M3 x 20 countersunk hex socket screw (S08) | - | M3 (50pcs) + 20mm |
| M3 x 40 countersunk hex socket screw (S09) | - | 10.9 class steel + M3 50pcs + 40mm |
| M3 x 50 countersunk hex socket screw (S10) | - | 10.9 class steel + M3 50pcs + 50mm |
| M4 x 10 countersunk hex socket screw (S11) | - | 10.9 class steel + M4 10pcs + 10mm |
| M3 x 6 socket head cap screw (S15) | - | M3 40pcs + 6mm |
| M3 x 12 socket head cap screw (S17) | - | M3 40pcs + 12mm |
| M5 x 16 socket head cap screw (S18) | - | M5 10pcs + 16mm |
| M6 x 10 low head screw (S20) | - | 10pcs M6 + 10mm |
| M2 x 6 screw for plastic, thread forming (S22) | - | 200pcs M2 + 6mm |
| M3 washer (S23) | - | M3x7x0.5 50pcs |
| M5 washer (S24) | - | M5x10x1 30pcs |
| M3 heat-set insert, brass, 4.3 mm long (S26) | - | M3 (OD4.5mm) 50pcs + Length 4mm |
| M5 flange nut, steel (S27) | - | M5 25pcs |
| M6 x 40 low head screw (S30) | - | M6x40mm 10pcs |
| M6 washer (S31) | - | M6x12x1 20pcs |
| M6 nut (S32) | - | M6 (10pcs) |
| M5 x 45 socket head cap screw (S33) | M5 10pcs + 45mm | - |
| M5 x 35 socket head cap screw (S34) | M5 10pcs + 35mm | - |
| M3 nylon insert lock nut (S35) | - | M3 (50pcs) |
| M5 x 20 socket head cap screw (S36) | M5 10pcs + 20mm | - |
| M5 nylon insert lock nut (S37) | M5 (20pcs) | - |
| M3 x 20 socket head cap screw (S38) | M3 40pcs + 20mm | - |
| M2.5 x 10 countersunk hex socket screw (S39) | M2.5-20pcs + 10mm | - |
| Ball bearing 688-2RS, 8 x 16 x 5 mm (SP01) | 688-2RS; ABEC-9 (10PCS) | 688 8x16x5mm; 2RS; 10PCS |
| Ball bearing 695-2Z, 5 x 13 x 4 mm, metal shields, for the cam (SP02) | - | 695ZZ; ABEC-9 (10PCS) |
| Ball bearing 695-2RS, 5 x 13 x 4 mm, rubber seals, for the arms (SP25) | 695-2RS; ABEC-9 (10PCS) | 695 5x13x4mm; 2RS; 20Pcs |
| Axle pin 5 x 10 mm, hardened, g6 (not m6) (SP06) | - | 5x10mm-50pcs |
| Dowel pin 6 x 12 mm, m6 (SP07) | - | M6 x5pcs; 12mm |
| Dowel pin 3 x 12 mm, m6 (SP08) | - | M3 x10pcs; 12mm |
| Shim ring 5 x 7 x 0.5 mm (SP11) | M5x7xThick 50pcs; 0.5mm thick | M5x7xThick 50pcs; 0.5mm thick |
| Shim ring 3 x 6 x 0.1 mm (SP12) | M3x6xThick 50pcs; 0.1mm thick | M3x6xThick 50pcs; 0.1mm thick |
| Rubber strip, 1.6 mm thick, self adhesive (SP16) | - | black; 1.5mm; 26mm; 1m |
| Lithium grease, small tube (SP17) | - | 1PC; No plug |
| Epoxy glue, two parts (SP20) | - | 50ml |
| Super glue, small tube (SP21) | - | Loctite 495 20g |
| Clear varnish for circuit boards (SP27) | 1PC | - |
| Bearing 625 (SP28) | 10PCS + 625zz 5x16x5mm | 625-ZZ |
| Screw clamp, 3 in (75 mm) (SP29) | Standard 3in | 3inch |
| Torque screwdriver, 0.2 to 1.2 N m (E65) | 0.2-1.2N.m | 0.2-1.2 N.m |
| Long hex bits, 1.5 to 8 mm, 100 mm long (E66) | 8PCS | - |
| Luggage scale, 50 kg in steps of 10 g (E67) | 50kg | B |
| Digital caliper, 150 mm (E68) | - | ET50 |
| Eye protection, clear glasses (E69) | - | Light pink |
| Vise that opens 115 mm or more (E71) | Green | - |
| Drill, 8 mm (E72) | 8.0mm | 5pcs 8.0mm |
| Countersink, 90 degrees, 10.4 mm (E73) | 10.4mm | - |
| Steel rod 8 mm, 100 mm long (E74) | 100mm + 8mm | - |
| Steel rod 5 mm, 100 mm long (E75) | 100mm + 5mm | - |
| Sandpaper set, 120 to 3000 (E76) | 14pcs Set 2 | 18PCS Mix Grits |
| Long nose pliers (E79) | 6 inch | - |
| Small screwdriver set (E80) | 6pcs | - |
| Extra hex keys 1.5 mm (E81) | 1.5mm + 2pcs | - |
| Small rotary tool with cut-off discs (E82) | With 275pcs + US | us (the one at C$20.59) |
| Steel ruler 150 mm (E83) | - | 15cm |
| Needle files (E85) | - | 5pc |
| Drills 1.1 mm (E89) | 1.1mm + 10PCS | - |
| Drill, 5 mm (E97) | D5.00-62-92(2PCS) | 10Pcs 5mm |
| Drill, 3 mm (E98) | 10Pcs 3mm | D3.00-42-71(2PCS) |
| Drill, 3.2 mm (E107) | - | 10Pcs 3.2mm |
| Long cable tie, 292 x 4.8 mm, for the springs (E99) | - | 3.6x300mm + Black 100pcs |
| Kitchen scale, 5 kg in steps of 1 g (E91) | 5Kg-1g | White 5kg 1g |
| Dial indicator, 10 mm travel, 0.01 mm (E92) | 10mm | 2046S |
| Feeler gauge 0.02 to 1 mm (E93) | - | as pic2 |
| Polyimide tape (Kapton), 10 mm (E95) | 10MM | 10mm |
| Load cell 50 kg with HX711 board (E96) | RANGE 0-50KG | RANGE 0-50KG |
| PET-CF, 1.75 mm (K01) | - | Black (71100) |
| TPU, 1.75 mm, black (K04) | - | Black |
<!-- /pick_ali -->

</details>

## Where the money goes

Goods plus delivery for one hand in C$. A question mark means that the shop shows delivery only at checkout.

<!-- suppliers -->
| Shop | OLGA Link | OLGA Link, cheapest | OLGA Rail | OLGA Rail, cheapest | OLGA Iris | OLGA Iris, cheapest |
|---|---|---|---|---|---|---|
| DigiKey | 146.26 | 109.75 + 15.00 | 145.56 | 109.05 + 15.00 | 158.15 | 145.40 |
| McMaster-Carr | 241.41 + ? | 106.06 + ? | 297.39 + ? | 103.90 + ? | 331.01 + ? | 180.66 + ? |
| AliExpress | 35.49 | 94.42 + 9.80 | 10.20 | 144.91 + 9.62 | 7.08 + 2.92 | 48.52 |
| JLCMC | 29.51 + 11.47 | 29.51 + 11.47 | 19.33 + 11.47 | 19.33 + 11.47 | 5.92 + 11.47 | 5.92 + 11.47 |
| JLCCNC | 265.98 + 36.82 | 265.98 + 15.51 | 286.07 + 36.82 | 286.07 + 27.82 | 128.34 + 7.76 | 128.34 + 7.76 |
| JLCPCB | 2.87 + 2.15 | 2.87 + 2.15 | 2.87 + 2.15 | 2.87 + 2.15 | 2.87 + 2.15 | 2.87 + 2.15 |
| LCSC | 0.96 + ? | 0.96 + ? | 0.96 + ? | 0.96 + ? | 0.96 + ? | 0.96 + ? |
| CubeMars | 254.95 + 28.68 | 254.95 + 28.68 | 254.95 + 28.68 | 254.95 + 28.68 | 254.95 + 28.68 | 254.95 + 28.68 |
| West3D | - | - | 100.00 + ? | - | - | - |
| Acxess Spring | - | - | - | - | 12.35 + ? | 12.35 + ? |
| Smalley | - | - | - | - | 17.21 + ? | 17.21 + ? |
| Bolt Depot | - | - | - | - | - | 3.74 + ? |
| NorthPrint3D | 65.00 + ? | 65.00 + ? | 65.00 + ? | 65.00 + ? | 65.00 + ? | 65.00 + ? |
| **Total** | **1,121.55** | **1,012.11** | **1,261.45** | **1,081.78** | **1,036.82** | **915.98** |
<!-- /suppliers -->

<!-- range -->
- **The metal parts are a guess, not a quote.** They are C$266 of OLGA Link, C$286 of OLGA Rail and C$128 of OLGA Iris. With our lowest and highest guess a whole hand costs C$963 to 1,465, C$1,093 to 1,613 and C$957 to 1,242.
- **One OLGA Link and one OLGA Rail** cost C$2,004 together, because many screws, glues and the filament come in packs that do both. With OLGA Iris: [all three hands at once](README.md#all-three-hands-at-once).
- **You have the motor (set up), a XIAO and filament?** Then the parts cost C$729 for OLGA Link, C$869 for OLGA Rail and C$644 for OLGA Iris.
<!-- /range -->

**Delivery time:** AliExpress about three weeks. JLCMC and JLCCNC 3 to 6 days to make the parts and 8 to 12 business days to send them. CubeMars 7 to 15 business days.

## The cheapest way

The column "cheapest" takes the second shop for some parts and the first shop for the rest. Delivery is counted.

<details>
<summary>Show the parts from the second shop</summary>

<!-- cheapest -->
- **OLGA Link:** U4: RS485 chip, 3.3 V; Robot cable, M8 8-pin, female, right angle, 1 m; M2.5 x 5 countersunk hex socket screw; M2.5 x 8 countersunk hex socket screw; M3 x 8 countersunk hex socket screw; M3 x 50 countersunk hex socket screw; M4 x 10 countersunk hex socket screw; M5 x 16 socket head cap screw; M6 x 10 low head screw; M3 heat-set insert, brass, 4.3 mm long; M5 flange nut, steel; Ball bearing 688-2RS, 8 x 16 x 5 mm; Lithium grease, small tube; Epoxy glue, two parts; Ball bearing 695-2RS, 5 x 13 x 4 mm, rubber seals, for the arms.
- **OLGA Rail:** U4: RS485 chip, 3.3 V; Robot cable, M8 8-pin, female, right angle, 1 m; Linear rail MGN9, 150 mm, with one MGN9C block; M2.5 x 8 countersunk hex socket screw; M3 x 8 countersunk hex socket screw; M3 x 12 countersunk hex socket screw; M3 x 20 countersunk hex socket screw; M3 x 40 countersunk hex socket screw; M4 x 10 countersunk hex socket screw; M3 x 6 socket head cap screw; M3 x 12 socket head cap screw; M5 x 16 socket head cap screw; M6 x 10 low head screw; M2 x 6 screw for plastic, thread forming; M3 heat-set insert, brass, 4.3 mm long; Dowel pin 6 x 12 mm, m6; Dowel pin 3 x 12 mm, m6; Lithium grease, small tube; Epoxy glue, two parts.
- **OLGA Iris:** U4: RS485 chip, 3.3 V; M2.5 x 8 countersunk hex socket screw; M4 x 10 countersunk hex socket screw; M3 x 6 socket head cap screw; M6 x 10 low head screw; M2 x 6 screw for plastic, thread forming; M3 heat-set insert, brass, 4.3 mm long; M6 x 12 countersunk hex socket screw; M4 x 35 countersunk hex socket screw; Lithium grease, small tube; Epoxy glue, two parts.
<!-- /cheapest -->

</details>

For these parts there is a second offer, but it could spoil the hand. The lists show a dash there.

<!-- kept -->
| Part | Why the second shop is not on the list |
|---|---|
| J2: JST XH header, 6 pins, upright (E10), [AliExpress](https://www.aliexpress.com/item/1005009087160808.html) | Wire gauge of the AliExpress set not stated, this plug carries the motor current |
| JST XH plug housing, 6 pins (E13), [AliExpress](https://www.aliexpress.com/item/1005009087160808.html) | See E10 |
| JST XH lead, contact on both ends, 22 AWG, 305 mm (E15), [AliExpress](https://www.aliexpress.com/item/1005009087160808.html) | The AliExpress set covers only one of the two plugs |
| Rack, module 1, 78 mm long, three side holes (MO06), [AliExpress](https://www.aliexpress.com/item/1005009095996465.html) | The AliExpress rack has no holes and is hardened |
| Axle pin 8 x 12 mm, hardened, g6 (not m6) (SP04), [AliExpress](https://www.aliexpress.com/item/1005003729421711.html) | The AliExpress pin is soft and has no stated tolerance |
| Threaded sleeve M4 x 8 mm, 7 mm hex (SP10), [AliExpress](https://www.aliexpress.com/item/1005008531258492.html) | The hex width of the AliExpress sleeve is not stated |
| Compression spring, 24.8 mm wide, 101.6 mm long (SP13), [AliExpress](https://www.aliexpress.com/item/1005006145247225.html) | The AliExpress spring has no stated rate |
| Extension spring 12.7 x 1.19 mm, 914 mm long, cut two of 64 mm (SP14), [AliExpress](https://www.aliexpress.com/item/1005005274827579.html) | The AliExpress spring has no stated preload |
| Extension spring 7.95 x 0.89 mm, 914 mm long, cut two of 83 mm (SP15), [AliExpress](https://www.aliexpress.com/item/1005013253325206.html) | The AliExpress spring has no stated preload |
| Loctite 638, strong glue for metal in metal (SP19), [AliExpress](https://www.aliexpress.com/item/1005008151712024.html) | This glue carries the grip force, so no copy |
| Loctite 243, blue, holds screws (SP22), [AliExpress](https://www.aliexpress.com/item/1005008151712024.html) | The AliExpress bottle is a copy brand |
| Loctite 222MS, purple, holds small screws (SP23), [AliExpress](https://www.aliexpress.com/item/1005008151712024.html) | The AliExpress bottle is a copy brand |
| Wave washer for a 24 mm bearing, 3.56 mm high (SP35), [McMaster-Carr](https://www.mcmaster.com/9714K17/) | The McMaster washer is only 1.70 mm high when it is free, in 16 of 100 pivots it would lie loose (calculated). Use it only where it is tight |
<!-- /kept -->

### Do not buy

<!-- dont -->
| Do not buy | For | Why |
|---|---|---|
| [AliExpress 1005011730846402](https://www.aliexpress.com/item/1005011730846402.html) | U3: 24 V to 5 V converter TSR 1-2450, 1 A (E07) | maker not stated, and its input limit of 28 V is close to the 24 V supply |
| [DigiKey 4518-FQP27P06-ND](https://www.digikey.ca/en/products/detail/umw/FQP27P06/24890186) | Q1: MOSFET FQP27P06, the brake (E32) | maker not stated or data sheet copied, and this part has to take the whole brake heat |
| [AliExpress 1005011943635652](https://www.aliexpress.com/item/1005011943635652.html) | Q1: MOSFET FQP27P06, the brake (E32) | maker not stated or data sheet copied, and this part has to take the whole brake heat |
| [AliExpress 1005006577382713](https://www.aliexpress.com/item/1005006577382713.html) | R11: resistor 1 ohm 1 W, wirewound (E33) | a fuse resistor, body size not stated, it may not fit the board |
| [AliExpress 1005013610629538](https://www.aliexpress.com/item/1005013610629538.html) | Motor CubeMars AK45-10, with driver (MO01) | this is the OLD AK45-10, not V3.0 (260 g, label "AK45-10 KV75", three separate sockets for UART, power and CAN in the pictures). The page opens on "Without Driver Board" at C$197.68 |
| [RobotShop Canada 451075](https://ca.robotshop.com/products/cubemars-ak45-10-kv75-ak-series-robotic-actuator) | Motor CubeMars AK45-10, with driver (MO01) | this is the OLD AK45-10 (diameter 53 x 43, one encoder), not V3.0 |
| [AliExpress 1005012569589354](https://www.aliexpress.com/item/1005012569589354.html) | Setup adapter RUBIK LINK V3.0 for the motor (MO02) | this is version V2.0, not for V3.0 motors |
<!-- /dont -->

## Options

You do not need these for a first hand, and they are not in the totals.

<!-- options_cost -->
The camera with its screws costs about C$79 more, without the printed bracket. The adapter for UR20 and UR30 costs about C$97 more, with OLGA Iris C$126, because its metal parts then need a dearer parcel. The price of the disc is a guess.
<!-- /options_cost -->

<!-- options -->
| Part | You need | You pay (C$) | Buy here | Or here |
|---|---|---|---|---|
| **Wrist camera** |  |  |  |  |
| Wrist camera, USB, 720p | 1 | 28.53 | [DigiKey](https://www.digikey.ca/en/products/detail/dfrobot/FIT0892/18069226) | [AliExpress](https://www.aliexpress.com/item/1005012573086230.html) |
| USB 2.0 extension cable, 3 m | 1 | 10.84 | [DigiKey](https://www.digikey.ca/en/products/detail/adam-tech/CA-USB-AM-AF-10FT/9830216) | [AliExpress](https://www.aliexpress.com/item/1005009983748816.html) |
| M4 x 16 countersunk hex socket screw (pack of 100) | 4 | 10.85 | [McMaster-Carr](https://www.mcmaster.com/91294A194/) | [AliExpress](https://www.aliexpress.com/item/32800975883.html) |
| M5 x 20 socket head cap screw (pack of 100) | 1 | 25.11 | [McMaster-Carr](https://www.mcmaster.com/91290A242/) | [AliExpress](https://www.aliexpress.com/item/1005012433785334.html) |
| M5 nylon insert lock nut (pack of 100) | 2 | 5.79 | [McMaster-Carr](https://www.mcmaster.com/90576A104/) | [AliExpress](https://www.aliexpress.com/item/1005005909005201.html) |
| 1/4-20 x 3/8 in socket head screw (pack of 50) | 1 | 8.32 | [McMaster-Carr](https://www.mcmaster.com/91864A730/) | [AliExpress](https://www.aliexpress.com/item/1005008374742590.html) |
| Hook-and-loop strap, 20 mm wide, 300 mm long (pack of 10) | 2 | 4.89 | [AliExpress](https://www.aliexpress.com/item/1005005934240457.html) | [McMaster-Carr](https://www.mcmaster.com/6605K14/) |
| **Adapter for UR20 and UR30** |  |  |  |  |
| UR Adapter for UR20 and UR30 | 1 | 71.69 | [JLCCNC](https://jlccnc.com/cnc-machining-quote) | - |
| M8 x 12 low head screw (pack of 25) | 6 | 12.73 | [McMaster-Carr](https://www.mcmaster.com/93070A170/) | [AliExpress](https://www.aliexpress.com/item/1005008877279236.html) |
| Dowel pin 8 x 16, m6 (pack of 10) | 1 | 12.96 | [McMaster-Carr](https://www.mcmaster.com/91595A552/) | [AliExpress](https://www.aliexpress.com/item/1005003729421711.html) |
| **In place of a part on the list** |  |  |  |  |
| Robot cable for newer UR arms, M8 8-pin, male, right angle | 1 | 28.15 | [DigiKey](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM817-08A-01MRA-2M-67/16682111) | [AliExpress](https://www.aliexpress.com/item/1005012086710458.html) |
| Perfboard, 5 x 7 cm (pack of 3) | 1 | 4.23 | [DigiKey](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/4786/13617527) | [AliExpress](https://www.aliexpress.com/item/1005012467942880.html) |
| XIAO ESP32-C3 | 1 | 7.53 | [DigiKey](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991054/16652880) | [AliExpress](https://www.aliexpress.com/item/1005006979844970.html) |
| Loose MGN9C blocks | 2 | 25.12 | [AliExpress](https://www.aliexpress.com/item/1005008703310142.html) | [AliExpress](https://www.aliexpress.com/item/1005002857869732.html) |
| Retaining compound Loctite 641 | 1 | 48.44 | [McMaster-Carr](https://www.mcmaster.com/91458A520/) | [AliExpress](https://www.aliexpress.com/item/1005009298245783.html) |
| **Extras** |  |  |  |  |
| AK V3.0 spare cable set | 1 | 7.17 | [CubeMars](https://www.cubemars.com/product/cables.html) | [AliExpress](https://www.aliexpress.com/item/1005008255764206.html) |
| AS5600 angle sensor board | 1 | 4.59 | [AliExpress](https://www.aliexpress.com/item/1005007038660086.html) | [AliExpress](https://www.aliexpress.com/item/1005007002350783.html) |
| Encoder magnet 6 x 2.5 mm, diametric | 1 | 0.57 | [DigiKey](https://www.digikey.ca/en/products/detail/radial-magnets-inc/8995/5126077) | - |
| Sensor wire, 4 x 26 AWG silicone ribbon | 1 | 2.80 | [DigiKey](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/3892/9603618) | - |
| PEBA filament 90A, 1.75 mm | 1 | 32.60 | [AliExpress](https://www.aliexpress.com/item/1005013687408597.html) | [AliExpress](https://www.aliexpress.com/item/1005013674535105.html) |
<!-- /options -->

- **Newer UR arms (E37):** the two RS485 wires are swapped on this port. Change jumper JP1 on the board.
- **Perfboard (E04):** in place of the bare board. Open the corner holes to 2.2 mm.
- **Camera (E42):** check the picture at 120 to 200 mm before you print the final holder. The M4 x 16 screws replace the four side screws. The straps (SP31) are for a camera without a thread.

## More tools

### Drill and dryer

<!-- drill -->
| Part | You need | You pay (C$) | Buy here | Or here |
|---|---|---|---|---|
| **Buy these only if you cannot borrow them** |  |  |  |  |
| Drill press, small, 120 V | 1 | 416.12 | [McMaster-Carr](https://www.mcmaster.com/28015A51/) | [AliExpress](https://www.aliexpress.com/item/1005006698537203.html) |
| Filament dryer, up to 110 °C | 1 | 541.99 | [AliExpress](https://www.aliexpress.com/item/1005008712869586.html) | [AliExpress](https://www.aliexpress.com/item/1005008263537319.html) |
<!-- /drill -->

- **Drill:** for the countersinks in the foot strips and motor plates, about 600 rpm or less. You can do without it if the shop makes the countersinks. The page of the drill press gives only the top speed, so ask before you order.
- **Dryer:** PET-CF needs 90 to 100 °C, and most filament dryers stop at 65 to 85 °C. A small oven with moving air does it too. Check it with a thermometer and do not use it for food afterwards.

### Only if a step asks for it

<!-- if_needed -->
| Part | You need | You pay (C$) | Buy here | Or here |
|---|---|---|---|---|
| **Not in the total** |  |  |  |  |
| Crimp tool for JST XH contacts | 1 | 22.58 | [AliExpress](https://www.aliexpress.com/item/1005007170435703.html) | [AliExpress](https://www.aliexpress.com/item/1005012485715594.html) |
| Activator for Loctite 638, Loctite SF 7649 | 1 | 37.21 | [McMaster-Carr](https://www.mcmaster.com/7614A16/) | [McMaster-Carr](https://www.mcmaster.com/66205A39/) |
| Thread taps M3 to M8 with wrench | 1 | 8.89 | [AliExpress](https://www.aliexpress.com/item/1005012366469478.html) | [AliExpress](https://www.aliexpress.com/item/1005005526025850.html) |
| Hand reamer 6 mm H7 | 1 | 7.29 | [AliExpress](https://www.aliexpress.com/item/1005012959987571.html) | [AliExpress](https://www.aliexpress.com/item/1005012959809220.html) |
| Drills 2.2 mm (pack of 10) | 1 | 8.44 | [AliExpress](https://www.aliexpress.com/item/1005006989823193.html) | [McMaster-Carr](https://www.mcmaster.com/2958A49/) |
| Supply leads, 4 mm plug to clip | 1 | 10.24 | [AliExpress](https://www.aliexpress.com/item/1005008671204782.html) | [AliExpress](https://www.aliexpress.com/item/1005007223969267.html) |
| Hex key 3/16 in, L shape | 1 | 2.38 | [DigiKey](https://www.digikey.ca/en/products/detail/wiha/36959/512250) | [DigiKey](https://www.digikey.ca/en/products/detail/wiha/36957/1989163) |
| Drill 1.8 mm | 1 | 3.99 | [McMaster-Carr](https://www.mcmaster.com/2958A42/) | [AliExpress](https://www.aliexpress.com/item/1005006989823193.html) |
<!-- /if_needed -->

**From home:** scissors, a sharp knife, marker, pencil, a 4 mm drill bit (OLGA Rail), tape, strong string, light oil, rubber bands, kitchen foil, a glass plate, two wooden blocks, a flat stick, a towel, dry cardboard, foam, a vacuum cleaner and a phone with slow motion video. For the test coupon of OLGA Iris one large M4 washer, 12 mm outside.

### Only for the tests

For the [bench tests](../dev/tests/README.md). T02 and T04 need the kitchen scale and the M2.5 x 10 screws while you build. The rest waits until the hand is built.

<!-- tests -->
| Part | You need | You pay (C$) | Buy here | Or here |
|---|---|---|---|---|
| **On top of the tools** |  |  |  |  |
| M6 x 40 low head screw (pack of 25) | 4 | 15.46 | [McMaster-Carr](https://www.mcmaster.com/93070A155/) | [AliExpress](https://www.aliexpress.com/item/4000017334207.html) |
| M6 washer (pack of 100) | 4 | 8.88 | [McMaster-Carr](https://www.mcmaster.com/93475A250/) | [AliExpress](https://www.aliexpress.com/item/1005009412753888.html) |
| M6 nut (pack of 100) | 4 | 4.90 | [McMaster-Carr](https://www.mcmaster.com/90591A151/) | [AliExpress](https://www.aliexpress.com/item/1005006667385105.html) |
| M5 x 45 socket head cap screw (pack of 10) | 1 | 5.39 | [AliExpress](https://www.aliexpress.com/item/1005002263947226.html) | [McMaster-Carr](https://www.mcmaster.com/91290A260/) |
| M5 x 35 socket head cap screw (pack of 10) | 1 | 5.09 | [AliExpress](https://www.aliexpress.com/item/1005012433785334.html) | [McMaster-Carr](https://www.mcmaster.com/91290A256/) |
| M3 nylon insert lock nut (pack of 100) | 1 | 7.00 | [McMaster-Carr](https://www.mcmaster.com/90576A102/) | [AliExpress](https://www.aliexpress.com/item/1005006667385105.html) |
| M5 x 20 socket head cap screw (pack of 10) | 1 | 3.91 | [AliExpress](https://www.aliexpress.com/item/1005012433785334.html) | [McMaster-Carr](https://www.mcmaster.com/91290A660/) |
| M5 nylon insert lock nut (pack of 20) | 4 | 3.52 | [AliExpress](https://www.aliexpress.com/item/1005006667385105.html) | [McMaster-Carr](https://www.mcmaster.com/90576A104/) |
| M3 x 20 socket head cap screw (pack of 40) | 1 | 4.43 | [AliExpress](https://www.aliexpress.com/item/1005012433785334.html) | [McMaster-Carr](https://www.mcmaster.com/91292A123/) |
| M2.5 x 10 countersunk hex socket screw (pack of 20) | 3 | 7.77 | [AliExpress](https://www.aliexpress.com/item/1005013532198451.html) | [McMaster-Carr](https://www.mcmaster.com/91294A018/) |
| Wood screw no. 8 x 1 in (pack of 30) | 4 | 9.87 | [McMaster-Carr](https://www.mcmaster.com/91070A255/) | [McMaster-Carr](https://www.mcmaster.com/90011A199/) |
| Wood screw no. 8 x 1 1/2 in (pack of 25) | 8 | 9.87 | [McMaster-Carr](https://www.mcmaster.com/91070A257/) | [McMaster-Carr](https://www.mcmaster.com/90011A203/) |
| Bearing 625 (pack of 10) | 2 | 4.89 | [AliExpress](https://www.aliexpress.com/item/1005006312991609.html) | [AliExpress](https://www.aliexpress.com/item/1005007343487609.html) |
| Screw clamp, 3 in (75 mm) | 2 | 36.35 | [AliExpress](https://www.aliexpress.com/item/1005012969631249.html) | [AliExpress](https://www.aliexpress.com/item/1005010571189209.html) |
| Plywood 3/4 in, 24 x 24 in | 1 | 28.79 | [McMaster-Carr](https://www.mcmaster.com/1125T524/) | [McMaster-Carr](https://www.mcmaster.com/1125T43/) |
| Kitchen scale, 5 kg in steps of 1 g | 1 | 10.58 | [AliExpress](https://www.aliexpress.com/item/1005002241005587.html) | [AliExpress](https://www.aliexpress.com/item/1005008851937094.html) |
| Dial indicator, 10 mm travel, 0.01 mm | 1 | 15.18 | [AliExpress](https://www.aliexpress.com/item/1005005896223542.html) | [AliExpress](https://www.aliexpress.com/item/1005012409496523.html) |
| Thermometer with four wire sensors | 1 | 47.70 | [AliExpress](https://www.aliexpress.com/item/1005007039864912.html) | [AliExpress](https://www.aliexpress.com/item/1005009401414171.html) |
| Load cell 50 kg with HX711 board | 1 | 59.99 | [AliExpress](https://www.aliexpress.com/item/1005008003955376.html) | [AliExpress](https://www.aliexpress.com/item/1005008003972994.html) |
| **Total** |  | **289.57** |  |  |
<!-- /tests -->

The kitchen scale from home is enough if it shows single grams up to 5 kg. The M2.5 x 10 screws (S39) hold the printed Torque Lever on the motor. Any 18 mm board does for the bench stand, it needs 300 x 150 mm and two sides 320 mm high. The load cell (E96) is only for two tests, without it use the peak hold of the luggage scale.

## Notes on single parts

**Motor and drive**

- The cable in the motor box may have a plug with a long head, and OLGA Rail has no room for it. So the bare plug (E39) is on the list. Put the CAN wires on its two small contacts first, then push them in. On the cable of the maker red is plus, black is minus, white is CAN high and blue is CAN low. Measure plus and minus all the same before the first power-on.
- The racks (MO06) are made from whole millimeters. The settings fit the holes in the Jaw.
- Racks, pinion and axle pins come from one shop. Order them together.
- The gear of OLGA Iris (MO08) has a plain bore and no keyway. Glue alone holds it on the hub, so clean both with alcohol.

**Bearings, pins and springs**

- SP02 and SP25 have the same size. The sealed ones (SP25) go into the arms, the two shielded ones (SP02) run in the cam groove. Do not mix them up.
- The spring stock (SP14, SP15) has no hooks. The coils screw onto the printed Spring Plug. One length of each does five hands.
- The springs of OLGA Iris (SP32) must be wound to the right. Another one of the same size does not fit: its free angle would be different, or it gets too narrow for its sleeve when it is wound.
- The wave washers of OLGA Iris (SP35) press the small bearings up and take the play out of the pivots. A flat washer or a lower one does nothing. The shop shows the price only in the cart, we did not order, so it is a guess.
- The rubber strip (SP16) is 1.59 mm thick, plus or minus 0.4. Measure it, because it sets where the hand stops.

**Screws**

- The M3 x 8 screws (S05) must not be longer, the holes in the rail blocks are 3 mm deep. The M6 x 10 screws (S20) must not be longer either. For an older UR5 (CB3) grind them to 9.0 mm.
- OLGA Iris needs the long M4 inserts (S44), 8.2 mm. The short ones, 4.7 mm, go into the same hole, but half of the thread is missing. One is used up in the test coupon.
- The steel cores of OLGA Iris (S45) have to be 9.8 to 10.0 mm wide over two flat sides. Measure all six.
- The AliExpress insert (S26) is 0.2 mm thinner, and the thread shape of the AliExpress screw for plastic (S22) is not stated. Try one of each in the test coupon.

**Glue**

- Loctite is for metal in metal. Bearings and pins in printed parts get epoxy (SP20). No glue joint on PET-CF was tested yet, so glue one test ring first.
- On aluminum Loctite 638 has about half its strength after a day and 60 % after a week, says the maker. It also cures without the activator (SP26), which makes the start faster and the end strength lower.

**Board and cables**

- 24 V on pin A or B destroys the RS485 chip (E08). The AliExpress chip has no known maker, so test it first.
- Cut the JST leads (E15) in half. That gives ten wires with a contact and one spare, and you need no crimp tool.
- The MOSFET (E32) is the brake that works without power. Its effect was calculated, not tested. The Infineon IRF9Z34NPBF has the same legs and is the second choice on the list.
- The robot cable (E36) brings only power on a UR CB3, its port has no RS485. The hole in the hand is made for a 5.3 mm cable, and the AliExpress seller does not state the size.

**Tools**

- Never measure mains with the cheap multimeter (E57).
- USB cable (E59): the window of the hand takes a plug body of 11.5 x 6.5 mm. Never plug in a normal USB cable while the hand has 24 V. Use the RS485 adapter (E60), or cut the 5 V wire of the second cable and mark it.
- Drills of 3 mm (E98): three of them hold the wound springs of OLGA Iris as pins. Usual ones are 61 mm long, 40 mm is the least.
- Torque screwdriver (E65): it ends at 1.2 N m. The M4 screws of the lever plates (1.5 N m) and the M6 screws on the robot (5 N m) go by hex key and luggage scale: 15 N or 50 N at 100 mm.
- Long bits (E66): the finger screws lie up to 68 mm deep in a 6 mm hole. Shorter bits or bits with a colored sleeve do not reach them.
- Vise (E71): the locked spring of OLGA Link is 107.6 mm long, so the vise must open 115 mm. Do not use a bar clamp or C-clamp for the spring.
- Countersink (E73): 90 degrees. 82 degree tools are for inch screws.
- Long cable ties (E99): only these go round a locked spring, the short ones (E38) do not.

## Printed parts and filament

<!-- filament -->
| Filament, with 10 % for brims and supports | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| PET-CF | 570 g | 433 g | 654 g |
| TPU 95A | 12 g | 11 g | 33 g |
<!-- /filament -->

The test coupon, the trial cam and failed prints are not in these grams. Plan for a second spool of PET-CF, see [Print the parts](../mechanical/PRINT.md).

## What is left over

Whole packs leave spare parts, enough of most screws for many hands.

<details>
<summary>Show the list</summary>

<!-- left -->
| Left over | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Bare board, made from our files (E03) | 4 of 5 | 4 of 5 | 4 of 5 |
| Jumper, 2.54 mm (E24) | 6 of 10 | 6 of 10 | 6 of 10 |
| R11: resistor 1 ohm 1 W, wirewound (E33) | 1 of 2 | 1 of 2 | 1 of 2 |
| Thermal fuse 115 °C, one-time, for the robot lead (E105) | 4 of 5 | 4 of 5 | 4 of 5 |
| Cable tie 2.5 x 99 mm, some are spares (E38) | 4 of 7 | 4 of 6 | 4 of 6 |
| Heat shrink tube, small sizes (E41) | 126 of 127 | 126 of 127 | 126 of 127 |
| Foot Strip, one is for the print test (CU10) | 1 of 5 | 1 of 5 | 1 of 5 |
| M2.5 x 5 countersunk hex socket screw (S01) | 23 of 25 | - | - |
| M2.5 x 8 countersunk hex socket screw (S03) | 19 of 25 | 19 of 25 | 19 of 25 |
| M3 x 8 countersunk hex socket screw (S05) | 95 of 100 | 84 of 100 | - |
| M3 x 12 countersunk hex socket screw (S07) | - | 94 of 100 | - |
| M3 x 20 countersunk hex socket screw (S08) | - | 98 of 100 | - |
| M3 x 40 countersunk hex socket screw (S09) | - | 21 of 25 | - |
| M3 x 50 countersunk hex socket screw (S10) | 48 of 50 | - | - |
| M4 x 10 countersunk hex socket screw (S11) | 90 of 100 | 96 of 100 | 96 of 100 |
| M3 x 6 socket head cap screw (S15) | - | 84 of 100 | 96 of 100 |
| M3 x 12 socket head cap screw (S17) | - | 90 of 100 | - |
| M5 x 16 socket head cap screw (S18) | 23 of 25 | 23 of 25 | - |
| M6 x 10 low head screw (S20) | 46 of 50 | 46 of 50 | 46 of 50 |
| M2 x 6 screw for plastic, thread forming (S22) | - | 21 of 25 | 21 of 25 |
| M3 washer (S23) | - | 96 of 100 | - |
| M5 washer (S24) | 98 of 100 | 98 of 100 | - |
| M3 heat-set insert, brass, 4.3 mm long (S26) | 43 of 50 | 22 of 50 | 46 of 50 |
| M5 flange nut, steel (S27) | 98 of 100 | - | - |
| M3 hex nut (S29) | - | 96 of 100 | - |
| M6 x 12 countersunk hex socket screw (S42) | - | - | 91 of 100 |
| M4 x 35 countersunk hex socket screw (S43) | - | - | 47 of 50 |
| M4 heat-set insert, brass, 8.2 mm long (S44) | - | - | 47 of 50 |
| Ball bearing 688-2RS, 8 x 16 x 5 mm (SP01) | 2 of 10 | - | - |
| Ball bearing 695-2Z, 5 x 13 x 4 mm, metal shields, for the cam (SP02) | 8 of 10 | - | - |
| Ball bearing 695-2RS, 5 x 13 x 4 mm, rubber seals, for the arms (SP25) | 2 of 10 | - | - |
| Axle pin 8 x 24 mm, hardened, g6 (not m6) (SP03) | 4 of 10 | - | - |
| Axle pin 5 x 36 mm, hardened, g6 (not m6) (SP05) | 6 of 10 | - | - |
| Dowel pin 3 x 12 mm, m6 (SP08) | - | 46 of 50 | - |
| Shim ring 5 x 7 x 0.5 mm (SP11) | 42 of 50 | - | - |
| Shim ring 3 x 6 x 0.1 mm (SP12) | - | 34 of 50 | - |
| Compression spring, 24.8 mm wide, 101.6 mm long (SP13) | 4 of 6 | - | - |
| Extension spring 12.7 x 1.19 mm, 914 mm long, cut two of 64 mm (SP14) | - | 12 of 14 | - |
| Extension spring 7.95 x 0.89 mm, 914 mm long, cut two of 83 mm (SP15) | - | 9 of 11 | - |
| Rubber strip, 1.6 mm thick, self adhesive (SP16) | 96 of 100 | - | - |
<!-- /left -->

</details>

## Compared with bought grippers

<!-- compare -->
| Gripper | Stroke | Force | Price in C$ |
|---|---|---|---|
| **OLGA Link**, parts only | 140 mm | <!--=link.grip_short_low_N-->83<!--/--> to <!--=link.grip_short_high_N-->99<!--/--> N for a short time, <!--=link.hours_low_N-->35<!--/--> to <!--=link.hours_high_N-->60<!--/--> N for hours (calculated) | 1,122 |
| **OLGA Rail**, parts only | 140 mm | <!--=rail.grip_short_low_N-->96<!--/--> to <!--=rail.grip_short_high_N-->97<!--/--> N for a short time, <!--=rail.hours_low_N-->62<!--/--> to <!--=rail.hours_high_N-->80<!--/--> N for hours (calculated) | 1,261 |
| **OLGA Iris**, parts only | 150 mm | <!--=iris.hours_low_N-->22<!--/--> to <!--=iris.hours_high_N-->46<!--/--> N from each of three fingers for hours (calculated) | 1,037 |
| Ready-made gripper A | 140 mm | 10 to 125 N | 8,680 |
| Ready-made gripper B | 145 mm | not stated on the shop page | 4,600 |
| Ready-made gripper C | 95 mm | 45 to 160 N | 4,395 |
| Ready-made gripper D | 84 mm | 10 to 50 N | 2,866 |
| Ready-made gripper E | 70 mm | 0 to 20 N | 1,293 |
| Ready-made gripper F | 26 mm | 15 to 50 N | 970 |
<!-- /compare -->

This is not a fair comparison. A bought gripper is assembled, tested and has a warranty. Our price has no labor, tools or testing in it, and our forces are calculated. The prices of the ready-made grippers come from shop pages, read on 25 December 2026.

## How sure is this

<!-- links -->
- **Read on a page:** the price of every line except the metal parts and the wave washer of OLGA Iris (SP35). 287 product pages were read on 25 December 2026, 346 of the 349 offers were opened a second time. The 18 pages with parts only for OLGA Iris were read once, on 1 and 2 January 2027.
<!-- /links -->
- **Guessed:** all metal parts, delivery from JLCMC and JLCCNC, and the filament for brims and supports.
- **Counted:** the quantities come straight from the CAD and the board files.
- **Not known:** delivery from McMaster-Carr, West3D and NorthPrint3D, tax and duty.
- US dollars were changed at 1.4339, [Bank of Canada](https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/), 24 December 2026.

## Files

| File | What it is |
|---|---|
| `OLGA_bill_of_materials.xlsx` | all lists for Excel, and one with all three hands in one order, made by `make_sheet.py` |
| `olga_link.csv`, `olga_rail.csv`, `olga_iris.csv` | every line with order numbers, both shops, stock and notes |
| `olga.json` | the same for scripts, with all sums |
| `make_bom.py` | makes all lists from the CAD, the board files and `catalogue/`. `--check` says when a list is older than the design |
| `catalogue/` | links, prices and stock as they were read |
| [fit](fit/link.md) | does every bought part fit its place: [OLGA Link](fit/link.md), [OLGA Rail](fit/rail.md), [OLGA Iris](../mechanical/tolerances/iris_fits.md), [electronics](fit/electronics.md) |
| [first_design](first_design/README.md) | the list of the first design with a NEMA 17 motor |
