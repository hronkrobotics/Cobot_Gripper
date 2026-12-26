# Sources: how exact are the printed parts?

> **Status: published figures and calculations.** OLGA is not built. We have measured nothing yet. The test coupon and the first shell decide.

This page covers the printed parts: PET-CF, 0.4 mm nozzle, mostly 0.2 mm layers, printed on a Flashforge Adventurer 5M or a Bambu Lab A1, and the soft parts in TPU 95A. An error is always **real size minus drawn size**, in mm.

**In short**

- **Nobody has published a spread for PET-CF on our printers.** The best we have is one PET-CF part of a filament maker, a carbon nylon on an Adventurer 5M Pro, and PLA on a Bambu X1-Carbon.
- **+/-0.15 mm is right only for a tuned print** (coupon done, hole value typed in) and for sizes up to about 50 mm.
- **Holes come out about 0.2 mm too small** in carbon filaments, before the correction. The print plates in this folder have no correction yet, so the coupon is a must.
- **Height is often too large, not too small.** The one PET-CF part is 0.25 mm too high on 40 mm.
- **The seat of a 150 mm rail is the weakest point.** The rail wants 0.035 mm. Published warp of long printed bars is 0.7 to 1.1 mm (ABS).
- **The Length Bar can hide shrinkage.** See [the bar](#the-length-bar-can-hide-shrinkage).

## Values to calculate with

These rows are **our estimate**, made from the table of sources below. Use the row "tuned" only after the coupon. Limits stand for 3 sigma (99.7 %) unless the row says otherwise.

| id | What | Lower | Upper | Curve | Why |
|---|---|---|---|---|---|
| rec_xy_untuned | Outside size, flat on the bed, up to 30, no coupon | -0.17 | +0.37 | skewed, most at 0 to +0.10 | A1 test -0.17 (S6), PA6-CF at 30 mm +0.37 (S2). At 60 mm S2 has +0.53 |
| rec_xy_tuned | The same, up to 50, tuned | -0.15 | +0.15 | normal | X1C +/-0.10 to 0.14 (S5), Fortus 900mc +/-0.13 (S8) |
| rec_xy_tuned_large | 50 to 160, tuned and scaled | -0.20 | +0.20 | normal | between S5 (+/-0.10) and S7 (+/-0.28 for 95 % at 140 mm) |
| rec_shrink | Shrinkage of all sizes in plane, one error per print | -0.4 % | 0 | skewed, most at -0.15 % | S1 gives -0.15 %, one part |
| rec_hole_untuned | Upright hole 3 to 25, no correction | -0.36 | -0.05 | skewed, most at -0.20 | S1 -0.20, S2 -0.13 to -0.26, S3 -0.36 |
| rec_hole_tuned | Upright hole after the coupon | -0.15 | +0.10 | normal, mean -0.03 | spread of S5, S2 has only 0.13 between its smallest and largest |
| rec_hole_lying | Lying hole, not drilled | -0.40 | +0.16 | normal, mean -0.12, sigma 0.093 | S4: 0.123, spread 0.093, taken as too small |
| rec_round_upright | Out of round, upright | 0 | 0.15 | uniform | S9 |
| rec_round_lying | Out of round, lying, 6 to 20 | 0 | 0.21 | uniform | S9 |
| rec_height_small | Height up to 15, after rounding to layers | -0.15 | +0.15 | normal | S5 at 3 mm: -0.19 to +0.09, but for about 4 sigma |
| rec_height_tall | Height 15 to 60, after rounding to layers | -0.15 | +0.30 | skewed, most at +0.05 | S1 +0.25, S10 +0.12 to +0.26 |
| rec_layer | Rounding, when the layer position is not known | -0.10 | +0.10 | uniform | half a layer of 0.2 |
| rec_flat_150 | Flatness of a 150 mm seat | 0 | 0.50 | skewed, most at 0.15 | nothing published for PET-CF, S11 and S4 are worse |
| rec_square | Lean of a wall or hole axis over 25 to 50 | 0 | 0.10 | uniform | S12 axis 0.062 mean |
| rec_foot | Squeezed first layer, per side, with the 0.15 of our plates | -0.15 | +0.10 | uniform | S13 says about 0.2 is usual |
| rec_settle | Peaks pressed flat, per printed wall face, one time | -0.02 | 0 | uniform | S14: Rz falls by 18 µm. Half of it for a flat top face |
| rec_cte_flat | Growth with heat in the layers | 20 ppm/°C | 27 ppm/°C | uniform | stand-in, S16 |
| rec_cte_up | Growth with heat across the layers | 63 ppm/°C | 74 ppm/°C | uniform | stand-in, S16 |
| rec_water | Swelling, dry to wet | 0 | +0.1 % flat, +0.3 % up | uniform | nylon S17, scaled to 0.5 % of water |
| rec_tpu | TPU 95A, sizes up to 25 | -0.30 | +0.30 | normal | S15 promises only +/-0.5 |

**Do not count an error twice.** Too much plastic makes a wall thicker and a hole smaller. That is one error. Shrinkage is one error for the whole print. The bump of the seam is already inside the roundness.

## Sources

"Opened" means we read the number on the page or in the PDF. "Limits" says what the numbers stand for.

| No. | What was measured | Figure | Limits | Opened | Source |
|---|---|---|---|---|---|
| S1 | **PET-CF17**, block of 40, 30 % fill, not baked | flat 39.94 (-0.06, -0.15 %), height 40.25 (+0.25, +0.6 %), hole 10 gives 9.80 | one value, no spread | yes | [Polymaker data sheet](https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PET-CF17_V1.0_EN.pdf) |
| S2 | **PA6-CF on an Adventurer 5M Pro**, 0.15 to 0.4 layers | hole 16: 15.74 to 15.87. Outside 30: +0.11 to +0.37. Outside 60: +0.19 to +0.53 | smallest and largest of 8 parts, 10 % fill, 83 % flow, not tuned | yes | [Eng. Proc. 2025, 104, 8](https://www.mdpi.com/2673-4591/104/1/8) |
| S3 | PETG and PETG with long carbon fiber, Anisoprint A4, 0.2 layers | hole 14.5: -0.36 and -0.32, with fiber -0.25. Outside 85: +0.11 to +0.30 | mean, spread 0.03 to 0.21 (1 sigma) | yes | [Nazarbayev University, student project](https://nur.nu.edu.kz/bitstreams/b8ba28d8-e81a-412a-9544-34d1719f5f75/download) |
| S4 | Onyx (nylon with short carbon fiber), Onyx Pro, CT scan, ISO/ASTM 52902 part | flat sizes 0.072, lying holes 0.123, upright holes 0.063, roundness 0.121, warp 0.587 | mean of absolute errors. Spread 0.054, 0.093, 0.127, 0.105, 0.175. We read it as 1 sigma, the paper does not say | yes | [euspen ICE24274](https://euspen.eu/knowledge-base/ICE24274.pdf) |
| S5 | PLA on a Bambu X1-Carbon, 0.16 layers | 38: 37.89 to 38.12. 150: 149.89 to 150.06. Height 3: 2.81 to 3.09. Height 36: 35.86 to 36.11. Standing cylinders 10 to 50: -0.11 to -0.15 | limits for Pm 1.33, that is about 4 sigma, with 95 % confidence. IT9 to IT14 | yes | [Gebre 2026](https://iris.unitn.it/retrieve/aaecc8a0-0420-472b-9a40-4d43d7df5e0b/Material%20Design%20%20%20Processing%20Communications%20-%202026%20-%20Gebre%20-%20Influence%20of%20Geometry%20and%20Size%20on%20Precision%20and%20Accuracy%20in.pdf), DOI 10.1155/mdp2/7177386 |
| S6 | Bambu **A1**, magazine test, plastic not named | 5 to 25 mm: X -0.05 to -0.10, Y -0.09 to -0.17 | one print | yes | [TechRadar](https://www.techradar.com/pro/bambu-labs-a1-review) |
| S7 | Stratasys F370CR, a professional printer for carbon filaments | +/-0.20 or +/-0.002 mm per mm, the larger one. Height plus one layer | 95 % of the sizes | yes | [Stratasys](https://www.stratasys.com/en/3d-printers/printer-catalog/fdm-printers/f370-composite-ready/) |
| S8 | Stratasys Fortus 900mc, ABS, 3,888 sizes | mean -0.008, sigma 0.043. 99.5 % within +/-0.13 | measured | yes | [Stratasys study](https://stratasys.com/contentassets/e063e67b8e9248f096f7e40f7f30ddfe/wp_fdm_fortus900mcaccuracystudy_en_0915b_web.pdf) |
| S9 | Holes and cylinders, ABS, Fortus 400mc | upright hole 3: -0.11, 6: -0.08, 10: -0.05, 30: 0 to +0.08. Out of round upright 0.10, lying 0.16 to 0.21 (6 to 18 mm). The worst spot is the seam | mean of 3 parts, shrinkage already corrected, read from a chart | yes | [Knoop 2017](https://utw10945.utweb.utexas.edu/sites/default/files/2017/Manuscripts/GeometricalAccuracyofHolesandCylindersManufa.pdf) |
| S10 | Bars 3 to 80 mm, ABS, Fortus 400mc | X +0.02 to +0.11, Y 0 to +0.07, height +0.12 to +0.26 | means. IT11 to IT13, height up to IT14. Worse when the height is not a whole number of layers | yes | [Lieneke 2015](https://utw10945.utweb.utexas.edu/sites/default/files/2015/2015-30-Lieneke.pdf) |
| S11 | Warp of flat bars, ABSplus, 1.5 to 5.5 thick | 60 long: 0.26 to 0.52. 100: 0.47 to 0.71. 140: 0.71 to 1.08 | all parts | yes | [Armillotta 2018](https://re.public.polimi.it/bitstream/11311/1048317/4/RCIM-2018%20postprint%20%281%29.pdf) |
| S12 | Form errors, polypropylene, Ultimaker S5, 90 x 90 x 20 | hole to cylinder (coaxial) 0.434, cylinder form 0.194, roundness 0.129, lean of an axis 0.062, parallel 0.066 | means of 10 parts | yes | [euspen ICE23197](https://www.euspen.eu/knowledge-base/ICE23197.pdf) |
| S13 | Squeezed first layer (elephant foot) | a correction of about 0.2 per side usually works | advice of the slicer maker, no study found | yes | [Prusa](https://help.prusa3d.com/article/elephant-foot-compensation_114487) |
| S14 | Bearing seat, PETG, 0.2 layers | wall Ra 14.8, Rz 71.5 µm new. Rz 53.2 µm after the bearing went in and out once | measured | yes | [Jovanovic Pesic 2025](https://scidar.kg.ac.rs/bitstream/123456789/22638/1/M24-JovanovicPesic-Tribology%20in%20industry.pdf) |
| S14b | Roughness, PETG with 12 % carbon, 0.2 layers | top face Ra 2 to 5 µm, wall Ra 14 to 17 µm, slopes up to 35 µm | read from a chart | yes | [Garcia-Collado 2023](https://rujapre.ujaen.es/bitstreams/4fc6016d-160d-4679-badf-7cf87f6a83f0/download) |
| S15 | TPU 95A, print service | +/-0.5 and +/-0.2 % of the longest side | shop promise | yes | [Shapeways](https://www.shapeways.com/materials/tpu95a) |
| S16 | Growth with heat, printed PETG with 30 % glass, 30 °C | along the bead 20.3, across it 25.2, through the layers 73.6 ppm/°C. Plain PETG 65.1 | 3 parts each | yes | [Materials 2022, 15, 2764](https://www.mdpi.com/1996-1944/15/8/2764) |
| S16b | Growth with heat, Onyx | 22 along, 36 at 45 degrees, 95 across, 248 through the layers | measured, nylon | yes | [Polymers 2021, 13, 3637](https://www.mdpi.com/2073-4360/13/21/3637) |
| S17 | Swelling with water, Onyx | at 2.37 % water: about 0.5 % longer, 1.5 % higher | the same paper as S16b | yes | [Polymers 2021, 13, 3637](https://www.mdpi.com/2073-4360/13/21/3637) |
| S18 | Water in PET-CF | 0.53 % at 70 % humidity (Polymaker), 0.37 % at 55 % (Bambu), 0.3 % in 24 h (NorthPrint3D, our filament) | maker data | yes | [Polymaker](https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PET-CF17_V1.0_EN.pdf), [Bambu](https://cdn.shopify.com/s/files/1/0224/5205/files/Bambu_PET-CF_Technical_Data_Sheet.pdf), `_media_in/datasheets/materials/NorthPrint3D_PET-CF_TDS.pdf` |
| S19 | Softening of PET-CF at 0.45 MPa | **76 °C not baked, 181 °C baked** (UltiMaker). 190 °C (NorthPrint3D, does not say if baked) | maker data | yes | [UltiMaker](https://www.makershop.fr/cdn/shop/files/UltiMaker-PETCF-TDS-v1.00_compressed.pdf) |
| S20 | Shrinkage from baking | -0.3 % flat, -0.9 % high (UltiMaker). 39.94 becomes 39.40 (Polymaker). At most 0.1 % high (Raise3D) | maker data, they disagree. We do not bake | yes | [UltiMaker](https://support.ultimaker.com/articles/Knowledge/000002925), [Raise3D](https://cdn.shopify.com/s/files/1/0765/4369/files/Raise3D-Industrial-PET-CF_TDS_V2.pdf) |
| S21 | Creep of PET with 15 % carbon | at 25 MPa after 50 minutes: 0.56 % along, 0.50 % at 45 degrees, 0.37 % across | measured | yes | [Gebrehiwot 2024](https://acris.aalto.fi/ws/portalfiles/portal/164003634/1-s2.0-S2666682024000999-main.pdf) |
| S22 | Screw load on printed plastic, M12 printed bolts, start 1000 N | ABS lost 123 N in the first cycle from 10 to 40 °C. PLA had 584 N left after four | measured, not PET-CF | yes | [Appl. Sci. 2022, 12, 3001](https://mdpi.com/2076-3417/12/6/3001) |
| S23 | Adventurer 5M | +/-0.1 on a cube of 100. A Japanese page for the 5M Pro says +/-0.2 | maker promise, plastic not named | yes, on a manual site | [5M](https://www.manualslib.com/manual/4517179/Flashforge-Ad5m.html), [5M Pro](https://www.manualslib.com/manual/4767351/Flashforge-Adventurer-5m-Pro.html) |
| S24 | Print shops, desktop printers | +/-0.5 %, at least +/-0.5 | shop promise | yes | [Hubs](https://hubs.com/manufacturing-standards), [Xometry](https://xometry.pro/en/articles/3d-printing-tolerances/) |
| S25 | Print shops, industrial printers | Hubs +/-0.3 %, at least 0.3. Xometry +/-0.15 %, at least 0.2 | shop promise | yes | the same two pages |
| S26 | Metals: aluminum 6061 23.6, carbon steel 11.7, stainless 440A 10.2 ppm/°C | | table | yes | [AmesWeb](https://amesweb.info/Materials/Linear-Thermal-Expansion-Coefficient-Metals.aspx) |
| S27 | PETG with carbon, 25 settings, Ultimaker S5 | width 12.7: +0.06 to +0.92 | all settings, also bad ones | yes | [Atlantis Press 2026](https://www.atlantis-press.com/article/126026822.pdf). **Do not use its IT grades.** By our count its "IT8" is about IT14 |

## Where the sources disagree

| Question | They say | We take | Why |
|---|---|---|---|
| Is the outside too small or too large? | PET-CF -0.06 (S1), A1 -0.05 to -0.17 (S6), carbon nylon +0.11 to +0.53 (S2) | both signs | S2 has our printer, S1 has our plastic, neither has both. S2 was printed almost hollow and not tuned |
| Do large holes shrink more? | Almost the same amount for all sizes (S1 to S3). ABS: small ones more (S9) | about 0.2 for 3 to 25 mm | A carbon filament on a desktop printer is closer to us than ABS on a machine with a hot chamber |
| Height | PLA -0.03 (S5), PET-CF +0.25 on 40 (S1), ABS +0.12 to +0.26 (S10) | more plus than minus | S1 is our plastic, but only one part |
| Printer promise | +/-0.1 or +/-0.2 on 100 mm (S23) | neither | The maker does not name plastic or number of parts |
| Heat | 190 °C or 76 °C (S19) | 76 °C | We do not bake. The 76 °C is the only figure for a part that is clearly not baked |

## The Length Bar can hide shrinkage

The outside of a print has two errors: shrinkage, and a wall that is a little too fat. The bar is measured **outside**, so the fat wall adds to its length. The distance between two holes has only the shrinkage.

In S2 the middle values are +0.24 at 30 mm and +0.36 at 60 mm. So about 0.12 mm is there at every length (calculated). The rest grows with the length, the paper does not explain it. Example, calculated: with 0.3 % of shrinkage and 0.2 of fat wall, both ends together, the bar measures 139.78. BUILD.md says it is good above 139.75. But the outer rail screws are then 0.42 mm too near to each other.

**Change:** give the bar two upright holes of 5.0 mm, 130.0 apart. Measure over the far edges and between the near edges, add both and divide by two. That is the true distance, whatever the size of the holes. Scale when it is under 129.77 (the same 0.18 % as today).

## Heat and time, calculated

| Case | From 23 to 60 °C | From 23 to 10 °C |
|---|---|---|
| 140 mm of print against a steel rail | print 0.05 to 0.09 longer | 0.02 to 0.03 shorter |
| 140 mm of print against aluminum | -0.02 to +0.02 | -0.01 to +0.01 |
| 60 mm of height against aluminum | print 0.09 to 0.11 higher | 0.03 to 0.04 lower |
| Seat of 16 mm against a steel bearing | 0.005 to 0.009 looser | 0.002 to 0.003 tighter |

The values use printed PETG with glass (S16) as a stand-in. With the 45 degree value of Onyx (36) the first case is 0.13.

**Press fits do not last.** At 25 MPa the creep after 50 minutes (S21, 0.56 %) is larger than the elastic stretch (0.46 %, with the stiffness of S1). So less than half of the press is left after one hour. This is a rough estimate. It supports what the guide does: glue the bearings, use brass inserts, do not trust a press fit in plastic.

## Where our pages are better than the published figures

| Place | Today | Published | Proposal |
|---|---|---|---|
| `mechanical/PRINT.md` line 88 | "The seats for rails or bearings come out flat and parallel" | no flat PET-CF part of 150 mm is published. S11 0.71 to 1.08 on 140 (ABS), S4 0.59 on a small part | "The seats for rails or bearings come out in one piece with the walls. Check them with a steel ruler: long prints can bend by some tenths of a millimeter" |
| `bom/fit/rail.csv` row 21 | rail seat 0.05 to 0.2, guess | as above | 0 to 0.5, our estimate. Smallest gap -0.50. It needs sanding or foil as step 2 says |
| `mechanical/PRINT.md` line 167 | only 39.94 and 9.80 | the same sheet: height 40.25 | new text below |
| `mechanical/rail/BUILD.md` line 101, `rail/guide_start.md` line 78, `rail/DESIGN.md` line 119, `rail/tools.py` line 26 | bar measured outside, 139.75 | S2: outside is 0.1 to 0.5 too large | two holes in the bar, see above |
| `bom/fit/link.md` line 9, `bom/fit/rail.md` line 9 | all printed sizes +/-0.15 | right only after tuning and up to about 50 mm. S7: +/-0.28 at 140 mm for 95 % | new text below |
| `bom/fit/link.csv` row 4 | seat 16.10 is 15.85 without the coupon | S2 gives 15.84, S3 gives 15.74 | "15.74 to 16.05 without it" |
| `bom/fit/link.csv` row 25 | lying hex pocket 7.05 to 7.25 | S4: -0.40 to +0.16 | 6.85 to 7.41. Gap -0.15 to +0.56, verdict tight. On the bench: file the roof of the pocket |
| `bom/fit/link.csv` row 31 | lying hole 12.95 to 13.20 | the same | 12.80 to 13.36. Gap -0.20 to +0.37. The text "Try it in the test block" stays, add "sand the roof" |
| `bom/fit/link.csv` row 85 | key and slot +/-0.1 | +/-0.15 each when tuned. The slot is open, so the hole value does not help it | gap -0.15 to +0.45. The text "File the key" stays |
| `bom/fit/link.csv` row 84, `rail.csv` row 127 | soft pad +/-0.1 (Link) or +/-0.15 (Rail) | S15 +/-0.5, our estimate +/-0.3 | gap -0.33 to +0.57, verdict tight in both hands. The coupon has this fit |
| `bom/fit/link.csv` row 39, 72, 83, `rail.csv` row 38, 86, 120, `electronics.csv` rows 90, 91, 123, 124 | TPU +/-0.15 | the same | TPU +/-0.3. Soft parts can be cut, so no change of the CAD |
| `bom/fit/rail.csv` row 70 and 85 | rubber stops 4.65 and 1.56 | whole layers give 4.6 and 1.6 (calculated) | draw them 4.6 and 1.6. Done since then: the wall behind the closed stop is 2.2 thicker, so that rubber is 2.0 thick now, 10 full layers |
| `bom/fit/rail.csv` row 150 and 151 | ring 31.4 +/-0.15 less 0.1, height +/-0.1 | S2: 30 mm is +0.11 to +0.37 when not tuned | "up to 31.77 when not tuned". Sanding is already in the text |
| `bom/fit/rail.csv` row 5 and 10 | depth of the insert holes +/-0.1 | S5 height 3: -0.19 to +0.09 | +/-0.15. The cold bar corrects it |
| `_media_in/research/materials.md` line 33 | softening 190 °C | 76 °C when not baked | add "not baked: 76 °C (UltiMaker)". Our design limit of 45 to 50 °C stays right |

**Checked and fine:** the shrinkage of 0.3 to 0.4 % is more careful than S1 (0.15 %). Link row 32 (knuckle 26.25 to 26.65) and row 48 already leave room for a print that is too high. Holes on their side "come out a little oval: drill them" agrees with S4 and S9. "Do not bake" agrees with S20.

**New text for `mechanical/PRINT.md` line 167**, first four sentences:

> PET-CF shrinks little. A 40 mm part of one maker came out 39.94 mm long and 40.25 mm high, and a 10 mm hole came out at 9.80 mm. So the length is nearly right, the height can be too large and the holes are too small. That was one part. Another carbon filament on a printer like ours came out 0.1 to 0.5 mm too large outside. Measure one shell between two far holes: over the far edges and between the near edges, add both and divide by two.

**New text for `bom/fit/link.md` line 9**, instead of "Printed parts are counted with +/-0.15 mm":

> Printed parts are counted with +/-0.15 mm. That is true only after the test coupon and the hole correction. Published sizes of untuned prints are off by up to 0.4 mm, and by up to 0.5 mm on 60 mm.

## What the print plates have today

Read from the ten plate files of both hands: hole correction 0, outside correction 0, filament shrinkage 100 % (none), first layer 0.15 per side for PET-CF and 0.075 for TPU, seam aligned, 5 mm brim on the shells. So nothing corrects the holes until you type in the coupon value.

## Open points

1. No published spread for PET-CF on the Adventurer 5M or the A1. Print five coupons and measure them.
2. No flatness of a long PET-CF part. Print one Rail shell and lay a steel ruler into both seats.
3. No heat expansion of PET-CF. The stand-in is PETG with glass.
4. No swelling of PET-CF. The value is scaled from nylon.
5. No size study for TPU 95A, and nothing at all for PEBA 90A.
6. No measured size of the seam bump or the elephant foot.
7. No dimension promise from Bambu for the A1 and none from NorthPrint3D for its filament. The pages of Bambu did not open for us.
8. The IT grades in this page are quoted from the papers. We did not open ISO 286 itself.
