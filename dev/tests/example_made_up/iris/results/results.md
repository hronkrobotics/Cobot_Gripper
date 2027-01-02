# Iris gripper, results of the tests

**MADE UP NUMBERS. Nothing was measured. This only shows what the script does.**

Everything calculated or simulated from the CAD, the board and the firmware of that day. Nothing was measured.

| Test | What | Measured | 95 % interval | Readings | Calculated | Answer |
|---|---|---|---|---|---|---|
| T01 | Checklist: 15 good, 0 not good, 0 still to do |  |  | 15 |  | all good |
| T02 | Checklist: 19 good, 0 not good, 0 still to do |  |  | 19 |  | all good |
| T03 | Noise of the motor current signal, standard deviation (worst state: moving 10 mm/s) | 0.028 A | 0.026 to 0.029 | 5 |  | measured |
| T03 | Noise of the motor speed signal, standard deviation (worst state: moving 10 mm/s) | 0.012 rad/s | 0.011 to 0.013 | 5 |  | measured |
| T04 | Torque of the motor for each ampere of motor current (slope of torque against motor current) | 1.06 N m/A | 1.04 to 1.08 | 14 | 1.1286 +/-0.15 | as calculated |
| T04 | Friction inside the motor (half of the distance between coming from above and from below) | 0.111 N m | 0.103 to 0.119 | 14 | 0.1 +/-0.05 | as calculated |
| T04 | Motor current for each N m that was commanded (slope of motor current against command) | 0.884 A/(N m) | 0.879 to 0.889 | 14 | 0.905 +/-0.035 | as calculated |
| T04 | Current from the 24 V supply at 1 N m, standing still | 0.153 A | 0.146 to 0.161 | 4 | 0.153 +/-0.05 | as calculated |
| T05 | Checklist: 39 good, 0 not good, 0 still to do |  |  | 39 |  | all good |
| T06 | Weak springs, no power, from 100 mm (OLGA Iris 80 mm): time to close | 0.710 s | 0.673 to 0.747 | 5 | 0.63 +/-0.18 | as calculated |
| T06 | All springs, plug pulled: time to close | 1.23 s | 1.17 to 1.28 | 5 | 1.13 +/-0.27 | as calculated |
| T06 | All springs, plug stays in and the supply is switched off: time to close | 0.834 s | 0.810 to 0.858 | 5 | 0.75 +/-0.37 | as calculated |
| T07 | Checklist: 21 good, 0 not good, 0 still to do |  |  | 21 |  | all good |
| T08 | Play of one fingertip, worst place (worst place: finger 2 at 130 mm) | 0.430 mm | 0.423 to 0.437 | 6 | 0.39 +/-0.19 | as calculated |
| T08 | Play of one fingertip, mean of all places | 0.360 mm | 0.304 to 0.416 | 6 |  | measured |
| T08 | Give of one fingertip | 17.1 um/N | 16.7 to 17.5 | 36 |  | measured |
| T09 | Bend of one fingertip from 0 to 50 N, hard 62 mm finger included, motor taken out (OLGA Iris: pulled with 20 N, times 2.5) (worst place: finger 3 at 130 mm. Pulled with 20 N, times 2.5) | 0.973 mm | 0.906 to 1.04 | 4 | 0.95 +/-0.32 | as calculated |
| T09 | The motor gives way under 20 N (taken out of the bend above. Not a fault, the motor holds like a spring) | 0.290 mm | 0.281 to 0.298 | 24 |  | measured |
| T09 | Does not come back after 20 N (friction and joints that slip) | 0.007 mm | 0.004 to 0.010 | 24 |  | measured |
| T10 | Repeatability of the opening, 3 x standard deviation (inside one target and one direction) | 0.050 mm | 0.042 to 0.061 | 60 | 0.06 +/-0.04 | as calculated |
| T10 | Difference between closing and opening to the same target (mean over the targets) | 0.136 mm | 0.128 to 0.145 | 60 | 0.13 +/-0.07 | as calculated |
| T10 | Opening minus target, mean (cured by homing or by the table in the firmware) | 0.081 mm | 0.002 to 0.159 | 6 |  | measured |
| T11 | Force that comes out when 10 N are asked for | 9.30 N | 7.82 to 10.8 | 4 | 10.3 +/-3 | as calculated |
| T11 | Measured force divided by commanded force, slope of the line (commands above 4 N) | 0.935  | 0.849 to 1.02 | 18 | 1 +/-0.15 | not clear |
| T11 | Scatter of the force, 2 x standard deviation (round the straight line, both ways together) | 2.27 N | 1.69 to 3.46 | 18 | 2.8 +/-2.1 | as calculated |
| T11 | Force at zero command, line carried on | 0.549 N | -0.777 to 1.88 | 18 |  | measured |
| T11 | Higher when coming from above (friction of motor and rails) | 1.43 N | 0.360 to 2.51 | 16 |  | measured |
| T12 | Largest difference of the force between the openings (highest at 50 mm, lowest at 80 mm) | 6.57 % | 1.87 to 11.3 | 12 | 10 +/-8 | as calculated |
| T13 | Full stroke, opening (full speed) | 1.15 s | 1.11 to 1.18 | 4 | 1.1 +/-0.27 | as calculated |
| T13 | Full stroke, closing (full speed) | 1.15 s | 1.11 to 1.20 | 4 | 1.1 +/-0.28 | as calculated |
| T13 | Highest supply current in a full stroke (highest single reading 0.47 A) | 0.450 A | 0.440 to 0.460 | 8 | 0.45 +/-0.15 | as calculated |
| T14 | Contact peak, 10 N asked, 25 mm/s | 11.1 N | 10.8 to 11.5 | 6 | 10.2 +/-4 | as calculated |
| T14 | Contact peak, 10 N asked, 50 mm/s | 13.3 N | 12.2 to 14.5 | 6 | 12.8 +/-5 | as calculated |
| T14 | Contact peak, 10 N asked, 100 mm/s | 27.0 N | 25.1 to 28.9 | 6 | 24.5 +/-7 | as calculated |
| T14 | Peak for each mm/s of speed (new peakPerSpeed for the firmware) | 0.220 N per mm/s | 0.189 to 0.252 | 18 |  | measured |
| T15 | Friction of the plain TPU pad on dry steel (TPU sleeve on the round finger) | 0.509  | 0.477 to 0.541 | 8 | 0.4 +/-0.1 | better |
| T15 | Friction of the plain TPU pad on oily steel (TPU sleeve on the round finger) | 0.194  | 0.179 to 0.210 | 8 | 0.2 +/-0.1 | as calculated |
| T15 | Friction of the plain TPU pad on hard plastic (TPU sleeve on the round finger) | 0.405  | 0.379 to 0.432 | 8 | 0.3 +/-0.1 | better |
| T15 | Friction of the plain TPU pad on cardboard (TPU sleeve on the round finger) | 0.325  | 0.298 to 0.351 | 8 | 0.2 +/-0.1 | better |
| T16 | Force left on the part after a power cut, 15 N asked before, 40 mm part (OLGA Iris: 5 N, 50 mm) | 8.74 N | 7.79 to 9.68 | 5 | 10 +/-4 | as calculated |
| T16 | Force left on the part after a power cut, 70 N asked before, 40 mm part (OLGA Iris: 15 N, 50 mm) | 11.4 N | 9.37 to 13.3 | 5 | 10 +/-4 | as calculated |
| T16 | Force lost in the next 10 minutes | 0.686 N | 0.550 to 0.823 | 15 |  | measured |
| T16 | 1 kg part (OLGA Iris: 0.2 kg with 15 N, 0.1 kg with 24 N) dropped after a power cut, share of the tries | 0.000 % | 0.000 to 7.22 | 40 | 0 +/-10 | as calculated |
| T16 | 0.2 kg part, 15 N asked: so far it moves down when the power goes (furthest 0 mm) | 0.000 mm | 0.000 to 0.000 | 10 | 0 +/-0.5 | as calculated |
| T16 | 0.1 kg rod of 10 mm, 24 N asked: so far it slips down when the power goes (furthest 1.5 mm) | 0.550 mm | 0.400 to 0.700 | 30 | 1.3 +/-1.3 | as calculated |
| T17 | Motor warmer than the room in the end, 50 N (OLGA Iris: 20 N), on the bench (curve carried on to the end, time constant 46 min. Highest reading 13.7 K) | 15.9 K | 15.1 to 16.7 | 19 | 15 +/-7 | as calculated |
| T17 | Hottest printed part (highest reading, no interval) | 27.1 C | 27.1 to 27.1 | 19 | 40 +/-7 | better |
| T17 | Supply current while holding 50 N (OLGA Iris: 20 N) | 0.164 A | 0.163 to 0.165 | 19 | 0.15 +/-0.05 | as calculated |
| T18 | Strokes that stop although nothing is there | 0.000 % | 0.000 to 0.994 | 300 | 0 +/-1 | as calculated |
| T19 | Lasting shift of the fingertip after 5 bumps of 50 N, worst direction (worst direction: sideways) | 0.030 mm | 0.015 to 0.045 | 5 | 0 +/-0.05 | as calculated |
| T20 | Parts picked at the first try (218 of 240 parts, 24 bins) | 90.8 % | 86.7 to 94.9 | 24 | 78 +/-10 | better |
| T20 | Picks: speed slow instead of fast | 6.67 % points | -1.24 to 14.6 | 24 |  | measured |
| T21 | Play gained from the first to the last check (finger 1, after 100000 cycles) | 0.029 mm | 0.019 to 0.039 | 10 |  | measured |
| T21 | Change of the force at 50 N (OLGA Iris: 20 N) from the first to the last check (after 100000 cycles) | -3.41 % | -7.11 to 0.286 | 10 | 0 +/-10 | as calculated |
| T22 | Bending strength, bar printed flat | 53.8 MPa | 51.7 to 55.8 | 10 | 50 +/-8 | as calculated |
| T22 | Stiffness E, bar printed flat | 3926 MPa | 3856 to 3997 | 10 | 3500 +/-700 | as calculated |
| T22 | flat: 19 of 20 parts stand at least (allowed in the calculations 16 MPa, so safety 2.8 against it) | 45.5 MPa |  | 10 |  | measured |
| T22 | Bending strength, bar printed upright (layers carry the pull) | 21.3 MPa | 19.2 to 23.5 | 10 | 25 +/-4 | not clear |
| T22 | Stiffness E, bar printed upright | 1688 MPa | 1644 to 1732 | 10 | 2000 +/-400 | as calculated |
| T22 | upright: 19 of 20 parts stand at least (allowed in the calculations 8 MPa, so safety 1.6 against it) | 12.6 MPa |  | 10 |  | measured |
| T23 | M3 insert pulls out at (mostly: insert came out) | 739 N | 685 to 792 | 8 | 630 +/-200 | as calculated |
| T23 | 19 of 20 inserts hold at least | 534 N |  | 8 |  | measured |
| T24 | Printed hole minus drawn hole | -0.107 mm | -0.111 to -0.102 | 25 |  | measured |
| T24 | Draw the seat at (sizes that gave a push fit in more than half of the prints: 16.1) | 16.1 mm |  | 25 |  | measured |
| T24 | Bearing 16 x 5 sinks into its printed seat, 100 N for 24 h | 0.025 mm | 0.017 to 0.033 | 5 | 0.03 +/-0.02 | as calculated |
| T25 | One grip: share of the settings that end as in the simulation, with the tube in the middle (1 mm or less) or not (28 of 28 settings, each with the majority of its grips) | 100 % | 100 to 100 | 28 | 100 +/-10 | as calculated |
| T25 | One grip, tube was 4 mm off, across the line of two fingers: distance from the middle afterwards (this hand centers across the line of two fingers, too) | 0.362 mm | 0.330 to 0.395 | 15 | 0 +/-1 | as calculated |
| T25 | One grip: the tube stays in the hand when the board is pulled away | 100 % | 96.5 to 100 | 105 |  | measured |
| T25 | Robot, six tubes in a row: distance from the mark, half of the tubes stand closer | 0.298 mm | 0.298 to 0.431 | 36 | 0.1 +/-1 | as calculated |
| T25 | Robot, six tubes in a row: share that stands 3 mm or less beside its mark | 100 % | 100 to 100 | 36 | 99 +/-25 | as calculated |
| T25 | Robot, six tubes in a row: tubes that stand after the work | 100 % | 90.3 to 100 | 36 |  | measured |
| T25 | Pull from the side that moves a held 40 mm tube by 2 mm, weakest direction, worked out for friction 0.4 (friction 0.47 from the pull straight down, 56 N read from the side) | 53.6 N | 51.3 to 56.1 | 5 | 54.4 +/-16 | as calculated |

## Remarks

- T11: the scale shows 96 % of what the gripper says. Type `off`, then `set scale 96`, before any other force test. Was `set scale` not at 100 during this test? Then type 0.96 x its old number
- T21: loose screws found: 1. Secure them with thread locker, then count again from here
- T22: STOP: bars printed upright leave less than 2 x safety on the allowed 8 MPa

![Overview](overview.png)
