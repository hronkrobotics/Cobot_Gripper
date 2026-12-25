# Bill of materials

**Designed, not built.** This list is for one gripper. Every price, pack size and stock text was read on the product page on 25 December 2026, with delivery to Canada. C$ is Canadian dollars, US$ is US dollars.

`bom.json` has every part with both suppliers for use in scripts. `bom.csv` is the same list for a spreadsheet.

## What one gripper costs

| Supplier | Buy everything | You have a motor and a XIAO | Mostly AliExpress |
|---|---|---|---|
| DigiKey | C$164.07, free delivery | C$138.89, free delivery | C$38.26 + C$15.00 delivery |
| McMaster-Carr | C$115.43 | C$115.43 | none |
| AliExpress | C$15.86 + C$3.99 delivery | C$15.86 + C$3.99 delivery | C$116.32 + C$41.59 delivery |
| JLCPCB, 5 boards | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery | C$2.87 + C$2.15 delivery |
| **Total in C$** | **C$304.37** | **C$279.19** | **C$216.19** |
| **Total in US$** | **US$212.27** | **US$194.71** | **US$150.77** |

Exchange rate: US$1 = C$1.4339, [Bank of Canada](https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/), 24 December 2026.

* **Not in the totals:** sales tax, McMaster-Carr delivery (the site shows it only at checkout), filament, optional parts, tools, solder and heat shrink.
* **Packs:** about C$206 of the C$304 goes into the gripper. The rest is delivery and spare parts, see [What is left over](#what-is-left-over).
* **Delivery time:** order from AliExpress first. The pages showed 7 to 22 January 2027 for the lead screw, the driver and the encoder board.
* **Mostly AliExpress** still buys the thrust bearing, magnet, washers and most board parts from DigiKey, and uses the cheaper XIAO ESP32-C3. With your own motor and XIAO it is C$194.18 (US$135.42).

## Check these before you order

1. **Lead screw (D05).** Buy Tr8x2 with a single start: one turn moves the nut 2 mm. The T8x8 screw used in many 3D printers looks the same but has four starts. It can be pushed back, so the gripper would lose its grip when the motor is off.
2. **AliExpress options.** Most pages open on another size. The lead screw pages open on "Lead 1mm" and the driver page opens on "Control Board". Pick the option named in the table. The price is for that option.
3. **Encoder magnet (D06).** It must be diametric, which means magnetised across its width. Do not use the magnet from an encoder kit.
4. **Grease (D07).** No PTFE and no moly. They can make the screw slip back under load.
5. **Robot cable (C01 or C02).** Look at the tool port on your robot first. Wire by pin number, never by color: in the Same Sky cables red is GND and gray is +24 V.
6. **Encoder board (E06).** Measure it before you print the palm cover. The seller drawing says 22.9 x 22.5 mm.
7. **Driver (E04).** Set the board jumpers for the driver you fit, and line up the EN and VMOT labels.

**How to read the tables.** "First choice" follows this order: DigiKey, then McMaster-Carr for hardware, then AliExpress for what those two do not stock. "Second choice" is a match on AliExpress. It is often cheaper per piece, but not always once you add delivery. **Choice** means that AliExpress ships the item together with other Choice items, free from C$10.

## Drive and bearings

| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| D01 | **Ball bearing 625-2Z**<br>5 x 16 x 5 mm, shielded, two in each link eye | 16 | [DigiKey 1188-BEARING-625ZZ-ND](https://www.digikey.ca/en/products/detail/olimex-ltd/BEARING-625ZZ/21662104)<br>Olimex BEARING-625ZZ<br>16 x C$1.30 = C$20.80<br>In-Stock: 111 | [AliExpress 1005008933221579](https://www.aliexpress.com/item/1005008933221579.html)<br>625zz, option "625zz + 20pcs"<br>C$8.72 for 20, Choice<br>198 available |
| D02 | **Ball bearing 608-2Z**<br>8 x 22 x 7 mm, shielded, carries the screw thrust | 1 | [DigiKey 1188-BEARING-608ZZ-ND](https://www.digikey.ca/en/products/detail/olimex-ltd/BEARING-608ZZ/21662391)<br>Olimex BEARING-608ZZ<br>C$1.20<br>In-Stock: 1,277 | [AliExpress 1005008933221579](https://www.aliexpress.com/item/1005008933221579.html)<br>608zz, option "608zzz + 10pcs"<br>C$9.59 for 10, Choice<br>188 available |
| D03 | **Flexible coupler, 5 to 8 mm**<br>at most 19 mm outside diameter and 25 mm long | 1 | [DigiKey 1528-2139-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/1176/5356856)<br>Adafruit 1176, 18 x 25 mm<br>C$7.94<br>In-Stock: 114 | [AliExpress 1005005703606247](https://www.aliexpress.com/item/1005005703606247.html)<br>D19 L25, option "5x8"<br>C$2.31 + C$5.26 delivery<br>916 available |
| D04 | **Shaft collar, 8 mm bore**<br>16 mm outside diameter, 8 mm wide, set screw | 1 | [McMaster-Carr 6056N16](https://www.mcmaster.com/6056N16/)<br>set screw collar, DIN 705<br>US$1.93<br>In stock | [AliExpress 1005002120022158](https://www.aliexpress.com/item/1005002120022158.html)<br>galvanized steel, option "GDTG-8-16-8"<br>C$4.13, Choice<br>2954 available |
| D05 | **Lead screw Tr8x2 with flanged brass nut**<br>single start, 2 mm pitch and 2 mm lead, 100 mm long, cut to 77.8 mm. Nut with 22 mm flange and four 3.5 mm holes on a 16 mm circle | 1 set | [AliExpress 1005006839310882](https://www.aliexpress.com/item/1005006839310882.html)<br>screw and nut, option "100mm with nut + Lead 2mm"<br>C$5.29 + C$3.99 delivery<br>990 available | [AliExpress 1005004452779751](https://www.aliexpress.com/item/1005004452779751.html)<br>screw and nut, option "100mm with nut + Lead 2mm"<br>C$6.00 + C$5.25 delivery<br>982 available |
| D06 | **Encoder magnet, diametric**<br>6 mm diameter x 2.5 mm, N35 | 1 | [DigiKey 469-1024-ND](https://www.digikey.ca/en/products/detail/radial-magnets-inc/8995/5126077)<br>Radial Magnets 8995<br>C$0.64<br>In-Stock: 46,652 | none |
| D07 | **Lithium grease for the screw**<br>without PTFE or moly | 1 tube | [McMaster-Carr 1378K37](https://www.mcmaster.com/1378K37/)<br>Lubriplate 630-AA, 1.8 fl oz<br>US$9.90<br>In stock | [AliExpress 1005012849069565](https://www.aliexpress.com/item/1005012849069565.html)<br>60 g, contents not stated, option "1PC + No plug"<br>C$7.52, Choice<br>Only 10 left at this price |

Other options:

* D01: [McMaster-Carr 6153K15](https://www.mcmaster.com/6153K15/), 625-2Z, 440C stainless, US$11.57, In stock
* D02: [McMaster-Carr 6661K12](https://www.mcmaster.com/6661K12/), 608-2Z, US$14.28, In stock
* D04: [AliExpress 1005002120340611](https://www.aliexpress.com/item/1005002120340611.html), stainless steel, option "GDZS-D8-16-8", C$4.79, Choice, 1786 available
* D05: [AliExpress 33047120118](https://www.aliexpress.com/item/33047120118.html), five screws with nuts, lead 2 mm, for five grippers, option "100mm", C$14.78 for 5 + C$17.83 delivery, 5768 available
* D07: [DigiKey 473-1227-ND](https://www.digikey.ca/en/products/detail/mg-chemicals/8461-85ML/6035518), MG Chemicals 8461-85ML, white lithium, 85 g, C$28.69, In-Stock: 38

Notes:

* D01: Five grippers need 80, DigiKey had 111.
* D04: The small collars sold for 3D printer lead screws are 14 x 7 mm. They do not fit this design.
* D05: Not found at DigiKey or McMaster-Carr. Both single-set pages open on "Lead 1mm". Pick "Lead 2mm" by hand.
* D06: Do not use the magnet that comes with an encoder board. It may have the wrong size, and a buyer of one kit reports that it is not diametric. The AS5600 cannot read an axial magnet.
* D07: The screw holds the grip only while its friction stays above about 0.09 (calculated). Slippery additives can let it back-drive.

## Screws, nuts and inserts

| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| F01 | **M5 x 45 socket head screw**<br>partly threaded, the bearings sit on the plain shank | 10 | [McMaster-Carr 91292A195](https://www.mcmaster.com/91292A195/)<br>18-8 stainless<br>US$9.95 for 25<br>In stock | [AliExpress 1005006427526156](https://www.aliexpress.com/item/1005006427526156.html)<br>class 12.9, option "20Pieces M5x45 Half"<br>C$3.29 for 20 + C$12.45 delivery<br>976 available |
| F02 | **M5 nylon-insert locknut** | 10 | [McMaster-Carr 90576A104](https://www.mcmaster.com/90576A104/)<br>zinc plated steel<br>US$4.04 for 100<br>In stock | [AliExpress 1005005909005201](https://www.aliexpress.com/item/1005005909005201.html)<br>black steel, option "M5 (25pcs)(Custom) + black carbon steel"<br>C$2.49 for 25 + C$4.79 delivery<br>999952 available |
| F03 | **M5 x 16 socket head screw**<br>four in the case, two in the fingers | 6 | [McMaster-Carr 95263A374](https://www.mcmaster.com/95263A374/)<br>coated alloy steel<br>US$5.92 for 25<br>In stock | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>class 8.8, option "M5 10pcs + 16mm"<br>C$3.89 for 10, Choice<br>7994 available |
| F04 | **M5 heat-set insert, brass**<br>6.4 mm hole, 7.9 mm long | 6 | [McMaster-Carr 94459A775](https://www.mcmaster.com/94459A775/)<br>7.9 mm long<br>US$6.82 for 25<br>In stock | [AliExpress 1005008666672949](https://www.aliexpress.com/item/1005008666672949.html)<br>7 mm outside, 8 mm long, option "M5 (OD7mm) 20pcs + Length 8mm"<br>C$4.93 for 20, Choice<br>49895 available |
| F05 | **M5 washer**<br>10 mm outside diameter | 4 | [DigiKey H769-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980)<br>B&F MFWZ 005<br>C$1.65 for 100<br>In-Stock: 677 | [AliExpress 1005009412753888](https://www.aliexpress.com/item/1005009412753888.html)<br>304 stainless, option "M5x10x1 30pcs"<br>C$2.81 for 30, Choice<br>20 available |
| F06 | **M3 x 8 socket head screw**<br>18 in the gripper, 4 in the camera arm, 2 in the electronics box, 2 in a camera plate | 26 | [McMaster-Carr 91290A400](https://www.mcmaster.com/91290A400/)<br>black alloy steel<br>US$6.48 for 100<br>In stock | [AliExpress 1005012433785334](https://www.aliexpress.com/item/1005012433785334.html)<br>class 8.8, option "M3 40pcs + 8mm"<br>C$3.25 for 40, Choice<br>7985 available |
| F07 | **M3 heat-set insert, brass**<br>4.0 mm hole, 4.3 mm long. 12 in the gripper, up to 4 in camera plates | 16 | [McMaster-Carr 94459A130](https://www.mcmaster.com/94459A130/)<br>4.3 mm long<br>US$10.91 for 50<br>In stock | [AliExpress 1005008666672949](https://www.aliexpress.com/item/1005008666672949.html)<br>4.5 mm outside, 4 mm long, option "M3 (OD4.5mm) 50pcs + Length 4mm"<br>C$4.05 for 50, Choice<br>Only 5 left |
| F08 | **M6 x 12 low head screw**<br>class 8.8, robot flange to adapter plate | 4 | [McMaster-Carr 93070A143](https://www.mcmaster.com/93070A143/)<br>class 8.8<br>US$15.56 for 50<br>In stock | [AliExpress 1005008877279236](https://www.aliexpress.com/item/1005008877279236.html)<br>DIN 7984, class 8.8, option "10pcs M6 + 12mm"<br>C$4.19 for 10, Choice<br>49979 available |
| F09 | **Dowel pin 6 x 12 mm**<br>sets the angle on the robot flange | 1 | [McMaster-Carr 98380A149](https://www.mcmaster.com/98380A149/)<br>416 stainless, sold singly<br>US$3.59<br>In stock | [AliExpress 1005003729421711](https://www.aliexpress.com/item/1005003729421711.html)<br>304 stainless, tolerance not stated, option "M6 x5pcs + 12mm"<br>C$2.17 for 5 + C$3.99 delivery<br>9924 available |
| F10 | **M2 x 6 thread-forming screw**<br>4 for the board, 4 for the camera, 4 spare | 12 | [McMaster-Carr 99461A915](https://www.mcmaster.com/99461A915/)<br>for plastic, 18-8 stainless<br>US$5.40 for 25<br>In stock | [AliExpress 1005007721830160](https://www.aliexpress.com/item/1005007721830160.html)<br>sold as wood screws, option "200pcs M2 + 6mm"<br>C$3.55 for 200, Choice<br>49968 available |
| F11 | **1/4-20 x 3/8 in screw** (optional)<br>only for a camera with a tripod thread | 1 | [McMaster-Carr 91864A730](https://www.mcmaster.com/91864A730/)<br>black alloy steel<br>US$5.80 for 50<br>In stock | none with 3/8 in length |

Other options:

* F01: [McMaster-Carr 91290A260](https://www.mcmaster.com/91290A260/), class 12.9, for five grippers, US$17.01 for 50, In stock
* F03: [McMaster-Carr 91274A129](https://www.mcmaster.com/91274A129/), coated alloy steel, for five grippers, US$8.37 for 50, In stock
* F05: [McMaster-Carr 93475A240](https://www.mcmaster.com/93475A240/), 18-8 stainless, US$4.24 for 100, In stock
* F06: [DigiKey H743-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MPMS-003-0008-PH/274954), pan head Phillips, zinc, C$8.30 for 100, In-Stock: 27,206
* F09: [McMaster-Carr 91595A440](https://www.mcmaster.com/91595A440/), m6 fit, for five grippers, US$12.37 for 25, In stock

Notes:

* F01: Do not buy the fully threaded version (McMaster 91290A197).
* F07: The E-Z LOK M3 and M5 inserts in stock at DigiKey are too big for these holes. Print the fit coupon before you use the AliExpress inserts.
* F11: Not needed with the camera in this list, so it is not in the totals.

### One gripper or five

Lines F01 to F10, whole packs:

| Where | One gripper | Five grippers | Each of the five |
|---|---|---|---|
| McMaster-Carr, washers from DigiKey | C$100.12 | C$176.54 | C$35.31 |
| Mixed: F01, F02 and F09 from McMaster-Carr, F05 from DigiKey, the rest from AliExpress | C$50.72 | C$104.13 | C$20.83 |
| AliExpress | C$55.85 | C$95.62 | C$19.12 |

McMaster-Carr delivery is not in these numbers, and the washers are assumed to go in with a larger DigiKey order. For five grippers the AliExpress delivery fee is assumed to stay the same when you buy more packs of one item.

* **Cheapest set that makes sense, for one and for five: the AliExpress packs.** The pages list class 12.9 for the M5 x 45 screws and class 8.8 for the M3, M5 x 16 and M6 screws. The mixed set looks cheaper for one gripper, but McMaster-Carr delivery comes on top.
* If you order from McMaster-Carr anyway, take the M5 x 45 screws, the locknuts and the dowel there. These carry the load or set the angle, and McMaster-Carr states their material and size.
* DigiKey is only worth it for the washers. It had no steel M3 or M5 socket head screws and no steel M5 locknuts. Its M3 x 8 screws have a pan head.
* A mixed screw kit does not pay. The best one found costs C$55.44 and covers F03, F05 and F06. The same three lines cost C$9.95 as single packs.
* The CAD model uses McMaster-Carr 91290A260 (M5 x 45), 91290A232 (M5 x 16) and 91595A440 (dowel). The parts above have the same nominal size and come in smaller packs.

## Motor, controller, driver and encoder

| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| E01 | **NEMA 17 stepper motor, 40 mm long**<br>1.8 deg, 1.5 to 2 A per phase, 0.35 N m or more, 5 mm shaft | 1 | [DigiKey 1738-1036-ND](https://www.digikey.ca/en/products/detail/dfrobot/FIT0278/6588458)<br>DFRobot FIT0278, 1.7 A, 0.35 N m<br>C$13.16<br>In-Stock: 51 | [AliExpress 1005004586903773](https://www.aliexpress.com/item/1005004586903773.html)<br>17HS4401, 1.5 A, 0.42 N m, option "1PCS + With XH-2.54"<br>C$13.59, free delivery<br>Only 8 left |
| E02 | **Seeed XIAO ESP32-S3**<br>controller, plugs into two 1x7 sockets | 1 | [DigiKey 1597-113991114-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991114/19285530)<br>Seeed 113991114<br>C$12.02<br>In-Stock: 5,531 | [AliExpress 1005006987905528](https://www.aliexpress.com/item/1005006987905528.html)<br>XIAO ESP32-S3, option "1pc"<br>C$12.08 + C$10.34 delivery<br>25 available |
| E03 | **Header strips for the XIAO**<br>7 pins, the XIAO comes without them | 2 | [DigiKey 1597-102010490-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/102010490/19176770)<br>Seeed 102010490<br>C$0.38 for 5<br>In-Stock: 2,340 | [AliExpress 1005006979844970](https://www.aliexpress.com/item/1005006979844970.html)<br>7 pins, option "7-Pin(5pcs)"<br>C$0.78 for 5 + C$11.65 delivery<br>69 available |
| E04 | **DRV8825 stepper driver board**<br>StepStick size, 2 x 8 pins, plugs into two 1x8 sockets | 1 | [AliExpress 1005008564878289](https://www.aliexpress.com/item/1005008564878289.html)<br>small heat sink included, option "Drv8825 + 1pcs"<br>2 x C$2.99 = C$5.98, Choice<br>24443 available | [DigiKey marketplace 2183-2133-ND](https://www.digikey.ca/en/products/detail/pololu/2133/10450427)<br>Pololu 2133<br>US$15.95, delivery extra<br>In-Stock: 207 |
| E05 | **Heat sink for the driver** (optional)<br>at most 5 mm tall | 1 | [DigiKey AE10818-ND](https://www.digikey.ca/en/products/detail/assmann-wsw-components/V5618B/3511499)<br>Assmann V5618B, 19 x 6.35 x 4.8 mm, needs thermal tape<br>C$3.21<br>In-Stock: 606 | comes with E04 |
| E06 | **AS5600 encoder board**<br>about 23 x 23 mm, 3.3 V, I2C | 1 | [AliExpress 1005007038660086](https://www.aliexpress.com/item/1005007038660086.html)<br>TENSTAR, 22.9 x 22.5 mm on the seller drawing<br>C$4.59, Choice<br>Only 11 left | [AliExpress 1005007002350783](https://www.aliexpress.com/item/1005007002350783.html)<br>board, magnet and header, size not stated<br>C$2.25 + C$8.14 delivery<br>9991 available |

Other options:

* E01: [StepperOnline 17HS16-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-64oz-in-2a-42x42x40mm-4-wires-w-1m-cable-connector-17hs16-2004s1), 2.0 A, 0.45 N m, 40 mm long, 1 m cable, US$9.13, In stock
* E01: [StepperOnline 17HS19-2004S1](https://www.omc-stepperonline.com/nema-17-bipolar-59ncm-84oz-in-2a-42x48mm-4-wires-w-1m-cable-connector-17hs19-2004s1), 2.0 A, 0.59 N m, 48 mm long, 1 m cable, US$9.62, In stock
* E02: [DigiKey 1597-113991054-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991054/16652880), XIAO ESP32-C3, the cheap option, same sockets, C$8.42, In-Stock: 19,365
* E02: [AliExpress 1005006979844970](https://www.aliexpress.com/item/1005006979844970.html), XIAO ESP32-C3, option "1pc", C$8.05 + C$11.65 delivery, 54 available
* E04: [AliExpress 1005008564878289](https://www.aliexpress.com/item/1005008564878289.html), A4988, option "A4988 Red + 1pcs", C$2.51, Choice, 24444 available
* E04: [DigiKey marketplace 2183-1182-ND](https://www.digikey.ca/en/products/detail/pololu/1182/10450403), Pololu 1182, A4988, US$9.19, delivery extra, In-Stock: 146
* E04: [AliExpress 33028050145](https://www.aliexpress.com/item/33028050145.html), BIGTREETECH TMC2209 V1.3, option "1PC + TMC2209 V1.3", C$7.79 + C$2.92 delivery, Only 2 left
* E04: [DigiKey 505-TMC2209SILENTSTEPSTICK-ND](https://www.digikey.ca/en/products/detail/analog-devices-inc-maxim-integrated/TMC2209SILENTSTEPSTICK/10232488), TMC2209 SilentStepStick, C$24.78, In-Stock: 2,721
* E05: [DigiKey 1597-110991327-ND](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/110991327/10451876), Seeed 110991327, set of 4 with adhesive, height not published, C$1.59, In-Stock: 21,575
* E05: [DigiKey 1528-1515-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/1515/26744599), Adafruit 1515, 6.35 x 6.35 x 3.81 mm, with tape, C$7.94 for 10, Available To Order, not kept in stock at DigiKey
* E06: [DigiKey 1528-6357-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/6357/26832926), Adafruit 6357, 25.4 x 17.8 mm, needs its own palm cover, C$8.96, In-Stock: 0, 1 expected 01-Mar-2027
* E06: [DigiKey 448-AS5600-ASOT-SOIC8CT-ND](https://www.digikey.ca/en/products/detail/infineon-technologies/AS5600-ASOT-SOIC8/29758410), bare AS5600 chip, surface mount, use with Adafruit 1212, C$4.94, In-Stock: 14,386
* E06: [DigiKey 1528-1071-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/1212/5022800), Adafruit 1212, SOIC-8 breakout boards, C$4.44 for 6, In-Stock: 5,698

Notes:

* E01: The DigiKey motor just meets the 0.35 N m that the design asks for. The StepperOnline motors have more. Find the two coils with a meter before you wire the plug. The DigiKey photo of the FIT0278 cable shows four loose ends.
* E02: Both AliExpress pages open on the header strips, not on the board.
* E04: AliExpress is first here because DigiKey does not stock a DRV8825 board. Its Pololu listings ship from Pololu, may add a fee, and cannot be bought while the site is set to CAD. Buy two. The spare lifts the AliExpress Choice items over C$10, which makes shipping free. The AliExpress page opens on "Control Board". Pick "Drv8825". Set the board jumpers for the driver you fit. Line up the EN and VMOT labels, not the trimmer.
* E05: Not needed at the 1.2 A peak limit in the design. Only about 6 mm is free above the chip (calculated), so measure the heat sink that comes with E04.
* E06: No AS5600 board that fits the mount was in stock at DigiKey. Measure your board first and set the pocket size in the palm cover to match. Tie DIR to GND or 3.3 V yourself. C$4.59 is an offer price, the list price is C$9.56.

## Parts on the board

| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| B01 | **24 V to 5 V converter, SIP-3**<br>1 A, input up to 36 V | 1 | [DigiKey 1951-2747-ND](https://www.digikey.ca/en/products/detail/traco-power/TSR-1-2450/9383780)<br>Traco TSR 1-2450<br>C$9.45<br>In-Stock: 42,041 | [AliExpress 1005010605987408](https://www.aliexpress.com/item/1005010605987408.html)<br>K7805-1000R3, option "K7805-1000R3"<br>C$3.81 + C$10.34 delivery<br>9813 available |
| B02 | **RS485 chip, DIP-8, 3.3 V**<br>plugs into B03 | 1 | [DigiKey 296-14047-5-ND](https://www.digikey.ca/en/products/detail/texas-instruments/SN75HVD12P/522599)<br>TI SN75HVD12P<br>C$14.26<br>In-Stock: 309 | [AliExpress 33025227461](https://www.aliexpress.com/item/33025227461.html)<br>MAX3485CPA, maker not stated, option "MAX3485CPA"<br>C$3.62 for 10, Choice<br>Only 7 left |
| B03 | **DIP-8 socket** | 1 | [DigiKey AE9986-ND](https://www.digikey.ca/en/products/detail/assmann-wsw-components/A-08-LC-TT/821740)<br>Assmann A 08-LC-TT<br>C$1.01<br>In-Stock: 105,099 | [AliExpress 32917069084](https://www.aliexpress.com/item/32917069084.html)<br>DIP-8, option "8 PIN"<br>C$2.19 for 10, Choice<br>13 available |
| B04 | **Resettable fuse**<br>72 V, 1.1 A hold | 1 | [DigiKey RXEF110-ND](https://www.digikey.ca/en/products/detail/littelfuse-inc/RXEF110/1045810)<br>Littelfuse RXEF110<br>C$0.98<br>In-Stock: 59,716 | [AliExpress 1005005271797254](https://www.aliexpress.com/item/1005005271797254.html)<br>1.1 A 72 V, option "1.1A 72V (10pcs)"<br>C$3.69 for 10, Choice<br>9989 available |
| B05 | **Schottky diode, 40 V 3 A**<br>DO-201AD, reverse polarity | 1 | [DigiKey SB340-E3/54GICT-ND](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB340-E3-54/2146209)<br>Vishay SB340-E3/54<br>C$1.35<br>In-Stock: 10,291 | [AliExpress 4000208639579](https://www.aliexpress.com/item/4000208639579.html)<br>SR340, option "SR340"<br>C$3.80 for 20, Choice<br>99987 available |
| B06 | **TVS diode P6KE33A**<br>clamps spikes on the 24 V line | 1 | [DigiKey P6KE33ALFCT-ND](https://www.digikey.ca/en/products/detail/littelfuse-inc/P6KE33A/285942)<br>Littelfuse P6KE33A<br>C$1.05<br>In-Stock: 8,228 | [AliExpress 1005013117719269](https://www.aliexpress.com/item/1005013117719269.html)<br>P6KE33A, option "P6KE33A"<br>C$4.41 for 20, Choice<br>3850 available |
| B07 | **Schottky diode 1N5819**<br>DO-41, between converter and XIAO | 1 | [DigiKey 1N5819RLGOSCT-ND](https://www.digikey.ca/en/products/detail/onsemi/1N5819RLG/918061)<br>onsemi 1N5819RLG<br>C$0.84<br>In-Stock: 22,122 | [AliExpress 1005001552094086](https://www.aliexpress.com/item/1005001552094086.html)<br>1N5819, option "1N5819"<br>C$3.46 for 50, Choice<br>41 available |
| B08 | **Capacitor 220 uF 50 V**<br>low ESR, 10 mm diameter, 5 mm lead spacing | 1 | [DigiKey P15375CT-ND](https://www.digikey.ca/en/products/detail/panasonic-industry/EEU-FR1H221B/2504092)<br>Panasonic EEU-FR1H221B<br>C$1.81<br>In-Stock: 5,693 | [AliExpress 1005006186858370](https://www.aliexpress.com/item/1005006186858370.html)<br>220 uF 50 V, option "50V220UF 10PCS"<br>C$5.32 for 10, Choice<br>Only 3 left |
| B09 | **Capacitor 100 nF 50 V**<br>ceramic, 2.5 mm lead spacing | 4 | [DigiKey BC3324-ND](https://www.digikey.ca/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506)<br>Vishay K104K15X7RF53L2<br>4 x C$0.41 = C$1.64<br>In-Stock: 14,353 | [AliExpress 32973259342](https://www.aliexpress.com/item/32973259342.html)<br>100 nF, option "100NF"<br>C$3.75 for 100, Choice<br>Only 6 left |
| B10 | **Resistor 10 k**<br>1/4 W | 7 | [DigiKey CF14JT10K0CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT10K0/1741265)<br>Stackpole CF14JT10K0<br>10 x C$0.043 = C$0.43<br>In-Stock: 346,243 | [AliExpress 1005006179281226](https://www.aliexpress.com/item/1005006179281226.html)<br>kit, covers B10 to B14, option "600pcs set"<br>C$5.79 for 600, Choice<br>Only 5 left |
| B11 | **Resistor 1 k**<br>1/4 W | 2 | [DigiKey CF14JT1K00CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT1K00/1741314)<br>Stackpole CF14JT1K00<br>2 x C$0.16 = C$0.32<br>In-Stock: 625,269 | the same pack as B10 |
| B12 | **Resistor 100 k**<br>1/4 W | 1 | [DigiKey CF14JT100KCT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT100K/1741263)<br>Stackpole CF14JT100K<br>C$0.16<br>In-Stock: 183,385 | the same pack as B10 |
| B13 | **Resistor 4.7 k**<br>1/4 W | 1 | [DigiKey CF14JT4K70CT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428)<br>Stackpole CF14JT4K70<br>C$0.16<br>In-Stock: 318,082 | the same pack as B10 |
| B14 | **Resistor 120 ohm**<br>1/4 W, RS485 end resistor | 1 | [DigiKey CF14JT120RCT-ND](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT120R/1741278)<br>Stackpole CF14JT120R<br>C$0.16<br>In-Stock: 3,482 | the same pack as B10 |
| B15 | **Female header 1x8**<br>2.54 mm, 8.51 mm tall, for the driver | 2 | [DigiKey S7006-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PPTC081LFBN-RC/810147)<br>Sullins PPTC081LFBN-RC<br>2 x C$0.87 = C$1.74<br>In-Stock: 85,595 | [AliExpress 4001198421663](https://www.aliexpress.com/item/4001198421663.html)<br>1x8, option "10pcs 1x8pin"<br>C$2.76 for 10, Choice<br>Only 5 left |
| B16 | **Female header 1x7**<br>2.54 mm, 8.51 mm tall, for the XIAO | 2 | [DigiKey S7005-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PPTC071LFBN-RC/810146)<br>Sullins PPTC071LFBN-RC<br>2 x C$0.81 = C$1.62<br>In-Stock: 18,588 | [AliExpress 4001198421663](https://www.aliexpress.com/item/4001198421663.html)<br>1x7, option "10pcs 1x7pin"<br>C$2.59 for 10, Choice<br>12 available |
| B17 | **JST XH board header, 4 pins**<br>robot, motor and encoder | 3 | [DigiKey 455-B4B-XH-A-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B4B-XH-A/1651047)<br>JST B4B-XH-A<br>3 x C$0.26 = C$0.78<br>In-Stock: 66,219 | [AliExpress 1005009087160808](https://www.aliexpress.com/item/1005009087160808.html)<br>ten sets of header, plug and wires, covers B17, B18, B19 and B24, option "XH 2.54mm + 30CM + 4P"<br>C$5.39 for 10, Choice<br>11 available |
| B18 | **JST XH plug, 4 pins**<br>housing only | 3 | [DigiKey 455-2267-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-4/683353)<br>JST XHP-4<br>3 x C$0.16 = C$0.48<br>In-Stock: 42,245 | the same pack as B17 |
| B19 | **JST XH lead, crimped at both ends**<br>22 AWG, 152 mm | 6 | [DigiKey 455-3240-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/ASXHSXH22K152/6684931)<br>JST ASXHSXH22K152<br>6 x C$1.16 = C$6.96<br>In-Stock: 17,796 | the same pack as B17 |
| B20 | **Pin header strip, 40 pins**<br>2.54 mm, cut to length for the jumpers | 1 | [DigiKey S1011EC-40-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PRPC040SAAN-RC/2775214)<br>Sullins PRPC040SAAN-RC<br>C$1.85<br>In-Stock: 94,363 | [AliExpress 4000988113226](https://www.aliexpress.com/item/4000988113226.html)<br>1x20, option "1X20Pin (10PCS)"<br>C$2.54 for 10, Choice<br>Only 4 left |
| B21 | **Jumper cap**<br>2.54 mm | 5 | [DigiKey S9337-ND](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/QPC02SXGN-RC/2618262)<br>Sullins QPC02SXGN-RC<br>10 x C$0.044 = C$0.44<br>In-Stock: 3,319,147 | [AliExpress 1005008466085991](https://www.aliexpress.com/item/1005008466085991.html)<br>closed top, option "Shut up + Black"<br>C$2.35 for 100, Choice<br>9948 available |
| B22 | **LED, 3 mm green**<br>status light | 1 | [DigiKey 754-1609-ND](https://www.digikey.ca/en/products/detail/kingbright/WP710A10LGD/2657762)<br>Kingbright WP710A10LGD<br>C$0.40<br>In-Stock: 9,520 | [AliExpress 1005005708510866](https://www.aliexpress.com/item/1005005708510866.html)<br>mixed colors, option "3mm Box"<br>C$3.48 for 100, Choice<br>65 available |
| B23 | **Push button, 6 x 6 mm**<br>through hole | 1 | [DigiKey SW400-ND](https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150)<br>B3F-1000<br>C$0.56<br>In-Stock: 41,699 | [AliExpress 4001166999847](https://www.aliexpress.com/item/4001166999847.html)<br>6 x 6 x 5 mm, option "6x6x5mm"<br>C$2.45 for 20, Choice<br>4742 available |
| B24 | **Encoder wire, 4 x 26 AWG**<br>silicone ribbon, about 300 mm used | 1 m | [DigiKey 1528-2695-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/3892/9603618)<br>Adafruit 3892<br>C$2.94 for 1 m<br>In-Stock: 11 | the same pack as B17 |
| B25 | **Resistor network, 4 x 10 k, SIP-5**<br>one common pin. Instead of four of the B10 resistors, if your board has a place for it | 1 | [DigiKey 4605X-101-103LF-ND](https://www.digikey.ca/en/products/detail/bourns-inc/4605X-101-103LF/3593670)<br>Bourns 4605X-101-103LF<br>C$0.45<br>In-Stock: 1,620 | [AliExpress 1005005794739665](https://www.aliexpress.com/item/1005005794739665.html)<br>A103J, 5 pins, option "A5P-10K(A103J)10pcs"<br>C$3.27 for 10, Choice<br>6887 available |

Other options:

* B05: [DigiKey SB240-E3/54GICT-ND](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB240-E3-54/2146196), Vishay SB240-E3/54, 40 V 2 A, thinner leads, C$1.19, In-Stock: 7,655
* B05: [AliExpress 4000208639579](https://www.aliexpress.com/item/4000208639579.html), SR240, 40 V 2 A, option "SR240", C$2.95 for 20, Choice, 99994 available
* B19: [DigiKey 455-1135-100-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/SXH-001T-P0-6/26213115), JST SXH-001T-P0.6 loose contacts, need tool T01, C$7.09 for 100, In-Stock: 11,200

Notes:

* B02: 24 V on pin A or B destroys this chip. Check the cable with a meter first.
* B05: The leads of the SB340 are 1.2 to 1.3 mm thick. That is too thick for the usual 1.0 mm perfboard hole. The SB240 has 0.7 to 0.9 mm leads and carries 2 A, enough for the 0.6 A average limit of the design.
* B10: Ten cost less than seven.
* B19: Cut the six leads in half to get the 12 crimped ends for three plugs, then splice them to the cables. No crimp tool is needed. Buy one or two spares.
* B21: Ten cost less than five.

The quantities follow the pin map in `mechanical/design/DESIGN_SPEC.md`. Check them against the finished board files before you order.

## Circuit board

| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| P01 | **Circuit board, 70 x 50 x 1.6 mm**<br>FR-4, one copper layer | 1 | [JLCPCB online quote](https://cart.jlcpcb.com/quote)<br>70 x 50 mm, 1 layer<br>US$2.00 for 5 + US$1.50 delivery<br>made to order, 3 days | [AliExpress 1005012467942880](https://www.aliexpress.com/item/1005012467942880.html)<br>perfboard, size not checked, option "5x7cm 5pcs"<br>C$5.40 for 5, Choice<br>998 available |
| P02 | **Perfboard with the same outline**<br>70 x 50 mm, use it instead of P01 | 1 | [DigiKey 1528-4786-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/4786/13617527)<br>Adafruit 4786<br>C$4.44 for 3<br>In-Stock: 122 | the same pack as P01 |
| P03 | **Hook-up wire, 22 AWG solid** (optional)<br>for the wire links on the one-layer board and on the perfboard | 1 spool | [DigiKey 1528-1752-ND](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/290/6226989)<br>Adafruit 290, black<br>C$4.44 for a 7.6 m spool<br>In-Stock: 40 | leftover ribbon wire from B24 |

Notes:

* P01: Two layers cost the same and add plated holes, which are easier to solder. Choose the HASL finish by hand. The form starts on OSP.
* P02: Open the four 2.0 mm mounting holes to 2.2 mm. Use the SB240 for B05.

## Robot cable and camera

| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| C01 | **M8 8-pin cable, female, right angle**<br>1 m. Dobot CR3, UR CB3 and older UR e-Series | 1 | [DigiKey 2223-CDM818-08A-01FRA-1M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-1M-67/16682042)<br>Same Sky CDM818-08A-01FRA-1M-67<br>C$24.94<br>In-Stock: 26 | [AliExpress 1005012086710458](https://www.aliexpress.com/item/1005012086710458.html)<br>1 m, maker not stated, option "Female-1M-Elbow + 8P + PVC Cable"<br>C$9.78 + C$5.63 delivery<br>999 available |
| C02 | **M8 8-pin cable, male, right angle**<br>instead of C01, for newer UR arms with a female port (from about September 2024) | 1 | [DigiKey 2223-CDM817-08A-01MRA-2M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM817-08A-01MRA-2M-67/16682111)<br>Same Sky CDM817-08A-01MRA-2M-67, 2 m<br>C$29.55<br>In-Stock: 573 | [AliExpress 1005012086710458](https://www.aliexpress.com/item/1005012086710458.html)<br>1 m, maker not stated, option "Male-1 Meter-Elbow + 8P + PVC Cable"<br>C$9.78 + C$5.63 delivery<br>999 available |
| C03 | **Wrist camera, USB, 720p**<br>board with holes on a 28 x 28 mm square | 1 | [DigiKey 1738-FIT0892-ND](https://www.digikey.ca/en/products/detail/dfrobot/FIT0892/18069226)<br>DFRobot FIT0892, 140 deg<br>C$29.95<br>In-Stock: 291 | [AliExpress 1005012573086230](https://www.aliexpress.com/item/1005012573086230.html)<br>DECXIN 720p, 160 deg<br>C$16.58 + C$5.48 delivery<br>3000 available |
| C04 | **USB 2.0 extension cable, 3 m** (optional)<br>only if the camera cable is too short | 1 | [DigiKey 2057-CA-USB-AM-AF-10FT-ND](https://www.digikey.ca/en/products/detail/adam-tech/CA-USB-AM-AF-10FT/9830216)<br>Adam Tech CA-USB-AM-AF-10FT<br>C$12.13<br>In-Stock: 547 | [AliExpress 1005009983748816](https://www.aliexpress.com/item/1005009983748816.html)<br>3 m, option "USB 2.0 + 3m"<br>C$6.83, Choice<br>Only 10 left at this price |

Other options:

* C01: [DigiKey 2223-CDM818-08A-01FRA-2M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-2M-67/16682103), the same cable, 2 m, C$29.07, In-Stock: 85
* C02: [DigiKey 2223-CDM817-08A-01MRA-1M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM817-08A-01MRA-1M-67/16682039), the same cable, 1 m, C$23.90, In-Stock: 7
* C03: [innoMaker U20CAM-720P](https://www.inno-maker.com/product/u20cam-720p/), 32 x 32 mm board, manual focus, US$13.99, Add to cart active, no stock text

Notes:

* C01: Wire by pin number, not by color. In the Same Sky cable red is GND and gray is +24 V. On a UR CB3 this cable brings only power. Its manual shows no RS485 at the tool port, so the data needs its own wire and an RS485 adapter. The AliExpress photo caption calls the female cable "Male". Ask the seller first and check every wire with a meter.
* C02: On this port RS485 plus and minus are swapped (pins 1 and 2). Use the swap jumper on the board, and check with a meter before the first use.
* C03: A USB-A cable is included, length not stated. The focus distance is not published. Check the picture at 120 to 200 mm before you print the final mount.

## Filament

The mass of each printed part comes later, so filament is a price per kg here. Whole spools are not in the totals.

| ID | Material | Per kg | Per 100 g | First choice | Second choice |
|---|---|---|---|---|---|
| K01 | **PET-CF, 1.75 mm**<br>structural parts | C$65.00 | C$6.50 | [NorthPrint3D 3473212608](https://northprint3d.ca/product/pet-cf-1-75mm-filament-1kg/)<br>PET CF<br>C$65.00 for a 1 kg spool<br>In stock | none |
| K02 | **ASA-GF, 1.75 mm, black**<br>cheaper choice for structural parts | C$32.00 | C$3.20 | [NorthPrint3D 8337877325](https://northprint3d.ca/product/asa-gf-black-1-75mm-filament-1kg/)<br>ASA GF Black<br>C$32.00 for a 1 kg spool<br>In stock | none |
| K03 | **PEBA 90A, 1.75 mm**<br>soft fingers and pads | C$76.50 | C$7.65 | [SainSmart 101-90-840P-BK](https://www.sainsmart.com/products/peba-filament)<br>black, sale price, list price C$85.00<br>C$76.50 for a 1 kg spool<br>Black / Canada available | none |
| K04 | **TPU, 1.75 mm, black**<br>cheaper choice for soft parts | C$48.09 | C$4.81 | [DigiKey 4095-CR-TPUBLACK1KG-ND](https://www.digikey.ca/en/products/detail/creality-3d/CR-TPU-BLACK-1KG/25021675)<br>Creality CR-TPU, hardness not stated<br>C$48.09 for a 1 kg spool<br>In-Stock: 4 | [AliExpress 1005003408692506](https://www.aliexpress.com/item/1005003408692506.html)<br>eSUN TPU 95A, option "Black"<br>C$63.68 for a 1 kg spool + C$14.34 delivery<br>564 available |

* One spool each of PET-CF and PEBA costs C$141.50. One spool each of ASA-GF and TPU costs C$80.09.
* NorthPrint3D and SainSmart show delivery only at checkout.
* K03: the page opens on orange. Pick "Black" and "Canada". K04: the eSUN page opens on red.

## Tools

| ID | Part | Qty | First choice | Second choice |
|---|---|---|---|---|
| T01 | **Crimp tool for JST XH contacts**<br>only if you crimp loose contacts instead of buying B19 | 1 | [AliExpress 1005007170435703](https://www.aliexpress.com/item/1005007170435703.html)<br>28 to 18 AWG, lists XH 2.54, option "SN-2549S"<br>C$22.58, free delivery<br>Only 9 left | none |
| T02 | **Heat-set tip for M3 inserts**<br>for a soldering iron that takes 1/4 in tips | 1 | [McMaster-Carr 92160A315](https://www.mcmaster.com/92160A315/)<br>4-40, M2.5 and M3<br>US$10.81<br>In stock | none |
| T03 | **Heat-set tip for M5 inserts**<br>for a soldering iron that takes 1/4 in tips | 1 | [McMaster-Carr 92160A327](https://www.mcmaster.com/92160A327/)<br>10-24, 10-32, M5 and M6<br>US$10.81<br>In stock | none |

Other options:

* T01: [DigiKey 455-1136-ND](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/WC-110/527372), JST WC-110, the maker tool, C$857.07, In-Stock: 159

## What is left over

Whole packs leave spare parts. "2 more" means that the spares are enough for two more grippers.

| ID | Part | Needed | Buy everything | Mostly AliExpress |
|---|---|---|---|---|
| D01 | Ball bearing 625-2Z | 16 | 16 bought, none left | 20 bought, 4 left |
| F01 | M5 x 45 socket head screw | 10 | 25 bought, 15 left, 1 more | 20 bought, 10 left, 1 more |
| F02 | M5 nylon-insert locknut | 10 | 100 bought, 90 left, 9 more | 25 bought, 15 left, 1 more |
| F03 | M5 x 16 socket head screw | 6 | 25 bought, 19 left, 3 more | 10 bought, 4 left |
| F04 | M5 heat-set insert, brass | 6 | 25 bought, 19 left, 3 more | 20 bought, 14 left, 2 more |
| F05 | M5 washer | 4 | 100 bought, 96 left, 24 more | 100 bought, 96 left, 24 more |
| F06 | M3 x 8 socket head screw | 26 | 100 bought, 74 left, 2 more | 40 bought, 14 left |
| F07 | M3 heat-set insert, brass | 16 | 50 bought, 34 left, 2 more | 50 bought, 34 left, 2 more |
| F08 | M6 x 12 low head screw | 4 | 50 bought, 46 left, 11 more | 10 bought, 6 left, 1 more |
| F09 | Dowel pin 6 x 12 mm | 1 | 1 bought, none left | 5 bought, 4 left, 4 more |
| F10 | M2 x 6 thread-forming screw | 12 | 25 bought, 13 left, 1 more | 200 bought, 188 left, 15 more |
| E03 | Header strips for the XIAO | 2 | 5 bought, 3 left, 1 more | 5 bought, 3 left, 1 more |
| E04 | DRV8825 stepper driver board | 1 | 2 bought, 1 left, 1 more | 1 bought, none left |
| B02 | RS485 chip, DIP-8, 3.3 V | 1 | 1 bought, none left | 10 bought, 9 left, 9 more |
| B10 | Resistor 10 k | 7 | 10 bought, 3 left | 10 bought, 3 left |
| B17 | JST XH board header, 4 pins | 3 | 3 bought, none left | 10 bought, 7 left, 2 more |
| B21 | Jumper cap | 5 | 10 bought, 5 left, 1 more | 10 bought, 5 left, 1 more |
| P01 | Circuit board, 70 x 50 x 1.6 mm | 1 | 5 bought, 4 left, 4 more | 5 bought, 4 left, 4 more |

Also left over: most of the grease, about 0.7 m of the encoder ribbon, and about 22 mm of the lead screw.

## Compared with bought grippers

Prices seen on shop pages on 25 December 2026, without tax and delivery.

| Gripper | Stroke | Force | Price seen | In C$ | Delivery seen |
|---|---|---|---|---|---|
| **This design** | 140 mm | about 35 N (calculated) | C$304.37 for parts | C$304.37 | not built yet |
| Common 140 mm adaptive two-finger gripper | 140 mm | 10 to 125 N | US$5,995.00 | C$8,596.23 | backorder |
| OnRobot RG6 | 160 mm | 25 to 120 N | C$9,895.60 | C$9,895.60 | ships in 18 days |
| [DH-Robotics AG-105-145](https://ca.robotshop.com/products/dh-robotics-ag-105-145-w-s-linkage-type-adaptive-robot-gripper) | 145 mm | not stated on the shop page | C$4,600.00 | C$4,600.00 | special order, 2 to 6 weeks |
| [DH-Robotics AG-160-95](https://ca.robotshop.com/products/dh-robotics-dh-robotics-ag-160-95-w-s-linkage-type-adaptive-electric-robot-gripper) | 95 mm | 45 to 160 N | C$4,395.00 | C$4,395.00 | special order, 2 to 6 weeks |
| [UFACTORY Gripper G2](https://www.shop.ufactory.cc/products/gripper-g2) | 84 mm | 10 to 50 N | US$1,999.00 | C$2,866.37 | 2 to 4 weeks |
| [Inspire EG2-4C2](https://www.knoxlabs.com/products/inspire-robots-eg2-4c2-electric-gripper) | 70 mm | 0 to 20 N | US$901.95 | C$1,293.31 | ships in 15 to 30 days |
| [DH-Robotics PGEA-50-26](https://ca.robotshop.com/products/dh-robotics-pgea-50-26-slim-type-electric-parallel-gripper) | 26 mm | 15 to 50 N | C$970.00 | C$970.00 | special order, 2 to 6 weeks |

* The cheapest bought gripper seen with at least 140 mm of stroke costs C$4,600.00. The parts for this design cost about 1/15 of that.
* This is not a like for like comparison. Our number has no labour, filament, assembly, testing or warranty in it, and our force is a calculated value.
* The other grippers are not affiliated with this project. The shop pages for the first two are not linked here.

## Do not buy

| Item | Why |
|---|---|
| [AliExpress lead screw "8mm Lead 2mm Pitch"](https://www.aliexpress.com/item/1005010726899970.html) | This is Tr8x8 with four starts. It looks the same but back-drives, so the grip is lost when the motor is off. |
| [McMaster 91290A197, M5 x 45](https://www.mcmaster.com/91290A197/) | Threaded up to the head. The bearings need a plain shank. |
| [E-Z LOK TH-M30-SV and TH-M50-SV inserts at DigiKey](https://www.digikey.ca/en/products/detail/e-z-lok/TH-M30-SV/22193504) | In stock, but too big for the 4.0 and 6.4 mm holes. |
| [Watterott 201835 heat sink at DigiKey](https://www.digikey.ca/en/products/detail/watterott-electronic-gmbh/201835/10071146) | 13 mm tall. Only about 6 mm is free above the driver chip (calculated). |
| [AliExpress lead screw collars, 5 pcs](https://www.aliexpress.com/item/1005007367640822.html) | 14 x 7 mm. The design needs 16 x 8 mm. |
| [Seeed Grove AS5600 at DigiKey](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/101020692/10451869) | The 40 x 20 mm board does not fit the palm cover. Only 4 in stock. |
| [AliExpress screw kit, M3 to M5, 1266 pcs](https://www.aliexpress.com/item/1005007273134914.html) | C$55.44, and only M3 x 8, M5 x 16 and the washers are useful. Its longest M5 screw is 25 mm and its nuts are plain. |

## How the prices were read

* All 142 product links in these files opened on 25 December 2026. The prices and stock texts are from the last reading that day. They change, so check again before you order.
* DigiKey.ca showed US dollars early in the day and Canadian dollars later. The C$ prices are 5 to 12 % above the US$ prices at the bank rate. In US dollars the DigiKey part of "Buy everything" was US$105.99, or C$151.98. `bom.json` keeps both prices.
* DigiKey delivery is free from C$100, else C$15. Items from its marketplace ship separately and do not count.
* The JLCPCB price is an offer for 5 boards. The list price is US$4.00.
