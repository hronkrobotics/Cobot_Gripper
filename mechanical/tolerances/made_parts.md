# Every made part on its own

> **Status: CAD and design complete, initial prototyping underway.** Everything on this page is calculated, nothing here is measured on our parts.

This page looks at each part that we print or order, feature by feature. Can the way it is made give the size that the fit needs? The limits come from [process.json](process.json), the dimensions from the CAD scripts. The page is written by [made_parts.py](made_parts.py), so every number in it comes from that calculation. The table with all sizes is [made_parts.csv](made_parts.csv). What we decided from all pages: [README.md](README.md).

95 features: 34 are fine, 45 are fine with a check while building, 5 need the mark on their metal drawing, and 11 got a new size because of this page. The CAD has all the new sizes. The tables show both: state 1 and state 2 are calculated with the old size, and the last column says what the new one gives.

## What matters most

1. The Knuckle Seat was 26.5 high, that is 132.5 layers. Our slicer goes up: a test with our own settings gave 26.6. Then 18 of 100 places (four in a hand) are too tight. With 26.4, 132 full layers, it is 0.21. Another slicer may round down, 26.4 is right for both.
2. The pockets for the steel sleeves of OLGA Link print lying down, no slicer setting corrects that. Floor and roof are whole layers, 7.4 apart, the slanted sides were only 7.25 apart and have steps. 7.8 of 100 sleeves did not go in, up to 38 of 100 hands needed a file. With 7.35 it is 1.1 of 100 sleeves. That makes only the slanted sides wider: floor and roof stay where they are, we looked at the machine file of both.
3. The sheet of the Foot Strips may be 0.15 thicker than drawn, and the pocket left 0.05 for that and the glue. 56 of 100 strips stood out. With a pocket 3.15 deep it is 7.1. All four strips come from one sheet, so usually all four are too thick or none. [body_foot.md](body_foot.md) allows 0.05 to stand out and has the same change.
4. The insert holes in the lugs of the rear door lie in the print, but were drawn 4.0 like upright ones. 20 of 100 melted more plastic than the thin lug should take. With 4.1 it is 3.9.
5. The lever plate touched the side wall of its bed in 21 of 100 arms. With the wall 0.15 lower, on a full layer, it is 0.09.
6. Cam Disc and Hub have a mark of dia 0.1 on their drawings for the place of their three motor screws. Without it the general rule of the shop counts, and 10 of 100 cams and 13 of 100 hubs have a screw that does not sit right. With the mark it is 0.16 and 0.16. So send the drawing with the 3D file. Protolabs, another shop, publishes +/-0.05 for holes cut from one side. JLCCNC publishes no figure for the place, so ask before you pay.
7. The countersinks of the Jaw for the rail blocks have the same mark. Without it 1.3 of 100 groups are too far off, with it under 0.003.
8. The lower end of the sector of OLGA Iris was only 0.02 thinner than the ring of its bearing. 38 of 100 did not fit, nearly all of them were too thick, and up to 76 of 100 hands needed sandpaper. With 14.94 it is 16 of 100 ends and up to 41 of 100 hands.
9. The soft sleeve of OLGA Iris sits on a steel core that is up to 0.22 thinner than its name, and TPU comes out up to 0.3 off. The sleeve was stretched by 0.2 only, so 35 of 100 sat loose, and nobody can correct that by hand. With a hole of 9.6 it is 1.3.
10. The two bearing seats and the neck of the arm of OLGA Iris got 0.02 to 0.04 more air. 15 to 20 of 100 missed their need after the coupon, now it is 5.6 to 14. Sandpaper corrects the rest, see [iris_fits.md](iris_fits.md).

![Share of the pieces outside, for the worst features](results/made_parts_share.png)

The next picture shows the sizes that were changed, with the old and the new size.

![The changes, before and after](results/made_parts_changes.png)

## How the prints lie

- **Heights are whole layers of 0.2.** We sliced eight parts with our own settings and read the heights in the machine file. A height exactly in the middle of a layer went up (Knuckle 26.5 to 26.6, cheek of the shells 6.5 to 6.6), only the Rear Door went down (2.7 to 2.6). So avoid such heights where a fit depends on them.
- **Upright holes** come out about 0.2 too small. The coupon and the slicer repair that. Do not add it in the CAD as well.
- **Lying holes** come out between 0.40 smaller and 0.16 larger, the roof sags. No setting repairs that. The figure comes from round holes. A flat roof lies on a whole layer, its side walls are as good as other walls. The lying holes are those of the arms, the lugs of the rear door, the USB side and the board posts of OLGA Rail. Drill, file or sand them.
- **Elephant foot.** Three fits open on the bed: the insert hole of the Spring Plug (the insert melts the edge away), and the pin holes and the key slot of the Knuckle Seat. Drill the pin holes and cut the ridge of the first layer out of the slot with a knife. Ring, door and shells have a chamfer there.
- **Thin walls.** The slicer changes the width of its lines, so walls that are not a multiple of 0.42 are closed. The thinnest we looked at are the lip of the front shell (0.95) and the cover of the levers (1.4). They carry nothing.
- **TPU parts** are 0.3 off at most. All of them are soft and can be trimmed, no change.

## All features: OLGA Link

Gap in mm unless the text says otherwise, minus = press. "Usual" holds 99.73 of 100 pieces. State 1 is as printed or as drawn, state 2 after the coupon, the drill or the new mark (see the csv). For groups of screws the number is how far the worst screw is off, minus means that the thread still has play.

| Part | Feature | Need | Drawn | Worst case, state 2 | Usual, state 1 | Usual, state 2 | Outside 1, % | Outside 2, % | Mostly from | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| Inner and Outer Arm | hole for the 8 mm pins | 0.02 to 0.15 | 0.00 | -0.05 to 0.16 | -0.24 to 0.32 | -0.04 to 0.16 | 54 | 12 | hole for the 8 mm pins 100 % | fine with a check while building |
| Inner and Outer Arm | seat of the 695 bearing | 0.02 to 0.2 | 0.20 | 0.00 to 0.31 | -0.11 to 0.18 | 0.00 to 0.28 | 35 | 16 | side walls a 82 % | fine with a check while building |
| Inner Arm | six-sided pocket for the M4 sleeve | 0 to 0.5 | 0.25 | -0.28 to 0.58 | -0.23 to 0.26 | -0.12 to 0.35 | 42 | 7.8 | sleeve, 7 across flats 70 % | changed in the CAD: pocket 7.35 across flats, then 1.1 % |
| Inner Arm | depth of the sleeve pocket | -0.05 to 0.4 | 0.05 | -0.30 to 0.40 | -0.18 to 0.45 | -0.20 to 0.30 | 5.9 | 11 | sleeve, 8.0 long 64 % | fine with a check while building |
| Inner Arm | bed of the lever plate, wall beside the shank | 0 or more | 0.10 | -0.37 to 0.51 | -0.19 to 0.33 | -0.19 to 0.33 | 21 | 21 | shank of the lever plate, 7.1 from the pin 60 % | changed in the CAD: wall at 7.40 = 8 full layers from the bed, then 0.09 % |
| Knuckle Seat | height, between the bearings of an arm tip | 0.02 to 0.6 | 0.10 | -0.59 to 0.79 | -0.34 to 0.28 | -0.18 to 0.39 | 64 | 18 | height, between the bearings of an arm tip 57 % | changed in the CAD: height 26.4 = 132 full layers, then 0.21 % |
| Knuckle Seat | holes for the 5 mm pins | 0.01 to 0.15 | 0.00 | -0.05 to 0.16 | -0.28 to -0.03 | -0.04 to 0.16 | 100 | 7.8 | holes for the 5 mm pins 100 % | fine with a check while building |
| Knuckle Seat | slot for the M5 flange nut | 0.05 to 0.6 | 0.31 | -0.00 to 0.52 | -0.05 to 0.34 | 0.08 to 0.44 | 7.9 | 0.01 | slot for the M5 flange nut 65 % | fine with a check while building |
| Knuckle Seat | slot for the key of the finger | 0 to 0.2 | 0.15 | -0.20 to 0.40 | -0.39 to 0.19 | -0.10 to 0.31 | 79 | 16 | slot for the key of the finger 50 % | fine with a check while building |
| Lever Cover | skin, upright wall | 1.2 or more | 1.40 | 1.25 to 1.55 | 1.26 to 1.71 | 1.25 to 1.55 | under 0.003 | 0.00 | skin, upright wall 100 % | fine |
| Spring Post | lower face of the lugs, over the bed | 37.2 to 38 | 37.60 | 37.45 to 37.90 | 37.47 to 37.85 | 37.47 to 37.85 | under 0.003 | under 0.003 | lower face of the lugs, over the bed 100 % | fine |
| Spring Tube | bore for the post 13.5 | 0.15 to 1 | 0.70 | 0.40 to 0.95 | 0.13 to 0.69 | 0.47 to 0.85 | 0.30 | under 0.003 | post 13.5, printed 59 % | fine |
| Spring Tube | outside, in the spring | 0.05 or more | 0.79 | 0.13 to 1.45 | 0.14 to 1.29 | 0.26 to 1.33 | 0.03 | 0.00 | spring inside, 24.77 less two wires 92 % | fine |
| Pin Cap | disc in the pocket 8.0 of the arm | -0.6 to 0.3 | 0.00 | -0.70 to 0.46 | -0.52 to 0.29 | -0.52 to 0.29 | 0.12 | 0.12 | disc in the pocket 8.0 of the arm 53 % | fine |
| Front and Back Shell | seat of the 688 bearing | 0.02 to 0.15 | 0.10 | -0.05 to 0.21 | -0.23 to 0.03 | -0.03 to 0.18 | 99 | 18 | seat of the 688 bearing 100 % | fine with a check while building |
| Front and Back Shell | depth of the 688 seat | -0.25 to 0.5 | 0.20 | 0.08 to 0.44 | 0.13 to 0.39 | 0.13 to 0.39 | under 0.003 | under 0.003 | depth of the 688 seat 80 % | changed in the CAD: seat 4.90: its floor lies on a full layer, the arms get less end play (link_arms.md), then under 0.003 % |
| Front Shell | skin in front of the inner pins | 0.55 or more | 0.80 | 0.71 to 0.89 | 0.71 to 0.89 | 0.71 to 0.89 | under 0.003 | under 0.003 | skin in front of the inner pins 100 % | fine |
| Front Shell | shoulder post in the ribs of its socket | -0.35 to 0.03 | -0.10 | -0.40 to 0.15 | -0.64 to -0.06 | -0.33 to 0.05 | 46 | 0.50 | shoulder post in the ribs of its socket 59 % | fine with a check while building |
| Front Shell | lip along the parting line, room for it | 0 to 0.6 | 0.25 | 0.09 to 0.41 | 0.07 to 0.43 | 0.14 to 0.36 | under 0.003 | under 0.003 | lip along the parting line, room for it 50 % | fine |
| Front Shell | lip, upright wall | 0.7 or more | 0.95 | 0.80 to 1.10 | 0.81 to 1.27 | 0.80 to 1.10 | under 0.003 | under 0.003 | lip, upright wall 100 % | fine |
| Back Shell | three holes for the inserts of the motor plate | 0.5 to 0.95 | 0.70 | 0.57 to 0.95 | 0.79 to 1.10 | 0.63 to 0.90 | 50 | under 0.003 | three holes for the inserts of the motor plate 89 % | fine |
| Rear Door | width in its opening | 0.05 to 0.9 | 0.50 | -0.05 to 1.00 | -0.11 to 0.61 | 0.21 to 0.72 | 5.0 | under 0.003 | width in its opening 33 % | fine with a check while building |
| Rear Door | lug, hole for the M3 insert | 0.5 to 0.9 | 0.70 | 0.49 to 1.15 | 0.54 to 1.11 | 0.54 to 1.11 | 20 | 20 | lug, hole for the M3 insert 97 % | changed in the CAD: hole 4.1, like the Nose of OLGA Rail, then 3.9 % |
| Rim Guard | height between the two shells | 0 or more | 0.40 | -0.05 to 0.85 | 0.09 to 0.88 | 0.07 to 0.73 | 0.02 | 0.03 | height between the two shells 80 % | fine |
| Cam Trial (tool) | boss in the motor recess 15.0 | 0 to 0.25 | 0.10 | -0.10 to 0.30 | -0.30 to 0.33 | -0.06 to 0.26 | 45 | 3.1 | boss in the motor recess 15.0 90 % | fine with a check while building |
| Cam Trial (tool) | groove for the roller | 0.05 to 0.45 | 0.30 | 0.15 to 0.41 | -0.01 to 0.28 | 0.17 to 0.38 | 5.9 | under 0.003 | groove for the roller 100 % | fine with a check while building |
| Arm Jig (tool) | depth of the holes for the rear pins | 5.7 to 6 | 5.80 | 5.68 to 5.92 | 5.68 to 5.92 | 5.68 to 5.92 | 0.59 | 0.59 | depth of the holes for the rear pins 100 % | fine with a check while building |
| Pin Gauge (tool) | notch 0.30 | 0.2 to 0.4 | 0.30 | 0.15 to 0.45 | 0.16 to 0.61 | 0.15 to 0.45 | 42 | 4.5 | notch 0.30 100 % | fine with a check while building |
| Spring Block (tool) | width | 76.5 to 87 | 79.00 | 78.61 to 79.19 | 78.68 to 79.24 | 78.71 to 79.10 | under 0.003 | under 0.003 | width 54 % | fine |
| Cam Disc | three countersunk holes 2.8 on circle 27, place | 0.1 or less | 0.00 | -0.10 to 0.28 | -0.07 to 0.20 | -0.08 to 0.10 | 10 | 0.16 | play of the thread 54 % | mark on the drawing: position dia 0.1 to the boss |
| Motor Plate | three countersunk M2.5 on circle 47.5 | 0.1 or less | 0.00 | -0.10 to 0.42 | -0.08 to 0.17 | -0.08 to 0.17 | 3.5 | 3.5 | radius of the partner circle 37 % | fine with a check while building |
| Motor Plate | three countersunk M3 over the inserts of the Back Shell | 0.2 or less | 0.00 | -0.10 to 0.62 | -0.07 to 0.23 | -0.07 to 0.21 | 0.70 | 0.31 | play of the thread 25 % | fine with a check while building |
| Cam Disc | boss in the motor recess | 0.03 to 0.2 | 0.10 | 0.05 to 0.20 | 0.00 to 0.15 | 0.07 to 0.18 | 2.7 | 0.00 | recess, measured 80 % | fine with a check while building |
| Cam Disc | finished groove | 0.01 to 0.13 | 0.10 | 0.04 to 0.12 | 0.04 to 0.12 | 0.05 to 0.11 | 0.01 | under 0.003 | finished groove 66 % | fine |
| Lever Plate | hole for the 8 mm pin | 0.01 to 0.1 | 0.00 | 0.01 to 0.06 | 0.01 to 0.05 | 0.02 to 0.06 | 0.21 | under 0.003 | hole for the 8 mm pin 95 % | fine |
| Lever Plate | hole for the 5 mm pin | 0.01 to 0.1 | 0.00 | 0.01 to 0.06 | 0.01 to 0.05 | 0.02 to 0.06 | 0.44 | 0.00 | hole for the 5 mm pin 96 % | mark on the drawing: +0.01/+0.05 |
| Motor Plate | flat | 0.11 or less | 0.00 | 0.00 to 0.10 | 0.00 to 0.45 | 0.00 to 0.10 | 76 | under 0.003 | flat 100 % | fine with a check while building |

## All features: OLGA Rail

Gap in mm unless the text says otherwise, minus = press. "Usual" holds 99.73 of 100 pieces. State 1 is as printed or as drawn, state 2 after the coupon, the drill or the new mark (see the csv). For groups of screws the number is how far the worst screw is off, minus means that the thread still has play.

| Part | Feature | Need | Drawn | Worst case, state 2 | Usual, state 1 | Usual, state 2 | Outside 1, % | Outside 2, % | Mostly from | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| Front and Back Shell | flatness of the rail seat | 0.035 or less | 0.00 | 0.00 to 0.10 | 0.01 to 0.42 | 0.00 to 0.09 | 94 | 59 | flatness of the rail seat 100 % | fine with a check while building |
| Front and Back Shell | groove for the rail 9.0 | 0.02 to 0.35 | 0.25 | 0.05 to 0.40 | -0.07 to 0.24 | 0.10 to 0.34 | 14 | 0.03 | groove for the rail 9.0 86 % | fine with a check while building |
| Front and Back Shell | holes for the rail inserts | 0.5 to 0.95 | 0.70 | 0.57 to 0.95 | 0.79 to 1.10 | 0.63 to 0.90 | 50 | under 0.003 | holes for the rail inserts 89 % | fine |
| Front and Back Shell | depth of the holes for the rail inserts | 0 to 0.35 | 0.10 | -0.12 to 0.32 | -0.06 to 0.26 | -0.06 to 0.26 | 2.7 | 2.7 | depth of the holes for the rail inserts 59 % | fine with a check while building |
| Front and Back Shell | plastic behind the rail inserts | 1.2 or more | 1.40 | 1.31 to 1.49 | 1.31 to 1.49 | 1.31 to 1.49 | under 0.003 | under 0.003 | plastic behind the rail inserts 100 % | fine |
| Front and Back Shell | holes for the dowels 3 m6 | -0.08 to 0.12 | 0.00 | -0.06 to 0.15 | -0.40 to -0.11 | -0.05 to 0.14 | 100 | 1.3 | holes for the dowels 3 m6 100 % | fine with a check while building |
| Front and Back Shell | slot for the M3 nut | 0.05 to 0.6 | 0.34 | 0.10 to 0.53 | -0.01 to 0.36 | 0.16 to 0.45 | 2.4 | under 0.003 | slot for the M3 nut 66 % | fine |
| Front and Back Shell | holes for the M2 screws of the board | 1.6 to 1.85 | 1.70 | 1.65 to 1.85 | 1.30 to 1.86 | 1.65 to 1.85 | 59 | 0.13 | holes for the M2 screws of the board 100 % | fine with a check while building |
| Nose | holes for the two inserts | 0.4 to 0.9 | 0.60 | 0.39 to 1.05 | 0.44 to 1.01 | 0.44 to 1.01 | 2.8 | 2.8 | holes for the two inserts 97 % | fine with a check while building |
| Spring Plug | hole for the insert, open on the bed | 0.5 to 0.95 | 0.70 | 0.57 to 0.95 | 0.80 to 1.10 | 0.63 to 0.90 | 50 | under 0.003 | hole for the insert, open on the bed 89 % | fine with a check while building |
| Spring Plug | thick core in the spring | -0.3 to 0.4 | 0.01 | -0.34 to 0.36 | -0.39 to 0.24 | -0.24 to 0.26 | 1.9 | 0.02 | spring inside, 12.70 less two wires 64 % | fine with a check while building |
| Spring Plug | thin core in the spring | -0.3 to 0.4 | -0.03 | -0.38 to 0.32 | -0.43 to 0.21 | -0.28 to 0.22 | 4.7 | 0.06 | spring inside, 7.95 less two wires 64 % | fine with a check while building |
| Stop Closed | thickness | 1.85 to 2.15 | 2.00 | 1.85 to 2.15 | 1.85 to 2.15 | 1.85 to 2.15 | 0.30 | 0.30 | thickness 100 % | fine |
| Stop Open | thickness | 1.3 to 1.9 | 1.60 | 1.45 to 1.75 | 1.45 to 1.75 | 1.45 to 1.75 | under 0.003 | under 0.003 | thickness 100 % | fine |
| Rack Gauge (tool) | thickness | 2.92 to 2.98 | 3.00 | 2.85 to 3.15 | 2.85 to 3.15 | 2.85 to 3.15 | 71 | 71 | thickness 100 % | fine with a check while building |
| Hub | three countersunk holes 2.8 on circle 27, place | 0.1 or less | 0.00 | -0.10 to 0.28 | -0.07 to 0.21 | -0.08 to 0.10 | 13 | 0.16 | play of the thread 54 % | mark on the drawing: position dia 0.1 to the boss |
| Motor Plate | three countersunk M2.5 on circle 47.5 | 0.1 or less | 0.00 | -0.10 to 0.42 | -0.08 to 0.17 | -0.08 to 0.17 | 3.5 | 3.5 | radius of the partner circle 37 % | fine with a check while building |
| Hub | stem in the bore of the gear 12 H7 | 0.01 to 0.12 | 0.04 | 0.02 to 0.08 | 0.03 to 0.07 | 0.03 to 0.07 | under 0.003 | under 0.003 | stem in the bore of the gear 12 H7 83 % | fine |
| Hub | boss in the motor recess | 0.01 to 0.12 | 0.06 | -0.01 to 0.13 | -0.14 to 0.26 | 0.01 to 0.11 | 42 | 0.29 | recess 15.0 86 % | fine with a check while building |
| Jaw | four countersinks of a block, place | 0.1 or less | 0.00 | -0.10 to 0.20 | -0.07 to 0.13 | -0.08 to 0.05 | 1.3 | under 0.003 | play of the thread 82 % | mark on the drawing: position dia 0.1 inside each group of four |
| Jaw | three threads for the rack, place | 0.25 or less | 0.00 | 0.00 to 0.28 | 0.01 to 0.24 | 0.00 to 0.11 | 0.07 | under 0.003 | partner 2 x 10 % | fine |
| Motor Plate | flat | 0.11 or less | 0.00 | 0.00 to 0.10 | 0.00 to 0.45 | 0.00 to 0.10 | 76 | under 0.003 | flat 100 % | fine with a check while building |
| Deck | flat | 0.35 or less | 0.00 | 0.00 to 0.30 | 0.00 to 1.13 | 0.00 to 0.30 | 69 | under 0.003 | flat 100 % | fine with a check while building |

## All features: OLGA Iris

Gap in mm unless the text says otherwise, minus = press. "Usual" holds 99.73 of 100 pieces. State 1 is as printed or as drawn, state 2 after the coupon, the drill or the new mark (see the csv). For groups of screws the number is how far the worst screw is off, minus means that the thread still has play.

| Part | Feature | Need | Drawn | Worst case, state 2 | Usual, state 1 | Usual, state 2 | Outside 1, % | Outside 2, % | Mostly from | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| Arm | neck in the 6805 bearing | 0 to 0.15 | 0.05 | -0.11 to 0.20 | -0.27 to 0.18 | -0.11 to 0.19 | 64 | 20 | neck in the 6805 bearing 100 % | changed in the CAD: neck 24.91, then 14 % |
| Arm | ribs in the grooves of the sector | 0.02 to 0.35 | 0.20 | -0.15 to 0.45 | -0.35 to 0.24 | -0.06 to 0.35 | 70 | 3.5 | groove of the sector, 5.2 50 % | fine with a check while building |
| Arm and Sector | hexagon pocket for the steel core of a pivot | 0 to 0.35 | 0.10 | -0.05 to 0.42 | -0.15 to 0.24 | 0.01 to 0.33 | 24 | 0.09 | hexagon pocket for the steel core of a pivot 56 % | fine with a check while building |
| Arm | socket for the steel core of a finger | 0 to 0.5 | 0.10 | -0.05 to 0.42 | -0.15 to 0.24 | 0.01 to 0.33 | 24 | 0.05 | socket for the steel core of a finger 56 % | fine with a check while building |
| Sector | lower end in the 6802 bearing | 0 to 0.15 | 0.02 | -0.14 to 0.17 | -0.30 to 0.15 | -0.13 to 0.17 | 74 | 38 | lower end in the 6802 bearing 100 % | changed in the CAD: lower end 14.94, then 16 % |
| Sector | groove for the upper leg of the spring | 0.1 to 0.9 | 0.57 | 0.34 to 0.70 | 0.25 to 0.55 | 0.39 to 0.65 | under 0.003 | under 0.003 | groove for the upper leg of the spring 96 % | fine |
| Sector and Body | hole for the drill that holds a wound spring | 0.05 to 0.6 | 0.20 | 0.15 to 0.36 | -0.13 to 0.13 | 0.16 to 0.36 | 78 | under 0.003 | hole for the drill that holds a wound spring 100 % | fine with a check while building |
| Crown | seat of the 6805 bearing | 0.02 to 0.15 | 0.10 | -0.05 to 0.21 | -0.23 to 0.03 | -0.03 to 0.18 | 99 | 17 | seat of the 6805 bearing 100 % | changed in the CAD: seat 37.12, then 12 % |
| Body | seat of the 6802 bearing | 0.02 to 0.2 | 0.10 | -0.05 to 0.21 | -0.23 to 0.03 | -0.03 to 0.18 | 99 | 15 | seat of the 6802 bearing 100 % | changed in the CAD: seat 24.12, then 5.6 % |
| Body | holes for the three long M4 inserts | 0.5 to 0.95 | 0.70 | 0.55 to 0.90 | 0.76 to 1.04 | 0.62 to 0.85 | 19 | under 0.003 | holes for the three long M4 inserts 86 % | fine |
| Body | holes for the four M3 inserts of the motor plate | 0.5 to 0.95 | 0.70 | 0.57 to 0.95 | 0.80 to 1.10 | 0.63 to 0.90 | 50 | under 0.003 | holes for the four M3 inserts of the motor plate 89 % | fine |
| Body | holes for the M2 screws of the board | 1.6 to 1.85 | 1.70 | 1.65 to 1.85 | 1.37 to 1.63 | 1.65 to 1.85 | 98 | 0.13 | holes for the M2 screws of the board 100 % | fine with a check while building |
| Stop Pad | neck in the slot of the crown | -0.3 to 0.7 | 0.20 | -0.25 to 0.60 | -0.31 to 0.38 | -0.16 to 0.48 | 0.17 | under 0.003 | neck in the slot of the crown 85 % | fine |
| Finger Sleeve | hexagon hole on the steel core, stretched by | 0.05 to 0.6 | 0.20 | -0.32 to 0.50 | -0.23 to 0.41 | -0.23 to 0.41 | 35 | 35 | hexagon hole on the steel core, stretched by 88 % | changed in the CAD: hole 9.6 across flats, then 1.3 % |
| Motor Plate | three countersunk M2.5 on circle 47.5 | 0.1 or less | 0.00 | -0.10 to 0.42 | -0.08 to 0.17 | -0.08 to 0.17 | 3.5 | 3.5 | radius of the partner circle 37 % | fine with a check while building |
| Hub | three countersunk holes 2.8 on circle 27, place | 0.1 or less | 0.00 | -0.10 to 0.28 | -0.08 to 0.10 | -0.08 to 0.10 | 0.16 | 0.16 | play of the thread 54 % | fine |
| Hub | stem in the bore of the gear 12 H7 | 0.01 to 0.12 | 0.04 | 0.02 to 0.07 | 0.02 to 0.07 | 0.02 to 0.07 | under 0.003 | under 0.003 | stem in the bore of the gear 12 H7 83 % | fine |
| Hub | boss in the motor recess | 0.01 to 0.12 | 0.06 | -0.01 to 0.13 | -0.14 to 0.26 | 0.01 to 0.11 | 42 | 0.29 | recess 15.0 86 % | fine with a check while building |
| Motor Plate | four holes 3.4 over the inserts of the Body | 0.23 or less | 0.00 | 0.00 to 0.59 | 0.02 to 0.22 | 0.02 to 0.22 | 0.08 | 0.08 | partner 4 x 5 % | fine |
| Motor Plate | flat | 0.11 or less | 0.00 | 0.00 to 0.10 | 0.00 to 0.45 | 0.00 to 0.10 | 76 | under 0.003 | flat 100 % | fine with a check while building |

## All features: parts that hands share

Gap in mm unless the text says otherwise, minus = press. "Usual" holds 99.73 of 100 pieces. State 1 is as printed or as drawn, state 2 after the coupon, the drill or the new mark (see the csv). For groups of screws the number is how far the worst screw is off, minus means that the thread still has play.

| Part | Feature | Need | Drawn | Worst case, state 2 | Usual, state 1 | Usual, state 2 | Outside 1, % | Outside 2, % | Mostly from | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| Shells | pocket of the foot for the Robot Plate, long side | 0 to 0.6 | 0.40 | -0.06 to 0.64 | -0.11 to 0.36 | 0.08 to 0.47 | 5.4 | under 0.003 | pocket of the foot for the Robot Plate, long side 38 % | fine with a check while building |
| Shells | Foot Strip, how much it stands out | -0.4 to 0 | -0.05 | -0.26 to 0.28 | -0.24 to 0.18 | -0.17 to 0.19 | 34 | 56 | Foot Strip, 3.0 sheet 67 % | changed in the CAD: pocket 3.15 deep (body_foot.md also makes it 0.1 longer), then 7.1 % |
| Shells | USB window, room for the soft plug | -0.6 to 0.5 | 0.10 | -0.60 to 0.56 | -0.43 to 0.39 | -0.43 to 0.39 | 0.01 | 0.01 | plug of the USB Flap, TPU 53 % | fine |
| Shells | hole for the anchor of the USB Flap | -0.3 to 1 | 0.40 | -0.30 to 0.86 | -0.14 to 0.70 | -0.14 to 0.70 | 0.00 | 0.00 | neck 3.0, TPU 53 % | fine |
| Shells | room for the board between ribs and rails | -0.25 to 0.2 | 0.00 | -0.31 to 0.26 | -0.39 to 0.07 | -0.24 to 0.16 | 13 | 0.09 | board 1.6 62 % | fine with a check while building |
| Centring Ring | outside, in the robot recess 31.5 H7 | 0 to 0.35 | 0.10 | -0.07 to 0.37 | -0.17 to 0.31 | -0.01 to 0.31 | 21 | 0.24 | outside, in the robot recess 31.5 H7 88 % | fine with a check while building |
| Centring Ring 80 (UR20, UR30) | outside, in the robot recess 50 | 0 to 0.4 | 0.10 | -0.07 to 0.42 | -0.15 to 0.35 | 0.00 to 0.34 | 14 | 0.13 | outside, in the robot recess 50 74 % | fine with a check while building |
| Cable Grommet | disc in the counterbore 12.2 | -0.4 to 0.6 | 0.20 | -0.25 to 0.60 | -0.34 to 0.34 | -0.17 to 0.49 | 0.02 | 0.00 | disc in the counterbore 12.2 85 % | fine |
| TPU Pad 62 | ribs in the grooves of the finger | -0.1 to 0.55 | 0.24 | -0.21 to 0.64 | -0.26 to 0.42 | -0.12 to 0.52 | 6.1 | 0.30 | ribs in the grooves of the finger 85 % | fine with a check while building |
| Hard Finger 62 | key in the milled groove of the Jaw (Rail) | 0 to 0.25 | 0.17 | -0.00 to 0.35 | -0.14 to 0.31 | 0.02 to 0.33 | 20 | 6.9 | key in the milled groove of the Jaw (Rail) 97 % | fine with a check while building |
| Robot Plate | four holes 6.6 for the M6 | 0.3 or less | 0.00 | 0.00 to 0.20 | 0.02 to 0.23 | 0.01 to 0.08 | under 0.003 | under 0.003 | radius of the partner circle 35 % | fine |
| UR Adapter | six holes 9.0 for the M8 | 0.5 or less | 0.00 | 0.00 to 0.28 | 0.07 to 0.36 | 0.02 to 0.10 | under 0.003 | under 0.003 | radius of the partner circle 23 % | fine |
| UR Adapter | slot 8.08 for the 8 mm dowel | 0.03 to 0.15 | 0.08 | 0.07 to 0.12 | 0.07 to 0.12 | 0.07 to 0.12 | under 0.003 | under 0.003 | slot 8.08 for the 8 mm dowel 97 % | fine |
| Robot Plate | dowel hole, distance from the middle 25.0 | -0.15 to 0.15 | 0.00 | -0.10 to 0.10 | -0.21 to 0.21 | -0.07 to 0.07 | 2.9 | under 0.003 | dowel hole, distance from the middle 25.0 51 % | mark on the drawing: 25.00 +/-0.05 from the middle of 31.6 |
| Robot Plate | dowel hole 6 H7 | -0.016 to 0.01 | 0.00 | -0.01 to 0.01 | -0.01 to 0.00 | -0.01 to 0.00 | under 0.003 | under 0.003 | dowel hole 6 H7 64 % | fine |

## What the builder has to do

- Inner and Outer Arm, hole for the 8 mm pins. Turn the 8 mm drill through front and rear hole in one pass, twice. The pin must slide in by hand.
- Inner and Outer Arm, seat of the 695 bearing. Try a bearing in every seat before the glue. If it is tight, sand the roof (the side that was up in the print) with 120 paper round a 12 mm rod. A little loose is fine, the epoxy fills it.
- Inner Arm, six-sided pocket for the M4 sleeve. Try all six sleeves. If one does not slide in, file the slanted sides first, then the roof of the pocket.
- Inner Arm, depth of the sleeve pocket. Lay the lever plate on its bed. If it rocks, file the sleeve that stands out.
- Inner Arm, bed of the lever plate, wall beside the shank. Try the plate dry before the sleeves are glued. Sand the bed, not the plate.
- Knuckle Seat, height, between the bearings of an arm tip. Try every knuckle with its shim dry between the bearings. Tight: sand the flat side. More than 0.6 of air: a ring of paper beside the shim. The parts list has no 5 x 7 x 0.1 shim.
- Knuckle Seat, holes for the 5 mm pins. Turn the 5.0 drill through by hand, both holes in one go.
- Knuckle Seat, slot for the M5 flange nut. Tight: file the sides of the slot. The nut must lie flat with its flange against the plastic.
- Knuckle Seat, slot for the key of the finger. Cut the ridge of the first layer out of the slot with a knife. Then file the key until it goes in without force. Never file the slot.
- Spring Tube, outside, in the spring. Try the spring on the tube before the first use. Sand the tube if it sticks.
- Pin Cap, disc in the pocket 8.0 of the arm. Trim it with a knife if it is too large.
- Front and Back Shell, seat of the 688 bearing. Tune the slicer with the ring row of the coupon until the bearing drops into 16.10 with a push of the thumbs. Then try all eight seats before the glue and sand the tight ones.
- Front Shell, shoulder post in the ribs of its socket. Scrape the ribs if the shells do not close by hand.
- Front Shell, lip, upright wall. Look at the first print: the lip must have no gap between its lines.
- Rear Door, width in its opening. Sand the edge of the door, never pull it in with the screws.
- Rear Door, lug, hole for the M3 insert. Slowly, 250 °C at most. Sand off a bulge.
- Shells, pocket of the foot for the Robot Plate, long side. Try the plate before the shells are glued or screwed. Sand the pocket if it sticks.
- Shells, Foot Strip, how much it stands out. Measure the strips. Put the thickest where they are not seen, file what stands out.
- Shells, USB window, room for the soft plug. Trim the soft part with a knife.
- Shells, hole for the anchor of the USB Flap. Open it to 3.6 with a drill if the head does not go through.
- Shells, room for the board between ribs and rails. File the ribs until the bare board goes in with a push of the thumb.
- Centring Ring, outside, in the robot recess 31.5 H7. Sand it until it goes into the robot by hand. Never press it in.
- Centring Ring 80 (UR20, UR30), outside, in the robot recess 50. Sand it until it goes in by hand.
- TPU Pad 62, ribs in the grooves of the finger. Tight: a drop of soap water. Loose: a thin drop of super glue at the lower end.
- Hard Finger 62, key in the milled groove of the Jaw (Rail). Tight: file the key. Loose: one strip of thin tape on one side of the key.
- Front and Back Shell, flatness of the rail seat. Steel ruler on edge, sand the high spots, foil 0.015 under the low ones, then the block test.
- Front and Back Shell, groove for the rail 9.0. Push the rail against the wall toward the fingertips.
- Front and Back Shell, depth of the holes for the rail inserts. Push the last 0.2 with a cold bar, check with a steel ruler.
- Front and Back Shell, holes for the dowels 3 m6. Turn a 3.0 drill in by hand, 6 deep. Without it the press is too hard and the wall can crack.
- Front and Back Shell, holes for the M2 screws of the board. Turn a 1.7 drill through by hand, 6 deep, before the first screw.
- Nose, holes for the two inserts. Slowly, 240 °C. Print one spare Nose.
- Spring Plug, hole for the insert, open on the bed. Cut the ring of the first layer out with a knife.
- Spring Plug, thick core in the spring. Clean the ridge with a file until the spring turns on by hand.
- Stop Closed, thickness. Measure it. If the closed pads do not hold a strip of paper, sand it, not below 1.9.
- Arm, neck in the 6805 bearing. Sand the neck until it slides into its bearing by hand.
- Arm, ribs in the grooves of the sector. Scrape the sides of the ribs until the arm drops onto its sector.
- Arm and Sector, hexagon pocket for the steel core of a pivot. File the flats of the pocket if the steel does not go in.
- Arm, socket for the steel core of a finger. Try the steel dry. File the flats of the socket until it goes in by hand, with room for the glue.
- Sector, lower end in the 6802 bearing. Sand the end until the bearing slides on without force.
- Sector and Body, hole for the drill that holds a wound spring. Turn a 3.2 drill through by hand, in the body and in each sector.
- Crown, seat of the 6805 bearing. Try each bearing dry before the glue. Sand the seat if it sticks.
- Body, seat of the 6802 bearing. The bearing must spring back when it is pushed down. Sand the seat if it sticks.
- Stop Pad, neck in the slot of the crown. Trim it with a knife if it is too thick.
- Finger Sleeve, hexagon hole on the steel core, stretched by. Pull at each sleeve. One that turns or comes off by hand is printed again with a smaller hole.
- Cam Trial (tool), boss in the motor recess 15.0. Sand the boss until it drops in without force.
- Cam Trial (tool), groove for the roller. Sand the walls where the roller sticks.
- Arm Jig (tool), depth of the holes for the rear pins. Measure the two holes with the depth rod of a caliper, they should be 5.85. Too deep: foil into the hole. Too shallow: foil under the arm.
- Pin Gauge (tool), notch 0.30. Do not trust the print: measure the three notches with a caliper and write the real numbers on it. Or use the depth rod of the caliper alone.
- Rack Gauge (tool), thickness. Sand it to 2.95 with a caliper beside you, as step 3 says.
- Cam Disc, three countersunk holes 2.8 on circle 27, place. Start all three screws by hand before one is tight.
- Motor Plate, three countersunk M2.5 on circle 47.5. Put all three M2.5 in loose, then tighten them in turns. Cut the countersinks no deeper than drawn.
- Motor Plate, three countersunk M3 over the inserts of the Back Shell. Put all three M3 in loose, then tighten them in turns. Melt the inserts in upright.
- Cam Disc, boss in the motor recess. Measure the recess of the motor before the order.
- Cam Disc, finished groove. Roll a bearing through both grooves when the part arrives.
- Lever Plate, hole for the 8 mm pin. Clean the hole with an 8 H7 reamer or fine paper if the pin does not slide in.
- Hub, boss in the motor recess. Measure the recess first, then order the boss 0.06 smaller.
- Motor Plate, four holes 3.4 over the inserts of the Body. Put all four M3 in loose, open and close the hand five times, then tighten them in turns.
- Jaw, four countersinks of a block, place. Put all eight screws in loose, then tighten.
- Jaw, three threads for the rack, place. Start all three by hand.
- Robot Plate, dowel hole, distance from the middle 25.0. Try plate, ring and pin on the robot without screws.
- Robot Plate, dowel hole 6 H7. Published: JLCCNC names no H7. When the pin is loose, one drop of Loctite 638.
- Motor Plate, flat. Lay it on glass, a strip of paper (0.1) must not go under. Bend it flat in a vise with wood.
- Deck, flat. Bend it by hand until a ruler shows less than 0.3.

## What this page leaves out

Sums over several parts are in the pages of the drives, the guides and the foot. The needs are taken from the fit reports in `bom/fit` where there is one, the others are our estimate. Not looked at one by one: the optional camera mount, the Soft Finger and the 80 mm fingers. [body_foot.md](body_foot.md) has their main fits. Bending and wear are not in it, heat and water only at the knuckle. Shares "per hand" count every place on its own. One printer makes the same error again and again, so it can also be all or none. The limits for printed holes come from other printers and other carbon filaments, so the coupon has the last word.
