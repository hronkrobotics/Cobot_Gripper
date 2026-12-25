# What OLGA Rail and OLGA Link share

Designed, not built, not tested. Every number is calculated, or it comes from a maker page that is named here.
Units: mm, N, g. Flange face of the robot: z = 0, fingertips: +Z, front (camera): +Y, rear (cable): -Y.

| File | What is in it |
|---|---|
| `olga_shared.py` | numbers of the foot, helpers for the body designers, table of the shared parts |
| `olga_shared_parts.py` | our own shared parts |
| `olga_camera.py` | camera bracket, slide, choice of camera heads, view check |
| `olga_shared_steps.py` | writes the simple STEP models of robot cable and cable tie |
| `../shared_demo/` | all shared parts in a dummy body, and `strength.py` with the numbers below |
| `../options/` | all optional parts side by side: longer and soft fingers, camera mount with every head, UR20/UR30 adapter, with print files and drawing |

## Parts

| Part | Count | Material, how made | Up on the printer | Tight sizes | Order number | g each |
|---|---|---|---|---|---|---|
| Robot Plate | 1 | 6061, 8 thick, milled (JLCCNC) | | dowel hole 6 H7, recess 31.6 +0.1, outline +/-0.1 | own drawing | 57 |
| Centring Ring | 1 | PET-CF, printed | flat | outside 31.4 | print | 2.5 |
| Dowel 6 x 12 | 1 | hardened steel | | 6 m6 | McMaster 98380A149 (sold singly) | 2.4 |
| M6 x 10 low head | 4 | steel | | | McMaster 93070A141 | 4.3 |
| Board | 1 | OLGA board with all its parts | | | see `electrical/olga_board` | 27 to 32 |
| USB Flap | 1 | TPU 95A, printed | outside face on the bed | | print | 0.6 |
| Cable Grommet | 1 | TPU 95A, printed | outside face on the bed | bore 5.1 on the 5.3 cable | print | 0.3 |
| Robot cable, M8, 8 wires, dia 5.3 | 1 | bought | | | Same Sky CDM818-08A-01FRA-1M-67 | |
| Cable tie 2.5 x 99 | 2 | nylon | | | DigiKey PLT1M-C0 (Panduit) | 0.3 |
| M4 x 10 countersunk, side screws | 4 | steel, black | | | McMaster 91294A190 | 1.5 |
| Foot Strip | 4 | 5052, 3 thick, laser cut, countersunk for M4, black | | outline 23.8 x 9.4 +/-0.1 | own drawing | 1.6 |
| M2 x 6 thread-forming, only Rail | 4 | stainless | | | McMaster 99461A915 | 0.3 |

**Only with a UR20 or UR30** (`S.ur_adapter()`, the gripper then sits 12 further out, +262 g):

| Part | Count | Material, how made | Tight sizes | Order number | g each |
|---|---|---|---|---|---|
| UR Adapter | 1 | 6061, 12 thick, dia 100 | 6 H7, slot 8.08 +0.05/0, recesses 50.1 and 31.6 | own drawing | 194 |
| Centring Ring 80 | 1 | PET-CF, printed flat | outside 49.9 | print | 6 |
| M8 x 12 low head | 6 | steel | | McMaster 93070A170 | 9 |
| Dowel 8 x 16 | 1 | alloy steel, 8 m6 | | McMaster 91595A552 (pack of 10) | 6 |

**Only with a camera** (`olga_camera_parts`, and `shared(..., camera=True)`): about 87 g with the USB camera.

| Part | Count | Material, how made | Up on the printer | Order number |
|---|---|---|---|---|
| Camera Bracket | 1 | PET-CF, 29 g | +Z, no supports | print |
| Camera Slide | 1 | PET-CF, 7 g | rear face on the bed | print |
| Head: USB camera, 1/4-20 shelf, strap shelf or GoPro adapter | 1 | PET-CF | camera side on the bed | print |
| M4 x 16 countersunk, instead of M4 x 10 | 4 | steel | | McMaster 91294A194 |
| M5 x 16, M5 x 20 | 1 + 1 | steel | | McMaster 91290A232, 91290A242 |
| M5 washer, M5 locknut | 2 + 2 | steel | | DigiKey H769-ND, McMaster 90576A104 |
| USB camera and M2 x 6 | 1 + 4 | | | DFRobot FIT0892, McMaster 99461A915 |

## Why the flange screws are 10 long, not 12

The bearing face in the plate is 3.7 above the robot flange. M6 x 12 would go 8.3 into the robot. M6 x 10 goes 6.3 in, and 5.7 to 6.9 when screw and plate use up their tolerances. So the flange needs 7 mm of thread or more.

| Robot flange | M6 threads | Hole for the 6 mm pin | From |
|---|---|---|---|
| Dobot CR3 | 8 deep | 6 deep | Dobot CR3 manual V1.3, page 11 |
| UR3e, UR5e | 8 deep | 6.2 deep | UR manuals, pages 100 and 98 |
| UR5 of the older CB3 series | **only 6 deep** | 6.2 deep | UR5 CB3 manual, page 26 |
| other arms | measure | measure | |

**On an older UR5 (CB3) grind the four M6 x 10 to 9.0 mm.** Then 4.9 to 5.7 go in. Do not use washers instead, the heads would stand 0.7 out of the plate. A screw that is too long stands on the bottom of its hole before the plate is tight, and [Universal Robots warns](https://www.universal-robots.com/articles/ur/application-installation/end-effector-mounting-on-tool-output-flange/) that it can also cause a short circuit.

On UR20/UR30 the limit is 7. Our M8 x 12 goes 6.6 in, but a long screw can reach 7.15. Measure how far each screw stands out of the disc: 6.8 or less, else file it.

Torque: 5 N m for the M6, 10 N m for the M8. That is less than the robot maker allows, because the threads are short.

## Change the gripper in five steps

1. Put the part down and close the hand. Robot in a safe place, program stopped, tool power **off**. Unplug the robot cable at the robot.
2. Hold the gripper. Take out the four M4 side screws (2.5 mm hex key).
3. Pull the gripper straight off. The robot plate stays on the robot.
4. Put the other gripper over the plate, cable side to the rear. It must sit flat. If it does not, look for dirt on the ledges, do not pull it down with the screws.
5. Put a small drop of low strength thread lock on the four M4 and tighten them crosswise to 1.0 N m. Plug the cable in, tool power on, choose the other gripper and its tool point in the robot program.

Without a torque key: hold the hex key by its long leg with two fingers, stop when it is firm. Never use a power tool here. Check the screws again after one day and after one week.

## Wires of the robot cable

| Color | Signal | On the board |
|---|---|---|
| gray | +24 V | 24V_IN |
| **red** | **GND** | **GND** |
| white | RS-485 A (+) | A_BUS |
| brown | RS-485 B (-) | B_BUS |
| other four | not used | cut them at different lengths and insulate each one |

**Warning: red is ground here, not plus.** If you connect red to 24 V you may destroy the board. Measure before you plug in: tool power on, black probe on red, red probe on gray, the meter must show +24 V. Then switch the tool power off, wait 10 seconds, and plug in.
These colors are for the cable above on the Dobot tool connector. For a UR look up the pins in the UR manual and measure as well.

## For the body designers

- **Side screws: x = +/-40, y = +/-12, z = 5.0.** Each one goes through a Foot Strip: 3 mm aluminum, glued flush into the outside of the foot with epoxy. The hole in the strip is 4.3 and sits 0.1 higher in the body, so the screws pull the body down. The way behind it is 4.8 wide.
- OLGA Link: `out='rear'`, board slides in from the rear, the rear door holds it. Put the parting line at board_y + 25.3 or further back.
- OLGA Rail: `out='down'`, board_y within +/-3.7, four M2 from below.
- Both narrow sides must be flat from z 0.2 to 28 over y +/-24. The Camera Bracket needs a front wall at y 36.0 or less, below z 43.

## Strength

Load case: 100 N at a fingertip 227 above the flange. Run `shared_demo/strength.py hand`, `plate` or `bracket`.

| What | Result (calculated) | Limit | OK? |
|---|---|---|---|
| Push in X, lift on each of two side screws | 156 N | | |
| Push in Y, rear side screws, each | 236 N | | |
| Pull in Z, each side screw | 25 N | | |
| **Plastic round a side screw, with its Foot Strip** | **5 to 8 MPa** across the layers at 211 N on one screw (finite elements) | 8 short | yes, at the limit |
| M4 screw, bending at the thread | 420 MPa at 250 N (finite elements) | 940 yield, class 10.9 | yes |
| M4 thread in the plate, tight and loaded | about 25 MPa shear | about 100 | yes |
| Ledges on the plate | 2.8 MPa | 16 short, 10 held | yes |
| Skirt, side force | 0.3 MPa | 16 | yes |
| Robot Plate | 24 MPa, 52 to 78 at the screw heads (finite elements) | 130 | yes |
| M6 screws | 321 N each, preload about 4200 N | | yes, never opens |

The forces on the side screws in this table are simple sums that share the load between two screws. In the finished OLGA Link one screw can take more, see below.

**The weak point is the foot.** A push from the side at a fingertip pulls on two small screws in the printed wall. Without metal the wall would see about 40 MPa across the layers, and printed PET-CF breaks there at 20 to 25. That is why every side screw goes through a Foot Strip that spreads the force over 23.8 x 9.4 mm.
Normal use: **at most 50 N from the side at a fingertip.** 100 N is an accident that should not break anything. Set the lowest force limit that the robot offers, see [SAFETY.md](../../SAFETY.md#on-the-robot). It can still be more than 50 N. A printed shell starts to bend for good at about <!--=fea.link_yield_side_N-->125<!--/--> N on OLGA Link and <!--=fea.rail_yield_side_N-->150<!--/--> N on OLGA Rail, and 150 N can crack it. Look at the foot and at both shells after every bump. Nothing catches the hand if the foot breaks, so nobody stands under it. Never leave a strip out.

**OLGA Link in numbers:** its two front screws sit in the lower ends of the front shell, that is the thinnest place. The strip, the end 2 mm higher (z 15) and the inside corner round 10 help. Still, 100 N on one finger alone pull with about 300 N on one side screw, and the plastic in the corner of the foot sees about 9 MPa across the layers. Our limit is 8. With 50 N at a fingertip it is about 6 MPa, inside the limit (finite elements, scaled in a straight line from `simulation/fea/olga/results/link.json`). No shared part script was changed for this, Link only calls `side_screws(..., strip=True)` once in each shell and `foot_strips(front=8, rear=1)`.

**Glue of the Foot Strips:** the strip also stands in its pocket like a step in stairs. If the glue lets go, the pocket alone carries, but the plastic then sees 14 to 20 MPa at 211 N. A loose strip must be glued again before the hand goes back to work.

**Screw torque and creep:** 1.0 N m gives 700 to 1100 N in each screw, depending on friction. The strip spreads that to about 5 MPa on the plastic behind it, 10 is allowed for a long time. Plastic still gives way a little in the first days, so tighten once more after one day and after one week. The thread lock keeps the screw from turning out.

**Ten changes:** the screws press on metal and turn in aluminum threads far below their limit, so we expect no damage. This is a judgement, nobody has tried it.

**Cable, 50 N pull:** two ties, each pulled to 40 N, friction 0.35 (a guess): 56 N if only the saddle rubs, 112 N if the ties rub too. That is a thin margin. Pull each cable once by hand with a luggage scale before you close the body.

**Camera Bracket:** 10 N on the camera from any side (100 g at 10 g): margin 2.3 or more (the mesh of the sideways case was still 16 % off, so take it as about 2), the camera moves up to 0.6. At 30 N it is above our limit. In a crash the bracket is meant to go first, it is cheap.

## Camera

The lens sits 62 to 66 in front of the middle and 63 above the flange. Calculated with the picture angle of the FIT0892 and rays against the earlier concept bodies (L4 and R3): both fingertips are in the picture and free at 0, 35, 70, 105 and 140 opening.
The camera stands up to y 96 and z 70, about 161 below the Link fingertips and 99 below the Rail fingertips. In a deep narrow bin it can still touch the wall: turn the gripper, or take the camera off.
The arms of Link stay at y 29 or less, everything of the camera is at y 36.4 or more. The USB window can be used with the bracket on: 1.5 of air under a 7.3 high plug.

## Open points

1. Depth of the 50 recess in the UR20/UR30 flange (we use 5.5).
2. Camera view must be calculated again with the final bodies: `python olga_camera.py view link link` and `view rail rail`.
3. Print one foot first and try: fit on the plate, strips flush, screw torque, ten changes, 50 N on the cable.
