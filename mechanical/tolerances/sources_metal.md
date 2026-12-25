# Published tolerances: metal parts and coatings

> **Status: figures from web pages and standards, read on 2026-12-25. Nothing is built and nothing is measured.** All results on this page are calculations.

**In short**

- JLCCNC promises ISO 2768-m when a drawing says nothing, and +/-0.02 mm at best. It publishes no hole class, no position and no thickness tolerance of its stock.
- JLC laser cutting promises +/-0.1 mm for cuts and hole diameters, and +/-0.2 mm in general.
- Our drawings and fit reports ask or count for more than is published in eleven lines, see [the list](#where-we-assumed-better-than-published). Most are easy to loosen.
- The finished cam groove cannot be 13.05 to 13.10 with the order we wrote. With a normal hard layer it is 13.04 to 13.11. The bearing still rolls.

**How to read the limits.** No shop and no standard on this page names a sigma. The limits mean: every part that is delivered lies inside. For the calculation we take a normal curve with the limits at 3 sigma. That is our choice, not theirs. "Read" says how we got the figure: **yes** means we opened the page or PDF and saw it, **search** means we only saw it in a search result, so check it before you lean on it.

## 1. Shops: milling and turning

| What | Limits, mm | Shop | Read | Note |
|---|---|---|---|---|
| No tolerance on the drawing | ISO 2768-m | [JLCCNC](https://jlccnc.com/help/article/cnc-machining-ordering-guidelines) | yes | Their [design guide](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline) says +/-0.1 or more. For sizes over 6 mm the first one is wider, use it |
| Steps you can order | +/-0.1, +/-0.05, +/-0.02 | [JLCCNC](https://jlccnc.com/capabilities/cnc-machining-service) | yes | It counts only for sizes marked on the drawing |
| Tightest | +/-0.02 | [JLCCNC](https://jlccnc.com/capabilities/cnc-machining-service) | yes | "Up to", depends on shape. Their [home page](https://jlccnc.com/) says only +/-0.05 for milling |
| Hole class H7, position, run-out | nothing published | JLCCNC | yes | Ask before you pay |
| Flatness, 3-axis milling | 0.05 to 0.1 | [JLCCNC blog](https://jlccnc.com/blog/gdt-flatness) | yes | A guide text, not a promise. 0.02 to 0.05 with a careful last pass |
| Roughness | Ra 3.2, 1.6, 0.8 | [JLCCNC](https://jlccnc.com/capabilities/cnc-machining-service) | yes | EDM and wire: Ra 6.3 or rougher |
| Edges | broken about 0.2 | [JLCCNC](https://jlccnc.com/help/article/cnc-machining-ordering-guidelines) | yes | Always, when the drawing does not forbid it |
| Inside corner radius | depth / 10 + 0.5 | [JLCCNC](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline) | yes | 5 deep gives R 1.0 |
| Thread | at most 3 x hole; blind: leave half a hole width free | [JLCCNC](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline) | yes | M3: drill over 2.3 and under 2.8, see the [thread page](https://jlccnc.com/help/article/Threaded-Hole-Guideline) |
| Size and place, 0 to 305 mm | +/-0.127 | [PCBWay](https://www.pcbway.com/rapid-prototyping/cnc-machining/CNC-Milling.html) | yes | Form also 0.127, best +/-0.01, Ra 6.3 |
| Size and place | +/-0.127 | [Xometry guide](https://people.wallawalla.edu/~ralph.stirling/classes/engr480/examples/nvx/NVX/Helpful%20Docs/Xometry_DesignGuide_CNCMachining.pdf), [help page](https://community.xometry.com/kb/articles/728-tolerances-of-machined-and-sheet-metal-parts) | yes | Flatness 0.127 up to 305 mm |
| Place of features cut from one side | +/-0.051 | [Protolabs](https://www.protolabs.com/en-gb/resources/design-tips/fine-tuning-tolerances-for-cnc-machined-parts/) | yes | Best published figure for a hole distance |
| Reamed hole | +/-0.0127 | [Protolabs](https://www.protolabs.com/en-gb/resources/design-tips/fine-tuning-tolerances-for-cnc-machined-parts/) | yes | Even this is wider than 6 H7 |

**What is normal?** +/-0.13 or ISO 2768-m without a word on the drawing. JLCCNC is not worse than the others, it only publishes less.

## 2. Shops: laser cut sheet

| What | Limits, mm | Shop | Read | Note |
|---|---|---|---|---|
| Cut contour | +/-0.1 | [JLCCNC](https://jlccnc.com/capabilities/sheet-metal-fabrication) | yes | **Use this** for size and place inside one cut |
| Hole diameter | +/-0.1 | [JLCCNC](https://jlccnc.com/help/article/sheet-metal-fabrication-guidelines) | yes | Smallest hole: 1 mm and half the sheet |
| General | +/-0.2 | [JLCCNC](https://jlccnc.com/capabilities/sheet-metal-fabrication) | yes | Use for work after the cut |
| Contour and holes | +/-0.127 | [SendCutSend](https://sendcutsend.com/materials/5052-aluminum/) | yes | 5052 sheet |
| Contour | +/-0.1 | [PCBWay](https://www.pcbway.com/rapid-prototyping/Sheet-metal/sheet-cutting.html) | yes | More for thick sheet |
| Contour, 1.5 and 3 mm sheet | +/-0.20 to 0.25 | [LaserBoost](https://www.laserboost.com/tolerances) | yes | Lengths up to 315 mm |
| Edge to hole, hole to hole | +/-0.127 | [Protolabs](https://protolabs.com/media/roognect/sheet-metal-tolerances-one-pager-2.pdf) | yes | One face, no bend |
| Slope of the cut wall | 2 degrees typical | [Machinery's Handbook](https://online.flippingbook.com/view/954192180/1507) | yes, with a page reader | 3 mm: 0.10 per wall. Hole 0.2 wider on one face if 2 degrees counts per wall, 0.1 if it is the whole angle |
| Countersink width, by the shop | +/-0.3 | [PCBWay](https://www.pcbway.com/rapid-prototyping/Sheet-metal/countersink-counterbore.html) | yes | Depth is half of it: +/-0.15 |
| Countersink width, by the shop | +/-0.38 | [SendCutSend](https://sendcutsend.com/services/countersinking/) | yes | |
| Countersink width, by the shop | +/-0.25 | [Protolabs](https://protolabs.com/media/roognect/sheet-metal-tolerances-one-pager-2.pdf) | yes | Cut, not pressed |
| Flatness, 38 to 102 mm long | 0.005 per mm | [Protolabs](https://protolabs.com/media/roognect/sheet-metal-tolerances-one-pager-2.pdf) | yes | 90 mm: 0.45 |
| Flatness, over 102 mm | 0.51 + 0.004 per mm | [Protolabs](https://protolabs.com/media/roognect/sheet-metal-tolerances-one-pager-2.pdf) | yes | 155.8 mm: 1.13 |

JLCCNC publishes no countersink, flatness or thickness figure for sheet.

## 3. Stock thickness

Thickness does not get better by cutting. It is the thickness of the sheet.

| Sheet | Limits, mm | Source | Read | Note |
|---|---|---|---|---|
| 5052 or 6061, 1.21 to 1.5 | +/-0.07, 0.11, 0.12 | EN 485-4, from [Aalco](https://www.aalco.co.uk/datasheets/Aluminium-Alloy-EN-Standards-for-Rolled-Aluminium_51.ashx) | yes | For sheets 1000, 1250, 1500 wide |
| 5052 or 6061, 2.6 to 3.0 | +/-0.11, 0.15, 0.17 | EN 485-4, from [Aalco](https://www.aalco.co.uk/datasheets/Aluminium-Alloy-EN-Standards-for-Rolled-Aluminium_51.ashx) and [Righton Blackburns](https://www.rightonblackburns.co.uk/products/metals/aluminium-alloys/en-standards-for-rolled-aluminium) | yes | **Use +/-0.15.** We do not know the sheet width of the shop |
| 5052, 3.26 | +/-0.18 | [Protocase](https://www.protocase.com/resources/tolerances/aluminum.php) | yes | US gauge sheet |
| 5052, 1.30 and 1.63 | +/-0.09 and +/-0.10 | [Protocase](https://www.protocase.com/resources/tolerances/aluminum.php) | yes | The page prints 0.0035 in as 0.04 mm for 1.30. 0.09 is right |
| 5052 or 6061, 3.18 | +/-0.11, 0.14, 0.18 | [Protolabs](https://protolabs.com/media/roognect/sheet-metal-tolerances-one-pager-2.pdf), page 10 | yes | For sheets 36, 48, 60 inches wide. Agrees with EN 485-4 |
| 5052 or 6061, 1.6 | +/-0.08, 0.09, 0.13 | same | yes | |
| Cold rolled, 6.1 to 8 | +/-0.24, 0.30, 0.31 | EN 485, from [Aalco](https://www.aalco.co.uk/datasheets/Aluminium-Alloy-EN-Standards-for-Rolled-Aluminium_51.ashx) | yes | Only matters if a face stays uncut |
| Hot rolled, 6.1 to 8 | +/-0.35, 0.40 | EN 485, from [Aalco](https://www.aalco.co.uk/datasheets/Aluminium-Alloy-EN-Standards-for-Rolled-Aluminium_51.ashx) | yes | For sheets 1250, 1500 wide |
| Flatness, cold rolled 0.5 to 3 | 10 over 2500 | EN 485-4, from [Aalco](https://www.aalco.co.uk/datasheets/Aluminium-Alloy-EN-Standards-for-Rolled-Aluminium_51.ashx) | yes | For whole sheets. Scaled to our parts (our estimate): 0.36 over 90, 0.62 over 156 |

We could not open ANSI H35.2, the American table. The Protolabs and Protocase figures stand in for it.

## 4. Standards

**ISO 2768-1**, from [Shapeways](https://www.shapeways.com/wp-content/uploads/2026/06/SW_REF_CNC_Tolerances_mK.pdf) (read)

| Size, mm | 0.5 to 3 | 3 to 6 | 6 to 30 | 30 to 120 | 120 to 400 |
|---|---|---|---|---|---|
| f, fine | +/-0.05 | +/-0.05 | +/-0.1 | +/-0.15 | +/-0.2 |
| **m, medium** | +/-0.1 | +/-0.1 | +/-0.2 | +/-0.3 | +/-0.5 |

**ISO 2768-2, class K**, same source: flatness 0.05 up to 10 mm, 0.1 up to 30, 0.2 up to 100, 0.4 up to 300. Squareness 0.4 up to 100, 0.6 up to 300. Run-out 0.2. This part of the standard is [withdrawn and replaced by ISO 22081](https://www.dinmedia.de/en/standard/iso-2768-2/901728) (read). Shops still use it. **Our drawings say only "ISO 2768-m", so they give no flatness, squareness or run-out at all.**

**ISO 286-2**, in micrometers, from [Miki Pulley](https://www.mikipulley.co.jp/en/resources/standards-fitting-tolerances) (JIS B 0401, same values, read)

| Size, mm | H7 | H8 | g6 | h6 | k6 | m6 |
|---|---|---|---|---|---|---|
| over 3 to 6 | 0/+12 | 0/+18 | -12/-4 | -8/0 | +1/+9 | +4/+12 |
| over 6 to 10 | 0/+15 | 0/+22 | -14/-5 | -9/0 | +1/+10 | +6/+15 |
| over 10 to 18 | 0/+18 | 0/+27 | -17/-6 | -11/0 | +1/+12 | +7/+18 |
| over 18 to 30 | 0/+21 | 0/+33 | -20/-7 | -13/0 | +2/+15 | +8/+21 |
| over 30 to 50 | 0/+25 | 0/+39 | -25/-9 | -16/0 | +2/+18 | +9/+25 |
| over 50 to 80 | 0/+30 | 0/+46 | -29/-10 | -19/0 | +2/+21 | +11/+30 |

The page has no row for 3 mm and less. H7 up to 3 mm is 0/+10, read in [Reaming Tips](https://web.mae.ufl.edu/designlab/Lab%20Resources/ReamingTips.pdf). The other classes for 3 mm and less are not here, because we did not read them. A 6 mm m6 pin is +4/+12 in the standard. The pin we buy is +6/+15 on the page of its seller, so use the seller's figure.

## 5. Anodizing

| What | Figure | Source | Read |
|---|---|---|---|
| Type II, layer | 10 to 25 µm | [JLCCNC blog](https://jlccnc.com/blog/sulfuric-acid-anodizing) | yes |
| Type II black, layer | 5 to 25 µm, half of it grows outward | [JLCCNC blog](https://jlccnc.com/blog/black-anodizing-aluminum) | yes |
| Type II color, layer | 4 to 8 µm | [PCBWay](https://www.pcbway.com/rapid-prototyping/cnc-machining/CNC-Milling.html) | yes |
| Type II, growth per side | 5 to 23 µm | [SendCutSend](https://sendcutsend.com/services/anodizing/) | yes |
| Hard layer (type III) | 25 to 75 µm in [one post](https://jlccnc.com/blog/how-to-anodize-aluminum), 25 to more than 100 in [another](https://jlccnc.com/blog/sulfuric-acid-anodizing) | JLCCNC blog | yes |
| Hard layer, nothing said | 51 µm, +/-20 % up to that thickness, +/-10 µm above | [MIL-A-8625F](https://www.ibiblio.org/apollo/Documents/assist.dla.mil/MIL_A_8625F.pdf), 3.7.2.1 | yes |
| Hard layer, 50 µm | variation 20 % | [AAC guideline](https://anodizing.org/wp-content/uploads/2024/05/Guideline-Hardcoat-Anodizing.pdf) | yes |
| Growth per face | half of the layer | MIL-A-8625F, 6.10.1 | yes |
| Hole or groove | gets narrower by one full layer | follows from the line above | calculated |
| Thread of 60 degrees | pitch diameter changes by 4 x the growth | MIL-A-8625F, 6.10.2 | yes |
| Small and tapped holes | layer from nothing to full | MIL-A-8625F, 6.10.1.1 | yes |
| Edges for a 51 µm layer | radius about 1.6 mm, else the layer has gaps there | MIL-A-8625F, table III | yes |
| Classes AA 10, AA 20 | average at least 10 or 20 µm, no spot under 8 or 16 | [ISO 7599](https://cdn.standards.iteh.ai/samples/70156/8be5ace87a7f44649dbf50a77b146843/ISO-7599-2018.pdf) | yes |

ISO 7599 gives only a smallest layer, no largest. We could not open the thickness clause of ISO 10074. MIL-PRF-8625 is the newer name of MIL-A-8625, we read the older text.

**For the calculation:** black type II = 10 to 25 µm, a hole shrinks by 0.010 to 0.025. Hard layer = 0.050 +/-0.010, a groove shrinks by 0.04 to 0.06.

**M3 thread after black type II:** the pitch diameter shrinks by 0.02 to 0.05. The whole 6H band is only 0.10 ([ISO 965-2](https://cdn.standards.iteh.ai/samples/23594/74d3eec3e0d04d999a1680f11b4f04ec/ISO-965-2-1998.pdf), read). So "run a tap through once" is right.

## 6. Work at home

| What | Limits, mm | Source | Read |
|---|---|---|---|
| Drilled hole, up to 3 | +0.08/-0.025 | Bralla handbook in [NPTEL](https://archive.nptel.ac.in/content/storage2/courses/107103012/module3/lec3.pdf) | yes |
| Drilled hole, 3 to 6 | +0.10/-0.025 | same | yes |
| Drilled hole, 6 to 13 | +0.15/-0.025 | same | yes |
| Twist drill, good | at most 0.13 over its size | [Open Washington](https://openwa.pressbooks.pub/intromachining1/chapter/wa8-10/) | yes |
| Reamed hole, up to 13 | +/-0.013 to +/-0.025 | Bralla handbook in [NPTEL](https://archive.nptel.ac.in/content/storage2/courses/107103012/module3/lec3.pdf) | yes |
| The H7 reamer itself, 3 to 6 and 6 to 10 | +0.005/+0.010 and +0.006/+0.012 | DIN 1420 in [Reaming Tips](https://web.mae.ufl.edu/designlab/Lab%20Resources/ReamingTips.pdf) | yes |
| Place of a hole, center punch and drill | +/-0.5 with care, 2 normal | [Engineers Edge](https://www.engineersedge.com/manufacturing/drill-mechanical-tolerances.htm) | search |
| Countersink by hand in a finished hole, width | +/-0.3 | our estimate: like the shops above, tested in scrap first | |
| Same, off the hole axis | 0.1 | our estimate: the cone centers itself in the hole | |

A reamer follows the old hole. It corrects the size, not the place (NPTEL says so, too).

M3 by hand: a 2.5 drill makes 2.475 to 2.58. The thread allows 2.459 to 2.599. It fits.

## What we get for our key fits

| Fit | Today | With published figures | Verdict |
|---|---|---|---|
| Finished cam groove, ordered 13.10 to 13.15 | 13.05 to 13.10 | 13.04 to 13.11, hard layer +/-20 %. 13.025 to 13.125 with the widest range of the JLCCNC blog up to 75 µm | Bearing 13.00 rolls. Play 0.04 to 0.12, at the very worst 0.13 |
| Grooves outside 13.05 to 13.10 | none | about 10 of 100, or 25 of 100 with the wide range (simulated with flat curves) | The shop could not keep our note. Change the note |
| Boss 14.90 0/-0.05 of the Cam Disc | 14.85 to 14.90 | 14.89 to 14.96 if the shop reads it as "before anodizing" | Drawing does not say which. Add it |
| Pin 8 in the Lever Plate, +0.01 to +0.05 | gap 0.015 to 0.044 | gap 0.015 to 0.064 | Good for glue |
| Gear on the Hub, 11.94 to 11.98 | gap 0.02 to 0.068 (11.95 to 11.98) | gap 0.02 to 0.078 | Good for glue |
| Foot Strip and Motor Plate, thickness | 3.0 +/-0.1 | 3.0 +/-0.15 | Foot strip flush: -0.25 to +0.35 instead of -0.20 to +0.30 |
| M3 x 12 under the OLGA Rail motor plate | 0.17 left with two washers | 0.12 | Still over the needed 0.1 |

## Where we assumed better than published

| No. | Where | We say | Published | What to do |
|---|---|---|---|---|
| 1 | Lever Plate, pin holes | +0.01/+0.03, a band of 0.02 | +/-0.02, a band of 0.04 | Order +0.01/+0.05 |
| 2 | Lever Plate, hole distance | +/-0.03 | +/-0.051 is the best that any shop publishes for a place | Keep it, ask the shop. If they refuse, ask them to drill and ream both plates in one clamping: then both are equal |
| 3 | Hub stem | 11.95 to 11.98, a band of 0.03 | band 0.04 | Order 11.94 to 11.98 |
| 4 | Hub, run-out 0.03. Cam grooves, place 0.05. Jaw, flat 0.05 | as written | no promise. Flat 0.05 to 0.1 is their guide text | Keep, but ask by name and measure |
| 5 | Robot Plate and UR Adapter, 6 H7 | band 0.012 | band 0.04, reamed 0.025 | Ream at home, but from 5.8, not 5.9 |
| 6 | Motor Plates flat within 0.1 | 0.1 | 0.2 (class K) to 0.45 | Write 0.2, press flat by hand |
| 7 | Deck flat within 0.3 | 0.3 | 0.4 (class K) to 1.13 | Keep, but check with a 0.3 feeler and bend it by hand |
| 8 | Sheet thickness 3.0 +/-0.1 in the fit reports | +/-0.1 | +/-0.11 to 0.18 | Count with +/-0.15 |
| 9 | Finished cam groove | 13.05 to 13.10 | 13.04 to 13.11 | Change the note |
| 10 | Fit reports: Lever Plate shank 12.4, Cam Disc 89.4, M6 counterbore 11, M6 hole 6.6 | +/-0.1 | ISO 2768-m gives 0.2, 0.3, 0.2, 0.2 | The shank needs a note on the drawing. The other three have room |
| 11 | Fit reports: countersinks 8.8 wide are 8.6 to 8.9 | -0.2/+0.1 | +/-0.3 | Try a screw in every hole |

**Where we were too careful:** link fit row 28 lets black anodize shrink a pin hole by 0.02 to 0.04. Published is 0.010 to 0.025.
