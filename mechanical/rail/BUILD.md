# Build OLGA Rail

OLGA Rail is the hand with two jaws on steel rails, for a table and for parts that must sit straight. This page takes you from a table full of parts to a hand on the robot, in <!--=rail.steps-->15<!--/--> steps with pictures.

> **Status: designed, not built, not tested.** You may be the first to build it. Every number here is calculated or guessed. Stop when something does not fit as described, and look for the reason.

![OLGA Rail, the parallel gripper: a black printed body with two fingers that slide on steel rails, half open](../../docs/img/rail_hero.jpg)

| | |
|---|---|
| Parts | <!--=rail.printed_pieces-->19<!--/--> printed, <!--=rail.metal_pieces-->10<!--/--> made of metal, <!--=rail.bought_pieces-->152<!--/--> bought |
| Finished hand | <!--=rail.mass_kg-->1.40<!--/--> kg, opens <!--=rail.opening_mm-->140<!--/--> mm |
| Price of all parts, bought new | C$<!--=rail.cost_all_cad-->1,230<!--/--> |

**Read first:** [SAFETY.md](../../SAFETY.md) · [Print the parts](../PRINT.md) · [Order the metal parts](../ORDER_METAL.md) · [Parts list](../../bom/README.md) · [How the drive works](../../subsystems/drive_rail.md)

> [!WARNING]
> The springs always pull the hand closed, also without power. A stretched spring that slips off its plug flies. Wear glasses when you handle springs. With 24 V on, keep your hands away from an open hand.
>
> **From step 7 on nobody opens the jaws with their hands.** Two loops of string do that, and only while the tested board is plugged into the motor lead. Then the turning motor feeds the brake, and the hand should creep shut when a string slips. Without the board nothing slows the jaws down. Nobody has tried this brake yet, so your fingers never go between the jaws.

## How long it takes

About <!--=rail.build_h-->11<!--/--> hours of work with your hands, the sum of the times in the steps below. It is a guess, nobody has built one yet.

Nearly everything is screwed, so there is little waiting. Epoxy holds the four foot strips and needs 24 hours. The gear is glued on its hub with Loctite 638, a strong metal glue. Give it one day before the first full torque, without activator. So glue the gear early.

<!-- source: glue times: mechanical/link/steps.json. What is glued: mechanical/rail/steps.json, steps 1, 4 and 7 -->

## Build it in three rounds

Strong springs hide every fault. So the first build goes in rounds:

```mermaid
flowchart LR
  A[No springs] --> B[Thin springs only] --> C[Brake test] --> D[Both springs] --> E[First run]
```

Each box must be good before you go on to the next one.

1. **No springs.** This is step 6. Push the jaws over their whole way by hand, then let the motor move them slowly: supply limited to 1 A, torque 0.3 N m at most. The board lies beside the hand. Here you feel if the teeth or the rails are too tight.
2. **Thin springs only.** Each side has two springs, a thin one inside a thick one. Step 7 starts with only the thin ones. Stop there and do stage 1 of the [brake test](../../tests/protocols/2_brake_and_size.md), without power. It goes without the printed fingers: the stick stands between the two metal finger seats. The board is plugged into the motor lead, and nothing else is connected. The hand must creep shut, not snap.
3. **Both springs.** Only when the brake test has passed, go on with step 7 and put in the pairs.

**Keep the order of the steps.** The first tests are step 13, on the bench. The hand goes on the robot only after them, in steps 14 and 15. In steps 9 and 12 the hand has not learned its ends yet, so do not use the motor. Pull the jaws apart with two loops of string, slowly and only as far as the step says. In step 12 a second person puts a flat piece of wood in with pliers.

<!-- source: thin spring 9664K17 only, and the loops of string: tests/protocols/2_brake_and_size.md, T06 stage 1 -->

## On the table before step 1

- [ ] All printed parts, see the [table](#printed-parts). Brims are off, holes are clean. Print one **Nose** more than you need, to practice the inserts.
- [ ] All metal parts, see the [table](#metal-parts). You have measured the tight sizes.
- [ ] All bought parts for OLGA Rail from the [parts list](../../bom/README.md), or from the short list [olga_rail.csv](../../bom/olga_rail.csv).
- [ ] The controller board, soldered and tested alone: [on the PCB](../../electrical/olga_board/BUILD_PCB.md) or [on perfboard](../../electrical/olga_board/BUILD_PERFBOARD.md), then tests 1, 3, 4 and 5 of the build page. The check with the beeper in step 10 takes the place of test 2. **Test 6 comes in step 6, with the motor lead that you made in step 5, before you plug it into the motor.** It shows which contact is plus. Swapped, it kills the motor.
- [ ] The motor, turned by hand with a meter on its plug. It showed 2.6 V or more. **At 0 V the brake cannot work: do not go on.** See T02 in the [first tests](../../tests/protocols/1_before_power.md#t02-motor-alone).
- [ ] The limits of the motor, set once with the PC tool of the maker: phase current 2.3 A, bus current 1.5 A, feedback 500 Hz. See [first start](../../software/firmware_ak/README.md#2-first-start-in-safe-steps).
- [ ] The springs, cut and tested as below.
- [ ] The bench tools below, printed.

<!-- source: 2.6 V: tests/protocols/1_before_power.md, T02 A1. Limits: software/firmware_ak/README.md, part 2 -->

### Printed parts

Plates, settings and printing order are on the page [Print the parts](../PRINT.md).

| Part | Pieces | Material | Nozzle | Time each | Grams each | Plate |
|---|---|---|---|---|---|---|
| [Back Shell](print/stl/Back_Shell.stl) | 1 | PET-CF | 0.4 | 9 h 30 | 154 | 1 |
| [Front Shell](print/stl/Front_Shell.stl) | 1 | PET-CF | 0.4 | 9 h 19 | 152 | 2 |
| [Hard Finger 62](print/stl/Hard_Finger_62.stl) | 2 | PET-CF | 0.4 | 2 h 06 | 38 | 3 |
| [Nose](print/stl/Nose.stl) | 2 | PET-CF | 0.4 | 24 min | 2.8 | 4 |
| [Centring Ring](print/stl/Centring_Ring.stl) | 1 | PET-CF | 0.4 | 8 min | 2.5 | 4 |
| [Spring Plug](print/stl/Spring_Plug.stl) | 4 | PET-CF | 0.4 | 7 min | 0.7 | 4 |
| [TPU Pad 62](print/stl/TPU_Pad_62.stl) | 2 | TPU 95A | 0.4 | 35 min | 3.9 | 5 |
| [USB Flap](print/stl/USB_Flap.stl) | 1 | TPU 95A | 0.4 | 13 min | 0.7 | 5 |
| [Cable Grommet](print/stl/Cable_Grommet.stl) | 1 | TPU 95A | 0.4 | 11 min | 0.4 | 5 |
| [Stop Closed](print/stl/Stop_Closed.stl) | 2 | TPU 95A | 0.4 | 9 min | 0.2 | 5 |
| [Stop Open](print/stl/Stop_Open.stl) | 2 | TPU 95A | 0.4 | 8 min | 0.1 | 5 |

All plates together: 25 h 09, 402 g. With all printers running, everything takes about 19 h 21, with 15 minutes for heating and changing per plate. [All plates](print/PLATES.md).

### Metal parts

How to order and measure them is on the page [Order the metal parts](../ORDER_METAL.md). Prices are guesses, nobody has sent us a quote yet.

| Part | Pieces | Material | Finish | Size, mm | Files | Price guess, all pieces |
|---|---|---|---|---|---|---|
| Robot Plate | 1 | Aluminum 6061-T6 | As machined, no coating | 70.4 x 58 x 8 | [STEP](drawings/robot_plate.step), [PDF](drawings/robot_plate.pdf), [DXF](drawings/robot_plate.dxf) | US$35 (18 to 80), list no. CU01 |
| Jaw | 2 | Aluminum 6061-T6 | Bead blasted, anodized black | 106.4 x 36.55 x 22.2 | [STEP](drawings/jaw.step), [PDF](drawings/jaw.pdf) | US$100 (56 to 220), list no. CU03 |
| Motor Plate | 1 | Aluminum 5052-H32 or 6061-T6, 3.0 sheet | As cut, edges broken | 70 x 60.25 x 3 | [STEP](drawings/motor_plate.step), [PDF](drawings/motor_plate.pdf), [DXF](drawings/motor_plate.dxf) | US$12 (5 to 30), list no. CU07 |
| Deck | 1 | Aluminum 5052, 1.5 sheet | Anodized black | 155.8 x 30 x 1.5 | [STEP](drawings/deck.step), [PDF](drawings/deck.pdf), [DXF](drawings/deck.dxf) | US$10 (3 to 25), list no. CU08 |
| Hub | 1 | Aluminum 6061-T6 | As machined, no coating | 34 x 34 x 14.1 | [STEP](drawings/hub.step), [PDF](drawings/hub.pdf), [DXF](drawings/hub.dxf) | US$30 (12 to 60), list no. CU02 |
| Foot Strip | 4 | Aluminum 5052-H32 or 6061-T6, 3.0 sheet | Anodized black, or as cut | 23.8 x 9.4 x 3 | [STEP](drawings/foot_strip.step), [PDF](drawings/foot_strip.pdf), [DXF](drawings/foot_strip.dxf) | US$10 (4 to 24), list no. CU10 |

## Print these bench tools first

| Tool | What it is for |
|---|---|
| **Length Bar** | A flat bar of 140.0 mm, as long as the distance of the outer rail screws. Measure it with a caliper when it is cold. Under 139.75 mm: scale both shells in the slicer, for example by 100.3 % when 0.4 mm are missing. The shells print for 19 hours, this bar for 22 minutes |
| **Rack Gauge** | A flat piece that lies under the far end of the jaw plate, on a sheet of glass. It comes out 3.0 mm thick: rub it on sandpaper until a caliper says 2.95. You push the rack down on the glass and then tighten it. So the teeth of both racks stand at the same height |
| **Spring Stretcher** | A flat bar with two notches. It holds the thick spring as long as the thin one while you turn the plugs in |

<!-- source: mechanical/rail/tools.py -->

| Tool | Pieces | Material | Time each | Grams each |
|---|---|---|---|---|
| [Rack Gauge](bench/print/stl/Rack_Gauge.stl) | 1 | PET-CF | 7 min | 2 |
| [Spring Stretcher](bench/print/stl/Spring_Stretcher.stl) | 1 | PET-CF | 52 min | 13 |
| [Length Bar](bench/print/stl/Length_Bar.stl) | 1 | PET-CF | 22 min | 6 |

## Cut and test the springs

You need this for step 7. Wear glasses for all of it. Both springs come as long stock. You need two of each kind. Cut one spare set too: the springs are wear parts.

1. Count the coils and mark the place. Do not measure the length, a pulled spring lies.
2. Cut with a small cut-off wheel, glasses on. The thick spring (9664K44) gets 54 coils (64 mm), the thin one (9664K17) 94 coils (83 mm).
3. Make the ends smooth, so that they do not cut into the plugs.
4. Pull each spring once on a luggage scale: 40 N for the thick one alone, 22 N for the thin one alone. Never pull a spring with more.
5. Pull the bare plug with its insert once with 80 N, without any spring.
6. When a pair is on its plugs, pull it once with 60 N. A bad end then lets go on the bench and not in the hand.

<!-- source: coils: mechanical/rail/calc.py, line "cut". Forces: mechanical/rail/steps.json, step with the springs -->

## Tools

- Hex keys 1.5, 2, 2.5 and 4 mm. The 2.5 and the 4 mm key must be long.
- A small torque screwdriver, 0.2 to 1.2 N m. Only the M6 of the robot plate need more: 5 N m is a push of 50 N, 100 mm away from the screw. A luggage scale shows you this force.
- Soldering iron at 240 °C, with a tip for M3 inserts. An insert is a brass thread that you melt into the plastic.
- A small flat steel bar and a thick metal plate. Both stay cold.
- A steel ruler with a straight edge, sandpaper 120, 240 and 1000, kitchen foil (0.015 mm thick) for shims.
- A sheet of glass or a mirror, about 200 x 200 mm, as a flat table.
- Small cut-off wheel, wire stripper, side cutter, caliper, luggage scale, multimeter.
- Loctite 638, 243 and 222, super glue, slow two-part epoxy, light grease.
- Bench supply 24 V with a current limit, feeler gauge, vise with soft jaws, tape, USB cable with its 5 V wire cut.
- A second M8 cable with pins, E37 in the parts list. In step 13 it joins the bench supply to the round plug of the finished hand.
- A flat piece of wood, 40 x 20 mm and 5 to 6 mm thick, strong string, foam, a towel, dry cardboard.
- Long pliers. They reach where your fingers must not go.
- Drills 3.0 and 3.2 mm, needle file, small screwdrivers, tweezers, shrink tube, polyimide tape, alcohol.
- Safety glasses, a dust mask, nitrile gloves for epoxy and Loctite.
- A second person for steps 7, 12 and 13. Alone, tie one string to a fixed hook.

What to buy and what it costs: [tools](../../bom/README.md#tools).

## Measure these things first

These sizes are not published, or differ from maker to maker. Ten minutes with a caliper now save a new part later. Measure the rails **before** you print the shells.

| Measure | Good | If not |
|---|---|---|
| Length of the rails | 149.5 to 150.5 mm | A little too long: grind one end. More than 151 mm: the rail seat in both shells must change |
| First hole of the rail to its end, at both ends | 4.0 to 5.5 mm, with 8 holes in all. The longer end goes to the side with the window | Over 5.5 mm: grind that end. Under 4.0 mm: the drawing of the shells must change |
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more, 5.0 by the drawing of the maker. Put your screws through the motor plate later: they must stand out 0.1 mm less than this depth | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 turns or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the hub |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more. CR3, UR3e and UR5e have 8 by their manuals | The screws go 6.3 mm in, a long one 6.9. An older UR5 (CB3) has only 6 mm: grind the four screws to 9.0 mm |

<!-- source: tests/protocols/1_before_power.md, T01 A2 to A4. Rails: mechanical/rail/DESIGN.md, Parts to buy. Recess 15 mm: drawings/hub.pdf, the boss is 14.94 +/-0.02 -->

## Five rules for the whole build

1. **Inserts: 240 °C, slow, and stop early.** Lay the shell with its outside flat on the thick metal plate. The plate keeps the outside from getting soft. Stop 0.2 mm before the brass is flush, then press it home with the cold steel bar. Every insert ends flush with the face or up to 0.1 mm below it, never proud. Check with a steel ruler. An insert that stands out under a rail bends the rail.
2. **Glue: only the gear, the foot strips and the rubber stops.** Clean both faces with alcohol. Try every glued part dry first. Loctite 638 opens again only with heat.
3. **Torque: use the value of the step, never more.** Plastic under a screw head creeps, which means that it slowly gives way. Tighten the rails from the middle outward, a little at a time.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) goes on the screws of motor, hub, racks and blocks. Loctite 222 (purple) goes on the four side screws of the foot, because they come out again. Use none on screws in plastic inserts, also not on the four long ones: it can crack plastic.
5. **Dust: keep it out of the rail blocks.** Drill, sand and clean the printed parts before the first rail comes out of its bag. Sand PET-CF wet or wear a dust mask, the dust holds carbon fibers. A block loses its balls when it leaves the rail, so put tape on both ends.


## Step 1: Inserts, nuts and metal strips

About 80 minutes.

![Step 1](guide/step_01.jpg)

Twelve inserts for the front shell: eight in the rail seat, four in the wide tubes for the long screws. The single one at the far left belongs to a spring plug. It does not go into the wall:

![Step 1](guide/step_01b.jpg)

The rear shell from inside, with its two nuts. Its rail seat gets eight inserts, too. Its four wide tubes stay empty, the long screws pass through them. The two upper dowel holes, at the outer ends, get the 3.2 mm drill:

![Step 1](guide/step_01c.jpg)

The rear shell from outside. RAIL is written on it, OLGA on the front shell. In all steps the side with the USB window is the right side. A strip goes flush into the foot round each side screw, two on the right and two on the left, countersink outside:

![Step 1](guide/step_01d.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Back Shell | 1 | printed, PET-CF, [file](print/stl/Back_Shell.stl) |
| 2 | Front Shell | 1 | printed, PET-CF, [file](print/stl/Front_Shell.stl) |
| 3 | Foot Strip | 4 | made to order, [drawing](drawings/foot_strip.pdf), list no. CU10 |
| 4 | Nut m3 | 4 | [McMaster-Carr 90592A085](https://www.mcmaster.com/90592A085/), list no. S29 |
| 5 | Pin 3 x 12 | 4 | [McMaster-Carr 91595A112](https://www.mcmaster.com/91595A112/), list no. SP08 |
| 6 | M3 heat-set insert | 28 | [McMaster-Carr 94459A130](https://www.mcmaster.com/94459A130/), list no. S26 |

**Tools:** Coupon Rail (print it, folder print_coupon), soldering iron, 240 °C, with an M3 insert tip, flat steel bar and thick metal plate, both cold, slow two-part epoxy, robot plate, four M4 x 10 and grease, needle file, small flat screwdriver, drills 3.0 and 3.2 mm, sandpaper 240, 2.5 mm hex key, steel ruler, nitrile gloves, dust mask, slim or pointed iron tip for the two inserts at the end wall, alcohol, blade, from later steps: two noses, four spring plugs and the deck.

> [!WARNING]
> An insert that stands proud under a rail bends the rail. The two rail inserts beside the closed end wall are close to it: the wall stands 3.3 mm beside the middle of the insert. Only a tip that is 5.7 mm thick or less over its first 20 mm fits there. A thicker one burns the wall. Without such a tip, set these two with a thin pointed tip until they stand out 1 mm, then push them in with the cold flat bar. Cut the ring of melted plastic off with a blade, away from your fingers. The iron and a fresh insert burn your skin. Print one spare nose.

1. Buy the rails first and measure them BEFORE you print the shells: 150 long, up to 150.5 is good, 8 holes, first hole 4.0 to 5.5 from the end.
2. The blocks are 29.9 long at most.
3. Practice on the test coupon.
4. Then lay a shell with its flat outside on a cold, thick metal plate and melt eight M3 inserts into the rail seat: stop 0.2 before they are flush, push the rest with a cold flat bar.
5. Every insert of this step ends flush or up to 0.1 mm below, never proud.
6. Check each one with the steel ruler.
7. The front shell gets four more for the long screws.
8. Each nose gets two, slowly, the plastic beside them is thin.
9. Each spring plug gets one.
10. That is 28.
11. Push an M3 nut into each of the four slots, points up, until it sits behind the two small ribs.
12. Turn a 3.0 mm drill by hand through the dowel holes, 6 deep, and a 3.2 mm drill through the two upper ones of the rear shell.
13. Press the four dowels into the front shell and close both empty shells on them.
14. Now try the black deck of step 8: slide it in from the side, between the two lips, until its tongues click at both ends.
15. If a tongue does not click, make its notch 0.3 mm wider with a needle file, with a dust mask on.
16. Push the tongue at one end inward with a small screwdriver, slide the deck out and open the shells.
17. Then put on nitrile gloves.
18. Glue the four metal strips into the foot, countersink outside: roughen both sides, wet or with a dust mask on, thin film of epoxy, but none within 3 mm of the parting line.
19. Close both shells on the dowels again.
20. Grease the edges of the robot plate and the four M4 x 10 a little.
21. Stand the closed body on the plate, press it down and put the four M4 x 10 in lightly while the glue sets.
22. Wipe the rest off.
23. Open the shells again after 24 hours, the dowels stay in the front shell.

**Check:** A steel ruler lies on all eight inserts without rocking. No nut falls out when you shake the shell. No edge of a strip can be felt.

## Step 2: Rails

About 25 minutes.

![Step 2](guide/step_02.jpg)

The eight screws of one rail. The two blocks are left out in the picture. Slide them aside to reach the screws under them:

![Step 2](guide/step_02b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Rail MGN9 | 2 | [West3D CNA1001](https://west3d.com/products/west3d-printing-mgn9c-1r-150-linear-rails-with-carriages), list no. MO04 |
| 2 | Rail block MGN9C | 4 | [West3D CNA1001](https://west3d.com/products/west3d-printing-mgn9c-1r-150-linear-rails-with-carriages), list no. MO04 |
| 3 | M3 x 6 socket head screw | 16 | [McMaster-Carr 91290A111](https://www.mcmaster.com/91290A111/), list no. S15 |

**Tools:** 2.5 mm hex key, steel ruler, sandpaper 240 on a flat bar, dust mask, kitchen foil, tape.

> [!WARNING]
> Blocks lose their balls when they leave the rail. Move them from their plastic strip straight onto the rail and put tape on both ends.

1. Check the rail seat with a steel ruler on edge: no light gap wider than a sheet of paper (0.1).
2. Sand high spots wet or with a dust mask on, before the rail comes out of its bag.
3. Wipe the dust off, then put strips of kitchen foil under low spots.
4. Push two blocks on each rail before it goes in.
5. If one end of the rail is longer, it points to the side with the window.
6. Push the rail against the wall of its groove toward the fingertips and hold it there while you tighten the eight M3 x 6, from the middle outward, a little at a time.
7. This gives the racks their air above the motor plate and both fingers the same height.

**Torque:** M3 in plastic inserts: 0.3 N m, middle first.

**Check:** Both blocks run over the whole rail with the same light drag.

## Step 3: Jaws with rack and nose

About 50 minutes.

![Step 3](guide/step_03.jpg)

The nose from behind, with its two inserts from step 1. This face lies against the jaw:

![Step 3](guide/step_03b.jpg)

The jaw goes onto its two blocks from the inside. A shim lies on every screw, between jaw and block:

![Step 3](guide/step_03c.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Steel rack | 2 | [JLCMC CALB-C2-JP-1.0-ZD-L78-A7-B32-C32](https://jlcmc.com/product/s/C06/CALB/straight-rack), list no. MO06 |
| 2 | Jaw | 2 | made to order, [drawing](drawings/jaw.pdf), list no. CU03 |
| 3 | Nose | 2 | printed, PET-CF, [file](print/stl/Nose.stl) |
| 4 | M3 x 12 socket head screw | 6 | [McMaster-Carr 91290A500](https://www.mcmaster.com/91290A500/), list no. S17 |
| 5 | M3 x 12 countersunk screw | 4 | [McMaster-Carr 91294A132](https://www.mcmaster.com/91294A132/), list no. S07 |
| 6 | M3 x 8 countersunk screw | 16 | [McMaster-Carr 91294A128](https://www.mcmaster.com/91294A128/), list no. S05 |
| 7 | Shim 3 x 6 x 0.1 | 16 | [AliExpress 1005001878233881](https://www.aliexpress.com/item/1005001878233881.html), list no. SP12 |

**Tools:** 2 mm hex key, 2.5 mm hex key, Rack Gauge (print it, folder rail/bench), glass plate, caliper, Loctite 243 for the rack screws, safety glasses, sandpaper 240, 4 mm hex key, nitrile gloves, for the check from step 12: a finger, an M5 x 16 and its washer.

> [!WARNING]
> Only M3 x 8 in the blocks: the holes are 3 deep, the screws go in 2.5. Put each screw through jaw and shim first: 2.0 to 2.8 mm may stand out. Their heads stand 0.2 proud, that is meant. A head that stands higher has hit the bottom: stop. Glasses on when you grind a screw. Keep the Loctite off the printed nose, it can crack plastic.

1. First tighten the sixteen rail screws once more, best one day after step 2, because plastic settles under a screw.
2. Later the jaws cover most of them.
3. Lay a jaw on its back on a glass plate, the Rack Gauge under the far end of the thin plate (the print comes out 3.0, rub it on wet sandpaper to 2.95).
4. Neck and rack both lie on the glass now.
5. Put a small drop of Loctite 243 on the threads of the three M3 x 12 of the rack and start all three by hand.
6. Push the rack toward the thin end of the jaw, away from the finger, as far as the screws let it, and down on the glass, then tighten them.
7. Do the same on the other jaw.
8. Screw the nose on from behind with two M3 x 12 countersunk, without thread lock.
9. Slide both blocks to the middle of the rail, 40 mm apart, only there the jaw can go in.
10. Pick four shims of the same thickness for each block with the caliper.
11. One shim 0.1 on every screw between jaw and block, then the eight M3 x 8, still without thread lock.
12. Both jaws are the same part and are built the same way.

**Torque:** Rail screws: 0.3 N m. M3 in metal: 0.8 N m. M3 in the nose: 0.4 N m.

**Check:** The gauge reads 2.95 with a caliper, 0.03 more or less, and the jaw slides over the whole rail as light as the blocks did. Try a finger now: with washer and M5 x 16 on the bare jaw the tip of the screw stands 0.6 mm out at most below the finger seat, else grind it. Take the finger off again. Later it runs above the deck.

## Step 4: Motor unit

About 45 minutes.

![Step 4](guide/step_04.jpg)

Where the notch is: the motor plug stands on this side. Later nobody can turn the plate:

![Step 4](guide/step_04b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Motor AK45-10 | 1 | [CubeMars AK45-10 V3.0 KV75](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html), list no. MO01 |
| 2 | Gear, 24 teeth | 1 | [JLCMC CCLD-C2E1-CJ-1.0-24-B10-A-P12](https://jlcmc.com/product/s/C06/CCLD/standard-spur-gear-pressure-angle-20-module-1), list no. MO07 |
| 3 | Motor Plate | 1 | made to order, [drawing](drawings/motor_plate.pdf), list no. CU07 |
| 4 | Hub | 1 | made to order, [drawing](drawings/hub.pdf), list no. CU02 |
| 5 | M2.5 x 8 countersunk screw | 6 | [McMaster-Carr 91294A035](https://www.mcmaster.com/91294A035/), list no. S03 |

**Tools:** three 1.5 mm hex keys, straight, caliper, Loctite 638, Loctite 243, CubeMars PC adapter, safety glasses, nitrile gloves, alcohol, bench supply, 24 V, for the PC tool.

> [!WARNING]
> Measure the depth of the holes in the motor ring first: the maker model has 3 mm of clear hole and then only 2 mm of thread. Put each screw through the motor plate: what stands out must be 0.1 mm less than that depth. A longer screw stands on the bottom, feels tight and holds nothing. Count the turns by hand: 3.5 or more. Give the glue a day, no activator. On aluminum it has about half of its best strength then, still about ten times more than the motor asks for. It opens again only with heat.

1. Measure the round recess in the motor disc: the lower boss of the hub must drop in with 0.04 to 0.08 of play.
2. Set the motor in the PC tool of its maker, if you have not done it in test T02: phase current 2.3 A, bus current 1.5 A, feedback 500 Hz, timeout about 100 ms.
3. Any CAN number is fine.
4. Then switch the 24 V off, wait 10 seconds and unplug the motor.
5. It stays unplugged for the rest of this step.
6. Put the three M2.5 x 8 into the hub, heads toward the gear. 5.9 mm may stand out of the hub at most, grind a longer one now, with glasses on.
7. They stay there.
8. Try the gear dry on the stem, it must slide on.
9. Put on nitrile gloves.
10. Glue it on with Loctite 638, a tooth gap over each screw, a 1.5 mm key through each gap into its screw until the glue holds, no glue on the screws.
11. Screw the motor plate to the motor with three M2.5 x 8 and a small drop of Loctite 243 on each, countersinks up, the motor plug on the side with the small round notch: it points to the ear that stands nearer to the middle.
12. Then screw the hub to the turning disc through the tooth gaps, half a turn on each screw in turns.

**Torque:** M2.5 in the motor ring: 0.25 N m, not more. M2.5 in the disc: 0.45 N m.

**Check:** Turn the gear one full turn: seen against a pointer its teeth swing 0.10 at most. More than that: loosen the three hub screws all the way, turn the hub by one third, try all three places and keep the best one. At the end loosen the three hub screws once more, lift the hub, put a small drop of Loctite 243 on the tip of each screw and tighten them again in the best place. Push the hub to the middle while you tighten. The three heads in the motor plate stand 0.1 to 0.25 mm proud, meant. One that stands higher has hit the bottom of its hole.

## Step 5: Make the two leads

About 60 minutes.

![Step 5](guide/step_05.jpg)

Where this plug goes later. Do not plug it in now. The picture shows one thick wire in each big cup, your lead has two thinner ones there:

![Step 5](guide/step_05b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Motor plug with its wires | 1 | [AliExpress 1005008255764206](https://www.aliexpress.com/item/1005008255764206.html), list no. E39 |

**Tools:** soldering iron, shrink tube, long nose pliers, polyimide tape, wire stripper, side cutter, meter, from the parts list: five JST leads E15, board plugs E12 and E13, thermal fuse E105, robot cable E36.

> [!WARNING]
> In the robot cable RED IS GROUND and gray is +24 V. CubeMars does not say which motor contact is plus, so step 6 of the first power-on in electrical/olga_board/README.md finds it out with this lead, before it ever goes onto the motor. Plus and minus swapped kills the board or the motor. The iron burns your skin.

1. Nothing is plugged in during this step: no motor, no board, no robot.
2. Cut the ready JST wires in half, each half has a crimped end for a board plug.
3. Motor lead: solder the cut ends straight into the cups of the bare motor plug: two 24 V wires into one big cup, two GND wires into the other, one CAN wire into each small cup.
4. It is 50 mm long, from the motor plug to the board plug with 6 pins, not more than 55.
5. Pin 1 is CAN H, pin 2 is CAN L, pins 3 and 4 are GND, pins 5 and 6 are 24 V.
6. Robot lead: a board plug with 4 pins.
7. The wires of pins 2, 3 and 4 are 40 mm long.
8. The wire of pin 1 is longer, because the one-time thermal fuse sits in it and later lies against the resistor R11 in the middle of the board.
9. The page electrical/olga_board/README.md shows how to join the fuse without heating it.
10. This wire has three parts: 40 mm of wire from the plug, the fuse with leads of 30 mm, one of them folded back, and 80 mm of wire to the gray one.
11. Touch each joint of the fuse for 3 seconds at most, else it opens.
12. Pin 1 goes through this fuse to gray (24 V), pin 2 to RED (GND), pin 3 to white (A), pin 4 to brown (B) of the robot cable.
13. Leave these four ends free, they meet the cable in step 10.
14. Join the wires at different heights and put shrink tube over every joint.
15. Cut the robot cable to about 450 mm from its round plug, take 45 mm of the jacket off and insulate its four spare wires one by one.

**Check:** The meter beeps from each contact to the right wire and to no other. No beep at pin 1 means that the thermal fuse has opened, take a new one.

## Step 6: Trial without springs

About 60 minutes.

![Step 6](guide/step_06.jpg)

The gear between the two racks, seen from above at 70 mm opening. Shells and jaws are taken away in the picture. Feel and measure the play here, between the teeth. The first picture leaves out the rear half, so that you see the gear. You push the motor unit in with both halves together:

![Step 6](guide/step_06b.jpg)

**Tools:** 2.5 mm hex key, long, 2 mm hex key, caliper, luggage scale, bench supply, 24 V, limit 1 A, Loctite 243, feeler gauge, tape, USB cable with cut 5 V wire, sandpaper 240, folded towel, dry cardboard, meter, nitrile gloves, the tested board, a PC and the two leads of step 5, from later steps: two tall rubber stops, four M3 x 12 cap screws with washers, two fingers with pads, M5 x 16 and washers.

> [!WARNING]
> Do not skip this. Later the springs press the teeth together and you cannot feel them. The motor pushes gently in this trial, but a finger between a rack and the gear still gets hurt. Keep the Loctite at the end off all printed parts, it can crack plastic. Do not plug the lead onto the motor until its plus is on the contact that was plus in test T02, line A2: swapped, it kills the motor.

1. Stick the two tall rubber stops of step 7 to the closed end walls with tape.
2. Put the two fingers of step 12 on, each with its pad, screws only by hand.
3. Pull each jaw along its rail with a luggage scale: up to 5 N is good, 7.9 N is the limit.
4. Heavier: loosen its eight screws, then check seat, shims and screw heads.
5. Put both halves together on the four dowels, without the long screws.
6. Push the motor unit in from below, still without its lead, and set the four M3 x 12 with washers by hand (step 9).
7. No spring is in and nothing is plugged in, so your hands may move the jaws now.
8. Push one jaw by hand over the whole stroke, the gear takes the other one along.
9. Keep your fingers off the teeth.
10. Find the tightest place.
11. Now measure the play of the teeth.
12. Leave the four screws one turn loose, open and close the hand five times, then tighten them: on a loose plate the gear rolls along and the reading is wrong.
13. Hold one jaw still.
14. Push the other one to and fro with about 1.5 kg, so that the gear turns along, and read its free way with the caliper.
15. Do it nearly closed, half open and nearly open and take the smallest value. 0.10 to 0.50 is good.
16. Under 0.10, or heavy: take the eight shims of one jaw out and measure again.
17. Over 0.50: one more shim on the eight screws of one jaw, over 0.57 of both jaws, never more than two on a screw, and measure again.
18. Push a 0.1 mm feeler between the screw heads in the motor plate and the racks, and between nose and gear: it passes at every opening.
19. Close the hand: the pads must hold a strip of paper.
20. If not, a jaw meets its rubber stop first: sand both stops thinner, wet.
21. They are 2.0 mm thick, never go below 1.9 mm.
22. Now the electrics, tested board beside the hand.
23. Take the motor unit out again, because its plug only goes on outside the body.
24. When a test needs 24 V, clip the supply to the bare ends of the robot lead while the supply is off, plus to the wire of pin 1, minus to the wire of pin 2.
25. The other two wires touch nothing.
26. First do step 6 of the first power-on in electrical/olga_board/README.md with the motor lead: it tells which contact is plus.
27. Switch the 24 V off and wait 10 seconds.
28. Then plug the lead onto the motor.
29. It is short, so put motor and board close together, and nothing may pull on it.
30. Do part G of test T05 (tests/protocols/1_before_power.md).
31. For its line G2 take the supply off the robot lead, the board gets no power there.
32. Hold the motor plate and turn the gear fast by hand: it must feel clearly heavier than without the board.
33. If it does not, the brake does not work, and no spring may go into this hand.
34. Switch the 24 V off again, wait 10 seconds and take the board off the lead.
35. Push the motor unit back in, its four screws by hand.
36. Lay the hand on its front on a folded towel.
37. The lead reaches only about 25 mm out of the foot, so lay the board flat right beside the foot, parts up, on dry cardboard, and plug it in again.
38. No spring is in yet, so push the jaws by hand to about half open now.
39. Then take your hands out and keep them away.
40. With the supply still off, clip it to the robot lead as before.
41. Plug in the USB cable with the cut 5 V wire.
42. Switch on 24 V with a limit of 1 A.
43. Do part C of the first start (software/firmware_ak/README.md, part 2).
44. The command trial rail closes the hand first, then opens it, with 0.3 N m at most.
45. If it opens first, type off: the direction of the motor is wrong, and the board does not notice it.
46. When the board says good, type trial rail once more, and silent 1000 while it moves.
47. Write the answer into the sheet of T07, line C5.
48. When all is well, switch the 24 V off, wait 10 seconds and take the supply, the USB cable and the board off.
49. Take the fingers off, the motor unit out and the halves apart.
50. Put a drop of Loctite 243 on each of the sixteen M3 x 8 and tighten them again, one at a time.

**Torque:** M3 x 8: 0.8 N m.

**Check:** The hand runs over the full stroke with 0.3 N m or less, in both directions, without a hard spot.

## Step 7: Springs

About 85 minutes.

![Step 7](guide/step_07.jpg)

The pair on its two plugs: thick spring outside, thin spring inside on the smaller step of each plug. The M3 x 20 comes through the end wall into the fixed plug, the M3 x 12 through the nose into the moving plug. No. 1 is the thick spring, No. 2 the thin one. Both are drawn as long as they are in the hand, loose they are shorter:

![Step 7](guide/step_07b.jpg)

Where the two rubber stops of a half go: the flat one into its pocket under the window, the tall one against the closed end wall. The jaw is left out in the picture:

![Step 7](guide/step_07c.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Closing spring | 2 | [McMaster-Carr 9664K44](https://www.mcmaster.com/9664K44/), list no. SP14 |
| 2 | Closing spring | 2 | [McMaster-Carr 9664K17](https://www.mcmaster.com/9664K17/), list no. SP15 |
| 3 | Spring Plug | 4 | printed, PET-CF, [file](print/stl/Spring_Plug.stl) |
| 4 | Stop Closed | 2 | printed, TPU 95A, [file](print/stl/Stop_Closed.stl) |
| 5 | Stop Open | 2 | printed, TPU 95A, [file](print/stl/Stop_Open.stl) |
| 6 | M3 x 20 countersunk screw | 2 | [McMaster-Carr 91294A136](https://www.mcmaster.com/91294A136/), list no. S08 |
| 7 | M3 x 12 countersunk screw | 2 | [McMaster-Carr 91294A132](https://www.mcmaster.com/91294A132/), list no. S07 |

**Tools:** safety glasses, small cut-off wheel, Spring Stretcher (print it, folder rail/bench), 2 mm hex key, 2.5 mm hex key, long, super glue, luggage scale, two loops of strong string, stick 100 mm on a string, long pliers, folded towel, 4 mm hex key, tape, dry cardboard, a second person, motor unit, motor lead and the tested board, from later steps: four M3 x 40, four M3 x 12 cap screws with washers, two M5 x 16 with washers.

> [!WARNING]
> A spring that slips off its plug flies. Never pull the thick spring with more than 40 N, the thin one with more than 22, the pair with more than 60: they would stay long. The brake only works while the motor lead is plugged into the board, and until this test nobody knows if it works. So keep hands and face away from the jaws, and never reach between them.

1. Glasses on for the whole step.
2. Cut two pieces of 54 coils (64 mm) from the thick spring and two of 94 coils (83 mm) from the thin one, ends smooth.
3. Pull every bare spring plug once with 80 N on a screw.
4. Glue two rubber stops into each half: the tall narrow one (3.4 x 12, 2.0 mm thick or as thick as you found it in step 6) on the thick wall beside the springs, where the wall is closed, the flat one into its pocket under the window.
5. Let the glue dry.
6. First fit only the two thin springs.
7. Push the jaw of each half against its tall rubber stop.
8. Turn a plug into each end of the thin spring.
9. Screw the moving plug into the nose, reach through the end wall with the M3 x 20 and pull the fixed plug to the wall.
10. Hold the plug, it must not turn with the screw.
11. The spring now holds the jaw closed.
12. From here on never pull a jaw open with your fingers.
13. Without motor and board do not open it at all.
14. Put the halves together with the jaws closed, this time with the four long M3 x 40 of step 8.
15. Push the motor unit in with its lead on and set its four M3 x 12 with washers by hand, as in step 6.
16. Lay the hand on its front on a folded towel.
17. Plug the tested board into the motor lead and lay it beside the foot as in step 6.
18. The robot plug of the board stays connected to nothing, and no USB cable is in.
19. The turning motor now feeds the brake on the board.
20. Turn an M5 x 16 of step 12 with its washer six turns into each metal finger seat, from the tip side, not more than seven.
21. Hang a loop of strong string round each screw, under the washer.
22. Do stage 1 of the brake test (tests/protocols/2_brake_and_size.md).
23. One person pulls the two strings slowly apart, until a little more than 100 mm stand between the two metal finger seats.
24. The other one puts the stick between the seats with pliers, no fingers are on yet.
25. Pull the stick out by its string from 2 m away: the jaws must creep shut, five times.
26. One snap is enough to stop.
27. Then keep the jaws closed.
28. Take strings and M5 screws out, unplug the board, take the motor unit out, then the four long screws, then take the two halves apart.
29. Now fit the pairs, one half after the other.
30. Undo the M3 x 20 slowly, the thin spring still pulls with about 6 N.
31. Take the screw out of the nose and lift the thin spring out with its two plugs.
32. Take one plug off.
33. Turn the other one, the moving plug, into both springs until the ends touch the shoulders.
34. Lay the thick spring into the Spring Stretcher, five coils outside each lip: now it is as long as the thin one.
35. Turn the fixed plug into both at once, take the stretcher off.
36. Pull the pair on its two plugs once with 60 N on the luggage scale.
37. Screw the pair in like the thin spring before.

**Torque:** M3 in the plugs: 0.4 N m. Long M3: 0.2 N m.

**Check:** The hand crept shut five times with the thin springs. With the pairs in, each jaw lies against its tall rubber stop and all spring ends touch the shoulders of their plugs. Do not pull a jaw open to try the springs. Step 13 measures their force, with the board plugged in.

## Step 8: Close the body

About 15 minutes.

![Step 8](guide/step_08.jpg)

A tongue of the deck in its notch, on the closed end wall. The rear shell is taken away in the picture. The other end looks the same:

![Step 8](guide/step_08b.jpg)

Inside of the rear shell, all other parts taken away in the picture: this tie must be in its tunnel now, later you cannot reach it. It stays open until step 10. The picture shows it closed:

![Step 8](guide/step_08c.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Deck | 1 | made to order, [drawing](drawings/deck.pdf), list no. CU08 |
| 2 | Tie saddle | 1 | [DigiKey 298-1040-ND](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053), list no. E38 |
| 3 | M3 x 40 countersunk screw | 4 | [McMaster-Carr 92125A150](https://www.mcmaster.com/92125A150/), list no. S09 |

**Tools:** 2 mm hex key, tape, steel ruler and two sheets of paper, safety glasses.

> [!WARNING]
> Do not open the jaws now, not even a little: no motor is in the hand, so nothing would slow them down. The long screws only hold the halves together. Do not pull a gap closed with them, look for what is in the way. The deck is a cover: do not press on it, 4 N in the middle already bring it down to the springs.

1. The springs hold both jaws closed, and they stay closed in this whole step.
2. Lift each half by its shell, never by its jaw.
3. Push the first cable tie through the tunnel in the saddle of the rear shell and tape both ends flat to the wall.
4. Put the rear shell on the four dowels, it only fits one way.
5. Hold both shells from outside.
6. Four long M3 x 40 from the rear, without threadlocker: they go into inserts in plastic.
7. Bend the deck so that its middle hangs 0 to 0.2 mm low, never high: the finger screws run above it.
8. Two sheets of paper fit under a steel ruler at most.
9. Slide the black deck in from the side, between the two lips, until its tongues click at both ends.
10. It passes under the closed jaws.

**Torque:** Long M3: 0.2 N m, crosswise.

**Check:** The line between the halves is closed all round, and both jaws are still closed.

## Step 9: Motor unit into the body

About 30 minutes.

![Step 9](guide/step_09.jpg)

The four screws and their nuts. Shells and motor are taken away in the picture. It looks up from the front, so the front pair is at the top and the right side of the hand is on the left. The front left screw is the one nearer to the middle. The nuts of the rear pair are hidden behind the plate:

![Step 9](guide/step_09b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | M3 x 12 socket head screw | 4 | [McMaster-Carr 91290A500](https://www.mcmaster.com/91290A500/), list no. S17 |
| 2 | M3 washer | 4 | [DigiKey H767-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-003/274978), list no. S23 |

**Tools:** 2.5 mm hex key, long, grease, safety glasses, two loops of strong string, folded towel, dry cardboard, tape, steel ruler, 4 mm hex key, motor lead and the tested board, from step 12: two M5 x 16 with washers.

> [!WARNING]
> No fingers between the jaws, at no time. If a string slips, the hand should creep shut. If it snaps shut, stop and go back to step 7. Never leave the washers out: the screws would touch the end of their holes and not clamp. Closed, both jaws must stand the same distance from the body. If not, one rack is a tooth off: with the jaws closed unplug the board, pull the motor unit out and try again.

1. The springs hold both jaws closed, leave them so.
2. Push the motor lead onto the motor, outside the body.
3. Push the motor unit up through the foot, motor plug and notch to the front left, and turn the motor a little until the teeth slip in.
4. Stick one washer on each of the four M3 x 12 with a little grease, put them in from below and leave them one turn loose.
5. The one at the front left stands nearer to the middle, because of the motor plug.
6. Lay the hand on its front on a folded towel.
7. Plug the tested board into the free end of the motor lead before anybody moves a jaw.
8. The robot plug of the board stays connected to nothing, and no USB cable is in.
9. The lead reaches only about 25 mm out of the foot.
10. So lay the board flat right beside the foot, parts up, on dry cardboard, at a height where nothing pulls on the lead.
11. Stick a piece of tape on the edge of the body beside each jaw, 18 mm outward from its outer end: that is as far as you may pull.
12. Glasses on.
13. Turn an M5 x 16 of step 12 with its washer six turns into each metal finger seat, from the tip side, not more than seven.
14. Hang a loop of strong string round each screw, under the washer.
15. Pull the two strings slowly apart, to the left and to the right, until the jaws reach the tape.
16. Now nearly 40 mm stand between the two metal seats, go no further.
17. That takes about 40 N on each string.
18. Let the jaws back just as slowly.
19. Do this five times, so the gear finds the middle between the racks.
20. Close the jaws and take strings and M5 screws out.
21. Now you may unplug the board to reach the four M3 x 12.
22. The hand lies on its front, so the weight of the motor pulls the gear onto the front rack.
23. Push the motor plate to the rear and let it back, feel its whole way, about half a millimeter.
24. Hold it half way, do not push it along the opening, and tighten the four screws while the springs hold both jaws on their stops.
25. If a screw is tight and the motor plate still moves, the screw stands on the end of its hole: give it a second washer.
26. Nobody moves a jaw until the board is plugged in again.

**Torque:** M3 into the nuts: 0.3 N m, crosswise.

**Check:** Both jaws moved together on the strings. Closed, they stand at the same distance from the body.

## Step 10: Cable and board

About 60 minutes.

![Step 10](guide/step_10.jpg)

The cable inside, front shell and motor taken away in the picture: grommet, tie in the saddle, second tie as a stop. The head of No. 4 points slantwise, to the side wall and down to the foot:

![Step 10](guide/step_10b.jpg)

Which way round the board goes, seen from the front left without the shells. The two headers for the leads are at the left side of the hand, here on the right. The USB socket is at the right side of the hand, at its window. The wires of the two leads are not in the picture:

![Step 10](guide/step_10c.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Board | 1 | [JLCPCB own Gerber file](https://cart.jlcpcb.com/quote), list no. E03 |
| 2 | Robot cable, M8, 8 wires | 1 | [DigiKey 2223-CDM818-08A-01FRA-1M-67-ND](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-1M-67/16682042), list no. E36 |
| 3 | Cable Grommet | 1 | printed, TPU 95A, [file](print/stl/Cable_Grommet.stl) |
| 4 | Tie stop | 1 | [DigiKey 298-1040-ND](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053), list no. E38 |
| 5 | M2 x 6 thread-forming screw | 4 | [McMaster-Carr 99461A915](https://www.mcmaster.com/99461A915/), list no. S22 |

**Tools:** soldering iron, shrink tube, long pliers, small screwdriver for the M2, polyimide tape, cut to strips of 5 mm, tweezers, side cutter, luggage scale, meter, the robot lead of step 5.

> [!WARNING]
> In the robot cable RED IS GROUND and gray is +24 V. The wrong way round may destroy the board, so do the check with the beeper before the plug goes into the board. Never plug in a normal USB cable while the 24 V are on. Keep the hot iron away from the printed foot, and off your skin.

1. The jaws are closed and stay closed, because the board is off the motor lead for a while.
2. The round plug of the robot cable is connected to nothing in this whole step.
3. Put the grommet and the second cable tie, still open, on the robot cable.
4. Push the cable from outside through the rear wall until it comes out at the bottom of the foot.
5. Solder the four wires of the robot lead on here, shrink tube over each joint.
6. The long wire of pin 1 goes to gray.
7. Its joint is far enough from the thermal fuse, but touch it for 3 seconds at most.
8. Check the board plug with the beeper of the meter: its pin 1 to pin 5 of the round plug, 2 to 8, 3 to 1, 4 to 2, and no other pair.
9. Pull the cable back until its jacket ends about 28 mm inside the wall, press the grommet in.
10. Close the tie in the saddle with long pliers, then the second tie round the cable alone, right behind the saddle: it is the stop.
11. Turn the head of the saddle tie toward the side wall.
12. The head of the stop tie has no room there: turn it slantwise, half to the side wall and half down to the foot.
13. A hex key must pass beside both heads later, to the rear left screw of the motor plate.
14. Lead the motor wires straight down at the front left.
15. Plug both leads into the board BEFORE it goes in, later there is no room.
16. Bend the wires flat right above the plugs, only 5 mm are free there.
17. Bind the thermal fuse onto R11 with polyimide tape, as electrical/olga_board/README.md shows.
18. Lay its two wires flat, nothing may stand higher than 12 mm above the board.
19. Push the board up onto its four posts.
20. Start all four screws from below, then tighten them.
21. Does one miss its post, open that hole of the board to 2.5 mm.

**Torque:** M2 in plastic: snug, no more.

**Check:** Pull the cable with 50 N on a luggage scale: it does not move in its ties. The meter reads 3 to 6 k between pin 5 (gray) and pin 8 (red) of the round plug.

## Step 11: USB flap

About 2 minutes.

![Step 11](guide/step_11.jpg)

The flap from inside, with its pin:

![Step 11](guide/step_11b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | USB Flap | 1 | printed, TPU 95A, [file](print/stl/USB_Flap.stl) |

1. Push the pin of the soft flap into the small round hole beside the USB window on the right side, until it snaps in.
2. Then press the flap flush.

**Check:** It sits flush all round and opens with a fingernail.

## Step 12: Fingers

About 25 minutes.

![Step 12](guide/step_12.jpg)

The pad slides into the finger from the open side, until it clicks:

![Step 12](guide/step_12b.jpg)

The key under the finger goes into the groove of the jaw:

![Step 12](guide/step_12c.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Hard Finger 62 | 2 | printed, PET-CF, [file](print/stl/Hard_Finger_62.stl) |
| 2 | TPU Pad 62 | 2 | printed, TPU 95A, [file](print/stl/TPU_Pad_62.stl) |
| 3 | M5 x 16 socket head screw | 2 | [McMaster-Carr 95263A374](https://www.mcmaster.com/95263A374/), list no. S18 |
| 4 | M5 washer | 2 | [DigiKey H769-ND](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980), list no. S24 |

**Tools:** 4 mm hex key, long, flat piece of wood, 40 x 20 mm, 5 to 6 mm thick, with a string, two loops of strong string, long pliers, steel ruler, safety glasses, a second person, needle file, sandpaper 120, dust mask.

> [!WARNING]
> Never put your own fingers between the seats or the pads, also not when the wood is in. The wood must be flat: over 7 mm thick it stands in the way of the pads, they reach 1.5 mm further in than the seats. Never leave the washers out: the screws would press on the deck and jam the hand. Do not pull the hand wider than 50 mm with the strings.

1. Slide a pad into each finger from its open side.
2. The board is in the hand and plugged into the motor lead, the robot cable is connected to nothing, and no USB cable is in.
3. Glasses on.
4. Turn the two M5 x 16 with their washers six turns into the metal finger seats again, each with a loop of string under its washer.
5. Stand the hand on its foot.
6. Pull the two strings slowly apart until a little more than 40 mm stand between the two metal seats.
7. If you are alone, tie one string to a fixed hook.
8. A second person lays the flat piece of wood on the deck between the seats, with pliers.
9. Its string hangs out over the front.
10. Let the strings back slowly, the wood now holds the jaws.
11. Take the screw and the string out of one seat.
12. Hold a finger at its back and put it on this jaw, with the key in the groove.
13. If the key is tight, file it first until it goes in without force.
14. Put the same M5 x 16 with its washer in from the tip side and tighten it.
15. Then do the same with the other finger, and hold the steel ruler against the front sides of both fingers while you tighten it.
16. If one finger stands more than 0.3 mm higher, sand its top.
17. Lay a loop of string round each finger, close to the body.
18. Pull the two strings slowly apart until about 45 mm stand between the pads.
19. The second person lifts the wood out by its string.
20. Let the strings back slowly, the hand closes.

**Torque:** M5: 0.55 N m.

**Check:** Each screw took 6 turns or more by hand. Closed, the two pads touch over their whole length. More than 0.5 mm of air at the tips: a strip of paper (0.1 mm) under one end of a finger foot moves the tip by about 0.2 mm.

## Step 13: First tests on the bench

About 120 minutes.

![Step 13](guide/step_13.jpg)

**Tools:** vise with soft jaws, bench supply, 24 V, limit 1 A, USB cable with cut 5 V wire, luggage scale, foam block, 60 mm, safety glasses, two loops of strong string, M8 cable with pins, E37 in the parts list, an extra, meter.

> [!WARNING]
> Glasses on. Keep hands out when power is on. If only the motor driver stops while the 24 V stay on, an open hand snaps shut in about a quarter of a second. Nothing on the board stops that. Plugging in USB can restart the board, so close the hand first.

1. The hand is closed and not on the robot yet.
2. A plug goes in or out only with the 24 V off, after a wait of 10 seconds, and with the hand closed, if the test page does not say otherwise.
3. Three tests now, each has a sheet to fill in.
4. First T01 part B, without power, page tests/protocols/1_before_power.md.
5. The hand lies loose on the table for it, and the scale and strings pull it open, never your fingers.
6. Then close the hand and clamp the foot in a vise with soft jaws, only as tight as it needs.
7. The bench supply feeds the round plug of the robot cable, plus to its pin 5, minus to its pin 8.
8. Count the pins, because red is ground here.
9. The easy way is a second M8 cable with pins, E37 in the parts list.
10. It is an extra and not in the totals there.
11. Find its two wires with the beeper, never by color, and clip the supply to them while it is off.
12. Take your hands away from the jaws before you switch on.
13. Next T07 part A, the first run with homing, page tests/protocols/2_brake_and_size.md.
14. Last T06, the brake test, stages 2 and 3, on the same page.
15. Parts B and C of T07 come after that.
16. Stop at the first "no".

**Check:** The hand creeps shut every time the power goes. If it snaps shut even once, stop. Leave the hand closed, switch the 24 V off and take the springs out as in "Change a spring" in DESIGN.md.

## Step 14: Robot plate on the robot

About 10 minutes.

![Step 14](guide/step_14.jpg)

The side toward the robot. The pin and the printed ring stand out here, and the four screws come through. Leave 5.0 to 5.5 mm of the pin out:

![Step 14](guide/step_14b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Robot Plate | 1 | made to order, [drawing](drawings/robot_plate.pdf), list no. CU01 |
| 2 | Centring Ring | 1 | printed, PET-CF, [file](print/stl/Centring_Ring.stl) |
| 3 | M6 x 10 low head screw | 4 | [McMaster-Carr 93070A141](https://www.mcmaster.com/93070A141/), list no. S20 |
| 4 | Pin 6 x 12 | 1 | [McMaster-Carr 98380A149](https://www.mcmaster.com/98380A149/), list no. SP07 |

**Tools:** 4 mm hex key, sandpaper 1000, dust mask, safety glasses, luggage scale for the 5 N m.

> [!WARNING]
> Measure how deep the threads of your robot flange are first: 7 mm or more. The screws go 6.3 mm in. CR3, UR3e and UR5e have 8 mm by their manuals. An older UR5 (CB3) has only 6 mm: grind the four screws to 9.0 mm for it, with glasses on.

1. The robot stands still, its stop button is pressed and its tool power is off.
2. Press the 6 mm pin into the robot plate until 5.0 to 5.5 mm stand out on the side of the robot.
3. Rub it with 1000 grit paper until it slides into the robot flange by hand: in the flange its hole has a floor, a pressed pin never comes out again.
4. The printed ring goes into the round recess of the flange by hand too, sand it wet or with a dust mask on if it does not.
5. Lay the plate on, pockets up, and fix it with four M6 x 10 low head screws.
6. The plate stays on the robot.
7. OLGA Link fits on the same plate.
8. If the plate sits half a turn round, the hand still fits.
9. The cable then leaves on the other side.

**Torque:** M6: 5 N m, crosswise.

**Check:** The plate lies flat on the flange, no light shows under it.

## Step 15: Gripper onto the robot plate

About 5 minutes.

![Step 15](guide/step_15.jpg)

Seen from below, without the robot: two screws on each side. The foil goes into the gap between plate and shell, beside each screw:

![Step 15](guide/step_15b.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | M4 x 10 countersunk screw | 4 | [McMaster-Carr 91294A190](https://www.mcmaster.com/91294A190/), list no. S11 |

**Tools:** 2.5 mm hex key, Loctite 222, meter, kitchen foil, cloth.

> [!WARNING]
> No power tool: the edge of the plastic beside the strips is thin. Do not pull the foot down with the screws. Keep the thread lock off the printed foot, it can crack plastic: a small drop on the tip of each screw, and wipe the rest off.

1. The hand is closed, nothing is in the fingers, the stop button of the robot is pressed and its tool power is off.
2. Put the foot over the plate, cable to the rear.
3. It must sit flat without force.
4. Look past each side screw: is there a gap between shell and plate?
5. Slide in strips of aluminum foil until it is filled, else the screw bends the wall for as long as the hand is mounted.
6. Four M4 x 10 through the metal strips in the two narrow sides, with a small drop of low strength thread lock.
7. Line A6 of test T01 must have shown +24 V on pin 5 and GND on pin 8 of the port of this robot.
8. If you did not measure it, do not plug in.
9. Wait 10 seconds after the tool power went off, then plug the cable in.
10. The plug on the robot turns with the hand, so the cable needs no loop: lay the rest in a flat coil beside the foot and tie it there.
11. Never tie it to the arm behind the last joint, it would wind up and tear.
12. Switch the tool power on only when everybody's hands are away from the hand.
13. Nothing moves then, and the hand never homes by itself.
14. If it asks for homing, somebody has to give the command, again with all hands away.
15. To change to OLGA Link close the hand, switch the tool power off and wait 10 seconds.
16. Then take out only the robot plug and these four screws.

**Torque:** M4: 1.0 N m, crosswise, by hand key only.

**Check:** The foot lies on the plate all round, the four heads are flush in their strips. With the hand closed and the tool power off, tighten again after one day and after one week: finger screws, side M4, the screws of the spring plugs 0.4 N m and, with the gripper off its plate, the four screws of the motor plate 0.3 N m from below.

## Check by hand, before any power

Do this when step 11 and step 12 are done, before the hand goes on the robot. The board is plugged into the motor lead. The robot cable is connected to nothing, and no USB cable is in. Wear glasses. One "no" means: do not switch on.

To open the hand, lay a loop of string round each finger, close to the body. Pull the two strings slowly apart. Your own fingers never go between the pads.

- [ ] Closed, both fingers stand the same distance from the body. One wrong tooth makes 3 mm of difference.
- [ ] The hand closes by itself from 40 mm. Let the strings back slowly.
- [ ] The fingers move without a hard spot up to 40 mm. Do not pull them wider now. The luggage scale does it in T01, and later the motor.
- [ ] The two pads meet over their full length.
- [ ] No wire touches a spring, a rack or a jaw.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight and has a line of paint across head and part. Later you see at once if one has turned.

The two forces of the springs are lines B6 and B7 of [T01](../../tests/protocols/1_before_power.md#t01-checks-before-the-first-power). Measure them only after stage 1 of the brake test. A luggage scale pulls the hand open there, not your fingers, and the board stays plugged into the motor lead.

<!-- source: 3 mm and 50 N: tests/protocols/1_before_power.md, T01 B2 and B8 -->

## The first tests, in this order

The hand is not on the robot yet. The bench supply gives the 24 V.

Every test has its own page with steps, danger and a sheet to fill in: [test plan](../../tests/README.md). Do not change the order. Each line makes the next one less dangerous.

1. [Board and motor alone](../../tests/protocols/1_before_power.md): T01 part A, T02 and T05. You did them before step 1, and part G of T05 in step 6.
2. [Brake test, stage 1](../../tests/protocols/2_brake_and_size.md): thin springs only, no power. You did it in step 7.
3. All springs in: [T01 part B](../../tests/protocols/1_before_power.md).
4. [First run](../../tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass): supply limited to 1 A, then `home rail`, with everybody's hands away. The hand looks for both ends of its way and learns them. **The fingers move.**
5. [Brake test, stages 2 and 3](../../tests/protocols/2_brake_and_size.md): all springs, power cut.
6. [Force](../../tests/protocols/4_force.md): do you get the force you ask for?
7. [Power cut with a part](../../tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut): does the part stay?

Never connect a normal USB cable while the 24 V are on. Use a cable with its 5 V wire cut. Close the hand before you plug USB in, because that can restart the board. Then an open hand snaps shut.

**Plugs:** switch the 24 V off, wait 10 seconds, then plug in or unplug. The motor lead only comes off while the hand is closed.

## First run on the robot

1. Close the hand and switch the tool power off. Do steps 14 and 15. The plug on the robot turns with the hand, so the robot cable needs no loop for the last joint. Never tie it to the arm behind that joint, it would wind up and tear.
2. Plug the cable in only if line A6 of [T01](../../tests/protocols/1_before_power.md#t01-checks-before-the-first-power) was right for this robot, +24 V on pin 5 and GND on pin 8. The tool power is off, and you have waited 10 seconds. **Red is GND in the robot cable.**
3. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
4. Set the collision limit of the robot to the lowest force that it offers, and its speed to 10 %. [SAFETY.md](../../SAFETY.md#on-the-robot) says where. The printed body is made for 50 N from the side at a fingertip, and 150 N can crack it. So a collision can break the hand even at a low limit. Nobody stands under it.
5. Everybody's hands are away from the hand. Switch the tool power on. Nothing moves at power on, and the hand never homes by itself. It keeps the homing from the bench.
6. If it says "home it first", close the hand if it is open, then plug in the USB cable with its 5 V wire cut. Nothing is between the fingers and all hands are away. Then type `home rail`, see [first start](../../software/firmware_ak/README.md#2-first-start-in-safe-steps). **The fingers move for 13 to 19 seconds.** Then activate the hand. That does not move the fingers.
7. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
8. Then touch a soft block with 30 N or less, and lift it 50 mm.
9. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

For a long wait, close the hand. Or let it wait open at <!--=rail.wait_opening_mm-->90<!--/--> mm or less, there the motor never gets too warm. Open to 140 mm only for the moment you need it.

<!-- source: 10 %, 30 N, 50 N: SAFETY.md. 150 N: mechanical/rail/DESIGN.md, Strength of the body, scaled from 100 N. Power on and homing: software/firmware_ak/README.md, parts 2 and 6 -->

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps. The hand is closed and the tool power is off while you do this.

| When | What |
|---|---|
| After one day | Finger screws, four side screws of the foot, motor plate, fixed spring plugs |
| After one week | The same once more |
| After every crash | Look at the foot, its four side screws and the fingers. Search for cracks and white lines |

## Care and parts that wear

First put the part down, close the hand and switch the power off. All of this goes with closed jaws. Never reach between open jaws to clean them.

| Part | What to do | When |
|---|---|---|
| Springs | Change all four, also when they look good | after 400,000 full strokes |
| Pads | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Rails and racks | Deck out, a thin film of light grease in the two grooves of each rail and on both racks, as far as you reach. Deck in, then let the motor move the hand ten times, hands away | once a year |
| Chips | Point the fingers down, then wipe the lips and the deck. Blow only outward, never into the slot | every day when you work with chips |
| Brake | Short brake test, see [T21](../../tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |
| Rubber stops | Look at them when the deck is out | once a year |

400,000 strokes are about 400 working days with 1,000 grips a day. The number is calculated, nobody has run this hand yet.

<!-- source: 400,000: calculated spring life, mechanical/rail/DESIGN.md. 10,000: tests/protocols/7_wear_and_samples.md, T21 step 6 -->

How to change the board, the motor, a spring, a rail or a finger: [Service](DESIGN.md#service).

## When something is wrong

| What you see | Why | What to do |
|---|---|---|
| A jaw is heavy to push, with no spring in | The rails are not parallel, or the seat is not flat | Loosen the rail, look for the high spot with the steel ruler. Sand it, or put foil under the low spot. Tighten again from the middle outward |
| A jaw is heavy at one place only | A tooth has a burr, or an insert stands out under the rail | Find the place without the gear first. Then with it |
| The teeth rattle | Too much play between gear and rack | One more 0.1 mm shim on every screw between jaw and block |
| The teeth bind | Too little play | Take shims out. Choose them where the gear is tightest |
| The fingers are not in the middle when closed | One rack is a tooth off | Close the jaws first. Then motor unit out and try again as in step 9 |
| The two shells leave a gap | A wire, a dowel or the deck is in the way | Keep the jaws closed, take the halves apart and look. Never pull the gap closed with the long screws |
| An insert turns with its screw | It was too hot or went in crooked | Melt it out. Glue a new one in with epoxy |
| It snaps shut in the brake test | The brake does not work | Stop, and leave the hand closed. Springs out, see [Change a spring](DESIGN.md#service). Go to [How the brake works](../../electrical/olga_board/README.md#how-the-brake-works) and test the board again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Close the hand and switch off. Look at the springs, then type `home rail` with all hands away |
| The motor gets warm while the hand is open | It holds the springs all the time | Wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less, or closed |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
