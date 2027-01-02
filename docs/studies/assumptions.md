Study from December 2026. The final design differs, see [decisions](../decisions.md).

# The assumptions that every study used

All drives and bodies were compared with the same numbers, so that the comparison is fair. Everything here is a maker figure, a price seen on a page in December 2026, or a calculation. Nothing was measured on our own parts.
The formulas are in `mechanical/design/drive_study/common.py`. US$1 = C$1.4339.

**What is different in the final hands**

| Here | Final design |
|---|---|
| Fingertip at most 245 mm above the robot, mass at most 1.0 kg | OLGA Link <!--=link.tip_closed_mm-->230.8<!--/--> mm and <!--=link.mass_kg-->1.29<!--/--> kg, OLGA Rail <!--=rail.tip_closed_mm-->168.5<!--/--> mm and <!--=rail.mass_kg-->1.40<!--/--> kg. The mass goal was too hard for a printed body with this motor |
| An electronics box behind the hand may add 30 mm | everything is in one body, <!--=link.depth_mm-->72<!--/--> mm deep |
| 1 to 1.5 N m from the motor all the time | <!--=link.torque_always_Nm-->1.25<!--/--> N m (Link) and <!--=rail.torque_always_Nm-->1.05<!--/--> N m (Rail). The limit is the plastic round the warm motor, not the motor |
| Rack and gear: play 0.04 to 0.18 mm | the closing springs hide most of it, see [decisions](../decisions.md#2-springs-hide-the-play) |
| Limits for printed PET-CF in section 7 | still used in every strength calculation of both hands |
| Prices | the current ones are in [bom/README.md](../../bom/README.md) |

## 1. The job
A gripper with two parallel fingers for the Dobot CR3 and UR arms (ISO 9409-1-50-4-M6 flange), 140 mm opening, 24 V from the robot tool port.
It is an open design for a small budget: printed housing (PET-CF, ASA-GF on 220 x 220 x 220 printers), bought standard parts, and US$20 to 150 of machined parts (JLCCNC).
Good quality and little play come first, and cheap parts wherever cheap is good enough.

| Target | Must | Nice |
|---|---|---|
| Opening | 140 mm | |
| Force held for ever, per finger | 70 N | 125 N |
| Smallest controlled force | 10 N | 2 N |
| Free play at one fingertip | 0.3 mm | 0.1 mm |
| Speed per finger | 50 mm/s | 125 mm/s |
| Mass with fingers | 1.0 kg | 0.8 kg |
| Flange to fingertip | 245 mm | 200 mm |
| Body width closed / depth | 220 / 75 mm (electronics box may add up to 30 mm behind) | 150 / 65 mm |
| After sudden power loss | keep a 1 kg part (about 25 N per finger at friction 0.4) | full force |
Benchmarks: a ready-made two-finger gripper of 140 mm has 10 to 125 N, 1025 g, closed height 232.8. Another one of 160 mm states 0.1 to 0.3 mm reversing play. Our first design, a stepper with a screw: 1.4 mm play with pivots clamped, about 36 N, seat 196.7 mm high.

## 2. What stays the same in every concept (leave it out of cost, include it in mass)
XIAO ESP32-S3 board, RS485, 24 to 5 V converter, PCB, robot cable, camera, robot flange screws, finger screws: about US$140. Not part of the two costs in section 9.
Common mass to add: 245 g = two hard fingers 90, electronics box with board and cable end 130, flange screws and dowel 25.
Finger interface: seat plane facing +Z, M5 screw along Z 13.86 mm behind the pad plane, 6 x 2 mm cross key at 30 mm, finger foot up to 36 (X) x 27 (Y) mm, finger 62 mm tall. The pads meet at X = 0. The finger seat must be metal or a printed part on metal.
Robot side: adapter plate about 8 to 10 mm thick with four M6 low-head screws on a 50 mm circle at 45 degrees (heads need the space above them until the plate is on the robot).

## 3. Two kinds of builder
The cost was counted two times: for a builder who has the motor, some NEMA 17 steppers (assumed: 40 mm long, 0.4 N m holding, 1.5 A, 5 mm shaft), a XIAO ESP32-S3, a printer and filament, and for a builder who starts from nothing. The second one also buys: AK45-10 US$155.90, NEMA 17 US$9.18, stepper driver US$4.17, magnetic encoder US$3.20.
AK45-10 instead of a stepper: drop driver and encoder, add a CAN transceiver SN65HVD230DR US$4.24. Setup tool RUBIK LINK US$21.90 is needed once to set limits (counted for both builders).

## 4. Motors
**AK45-10** (maker page): 24 V, 2.5 N m rated at 120 rpm, 7 N m peak, no-load 150 rpm, play 18 arcmin, back-drive 0.1 N m, 262 g, dia 53 x 45.2 (44.2 to the ring, boss dia 37 turns). Output: 3 x M2.5 x 6 deep on dia 27. Front housing 3 x M2.5 on 47.5, rear 4 x M2.5 on 47. Plug in the side wall near the rear (leave 20 mm for plug and cable). Absolute angle inside one output turn: a pinion needs r of 11.14 mm or more for 70 mm per jaw inside one turn (r 12 = 334 degrees).
At the 0.6 A port limit it can hold 2.43 N m for ever, hot copper and driver loss included (calculated). Design normal grip for 1 to 1.5 N m. 2.5 N m makes 13 W of heat: it needs a metal path to the robot flange. 7 N m needs 4.5 A: not from the tool port.
**NEMA 17**: 0.25 N m usable to 600 rpm at about 1.2 A with a cheap driver (use this), 0.35 N m with a good closed-loop driver. Slow above 600 rpm. Rotor 68 g cm2. Holding heat 6 W if it must stay on. Standing still it can hold about 0.35 N m. Detent about 0.015 N m. Shaft bearings must not carry grip force along the axis (10 N limit on one maker sheet).
**NEMA 17 with planetary gearbox**: MG5 (5:1, 30 to 50 arcmin, US$23.42), MG10 (10:1, 30 to 50 arcmin assumed, US$24.10), efficiency 0.85 assumed, gearbox friction about 0.05 to 0.15 N m at the output, 39 to 48 mm motor + 40 mm gearbox, about 480 to 550 g.
Port limits: 0.6 A average (lowest of the UR family), 2 A for 1 s. CR3 not published: stay under 1 A. Robot emergency stop cuts the tool power.

## 5. Free play of the parts, full movement side to side (low, typical, high). Use these unless you have a better source
| Part | mm | Note |
|---|---|---|
| Rail block MGN, asked for Z1 / Z0 / unmarked | 0, 0.001, 0.003 / 0, 0.002, 0.004 / 0.003, 0.008, 0.015 | total clearance; unmarked cheap rail is the normal case unless you pay for a class |
| Rack and pinion module 1 steel, centre distance fixed by the plate | 0.04, 0.10, 0.18 | |
| Same, rack or pinion moved in at assembly to the tightest spot | 0.02, 0.04, 0.08 | what is left is run-out and tooth error |
| AK45-10 gearbox | 10, 14, 18 arcmin at the output | x radius: 0.049 typical at r 12 |
| NEMA 17 MG gearbox | 15, 30, 50 arcmin | |
| Worm and wheel, stock centre distance / adjusted | 0.08, 0.13, 0.19 / 0.03, 0.06, 0.10 | at the wheel pitch line |
| Tr8 plain brass nut / two nuts locked against each other / spring nut | 0.05, 0.12, 0.25 / 0, 0.02, 0.06 / like two nuts up to 5 N, then like a plain nut | wear brings play back; the spring opens above 4 to 8 N |
| Small ball nut (seller says C7) | 0, 0.02, 0.07 | preload class not confirmed by sellers |
| Screw fixed end: angular contact pair preloaded / two 608 clamped by a nut / unknown cheap FK unit | 0, 0, 0.005 / 0, 0.005, 0.015 / 0.01, 0.03, 0.06 | axial |
| Pivot with two ball bearings, inner rings clamped | 0.002, 0.007, 0.013 | radial |
| Pivot bolt not clamped solid | add 0.02, 0.10, 0.25 | do not design this |
| Belt GT3 3M with preload | 0, 0.02, 0.05 | plus stretch |
| Key, set screw or D-shaft joints that can rock | 0.01, 0.03, 0.08 at their radius | avoid: use clamping or bolted, doweled hubs |

Gain to the fingertip: anything along the travel at a jaw on rails counts x 1. Rail block clearance: `pitch_gain(h, span)` = 2 h / span. Linkage: `link_gain(theta, r_drive)` and `link_pivot_gain(theta)`.
`wobble([...])` adds them up and gives the 5, 50 and 95 % points.

## 6. Traps
1. A finger force F along the travel makes the moment **F x (tip height above the drive line)** on the guide, wherever the rail sits, because the rail cannot push along its own axis. Keep the rack, belt or screw close to the finger seat. H = 85 mm in `common.py`: use your real lever.
2. Only spacing **along the travel** resists that moment. Two rails stacked along the finger direction do not form a couple. Use `block_tip(F, name, n, s, h)`.
3. The drive line is often off-centre in Y. Then F x offset is a second moment on the guide (roll and yaw): check it.
4. A plate bends far less on edge (6 mm wide, 40 mm deep along the finger: 0.03 mm at 100 N) than flat (8 mm flat: 0.3 to 0.4 mm at 100 N, 140 mm open). `frame_tip` gives it.
5. A spring that pulls the jaws CLOSED keeps grip when power fails and also holds the drive play to one side in free motion; the motor crosses the play when its own push passes zero, but the pad is still pressed by the spring then. A spring that pushes OPEN keeps the teeth on the gripping side but lets go on power loss. Constant-force springs seen: 18 N 25,000 cycles, 31 and 41 N only 3,000 cycles. Coil springs at low stress last longer: size one if you need it.
6. A left/right screw gives every jaw the thrust of only half the torque. A 2 mm lead direct to the jaw is slow (20 mm/s at 600 rpm) and heavy (34 kg moving mass).
7. Rails that share one line need a body as long as 140 mm + two carriages. Offset rails let the carriages pass each other and give about 150 mm.
8. JLCCNC promises +/-0.02 mm at best, not H7. Bearing seats: bond, or clamp, or ream here.
9. Block ends must stay on the rail over the full stroke.
10. Lead screw and worm friction changes +/-22 %, so motor current is a poor force signal there; once stopped it says nothing.

## 7. Stiffness and strength
Rail data and `block_tip` in `common.py`. Include: guide, frame bending, drive (belt, screw, bearings, links). Leave out the bending of the finger itself (same for all). Printed PET-CF: E 3500 MPa in plane, 2000 across layers, half of that for long holds; allowable 16 / 8 MPa short, 10 / 5 MPa held. 6061: E 69000, allow 130 MPa. S45C hardened module 1, 10 mm wide, 24 teeth: more than 200 N per rack for long life; plain steel only 43 N by KHK's long-life rule.
Bearing limits: 625 C0 670 N (use 380 N), 608 axial 342 N, MGN blocks: keep at least 3x under the static moment.

## 8. Machining cost guess per piece, US$, before shipping and tax (low / likely / high). No quote was made
| Part | 1 piece | 2 pieces, each | JLCCNC monthly offer, loose tolerance |
|---|---|---|---|
| Plate about 60 x 40 x 10, holes and threads | 8 / 20 / 45 | 6 / 15 / 35 | 2 to 7 |
| Block with two bearing bores | 20 / 45 / 100 | 15 / 36 / 80 | shape only |
| 84 mm link with two bearing pockets | 15 / 35 / 75 | 12 / 28 / 60 | shape only |
| Rail base plate about 150 to 180 x 60 x 8 | 15 / 35 / 80 | 12 / 28 / 65 | 2 to 7 |
| Steel hub about dia 36 x 10 | 10 / 32 / 70 | 8 / 22 / 50 | no |
| Crank arm | 12 / 30 / 70 | 10 / 24 / 55 | 2 to 7 |
The comparison used "likely" at the normal price. Machined aluminum only where it earns its place, and no teeth cut to order.

## 9. The twelve numbers of the comparison, defined once for all
| Key | Meaning |
|---|---|
| play_free | mm, 95 % value of the free movement of ONE fingertip along the travel when it is pushed both ways with 10 N and the motor holds. A spring only removes play if it beats those 10 N |
| play_run | mm, 50 % value with only 2 N pushing, springs helping (normal motion) |
| flex | mm, springy movement of one fingertip at 50 N grip, motor holding, worst opening, without the finger's own bending |
| force | N per finger held for ever inside 0.6 A, worst opening, friction included (motor may be off if self-locking) |
| force_floor | N, smallest pad force it can set with its own sensors: about 1.5 x the friction force between motor and pad, plus detent. AK45-10: 0.1 N m / (2 r) per jaw plus 1 to 2 N of rail drag. Screws and worms without a load cell: 10 to 25 N. If you add a load cell, price it and use about 2 N |
| stroke_s | s for the full 140 mm with speed-up and slow-down (`move_time`), inside 2 A for 1 s |
| hold_off | N per finger left after power is cut, worst opening, on a hard part |
| cost with motor | US$ for a builder who has the motor: drive, guide, machined parts, hardware, drive electronics. No common parts, shipping or tax |
| cost from nothing | US$ for the same parts, motor and driver included |
| mass | g, whole gripper with the 245 g of common parts |
| height | mm from robot flange to finger seat, closed |
| width | mm, widest point at any opening |
