# Link gripper, results of the tests

**MADE UP NUMBERS. Nothing was measured. This only shows what the script does.**

Everything calculated or simulated from the CAD, the board and the firmware of that day. Nothing was measured.

| Test | What | Measured | 95 % interval | Readings | Calculated | Answer |
|---|---|---|---|---|---|---|
| T01 | Checklist: 16 good, 0 not good, 0 still to do |  |  | 16 |  | all good |
| T02 | Checklist: 17 good, 0 not good, 0 still to do |  |  | 17 |  | all good |
| T03 | Noise of the motor current signal, standard deviation (worst state: moving 10 mm/s) | 0.061 A | 0.057 to 0.064 | 5 |  | **STOP** |
| T03 | Noise of the motor speed signal, standard deviation (worst state: moving 10 mm/s) | 0.013 rad/s | 0.012 to 0.014 | 5 |  | measured |
| T04 | Torque of the motor for each ampere of motor current (slope of torque against motor current) | 1.10 N m/A | 1.09 to 1.11 | 20 | 1.1286 +/-0.15 | as calculated |
| T04 | Friction inside the motor (half of the distance between coming from above and from below) | 0.106 N m | 0.098 to 0.113 | 20 | 0.1 +/-0.05 | as calculated |
| T04 | Motor current for each N m that was commanded (slope of motor current against command) | 0.886 A/(N m) | 0.882 to 0.890 | 20 | 0.905 +/-0.035 | as calculated |
| T04 | Current from the 24 V supply at 1 N m, standing still | 0.151 A | 0.144 to 0.158 | 4 | 0.153 +/-0.05 | as calculated |
| T05 | Checklist: 39 good, 0 not good, 0 still to do |  |  | 39 |  | all good |
| T06 | Weak springs, no power, from 100 mm: time to close | 0.636 s | 0.617 to 0.655 | 5 | 0.7 +/-0.19 | as calculated |
| T06 | All springs, plug pulled: time to close | 0.632 s | 0.600 to 0.664 | 5 | 0.73 +/-0.17 | as calculated |
| T06 | All springs, plug stays in and the supply is switched off: time to close | 0.454 s | 0.447 to 0.461 | 5 | 0.49 +/-0.23 | as calculated |
| T07 | Checklist: 24 good, 0 not good, 0 still to do |  |  | 24 |  | all good |
| T08 | Play of one fingertip, worst place (worst place: right finger at 70 mm) | 0.164 mm | 0.155 to 0.172 | 6 | 0.07 +/-0.04 | differs |
| T08 | Play of one fingertip, mean of all places | 0.108 mm | 0.049 to 0.166 | 6 |  | measured |
| T08 | Give of one fingertip | 22.2 um/N | 21.7 to 22.7 | 36 |  | measured |
| T09 | Bend of one fingertip from 0 to 50 N, hard 62 mm finger included, motor taken out (worst place: right finger at 130 mm) | 1.21 mm | 1.20 to 1.21 | 4 | 1.46 +/-0.71 | as calculated |
| T09 | The motor gives way under 50 N (taken out of the bend above. Not a fault, the motor holds like a spring) | 0.250 mm | 0.250 to 0.250 | 24 |  | measured |
| T09 | Does not come back after 50 N (friction and joints that slip) | 0.011 mm | 0.009 to 0.014 | 24 |  | measured |
| T10 | Repeatability of the opening, 3 x standard deviation (inside one target and one direction) | 0.056 mm | 0.047 to 0.068 | 60 | 0.06 +/-0.04 | as calculated |
| T10 | Difference between closing and opening to the same target (mean over the targets) | 0.153 mm | 0.143 to 0.163 | 60 | 0.17 +/-0.08 | as calculated |
| T10 | Opening minus target, mean (cured by homing or by the table in the firmware) | 0.079 mm | -0.010 to 0.167 | 6 |  | measured |
| T11 | Force that comes out when 10 N are asked for | 13.1 N | 10.6 to 15.6 | 4 | 10.4 +/-4 | not clear |
| T11 | Measured force divided by commanded force, slope of the line (commands above 10.4 N) | 0.943  | 0.903 to 0.984 | 20 | 1 +/-0.15 | as calculated |
| T11 | Scatter of the force, 2 x standard deviation (round the straight line, both ways together) | 3.64 N | 2.75 to 5.38 | 20 | 3.9 +/-2.9 | as calculated |
| T11 | Force at zero command, line carried on | 2.13 N | -0.056 to 4.32 | 20 |  | measured |
| T11 | Higher when coming from above (friction of motor and rails) | 1.75 N | 0.245 to 3.26 | 20 |  | measured |
| T12 | Largest difference of the force between the openings (highest at 75 mm, lowest at 120 mm) | 15.8 % | 12.9 to 18.7 | 18 | 10 +/-8 | not clear |
| T13 | Full stroke, opening (full speed) | 0.703 s | 0.659 to 0.746 | 4 | 0.63 +/-0.18 | as calculated |
| T13 | Full stroke, closing (full speed) | 1.23 s | 1.20 to 1.27 | 4 | 1.1 +/-0.27 | as calculated |
| T13 | Highest supply current in a full stroke (highest single reading 0.98 A) | 0.946 A | 0.928 to 0.964 | 8 | 0.94 +/-0.15 | as calculated |
| T14 | Contact peak, 10 N asked, 25 mm/s | 11.2 N | 10.4 to 11.9 | 6 | 10.3 +/-4 | as calculated |
| T14 | Contact peak, 10 N asked, 50 mm/s | 12.8 N | 12.1 to 13.6 | 6 | 12.4 +/-4 | as calculated |
| T14 | Contact peak, 10 N asked, 100 mm/s | 21.4 N | 19.0 to 23.7 | 6 | 20.9 +/-6 | as calculated |
| T14 | Peak for each mm/s of speed (new peakPerSpeed for the firmware) | 0.141 N per mm/s | 0.115 to 0.167 | 18 |  | measured |
| T15 | Friction of the plain TPU pad on dry steel (hard finger) | 0.504  | 0.466 to 0.542 | 4 | 0.4 +/-0.1 | better |
| T15 | Friction of the plain TPU pad on oily steel (hard finger) | 0.195  | 0.169 to 0.220 | 4 | 0.2 +/-0.1 | as calculated |
| T15 | Friction of the plain TPU pad on hard plastic (hard finger) | 0.395  | 0.354 to 0.436 | 4 | 0.3 +/-0.1 | as calculated |
| T15 | Friction of the plain TPU pad on cardboard (hard finger) | 0.344  | 0.303 to 0.385 | 4 | 0.2 +/-0.1 | better |
| T15 | Friction: finger soft instead of hard | 16.9 % | 12.5 to 21.4 | 64 |  | measured |
| T15 | Friction: pad rubber instead of plain | 48.1 % | 42.6 to 53.8 | 64 |  | measured |
| T15 | Friction: finger and pad together, more than the two alone | 2.24 % | -1.57 to 6.20 | 64 |  | measured |
| T16 | Force left on the part after a power cut, 15 N asked before, 40 mm part | 29.2 N | 28.1 to 30.3 | 5 | 34 +/-9 | as calculated |
| T16 | Force left on the part after a power cut, 70 N asked before, 40 mm part | 38.0 N | 36.9 to 39.2 | 5 | 34 +/-9 | as calculated |
| T16 | Force lost in the next 10 minutes | 0.461 N | 0.304 to 0.618 | 15 |  | measured |
| T16 | 1 kg part dropped after a power cut, share of the tries | 0.000 % | 0.000 to 9.50 | 30 | 0 +/-10 | as calculated |
| T17 | Motor warmer than the room in the end, 50 N (OLGA Link: 45 N), on the bench (curve carried on to the end, time constant 53 min. Highest reading 17.8 K) | 21.4 K | 20.6 to 22.3 | 19 | 13 +/-6 | differs |
| T17 | Hottest printed part (highest reading, no interval) | 28.4 C | 28.4 to 28.4 | 19 | 38 +/-6 | better |
| T17 | Supply current while holding 50 N (OLGA Link: 45 N) | 0.163 A | 0.161 to 0.165 | 19 | 0.15 +/-0.05 | as calculated |
| T18 | Strokes that stop although nothing is there | 0.000 % | 0.000 to 0.994 | 300 | 0 +/-1 | as calculated |
| T19 | Lasting shift of the fingertip after 5 bumps of 50 N, worst direction (worst direction: sideways) | 0.133 mm | 0.114 to 0.152 | 5 | 0 +/-0.05 | **STOP** |
| T20 | Parts picked at the first try (230 of 240 parts, 24 bins) | 95.8 % | 92.6 to 99.1 | 24 | 100 +/-10 | as calculated |
| T20 | Picks: finger soft instead of hard | 1.67 % points | -5.18 to 8.51 | 24 |  | measured |
| T20 | Picks: pad rubber instead of plain | -1.67 % points | -8.51 to 5.18 | 24 |  | measured |
| T20 | Picks: speed slow instead of fast | 5.00 % points | -1.84 to 11.8 | 24 |  | measured |
| T20 | Picks: finger and pad together, more than the two alone | -1.67 % points | -8.51 to 5.18 | 24 |  | measured |
| T20 | Picks: finger and speed together, more than the two alone | -1.67 % points | -8.51 to 5.18 | 24 |  | measured |
| T20 | Picks: pad and speed together, more than the two alone | 1.67 % points | -5.18 to 8.51 | 24 |  | measured |
| T21 | Play gained from the first to the last check (right finger, after 100000 cycles) | 0.092 mm | 0.080 to 0.104 | 10 |  | measured |
| T21 | Change of the force at 50 N from the first to the last check (after 100000 cycles) | -2.88 % | -5.55 to -0.207 | 10 | 0 +/-10 | as calculated |
| T22 | Bending strength, bar printed flat | 55.8 MPa | 53.2 to 58.5 | 10 | 50 +/-8 | as calculated |
| T22 | Stiffness E, bar printed flat | 3834 MPa | 3755 to 3913 | 10 | 3500 +/-700 | as calculated |
| T22 | flat: 19 of 20 parts stand at least (allowed in the calculations 16 MPa, so safety 2.8 against it) | 45.0 MPa |  | 10 |  | measured |
| T22 | Bending strength, bar printed upright (layers carry the pull) | 20.5 MPa | 16.5 to 24.5 | 10 | 25 +/-4 | not clear |
| T22 | Stiffness E, bar printed upright | 1700 MPa | 1660 to 1741 | 10 | 2000 +/-400 | as calculated |
| T22 | upright: 19 of 20 parts stand at least (allowed in the calculations 8 MPa, so safety 0.5 against it) | 4.28 MPa |  | 10 |  | measured |
| T23 | M3 insert pulls out at (mostly: insert came out) | 713 N | 633 to 793 | 8 | 630 +/-200 | as calculated |
| T23 | 19 of 20 inserts hold at least | 408 N |  | 8 |  | measured |
| T24 | Printed hole minus drawn hole | -0.110 mm | -0.115 to -0.105 | 25 |  | measured |
| T24 | Draw the seat at (sizes that gave a push fit in more than half of the prints: 16.1) | 16.1 mm |  | 25 |  | measured |
| T24 | Bearing 16 x 5 sinks into its printed seat, 100 N for 24 h | 0.019 mm | 0.014 to 0.024 | 5 | 0.03 +/-0.02 | as calculated |
| T25 | One grip: share of the settings that end as in the simulation, with the tube in the middle (1 mm or less) or not (35 of 35 settings, each with the majority of its grips) | 100 % | 100 to 100 | 35 | 100 +/-10 | as calculated |
| T25 | One grip, tube was 4 mm off, across the line of two fingers: distance from the middle afterwards (this hand does not center across the line of two fingers) | 3.98 mm | 3.83 to 4.13 | 15 | 4 +/-1 | as calculated |
| T25 | One grip: the tube stays in the hand when the board is pulled away | 100 % | 96.5 to 100 | 105 |  | measured |
| T25 | Robot, six tubes in a row: distance from the mark, half of the tubes stand closer | 2.51 mm | 1.77 to 2.54 | 36 | 2.4 +/-1 | as calculated |
| T25 | Robot, six tubes in a row: share that stands 3 mm or less beside its mark | 69.4 % | 61.1 to 77.8 | 36 | 62 +/-25 | as calculated |
| T25 | Robot, six tubes in a row: tubes that stand after the work | 100 % | 90.3 to 100 | 36 |  | measured |
| T25 | Pull from the side that moves a held 40 mm tube by 2 mm, weakest direction, worked out for friction 0.4 (friction 0.45 from the pull straight down, 23 N read from the side) | 21.4 N | 18.9 to 24.3 | 5 | 21.6 +/-6 | as calculated |

## Remarks

- T11: the scale shows 98 % of what the gripper says. That is within 3 %, nothing to correct
- T21: loose screws found: 1. Secure them with thread locker, then count again from here
- T22: STOP: bars printed upright leave less than 2 x safety on the allowed 8 MPa

![Overview](overview.png)
