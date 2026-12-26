Study from December 2026. The final design differs, see [decisions](../decisions.md).

# Pivots and links of the arms

Designed, not built. Every figure is a calculation unless a page is linked. Machining prices are estimates, no quote was made. "Recipe" means a full parts list for one way to build the arms.
Numbers: `python docs/studies/scripts/pivots_calc.py`. Geometry used: the first design (84 mm arms, pin distance 23, lever 25, bar 20), see [geometry](geometry.md).

**What is different in OLGA Link now**

| Here | Final design |
|---|---|
| Bearings 625, ten equal axles with M5 screws, tubes and disc springs | bearings 688 and 695, bonded in, on glued pins without screws. Loose bolts as pivots gave more than 1 mm of play in the first design |
| Links from two aluminum plates | printed arms, with metal only where the calculation asked for it |
| A crosshead with link bars (joints E and F) turns the arms | a cam disc turns them with two rollers, so there are no joints E and F |
| Play from the pivots 0.02 mm, bend 0.21 to 0.35 mm at 50 N | play of the whole hand <!--=link.play_mm-->0.05<!--/--> mm with the springs, the fingertip moves <!--=link.give_grip_50N_mm-->0.67<!--/--> mm at 50 N of grip |

What stayed: bearings glued in, no play that only a tight screw holds back, and the finding that thicker links buy almost nothing.

## Answer
1. **Turn the joint inside out.** Bearings go into four short blocks (two knuckles, two body blocks). The links become plain 5 mm plates, one at the front and one at the back, clamped solid to the axles. No bearing pockets in the links.
2. **One axle for everything:** M5 screw, two 625 bearings, a 16 mm tube between the inner rings, a disc spring that pushes the outer rings apart, outer rings bonded, screws set in Loctite. Ten equal axles (A, B, C, D, E on both sides) and two short pins F.
3. **Play from all pivots at one fingertip: 0.02 mm** (95 %). Same parts without the springs: 0.20 mm, which alone uses up the whole 0.2 mm goal. So the US$11 of springs are the best money here. Drive, rail and crosshead come on top.
4. **Flex 0.21 mm at 50 N** with aluminum blocks. Almost three quarters of it is balls, axles and bar pins, not links. Thicker links buy almost nothing (6 mm instead of 5: 0.01 mm).
5. Recipe 1, all metal: about **US$460** (285 to 857), 687 g. Recipe 2, same plates with printed blocks: about **US$210** (164 to 294), 595 g, flex 0.35 mm, same play when new but not proven to last. Build recipe 2 first: the blocks can be swapped for metal ones later, nothing else changes.

## 1. Loads at 100 N on the pad, N per axle (two bearings share it)
| Opening | A | B | C | D | E and F |
|---|---|---|---|---|---|
| closed | 43 | 389 | 379 | 389 | 353 |
| half | 148 | 352 | 384 | 352 | 331 |
| open | 355 | 389 | 457 | 389 | 304 |

The worst single bearing carries 228 N. A pin distance of 28 instead of 23 mm cuts C to 389 N and the pivot gains by 16 %, and makes the gripper 10 mm wider.

## 2. Which bearing
| Bearing | Static rating | Pad force that reaches it | Flex at 50 N | Verdict |
|---|---|---|---|---|
| **625**, 5 x 16 x 5 | 670 N ([Schaeffler](https://medias-at.schaeffler.com/en/product/rotary/rolling-and-plain-bearings/ball-bearings/deep-groove-ball-bearings/625-2z-c3-hln/p/355097)), 380 N (SKF) | 293 / 166 N | 0.21 | **pick**: sold by DigiKey, and springs, shims and tubes exist for it |
| 626, 6 x 19 x 6 | 885 N (from memory, check) | 387 N | 0.19 | upgrade if crashes dent the 625. Fits at pin distance 23 (4 mm wall) |
| 688, 8 x 16 x 5 | 710 N (from memory, check) | 311 N | 0.17 | stiffest, but needs M8 screws, more depth and weight |
| 698, 8 x 19 x 6 | 910 N ([NSK, flanged twin](https://www.nsk.com/engineering/f698zzmc3-apn.html)) | 398 N | 0.18 | good, but no 8 x 10 mm shim or tube found |

- F625 (flange): not needed, the pocket floor or the spring does that job. Useful if a plain through hole is all you can make (DigiKey, C$1.64).
- Angular contact pairs (708, 8 x 22 x 7, C$12.58 each seen): too large for 23 mm pin distance, 16 pieces cost US$140. Two spring-loaded 625 do the same.
- Thin section and needle bearings: no gain in rating, or play that cannot be taken out. Bushings on a ground pin: about 1.1 mm at the fingertip.

## 3. The axle, from the screw head inward (A, B, C, D, E)
washer 1 | link plate 5 | shim 5 x 8 x 0.5 | 625 | tube 8 x 5.3 x 16 | 625 | shim 0.5 | link plate 5 | washer 1 | nyloc nut. Grip 39 mm.
- **Screw:** M5 x 60, class 12.9, cut to 46 mm with a cut-off disc (Rockwell C41, a hacksaw will not do). Its plain shank (34 mm or more) then reaches through both bearings (32.5 mm). An M5 x 45 fits without cutting, but the second bearing then sits on thread.
- **Shank:** 4.82 to 5.00 mm, so it is loose in the bearing and in the plate. Loctite 641 on the screw fills that gap (it fills 0.2 mm on the diameter). Keep it out of the balls: thin film, wipe, screw upright.
- **Clamp:** 4 N m on top of the running torque of the nyloc nut gives about 4 kN. 142 MPa under the shims and in the tube: fine for 6061-T6, too much for 5052 or plastic. A plate slips at 336 N in the bad case and carries 228 N at 100 N on the pad, so the bad-case limit is about 147 N on the pad. Beyond that the 641 film has to carry. If a nut comes loose the play jumps to millimetres: paint-mark all nuts.
- **Preload:** disc spring McMaster 94065K34 (made for the 625, free height 0.55, 22 N at 0.32) between the block and one outer ring. It is a plain cone: the outer edge (15.8) sits on the ring, the **inner edge (8.2) needs a seat on the block**. So the hole in the block is 13 mm behind the glued bearing but only 8.8 mm for the last 3 mm on the spring side. It pushes the outer rings apart. Then bond both outer rings with Loctite 641 so the state is frozen. Tube and block are both aluminum, so warmth does not change the preload. Tube length is +/-0.13 mm as sold, the spring has 0.23 mm of travel. Buy 12, measure, use those from 15.95 to 16.08: the spring gap is then 0.28 to 0.51.
- **Shims:** only 8 mm outside diameter. The inner ring shoulder is about 8.5 mm; a 10 mm washer would rub on the shield. **Depth:** plates at y 13.5 to 18.5, screw heads to +24.5, screw ends to -26.5. Keep covers outside +/-27.5 where links swing.

## 4. The link bar joints (E, F), kept short
- Each bar is **two plates** 41 x 21 x 5 mm with two 16 mm bores, at |y| 8 to 13, right beside the lever plates. The force steps over only 5.5 mm from plate to plate.
- **E** is the standard axle. Between the bar plates a printed ring (15 / 8.6 x 15.3) floats around the tube with a disc spring at each end.
- **F:** M5 x 35. Shim 0.5 | 625 | shim 0.3 with a disc spring around it | crosshead ear 15.4 | spring and shim 0.3 | 625 | shim 0.5 | nut. Grip 27.
- **Room left for the drive:** at |y| 8 to 13 keep |x| under 6.5 clear for round parts. Near pin E stay under |x| 9.5. A ball nut of 24 mm diameter does **not** fit between these bars: use a nut body up to about 18 mm, or move pins E and F further out. A rail block up to 20 mm wide (MGN9) fits between the lever plates if its lower edge stays above pin F minus 15 mm. MGN12 has to go behind y -27.

## 5. Finger seat (knuckle)
One 26 mm deep block holds C, D and the seat. The seat face is 19 mm above C and carries the M5 thread (12 deep, 13.86 mm behind the pad plane) and the 6 x 2.1 mm key slot (30 mm behind it). No screwed joint between pivot and seat, so nothing can rock. Two bores in one block need no swing room, so pins C and D may come as close as 18.5 mm, which helps a slimmer knuckle.
The finger seat is the shared one, so **fingers fit both grippers**. The pivots start 71 mm above the flange, above the electronics box (z 11 to 66), so the **shared board and box** (PCB or perfboard) are not touched.

## 6. Three link builds compared (one gripper, crosshead held still, finger and body plate not included)
| | Two plates per link, metal blocks | Two plates, **printed** blocks | One-piece 6061 links, bearings in the links | Printed PET-CF links |
|---|---|---|---|---|
| Flex at 50 / 100 N, mm | 0.21 / 0.37 | 0.35 / 0.66 | 0.19 / 0.34 | 0.62 / 1.20 |
| Main cause | balls 0.09, axles 0.03, bar pins 0.03 | bearing seats 0.14 | same as plates | link bending 0.35 |
| Pivot play, 95 %, mm | 0.02 | 0.02 new, up to 0.20 if the preload creeps away | 0.02 | as printed blocks |
| Mass, all axles included, g | 687 | 595 | 845 | 770 |
| Made parts, US$ low / likely / high | 132 / 308 / 704 | 42 / 86 / 172 | 128 / 308 / 688 | 68 / 158 / 350 |
| Bought parts, full packs, US$ | 153 | 122 | 153 | 102 |
| Hard bits | 4 pocketed blocks | reaming, coupon for the seats | 4 links with pockets + 2 fork knuckles + 2 cheek plates | creep, still needs metal forks and cheeks |

- Balls at 50 N follow Palmgren without counting preload, so real metal builds should be somewhat stiffer. The seat figure for plastic (0.14) is a rough estimate; a pull test on one printed block will tell.
- The preload is only 13 um of axial squeeze per axle. A printed block that is 20 K colder than at gluing, or creeps by that much, uses it up (estimate). PET-CF gives about twice as much on long holds. Bearing pressure in a printed seat is only 3 MPa at 100 N, so strength is not the problem.
- Machined knuckles with printed body blocks: 0.28 mm, about US$70 more. A good middle step.
- Sideways push of 20 N at the tip moves it about 0.12 mm (rough).

## 7. Recipe 1: all metal, parts for one gripper
| Qty | Part | Price US$ | Source |
|---|---|---|---|
| 24 | bearing 625ZZ | 0.91 each (C$1.30), 111 in stock | [DigiKey](https://www.digikey.ca/en/products/detail/olimex-ltd/BEARING-625ZZ/21662104) |
| 10 | M5 x 60, 12.9, cut to 46 | 7.86 per 25, in stock | [91290A268](https://www.mcmaster.com/91290A268/) |
| 2 | M5 x 35, 12.9 | 7.44 per 50, table price | [91290A661](https://www.mcmaster.com/products/socket-head-screws/thread-size~m5/length~35-mm/) |
| 12 | M5 nyloc nut | 4.04 per 100 | [90576A104](https://www.mcmaster.com/90576A104/) |
| 20 | M5 washer | C$1.65 per 100 | [DigiKey](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980) |
| 10 (buy 12) | tube 8 x 5.3 x 16 | 2.55 each, in stock | [94669A058](https://www.mcmaster.com/94669A058/) |
| 24 + 4 | shim 5 x 8 x 0.5 and x 0.3 | C$2.48 per 50, shown for another size | [AliExpress](https://www.aliexpress.com/item/1005002301164770.html) |
| 16 | disc spring | 5.63 per 10, in stock | [94065K34](https://www.mcmaster.com/94065K34/) |
| 1 | Loctite 641, 10 ml | 33.78 | [91458A520](https://www.mcmaster.com/products/loctite-641/) |
| 1 | Loctite 7649 primer, aluminum needs it | 25.95 | [7614A16](https://www.mcmaster.com/products/loctite-7649/) |
| 8 | M5 foot screws, about 16 long | estimate 6 | length depends on the body plate |
| 4 + 4 + 4 | driver, follower, bar plates, 5 mm 6061-T6 | estimate 19 / 11 / 11 each | [JLCCNC](https://jlccnc.com/cnc-machining) |
| 2 + 2 | knuckle block, body block, 6061 | estimate 36 each | JLCCNC |

**For the drawing**
| Feature | Size | Why |
|---|---|---|
| Plate holes | 5.00 +0.03/0, all eight link plates equal within 0.02, 84.00 +/-0.03 | driver and follower differing by 0.02 mm tilt the pad 0.05 degrees (0.07 mm at the tip), a fixed error, not play |
| Driver lever pin E | 24.44 mm across and 5.26 mm back from A, seen along the link | lever 25 mm |
| Driver outline | beam 20 wide, slot 10 x 55, eyes R10 at A, R8.5 at C and E | 24 g |
| Follower outline | beam 16 wide, slot 7 x 54, eyes R8.5 | 16 g |
| Bar plate | 20.00 +/-0.03, bores 16.02 +/-0.02 | glue fills the gap |
| Block pockets | 16.02 +/-0.02, 5.00 deep on one side, 5.38 on the other, land 15.62 +/-0.05, hole 13, stepped to 8.8 for the last 3 mm at the 5.38 side | no H7 needed, JLCCNC does not promise it |
| Axle offset in all four blocks | 22.48 / 4.84 +/-0.03 | knuckle and body must match |
| Block depth | 26.00 +0/-0.05, 8 mm web between eyes and seat | 56 to 60 g each |

**Assembly**, about one evening. Tools: 4 mm hex key, 8 mm socket, torque wrench, caliper, rotary tool with cut-off disc, file, eye protection.
1. Cut the ten screws, sort the tubes. Dry-fit one axle: it must turn without a rough spot.
2. Primer on all aluminum faces to be glued. Glue the first bearing against the pocket floor (5.00 side). Add spring (outer edge toward the bearing), tube and second bearing with 641 on the outer ring only. Clamp the axle through shims and washers (never a washer straight on the bearing) and leave it 24 h.
3. Glue the bearings into the bar plates the same way, on their own pins.
4. Add shims and plates, screws wet with 641. **Clamp the two pads flat against each other**, then tighten to 4 N m and leave 24 h. Do not push the tips apart: that takes every clearance to one side and leans each finger by about 1 degree (1 mm over the pad).
5. Mark the nuts. Check: with the crosshead clamped the fingertip gives about 0.06 mm at 10 N each way (springy, no dead zone). More than 0.1 mm or a click means a loose joint.

## 8. Recipe 2: cheaper
Same axles, plates and bars. Changes: both blocks printed solid in PET-CF, layers lying flat in the X-Z plane; bearings set in slow epoxy; M5 x 45 class 12.9 screws ([91290A260](https://www.mcmaster.com/91290A260/), US$17.01 per 50), no cutting (not the 18-8 version, it would stretch at 4 kN); M5 heat-set inserts ([94459A775](https://www.mcmaster.com/94459A775/)); plates laser cut from 4.75 mm 6061 ([SendCutSend](https://sendcutsend.com/materials/6061-aluminum), cut to +/-0.127 mm, price only by quote).
Have the 5 mm holes cut at 4.7 mm, clamp all four plates of one kind in a stack and ream them together with a 5 H7 reamer (about C$6.41 in a [search list](https://www.aliexpress.com/item/1005010644386261.html)). US-made aluminum may carry a 50 % surtax into Canada; JLCCNC plates avoid that.

## 9. Weak spots
- Machining cost is uncertain by a factor of two. Get one quote for the knuckle block before deciding.
- With the SKF rating the 625 reaches its limit at 166 N on the pad. A crash can do that and leave dents you can feel. Spare bearings cost US$1; glued ones need heat to come out of metal, and printed blocks have to be reprinted.
- Pivots and links weigh about half of the 1.3 kg budget. Axles and bearings are 270 g of it.
- Open plates are finger traps, and ball bearings with shields are not dust-tight. A thin printed cover per link pair would help, not designed yet.
- Fit check: no collision at 9 openings for these parts alone. The drive is not in it.

## 10. What the numbers leave out
The machining price without a quote, the preload in printed blocks, Loctite 641 near open shields, and the flex and play of the drive.
