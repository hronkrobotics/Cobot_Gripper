# OLGA Iris, the fits: what goes together and what does not

> **Status: calculated.** Nothing is measured yet. The limits of each part come from [process.json](process.json), most limits of printed parts are our estimate.

This page looks at every place of the Iris where a bought part sits in a print or two prints go into each other. It says how often that fits straight from the printer, how often after the test coupon, and how much work by hand is left. All numbers come from [iris_fits.py](iris_fits.py) with 200,000 random hands, the same hands as in [iris_drive.md](iris_drive.md). A typical hand is the one in the middle: half of the hands are better, half are worse. Sizes in mm, forces in N.

## In short

1. Print the coupon first. Straight from the printer 2.9 of 100 seats take a big bearing and 2.7 of 100 a small one. After the coupon it is 95 and 94.
2. Keep sandpaper and a file ready also after the coupon. 34 of 100 hands need no work at all. A typical hand has 1 place to sand or to print again, and 95 of 100 have 3 or fewer.
3. The lower end of the sector needs sandpaper most often. 13 of 100 are too thick for their bearing, that is at least one in 35 of 100 hands.
4. The steel core of each finger is glued into its arm. In a typical arm the gap is 0.17 across two flats, so the glue is 0.08 thick on each side. Straight from the printer 24 of 100 sockets are too small for the steel, after the coupon under 0.1.
5. The crown goes on the body. In 3.0 of 100 hands a nose has to be filed. The edge that one sees at the seam is 0.07 in a typical hand and 0.15 or less in 95 of 100.
6. The wave washer presses in every hand. It gets 1.20 to 1.95 of height and lifts each arm with 53 to 80 N.

![Of 100 hands, what does not fit](results/iris_fits_work.png)

## Bearing seats, sleeves and cores

How many of 100 single parts go together as they should. Too loose is not counted here, it shows as play in [iris_drive.md](iris_drive.md).

| Place | Drawn | Straight from the printer | After the coupon |
|---|---|---|---|
| Big bearing 6805 in the crown, gap for the glue | 37.12 for 37 | 2.9 | 95 |
| Small bearing 6802 in the body, it has to slide | 24.12 for 24 | 2.7 | 94 |
| Neck of the arm in the big bearing | 24.91 for 25 | 53 | 96 |
| Lower end of the sector in the small bearing | 14.94 for 15 | 41 | 87 |
| Steel core of a pivot in its hexagon pocket | 10.1 for 10 | 76 | 100 |
| Steel core of a finger in the socket of its arm, gap for the glue | 10.1 for 10 | 76 | 100 |
| Ribs of the arm in the grooves of the sector | 5.0 in 5.2 | 30 | 97 |
| Soft sleeve on its steel core, stretched by | 9.6 for 10 | 99 | 99 |

The coupon helps where the printer makes the same error every time: holes come out 0.2 too small, and the setting of the slicer takes that away. What is left changes from part to part. So a size in the middle of its limits is worth more than a better printer.

### Five sizes were changed on 2 January 2027

They lay too close to one of their limits. The seat of the big bearing went from 37.10 to 37.12, the seat of the small one from 24.10 to 24.12, the neck of the arm from 24.95 to 24.91, the lower end of the sector from 14.98 to 14.94, and the hole of the soft sleeve from 9.8 to 9.6 across flats. With the old sizes a typical hand had 4 places to work on after the coupon, now it has 1. Hands with nothing to do went from 1.2 to 34 of 100. In return the play at the fingertip of a typical hand went from 0.22 to 0.31, because the sector sits in its small bearing with more air. The big bearing is glued and the M6 clamps the neck, so more air costs nothing there.

On the same day the build guide got the film of epoxy for the steel core of each finger. Without it the plastic of the arm bends before the steel helps, and then a grip of many hours is over our limit ([strength of OLGA Iris](../../dev/simulation/fea/olga/results/iris.md)).

## How often a hand needs work by hand

| What does not fit | Places in a hand | Hands straight from the printer, of 100 | After the coupon, of 100 | What to do |
|---|---|---|---|---|
| Neck of an arm too thick for its bearing | 3 | 85 | 13 | sand it until the bearing slides on by hand |
| Lower end of a sector too thick for its bearing | 3 | 93 | 35 | sand it until the bearing slides on by hand |
| Seat in the crown too small for its bearing | 3 | 100 | 15 | scrape or sand the bore |
| Seat in the body too small for its bearing | 3 | 100 | 16 | scrape or sand the bore until the bearing drops in |
| Pocket of a pivot too small for its steel core | 6 | 81 | 0.3 | file the six flats, or warm the steel a little and press it in |
| Socket of an arm too small for the steel core of its finger | 3 | 56 | 0.1 | file the six flats until the steel goes in by hand, with room for the glue |
| Ribs of an arm too thick for the grooves | 3 | 97 | 9.3 | scrape the sides of the ribs |
| Soft sleeve sits loose | 3 | 3.6 | 3.6 | print it again with a smaller hole |
| Crown does not go on its three noses | 1 | 77 | 3.0 | file the noses |
| The four M3 of the motor unit do not all find their inserts | 1 | 0.4 | 0.4 | widen one hole of the plate to 3.8 |
| The teeth jam at one place | 1 | 14 | 0.1 | find the tooth with a marker, file it |
| Hands with nothing to do |  | under 0.1 | 34 |  |

## Heights

All four printed parts of a pivot lie with their top face on the bed, so the first layer does not change the chain of heights.

The drawing leaves 1.40 for the wave washer. Bearings are never wider than their size and tall prints come out a little too tall, so a typical hand has 1.57. The washer in the buy list (Smalley SSB-0095, free height 3.56, 66.7 N at 1.57) presses in every hand. The washer of the first buy list is only 1.70 high when it is free: 16 of 100 pivots would have had no spring force at all. So do not buy a flat one as a replacement.

Above and below the steel core of a pivot there is 0.39 to 1.20 of air in all. So its two M6 press on the plastic and hold arm, bearing and sector together. Between arm and crown there is 0.65 to 1.10 of air, between sector and body 0.29 to 0.87: nothing rubs. 5.3 to 6.5 of thread sit in each M4 insert of the crown.

## Limits

They were fixed before the calculation.

| Question | Limit | Why |
|---|---|---|
| Gap for the glue of a 6805 | 0.02 to 0.15 | the film of glue that epoxy fills well, the same limit as for the small bearings of OLGA Link |
| Gap of a 6802 in the body | 0.02 to 0.2 | below 0.02 the wave washer cannot push the bearing up, above 0.20 the fingertip gets 0.4 mm of play from this seat alone |
| Neck or lower end in its bearing | 0 to 0.15 | below 0 the part does not go into the bearing, above 0.15 it rattles in it |
| Steel core of a pivot in its pocket | 0 to 0.35 | below 0 the steel does not go in, above 0.35 it rattles until its two screws are tight |
| Gap for the glue of a steel core in its arm | 0 to 0.5 | below 0 the steel does not go in, up to 0.50 the epoxy fills the rest, the same limit as for the glued M4 sleeves of OLGA Link |
| Ribs in their grooves | 0.02 to 0.35 | below 0.02 the arm does not go on by hand, above 0.35 it can stand 1.7 mm off at the fingertip |
| Soft sleeve, stretched by | 0.05 to 0.6 | below 0.05 the soft sleeve comes off with the part, above 0.60 nobody can push it on |
| Noses, screws, ends of the cores | 0 or more | below 0 it does not go together |
| Height for the wave washer | 0.4 to 3.3 | flat at 0.3, free at 3.56: between these it always presses, with 6 to 110 N |
| Air between parts that turn | 0.1 or more | turning parts must not rub |
| Edge at the outside | 0.3 or less | an edge of 0.3 mm can be seen and felt |
| Thread in an M4 insert | 4 or more | as long as the screw is thick |

## All stacks

"Usual" holds 99.7 of 100 parts or hands. "Outside" is the share outside the need, too tight and too loose together.

| Stack | State | Needed | Drawn | Worst case | Usual | Half of the hands are below | Outside, of 100 | Verdict | Biggest causes |
|---|---|---|---|---|---|---|---|---|---|
| Big bearing 6805 in the crown, gap for the glue | as printed | 0.02 to 0.15, mm | 0.12 | -0.24 to 0.08 | -0.21 to 0.05 | -0.07 | 97 | does not fit | bore for the big bearing 100 % |
| Big bearing 6805 in the crown, gap for the glue | our pages today | 0.02 to 0.15, mm | 0.12 | -0.03 to 0.23 | -0.01 to 0.20 | 0.08 | 12 | does not fit | bore for the big bearing 100 % |
| Small bearing 6802 in the body, it has to slide | as printed | 0.02 to 0.2, mm | 0.12 | -0.24 to 0.08 | -0.21 to 0.05 | -0.07 | 97 | does not fit | bore for the small bearing 100 % |
| Small bearing 6802 in the body, it has to slide | our pages today | 0.02 to 0.2, mm | 0.12 | -0.03 to 0.23 | -0.01 to 0.20 | 0.08 | 5.8 | does not fit | bore for the small bearing 100 % |
| Neck of the arm in the big bearing | as printed | 0 to 0.15, mm | 0.09 | -0.29 to 0.26 | -0.23 to 0.22 | 0.01 | 52 | does not fit | neck of the arm 100 % |
| Neck of the arm in the big bearing | our pages today | 0 to 0.15, mm | 0.09 | -0.07 to 0.24 | -0.07 to 0.23 | 0.09 | 14 | does not fit | neck of the arm 100 % |
| Lower end of the sector in the small bearing | as printed | 0 to 0.15, mm | 0.06 | -0.32 to 0.23 | -0.26 to 0.19 | -0.02 | 61 | does not fit | lower end of the sector 100 % |
| Lower end of the sector in the small bearing | our pages today | 0 to 0.15, mm | 0.06 | -0.10 to 0.21 | -0.09 to 0.20 | 0.06 | 16 | does not fit | lower end of the sector 100 % |
| Steel core of a pivot in its hexagon pocket | as printed | 0 to 0.35, mm | 0.10 | -0.25 to 0.32 | -0.15 to 0.24 | 0.05 | 24 | does not fit | pocket for the steel core, arm 72 %; steel core across flats, arm 28 % |
| Steel core of a pivot in its hexagon pocket | our pages today | 0 to 0.35, mm | 0.10 | -0.05 to 0.42 | 0.01 to 0.33 | 0.17 | 0.1 | fits in practice | pocket for the steel core, arm 56 %; steel core across flats, arm 44 % |
| Steel core of a finger in the socket of its arm, gap for the glue | as printed | 0 to 0.5, mm | 0.10 | -0.25 to 0.32 | -0.14 to 0.24 | 0.05 | 24 | does not fit | socket for the steel core, finger 72 %; steel core across flats, finger 28 % |
| Steel core of a finger in the socket of its arm, gap for the glue | our pages today | 0 to 0.5, mm | 0.10 | -0.05 to 0.42 | 0.01 to 0.33 | 0.17 | under 0.1 | fits in practice | socket for the steel core, finger 56 %; steel core across flats, finger 44 % |
| Ribs of the arm in the grooves of the sector | as printed | 0.02 to 0.35, mm | 0.20 | -0.52 to 0.37 | -0.34 to 0.24 | -0.04 | 70 | does not fit | ribs of the arm 70 %; grooves of the sector 30 % |
| Ribs of the arm in the grooves of the sector | our pages today | 0.02 to 0.35, mm | 0.20 | -0.15 to 0.45 | -0.06 to 0.36 | 0.15 | 3.4 | tight | grooves of the sector 50 %; ribs of the arm 50 % |
| Soft sleeve on its steel core, stretched by | as printed | 0.05 to 0.6, mm | 0.40 | -0.12 to 0.70 | -0.03 to 0.61 | 0.29 | 1.4 | tight | hexagon hole of the soft sleeve 88 %; steel core across flats, finger 12 % |
| Soft sleeve on its steel core, stretched by | our pages today | 0.05 to 0.6, mm | 0.40 | -0.12 to 0.70 | -0.03 to 0.61 | 0.29 | 1.4 | tight | hexagon hole of the soft sleeve 88 %; steel core across flats, finger 12 % |
| Three noses of the crown in their holes, room that is left | as printed | 0 or more, mm | 0.15 | -0.47 to 0.21 | -0.21 to 0.11 | -0.04 | 77 | does not fit | noses of the crown 63 %; holes for the noses 20 % |
| Three noses of the crown in their holes, room that is left | our pages today | 0 or more, mm | 0.15 | -0.26 to 0.28 | -0.05 to 0.19 | 0.08 | 3.0 | tight | noses of the crown 39 %; holes for the noses 27 % |
| Four M3 of the motor unit find their inserts, room that is left | as printed | 0 or more, mm | 0.23 | -0.26 to 0.28 | -0.02 to 0.22 | 0.12 | 0.4 | tight | holes of the motor plate 18 %; M3 insert 2 against its hole in the plate, x 6 % |
| Four M3 of the motor unit find their inserts, room that is left | our pages today | 0 or more, mm | 0.23 | -0.26 to 0.28 | -0.02 to 0.22 | 0.12 | 0.4 | tight | holes of the motor plate 18 %; M3 insert 2 against its hole in the plate, x 6 % |
| Edge at the outside, crown beside the body | as printed | 0.3 or less, mm | 0.00 | 0.00 to 0.69 | 0.01 to 0.24 | 0.08 | under 0.1 | fits in practice | outside of the crown 15 %; outside of the body 15 % |
| Edge at the outside, crown beside the body | our pages today | 0.3 or less, mm | 0.00 | 0.00 to 0.63 | 0.01 to 0.23 | 0.07 | under 0.1 | fits in practice | crown, how far 12 %; outside of the crown 8 % |
| Height left for the wave washer | our pages today | 0.4 to 3.3, mm | 1.40 | 0.80 to 2.39 | 1.20 to 1.95 | 1.57 | under 0.1 | fits, also at the worst case | body, seam to the ledge 32 %; crown, seam to the lip over the bearing 32 % |
| Steel core in a pivot, air at its ends | our pages today | 0 or more, mm | 0.80 | 0.08 to 1.55 | 0.39 to 1.20 | 0.79 | under 0.1 | fits, also at the worst case | steel core, length 54 %; sector, its top to the floor of the pocket 30 % |
| Air between an arm and the crown | our pages today | 0.1 or more, mm | 1.00 | 0.48 to 1.27 | 0.65 to 1.10 | 0.88 | under 0.1 | fits, also at the worst case | crown, lip over the bearing 43 %; arm leans down at its end 30 % |
| Air between a sector and the body | our pages today | 0.1 or more, mm | 0.60 | -0.05 to 1.17 | 0.29 to 0.87 | 0.57 | under 0.1 | fits in practice | crown, seam to the lip over the bearing 55 %; sector, height of its teeth 24 % |
| M4 x 35 of the crown, length of thread in its insert | our pages today | 4 or more, mm | 6.10 | 4.80 to 6.95 | 5.27 to 6.53 | 5.90 | under 0.1 | fits, also at the worst case | screw 61 %; insert melted too deep 17 % |
| M6 x 12 in a steel core, length of thread | our pages today | 6 or more, mm | 6.80 | 5.85 to 7.75 | 6.31 to 7.30 | 6.80 | under 0.1 | fits in practice | screw 49 %; air at the end of the core 25 % |

## What we do not know

- How much a printed PET-CF bore differs from hole to hole on the same plate. We count -0.15 to +0.10 after the coupon, from a printer of the same class and another fiber filled plastic.
- How round the printed necks are. A seam or an oval of 0.1 would make more of them too thick than counted here.
- The soft sleeve: a print service gives +/-0.5 for TPU 95A, we count +/-0.30.
- How well the glue fills the socket of an arm. Where a bubble stays, the steel can tilt until it touches the plastic, and the arm is weaker there ([strength of OLGA Iris](../../dev/simulation/fea/olga/results/iris.md)).
