# Rail gripper, results of the tests

**MADE UP NUMBERS. Nothing was measured. This only shows what the script does.**

Everything calculated or simulated from the CAD, the board and the firmware of that day. Nothing was measured.

| Test | What | Measured | 95 % interval | Readings | Calculated | Answer |
|---|---|---|---|---|---|---|
| T01 | Checklist: 16 good, 0 not good, 0 still to do |  |  | 16 |  | all good |
| T02 | Checklist: 17 good, 0 not good, 0 still to do |  |  | 17 |  | all good |
| T03 | Noise of the motor current signal, standard deviation (worst state: moving 10 mm/s) | 0.033 A | 0.030 to 0.036 | 5 |  | measured |
| T03 | Noise of the motor speed signal, standard deviation (worst state: moving 10 mm/s) | 0.012 rad/s | 0.011 to 0.013 | 5 |  | measured |
| T04 | Torque of the motor for each ampere of motor current (slope of torque against motor current) | 1.02 N m/A | 1.01 to 1.03 | 20 | 1.1286 +/-0.15 | as calculated |
| T04 | Friction inside the motor (half of the distance between coming from above and from below) | 0.112 N m | 0.107 to 0.117 | 20 | 0.1 +/-0.05 | as calculated |
| T04 | Motor current for each N m that was commanded (slope of motor current against command) | 0.887 A/(N m) | 0.884 to 0.890 | 20 | 0.905 +/-0.035 | as calculated |
| T04 | Current from the 24 V supply at 1 N m, standing still | 0.154 A | 0.145 to 0.164 | 4 | 0.153 +/-0.05 | as calculated |
| T05 | Checklist: 39 good, 0 not good, 0 still to do |  |  | 39 |  | all good |
| T06 | Weak springs, no power, from 100 mm: time to close | 1.28 s | 1.20 to 1.35 | 5 | 1.13 +/-0.31 | as calculated |
| T06 | All springs, plug pulled: time to close | 1.41 s | 1.31 to 1.50 | 5 | 1.22 +/-0.27 | as calculated |
| T06 | All springs, plug stays in and the supply is switched off: time to close | 0.948 s | 0.895 to 1.00 | 5 | 0.82 +/-0.39 | as calculated |
| T07 | Checklist: 21 good, 0 not good, 0 still to do |  |  | 21 |  | all good |
| T08 | Play of one fingertip, worst place (worst place: left finger at 130 mm) | 0.069 mm | 0.062 to 0.076 | 6 | 0.04 +/-0.03 | not clear |
| T08 | Play of one fingertip, mean of all places | 0.047 mm | 0.033 to 0.062 | 6 |  | measured |
| T08 | Give of one fingertip | 4.50 um/N | 4.11 to 4.90 | 36 |  | measured |
| T09 | Bend of one fingertip from 0 to 50 N, hard 62 mm finger included, motor taken out (worst place: left finger at 130 mm) | 0.264 mm | 0.238 to 0.290 | 4 | 0.21 +/-0.07 | not clear |
| T09 | The motor gives way under 50 N (taken out of the bend above. Not a fault, the motor holds like a spring) | 0.119 mm | 0.108 to 0.129 | 24 |  | measured |
| T09 | Does not come back after 50 N (friction and joints that slip) | 0.008 mm | 0.005 to 0.011 | 24 |  | measured |
| T10 | Repeatability of the opening, 3 x standard deviation (inside one target and one direction) | 0.036 mm | 0.030 to 0.044 | 60 | 0.04 +/-0.03 | as calculated |
| T10 | Difference between closing and opening to the same target (mean over the targets) | 0.112 mm | 0.106 to 0.119 | 60 | 0.11 +/-0.06 | as calculated |
| T10 | Opening minus target, mean (cured by homing or by the table in the firmware) | 0.078 mm | 0.014 to 0.143 | 6 |  | measured |
| T11 | Force that comes out when 10 N are asked for | 9.78 N | 6.56 to 13.0 | 4 | 10.5 +/-6 | as calculated |
| T11 | Measured force divided by commanded force, slope of the line (commands above 10.5 N) | 0.856  | 0.817 to 0.896 | 20 | 1 +/-0.15 | not clear |
| T11 | Scatter of the force, 2 x standard deviation (round the straight line, both ways together) | 3.57 N | 2.70 to 5.28 | 20 | 4.9 +/-3.7 | as calculated |
| T11 | Force at zero command, line carried on | 3.13 N | 0.978 to 5.27 | 20 |  | measured |
| T11 | Higher when coming from above (friction of motor and rails) | 1.93 N | 0.648 to 3.21 | 20 |  | measured |
| T12 | Largest difference of the force between the openings (highest at 75 mm, lowest at 120 mm) | 10.1 % | 6.33 to 13.8 | 18 | 10 +/-8 | as calculated |
| T13 | Full stroke, opening (full speed) | 0.708 s | 0.692 to 0.723 | 4 | 0.68 +/-0.19 | as calculated |
| T13 | Full stroke, closing (full speed) | 1.52 s | 1.49 to 1.56 | 4 | 1.4 +/-0.32 | as calculated |
| T13 | Highest supply current in a full stroke (highest single reading 0.91 A) | 0.877 A | 0.859 to 0.896 | 8 | 0.88 +/-0.15 | as calculated |
| T14 | Contact peak, 10 N asked, 25 mm/s | 11.7 N | 10.8 to 12.5 | 6 | 10.4 +/-4 | as calculated |
| T14 | Contact peak, 10 N asked, 50 mm/s | 15.6 N | 14.1 to 17.1 | 6 | 14 +/-5 | as calculated |
| T14 | Contact peak, 10 N asked, 100 mm/s | 26.9 N | 24.6 to 29.1 | 6 | 24.4 +/-7 | as calculated |
| T14 | Peak for each mm/s of speed (new peakPerSpeed for the firmware) | 0.206 N per mm/s | 0.180 to 0.232 | 18 |  | measured |
| T15 | Friction of the plain TPU pad on dry steel (hard finger) | 0.511  | 0.416 to 0.606 | 4 | 0.4 +/-0.1 | better |
| T15 | Friction of the plain TPU pad on oily steel (hard finger) | 0.201  | 0.161 to 0.240 | 4 | 0.2 +/-0.1 | as calculated |
| T15 | Friction of the plain TPU pad on hard plastic (hard finger) | 0.420  | 0.367 to 0.474 | 4 | 0.3 +/-0.1 | better |
| T15 | Friction of the plain TPU pad on cardboard (hard finger) | 0.318  | 0.276 to 0.359 | 4 | 0.2 +/-0.1 | better |
| T15 | Friction: finger soft instead of hard | 16.3 % | 10.8 to 22.1 | 64 |  | measured |
| T15 | Friction: pad rubber instead of plain | 50.3 % | 43.2 to 57.8 | 64 |  | measured |
| T15 | Friction: finger and pad together, more than the two alone | 1.87 % | -2.97 to 6.96 | 64 |  | measured |
| T16 | Force left on the part after a power cut, 15 N asked before, 40 mm part | 26.0 N | 24.5 to 27.6 | 5 | 31 +/-10 | as calculated |
| T16 | Force left on the part after a power cut, 70 N asked before, 40 mm part | 35.8 N | 35.5 to 36.1 | 5 | 31 +/-10 | as calculated |
| T16 | Force lost in the next 10 minutes | 0.588 N | 0.428 to 0.748 | 15 |  | measured |
| T16 | 1 kg part dropped after a power cut, share of the tries | 0.000 % | 0.000 to 9.50 | 30 | 0 +/-10 | as calculated |
| T17 | Motor warmer than the room in the end, 50 N, on the bench (curve carried on to the end, time constant 47 min. Highest reading 12.9 K) | 15.0 K | 14.5 to 15.6 | 19 | 14 +/-7 | as calculated |
| T17 | Hottest printed part (highest reading, no interval) | 26.7 C | 26.7 to 26.7 | 19 | 39 +/-7 | better |
| T17 | Supply current while holding 50 N | 0.164 A | 0.162 to 0.167 | 19 | 0.15 +/-0.05 | as calculated |
| T18 | Strokes that stop although nothing is there | 3.33 % | 1.61 to 6.04 | 300 | 0 +/-1 | **STOP** |
| T19 | Lasting shift of the fingertip after 5 bumps of 50 N, worst direction (worst direction: sideways) | 0.028 mm | 0.008 to 0.048 | 5 | 0 +/-0.05 | as calculated |
| T20 | Parts picked at the first try (226 of 240 parts, 24 bins) | 94.2 % | 91.7 to 96.6 | 24 | 99 +/-10 | as calculated |
| T20 | Picks: finger soft instead of hard | 1.67 % points | -3.01 to 6.34 | 24 |  | measured |
| T20 | Picks: pad rubber instead of plain | 3.33 % points | -1.34 to 8.01 | 24 |  | measured |
| T20 | Picks: speed slow instead of fast | 3.33 % points | -1.34 to 8.01 | 24 |  | measured |
| T20 | Picks: finger and pad together, more than the two alone | -0.000 % points | -4.67 to 4.67 | 24 |  | measured |
| T20 | Picks: finger and speed together, more than the two alone | -0.000 % points | -4.67 to 4.67 | 24 |  | measured |
| T20 | Picks: pad and speed together, more than the two alone | 1.67 % points | -3.01 to 6.34 | 24 |  | measured |
| T21 | Play gained from the first to the last check (right finger, after 100000 cycles) | 0.039 mm | 0.028 to 0.050 | 10 |  | measured |
| T21 | Change of the force at 50 N from the first to the last check (after 100000 cycles) | -4.80 % | -7.71 to -1.88 | 10 | 0 +/-10 | as calculated |
| T22 | Bending strength, bar printed flat | 55.9 MPa | 53.8 to 58.0 | 10 | 50 +/-8 | as calculated |
| T22 | Stiffness E, bar printed flat | 3930 MPa | 3833 to 4027 | 10 | 3500 +/-700 | as calculated |
| T22 | flat: 19 of 20 parts stand at least (allowed in the calculations 16 MPa, so safety 3.0 against it) | 47.4 MPa |  | 10 |  | measured |
| T22 | Bending strength, bar printed upright (layers carry the pull) | 21.0 MPa | 19.2 to 22.8 | 10 | 25 +/-4 | not clear |
| T22 | Stiffness E, bar printed upright | 1685 MPa | 1642 to 1727 | 10 | 2000 +/-400 | as calculated |
| T22 | upright: 19 of 20 parts stand at least (allowed in the calculations 8 MPa, so safety 1.7 against it) | 13.7 MPa |  | 10 |  | measured |
| T23 | M3 insert pulls out at (mostly: insert came out) | 737 N | 626 to 848 | 8 | 630 +/-200 | as calculated |
| T23 | 19 of 20 inserts hold at least | 313 N |  | 8 |  | measured |
| T24 | Printed hole minus drawn hole | -0.109 mm | -0.113 to -0.105 | 25 |  | measured |
| T24 | Draw the seat at (sizes that gave a push fit in more than half of the prints: 16.1) | 16.1 mm |  | 25 |  | measured |
| T24 | Bearing 16 x 5 sinks into its printed seat, 100 N for 24 h | 0.027 mm | 0.014 to 0.039 | 5 | 0.03 +/-0.02 | as calculated |
| T25 | One grip: share of the settings that end as in the simulation, with the tube in the middle (1 mm or less) or not (35 of 35 settings, each with the majority of its grips) | 100 % | 100 to 100 | 35 | 100 +/-10 | as calculated |
| T25 | One grip, tube was 4 mm off, across the line of two fingers: distance from the middle afterwards (this hand does not center across the line of two fingers) | 3.71 mm | 3.51 to 3.92 | 15 | 4 +/-1 | as calculated |
| T25 | One grip: the tube stays in the hand when the board is pulled away | 100 % | 96.5 to 100 | 105 |  | measured |
| T25 | Robot, six tubes in a row: distance from the mark, half of the tubes stand closer | 2.39 mm | 1.75 to 2.63 | 36 | 2.4 +/-1 | as calculated |
| T25 | Robot, six tubes in a row: share that stands 3 mm or less beside its mark | 63.9 % | 55.6 to 72.2 | 36 | 62 +/-25 | as calculated |
| T25 | Robot, six tubes in a row: tubes that stand after the work | 100 % | 90.3 to 100 | 36 |  | measured |
| T25 | Pull from the side that moves a held 40 mm tube by 2 mm, weakest direction, worked out for friction 0.4 (friction 0.46 from the pull straight down, 29 N read from the side) | 26.1 N | 25.0 to 27.3 | 5 | 26.4 +/-8 | as calculated |

## Remarks

- T11: the scale shows 91 % of what the gripper says. Type `off`, then `set scale 91`, before any other force test. Was `set scale` not at 100 during this test? Then type 0.91 x its old number
- T18: false stops: 1 at 25 % speed, opening
- T18: false stops: 1 at 50 % speed, closing
- T18: false stops: 2 at 50 % speed, opening
- T18: false stops: 1 at 100 % speed, closing
- T18: false stops: 5 at 100 % speed, opening
- T21: loose screws found: 1. Secure them with thread locker, then count again from here
- T22: STOP: bars printed upright leave less than 2 x safety on the allowed 8 MPa

![Overview](overview.png)
