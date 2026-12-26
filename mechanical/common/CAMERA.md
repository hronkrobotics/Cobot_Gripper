# Cameras: the facts behind the choice

Designed, not built, not tested. How to choose, print and mount: [Optional parts](../options/README.md#camera-bracket). What the camera is for and what it sees: [Camera](../../docs/how_it_works/camera.md). This page keeps the numbers behind both.

| File | What is in it |
|---|---|
| `olga_camera.py` | bracket and slide of both hands, the choice of heads, the view check |
| `camera.py` | the heads: USB holder, tripod shelf, strap shelf, prong adapter |

## Distance decides

The lens sits about 63 mm above the robot flange. From there it is this far to the fingertips:

| Hand | 62 mm fingers | 80 mm fingers |
|---|---|---|
| OLGA Rail | about 125 mm | about 140 mm |
| OLGA Link | about 180 mm closed, 160 mm open | about 195 mm closed, 180 mm open |

Many cameras are blind that near:

| Camera | Shortest distance | On the hand |
|---|---|---|
| DFRobot FIT0892 | not published. Try it at 120 to 200 mm before you print | first choice: cheap, light, 140 degrees wide |
| innoMaker U20CAM-720P | focus set by hand on the lens | second choice, if the first one is not sharp |
| Intel RealSense D405 | 70 mm, at its full picture size 100 mm | the depth camera that fits |
| Intel RealSense D435 | 195 mm, at its full picture size 280 mm | the color picture works, the depth does not reach the fingertips |
| Luxonis OAK-D | about 200 mm at its best setting | the same |
| Kinect v2, Kinect for Xbox 360 | 500 mm, 800 mm | too heavy and too big. Put it on a fixed stand |

The values come from the data sheets of the makers, read in December 2026.

## What the camera sees

```
python olga_camera.py view link link      hand, folder of its table
python olga_camera.py view rail rail
```

The script sends rays from the lens to both fingertips at 0, 35, 70, 105 and 140 mm opening and checks if a part of the hand is in the way. It uses the real CAD of the hand.

- The maker of the FIT0892 says 140 degrees, but not in which direction. We read it as the diagonal of the picture.
- The place of the lens is estimated from photos, 3 mm more or less.
- If the picture is turned by 90 degrees, turn the board on its holder. Its plug then points to the side.

## Weight

- Up to 300 g on a moving robot. That is our own limit, for shocks of 3 g.
- 10 N on the camera from any side leaves the bracket a margin of about 2. At 30 N it is above our limit: in a crash the bracket is meant to go first.
- The four M4 x 16 of the bracket also hold the hand on the robot plate. Tighten them like the M4 x 10 they replace, 1.0 N m.

## Sizes we could not check

- **FIT0892:** the outline is from the page of the maker, the four holes are measured in a photo (28 x 28 mm), the depth is an estimate. Measure the real board before you print its holder.
- **Prongs of a GoPro:** from models of other makers, not from GoPro. Print the adapter first and try it.
- **Tripod screw:** 1/4-20 x 3/8 inch through the 5.0 mm shelf stands out 4.5 mm. Camera threads take 4.0 to 4.8 mm.

## For the CAD tables

`olga_camera_parts(kind, grip='link' or 'rail', finger=62 or 80)` returns `(PARTS, CH, FITS)`, everything in the group `body`. `height` and `tilt` can be given too. Use it together with `olga_shared.shared(..., camera=True)`: that changes the four side screws from M4 x 10 to M4 x 16.
