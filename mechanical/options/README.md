# Optional parts

Nothing here is needed for a first hand. All parts fit OLGA Link and OLGA Rail. OLGA Iris takes only the [adapter for UR20 and UR30](#adapter-for-ur20-and-ur30): its fingers are different, and its wide body stands where the camera bracket goes.

> **Status: CAD and design complete, initial prototyping underway.** Print times come from the slicer, strengths and views are calculated, prices are from December 2026.

![Optional parts laid out: long and soft fingers, the camera bracket with its heads, and the round adapter for UR20 and UR30](../../docs/img/build_options.jpg)

| Option | Take it when | Extra cost, cheapest way |
|---|---|---|
| [Hard Finger 80](#other-fingers) | the part lies deeper than the 62 mm finger reaches | filament |
| [Soft Finger 62](#other-fingers) | the part breaks or scratches easily, or its shape changes | filament |
| [Camera bracket](#camera-bracket) | the robot must see the part | C$<!--=option.camera_cad-->39<!--/--> with the USB camera |
| [Adapter for UR20 and UR30](#adapter-for-ur20-and-ur30) | your robot has the bigger flange | C$<!--=option.ur20_ur30_adapter_cad-->95<!--/--> |

**More:** [Fingers](../../docs/how_it_works/fingers.md) · [Camera](../../docs/how_it_works/camera.md) · [How to print](../PRINT.md) · [How to order metal](../ORDER_METAL.md)

## Print times

<!-- table options printed_parts -->
| Part | Pieces | Material | Nozzle | Time each | Grams each | Plate |
|---|---|---|---|---|---|---|
| [Hard Finger 80](print/stl/Hard_Finger_80.stl) | 2 | PET-CF | 0.4 | 2 h 50 | 52 | 1 |
| [Strap Shelf](print/stl/Strap_Shelf.stl) | 1 | PET-CF | 0.4 | 2 h 14 | 38 | 2 |
| [Camera Bracket](print/stl/Camera_Bracket.stl) | 1 | PET-CF | 0.4 | 1 h 54 | 30 | 3 |
| [Finger Shell](print/stl/Finger_Shell.stl) | 2 | PET-CF | 0.4 | 57 min | 16 | 4 |
| [Tripod Shelf](print/stl/Tripod_Shelf.stl) | 1 | PET-CF | 0.4 | 42 min | 9.5 | 4 |
| [Camera Slide](print/stl/Camera_Slide.stl) | 1 | PET-CF | 0.4 | 34 min | 7.5 | 4 |
| [USB Camera Holder](print/stl/USB_Camera_Holder.stl) | 1 | PET-CF | 0.4 | 38 min | 6.6 | 2 |
| [Centring Ring 80](print/stl/Centring_Ring_80.stl) | 1 | PET-CF | 0.4 | 19 min | 6.1 | 3 |
| [Prong Adapter](print/stl/Prong_Adapter.stl) | 1 | PET-CF | 0.4 | 44 min | 4.8 | 3 |
| [TPU Pad 80](print/stl/TPU_Pad_80.stl) | 2 | TPU 95A | 0.4 | 43 min | 5.0 | 6 |
| [Soft Finger 62](print/stl/Soft_Finger_62.stl) | 2 | PEBA 90A | 0.4 | 2 h 03 | 12 | 5 |

All plates one after the other: 19 h 02, 271 g. [All plates](print/PLATES.md).

<!-- /table -->

Print only what you need. Open the plate in the slicer and delete the other parts.

## Other fingers

All fingers sit in the same groove and hold with one M5 x 16 screw and a washer, 0.55 N m and not more. Change them only with the tool power off.

| Finger | Plastic | Grip force it can take | Good for | Not for |
|---|---|---|---|---|
| Hard Finger 62 with TPU Pad 62 | PET-CF | 100 N for a short time, 80 N for long | the standard, comes with OLGA Link and OLGA Rail | |
| Hard Finger 80 with TPU Pad 80 | PET-CF | the same | deep boxes | heavy side loads: the longer lever loads the foot more |
| Soft Finger 62 in its Finger Shell | PEBA 90A, foot of PET-CF | 30 N, at most 40 N | soft, round or fragile parts, best up to 40 mm wide, 60 mm at most | bars over 60 mm, flat plates, heavy parts |

The Soft Finger bends around the part, like the fin of a fish. Its lower half sits in a hard foot, the Finger Shell, so print two of each. PEBA from another maker can behave differently. Start with 20 N.

Always change both fingers. A longer finger moves the tool point of the robot, so enter the new one.

<!-- source: mechanical/common/FINGERS.md. 40 N and 60 mm: dev/tests/protocols/6_slip_and_bin.md, T15 -->

## Camera bracket

The bracket is a U around the front of the foot. The four side screws of the foot hold it, so you need no new holes. It weighs about 87 g with the USB camera and all screws.

![Camera bracket seen from the hand: a U with two legs for the side screws, a slot for the height, and a small USB camera on top](../../docs/img/build_camera.jpg)

**Choose a head for your camera:**

| Head | For | Holds it with |
|---|---|---|
| USB Camera Holder | DFRobot FIT0892 and other USB boards of 38 x 38 or 32 x 32 mm, holes 28 x 28 mm apart | four M2 x 6 |
| Tripod Shelf | cameras with a tripod thread, for example a RealSense D405 or a webcam. An OAK-D does not fit, the shelf covers its USB plug | one 1/4-20 x 3/8 in screw, 3/16 in hex key |
| Strap Shelf | cameras without a thread | two hook-and-loop straps |
| Prong Adapter | GoPro accessories with three prongs | one M5 screw |
| no head | a GoPro goes straight onto the slide | one M5 screw |

**Screws, besides the head:**

| Part | Pieces | For |
|---|---|---|
| M4 x 16 countersunk | 4 | side screws of the foot, **instead of** the M4 x 10 |
| M5 x 16 cap screw | 1 | height |
| M5 x 20 cap screw | 1 | tilt |
| M5 washer | 2 | height screw only. With a washer on the tilt screw its lock nut does not lock |
| M5 lock nut | 2 | one on each screw |

**Put it on**

1. Tool power off. Take out the four side screws of the foot, one after the other.
2. Push the bracket over the front of the foot and screw it on with the four M4 x 16. Use the torque of the step "Gripper onto the robot plate" and a small drop of Loctite 222.
3. Set height and tilt with the table below. 0 degrees looks along the fingers, more tilts the view toward the fingertips.
4. Tie the camera cable to the leg of the bracket with two cable ties. This cable goes to a computer, so it **needs a loop** at the last joint. The robot cable needs none, because its plug turns with the hand.
5. Enter the new mass into the robot.

| Hand and finger | Height of the tilt axis | Tilt |
|---|---|---|
| Link, 62 mm | 24 mm | 24 degrees |
| Link, 80 mm | 24 mm | 22 degrees |
| Rail, 62 mm | 24 mm | 30 degrees |
| Rail, 80 mm | 24 mm | 28 degrees |

**Know before you buy**

- The view is calculated for the FIT0892. Look at the picture on a screen before you teach anything.
- Check the focus and the four holes of your camera before you print the holder: [how](../../docs/how_it_works/camera.md#why-this-camera).
- What it sees, its limits, and which depth cameras fit: [camera](../../docs/how_it_works/camera.md).

<!-- source: mechanical/common/olga_camera.py, AIM and table of the heads. mechanical/common/OLGA_SHARED.md, Camera. -->

## Adapter for UR20 and UR30

These robots have a flange with six M8 holes. The hand needs four M6 on a circle of 50 mm. The adapter is an aluminum disc of 100 mm, 12 mm thick, between the two.

![The adapter disc for UR20 and UR30 with six M8 screws](../../docs/img/system_ur_adapter.jpg)

| Part | Pieces | Remark |
|---|---|---|
| UR Adapter | 1 | made to order, see the table |
| Centring Ring 80 | 1 | printed |
| M8 x 12, low head | 6 | 10 N m, crosswise. They go 6.4 mm into the flange |
| Dowel pin 8 x 16 | 1 | stops the hand from turning |

<!-- table options metal_parts -->
| Part | Upload | Quantity | Material | Finish | When to order |
|---|---|---|---|---|---|
| UR Adapter | [STEP](drawings/ur_adapter.step), [PDF](drawings/ur_adapter.pdf), [DXF](drawings/ur_adapter.dxf) | 1 | Aluminum 6061-T6 | As machined, no coating | after the test coupon |

<!-- /table -->

**Put it on**

1. Tool power off. Press the printed ring and the 8 mm pin into the flange of the robot.
2. Lay the disc on and screw it down. All six heads must sit below its front face.
3. Go on with the robot plate, as on every other robot. Its four M6 now go into the disc.
4. Enter the new values into the robot: the hand sits 12 mm farther out and is 262 g heavier.

Use only the low screws from the list. A normal M8 head stands out and the robot plate rocks on it.

<!-- source: mechanical/common/OLGA_SHARED.md and olga_shared.py, ur_adapter -->

## Change something

The parts are drawn by `mechanical/common/olga_camera.py`, `fingers.py` and `olga_shared_parts.py`. After a change follow [the order of the tools page](../../dev/tools/README.md#the-order), with `options` in place of `link`.
