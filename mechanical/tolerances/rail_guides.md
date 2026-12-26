# Tolerances of OLGA Rail: rails, jaws and fingertips

> **Status: calculated.** Nothing is built and nothing is measured. The limits come from [process.json](process.json), the method is on the page [How the calculation works](README.md#how-the-calculation-works).

No part is exactly as drawn. This page adds up the small errors of rails, blocks, jaws and fingers and shows what is left of every gap. "Usual" holds 99.7 of 100 hands. "Outside" is the share of hands that miss the need.

**The short answer**

- **The two rails cannot fight each other.** Each jaw rides on its own rail, only the gear joins them. So the limits of HIWIN for two rails under one plate do not count here. What can jam a jaw are its own two blocks, 40 mm apart on one rail.
- **The jaws run, but a rail with preload can feel heavy.** Errors and wipers usually cost 1.50 to 9.79 N per jaw. Up to 7.9 N the hand still passes its trial with 0.3 N m. With preload 17 of 100 jaws are above that, after the changes 5. The jaw is taken as stiff here, so the real drag is lower.
- **The pads meet before the rubber stops, if you keep to step 9 of the build page.** There the springs hold both jaws on their rubber while the motor plate is loose, so the gear rolls to the right place by itself. Then the rubber comes first in only 0.02 of 100 hands. When the plate is tightened anywhere else in its play, it is 5 of 100. For the full grip on paper or thin sheet the stop must stay 0.34 mm away: 11 of 100 hands miss that, with a thinner stop 0.37.
- **A good rail may not fit between the end walls.** HIWIN lets the first hole sit 4.0 to 5.5 mm from the end. Our page accepts 4.8 to 5.2, so 62 to 73 of 100 good rails would need turning or grinding (it depends on how the real values are spread, nobody publishes that). A rail groove that is 0.8 mm longer at the end with the window solves it, with the longer end of the rail put there.

## All results

Need and results are in mm, drag in N, load in percent of the static load of the maker.

| What | Need | Drawn | As printed: usual (outside %) | Our pages today: usual (outside %) | With the changes: usual (outside %) | Worst case today | Biggest causes today | Result |
|---|---|---|---|---|---|---|---|---|
| All eight rail screws start | 0 or more | 0.29 | -0.03 to 0.25 (0.62) | 0.03 to 0.26 (0.01) | 0.03 to 0.26 (0.01) | -0.14 to 0.29 | shrinkage 50 %, insert 8 10 % | Fits |
| Rail end to the end wall | 0 or more | 0.50 | -0.86 to 0.65 (35) | -0.08 to 0.67 (0.42) | 0.02 to 1.08 (0.11) | -0.65 to 0.87 | rail length 60 %, shrinkage 24 % | Fits |
| Rail seat flat enough for HIWIN, no preload | 0.026 or less | 0.00 | 0.01 to 0.42 (97) | 0.00 to 0.09 (78) | 0.00 to 0.09 (78) | 0.00 to 0.10 | seat, 150 long 100 % | Change or check |
| Rail seat flat enough for HIWIN, preload | 0.013 or less | 0.00 | 0.01 to 0.42 (99) | 0.00 to 0.09 (96) | 0.00 to 0.09 (96) | 0.00 to 0.10 | seat, 150 long 100 % | Change or check |
| Drag of one jaw from errors and wipers | 7.9 or less | 1.50 | 1.50 to 17.89 (19) | 1.50 to 9.79 (0.69) | 1.50 to 6.53 (under 0.01) | 1.50 to 41.12 | play of the blocks 14 %, play of the M3 threads, to each side 9 % | Fits |
| Drag of one jaw from errors and wipers, rail with preload | 7.9 or less | 2.10 | 3.03 to 27.71 (60) | 2.75 to 15.60 (17) | 2.67 to 10.40 (5) | 2.10 to 60.00 | play of the M3 threads, to each side 12 %, jaw, turn of the four holes 1 4 % | Tight, check it |
| Most loaded corner of a block | 50 or less | 0.00 | 0.00 to 105.61 (18) | 0.00 to 68.92 (1) | 0.00 to 43.11 (0.02) | 0.00 to 285.54 | play of the blocks 11 %, play of the M3 threads, to each side 7 % | Fits |
| Most loaded corner of a block, rail with preload | 50 or less | 1.46 | 9.27 to 163.58 (60) | 6.89 to 114.12 (18) | 6.15 to 72.94 (5) | 1.46 to 418.77 | play of the M3 threads, to each side 10 %, jaw, turn of the four holes 1 3 % | Change or check |
| Closed stop, CAD before the small revision | 0 or more | 0.40 | - | -0.12 to 0.75 (1) | - | -1.51 to 1.77 | pad L, thickness 12 %, pad R, thickness 12 % | Tight, check it |
| Closed stop, room left when the pads touch | 0 or more | 0.60 | 0.06 to 1.01 (0.03) | 0.08 to 0.95 (0.02) | 0.30 to 1.16 (under 0.01) | -1.31 to 1.97 | pad L, thickness 12 %, pad R, thickness 12 % | Fits |
| Closed stop, room for the full grip of 80 N | 0.34 or more | 0.60 | 0.06 to 1.01 (11) | 0.08 to 0.95 (11) | 0.30 to 1.16 (0.37) | -1.31 to 1.97 | pad L, thickness 12 %, pad R, thickness 12 % | Tight, check it |
| Middle of the closed fingers against the body | -0.5 to 0.5 | 0.00 | -0.43 to 0.43 (0.04) | -0.39 to 0.39 (under 0.01) | -0.40 to 0.40 (0.01) | -1.40 to 1.40 | pad L, thickness 14 %, pad R, thickness 14 % | Fits |
| Block to the closed corner, no fingers | 0 or more | 0.90 | 0.50 to 1.30 (under 0.01) | 0.50 to 1.30 (under 0.01) | 1.04 to 1.82 (under 0.01) | 0.10 to 1.70 | rubber stop 56 %, jaw, far end to the holes of the block 25 % | Fits |
| The same with a block of 29.9 | 0 or more | 0.40 | 0.00 to 0.80 (0.13) | 0.00 to 0.80 (0.13) | 0.54 to 1.32 (under 0.01) | -0.40 to 1.20 | rubber stop 56 %, jaw, far end to the holes of the block 25 % | Fits |
| Far end of the rack to the closed end wall, no fingers | 0 or more | 1.09 | 0.47 to 1.72 (under 0.01) | 0.47 to 1.72 (under 0.01) | 0.32 to 1.24 (under 0.01) | -0.10 to 2.28 | rack on its screws 55 %, rubber stop 19 % | Fits |
| Opening at the open stop | 140 or more | 140.52 | 138.50 to 141.02 (70) | 138.87 to 141.24 (45) | 139.60 to 141.50 (3) | 136.54 to 143.63 | rack L on its screws 17 %, rack R on its screws 17 % | Tight, check it |
| Pads parallel, air at the tips | -0.5 to 0.5 | 0.00 | -0.50 to 0.50 (0.26) | -0.43 to 0.43 (0.05) | -0.39 to 0.39 (0.01) | -1.41 to 1.41 | printer not square 36 %, jaw R, hole rows of the two blocks 13 % | Fits |
| Pads parallel across their width of 27 | -0.3 to 0.3 | 0.00 | -0.30 to 0.30 (0.34) | -0.30 to 0.30 (0.31) | -0.30 to 0.30 (0.31) | -0.43 to 0.43 | key R loose in the groove 48 %, key L loose in the groove 48 % | Tight, check it |
| Height difference of the fingertips | -0.3 to 0.3 | 0.00 | -0.62 to 0.62 (15) | -0.42 to 0.42 (3) | -0.34 to 0.33 (0.78) | -1.38 to 1.38 | jaw R, hole rows to the seat 23 %, jaw L, hole rows to the seat 23 % | Tight, check it |
| Sideways offset of the fingertips | -0.5 to 0.5 | 0.00 | -0.82 to 1.03 (13) | -0.51 to 0.73 (3) | -0.43 to 0.44 (0.06) | -2.10 to 2.40 | finger R leans 14 %, finger L leans 14 % | Fits |
| Shell lip above the jaw | 0.1 or more | 0.67 | 0.40 to 1.21 (under 0.01) | 0.36 to 0.99 (under 0.01) | 0.36 to 0.99 (under 0.01) | 0.06 to 1.29 | jaw tilted, 72 from the middle of the blocks 46 %, jaw, hole rows to the top 40 % | Fits |
| Nose above the edge of the window | 0.1 or more | 0.93 | 0.23 to 1.12 (under 0.01) | 0.58 to 1.27 (under 0.01) | 0.58 to 1.27 (under 0.01) | 0.13 to 1.72 | jaw tilted, 72 from the middle of the blocks 40 %, jaw, hole rows to the nose screws 34 % | Fits |
| Block below the root of the lip | 0.1 or more | 0.52 | 0.38 to 0.92 (under 0.01) | 0.39 to 0.65 (under 0.01) | 0.39 to 0.65 (under 0.01) | 0.27 to 0.78 | groove wall 38 %, root of the lip 38 % | Fits |
| Block above the solid cheek | 0.1 or more | 1.12 | 0.65 to 1.19 (under 0.01) | 1.00 to 1.26 (under 0.01) | 1.00 to 1.26 (under 0.01) | 0.87 to 1.38 | groove wall 38 %, cheek 38 % | Fits |
| Back of the block to the wall | 0.1 or more | 0.40 | 0.27 to 0.53 (under 0.01) | 0.20 to 0.55 (under 0.01) | 0.20 to 0.55 (under 0.01) | 0.13 to 0.62 | seat sanded or foiled 50 %, seat and wall, two heights in one print 43 % | Fits |
| Neck to the side of the window | 0.1 or more | 0.75 | 0.61 to 0.88 (under 0.01) | 0.61 to 0.88 (under 0.01) | 0.61 to 0.88 (under 0.01) | 0.51 to 0.98 | seat and window, two heights in one print 75 %, jaw, step to the neck 13 % | Fits |
| Neck in front of the rail | 0.1 or more | 0.65 | 0.57 to 0.73 (under 0.01) | 0.57 to 0.73 (under 0.01) | 0.57 to 0.73 (under 0.01) | 0.51 to 0.79 | jaw, step to the neck 38 %, height of the rail 38 % | Fits |
| Finger beside the lip | 0.1 or more | 1.05 | 0.52 to 1.42 (under 0.01) | 0.67 to 1.27 (under 0.01) | 0.67 to 1.27 (under 0.01) | 0.31 to 1.57 | lip edge, height above the bed 52 %, seat above the bed 23 % | Fits |
| Tip of the finger screw above the deck | 0.1 or more | 0.62 | -0.11 to 1.26 (2) | 0.22 to 1.33 (0.02) | 0.23 to 1.23 (0.01) | -0.59 to 2.14 | screw M5 x 16 38 %, deck not flat 21 % | Fits |
| Top of the nose below the deck | 0 or more | 0.47 | 0.09 to 1.18 (0.03) | -0.10 to 0.75 (1) | -0.02 to 0.77 (0.21) | -0.68 to 1.33 | deck not flat 34 %, jaw, hole rows to the nose screws 20 % | Fits |
| Round corner of the jaw beside the edge of the deck | 0.1 or more | 0.53 | 0.08 to 0.96 (0.25) | 0.22 to 1.08 (under 0.01) | 0.22 to 1.04 (under 0.01) | -0.26 to 1.60 | deck to one side in its slot 60 %, shell, seat to the parting line 16 % | Fits |
| Finger seat beside the screw heads of the other jaw | 0.1 or more | 1.20 | 0.58 to 2.01 (under 0.01) | 0.78 to 1.83 (under 0.01) | 0.78 to 1.83 (under 0.01) | -0.08 to 2.78 | jaw, back of the plate to the edge of the seat 33 %, shell R, parting line to the bed 18 % | Fits |
| Metal finger seats apart on the closed stops, no fingers | 0 or more | 1.30 | 0.84 to 2.24 (under 0.01) | 0.73 to 2.07 (under 0.01) | 0.59 to 1.93 (under 0.01) | -0.30 to 3.11 | rubber stop R 20 %, jaw R, far end to the edge of the seat 20 % | Fits |
| Block of 29.9 to the corner at the open stop | 0 or more | 1.44 | 0.88 to 2.00 (under 0.01) | 0.88 to 2.00 (under 0.01) | 0.81 to 1.59 (under 0.01) | 0.35 to 2.53 | rack on its screws 64 %, rack length and place 16 % | Fits |
| Far end of the jaw to the shoulder | 0.1 or more | 0.68 | 0.43 to 1.08 (under 0.01) | 0.38 to 0.97 (under 0.01) | 0.41 to 0.99 (under 0.01) | 0.06 to 1.30 | rubber stop 53 %, jaw, hole rows to the top 23 % | Fits |
| Three rack screws start | 0 or more | 0.29 | 0.10 to 0.29 (under 0.01) | 0.10 to 0.29 (under 0.01) | 0.19 to 0.29 (under 0.01) | -0.02 to 0.29 | thread 1 in the jaw 14 %, thread 2 in the jaw 13 % | Fits |
| Four countersunk heads of one block seat | 0 or more | 0.10 | -0.03 to 0.17 (1) | -0.03 to 0.17 (1) | 0.03 to 0.18 (under 0.01) | -0.29 to 0.20 | play of the M3 threads 51 %, cone 2 z 3 % | Fits |

All stacks: [rail_guides.csv](results/rail_guides.csv). Every size with its limits and source: [rail_guides_sizes.csv](results/rail_guides_sizes.csv). Script: [rail_guides.py](rail_guides.py).

![Room for the full grip, today](results/rail_guides_stop_today.png)

![Room for the full grip, with the changes](results/rail_guides_stop_changed.png)

![Drag of one jaw on a rail with preload, today](results/rail_guides_drag_today.png)

## What matters most

**Running free.** HIWIN wants the seat of an MGN9 rail flat within 0.035 mm on 200 mm, that is 0.026 on our 150. A printed seat after ruler, sandpaper and foil is flat within 0.10, so 78 of 100 seats miss the figure of HIWIN. We calculated what that does here: with the errors that HIWIN itself allows, a jaw drags 3.1 N. Our jaw drags 3.4 N on average. A seat as printed, without sanding, is a different story: 19 of 100 jaws are above 7.9 N. So the ruler check is a must.

After the ruler check the seat is no longer the main cause. The countersunk holes in the jaw and the thin shims are: one thicker shim tilts its block. The most loaded ball row corner carries up to 114 % of its static load, 73 % after the changes.

**Rail heavier or lighter.** One of the shops calls its preload "heavier than standard". Take the light rail if you can choose.

**Heavy and without power.** The springs pull a closed jaw with 21.8 N and the motor brakes with about 4 N of that. At a drag of 15.6 N only 2 N are left to close the hand by itself. One more reason to check the drag before the gear goes in.

**Closed.** The room between jaw and rubber depends on 27 sizes, none of them stands out. So a tighter drawing does not help. A little more room does. Do not push the motor plate to make both jaws stand equally far out: that sets the middle a little better (0.39 becomes 0.29 mm), but one jaw then leaves its rubber and 11 of 100 hands without the full grip become 22.

**Under the deck.** The deck lies between the noses and the finger screws. Hanging low is good for the screws and bad for the noses. With the middle up to 0.3 low, 1 of 100 noses rub on it, with 0.2 at most 0.21. The screw keeps 0.23 mm or more. The thick spring below the deck gains the same, see [rail_drive.md](rail_drive.md).

**Fingertips.** The pads usually stand parallel within 0.43 mm at the tips, the soft pads take that. The largest cause is a printer that is not square: both fingers get the same lean, and it counts twice. The tips usually differ by up to 0.42 mm in height and 0.73 mm sideways. The note on the Jaw drawing brings the height to 0.33. Line both fingers up with a ruler, and sand the longer one if you still see a step.

**Gaps between jaw and shell.** All of them stay open, also between the finger seat and the screw heads of the other jaw (0.78 to 1.83 mm). The tightest ones are the back of the block to the wall (0.20 to 0.55 mm) and the finger screw above the deck (0.22 to 1.33 mm).

**A block of 29.9 instead of 28.9 mm.** HIWIN allows 29.9 as the longest size. Between the two blocks 10.1 mm stay free, and 0.9 mm to the round neck of the jaw. Only the closed end is close: without fingers the plastic cap of the block can touch the shell before the rubber stops the jaw, in 0.13 of 100 hands. The cap holds the balls and must never be a stop.

**Heat.** At 60 °C the shell grows 0.06 mm more than the steel rail on the 140 mm between the outer screws. The screws have air for that. The jaw does not care, its blocks slide along the rail.

**Creep.** Plastic settles under the rail screws. Tighten them again after one day, as step 3 of the build page says.

## Changes that we propose

| Change | Alone it brings | Where |
|---|---|---|
| Closed stop at -71.20. The wall behind it is 2.2 thicker now, so the rubber is 2.0 thick, 10 full layers | Full grip: 11 to 0.45 of 100 outside. The old 4.3 was half a layer off and printed as 4.4 | rail/params.py |
| Thick corner of the closed end wall 0.6 farther out | Block of 29.9: 0.13 to under 0.01 of 100 outside. With the thinner stop alone it would be 0.58 | rail/params_body.py |
| Rail groove 0.8 longer, only at the end with the window | Rail end: 0.42 to 0.11 of 100 outside, and all rails inside the HIWIN limits fit. The wall behind the closed stop stays as it is | rail/params_body.py, parts_body.py |
| Note on the Jaw drawing: the four holes of one block +/-0.1 to each other, their middle 11.1 +/-0.1 below the finger seat | Blocks whose heads do not seat: 1 to under 0.01 of 100 outside. Drag with preload: 17 to 11 of 100 outside. Height of the fingertips: 3 to 0.78 of 100 outside | rail/table.py |
| Four shims of the same thickness under each block, picked with a caliper | Drag with preload: 17 to 10 of 100 outside | build steps |
| Both racks pushed toward the thin end of the jaw | Opens less than 140: 45 to 3 of 100 outside. The other direction costs about 1 mm of opening | build steps |
| Middle of the deck 0 to 0.2 low, not more | Nose rubs on the deck: 1 to 0.21 of 100 outside | build steps |
| Motor plate tightened only while both jaws rest on their rubber | This is step 9 today. Tightened elsewhere, the full grip fails in 46 of 100 instead of 11 | build steps, say why |

Not needed: a tighter mark on the three rack threads. All three screws start in practice in every hand also with the drawing as it is (smallest usual air 0.10 mm).

## What the builder has to do

1. Measure the rails: length up to 150.5, first hole 4.0 to 5.5 from the end. Lay the rail with its longer end toward the window. With today's shells the first hole must be 4.8 to 5.2. Measure the blocks: 29.9 at most.
2. Lay a steel ruler on every rail seat. No strip of paper (0.1) may pass. Sand high spots, foil under low ones.
3. Push both rails toward the fingertips while you tighten them.
4. Push both racks toward the thin end of the jaw while you tighten them.
5. Pick four shims of the same thickness for each block. Measure them one by one, or five together.
6. Before the gear goes in, pull each jaw along its rail with a luggage scale. Up to 5 N is good (our estimate, 7.9 is the limit of the trial). More: loosen the eight screws, look for the seat, the shims or a head that does not seat.
7. Bend the deck until its middle hangs 0 to 0.2 low, never more and never high.
8. Tighten the motor plate only while the springs hold both jaws on their rubber stops. Push it toward front or rear if you like, but not along the opening. A difference of 3 mm between left and right is a wrong tooth.
9. Close the pads on a strip of paper. If it slips, sand the rubber stops, not below 1.9. They are 2.0 thick. What counts is the air between rubber and jaw when the pads touch: 0.8 as drawn.
10. Hold a steel ruler against the front sides of both fingers while you tighten the second one. If the tips still differ in height, sand the longer finger at its top.

## How sure is this

- The limits of all printed sizes are our estimate. The weakest one is the flatness of the seat as printed (0 to 0.50). One printed shell and a feeler gauge would replace it.
- The drag uses the stiffness of the blocks from the older HIWIN catalog (59 N/µm, with preload 110), 0.004 as friction and 1.5 N for the wipers, which is assumed. A cheap block can be worse inside, no calculation shows that.
- The sellers of the rails state no class. We use class C of HIWIN.
- That the gear rolls to the right place in step 9 is our reading of the build steps. The springs push with about 20 N and the loose plate holds back with a few N, we allow 0.10 mm for that. Nobody has tried it.
- The plastic wall at the longer groove is 1.8 mm or more in the CAD. The new strength calculation has the longer groove and the thicker end wall in it: the closed stop may get about 235 N. When an empty hand holds shut with the full motor it gets about 120.
