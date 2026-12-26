Study from December 2026. The final design differs, see [decisions](../decisions.md).

# Arm geometry: which parallelogram

Calculated for rigid parts, nothing measured, not built. Maths: [`scripts/geometry.py`](scripts/geometry.py), it agrees with `mechanical/design/arm_study/arms.py` within 0.4 %.

**What is different in OLGA Link now.** This study is for arms that a crosshead moves up and down with levers and bars. The final hand has a cam disc, so the crosshead, its rail, the nut and the bars are gone, and each arm has its own short lever with a roller. The final sizes are in `mechanical/link/params.py`. What stayed: two arms of equal length per finger, and the lessons in "What drives the result". The final fingertip is at <!--=link.tip_closed_mm-->230.8<!--/--> mm closed and falls to <!--=link.tip_open_mm-->211.1<!--/--> mm when the hand opens, so the rise and fall is larger than here. The hand is <!--=link.width_closed_mm-->119<!--/--> mm wide closed.

![The four sets of arms, closed and open](img/geometry_look.jpg)

## Answer
**Use the arms of BALANCED: 84 mm links, shoulders at 48, pins 26 apart, pads 13 to 15 mm inside the pins.** The lever depends on the drive:
- **With closing springs on the levers (needed anyway to hold a part without power): take LOW**, lever 25. More than 10 N of spring at the pad hides all play of nut, rail, gearbox and bar pins. What is left is 0.13 mm from the pivots, or about 0.02 with the spring-loaded pivots of [pivots](pivots.md). LOW is 15 mm lower and the only set under 245 mm to the fingertip (closed; 250 at its highest).
- **Without springs: take BALANCED**, lever 30. Play 0.36 mm with a plain nut and rail (over the 0.3 must), 0.23 with a preloaded nut and Z0 block. Only here does the better nut pay off first.

| mm, N | First shape, new drive | KEEP | BALANCED | STIFF | LOW |
|---|---|---|---|---|---|
| Link R / shoulder a / pin distance d / pin angle b | 84 / 42 / 23 / 12.2 | 84 / 42 / 26 / 8 | 84 / 48 / 26 / 6 | 74 / 52 / 33 / 8 | 84 / 48 / 26 / 6 |
| Pad set-back / tip above pins h / pivot height zp | 23 / 81 / 95.9 | 20 / 81 / 95.1 | 13 / 81 / 100.4 | 18 / 81 / 104.7 | 15 / 81 / 85 |
| Lever r / angle g / bar L / crosshead pin xf | 25 / -102.2 / 20 / 18.2 | 24 / -97 / 20 / 19.4 | 30 / -94 / 20 / 19.8 | 34 / -96 / 20 / 20.8 | 25 / -94 / 38 / 24.5 |
| Play, no springs, plain drive / better drive (95 %) | 0.43 / 0.27 | 0.42 / 0.27 | 0.36 / 0.23 | 0.29 / 0.18 | 0.42 / 0.26 |
| **Play with closing springs = four pivots (95 %)** | **0.16** | **0.14** | **0.13** | **0.11** | **0.13** |
| Gain: four pivots, sum / drive (pad per crosshead mm) | 16.9 / 3.5 | 15.3 / 3.6 | 14.2 / 2.9 | 11.7 / 2.3 | 14.4 / 3.4 |
| Give at 50 N: links and balls + lever bending + drive at 30 kN/mm | 0.094 + 0.036 + 0.041 | 0.081 + 0.034 + 0.044 | 0.071 + 0.042 + 0.028 | 0.051 + 0.038 + 0.017 | 0.072 + 0.034 + 0.039 |
| At 100 N: follower / pin C / pivot A | 389 / 457 / 355 | 349 / 415 / 327 | 362 / 381 / 240 | 301 / 324 / 228 | 357 / 386 / 251 |
| At 100 N: crosshead / each bar bearing | 705 / 176 | 725 / 181 | 575 / 144 | 456 / 114 | 687 / 172 |
| Rail moment, one finger alone at 100 N, N m | 6.4 | 7.0 | 5.7 | 4.7 | 8.4 |
| Crosshead travel | 21.3 | 20.2 | 25.0 | 32.2 | 20.8 |
| Full stroke, lead 10, AK45-10 at 135 rpm, s | 1.03 | 0.98 | 1.19 | 1.51 | 1.01 |
| Lead needed for 1 s / motor torque at 100 N with it, N m | 10.3 / 1.28 | 9.8 / 1.25 | 12.1 / 1.23 | 15.6 / 1.26 | 10.1 / 1.22 |
| Force curve, strongest / weakest opening | 1.16 | 1.09 | 1.06 | 1.11 | 1.05 |
| Width closed / open, over the link eyes | 151 / 253 | 155 / 251 | 168 / 238 | 189 / 261 | 168 / 242 |
| Stick-out behind the pad (bin target 46 or less) | 56 | 56 | 49 | 61 | 51 |
| Seat height closed / highest / open | 197 / 199 / 182 | 195 / 198 / 183 | 196 / 203 / 196 | 189 / 198 / 188 | 181 / 188 / 179 |
| Flange to fingertip, closed / highest (must: 245) | 259 / 261 | 257 / 260 | 258 / 265 | 251 / 260 | 243 / 250 |
| Fingertip rise and fall over the stroke | 17.3 | 15.1 | 7.6 | 9.3 | 8.6 |
| Free half width at the crosshead / above its travel, closed | 29 / 21 | 28 / 19 | 32 / 15 | 37 / 14 | 23 / 9 |
| Lean needed to clear a wall, deg | 28 | 28 | 25 | 30 | 25 |
| Collisions with the stand-in drive, 9 openings | bar / rail block 0.2 | none | none | none | none |

Eye radius 10 and link half width 9 everywhere (first shape 10.9 / 8.9).

## How they look
- **KEEP**: like the first design, slightly wider gap between the links, seat about 2 mm lower. Hard to see, and so is the gain in play. It buys a flatter force curve and 14 % less flex.
- **BALANCED**: same arms and fingers. Closed, the arms lean in more, like an A. Open, they lean out as far as they leaned in, so it looks symmetrical. Still slim, not as slim as the first when closed.
- **LOW**: BALANCED with the whole head 15 mm lower on the body. Crosshead and knuckles sit closer together when closed.
- **STIFF**: arms 10 mm shorter, shoulders 10 mm further out, links clearly spread. Squat and broad: the slim look is gone.

## What drives the result
About 1.03 million geometries were tried, 449,000 pass the hard rules, then an optimizer drew the best-possible lines in the figure.

![Play against width of all sets](img/geometry_tradeoff.jpg)

![Forces and gains over the stroke](img/geometry_stroke.jpg)

 One change at a time from BALANCED (play plain / better drive, closed / open width):

| Change | Play | Width | Other |
|---|---|---|---|
| none | 0.358 / 0.233 | 168 / 238 | |
| shoulder +4 and lever +4 | 0.331 / 0.220 | 176 / 238 | travel +3.3, seat +1.5 |
| shoulder +4, same lever | 0.368 / 0.235 | 176 / 238 | no gain: the lever is what counts |
| pin distance +4 | 0.344 / 0.218 | 176 / 246 | flex -0.012 |
| pads 5 further back | 0.362 / 0.239 | 168 / 248 | rise +2.5 |
| link 76 instead of 84 | 0.336 / 0.225 | 168 / 238 | seat -7.6, too little room at the top |
| lever angle 8 deg off, either way | 0.37 to 0.38 | same | force curve 1.12 to 1.19 |

1. **Drive play counts x R / r.** A longer lever is the best lever on play. It needs a wider shoulder because the lever pin must pass the rail block and nut (x 18 at least).
2. **Pivot play counts about 4 h / d.** The seat is already as low as the M5 thread allows (19 over the pins), so only the pin distance is left.
3. **Lever square to the link (g near -90 to -97) makes the force even.** The lever then shortens with the same cosine as the arm. The first design had it level at mid stroke (g -102).
4. **Shoulder minus pad set-back near 35 halves the rise and fall**, because the arms swing the same angle in and out. First design: 19. BALANCED: 35.
5. The crosshead bar takes part of the play off pivot A: real play is 0.01 to 0.03 below the table.

## Room
- A 40 mm crosshead fits in all sets. A 53 to 55 mm motor fits even between the shoulders (free width 64 / 76 / 84, LOW 76).
- The lowest link eye is at z 72 (LOW) or above 80 (others), so the first design's box for the 70 x 50 mm board (up to z 66) can stay where it is. The shared board is not affected by the choice.
- In a bin: fingers and feet are 212 mm wide when open for the last 73 mm or so, the same in all sets. Below that the knuckles need the open width of the table.
- Tilt by 45 degrees is free in the opening plane. The other way depends on body depth.

## What the arms ask from the drive
- `zp` is set by the drive, not by the arms. KEEP, BALANCED and STIFF assume fixed parts UNDER the levers up to z 77 and leave 1.5 mm. LOW assumes a neck at most 30 mm wide BETWEEN the levers and wide parts only below z 62.
- Leave room to close 2 mm past zero per finger: the lever eye drops 0.6 to 0.9 mm more.
- Crosshead goes **down to close**. Bars are pushed, not pulled. Bars front and rear, lever as a fork around a 24 mm nut.
- **Longer lever = slower.** With lead 10 BALANCED needs 1.19 s and STIFF 1.51 s. For the same 1 s every set needs 1.22 to 1.28 N m at 100 N, so the lower screw torque of BALANCED and STIFF is no real gain.
- Bar pins: 7.5 mm eyes only take a 685 (11 mm outside, 281 N static), 1.5 to 2 times the load at 100 N. Better a 695 (430 N) in an 8.5 eye: it fits LOW as it is. BALANCED must then go to lever 29 and pins at x 19 (play 0.37), KEEP and STIFF also lose 1 mm of lever.
- Rail block: rule is 3 times under the static moment. MGN9H (18.6 N m) gives 2.6 in KEEP, 3.3 in BALANCED, 3.9 in STIFF, 2.2 in LOW. If the full crosshead force lands on one finger, half of that. MGN12H (36.3) is the right block for LOW and there its 27 mm width passes the bar pins (collision check with MGN12H and 695 together: none). In the other three it does not fit between the bars: put it behind them.

## How it was counted
- Play: pivots A to D, bar pins E and F, nut, screw bearing, gearbox (lead 10), tilt of the rail block. Worst opening, 95 % value; `common.wobble` gives the same within 0.01. Clearances from [assumptions](assumptions.md).
- "Plain drive": ball nut 0 / 0.02 / 0.07, unmarked MGN9H. "Better drive": nut 0 / 0.005 / 0.02 (**an assumption, no seller confirmed a preload class**), Z0 block.
- Hard rules: links pass each other with 1 mm, eyes and knuckles of both fingers do not touch when closed, 1 mm over the eyes and 8 mm of thread at the M5 screw, 380 N per 625 bearing (245 for a 695), 40 mm crosshead passes, 14 mm half width above it.

## Weak spots
- With springs the new arms save only 0.03 mm of play (0.13 against 0.16). The real gains of the new arms are fewer mm of rise and fall (8 to 9 instead of 17), 5 to 8 mm less behind the pad and a flatter force curve, not play.
- No set reaches the bin target of 46 mm behind the pad. Pin distance 23 with pads 13 gives 46, for 0.015 mm more pivot play and 13 % more follower force.
- The flex here is too kind: [pivots](pivots.md) finds 0.21 mm for the first shape with axles, plates and bar pins, against 0.094 here. Expect 0.25 to 0.3 mm for the whole gripper at 50 N.
- Collision checks use stand-in parts, without bolt heads, axle ends, walls, springs or wires. In LOW everything over the screw must end below about z 152.
- Eye radius 10 leaves 2 mm of aluminum around a 625: fine bonded, thin for a press fit.
