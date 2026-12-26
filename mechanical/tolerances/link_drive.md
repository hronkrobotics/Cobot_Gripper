# OLGA Link, the drive: do the parts fit together?

> **Status: calculated.** Nothing is built and nothing is measured yet. Written by [link_drive.py](link_drive.py), do not edit by hand.

This page adds up the errors of all parts between the motor and the fingertips: motor, motor plate, cam, rollers, lever plates, arms, stops and springs. How it works: [README.md](README.md#how-the-calculation-works). Limits and sources: [PROCESS.md](PROCESS.md).

**Result:** the drive works, but three things should change before the metal cam is ordered. The cam gets a little more room behind the rollers, the seats of the big bearings end on a full print layer, and the roller pin is set by its rear end. As drawn the rear end of the pin can touch the cam at 88 % of the arms when the arm is pushed to the rear.

## All gaps

Usual = 99.7 % of all hands, with parts tuned on the coupon. "Outside" = share that misses the need. Gaps at a roller, pin, lever plate or arm count for one arm. A hand has two arms, so up to twice as many hands have at least one. Lengths in mm.

| What | Need | As drawn | Usual | Worst case | Outside, printed without tuning | Outside, after the coupon | Verdict |
|---|---|---|---|---|---|---|---|
| Roller in the groove, play left | 0.01 to 0.12 | 0.10 | -0.01 to 0.10 | -0.12 to 0.12 | 2.2 % | 1 % | tight |
| Roller in the groove of the printed trial cam | 0 or more | 0.30 | 0.15 to 0.36 | 0.12 to 0.41 | 1.2 % | under 0.01 % | fits, also at the worst case |
| Middle between the knuckles off, 0 mm open | -1 to 1 | 0.00 | -0.94 to 0.93 | -5.55 to 5.55 | 0.49 % | 0.13 % | fits in practice |
| Middle between the knuckles off, 70 mm open | -1 to 1 | 0.00 | -0.89 to 0.85 | -5.56 to 5.52 | 0.26 % | 0.061 % | fits in practice |
| Middle between the knuckles off, 134 mm open | -1 to 1 | 0.00 | -0.99 to 0.81 | -6.19 to 6.01 | 0.58 % | 0.14 % | fits in practice |
| Right knuckle minus left knuckle, as step 7 asks, 0 mm open | -1 to 1 | 0.00 | -1.87 to 1.87 | -11.09 to 11.09 | 19 % | 12 % | does not fit |
| Error of the opening at 70 mm | -2 to 2 | 0.00 | -1.43 to 0.58 | -6.32 to 5.44 | 0.068 % | under 0.01 % | fits in practice |
| Error of the opening at 140 mm | -2 to 2 | 0.00 | -1.55 to 0.44 | -6.22 to 5.08 | 0.27 % | under 0.01 % | fits in practice |
| Pads meet before the closed stop, way left | 0 or more | 2.68 | 1.90 to 4.13 | -3.23 to 9.28 | under 0.01 % | under 0.01 % | fits in practice |
| Homing: pads meet near zero | -5 to 5 | 0.00 | -1.14 to 1.90 | -6.37 to 7.17 | under 0.01 % | under 0.01 % | fits in practice |
| Parking: way left on the round part | 0 or more ° | 3.3 | -0.1 to 5.3 | -3.1 to 6.7 | 0.18 % | 0.18 % | fits in practice |
| Parked: torque of the springs on a cam off its middle | 0.1 or less N m | 0.00 | 0.00 to 0.04 | 0.00 to 0.06 | under 0.01 % | under 0.01 % | fits, also at the worst case |
| Lever plate over the cam, arm at the rear, as drawn | 0 or more | 0.60 | -0.29 to 0.64 | -1.39 to 1.58 | 8 % | 12 % | does not fit |
| Roller over the floor of the groove, arm at the rear, as drawn | 0 or more | 0.20 | -0.63 to 0.35 | -1.93 to 1.50 | 65 % | 79 % | does not fit |
| Pin 5 x 10 over the floor of the groove, arm at the rear, as drawn | 0 or more | 0.20 | -0.79 to 0.34 | -2.39 to 1.78 | 73 % | 88 % | does not fit |
| Lever plate over the cam, arm at the rear, with the changes | 0 or more | 1.00 | 0.11 to 1.04 | -0.99 to 1.98 | under 0.01 % | 0.014 % | fits in practice |
| Roller over the floor of the groove, arm at the rear, with the changes | 0 or more | 0.70 | -0.13 to 0.85 | -1.43 to 2.00 | 0.88 % | 1.3 % | tight |
| Pin 5 x 10 over the floor of the groove, arm at the rear, with the changes | 0 or more | 1.10 | 0.17 to 1.17 | -1.14 to 2.33 | under 0.01 % | under 0.01 % | fits in practice |
| Roller over the floor of the groove, one shim off below 0.5, as drawn | 0 or more | 0.20 | -0.15 to 0.72 | -1.43 to 1.49 | 2.4 % | 2.6 % | tight |
| Roller over the floor of the groove, one shim off below 0.5, with the changes | 0 or more | 0.70 | 0.04 to 0.88 | -0.93 to 1.99 | 0.027 % | 0.034 % | fits in practice |
| Front end of the pin 5 x 10 to the front shell, arm at the front, with the changes | 0 or more | 0.90 | 0.43 to 1.25 | -0.13 to 1.81 | under 0.01 % | under 0.01 % | fits in practice |
| End play of the inner arm, as drawn | 0 or more | 0.40 | 0.26 to 1.02 | -0.40 to 1.73 | 0.13 % | under 0.01 % | fits in practice |
| End play of the inner arm, with the changes | 0 or more | 0.00 | -0.14 to 0.62 | -0.80 to 1.33 | 29 % | 3.3 % | tight |
| Width of the roller in the groove, arm at the front, with the changes | 2.5 or more | 4.00 | 3.39 to 4.49 | 1.88 to 5.90 | under 0.01 % | under 0.01 % | fits in practice |
| Cam over the heads of the motor screws | 0.3 or more | 0.85 | 0.51 to 1.06 | 0.22 to 1.35 | under 0.01 % | under 0.01 % | fits in practice |
| Lever plate over the soft rim guard, arm at the rear, as drawn | 0 or more | 0.60 | -0.36 to 0.71 | -0.92 to 1.21 | 13 % | 19 % | does not fit |
| Lever plate over the soft rim guard, arm at the rear, with the changes | 0 or more | 1.20 | 0.24 to 1.31 | -0.32 to 1.81 | under 0.01 % | under 0.01 % | fits in practice |
| Edge of the cam over the board | 0.1 or more | 0.90 | 0.17 to 1.51 | -0.87 to 2.55 | 0.032 % | 0.042 % | fits in practice |
| Edge of the cam to the shells and the rim guard | 0.1 or more | 0.80 | 0.36 to 0.97 | -0.64 to 1.96 | under 0.01 % | under 0.01 % | fits in practice |
| Play of one fingertip without spring force, 0 mm | 0.6 or less | 0.27 | 0.21 to 0.52 | 0.14 to 0.59 | under 0.01 % | under 0.01 % | fits, also at the worst case |
| Play of one fingertip without spring force, 70 mm | 0.6 or less | 0.24 | 0.20 to 0.49 | 0.12 to 0.57 | under 0.01 % | under 0.01 % | fits, also at the worst case |
| Play of one fingertip without spring force, 130 mm | 0.6 or less | 0.30 | 0.23 to 0.57 | 0.15 to 0.64 | 0.014 % | 0.014 % | fits in practice |
| Spring at 140 mm, way left to the shortest length the maker allows | 0 or more | 4.62 | 2.00 to 7.10 | 1.24 to 7.84 | under 0.01 % | under 0.01 % | fits, also at the worst case |
| Spring at 140 mm, way left until it is solid | 0 or more | 8.96 | 7.62 to 10.15 | 6.90 to 10.86 | under 0.01 % | under 0.01 % | fits, also at the worst case |
| Post over the end of its slot, 140 mm | 0.2 or more | 1.16 | 0.63 to 1.43 | -0.02 to 2.03 | under 0.01 % | under 0.01 % | fits in practice |
| Lugs before the outer end of the slot, worn pads (-2.5 mm) | 0.2 or more | 1.17 | 0.79 to 1.72 | 0.12 to 2.48 | under 0.01 % | under 0.01 % | fits in practice |
| Unlocking at 78 mm open, place in the window | 0 to 2 | 1.39 | 0.90 to 1.63 | 0.44 to 2.08 | under 0.01 % | under 0.01 % | fits in practice |
| Locking in the vise, air above the lugs | 0.05 or more | 0.50 | 0.12 to 0.68 | -0.04 to 0.84 | under 0.01 % | under 0.01 % | fits in practice |
| Lock: depth of the notch that holds the lugs | 0.8 or more | 1.70 | 1.36 to 1.84 | 1.28 to 1.92 | under 0.01 % | under 0.01 % | fits, also at the worst case |
| Grip without power, closed | 21.3 or more N | 28.6 | 21.5 to 29.1 | 18.8 to 32.1 | 0.068 % | 0.068 % | fits in practice |
| Grip without power, 134 mm | 21.3 or more N | 48.3 | 39.2 to 50.4 | 35.9 to 54.1 | under 0.01 % | under 0.01 % | fits, also at the worst case |
| Torque to open against the springs, 128 mm | 2.43 or less N m | 1.65 | 1.56 to 1.94 | 1.46 to 2.06 | under 0.01 % | under 0.01 % | fits, also at the worst case |

"As drawn" already counts whole print layers and the arm pushed to the rear bearing. So it can differ from the CAD by some tenths.

## What matters most

### 1. The room behind roller and pin

The distance from cam to lever plate runs through the shell, the motor and the arm. All these errors add up to about 0.5 mm up or down, but only 0.4 mm of air is drawn behind the roller.

- **Roller:** it touches the floor of the groove in 79 % of the arms. The check in step 7 (take one shim off below 0.5 mm) repairs this: then 2.6 % are left. But 93 % of the arms would need it.
- **Pin:** the shim check does not help the pin. The gauge holds its front end, so the error of its length goes to the rear: 88 % can touch. We count 0.25 mm up and down, as ISO 8734 allows for a pin 10 long. The maker of our pin states no figure.
- **With the changes:** plate 0.014 %, roller 1.3 % (after the shim check 0.034 %), pin under 0.01 %. The shim check comes up at 20 % of the arms.
- **Whole way counted:** a turning face that wobbles moves the rim of the cam. The roller starts 36 mm beside the motor axis and ends at 11 mm, so the closed hand is the hardest place. Moisture in the plastic, inserts that stand a little proud and a pivot axis that leans are in the numbers too.
- **What the bearing seats do:** 5.05 deep prints 0.05 too deep, because the floor falls half way between two layers. 4.90 deep ends on a full layer, so the arm stands 0.2 mm further away from the cam. Without this change plate 0.76 %, roller 16 % and pin 0.22 % would be left. The end play of the arm goes from 0.3 to 1.0 mm down to -0.1 to 0.6 mm. More on the page of the arms ([link_arms.md](link_arms.md)).
- **Lever plate touches the cam:** no shim at the roller helps then. Lay one paper ring (0.1 mm) over the rear pin, between arm and rear bearing, before the front shell goes on.

![Air behind lever plate, roller and pin](results/link_drive_groove.png)

**The changes:**

| Size | Now | New |
|---|---|---|
| Front face of the cam (y) | 22.4 | 22.2 |
| Floor of the grooves (y) | 17.8 | 17.5 |
| Cam, over all from the boss to the front face | 10.0 | 9.8 |
| Depth of the groove | 4.6 | 4.7 |
| Seats of the four 688 bearings on each side, depth | 5.05 | 4.90 |
| Pin 5 x 10 | 1.0 out in front | 4.6 out at the rear, on the side of the roller |
| Front of the soft rim guard (y) | 22.5 | 22.1 |
| Middle of the rubber strips (y) | 20.05 | 19.85 |

The lever plates pass over the soft rim guard. As drawn the guard can rub on a plate at 19 % of the arms, with the changes at under 0.01 %. It is soft, so this only costs a little drag.

If the cam stays as it is, set the pin only 4.3 mm out at the rear. Then the pin touches in 0.22 % of the arms, but the lever plate still touches the cam in 12 %, and most arms need the shim off.

### 2. The play of the roller

The roller has -0.01 to 0.10 mm of play in the groove. At 1 % of the rollers it is nearly zero or the roller jams at one place. The hard layer grows into the groove: 0.04 to 0.06 mm if the shop keeps to the ordered 0.050 mm layer. A shop that does not control it raises the share to 2.2 %. Do not make the groove wider: the play is most of the 0.2 to 0.6 mm that a fingertip can move when no spring presses it. The motor gearbox (up to 18 arcmin) adds the rest. In normal work the springs take this play out.

### 3. Left and right finger

Each arm has its own groove. So a cam that sits beside its place never jams, it only moves one finger more than the other. The gain is 2.9: 0.1 mm at the cam is about 0.3 mm at the fingertip. The difference between left and right is up to 1.9 mm. The check "within 1 mm" in steps 7 and 9 would fail in 12 % of good hands, "differ by 2 mm at most" in 0.13 %. Do the check at about half open: there a cam that is half a turn wrong shows a difference of 8 mm or more. Near closed and near open it shows much less.

### 4. Stops, parking and springs

- The pads meet 1.9 to 4.1 mm before the closed stop would hold them. This is also the reserve for worn pads.
- Parked, the rollers stand -0.1 to 5.3 degrees inside the round end of the groove. The thickness of the rubber strips makes most of it. Below 0 the hand still stays open for about 2 degrees by friction (our estimate).
- The spring never goes solid, and at 140 mm it stays above the shortest length of its maker, also in the worst case. The three checks of the lock (turn, go in, hold) fail in under 0.01 % of the hands.
- Grip without power, closed: 22 to 29 N after the friction of the motor. As drawn the springs push with 29 N. The spring itself makes the scatter (rate 10 %, free length 2.5 mm).

![Shares of the scatter](results/link_drive_shares.png)

## What the builder has to do

1. **Cam from the shop:** roll one 695ZZ bearing by hand through both grooves, over their whole length. It must not stick anywhere and must not rattle more than 0.1 mm. If it sticks, send the cam back.
2. **Roller pin:** set it with the new gauge. It stands 4.6 mm out on the side of the roller, the front end may differ. Hold the gauge across the plate.
3. **Step 7:** push each arm to the rear. Less than 0.5 mm of air between lever plate and cam: take one of the two shims off.
4. **Motor plate:** the three countersunk screws pull the plate to the inserts, so the gap round the motor cannot be corrected with them. So melt the inserts in straight and flush. Turn the plate off and look again if the gap differs by more than 0.3 mm.
5. **Rubber strips:** measure them. All four must have the same thickness within 0.1 mm, and 1.2 to 2.0 mm is good.
6. **Board:** look at the cam from the front when the board is in. Less than 0.3 mm of air over the middle of the board: push the board flat, it is bent.

## What is not in the numbers

- **Heat:** the shell may be 35 °C warmer than the room. Its height grows, and this is in the gaps behind the roller. The arms stay cooler.
- **Creep:** the motor plate sits on brass inserts and the lever plate on steel sleeves. So the plastic does not carry the clamp force of these screws. A slow bend of the shells under the springs is not counted.
- **Order of the shares:** a wobble counts with its worst place, so the shares of the errors are a guide only for the gaps along y.
- **Wear** of pads and grooves, and the bending of the arms under load.
