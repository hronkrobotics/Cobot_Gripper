# OLGA Iris, the drive: how the errors add up

> **Status: calculated.** Nothing is measured yet. The limits of each part come from [process.json](process.json), most limits of printed parts are our estimate.

This page follows the drive of the Iris: motor unit, steel gear, three toothed sectors, three arms, three fingers and three springs. It says what is left when every part is a little off, how well the three fingers meet, and what has to be done by hand. All numbers come from [iris_drive.py](iris_drive.py): 200,000 random hands, each with 120 errors. The way of counting is on the [first page](README.md#how-the-calculation-works). The fits of bearings, cores and screws are in [iris_fits.md](iris_fits.md). The steps are those of the [build guide](../iris/BUILD.md). A typical hand is the one in the middle: half of the hands are better, half are worse. Sizes in mm, forces in N.

## In short

1. The teeth run free since the change of 2 January 2027. With the first drawings 10 of 100 hands had a place where the teeth jam. Now the teeth have 0.30 of play instead of 0.20, and the gear finds its middle before the motor unit is screwed tight: 0.1 of 100.
2. A fingertip has 0.31 of play in a typical hand while its spring presses, and 0.51 or less in 95 of 100. Our limit is 0.6.
3. The three fingers do not arrive at the same moment. At 80 mm the last one is 0.42 behind the first in a typical hand, and 0.88 or less in 95 of 100.
4. A round part that can move is still held by three equal forces, because the fingers push it to the place where all three touch. That place is 0.28 from the axis of the hand in a typical hand and 0.57 or less in 95 of 100. Our limit is 1.0. Under 0.1 of 100 hands miss it.
5. A part that cannot move gets three different forces. With 30 N as the mean, the strongest finger of a typical hand presses with 40 N and the weakest with 19 N. In 0.3 of 100 hands one finger does not touch at all.
6. A small gauge would make the hand twice as exact. The last finger is then 0.17 behind the first instead of 0.42, and a held part is 0.16 off the axis instead of 0.28. It lasts only as long as no fingertip is pushed with more than about 30 N. Our guide does not have this step.
7. Without power the closed fingers hold with little force. 4.9 N are left at each finger after friction, and 56 of 100 hands are below the 5 N that we ask of the other hands.

![Where the middle of a held round part lies](results/iris_drive_center.png)

## What the builder does

### Big bearings, step 1

Each 6805 goes in with a thin film of epoxy on its outer ring. Its printed seat is 0.08 wider than the bearing in the middle case. Without glue the arm can rock in it. With the first drawings the play of a fingertip was 0.17, 0.41 and 0.67 in 5, 50 and 95 of 100 hands without glue, and 0.08, 0.22 and 0.40 with it.

The small bearing under each sector cannot be glued, because its wave washer has to lift it. Since 2 January 2027 it has more air outside and inside, so that most of these parts go together without sandpaper ([iris_fits.md](iris_fits.md#bearing-seats-sleeves-and-cores)). That costs 0.09 of play at the fingertip of a typical hand: now it is 0.14, 0.31 and 0.51.

### Steel cores of the fingers, step 1

Each finger stands on a steel core that is glued into the socket of its arm. The glue holds the core where it stands, so it does not tilt when the finger is pushed. It does not put the core into the middle of the socket. We count 0.10 for that, and 0.10 for the place of the socket in the arm. A core exactly in the middle would not help: the last finger would still be 0.42 behind the first in a typical hand.

### Gear and motor unit, steps 2, 7 and 8

The teeth of the gear swing 0.10 at most against a pointer. When the motor unit goes into the body, its four M3 stay one turn loose until the hand was opened 20 mm on a string and closed by its springs, five times. Teeth that are too tight push the motor unit away, as far as its holes let it. Then the screws are tightened.

| What is done | Hands with a tight place in the teeth, of 100 | Play of a fingertip while its spring presses: half of the hands below (5 to 95 of 100) | Middle of a held part off the axis, 80 mm open: half below (95 of 100 below) | Last finger behind the first: half below (95 of 100 below) | Hands in which that is more than 0.8, of 100 |
|---|---|---|---|---|---|
| First drawings, play 0.20 | 10 | 0.41 (0.17 to 0.67) | 0.28 (0.58) | 0.42 (0.89) | 8.7 |
| Motor unit centered | 5.2 | 0.41 (0.17 to 0.67) | 0.28 (0.58) | 0.42 (0.88) | 8.1 |
| Play 0.30 | 0.6 | 0.41 (0.17 to 0.67) | 0.28 (0.58) | 0.42 (0.89) | 8.7 |
| Play 0.30 and motor unit centered | 0.3 | 0.41 (0.17 to 0.67) | 0.28 (0.58) | 0.42 (0.88) | 8.2 |
| The same, and the big bearings glued | 0.3 | 0.22 (0.08 to 0.40) | 0.27 (0.57) | 0.42 (0.88) | 8.5 |
| The same, and every arm pushed outward | 0.1 | 0.22 (0.08 to 0.40) | 0.27 (0.56) | 0.42 (0.87) | 8.1 |
| The same, and more air at the bearings: our pages today | 0.1 | 0.31 (0.14 to 0.51) | 0.27 (0.57) | 0.42 (0.88) | 8.4 |
| Our pages today, but with the hand opened all the way while the gear finds the middle | under 0.1 | 0.31 (0.14 to 0.51) | 0.27 (0.57) | 0.42 (0.88) | 8.4 |
| Our pages today, if the three arms come out of the printer alike | 0.1 | 0.31 (0.14 to 0.51) | 0.24 (0.51) | 0.38 (0.79) | 4.7 |
| Arms set with the gauge instead | 0.3 | 0.31 (0.14 to 0.51) | 0.16 (0.34) | 0.17 (0.38) | under 0.1 |

### Arms, step 8

The three ribs under each arm have 0.1 of play to each side. At the fingertip that is about 0.4 to each side, more than any other error. The guide says: push the arm outward while you tighten it. That takes the hands in which the last finger is too late from 8.5 to 8.1 of 100. It brings more when the three arms come out of the printer alike, and we do not know if they do.

After that only friction under the M6 on top holds the arm, up to about 30 N at its fingertip, 80 mm open (0.5 N m, friction 0.2, the head of the screw not counted). A grip from outside pushes the arm against its ribs, where it stands already. A finger that is pulled outward harder than that, for example when it catches on something, moves to the other end of its ribs, 0.6 at the fingertip. Then it stays there until a grip from outside is just as hard. A grip from inside is too weak for that.

To close the hand on a loose round bar does not help, because three fingers always meet on a bar that can move. It takes a post that stands still in the middle of the crown. This is our proposal:

1. The crown gets a round recess in the middle of its top, 10.2 wide and 1.6 deep. The gauge is a printed post 40 thick and 64 high with a pin of 10.0 that goes into the recess.
2. Do this after the first brake test, with the board on the motor lead. Open the hand on the string, set the gauge in and let the springs close the hand on it.
3. Loosen the three M6 on top of the arms by half a turn. Push each finger against the post and tighten its M6 again. The drop of Loctite belongs to this moment, not to the first time.

This proposal has a weak point. Only friction holds an arm in this place, and the hardest grip at 80 mm presses with 30 N on each finger, as much as friction can hold. So a hard grip can move the arms to the end of their ribs, and the work with the gauge is lost.

## What matters most

Each line lets only one group of errors act, all others are as drawn. The number is how far the middle of a held part moves, 95 of 100 hands below, 80 mm open.

| What is off | Our pages today | With the gauge |
|---|---|---|
| Arms turned in the play of their ribs | 0.28 | 0.06 |
| Crown pushed or turned on its three noses | 0.26 | 0.20 |
| Motor unit off the middle | 0.25 | 0.17 |
| Fingers and sectors not straight | 0.22 | 0.07 |
| Places of the six bearing seats | 0.21 | 0.10 |
| Air in and around the bearings | 0.18 | 0.13 |
| Teeth of the three sectors not equal | 0.03 | 0.06 |

### Teeth

The printed teeth make most of the spread. 0.1 more plastic on each face takes 0.2 of play away, so the flow of the printer matters more than the place of any bearing. After some weeks the play grows by 0.00 to 0.03. Body, crown and sectors are the same plastic and grow together when they get warm or damp.

### Play at the fingertip

While the springs press it is 0.14, 0.31 and 0.51 in 5, 50 and 95 of 100 hands. When something pulls a finger outward harder than its spring, the teeth and the gearbox of the motor add their play: 0.55, 0.80 and 1.07. 91 of 100 hands are then above 0.6, and 100 of 100 above the 0.3 that we ask of OLGA Rail. Here the larger play in the teeth has its price.

### Middle of a held part

Closed, at 80 mm and at 150 mm half of the hands are within 0.29, 0.28 and 0.23. A robot can learn a constant error. It cannot learn that the middle moves when the opening changes: 0.28 in a typical hand between closed and 150 mm, and more than 0.5 in 11 of 100 hands. With the gauge that is 3.4 of 100.

### A part that cannot move

The play of the teeth helps here. The first finger that touches waits with the force of its spring, about 13 N at 80 mm, until the motor has taken up the play of its teeth. Then it gives way until the others arrive. With the gauge the strongest finger of a typical hand has 36 N instead of 40, and the weakest 24 instead of 19.

We count 50 N/mm for one fingertip, from the [strength calculation](../../dev/simulation/fea/olga/results/iris.md) of the whole hand. A stiffer hand would share the force worse. If only the arms and their bearings gave way (147 N/mm), the strongest finger of a typical hand would have 53 N and the weakest 13, and in 11 of 100 hands one finger would not touch at all.

### Heights and opening

One fingertip stands up to 0.48 higher than another in 95 of 100 hands, mostly because the soft sleeves are not equally long. The first sector meets its rubber stop at 150.71 to 152.46 of opening, so the hand opens to 150.

### Springs

The springs are wound by 80 degrees when the hand is closed. Then 3.7 to 6.1 N are left at a closed finger without power. To keep the hand open at 150 mm takes 0.96 to 1.08 N m, and the motor can hold 1.10 for ever. The same springs can be wound more, but what the closed hand wins, the open hand loses:

| Wound in the closed hand | Each finger without power, closed: half of the hands below (5 to 95 of 100) | Less than 5 N, of 100 hands | Torque to wait at 150 mm | More than 1.10 N m, of 100 hands | 99 of 100 hands can wait at |
|---|---|---|---|---|---|
| 80°, as drawn | 4.9 N (3.7 to 6.1) | 56 | 1.02 N m (0.96 to 1.08) | 1.2 | 145 mm |
| 84° | 5.2 N (4.1 to 6.4) | 38 | 1.04 N m (0.97 to 1.10) | 4.4 | 145 mm |
| 88° | 5.6 N (4.4 to 6.8) | 22 | 1.06 N m (0.99 to 1.12) | 12 | 140 mm |
| 92° | 5.9 N (4.8 to 7.1) | 10 | 1.08 N m (1.01 to 1.14) | 26 | 140 mm |
| 96° | 6.3 N (5.1 to 7.5) | 3.6 | 1.10 N m (1.03 to 1.16) | 46 | 135 mm |

This spring cannot give both in every hand. A softer one with more turns can, see [the experiments](../../dev/simulation/experiments/iris/README.md). The winding does not change the play of a fingertip. It only changes how hard one must pull before the play of the teeth shows. At 88 degrees the spring keeps 9 degrees or more to its limit.

![Play of the teeth](results/iris_drive_teeth.png)

## Limits

They were fixed before the calculation.

| Question | Limit | Why |
|---|---|---|
| Play of the teeth at the tightest place | 0 or more | below 0 the teeth jam at one place of the stroke |
| Play of one fingertip | 0.6 or less | the same limit as for OLGA Link, whose arms also turn in bearings |
| Middle of a held round part off the axis of the hand | 1.0 or less | the same limit as for the tool point of OLGA Link and OLGA Rail |
| The same middle moves while the opening changes | 0.5 or less | half of the limit above. A robot can learn a constant error, but not one that changes with the size of the part |
| Last finger behind the first one, part that cannot move | 0.8 or less | so far the first finger gives way before the torque is reached that the firmware allows: 0.25 from the teeth, 0.6 from the arm, which then carries 89 N at 147 N/mm. This counts arm and bearings only. The whole hand gives way more, so 0.8 is on the safe side |
| One fingertip higher than another | 0.5 or less | the same limit as for OLGA Link |
| Opening at the rubber stops | 150 or more | the opening that our pages promise |
| Force of a finger without power, closed | 5 N or more | the same limit as for OLGA Rail: below it the teeth are not pressed to one side any more |
| Torque to keep the hand open at 150 mm | 1.1 N m or less | the torque that the motor can hold for ever, motion.json |

## All stacks

"Usual" holds 99.7 of 100 hands. "Outside" is the share of hands outside the need. Worst case means all errors of a hand at their limits at once, each in the worst direction. No hand is like this. "Before the change" are the drawings of 1 January 2027 after the coupon. In "as printed" the parts that are too tight were scraped until they fit, see [iris_fits.md](iris_fits.md). "With both proposals" has the gauge for the arms and springs that are wound by 88 degrees, which our guide does not have.

| Stack | State | Needed | Drawn | Worst case | Usual | Half of the hands are below | Outside, of 100 | Verdict | Biggest causes |
|---|---|---|---|---|---|---|---|---|---|
| Teeth, play at the tightest place of the whole stroke | before the change | 0 or more, mm | 0.20 | -1.01 to 0.67 | -0.14 to 0.30 | 0.10 | 10 | does not fit | plastic on the tooth faces, all sectors 40 %; teeth of the gear thinner 11 % |
| Teeth, play at the tightest place of the whole stroke | as printed | 0 or more, mm | 0.30 | -0.98 to 0.80 | -0.20 to 0.39 | 0.10 | 14 | does not fit | plastic on the tooth faces, all sectors 71 %; gear off the axis of the motor 5 % |
| Teeth, play at the tightest place of the whole stroke | our pages today | 0 or more, mm | 0.30 | -0.69 to 0.79 | 0.01 to 0.42 | 0.22 | 0.1 | fits in practice | plastic on the tooth faces, all sectors 41 %; teeth of the gear thinner 11 % |
| Teeth, play at the tightest place of the whole stroke | with both proposals | 0 or more, mm | 0.30 | -0.91 to 0.79 | -0.01 to 0.40 | 0.20 | 0.3 | fits in practice | plastic on the tooth faces, all sectors 40 %; teeth of the gear thinner 11 % |
| Play of one fingertip while its spring presses, 80 mm open | before the change | 0.6 or less, mm | 0.52 | 0.02 to 1.34 | 0.06 to 0.89 | 0.41 | 12 | does not fit | bore for the big bearing, front 58 %; bore for the small bearing, front 24 % |
| Play of one fingertip while its spring presses, 80 mm open | as printed | 0.6 or less, mm | 0.33 | 0.02 to 0.64 | 0.02 to 0.41 | 0.07 | under 0.1 | fits in practice | lower end of the sector, front 94 % |
| Play of one fingertip while its spring presses, 80 mm open | our pages today | 0.6 or less, mm | 0.33 | 0.02 to 0.87 | 0.05 to 0.66 | 0.31 | 0.8 | tight | lower end of the sector, front 52 %; bore for the small bearing, front 46 % |
| Play of one fingertip while its spring presses, 80 mm open | with both proposals | 0.6 or less, mm | 0.33 | 0.02 to 0.87 | 0.05 to 0.66 | 0.31 | 0.8 | tight | lower end of the sector, front 52 %; bore for the small bearing, front 46 % |
| Play of one fingertip without spring force, 80 mm open | before the change | 0.6 or less, mm | 0.83 | 0.10 to 2.84 | 0.24 to 1.33 | 0.76 | 80 | does not fit | bore for the big bearing, front 37 %; bore for the small bearing, front 16 % |
| Play of one fingertip without spring force, 80 mm open | as printed | 0.6 or less, mm | 0.79 | 0.10 to 2.41 | 0.11 to 1.00 | 0.47 | 22 | does not fit | plastic on the tooth faces, all sectors 44 %; lower end of the sector, front 21 % |
| Play of one fingertip without spring force, 80 mm open | our pages today | 0.6 or less, mm | 0.79 | 0.10 to 2.38 | 0.36 to 1.28 | 0.80 | 91 | does not fit | lower end of the sector, front 27 %; bore for the small bearing, front 24 % |
| Play of one fingertip without spring force, 80 mm open | with both proposals | 0.6 or less, mm | 0.77 | 0.10 to 2.50 | 0.34 to 1.26 | 0.78 | 88 | does not fit | lower end of the sector, front 26 %; bore for the small bearing, front 23 % |
| Middle of a held round part, distance from the axis of the hand, closed | before the change | 1 or less, mm | 0.00 | 0.00 to 5.36 | 0.01 to 0.90 | 0.29 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, closed | as printed | 1 or less, mm | 0.00 | 0.00 to 4.76 | 0.01 to 0.79 | 0.25 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, closed | our pages today | 1 or less, mm | 0.00 | 0.00 to 5.33 | 0.01 to 0.88 | 0.29 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, closed | with both proposals | 1 or less, mm | 0.00 | 0.00 to 4.21 | 0.01 to 0.49 | 0.15 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 80 mm open | before the change | 1 or less, mm | 0.00 | 0.00 to 4.91 | 0.01 to 0.87 | 0.28 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 80 mm open | as printed | 1 or less, mm | 0.00 | 0.00 to 4.44 | 0.01 to 0.76 | 0.24 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 80 mm open | our pages today | 1 or less, mm | 0.00 | 0.00 to 5.10 | 0.01 to 0.85 | 0.28 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 80 mm open | with both proposals | 1 or less, mm | 0.00 | 0.00 to 4.37 | 0.01 to 0.53 | 0.16 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 150 mm open | before the change | 1 or less, mm | 0.00 | 0.00 to 4.79 | 0.01 to 0.78 | 0.24 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 150 mm open | as printed | 1 or less, mm | 0.00 | 0.00 to 3.56 | 0.01 to 0.61 | 0.20 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 150 mm open | our pages today | 1 or less, mm | 0.00 | 0.00 to 4.55 | 0.01 to 0.74 | 0.23 | under 0.1 | fits in practice |  |
| Middle of a held round part, distance from the axis of the hand, 150 mm open | with both proposals | 1 or less, mm | 0.00 | 0.00 to 4.29 | 0.01 to 0.69 | 0.21 | under 0.1 | fits in practice | crown, how far 3 % |
| The same middle moves between closed and 150 mm | before the change | 0.5 or less, mm | 0.00 | 0.00 to 5.76 | 0.01 to 0.91 | 0.29 | 14 | does not fit |  |
| The same middle moves between closed and 150 mm | as printed | 0.5 or less, mm | 0.00 | 0.00 to 5.13 | 0.01 to 0.82 | 0.26 | 8.3 | does not fit |  |
| The same middle moves between closed and 150 mm | our pages today | 0.5 or less, mm | 0.00 | 0.00 to 5.44 | 0.01 to 0.87 | 0.28 | 11 | does not fit |  |
| The same middle moves between closed and 150 mm | with both proposals | 0.5 or less, mm | 0.00 | 0.00 to 4.49 | 0.01 to 0.70 | 0.23 | 3.4 | tight |  |
| Last finger behind the first one, part that cannot move, closed | before the change | 0.8 or less, mm | 0.00 | 0.00 to 7.03 | 0.02 to 1.43 | 0.46 | 13 | does not fit |  |
| Last finger behind the first one, part that cannot move, closed | as printed | 0.8 or less, mm | 0.00 | 0.00 to 7.00 | 0.02 to 1.30 | 0.40 | 7.2 | does not fit |  |
| Last finger behind the first one, part that cannot move, closed | our pages today | 0.8 or less, mm | 0.00 | 0.00 to 6.80 | 0.02 to 1.42 | 0.46 | 12 | does not fit |  |
| Last finger behind the first one, part that cannot move, closed | with both proposals | 0.8 or less, mm | 0.00 | 0.00 to 6.28 | 0.01 to 0.68 | 0.16 | under 0.1 | fits in practice | post of the gauge off the middle, x 5 %; post of the gauge off the middle, y 5 % |
| Last finger behind the first one, part that cannot move, 80 mm open | before the change | 0.8 or less, mm | 0.00 | 0.00 to 7.00 | 0.02 to 1.32 | 0.42 | 8.8 | does not fit |  |
| Last finger behind the first one, part that cannot move, 80 mm open | as printed | 0.8 or less, mm | 0.00 | 0.00 to 6.23 | 0.02 to 1.20 | 0.38 | 4.9 | tight |  |
| Last finger behind the first one, part that cannot move, 80 mm open | our pages today | 0.8 or less, mm | 0.00 | 0.00 to 6.48 | 0.02 to 1.31 | 0.42 | 8.4 | does not fit |  |
| Last finger behind the first one, part that cannot move, 80 mm open | with both proposals | 0.8 or less, mm | 0.00 | 0.00 to 6.41 | 0.01 to 0.70 | 0.17 | under 0.1 | fits in practice | crown, how far 3 % |
| Last finger behind the first one, part that cannot move, 150 mm open | before the change | 0.8 or less, mm | 0.00 | 0.00 to 6.64 | 0.01 to 1.16 | 0.36 | 3.7 | tight |  |
| Last finger behind the first one, part that cannot move, 150 mm open | as printed | 0.8 or less, mm | 0.00 | 0.00 to 5.59 | 0.01 to 0.96 | 0.31 | 1.0 | tight |  |
| Last finger behind the first one, part that cannot move, 150 mm open | our pages today | 0.8 or less, mm | 0.00 | 0.00 to 5.24 | 0.01 to 1.13 | 0.35 | 3.3 | tight |  |
| Last finger behind the first one, part that cannot move, 150 mm open | with both proposals | 0.8 or less, mm | 0.00 | 0.00 to 5.87 | 0.01 to 1.02 | 0.31 | 1.4 | tight | crown, how far 3 % |
| Strongest finger on a part that cannot move, 80 mm open, mean 30 N | before the change | no limit, N | 30.00 | 30.00 to 90.00 | 30.46 to 64.34 | 40.55 | under 0.1 | no limit given |  |
| Strongest finger on a part that cannot move, 80 mm open, mean 30 N | as printed | no limit, N | 30.00 | 30.00 to 90.00 | 30.41 to 61.55 | 39.44 | under 0.1 | no limit given |  |
| Strongest finger on a part that cannot move, 80 mm open, mean 30 N | our pages today | no limit, N | 30.00 | 30.00 to 90.00 | 30.43 to 63.63 | 40.45 | under 0.1 | no limit given |  |
| Strongest finger on a part that cannot move, 80 mm open, mean 30 N | with both proposals | no limit, N | 30.00 | 30.00 to 90.00 | 30.26 to 52.14 | 36.12 | under 0.1 | no limit given |  |
| Weakest finger on a part that cannot move, 80 mm open, mean 30 N | before the change | no limit, N | 30.00 | 0.00 to 34.40 | 0.00 to 29.53 | 19.11 | under 0.1 | no limit given |  |
| Weakest finger on a part that cannot move, 80 mm open, mean 30 N | as printed | no limit, N | 30.00 | 0.00 to 34.40 | 0.00 to 29.59 | 20.38 | under 0.1 | no limit given |  |
| Weakest finger on a part that cannot move, 80 mm open, mean 30 N | our pages today | no limit, N | 30.00 | 0.00 to 30.00 | 0.00 to 29.55 | 19.15 | under 0.1 | no limit given |  |
| Weakest finger on a part that cannot move, 80 mm open, mean 30 N | with both proposals | no limit, N | 30.00 | 0.00 to 30.00 | 14.01 to 29.75 | 23.89 | under 0.1 | no limit given |  |
| Opening when the first sector meets its rubber stop | before the change | 150 or more, mm | 151.61 | 144.06 to 158.83 | 150.26 to 152.11 | 151.20 | under 0.1 | fits in practice | shrinkage of the prints 15 %; soft sleeves thicker, all 8 % |
| Opening when the first sector meets its rubber stop | as printed | 150 or more, mm | 152.00 | 145.30 to 157.28 | 150.06 to 151.81 | 150.94 | 0.1 | fits in practice | shrinkage of the prints 21 %; plastic on the tooth faces, all sectors 11 % |
| Opening when the first sector meets its rubber stop | our pages today | 150 or more, mm | 152.00 | 145.62 to 158.02 | 150.71 to 152.46 | 151.59 | under 0.1 | fits in practice | shrinkage of the prints 16 %; soft sleeves thicker, all 9 % |
| Opening when the first sector meets its rubber stop | with both proposals | 150 or more, mm | 151.53 | 144.20 to 158.92 | 150.27 to 152.14 | 151.21 | under 0.1 | fits in practice | shrinkage of the prints 14 %; soft sleeves thicker, all 8 % |
| Highest fingertip above the lowest one, closed | before the change | 0.5 or less, mm | 0.00 | 0.00 to 2.65 | 0.01 to 0.71 | 0.23 | 3.4 | tight | soft sleeve, length, right 5 %; soft sleeve, length, front 5 % |
| Highest fingertip above the lowest one, closed | as printed | 0.5 or less, mm | 0.00 | 0.00 to 2.60 | 0.01 to 0.67 | 0.21 | 2.4 | tight | soft sleeve, length, right 6 %; soft sleeve, length, front 6 % |
| Highest fingertip above the lowest one, closed | our pages today | 0.5 or less, mm | 0.00 | 0.00 to 2.35 | 0.01 to 0.72 | 0.23 | 3.8 | tight | soft sleeve, length, right 5 %; soft sleeve, length, front 5 % |
| Highest fingertip above the lowest one, closed | with both proposals | 0.5 or less, mm | 0.00 | 0.00 to 2.35 | 0.01 to 0.72 | 0.23 | 3.8 | tight | soft sleeve, length, right 5 %; soft sleeve, length, front 5 % |
| Force of each finger without power, closed | our pages today | 5 or more, N | 4.95 | 1.86 to 8.21 | 2.96 to 6.93 | 4.89 | 56 | does not fit | friction of the motor 50 %; free angle of the spring, one 37 % |
| Force of each finger without power, closed | with both proposals | 5 or more, N | 5.64 | 2.48 to 8.97 | 3.64 to 7.65 | 5.58 | 22 | does not fit | friction of the motor 49 %; free angle of the spring, one 37 % |
| Torque to keep the hand open at 150 mm | our pages today | 1.1 or less, N m | 1.02 | 0.84 to 1.21 | 0.91 to 1.13 | 1.02 | 1.2 | tight | springs stiffer, % 84 %; free angle of the spring, right 5 % |
| Torque to keep the hand open at 150 mm | with both proposals | 1.1 or less, N m | 1.06 | 0.88 to 1.25 | 0.94 to 1.17 | 1.06 | 12 | does not fit | springs stiffer, % 85 %; free angle of the spring, right 5 % |
| Spring, degrees left to its limit when the hand is fully open | our pages today | 0 or more, deg | 46.34 | 4.84 to 87.84 | 17.13 to 75.78 | 46.29 | under 0.1 | fits, also at the worst case | limit of the spring 73 %; free angle of the spring, one 26 % |
| Spring, degrees left to its limit when the hand is fully open | with both proposals | 0 or more, deg | 38.34 | -3.16 to 79.84 | 9.13 to 67.78 | 38.29 | under 0.1 | fits in practice | limit of the spring 73 %; free angle of the spring, one 26 % |
| Teeth, change of the play after the build (warm, damp, settled) | our pages today | -0.04 or more, mm | 0.00 | 0.00 to 0.03 | 0.00 to 0.03 | 0.02 | under 0.1 | fits, also at the worst case | teeth and bearings wear in 76 %; PET-CF takes up water, % 18 % |

## What we do not know

- How straight a finger stands. We count 0.2 at the tip, from the floor of the socket and the end of the steel core. No figure is published.
- How much alike three equal parts of one print job are. We count every part on its own. Only for the teeth and the soft sleeves we count most of the error as the same on all three.
- The free angle of the springs: the shop gives no limit. We count 15 degrees.
- How well the epoxy keeps the big bearing in the middle of its seat while it sets. We count any place inside the gap.
