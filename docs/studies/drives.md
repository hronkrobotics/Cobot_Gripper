Study from December 2026. The final design differs, see [decisions](../decisions.md).

# Which drive for which hand

Nothing is built. Every number here is calculated, or taken from a page of the maker. Prices are in US$ from December 2026, before shipping and tax, and machining prices are guesses.

**In short:** 25 drives (13 for rails, 12 for arms) were compared for two kinds of hand. For jaws on rails, one gear between two racks won, and it is in the final OLGA Rail. For swinging arms, a rack with long levers won. It was dropped later, when everything had to fit into one body, and a cam disc took its place in OLGA Link. The motor stayed the same in both: CubeMars AK45-10.

## How the drives were compared

1. Every drive got the same [assumptions](assumptions.md): same clearances, friction, prices and power limit. Each one was calculated, then calculated again separately.
2. Several rankings were made by judgement, each without looking at the others: four for the rail hand, three for the arm hand.
3. A score with 15 criteria put numbers on it, see the table below. Twelve of them are calculated numbers, three are marks given by judgement.
4. Then the weights and the input numbers were shaken at random, to see if the winner stays the winner.

A gap of 1 to 2 points in the score means nothing. It is inside the noise.

| Criterion | Weight, % | | Criterion | Weight, % |
|---|---|---|---|---|
| free play at the fingertip, pushed by hand | 12 | | play in normal motion, springs helping | 7 |
| force it can hold for ever | 11 | | bend of the fingertip at 50 N | 6 |
| smallest force it can control | 11 | | cost if you start from nothing | 6 |
| grip left without power | 10 | | easy to build and adjust (judgement) | 6 |
| cost if you have a motor | 9 | | time for a full stroke | 5 |
| mass | 5 | | wear, dust and rough use (judgement) | 3 |
| height | 4 | | low risk (judgement) | 2 |
| width | 3 | | | |

## Hand with jaws on rails

| Score | Drive | Play, mm | Bend at 50 N, mm | Force for ever, N | Full stroke, s | Cost with / without a motor at hand, US$ | Mass, g | In one line |
|---|---|---|---|---|---|---|---|---|
| **75.4** | **AK45-10, one gear, two racks, flat body** | 0.10 | 0.13 | 120 | 0.59 | 305 / 461 | 1461 | **won.** Cheapest one with this motor, room for the board beside the motor |
| 75.2 | the same, motor standing on the flange | 0.08 | 0.11 | 120 | 0.59 | 317 / 473 | 1602 | nearly the same, a bit heavier |
| 73.8 | the same, one body for two kinds of motor | 0.09 | 0.14 | 112 | 0.53 | 344 / 500 | 1448 | also takes a NEMA 17 |
| 73.4 | ball screw on one jaw, rack to the other | 0.06 | 0.14 | 107 | 0.98 | 431 / 440 | 1851 | finest force, but heavy and hard to build |
| 72.7 | NEMA 17, belt, steel bands | 0.22 | 0.34 | 68 | 0.76 | 204 / 214 | 1407 | cheapest, least proven |
| 72.4 | NEMA 17, screw with left and right thread | 0.13 | 0.06 | 87 | 1.35 | 306 / 315 | 1237 | light, but slow, and the nuts wear |
| 72.2 | AK45-10, steel bands | 0.03 | 0.25 | 100 | 0.46 | 342 / 498 | 1450 | least play, but bands are easy to damage |
| 71.0 | NEMA 17 with gearbox, one gear, two racks | 0.09 | 0.14 | 123 | 1.28 | 283 / 283 | 1647 | best of the cheap ones, slower and heavier |

Also compared, with a lower score: a plain NEMA 17 on the racks, a belt, a crank and a worm gear.

**Why gear and racks won.** No single number did it. The scores are close together. But a hand with this motor, one gear and two racks was in first place in all four rankings made by judgement (the flat body came later and got the marks of the standing one), and in 56 % of the runs with shaken numbers. The next drive came to 11 %. All parts that wear are bought, hardened and cheap (about US$4 for the gear, US$5 for a rack).

**What became of it.** It is the drive of the final OLGA Rail. The numbers moved: play <!--=rail.play_mm-->0.02<!--/--> mm because the closing springs hide the rest (<!--=rail.play_no_springs_mm-->0.27<!--/--> mm without them), mass <!--=rail.mass_kg-->1.40<!--/--> kg, and <!--=rail.torque_always_Nm-->1.05<!--/--> N m from the motor all the time instead of 1.5 N m, so that the plastic stays cool enough.

## Hand with swinging arms

| Ranks by judgement | Drive | Play, pivots preloaded / only clamped, mm | Bend at 50 N, mm | Force for ever, N | Cost with / without a motor at hand, US$ | Mass, g | In one line |
|---|---|---|---|---|---|---|---|
| **1, 1, 1** | **AK45-10, one gear, one rack on a sliding block that turns two long crossing levers** | 0.03 / 0.15 | 0.43 | 94 | 718 / 873 | 1766 | **won this round**, dropped later |
| 2, 3, 2 | AK45-10, hardened gears on the arms | 0.01 / 0.04 | 0.27 | 109 | 421 / 577 | 1680 | about US$300 cheaper, but a gear with only a few teeth in use, the weak point of the first design |
| 3, 2, 3 | AK45-10, ball screw and sliding block | 0.09 / 0.20 | 0.37 | 125 | 744 / 900 | 1919 | two motor turns per stroke, so it must find zero again after every power cut |

Also compared: two drives with the bigger motor AK45-36, one with two motors, a spiral cam ("needs very exact machining"), and three with a NEMA 17 and a screw or worm gear (1 to 2.5 s per stroke, 0.17 to 0.31 mm of play).

**Why the rack with long levers won.** It is a block on a real rail, no gear with a few teeth. The levers are 62 mm long, so 0.1 mm of play at the block is only about 0.15 mm at the fingertip. The motor turns 237 degrees for the full stroke, so it knows its position as soon as the power is back.

**Why it was dropped.** In this round the motor and the electronics box stood behind the hand:

![Three views of the old layout: motor and electronics box stand out behind the hand](img/block_layout.jpg)

A block behind the hand hits the wall of a bin before the fingers reach the part. So the rule changed: motor, drive, springs and board must sit in one closed body. The long levers do not fit into a slim one, and with 1.77 kg the hand was already too heavy. Four new [bodies](bodies.md) were drawn for the arms, and the cam disc won. A spiral cam had looked too demanding in this study. It still is the most demanding part of OLGA Link, but it saves the rail, the rack, the block and the levers.

**What became of it.** OLGA Link has the cam disc, <!--=link.mass_kg-->1.29<!--/--> kg, <!--=link.play_mm-->0.05<!--/--> mm of play with the springs (<!--=link.play_no_springs_mm-->0.53<!--/--> mm without), and the motor turns about <!--=link.motor_turn_deg-->262<!--/--> degrees for the full stroke.

## AK45-10 or NEMA 17?

The cleanest comparison is the body that takes either motor:

| | AK45-10 V3.0 KV75 | NEMA 17 with 10:1 gearbox |
|---|---|---|
| Price of the motor | US$155.90 | about US$23 |
| Cost of the drive, everything bought | US$500 | US$314 |
| Full stroke | 0.5 s | 1.0 s |
| Mass of the hand | 1448 g | 1746 g |
| Force per finger | 112 N | 100 N |
| Play | 0.09 mm | 0.09 mm |
| Feels the part | yes, from the motor current. You can push it back by hand | poorly, needs an extra sensor |
| Position after power on | known at once | needs a second sensor or homing |
| Holding a part | 0.1 to 0.2 A | full coil current all the time, or less force |

The AK45-10 won. If you start from nothing it costs about US$190 more. For that the hand is twice as fast, 300 g lighter, 35 mm shorter, and it can feel what it grips. Play is not the reason, both have the same.

## Where money helps

- **Spend it on** hardened bought gears, rails with two blocks per jaw, and good bearings in the arms.
- **Save it on** housings, covers and fingers, which are printed. Metal parts are flat plates where possible.
- A screw, a worm or a special gear without play was not worth its price: closing springs take the play out of motor and gears for a few dollars, and they hold the part when the power goes.

## What was open, and what it is now

| Open in the study | Now |
|---|---|
| Machining prices are guesses, by up to a factor of two | still true, no shop has given a quote |
| When the power fails, the springs close an open hand fast | the board brakes the motor with a transistor instead of the relay and resistor planned here. Simulated, not tested |
| Preloaded pivots were never built | the final arms use bonded bearings without a preload. Also not built yet |
| The current limit of the tool plug of the CR3 is not published | still not known, start with a low limit |
| How the motor behaves when its data cable breaks | still a bench test, see the [test plan](../../dev/tests/README.md) |
