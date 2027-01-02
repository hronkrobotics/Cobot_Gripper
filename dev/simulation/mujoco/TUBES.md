# Tubes that stand upright

OLGA Iris has three round fingers. OLGA Link and OLGA Rail have two flat ones. We think three fingers are better for round parts. Four tests check that, and they also show what the third finger costs.

Everything here is simulated with [MuJoCo](https://mujoco.org). Nothing was measured on hardware.

## The plan

Written on 2 January 2027, before the runs that count. We had tried the programs before with other tables, so we had an idea of what would come out. The limits below were written down after those trials. Since the first result nothing in this part was changed.

| Test | Question | What changes | Runs |
| --- | --- | --- | --- |
| 1. Off the middle | The hand comes down beside the tube. Where is the tube after the grip? | 5 tubes from 20 to 100 mm, 0 to 12 mm off the middle, 24 directions, 4 friction values, one grip or two | 10,860 |
| 2. Pull | How hard can something pull until the tube slips? | 5 tubes, 24 directions, at the middle of the grip or at the lower end of the tube. Friction 0.4, with the 40 mm tube also 0.2, 0.3 and 0.6 | 1,212 |
| 3. Room | How close together may tubes stand? | 4 tubes, in a row, in a square pattern, in a honeycomb pattern | 36 |
| 4. Robot | The robot takes six tubes from a table and puts each one on its mark. The camera sees every tube up to 6 mm beside its true place | 10, 15, 25 or 35 mm between the tubes, and three controls | 720 tables, 4,320 tubes |

**The same for every hand.** The tubes are aluminium, 80 mm tall, with a 2.5 mm wall. The fingers reach 42 mm down over the tube. All fingers together press with 60 N: 2 x 30 N or 3 x 20 N. The friction is 0.4, our value for metal in all picking tests. In test 4 every hand gets the same 30 tables, the same camera errors and the same robot program. The robot tries each tube at most twice. It tries again if the closed hand is 1.5 mm further open or closed than the tube is wide.

**What we count**

- Test 1: how far the tube is from the middle of the hand after the grip, on average and in the worst direction. 1 mm or less counts as centred.
- Test 2: the force in the weakest direction. The tube slips when it has moved 2 mm, sunk 2 mm or leaned 5 degrees. The bending of the fingers is part of the 2 mm. The pull grows by 40 N per second and waits while the tube creeps.
- Test 3: the smallest gap between the tubes that still lets the hand get down over the one in the middle. It stays 1.5 mm away from all the others.
- Test 4, the main result: the share of the tubes that stand on their mark and not more than 3 mm beside it, with 25 mm between the tubes. 3 mm is half of the largest camera error. We call a hand better only if the 95 % interval of the difference leaves out 0. For this we count tables and not tubes, because the tubes of one table depend on each other.

**What could speak against OLGA Iris**

- The third finger needs room. So test 4 also has tubes that stand only 10 and 15 mm apart.
- A tube far off the middle can jam between two fingers. More friction makes that worse, so test 1 runs with friction 0.2, 0.3, 0.4 and 0.6, and test 4 also with 0.2 and 0.6.
- A hand with two fingers can grip a second time from another side. If that centres the tube too, the third finger only saves time. This is a control in test 1 and in test 4 with 35 mm between the tubes.
- If the camera is right, every hand should be exact. This is the last control in test 4.

**A check of the simulation.** Pulled straight down, every tube has to slip at about friction x force, 24 N at friction 0.4, with all three hands. OLGA Iris may be a little lower: its fingers also press a little sideways, and that uses up part of the friction.

## Run it

```
python tubes.py off
python tubes.py pull
python tubes.py room
python tubes.py table
python tubes_report.py
```

The first three take a few minutes each with 4 processes, `table` about half an hour. `--quick` does a few runs into `results_quick/`. `tubes_report.py` writes the tables below and draws the pictures.

## Results

<!-- results: written by tubes_report.py -->

No runs yet.

<!-- end of results -->
