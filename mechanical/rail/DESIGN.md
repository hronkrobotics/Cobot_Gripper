# OLGA Rail

The rail gripper of the OLGA family (Open Low-cost Gripper for Arms). Two jaws slide on steel rails, one motor drives both with a small gear and two toothed racks. The fingers move in a straight line, always the same amount.

**CAD and design complete, initial prototyping underway.** Every number here is calculated, or it comes from a maker page. When you build one, tell us what did not fit.

![OLGA Rail, half open](../../docs/img/rail_hero.jpg)

| Without the body | Cut along one pair of springs |
|---|---|
| ![Two fingers on black metal jaws, steel rails with blocks, the motor below](../../docs/img/rail_inside.jpg) | ![A thin spring inside a thicker one across the head, below it gear, motor and board](../../docs/img/rail_springs_cut.jpg) |

## How it works

- **Gear and racks.** The motor stands upright in the stem, in line with the wrist. A gear with 24 teeth sits on it. Two hardened racks touch the gear on both sides. When the motor turns 334 degrees, both jaws move out 70 mm, 140 mm in all.
- **Rails.** Each jaw hangs on two ball bearing blocks on its own steel rail (MGN9, 150 long). The rails are screwed straight to the inside of the body. No bent plate, no second frame.
- **Springs.** Two springs, one inside the other, pull each jaw closed. They press with 22 N closed and 55 N open. When the power is lost, friction in motor and gear takes about 6 N of that away.
- **Two equal halves.** The front half with the right jaw and the rear half with the left jaw are the same thing turned by half a turn. So there is only one kind of jaw, nose, rack, rail and spring. Each half can be tested on the bench before you join them.
- **Body.** Two printed shells carry everything. There is no metal frame inside. The motor plate ties them together in the middle, four dowels take the side force, four long screws hold the halves together. The motor plate is held by four screws in steel nuts, the nuts sit in slots of the shells.
- **Deck.** A thin black plate closes the channel between the two lips. It keeps most chips off the gears. It slides in from the side and clicks, no screw. It is only a cover: 4 N in its middle already bring it down to the springs, so do not press on it. Ribs under it are not possible, the noses pass there.
- **Foot.** A metal plate stays on the robot. The gripper goes over it and is held by four screws from the two narrow sides. Each screw sits in a small metal strip that is glued flush into the shell, the plastic alone would be too weak there. OLGA Link fits on the same plate, uses the same board, motor, cable and fingers.

## Key numbers

| | OLGA Rail |
|---|---|
| Opening | 0 to 140 mm, straight |
| Grip for hours | 62 N closed, 80 N from 80 mm on. The motor could hold 95 N wide open (1.05 N m, motor plate about 60 °C), the printed finger may see 80 N |
| Grip for a short time | <!--=rail.grip_short_low_N-->96<!--/--> to <!--=rail.grip_short_high_N-->97<!--/--> N at each pad, with friction counted against us, and never above 100 N. The printed fingers and the firmware stop there. The drive alone could press 116 N closed to 150 N open (2.43 N m, 45 seconds on a warm motor) |
| Grip without power | 16 N closed, 33 N half open, 50 N open. Friction is counted, the springs alone press about 6 N harder |
| Mass with fingers, board, plug and cable | 1.40 kg (the first goal was 1.25) |
| Width closed, open | 160 mm, 212 mm |
| Depth | 72 mm |
| Robot flange to fingertip | 168.5 mm at every opening |
| Time to open or close | 0.5 s at best, plan 0.6 s |
| Play at the fingertip | about 0.02 mm in the grip direction while the springs pull, 0.1 to 0.2 mm sideways |
| Fingertip moves with 50 N from the side, hand open | 1.24 mm (body 0.78, jaw and blocks 0.41, finger 0.05), plus up to 0.2 of play |
| Fingertip moves with 50 N grip | 0.21 mm |
| Parts | 181 in all: 19 printed (11 kinds), 10 metal parts made for you (6 kinds), 152 bought (30 kinds) |

All numbers of the drive, and how they were found: `calc.py`, `motion.json`.

**Heat.** 1.2 N m for ever brings the motor plate to 60 °C in our simple model, 1.05 with 20 % reserve. Holding the hand wide open costs 1.1 to 1.3 N m only for the springs. So let it wait at the opening it needs, 60 mm or less in a picking cycle. The firmware watches the motor temperature. Nobody has measured this yet.

## Safety

- **Keep fingers and hands out when power is on.** The springs pull all the time.
- **Robot power gone, hand open:** the board brakes the motor, the jaws close in about 1 s with 0.05 to 0.08 m/s. This is a simulation of the board, not a test.
- **Robot power still there, but the motor driver stops:** nothing brakes. An open hand snaps shut in about 0.25 s with 0.3 m/s per finger. So the firmware never switches the motor off with an open hand.
- **More than 2.43 N m only when both fingers touch.** 4.4 N m on one finger alone leaves only 1.1 against yield in the metal jaw, 2.43 N m leave 1.7.
- **The printed fingers** keep a factor of 2 up to 100 N for a short time and 80 N for a long time (`common/FINGERS.md`). The motor can do more: 150 N short, 95 N for ever with a wide open hand. At 150 N the finger sees 12 of the 16 MPa we allow. One finger alone reaches 16 MPa at about 208 N. When only one finger is blocked it gets the motor and **both** springs: the spring of the free jaw pushes on it through the gear. So the firmware uses `torque_limit_one_printed_finger` in `motion.json`: 2.07 N m closed, 1.23 wide open. A normal grip of 100 N with both fingers needs only 2.01 and 1.17 N m, so this limit can always be on.
- **Holding for hours:** 62 N closed, 71 at 40 mm, 80 from about 80 mm on (`grip` in `motion.json`). Below that the heat of the motor is the limit, above it the printed finger. In the body only the springs count: they pull on the two closed end walls all the time. Up to an opening of about 135 mm these walls are inside our limit for hours. Wide open they are 3 % over it, with any grip. The firmware warns, it never lets go by itself.
- **Sideways:** set the lowest force limit that the robot offers, see [SAFETY.md](../../SAFETY.md#on-the-robot). It can still be too high, and 150 N can pull out an insert or bend a shell for good. Our own limit for the plastic is reached at about 65 N on one fingertip, at the lower round corner of the side window.
- **Slow near the ends.** In the last 5 mm before both ends the motor may turn with 30 rpm and 2.4 N m at most, homing with 10 rpm (`near_the_stops` in `motion.json`). A full speed hit gives 680 N and can crack the wall behind both stops, so this slow zone in the firmware is a part of the design. With it the open stop gets about 160 N. The closed stop gets up to 280 N, because the springs push too, but only from a jaw without fingers: with fingers the pads meet first. The wall there is inside our limit up to about 225 N. Our firmware lets go when the hand closes on nothing: 24 to 116 N in the simulation. If you write your own program for a hand without fingers, give it 1.5 N m at most near the closed stop.

## Strength of the body

Both shells, both rails, the motor plate and the four strips, finite elements with the final CAD (`dev/simulation/fea/olga/rail.py`, all numbers on the page [strength of OLGA Rail](../../dev/simulation/fea/olga/results/rail.md)). The whole body is calculated again with a fine mesh at every weak spot. The halves are only joined at the lower dowels and the long screws, so the real body is a little stiffer. PET-CF may see 16 MPa along and 8 MPa across the layers for a short time, 10 and 5 for a long time. It begins to yield at about 40 MPa along the layers and at 20 to 25 across.

The table shows the highest value more than 1 mm away from sharp edges, at the worst opening. The pull of the springs is always included. Next to a sharp inside corner the numbers grow with every finer mesh, so they are no true values.

| Load | Highest stress along the layers, MPa | across | Limit | |
|---|---|---|---|---|
| Springs alone for hours, wide open | 8.7 | 5.1 | 10 / 5 | across: 3 % over our limit. Inside it up to about 135 mm |
| 70 N grip for hours, wide open | 8.6 | 5.1 | 10 / 5 | the same, it comes from the springs |
| 100 N grip for a short time | 8.5 | 5.1 | 16 / 8 | ok |
| 50 N sideways on one fingertip | 9.8 | 6.1 | 16 / 8 | ok |
| The same with the 80 mm finger | 11.2 | 7.1 | 16 / 8 | ok |
| 100 N sideways on one fingertip | 19.1 | 12.1 | 16 / 8 | across: 1.5 times our limit |
| A tight side screw pulls the foot onto the robot plate | 22.7 | 11.1 | 16 / 8 | along: 1.4 times our limit |
| Closed stop, slow zone, no fingers: 280 N | 20.1 | 9.2 | 16 / 8 | along: 1.3 times our limit |
| Closed stop, 7 N m of the motor: 299 N | 21.7 | 10.0 | 16 / 8 | along: 1.4 times our limit |
| Full speed into a stop: 680 N closed, 678 N open | 53.0 | 27.8 | 16 / 8 | more than 3 times our limit, above yield |
| 50 N with a thumb on the edge of the lip | 9.2 | 7.8 | 16 / 8 | ok, just |

**Where it is highest.** Push from the side: the lower round corner of the side window. Grip: the closed end wall, where the springs pull. Motor against the open stops: the end wall behind the stop, below the window. This wall is 2.4 thick at the lower edge of the stop and 3.5 at its upper edge, measured on the CAD. Springs and closed stops: the closed end wall, at the end of the slot for the deck. This wall is 2.2 thicker now above the racks. Thumb: the edge of the lip in the middle of the hand.

**What this means.** A grip of 100 N and 50 N from the side stay inside our limits for a short time. So does a thumb with 50 N on the lip. The pull of the springs is different, because it never stops: do not hold a part wider than about 135 mm for days, and do not let the hand wait wide open. A jaw without fingers that runs into the closed stop with the full 2.4 N m is a quarter over, that is half of yield. The open stop gets 158 N there and is fine. A tight side screw at the foot is 1.4 times over, a little more than half of yield. Three loads are well over: 100 N from the side on one fingertip, 7 N m held against an end stop, and a hit on a stop at full speed. The plastic does not have to break then, but nobody has tested it. So the firmware goes slow and with 2.4 N m at most near both ends, see [Safety](#safety). Look at both end walls after a hard hit. If a print was not dry and hot enough, this is where it opens.

**How far the body gives way:** 50 N sideways at a fingertip move the fingertip 0.69 mm wide open and 0.61 half open or closed, only from the body. Jaw, blocks and finger add 0.41. A glued seam between the halves would take about 8 % off the part of the body. The foot rocks on its plate, the head turns against the stem, the wall behind the rail bends, each about one third. A hand that must be stiffer needs a deeper body, not more screws.

## Rails must be parallel

Measure the rails before you print the shells: 150 long, 8 holes, the first hole 5.0 from the end. A maker who sells pieces cut from a long rail may put it somewhere else.

The two rails do not see each other. Each jaw runs on one rail only, so nothing jams when they are a little out of line. An error of 0.1 mm across changes the play in the teeth by 0.07 mm. Still aim for 0.03 mm, because the pads then meet flat.

1. **Print.** The seat of the rail is parallel to the bed, all pads end in the same layer. Clean flat bed, brim at the ends, closed printer, leave the part on the bed until it is cold.
2. **Check.** Lay the shell with its flat outside on a glass plate or a kitchen worktop. Put a steel ruler on edge along the rail seat. A paper strip (0.1) must not go under it anywhere.
3. **Correct.** High spots: sandpaper 240 glued to a flat bar, a few strokes. Low spots: strips of kitchen foil (about 0.015 each) behind the rail.
4. **Tighten** the eight M3 from the middle outward, first by hand, then 0.3 N m.
5. **Measure.** With a depth gauge from the parting plane down to the running face of the rail: 23.7 mm, at both ends and in the middle, all within 0.05. A printed bridge with an M3 screw as feeler does the same job: set the screw at one end, slide the bridge along, use foil to see the gap.
6. After the halves are closed, push both jaws together. The two pads must touch over their full height.

## Set the play of the gear

One shim ring 3 x 6 x 0.1 lies on each block screw between jaw and block. Start with one on every screw. Do this **before the springs are in** (step 6):

1. Put the halves together with the dowels, motor unit in from below, screws by hand.
2. Push one jaw by hand over the whole stroke, fingers off the teeth. It must run free and quiet. Find the tightest place, there you decide.
3. Loosen the four screws of the motor plate one turn, open and close five times, tighten them. Hold one jaw still, push the other one to and fro with about 1.5 kg and read its free way with a caliper, at the tightest place. 0.10 to 0.50 is good. Under 0.10: take all eight shims of one jaw out and measure again.
4. Over 0.50: one more shim on all eight screws of one jaw, over 0.57 of both jaws, never more than two on a screw. The shims of one jaw take 0.07 mm of this free way. Play with one shim: 0.16 mm between the teeth, measured on the CAD. Three shims are too many, the teeth would jam.
5. Always change all eight screws of a jaw, never single ones.

The motor plate has 0.3 mm of play round its four screws. Leave them one turn loose, open and close the hand five times, then tighten with 0.3 N m: the gear finds the middle between the two racks by itself. Without springs you do this by hand. With springs in, use two loops of string and have the board plugged into the motor lead, see step 9. The four washers and the nuts must be in place, a screw without washer touches the end of its hole.

## All parts

![Every part with its name, pulled apart](../../docs/img/rail_parts.jpg)

## Parts to print

First the bench tools, they save the big parts: `python cadkit/printing.py <absolute path of rail/bench>` makes their plate. It takes 1 h 21 and 21 g of PET-CF.

| Tool | Size | What for |
|---|---|---|
| Rack Gauge | 34 x 14 x 2.95 | lies under the thin plate of the jaw while you screw the rack on (step 3) |
| Spring Stretcher | 86 x 20 x 11 | holds the thick spring as long as the thin one, while you turn in the plug (step 7) |
| Length Bar | 140 x 10 x 3 | shows how much your PET-CF shrinks, before the 19 hours of the two shells. Shorter than 139.75: scale the shells, see [PRINT.md](../PRINT.md) |

PET-CF with a 0.4 nozzle, 0.2 layers, 5 walls. Dry the filament. The table in `table.py` says which side is up, `python cadkit/printing.py rail` makes the plates.

| Part | Count | Material | What it does | g each | Step |
|---|---|---|---|---|---|
| Back Shell | 1 | PET-CF | holds the left jaw, half of the motor plate, cable | 154 | 1 |
| Front Shell | 1 | PET-CF | holds the right jaw, half of the motor plate, OLGA | 152 | 1 |
| Nose | 2 | PET-CF | pulls the springs, fills the side window when open | 3 | 3 |
| Spring Plug | 4 | PET-CF | end of a spring pair, screwed into the coils | 0.6 | 7 |
| Stop Closed | 2 | TPU 95A | soft end stop, hand closed, 2.0 thick | 0.1 | 7 |
| Stop Open | 2 | TPU 95A | soft end stop, hand open | 0.1 | 7 |
| Cable Grommet | 1 | TPU 95A | soft seal round the cable | 0.3 | 10 |
| USB Flap | 1 | TPU 95A | closes the USB window | 0.6 | 11 |
| Centring Ring | 1 | PET-CF | centers the plate on the robot | 2 | 14 |
| Hard Finger 62 | 2 | PET-CF | finger | 37 | 12 |
| TPU Pad 62 | 2 | TPU 95A | grip face | 4 | 12 |

If a hole of the test coupon (`../print_coupon/README.md`) is too tight or loose, change the hole size in the slicer (XY hole compensation), not the parts. The two shells print with their flat outside on the bed and need no supports. The first layer is long (150 x 104): brim, clean plate, closed printer. Print one spare Nose: the plastic beside its inserts is only 1.25 thick, and one often goes wrong.

## Metal parts

Drawings and STEP files: `python cadkit/drawing.py rail` writes `drawings/`. Read `drawings/warnings.txt` before you order.

| Part | Count | Material | What it does | g each | Step |
|---|---|---|---|---|---|
| Jaw | 2 | Aluminum 6061-T6, milled, black anodized | carries rack, blocks, nose and finger in one piece | 49 | 3 |
| Hub | 1 | Aluminum 6061-T6, turned | sits on the motor, carries the gear | 8 | 4 |
| Motor Plate | 1 | Aluminum 5052 or 6061, 3.0 sheet, laser cut | holds the motor, ties the shells together, spreads heat | 18 | 4 |
| Foot Strip | 4 | Aluminum 5052 or 6061, 3.0 sheet, laser cut, black | metal seat for a side screw, glued into the foot, same for OLGA Link | 2 | 1 |
| Deck | 1 | Aluminum 5052, 1.5 sheet, laser cut, black | floor of the channel, keeps most chips out | 18 | 8 |
| Robot Plate | 1 | Aluminum 6061-T6, milled, no coating | stays on the robot, same for OLGA Link | 57 | 14 |

- **Jaw:** it needs four set-ups on the milling machine, that is most of its price. Four pieces cost much less each than two, so ask for both. The long pocket between the blocks only saves weight, it is milled in the same set-up as the countersinks.
- **Hub:** the stem is 11.965 +/-0.02 so that the gear slides on with room for the glue. Its lower boss is 14.94: measure the round recess in the disc of your motor first.
- **Robot Plate:** no coating, the threads and the pin hole stay true. All hands use the same drawing.
- **Motor Plate:** measure before you order how deep the thread in the outer ring of your motor is. The maker model shows 3 mm of clear hole and then only about 2 mm of thread. The three M2.5 x 8 get about 1.6 mm of it, so tighten them with 0.25 N m only. The small round notch in one long edge shows where the motor plug goes. One hole of 2.5 is a spare for a brake resistor.

## Parts to buy

The order numbers for shopping are in `bom/olga_rail.csv`, that list counts. This table shows what is drawn.

| Part | Count | Order number | Step |
|---|---|---|---|
| Melt-in insert M3, 4.3 long | 28 | McMaster 94459A130 | 1 |
| Nut M3, 5.5 wide, 2.4 high | 4 | McMaster 90592A085 | 1 |
| Block MGN9C | 4 | MGN9C block, West3D or HIWIN | 2 |
| Rail MGN9, 150 long, 8 holes, first hole 5.0 from the end | 2 | MGN9 rail 150, 8 holes, first hole 5.0 from the end, West3D or HIWIN MGNR9 | 2 |
| Screw M3 x 6, cap head | 16 | McMaster 91290A111 | 2 |
| Rack, module 1, 78 long, hardened | 2 | JLCMC CALB-C2-JP, module 1.0, L78, ZD, A7, B32, C32: hardened rack with three counterbored M3 holes in the side | 3 |
| Screw M3 x 12, cap head | 10 | McMaster 91290A500 | 3, 9 |
| Screw M3 x 12, countersunk | 6 | McMaster 91294A132 (100) | 3, 7 |
| Screw M3 x 8, countersunk | 16 | McMaster 91294A128 (100 for 5.82) | 3 |
| Shim 3 x 6 x 0.1 | 16 | AliExpress 1005001878233881, 3 x 6 x 0.1 (50). 3 x 7 x 0.1 fits only just: 0.1 is left beside the rack | 3 |
| Gear, module 1, 24 teeth, bore 12 | 1 | JLCMC CCLD-C2E1-CJ-1.0-24-B10-A-P12 | 4 |
| Motor AK45-10 V3.0 KV75 | 1 | CubeMars AK45-10 V3.0 KV75 | 4 |
| Screw M2.5 x 8, countersunk | 6 | McMaster 91294A035 | 4 |
| Motor plug XT30(2+2) with wires | 1 | XT30(2+2)-F with wires, in the box of the motor or AliExpress 1005008255764206 | 5 |
| Dowel pin 3 x 12 | 4 | AliExpress 1005003729421711 (10), measure them first, or McMaster 91595A112 (50) | 6 |
| Screw M3 x 20, countersunk | 2 | McMaster 91294A136 (100) | 7 |
| Spring, outside 12.7, cut to 54 coils (64 mm) | 2 | McMaster 9664K44 (36 in for 9.14), cut to 54 coils, 64 mm | 7 |
| Spring, outside 7.95, cut to 94 coils (83 mm) | 2 | McMaster 9664K17 (36 in for 6.76), cut to 94 coils, 83 mm | 7 |
| Cable tie 2.5 x 99 | 2 | DigiKey PLT1M-C0 (Panduit, 2.5 x 99) | 8, 10 |
| Screw M3 x 40, countersunk | 4 | McMaster 92125A150 (stainless, bright: paint the heads black) | 8 |
| Washer M3 | 4 | DigiKey H767-ND | 9 |
| Board | 1 | OLGA board, electrical/olga_board | 10 |
| Robot cable, M8 plug, 8 wires | 1 | Same Sky CDM818-08A-01FRA-1M-67 | 10 |
| Screw M2 x 6 for plastic | 4 | McMaster 99461A915 | 10 |
| Screw M5 x 16, cap head | 2 | McMaster 95263A374 (zinc flake) | 12 |
| Washer M5 | 2 | DigiKey H769-ND | 12 |
| Dowel pin 6 x 12 | 1 | McMaster 98380A149 (single) | 14 |
| Screw M6 x 10, low head | 4 | McMaster 93070A141 | 14 |
| Screw M4 x 10, countersunk | 4 | McMaster 91294A190 | 15 |

**Springs** come in 36 inch pieces. Cut the thick one to 54 coils (64 mm) and the thin one to 94 coils (83 mm), two of each. One coil more or less on the thick one changes the closing force by 0.6 N. Test every cut spring once before you build it in: thick 40 N, thin 22 N, never more. The finished pair on its plugs 60 N, a bare plug with its insert 80 N. Buy material for one spare set.

**Wires:** a 6 pin and a 4 pin JST XH plug with wires (E12, E13, E15 in the parts list), shrink tube. The cut lengths are in step 5.

You also need: Loctite 638 (gear on its hub, one day of rest, no activator), Loctite 243 (screws in metal), Loctite 222 (four side screws), slow two-part epoxy (metal strips), super glue (rubber stops), a little grease. Hex keys 1.5 (three of them), 2, 2.5 and 4 mm, soldering iron for the inserts, a steel ruler, a caliper, a glass plate, a luggage scale, a bench supply 24 V.

## Order of assembly

The long text with tools, torque and warnings is in `steps.json`, the project page shows it with pictures.

1. **Inserts, nuts and metal strips.**
2. **Rails.**
3. **Jaws with rack and nose.**
4. **Motor unit.**
5. **Make the two leads.**
6. **Trial without springs.**
7. **Springs.**
8. **Close the body.**
9. **Motor unit into the body.**
10. **Cable and board.**
11. **USB flap.**
12. **Fingers.**
13. **First tests on the bench.**
14. **Robot plate on the robot.**
15. **Gripper onto the robot plate.**

It cannot be put together the wrong way round without being noticed:

- The two shells are different at the foot and at the dowels. They only close one way.
- Rails, blocks, jaws, noses, racks and springs are the same left and right.
- The motor unit passes the foot only with the motor plug to the front left. Its front left screw stands nearer to the middle than the other three, so the plate fits in one position only. The round notch in the plate shows the plug side before the motor goes on.
- The board: its USB socket must show in the window on the right side. Turned round, you see no socket.
- The deck has two equal ends. Upside down its tongues do not click.
- **Watch this one:** a rack can be one tooth off. Closed, both fingers must stand the same distance from the body. One tooth is 3 mm, you see it at once.
- The gripper also fits on the robot plate turned by 180 degrees. That is harmless, only the cable then leaves on the other side.

## Service

**Take the gripper off the robot:** put the part down, close the hand, tool power off, wait 10 seconds, unplug the cable at the robot, four M4 out of the narrow sides, pull. Everything below starts like this. The body stays closed for board and motor.

**The one rule for all of this:** the brake works only while the motor lead is plugged into the board. Before you unplug it, or take the motor out, the jaws are closed. They stay closed until motor and board are back and connected. If the jaws must open, pull them with two loops of string as in step 9, and never put your fingers between them. After a new board or a new motor do the tests T05 and T06 again, because the old test says nothing about the new brake.

**Change the board** (hand closed)
1. Four M2 from below out, lower the board a little, unplug motor and robot cable, take it out through the foot.

**Change the motor**
1. Board out. Cut the two cable ties, pull the grommet out of the wall and draw the robot cable back through it, until its jacket is flush with the inside of the wall. The motor plate is as wide as the room, it does not pass a cable that still stands inside. Have two new cable ties ready.
2. The hand must be closed completely. The springs then have no way left to go when the gear leaves the racks.
3. Four M3 x 12 out with a long 2.5 mm key, pull the whole motor unit down and out.
4. Put it back like in step 9, then the cable like in step 10. Closed, both fingers must stand the same distance from the body.

**Change a spring** (after 400,000 full strokes, or when the hand no longer pulls 22 N closed. Always all four, keep one spare set)
1. Glasses on, hand closed. Fingers off as below, deck out, board and cable out as for the motor, motor unit out, four long screws out, halves apart. The jaws stay closed all the time.
2. Take out the M3 x 20 in the end wall slowly. The spring pulls with 13 N at the end of the thread.
3. Turn the old pair off its two plugs, the new pair on. Then go on with step 7 where the pairs go in, and with steps 8 to 12.
4. Do the brake test T06, stages 2 and 3, again before the hand goes back on the robot.

**Change a rail or a block**
1. Halves apart like above, spring off. Eight M3 x 8 out, take the jaw off, eight M3 x 6 out, lift the rail.
2. New rail: check it again like in "Rails must be parallel". Put blocks and rail in as one set.

**Change a finger:** off with the hand closed: 4 mm hex key from the tip side, one M5 x 16, then lift the finger. On again as in step 12, with the board plugged in, the robot cable out, two loops of string and the flat piece of wood. The new finger has its key in the groove. 0.55 N m and not more, the plastic under the washer is the limit. Again after one day.

**Take the deck out:** close the hand and switch the power off. The tongues are free then. Push the tongue at one end inward with a small screwdriver, slide the deck out sideways.

**Chips.** The deck keeps most chips out, not all: at both ends the jaws need their gap. Work with the fingers down when you can. Wipe and blow outward, never into the slot, with the hand closed and the power off. If the hand works beside a machine that makes metal chips, close the holes of the rail screws with wax or with the M3 caps of the rail maker.

**Tighten again** after one day and after one week: finger screws 0.55, side M4 1.0 by hand key, motor plate 0.3 from below, screws of the spring plugs 0.2 N m. The motor plate can be reached with the board and the cable in place, only the gripper must be off its plate. The key to its rear left screw just touches the cable ties, push them aside. The rail screws (0.3) get their second turn just before the jaws go on, step 3. Later the jaws cover most of them. Plastic settles under a screw.

**Grease.** Once a year, hand closed and power off: deck out, a thin film of light grease in the two grooves of each rail. Deck in, then let the motor move the hand ten times, hands away. When the motor unit is out, a little grease on both racks.

## Reaching into a bin

Beside the wall of a bin the wide shoulders decide, not the fingers. So the hand must lean away from a straight wall before the back of its fingertip can touch it. Measured on the CAD, rounded up:

| Opening, mm | 0 | 20 | 60 | 100 | 140 |
|---|---|---|---|---|---|
| Wall beside a finger: the hand leans, degrees | 48 | 43 | 32 | 30 | 30 |
| Wall in front or behind: the hand leans, degrees | 21 | 21 | 21 | 21 | 21 |

So turn the hand until its front or its rear looks at the wall. For bins deeper than 55 mm take the 80 mm finger: with 60 mm opening it needs about 26 degrees beside a finger (a sum, not measured on the CAD).

A finger needs this much room behind the grip face: 6.8 mm at the tip, 8.3 at 10 mm depth, 10.7 at 20, 19.4 at 30, 27.3 at 40, 36 at 58.

## The look

One calm shape from the 80 mm foot to the 160 mm head. Keep these numbers when you change something:

- Flare 40 degrees from the horizontal, with a soft round of 20 at the foot and 24 at the head. Shoulders round 16. All outside edges about 8 round, the same as OLGA Link.
- One parting line in one plane, y = 0. The front has no screw.
- OLGA on the front, letters 11 high, middle at z 62. RAIL on the rear, 9 high.
- The top is one straight channel, 29.1 wide, with the black deck as its floor.
- Every screw head on the outside is 0.1 below the surface and black. The four metal strips in the foot are black and flush. The four long screws sit in one symmetrical pattern on the rear.

## Open points

- First unknowns to test: how flat the rail seats come off the printer, how the teeth run with one shim, whether the deck clicks and does not rattle.
- Mass is above the first goal of 1.25 kg. Motor 262 g, two racks 125 g, two rails 114 g and four blocks 64 g are fixed. Shells are 306 g together. The repair after the review added 20 g: metal strips, stronger jaws, more plastic behind the open stop and under the lip. Lighter ones make the hand softer sideways, we tried it.
- Thread depth in the ring of the motor, see above.
- In an empty hand the pads touch first and the rubber stops a little later. The stops then take a part of the closing force, so the pads press with less than the springs give. How much less, nobody has measured. A part in the hand gets the full force, also a thin sheet.
- The heat model is simple. Measure one motor at 1.2 N m for an hour before you trust it.
- The brake on the board is calculated, not proven. The motor plate keeps one spare 2.5 mm hole for a brake resistor (thread M3 when you need it).
- The first run without springs uses the command `trial rail` of the firmware (`software/firmware_ak/README.md`, part 2). It was only simulated.
- Both end walls: across the layers we have no tested breaking value. Look at them after every hard hit, and now and then when the hand often waits or holds wide open: the springs pull there all the time.
- The jaw reaches 93 MPa with 100 N from the side, 130 are allowed, yield is 276. One finger alone with 208 N gives 151.
- No way for sensor wires in the body yet. At the closed end the rail stands in the way, a groove there would take the wall behind the rail screws. A finger sensor needs a flat wire over the deck for now. A path would be possible in the open end of the jaw window, below the nose, down beside the motor to the board.
- The board in the CAD is the 3D model of revision B. Its two plugs, the room for their wires and a USB plug in the window were checked as simple boxes: they fit. The wires themselves are not drawn. The plugs need 5.5 mm to come out and the motor is in the way, so always lower the board first. Above the plug of the robot cable only 5.3 mm are free, its wires must bend there. About 25 mm of slack in both wire sets should do, that is an estimate: try it with the first board.
- The Dobot manual gives 8 mm of thread in the CR3 flange. Nobody has measured it yet.
- The recess in the disc of the real motor, the hole pattern of the bought rails and the nut slots in the first shell: measure them before you go on, see step 1 and step 4.
- PET-CF strength values are data sheet values with reserve. Our own test bars do not exist yet.

## Files

| File | What |
|---|---|
| `table.py`, `table_body.py`, `table_drive.py` | the whole gripper: parts, places, fits, joints, order numbers |
| `params.py`, `parts_drive.py`, `bought_rail.py`, `calc.py`, `fem_jaw.py` | drive, jaws and springs |
| `params_body.py`, `parts_body.py`, `fem_body.py`, `fem_local.py`, `make_step_body.py` | body, and quick looks at its strength while drawing. The final strength is in `dev/simulation/fea/olga/rail.py` |
| `tools.py`, `bench/` | the three printed bench tools |
| `steps.json`, `guide/`, `BUILD.md` | build steps, pictures and the building guide made from them |
| `drawings/`, `shots/` | workshop drawings, pictures |

Check everything: `python ../cadkit/asm.py rail check`, `python ../cadkit/printing.py rail check`.
