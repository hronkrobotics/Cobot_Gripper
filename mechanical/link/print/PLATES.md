# Print plates: link

Written by `cadkit/printing.py`. Time and grams come from the slicer, they are calculated until somebody has printed and measured. Heating up is not counted.
Written on 2026-12-25 23:58 for 27 printed pieces.
The plates are in `plates/` as 3MF projects with all settings inside. Open them in Flash Studio (Flashforge) or Bambu Studio (A1).

| Plate | Printer | Parts | Nozzle | Material | Time | Grams | US$ |
|---|---|---|---|---|---|---|---|
| 1 | 5M no. 1 | 1 x Back Shell, 1 x Knuckle Seat, 1 x Spring Tube, 1 x Centring Ring | 0.4 | PET-CF | 7 h 41 | 119 | 5.39 |
| 2 | 5M no. 1, later | 1 x Front Shell, 2 x Hard Finger 62 | 0.4 | PET-CF | 8 h 59 | 157 | 7.14 |
| 3 | 5M no. 2 | 1 x Inner Arm Left, 1 x Outer Arm Left, 1 x Rear Door, 1 x Spring Post, 1 x Lever Cover Right, 1 x Lever Cover Left | 0.4 | PET-CF | 7 h 19 | 121 | 5.50 |
| 4 | 5M no. 3 | 1 x Inner Arm Right, 1 x Outer Arm Right, 1 x Knuckle Seat, 1 x Spring Post, 1 x Spring Tube | 0.4 | PET-CF | 7 h 17 | 120 | 5.46 |
| 5 | A1 | 2 x TPU Pad 62, 1 x Rim Guard, 1 x USB Flap, 1 x Cable Grommet, 4 x Pin Cap | 0.4 | TPU 95A | 1 h 25 | 10 | 0.35 |
|  |  | all plates |  |  | 32 h 40 | 528 | 23.82 |

With all printers running, everything takes about 17 h 10, with 15 minutes for heating and changing per plate.

**One printer, one spool:** print Back Shell and Front Shell one after the other on the same printer, then both shrink the same way and fit to each other. In a hurry take two printers and measure both parts before you go on.

These parts need a change or supports. Those with too long bridges, ledges or slopes were sliced with supports, look at them in the slicer first:

- Lever Cover Right: starts in the air with nothing below, 18 mm2 at height 1.5; flat ledge hangs free 39.8 mm, 118 mm2 at height 1.5; 1 slope flatter than 45 degrees, 14 mm2, leaning out up to 3.7 mm at height 0.1 to 1.2; 1 small foot, 13 mm2, 3.5 wide; wall 1.34 mm thin (62 mm long, height 3.2 to 6.6) and 5 more places, limit 1.6
- Lever Cover Left: starts in the air with nothing below, 18 mm2 at height 1.5; flat ledge hangs free 39.8 mm, 118 mm2 at height 1.5; 1 slope flatter than 45 degrees, 14 mm2, leaning out up to 3.7 mm at height 0.1 to 1.2; 1 small foot, 13 mm2, 3.5 wide; wall 1.34 mm thin (62 mm long, height 3.2 to 6.6) and 5 more places, limit 1.6
