# 8. Standing tubes (T25)

## T25 Tubes that stand upright

**Why:** two flat fingers push a tube to the middle only in the direction in which they close. Three round fingers should push it there from every side. So far only a [simulation](../../simulation/mujoco/TUBES.md) says that. This test does the same with a real hand and shows if the simulation is right. It is for all three hands. With one hand alone it works too, because every hand has its own simulated values.

**You need:**
- the printed tubes: 20, 60, 80 and 100 mm once, 25, 40 and 55 mm twice, together about 600 g of any filament. Put one layer of clear packing tape round each, so that the layers of the print do not catch the fingers
- the paper cards: print [tube_cards.pdf](../rigs/tube_cards.pdf) at 100 %, page 1 once and page 2 twice, check the 100 mm line with a ruler, cut them out
- a loose board: 200 mm of a 2 x 6, 38 mm thick
- two strips of wood, tape, steel rule, luggage scale, string, a nail
- the robot, for part 2 only

| ![Loose board in the corner of two strips, with a card and a tube between three fingers](../rigs/tube_on_card.png) | ![Card of the 40 mm tube: its edges stand at 5 along and 2 across](../rigs/read_a_card.png) |
|---|---|
| Part 1: the loose board lies in the corner of two strips, the tube stands on its card between the open fingers (orange) | How to read a card: this tube stands 5 mm off along and 2 mm off across. The dashed circle is the middle |

**Which way the card lies:** stand in front of the hand, so that the robot cable is behind it. "Along" points to your right, "across" points to you.

### Part 1: one grip, on the bench stand

**Setup**
1. Hang the hand on the bench stand as for the [force tests](4_force.md). OLGA Rail and OLGA Link: bolt it on a quarter turn further, so that its front is at an open side of the stand.
2. Take the Force Block away. Leave the boards that it stood on, and clamp them, so that they cannot roll. Their top is 76 mm below the fingertips. With the loose board on them the fingers reach 42 mm down over a tube.
3. Draw a cross on the loose board and tape the card of the 20 mm tube on it, the four marks of the card on the lines.
4. Fix the two strips on the lower boards, so that the loose board always stops in the same corner, with the card under the middle of the hand.
5. Put the 20 mm tube in the middle of its card and grip it as below. Move the strips until it ends 1 mm or less beside the middle. OLGA Rail and OLGA Link push it only along, so across your eye has to do. The script takes out what is left.

**Each line of the sheet**
1. Pull the loose board out of the hand. Put the tube on its card, its edges at the two numbers of the sheet, `put_along_mm` and `put_across_mm`.
2. Open the hand. OLGA Rail and OLGA Link: 28 mm wider than the tube, so `goto 68 60` for the 40 mm tube. OLGA Iris: always `goto 150 60`. That is wider than our usual 10 mm, because the board has to pass between the fingers. If the motor driver ever stops and the hand snaps shut, look at the arms around the steel cores of the fingers and at every tooth before you go on.
3. Push the board into its corner. OLGA Rail and OLGA Link from the front, OLGA Iris from the side with the USB flap. Push the board and not the tube, so no hand comes between the fingers.
4. Grip. OLGA Rail and OLGA Link: `grip 30 30 40`. OLGA Iris: `grip 20 30 40`. The last number is the tube. Wait 3 seconds.
5. Read both scales at the foot of the tube while the hand holds it: `ends_along_mm` and `ends_across_mm`, to half a millimeter.
6. Pull the board out. `stays` is 1 if the hand keeps the tube, and 0 if it slides down.
7. Push the board back under the tube and open.

There are 105 lines: 5 tubes, 7 places, 3 grips. Lines with the same tube follow each other, so you change the card about 14 times.

With a robot arm you can leave the boards away: the card lies on the table, and the arm brings the open hand down until the fingertips are 38 mm above it.

### Part 2: six tubes in a row, with the robot

1. Tape two rows of six cards on the table: 55, 55, 40, 40, 25, 25. In a row the cards lie edge to edge, which leaves 25 mm between two tubes. All "along" arrows point the same way, at right angles to the rows. The second row lies 150 mm beside the first one, from middle to middle.
2. Teach the robot the middle of all twelve cards: fingers straight down, fingertips 38 mm above the table.
   - OLGA Rail and OLGA Link close along the arrow. Open them 28 mm wider than the tube.
   - OLGA Iris opens 16 mm wider than the tube, 6 mm more than usual, because the tubes stand up to 6 mm off. Turn the hand until one finger is over the line of the arrow. Then the other two have about 7 mm room to the next tube. Do this for each size, because the fingers swing when the hand opens.
3. Put the six tubes on the first row, beside the middle as the sheet says. The robot does not know about that: it always goes to the middle of the card, like a robot with a camera that is a little wrong.
4. The robot takes the tubes one by one, the big ones first. Down, grip as in part 1, 100 mm up, over to the same card of the second row, down to the same height, open, up.
5. Read every tube on the second row. `stays` is 1 if it stands and 0 if it fell or was left behind.
6. Do this six times.

### Part 3: pull at a held tube

1. Stand the bench stand over the gap between two tables, one side board on each, and lay the lower boards across the gap.
2. Tie the string to the nail, lay the nail into the 40 mm tube and lead the string out through a hole. The two holes are as high as the middle of the fingers. Turn the tube so that no finger sits on a hole that you use.
3. Grip the tube in the middle of its card as in part 1, then take all boards out from under the hand.
4. "from the side": pull level toward the front, away from the robot cable. All three hands are weakest there (simulated).
   "straight down": lead the string through both holes, without the nail, and pull down.
5. Pull slowly with the luggage scale until the tube has moved 2 mm against the steel rule. `pull_N` is the highest force up to there. Never pull with more than 60 N.
6. Grip the tube again for each pull. There are five of each kind.

The pull straight down shows how much friction there really is. The script uses it to carry the pull from the side over to friction 0.4, which the simulation has.

### When is the simulation right?

This rule was written down on 2 January 2027, before the first measurement. Here the result itself counts and not its 95 % interval, and too good is as wrong as too bad.

| Question | The simulation is right if |
|---|---|
| Where does a tube end after one grip? | at least 90 % of the settings end as simulated. A setting is one tube at one place. It ends "in the middle" if at least two of its three grips end 1 mm or less beside it. Settings where the simulation itself changes its answer between friction 0.3 and 0.4 are left out |
| Where do the six tubes in a row end? | the distance that half of the tubes stay below is the simulated one, give or take 1 mm. And the share of tubes that end 3 mm or less beside the mark is within 25 points |
| How hard can you pull from the side? | the force is within 30 % of the simulated one |

Three fingers are better than two if this happens with the tube 4 mm off across: the 95 % interval of OLGA Iris ends below 2 mm, and the one of the other hand begins above 2 mm.

If the script says `differs`, the simulation is wrong in this point. Then write the measured number on [its page](../../simulation/mujoco/TUBES.md), beside the simulated one. There are no stop limits here.

**Sheet:** `T25_tubes.csv`

<!-- values T25 -->
**Repeats:** 15 grips with the tube 4 mm off across the line of two fingers, 6 rows of six tubes. A hand with two fingers should leave the tube at 4 mm and OLGA Iris at 0. To tell them apart at 2 mm when single readings scatter by 0.7 mm, 4 grips with each hand are enough. In the row test the share of tubes near their mark differs by 38 points and scatters by 21 points from row to row: that takes 6 rows with each hand (80 % chance to see it).

| Expected (calculated) | Unit | Rail | Link | Iris | Stop, something is wrong | Where from |
|---|---|---|---|---|---|---|
| One grip: share of the settings that end as in the simulation, with the tube in the middle (1 mm or less) or not | % | 100 +/-10 | 100 +/-10 | 100 +/-10 | no limit, nothing can break | Simulated. Rail and Link: dev/simulation/mujoco/TUBES.md, test 1. 35 of 35 settings count, in the others the answer hangs on the friction. Iris: dev/simulation/mujoco/TUBES.md, test 1. 28 of 35 settings count, in the others the answer hangs on the friction |
| One grip, tube was 4 mm off, across the line of two fingers: distance from the middle afterwards | mm | 4 +/-1 | 4 +/-1 | 0 +/-1 | no limit, nothing can break | Simulated. dev/simulation/mujoco/TUBES.md, test 1, mean of five tubes, friction 0.4 |
| Robot, six tubes in a row: distance from the mark, half of the tubes stand closer | mm | 2.4 +/-1 | 2.4 +/-1 | 0.1 +/-1 | no limit, nothing can break | Simulated. dev/simulation/mujoco/TUBES.md, test 4, 25 mm between the tubes, each one up to 6 mm beside its place |
| Robot, six tubes in a row: share that stands 3 mm or less beside its mark | % | 62 +/-25 | 62 +/-25 | 99 +/-25 | no limit, nothing can break | Simulated. dev/simulation/mujoco/TUBES.md, test 4. Six rows are good for about 25 points |
| Pull from the side that moves a held 40 mm tube by 2 mm, weakest direction, worked out for friction 0.4 | N | 26.4 +/-8 | 21.6 +/-6 | 54.4 +/-16 | no limit, nothing can break | Simulated. dev/simulation/mujoco/TUBES.md, test 2. Accepted: 30 %, the real friction is known to about 10 % from the pull straight down |

| Good to know before you start | Unit | Rail | Link | Iris | Where from |
|---|---|---|---|---|---|
| Force of each finger | N | 30 | 30 | 20 | Simulated. dev/simulation/mujoco/TUBES.md: 60 N for all fingers together |
| Pull straight down at which the 40 mm tube slips, friction 0.2 / 0.3 / 0.4 / 0.6 | N | 13 / 19 / 26 / 39 | 13 / 19 / 26 / 39 | 11 / 17 / 24 / 37 | Simulated. dev/simulation/mujoco/TUBES.md, test 2. This pull shows the real friction |
| Pull from the side that moves it by 2 mm, same frictions | N | 13 / 20 / 26 / 37 | 11 / 16 / 22 / 28 | 45 / 50 / 54 / 61 | Simulated. dev/simulation/mujoco/TUBES.md, test 2 |
<!-- end -->
