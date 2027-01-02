<!-- made by make_bom.py, do not edit -->
# Parts for the board

Everything for one controller board. All three hands use the same one, and it is already counted in each of their lists. **CAD and design complete, initial prototyping underway.**

[OLGA Link](OLGA_LINK.md) · [OLGA Rail](OLGA_RAIL.md) · [OLGA Iris](OLGA_IRIS.md) · [Tools](TOOLS.md) · [Details](details.md)

| Part | You need | You pay (C$) | Buy here | Or here |
|---|---|---|---|---|
| **Board and modules** |  |  |  |  |
| Bare board, made from our files (pack of 5)<br>*[How to order it](../electrical/olga_board/jlcpcb/ORDER.md)* | 1 | 2.87 | [JLCPCB](https://cart.jlcpcb.com/quote) | - |
| XIAO ESP32-S3, no header soldered | 1 | 10.74 | [DigiKey](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991114/19285530) | [AliExpress](https://www.aliexpress.com/item/1005006987905528.html) |
| U3: 24 V to 5 V converter TSR 1-2450, 1 A | 1 | 9.00 | [DigiKey](https://www.digikey.ca/en/products/detail/traco-power/TSR-1-2450/9383780) | - |
| U2: CAN chip MCP2562-E/P | 1 | 1.88 | [DigiKey](https://www.digikey.ca/en/products/detail/microchip-technology/MCP2562-E-P/4079966) | - |
| U4: RS485 chip, 3.3 V | 1 | 12.75 | [DigiKey](https://www.digikey.ca/en/products/detail/texas-instruments/SN75HVD12P/522599) | [AliExpress](https://www.aliexpress.com/item/33025227461.html) |
| **Brake, fuses and protection** |  |  |  |  |
| Q1: MOSFET FQP27P06, the brake | 1 | 5.82 | [DigiKey](https://www.digikey.ca/en/products/detail/onsemi/FQP27P06/965349) | [DigiKey](https://www.digikey.ca/en/products/detail/infineon-technologies/IRF9Z34NPBF/811960) |
| R11: resistor 1 ohm 1 W, wirewound | 2 | 0.54 | [DigiKey](https://www.digikey.ca/en/products/detail/yageo/KNP1WSJT-52-1R/9119596) | - |
| Z1: zener diode 15 V 0.5 W | 1 | 0.24 | [DigiKey](https://www.digikey.ca/en/products/detail/onsemi/1N5245B/977604) | [AliExpress](https://www.aliexpress.com/item/1005010146208787.html) |
| F1: resettable fuse, 30 V, 1.35 A | 1 | 0.77 | [DigiKey](https://www.digikey.ca/en/products/detail/littelfuse-inc/RUEF135/5016005) | [AliExpress](https://www.aliexpress.com/item/1005005519954869.html) |
| Thermal fuse 115 °C, one-time, for the robot lead (pack of 5) | 1 | 0.96 | [LCSC](https://www.lcsc.com/product-detail/C3032538.html) | [DigiKey](https://www.digikey.ca/en/products/detail/cantherm/SDF-DF119S/1014761) |
| D1: Schottky diode 60 V 2 A | 1 | 1.13 | [DigiKey](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198) | [AliExpress](https://www.aliexpress.com/item/4000208639579.html) |
| D2: spike clamp P6KE30A | 1 | 0.95 | [DigiKey](https://www.digikey.ca/en/products/detail/littelfuse-inc/P6KE30A/285938) | [AliExpress](https://www.aliexpress.com/item/1005013117719269.html) |
| D3: Schottky diode 40 V 1 A | 1 | 0.46 | [DigiKey](https://www.digikey.ca/en/products/detail/taiwan-semiconductor-corporation/1N5819/7357079) | [AliExpress](https://www.aliexpress.com/item/1005001552094086.html) |
| C1: capacitor 100 uF 50 V, low ESR | 1 | 1.02 | [DigiKey](https://www.digikey.ca/en/products/detail/panasonic-electronic-components/EEU-FR1H101/2433588) | [AliExpress](https://www.aliexpress.com/item/1005007141053586.html) |
| **Resistors, capacitors, button and light** |  |  |  |  |
| R1, R4, R5: resistor 4.7 k, 1/4 W | 3 | 0.43 | [DigiKey](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428) | [AliExpress](https://www.aliexpress.com/item/1005006179281226.html) |
| R2: resistor 470 ohm, 1/4 W | 1 | 0.14 | [DigiKey](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT470R/1741440) | [AliExpress](https://www.aliexpress.com/item/1005006179281226.html) |
| R6: resistor 1 k, 1/4 W | 1 | 0.14 | [DigiKey](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT1K00/1741314) | [AliExpress](https://www.aliexpress.com/item/1005006179281226.html) |
| R3, R9, R10: resistor 10 k, 1/8 W, small | 3 | 0.43 | [DigiKey](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT10K0/1741566) | [AliExpress](https://www.aliexpress.com/item/1005007329030962.html) |
| R7, R8: resistor 120 ohm, 1/8 W, small | 2 | 0.29 | [DigiKey](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT120R/1741576) | [AliExpress](https://www.aliexpress.com/item/1005007329030962.html) |
| C2, C3: ceramic capacitor 100 nF 50 V | 2 | 0.77 | [DigiKey](https://www.digikey.ca/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506) | [AliExpress](https://www.aliexpress.com/item/32973259342.html) |
| SW1: push button, 6 x 6 mm | 1 | 0.50 | [DigiKey](https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150) | [AliExpress](https://www.aliexpress.com/item/4001166999847.html) |
| LED1: red LED 3 mm | 1 | 0.80 | [DigiKey](https://www.digikey.ca/en/products/detail/vishay-semiconductor-opto-division/TLLR4400/4074716) | [AliExpress](https://www.aliexpress.com/item/1005005708510866.html) |
| **Sockets, plugs and wire** |  |  |  |  |
| U1: low socket strip 1 x 7<br>*Low type only, 8.5 mm sockets do not fit* | 2 | 2.78 | [DigiKey](https://www.digikey.ca/en/products/detail/samtec-inc/SLW-107-01-T-S/1104829) | - |
| Socket for U2 and U4, DIP-8 | 2 | 0.77 | [DigiKey](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/1-2199298-2/5022039) | [AliExpress](https://www.aliexpress.com/item/32917069084.html) |
| Pin strip 1 x 40, 2.54 mm | 1 | 0.70 | [DigiKey](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PREC040SAAN-RC/2774814) | [AliExpress](https://www.aliexpress.com/item/4000988113226.html) |
| Jumper, 2.54 mm (pack of 10) | 4 | 0.42 | [DigiKey](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/QPC02SXGN-RC/2618262) | [AliExpress](https://www.aliexpress.com/item/1005008466085991.html) |
| J1: JST XH header, 4 pins, upright | 1 | 0.24 | [DigiKey](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B4B-XH-A/1651047) | [AliExpress](https://www.aliexpress.com/item/1005009087160808.html) |
| J2: JST XH header, 6 pins, upright | 1 | 0.33 | [DigiKey](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B6B-XH-A/1000381) | - |
| JST XH plug housing, 4 pins | 1 | 0.14 | [DigiKey](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-4/683353) | [AliExpress](https://www.aliexpress.com/item/1005009087160808.html) |
| JST XH plug housing, 6 pins | 1 | 0.14 | [DigiKey](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-6/1651016) | - |
| JST XH lead, contact on both ends, 22 AWG, 305 mm | 6 | 7.74 | [DigiKey](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/ASXHSXH22K305/6684932) | - |
| Hook-up wire, solid, 22 AWG, 7.6 m | 1 | 4.23 | [DigiKey](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/290/6226989) | [AliExpress](https://www.aliexpress.com/item/1005011883927788.html) |
| Heat shrink tube, small sizes (pack of 127) | 1 | 4.19 | [AliExpress](https://www.aliexpress.com/item/1005008146302901.html) | - |
| **Delivery** |  |  |  |  |
| From JLCPCB |  | 2.15 | - | - |
| **Total** |  | **76.46** |  |  |

Tax comes on top. You solder on [perfboard](../electrical/olga_board/BUILD_PERFBOARD.md)? Then buy [this one](https://www.digikey.ca/en/products/detail/adafruit-industries-llc/4786/13617527) and not the bare board. Prices were read on 25 December 2026.
