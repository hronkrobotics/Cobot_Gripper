# Camera

You can put a camera on the foot of OLGA Link and OLGA Rail. Start with the DFRobot FIT0892: it is cheap and light, and its wide lens sees both fingertips from very near.

> **Status: CAD and design complete, initial prototyping underway. What the camera sees is calculated. No picking software uses it yet.**

| | |
|---|---|
| First choice | DFRobot FIT0892, USB, 1280 x 720, 140 degree lens, US$19.90 at DigiKey |
| Camera and screws | about C$<!--=option.camera_cad-->39<!--/-->, without the printed parts |
| Bracket | two PET-CF prints and a small holder, no change to the hand |
| Mass with camera | about 0.09 kg |
| Fits | OLGA Link and OLGA Rail. Not OLGA Iris: its body gets wider right above the foot, where the bracket stands. There, put the camera on the robot arm or on a stand |

<!-- source: bom/README.md E42, mechanical/common/OLGA_SHARED.md camera table (87 g) -->

[Bracket and other options](../../mechanical/options/README.md) · [Parts list](../../bom/README.md) · [Fingers](fingers.md) · [Robot interfaces](robot_interfaces.md)

![The camera sits in front of the foot and looks past the body to the fingertips](../img/system_camera_on_foot.jpg)

The picture shows the bracket on a test body with the foot of OLGA Link and OLGA Rail.

## Why this camera

- **Its view is wide.** The fingertips are only about 120 to 180 mm away from the lens. A normal lens sees one finger there.
- **It is light.** Every gram out here takes away from the part you can lift.
- **It is a normal USB camera.** Windows and Linux know it without a driver. The cable is in the box.

**Check these before you print the holder**, the maker does not tell them:

1. Look at a page of text at 120, 180 and 200 mm. Is it sharp?
2. Measure the four holes. We read 28 x 28 mm from a photo.
3. Compare the width of the picture with 140 degrees. We read that number as corner to corner.

## How the bracket sits on the foot

```mermaid
flowchart LR
  A[Foot of the hand] -->|four side screws| B[Bracket]
  B -->|height| C[Slide]
  C -->|tilt| D[Holder]
  D --> E[Camera]
  E -->|USB cable| F[PC]
```

The bracket is a U that goes round the front of the foot. The same four side screws that hold the hand on the robot plate hold it, only longer. So you need no new holes. You set the height with the slide, from 22 to 48 mm, and the tilt with the holder.

**How to put it on, step by step, with the angle for each hand:** [camera bracket](../../mechanical/options/README.md#camera-bracket).

The USB window of the board stays free. The camera has its own cable. Tie it to the leg of the bracket and lead it along the arm to the PC. The board in the hand has nothing to do with the camera.

## What it sees

With the 62 mm fingers both fingertips are in the picture at 0, 35, 70, 105 and 140 mm opening, and nothing of the hand stands in front of them. On OLGA Rail the front shell hides one thing: the middle of the pads, 20 mm below the tip. The lens sits about 62 to 66 mm in front of the middle of the hand and 63 mm above the flange.

<!-- source: python mechanical/common/olga_camera.py view link link, and view rail rail, run with the CAD of 2026-12-25. Lens at 0, 66.0, 63.1 and 0, 61.9, 63.3 -->

So you can use the picture to find a part before the grip, and to see if the part is between the fingers after it. The camera is flat, so it gives no distance. For that you need a marker of known size, a second view or a depth camera.

## Other cameras that fit

The holder is the only part you change. There is one for USB boards, one for cameras with a tripod thread, one with straps, and a GoPro goes straight onto the slide. The list is on the page [optional parts](../../mechanical/options/README.md#camera-bracket).

**Look at the shortest distance of a depth camera first.** A RealSense D405 measures from about 70 mm and fits. A D435 or an OAK-D needs about 200 mm or more, so it is blind near the fingertips.

<!-- source: mechanical/common/CAMERA.md, table of cameras -->

## Limits

- **300 g is the most on a moving robot.** A Kinect is too heavy and too big. Put it on a fixed stand.
- **It stands out.** The camera reaches about 96 mm from the middle of the hand. In a deep narrow bin it can hit the wall, sooner with OLGA Rail, because its fingers are shorter.
- **A crash breaks the bracket first.** That is on purpose: a printed bracket is cheaper than the hand.
- **It counts as load.** Add its mass in the robot. On a CR3 every gram matters, see [loads on the robot flange](robot_interfaces.md#loads-on-the-robot-flange).
- **There is no picking software with a camera yet.** The simulated robot knows exactly where each part lies. A real camera does not.

<!-- source: mechanical/common/CAMERA.md limits, mechanical/common/OLGA_SHARED.md envelope -->
