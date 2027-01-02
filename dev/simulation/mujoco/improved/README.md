# A better picking program, not checked to the end

In the main simulation the hand always comes straight from above. Most parts that stay behind lie too close to a wall for that. This patch lets the hand lean away from the wall. **It was only tried in short runs, and nobody finished the check of it. Its numbers do not count as results of OLGA.**

## What it changes

- **The hand may lean, up to 35 degrees.** Straight grips come first. Only when no part has one, the hand leans. If that finds nothing, the closed hand pushes a part free. The whole way in and out is checked against walls, floor and parts.
- **Two standard stacking containers** more, 300 x 200 x 120 mm and 400 x 300 x 120 mm outside.
- **Longer fingers.** The 80 mm hard finger can be tried in each container.
- `reach.py` is new: it checks if the arm reaches every place in the containers. `what_if.py` goes away, the comparison of older fingers is not part of this program.

## What the short runs showed

Parts moved. 8 runs for each line, seeds 408 to 415. The program was tuned on eight other piles, but two of its faults were found on seeds 411 and 412 and repaired.

| Hand | Container | Finger | Straight only | May lean |
| --- | --- | --- | --- | --- |
| OLGA Link | Bin 55 mm high | 62 mm | 74 % | 98 % |
| OLGA Link | Bin 120 mm high | 62 mm | 29 % | 74 % |
| OLGA Link | Container 300 x 200 x 120 mm | 62 mm | 49 % | 81 % |
| OLGA Link | Container 400 x 300 x 120 mm | 62 mm | 76 % | 95 % |
| OLGA Link | Bin 120 mm high | 80 mm | not run | 72 % |
| OLGA Link | Container 400 x 300 x 120 mm | 80 mm | not run | 96 % |
| OLGA Rail | Bin 55 mm high | 62 mm | 75 % | 97 % |
| OLGA Rail | Bin 120 mm high | 62 mm | 6 % | 8 % |
| OLGA Rail | Container 300 x 200 x 120 mm | 62 mm | 15 % | 43 % |
| OLGA Rail | Container 400 x 300 x 120 mm | 62 mm | 59 % | 85 % |
| OLGA Rail | Bin 120 mm high | 80 mm | not run | 21 % |
| OLGA Rail | Container 400 x 300 x 120 mm | 80 mm | not run | 90 % |

All data and the limits of this trial: [results/trial_leaning](../results/trial_leaning/README.md). The hand had no camera in these runs. With a camera on the hand, some leaned grips would have touched the bin.

## How to use it

You need the simulation set up as on its [own page](../README.md#run-it), and `patch`, which comes with Git for Windows. The patch belongs to the program of December 2026. So the first line brings that version back. In the folder `dev/simulation/mujoco`:

```
git checkout 062c003 -- .
patch -p1 --dry-run < improved/leaning_hand.patch
patch -p1 < improved/leaning_hand.patch
python run_all.py --gripper link --quick
python run_all.py --gripper link
python run_all.py --gripper rail
```

- The line with `--dry-run` changes nothing. Go on only when it prints no `FAILED`.
- `--quick` takes about 15 to 20 minutes and shows if all works on your computer.
- A full run takes 2 to 4 hours for each hand. It writes its results over the ones in `results/` and on the page of the simulation. Look at a few films before you believe a number.
- `git checkout main -- .` brings the program and the results of today back.
