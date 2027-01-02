# 7. Wear and printed samples (T21 to T24)

## T21 Wear, 1,000 to 100,000 cycles

**Why:** a gripper that is fine on the first day can be loose after a month.

**You need:** `cobot-gripper cycle 1000` (opens to 100 mm, closes on the Force Block with 50 N, a thousand times. OLGA Iris opens to 60 mm and closes on Round Half 50 with 20 N), a thermometer on the motor, the tools of T08 and T11. Take the pencils out from under the board, or it rolls away.

**Steps**
1. Check at 0 cycles, then after 1,000, 3,000, 10,000, 30,000 and 100,000. At 3 seconds each, 100,000 cycles take 3.5 days.
2. Each check has five repeats: play of every finger at 70 mm as in T08, force at 50 N (OLGA Iris 20 N) as in T11, with the pencils (`force_scale_g`), full stroke time as in T13, motor current at 10 mm/s without a part (`friction_A`), loose screws.
3. Take the gripper off and put it on again between repeats 3 and 4. This shows how much of a change is only your setup.
4. Take a photo of the pads or sleeves, pins, racks and teeth each time, always from the same place.
5. Do not leave it running alone in an empty house. Put a lamp timer or a watchdog in the 24 V line and a cover over the fingers.
6. Every 10,000 cycles do the brake test again: one try of stage 2 of T06 with foam, then one without. Do it also before the first use after every repair. A broken brake does not show in normal use. Faster than before: open the body and do T05 line E1.
7. Stop when a stop limit is passed, when a part cracks or when the motor is 35 K warmer than the room.

**Sheet:** `T21_wear.csv`. The order is not random, because cycles only go up.

<!-- values T21 -->
**Repeats:** 5 for each side of the comparison. If single readings scatter by 0.012 and a difference of 0.03 mm matters, 4 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Play gained from the first to the last check | mm | not known | not known | not known | above 0.1 | Our guess. not calculated |
| Change of the force at 50 N (OLGA Iris: 20 N) from the first to the last check | % | 0 +/-10 | 0 +/-10 | 0 +/-10 | outside -20 to 20 | Calculated. Rail: the springs stay below their endless-life limit (mechanical/rail/calc.py). Link: the springs stay below their endless-life limit (mechanical/link/calc.py). Iris: the springs stay below their endless-life limit (mechanical/iris/calc.py) |
<!-- end -->

## T22 Bending bars

**Why:** all calculations of the printed parts use two numbers: the pull that is allowed along the layers, and the one that is allowed when it pulls the layers apart (second table below). They come from data sheets and guesses. Your printer, your spool, your numbers.

**You need:** 20 Bending Bars 80 x 10 x 4 (`rigs/`): 10 printed flat, 10 printed upright on the short end. Same spool, same settings, printed in at least 3 jobs. The upright ones need a brim of 5 mm. Two smooth rods of 5 to 10 mm, 64 mm apart, a third rod, a bucket, water, kitchen scale, ruler or indicator.

**Safety:** safety glasses. The bar breaks suddenly. Foam under the bucket, 5 cm drop at most.

**Steps**
1. Measure width and thickness in the middle with a caliper. Thickness counts double.
2. Bar flat over the two rods. Third rod across the middle, a loop of string from it down to the bucket.
3. Hang on 2.04 kg in all (20 N, rod and bucket included), read how far the middle sinks: `sag_at_20N_mm`. For the upright bars too.
4. Pour water in slowly, about 1 liter in 10 seconds, until it breaks. A flat bar takes about 9 liters, so use a 12 liter bucket. Weigh bucket, water and rod: `break_N = kg x 9.81`.
5. The script calculates `strength = 3 x F x L / (2 x width x thickness^2)`.

The script also says what 19 of 20 parts will stand. Compare **that** number with the allowed value, not the mean.

**Sheet:** `T22_bending_bars.csv`

<!-- values T22 -->
**Repeats:** 10 for each setting. If single readings scatter by 4 and a difference of 5 MPa matters, 8 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Bending strength, bar printed flat | MPa | 50 +/-8 | 50 +/-8 | 50 +/-8 | below 32 | Our guess. dev/simulation/fea/materials.py allows 16 MPa, about a third of the breaking value |
| Bending strength, bar printed upright (layers carry the pull) | MPa | 25 +/-4 | 25 +/-4 | 25 +/-4 | below 16 | Our guess. dev/simulation/fea/materials.py allows 8 MPa, about a third of the breaking value |
| Stiffness E, bar printed flat | MPa | 3500 +/-700 | 3500 +/-700 | 3500 +/-700 | below 1900 | Our guess. dev/simulation/fea/materials.py |
| Stiffness E, bar printed upright | MPa | 2000 +/-400 | 2000 +/-400 | 2000 +/-400 | below 1100 | Our guess. dev/simulation/fea/materials.py |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| Allowed in the calculations: flat / upright | MPa | 16 / 8 | 16 / 8 | 16 / 8 | Our guess. dev/simulation/fea/materials.py |
| So a bar 10 x 4 breaks at about: flat / upright | N | 83 / 41 | 83 / 41 | 83 / 41 | Calculated. force = 2 x width x thickness^2 x strength / 3 / span |
<!-- end -->

## T23 Insert pull-out

**Why:** the M3 inserts hold the covers and the board. The strength depends on how warm and how straight you press them in.

**You need:** 8 Insert Blocks, M3 inserts, soldering iron with the same tip and temperature as for the real parts, M3 x 20 with an eye nut or a hook, a lever 5 to 1 from a strong slat, bucket.

**Steps**
1. Press the inserts in like in the real parts. Write temperature and time into the notes.
2. Screw the block to the bench through its two holes. Hook on the M3 screw, slat as a lever: 50 mm from the pivot to the hook, 250 mm to the bucket.
3. Pour water until it gives way. `pull_N = kg x 9.81 x 5`, plus the weight of the slat.
4. Write down what broke: insert came out, block split, screw broke.

**Sheet:** `T23_insert_pull_out.csv`

<!-- values T23 -->
**Repeats:** 8 for each setting. If single readings scatter by 80 and a difference of 100 N matters, 8 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| M3 insert pulls out at | N | 630 +/-200 | 630 +/-200 | 630 +/-200 | below 300 | Our guess. the plastic round an insert of 4.7 x 4.3 mm shears at 10 MPa (careful guess) |
<!-- end -->

## T24 Bearing seats

**Why:** a printed hole is always smaller than drawn. This finds the size to draw for your printer, and shows if the plastic gives way under load.

**First print the test coupon** of your hand ([print_coupon](../../../mechanical/print_coupon/README.md), about an hour). It gives a quick size for all holes. This test here adds repeats and load.

**Which gripper:** the Link has ball bearings in printed seats (688 in the body, 695 in the arms). The Rail has none, so for a Rail leave this test out. OLGA Iris has seats of 24 and 37 mm, and this test does not show their size. It shows how far the plastic gives way under a bearing, and that counts for OLGA Iris too.

**You need:** 5 prints of the Bearing Coupon, one 688 bearing (outside 16, 5 wide, the same as a 625), caliper with inside jaws, strap or bag with 10 kg.

**Steps**
1. Measure every seat two times, at right angles, write down the mean.
2. Push the bearing in by hand: "loose" = falls out, "push" = goes in with the thumb and stays, "press" = needs a vise.
3. In the 16.10 seat of each print: bearing in, M8 screw through it (M5 for a 625), hang 10 kg on the screw sideways to the seat for 24 hours. `sink_mm` = how much the hole grew in the direction of the load.

**Sheet:** `T24_bearing_seat.csv`

<!-- values T24 -->
**Repeats:** 5 for each setting. If single readings scatter by 0.01 and a difference of 0.02 mm matters, 5 are needed (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| Bearing 16 x 5 sinks into its printed seat, 100 N for 24 h | mm | 0.03 +/-0.02 | 0.03 +/-0.02 | 0.03 +/-0.02 | above 0.1 | Our guess. Rail: docs/studies/pivots.md: 0.14 mm at the fingertip, divided by 4 for the leverage. The Rail has no such seat. Link: docs/studies/pivots.md: 0.14 mm at the fingertip, divided by 4 for the leverage. Iris: docs/studies/pivots.md: 0.14 mm at the fingertip, divided by 4 for the leverage. OLGA Iris has seats of 24 and 37 mm, this one shows only how the plastic gives way |
<!-- end -->
