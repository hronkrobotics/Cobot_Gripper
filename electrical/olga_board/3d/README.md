# 3D model of the OLGA board

The finished board, **revision B**, with everything on it, for the gripper CAD and the web page.
The places come from `../design/board.py`, the shapes from the makers' drawings and models. The method and half of the shapes come from the stepper board, [`../../stepper_board/3d`](../../stepper_board/3d).

All numbers on this page are calculated from the model or come from datasheets, unless it says estimated.

![Board seen from the front right](img/front_right.jpg)

| Back left | Solder side |
|---|---|
| ![Board seen from the back left](img/back_left.jpg) | ![Solder side](img/below.jpg) |

## Files

| File | What it is |
|---|---|
| `olga_board_light.step` | the whole board in 43 parts named by reference: `PCB`, `U1`, `J1`, wires `W1` to `W8`, `Solder`. Every solid has a name and a color. Simple shapes of our own, right sizes, about 1000 faces, 1.1 MB. A copy goes to `mechanical/common/step/olga_board.step`, all three hands use it |
| `olga_board_light.glb` | the same for a web page. One node per reference with its name and value. Copper and print are pictures |
| `olga_board.step`, `olga_board.glb` | the same board with every detail, 4900 faces, 6.9 and 1.2 MB. **Not in this repository**, because Seeed's model of the XIAO is inside. `make_3d.py` makes them on your computer |
| `../../../mechanical/common/olga_board_dims.py` | the numbers for the CAD: heights, box of every part, USB opening, plugs, where their wires leave |
| `make_3d.py` | writes all files, checks them and makes the pictures |
| `fit_hands.py` | compares every part of the board, with plugs and a USB cable, with every part of a hand |
| `olga_parts.py` | the shapes that the stepper board does not have, and the light shapes |

The cable plugs are not in the files, only their numbers are in `olga_board_dims.py`.

## Frame

Millimeters. The origin is the middle of the board outline on the upper face. x points along the 70 mm side to the USB socket, y to row 18, z out of the component side.
The solder side is at z = -1.6.

## Numbers for the body

Heights are above the upper face. "Largest" is with the part at the largest size its maker allows.

| What | Height | Largest |
|---|---|---|
| U1, XIAO on low sockets, its USB socket is the top | 11.53 | 11.66 |
| U3, converter | 10.1 | 10.6 |
| J1, J2 with the plug in (header alone 7.0) | 9.8 | 9.8 |
| JP1, JP3 with shunts | 8.85 | 8.85 |
| JP2, no shunt | 8.34 | 8.34 |
| U2, U4 in sockets | 8.31 | 9.58 |
| C1 | 8.05 | 8.55 |
| C2, C3 | 5.6 | 5.6 |
| R11, 2 mm above the board | 5.5 | 5.8 |
| LED1 | 4.7 | 5.0 |
| Q1 | 4.55 | 4.9 |
| SW1 | 4.3 | 4.5 |

| What | Where |
|---|---|
| Solder side | 2.0 below the board with the legs cut as the build steps say. J1 and J2 reach 1.8, SW1 1.9 |
| USB-C socket | looks to +x. Front face at x = 33.66, 1.34 inside the board edge. Middle of the opening at y = 1.28, z = 9.93. Opening 8.68 x 2.95, shell 8.94 x 3.21 |
| USB cable plug | body up to 12.5 x 6.6, from x = 34.11 on, y -4.97 to 7.53, **z 6.63 to 13.23**. It is higher than the 12.0 of the electronics |
| J1 robot, plug XHP-4 | x -31.56 to -25.81, y -13.82 to -1.42. Wires leave straight up at x -29.21, y -11.37 to -3.87, pin 1 (24 V) at the lower end |
| J2 motor, plug XHP-6 | x -31.56 to -25.81, y -1.08 to 16.32. Wires leave straight up at x -29.21, y 1.37 to 13.87, pin 1 (CAN H) at the lower end |
| J3 sensor | four pads, no plug: x 13.97 to 21.59, y 13.97. Wires are soldered in from above |
| To pull a plug | 5 mm of lift (JST drawing), better 6 |
| Mass | 26.5 g as a PCB, volume of the drawn parts times typical densities, about 15 % uncertain. The two plugs add about 1 g. A perfboard with its solder-flooded runs comes to about 32 g (estimated). The CAD of the hands uses 30 g |

The datasheet of the XIAO lets its USB socket stand out up to 0.4 mm further than Seeed's 3D model.

## In the three hands

`python fit_hands.py link 1.0`, then the same with `rail` and `iris`, all parts at their largest size, at all openings, OLGA Link parked too. CAD of 25 December 2026 for OLGA Link and OLGA Rail, of 2 January 2027 for OLGA Iris. Places are in the frame of the board.
**No part of the board hits anything.** The board touches the bodies only where it is held: 0.1 crush ribs in OLGA Link, posts and M2 screws in OLGA Rail and OLGA Iris. The way in is free: into OLGA Link from the rear, into the two others from below with the plugs in. For OLGA Link the way was checked without the plugs.

| Everything under 1 mm | Gap | Where |
|---|---|---|
| Link: board edge to the Rear Door | 0.10 | y -25.1, on purpose, its ribs hold the board |
| Link: board edge to the Front Shell | 0.30 | y 25.1, its stop |
| Link: board edge to the Back Shell, left and right | 0.40 | x -35.2 and 35.2 |
| Link: Q1 at its largest size to the Cam Disc | 0.79 | x -1.1, y 22.1, z 2.3 |
| Link: board edge to the Cam Disc | 0.90 | x -0.1, y 24.8, z 0.5 |
| Link: a 12.5 x 6.6 USB plug to the cable tie of the motor wires | 0.26 | x 34.0, y -4.9, z 13.2 |
| Link: wire room of J1 to the Rear Door | 0.48 | x -30.3, y -12.9, z 12.9. With the door on, the plug of J1 cannot be lifted: door off first |
| Rail: board edge to the shells, right | 0.60 | x 35.3 |
| Rail: wire room of J1 (up to z 15.0) to the robot cable | 0.16 | x -28.0, y -10.9, z 15.1. The wires of J1 have to bend below the robot cable |
| Iris: board edge to the Body, left and right | 0.60 | x -35.6 and 35.6 |
| Iris: wire room of J1 (up to z 15.0) to the robot cable | 0.15 | x -28.0, y -12.6, z 15.1. Bend the wires of J1 below the robot cable, as in OLGA Rail |
| Iris: the same USB plug to the closed USB Flap | none | the flap has to be open while a cable is in |
| All three: the same USB plug in its window | 0.25 | on both sides in y. A plug with sharp corners of this size touches the round corners of the window |

## Run it again

After every change of the board:

```
pip install build123d numpy scipy shapely pillow manifold3d vtk gerbonara trimesh
python make_3d.py           # writes all files, about a minute
python make_3d.py check     # about a minute
python make_3d.py views     # the pictures. "views light" shows the light model
python fit_hands.py link    # about three minutes, and again with rail and iris. Also after a change of the bodies
```

* `--board FOLDER` takes another board folder. The files then go into its own `3d` folder, and `mechanical` stays as it is unless you add `--cad-files`.
* `--no-cad-files` leaves `mechanical` alone.
* A package without a shape is drawn as a pink block, and the script says so. Add it in `olga_parts.py`.
* The model of the [Seeed XIAO ESP32-S3](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-3d_model.zip) is not in this repository. Put it into a folder of your own as `seeed_xiao_esp32s3/x/XIAO-ESP32S3 v2.step` and add `--cad FOLDER`.

**Do not pass on** `olga_board.step` and `olga_board.glb`: they contain Seeed's model, and Seeed states no license for it. Git ignores both files. The two `_light` files are free to use.

## What the check looks at

* Every solid is closed. No two solids overlap when all parts have the middle size of their datasheet.
* Small gaps, and which parts touch when every part has its largest size.
* Every part has a leg in each of its holes. The pins and holes of the XIAO sit over their pads.
* The plugs of J1 and J2, their way out, the room for the wires and a USB cable plug have nothing in their way.
* Heights against 12.0 above and 3.0 below.
* The light model against the full one: same boxes, nothing stands out by more than 0.35 mm.
* The written files are read back and compared with the model.

All passed on 2026-12-25. The pictures from above and below were compared by eye with `../docs/board_top.png` and `board_bottom.png`: every part in its place and the right way round.

## Good to know when you solder

* The model shows the board as the build steps ask for it: the sockets of U2 and U4 pushed 0.1 mm away from C2, and C3 0.1 mm away from the XIAO. Without that, C2 and C3 overlap the sockets by 0.03 mm.
* Tight pairs, about 0.1 mm: C2 between U2 and U4, C3 and U1, U1 and R4, U1 and R5. At the largest sizes C2 (on both sides), R4 and R5 are 0.03 mm too close.
* **Q1**: keep its upper edge below the middle of the holes in row 18, the cam disc of OLGA Link turns 0.8 mm beside it.
* The pins of U3 reach 2.5 mm below the board. Cut them to 2 mm like the others.

## Drawings used that the stepper board does not have

The others are in the table of [`../../stepper_board/3d/README.md`](../../stepper_board/3d/README.md).

| Parts | Source |
|---|---|
| J1, J2 | JST XH upright headers and plugs, [JST XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) |
| U1 low sockets | Samtec SLW: 4.57 high, 2.54 wide, tails 2.92 |
| F1 | Littelfuse RUEF135: 8.9 x 13.5 x 3.0 at most, drawn with the largest size |
| Z1 | onsemi 1N5245B. Largest body 1.91 x 4.56 from the lists of two distributors, not from the maker's drawing |

## What is simplified

* The board in the STEP is plain green. Copper and print are only in the GLB.
* Not drawn: the springs inside the sockets, the solder on the XIAO.
* Legs cut by hand end 2 mm below the board, solder cones are 1 mm high. In the light model each joint is one plain peg.
* The shunts are set for normal use: JP1 on 1-2 and 3-4, JP3 on, JP2 open.
* Colors are close, not exact.
