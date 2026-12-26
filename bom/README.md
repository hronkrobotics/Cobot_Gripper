# Bill of materials

**Designed, not built.** This is what to buy for **OLGA Link** (two swinging arms per finger, moved by one cam disc) and **OLGA Rail** (two jaws on linear rails). Prices, pack sizes and stock texts were read on the product pages on 25 December 2026, with delivery to Canada. C$ is Canadian dollars, US$ is US dollars. The metal parts made to order are the one exception: their prices are estimates.

| File | What is in it |
|---|---|
| `olga_link.csv`, `olga_rail.csv` | the list of one gripper for a spreadsheet |
| `olga.json` | both grippers, both suppliers for every part, all sums, for use in scripts |
| `make_bom.py` | makes these files and the tables on this page from the CAD, the board files and `catalogue/` |

The list of the first design, with a NEMA 17 motor, is in [first_design](first_design/README.md).

## What it costs

<!-- total -->
|  | OLGA Link | OLGA Rail | One of each |
|---|---|---|---|
| Buy everything | **C$1,090**<br>US$760 | **C$1,230**<br>US$858 | **C$1,972**<br>US$1,375 |
| You have a motor, a XIAO and filament | **C$729**<br>US$508 | **C$869**<br>US$606 | **C$1,578**<br>US$1,100 |
| Cheapest way, buy everything | **C$980**<br>US$684 | **C$1,050**<br>US$732 | **C$1,739**<br>US$1,213 |
| Cheapest way, you have motor, XIAO and filament | **C$604**<br>US$422 | **C$674**<br>US$470 | **C$1,359**<br>US$948 |
<!-- /total -->

Exchange rate: US$1 = C$1.4339, [Bank of Canada](https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/), 24 December 2026.

* **Not in these numbers:** sales tax, duty, delivery from McMaster-Carr, West3D and NorthPrint3D (their sites show it only at checkout), tools, options, and small things like tape and paper towels.
<!-- range -->
* **The metal parts are an estimate, not a quote.** They are C$266 of the Link and C$286 of the Rail. With the lowest and the highest guess, "Buy everything" is C$931 to 1,433 for the Link, C$1,061 to 1,582 for the Rail and C$1,694 to 2,668 for one of each.
* **One of each with one motor of your own:** a second motor is in the sum (C$252 with delivery), so that both hands can stay built. If you move your motor from hand to hand, take it off.
* **Filament:** "Buy everything" has whole spools in it, C$65 for PET-CF and C$48 for TPU. The Link needs 570 g and 12 g of them, the Rail 433 g and 11 g.
<!-- /range -->
* **Buy everything** takes the first choice of every line. The order is DigiKey, then McMaster-Carr for hardware, then AliExpress. Special makers only where these three do not have the part.
* **Cheapest way** swaps a line to its AliExpress choice when that makes the whole sum smaller, delivery counted. It stays with the first choice where the cheap part could spoil the gripper, see [below](#the-cheapest-way).

## Cost by supplier

"Buy everything" and "Cheapest, buy everything" include the motor, the XIAO and whole spools of filament.

<!-- suppliers -->
### OLGA Link

| Supplier | Buy everything | You have motor, XIAO, filament | Cheapest, buy everything | Cheapest, you have motor, XIAO, filament |
|---|---|---|---|---|
| DigiKey | C$146.03, free delivery | C$87.20 + C$15.00 delivery | C$109.52 + C$15.00 delivery | C$50.69 + C$15.00 delivery |
| McMaster-Carr | C$241.40 + delivery at checkout | C$241.40 + delivery at checkout | C$106.07 + delivery at checkout | C$106.07 + delivery at checkout |
| AliExpress | C$35.49, free delivery | C$35.49, free delivery | C$94.42 + C$9.80 delivery | C$94.42 + C$9.80 delivery |
| JLCMC | C$29.51 + C$11.47 delivery | C$29.51 + C$11.47 delivery | C$29.51 + C$11.47 delivery | C$29.51 + C$11.47 delivery |
| JLCCNC | C$265.99 + C$36.82 delivery | C$265.99 + C$36.82 delivery | C$265.99 + C$15.51 delivery | C$265.99 + C$15.51 delivery |
| JLCPCB | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery |
| LCSC | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout |
| CubeMars | C$223.55 + C$28.68 delivery | - | C$223.55 + C$28.68 delivery | - |
| NorthPrint3D | C$65.00 + delivery at checkout | - | C$65.00 + delivery at checkout | - |
| **Total in C$** | **C$1,089.92** | **C$728.86** | **C$980.50** | **C$604.44** |
| **Total in US$** | **US$760.11** | **US$508.31** | **US$683.80** | **US$421.54** |

### OLGA Rail

| Supplier | Buy everything | You have motor, XIAO, filament | Cheapest, buy everything | Cheapest, you have motor, XIAO, filament |
|---|---|---|---|---|
| DigiKey | C$145.33, free delivery | C$86.50 + C$15.00 delivery | C$108.82 + C$15.00 delivery | C$49.99 + C$15.00 delivery |
| McMaster-Carr | C$297.38 + delivery at checkout | C$297.38 + delivery at checkout | C$103.90 + delivery at checkout | C$103.90 + delivery at checkout |
| AliExpress | C$10.20, free delivery | C$10.20, free delivery | C$144.91 + C$9.62 delivery | C$144.91 + C$9.62 delivery |
| JLCMC | C$19.33 + C$11.47 delivery | C$19.33 + C$11.47 delivery | C$19.33 + C$11.47 delivery | C$19.33 + C$11.47 delivery |
| JLCCNC | C$286.06 + C$36.82 delivery | C$286.06 + C$36.82 delivery | C$286.06 + C$27.82 delivery | C$286.06 + C$27.82 delivery |
| JLCPCB | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery |
| LCSC | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout |
| CubeMars | C$223.55 + C$28.68 delivery | - | C$223.55 + C$28.68 delivery | - |
| West3D | C$100.00 + delivery at checkout | C$100.00 + delivery at checkout | - | - |
| NorthPrint3D | C$65.00 + delivery at checkout | - | C$65.00 + delivery at checkout | - |
| **Total in C$** | **C$1,229.80** | **C$868.74** | **C$1,050.14** | **C$674.08** |
| **Total in US$** | **US$857.66** | **US$605.86** | **US$732.37** | **US$470.10** |

### One of each

| Supplier | Buy everything | You have motor, XIAO, filament | Cheapest, buy everything | Cheapest, you have motor, XIAO, filament |
|---|---|---|---|---|
| DigiKey | C$236.97, free delivery | C$167.40, free delivery | C$163.95, free delivery | C$94.38 + C$15.00 delivery |
| McMaster-Carr | C$361.56 + delivery at checkout | C$361.56 + delivery at checkout | C$132.82 + delivery at checkout | C$132.82 + delivery at checkout |
| AliExpress | C$41.50, free delivery | C$41.50, free delivery | C$195.98 + C$13.79 delivery | C$195.98 + C$13.79 delivery |
| JLCMC | C$48.84 + C$11.47 delivery | C$48.84 + C$11.47 delivery | C$48.84 + C$11.47 delivery | C$48.84 + C$11.47 delivery |
| JLCCNC | C$552.05 + C$36.82 delivery | C$552.05 + C$36.82 delivery | C$552.05 + C$36.82 delivery | C$552.05 + C$36.82 delivery |
| JLCPCB | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery |
| LCSC | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout | C$0.96 + delivery at checkout |
| CubeMars | C$447.09, free delivery | C$223.55 + C$28.68 delivery | C$447.09, free delivery | C$223.55 + C$28.68 delivery |
| West3D | C$100.00 + delivery at checkout | C$100.00 + delivery at checkout | - | - |
| NorthPrint3D | C$130.00 + delivery at checkout | - | C$130.00 + delivery at checkout | - |
| **Total in C$** | **C$1,972.28** | **C$1,577.85** | **C$1,738.79** | **C$1,359.36** |
| **Total in US$** | **US$1,375.47** | **US$1,100.39** | **US$1,212.63** | **US$948.02** |
<!-- /suppliers -->

* **Nearly everything comes from three shops:** DigiKey, McMaster-Carr and AliExpress. All tools do too. Six others sell one kind of thing each:

  | Shop | What you buy there | Why there |
  |---|---|---|
  | JLCCNC | the metal parts, CU01 to CU08 and CU10 | made from our files |
  | JLCPCB | the bare controller board, E03 | made from our files. Not needed with the perfboard |
  | JLCMC | axle pins SP03 to SP06, for OLGA Rail also racks MO06 and pinion MO07 | cut to our length, with the tight size the bearings need |
  | CubeMars | the motor MO01 and its setup adapter MO02 | the maker of the motor |
  | NorthPrint3D | PET-CF filament, K01 | a Canadian shop. DigiKey has none, on AliExpress it costs twice as much with delivery |
  | West3D | the rails of OLGA Rail, MO04 | says that the block has preload. The AliExpress rail is the second choice, costs less and saves this shop |
* **Delivery time:** AliExpress showed 5 to 19 January 2027 for most items. JLCMC and JLCCNC need 3 to 6 days to make the parts and 8 to 12 business days to send them. CubeMars says 7 to 15 business days.
* **DigiKey** showed US dollars (S23, S24 and K04 were read in C$). When its site is set to Canadian dollars the prices are 5 to 12 % higher than at the bank rate, and delivery is free from C$100.
* **JLCCNC:** the cheap delivery line takes parcels up to US$99 of goods. The cheapest way splits the order for that. One order for both grippers goes by UPS.

### The cheapest way

<!-- cheapest -->
* OLGA Link: second choice for E08, E36, S01, S03, S05, S10, S11, S18, S20, S26, S27, SP01, SP17, SP20, SP25. First choice for the rest.
* OLGA Rail: second choice for E08, E36, MO04, S03, S05, S07, S08, S09, S11, S15, S17, S18, S20, S22, S26, SP07, SP08, SP17, SP20. First choice for the rest.
* One of each: second choice for E08, E36, MO04, S01, S03, S05, S07, S08, S09, S10, S11, S15, S17, S18, S20, S22, S26, S27, SP01, SP07, SP08, SP17, SP20, SP25. First choice for the rest.
<!-- /cheapest -->

These lines stay with the first choice, although AliExpress has something like it:

<!-- kept -->
* E10: wire gauge of the AliExpress set not stated, this plug carries the motor current.
* E13: see E10.
* E15: the AliExpress set covers only one of the two plugs.
* MO06: the AliExpress rack has no holes and is hardened.
* SP04: the AliExpress pin is soft and has no stated tolerance.
* SP10: the hex width of the AliExpress sleeve is not stated.
* SP13: the AliExpress spring has no stated rate.
* SP14: the AliExpress spring has no stated preload.
* SP15: the AliExpress spring has no stated preload.
* SP19: this glue carries the grip force, so no copy.
* SP22: the AliExpress bottle is a copy brand.
* SP23: the AliExpress bottle is a copy brand.
<!-- /kept -->

## Check these before you order

1. **Print first.** Print the [test coupon](../mechanical/print_coupon/README.md) and all plastic parts. Order metal only when these fit. The CAD can still change a little. **For OLGA Link order the Cam Disc (CU04) last**, in a second order. It is the most expensive part. Print the trial cam first and move the hand with it, see [Build it in three rounds](../mechanical/link/BUILD.md#build-it-in-three-rounds).
2. **Motor (MO01).** Take V3.0 and KV75. The old AK45-10 looks alike and is still sold. Only the version with a CAN FD driver can be ordered now. A new motor also needs the setup adapter (MO02) once, for its CAN number and a bus speed of 1 Mbit/s.
3. **Thread depth in the motor ring.** In the maker CAD the first 3 mm of the holes in the front ring have no thread. Measure this on your motor before you order the Motor Plate and the M2.5 x 8 screws (S03).
4. **Metal parts (CU01 to CU08).** Get a real quote, our prices are guesses. The two Motor Plates have the same name in the CAD but are different parts. JLCCNC promises no H7 or h6 fit: mark the tight sizes on the 2D drawing, or ream the pin holes at home. The holes in the Lever Plates must fit the pins you bought.
5. **Axle pins (SP03 to SP06).** Buy g6, not the usual m6 dowel pins. An m6 pin can be up to 0.023 mm too big for the bearing (calculated).
6. **Bearings (SP01, SP02, SP25).** The AliExpress sellers do not state the play. Turn each bearing by hand and measure the outside before you glue it in. The roller bearings must be 13.00 mm or a little less.
7. **Shims (SP11, SP12).** Only a few packs were left, so order them early. If 5 x 7 x 0.5 is sold out, take 5 x 8 x 0.5 from the same page. It stands over the shield of the 695 bearing: press one on and turn the bearing. It must not rub.
8. **Pinion glue (SP19).** It carries the whole grip force of OLGA Rail, so buy real Loctite. The same bottle holds the pins in the Lever Plates of OLGA Link. It comes apart only with heat.
9. **Rails (MO04).** Rail and block must come from one maker. On AliExpress pick "150mm + MGN9C". The page opens on a block without a rail.
10. **Robot cable (E36 or E37).** Look at the tool port of your robot first. Wire by pin number, never by color: in the Same Sky cables red is GND and gray is +24 V.
11. **Circuit board (E03).** Send the files in `electrical/olga_board/jlcpcb`, the order page is explained in `ORDER.md` there.
12. **AliExpress options.** Most pages open on another size or color. Pick the option named in the table. The price is for that option. Many are offer prices.

**How to read the tables.** "Link" and "Rail" say how many one gripper needs. **Choice** means that AliExpress ships the item together with other Choice items, free from C$10. The notes for every line are in `olga.json`.

## Motor and drive

<!-- drive -->
| ID | Part | Link | Rail | First choice | Second choice |
|---|---|---|---|---|---|
| MO01 | **CubeMars AK45-10 V3.0 KV75 motor with driver**<br>24 V, gear 10:1, driver with CAN inside | 1 | 1 | [CubeMars AK45-10 V3.0 KV75](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html)<br>with driver, motor cable and serial cable<br>option "Model AK45-10 V3.0; Driver Board: CAN FD"<br>US$155.90 each<br>Add to cart is open | none |
| MO04 | **MGN9 rail 150 mm with one MGN9C block**<br>9 mm rail, 150 mm long | - | 4 | [West3D CNA1001](https://west3d.com/products/west3d-printing-mgn9c-1r-150-linear-rails-with-carriages)<br>one stainless rail 150 mm with one MGN9C block<br>option "MGN9C, 1R, 150 mm"<br>C$25.00<br>Available | [AliExpress 1005008703310142](https://www.aliexpress.com/item/1005008703310142.html)<br>one rail 150 mm with one MGN9C block, no class stated<br>option "150mm + MGN9C"<br>C$14.60, free delivery<br>Only 10 left at the deal price |
| MO06 | **Rack module 1, 78 mm, 3 counterbored side holes**<br>module 1, 10 x 12 x 78 mm, hardened, holes at 7, 39 and 71 mm | - | 2 | [JLCMC CALB-C2-JP-1.0-ZD-L78-A7-B32-C32](https://jlcmc.com/product/s/C06/CALB/straight-rack)<br>holes at 7, 39 and 71 mm, the same from both ends<br>option "S45C, Blackened, L Size Specification Type, HRC40~45, module 1.0, ZD, L 78, A 7, B 32, C 32"<br>US$4.6954 each<br>Backorder, ships within 4 days | [AliExpress 1005009095996465](https://www.aliexpress.com/item/1005009095996465.html)<br>hardened bar 500 mm without holes, must be cut and drilled<br>option "1M 10x12x500mm + Quenching"<br>C$26.79 each + C$6.20 delivery<br>2000 available |
| MO07 | **Pinion module 1, 24 teeth, bore 12**<br>module 1, 24 teeth, 10 mm wide, bore 12 H7, hardened | - | 1 | [JLCMC CCLD-C2E1-CJ-1.0-24-B10-A-P12](https://jlcmc.com/product/s/C06/CCLD/standard-spur-gear-pressure-angle-20-module-1)<br>plain round bore<br>option "S45C, Blackened, Round Hole Type, HRC40~45, 1.0, 24, B10, shape A, P12"<br>US$4.0891 each<br>Backorder, ships within 5 days | [AliExpress 1005013724971491](https://www.aliexpress.com/item/1005013724971491.html)<br>bore 12 with keyway, tolerance not stated<br>option "1M24T Bore12-K4"<br>C$8.96 each + C$8.34 delivery<br>100 available |
<!-- /drive -->

* MO01: The cable in the box may have a plug with a long head. OLGA Rail has no room for it, so the bare plug (E39) is on the list.
* MO04: First choice is four sets, so two rails are left over. The second choice is two sets and two loose blocks (MO05) from the same page.
* MO06: The page takes whole millimeters only. The code in the table fits the holes in the Jaw.
* MO06, MO07 and the pins SP03 to SP06 come from one shop. Order them together.

## Metal parts made to order

**No quote yet.** Our files were not sent to anyone. The prices are guesses from public price examples for parts like these.

<!-- custom -->
| ID | Part | For | Material and size | Pieces | Low | Likely | High | If you order more |
|---|---|---|---|---|---|---|---|---|
| CU01 | Robot Plate | Link and Rail | 6061, 70.4 x 58 x 8 mm, 57.0 g | 1 | US$18 | US$35 | US$80 | 2 pcs about US$22 to 28 each, 5 pcs about 15 to 20 each |
| CU02 | Hub | Rail | 6061, 34 x 34 x 14.1 mm, 8.1 g | 1 | US$12 | US$30 | US$60 | 3 pcs about US$12 to 15 each, 5 pcs about 9 to 12 each |
| CU03 | Jaw | Rail | 6061, 106.4 x 36.55 x 22.2 mm, 48.9 g | 2 | US$56 | US$100 | US$220 | price is for each at 2 pcs; 4 pcs about US$30 to 40 each |
| CU04 | Cam Disc | Link | 7075, 89.4 x 89.4 x 11.2 mm, 68.2 g | 1 | US$40 | US$80 | US$200 | 2 pcs about US$50 to 65 each |
| CU05 | Lever Plate, one right and one left | Link | 7075, 91.24 x 18.72 x 4 mm, 11.4 g each | 2 | US$24 | US$44 | US$80 | not looked at, two single pieces |
| CU06 | Motor Plate, Link | Link | 5052 or 6061, 90.4 x 70.6 x 3 mm, 16.0 g | 1 | US$5 | US$14 | US$35 | 2 pcs about US$9 to 12 each |
| CU07 | Motor Plate, Rail | Rail | 5052 or 6061, 70 x 60.25 x 3 mm, 16.0 g | 1 | US$5 | US$12 | US$30 | 2 pcs about US$8 to 10 each |
| CU08 | Deck | Rail | 5052, 155.8 x 30 x 1.5 mm, 17.6 g | 1 | US$3 | US$10 | US$25 | 2 pcs about US$6 to 8 each |
| CU09 | UR Adapter for UR20 and UR30 | UR20, UR30 | 6061, 100 x 100 x 12 mm, 194 g | 1 | US$28 | US$50 | US$120 | 2 pcs about US$32 to 40 each |
| CU10 | Foot Strip, four equal pieces | Link and Rail | 5052 or 6061, 23.8 x 9.4 x 3 mm, 1.6 g | 4 | US$4 | US$10 | US$24 | 8 pieces about US$2 each |
<!-- /custom -->

* Supplier: [JLCCNC, milled and turned parts](https://jlccnc.com/cnc-machining-quote) and [JLCCNC, sheet metal](https://jlccnc.com/sheet-metal-quote). "Low", "Likely" and "High" are for all pieces of one gripper.
* Finish: the Jaws, the Lever Plates and the Deck are anodized black, bead blasting must be picked extra. The Cam Disc gets a hard black layer of 0.05 mm. Robot Plate, Hub and both Motor Plates stay as machined. The drawing decides.
* The sheet metal service has only aluminum 5052. The drawings of the plates allow 5052 and 6061.
* JLCCNC has a [monthly offer](https://jlccnc.com/events/monthly-cnc-prototyping-subsidy) for small 6061 parts at US$2 or US$7 each. The Motor Plates may fit into it, the staff decide. Not counted here.

## Bearings, pins, springs and small parts

<!-- bearings -->
| ID | Part | Link | Rail | First choice | Second choice |
|---|---|---|---|---|---|
| SP01 | **Ball bearing 688-2RS, 8 x 16 x 5**<br>8 x 16 x 5 mm, rubber seals | 8 | - | [AliExpress 1005008537901204](https://www.aliexpress.com/item/1005008537901204.html)<br>688-2RS, black seals<br>option "688-2RS; ABEC-9 (10PCS)"<br>C$9.99 for 10, Choice<br>4991 available | [AliExpress 1005009937401862](https://www.aliexpress.com/item/1005009937401862.html)<br>688-2RS, play class not stated<br>option "688 8x16x5mm; 2RS; 10PCS"<br>C$4.99 for 10 + C$4.17 delivery<br>990 available |
| SP02 | **Ball bearing 695-2Z, 5 x 13 x 4, for the cam rollers**<br>5 x 13 x 4 mm, metal shields, chrome steel | 2 | - | [AliExpress 32819517870](https://www.aliexpress.com/item/32819517870.html)<br>695ZZ, chrome steel stated<br>C$5.59 for 10, Choice<br>4931 available | [AliExpress 1005008537901204](https://www.aliexpress.com/item/1005008537901204.html)<br>695ZZ, play class not stated<br>option "695ZZ; ABEC-9 (10PCS)"<br>C$9.58 for 10, Choice<br>4997 available |
| SP25 | **Ball bearing 695-2RS, 5 x 13 x 4**<br>5 x 13 x 4 mm, rubber seals | 8 | - | [AliExpress 1005008537901204](https://www.aliexpress.com/item/1005008537901204.html)<br>695-2RS, black seals<br>option "695-2RS; ABEC-9 (10PCS)"<br>C$9.58 for 10, Choice<br>4990 available | [AliExpress 1005009937401862](https://www.aliexpress.com/item/1005009937401862.html)<br>695-2RS, 20 pieces<br>option "695 5x13x4mm; 2RS; 20Pcs"<br>C$6.79 for 20 + C$4.17 delivery<br>993 available |
| SP03 | **Axle pin 8 x 24, g6 or h6**<br>g6 or h6, hardened | 6 | - | [JLCMC BACA-M1G1-D8-L24](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance)<br>hardened shaft, hard chrome, g6, cut to 24 mm<br>option "Material SUJ2; Surface treatment Hard Chrome Plating; D 8; L 24"<br>US$6.59 for 10<br>Backorder | none |
| SP04 | **Axle pin 8 x 12, g6 or h6**<br>g6 or h6, hardened | 2 | - | [JLCMC BACA-M1G1-D8-L12](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance)<br>hardened shaft, hard chrome, g6, cut to 12 mm<br>option "Material SUJ2; Surface treatment Hard Chrome Plating; D 8; L 12"<br>US$1.81 each<br>Backorder | [AliExpress 1005003729421711](https://www.aliexpress.com/item/1005003729421711.html)<br>Cylindrical pin 304 stainless, GB119, soft, tolerance not stated<br>option "M8 x2pcs; 12mm"<br>C$1.76 for 2 + C$3.99 delivery<br>9940 available |
| SP05 | **Axle pin 5 x 36, g6 or h6**<br>g6 or h6, hardened | 4 | - | [JLCMC BACA-M1G1-D5-L36](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance)<br>hardened shaft, hard chrome, g6, cut to 36 mm<br>option "Material SUJ2; Surface treatment Hard Chrome Plating; D 5; L 36"<br>US$6.79 for 10<br>Backorder | none |
| SP06 | **Axle pin 5 x 10, g6 or h6**<br>g6 or h6, hardened | 2 | - | [JLCMC BACA-M1G1-D5-L10](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance)<br>hardened shaft, hard chrome, g6, cut to 10 mm<br>option "Material SUJ2; Surface treatment Hard Chrome Plating; D 5; L 10"<br>US$1.79 each<br>Backorder | [AliExpress 1005013696144166](https://www.aliexpress.com/item/1005013696144166.html)<br>hardened bearing steel rollers, tolerance class not stated<br>option "5x10mm-50pcs"<br>C$6.32 for 50 + C$4.27 delivery<br>4999 available |
| SP07 | **Dowel pin 6 x 12, m6**<br>ISO 8734 or similar, 6 m6, 12 long | 1 | 1 | [McMaster-Carr 98380A149](https://www.mcmaster.com/98380A149/)<br>416 stainless, m6, sold singly<br>US$3.59 each<br>In stock | [AliExpress 1005003729421711](https://www.aliexpress.com/item/1005003729421711.html)<br>Cylindrical pin 304 stainless, GB119, soft, tolerance not stated<br>option "M6 x5pcs; 12mm"<br>C$2.17 for 5 + C$3.99 delivery<br>9924 available |
| SP08 | **Dowel pin 3 x 12, m6**<br>ISO 8734, 3 m6 (+0.002 to +0.008), 12 long | - | 4 | [McMaster-Carr 91595A112](https://www.mcmaster.com/91595A112/)<br>52100, HRC 52, m6<br>US$11.34 for 50<br>In stock | [AliExpress 1005003729421711](https://www.aliexpress.com/item/1005003729421711.html)<br>Cylindrical pin 304 stainless, GB119, soft, tolerance not stated<br>option "M3 x10pcs; 12mm"<br>C$1.84 for 10 + C$3.99 delivery<br>9625 available |
| SP10 | **Threaded sleeve M4 x 8, hex 7**<br>female and female, steel, 7 mm across flats, 8.0 long | 6 | - | [DigiKey 732-10534-ND](https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/970080471/6174754)<br>Wuerth 970080471, 7 mm hex<br>US$0.39 each<br>In-Stock: 2,441 | [AliExpress 1005008531258492](https://www.aliexpress.com/item/1005008531258492.html)<br>hex width not stated<br>option "M4 5pcs; 8mm"<br>C$2.55 for 5 + C$7.64 delivery<br>2906 available |
| SP11 | **Shim ring 5 x 7 x 0.5**<br>DIN 988, stainless, 0.5 thick | 8 | - | [AliExpress 1005001878233881](https://www.aliexpress.com/item/1005001878233881.html)<br>HZYUEGOU, DIN 988, 304 stainless<br>option "M5x7xThick 50pcs; 0.5mm thick"<br>C$3.25 for 50, Choice<br>Only 3 left | [AliExpress 1005002301164770](https://www.aliexpress.com/item/1005002301164770.html)<br>DIN 988, 304 stainless<br>option "M5x7xThick 50pcs; 0.5mm thick"<br>C$3.79 for 50, Choice<br>Only 2 left |
| SP12 | **Shim ring 3 x 6 x 0.1**<br>DIN 988, stainless | - | 16 | [AliExpress 1005001878233881](https://www.aliexpress.com/item/1005001878233881.html)<br>DIN 988, 304 stainless<br>option "M3x6xThick 50pcs; 0.1mm thick"<br>C$3.12 for 50, Choice<br>Only 5 left | [AliExpress 1005002301164770](https://www.aliexpress.com/item/1005002301164770.html)<br>DIN 988, 304 stainless<br>option "M3x6xThick 50pcs; 0.1mm thick"<br>C$3.69 for 50, Choice<br>Only 3 left |
| SP13 | **Compression spring 24.8 x 2.44 x 101.6**<br>24.8 mm outside, 2.44 mm wire, 101.6 mm long, 2.80 N/mm | 2 | - | [McMaster-Carr 9657K517](https://www.mcmaster.com/9657K517/)<br>steel, pack of 6<br>US$12.31 for 6<br>In stock | [AliExpress 1005006145247225](https://www.aliexpress.com/item/1005006145247225.html)<br>same size, rate not stated<br>option "100mm (5Pcs); 2.5mm; 25mm"<br>C$12.39 for 5, free delivery<br>1987 available |
| SP14 | **Extension spring stock 12.7 x 1.19**<br>outside 12.70, wire 1.194, sold as 914 mm length, preload 1.19 lb (5.3 N) | - | 2 | [McMaster-Carr 9664K44](https://www.mcmaster.com/9664K44/)<br>steel, 36 in<br>US$9.14<br>In stock | [AliExpress 1005005274827579](https://www.aliexpress.com/item/1005005274827579.html)<br>1.2 x 13 x 1000 mm, preload not stated<br>option "1.2x13x1000mm"<br>C$15.25, free delivery<br>986 available |
| SP15 | **Extension spring stock 7.95 x 0.89**<br>outside 7.95, wire 0.889, sold as 914 mm length, preload 0.96 lb (4.3 N) | - | 2 | [McMaster-Carr 9664K17](https://www.mcmaster.com/9664K17/)<br>steel, 36 in<br>US$6.76<br>In stock | [AliExpress 1005013253325206](https://www.aliexpress.com/item/1005013253325206.html)<br>0.9 x 8 x 1000 mm, preload not stated<br>option "1000mm; 0.9mm; 8mm"<br>C$26.79 for 2 + C$15.65 delivery<br>10000 available |
| SP16 | **Rubber strip 1/16 in (1.6) thick, self adhesive**<br>neoprene, 60 to 70 Shore A, cut to 4.4 x 7 | 4 | - | [McMaster-Carr 1376N13](https://www.mcmaster.com/1376N13-1376N134/)<br>neoprene 60A, 1 in x 36 in x 1/16 in<br>US$4.45<br>In stock | [AliExpress 1005012029599439](https://www.aliexpress.com/item/1005012029599439.html)<br>1.5 mm thick, hardness not stated<br>option "black; 1.5mm; 26mm; 1m"<br>C$8.29, Choice<br>1962 available |
<!-- /bearings -->

* SP02 and SP25 have the same size. The sealed ones (SP25) go into the arms, the two shielded ones (SP02) run in the cam groove. Do not mix them up: seals would drag there.
* SP03 and SP05: Ten cost less than four single ones.
* SP06: These two pins carry the cam rollers. Do not take soft stainless pins.
* SP13: No cutting. One pack does three grippers.
* SP14 and SP15: Cut two pieces of 64 mm and two of 83 mm. One length of each is enough for five grippers. No hooks, the coils screw onto the printed Spring Plug.
* SP16: The strip is 1.59 mm thick, plus or minus 0.4. Measure it, because it sets where the hand stops.

## Screws, washers and inserts

<!-- screws -->
| ID | Part | Link | Rail | First choice | Second choice |
|---|---|---|---|---|---|
| S01 | **M2.5 x 5 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, class 10.9, black, threaded to the head. Head 5 x 1.5, 1.5 mm key | 2 | - | [McMaster-Carr 91294A012](https://www.mcmaster.com/91294A012/)<br>black alloy steel, class 10.9<br>US$7.48 for 25<br>In stock | [AliExpress 1005008828481165](https://www.aliexpress.com/item/1005008828481165.html)<br>DIN 7991 countersunk hex socket, class 10.9, black<br>option "M2.5 (100pcs) + 5mm"<br>C$4.22 for 100, Choice<br>49965 available |
| S03 | **M2.5 x 8 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, class 10.9, black, threaded to the head. Head 5 x 1.5, 1.5 mm key | 6 | 6 | [McMaster-Carr 91294A035](https://www.mcmaster.com/91294A035/)<br>black alloy steel, class 10.9<br>US$8.05 for 25<br>In stock | [AliExpress 1005008828481165](https://www.aliexpress.com/item/1005008828481165.html)<br>DIN 7991 countersunk hex socket, class 10.9, black<br>option "M2.5 (100pcs) + 8mm"<br>C$4.63 for 100, Choice<br>Only 10 left |
| S05 | **M3 x 8 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, class 10.9, black, threaded to the head. Head 6 x 1.7, 2 mm key | 5 | 16 | [McMaster-Carr 91294A128](https://www.mcmaster.com/91294A128/)<br>black alloy steel, class 10.9<br>US$5.82 for 100<br>In stock | [AliExpress 32800975883](https://www.aliexpress.com/item/32800975883.html)<br>HZYUEGOU, DIN 7991 countersunk hex socket, class 10.9, black<br>option "10.9 class steel + M3 50pcs + 8mm"<br>C$2.93 for 50, Choice<br>Only 3 left |
| S07 | **M3 x 12 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, class 10.9, black, threaded to the head. Head 6 x 1.7, 2 mm key | - | 6 | [McMaster-Carr 91294A132](https://www.mcmaster.com/91294A132/)<br>black alloy steel, class 10.9<br>US$7.34 for 100<br>In stock | [AliExpress 32800975883](https://www.aliexpress.com/item/32800975883.html)<br>HZYUEGOU, DIN 7991 countersunk hex socket, class 10.9, black<br>option "10.9 class steel + M3 50pcs + 12mm"<br>C$3.44 for 50, Choice<br>13 available |
| S08 | **M3 x 20 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, class 10.9, black, threaded to the head. Head 6 x 1.7, 2 mm key | - | 2 | [McMaster-Carr 91294A136](https://www.mcmaster.com/91294A136/)<br>black alloy steel, class 10.9<br>US$11.03 for 100<br>In stock | [AliExpress 1005008828481165](https://www.aliexpress.com/item/1005008828481165.html)<br>DIN 7991 countersunk hex socket, class 10.9, black<br>option "M3 (50pcs) + 20mm"<br>C$5.09 for 50, Choice<br>Only 2 left |
| S09 | **M3 x 40 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, threaded to the head. Head 6 x 1.7, 2 mm key | - | 4 | [McMaster-Carr 92125A150](https://www.mcmaster.com/92125A150/)<br>18-8 stainless, bright<br>US$5.39 for 25<br>In stock | [AliExpress 32800975883](https://www.aliexpress.com/item/32800975883.html)<br>HZYUEGOU, DIN 7991 countersunk hex socket, class 10.9, black<br>option "10.9 class steel + M3 50pcs + 40mm"<br>C$6.09 for 50, Choice<br>1983 available |
| S10 | **M3 x 50 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, threaded to the head. Head 6 x 1.7, 2 mm key | 2 | - | [McMaster-Carr 92125A151](https://www.mcmaster.com/92125A151/)<br>18-8 stainless, bright<br>US$7.92 for 50<br>In stock | [AliExpress 32800975883](https://www.aliexpress.com/item/32800975883.html)<br>HZYUEGOU, DIN 7991 countersunk hex socket, class 10.9, black<br>option "10.9 class steel + M3 50pcs + 50mm"<br>C$7.39 for 50, Choice<br>1990 available |
| S11 | **M4 x 10 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, class 10.9, black, threaded to the head. Head 8 x 2.3, 2.5 mm key | 10 | 4 | [McMaster-Carr 91294A190](https://www.mcmaster.com/91294A190/)<br>black alloy steel, class 10.9<br>US$6.38 for 100<br>In stock | [AliExpress 32800975883](https://www.aliexpress.com/item/32800975883.html)<br>HZYUEGOU, DIN 7991 countersunk hex socket, class 10.9, black<br>option "10.9 class steel + M4 10pcs + 10mm"<br>C$2.37 for 10, Choice<br>1975 available |
| S15 | **M3 x 6 socket head cap screw**<br>ISO 4762, head 5.5 x 3, 2.5 mm key | - | 16 | [McMaster-Carr 91290A111](https://www.mcmaster.com/91290A111/)<br>black, class 12.9<br>US$11.59 for 100<br>In stock | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>socket head cap screw, class 8.8, black<br>option "M3 40pcs + 6mm"<br>C$3.18 for 40, Choice<br>7985 available |
| S17 | **M3 x 12 socket head cap screw**<br>ISO 4762, class 12.9, head 5.5 x 3, 2.5 mm key | - | 10 | [McMaster-Carr 91290A500](https://www.mcmaster.com/91290A500/)<br>black, class 12.9<br>US$5.87 for 100<br>In stock | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>socket head cap screw, class 8.8, black<br>option "M3 40pcs + 12mm"<br>C$3.72 for 40, Choice<br>7995 available |
| S18 | **M5 x 16 socket head cap screw**<br>ISO 4762, head 8.5 x 5, 4 mm key | 2 | 2 | [McMaster-Carr 95263A374](https://www.mcmaster.com/95263A374/)<br>class 12.9, zinc flake coated<br>US$5.92 for 25<br>In stock | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>socket head cap screw, class 8.8, black<br>option "M5 10pcs + 16mm"<br>C$3.89 for 10, Choice<br>7994 available |
| S20 | **M6 x 10 low head screw**<br>DIN 7984, class 8.8, head 10 x 4, 4 mm key | 4 | 4 | [McMaster-Carr 93070A141](https://www.mcmaster.com/93070A141/)<br>class 8.8, black<br>US$8.11 for 50<br>In stock | [AliExpress 1005008877279236](https://www.aliexpress.com/item/1005008877279236.html)<br>DIN 7984 low head, class 8.8, black<br>option "10pcs M6 + 10mm"<br>C$4.03 for 10, Choice<br>49952 available |
| S22 | **M2 x 6 thread forming screw for plastic**<br>pan head, 18-8 stainless, hole 1.6 | - | 4 | [McMaster-Carr 99461A915](https://www.mcmaster.com/99461A915/)<br>for plastic, 18-8 stainless<br>US$5.40 for 25<br>In stock | [AliExpress 1005007721830160](https://www.aliexpress.com/item/1005007721830160.html)<br>pan head, Phillips, black carbon steel, self tapping, sold as wood screws<br>option "200pcs M2 + 6mm"<br>C$3.55 for 200, Choice<br>49968 available |
| S23 | **M3 washer**<br>ISO 7089, 3.2 x 7 x 0.5, zinc | - | 4 | [DigiKey H767-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-003/274978)<br>B&F MFWZ 003<br>C$3.10 for 100<br>In-Stock: 36,621 | [AliExpress 1005009412753888](https://www.aliexpress.com/item/1005009412753888.html)<br>304 stainless, black<br>option "M3x7x0.5 50pcs"<br>C$3.17 for 50, Choice<br>14 available |
| S24 | **M5 washer**<br>ISO 7089, 5.3 x 10 x 1, zinc | 2 | 2 | [DigiKey H769-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980)<br>B&F MFWZ 005<br>C$1.65 for 100<br>In-Stock: 677 | [AliExpress 1005009412753888](https://www.aliexpress.com/item/1005009412753888.html)<br>304 stainless, black<br>option "M5x10x1 30pcs"<br>C$2.81 for 30, Choice<br>20 available |
| S26 | **M3 heat-set insert, brass**<br>4.7 outside, 4.3 long, hole 4.0 | 7 | 28 | [McMaster-Carr 94459A130](https://www.mcmaster.com/94459A130/)<br>4.3 long<br>US$10.91 for 50<br>In stock | [AliExpress 1005008666672949](https://www.aliexpress.com/item/1005008666672949.html)<br>4.5 outside, 4 long<br>option "M3 (OD4.5mm) 50pcs + Length 4mm"<br>C$4.05 for 50, Choice<br>Only 5 left |
| S27 | **M5 flange nut, steel**<br>DIN 6923 / ISO 4161, class 8, zinc, 8 across flats, 5 high, flange 11.8 | 2 | - | [McMaster-Carr 90374A111](https://www.mcmaster.com/90374A111/)<br>zinc plated steel, class 8<br>US$5.60 for 100<br>In stock | [AliExpress 4000224495098](https://www.aliexpress.com/item/4000224495098.html)<br>HZYUEGOU, DIN 6923, stainless, with teeth under the flange<br>option "M5 25pcs"<br>C$3.80 for 25, Choice<br>can be ordered |
| S29 | **Nut M3, hexagon**<br>DIN 934 / ISO 4032, class 8, 5.5 across flats, 2.4 high | - | 4 | [McMaster-Carr 90592A085](https://www.mcmaster.com/90592A085/)<br>steel hex nut, class 8, M3 x 0.5, 5.5 wide, 2.4 high, pack of 100<br>US$2.94 for 100<br>In stock | [DigiKey H762-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MHNZ-003/274973)<br>BFirst Industrial MHNZ 003, zinc plated, 5.51 wide, sold from 100 pieces<br>US$11.42 for 100<br>In-Stock: 24,300 |
<!-- /screws -->

* S09 and S10: McMaster-Carr has them only in bright stainless steel. AliExpress has them in black.
* S05: Not longer than 8 mm. The holes in the rail blocks are 3 mm deep.
* S20: Not longer than 10 mm, the threads in the robot flange are short. For an older UR5 (CB3) grind the four screws to 9.0 mm.
* S26: The AliExpress insert is 0.2 mm thinner. Try one in the fit coupon first.
* S22: The thread shape of the AliExpress screw is not stated. Try one in a test print.

## Grease and glue

<!-- glue -->
| ID | Part | Link | Rail | First choice | Second choice |
|---|---|---|---|---|---|
| SP17 | **Grease, lithium, for racks, cam groove and rails**<br>lithium soap, mineral oil, NLGI 1 to 2, no solid particles | 1 for both | 1 for both | [McMaster-Carr 1378K37](https://www.mcmaster.com/1378K37/)<br>Lubriplate 630-AA, 1.75 fl oz<br>US$9.90<br>In stock | [AliExpress 1005012849069565](https://www.aliexpress.com/item/1005012849069565.html)<br>60 g, grade not stated<br>option "1PC; No plug"<br>C$7.52, Choice<br>can be ordered |
| SP19 | **Retaining compound Loctite 638**<br>high strength, fills gaps to 0.25 mm, 10 ml | 1 for both | 1 for both | [McMaster-Carr 91458A433](https://www.mcmaster.com/91458A433/)<br>Loctite 638, 0.34 fl oz<br>US$25.36<br>In stock | [AliExpress 1005008151712024](https://www.aliexpress.com/item/1005008151712024.html)<br>copy brand, do not use for the pinion<br>option "638-10ML"<br>C$4.19 + C$3.59 delivery<br>32 available |
| SP20 | **Epoxy glue, two parts**<br>for metal in printed parts | 1 for both | 1 for both | [McMaster-Carr 1813A221](https://www.mcmaster.com/1813A221/)<br>Loctite 1C, two tubes, 4 fl oz<br>US$18.29<br>In stock | [AliExpress 1005008998206874](https://www.aliexpress.com/item/1005008998206874.html)<br>Epoxy AB glue 50 ml, 30 min, for wood, plastic, metal<br>option "50ml"<br>C$8.49, Choice<br>996 available |
| SP21 | **Super glue**<br>cyanoacrylate, thin, small tube | 1 for both | 1 for both | [McMaster-Carr 7520A13](https://www.mcmaster.com/7520A13/)<br>Loctite 495, 0.1 fl oz<br>US$6.43<br>In stock | [AliExpress 1005009262048799](https://www.aliexpress.com/item/1005009262048799.html)<br>Loctite 495, 20 g, seller says 100% original<br>option "Loctite 495 20g"<br>C$9.99 + C$7.87 delivery<br>1913 available |
| SP22 | **Threadlocker Loctite 243, medium**<br>blue, oil tolerant | 1 for both | 1 for both | [McMaster-Carr 91458A115](https://www.mcmaster.com/91458A115/)<br>bottle, 10 ml<br>US$18.42<br>In stock | [AliExpress 1005008151712024](https://www.aliexpress.com/item/1005008151712024.html)<br>copy brand, 10 ml<br>option "243-10ML"<br>C$4.11 + C$3.59 delivery<br>57 available |
| SP23 | **Threadlocker Loctite 222MS, low strength**<br>purple, for small screws | 1 | 1 | [McMaster-Carr 91458A130](https://www.mcmaster.com/91458A130/)<br>capsule 0.6 ml, for one use<br>US$3.41<br>In stock | [AliExpress 1005008151712024](https://www.aliexpress.com/item/1005008151712024.html)<br>copy brand, 10 ml<br>option "222-10ML"<br>C$4.19 + C$3.59 delivery<br>40 available |
<!-- /glue -->

* SP19 and SP22 are for metal in metal only. Bearings and pins in printed parts get epoxy (SP20). No glue joint on PET-CF was tested yet, so glue one test ring first.
* SP19: On aluminum it has about half its strength after a day and 60 % after a week, says the maker. Let the glued parts rest for a week.

## Controller board

The same board goes into both grippers. Two boards need twice the parts, but one order of five bare boards is enough.

<!-- board -->
| ID | Part | Link | Rail | First choice | Second choice |
|---|---|---|---|---|---|
| E01 | **XIAO ESP32-S3, no header soldered**<br>21 x 17.8 mm, ESP32-S3, USB-C | 1 | 1 | [DigiKey 1597-113991114-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991114/19285530)<br>Seeed 113991114<br>US$7.49 each<br>In-Stock: 5,522 | [AliExpress 1005006987905528](https://www.aliexpress.com/item/1005006987905528.html)<br>Seeed XIAO ESP32-S3<br>option "1pc"<br>C$12.08 each + C$10.34 delivery<br>23 available |
| E03 | **Bare controller board, 5 pieces**<br>70 x 50 x 1.6 mm, FR-4, 2 layers, 1 oz, HASL with lead, green | 1 | 1 | [JLCPCB online quote](https://cart.jlcpcb.com/quote)<br>5 boards, 2 layers<br>X 70, Y 50, quantity 5, 2 layers, 1.6 mm, HASL (with lead)<br>US$2.00 for 5<br>made to order, 2 days build time | none |
| E05 | **U1: low socket strip 1 x 7**<br>2.54 mm pitch, 4.6 mm high | 2 | 2 | [DigiKey 612-SLW-107-01-T-S-ND](https://www.digikey.ca/en/products/detail/samtec-inc/SLW-107-01-T-S/1104829)<br>Samtec SLW-107-01-T-S<br>US$0.97 each<br>In-Stock: 86 | none |
| E06 | **U2: CAN chip MCP2562-E/P**<br>DIP-8, 5 V with 3.3 V logic pin | 1 | 1 | [DigiKey MCP2562-E/P-ND](https://www.digikey.ca/en/products/detail/microchip-technology/MCP2562-E-P/4079966)<br>Microchip MCP2562-E/P<br>US$1.31 each<br>In-Stock: 413 | none |
| E07 | **U3: 24 V to 5 V converter, 1 A**<br>1 A, SIP-3, low body | 1 | 1 | [DigiKey 1951-2747-ND](https://www.digikey.ca/en/products/detail/traco-power/TSR-1-2450/9383780)<br>Traco TSR 1-2450<br>US$6.28 each<br>In-Stock: 42,040 | none |
| E08 | **U4: RS485 chip, 3.3 V**<br>DIP-8, pins as SN75176 | 1 | 1 | [DigiKey 296-14047-5-ND](https://www.digikey.ca/en/products/detail/texas-instruments/SN75HVD12P/522599)<br>Texas Instruments SN75HVD12P<br>US$8.89 each<br>In-Stock: 309 | [AliExpress 33025227461](https://www.aliexpress.com/item/33025227461.html)<br>MAX3485 in DIP-8, pack of 10<br>option "MAX3485CPA"<br>C$3.62 for 10, Choice<br>Only 7 left |
| E09 | **J1: JST XH header, 4 pins, upright**<br>B4B-XH-A, 2.5 mm pitch | 1 | 1 | [DigiKey 455-B4B-XH-A-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B4B-XH-A/1651047)<br>JST B4B-XH-A<br>US$0.17 each<br>In-Stock: 66,099 | [AliExpress 1005009087160808](https://www.aliexpress.com/item/1005009087160808.html)<br>ten sets of header, plug and 30 cm wires<br>option "XH 2.54mm + 30CM + 4P"<br>C$5.39 for 10, Choice<br>11 available |
| E10 | **J2: JST XH header, 6 pins, upright**<br>B6B-XH-A, 2.5 mm pitch | 1 | 1 | [DigiKey 455-B6B-XH-A-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B6B-XH-A/1000381)<br>JST B6B-XH-A<br>US$0.23 each<br>In-Stock: 19,895 | [AliExpress 1005009087160808](https://www.aliexpress.com/item/1005009087160808.html)<br>ten sets of header, plug and 30 cm wires<br>option "XH 2.54mm + 30CM + 6p"<br>C$6.79 for 10, Choice<br>Only 10 left |
| E12 | **JST XH plug housing, 4 pins**<br>XHP-4 | 1 | 1 | [DigiKey 455-2267-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-4/683353)<br>JST XHP-4<br>US$0.10 each<br>In-Stock: 42,231 | [AliExpress 1005009087160808](https://www.aliexpress.com/item/1005009087160808.html)<br>same set as in E09<br>option "XH 2.54mm + 30CM + 4P"<br>C$5.39 for 10, Choice<br>11 available |
| E13 | **JST XH plug housing, 6 pins**<br>XHP-6 | 1 | 1 | [DigiKey 455-2218-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-6/1651016)<br>JST XHP-6<br>US$0.10 each<br>In-Stock: 80,813 | [AliExpress 1005009087160808](https://www.aliexpress.com/item/1005009087160808.html)<br>same set as in E10<br>option "XH 2.54mm + 30CM + 6p"<br>C$6.79 for 10, Choice<br>Only 10 left |
| E15 | **JST XH lead, contact crimped on both ends**<br>22 AWG, 12 in (305 mm), black | 6 | 6 | [DigiKey 455-3241-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/ASXHSXH22K305/6684932)<br>JST ASXHSXH22K305<br>US$0.90 each<br>In-Stock: 16,135 | [AliExpress 1005009087160808](https://www.aliexpress.com/item/1005009087160808.html)<br>sets with wires, see E09 and E10<br>option "XH 2.54mm + 30CM + 4P"<br>C$5.39 for 10, Choice<br>11 available |
| E16 | **F1: resettable fuse**<br>30 V, holds 1.35 A, disc 8.9 mm, legs 5.05 mm apart | 1 | 1 | [DigiKey RUEF135HF-ND](https://www.digikey.ca/en/products/detail/littelfuse-inc/RUEF135/5016005)<br>Littelfuse RUEF135<br>US$0.54 each<br>In-Stock: 25,911 | [AliExpress 1005005519954869](https://www.aliexpress.com/item/1005005519954869.html)<br>PTC fuse, 10 pieces<br>option "RUEF135 30V 1.35A"<br>C$3.04 for 10, Choice<br>85232 available |
| E17 | **D1: Schottky diode 60 V 2 A**<br>DO-15 | 1 | 1 | [DigiKey SB260-E3/54GICT-ND](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198)<br>Vishay SB260-E3/54<br>US$0.79 each<br>In-Stock: 11,691 | [AliExpress 4000208639579](https://www.aliexpress.com/item/4000208639579.html)<br>SR260, 60 V 2 A, DO-15, 20 pieces<br>option "SR260"<br>C$2.89 for 20, Choice<br>99970 available |
| E18 | **D2: spike clamp P6KE30A**<br>one-way, 25.6 V stand-off, DO-15 | 1 | 1 | [DigiKey P6KE30ALFCT-ND](https://www.digikey.ca/en/products/detail/littelfuse-inc/P6KE30A/285938)<br>Littelfuse P6KE30A<br>US$0.66 each<br>In-Stock: 8,212 | [AliExpress 1005013117719269](https://www.aliexpress.com/item/1005013117719269.html)<br>20 pieces<br>option "P6KE30A"<br>C$4.41 for 20, Choice<br>3850 available |
| E19 | **D3: Schottky diode 40 V 1 A**<br>1N5819, DO-41 | 1 | 1 | [DigiKey 1801-1N5819CT-ND](https://www.digikey.ca/en/products/detail/taiwan-semiconductor-corporation/1N5819/7357079)<br>Taiwan Semiconductor 1N5819<br>US$0.32 each<br>In-Stock: 9,221 | [AliExpress 1005001552094086](https://www.aliexpress.com/item/1005001552094086.html)<br>50 pieces<br>option "1N5819"<br>C$3.46 for 50, Choice<br>40 available |
| E20 | **C1: capacitor 100 uF 50 V, low ESR**<br>8 mm diameter, 11.5 mm long | 1 | 1 | [DigiKey P14454-ND](https://www.digikey.ca/en/products/detail/panasonic-electronic-components/EEU-FR1H101/2433588)<br>Panasonic EEU-FR1H101<br>US$0.71 each<br>In-Stock: 1,337 | [AliExpress 1005007141053586](https://www.aliexpress.com/item/1005007141053586.html)<br>50V 100UF low ESR, 8 x 12 mm<br>option "20PCS"<br>C$4.79 for 20, Choice<br>88868 available |
| E21 | **C2, C3: ceramic capacitor 100 nF 50 V**<br>X7R, legs 2.5 mm apart | 2 | 2 | [DigiKey BC3324-ND](https://www.digikey.ca/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506)<br>Vishay K104K15X7RF53L2<br>US$0.27 each<br>In-Stock: 14,353 | [AliExpress 32973259342](https://www.aliexpress.com/item/32973259342.html)<br>100 pieces<br>option "100NF"<br>C$3.75 for 100, Choice<br>Only 6 left |
| E22 | **DIP-8 socket**<br>7.62 mm between rows | 2 | 2 | [DigiKey A120347-ND](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/1-2199298-2/5022039)<br>TE 1-2199298-2<br>US$0.27 each<br>In-Stock: 57,540 | [AliExpress 32917069084](https://www.aliexpress.com/item/32917069084.html)<br>10 pieces<br>option "8 PIN"<br>C$2.19 for 10, Choice<br>13 available |
| E23 | **Pin strip 1 x 40**<br>2.54 mm, cut to length | 1 | 1 | [DigiKey S1012EC-40-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PREC040SAAN-RC/2774814)<br>Sullins PREC040SAAN-RC<br>US$0.49 each<br>In-Stock: 34,919 | [AliExpress 4000988113226](https://www.aliexpress.com/item/4000988113226.html)<br>10 strips of 20 pins<br>option "1X20Pin (10PCS)"<br>C$2.54 for 10, Choice<br>Only 4 left |
| E24 | **Jumper shunt**<br>2.54 mm, 2 positions | 4 | 4 | [DigiKey S9337-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/QPC02SXGN-RC/2618262)<br>Sullins QPC02SXGN-RC<br>US$0.29 for 10<br>In-Stock: 3,319,017 | [AliExpress 1005008466085991](https://www.aliexpress.com/item/1005008466085991.html)<br>100 pieces, the shop spells the closed type "Shut up"<br>option "Shut up + Black"<br>C$2.35 for 100, Choice<br>9948 available |
| E25 | **R1, R4, R5: resistor 4.7 k**<br>1/4 W, 5 %, axial | 3 | 3 | [DigiKey CF14JT4K70CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428)<br>Stackpole CF14JT4K70<br>US$0.10 each<br>In-Stock: 318,062 | [AliExpress 1005006179281226](https://www.aliexpress.com/item/1005006179281226.html)<br>resistor set 1/4 W, one box covers all 1/4 W values<br>option "600pcs set"<br>C$5.79 for 600, Choice<br>Only 5 left |
| E26 | **R2: resistor 470 ohm**<br>1/4 W, 5 %, axial | 1 | 1 | [DigiKey CF14JT470RCT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT470R/1741440)<br>Stackpole CF14JT470R<br>US$0.10 each<br>In-Stock: 265,410 | [AliExpress 1005006179281226](https://www.aliexpress.com/item/1005006179281226.html)<br>resistor set 1/4 W, one box covers all 1/4 W values<br>option "600pcs set"<br>C$5.79 for 600, Choice<br>Only 5 left |
| E27 | **R6: resistor 1 k**<br>1/4 W, 5 %, axial | 1 | 1 | [DigiKey CF14JT1K00CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT1K00/1741314)<br>Stackpole CF14JT1K00<br>US$0.10 each<br>In-Stock: 625,227 | [AliExpress 1005006179281226](https://www.aliexpress.com/item/1005006179281226.html)<br>resistor set 1/4 W, one box covers all 1/4 W values<br>option "600pcs set"<br>C$5.79 for 600, Choice<br>Only 5 left |
| E28 | **R3, R9, R10: resistor 10 k, small**<br>1/8 W, body 1.7 x 3.3 mm, up to 3.6 mm long | 3 | 3 | [DigiKey CF18JT10K0CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT10K0/1741566)<br>Stackpole CF18JT10K0<br>US$0.10 each<br>In-Stock: 238,976 | [AliExpress 1005007329030962](https://www.aliexpress.com/item/1005007329030962.html)<br>1/8 W metal film, 100 pieces<br>option "10K"<br>C$0.74 for 100 + C$8.12 delivery<br>9973 available |
| E29 | **R7, R8: resistor 120 ohm, small**<br>1/8 W, body 1.7 x 3.3 mm, up to 3.6 mm long | 2 | 2 | [DigiKey CF18JT120RCT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT120R/1741576)<br>Stackpole CF18JT120R<br>US$0.10 each<br>In-Stock: 23,308 | [AliExpress 1005007329030962](https://www.aliexpress.com/item/1005007329030962.html)<br>1/8 W metal film, 100 pieces<br>option "120R"<br>C$0.74 for 100 + C$8.12 delivery<br>9984 available |
| E30 | **SW1: push button**<br>6 x 6 mm, 4 legs | 1 | 1 | [DigiKey SW400-ND](https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150)<br>Omron B3F-1000<br>US$0.35 each<br>In-Stock: 41,675 | [AliExpress 4001166999847](https://www.aliexpress.com/item/4001166999847.html)<br>20 pieces<br>option "6x6x5mm"<br>C$2.45 for 20, Choice<br>4742 available |
| E31 | **LED1: red LED 3 mm**<br>2 mA type | 1 | 1 | [DigiKey TLLR4400-ND](https://www.digikey.ca/en/products/detail/vishay-semiconductor-opto-division/TLLR4400/4074716)<br>Vishay TLLR4400<br>US$0.56 each<br>In-Stock: 7,204 | [AliExpress 1005005708510866](https://www.aliexpress.com/item/1005005708510866.html)<br>box of 3 mm LEDs<br>option "3mm Box"<br>C$3.48 for 100, Choice<br>63 available |
| E32 | **Q1: P-channel MOSFET 55 to 60 V, 19 A or more**<br>brake switch, TO-220 | 1 | 1 | [DigiKey FQP27P06-ND](https://www.digikey.ca/en/products/detail/onsemi/FQP27P06/965349)<br>onsemi FQP27P06, the part the brake was calculated with<br>US$4.06 each<br>In-Stock: 13,606 | none |
| E33 | **R11: resistor 1 ohm 1 W, wirewound**<br>body 3.5 x 9.0 mm, 5 %, limit 3.8 x 9.5 mm | 1 | 1 | [DigiKey 13-KNP1WSJT-52-1RCT-ND](https://www.digikey.ca/en/products/detail/yageo/KNP1WSJT-52-1R/9119596)<br>Yageo KNP1WSJT-52-1R<br>US$0.19 each<br>In-Stock: 5,000 | none |
| E34 | **Z1: zener diode 15 V 0.5 W**<br>DO-35 | 1 | 1 | [DigiKey 1N5245BFS-ND](https://www.digikey.ca/en/products/detail/onsemi/1N5245B/977604)<br>onsemi 1N5245B<br>US$0.17 each<br>In-Stock: 7,820 | [AliExpress 1005010146208787](https://www.aliexpress.com/item/1005010146208787.html)<br>BZX55C15, 50 pieces<br>option "0.5W 15V 50pcs"<br>C$2.96 for 50, Choice<br>Only 10 left at this price, then C$3.22 |
| E105 | **One-time thermal fuse 115 °C for the robot lead**<br>axial, ceramic body 3.3 x 11.5 mm, leads 0.8 mm, opens at 109 to 113 °C, 7 A at 50 V DC | 1 | 1 | [LCSC C3032538](https://www.lcsc.com/product-detail/C3032538.html)<br>SETfuse C2, made by SETsafe<br>US$0.67 for 5<br>In-Stock: 240, ships now | [DigiKey 317-1132-ND](https://www.digikey.ca/en/products/detail/cantherm/SDF-DF119S/1014761)<br>Cantherm SDF DF119S, 119 °C, 10 A, axial, metal case that carries voltage<br>US$0.87 each<br>In-Stock: 32,985 |
| E40 | **Hook-up wire, solid, 22 AWG**<br>insulated, tinned copper, 7.6 m | 1 for both | 1 for both | [DigiKey 1528-1752-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/290/6226989)<br>Adafruit 290, black<br>US$2.95<br>In-Stock: 39 | [AliExpress 1005011883927788](https://www.aliexpress.com/item/1005011883927788.html)<br>UL1007 solid tinned wire, other colors too<br>option "UL1007-Red-Hard + 5m + 22 AWG"<br>C$7.91, Choice<br>5490 available |
| E41 | **Heat shrink tube, small sizes**<br>assorted, black | 1 for both | 1 for both | [AliExpress 1005008146302901](https://www.aliexpress.com/item/1005008146302901.html)<br>127 pieces<br>option "Black-127pcs (bags)"<br>C$4.19 for 127, Choice<br>57 available | none |
<!-- /board -->

* E05: Only 86 in stock. The usual sockets are 8.5 mm high and make the board too tall.
* E08: The AliExpress chip has no known maker. Test it before you rely on it. 24 V on pin A or B destroys this chip.
* E09 and E10: The board needs the upright headers.
* E15: Cut the leads in half. That gives ten wires with a contact for the two plugs, and one lead is spare. No crimp tool is needed.
* E32: This part is the brake that works without power. Its effect was calculated, not tested. The Infineon IRF9Z34NPBF (DigiKey IRF9Z34NPBF-ND, US$2.13) has the same legs and is the second choice.
* E40 and E41: One spool and one bag do both grippers.

## Cables

<!-- cables -->
| ID | Part | Link | Rail | First choice | Second choice |
|---|---|---|---|---|---|
| E36 | **Robot cable, M8 8-pin, female, right angle, 1 m**<br>1 m. Dobot CR3, UR CB3 and older UR e-Series | 1 | 1 | [DigiKey 2223-CDM818-08A-01FRA-1M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-1M-67/16682042)<br>Same Sky CDM818-08A-01FRA-1M-67<br>US$16.57 each<br>In-Stock: 26 | [AliExpress 1005012086710458](https://www.aliexpress.com/item/1005012086710458.html)<br>M8 8-pin cable, maker and jacket size not stated<br>option "Female-1M-Elbow + 8P + PVC Cable"<br>C$9.78 each + C$5.63 delivery<br>999 available |
| E38 | **Cable tie 2.5 x 99 mm**<br>nylon, black | 3 | 2 | [DigiKey 298-1040-ND](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053)<br>Panduit PLT1M-C0<br>US$0.31 each<br>In-Stock: 158,328 | [AliExpress 1005005773451345](https://www.aliexpress.com/item/1005005773451345.html)<br>2.5 x 100 mm, 100 pieces<br>option "Black 100pcs"<br>C$5.89 for 100, Choice<br>Only 4 left |
| E39 | **Motor plug XT30(2+2) female, bare**<br>two big contacts with solder cups for two 22 AWG wires each, two small loose contacts for the CAN wires | 1 | 1 | [AliExpress 1005008255764206](https://www.aliexpress.com/item/1005008255764206.html)<br>bare plug, solder your own wires<br>option "XT30 Female"<br>C$2.89 each, Choice<br>9950 available | [AliExpress 1005010748177365](https://www.aliexpress.com/item/1005010748177365.html)<br>Amass XT30(2+2)-F, bare plug with two loose small contacts<br>option "XT30(2-2)-F + 1pcs"<br>C$2.69 each + C$7.24 delivery<br>99996 available |
<!-- /cables -->

* E36: On a UR CB3 this cable brings only power, its port has no RS485. The jacket of the AliExpress cable is not stated, the hole in the gripper is made for 5.3 mm. Its photo calls the female cable "Male", so ask the seller.
* E39: Take the bare plug, not the ready cable from the same page. The molded head of the cable does not fit into OLGA Rail. The two small contacts come loose: put the CAN wires on them first, then push them into the plug. Measure plus and minus before the first power-on.

## Options

Not needed for a basic build and not in the sums. "Qty" is for one gripper.

<!-- options_cost -->
* **Camera** (E42, S13, S18, S19, S22, S24, S25): about C$39 more the cheapest way, C$79 with the first choices, without the printed bracket.
* **UR20 or UR30 adapter** (CU09, S21, SP09): about C$96 more the cheapest way, C$98 with the first choices. The disc is an estimate, US$28 to 120.
<!-- /options_cost -->

<!-- options -->
| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| E02 | **XIAO ESP32-C3**<br>21 x 17.8 mm, ESP32-C3, USB-C | 1 | [DigiKey 1597-113991054-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991054/16652880)<br>Seeed 113991054<br>US$5.25 each<br>In-Stock: 19,365 | [AliExpress 1005006979844970](https://www.aliexpress.com/item/1005006979844970.html)<br>Seeed XIAO ESP32-C3<br>option "1pc"<br>C$8.05 each + C$11.65 delivery<br>54 available |
| E04 | **Perfboard, 5 x 7 cm**<br>70 x 50 mm, 2.54 mm grid, plated holes, 24 x 18 holes needed | 1 | [DigiKey 1528-4786-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/4786/13617527)<br>Adafruit 4786, 3 pieces<br>US$2.95 for 3<br>In-Stock: 122 | [AliExpress 1005012467942880](https://www.aliexpress.com/item/1005012467942880.html)<br>5 x 7 cm perfboard, exact size and hole count not checked<br>option "5x7cm 5pcs"<br>C$5.40 for 5, Choice<br>998 available |
| E37 | **Robot cable for newer UR arms, M8 8-pin, male, right angle**<br>2 m, instead of E36, for newer UR arms with a female port. With E36 a second cable with pins joins the bench supply to the finished hand in the first tests | 1 | [DigiKey 2223-CDM817-08A-01MRA-2M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM817-08A-01MRA-2M-67/16682111)<br>Same Sky CDM817-08A-01MRA-2M-67, 2 m<br>US$19.63 each<br>In-Stock: 573 | [AliExpress 1005012086710458](https://www.aliexpress.com/item/1005012086710458.html)<br>M8 8-pin cable, maker and jacket size not stated<br>option "Male-1 Meter-Elbow + 8P + PVC Cable"<br>C$9.78 each + C$5.63 delivery<br>999 available |
| E42 | **Wrist camera, USB, 720p**<br>board 38 x 38 mm, holes 28 x 28 mm, 140 degree lens, USB cable included | 1 | [DigiKey 1738-FIT0892-ND](https://www.digikey.ca/en/products/detail/dfrobot/FIT0892/18069226)<br>DFRobot FIT0892<br>US$19.90 each<br>In-Stock: 291 | [AliExpress 1005012573086230](https://www.aliexpress.com/item/1005012573086230.html)<br>DECXIN 720p, 160 degree lens<br>C$16.58 each + C$5.48 delivery<br>3000 available |
| E43 | **USB 2.0 extension cable, 3 m**<br>A male to A female | 1 | [DigiKey 2057-CA-USB-AM-AF-10FT-ND](https://www.digikey.ca/en/products/detail/adam-tech/CA-USB-AM-AF-10FT/9830216)<br>Adam Tech CA-USB-AM-AF-10FT<br>US$7.56 each<br>In-Stock: 547 | [AliExpress 1005009983748816](https://www.aliexpress.com/item/1005009983748816.html)<br>USB 2.0 extension<br>option "USB 2.0 + 3m"<br>C$6.83 each, Choice<br>Only 10 left at this price, then C$16.13 |
| E49 | **AS5600 angle sensor board**<br>about 23 x 23 mm, 3.3 V, I2C | 1 | [AliExpress 1005007038660086](https://www.aliexpress.com/item/1005007038660086.html)<br>AS5600 board, 22.9 x 22.5 mm<br>C$4.59 each, Choice<br>Only 11 left at this price, then C$9.56 | [AliExpress 1005007002350783](https://www.aliexpress.com/item/1005007002350783.html)<br>AS5600 board<br>C$2.25 each + C$8.14 delivery<br>9991 available |
| E50 | **Encoder magnet 6 x 2.5 mm, diametric**<br>N35 | 1 | [DigiKey 469-1024-ND](https://www.digikey.ca/en/products/detail/radial-magnets-inc/8995/5126077)<br>Radial Magnets 8995<br>US$0.40 each<br>In-Stock: 46,642 | none |
| E51 | **Sensor wire, 4 x 26 AWG silicone ribbon**<br>4 wires | 1 | [DigiKey 1528-2695-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/3892/9603618)<br>Adafruit 3892<br>US$1.95 each<br>In-Stock: 11 | none |
| MO03 | **AK V3.0 spare cable set**<br>1 power and CAN cable XT30 (2P+2P), 1 serial cable, 300 + 300 mm | 1 | [CubeMars AK V3.0 Cables](https://www.cubemars.com/product/cables.html)<br>power and CAN cable x1, serial cable x1<br>option "AK V3.0 Cables"<br>US$5.00<br>no stock count shown | [AliExpress 1005008255764206](https://www.aliexpress.com/item/1005008255764206.html)<br>power and CAN cable only, 50 cm<br>option "XT30 (2+2) Female 50cm"<br>C$9.89, Choice<br>can be ordered |
| MO05 | **Loose MGN9C blocks**<br>MGN9C, 28.9 x 20 x 10, holes 15 x 10, M3 x 3 | 2 | [AliExpress 1005008703310142](https://www.aliexpress.com/item/1005008703310142.html)<br>one block<br>option "Only 1PCS carriage + MGN9C"<br>C$12.56 each, free delivery<br>can be ordered | [AliExpress 1005002857869732](https://www.aliexpress.com/item/1005002857869732.html)<br>two blocks, another maker than MO04<br>option "Only 2pcs Block + MGN9 C"<br>C$18.38 for 2, free delivery<br>100912 available |
| CU09 | **UR Adapter for UR20 and UR30**<br>6061, 100 x 100 x 12 mm, 194 g | 1 | [JLCCNC quote page](https://jlccnc.com/cnc-machining-quote)<br>CNC milling<br>Aluminum 6061, as machined<br>**estimate** US$50 each, US$28 to 120 | none |
| S13 | **M4 x 16 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 90 degree head, class 10.9, black, threaded to the head. Head 8 x 2.3, 2.5 mm key | 4 | [McMaster-Carr 91294A194](https://www.mcmaster.com/91294A194/)<br>black alloy steel, class 10.9<br>US$7.57 for 100<br>In stock | [AliExpress 32800975883](https://www.aliexpress.com/item/32800975883.html)<br>HZYUEGOU, DIN 7991 countersunk hex socket, class 10.9, black<br>option "10.9 class steel + M4 10pcs + 16mm"<br>C$2.48 for 10, Choice<br>1965 available |
| S19 | **M5 x 20 socket head cap screw**<br>ISO 4762, head 8.5 x 5, 4 mm key | 1 | [McMaster-Carr 91290A242](https://www.mcmaster.com/91290A242/)<br>black, class 12.9<br>US$17.51 for 100<br>In stock | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>socket head cap screw, class 8.8, black<br>option "M5 10pcs + 20mm"<br>C$3.91 for 10, Choice<br>7992 available |
| S21 | **M8 x 12 low head screw**<br>DIN 7984, class 8.8, head 13 x 5, 5 mm key | 6 | [McMaster-Carr 93070A170](https://www.mcmaster.com/93070A170/)<br>class 8.8, black<br>US$8.88 for 25<br>In stock | [AliExpress 1005008877279236](https://www.aliexpress.com/item/1005008877279236.html)<br>DIN 7984 low head, class 8.8, black<br>option "5pcs M8 + 12mm"<br>C$4.13 for 5, Choice<br>49990 available |
| S25 | **M5 nylon insert lock nut**<br>DIN 985, class 8, zinc, 8 across flats, 5 high | 2 | [McMaster-Carr 90576A104](https://www.mcmaster.com/90576A104/)<br>zinc plated steel<br>US$4.04 for 100<br>In stock | [AliExpress 1005005909005201](https://www.aliexpress.com/item/1005005909005201.html)<br>black carbon steel, class not stated<br>option "M5 (25pcs)(Custom) + black carbon steel"<br>C$2.49 for 25 + C$4.79 delivery<br>999952 available |
| S28 | **1/4-20 x 3/8 in socket head screw**<br>UNC camera thread, 3/16 in key | 1 | [McMaster-Carr 91864A730](https://www.mcmaster.com/91864A730/)<br>black alloy steel<br>US$5.80 for 50<br>In stock | [AliExpress 1005008374742590](https://www.aliexpress.com/item/1005008374742590.html)<br>socket head cap screw, class 12.9, black<br>option "10Pcs 1l4-20 + 3l8"<br>C$4.59 for 10, Choice<br>49986 available |
| SP09 | **Dowel pin 8 x 16, m6**<br>ISO 8734 8 m6 x 16 | 1 | [McMaster-Carr 91595A552](https://www.mcmaster.com/91595A552/)<br>52100, HRC 52, m6 +0.006 to +0.015<br>US$9.04 for 10<br>In stock | [AliExpress 1005003729421711](https://www.aliexpress.com/item/1005003729421711.html)<br>Cylindrical pin 304 stainless, GB119, soft, tolerance not stated<br>option "M8 x2pcs; 16mm"<br>C$2.03 for 2 + C$3.99 delivery<br>9947 available |
| SP18 | **Retaining compound Loctite 641**<br>medium strength, fills gaps to 0.2 mm, 10 ml | 1 | [McMaster-Carr 91458A520](https://www.mcmaster.com/91458A520/)<br>Loctite 641, 0.34 fl oz<br>US$33.78<br>In stock | [AliExpress 1005009298245783](https://www.aliexpress.com/item/1005009298245783.html)<br>Loctite 641, 50 ml, seller says 100% original<br>option "Loctite 641 50ml"<br>C$49.69 + C$8.82 delivery<br>1937 available |
| SP31 | **Hook-and-loop strap, 20 mm wide, 300 mm long**<br>with a plastic buckle, black | 2 | [AliExpress 1005005934240457](https://www.aliexpress.com/item/1005005934240457.html)<br>strap with plastic buckle, 10 pieces<br>option "No.1-Width 2cm + length 30CM"<br>C$4.89 for 10, Choice<br>15 available | [McMaster-Carr 6605K14](https://www.mcmaster.com/6605K14/)<br>3/4 in<br>US$13.00 for 5<br>can be ordered |
| K05 | **PEBA filament 90A, 1.75 mm**<br>200 g | 1 | [AliExpress 1005013687408597](https://www.aliexpress.com/item/1005013687408597.html)<br>PEBA 90A, 200 g<br>option "black"<br>C$16.95 + C$15.65 delivery<br>499 available | [AliExpress 1005013674535105](https://www.aliexpress.com/item/1005013674535105.html)<br>PEBA 90A, 250 g<br>option "black"<br>C$21.28 + C$18.01 delivery<br>500 available |
<!-- /options -->

* E04: Use it instead of E03. Open the corner holes to 2.2 mm.
* E37: On this port the two RS485 wires are swapped. Change jumper JP1 on the board.
* SP31: Two straps for the Strap Shelf, for a camera without a thread. They are not in the sum of the camera set.
* E42: Check the picture at 120 to 200 mm before you print the final holder.
* S13 replaces the four side screws when you mount the camera.

## Tools

One set does both grippers. The build guides also use things from the house: scissors, a knife, a marker, tape, string, rubber bands, kitchen foil, a glass plate or mirror, a wooden block 40 mm wide, a flat piece of wood 40 x 20 mm and 5 to 6 mm thick, a towel, dry cardboard, foam, a heavy pan as a thick metal plate, a vacuum cleaner and a phone with slow motion video. They are not in this list.

<!-- toolcost -->
**Needed to build:** all of them together cost about C$747, or C$612 without the bench supply. The lines marked "as needed" are not counted. Not in the totals above.

**You may have these already, so they are not counted:** a drill press or a hand drill (E102, C$416 or C$79) and a filament dryer or a small oven that holds 90 to 100 °C (E103, C$542 or C$228). Borrow the drill. You can do without it if you order the foot strips and the motor plates with the countersinks made. The dryer is only for PET-CF.

**From home, not in the list:** black marker, rubber bands, tape, a glass plate, strong string, two wooden blocks and a flat stick, kitchen foil, a block of foam, a towel, dry cardboard, a little grease, soft cloth for the vise, a sharp knife and a phone to film the tests.
<!-- /toolcost -->

<!-- tools -->
| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| E52 | **Soldering iron, 60 W, adjustable**<br>110 V | 1 | [DigiKey 1568-14456-ND](https://www.digikey.ca/en/products/detail/sparkfun-electronics/TOL-14456/7902306)<br>SparkFun TOL-14456, 110 V<br>US$28.82 each<br>In-Stock: 248 | [AliExpress 1005012277409360](https://www.aliexpress.com/item/1005012277409360.html)<br>60 W iron, US plug<br>option "Blue Iron Only + US"<br>C$11.08 each, free delivery<br>195 available |
| E53 | **Solder with flux core**<br>63/37 or 60/40 with lead, 0.8 mm | 1 | [DigiKey 473-1111-ND](https://www.digikey.ca/en/products/detail/mg-chemicals/4880-18G/2177387)<br>MG Chemicals 4880-18G, 63/37, 0.81 mm, 18 g<br>US$9.25 each<br>In-Stock: 95 | [AliExpress 1005009080940439](https://www.aliexpress.com/item/1005009080940439.html)<br>60/40 rosin core, 50 g<br>option "0.8mm + 50g"<br>C$8.89 each, Choice<br>Only 7 left |
| E54 | **Flux paste**<br>no clean, 10 ml | 1 | [DigiKey 473-1117-ND](https://www.digikey.ca/en/products/detail/mg-chemicals/8341-10ML/2233037)<br>MG Chemicals 8341-10ML<br>US$12.92 each<br>In-Stock: 9,053 | [AliExpress 1005010513692131](https://www.aliexpress.com/item/1005010513692131.html)<br>NC-559-ASM flux, 10 cc, maker not proven<br>option "1pcs + NC- 559 -ASM"<br>C$5.16 each, Choice<br>Only 10 left at this price, then C$12.36 |
| E55 | **Flush cutter**<br>small, for component legs | 1 | [DigiKey 1691-1037-ND](https://www.digikey.ca/en/products/detail/american-hakko-products-inc/CHP-170/6228793)<br>Hakko CHP-170<br>US$7.30 each<br>In-Stock: 15,114 | [AliExpress 1005007465091242](https://www.aliexpress.com/item/1005007465091242.html)<br>PLATO 170, one option only<br>C$3.38 each, Choice<br>14 available |
| E56 | **Wire stripper 20 to 30 AWG**<br>covers the 22, 26 and 28 AWG wires here | 1 | [DigiKey 1691-1281-ND](https://www.digikey.ca/en/products/detail/american-hakko-products-inc/CSP-30-1/8346234)<br>Hakko CSP-30-1<br>US$16.21 each<br>In-Stock: 543 | [AliExpress 1005013136383750](https://www.aliexpress.com/item/1005013136383750.html)<br>Pro'sKit 1PK-3001E, 20 to 30 AWG<br>option "1PK-3001E"<br>C$32.38 each, free delivery<br>989 available |
| E57 | **Multimeter**<br>DC volts, ohms, beep test | 1 | [AliExpress 1005008736784875](https://www.aliexpress.com/item/1005008736784875.html)<br>ANENG SZ308<br>option "Black"<br>C$11.68 each, free delivery<br>37 available | [DigiKey 6452-DKS-MM4000-ND](https://www.digikey.ca/en/products/detail/digikey/DKS-MM4000/28738745)<br>DigiKey Standard DKS-MM4000, true RMS, with test leads, CAT III 600 V<br>US$38.14 each<br>In-Stock: 149 |
| E58 | **Bench supply 0 to 30 V, 5 A, with current limit**<br>110 V input | 1 | [DigiKey 2260-KD3005D-ND](https://www.digikey.ca/en/products/detail/sra-soldering-products/KD3005D/10709902)<br>SRA KD3005D, 0 to 30 V, 0 to 5 A, linear<br>US$94.38 each<br>In-Stock: 1,141 | [AliExpress 32863682251](https://www.aliexpress.com/item/32863682251.html)<br>KUAIQU 30 V 5 A<br>option "Entry-level + 110V + 30V 5A"<br>C$80.38 each, free delivery<br>60 available |
| E59 | **USB cable A to C, 1 m, with data**<br>USB 2.0, body of the C plug 10.4 x 6.1 mm | 2 | [DigiKey 4555-ED-CAB-USBC-ND](https://www.digikey.ca/en/products/detail/edatec/ED-CAB-USBC/26866028)<br>EDATEC ED-CAB-USBC, 1 m, data and charge<br>US$2.00 each<br>In-Stock: 165 | [DigiKey 1528-4474-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/4474/11587355)<br>Adafruit 4474, 3 ft<br>US$4.95 each<br>In-Stock: 527 |
| E60 | **USB to RS485 adapter**<br>USB A plug to screw terminal A, B; at least 115200 baud | 1 | [DigiKey 1188-USB-RS485-ND](https://www.digikey.ca/en/products/detail/olimex-ltd/USB-RS485/21661988)<br>Olimex USB-RS485, screw terminal<br>US$2.55 each<br>In-Stock: 124 | [AliExpress 1005008320029273](https://www.aliexpress.com/item/1005008320029273.html)<br>USB to RS485, CH340G<br>option "USB to RS485"<br>C$7.13 each, Choice<br>Only 5 left at this price, then C$20.38 |
| E61 | **Heat-set tips, with one for M3 inserts**<br>for 900M / T18 type irons like E52 | 1 | [AliExpress 1005013414122988](https://www.aliexpress.com/item/1005013414122988.html)<br>holder and six tips M2 to M6<br>C$7.24 each, Choice<br>Only 12 left at this price, then C$14.78 | [AliExpress 1005009795649239](https://www.aliexpress.com/item/1005009795649239.html)<br>holder and six tips M2 to M8<br>option "M2 M3 M4 M5 M6 M8"<br>C$8.89 each, Choice<br>Only 8 left |
| E63 | **Crimp tool for JST XH contacts**<br>SN-2549 | as needed | [AliExpress 1005007170435703](https://www.aliexpress.com/item/1005007170435703.html)<br>crimp tool<br>option "SN-2549S"<br>C$22.58 each, free delivery<br>Only 9 left | [AliExpress 1005012485715594](https://www.aliexpress.com/item/1005012485715594.html)<br>SN-2549 with a box of XH contacts and housings<br>option "SN2549 AND XH2.54"<br>C$32.38 each, free delivery<br>174 available |
| E64 | **Hex key set, metric, 9 keys**<br>1.5 to 10 mm | 1 | [AliExpress 1005006328569020](https://www.aliexpress.com/item/1005006328569020.html)<br>extra long, ball end<br>option "extra long ball"<br>C$15.28 each, free delivery<br>987 available | [DigiKey 1742-CBLS9M-ND](https://www.digikey.ca/en/products/detail/klein-tools-inc/CBLS9M/25601428)<br>Klein CBLS9M, 9 keys<br>US$25.92 each<br>In-Stock: 1 |
| MO02 | **RUBIK LINK V3.0 setup adapter**<br>sets the CAN number of a new motor | 1 | [CubeMars RUBIK LINK V3.0](https://www.cubemars.com/product/rubik-link-v-3-0.html)<br>for AK V3.0 motors<br>US$21.90 each<br>Add to cart is open | none |
| SP26 | **Activator for Loctite 638, Loctite SF 7649**<br>1.75 fl oz (52 ml) | as needed | [McMaster-Carr 7614A16](https://www.mcmaster.com/7614A16/)<br>Loctite 7649 activator, bottle with applicator<br>US$25.95<br>In stock | [McMaster-Carr 66205A39](https://www.mcmaster.com/66205A39/)<br>Loctite 7471 activator, 1.75 fl oz<br>US$31.59<br>In stock |
| SP27 | **Clear varnish for circuit boards**<br>small bottle with brush | 1 | [AliExpress 1005013696129636](https://www.aliexpress.com/item/1005013696129636.html)<br>SIKEZHAN clear board coating, 60 ml, with brush<br>option "1PC"<br>C$7.59, Choice<br>Only 5 left | [McMaster-Carr 6801A41](https://www.mcmaster.com/6801A41/)<br>Sprayon EL2000 clear acrylic, spray can 11 oz<br>US$11.04<br>In stock |
| E65 | **Torque screwdriver, 0.2 to 1.2 N m**<br>1/4 in bit holder, adjustable | 1 | [AliExpress 1005004958881129](https://www.aliexpress.com/item/1005004958881129.html)<br>ETOPOO torque screwdriver<br>option "0.2-1.2N.m"<br>C$35.99 each + C$8.68 delivery<br>489 available | [AliExpress 1005006982289746](https://www.aliexpress.com/item/1005006982289746.html)<br>SHAHE torque screwdriver, four small bits in the box<br>option "0.2-1.2 N.m"<br>C$36.79 each, free delivery<br>Only 5 left |
| E66 | **Long hex bits, 1.5 to 8 mm, 100 mm long**<br>1/4 in shank, thin shaft, 8 bits: 1.5, 2, 2.5, 3, 4, 5, 6, 8 | 1 | [AliExpress 1005010413477380](https://www.aliexpress.com/item/1005010413477380.html)<br>S2 steel, 100 mm, 8 bits, thin shafts<br>option "8PCS"<br>C$12.08 each, free delivery<br>11 available | [AliExpress 1005012073275602](https://www.aliexpress.com/item/1005012073275602.html)<br>S2 steel, 100 mm, 8 bits, magnetic<br>C$9.98 each, Choice<br>Only 3 left |
| E67 | **Luggage scale, 50 kg in steps of 10 g**<br>digital, with hook | 1 | [AliExpress 1005009389094683](https://www.aliexpress.com/item/1005009389094683.html)<br>digital luggage scale, 50 kg, 10 g<br>option "50kg"<br>C$11.91 each, free delivery<br>Only 3 left | [AliExpress 1005004630563263](https://www.aliexpress.com/item/1005004630563263.html)<br>digital hanging scale, 50 kg, 10 g<br>option "B"<br>C$11.38 each, free delivery<br>89 available |
| E68 | **Digital caliper, 150 mm**<br>0.01 mm steps | 1 | [DigiKey 1568-10997-ND](https://www.digikey.ca/en/products/detail/sparkfun-electronics/10997/21443014)<br>SparkFun 10997 digital caliper<br>US$23.50 each<br>In-Stock: 114 | [AliExpress 1005010773961604](https://www.aliexpress.com/item/1005010773961604.html)<br>ET50 digital caliper, stainless steel<br>option "ET50"<br>C$30.58 each, free delivery<br>Only 8 left |
| E69 | **Eye protection, clear glasses**<br>worn at the bench | 1 | [DigiKey 3M155887-ND](https://www.digikey.ca/en/products/detail/3m/11326-00000-20/3863720)<br>3M 11326-00000-20<br>US$3.05 each<br>In-Stock: 118 | [AliExpress 1005012467925602](https://www.aliexpress.com/item/1005012467925602.html)<br>clear protective glasses<br>option "Light pink"<br>C$5.31 each, Choice<br>492 available |
| E70 | **Dust mask N95**<br>one size, pack of 20 | 1 | [McMaster-Carr 5450T42](https://www.mcmaster.com/5450T42/)<br>N95 masks, NIOSH TC-84A-0007<br>US$27.52 for 20<br>In stock | [DigiKey 3M160841-ND](https://www.digikey.ca/en/products/detail/3m/9105S/5128357)<br>3M 9105S, N95, size small<br>US$1.41 each<br>In-Stock: 2,360 |
| E106 | **Nitrile gloves, box of 100**<br>4 mil (0.1 mm), powder free, 9 1/2 in long | 1 | [McMaster-Carr 9359N15](https://www.mcmaster.com/9359N15/)<br>nitrile disposable gloves, sizes S to 2XL<br>US$12.10 for 100<br>In stock | none |
| E71 | **Vise that opens 115 mm or more**<br>5 in class, jaws about 125 mm wide | 1 | [AliExpress 1005009020994519](https://www.aliexpress.com/item/1005009020994519.html)<br>flat drill press vise, cast iron, jaws 125 mm wide, opens about 122 mm<br>option "Green"<br>C$94.99 each, free delivery<br>Only 10 left | [McMaster-Carr 5310A43](https://www.mcmaster.com/5310A43/)<br>steel bench vise with anvil, 5 in<br>US$226.33 each<br>In stock |
| E72 | **Drill 8 mm**<br>HSS, straight shank | 1 | [AliExpress 33041404446](https://www.aliexpress.com/item/33041404446.html)<br>HSS twist drill 8.0 mm<br>option "8.0mm"<br>C$5.19 each, Choice<br>Only 10 left | [AliExpress 1005006994783096](https://www.aliexpress.com/item/1005006994783096.html)<br>M35 cobalt twist drills 8.0 mm, 5 pieces<br>option "5pcs 8.0mm"<br>C$19.78 for 5, free delivery<br>Only 13 left |
| E73 | **Countersink, 90 degrees, 10.4 mm**<br>for M4 and M5, makes 8.8 mm wide | 1 | [AliExpress 1005005185448605](https://www.aliexpress.com/item/1005005185448605.html)<br>countersink 90 degrees, 10.4 mm<br>option "10.4mm"<br>C$5.03 each, Choice<br>20 available | [McMaster-Carr 2739A37](https://www.mcmaster.com/2739A37/)<br>90 degree countersink, HSS, 7/16 in<br>US$14.16 each<br>In stock |
| E74 | **Steel rod 8 mm, 100 mm long**<br>straight, used as a pin gauge | 1 | [AliExpress 1005005041338002](https://www.aliexpress.com/item/1005005041338002.html)<br>smooth steel rod 8 x 100 mm<br>option "100mm + 8mm"<br>C$4.02 each, Choice<br>Only 5 left | [McMaster-Carr 6459K118](https://www.mcmaster.com/6459K118/)<br>linear shaft 8 x 100 mm, tolerance 0 to -0.009<br>US$10.18 each<br>In stock |
| E75 | **Steel rod 5 mm, 100 mm long**<br>straight, used as a pin gauge | 2 | [AliExpress 1005005041338002](https://www.aliexpress.com/item/1005005041338002.html)<br>smooth steel rod 5 x 100 mm<br>option "100mm + 5mm"<br>C$2.89 each, Choice<br>Only 7 left | [McMaster-Carr 1174K55](https://www.mcmaster.com/1174K55/)<br>linear shaft 5 x 100 mm, tolerance 0 to -0.005<br>US$12.73 each<br>In stock |
| E76 | **Sandpaper set, 120 to 3000**<br>14 sheets of 9 x 3.6 in, one of each grit | 1 | [AliExpress 1005004522823506](https://www.aliexpress.com/item/1005004522823506.html)<br>XCAN wet and dry sandpaper, 14 pieces<br>option "14pcs Set 2"<br>C$8.19, Choice<br>Only 8 left | [AliExpress 1005012722274493](https://www.aliexpress.com/item/1005012722274493.html)<br>18 sheets 9 x 11 in, 120 to 2000<br>option "18PCS Mix Grits"<br>C$19.08, free delivery<br>94 available |
| E77 | **Isopropyl alcohol 99 %**<br>1 US pint, 0.47 l | 1 | [McMaster-Carr 3190K809](https://www.mcmaster.com/3190K809/)<br>isopropyl alcohol 99 %, bottle<br>US$8.74<br>In stock | [DigiKey 1873-1610-50PK-ND](https://www.digikey.ca/en/products/detail/techspray/1610-50PK/12407537)<br>Techspray 1610-50PK, 50 wipes with alcohol<br>US$30.15 for 50<br>In-Stock: 2,326 |
| E78 | **Tweezers, fine and pointed**<br>135 mm, anti-magnetic | 1 | [DigiKey 1597-1536-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/404070001/5488233)<br>Seeed 404070001<br>US$2.50 each<br>In-Stock: 2,220 | [DigiKey 1528-2188-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/421/7241433)<br>Adafruit 421<br>US$3.95 each<br>In-Stock: 310 |
| E79 | **Long nose pliers**<br>about 150 mm | 1 | [AliExpress 4000117280206](https://www.aliexpress.com/item/4000117280206.html)<br>long nose pliers, 6 inch<br>option "6 inch"<br>C$11.28 each, free delivery<br>11 available | [DigiKey 243-1215-ND](https://www.digikey.ca/en/products/detail/aven-tools/10314/1992427)<br>Aven 10314, 5.75 in<br>US$22.09 each<br>In-Stock: 726 |
| E80 | **Small screwdriver set**<br>flat and Phillips, 6 pieces | 1 | [AliExpress 1005012530430895](https://www.aliexpress.com/item/1005012530430895.html)<br>precision screwdrivers, 6 pieces<br>option "6pcs"<br>C$5.61, Choice<br>102 available | [DigiKey 431-1408-ND](https://www.digikey.ca/en/products/detail/wiha/26197/5978423)<br>Wiha 26197, 7 pieces<br>US$29.98<br>In-Stock: 634 |
| E81 | **Extra hex keys 1.5 mm**<br>L shape | 2 | [AliExpress 1005011890654853](https://www.aliexpress.com/item/1005011890654853.html)<br>hex keys 1.5 mm, 2 pieces<br>option "1.5mm + 2pcs"<br>C$4.19 for 2, Choice<br>30 available | [DigiKey 431-1378-ND](https://www.digikey.ca/en/products/detail/wiha/66904/511448)<br>Wiha 66904, 1.5 mm<br>US$1.59 each<br>In-Stock: 249 |
| E82 | **Small rotary tool with cut-off discs**<br>110 V, US plug | 1 | [AliExpress 1005009973611272](https://www.aliexpress.com/item/1005009973611272.html)<br>rotary tool, 275 pieces with discs<br>option "With 275pcs + US"<br>C$34.38 each, free delivery<br>99 available | [AliExpress 1005009460473826](https://www.aliexpress.com/item/1005009460473826.html)<br>small rotary tool set<br>option "us (the one at C$20.59)"<br>C$20.59 each, free delivery<br>32 available |
| E83 | **Steel ruler 150 mm**<br>stainless, straight edge | 1 | [McMaster-Carr 2388A55](https://www.mcmaster.com/2388A55/)<br>stainless ruler, 6 in and 150 mm<br>US$3.83 each<br>In stock | [AliExpress 1005006981831201](https://www.aliexpress.com/item/1005006981831201.html)<br>stainless ruler 15 cm<br>option "15cm"<br>C$3.69 each, Choice<br>1048 available |
| E84 | **Flat steel bar, 25 x 25 x 150 mm**<br>low carbon steel, 1 x 1 x 6 in, cold drawn | 1 | [McMaster-Carr 9143K21](https://www.mcmaster.com/9143K21/)<br>steel bar 1 x 1 in<br>US$12.73 each<br>In stock | none |
| E85 | **Needle files**<br>6 shapes, fine | 1 | [McMaster-Carr 8174A53](https://www.mcmaster.com/8174A53/)<br>needle file set, 6 pieces, fine<br>US$10.63<br>In stock | [AliExpress 1005010519793448](https://www.aliexpress.com/item/1005010519793448.html)<br>needle files, 5 pieces<br>option "5pc"<br>C$6.85, Choice<br>Only 10 left |
| E86 | **Thread taps M3 to M8 with wrench**<br>one plain tap each M3, M4, M5, M6, M8 and a T handle | as needed | [AliExpress 1005012366469478](https://www.aliexpress.com/item/1005012366469478.html)<br>five hand taps M3 to M8 and one T wrench<br>option "6 Pcs"<br>C$8.89, Choice<br>9992 available | [AliExpress 1005005526025850](https://www.aliexpress.com/item/1005005526025850.html)<br>five taps M3 to M8 and a wrench<br>option "6Pcs Set"<br>C$8.82, Choice<br>Only 5 left |
| E87 | **Hand reamer 6 mm H7**<br>HSS, straight | as needed | [AliExpress 1005012959987571](https://www.aliexpress.com/item/1005012959987571.html)<br>hand reamer 6 mm H7<br>option "6mm H7"<br>C$7.29 each, free delivery<br>9991 available | [AliExpress 1005012959809220](https://www.aliexpress.com/item/1005012959809220.html)<br>hand reamer 6 mm H7, spiral flutes<br>option "6mm H7"<br>C$9.08 each, free delivery<br>9992 available |
| E88 | **Drills 2.2 mm**<br>HSS, 10 pieces | as needed | [AliExpress 1005006989823193](https://www.aliexpress.com/item/1005006989823193.html)<br>ABAOTE HSS twist drills 2.2 mm<br>option "2.2mm + 10PCS"<br>C$8.44 for 10, Choice<br>199 available | [McMaster-Carr 2958A49](https://www.mcmaster.com/2958A49/)<br>HSS drill 2.2 mm, 53 mm long, one piece<br>US$2.78 each<br>In stock |
| E89 | **Drills 1.1 mm**<br>HSS, 10 pieces | as needed | [AliExpress 1005006989823193](https://www.aliexpress.com/item/1005006989823193.html)<br>ABAOTE HSS twist drills 1.1 mm<br>option "1.1mm + 10PCS"<br>C$6.90 for 10, Choice<br>200 available | [McMaster-Carr 2958A27](https://www.mcmaster.com/2958A27/)<br>HSS drill 1.1 mm, 36 mm long, one piece<br>US$2.74 each<br>In stock |
| E90 | **Supply leads, 4 mm plug to clip**<br>1 pair, 1 m | as needed | [AliExpress 1005008671204782](https://www.aliexpress.com/item/1005008671204782.html)<br>Cleqee P1037, 2 leads, 15 A stated<br>option "1m"<br>C$10.24, Choice<br>26 available | [AliExpress 1005007223969267](https://www.aliexpress.com/item/1005007223969267.html)<br>P1040, 2 leads<br>C$7.54, Choice<br>Only 5 left |
| E97 | **Drill 5 mm**<br>HSS, straight shank | 1 | [AliExpress 1005009715445320](https://www.aliexpress.com/item/1005009715445320.html)<br>cobalt steel twist drills 5.0 x 92 mm, 2 pieces<br>option "D5.00-62-92(2PCS)"<br>C$12.28 for 2, free delivery<br>15 available | [AliExpress 1005004869114716](https://www.aliexpress.com/item/1005004869114716.html)<br>HSS twist drills 5 mm, 10 pieces<br>option "10Pcs 5mm"<br>C$8.89 for 10, Choice<br>Only 3 left |
| E98 | **Drills 3 mm**<br>HSS, straight shank | 1 | [AliExpress 1005004869114716](https://www.aliexpress.com/item/1005004869114716.html)<br>HSS twist drills 3 mm, 10 pieces<br>option "10Pcs 3mm"<br>C$6.02 for 10, Choice<br>15 available | [AliExpress 1005009715445320](https://www.aliexpress.com/item/1005009715445320.html)<br>cobalt steel twist drills 3.0 mm, 2 pieces<br>option "D3.00-42-71(2PCS)"<br>C$7.79 for 2, Choice<br>12 available |
| E107 | **Drill 3.2 mm**<br>HSS, straight shank | 1 | [McMaster-Carr 2958A63](https://www.mcmaster.com/2958A63/)<br>HSS drill 3.2 mm, 65 mm long, one piece<br>US$2.80 each<br>In stock | [AliExpress 1005004869114716](https://www.aliexpress.com/item/1005004869114716.html)<br>HSS twist drills 3.2 mm, 10 pieces<br>option "10Pcs 3.2mm"<br>C$6.72 for 10, Choice<br>Only 1 left |
| E99 | **Long cable tie, 292 x 4.8 mm**<br>nylon, 50 lb (222 N) | 6 | [DigiKey 298-1033-ND](https://www.digikey.ca/en/products/detail/panduit-corp/PLT3S-C/280046)<br>Panduit PLT3S-C, 11.5 in, 50 lb<br>US$0.68 each<br>In-Stock: 23,098 | [AliExpress 1005011847910208](https://www.aliexpress.com/item/1005011847910208.html)<br>3.6 x 300 mm, 100 pieces, black<br>option "3.6x300mm + Black 100pcs"<br>C$10.48 for 100, free delivery<br>805 available |
| E93 | **Feeler gauge 0.02 to 1 mm**<br>17 blades | 1 | [AliExpress 1005002053811629](https://www.aliexpress.com/item/1005002053811629.html)<br>feeler gauge 100B17<br>C$5.91 each, Choice<br>39 available | [AliExpress 1005003102082000](https://www.aliexpress.com/item/1005003102082000.html)<br>feeler gauge, 17 blades<br>option "as pic2"<br>C$5.99 each, Choice<br>12 available |
| E100 | **Hex key 3/16 in, L shape**<br>inch size, one key | as needed | [DigiKey 36959WI-ND](https://www.digikey.ca/en/products/detail/wiha/36959/512250)<br>Wiha 36959, 157.5 mm long, ball end, black<br>US$1.66 each<br>In-Stock: 66 | [DigiKey 431-2463-ND](https://www.digikey.ca/en/products/detail/wiha/36957/1989163)<br>Wiha 36957, chrome plated<br>US$2.58 each<br>In-Stock: 16 |
| E101 | **Drill 1.8 mm**<br>HSS, straight shank | as needed | [McMaster-Carr 2958A42](https://www.mcmaster.com/2958A42/)<br>HSS drill 1.8 mm, 46 mm long, one piece<br>US$2.78 each<br>In stock | [AliExpress 1005006989823193](https://www.aliexpress.com/item/1005006989823193.html)<br>HSS twist drills 1.8 mm, 10 pieces<br>option "1.8mm + 10PCS"<br>C$6.79 for 10, Choice<br>200 available |
| E102 | **Drill press, small, 120 V**<br>bench type, 5 speeds, chuck to 1/2 in (13 mm) | if you have none | [McMaster-Carr 28015A51](https://www.mcmaster.com/28015A51/)<br>bench drill press, 10 in, 120 V AC, 1/3 hp, 5 speeds, up to 3,070 rpm, 70 lb<br>US$290.20 each<br>In stock | [AliExpress 1005006698537203](https://www.aliexpress.com/item/1005006698537203.html)<br>hand drill with cord, 110 V, US plug, 710 W, speed set by the trigger, up to 3,000 rpm<br>option "US Plug"<br>C$79.38 each, free delivery<br>999965 available |
| E103 | **Filament dryer, up to 110 °C**<br>110 to 120 V, 35 to 110 °C, warm air | if you have none | [AliExpress 1005008712869586](https://www.aliexpress.com/item/1005008712869586.html)<br>SUNLU FilaDryer E2, 35 to 110 °C, 4.2 A at 120 V<br>option "110V"<br>C$541.99 each, free delivery<br>Only 3 left | [AliExpress 1005008263537319](https://www.aliexpress.com/item/1005008263537319.html)<br>DMWD small oven with moving air, 15 l, 1350 W, digital<br>option "White + 110V + US"<br>C$48.99 each + C$179.03 delivery<br>1000 available |
<!-- /tools -->

* MO02: Together with a motor it adds no delivery cost. Alone it costs US$30 of delivery.
* E57: Fine for 24 V. Never measure mains with the cheap one.
* E59: The window of the hand takes a plug body of 11.5 x 6.5 mm. The first choice has 10.4 x 6.1 mm in its drawing, the second choice states no size. Never plug in a normal USB cable while the gripper has 24 V. Use E60 for that, or cut the 5 V wire of the second cable and mark it.
* E61: The tips fit irons of the 900M type, like E52. The McMaster-Carr tips do not.
* E64: The camera screw with the 1/4-20 thread needs a 3/16 in key, which is not in this set. It is line E100.
* E65: It ends at 1.2 N m. The M4 screws of the lever plates (1.5 N m) and the M6 screws on the robot (5 N m) go by hex key. 15 N at 100 mm is 1.5 N m, 50 N at 100 mm is 5 N m, and the luggage scale shows both (1.5 kg and 5 kg). Buy the bits E66 with it.
* E66: Buy long and thin ones, 100 mm. The finger screws M5 lie up to 68 mm deep in a round hole, 6 mm wide in the soft fingers and 10.6 mm in the hard ones. Shorter bits and bits with a colored sleeve do not reach them. If the sets are sold out, take the single 4 mm bit [DigiKey 74335-ND](https://www.digikey.ca/en/products/detail/wiha/74335/5978755) (Wiha 74335, 90 mm, US$8.98) and the long keys of E64 for the rest.
* E71: The spring of OLGA Link is 107.6 mm long with its flanges, so the vise must open 115 mm or more. Measure your own vise first: many with 100 mm jaws do not open that far. The first choice opens about 122 mm, says the drawing on its page. It is a flat vise without a foot: screw it to the bench or to a thick board. Do not use a bar clamp or a C-clamp for the spring: you need both hands to turn the flanges, and small pads can tip.
* E73: It must say 90 degrees. 82 degree tools are for inch screws.
* E81: These keys have a ball on the long end. That is good enough to hold the pinion while the glue sets. Tighten slowly: a ball grips less than a straight end.
* E99: The short ties E38 do not go round a locked spring. Use these long ones.
* E101, E104: Turn these drills by hand. You need them only if a screw post splits (E101) or an insert for the long screws of OLGA Rail stands out (E104).
* E102: Most builders have a drill or can borrow one. About 600 rpm or less is right for the countersinks. The page of the drill press gives only the top speed. A press with the same figures from another shop starts at 570 rpm, so this one very likely fits, but ask before you order.
* E103: Only for PET-CF, which needs 90 to 100 °C. Look first for a small oven with moving air that you already have, and check it with a thermometer. Do not use it for food afterwards. The page of the second choice does not say how hot the oven gets or how low it can be set: ask before you order.
* SP26: Loctite 638 cures without it. The activator makes the start faster and the end strength lower: in the maker's graph on stainless steel 65 % after a day and 75 % after a week, against 90 % and more than 100 % without it.
* SP27: Clear nail polish does the same.

### Only for the tests

What you need on top of the tools for the [tests](../tests/README.md). Nothing here is needed to build a hand. The tests also use the luggage scale, the caliper, the multimeter, the feeler gauge, the bench supply and the vise from the list above, and one M5 washer that is left over in the pack S24.

<!-- testcost -->
**Only for the tests:** all of them together cost about C$205 on top of the tools, without the lines marked "as needed". Not in the totals above.
<!-- /testcost -->

<!-- tests -->
| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| S30 | **M6 x 40 low head screw**<br>DIN 7984, class 8.8, head 10 x 4, 4 mm key | 4 | [McMaster-Carr 93070A155](https://www.mcmaster.com/93070A155/)<br>black steel, low head<br>US$10.78 for 25<br>In stock | [AliExpress 4000017334207](https://www.aliexpress.com/item/4000017334207.html)<br>304 stainless, DIN 7984, 10 pieces<br>option "M6x40mm 10pcs"<br>C$4.43 for 10 + C$5.45 delivery<br>346 available |
| S31 | **M6 washer**<br>6.4 x 12, stainless | 4 | [McMaster-Carr 93475A250](https://www.mcmaster.com/93475A250/)<br>18-8 stainless<br>US$6.19 for 100<br>In stock | [AliExpress 1005009412753888](https://www.aliexpress.com/item/1005009412753888.html)<br>304 stainless, black, 6.4 x 12 x 1, 20 pieces<br>option "M6x12x1 20pcs"<br>C$2.86 for 20, Choice<br>Only 7 left |
| S32 | **M6 nut**<br>class 8, zinc | 4 | [McMaster-Carr 90591A151](https://www.mcmaster.com/90591A151/)<br>zinc plated steel<br>US$3.42 for 100<br>In stock | [AliExpress 1005006667385105](https://www.aliexpress.com/item/1005006667385105.html)<br>304 stainless lock nuts, 10 pieces<br>option "M6 (10pcs)"<br>C$3.43 for 10, Choice<br>401 available |
| S33 | **M5 x 45 socket head cap screw**<br>ISO 4762, 4 mm key | 1 | [AliExpress 1005002263947226](https://www.aliexpress.com/item/1005002263947226.html)<br>class 12.9, black, 10 pieces<br>option "M5 10pcs + 45mm"<br>C$5.39 for 10, Choice<br>992 available | [McMaster-Carr 91290A260](https://www.mcmaster.com/91290A260/)<br>black steel<br>US$17.01 for 50<br>In stock |
| S34 | **M5 x 35 socket head cap screw**<br>ISO 4762, 4 mm key | 1 | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>class 8.8, black, 10 pieces<br>option "M5 10pcs + 35mm"<br>C$5.09 for 10, Choice<br>7994 available | [McMaster-Carr 91290A256](https://www.mcmaster.com/91290A256/)<br>black steel<br>US$15.25 for 50<br>In stock |
| S35 | **M3 nylon insert lock nut**<br>DIN 985, class 8, zinc | 1 | [McMaster-Carr 90576A102](https://www.mcmaster.com/90576A102/)<br>zinc plated steel<br>US$4.88 for 100<br>In stock | [AliExpress 1005006667385105](https://www.aliexpress.com/item/1005006667385105.html)<br>304 stainless, 50 pieces<br>option "M3 (50pcs)"<br>C$3.72 for 50, Choice<br>405 available |
| S36 | **M5 x 20 socket head cap screw**<br>ISO 4762, 4 mm key | 1 | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>class 8.8, black, 10 pieces<br>option "M5 10pcs + 20mm"<br>C$3.91 for 10, Choice<br>7992 available | [McMaster-Carr 91290A660](https://www.mcmaster.com/91290A660/)<br>M5 x 22, black, class 12.9, 2 mm longer<br>US$5.58 for 50<br>In stock |
| S37 | **M5 nylon insert lock nut**<br>DIN 985, 8 across flats | 4 | [AliExpress 1005006667385105](https://www.aliexpress.com/item/1005006667385105.html)<br>304 stainless, 20 pieces<br>option "M5 (20pcs)"<br>C$3.52 for 20, Choice<br>61 available | [McMaster-Carr 90576A104](https://www.mcmaster.com/90576A104/)<br>zinc plated steel<br>US$4.04 for 100<br>In stock |
| S38 | **M3 x 20 socket head cap screw**<br>ISO 4762, 2.5 mm key | 1 | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>class 8.8, black, 40 pieces<br>option "M3 40pcs + 20mm"<br>C$4.43 for 40, Choice<br>7996 available | [McMaster-Carr 91292A123](https://www.mcmaster.com/91292A123/)<br>18-8 stainless<br>US$9.69 for 100<br>In stock |
| S39 | **M2.5 x 10 countersunk hex socket screw**<br>ISO 10642 / DIN 7991, 1.5 mm key | as needed | [AliExpress 1005013532198451](https://www.aliexpress.com/item/1005013532198451.html)<br>DIN 7991, class 10.9, black, 20 pieces<br>option "M2.5-20pcs + 10mm"<br>C$1.46 for 20 + C$6.31 delivery<br>1000 available | [McMaster-Carr 91294A018](https://www.mcmaster.com/91294A018/)<br>black alloy steel, class 10.9<br>US$6.40 for 25<br>In stock |
| S40 | **Wood screw no. 8 x 1 in**<br>round head, zinc, square, Phillips or slotted drive | 4 | [McMaster-Carr 91070A255](https://www.mcmaster.com/91070A255/)<br>for plywood, round head, 30 pieces<br>US$6.88 for 30<br>In stock | [McMaster-Carr 90011A199](https://www.mcmaster.com/90011A199/)<br>round head, zinc plated, slotted, 100 pieces<br>US$11.84 for 100<br>In stock |
| S41 | **Wood screw no. 8 x 1 1/2 in**<br>round head, zinc, square, Phillips or slotted drive | 8 | [McMaster-Carr 91070A257](https://www.mcmaster.com/91070A257/)<br>for plywood, round head, 25 pieces<br>US$6.88 for 25<br>In stock | [McMaster-Carr 90011A203](https://www.mcmaster.com/90011A203/)<br>round head, zinc plated, slotted, 100 pieces<br>US$8.62 for 100<br>In stock |
| SP28 | **Bearing 625**<br>5 x 16 x 5 mm, metal shields | 2 | [AliExpress 1005006312991609](https://www.aliexpress.com/item/1005006312991609.html)<br>625ZZ, 10 pieces<br>option "10PCS + 625zz 5x16x5mm"<br>C$4.89 for 10, Choice<br>200 available | [AliExpress 1005007343487609](https://www.aliexpress.com/item/1005007343487609.html)<br>625ZZ, 10 pieces<br>option "625-ZZ"<br>C$6.71 for 10, Choice<br>Only 6 left |
| SP29 | **Screw clamp, 3 in (75 mm)**<br>C shape, steel | 2 | [AliExpress 1005012969631249](https://www.aliexpress.com/item/1005012969631249.html)<br>C clamp, 3 in<br>option "Standard 3in"<br>C$14.48 each + C$7.39 delivery<br>1000 available | [AliExpress 1005010571189209](https://www.aliexpress.com/item/1005010571189209.html)<br>G clamp with T handle, 3 in<br>option "3inch"<br>C$21.08 each, free delivery<br>Only 3 left |
| SP30 | **Plywood 3/4 in, 24 x 24 in**<br>CDX, 610 x 610 mm, about 19 mm thick | 1 | [McMaster-Carr 1125T524](https://www.mcmaster.com/1125T524/)<br>CDX plywood sheet, 24 x 24 in<br>US$20.08 each<br>In stock | [McMaster-Carr 1125T43](https://www.mcmaster.com/1125T43/)<br>marine plywood 3/4 in, 24 x 24 in, smoother and dearer<br>US$67.14 each<br>In stock |
| E91 | **Kitchen scale, 5 kg in steps of 1 g**<br>flat top | 1 | [AliExpress 1005002241005587](https://www.aliexpress.com/item/1005002241005587.html)<br>kitchen scale 5 kg, 1 g<br>option "5Kg-1g"<br>C$10.58 each, free delivery<br>Only 5 left | [AliExpress 1005008851937094](https://www.aliexpress.com/item/1005008851937094.html)<br>kitchen scale 5 kg, 1 g<br>option "White 5kg 1g"<br>C$17.47 each, free delivery<br>Only 4 left |
| E92 | **Dial indicator, 10 mm travel, 0.01 mm**<br>8 mm stem | 1 | [AliExpress 1005005896223542](https://www.aliexpress.com/item/1005005896223542.html)<br>dial indicator 0 to 10 mm, 0.01 mm<br>option "10mm"<br>C$15.18 each, free delivery<br>1679 available | [AliExpress 1005012409496523](https://www.aliexpress.com/item/1005012409496523.html)<br>type 2046S, 0.01 x 10 mm, 8 mm stem stated<br>option "2046S"<br>C$23.58 each + C$16.18 delivery<br>26093 available |
| E94 | **Thermometer with four wire sensors**<br>4 channels, type K | 1 | [AliExpress 1005007039864912](https://www.aliexpress.com/item/1005007039864912.html)<br>4 channel thermometer with 4 wire sensors<br>C$33.58 each + C$14.12 delivery<br>48 available | [AliExpress 1005009401414171](https://www.aliexpress.com/item/1005009401414171.html)<br>HT-9815, four type K wire sensors, battery not in the box<br>C$43.58 each + C$19.01 delivery<br>9955 available |
| E95 | **Kapton tape, 10 mm**<br>polyimide, 33 m | 1 | [AliExpress 1005007518587827](https://www.aliexpress.com/item/1005007518587827.html)<br>polyimide tape 0.05 mm<br>option "10MM"<br>C$4.73, Choice<br>128 available | [AliExpress 1005009272060596](https://www.aliexpress.com/item/1005009272060596.html)<br>polyimide tape 10 mm, 33 m, 300 °C<br>option "10mm"<br>C$5.03, Choice<br>995 available |
| E96 | **Load cell 50 kg with HX711 board**<br>S type | as needed | [AliExpress 1005008003955376](https://www.aliexpress.com/item/1005008003955376.html)<br>S type load cell with HX711 board<br>option "RANGE 0-50KG"<br>C$59.99 each, free delivery<br>100 available | [AliExpress 1005008003972994](https://www.aliexpress.com/item/1005008003972994.html)<br>S type load cell 50 kg with HX711 board<br>option "RANGE 0-50KG"<br>C$70.68 each, free delivery<br>100 available |
<!-- /tests -->

* E91: The scale from your kitchen is enough, if it shows single grams and goes to 5 kg.
* E92: The printed Indicator Post holds it, no stand is needed. The stem must be 8 mm.
* S39: Only if you build OLGA Rail alone. With an OLGA Link these screws are left over in the pack S04.
* SP30: You need a wood saw for it, or let a shop cut it. Any board of 18 mm that you have does the same. The bench stand needs 300 x 150 mm and two sides 320 mm high.
* E96: Only for the two tests of fast changes of force. Without it use the peak hold of the luggage scale.

## Printed parts and filament

<!-- printed -->
| Part | Material | Link | Rail | Grams each | Link, grams | Rail, grams |
|---|---|---|---|---|---|---|
| Back Shell | PET-CF | 1 | 1 | 94.0 / 154.3 | 94.0 | 154.3 |
| Cable Grommet | TPU 95A | 1 | 1 | 0.4 | 0.4 | 0.4 |
| Centring Ring | PET-CF | 1 | 1 | 2.5 | 2.5 | 2.5 |
| Front Shell | PET-CF | 1 | 1 | 81.5 / 151.7 | 81.5 | 151.7 |
| Hard Finger 62 | PET-CF | 2 | 2 | 38.0 | 76.0 | 76.0 |
| Inner Arm Left | PET-CF | 1 | - | 47.2 | 47.2 | - |
| Inner Arm Right | PET-CF | 1 | - | 47.2 | 47.2 | - |
| Knuckle Seat | PET-CF | 2 | - | 16.1 | 32.2 | - |
| Lever Cover Left | PET-CF | 1 | - | 2.1 | 2.1 | - |
| Lever Cover Right | PET-CF | 1 | - | 2.1 | 2.1 | - |
| Outer Arm Left | PET-CF | 1 | - | 43.3 | 43.3 | - |
| Outer Arm Right | PET-CF | 1 | - | 43.3 | 43.3 | - |
| Pin Cap | TPU 95A | 4 | - | 0.1 | 0.4 | - |
| Rear Door | PET-CF | 1 | - | 19.4 | 19.4 | - |
| Rim Guard | TPU 95A | 1 | - | 1.5 | 1.5 | - |
| Spring Post | PET-CF | 2 | - | 7.5 | 15.0 | - |
| Spring Tube | PET-CF | 2 | - | 6.1 | 12.2 | - |
| TPU Pad 62 | TPU 95A | 2 | 2 | 3.9 | 7.8 | 7.8 |
| USB Flap | TPU 95A | 1 | 1 | 0.7 | 0.7 | 0.7 |
| Nose | PET-CF | - | 2 | 2.8 | - | 5.6 |
| Spring Plug | PET-CF | - | 4 | 0.7 | - | 2.8 |
| Stop Closed | TPU 95A | - | 2 | 0.2 | - | 0.4 |
| Stop Open | TPU 95A | - | 2 | 0.1 | - | 0.2 |
| **PET-CF, all parts** |  | 18 | 11 |  | **518 g** | **393 g** |
| PET-CF with 10 % for brims, supports and purge |  |  |  |  | 570 g = C$37.04 | 432 g = C$28.09 |
| **TPU 95A, all parts** |  | 9 | 8 |  | **11 g** | **10 g** |
| TPU 95A with 10 % for brims, supports and purge |  |  |  |  | 12 g = C$0.57 | 10 g = C$0.50 |
<!-- /printed -->

* The grams come from the CAD, for solid parts, until the parts are sliced. The 10 % is a guess.
* One spool of PET-CF is just enough for one of each. The fit coupon, the trial Cam Disc and failed prints are not in these grams, so plan for a second spool.

<!-- filament -->
| ID | Part | Link | Rail | First choice | Second choice |
|---|---|---|---|---|---|
| K01 | **PET-CF, 1.75 mm**<br>structural parts | 570 g | 433 g | [NorthPrint3D 3473212608](https://northprint3d.ca/product/pet-cf-1-75mm-filament-1kg/)<br>PET CF<br>C$65.00 for a 1 kg spool<br>In stock | [AliExpress 1005013522526681](https://www.aliexpress.com/item/1005013522526681.html)<br>Bambu Lab PET-CF, sold by another shop<br>option "Black (71100)"<br>C$88.38 for a 1 kg spool + C$50.38 delivery<br>Only 4 left |
| K04 | **TPU, 1.75 mm, black**<br>soft parts and covers | 12 g | 11 g | [DigiKey 4095-CR-TPUBLACK1KG-ND](https://www.digikey.ca/en/products/detail/creality-3d/CR-TPU-BLACK-1KG/25021675)<br>Creality CR-TPU, hardness not stated<br>C$48.09 for a 1 kg spool<br>In-Stock: 4 | [AliExpress 1005003408692506](https://www.aliexpress.com/item/1005003408692506.html)<br>eSUN TPU 95A<br>option "Black"<br>C$63.68 for a 1 kg spool + C$14.34 delivery<br>564 available |
<!-- /filament -->

## What is left over

Whole packs leave spare parts. "2 of 25, 23 left" means: 2 are needed, 25 are in the pack.

<!-- left -->
| ID | Part | OLGA Link | OLGA Rail | One of each |
|---|---|---|---|---|
| E03 | Bare controller board, 5 pieces | 1 of 5, 4 left | 1 of 5, 4 left | 2 of 5, 3 left |
| E24 | Jumper shunt | 4 of 10, 6 left | 4 of 10, 6 left | 8 of 10, 2 left |
| E105 | One-time thermal fuse 115 °C for the robot lead | 1 of 5, 4 left | 1 of 5, 4 left | 2 of 5, 3 left |
| E38 | Cable tie 2.5 x 99 mm | 3 of 7, 4 left | 2 of 6, 4 left | 5 of 13, 8 left |
| E41 | Heat shrink tube, small sizes | 1 of 127, 126 left | 1 of 127, 126 left | 1 of 127, 126 left |
| CU10 | Foot Strip, four equal pieces | 4 of 5, 1 left | 4 of 5, 1 left | 8 of 10, 2 left |
| S01 | M2.5 x 5 countersunk hex socket screw | 2 of 25, 23 left | - | 2 of 25, 23 left |
| S03 | M2.5 x 8 countersunk hex socket screw | 6 of 25, 19 left | 6 of 25, 19 left | 12 of 25, 13 left |
| S05 | M3 x 8 countersunk hex socket screw | 5 of 100, 95 left | 16 of 100, 84 left | 21 of 100, 79 left |
| S07 | M3 x 12 countersunk hex socket screw | - | 6 of 100, 94 left | 6 of 100, 94 left |
| S08 | M3 x 20 countersunk hex socket screw | - | 2 of 100, 98 left | 2 of 100, 98 left |
| S09 | M3 x 40 countersunk hex socket screw | - | 4 of 25, 21 left | 4 of 25, 21 left |
| S10 | M3 x 50 countersunk hex socket screw | 2 of 50, 48 left | - | 2 of 50, 48 left |
| S11 | M4 x 10 countersunk hex socket screw | 10 of 100, 90 left | 4 of 100, 96 left | 14 of 100, 86 left |
| S15 | M3 x 6 socket head cap screw | - | 16 of 100, 84 left | 16 of 100, 84 left |
| S17 | M3 x 12 socket head cap screw | - | 10 of 100, 90 left | 10 of 100, 90 left |
| S18 | M5 x 16 socket head cap screw | 2 of 25, 23 left | 2 of 25, 23 left | 4 of 25, 21 left |
| S20 | M6 x 10 low head screw | 4 of 50, 46 left | 4 of 50, 46 left | 8 of 50, 42 left |
| S22 | M2 x 6 thread forming screw for plastic | - | 4 of 25, 21 left | 4 of 25, 21 left |
| S23 | M3 washer | - | 4 of 100, 96 left | 4 of 100, 96 left |
| S24 | M5 washer | 2 of 100, 98 left | 2 of 100, 98 left | 4 of 100, 96 left |
| S26 | M3 heat-set insert, brass | 7 of 50, 43 left | 28 of 50, 22 left | 35 of 50, 15 left |
| S27 | M5 flange nut, steel | 2 of 100, 98 left | - | 2 of 100, 98 left |
| S29 | Nut M3, hexagon | - | 4 of 100, 96 left | 4 of 100, 96 left |
| SP01 | Ball bearing 688-2RS, 8 x 16 x 5 | 8 of 10, 2 left | - | 8 of 10, 2 left |
| SP02 | Ball bearing 695-2Z, 5 x 13 x 4, for the cam rollers | 2 of 10, 8 left | - | 2 of 10, 8 left |
| SP25 | Ball bearing 695-2RS, 5 x 13 x 4 | 8 of 10, 2 left | - | 8 of 10, 2 left |
| SP03 | Axle pin 8 x 24, g6 or h6 | 6 of 10, 4 left | - | 6 of 10, 4 left |
| SP05 | Axle pin 5 x 36, g6 or h6 | 4 of 10, 6 left | - | 4 of 10, 6 left |
| SP08 | Dowel pin 3 x 12, m6 | - | 4 of 50, 46 left | 4 of 50, 46 left |
| SP11 | Shim ring 5 x 7 x 0.5 | 8 of 50, 42 left | - | 8 of 50, 42 left |
| SP12 | Shim ring 3 x 6 x 0.1 | - | 16 of 50, 34 left | 16 of 50, 34 left |
| SP13 | Compression spring 24.8 x 2.44 x 101.6 | 2 of 6, 4 left | - | 2 of 6, 4 left |
| SP14 | Extension spring stock 12.7 x 1.19 | - | 2 of 14, 12 left | 2 of 14, 12 left |
| SP15 | Extension spring stock 7.95 x 0.89 | - | 2 of 11, 9 left | 2 of 11, 9 left |
| SP16 | Rubber strip 1/16 in (1.6) thick, self adhesive | 4 of 100, 96 left | - | 4 of 100, 96 left |
<!-- /left -->

## Compared with bought grippers

Prices without tax and delivery. The Robotiq page was opened on 25 December 2026 for this list, the others earlier that day for the first list.

<!-- compare -->
| Gripper | Stroke | Force | Price | In C$ | Delivery |
|---|---|---|---|---|---|
| **OLGA Link** | 140 mm | 100 N for up to 5 minutes, 70 N all the time (calculated) | parts, everything bought | C$1,090 | not built yet |
| **OLGA Rail** | 140 mm | 116 to 150 N for a short time, 62 to 95 N all the time (calculated) | parts, everything bought | C$1,230 | not built yet |
| [Robotiq 2F-140 kit for UR](https://robotiq.com/products/2f85-140-adaptive-robot-gripper) | 140 mm | 10 to 125 N | C$8,680.10 | C$8,680 | ships in 4 weeks |
| [DH-Robotics AG-105-145](https://ca.robotshop.com/products/dh-robotics-ag-105-145-w-s-linkage-type-adaptive-robot-gripper) | 145 mm | not stated on the shop page | C$4,600.00 | C$4,600 | special order, 2 to 6 weeks |
| [DH-Robotics AG-160-95](https://ca.robotshop.com/products/dh-robotics-dh-robotics-ag-160-95-w-s-linkage-type-adaptive-electric-robot-gripper) | 95 mm | 45 to 160 N | C$4,395.00 | C$4,395 | special order, 2 to 6 weeks |
| [UFACTORY Gripper G2](https://www.shop.ufactory.cc/products/gripper-g2) | 84 mm | 10 to 50 N | US$1,999.00 | C$2,866 | 2 to 4 weeks |
| [Inspire EG2-4C2](https://www.knoxlabs.com/products/inspire-robots-eg2-4c2-electric-gripper) | 70 mm | 0 to 20 N | US$901.95 | C$1,293 | ships in 15 to 30 days |
| [DH-Robotics PGEA-50-26](https://ca.robotshop.com/products/dh-robotics-pgea-50-26-slim-type-electric-parallel-gripper) | 26 mm | 15 to 50 N | C$970.00 | C$970 | special order, 2 to 6 weeks |
<!-- /compare -->

<!-- ratio -->
* Parts for one OLGA Link cost about 13 % of the Robotiq 2F-140 kit, for one OLGA Rail about 14 %. With the highest guess for the metal parts it is 17 and 18 %. One of each costs about 23 % of one kit.
<!-- /ratio -->
* This is not a like for like comparison. A bought gripper is assembled, tested and has a warranty. Our numbers have no labour, tools or testing in them, and our forces are calculated.
* The other grippers are not affiliated with this project. The names belong to their owners.

## Do not buy

<!-- dont -->
| Item | Instead of | Why |
|---|---|---|
| [AliExpress 1005011730846402](https://www.aliexpress.com/item/1005011730846402.html) | E07 U3: 24 V to 5 V converter, 1 A | R-78E5.0-1.0 without a stated maker, and its input limit of 28 V is close to the 24 V supply |
| [DigiKey.ca 4518-FQP27P06-ND](https://www.digikey.ca/en/products/detail/umw/FQP27P06/24890186) | E32 Q1: P-channel MOSFET 55 to 60 V, 19 A or more | maker not stated or data sheet copied, and this part has to take the whole brake heat |
| [AliExpress 1005011943635652](https://www.aliexpress.com/item/1005011943635652.html) | E32 Q1: P-channel MOSFET 55 to 60 V, 19 A or more | maker not stated or data sheet copied, and this part has to take the whole brake heat |
| [AliExpress 1005006577382713](https://www.aliexpress.com/item/1005006577382713.html) | E33 R11: resistor 1 ohm 1 W, wirewound | a fuse resistor, body size not stated, it may not fit the board |
| [AliExpress 1005013610629538](https://www.aliexpress.com/item/1005013610629538.html) | MO01 CubeMars AK45-10 V3.0 KV75 motor with driver | this is the OLD AK45-10, not V3.0 (260 g, label "AK45-10 KV75", three separate sockets for UART, power and CAN in the pictures). The page opens on "Without Driver Board" at C$197.68 |
| [RobotShop Canada 451075](https://ca.robotshop.com/products/cubemars-ak45-10-kv75-ak-series-robotic-actuator) | MO01 CubeMars AK45-10 V3.0 KV75 motor with driver | this is the OLD AK45-10 (diameter 53 x 43, one encoder), not V3.0 |
| [AliExpress 1005012569589354](https://www.aliexpress.com/item/1005012569589354.html) | MO02 RUBIK LINK V3.0 setup adapter | this is version V2.0, not for V3.0 motors |
<!-- /dont -->

## Spreadsheet

`OLGA_bill_of_materials.xlsx` is this list as a workbook with live formulas. Type how many hands you build and what you already have, choose the first or the AliExpress offer for each line, and tick off what is ordered and what has arrived. Yellow cells are for you.

`python bom/make_sheet.py` makes it from `olga.json` and this page. It needs `openpyxl`, no CAD. Run it after `make_bom.py`. It works out all twelve cost cases again and ends with an error code if one differs from `olga.json` by a cent. A new file has no ticks and no inputs of yours in it, so note them first.

To bring a new file into the same online spreadsheet, run `python bom/make_sheet.py --boxes`. It prints two lists of edits. Send the first list (it renames the old sheets), import the new file, then send the second list (it makes the tick boxes and deletes the old sheets). Do not delete anything before the import has worked.

## How sure is this

<!-- links -->
* 287 different product pages stand behind the first and second choices, all read on 25 December 2026. 346 of the 349 offers were opened again by a second reader. At the end eleven pages drawn at random, the motor page and the rail page were opened once more: the prices were the same.
<!-- /links -->
* **Read on a page:** the price of every line except CU01 to CU09. Prices and stock change, so look again before you order.
* **Estimated:** all metal parts made to order, delivery from JLCMC (about US$8) and JLCCNC (from its table by weight), and the filament for brims and supports.
* **Counted:** the quantities come straight from the CAD tables and the board files. `python bom/make_bom.py --check` says when the lists are older than the design.
* **Unknown:** delivery from McMaster-Carr, West3D and NorthPrint3D, and what tax and duty add.
