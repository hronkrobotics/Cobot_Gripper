# What a printer, a mill, a laser and a rail can hold

> **Status: published figures and our estimates.** OLGA is designed, not built. We have measured nothing yet. When you have printed the coupon, your own numbers are better than this page.

No part comes out exactly as drawn. This page says how far off it can be. All calculations in this folder use these values. They stand in [process.json](process.json), one row for each kind of feature. The name in the last column is the row.

**In short**

- Print the [test coupon](../print_coupon/README.md) first. Without it, holes come out about 0.2 mm too small and no bearing fits.
- A tuned print holds about +/-0.15 mm. Long prints also shrink: up to 0.5 mm on 140 mm.
- A long printed face is not flat. Check every rail seat with a steel ruler.
- Milled parts can be much better than prints (+/-0.02), but only where the drawing asks for it.

"Too small" has a minus, "too large" a plus. All values in mm. About 3 of 1000 parts can lie outside. This is how we read the limits, the makers do not say it.

## Printed in PET-CF, 0.4 nozzle, 0.2 layers

**Nobody has published how exact PET-CF comes out on an Adventurer 5M or a Bambu A1.** So all limits in this table are our estimate, made from the prints that come closest.

| Feature | As printed, no tuning | After the coupon | Closest published figure | Row |
|---|---|---|---|---|
| Upright hole, 4 to 25 | -0.36 to -0.05 | -0.15 to +0.10 | [PET-CF](https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PET-CF17_V1.0_EN.pdf): 10 gives 9.80. [Carbon nylon on a 5M Pro](https://www.mdpi.com/2673-4591/104/1/8): 16 gives 15.74 to 15.87 | `print_hole_raw`, `_tuned` |
| Upright hole, 2 to 4 | -0.42 to -0.08 | -0.20 to +0.08 | [ABS](https://utw10945.utweb.utexas.edu/sites/default/files/2017/Manuscripts/GeometricalAccuracyofHolesandCylindersManufa.pdf): small holes are about 0.05 worse | `print_hole_small_...` |
| Hole that lies on its side | -0.40 to +0.16 | the same, the coupon does not help | [Carbon nylon](https://euspen.eu/knowledge-base/ICE24274.pdf): 0.12 off on average | `print_hole_lying` |
| Any hole after a hand drill | | -0.05 to +0.15 | [Drilled metal](https://archive.nptel.ac.in/content/storage2/courses/107103012/module3/lec3.pdf) | `print_hole_drilled` |
| Outside size | -0.17 to +0.37 | +/-0.15 | Carbon nylon +0.11 to +0.37, [PLA on an X1-Carbon](https://iris.unitn.it/retrieve/aaecc8a0-0420-472b-9a40-4d43d7df5e0b/Material%20Design%20%20%20Processing%20Communications%20-%202026%20-%20Gebre%20-%20Influence%20of%20Geometry%20and%20Size%20on%20Precision%20and%20Accuracy%20in.pdf) about +/-0.12 | `print_xy_raw`, `_tuned` |
| Distance of two holes | +/-0.10 | the same | None for hole places. Taken from the sizes of the X1-Carbon | `print_pos` |
| Shrinkage of all lengths | 0 to -0.4 % | -0.30 to +0.05 % | PET-CF: 40 gives 39.94 | `print_scale_raw`, `_tuned` |
| Shrinkage, measured between two far holes and always scaled | | +/-0.10 % | Our estimate | `print_scale_measured` |
| Right angle of the printer | +/-0.12 degrees, 0.2 on 100 | the same | [Prusa](https://help.prusa3d.com/article/xyz-calibration-details_2272) corrects nothing below this | `print_skew` |
| Height up to 15 | +/-0.15 | the same | X1-Carbon: 3 gives 2.81 to 3.09 | `print_height_tuned` |
| Height 15 to 60 | -0.15 to +0.30 | the same | PET-CF: 40 gives 40.25 | `print_height_tall` |
| Flat face, 150 long | 0 to 0.50 | 0 to 0.10 after sanding and foil | [ABS bars](https://re.public.polimi.it/bitstream/11311/1048317/4/RCIM-2018%20postprint%20%281%29.pdf) of 140 bend 0.7 to 1.1 | `print_flat_150_raw`, `_tuned` |

**Layers.** A height is always a whole number of layers. With 0.2 mm layers a drawn 4.65 becomes 4.6. The calculation takes the real step first and adds the error after that.

**One error for the whole part.** Shrinkage, the angle of the printer and the first layer move all features together. They count once, not once for every hole.

**Soft parts in TPU 95A:** +/-0.30, our estimate (`tpu_all`). A [print service](https://www.shapeways.com/materials/tpu95a) promises only +/-0.5. Soft parts can be cut with a knife.

**Brass inserts:** +/-0.15 in place and 1.5 degrees of tilt, our estimate (`insert_pos`, `insert_tilt`).

## Milled and turned (JLCCNC)

| Feature | We use | Source | Row |
|---|---|---|---|
| No tolerance on the drawing | +/-0.1 up to 6, 0.2 up to 30, 0.3 up to 120, 0.5 up to 400 | [ISO 2768-m](https://www.shapeways.com/wp-content/uploads/2026/06/SW_REF_CNC_Tolerances_mK.pdf), the [default of the shop](https://jlccnc.com/help/article/cnc-machining-ordering-guidelines) | `cnc_m_6` to `cnc_m_400` |
| Tolerance on the drawing | what the drawing says, but never better than +/-0.02 | [JLCCNC](https://jlccnc.com/capabilities/cnc-machining-service) | `cnc_best` |
| Place of a hole | +/-0.05 | [Protolabs](https://www.protolabs.com/en-gb/resources/design-tips/fine-tuning-tolerances-for-cnc-machined-parts/), JLCCNC gives none | `cnc_pos` |
| Flat face | 0 to 0.1 | [Guide text](https://jlccnc.com/blog/gdt-flatness), no promise | `cnc_flat` |
| Hole with black anodizing | 0.010 to 0.025 smaller | [Guide text](https://jlccnc.com/blog/sulfuric-acid-anodizing) | `anod_black_hole` |
| Groove with the hard layer | 0.04 to 0.06 smaller | [MIL-A-8625F](https://www.ibiblio.org/apollo/Documents/assist.dla.mil/MIL_A_8625F.pdf) | `anod_hard_groove` |

## Laser cut sheet (JLC)

| Feature | We use | Source | Row |
|---|---|---|---|
| Contour, holes and their place | +/-0.1 | [JLCCNC sheet metal](https://jlccnc.com/capabilities/sheet-metal-fabrication) | `laser_size`, `laser_pos` |
| Thickness of 3.0 sheet | +/-0.15 | [EN 485-4](https://www.aalco.co.uk/datasheets/Aluminium-Alloy-EN-Standards-for-Rolled-Aluminium_51.ashx) | `sheet_3` |
| Thickness of 1.5 sheet | +/-0.11 | the same | `sheet_1_5` |
| Flat, plate of 90 | 0 to 0.45 as cut, 0.1 after pressing it flat | [Protolabs](https://protolabs.com/media/roognect/sheet-metal-tolerances-one-pager-2.pdf) | `sheet_flat_90_raw`, `_tuned` |
| Width of a countersink | +/-0.3 | [PCBWay](https://www.pcbway.com/rapid-prototyping/Sheet-metal/countersink-counterbore.html) | `csk_width` |

## Bought parts

Our rails and bearings come from sellers who state no class. We count them as the normal class. Measure them when they arrive.

| Part | We use | Source | Row |
|---|---|---|---|
| Rail MGN9, height | +/-0.04, two blocks differ by up to 0.03 | [HIWIN](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) | `rail_height`, `rail_block_pair` |
| Rail MGN9, play | 0 to 0.010 | HIWIN | `rail_play` |
| Seat that this rail wants | flat within 0.035 over 200, half of it with preload | HIWIN | a need, no row |
| Bearings, bore and outside | 0 to -0.008 | [JTEKT](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/7-1000.html) | `bearing_bore`, `bearing_od` |
| Bearings, width | 0 to -0.12 | JTEKT | `bearing_width` |
| Bearings, play | 0.002 to 0.023 | [JTEKT](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/10-2000.html) | `bearing_play` |
| Rack, height | 0 to -0.33 | [KHK](https://khkgears.us/media/yzroimcg/catalog-2025-racks.pdf), our maker states nothing | `rack_height` |
| Rack and gear, play | 0.04 to 0.21 | KHK | `gear_play` |
| Big spring | outside +/-0.51, length +/-2.54, force +/-10 % | [Stock springs](https://compressionspring.com/standard-dimension-tolerances-for-stock-springs.html) | `spring_od`, `spring_length`, `spring_rate` |
| Pins, length | +/-0.5, or +/-0.03 with option LD | [ISO 8734](https://www.fasteners.eu/standards/ISO/8734/), JLCMC | `pin_length_raw`, `pin_length_ld` |
| Motor gearbox, play | 18 arcmin | [CubeMars](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) | `motor_backlash` |

Screws, washers, shims, dowel pins, the board and the robot flange are in [process.json](process.json) too.

## Two examples, calculated

**Bearing 688 in its seat of 16.10.** The glue needs a gap of 0.02 to 0.15.

| Print | Usual gap | Result |
|---|---|---|
| Not tuned | -0.23 to +0.03 | Does not fit, 99 of 100 seats are wrong |
| After the coupon | -0.03 to +0.18 | About 18 of 100 seats are outside the need. Try every seat with a dry bearing |

**Outer rail screws, 140 apart.**

| Print | Usual error of the distance |
|---|---|
| Not scaled | -0.50 to +0.02 |
| Checked as our pages ask today | -0.41 to +0.07 |
| Measured between two holes and always scaled | +/-0.17 |

## What we could not confirm

- No published spread for PET-CF on our printers, and no flatness of a long PET-CF part. Print a shell and measure it.
- No published figure for the place of a printed hole on a desktop printer.
- The pages for the dowel pins and the neoprene strip (McMaster) and the slope of a laser cut did not show their number the second time. Those four rows are marked "not confirmed".
- The recess and the run-out of the motor. Measure your motor before you order the Cam Disc and the Hub.

Every source with its details: [printed parts](sources_print.md), [metal parts](sources_metal.md), [bought parts](sources_bought.md). How the errors are added up: [README.md](README.md#how-the-calculation-works).
