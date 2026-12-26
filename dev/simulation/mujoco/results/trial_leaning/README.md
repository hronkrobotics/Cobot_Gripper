# Short trial: the hand may lean

> **Simulated, and only a short trial.** 16 runs for each line, with parts of both hands from 25 December 2026, 13:34. The hands are designed, not built.

In the runs of the main folders the hand always comes straight from above. In this trial the picking program may also lean the hand by up to 35 degrees when no straight grip is left. The table compares both on the same piles of parts.

| File | What is in it |
|---|---|
| `summary.json` | one entry per hand, finger, container and lean on or off: parts moved, containers emptied, grips, time |
| `runs.csv` | one line per run |
| `picks.csv` | one line per grip, with the lean in degrees |

## Read this before you use a number

- **Seeds 400 to 407 are not independent.** The program was tuned on these piles.
- **Seeds 408 to 415 were compared after that.** They are better evidence, but two faults of the program were found on 411 and 412. `summary.json` gives both groups on their own.
- The piles are not the ones of seeds 360 to 399 in the main folders, so the two sets of results cannot be compared with each other.
- The camera on the hand and most of the cable are not in the model. With a camera, 28 of 406 leaned grips would have touched the bin.
- The program knows the exact place of every part. A real camera makes errors.
- **The program that leans the hand is a patch**, see [improved](../../improved/README.md). Without it the programs in `dev/simulation/mujoco` pick straight from above.

A full run with the final parts and the leaning hand, 40 fresh piles for each container, was planned with seeds 420 to 459. It has not been run.
