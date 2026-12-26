# Print plates: bench

Written by `cadkit/printing.py`. Time and grams come from the slicer, they are calculated until somebody has printed and measured. Heating up is not counted.
Written on 2026-12-26 00:34 for 5 printed pieces.
The plates are in `plates/` as 3MF projects with all settings inside. Open them in Flash Studio (Flashforge) or Bambu Studio (A1).

| Plate | Printer | Parts | Nozzle | Material | Time | Grams | US$ |
|---|---|---|---|---|---|---|---|
| 1 | 5M no. 1 | 1 x Spring Block | 0.4 | PET-CF | 5 h 02 | 70 | 3.17 |
| 2 | 5M no. 2 | 1 x Cam Trial | 0.4 | PET-CF | 2 h 32 | 41 | 1.84 |
| 3 | 5M no. 3 | 1 x Arm Jig | 0.4 | PET-CF | 1 h 23 | 20 | 0.91 |
| 4 | 5M no. 4 | 1 x Hold Block, 1 x Pin Gauge | 0.4 | PET-CF | 1 h 29 | 22 | 0.98 |
|  |  | all plates |  |  | 10 h 26 | 152 | 6.90 |

With all printers running, everything takes about 5 h 17, with 15 minutes for heating and changing per plate.

These parts need a change or supports. Those with too long bridges, ledges or slopes were sliced with supports, look at them in the slicer first:

- Cam Trial: flat ledge hangs free 26.8 mm, 5348 mm2 at height 1.5 to 4.7
