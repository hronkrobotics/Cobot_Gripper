# Build OLGA Link

OLGA Link is the hand with swinging arms and a cam disc, for bins and narrow places. This page takes you from a table full of parts to a hand on the robot, in <!--=link.steps-->15<!--/--> steps with pictures.

> **Status: designed, not built, not tested.** You may be the first to build it. Every number here is calculated or guessed. Stop when something does not fit as described, and look for the reason.

![OLGA Link, the arm gripper: a black printed body with two slim fingers on parallel arms, half open](../../docs/img/link_hero.jpg)

| | |
|---|---|
| Parts | <!--=link.printed_pieces-->27<!--/--> printed, <!--=link.metal_pieces-->9<!--/--> made of metal, <!--=link.bought_pieces-->102<!--/--> bought |
| Finished hand | <!--=link.mass_kg-->1.29<!--/--> kg, opens <!--=link.opening_mm-->140<!--/--> mm |
| Price of all parts, bought new | C$<!--=link.cost_all_cad-->1,090<!--/--> |

**Read first:** [SAFETY.md](../../SAFETY.md) · [Print the parts](../PRINT.md) · [Order the metal parts](../ORDER_METAL.md) · [Parts list](../../bom/README.md) · [How the drive works](../../subsystems/drive_link.md)

> [!WARNING]
> The two springs always pull the hand closed, also without power. A locked spring cartridge stores about 140 N, in the hand it pushes with up to 170 N. Wear glasses when you handle it, never look along it, and lock it before you work on the arms. With 24 V on, keep your hands away from an open hand.

> [!WARNING]
> **From step 12 on nobody opens the arms with their hands.** The spring block with its handle does that, or two loops of string, and only while the tested board is plugged into the motor lead. Then the turning motor feeds the brake, and the hand should creep shut when something slips. Without the board nothing slows it down. Nobody has tried this brake yet, so your fingers never go between the arms or between the fingers of the hand.

## How long it takes

About <!--=link.build_h-->16<!--/--> hours of work with your hands, the sum of the times in the steps below. It is a guess, nobody has built one yet.

The glue takes longer than you do. Epoxy needs 24 hours before you move a part, and 72 hours before full load. The strong metal glue (Loctite 638) needs 24 hours too, and no activator. So glue in the evening and plan about two weeks from the first step to the first run.

<!-- source: glue times: mechanical/link/steps.json. Two weeks: our guess -->

## Build it in three rounds

The cam disc is the most expensive part, and strong springs hide every fault. So the first build goes in rounds:

```mermaid
flowchart LR
  A[Printed cam, no springs] --> B[Metal cam, no springs] --> C[One spring] --> D[Brake test] --> E[Both springs] --> F[First run]
```

Each box must be good before you go on to the next one.

1. **Printed cam, no springs.** These are steps 1 to 11. First you move the hand by hand over its whole way. Nothing may rub or jam. When the board is in, the motor does the same: type `trial link`. It pushes with 0.3 N m at most, closes first, then opens, and tells you the tightest place ([how to](../../software/firmware_ak/README.md), part 2). Then order the metal cam.
2. **Metal cam, one spring.** This is step 12. The metal cam runs once without springs. Then the spring of **one** side goes in. The board stays plugged into the motor all the time. In step 13 you do stage 1 of the [brake test](../../tests/protocols/2_brake_and_size.md), without power. The hand must creep shut, not snap.
3. **Both springs.** Only when stage 1 of the brake test has passed, go on with step 13 and put in the second spring. Lock the first one again before you take anything off.

The pictures show the metal cam from step 6 on. You use the printed cam there. Between the rounds the hand comes apart again: the pins of the arms are not glued into the bearings of the shells, they slide out.

**How to read the lock.** Each spring sits on a printed post inside a printed tube. The edge of the tube has an arrow, with ONE line on one side of it and TWO lines on the other. The edge of the post has a single line. Only the place of this single line counts: over the TWO lines the spring is on LOCK, over the ONE line it is on WORK. In the hand the post is the upper flange and the tube the lower one.

**What holds a spring, at every moment.** A spring is locked, or a block holds the arms, or the closed hand is at its end.

| When | The line of the post stands over | What holds it |
|---|---|---|
| From the vise until it lies between its arms | TWO lines, LOCK | the lock, and a long cable tie round both flanges |
| While its arms go into the shell | TWO lines, LOCK | the lock, and a long cable tie round both arms |
| Until the spring block is in | TWO lines, LOCK | the lock, and the hold block keeps the arms apart |
| Until the front shell is on | ONE line, WORK | the spring block, with its handle in front |
| After you pulled the spring block out | ONE line, WORK | nothing, the hand closes. The motor and the board should brake it |

In a finished set of arms there is no room to put the cable tie round the flanges again. So when the first spring goes back to LOCK in step 13, the hold block and a cable tie round both arms take its place.

<!-- source: 0.3 N m: mechanical/link/steps.json, "Cam on the motor, rim guard". One spring: tests/protocols/2_brake_and_size.md, T06 stage 1 -->

## On the table before step 1

- [ ] All printed parts, see the [table](#printed-parts). Supports and brims are off, holes are clean.
- [ ] All metal parts, see the [table](#metal-parts). You have measured the tight sizes. The cam disc may come later.
- [ ] All bought parts for OLGA Link from the [parts list](../../bom/README.md), or from the short list [olga_link.csv](../../bom/olga_link.csv).
- [ ] The controller board, soldered and tested alone: [on the PCB](../../electrical/olga_board/BUILD_PCB.md) or [on perfboard](../../electrical/olga_board/BUILD_PERFBOARD.md), then tests 1, 3, 4 and 5 of the build page. **Test 6 comes when you have made the motor lead in step 2, before step 3 plugs it into the motor.** It shows which contact is plus. Swapped, it kills the motor.
- [ ] The motor, turned by hand with a meter on its plug. It showed 2.6 V or more. **At 0 V the brake cannot work: do not go on.** See T02 in the [first tests](../../tests/protocols/1_before_power.md#t02-motor-alone).
- [ ] The limits of the motor, set once with the PC tool of the maker: phase current 2.3 A, bus current 1.5 A, feedback 500 Hz, timeout about 100 ms. See [first start](../../software/firmware_ak/README.md#2-first-start-in-safe-steps).
- [ ] The bench tools below, printed.

<!-- source: 2.6 V: tests/protocols/1_before_power.md, T02 A1. Limits: software/firmware_ak/README.md, part 2 -->

### Printed parts

Plates, settings and printing order are on the page [Print the parts](../PRINT.md).

| Part | Pieces | Material | Nozzle | Time each | Grams each | Plate |
|---|---|---|---|---|---|---|
| [Back Shell](print/stl/Back_Shell.stl) | 1 | PET-CF | 0.4 | 6 h 05 | 94 | 1 |
| [Front Shell](print/stl/Front_Shell.stl) | 1 | PET-CF | 0.4 | 4 h 48 | 82 | 2 |
| [Inner Arm Right](print/stl/Inner_Arm_Right.stl) | 1 | PET-CF | 0.4 | 2 h 46 | 47 | 4 |
| [Inner Arm Left](print/stl/Inner_Arm_Left.stl) | 1 | PET-CF | 0.4 | 2 h 46 | 47 | 3 |
| [Outer Arm Left](print/stl/Outer_Arm_Left.stl) | 1 | PET-CF | 0.4 | 2 h 38 | 43 | 3 |
| [Outer Arm Right](print/stl/Outer_Arm_Right.stl) | 1 | PET-CF | 0.4 | 2 h 39 | 43 | 4 |
| [Hard Finger 62](print/stl/Hard_Finger_62.stl) | 2 | PET-CF | 0.4 | 2 h 06 | 38 | 2 |
| [Rear Door](print/stl/Rear_Door.stl) | 1 | PET-CF | 0.4 | 1 h 14 | 19 | 3 |
| [Knuckle Seat](print/stl/Knuckle_Seat.stl) | 2 | PET-CF | 0.4 | 1 h 04 | 16 | 1, 4 |
| [Spring Post](print/stl/Spring_Post.stl) | 2 | PET-CF | 0.4 | 47 min | 7.5 | 3, 4 |
| [Spring Tube](print/stl/Spring_Tube.stl) | 2 | PET-CF | 0.4 | 44 min | 6.1 | 1, 4 |
| [Centring Ring](print/stl/Centring_Ring.stl) | 1 | PET-CF | 0.4 | 8 min | 2.5 | 1 |
| [Lever Cover Right](print/stl/Lever_Cover_Right.stl) | 1 | PET-CF | 0.4 | 18 min | 2.1 | 3 |
| [Lever Cover Left](print/stl/Lever_Cover_Left.stl) | 1 | PET-CF | 0.4 | 18 min | 2.1 | 3 |
| [TPU Pad 62](print/stl/TPU_Pad_62.stl) | 2 | TPU 95A | 0.4 | 35 min | 3.9 | 5 |
| [Rim Guard](print/stl/Rim_Guard.stl) | 1 | TPU 95A | 0.4 | 20 min | 1.5 | 5 |
| [USB Flap](print/stl/USB_Flap.stl) | 1 | TPU 95A | 0.4 | 13 min | 0.7 | 5 |
| [Cable Grommet](print/stl/Cable_Grommet.stl) | 1 | TPU 95A | 0.4 | 11 min | 0.4 | 5 |
| [Pin Cap](print/stl/Pin_Cap.stl) | 4 | TPU 95A | 0.4 | 9 min | 0.1 | 5 |

All plates together: 32 h 42, 527 g. With all printers running, everything takes about 17 h 11, with 15 minutes for heating and changing per plate. [All plates](print/PLATES.md).

### Metal parts

How to order and measure them is on the page [Order the metal parts](../ORDER_METAL.md). Prices are guesses, nobody has sent us a quote yet.

| Part | Pieces | Material | Finish | Size, mm | Files | Price guess, all pieces |
|---|---|---|---|---|---|---|
| Cam Disc | 1 | Aluminum 7075-T6 | Hard anodized black, layer 0.05 +/-20 %, half of it grows outward | 89.4 x 89.4 x 11.2 | [STEP](drawings/cam_disc.step), [PDF](drawings/cam_disc.pdf), [DXF](drawings/cam_disc.dxf) | US$80 (40 to 200), list no. CU04 |
| Robot Plate | 1 | Aluminum 6061-T6 | As machined, no coating | 70.4 x 58 x 8 | [STEP](drawings/robot_plate.step), [PDF](drawings/robot_plate.pdf), [DXF](drawings/robot_plate.dxf) | US$35 (18 to 80), list no. CU01 |
| Motor Plate | 1 | Aluminum 5052-H32 or 6061-T6, 3.0 sheet | As cut, edges broken | 90.4 x 70.6 x 3 | [STEP](drawings/motor_plate.step), [PDF](drawings/motor_plate.pdf), [DXF](drawings/motor_plate.dxf) | US$14 (5 to 35), list no. CU06 |
| Lever Plate Left | 1 | Aluminum 7075-T6 | Bead blasted, anodized black. Pin holes 5 and 8: masked, or reamed after anodizing | 91.24 x 18.72 x 4 | [STEP](drawings/lever_plate_left.step), [PDF](drawings/lever_plate_left.pdf), [DXF](drawings/lever_plate_left.dxf) | US$22 (12 to 40), list no. CU05 |
| Lever Plate Right | 1 | Aluminum 7075-T6 | Bead blasted, anodized black. Pin holes 5 and 8: masked, or reamed after anodizing | 91.24 x 18.72 x 4 | [STEP](drawings/lever_plate_right.step), [PDF](drawings/lever_plate_right.pdf), [DXF](drawings/lever_plate_right.dxf) | US$22 (12 to 40), list no. CU05 |
| Foot Strip | 4 | Aluminum 5052-H32 or 6061-T6, 3.0 sheet | Anodized black, or as cut | 23.8 x 9.4 x 3 | [STEP](drawings/foot_strip.step), [PDF](drawings/foot_strip.pdf), [DXF](drawings/foot_strip.dxf) | US$10 (4 to 24), list no. CU10 |

## Print these bench tools first

Print the [test coupon](../print_coupon/README.md) before these. They are small, and they save you from the mistakes that glue makes permanent. All are PET-CF, in the folder `mechanical/link/bench`.

| Tool | What it is for |
|---|---|
| **Cam Trial** | The trial cam: a printed cam disc for round 1. Its grooves are a little wider than those of the metal cam. Never use it with springs or for work |
| **Spring Block** | A flat wedge with a long handle. It opens the hand to 78 mm and holds it there while you turn the springs from LOCK to WORK or back. Its sides are straight, so it slides out without a jerk. You hold it by the handle, so no hand comes between the knuckles |
| **Hold Block** | A small block, 54 mm wide. It holds the hand 50 mm open while there is no spring in it, or a locked one |
| **Arm Jig** | Holds both arms of one side while the glue sets, so the pins stand at the right distance and square |
| **Pin Gauge** | Shows how far each pin stands out of its part |

<!-- source: mechanical/link/tools.py -->

| Tool | Pieces | Material | Time each | Grams each |
|---|---|---|---|---|
| [Cam Trial](bench/print/stl/Cam_Trial.stl) | 1 | PET-CF | 2 h 32 | 41 |
| [Spring Block](bench/print/stl/Spring_Block.stl) | 1 | PET-CF | 5 h 02 | 70 |
| [Hold Block](bench/print/stl/Hold_Block.stl) | 1 | PET-CF | 1 h 08 | 15 |
| [Arm Jig](bench/print/stl/Arm_Jig.stl) | 1 | PET-CF | 1 h 22 | 20 |
| [Pin Gauge](bench/print/stl/Pin_Gauge.stl) | 1 | PET-CF | 22 min | 6 |

To make the print files:

    python mechanical/cadkit/printing.py <full path of mechanical/link/bench>

## Tools

- Hex keys 1.5, 2, 2.5 and 4 mm. The 4 mm key must be long.
- A small torque screwdriver, 0.2 to 1.2 N m. Two kinds of screws need more: 1.5 N m (M4 of the lever plates) is a push of 15 N, 100 mm away from the screw, 5 N m (M6 of the robot plate) is a push of 50 N there. A luggage scale shows you these forces.
- Soldering iron at 250 °C or less, with a tip for M3 inserts. An insert is a brass thread that you melt into the plastic.
- Drills 5 and 8 mm. The countersinks in the foot strips and in the motor plate need a 90 degree countersink and a slow drill, or order the parts with the countersinks cut.
- A straight rod of 8 mm and two of 5 mm, about 70 mm long.
- Vise that opens at least 115 mm, two small flat screwdrivers with blade and shaft 2 mm thick, steel ruler, side cutter, wire stripper, caliper, luggage scale, multimeter.
- Slow two-part epoxy, Loctite 638, 243 and 222, super glue, grease, clear varnish.
- Two wood blocks, 50 mm high or more, strong rubber bands, strong string, five long cable ties 292 x 4.8 mm, polyimide tape 5 mm wide.
- 24 V bench supply with a current limit, a USB cable with its 5 V wire cut, long pliers.
- For the brake test a stick 100 mm long, a foam block 60 mm wide, and a phone for slow motion video.
- Safety glasses, a dust mask, nitrile gloves for epoxy and Loctite. No gloves at the drill press.
- A second person for step 13. Alone, tie one string to a fixed hook.

What to buy and what it costs: [tools](../../bom/README.md#tools).

## Measure these things first

These sizes are not published, or differ from maker to maker. Ten minutes with a caliper now save a new part later.

| Measure | Good | If not |
|---|---|---|
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more, 5.0 by the drawing of the maker. Put your screws through the motor plate later: they must stand out 0.1 mm less than this depth | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 turns or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the cam disc |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more. CR3, UR3e and UR5e have 8 by their manuals | The screws go 6.3 mm in, a long one 6.9. An older UR5 (CB3) has only 6 mm: grind the four screws to 9.0 mm |
| Length of the whole motor | 45.3 mm or less | Sand the inside of the rear door, else it presses on the motor |
| Your 688 bearings, outside | 16.0 mm | Print the coupon again with your bearing, see [PRINT.md](../PRINT.md#print-the-test-coupon-first) |

<!-- source: tests/protocols/1_before_power.md, T01 A2 to A4. Recess 15 mm: drawings/cam_disc.pdf, the boss is 14.90 0/-0.05 -->

## Five rules for the whole build

1. **Inserts: 250 °C, slow and straight.** Let the brass sink in by its own heat. Stop when it is flush, never deeper. Press a cold flat bar on it until the plastic is hard. Then lay a steel ruler over it. An insert that stands out keeps two parts apart. An insert that sits too deep gets pulled out by its screw.
2. **Glue: only where the step says it, and thin.** Clean both faces with alcohol. In a bearing seat the glue goes on the outer ring only. One drop inside a bearing ruins it. Turn every bearing after one minute.
3. **Torque: use the value of the step, never more.** Plastic under a screw head creeps, which means that it slowly gives way. A tighter screw does not hold better there, it breaks the part.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) goes on the screws of motor, cam and lever plates. Loctite 222 (purple) goes on the four side screws of the foot, because they come out again. Use none on screws in plastic inserts: it can crack plastic.
5. **Dust: keep it out of the bearings.** Drill, sand and clean the printed parts before the first bearing comes out of its bag. Carbon fiber dust grinds. Sand wet or with a dust mask.


## Step 1: Get the back shell ready

About 40 minutes.

![Step 1](guide/step_01.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Back Shell | 1 | printed, PET-CF, [file](print/stl/Back_Shell.stl) |
| 2 | Foot Strip | 4 | made to order, [drawing](drawings/foot_strip.pdf), list no. CU10 |
| 3 | Ball bearing 688, 8 x 16 x 5 | 4 | [AliExpress 1005008537901204](https://www.aliexpress.com/item/1005008537901204.html), list no. SP01 |
| 4 | M3 heat-set insert | 3 | [McMaster-Carr 94459A130](https://www.mcmaster.com/94459A130/), list no. S26 |

**Tools:** soldering iron, 250 °C or less, with an M3 insert tip, tip and barrel at most 10 mm thick, sandpaper 120, slow two-part epoxy, robot plate, four M4 x 10 and grease, black marker, steel ruler, nitrile gloves, flat steel bar, cold.

> [!WARNING]
> Glue inside a bearing ruins it. Turn every bearing with a finger after one minute.

1. Glue in all four foot strips first, two in each shell.
2. Stand both empty shells, closed and dry, on the robot plate: if one ledge does not touch, file the other one.
3. Put a little grease on the edges of the plate and on the four M4 x 10.
4. Roughen the strips and their pockets with sandpaper and glue the strips in at the bottom of the narrow sides, countersink outside.
5. Keep the glue 3 mm away from the parting line, so the shells do not stick together.
6. Close the two shells again on the robot plate, press them down and put in the four M4 x 10 lightly.
7. A strip must be flush or up to 0.3 mm below the surface.
8. Wait 24 hours, then open the shells again.
9. Melt three M3 inserts into the lugs for the motor plate: stop 0.2 mm before they are flush and push the rest with a cold flat bar.
10. The motor plate must rest on the brass, so they end exactly flush, not proud and not deeper.
11. The steel ruler touches brass and plastic at the same time.
12. One went in deeper: lay thin foil on it when the motor plate goes on.
13. Blacken the outer rings of two bearings with a marker, they go into the two inner seats behind the door.
14. Try every 688 bearing dry in its seat, these four and the four of the front shell: it drops in by its own weight.
15. Sand a tight seat.
16. Then glue four 688-2RS bearings into the rear seats, glue only on the outer ring.
17. Then wait 24 hours, full load comes after 72 hours.

**Check:** Every bearing turns by hand with a light, even drag. The rubber seals cause it, that is normal.

## Step 2: Make the two leads, robot cable into the shell

About 90 minutes.

![Step 2](guide/step_02.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Robot cable, M8, 8 wires | 1 | [DigiKey 2223-CDM818-08A-01FRA-1M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-1M-67/16682042), list no. E36 |
| 2 | Cable Grommet | 1 | printed, TPU 95A, [file](print/stl/Cable_Grommet.stl) |
| 3 | Cable tie 2.5 x 99 | 2 | [DigiKey 298-1040-ND](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053), list no. E38 |

**Tools:** soldering iron, shrink sleeve, long nose pliers, polyimide tape, wire stripper, side cutter, meter, luggage scale.

> [!WARNING]
> In the robot cable RED IS GROUND and gray is +24 V. CubeMars does not say which motor contact is plus, so the lead does not go onto the motor before test 6 of the next step. Plus and minus swapped kills the board or the motor.

1. Cut the crimped wires in half, each half has one ready end for a board plug.
2. Motor lead: solder the cut ends straight into the cups of the bare motor plug: two 24 V wires into one big cup, two GND wires into the other, one CAN wire into each small cup, with shrink sleeves of only 5 mm.
3. It is 105 mm long, from the back of the motor plug to the top of the white board plug.
4. Robot cable: cut it to about 450 mm from its round plug, then take 45 mm of the jacket off the bare end.
5. Push this end from outside through the rear wall, put the grommet on, and pull 200 mm through so that you can work beside the shell.
6. Solder a crimped plug wire, cut to 40 mm, to the red, the white and the brown wire and put a shrink sleeve over each joint.
7. The gray wire is different, the one-time thermal fuse goes in between.
8. Cut both leads of the fuse to 30 mm and fold one of them back along its body.
9. Solder the straight lead to the crimped wire of pin 1, also 40 mm long.
10. Solder the folded lead to one more wire of 40 mm, and this wire to the gray one.
11. Touch each joint of the fuse for 3 seconds at most, else it opens.
12. The page electrical/olga_board/README.md shows every move.
13. Beep through the fuse at the end.
14. Robot plug, 4 pins: 1 is gray (24 V), 2 is RED (GND), 3 is white (A), 4 is brown (B).
15. Motor plug, 6 pins: 1 is CAN H, 2 is CAN L, 3 and 4 are GND, 5 and 6 are 24 V.
16. Insulate the four other robot wires one by one.
17. Pull the cable back until its jacket ends 28 mm inside the wall, press the grommet in, and tie the cable to its saddle with two cable ties.

**Check:** The meter beeps from each contact to the right wire and to no other, and from pin 1 through the thermal fuse to the gray wire. Pull the cable with 50 N on a luggage scale, it does not move in its ties.

## Step 3: Motor, motor plate, motor plug

About 30 minutes.

![Step 3](guide/step_03.jpg)

The same from the rear: the plug goes straight onto the motor, the tie holds its wires at the wall:

![Step 3](guide/step_03b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Motor AK45-10 | 1 | [CubeMars AK45-10 V3.0 KV75](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html), list no. MO01 |
| 2 | Motor Plate | 1 | made to order, [drawing](drawings/motor_plate.pdf), list no. CU06 |
| 3 | Motor plug with its wires | 1 | [AliExpress 1005008255764206](https://www.aliexpress.com/item/1005008255764206.html), list no. E39 |
| 4 | Cable tie 2.5 x 99 | 1 | [DigiKey 298-1040-ND](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053), list no. E38 |
| 5 | M3 x 8 countersunk screw | 3 | [McMaster-Carr 91294A128](https://www.mcmaster.com/91294A128/), list no. S05 |
| 6 | M2.5 x 8 countersunk screw | 3 | [McMaster-Carr 91294A035](https://www.mcmaster.com/91294A035/), list no. S03 |

**Tools:** 1.5 mm hex key, 2 mm hex key, Loctite 243, CubeMars PC adapter, 24 V bench supply with a current limit, USB cable with its 5 V wire cut, meter, side cutter, caliper, sandpaper 120.

> [!WARNING]
> Never longer screws than M2.5 x 8 here: the holes in the motor are 5 mm deep, the screws go in about 4.75. Only the last 1.7 mm have a thread, so do not tighten more. Put each screw through the plate first: what stands out must be 0.1 mm less than the depth of its hole, else grind the tip. A screw that stands on the bottom feels tight and holds nothing. Then count the turns by hand: 3.5 or more.

1. First set the motor in the PC tool of its maker: phase current 2.3 A, bus current 1.5 A, feedback 500 Hz, timeout about 100 ms (see software/firmware_ak/README.md, part 2, A).
2. Measure the length of the motor: 45.3 mm or less is good.
3. If it is longer, sand the inside of the rear door later, until the door closes.
4. Screw the motor plate to the front ring of the motor with three M2.5 x 8.
5. Slide both into the back shell from the front, the socket of the motor low on the side of the USB window.
6. Look from the rear: when the gap between motor and round opening is the same all round, about 0.7 mm, fix the plate with three M3 x 8.
7. The metal must rest on the brass of the inserts before you tighten them.
8. Do test 6 of electrical/olga_board/README.md with the motor lead now, it tells which contact is plus.
9. Switch the 24 V off and wait 10 seconds.
10. Only then push the lead straight onto the motor, later nobody can reach the plug.
11. Do part G of test T05 now (tests/protocols/1_before_power.md), with the tested board beside the shell.
12. In its line G2 the board gets no power, and the motor must feel clearly heavier when you turn it fast by hand.
13. If it does not, the brake does not work, and no spring may go into this hand.
14. In its line G6 turn the motor disc counterclockwise, seen from the front: the angle must grow.
15. If it falls, stop and do part 2, B5 of software/firmware_ak/README.md first.
16. Then switch the 24 V off, wait 10 seconds and take the board off the lead.
17. Leave the other end of the lead in the board beside the shell, and do part B, only listen, of the first start in software/firmware_ak/README.md.
18. It shows that the angle grows in the right direction.
19. Switch the 24 V off, wait 10 seconds and pull the lead out of the board.
20. Tie its wires to the small wedge on the side wall, head of the tie to the rear, and lead them under the motor to the other side.

**Torque:** M2.5 in the motor: only 0.25 N m. M3 of the motor plate: 0.4 N m, only when the metal rests on the brass.

**Check:** The plug sits home and no wire stands in front of the motor plate, there the cam turns.

## Step 4: Pins and bearings into the arms

About 120 minutes.

![Step 4](guide/step_04.jpg)

The outer arm of the same side: two pins, two bearings. The other side is its mirror image:

![Step 4](guide/step_04b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Inner Arm Right | 1 | printed, PET-CF, [file](print/stl/Inner_Arm_Right.stl) |
| 2 | Inner Arm Left | 1 | printed, PET-CF, [file](print/stl/Inner_Arm_Left.stl) |
| 3 | Outer Arm Left | 1 | printed, PET-CF, [file](print/stl/Outer_Arm_Left.stl) |
| 4 | Outer Arm Right | 1 | printed, PET-CF, [file](print/stl/Outer_Arm_Right.stl) |
| 5 | Lever Plate Left | 1 | made to order, [drawing](drawings/lever_plate_left.pdf), list no. CU05 |
| 6 | Lever Plate Right | 1 | made to order, [drawing](drawings/lever_plate_right.pdf), list no. CU05 |
| 7 | Pin 8 x 24 | 6 | [JLCMC BACA-M1G1-D8-L24](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance), list no. SP03 |
| 8 | Pin 8 x 12 | 2 | [JLCMC BACA-M1G1-D8-L12](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance), list no. SP04 |
| 9 | Ball bearing 695, 5 x 13 x 4 | 8 | [AliExpress 1005008537901204](https://www.aliexpress.com/item/1005008537901204.html), list no. SP25 |
| 10 | Hex sleeve M4 x 8 | 6 | [DigiKey 732-10534-ND](https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/970080471/6174754), list no. SP10 |
| 11 | Pin 5 x 10 | 2 | [JLCMC BACA-M1G1-D5-L10](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance), list no. SP06 |

**Tools:** arm jig and pin gauge (print them, folder link/bench), 8 mm drill, 8 mm rod, 70 mm long, two 5 mm rods, slow two-part epoxy, Loctite 638, 2.5 mm hex key, nitrile gloves for the glue, caliper.

> [!WARNING]
> Give Loctite 638 a day before you go on. On aluminum it has about half of its best strength then, much more than these pins need. It opens only with heat, so check the pins with the gauge before it sets. Left and right arms are mirror images: the bed of the lever plate belongs to the front, the side of the cam.

1. Lay the two lever plates down with the countersinks up.
2. They are a mirror pair, like a left and a right shoe.
3. Each one must lie flat in the bed of its arm with the countersinks in front, else the shop made two equal ones.
4. Run an 8 mm drill by hand through the front and the rear pin hole of every arm in one pass.
5. Try the hex sleeves in their holes, they must slide in, else file the holes.
6. Put on nitrile gloves.
7. Glue three sleeves into each inner arm: screw the lever plate on lightly with its M4 screws, push an 8 mm rod through plate and rear pin hole, and let the epoxy set like this.
8. Next day take the plates off and glue in their pins with Loctite 638: 8 x 12 stands 0.3 mm out at the rear, 5 x 10 stands 4.6 mm out at the rear, the side of the roller.
9. In front it may stand 0.9 to 1.9 mm out.
10. Hold the gauge across the plate.
11. Measure the two 8 x 12 pins first: 12.1 long or less is good, else grind one end.
12. Glue the 8 x 24 pins into the arms on the arm jig: one into each inner arm, 5.85 mm out over the flat face of the arm (5.15 mm over the small collar), two into each outer arm down to the stop.
13. While the glue sets, push the pins of all four arms to the same side of the jig holes.
14. Try the knuckle with one shim dry between the two bearings of every arm tip, it goes in by hand, else sand its flat side.
15. Then glue two 695-2RS bearings into each arm tip and push a 5 mm rod through both.
16. Leave both arms of one side on the jig for 24 hours.

**Check:** The gauge touches pin and face at the same time. Every bearing turns by hand, no glue on the seals.

## Step 5: Knuckles, arm sets into the shell

About 70 minutes.

![Step 5](guide/step_05.jpg)

The steel flange nut goes in from the front, its flange toward the finger seat:

![Step 5](guide/step_05b.jpg)

The shims lie on the flat side of the knuckle, between knuckle and rear bearings:

![Step 5](guide/step_05c.jpg)

Both sets go in from the front, without springs:

![Step 5](guide/step_05d.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Knuckle Seat | 2 | printed, PET-CF, [file](print/stl/Knuckle_Seat.stl) |
| 2 | M5 flange nut, steel | 2 | [McMaster-Carr 90374A111](https://www.mcmaster.com/90374A111/), list no. S27 |
| 3 | Pin Cap | 4 | printed, TPU 95A, [file](print/stl/Pin_Cap.stl) |
| 4 | Pin 5 x 36 | 4 | [JLCMC BACA-M1G1-D5-L36](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance), list no. SP05 |
| 5 | Shim 5 x 7 x 0.5 | 4 | [AliExpress 1005001878233881](https://www.aliexpress.com/item/1005001878233881.html), list no. SP11 |

**Tools:** hold block (print it, folder link/bench), an M5 x 16 from step 9, for a test, slow two-part epoxy, grease, 5 mm drill, rubber bands, super glue, steel ruler, nitrile gloves, caliper.

> [!WARNING]
> Leave springs, spring posts and spring tubes in their box until step 12. The board must be plugged into the motor before the first spring comes into the hand.

1. This step has no springs, so nothing is under tension.
2. Press a steel flange nut M5 into the slot of each knuckle, from the front, flange toward the seat of the finger, until it snaps behind the two small ribs.
3. Turn an M5 x 16 in through the seat to test it: it must turn easily, take it out again.
4. Later the arms cover the slot, so the nut cannot get lost.
5. Turn a 5 mm drill by hand through both pin holes.
6. Put a shim with a little grease on each hole of its flat side and hold the knuckle between its two arms, flat side to the rear.
7. Push both 5 x 36 pins in from the rear: first dry through the rear bearing, then a thin film of epoxy into the rear half of the knuckle hole, then until its rear end lies 2.9 mm deep in the arm, measured with the depth rod of the caliper.
8. Close the holes with the soft caps, one drop of super glue under each disc, and wait 24 hours.
9. Now you have two arm sets, each with an inner arm, an outer arm and a knuckle.
10. Push both sets from the front into the rear bearings.
11. Put the hold block between the knuckles, right below the faces for the fingers, and a rubber band round both knuckles.
12. The hand now stands 50 mm open, that is the right place for the next two steps.

**Check:** Each knuckle turns freely between its arms, and the hold block sits between them without force.

## Step 6: Cam on the motor, rim guard

About 25 minutes.

![Step 6](guide/step_06.jpg)

In place, hand 50 mm open: the small dot is on the side of the USB window:

![Step 6](guide/step_06b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Cam Disc | 1 | made to order, [drawing](drawings/cam_disc.pdf), list no. CU04 |
| 2 | Rim Guard | 1 | printed, TPU 95A, [file](print/stl/Rim_Guard.stl) |
| 3 | Stop Strip | 4 | [McMaster-Carr 1376N13](https://www.mcmaster.com/1376N13-1376N134/), list no. SP16 |
| 4 | M2.5 x 8 countersunk screw | 3 | [McMaster-Carr 91294A035](https://www.mcmaster.com/91294A035/), list no. S03 |

**Tools:** trial cam (print it, folder link/bench), 1.5 mm hex key, super glue.

> [!WARNING]
> The trial cam works only without springs and with 0.3 N m at most. Order the metal cam when steps 5 to 11 have gone well with it.

1. Take the printed trial cam from the folder link/bench, the metal cam comes in step 12.
2. The hold block is still in, so the hand stands 50 mm open.
3. Turn the motor disc by hand until the cam goes on with its small dot on the side of the USB window, a little above the middle.
4. Fix it with three M2.5 x 8.
5. Turn it by hand over the full way, nothing may rub.
6. Only then glue the four rubber strips into the round ends of the grooves.
7. One of them would cover the head of a cam screw: cut about 1.5 mm off its corner, so that the 1.5 mm key and the screw still pass.
8. Now lay the rim guard in from the front, the soft arch over the cam.
9. It keeps chips off the cam.
10. Later the lever plates stand in its way.

**Torque:** Trial cam: only until it does not move. Metal cam in step 12: 0.45 N m with Loctite 243, and once more after the first 100 grips.

**Check:** The dot stands on the side of the USB window, and the rim guard does not touch the cam.

## Step 7: Lever plates with rollers

About 30 minutes.

![Step 7](guide/step_07.jpg)

The roller, seen from the rear: plate, two shims, bearing:

![Step 7](guide/step_07b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Lever Cover Right | 1 | printed, PET-CF, [file](print/stl/Lever_Cover_Right.stl) |
| 2 | Lever Cover Left | 1 | printed, PET-CF, [file](print/stl/Lever_Cover_Left.stl) |
| 3 | Ball bearing 695, 5 x 13 x 4 | 2 | [AliExpress 32819517870](https://www.aliexpress.com/item/32819517870.html), list no. SP02 |
| 4 | M4 x 10 countersunk screw | 6 | [McMaster-Carr 91294A190](https://www.mcmaster.com/91294A190/), list no. S11 |
| 5 | M2.5 x 5 countersunk screw | 2 | [McMaster-Carr 91294A012](https://www.mcmaster.com/91294A012/), list no. S01 |
| 6 | Shim 5 x 7 x 0.5 | 4 | [AliExpress 1005001878233881](https://www.aliexpress.com/item/1005001878233881.html), list no. SP11 |

**Tools:** 2.5 mm hex key, 1.5 mm hex key, feeler gauge, grease, Loctite 243 (only in step 12).

> [!WARNING]
> Do not press a plate in with force. If the roller does not drop into its groove, turn the cam a little.

1. Put two shims and then one 695ZZ bearing on each roller pin: both shims lie between plate and bearing.
2. A little grease holds them.
3. The hold block is still between the knuckles.
4. Turn the cam by hand until both grooves stand under the rollers, the dot is then on the side of the USB window.
5. Push each plate into its arm, countersinks in front, and fix it with three M4 x 10.
6. Hook the covers in at the top, swing them down over the pin, one M2.5 x 5 each.
7. Take rubber band and hold block out.
8. Nothing pulls on the arms, so you can move the hand slowly from closed to open and back.

**Torque:** M4: 1.5 N m. M2.5 of the cover: only until the cover does not move, about 0.1 N m, with thread lock. In this first round everything comes apart again, so leave the thread lock out until step 12.

**Check:** Turn the cam until the hand is about half open. Measure from the middle of the shell to both knuckles: the two distances differ by 2 mm at most. If one runs ahead, the cam sits half a turn wrong. With the hand closed the dot stands at the top. Push each arm to the rear: 0.5 mm of air or more between lever plate and cam. Less: take one of the two shims off this roller pin. Does the lever plate itself have less than about 0.4 mm of air to the cam? Lay one paper ring, 0.1 mm, over the rear pin between arm and rear bearing.

## Step 8: Front shell

About 40 minutes.

![Step 8](guide/step_08.jpg)

The front shell from inside: four bearings, two inserts:

![Step 8](guide/step_08b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Front Shell | 1 | printed, PET-CF, [file](print/stl/Front_Shell.stl) |
| 2 | Ball bearing 688, 8 x 16 x 5 | 4 | [AliExpress 1005008537901204](https://www.aliexpress.com/item/1005008537901204.html), list no. SP01 |
| 3 | M3 x 50 countersunk screw | 2 | [McMaster-Carr 92125A151](https://www.mcmaster.com/92125A151/), list no. S10 |
| 4 | M3 heat-set insert | 2 | [McMaster-Carr 94459A130](https://www.mcmaster.com/94459A130/), list no. S26 |

**Tools:** 2 mm hex key, sandpaper 120, soldering iron with an M3 insert tip, slow two-part epoxy, feeler gauge, steel ruler, nitrile gloves.

> [!WARNING]
> Do this without springs, they would push the bearings out of place while the glue is soft. Do not pull a gap closed with the screws. If it does not close by hand, a bearing sits crooked, or the three thin ribs in the socket of a post are too thick: scrape them.

1. The day before: melt two M3 inserts into its posts, flush or up to 0.1 mm below, never proud.
2. Try everything dry first, bearings and shell on: each arm may move 0.1 to 0.6 mm to front and rear.
3. More than 0.6: lay paper rings, 12.5 mm inside and 15.8 mm outside, into the front bearing seats, one sheet is 0.1 mm.
4. No steel shims there, they rub on the seal.
5. Less than 0.1: sand the small round collar of this arm a little.
6. Put on nitrile gloves.
7. Then glue the four 688-2RS bearings in, glue only on the outer ring, and push the shell on at once: the four pins go into the bearings, the posts into their sockets.
8. Put in the two M3 x 50 from the rear.
9. Press the arms gently to the front and move the hand slowly over its whole way for the first minutes, so the bearings find their place.
10. No spring is in, so nothing pulls on the soft glue.
11. Then wait 24 hours, full load comes after 72 hours.

**Torque:** M3 x 50: only 0.2 N m, the printed posts carry their pull.

**Check:** The hand moves over its whole way with an even drag, and each arm has 0.1 to 0.6 mm of play to front and rear.

## Step 9: Fingers, first check by hand

About 25 minutes.

![Step 9](guide/step_09.jpg)

Drop the washer and the screw in from the tip side:

![Step 9](guide/step_09b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Hard Finger 62 | 2 | printed, PET-CF, [file](print/stl/Hard_Finger_62.stl) |
| 2 | TPU Pad 62 | 2 | printed, TPU 95A, [file](print/stl/TPU_Pad_62.stl) |
| 3 | M5 x 16 socket head screw | 2 | [McMaster-Carr 95263A374](https://www.mcmaster.com/95263A374/), list no. S18 |
| 4 | M5 washer | 2 | [DigiKey H769-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980), list no. S24 |

**Tools:** 4 mm hex key, long, caliper, steel ruler, needle file, sandpaper 120, kitchen foil.

> [!WARNING]
> Find every hard spot now. With springs in you cannot feel it any more, and the hand can hurt you.

1. Slide a soft pad into the grooves of each finger from its open side until it clicks.
2. Put each finger on its knuckle with the key in the groove.
3. If the key is tight, file it until it goes in without force.
4. One M5 x 16 with washer, from the tip side through the finger.
5. Close the hand until the pads touch lightly, press them together, and only then tighten the two M5.
6. Is one end of the closed pads open more than 0.5 mm?
7. Lay kitchen foil, folded to 0.1 mm, under one end of a finger foot.
8. Tips apart: under the outer end.
9. Lower ends apart: under the inner end. 0.1 mm moves the tip about 0.2 mm.
10. Does one closed finger stand more than 0.5 mm higher than the other?
11. Sand its top.
12. Now move the hand by hand from closed to open and back, there is still no spring in it.
13. Measure the opening between the pads when the hand is closed, about half open and fully open.
14. Look at rim guard, lever plates and shell on the way, nothing may touch the moving parts.

**Torque:** M5: 0.55 N m, not more, again after one day.

**Check:** The two pads meet in the middle over their full length. Fully open the hand measures 138 to 142 mm. The distances of both fingers from the middle always differ by 2 mm at most.

## Step 10: Board

About 40 minutes.

![Step 10](guide/step_10.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Board | 1 | [JLCPCB own Gerber file](https://cart.jlcpcb.com/quote), list no. E03 |

**Tools:** clear varnish, polyimide tape, 10 mm, tape, polyimide tape, cut to strips of 5 mm, feeler gauge, tweezers, meter, 24 V bench supply with a current limit, needle file.

> [!WARNING]
> First test the board on the bench, in the order of electrical/olga_board/README.md. Never push a plug in or pull it out while the 24 V are on. From now on the motor stays plugged into the board: the brake works only like this.

1. Spray a strip of 10 mm along the front edge of the tested board with clear varnish, plugs and sockets covered with tape, and let it dry.
2. Hold the board behind the shell, USB socket on the side of the USB window.
3. Connect the robot cable to the bench supply and switch the 24 V on.
4. Measure in the robot plug, +24 V must stand between pin 1 and pin 2.
5. Switch the 24 V off and wait 10 seconds.
6. Now push both plugs into the board: the 4 pin robot plug at the rear, the 6 pin motor plug in front of it.
7. Bind the thermal fuse onto the resistor R11 with polyimide tape, as electrical/olga_board/README.md says.
8. Its bent lead must not reach the middle of the holes in row 18, because the cam disc turns there.
9. Slide the board into its rails and hold the robot cable aside, so that it does not get under the board.
10. If the board is tight, take it out again and file the thin ribs of the rails.
11. Lay the spare wire flat above the plugs, away from the motor plate.

**Check:** A USB-C plug goes in through the side window. Both plugs sit home, and the thermal fuse lies firmly on R11. Its bent lead does not reach the middle of the holes in row 18. Turn the cam by hand: a 0.3 mm feeler gauge passes between board and cam over the whole way. If not, the board is bent or not pushed to the rear.

## Step 11: Rear door, USB flap, trial run

About 45 minutes.

![Step 11](guide/step_11.jpg)

The door from inside, with its two inserts and the tongue at the top:

![Step 11](guide/step_11b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Rear Door | 1 | printed, PET-CF, [file](print/stl/Rear_Door.stl) |
| 2 | USB Flap | 1 | printed, TPU 95A, [file](print/stl/USB_Flap.stl) |
| 3 | M3 x 8 countersunk screw | 2 | [McMaster-Carr 91294A128](https://www.mcmaster.com/91294A128/), list no. S05 |
| 4 | M3 heat-set insert | 2 | [McMaster-Carr 94459A130](https://www.mcmaster.com/94459A130/), list no. S26 |

**Tools:** 2 mm hex key, soldering iron with an M3 insert tip, steel ruler, 24 V bench supply with a current limit, USB cable with its 5 V wire cut, sandpaper 120, knife.

> [!WARNING]
> No wire may lie between door and motor. The command trial link is only for a hand without springs. Type silent only in this trial, or when test T07 asks for it.

1. Melt two M3 inserts into the lugs of the door, flush or up to 0.1 mm below, never proud.
2. Do it slowly, the wall beside them is thin.
3. If it bulges, sand it flat.
4. Try the door: if it does not drop in, sand its edge.
5. Hook its tongue in at the top, swing the door shut and fix it from the two narrow sides with M3 x 8.
6. Its ribs hold the board.
7. Now the motor moves the hand for the first time, still without springs and with the trial cam.
8. Lay the hand on the table and keep your hands away from the arms.
9. Do part C of the first start in software/firmware_ak/README.md, part B comes from step 3.
10. With the 24 V off, move the hand by hand to about half open.
11. Limit the 24 V to 1 A, switch them on, and type the command trial link.
12. The hand closes first, then it opens.
13. If it opens first, type off and do part B again.
14. Then switch the 24 V off, wait 10 seconds, and take the robot cable off the supply and the USB cable out.
15. Press the USB flap into its window.
16. If it is too big, trim it with a knife.
17. Order the metal cam only when the board has said good.

**Torque:** M3 of the rear door: 0.2 N m.

**Check:** The gap round the door is the same everywhere. The board says good, and the tightest place is 0.3 N m or less.

## Step 12: Metal cam, first spring

About 180 minutes.

![Step 12](guide/step_12.jpg)

The spring in its cartridge, left the tube, right the post. In the vise: press, turn the line of the post to the TWO lines (LOCK), put a cable tie with 12 mm of slack round both flanges, open the vise slowly, and pull the tie tight before the spring leaves the vise:

![Step 12](guide/step_12b.jpg)

The arm set with its locked spring. The inner arm is left out of the picture: the post sits on its stud. The tube sits on the stud of the outer arm:

![Step 12](guide/step_12c.jpg)

The gap between the two arms. Through it both screwdrivers reach the flanges, from the front and only without the front shell:

![Step 12](guide/step_12d.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Closing spring | 2 | [McMaster-Carr 9657K517](https://www.mcmaster.com/9657K517/), list no. SP13 |
| 2 | Spring Post | 2 | printed, PET-CF, [file](print/stl/Spring_Post.stl) |
| 3 | Spring Tube | 2 | printed, PET-CF, [file](print/stl/Spring_Tube.stl) |

**Tools:** safety glasses, vise and cloth, spring block and hold block (print them, folder link/bench), two small flat screwdrivers, blade and shaft 2 mm thick, long cable ties, 292 x 4.8 mm, side cutter, strong rubber bands, two wood blocks, 50 mm high or more, hex keys 1.5, 2 and 2.5 mm, Loctite 243, super glue, 24 V bench supply with a current limit, USB cable with its 5 V wire cut.

> [!WARNING]
> Glasses on from the first spring to the end of step 13. A locked spring holds about 140 N, never look along it. Do this step and stage 1 of the brake test on one day, a locked spring must not wait overnight. Nobody has tried the brake yet: from the moment the spring is on WORK, no finger goes between the arms or between the fingers of the hand. While a spring is locked, never close the hand below 45 mm, else the spring slips off its studs and jams. If the front shell does not go on by hand, do not hammer: move the arms a little with a wood stick.

1. The metal cam has come, and it runs without springs first.
2. Switch the 24 V off, wait 10 seconds, take the robot cable off the supply and the USB cable out.
3. The motor stays plugged into the board, because the turning motor feeds the brake.
4. Unscrew the two M3 x 50 and pull the front shell off to the front, its glued bearings slide off the pins.
5. Put the hold block between the knuckles.
6. Take off the lever covers, the lever plates, the rim guard and the trial cam.
7. Roll one of the two rollers through both grooves of the metal cam.
8. If it sticks anywhere, send the cam back.
9. Rub a thin film of bearing grease into both grooves with a finger and wipe off what stands proud: the rollers are ball bearings and roll, the grease only protects the surface.
10. Put the metal cam on as in step 6, with four new rubber strips and still without Loctite, then rim guard, lever plates, covers and front shell.
11. Take the hold block out, move the hand by hand over its whole way, leave it about half open, take the USB flap out, and do the trial run of step 11 once more.
12. It must close first again.
13. Go on only when the board says good.
14. Switch the 24 V off, wait 10 seconds, take robot cable and USB cable out, and press the USB flap in.
15. Take off front shell, covers, lever plates, rim guard and cam as before.
16. Now lock ONE spring, glasses on.
17. Look at the edges of the two flanges first.
18. The tube has an arrow between ONE line and TWO lines, the post has only a single line.
19. The line of the post shows how the lock stands.
20. Over the TWO lines it is on LOCK, over the ONE line it is on WORK.
21. Put spring post, spring and spring tube together.
22. Turn the post until its line stands two notches beyond the TWO lines, on the side away from the arrow.
23. Only like this its two lugs find the open slots of the tube.
24. Set the parts into the vise, so that about 8 mm of both flanges stand above the jaws.
25. Close the vise slowly.
26. If it gets hard at once when the jaws are 80 mm apart, the lugs stand on the edge of the tube, so open the vise and turn the post a little.
27. Close the vise until the parts stop, the jaws are then about 53 mm apart.
28. Put the two small screwdrivers into notches above the jaws and turn the post along the arrow, two notches, until its line stands over the TWO lines (LOCK).
29. There it stops.
30. Leave the vise closed and put a long cable tie lengthwise round both flanges, beside the hole, where they stand above the jaws.
31. Close the tie, but leave about 12 mm of slack in the loop.
32. The spring gets nearly 6 mm longer until the lock holds it, and the tie runs along it twice.
33. A tie that is too short stops the spring in the one place where the lock can still turn open.
34. Only now open the vise slowly, until the lock holds and the jaws let go.
35. The tie must still hang loose then, else close the vise again and take a longer loop.
36. Pull the tie tight before you take the spring out of the vise.
37. Pull the arm set on the side of the USB window out of the shell to the front.
38. On the table, hold its arms as if the hand was 20 to 30 mm open, and swing the outer arm away.
39. Lay the spring on the stud of the inner arm, the end with the post first, the cable tie on the side away from the middle of the hand.
40. Put a second long cable tie loosely round both arms, a little above half their length.
41. Swing the outer arm back until its lower end is still 20 mm away.
42. Cut the tie round the flanges with the side cutter and pull it out, now the lock and the second tie hold the spring.
43. Close the outer arm, its stud goes into the spring tube, and pull the second tie tight, until the spring sits firmly on both studs.
44. Push the arm set into its rear bearings again, put the hold block between the knuckles and two rubber bands round both knuckles.
45. Put the metal cam on, this time with Loctite 243, then the rim guard.
46. Cut the tie round the arms and pull it out, from here on the rear bearings and the knuckle hold the arms together, and the lock keeps the spring short.
47. Put the lever plates and covers on, with Loctite 243.
48. Leave the front shell off, it would hide the lower flange of the spring.
49. Lay the hand on its back on two wood blocks, one under the shoulders and one under the foot, so that the cable hangs between them.
50. Take the rubber bands and the hold block away.
51. Hold the foot with one hand, and with the other hand push the spring block in from above, nose first, right below the fingers, until its stop touches the arms.
52. It gets harder until the wide part lies between the arms.
53. Now the hand stands 78 mm open, and the spring block holds it by friction.
54. Reach the two flanges of the spring from the front with two small screwdrivers, through the gap between the inner and the outer arm.
55. Turn both flanges together until the arrow stands in front and a notch of the lower flange shows in the gap.
56. Hold the lower flange still and turn the upper one along the arrow, one notch at a time, two notches in all, until its line stands over the ONE line (WORK).
57. There it stops.
58. From now on the spring pushes with its full force, and only the spring block holds the hand open.
59. Hold the front shell only by its outside and push it on, it passes behind the handle of the spring block.
60. Lift the hand by its foot and put the two M3 x 50 in from the rear, 0.2 N m.
61. Clamp the foot softly in the vise, with cloth in the jaws.
62. Pull the spring block out slowly by its handle, and keep your other hand away from the gripper.
63. The spring closes the hand, and the motor should brake it.

**Torque:** Cam M2.5: 0.45 N m. Lever plates M4: 1.5 N m. Covers M2.5: about 0.1 N m. M3 x 50: 0.2 N m.

**Check:** The line of the upper flange stands over the ONE line, and the hand creeps shut until the pads meet. If it snaps shut, stop, leave it closed, and go to the table at the end of this page.

## Step 13: First tests on the bench

About 180 minutes.

![Step 13](guide/step_13.jpg)

**Tools:** safety glasses, a second person, or a fixed hook, 24 V bench supply with a current limit, strong string, stick 100 mm long, foam block 60 mm wide, luggage scale, long pliers, phone for slow motion video, vise and cloth, all tools of step 12.

> [!WARNING]
> Glasses on. Open the hand only with the two loops of string or with the spring block, never with your fingers between the arms or the fingers. Do it only while the motor is plugged into the board. Never reach between open fingers while the 24 V are on: when the motor electronics fail, the hand snaps shut in a quarter of a second and nothing stops it.

1. The hand is not on the robot yet, and its robot cable is connected to nothing.
2. The foot stands softly clamped in the vise, one spring is in, the hand is closed.
3. Do T01 part B, all lines that need neither the second spring nor the robot plate.
4. Then do T06 stage 1 with this ONE spring and without any power.
5. Open the hand with the two loops of string and put the stick in with pliers, as the test page says.
6. Pull the stick out from 2 m away.
7. The hand must creep shut five times.
8. Only when this stage has passed, the second spring goes in.
9. Take the hand out of the vise and lay it on its back on the two wood blocks.
10. Put one loop of string round each finger, and pull the fingers apart to about 60 mm.
11. A second person holds the foot and pushes the spring block in until its stop, alone you tie one loop to a fixed hook.
12. Lift the hand by its foot, take the two M3 x 50 out, and pull the front shell off.
13. Lock the first spring again: hold its lower flange still and turn the upper one against the arrow, two notches, until its line stands over the TWO lines (LOCK).
14. Pull the spring block out by its handle, the hand stops by itself at about 60 mm, because the locked spring gets no longer.
15. Push the arms together from outside to 50 mm, put the hold block between the knuckles and two rubber bands round both knuckles.
16. Take off covers and lever plates.
17. From here on nothing brakes the hand, only the lock holds the first spring.
18. Put a long cable tie tightly round both arms of the first side at once, a little above half their length.
19. Then take off rim guard and cam.
20. Take off rubber bands and hold block, pull both arm sets out to the front, and lay the first one aside.
21. Lock the second spring and put it into the other arm set exactly as in step 12.
22. Push both sets into their rear bearings and go on as in step 12, until the spring block is in and the hand stands 78 mm open.
23. Turn BOTH springs to the ONE line (WORK), put the front shell on with its two screws, hold the hand by its foot, and pull the spring block out slowly by its handle.
24. The hand must creep shut.
25. Measure both springs, lines B6 and B7 of T01, with the hand loose on the table.
26. Then do T07 part A, the first run: home and park.
27. Then do T06 stages 2 and 3 with both springs.
28. Parts B and C of T07 come after that.
29. The pages are tests/protocols/1_before_power.md and tests/protocols/2_brake_and_size.md, each one has a sheet to fill in.

**Check:** The hand creeps shut every time. If it snaps shut even once, stop and take the springs out.

## Step 14: Robot plate on the robot

About 10 minutes.

![Step 14](guide/step_14.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Robot Plate | 1 | made to order, [drawing](drawings/robot_plate.pdf), list no. CU01 |
| 2 | Centring Ring | 1 | printed, PET-CF, [file](print/stl/Centring_Ring.stl) |
| 3 | M6 x 10 low head screw | 4 | [McMaster-Carr 93070A141](https://www.mcmaster.com/93070A141/), list no. S20 |
| 4 | Pin 6 x 12 | 1 | [McMaster-Carr 98380A149](https://www.mcmaster.com/98380A149/), list no. SP07 |

**Tools:** 4 mm hex key, sandpaper 1000.

> [!WARNING]
> Measure how deep the threads of your robot flange are first: 7 mm or more. The screws go 6.3 mm in. CR3, UR3e and UR5e have 8 mm by their manuals. An older UR5 (CB3) has only 6 mm: grind the four screws to 9.0 mm for it.

1. Press the 6 mm pin into the robot plate until 5.0 to 5.5 mm stand out on the side of the robot.
2. Rub it with 1000 grit paper until it slides into the robot flange by hand: in the flange its hole has a floor, a pressed pin never comes out again.
3. The printed ring goes into the round recess of the flange by hand too, sand it if it does not.
4. Lay the plate on, pockets up, and fix it with four M6 x 10 low head screws.
5. The plate stays on the robot.
6. OLGA Rail fits on the same plate.

**Torque:** M6: 5 N m, crosswise.

**Check:** The plate lies flat on the flange, no light shows under it.

## Step 15: Gripper onto the robot plate

About 10 minutes.

![Step 15](guide/step_15.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | M4 x 10 countersunk screw | 4 | [McMaster-Carr 91294A190](https://www.mcmaster.com/91294A190/), list no. S11 |

**Tools:** 2.5 mm hex key, Loctite 222, cable tie or tape.

> [!WARNING]
> Tool power off, no part in the fingers. Do not pull the foot down with the screws. Set the collision limit of the robot to the lowest force that it offers. The body is made for 50 N from the side at a fingertip, a printed shell starts to yield at about 125 N.

1. Put the foot over the plate, cable to the rear.
2. It must sit flat without force.
3. Look past each side screw: is there a gap between shell and plate?
4. Slide in strips of aluminum foil until it is filled, else the screw bends the wall for as long as the hand is mounted.
5. Four M4 x 10 from the two narrow sides, with a small drop of low strength thread lock.
6. Plug the cable in.
7. The plug on the robot turns with the hand, so the cable needs no loop: lay the rest in a flat coil beside the foot and tie it there.
8. Never tie it to the arm behind the last joint, it would wind up and tear.
9. To change to OLGA Rail take out only these four screws and the robot plug.
10. Tighten again after one day and after one week: these four, the two M3 x 8 of the door and the two M5 of the fingers, each at the value of its step.

**Torque:** M4: 1.0 N m, crosswise.

**Check:** The foot sits flush all round. When the tool power comes on, nothing moves. The hand never homes by itself: send the command for it, with everybody's hands away.

## Check by hand, before any power

Do this in step 13, when both springs are in and before the first run T07. Power off, robot cable out, the motor plugged into the board. Wear glasses. Open the hand only with the two loops of string. One "no" means: do not switch on.

- [ ] On both springs the line of the upper flange stands over the ONE line (WORK). No cable tie is left on them.
- [ ] The hand creeps shut by itself from 50 mm when you let the string loops go. Nobody holds it.
- [ ] The fingers move over the whole way without a hard spot.
- [ ] The two pads meet over their full length.
- [ ] No wire touches the cam, the arms or the motor plate.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight and has a line of paint across head and part. Later you see at once if one has turned.

The two forces of the springs are lines B6 and B7 of [T01](../../tests/protocols/1_before_power.md#t01-checks-before-the-first-power). Measure them only after stage 1 of the brake test.

<!-- source: 50 N: tests/protocols/1_before_power.md, T01 B8 -->

## The first tests, in this order

The hand is not on the robot yet. The bench supply gives the 24 V.

Every test has its own page with steps, danger and a sheet to fill in: [test plan](../../tests/README.md). Do not change the order. Each line makes the next one less dangerous.

1. [Board and motor without springs](../../tests/protocols/1_before_power.md): T01 part A, T02 and T05. You did them before the springs came in, and part G of T05 in step 3.
2. [Brake test, stage 1](../../tests/protocols/2_brake_and_size.md): one spring, no power. The hand must creep shut.
3. Second spring in as step 13 says, then the lines of [T01 part B](../../tests/protocols/1_before_power.md) that need both springs.
4. [First run](../../tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass): supply limited to 1 A, then `home link`. The hand looks for both ends of its way and learns them. **The fingers move.**
5. [Brake test, stages 2 and 3](../../tests/protocols/2_brake_and_size.md): both springs, power cut.
6. [Force](../../tests/protocols/4_force.md): do you get the force you ask for?
7. [Power cut with a part](../../tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut): does the part stay?

Never connect a normal USB cable while the 24 V are on. Use a cable with its 5 V wire cut.

## First run on the robot

1. Switch the tool power on and check 24 V in the plug of the robot by pin number, before the cable of the hand goes in. **Red is GND in the robot cable.** Then switch the tool power off and wait 10 seconds.
2. Do steps 14 and 15 with the tool power off. The plug on the robot turns with the hand, so the robot cable needs no loop for the last joint. Never tie it to the arm behind that joint, it would wind up and tear.
3. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
4. Set the collision limit of the robot to the lowest force that it offers, and its speed to 10 %. The body is made for 50 N from the side at a fingertip. By calculation a printed shell starts to yield at about 125 N, and 150 N can crack it.
5. When the tool power comes on, nothing moves. The hand never looks for its ends by itself. Send the command for homing only when everybody's hands are away.
6. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
7. Remember that the tips move. They stand about 20 mm farther from the robot when closed than when fully open. Teach the pose for the width of the part.
8. Then touch a soft block with 30 N or less, and lift it 50 mm.
9. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

For a long wait with people near, close the hand. In a running program the hand can also wait fully open: it parks there and the motor rests. A knock can release a parked hand, so nobody reaches in. Not parked, let it wait at <!--=link.wait_opening_mm-->60<!--/--> mm or less.

**Before you reach between the fingers,** put a block between the knuckles, 5 mm smaller than the opening. Use long pliers for it. Then switch the tool power off. Only then reach in. When you are done, take your hands out first, then pull the block out with the pliers. A parked hand alone is not enough: it can close when something bumps it or when the motor gets a wrong command.

<!-- source: 20 mm: numbers link.tip_closed_mm and link.tip_open_mm. 10 %, 30 N, 50 N: SAFETY.md. 125 N: strength runs of the printed shells. No homing at power on: software/firmware_ak/README.md, part 6 -->

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps.

| When | What |
|---|---|
| After the first 100 grips | The three screws of the cam |
| After one day | Finger screws, four side screws of the foot, motor plate, rear door |
| After one week | The same once more |
| After every crash | Look at the foot, its four side screws and all arm joints. Search for cracks and white lines |

## Care and parts that wear

| Part | What to do | When |
|---|---|---|
| Pads | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Chips | Point the fingers down, then wipe or brush them away. Blow only outward, never into the body | every day in a bin with chips |
| Cam grooves and rollers | Look for dirt and marks, a thin film of light grease | every 10,000 grips |
| Brake | Short brake test, see [T21](../../tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |
| Bearings | Feel the play at the fingertip. Change a bearing that is rough or loose | when the play grows |

Nobody has run this hand yet, so nobody knows how long the parts live. Write down what you see.

<!-- source: 10,000: tests/protocols/7_wear_and_samples.md, T21 step 6. Grease and grooves: our guess, no test yet -->

How to change the board, the motor, a spring or a finger: [Service](DESIGN.md#service).

## When something is wrong

| What you see | Why | What to do |
|---|---|---|
| A pin or bearing does not go into its printed hole | The printer makes holes small | Drill by hand with the real size. Do not press with force, an arm splits between its layers |
| A bearing turns roughly after gluing | Glue inside, or the seat is too tight | Push it out at once while the glue is soft. Take a new one |
| The front shell leaves a gap | One bearing sits crooked, or a pin stands too far out | Take the shell off and look. Never pull the gap closed with the screws |
| One finger runs ahead of the other | The cam sits half a turn wrong, or a roller is not in its groove | Lever plates off, dot of the cam to the top, try again |
| The hand is hard to move at one place | A screw head or a wire touches the cam, or the groove has a burr | Turn slowly, find the place, look inside with a lamp |
| The hand does not close by itself | A spring is still on LOCK (its line stands over the TWO lines), or something rubs | Look at the lines from the front, with a lamp, no finger between the arms. Then take the springs out as in [Change a spring](DESIGN.md#service) and look for the hard spot |
| It snaps shut, even once | The brake does not work | Leave it closed. Take the springs out as in [Change a spring](DESIGN.md#service): the spring block opens the hand, never your fingers. Then go to [How the brake works](../../electrical/olga_board/README.md#how-the-brake-works) and test the board again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Look at the springs, then type `home link` |
| It does not stay parked | Dirt or wear at the cam | Clean the grooves. The motor holds the hand open until then, and without 24 V it closes |
| The fingertips have play | A finger screw is loose, or a bearing moves in its seat | Tighten the finger screw. If it stays, glue the bearing again |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
