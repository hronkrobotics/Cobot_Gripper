# Tolerances of the bought parts

> **Status: calculated.** Nothing is built and nothing is measured. Every limit below was read on the page or drawing that is linked, unless the line says "our estimate" or "page not opened".

**What the limits mean.** Standards and data sheets give limits for ALL good parts. For the calculation we read them as a normal curve with the limits at 3 standard deviations. That is our choice, no maker states it. Play (bearings, blocks, gears) counts as uniform between its limits. "Not stated" means: the maker promises nothing.

**No-name parts.** The rails, the 688 and 695 bearings and the DIN 988 shims come from sellers who state no class. For them the limits below are what a normal class would give, not a promise. So measure them when they arrive.

## The limits


### Rails

| What | Valid for | Limits | Source |
|---|---|---|---|
| MGN9 height H (rail plus block) | class C / H / P | ±0.04 / ±0.02 / ±0.01 mm | [HIWIN catalogue 2023](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| Two blocks on one rail, difference in H | class C / H / P | 0.03 / 0.015 / 0.007 mm at most | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| MGN9 side size N | class C / H / P | ±0.04 / ±0.025 / ±0.015 mm; difference 0.03 / 0.02 / 0.01 | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| Running parallelism | rail 125 to 200 long, class C / H / P | 0.015 / 0.009 / 0.004 mm | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| Play or preload | ZF / Z0 / Z1 | play 0.004 to 0.010 / 0 to 0.003 mm / light preload 0 to 0.02 C | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| Seat flatness needed, MGN9 | over 200 mm, ZF and Z0 | 0.035 mm; half of it with Z1 or with more than one rail on one face | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| Two rails side by side under ONE plate, MGN9 | ZF and Z0 / Z1 | parallel within 0.004 / 0.003 mm; height within 0.014 / 0.0024 mm at 200 apart (0.7 and 0.12 x 10⁻⁴ x distance) | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| The same for MGN12 | ZF and Z0 / Z1 | parallel 0.009 / 0.005 mm; height 0.020 / 0.0048 mm at 200 apart | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| First hole to the end of the rail | MGN9 | +0.5/-1 mm | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) |
| Cheap rail that states a class | HoneyBadger MGN9H, class H | height within 0.02 mm, parallel within 0.016 mm per m | [seller page](https://supplies3d.shop/products/honeybadger-mgn9h-stainless-steel-rails) |

### Gears

| What | Valid for | Limits | Source |
|---|---|---|---|
| Rack and pinion, hardened (ours) | JLCMC CALB, CCLD | JIS B 1702-1 class 9 (unhardened class 8), bore H7 = 0/+0.018 mm at 12 | [JLCMC data sheets](https://jlcmc.com/api/overseasFaPlatform/product/downloadPDF?serialCode=CCLD&productCode=&modelNumber=) |
| Pinion class 8, 20 to 50 across, module 1 | table | one pitch 0.014, all pitches 0.041, runout 0.032 mm | [MISUMI](https://sg.misumi-ec.com/tech-info/categories/technical_data/td01/a0080.html) |
| Pinion class 9, the same size | times 1.41 from class 8 | one pitch 0.020, all pitches 0.058, runout 0.045 mm | [calculated from the line above](https://sg.misumi-ec.com/tech-info/categories/technical_data/td01/a0080.html) |
| Rack pitch, up to 1000 long, module up to 1 | KHK grade 4 / 5 (about DIN 8 / 9) | one pitch 0.028 / 0.039, all pitches 0.079 / 0.110 mm | [KHK rack catalogue 2025, page 219](https://khkgears.us/media/yzroimcg/catalog-2025-racks.pdf) |
| Rack height and width before hardening | KHK grade 3 to 5: 9 to 10 / 11 to 18 mm | 0/-0.27 / 0/-0.33 mm | [KHK, page 220](https://khkgears.us/media/yzroimcg/catalog-2025-racks.pdf) |
| Rack not straight | KHK grade 4 and 5, 500 long | 0.2 mm | [KHK, page 220](https://khkgears.us/media/yzroimcg/catalog-2025-racks.pdf) |
| Play of rack and pinion along the pitch line, module 1 | KHK grade 3 / 4 / 5 stainless | 0.04 to 0.19 / 0.04 to 0.21 / 0.04 to 0.23 mm | [KHK, page 220](https://khkgears.us/media/yzroimcg/catalog-2025-racks.pdf) |

### Bearings

| What | Valid for | Limits | Source |
|---|---|---|---|
| 688, 695 bore | class 0 (normal), 2.5 to 10 mm | 0/-0.008 mm | [JTEKT table 7-3 (ISO 492)](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/7-1000.html) |
| 688, 695 outside | class 0, 6 to 18 mm | 0/-0.008 mm | [JTEKT](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/7-1000.html) |
| 688, 695 width | class 0 | 0/-0.120 mm | [JTEKT](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/7-1000.html) |
| 688, 695 runout | class 0, inner / outer ring | 0.010 / 0.015 mm | [JTEKT](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/7-1000.html) |
| Play across the axis | bore 2.5 to 10: CN / C3 | 0.002 to 0.013 / 0.008 to 0.023 mm | [JTEKT table 10-2 (ISO 5753-1)](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/10-2000.html) |
| Play along the axis, 695 | CN / C3 | 0.025 to 0.063 / 0.050 to 0.083 mm | **our estimate**: calculated from the play across, balls 2.0 mm, groove radius 0.52 of the ball |

### Pins

| What | Valid for | Limits | Source |
|---|---|---|---|
| JLCMC pins g6 | 3 / 5 / 8 mm | -0.002/-0.008, -0.004/-0.012, -0.005/-0.014 mm | [JLCMC data sheet](https://jlcmc.com/api/overseasFaPlatform/product/downloadPDF?serialCode=BACA&productCode=&modelNumber=) |
| JLCMC pins, length | normal order | **not stated**. Option LD: ±0.03 mm | [JLCMC data sheet](https://jlcmc.com/api/overseasFaPlatform/product/downloadPDF?serialCode=BACA&productCode=&modelNumber=) |
| Dowel 3 x 12 / 6 x 12, across | m6 | +0.002/+0.008 / +0.006/+0.015 mm | [McMaster](https://www.mcmaster.com/91595A112/) |
| Dowel pins ISO 8734, length | 12, 16, 24 long | ±0.5 mm | [fasteners.eu](https://www.fasteners.eu/standards/ISO/8734/) |

### Screws

| What | Valid for | Limits | Source |
|---|---|---|---|
| Length | 6 / 8 and 10 / 12 and 16 / 20 / 40 and 50 mm | ±0.24 / ±0.29 / ±0.35 / ±0.42 / ±0.5 mm | [fasteners.eu, ISO 4762 and ISO 10642](https://www.fasteners.eu/standards/ISO/10642/) |
| Countersunk head across | M3 / M4 | 5.70 to 6.00 / 7.64 to 8.00 mm | [fasteners.eu](https://www.fasteners.eu/standards/ISO/10642/) |
| Cap head ISO 4762 | M3 / M5 | across 5.32 to 5.50 / 8.28 to 8.50; high 2.86 to 3.00 / 4.82 to 5.00 mm | [fasteners.eu](https://www.fasteners.eu/standards/ISO/4762/) |
| Low cap head DIN 7984 M6 x 10 | - | across 9.78 to 10; high 3.82 to 4.00; long 9.71 to 10.29 mm | [fasteners.eu](https://www.fasteners.eu/standards/DIN/7984/) |
| Washers ISO 7089, thickness | M3 / M5 | 0.45 to 0.55 / 0.9 to 1.1 mm | [fasteners.eu](https://www.fasteners.eu/standards/ISO/7089/) |
| Clearance holes, normal fit | M2.5 / M3 / M4 / M5 / M6 | 2.9 / 3.4 / 4.5 / 5.5 / 6.6 mm, tolerance +0.14 to +0.22 | [AmesWeb](https://amesweb.info/Screws/Metric-Clearance-Hole-Chart.aspx) |

### Shims

| What | Valid for | Limits | Source |
|---|---|---|---|
| DIN 988, thickness | 0.1 / 0.2 / 0.5 / 1.0 | 0.07 to 0.10 / 0.16 to 0.20 / 0.45 to 0.50 / 0.95 to 1.00 mm | [Westfield table](https://www.westfieldfasteners.co.uk/Standards/Washer-ShimDIN988-M.html) |
| DIN 988, thickness, other shop | 0.1 / 0.5 | ±0.02 / ±0.04 mm | [Bossard, search text only, page not opened](https://www.nederland.bossard.com/en/fasteners-without-thread/lock-washers-and-circlips/shim-rings-and-supporting-rings/988000a20050030) |
| DIN 988, across | 3 x 6 / 5 / 7 | bore 3.02 to 3.12, 5.03 to 5.15; outside 5.85 to 5.97 mm | [Westfield table](https://www.westfieldfasteners.co.uk/Standards/Washer-ShimDIN988-M.html) |

### Sleeve

| What | Valid for | Limits | Source |
|---|---|---|---|
| Würth 970080471, all sizes | 8 long, 7 across flats | ±0.2 mm (ISO 2768-1 m, title block) | [Würth data sheet](https://www.we-online.com/en/components/products/datasheet/970080471.pdf) |

### Springs

| What | Valid for | Limits | Source |
|---|---|---|---|
| Compression spring, outside | mean 16 to 25, ratio 8 to 14, grade 2 | ±0.45 mm | [Gutekunst, DIN EN 15800](https://blog.federnshop.com/en/tolerances-compression-springs/) |
| Compression spring, outside | 0.851 to 1.125 inch | ±0.51 mm | [CompressionSpring.com stock springs; Lee Spring paper says the same](https://CompressionSpring.com/standard-dimension-tolerances-for-stock-springs.html) |
| Compression spring, free length | 2 to 4 inch | ±2.54 mm | [CompressionSpring.com](https://CompressionSpring.com/standard-dimension-tolerances-for-stock-springs.html) |
| Spring rate and load | stock springs | ±10 % | [CompressionSpring.com](https://CompressionSpring.com/standard-dimension-tolerances-for-stock-springs.html) |
| Extension spring, outside | up to 0.500 inch | ±0.20 mm; a Lee series ±0.25 | [CompressionSpring.com, Lee Spring](https://CompressionSpring.com/standard-dimension-tolerances-for-stock-springs.html) |
| Compression spring, leaning | grade 2 | 0.05 x free length (2.9 degrees) | [Gutekunst, DIN EN 15800](https://blog.federnshop.com/en/tolerances-compression-springs/) |

### Rubber

| What | Valid for | Limits | Source |
|---|---|---|---|
| Neoprene strip 1376N13 | 1.59 thick | ±0.41 mm, hardness 60A ±5 | [McMaster; the RMA table says the same](https://www.mcmaster.com/1376N13-1376N134/) |
| Cut rubber sheet | 0 to 50 mm | ±0.25 mm, strips ±0.5 wide | [Martins Rubber (does not fit our strip, McMaster is looser)](https://www.martins-rubber.co.uk/wp-content/uploads/2021/08/standard-tolerance-guide-sheet.pdf) |

### Glue

| What | Valid for | Limits | Source |
|---|---|---|---|
| Loctite 638 | gap | up to 0.25 mm | [Henkel data sheet](https://datasheets.tdx.henkel.com/LOCTITE-638-en_GL.pdf) |

### Inserts

| What | Valid for | Limits | Source |
|---|---|---|---|
| M3 94459A130, M5 94459A775 | hole | 4.0 / 6.4 mm at most; no tolerance on the insert | [McMaster](https://www.mcmaster.com/94459A130/) |
| Place and tilt after melting in | M3 and M5, by hand | ±0.15 mm, 1.5 degrees | **our estimate**, see [source](https://www.cnckitchen.com/blog/tipps-amp-tricks-fr-gewindeeinstze-im-3d-druck-3awey). Guides say "square" but give no figure |

### Motor

| What | Valid for | Limits | Source |
|---|---|---|---|
| AK45-10 V3.0 gearbox play | at the output | 18 arcmin (0.063 mm at 12 mm radius) | [CubeMars product page](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) |
| Drawing sizes | length 45.2 / 53 across | ±0.3 / ±0.15 mm | [CubeMars drawing](https://www.cubemars.com/data/cms/202612/ak45-10-v3-0-kv75-2d-drawing.pdf) |
| Sizes without tolerance: hole depth 5 and 6 / circles 27 and 47.5 | GB/T 1804-m = ISO 2768-m | ±0.1 / ±0.2 and ±0.3 mm | [CubeMars drawing, ISO table](https://qualityforum.zeiss.com/migration/images/137_8bb2b6eeb6a9e6554d254c216a890c89.pdf) |
| Recess 15.0 | not on the drawing | ±0.2 mm if the general class is used | **our estimate**, see [source](https://qualityforum.zeiss.com/migration/images/137_8bb2b6eeb6a9e6554d254c216a890c89.pdf) from ISO 2768-m |
| Runout of the output | GB/T 1184-K | 0.2 mm at most, real value unknown | [CubeMars drawing, ISO table](https://qualityforum.zeiss.com/migration/images/137_8bb2b6eeb6a9e6554d254c216a890c89.pdf) |

### Robot

| What | Valid for | Limits | Source |
|---|---|---|---|
| UR5e flange | ISO 9409-1-50-4-M6 | pin 6 H7 x 6.2 ±0.2 deep, recess 31.5 H7, circle 50 ±0.1, outside 63 h8, M6 x 8 deep | [UR5e manual, page 101](https://www.universal-robots.com/manuals/EN/PDF/SW5_22/user-manual-UR5e-PDF_online/710-965-00_UR5e_User_Manual_en_Global.pdf) |
| CR3 flange | - | pin 6 +0.02/0 x 6 deep at 25 ±0.01, recess 31.5 H7 x 7, outside 63 h7, M6 x 8 deep | Dobot CR3 hardware manual V1.3, page 11 (our copy) |

### Board

| What | Valid for | Limits | Source |
|---|---|---|---|
| JLCPCB outline / thickness | 70 x 50 x 1.6 | ±0.2 (precision ±0.1) / ±10 % = 1.44 to 1.76 mm | [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) |
| JLCPCB hole size / place | plated | +0.13/-0.08 / ±0.075 mm | [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) |
| USB-C socket of the XIAO after soldering | - | ±0.2 mm | **our estimate**, Seeed gives no figure |

## Where sources disagree

| What | Figures | We use |
|---|---|---|
| Outside of the big spring | ±0.45 (DIN EN 15800 grade 2), ±0.51 (stock springs in the USA) | ±0.51. It is an inch stock spring. McMaster itself states no tolerance |
| DIN 988 thickness 0.1 | 0.07 to 0.10 (Westfield), ±0.02 (Bossard) | 0.07 to 0.12, because our seller states nothing |
| Gear class 8 | The MISUMI page is for the old grade 4, which it calls equal to new class 8. The formula of ISO 1328-1 gives the same values within 0.001 | class 9 = class 8 x 1.41 |
| Length of the hardened pins | ±0.5 (ISO 8734, dowel pins), not stated (JLCMC) | ±0.5 until measured |

## Where we assumed something better than published

Row numbers are the rows of `bom/fit/link.csv` and `bom/fit/rail.csv`. The new ranges are calculated as a worst case: only the one named size changes.

| No. | Where | We assumed | Published | What it does |
|---|---|---|---|---|
| 1 | link row 41, spring beside the arm | no error on the outside 24.77 | ±0.51 | Range -0.13 to +0.60 becomes **-0.64 to +0.86**. The spring can press on the arm |
| 2 | link.md, "Measure", spring outside 25.0 or less | 25.0 | up to 25.28 | About 9 of 100 good springs would be sent back. The pack has 6, so pick two |
| 3 | link row 42, spring force | 117 N closed, 169 N at 140 open, no spread | rate ±10 %, length ±2.54 | Closed 98 to 136 N, at 140 open 146 to 194 N. Usual spread ±14 and ±18 N. Above 182 N only on paper: the spring is pressed 62.8 mm at most and may go 66.5 mm. But the motor works against it |
| 4 | link row 47, pin 8 x 24 | ±0.25 long | ±0.5 or not stated | -0.10 to +0.95 becomes -0.35 to +1.20 |
| 5 | link row 71, pin 8 x 12 | ±0.2 long | ±0.5 or not stated | -0.10 to +0.90 becomes -0.40 to +1.20 |
| 6 | link row 38, pin 5 x 36 | ±0.3 long | ±0.5 or not stated | +0.20 to +1.10 becomes 0.00 to +1.30, still fits |
| 7 | link row 26, hex sleeve length | ±0.1 | ±0.2 | -0.15 to +0.25 becomes -0.25 to +0.35: the sleeve can stand 0.25 out and the lever plate rocks |
| 8 | link row 25, hex sleeve across flats | 7.0 0/-0.15 | ±0.2 | +0.05 to +0.40 becomes -0.15 to +0.45. It may not go in |
| 9 | link/calc.py line 152, play of the bearings | 0.002 to 0.013, called "C0 to C3" | that is CN only. C3 goes to 0.023 | The parts list allows C3 for SP02, and SP01 and SP25 have no class. The high value of the play is too small |
| 10 | rail row 67, rack ±0.05 high | ±0.05 | 0/-0.33 for a rack blank (KHK), not stated by JLCMC | A low rack does not jam. It gives up to 0.24 mm more play of the teeth |
| 11 | rail row 67 and bought_motion.py line 266, teeth 0.12 thinner | 0.12 | play 0.04 to 0.21 (KHK, grade 4) | With 0.04 a jam comes 0.11 mm earlier per side |
| 12 | rail row 61, gear runs true, 0 to 0.09 | gear itself without error | runout 0.045 (class 9) | 0 to 0.11, when half of the runout counts as eccentric. The play changes by 0.03 mm in one turn |
| 13 | rail rows 53 and 56, holes in the motor 5.0 and 6.0 deep | no error | ±0.1 | -0.44 becomes -0.54, -0.49 becomes -0.59 |
| 14 | rail row 58 and link row 49, recess 15.0 | ±0.05 and none | not stated, ±0.2 by the general class | Hub -0.01 to +0.13 becomes -0.16 to +0.28. ORDER_METAL.md line 141 already says: measure the motor first. Keep that |
| 15 | rail row 18 text, first hole 4.8 to 5.2 | 4.8 to 5.2 | 4.0 to 5.5 | A good rail can fail our check. Then turn or grind it, as the row says |
| 16 | rail row 67, both blocks of one jaw equally high | ±0.05 for the block | ±0.04 and 0.03 between two blocks (class C) | Our ±0.05 is fine for the height. The 0.03 between the blocks was not in the list. Over 40 mm it tilts the jaw by 0.75 mm per m, that is 0.05 mm at the fingertip |
| 17 | link/calc.py and rail/calc.py, gearbox 10, 14, 18 arcmin | 14 as typical | 18 | 18 is the only published figure. Use 18 for every promise |

**Our values that agree or are more careful than published:** pins g6, bearing bore, outside and width (3.88 to 4.00), screw length and heads, washers, neoprene 1.2 to 2.0, extension spring 12.70 ±0.2, board outline and holes, robot flange, the first hole of the rail in row 18 itself. The play of a Z0 block in rail/calc.py line 127 (up to 0.012) is more careful than HIWIN (0.003). That is right for a rail without a class.

**The seat of the rail (rail row 21).** The table for two rails under one plate does not count for us, because each jaw rides on its own rail. The flatness does count: 0.035 over 200. Our rail is described as "heavier than standard preload", so half of it: 0.018. A print is not that flat (0.05 to 0.2, our estimate). Row 21 says so already, but its need of 0.03 is for a rail without preload.

## Changes we propose

Nothing was changed. Please copy these texts.

| No. | File and place | Old | New |
|---|---|---|---|
| A | bom/fit/link.csv row 41, range | `-0.13,+0.60` | `-0.64,+0.86` and add to the note: "The maker gives no tolerance, usual is +/-0.51. Pick the two thinnest of the six springs, 24.9 or less." |
| B | bom/fit/link.md, "Measure", Spring | `25.0 or less, 19.4 or more` and `take another one` | `24.9 or less, 19.4 or more` and `take another of the six. Usual limits are 24.26 to 25.28` |
| C | bom/fit/link.csv row 42 | `117 N closed, 169 N at 140 open, limit 182 N` | `117 +/-19 N closed, 169 +/-24 N at 140 open; the limit is the length: 35.1, we stay above 41` |
| D | bom/fit/link.csv rows 47 and 71 | `24 +/-0.25` and `12 +/-0.2` | `24 +/-0.5` and `12 +/-0.5`, ranges `-0.35,+1.20` and `-0.40,+1.20` |
| E | bom/fit/link.csv row 26 | `8.0 +/-0.1`, `no tolerance on the page`, `-0.15,+0.25` | `8.0 +/-0.2`, `Wurth drawing, ISO 2768-m`, `-0.25,+0.35` |
| F | bom/fit/link.csv row 25 | `7.0 0/-0.15 across flats`, `+0.05,+0.40` | `7.0 +/-0.2 across flats`, `-0.15,+0.45`, need: "measure the sleeves, file or widen the pocket" |
| G | mechanical/link/calc.py line 152 | `Bonded bearings with C0 to C3 clearance 0.002 to 0.013` | `Bonded bearings, CN to C3 clearance 0.002 to 0.023` and in `piv`: `.002, .007, .013` to `.002, .010, .023` |
| H | mechanical/rail/calc.py line 129 and link/calc.py `drv` | gearbox typical `14` | `18` |
| I | bom/fit/rail.csv row 21, need | `0.03, or foil` | `0.02 for a rail with preload, 0.03 without, or foil` |
| J | bom/fit/rail.csv rows 53 and 56, range | `-0.44` and `-0.49` | `-0.54` and `-0.59`, unless the 0.1 of the maker drawing is already in |
| K | bom/fit/rail.csv rows 66 and 149, the board hole rows of electronics.csv (1 to 32) | `from memory` | rows 66 and 149: `ISO 8734, fasteners.eu`; board holes: `JLCPCB capabilities page` |

**Cheaper than a new design:** order the JLCMC pins with option LD (length ±0.03 mm). Price not checked. Then rows 47 and 71 have air at every limit: +0.12 or more and +0.07 or more (calculated).

**One new check for the rack.** Lay a 1.70 mm pin in a tooth gap and measure from the back of the rack over the pin: 12.18 mm when the pitch line is exactly 11.0 from the back (calculated for 20 degrees, module 1, no thinning). Thinner teeth give less: 0.06 per tooth is 0.08 less. Compare both racks. This one figure replaces the unknown height and the unknown tooth thickness.

## Still open

- JLCMC gives no height tolerance, no hole distance tolerance and no tooth thickness for the rack, and no pin length tolerance. Ask, or measure.
- The hole pattern of the MGN9C block (15 x 10) has no published tolerance. Our ±0.1 for the jaw is an estimate.
- No study was found that measures how far and how much a heat-set insert moves or tilts. Measure eight of them in the test print.
- The recess of the motor and the runout of its output are not published. Measure both.
- ISO 9409-1, ISO 492, ISO 5753-1, DIN EN 15800 and ISO 8734 were read in maker and shop tables, not in the standards.
- No tolerance was found for the M8 port and for the USB-C socket on the XIAO. The JST data sheet has a tolerance for the hole pitch, but the text could not be read.
- We found no published tolerance for the outside of the inserts, for the glue tape or for rail clones without a class.
