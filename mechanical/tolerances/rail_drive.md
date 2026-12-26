# OLGA Rail, the drive: how the errors add up

> **Status: calculated.** Nothing is built and nothing is measured. The limits come from [process.json](process.json), most limits of printed parts are our estimate.

This page follows the drive of the Rail: motor, motor plate, hub, gear, two racks, shims and springs. It says which gaps stay open when every part is a little off, and what you must do by hand. All numbers come from [rail_drive.py](rail_drive.py), the way of counting is on the [first page](README.md#how-the-calculation-works). Sizes in mm, forces in N.

There is no extra bearing beside the gear in this hand. The bearing in the motor carries the hub, and the two racks push the gear from both sides.

## In short

1. **The drawing can stay as it is.** The numbers ask for no new CAD size in the drive.
2. **The teeth will be loose more often than tight.** With one shim on each screw 0.2 of 100 hands jam. The usual play of one mesh is -0.01 to 0.42. The springs take this play away in use.
3. **Measure the play with a caliper, do not guess it.** Then 70 of 100 hands keep one shim on each screw, 12 get a second one on one jaw, 16 on both jaws, and 3 lose shims.
4. **The gear will not run true within 0.05 in every hand.** 49 of 100 hands miss this, also when the hub is pushed to the middle. 0.10 is good enough.
5. **The springs are fine.** They never go loose and never touch the limit of the pull test in normal use.

![Free way of one jaw](results/rail_drive_shims.png)

## What the builder does

**Step 3, racks.** Push both racks the same way before you tighten their screws: toward the thin end of the jaw, away from the finger. Then the play in the screw holes moves both fingers by the same amount and the middle stays. The other direction would also keep the middle, but the racks would meet the open rubber stops 0.5 earlier, and the hand would not open to 140, see [rail_guides.md](rail_guides.md). Off the middle: 0.27 at most instead of 0.39.

**Step 4, gear.** Measure the recess of the motor before you order the hub. Ordered blind, 46 of 100 hubs do not fit well, after measuring 1.3. Then turn the gear once against a pointer. A swing of 0.10 is good. More than that: loosen the three hub screws all the way, turn the hub by one third, try all three places and keep the best one. Push the hub to the middle while you tighten. 5.1 of 100 hands still stay above 0.10. They work, but feel for a hard spot in step 6.

**Step 6, play of the teeth.** Springs out. Leave the four screws of the motor plate one turn loose, open and close the hand five times, then tighten them. A loose plate lets the gear roll along by up to 0.3 each way, and the caliper would read up to 1.2 too much. Now hold one jaw still. Push the other one to and fro with about 1.5 kg, so that the gear turns along: the motor alone brakes with about 8 N, and a soft push would find only half of the play. Read the free way with the caliper. Do it nearly closed, half open and nearly open, and take the smallest value. Fully closed, the pads touch and hide the play.

| Smallest free way | What to do |
|---|---|
| under 0.10 | take the eight shims of ONE jaw out, measure again |
| 0.10 to 0.50 | good |
| over 0.50 | one more shim on the eight screws of ONE jaw, measure again. Over 0.57: of both jaws at once. Never more than two on a screw |

One shim on one jaw changes the reading by 0.07. The gear finds the middle, so it does not matter which jaw you take. A shim always goes on all eight screws of a jaw. You can also start without shims: 41 of 100 hands are then good at once, with one shim on each screw 70.

**Step 9, motor plate.** The gear finds its place while you pull the jaws open to 40. But the hand lies on its front then, and the weight of the motor pulls the gear onto the front rack. If it stays there, the teeth touch somewhere in 37 of 100 hands, in 9.1 of 100 by more than 0.03. So push the motor plate to the rear, let it back, feel its whole way (about half a millimeter), hold it half way and tighten. Then 4.2 of 100 hands touch, 1.8 of 100 by more than 0.03. Look at the first slow motor run over the whole way. If it goes heavy at one place: loosen the four screws one turn, set the plate again, tighten.

**Step 7, springs.** Count the coils of all four pieces, do not measure their length. Half a coil more or less is fine. Cut both thick pieces from one length and both thin pieces from one length: then left and right pull alike.

## What matters most

**Distance of gear and rack.** The height of the two rail seats in the printed shells makes about half of the spread, the teeth themselves most of the rest. Sandpaper and foil in step 2 also move the rail, that is in the numbers. Nobody has published how high PET-CF prints come out, so we tried both directions. We also tried a drawing with the racks 0.1 nearer to the gear:

| Step of the jaw | Rail seats of the print | Jam with one shim, of 100 | Jam after the shim rule, of 100 | Still looser than 0.50, of 100 |
|---|---|---|---|---|
| 2.95 | 0.1 lower | 4.9 | 0.3 | 1.9 |
| 2.95 | as our table | 0.2 | under 0.1 | 11 |
| 2.95 | 0.1 higher | under 0.1 | under 0.1 | 35 |
| 2.85 | 0.1 lower | 25 | 5.4 | 0.1 |
| 2.85 | as our table | 4.9 | 0.3 | 1.9 |
| 2.85 | 0.1 higher | 0.2 | under 0.1 | 11 |

With the drawn 2.95 only 0.3 of 100 hands jam after the rule when the print comes out 0.1 low, else none. With 2.85 there would be less play, but then 5.4 of 100 hands jam and no shim is left to take out. A loose hand works, a jammed one does not. So 2.95 stays.

**Play at the fingertip.** While the springs press: 0.00 to 0.04. When something pulls the finger outward harder than its spring: 0.11 to 0.44 with the right shims, in the middle 0.28. The gearbox of the motor gives 0.05 to 0.06 of it (14 to 18 arc minutes). 37 of 100 hands are then above our goal of 0.30.

**Opening.** At 140 the real opening usually differs by -0.19 to 0.23 from the angle of the motor. The errors of the two racks and of the gearbox make most of it. How exact the gearbox and its encoder are is our estimate. A gear that swings moves both fingers the same way, so it moves the middle a little, not the opening.

**After some weeks.** A warm body and damp plastic move the racks away from the gear, not toward it. The play of one mesh grows by 0.00 to 0.14. So a hand that runs free on the bench keeps running free.

**Left and right.** Before you set it, the two closed fingers can stand up to 1.11 different from the body. One wrong tooth gives 3.14. So a difference above 1.6 means a wrong tooth, a smaller one is set with the motor plate.

![Run-out of the gear](results/rail_drive_runout.png)

**Springs.** One jaw is pulled with 21 to 23 N closed and 52 to 59 N at 140. Without power 13 to 19 N stay on the pads after friction. Right and left differ by 0.5 N closed and 0.8 N open at most, when the pieces come from the same length. The thick spring is stretched by 37 and the thin one by 7.8 or more when the hand is closed, so they never go loose. At the open stop they get 39 N (limit of our pull test 40) and 21.8 N (limit 22).

**Air round the thick spring.** Above the gear 0.06 to 0.80. If the rails are not pushed toward the fingertips it is only -0.09 to 0.75, so do not skip that in step 2. Below the deck -0.04 to 0.55, but only with a deck that is bent straight. As it comes from the shop, it can touch the spring in 59 of 100 hands.

## All stacks

"Usual" holds 99.7 of 100 hands. "Outside" is the share of hands outside the need. Worst case means every size at its worst limit at once. The first stack is outside its need mostly because the teeth are loose. That is what the shims are for.

| Stack | State | Needed | Drawn | Worst case | Usual | Outside, of 100 | Verdict | Biggest causes |
|---|---|---|---|---|---|---|---|---|
| Distance of gear and rack, error of one side, one shim | as printed | -0.055 to 0.234, mm | 0.08 | -0.57 to 0.93 | -0.15 to 0.47 | 24 | does not fit | height of the rail seats 51 %; rail seat bent, front 33 % |
| Distance of gear and rack, error of one side, one shim | our pages today | -0.055 to 0.234, mm | 0.05 | -0.63 to 0.93 | -0.13 to 0.39 | 13 | does not fit | height of the rail seats 72 %; corrected with sandpaper (minus) or foil (plus), front 8 % |
| Play of one mesh at the tightest place, 0 shims on each screw, gear free in the middle | as printed | 0 or more, mm | 0.24 | -0.38 to 0.87 | 0.04 to 0.52 | under 0.1 | fits in practice | height of the rail seats 40 %; teeth, play at the right distance 34 % |
| Play of one mesh at the tightest place, 0 shims on each screw, gear free in the middle | our pages today | 0 or more, mm | 0.23 | -0.39 to 0.91 | 0.06 to 0.49 | under 0.1 | fits in practice | height of the rail seats 49 %; teeth, play at the right distance 40 % |
| Play of one mesh at the tightest place, 1 shim on each screw, gear free in the middle | as printed | 0 or more, mm | 0.16 | -0.48 to 0.83 | -0.03 to 0.45 | 0.5 | tight | height of the rail seats 40 %; teeth, play at the right distance 33 % |
| Play of one mesh at the tightest place, 1 shim on each screw, gear free in the middle | our pages today | 0 or more, mm | 0.16 | -0.49 to 0.87 | -0.01 to 0.42 | 0.2 | fits in practice | height of the rail seats 49 %; teeth, play at the right distance 40 % |
| Play of one mesh at the tightest place, 2 shims on each screw, gear free in the middle | as printed | 0 or more, mm | 0.09 | -0.57 to 0.78 | -0.10 to 0.38 | 5.1 | does not fit | height of the rail seats 40 %; teeth, play at the right distance 33 % |
| Play of one mesh at the tightest place, 2 shims on each screw, gear free in the middle | our pages today | 0 or more, mm | 0.08 | -0.58 to 0.82 | -0.08 to 0.36 | 4.6 | tight | height of the rail seats 48 %; teeth, play at the right distance 39 % |
| Play of one mesh at the tightest place, 1 shim, each shell from another printer | our pages today | 0 or more, mm | 0.16 | -0.49 to 0.87 | 0.02 to 0.39 | 0.1 | fits in practice | teeth, play at the right distance 53 %; rail seat to the parting line, front 16 % |
| Tightest tooth over the whole stroke, 1 shim, motor plate tightened | as printed | 0 or more, mm | 0.16 | -0.63 to 0.82 | -0.12 to 0.35 | 11 | does not fit | place where the gear comes to rest 37 %; height of the rail seats 18 % |
| Tightest tooth over the whole stroke, 1 shim, motor plate tightened | our pages today | 0 or more, mm | 0.16 | -0.58 to 0.65 | -0.06 to 0.35 | 6.1 | does not fit | place where the gear comes to rest 52 %; height of the rail seats 19 % |
| Tightest tooth, the same with no shim | our pages today | 0 or more, mm | 0.23 | -0.48 to 0.69 | -0.04 to 0.41 | 2.4 | tight | place where the gear comes to rest 55 %; height of the rail seats 19 % |
| Tightest tooth, the same, but the weight of the motor pulls the gear onto the front rack | our pages today | 0 or more, mm | 0.00 | -0.57 to 0.65 | -0.08 to 0.21 | 37 | does not fit | height of the rail seats 35 %; teeth, play at the right distance 25 % |
| Tightest tooth, the same, motor plate pushed half way by hand before it is tightened | with the changes | 0 or more, mm | 0.16 | -0.72 to 0.87 | -0.10 to 0.38 | 4.2 | tight | height of the rail seats 42 %; teeth, play at the right distance 35 % |
| Free play at one fingertip, springs do not press, 1 shim | as printed | 0 to 0.3, mm | 0.18 | 0.05 to 0.97 | 0.08 to 0.55 | 53 | does not fit | height of the rail seats 41 %; teeth, play at the right distance 34 % |
| Free play at one fingertip, springs do not press, 1 shim | our pages today | 0 to 0.3, mm | 0.16 | 0.05 to 0.97 | 0.08 to 0.51 | 43 | does not fit | height of the rail seats 48 %; teeth, play at the right distance 40 % |
| Free play at one fingertip, springs press | our pages today | 0 to 0.3, mm | 0.00 | 0.00 to 0.04 | 0.00 to 0.04 | under 0.1 | fits, also at the worst case | play of the blocks 100 % |
| Play of one mesh, change after the trial (warm, damp, settled) | our pages today | -0.04 or more, mm | 0.00 | -0.01 to 0.15 | 0.00 to 0.14 | under 0.1 | fits, also at the worst case | PET-CF takes up water, % 51 %; body warmer than on the bench, K 39 % |
| Motor plate: way left on its screws after the gear has found the middle | as printed | 0 or more, mm | 0.30 | -0.39 to 0.41 | 0.07 to 0.38 | under 0.1 | fits in practice | half of the play, notch 9 %; motor: disc to ring 8 % |
| Motor plate: way left on its screws after the gear has found the middle | our pages today | 0 or more, mm | 0.30 | -0.39 to 0.41 | 0.07 to 0.38 | under 0.1 | fits in practice | half of the play, notch 9 %; motor: disc to ring 8 % |
| Middle of the fingers to the gear, closed | as printed | -0.5 to 0.5, mm | 0.00 | -0.91 to 0.91 | -0.39 to 0.39 | under 0.1 | fits in practice | rack slips on its screws, right 28 %; rack slips on its screws, left 28 % |
| Middle of the fingers to the gear, closed | our pages today | -0.5 to 0.5, mm | 0.00 | -0.91 to 0.91 | -0.39 to 0.39 | under 0.1 | fits in practice | rack slips on its screws, right 28 %; rack slips on its screws, left 28 % |
| Middle of the fingers to the gear, closed | with the changes | -0.5 to 0.5, mm | 0.00 | -0.71 to 0.71 | -0.27 to 0.27 | under 0.1 | fits in practice | finger and pad, right 31 %; finger and pad, left 31 % |
| Difference left and right to the body, closed, before it is set | as printed | -1.57 to 1.57, mm | 0.00 | -2.08 to 2.08 | -1.12 to 1.13 | under 0.1 | fits in practice | motor plate on its screws 64 %; rack slips on its screws, right 11 % |
| Difference left and right to the body, closed, before it is set | our pages today | -1.57 to 1.57, mm | 0.00 | -1.96 to 1.96 | -1.11 to 1.11 | under 0.1 | fits in practice | motor plate on its screws 65 %; rack slips on its screws, right 11 % |
| Middle of the fingers to the axis of the robot | as printed | -1 to 1, mm | 0.00 | -1.40 to 1.40 | -0.68 to 0.68 | under 0.1 | fits in practice | motor plate on its screws 48 %; foot on the robot plate 21 % |
| Middle of the fingers to the axis of the robot | our pages today | -1 to 1, mm | 0.00 | -0.81 to 0.81 | -0.40 to 0.40 | under 0.1 | fits, also at the worst case | foot on the robot plate 60 %; set with a caliper, left and right equal 11 % |
| Opening at 140 against the angle of the motor, zero set closed | our pages today | -0.5 to 0.5, mm | 0.00 | -0.44 to 0.48 | -0.19 to 0.23 | under 0.1 | fits, also at the worst case | rack, all pitches, right 28 %; rack, all pitches, left 28 % |
| Hub boss in the recess of the motor, play | as printed | 0.02 to 0.12, mm | 0.06 | -0.16 to 0.28 | -0.14 to 0.26 | 46 | does not fit | recess 99 % |
| Hub boss in the recess of the motor, play | our pages today | 0.02 to 0.12, mm | 0.06 | -0.01 to 0.13 | 0.01 to 0.11 | 1.3 | tight | recess 86 %; boss 14 % |
| Gear on the hub, glue gap across | our pages today | 0 to 0.15, mm | 0.04 | 0.01 to 0.07 | 0.02 to 0.07 | under 0.1 | fits, also at the worst case | stem 83 %; bore of the gear 12 H7 17 % |
| Gear runs out over one turn, pointer reading, hub not moved to the middle | as printed | 0 to 0.05, mm | 0.10 | 0.00 to 0.64 | 0.01 to 0.44 | 93 | does not fit | stem to boss of the hub 14 %; motor, run-out of the recess 14 % |
| Gear runs out over one turn, pointer reading, hub not moved to the middle | our pages today | 0 to 0.05, mm | 0.10 | 0.00 to 0.45 | 0.01 to 0.32 | 88 | does not fit | motor, run-out of the recess 41 % |
| Gear runs out over one turn, hub pushed to the middle as far as its play lets it | our pages today | 0 to 0.05, mm | 0.00 | 0.00 to 0.33 | 0.00 to 0.22 | 49 | does not fit | motor, run-out of the recess 63 % |
| Gear runs out over one turn, best of the three places of the hub, then pushed | with the changes | 0 to 0.1, mm | 0.00 | 0.00 to 0.18 | 0.00 to 0.14 | 5.1 | does not fit | motor, run-out of the recess 80 %; play of the boss 1 % |
| Rack above the screw heads in the motor plate | as printed | 0.1 or more, mm | 0.60 | -0.30 to 1.44 | 0.19 to 0.98 | under 0.1 | fits in practice | rail in its groove 28 %; jaw: block holes to its lower face 24 % |
| Rack above the screw heads in the motor plate | our pages today | 0.1 or more, mm | 0.72 | 0.15 to 1.45 | 0.52 to 1.09 | under 0.1 | fits, also at the worst case | jaw: block holes to its lower face 48 %; rack 10 wide 22 % |
| Rack above the flange of the hub | as printed | 0.1 or more, mm | 0.60 | -0.32 to 1.69 | 0.30 to 1.09 | under 0.1 | fits in practice | rail in its groove 29 %; jaw: block holes to its lower face 25 % |
| Rack above the flange of the hub | our pages today | 0.1 or more, mm | 0.72 | -0.04 to 1.70 | 0.49 to 1.16 | under 0.1 | fits in practice | jaw: block holes to its lower face 35 %; motor plate, thickness 20 % |
| Nose above the turning gear | as printed | 0.1 or more, mm | 0.60 | -0.66 to 1.65 | 0.10 to 0.94 | 0.1 | fits in practice | rail in its groove 25 %; jaw: block holes to the nose screws 22 % |
| Nose above the turning gear | our pages today | 0.1 or more, mm | 0.72 | -0.27 to 1.65 | 0.34 to 1.04 | under 0.1 | fits in practice | jaw: block holes to the nose screws 32 %; motor plate, thickness 18 % |
| Thick spring above the turning gear | as printed | 0.1 or more, mm | 0.50 | -0.95 to 1.58 | -0.09 to 0.75 | 5.2 | does not fit | rail in its groove 26 %; screws and inserts of the two plugs 13 % |
| Thick spring above the turning gear | our pages today | 0.1 or more, mm | 0.59 | -0.71 to 1.56 | 0.06 to 0.80 | 0.3 | tight | screws and inserts of the two plugs 18 %; motor plate, thickness 17 % |
| Thick spring below the deck | as printed | 0 or more, mm | 0.50 | -1.24 to 1.01 | -0.84 to 0.64 | 59 | does not fit | deck hangs 91 %; rail in its groove 4 % |
| Thick spring below the deck | our pages today | 0 or more, mm | 0.44 | -0.32 to 0.83 | -0.04 to 0.55 | 0.7 | tight | deck hangs 61 %; screws and inserts of the two plugs 18 % |
| Teeth in contact, width | as printed | 9 or more, mm | 10.00 | 9.00 to 10.00 | 9.51 to 9.97 | under 0.1 | fits, also at the worst case | rack 10 wide 28 %; jaw: block holes to its lower face 16 % |
| Teeth in contact, width | our pages today | 9 or more, mm | 9.88 | 8.88 to 10.00 | 9.39 to 9.96 | under 0.1 | fits in practice | jaw: block holes to its lower face 30 %; rack 10 wide 18 % |
| Spring force of one jaw, closed | our pages today | 18.5 to 25.1, N | 21.81 | 19.14 to 24.59 | 20.50 to 23.14 | under 0.1 | fits, also at the worst case | K44: rate % 64 %; K44: preload % 16 % |
| Spring force of one jaw, open 140 mm | our pages today | 46.9 to 63.5, N | 55.21 | 48.96 to 61.65 | 51.76 to 58.72 | under 0.1 | fits, also at the worst case | K44: rate % 73 %; K17: rate % 20 % |
| Grip left on the pads after friction, no power, closed, one finger | our pages today | 5 or more, N | 16.14 | 10.89 to 21.50 | 13.19 to 19.12 | under 0.1 | fits, also at the worst case | friction of the motor 87 %; K44: rate % 7 % |
| Spring force, right jaw minus left jaw, closed | our pages today | -1.5 to 1.5, N | 0.00 | -1.19 to 1.19 | -0.48 to 0.48 | under 0.1 | fits, also at the worst case | K44: coils right 34 %; K44: coils left 33 % |
| Spring force, right jaw minus left jaw, open | our pages today | -1.5 to 1.5, N | 0.00 | -1.81 to 1.81 | -0.76 to 0.77 | under 0.1 | fits in practice | K44: coils right 40 %; K44: coils left 39 % |
| Thick spring K44, stretched when closed | our pages today | 0 or more, mm | 38.00 | 37.05 to 38.95 | 37.31 to 38.69 | under 0.1 | fits, also at the worst case | K44: coils 74 %; length between the plugs 25 % |
| Thin spring K17, stretched when closed | our pages today | 0 or more, mm | 8.60 | 7.81 to 9.39 | 8.04 to 9.17 | under 0.1 | fits, also at the worst case | K17: coils 61 %; length between the plugs 38 % |
| Thick spring K44, pull at the open rubber stop | our pages today | 40 or less, N | 35.41 | 31.35 to 39.59 | 32.34 to 38.53 | under 0.1 | fits, also at the worst case | K44: rate % 94 %; K44: preload % 3 % |
| Thin spring K17, pull at the open rubber stop | our pages today | 22 or less, N | 20.19 | 17.94 to 22.48 | 18.51 to 21.84 | 0.1 | fits in practice | K17: rate % 91 %; K17: preload % 6 % |

Every single size with its source: [results/rail_drive_sizes.csv](results/rail_drive_sizes.csv).

## What we do not know

- How high the two rail seats come out in PET-CF. Print one shell and measure from the parting line down to the seat: 30.20.
- How thick the teeth of the JLCMC gear and racks are. We use the figures of another maker (KHK). Measure each rack over a 1.70 pin: 12.18 as drawn.
- How true the recess in the motor runs. CubeMars gives only a general class, that allows 0.2.
- How flat the shop delivers the deck and the motor plate.
