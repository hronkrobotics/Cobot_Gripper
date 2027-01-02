# OLGA Link

The arm gripper of the OLGA family (Open Low-cost Gripper for Arms). Two parallel arms on each side, one motor, one cam. It picks parts from bins on small robot arms.

**CAD and design complete, initial prototyping underway.** Every number here is calculated, or it comes from a maker page. When you build one, tell us what did not fit.

![OLGA Link, the arm gripper with its printed body, half open](../../docs/img/link_hero.jpg)

| | |
|---|---|
| ![The cam and the levers, cut open](../../docs/img/link_drive_cut.jpg) | ![The closing springs, cut open](../../docs/img/link_springs_cut.jpg) |

Words used here: the **front** is the side with the word OLGA, the **rear** the one with LINK and the cable. **Right** is the side of the USB window, whichever way you look.

## How it works

- **Cam.** A flat metal disc sits straight on the motor. It has two spiral grooves, one for each side. A small ball bearing on each inner arm runs in a groove. When the disc turns 262 degrees, both arms open to 140 mm, always by the same amount.
- **Arms.** Each finger hangs on two parallel arms, so it stays upright all the way. It moves on an arc: the fingertip drops 20 mm between closed and 140 mm. The robot program must follow this.
- **Springs.** One spring between the two arms of each side closes the hand. When the power is lost, it still holds with about 25 N when it is almost closed and with more on wide parts.
- **Careful: without power an open hand closes by itself.** It takes 0.1 to 0.3 s, with 240 mm/s per finger in the usual case and up to 1000 mm/s if the motor wires are cut (calculated). The board is meant to brake this to about 50 to 80 mm/s (simulated with the board, not tested). Keep your fingers out.
- **Parking.** The last 5 degrees of the cam are round. There the hand stays open without power and without heat. Parking rests the motor, it does not protect your fingers. Before you reach in, put a block between the knuckles, 5 mm smaller than the opening. Then switch the power off. Then reach in.
- **Body.** Two printed shells carry everything. They meet in one plane. The front is plain, no screws. All arms turn in ball bearings that sit in both shells.
- **Foot.** A metal plate stays on the robot. The gripper goes over it and is held by four screws from the two narrow sides. Round each of them a small aluminum strip is glued into the shell, so the screw pulls on metal. OLGA Rail and OLGA Iris fit on the same plate and use the same board, motor and cable.

## Rules for the robot program

1. **First touch with 30 N or less per finger** (that is what our programs do by default). More only when the part stands free between both fingers.
2. **Set the collision limit of the robot to the lowest force that it offers.** The body is made for 50 N from the side at a fingertip. By the strength runs a printed shell starts to yield at about 125 N, and 150 N can crack it.
3. **Wait parked at 140 mm, or at 60 mm or less.** In between the motor holds against the springs and gets too warm in the long run.
4. **Slow near the ends.** Less than 5 mm open, and in the last 5 degrees before each end of the groove: 30 rpm at most, 1.9 N m at the closed end, 0.5 N m at the open end, 10 rpm while it looks for its zero. Then a mistake only squeezes the rubber strips (5.9 N m at the gear, it may see 7). At 150 rpm it would be 32 N m. The numbers stand in `motion.json` under `near_the_stops`.
5. The hand grips with the motor up to 134 mm. Wider than that only the springs grip.

## Key numbers

| | OLGA Link |
|---|---|
| Opening | 0 to 140 mm |
| Grip, short (up to 5 minutes) | <!--=link.grip_short_low_N-->83<!--/--> to <!--=link.grip_short_high_N-->99<!--/--> N at each pad, for parts up to 134 mm wide. This counts friction against us. When friction helps it is more, but never above 100 N, the torque limit takes care of that. Wider than 134 mm only the springs grip |
| Grip for hours | <!--=link.hours_0_N-->60<!--/--> N closed, <!--=link.hours_70_N-->50<!--/--> N at 70 mm, <!--=link.hours_100_N-->45<!--/--> N at 100 mm, <!--=link.hours_wide_N-->35<!--/--> N at 134 mm. The plastic round the glued pins sets this limit, see the strength below. The motor could hold 65 to 70 N. The board warns after 30 minutes above it (`grip.long_N` in `motion.json`). On parts wider than about 100 mm the springs alone press harder than that, 43 to 49 N. With the power on the motor holds them back, so do not leave a wide part in the hand for many hours with the power off |
| Grip without power | 25 N closed, 37 N at 80 mm, 45 N at 134 mm, friction counted |
| Mass with fingers, board, plug and cable | <!--=link.mass_kg-->1.29<!--/--> kg (the first goal was 1.25) |
| Width closed, open | 119 mm, 219 mm |
| Depth | 72 mm |
| Robot flange to fingertip, closed, at 140 mm | 230.8 mm, 211.1 mm |
| Time to open or close | 0.3 s at best, plan 0.8 s |
| Motor torque all the time | 1.25 N m in a room of 25 °C, limited by 60 °C at the plastic. The heat paths are assumed. The model of OLGA Rail, same motor, gives only 1.05 N m. Watch the temperature the motor reports |
| Play of a fingertip | about 0.05 mm while the springs press. When the grip passes the spring force (29 N closed, 48 N wide open), the finger moves once by up to 0.6 mm |
| Parts | 138 in all: 27 printed (19 kinds), 9 metal parts made for you (5 kinds), 102 bought (27 kinds) |

All numbers of the drive, and how they were found: `calc.py`, `motion.json`.

## Strength of the body

The whole hand on the final parts, finite elements ([all tables](../../dev/simulation/fea/olga/results/link.md)). PET-CF may see 16 MPa along and 8 MPa across the layers for a short time, 10 and 5 for a long time. It begins to bend for good at about 40 MPa along and 20 across. The stress is read 2 mm away from sharp edges, because right at an edge the method has no true value.

| Load | Weakest place | Highest stress | Our limit | |
|---|---|---|---|---|
| Springs alone, all the time | outer arm, plastic round its glued pins | 4.5 MPa across | 5 | ok |
| 100 N grip on both pads | the same place | 7.2 MPa across | 8 | ok |
| **70 N grip for hours** | the same place | 5.9 MPa across | 5 | **18 % above our limit.** Inside it: <!--=fea.link_grip_held_max_0_N-->60<!--/--> N closed, <!--=fea.link_grip_held_max_70_N-->50<!--/--> N at 70 mm, <!--=fea.link_grip_held_max_100_N-->45<!--/--> N at 100 mm, <!--=fea.link_grip_held_max_134_N-->35<!--/--> N at 134 mm |
| 70 N grip for hours | next weakest place, inner arm | 9.2 MPa along | 10 | ok |
| 50 N sideways on one fingertip, every opening | inner arm | 1.25 times reserve | | ok, up to about 75 N |
| 100 N on one finger alone | outer arm, plastic round its glued pins | 7.2 MPa across | 8 | ok |
| 100 N on one finger alone, motor plate held only by its three brass inserts | back shell round an insert | 17.9 MPa along | 16 | **above our limit**, about 85 N stay inside |
| 100 N sideways, an accident, against bending for good | front shell | 1.95 times reserve | | ok, but only 1.28 when read 1 mm from the edge |

**Why the glued pins stay a weak place.** There is no room for a longer or thicker pin. If the glue lets go at one side, the pin only presses and the stress falls to 4.2 MPa, so a small crack should stop. That is why the force limit of the firmware stays as it is, and you look at these eight holes after the first long grips.

**The finger is clamped between metal.** Its M5 screw goes into a steel flange nut that sits in a slot of the knuckle, not into a melted-in insert. At 0.55 N m the knuckle stays inside our limit for years.

**One small screw is a little too tight for years.** The M3 x 50 pull about 330 N on their inserts at 0.2 N m (250 allowed). We keep it: plastic gives way a little, so the pull falls by itself, and with less torque a push from the side could open the joint.

**A robot can push harder than the shells like.** The picture in the UR e-Series handbook shows a tool force limit of 150 N, and that can already crack a shell. That is why rules 1 and 2 above matter. The torque limit in the firmware protects the metal and the ball bearings, not the plastic: with full torque on one finger alone its tip gets 180 to 280 N. `motion.json` holds the torque that puts 100 N on one finger (`torque_100N_on_one_finger`).

**The foot.** Its four side screws were the weak place. Now a glued aluminum strip spreads the force of each one, and the lower end of the front shell is higher, thicker and rounder. With 100 N on one finger alone the front shell sees 7.0 MPa across the layers there (limit 8). Look at the glue and at the corner after every bump.

**Do not press a part against one finger for a long time.** Let the robot center the part, so that both fingers carry the same.

**Give.** At 50 N grip a fingertip gives about 2.2 mm, measured at the very tip with all parts together (run of the whole hand, [strength table](../../dev/simulation/fea/olga/results/link.md)). About two thirds of that are the bearings that tilt a little in the plastic, and for this we only have an estimate. In the middle of the pad, without that tilt, it is 0.65 to 0.67 mm (`calc.py`), and this number is in `motion.json`. The front edge of a pad gives up to 0.22 mm more than its rear edge. Sideways 50 N move the fingertip by about 1.7 mm. The play of the bearings comes on top. **Easy test on the real hand:** push 50 N on one tip and measure.

The lip along the parting line and the rear door are not in the calculation. They make the real body a little stiffer.

## Print these tools first

Folder `bench/`, scripts in `tools.py`. They are printed once and do not belong to the hand.

| Tool | g | What it is for |
|---|---|---|
| Arm Jig | 10 | holds both arms of one side while the glue sets, so that they get the same length. Two 5 mm rods are part of it |
| Pin Gauge | 6 | steps for the pins: 5.85, 4.6 and 0.3 mm |
| Spring Block | 47 | wedge with a handle, 79 mm wide, holds the hand 78 mm open while the springs are turned |
| Hold Block | 11 | 54 mm wide, holds the hand 50 mm open while the springs are locked |
| Cam Trial | 35, with its supports 42 | the cam in plastic, see below |

Together 86 g of PET-CF and 5 h 40 of printing. Plates: `bench/print/plates/`.

## All parts

![Every part with its name, pulled apart](../../docs/img/link_parts.jpg)

## Parts to print

PET-CF with a 0.4 nozzle, 0.2 layers, 5 walls. Dry the filament. The table in `table.py` says which side is up, `python cadkit/printing.py link` makes the plates. By our print check no part needs supports. "LOOK" in its list marks thin places, look at them in the slicer.

**Time and filament, from the slicer:** 31 h 28 of printing, 495 g of PET-CF and 11 g of TPU, about US$23 (`print/PLATES.md`).

| Part | Count | Material | What it does | g each | Step |
|---|---|---|---|---|---|
| Back Shell | 1 | PET-CF | holds rear pivots, motor, board, cable | 88 | 1 |
| Cable Grommet | 1 | TPU 95A | soft seal round the cable | 0.3 | 2 |
| Inner Arm Left | 1 | PET-CF | driven arm, mirror image | 42 | 4 |
| Inner Arm Right | 1 | PET-CF | driven arm | 42 | 4 |
| Outer Arm Left | 1 | PET-CF | mirror image | 42 | 4 |
| Outer Arm Right | 1 | PET-CF | keeps the finger upright | 42 | 4 |
| Knuckle Seat | 2 | PET-CF | holds the finger | 16 | 5 |
| Pin Cap | 4 | TPU 95A | closes the hole behind a tip pin | 0.1 | 5 |
| Spring Post | 2 | PET-CF | guides the spring, locks it | 6 | 12 |
| Spring Tube | 2 | PET-CF | guides the spring, locks it | 6 | 12 |
| Lever Cover Left | 1 | PET-CF | mirror image | 2 | 7 |
| Lever Cover Right | 1 | PET-CF | hides the lever plate | 2 | 7 |
| Front Shell | 1 | PET-CF | holds the front pivots and the front pair of side screws | 78 | 8 |
| Rim Guard | 1 | TPU 95A | keeps chips off the cam | 2 | 6 |
| Rear Door | 1 | PET-CF | way out for board and motor | 20 | 11 |
| USB Flap | 1 | TPU 95A | closes the USB window | 0.6 | 11 |
| Hard Finger 62 | 2 | PET-CF | finger | 37 | 9 |
| TPU Pad 62 | 2 | TPU 95A | grip face | 4 | 9 |
| Centring Ring | 1 | PET-CF | centers the plate on the robot | 2 | 14 |

**Before the big parts:**

1. Print the coupon (`../print_coupon/README.md`). Try a bearing, a pin and an insert. Holes of the arms lie on their side: a correction in the slicer does not help there, use the 8 mm drill or a file.
2. Print the Rear Door alone, first of all big parts (74 minutes, its file is in `print/3mf/`). Let it cool and measure it: 70.5 wide, 88.4 high. If it is off by more than 0.15 mm, set the shrinkage of the filament in the slicer and print it again. Then both shells fit each other.
3. Glue nothing before the dry fit works.

## Metal parts

Drawings and STEP files: `python cadkit/drawing.py link` writes `drawings/`. Read `drawings/warnings.txt` before you order.

| Part | Count | Material | Finish | What it does | g each | Step |
|---|---|---|---|---|---|---|
| Foot Strip | 4 | Aluminum 5052-H32 or 6061-T6, sheet 3 mm | Anodized black, or as cut | carries a side screw in the foot, same for OLGA Rail | 2 | 1, 8 |
| Motor Plate | 1 | Aluminum 5052-H32 or 6061-T6, sheet 3 mm | As cut, edges broken | holds the motor, spreads its heat | 16 | 3 |
| Lever Plate Right, Lever Plate Left | 1 each | Aluminum 7075-T6 | Bead blasted, anodized black | carry roller and front pivot pin. A mirror pair with finished countersinks | 11 each | 4 |
| Cam Disc | 1 | Aluminum 7075-T6 | Hard anodized black, layer 0.05 (0.025 per side grows outward) | opens and closes both arms | 72 | 6 |
| Robot Plate | 1 | Aluminum 6061-T6 | As machined, no coating | stays on the robot, same for OLGA Rail | 57 | 14 |

- **Measure the motor first.** The spigot of the cam is 14.9 mm and goes into the ring of the motor. The three threads in its front ring are only 5 mm deep.
- **The cam grooves are ordered 13.10 +0.05/0 before anodizing.** The hard layer grows about 0.025 mm on each wall, so they end at 13.04 to 13.11. A 13.00 bearing must roll through without jamming.
- Ask for the price of the cam before you print the shells. It costs most of all metal parts.
- The motor plate of OLGA Rail looks alike but is another part.

## Parts to buy

| Part | Count | Order number | Step |
|---|---|---|---|
| Bearing 688-2RS, 8 x 16 x 5, sealed | 8 | AliExpress 1005008537901204, option 688-2RS, pack of 10 (8 are used) | 1, 8 |
| Melt-in insert M3 | 7 | McMaster 94459A130 | 1, 8, 11 |
| Cable tie 2.5 x 99 | 3 | DigiKey PLT1M-C0 (Panduit, 2.5 x 99) | 2, 3 |
| Robot cable, M8 plug, 8 wires | 1 | Same Sky CDM818-08A-01FRA-1M-67 | 2 |
| Motor AK45-10 V3.0 KV75 | 1 | CubeMars AK45-10 | 3 |
| Screw M2.5 x 8, countersunk | 6 | McMaster 91294A035, black | 3, 6 |
| Screw M3 x 8, countersunk | 5 | McMaster 91294A128 | 3, 11 |
| Motor plug with wires | 1 | the motor cable from the motor box (XT30 2+2 plug), or LCSC C19268028, XT30(2+2)-F.G.B, with 4 wires of your own. Shrink sleeves 5 mm long | 3 |
| Bearing 695-2RS, 5 x 13 x 4, sealed, in the arms | 8 | AliExpress 1005008537901204, option 695-2RS, pack of 10 (8 are used, in the arms) | 4 |
| Dowel pin 5 x 10, hardened | 2 | JLCMC BACA-M1G1-D5-L10, shaft 5 g6, hardened | 4 |
| Dowel pin 8 x 12, hardened | 2 | JLCMC BACA-M1G1-D8-L12, shaft 8 g6, hardened | 4 |
| Dowel pin 8 x 24, hardened | 6 | JLCMC BACA-M1G1-D8-L24, shaft 8 g6, hardened | 4 |
| Hex sleeve M4 x 8 | 6 | Wuerth 970080471, steel, 7 across flats (DigiKey 732-10534-ND) | 4 |
| Dowel pin 5 x 36, hardened | 4 | JLCMC BACA-M1G1-D5-L36, shaft 5 g6, hardened | 5 |
| Flange nut M5, steel, DIN 6923 | 2 | McMaster 90374A111 | 5 |
| Shim 5 x 7 x 0.5 | 8 | AliExpress 1005001878233881, M5 x 7 x 0.5 (or 1005002301164770) | 5, 7 |
| Spring, 24.8 x 101.6, 2.8 N/mm | 2 | McMaster 9657K517 | 12 |
| Stop Strip, rubber | 4 | McMaster 1376N13, neoprene 60A, 1/16 inch (1.6), self adhesive: cut 4.4 x 7 | 6 |
| Bearing 695ZZ, 5 x 13 x 4, metal shields, the two rollers | 2 | AliExpress 32819517870, 695ZZ, pack of 10 (2 are used, the rollers. Metal shields turn easier than seals) | 7 |
| Screw M2.5 x 5, countersunk | 2 | McMaster 91294A012, black | 7 |
| Screw M4 x 10, countersunk | 10 | McMaster 91294A190 | 7, 15 |
| Screw M3 x 50, countersunk | 2 | AliExpress 32800975883, option 10.9 class steel, M3 x 50, black (or McMaster 92125A151, stainless: paint the head black) | 8 |
| Board | 1 | OLGA board, electrical/olga_board | 10 |
| Washer M5 | 2 | DigiKey H769-ND | 9 |
| Screw M5 x 16, cap head | 2 | McMaster 91290A232 | 9 |
| Dowel pin 6 x 12, hardened | 1 | McMaster 98380A149 (single) | 14 |
| Screw M6 x 10, low head | 4 | McMaster 93070A141 | 14 |

**Used up while building:** slow two-part epoxy (pins, bearings and strips in printed parts, Loctite does not cure well on plastic), Loctite 638 (pins in the metal lever plates, one day of rest, opens only with heat), Loctite 243 (screws in metal), Loctite 222 (four side screws), super glue, a little grease, sandpaper 120, a black marker, clear varnish, solder, shrink sleeve, cable ties.

**Tools:** hex keys 1.5, 2, 2.5 and 4 mm (the 4 mm one long and straight), a small torque key, soldering iron with a tip for M3 inserts, 5 and 8 mm drills, 90 degree countersink, drill press that turns slowly, small vise, two small screwdrivers, side cutter, wire stripper, meter, luggage scale, 5 and 8 mm rods, eye protection, and the PC adapter of CubeMars to set the motor.

## Print the cam first, as a trial

The cam decides if the hand works. So:

1. Print the Cam Trial. Its grooves are 13.3 wide, because printed walls are rough. It needs supports under the disc.
2. Do steps 5 to 11 with it. Leave the two springs, posts and tubes out. Use at most 0.3 N m motor torque. Do not put a hard part between the fingers.
3. Turn it by hand from closed to open and back. Nothing may rub or jam. Look at the rim guard, the lever plates and the shell. The front shell comes off again, its glued bearings slide off the pins.
4. Measure the opening at closed, 70 and 140 mm. The distances of both knuckles from the middle may differ by 2 mm at most.
5. Only then order the metal cam.

The printed cam is not for work: with springs and full torque the rollers would press into the plastic.

## Order of assembly

The long text with tools, torque and warnings is in `steps.json`, the build guide `BUILD.md` shows it with pictures. The torques of the motor screws are calculated (`calc.py`). The others are rules of thumb.

1. **Get the back shell ready.**
2. **Make the two leads, robot cable into the shell.**
3. **Motor, motor plate, motor plug.**
4. **Pins and bearings into the arms.**
5. **Knuckles, arm sets into the shell.**
6. **Cam on the motor, rim guard.**
7. **Lever plates with rollers.**
8. **Front shell.**
9. **Fingers, first check by hand.**
10. **Board.**
11. **Rear door, USB flap, trial run.**
12. **Metal cam, first spring.**
13. **First tests on the bench.**
14. **Robot plate on the robot.**
15. **Gripper onto the robot plate.**

It cannot be put together the wrong way round without being noticed:

- The motor plate has one long ear up and two short ears down.
- The front shell fits only with its lower ends at the foot, and it closes only when all four pins sit in their bearings.
- The small dot on the cam stands at the top when the hand is closed. If the cam sits half a turn wrong, one knuckle runs ahead of the other.
- The board has its USB socket on one side only. If it does not look out of the window, the board is turned round.
- Right and left arms are mirror images. If you swap them, the bed for the lever plate is at the rear, away from the cam, and the lever plate has no place.
- The two lever plates are a mirror pair. The countersinks belong to the front, the side of the covers.
- **Not protected:** the two finger seats are equal, so fingers fit on both sides (that is wanted). The gripper also fits on the robot plate turned by 180 degrees. Rule: the cable leaves on the side of the robot plug.

An assembly check in CAD (`assembly.py`) pulls every group out in this order. Nothing hits, except the rim guard, because the script still puts it in last and from above. In the build order it goes in from the front before the lever plates. That was moved in the CAD apart from the script, with the hand 45 to 55 mm open, and it is free.

## Service

**Every week:** brush chips out of the arms and springs, blow only outward, and look at the glue of the four foot strips. Look at both springs, too: the line of the upper flange must stand over the ONE line. Between 74 and 88 mm open only friction keeps a cartridge from turning to LOCK. It should not happen (we expect less than 1 degree of twist there, it needs much more), but nobody has tried it.

**Do not store a locked spring for days.** The small lugs of the lock are printed, and the spring pulls across their layers (about 7 MPa, our limit for a long time is 5). Lock it just before you use it.

**After one day, one week and 100 grips:** tighten the side screws, the door and the fingers again, each at the value of its step. After the first 100 grips take the front shell off once and tighten the cam screws again.

**Take the gripper off the robot:** tool power off, no part in the fingers, unplug the cable at the robot, four M4 out of the narrow sides, pull.

**Change the board**
1. Gripper off the robot.
2. Two M3 x 8 at the narrow sides out, swing the rear door away from below.
3. Unplug motor and robot cable. Pull the board out to the rear, it slides in rails. The drive is not touched.

**Change the motor**
1. Do steps 1 to 7 of "Change a spring" below, until both springs are out. Without the motor nothing brakes the arms, so no spring may be in. The cam and both arm sets are off then, too.
2. Take rear door and board out, as in "Change the board" above.
3. Cut the cable tie of the motor lead and pull the plug straight off the motor.
4. Take the three M3 x 8 of the motor plate out and slide the motor with its plate out to the front. This is step 3 of the build guide the other way round.
5. Take the motor plate off. Check and set up the new motor like the first one (T02).
6. Put the hand together again as in steps 3, 6, 7 and 10 to 13 of the build guide, with the trial run before the first spring. Nothing has to be glued again.

**Change a spring** (eye protection)
1. Gripper off the robot, robot cable connected to nothing. The motor stays plugged into the board, so that the brake can work.
2. Lay the hand on its back on two wood blocks, 50 mm high. Pull the fingers apart to about 60 mm with two loops of string. Push the spring block in from the front, nose first, until its stop touches the arms. It holds the hand 78 mm open. Your fingers stay on its handle.
3. Two M3 x 50 at the rear out, pull the front shell off to the front. With the shell on, no screwdriver reaches the lower flange.
4. Lock BOTH springs: hold the lower flange with one screwdriver, 2 mm thick, and turn the upper one with another against the arrow, two notches, until its line stands over the TWO lines (LOCK).
5. Pull the spring block out by its handle. The hand stops at about 60 mm. Push the arms together from outside to 50 mm, put the hold block between the knuckles and two strong rubber bands round both.
6. Take covers and lever plates off. From here on nothing brakes the hand, only the locks hold the springs. Put a long cable tie (292 x 4.8 mm) tightly round both arms of each side at once. Then take rim guard and cam off.
7. Take rubber bands and hold block off and pull the arm set out to the front. On the table put a new cable tie round both arms, with 20 mm of slack, and cut the tight one. Swing the outer arm out and put a long cable tie round both flanges of the spring. Then cut the loose tie, open the arms and take the spring out.
8. Open the lock only in a vise that opens at least 115 mm. Set the spring in with its cable tie on, and close the vise until the parts stop. Cut the tie. Turn the post against the arrow, two notches beyond the TWO lines. Now open the vise slowly, the spring pushes with about 150 N and gets 50 mm longer. Put the new one in as in steps 12 and 13 of the build guide.

**Change a finger:** open the hand with the string loops and the spring block, as in steps 1 and 2 above. Long 4 mm hex key from the tip side, one M5 x 16. The new finger has its key in the groove. 0.55 N m and not more, the plastic under the washer is the limit. Then pull the spring block out slowly by its handle. Tighten again after one day.

## The look

One calm shape from the 80 mm foot to the 119 mm shoulders. These numbers are the same on OLGA Rail, please keep them when you change something:

- Flare 42.6 degrees, front edges about 8 round, rear edges about 4 round (the board needs the width at the rear).
- One parting line in one plane, y = 18.4. At the foot it runs back under the USB window, there the front shell carries its own pair of side screws. Both edges have a small chamfer of 0.3, so the line looks straight even if the shells are not perfect. The front has no screw.
- OLGA on the front, letters 11 high, middle at z 62. LINK on the rear door, 9 high.
- Every screw head is 0.1 below the surface and black. The two long M3 x 50 are black from AliExpress. The ones from McMaster are bright stainless steel, paint their heads. The foot strips are black and flush.

## Open points

- **Measure the motor before you order the Motor Plate:** in the maker drawing the threaded holes of the front ring are plain for the first 3 mm, so the M2.5 x 8 get only about 1.6 mm of thread. Tighten them with 0.25 N m only (`calc.py`).
- **Side load on the motor.** The rollers push the cam sideways with 37 to 84 N and tilt it with 0.4 to 1.0 N m. CubeMars does not say what its output bearing takes. Ask them, or run the trial for a day and look for play.
- One finger alone: about 85 N are inside our limit, the 180 to 280 N of the full motor torque are not. The rules above are part of the design.
- Things to test first: do the bearing seats fit, does the spring lock work by hand, is the parting line even, does the glue of the foot strips hold.
- Mass is 18 g above the goal of 1250 g. Shells are 88 g and 78 g, door 20 g. Thinner shells would go above the stress limit.
- The hand is 2.8 mm longer than the concept L4 (230.8 instead of 228.0), because the pivots moved up for the load case with one finger.
- **The polarity of the motor plug is not on any CubeMars page we found.** Step 3 measures it.
- The motor lead must cross under the motor to the other edge of the board. Between the tall parts of the board and the motor there are 6.6 mm. The wires are drawn only near the plug.
- The brake that closes the jaws slowly after a power cut sits on the board. It is only simulated so far. The motor plate keeps a spare M3 thread in case a larger resistor is needed one day.
- The end of the grooves: how stiff the rubber strips are is a handbook value. Hit an end once with 10 rpm and look at the current.
- Worn pads: the hand can close about 2.4 mm further than new pads need (2.4 mm of opening, both sides together). Then the two inner arms touch. Change the pads before that.
- The air between the moving arms and the shells is 0.5 to 0.6 mm at the narrowest places, wide open. Our rule for printed parts is 0.8. If something rubs in the trial, sand the shell there.
- The Dobot manual gives 8 mm of thread in the CR3 flange. Nobody has measured it yet.
- PET-CF strength values are data sheet values with reserve. Our own test bars do not exist yet. How much the printed plastic takes across the layers is the least certain number.
- The heat models of the three hands do not agree (1.25 N m for OLGA Link, 1.05 for OLGA Rail, 1.10 for OLGA Iris). Test: hold 70 N for one hour and watch the motor temperature.

## Files

| File | What |
|---|---|
| `table.py` | the whole gripper: parts, places, fits, joints, order numbers |
| `params.py`, `parts_arm.py`, `parts_drive.py`, `calc.py`, `arm_fem.py` | drive and arms |
| `params_body.py`, `parts_body.py`, `fem_body.py` | body and its strength |
| `tools.py`, `bench/` | tools you print first |
| `steps.json`, `BUILD.md` | build steps, build guide with pictures |
| `drawings/`, `shots/`, `print/` | workshop drawings, pictures, print plates |

Check everything: `python ../cadkit/asm.py link check`, `python ../cadkit/printing.py link check`, `python assembly.py`.
