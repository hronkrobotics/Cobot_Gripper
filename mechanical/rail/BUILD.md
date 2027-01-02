# Build OLGA Rail

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Rail, the parallel gripper: a black printed body with two fingers that slide on steel rails, half open](../../docs/img/rail_hero.jpg)

**15 steps, about 11 hours of work without the board, plus 2 days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Springs close this hand, also without power. They go in at step 7. From then on: glasses on, never open the jaws with your fingers, and the board stays plugged into the motor whenever a jaw moves. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_RAIL.md)
- [ ] [Printed parts and bench tools](../PRINT.md#olga-rail)
- [ ] [Metal parts](../ORDER_METAL.md#olga-rail)
- [ ] [Board](../../electrical/README.md), soldered and tested alone
- [ ] [Motor, turned by hand with a meter on its plug, plus contact marked](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first), the rails before you print the shells
- [ ] From the house: a 4 mm drill bit, strong string, foam 60 mm wide, a stick 100 mm long, a flat piece of wood 40 x 20 mm and 5 to 6 mm thick, a towel, dry cardboard, a paint marker, a phone that films in slow motion, and a second person for steps 7 and 12

**The plan:** the hand first runs without springs (step 6), then with the thin springs only (step 7). When it creeps shut by itself, all springs go in. In steps 9 and 12 two loops of string move it, not the motor.

**Front** has the word OLGA on it, **rear** has the word RAIL and the cable. The **window** is the hole for the USB plug. **Right** is always the side of the window. In pictures from the front it is on the left.

## Measure these things first

Ten minutes with a caliper. The makers do not publish these sizes, or they differ. Measure the rails **before** you print the shells, the rest before you order the metal parts.

| Measure | Good | If not |
|---|---|---|
| Length of the rails | 149.5 to 150.5 mm | A little too long: grind one end. More than 151 mm: the rail seat in both shells must change |
| First hole of the rail to its end, at both ends | 4.0 to 5.5 mm, with 8 holes in all | Over 5.5 mm: grind that end. Under 4.0 mm: the drawing of the shells must change |
| Length Bar, printed and cold | 139.75 mm or more | Scale both shells in the slicer, for example by 100.3 % when 0.4 mm are missing |
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the hub |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more | Grind the four screws. An older UR5 (CB3) has only 6 mm: 9.0 mm long for it |

<!-- source: dev/tests/protocols/1_before_power.md, T01 A2 to A4. Rails: mechanical/rail/DESIGN.md, Parts to buy. Recess 15 mm: drawings/hub.pdf, the boss is 14.94 +/-0.02 -->

## Step 1: Inserts, nuts and metal strips

**80 min, then 24 h for the glue**

> [!WARNING]
> An insert that stands proud under a rail bends the rail. The iron and a fresh insert burn your skin.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Back Shell](print/stl/Back_Shell.stl) | 1 | printed |
| 2 | [Front Shell](print/stl/Front_Shell.stl) | 1 | printed |
| 3 | [Foot Strip](drawings/foot_strip.pdf) | 4 | metal |
| 4 | [M3 nut](https://www.mcmaster.com/90592A085/) | 4 | bought |
| 5 | [Pin 3 x 12](https://www.mcmaster.com/91595A112/) | 4 | bought |
| 6 | [M3 heat-set insert](https://www.mcmaster.com/94459A130/) | 28 | bought |
| | Nose | 2 | step 3 |
| | Spring Plug | 4 | step 7 |
| | Deck | 1 | step 8 |
| | Robot Plate | 1 | step 14 |
| | M4 x 10 countersunk screw | 4 | step 15 |
| | [Epoxy, slow, two parts](https://www.mcmaster.com/1813A221/) | a little | bought |

**Tools:** soldering iron, 240 °C, with an M3 insert tip and a slim one · cold flat steel bar and thick metal plate · steel ruler · blade · drills 3.0, 3.2 and 4.0 mm, turned by hand · needle file · small flat screwdriver · sandpaper 240 · 2.5 mm hex key · grease · nitrile gloves · dust mask · sandpaper 120 · alcohol

### 1a. 28 inserts

![Step 1: Twelve inserts for the front shell: eight in the rail seat, four in the wide tubes for the long screws](guide/step_01.jpg)

*Twelve inserts for the front shell: eight in the rail seat, four in the wide tubes for the long screws. The single one at the far left belongs to a spring plug.*

![Step 1: The rear shell gets eight inserts in its rail seat, too](guide/step_01b.jpg)

*The rear shell gets eight inserts in its rail seat, too. Its four wide tubes stay empty. The two upper dowel holes, at the outer ends, get the 3.2 mm drill.*

1. Practice on the [test coupon](../print_coupon/README.md) first.
2. Lay a shell with its flat outside on a cold, thick metal plate. Melt eight M3 inserts into its rail seat, the front shell gets four more for the long screws. Stop 0.2 mm before they are flush, push the rest with a cold flat bar.
3. Set the two inserts beside the closed end wall with a slim iron tip, 5.7 mm thick or less over its first 20 mm. Without such a tip, melt them in with a thin pointed tip until they stand out 1 mm, then push them in with the cold bar.
4. Cut the ring of melted plastic off with a blade, away from your fingers.
5. Turn a 4.0 mm drill by hand 4.6 mm deep into the holes of both noses. Melt two inserts into each, slowly, the plastic beside them is thin. Each spring plug gets one.
6. Lay the steel ruler over every insert. It ends flush or up to 0.1 mm below, never proud.

### 1b. Nuts, dowels and deck

![Step 1: Nuts, dowels and strips of the front half](guide/step_01c.jpg)

*Nuts, dowels and strips of the front half. Its rail seat has its eight inserts now.*

1. Push an M3 nut into each of the four slots, points up, until it sits behind the two small ribs.
2. Turn a 3.0 mm drill by hand through the dowel holes, 6 mm deep, and a 3.2 mm drill through the two upper ones of the rear shell.
3. Press the four dowels into the front shell and close both empty shells on them.
4. Try the black deck: slide it in from the side, between the two lips, until its tongues click at both ends. If one does not click, make its notch 0.3 mm wider with a needle file.
5. Push the tongue at one end inward with a small screwdriver, slide the deck out and open the shells.

### 1c. Foot strips

![Step 1: A strip goes flush into the foot round each side screw, two on the right and two on the left](guide/step_01d.jpg)

*A strip goes flush into the foot round each side screw, two on the right and two on the left. RAIL is written on the rear shell, OLGA on the front shell.*

1. Roughen the strips and their pockets with sandpaper 120, with a dust mask on, and wipe both with alcohol.
2. Glue them into the foot with a thin film of epoxy, countersink outside. No glue within 3 mm of the parting line.
3. Close both shells on the dowels again. Grease the edges of the robot plate and the four M4 x 10 a little.
4. Stand the closed body on the plate, press it down and put the four M4 x 10 in lightly. Wipe the rest of the glue off.
5. Wait 24 hours, then open the shells. The dowels stay in the front shell.

**Good when:** A steel ruler lies on all eight inserts without rocking. No nut falls out when you shake the shell. No edge of a strip can be felt.

## Step 2: Rails

**25 min**

> [!WARNING]
> Blocks lose their balls when they leave the rail.

![Step 2: Rails](guide/step_02.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Rail MGN9](https://west3d.com/products/west3d-printing-mgn9c-1r-150-linear-rails-with-carriages) | 2 | bought |
| 2 | [Rail block MGN9C](https://west3d.com/products/west3d-printing-mgn9c-1r-150-linear-rails-with-carriages) | 4 | bought |
| 3 | [M3 x 6 socket head screw](https://www.mcmaster.com/91290A111/) | 16 | bought |

**Tools:** torque screwdriver · 2.5 mm hex key · steel ruler · sandpaper 240 on a flat bar · dust mask · kitchen foil · tape

**How tight:** M3 in plastic inserts: 0.3 N m, middle first.

1. Lay a steel ruler on edge on the rail seat. No light gap may be wider than a sheet of paper, 0.1 mm.
2. Sand high spots, wet or with a dust mask on, before the rail comes out of its bag. Wipe the dust off, then put strips of kitchen foil under low spots.
3. Push two blocks on each rail, straight from their plastic strip, and put tape on both ends.
4. Lay the rail in. If one end is longer, it points to the side with the window.
5. Push the rail against the wall of its groove toward the fingertips and hold it there. This gives both fingers the same height.
6. Tighten the eight M3 x 6 from the middle outward, a little at a time. Slide the blocks aside to reach the screws under them.

**Good when:** Both blocks run over the whole rail with the same light drag.

## Step 3: Jaws with rack and nose

**50 min**

> [!WARNING]
> Only M3 x 8 in the blocks, longer ones hit the bottom. Keep the Loctite off the printed nose, it can crack plastic.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Steel rack](https://jlcmc.com/product/s/C06/CALB/straight-rack) | 2 | bought |
| 2 | [Jaw](drawings/jaw.pdf) | 2 | metal |
| 3 | [Nose](print/stl/Nose.stl) | 2 | printed |
| 4 | [M3 x 12 socket head screw](https://www.mcmaster.com/91290A500/) | 6 | bought |
| 5 | [M3 x 12 countersunk screw](https://www.mcmaster.com/91294A132/) | 4 | bought |
| 6 | [M3 x 8 countersunk screw](https://www.mcmaster.com/91294A128/) | 16 | bought |
| 7 | [Shim 3 x 6 x 0.1](https://www.aliexpress.com/item/1005001878233881.html) | 16 | bought |
| | A finger with M5 x 16 and washer, to try | 1 | step 12 |

**Tools:** torque screwdriver · 2, 2.5 and 4 mm hex key · Rack Gauge (printed bench tool) · glass plate · caliper · Loctite 243 · sandpaper 240 · safety glasses · nitrile gloves

**How tight:** Rail screws: 0.3 N m. M3 in metal: 0.8 N m. M3 in the nose: 0.4 N m.

### 3a. Rack and nose onto the jaw

![Step 3: Rack and nose go onto the jaw](guide/step_03.jpg)

*Rack and nose go onto the jaw.*

![Step 3: The nose from behind, with its two inserts from step 1](guide/step_03b.jpg)

*The nose from behind, with its two inserts from step 1. This face lies against the jaw.*

![Step 3: The jaw on its back on a glass plate](guide/step_03d.jpg)

*The jaw on its back on a glass plate. Push the rack along the arrow while you tighten its screws.*

1. Tighten the sixteen rail screws once more, best one day after step 2. Later the jaws cover most of them.
2. Rub the Rack Gauge on wet sandpaper until it is 2.95 mm thick. Lay a jaw on its back on a glass plate, the gauge under the far end of the thin plate. Neck and rack both lie on the glass now.
3. Put a small drop of Loctite 243 on the threads of the three M3 x 12 of the rack and start all three by hand.
4. Push the rack toward the thin end of the jaw, away from the finger, as far as the screws let it, and down on the glass. Then tighten them.
5. Screw the nose on from behind with two M3 x 12 countersunk, without thread lock.
6. Do the same with the other jaw. Both are the same part.

### 3b. Jaws onto the rails

![Step 3: The jaw goes onto its two blocks from the inside](guide/step_03c.jpg)

*The jaw goes onto its two blocks from the inside. A shim lies on every screw, between jaw and block.*

1. Slide both blocks to the middle of the rail, 40 mm apart. Only there the jaw can go in.
2. Pick four shims of the same thickness for each block, with the caliper.
3. Push each M3 x 8 through jaw and shim. 2.0 to 2.8 mm may stand out, else grind it, with glasses on. The holes in the blocks are only 3 mm deep.
4. Put one shim on every screw between jaw and block and tighten the eight M3 x 8, still without thread lock. The heads stand about 0.2 mm above the jaw, 0.4 at most. Higher: the screw is on the bottom, grind it.
5. Slide the jaw over the whole rail. It runs as light as the blocks did.
6. Try a finger on the bare jaw, with its M5 x 16 and washer. The tip of the screw stands 0.6 mm out at most below the finger seat, else grind it. Take the finger off again.

**Good when:** The gauge reads 2.95 mm with a caliper, 0.03 more or less, and the jaw slides over the whole rail without a hard spot.

## Step 4: Motor unit

**45 min, with one wait of 24 h for the glue**

> [!WARNING]
> Never take longer screws than M2.5 x 8 for the motor: the holes are 5 mm deep, only the last 1.6 mm have a thread. A screw that stands on the bottom feels tight and holds nothing.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Motor AK45-10](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) | 1 | bought |
| 2 | [Gear, 24 teeth](https://jlcmc.com/product/s/C06/CCLD/standard-spur-gear-pressure-angle-20-module-1) | 1 | bought |
| 3 | [Motor Plate](drawings/motor_plate.pdf) | 1 | metal |
| 4 | [Hub](drawings/hub.pdf) | 1 | metal |
| 5 | [M2.5 x 8 countersunk screw](https://www.mcmaster.com/91294A035/) | 6 | bought |
| | [Loctite 638](https://www.mcmaster.com/91458A433/) | a little | bought |

**Tools:** torque screwdriver · three 1.5 mm hex keys, straight · caliper · Loctite 243 · setup adapter of the motor (RUBIK LINK) · 24 V bench supply with a current limit · safety glasses · nitrile gloves · alcohol · feeler gauge · screwdriver

**How tight:** M2.5 in the motor ring: 0.25 N m, not more. M2.5 in the disc: 0.45 N m.

### 4a. Gear on the hub

![Step 4: The gear goes onto the hub, with the three screws already inside](guide/step_04.jpg)

*The gear goes onto the hub, with the three screws already inside.*

1. Try the lower boss of the hub in the round recess of the motor disc. It drops in with 0.04 to 0.08 mm of play.
2. Put the three M2.5 x 8 into the hub, heads toward the gear. They go into the turning disc: 5.9 mm may stand out at most, grind a longer one now, with glasses on. They stay there.
3. Try the gear dry on the stem. It must slide on.
4. Glue it on with Loctite 638, no glue on the screws. A tooth gap stands over each screw: keep a 1.5 mm key through each gap in its screw until the glue holds.
5. Wait 24 hours, no activator. Later it opens only with heat.

### 4b. Plate and hub on the motor

![Step 4: The motor unit: plate, hub and gear on the motor](guide/step_04b.jpg)

*The motor unit: plate, hub and gear on the motor.*

![Step 4: The motor plug stands on the side with the notch, which points to the ear nearer to the middle](guide/step_04c.jpg)

*The motor plug stands on the side with the notch, which points to the ear nearer to the middle. Later nobody can turn the plate.*

![Step 4: What is connected to what while the motor gets its settings](guide/step_04d.jpg)

*What is connected to what while the motor gets its settings.*

1. Set the motor with its [setup adapter](../../software/firmware_ak/README.md#a-motor-settings): phase current 2.3 A, bus current 1.5 A, CAN 1 Mbps, feedback 500 Hz, timeout 100 ms. Then switch the 24 V off, wait 10 seconds and unplug it.
2. Push each M2.5 x 8 through the motor plate. What stands out must be 0.1 mm less than the depth of its hole in the motor, else grind the tip.
3. Screw the plate to the motor, countersinks up, a small drop of Loctite 243 on each screw. The motor plug is on the side with the small round notch. Count the turns by hand: 3.5 or more.
4. New motor: do [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part B, and [test T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) now, while its disc is free.
5. Screw the hub to the turning disc through the tooth gaps, half a turn on each screw in turns.
6. Clamp a screwdriver so that its tip nearly touches a tooth and turn the gear once. The gap changes by 0.10 mm at most, try it with the feeler gauge.
7. More than that: loosen the three hub screws, turn the hub by one third, try all three places and keep the best one.
8. Loosen the three hub screws once more, lift the hub, put a small drop of Loctite 243 on each tip and tighten them in the best place. Push the hub to the middle while you tighten.

**Good when:** The teeth swing 0.10 mm at most over a full turn, and the three heads stand 0.1 to 0.25 mm above the motor plate. One that stands higher has hit the bottom of its hole.

## Step 5: Make the two leads

**60 min**

> [!WARNING]
> Nothing is plugged in during this step. In the robot cable RED IS GROUND and gray is +24 V. Swapped, they kill the board. The motor lead does not go onto the motor before step 6, part c.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Motor plug XT30(2+2), bare](https://www.aliexpress.com/item/1005008255764206.html) | 1 | bought |
| | Board plug, 6 pins, with its six wires | 1 | board page |
| | Board plug, 4 pins, with its four wires | 1 | board page |
| | [One-time thermal fuse](https://www.lcsc.com/product-detail/C3032538.html) | 1 | bought |
| | [Shrink sleeve, small sizes](https://www.aliexpress.com/item/1005008146302901.html) | a little | bought |
| | Robot cable | 1 | step 10 |

**Tools:** soldering iron · long nose pliers · polyimide tape · wire stripper · side cutter · meter

### 5a. Motor lead

![Step 5: Where the motor plug goes later](guide/step_05.jpg)

*Where the motor plug goes later. Do not plug it in now.*

![Step 5: Both leads, with their pins and lengths](guide/step_05b.jpg)

*Both leads, with their pins and lengths.*

1. Take the [two plugs with their wires](../../electrical/olga_board/BUILD_PCB.md#make-the-two-plugs) that you made for the board tests.
2. Cut the six wires of the 6 pin plug, so that the finished lead measures 50 mm from the motor plug to the board plug, 55 mm at most.
3. Lay the power cable from the box of the motor beside the bare plug, the same side up. Your wires go where its wires are: 5 and 6 (24 V) to red, 3 and 4 (GND) to black, 1 (CAN H) to white, 2 (CAN L) to blue. Red must sit on the contact that was plus in [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone).
4. Solder 5 and 6 straight into one big cup, 3 and 4 into the other. Solder 1 and 2 to the two loose small contacts, then push these into the plug. Put a short shrink sleeve over each joint.

### 5b. Robot lead with the thermal fuse

1. Cut the four wires of the 4 pin plug to 40 mm.
2. Make the [fuse lead](../../electrical/olga_board/docs/THERMAL_FUSE.md#make-the-lead) between wire 1 and a wire of 80 mm, cut from the rests. The page has 14 short steps. Do not skip the tape: the folded lead carries 24 V.
3. Leave the four ends free. In step 10 the long one goes to gray (24 V), wire 2 to RED (GND), 3 to white (A) and 4 to brown (B), at different heights.
4. Beep through the thermal fuse. No beep means that it has opened: take a new one.
5. Cut the robot cable to about 450 mm from its round plug, take 45 mm of the jacket off and insulate its four spare wires one by one.

**Good when:** The meter beeps from each contact to the right wire and to no other.

## Step 6: Trial without springs

**60 min**

> [!WARNING]
> Do not skip this step. Later the springs press the teeth together and you cannot feel them. Plus and minus swapped kills the motor, so measure the lead before it goes on. A finger between a rack and the gear gets hurt. Keep Loctite off all printed parts.

| No. | Part | Pieces | From |
|---|---|---|---|
| | Tested board | 1 | step 10 |
| | Motor lead and robot lead | 1 each | step 5 |
| | Rubber stops, the two tall ones | 2 | step 7 |
| | M3 x 12 socket head screw with washer | 4 | step 9 |
| | Fingers with pads, M5 x 16 and washers | 2 | step 12 |

**Tools:** torque screwdriver · 2.5 mm hex key, long · 2 mm hex key · caliper · luggage scale · feeler gauge · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · a PC · meter · Loctite 243 · tape · sandpaper 240 · folded towel · dry cardboard

**How tight:** M3 x 8: 0.8 N m.

### 6a. Feel the rails and the gear by hand

![Step 6: The motor unit sits in the body](guide/step_06.jpg)

*The motor unit sits in the body. You push it in with both halves together, the picture leaves out the rear half.*

1. Stick the two tall rubber stops to the closed end walls with tape. Put the two fingers on, screws only by hand.
2. Pull each jaw along its rail with a luggage scale. Up to 5 N is good, 7.9 N is the limit. Heavier: loosen its eight screws, then check seat, shims and screw heads.
3. Put both halves together on the four dowels, without the long screws.
4. Push the motor unit in from below, still without its lead, and set the four M3 x 12 with washers by hand.
5. Push one jaw by hand over the whole way, the gear takes the other one along. Keep your fingers off the teeth. Find the tightest place.

### 6b. Play of the teeth

![Step 6: The gear between the two racks, seen from above](guide/step_06b.jpg)

*The gear between the two racks, seen from above. Feel and measure the play here.*

1. Leave the four screws one turn loose, open and close the hand five times, then tighten them. On a loose plate the reading is wrong.
2. Hold one jaw still. Push the other one to and fro with about 1.5 kg and read its free way with the caliper, nearly closed, half open and nearly open. The smallest value counts, 0.10 to 0.50 mm is good.
3. Under 0.10 mm, or heavy: take the eight shims of one jaw out and measure again.
4. Over 0.50 mm: one more shim on the eight screws of one jaw, over 0.57 mm of both jaws. Never more than two on a screw.
5. Push a 0.1 mm feeler between the screw heads in the motor plate and the racks, and between nose and gear. It passes at every opening.
6. Close the hand. The pads must hold a strip of paper. If not, a jaw meets its rubber stop first: sand both stops thinner, wet, never below 1.9 mm.

### 6c. Find plus, then the brake by hand

![Step 6: The face to turn](guide/step_06c.jpg)

*The face to turn. Clockwise is the same turn for all three hands.*

1. Take the motor unit out again. Push only the board end of the motor lead into the tested board, the motor end stays free.
2. Set the supply to 24 V and 0.5 A and switch it off. Clip plus to the wire of pin 1, the one with the thermal fuse, minus to pin 2. The other two wires touch nothing. Switch on.
3. Measure in the free motor plug: write down which big contact is plus. The two small contacts show about 2.5 V, never 24 V. Switch off and wait 10 seconds.
4. Compare with the motor. Plus of the lead must meet the contact that was plus when you turned the bare motor by hand in [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). If not, change the two big contacts of the lead first.
5. Set the [jumper JP3](../../electrical/olga_board/README.md#jumpers) for your motor, take the supply off the robot lead, and plug the lead onto the motor. It is short, nothing may pull on it.
6. Hold the motor plate and turn the gear fast by hand. It must feel clearly heavier than without the board. That is the brake.
   **Careful:** If it does not feel heavier, stop here. The brake does not work, and no spring may go into this hand.
7. Clip the supply on again, 24 V with a limit of 0.5 A, and plug in the USB cable with its 5 V wire cut. Open the [Serial Monitor](../../software/firmware_ak/README.md#1-flash-it) and type `status`: the brake must read 0.00 A. Then [type `listen`](../../software/firmware_ak/README.md#3-text-commands): about 500 messages in a second. No messages: switch off, swap wires 1 and 2 in the 6 pin board plug and try again. If it says `coarse`, type `motor setup` and answer yes twice.
8. [Type `direction`](../../software/firmware_ak/README.md#b-listen-and-teach-the-direction). Then turn the gear clockwise by hand, about a quarter turn, as you look at its face, and let go. You have 30 seconds.
9. After a second the board says: ok, stored. It adds that the angle grows or that it falls, both are right.
10. Type `direction` and make the same turn once more. Now the answer must begin with: `ok, the same as before`. If it says `ok, stored again`, one of the two turns went the wrong way round: do it again until it is the same as before.
11. Switch off, wait 10 seconds and take the board off the lead.

### 6d. Trial run, no springs

![Step 6: Empty and about half open, before you type trial rail](guide/step_06d.jpg)

*Empty and about half open, before you type trial rail. The rear half is left out.*

1. Push the motor unit back in, its four screws by hand. Lay the hand on its front on a folded towel.
2. Lay the board flat beside the foot, parts up, on dry cardboard, and plug it in again.
3. Push the jaws by hand to about half open. Then take your hands out and keep them away.
4. Clip the supply to the robot lead while it is off, plug in the USB cable, and switch on 24 V with a limit of 1 A.
5. [Type `trial rail`](../../software/firmware_ak/README.md#c-first-run-without-springs). The hand closes first, then it opens. If it opens first, type `off`: the board has learned the wrong direction. Type `direction`, pull the jaws by hand about 4 cm apart, which turns the gear clockwise, and type `trial rail` again.
6. Read the answer. It must say good, and the tightest place is 0.3 N m or less.
7. Type `trial rail` once more, and `silent 1000` while it moves. Write the answer into the sheet of [test T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), line C5.
8. Switch the 24 V off, wait 10 seconds and take supply, USB cable and board off.

### 6e. Screws for good

![Step 6: The eight M3 x 8 of one jaw](guide/step_06e.jpg)

*The eight M3 x 8 of one jaw.*

1. Take the fingers off, the motor unit out and the halves apart.
2. Put a drop of Loctite 243 on each of the sixteen M3 x 8 and tighten them again, one at a time.

**Good when:** The hand runs over the full way with 0.3 N m or less, in both directions, without a hard spot.

## Step 7: Springs

**85 min**

> [!WARNING]
> A spring that slips off its plug flies. Never pull the thick spring with more than 40 N, the thin one with more than 22, the pair with more than 60: they would stay long. Nobody has tried the brake yet, and it only works while the motor lead is plugged into the board. Keep hands and face away from the jaws and never reach between them.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Closing spring, thick](https://www.mcmaster.com/9664K44/) | 2 | bought |
| 2 | [Closing spring, thin](https://www.mcmaster.com/9664K17/) | 2 | bought |
| 3 | [Spring Plug](print/stl/Spring_Plug.stl) | 4 | printed |
| 4 | [Stop Closed](print/stl/Stop_Closed.stl) | 2 | printed |
| 5 | [Stop Open](print/stl/Stop_Open.stl) | 2 | printed |
| 6 | [M3 x 20 countersunk screw](https://www.mcmaster.com/91294A136/) | 2 | bought |
| 7 | [M3 x 12 countersunk screw](https://www.mcmaster.com/91294A132/) | 2 | bought |
| | M3 x 40 countersunk screw | 4 | step 8 |
| | M3 x 12 socket head screw with washer | 4 | step 9 |
| | M5 x 16 with washer | 2 | step 12 |
| | Tested board and motor lead | 1 each | step 5 and 10 |
| | [Super glue](https://www.mcmaster.com/7520A13/) | a drop | bought |

**Tools:** torque screwdriver · safety glasses · small cut-off wheel · Spring Stretcher (printed bench tool) · 2 mm hex key · 2.5 mm hex key, long · 4 mm hex key · luggage scale · two loops of strong string · stick 100 mm long, on a string · long pliers · phone for slow motion video · folded towel · dry cardboard · a second person

**How tight:** All M3 of this step: 0.2 N m, they pull on inserts in plastic.

### 7a. Cut and test the springs

![Step 7: The two rubber stops of a half: the flat one in its pocket under the window, the tall one against the closed end wall](guide/step_07.jpg)

*The two rubber stops of a half: the flat one in its pocket under the window, the tall one against the closed end wall.*

1. Glasses on for the whole step. Count the coils, do not measure the length.
2. Cut two pieces of 54 coils (64 mm) from the thick spring and two of 94 coils (83 mm) from the thin one. Make the ends smooth.
3. Pull every bare spring plug once with 80 N on a screw.
4. Turn a plug into each end and pull each spring once on the luggage scale: 40 N for a thick one, 22 N for a thin one.
5. Glue two rubber stops into each half: the tall narrow one against the closed end wall beside the springs, the flat one into its pocket under the window. Let the glue dry.

### 7b. Only the two thin springs

![Step 7: One thin spring in each half](guide/step_07b.jpg)

*One thin spring in each half. The thick ones stay on the table.*

1. Push the jaw of each half against its tall rubber stop. Turn a plug into each end of the thin spring.
2. Screw the moving plug into the nose. Reach through the end wall with the M3 x 20 and pull the fixed plug to the wall. Hold the plug, it must not turn with the screw.
   **Careful:** From here on never pull a jaw open with your fingers. Without motor and board do not open it at all.
3. Put the halves together with the jaws closed, this time with the four long M3 x 40.
4. Push the motor unit in with its lead on and set its four M3 x 12 with washers by hand.
5. Lay the hand on its front on a folded towel. Plug the tested board into the motor lead and lay it beside the foot. The robot plug of the board is connected to nothing, no USB cable is in.

### 7c. Brake test with the thin springs, no power

![Step 7: The hand 100 mm open](guide/step_07c.jpg)

*The hand 100 mm open. The two strings, not drawn here, hang on the metal finger seats and pull to the left and to the right.*

1. Turn an M5 x 16 with its washer six turns into each metal finger seat, from the tip side, not more than seven. Hang a loop of strong string round each screw, under the washer.
2. One person pulls the two strings slowly apart, until a little more than 100 mm stand between the two seats. The other one puts the stick between them with pliers.
3. Stand aside and pull the stick out with its string from 2 m away. The jaws must creep shut in about 1 second (calculated). Film it. Under 0.5 seconds the brake does not work: stop. Sheet: [test T06, stage 1](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power).
4. Do it five times. One snap is enough to stop.
5. Keep the jaws closed. Take strings and M5 screws out, unplug the board, take the motor unit out, then the four long screws, then take the two halves apart.

### 7d. Thick and thin springs together

![Step 7: The thick spring in the Spring Stretcher, the thin one inside it](guide/step_07d.jpg)

*The thick spring in the Spring Stretcher, the thin one inside it. The moving plug is in, the fixed plug comes next.*

1. One half after the other: undo the M3 x 20 slowly, the thin spring still pulls with about 6 N. Lift the thin spring out with its two plugs and take the fixed plug off.
2. Turn the moving plug into both springs until the ends touch the shoulders.
3. Lay the thick spring into the Spring Stretcher, five coils outside each lip. Now it is as long as the thin one.
4. Turn the fixed plug into both at once and take the stretcher off.
5. Pull the pair on its two plugs once with 60 N on the luggage scale. A bad end lets go here and not in the hand.
6. Screw the pair in like the thin spring before.

**Good when:** The hand crept shut five times with the thin springs. With the pairs in, each jaw lies against its tall rubber stop and all spring ends touch the shoulders of their plugs.

## Step 8: Close the body

**15 min**

> [!WARNING]
> The jaws stay closed in this whole step: no motor is in the hand, so nothing would slow them down. Do not pull a gap closed with the long screws, look for what is in the way. Do not press on the deck, 4 N in the middle already bring it down to the springs.

![Step 8: Close the body](guide/step_08.jpg)

![Step 8: A tongue of the deck in its notch, on the closed end wall](guide/step_08b.jpg)

*A tongue of the deck in its notch, on the closed end wall. The rear shell is left out in the picture.*

![Step 8: The first cable tie in its tunnel, inside the rear shell](guide/step_08c.jpg)

*The first cable tie in its tunnel, inside the rear shell. It stays open until step 10, the picture shows it closed.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Deck](drawings/deck.pdf) | 1 | metal |
| 2 | [Cable tie, holds the cable on the shell](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053) | 1 | bought |
| 3 | [M3 x 40 countersunk screw](https://www.mcmaster.com/92125A150/) | 4 | bought |

**Tools:** torque screwdriver · 2 mm hex key · tape · steel ruler and two sheets of paper · safety glasses

**How tight:** Long M3: 0.2 N m, crosswise.

1. Push the first cable tie through the tunnel in the saddle of the rear shell. Tape both ends flat to the wall. Later you cannot reach it.
2. Put the rear shell on the four dowels, it only fits one way. Lift each half by its shell, never by its jaw.
3. Put in the four long M3 x 40 from the rear, without thread lock.
4. Bend the deck so that its middle hangs 0 to 0.2 mm low, never high. Two sheets of paper fit under a steel ruler at most. The finger screws run above it.
5. Slide the black deck in from the side, between the two lips and under the closed jaws, until its tongues click at both ends.

**Good when:** The line between the halves is closed all round, and both jaws are still closed.

## Step 9: Motor unit into the body

**30 min**

> [!WARNING]
> No fingers between the jaws, at no time. If a string slips, the hand should creep shut. If it snaps shut, stop and go back to step 7. Never leave the washers out: the screws would touch the end of their holes and not clamp.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [M3 x 12 socket head screw](https://www.mcmaster.com/91290A500/) | 4 | bought |
| 2 | [M3 washer](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-003/274978) | 4 | bought |
| | Motor unit | 1 | step 4 |
| | Motor lead | 1 | step 5 |
| | Tested board | 1 | step 10 |
| | M5 x 16 with washer | 2 | step 12 |

**Tools:** torque screwdriver · 2.5 mm hex key, long · 4 mm hex key · grease · safety glasses · two loops of strong string · tape · steel ruler · folded towel · dry cardboard

**How tight:** M3 into the nuts: 0.3 N m, crosswise.

### 9a. Motor unit in

![Step 9: The motor unit goes up through the foot, then the four screws from below](guide/step_09.jpg)

*The motor unit goes up through the foot, then the four screws from below.*

1. Push the motor lead onto the motor, outside the body. The jaws stay closed.
2. Push the motor unit up through the foot, motor plug and notch to the front left. Turn the motor a little until the teeth slip in.
3. Stick one washer on each of the four M3 x 12 with a little grease, put them in from below and leave them one turn loose.
4. Lay the hand on its front on a folded towel. Plug the tested board into the motor lead and lay it flat beside the foot, parts up, on dry cardboard. The robot plug of the board is connected to nothing, no USB cable is in.

### 9b. Let the gear find the middle

![Step 9: The two metal finger seats, each 18 mm outward](guide/step_09b.jpg)

*The two metal finger seats, each 18 mm outward. The strings hang there, they are not drawn. Do not pull further.*

1. Glasses on. Stick a piece of tape on the edge of the body beside each jaw, 18 mm outward from its outer end. That is as far as you may pull.
2. Turn an M5 x 16 with its washer six turns into each metal finger seat, from the tip side, not more than seven. Hang a loop of strong string round each screw, under the washer.
3. Pull the two strings slowly apart, to the left and to the right, until the jaws reach the tape. That takes about 40 N on each string. Let them back just as slowly.
4. Do this five times. Then close the jaws and take strings and M5 screws out.

### 9c. Tighten the plate

![Step 9: The four screws and their nuts, seen from below and in front](guide/step_09c.jpg)

*The four screws and their nuts, seen from below and in front. The front left screw is the one nearer to the middle. Shells and motor are left out.*

1. Unplug the board to reach the four M3 x 12. Nobody moves a jaw until it is plugged in again.
2. Push the motor plate to the rear and let it back, feel its whole way, about half a millimeter.
3. Hold it half way, do not push it along the opening, and tighten the four screws. The springs hold both jaws on their stops.
4. A screw is tight and the plate still moves: it stands on the end of its hole. Give it a second washer.

**Good when:** Both jaws moved together on the strings. Closed, they stand at the same distance from the body. If not, one rack is a tooth off: with the jaws closed unplug the board, pull the motor unit out and try again.

## Step 10: Cable and board

**60 min**

> [!WARNING]
> The jaws stay closed, because the board is off the motor lead for a while. The round plug is connected to nothing in this whole step. In the robot cable RED IS GROUND and gray is +24 V, the wrong way round may destroy the board. Keep the hot iron away from the printed foot and off your skin.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Board, soldered and tested | 1 | [board page](../../electrical/olga_board/README.md) |
| 2 | [Robot cable, M8, 8 wires](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-1M-67/16682042) | 1 | bought |
| 3 | [Cable Grommet](print/stl/Cable_Grommet.stl) | 1 | printed |
| 4 | [Cable tie, stops a pull on the cable](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053) | 1 | bought |
| 5 | [M2 x 6 thread-forming screw](https://www.mcmaster.com/99461A915/) | 4 | bought |
| | Robot lead with its thermal fuse | 1 | step 5 |

**Tools:** soldering iron · shrink sleeve · long pliers · small screwdriver for the M2 · polyimide tape in strips of 5 mm · tweezers · side cutter · luggage scale · meter

**How tight:** M2 in plastic: snug, no more.

### 10a. Robot cable in and soldered

![Step 10: The cable goes in from outside through the rear wall, the soft grommet sits in the hole](guide/step_10.jpg)

*The cable goes in from outside through the rear wall, the soft grommet sits in the hole.*

1. Put the grommet and the second cable tie, still open, on the robot cable.
2. Push the cable from outside through the rear wall until it comes out at the bottom of the foot.
3. Solder the four wires of the robot lead on, a shrink sleeve over each joint. The long wire with the thermal fuse goes to gray, 3 seconds at most. Pin 2 goes to RED, pin 3 to white, pin 4 to brown.
4. Beep from the board plug to the round plug: pin 1 to 5, 2 to 8, 3 to 1, 4 to 2, and no other pair.

### 10b. Cable tied

![Step 10: The cable inside, front shell and motor left out: grommet, tie in the saddle, second tie as a stop](guide/step_10b.jpg)

*The cable inside, front shell and motor left out: grommet, tie in the saddle, second tie as a stop.*

1. Pull the cable back until its jacket ends about 28 mm inside the wall, and press the grommet in.
2. Close the tie in the saddle with long pliers. Turn its head toward the side wall.
3. Close the second tie round the cable alone, right behind the saddle. Turn its head slantwise, half to the side wall and half down to the foot. A hex key must pass beside both heads later.
4. Pull the cable with 50 N on the luggage scale. It must not move in its ties.

### 10c. Board in

![Step 10: The board goes up onto its four posts](guide/step_10c.jpg)

*The board goes up onto its four posts.*

![Step 10: Which way round the board goes, seen from the front left without the shells](guide/step_10d.jpg)

*Which way round the board goes, seen from the front left without the shells. The USB socket is at the window.*

1. Lead the motor wires straight down at the front left.
2. Put both [JP1 shunts](../../electrical/olga_board/README.md#jumpers) on, the way your robot needs them. Plug both leads into the board now, later there is no room. Bend the wires flat right above the plugs, only 5 mm are free there.
3. [Bind the thermal fuse onto the resistor R11](../../electrical/olga_board/docs/THERMAL_FUSE.md#lay-it-on-r11) with two strips of polyimide tape and lay its two wires flat. Nothing may stand higher than 12 mm above the board.
4. Push the board up onto its four posts. Start all four screws from below, then tighten them. One misses its post: open that hole of the board to 2.5 mm.

**Good when:** The meter reads 3 to 6 kohm between pin 5 (gray) and pin 8 (red) of the round plug, and the cable does not move.

## Step 11: USB flap

**2 min**

![Step 11: USB flap](guide/step_11.jpg)

![Step 11: The flap from inside, with its pin](guide/step_11b.jpg)

*The flap from inside, with its pin.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [USB Flap](print/stl/USB_Flap.stl) | 1 | printed |

1. Push the pin of the soft flap into the small round hole beside the USB window, until it snaps in.
2. Press the flap flush.

**Good when:** It sits flush all round and opens with a fingernail.

## Step 12: Fingers

**25 min**

> [!WARNING]
> Never put your own fingers between the seats or the pads, also not when the wood is in. The wood must be 5 to 6 mm thick: over 7 mm it stands in the way of the pads. Never leave the washers out: the screws would press on the deck and jam the hand.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Hard Finger 62](print/stl/Hard_Finger_62.stl) | 2 | printed |
| 2 | [TPU Pad 62](print/stl/TPU_Pad_62.stl) | 2 | printed |
| 3 | [M5 x 16 socket head screw](https://www.mcmaster.com/95263A374/) | 2 | bought |
| 4 | [M5 washer](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980) | 2 | bought |

**Tools:** torque screwdriver · 4 mm hex key, long · flat piece of wood, 40 x 20 mm, 5 to 6 mm thick, with a string · two loops of strong string · long pliers · steel ruler · safety glasses · a second person · needle file · sandpaper 120 · dust mask

**How tight:** M5: 0.55 N m.

### 12a. Hold the jaws open with the wood

![Step 12: The pad slides into the finger from the open side, until it clicks](guide/step_12.jpg)

*The pad slides into the finger from the open side, until it clicks.*

1. Slide a pad into each finger from its open side, until it clicks.
2. Glasses on. The board is in the hand and plugged into the motor lead, the robot cable is connected to nothing, no USB cable is in.
3. Turn the two M5 x 16 with their washers six turns into the metal finger seats again, each with a loop of string under its washer. Stand the hand on its foot.
4. Pull the two strings slowly apart until a little more than 40 mm stand between the seats. If you are alone, tie one string to a fixed hook.
5. Let a second person lay the flat piece of wood on the deck between the seats, with pliers. Its string hangs out over the front.
6. Let the strings back slowly. The wood now holds the jaws.

### 12b. Fingers on

![Step 12: Finger, washer and screw go on from the tip side](guide/step_12b.jpg)

*Finger, washer and screw go on from the tip side.*

![Step 12: The key under the finger goes into the groove of the jaw](guide/step_12c.jpg)

*The key under the finger goes into the groove of the jaw.*

1. Take the screw and the string out of one seat.
2. Hold a finger at its back and put it on this jaw, with the key in the groove. A tight key: file it first until it goes in without force.
3. Put the same M5 x 16 with its washer in from the tip side and tighten it. It takes 6 turns or more by hand.
4. Do the same with the other finger. Hold the steel ruler against the front sides of both fingers while you tighten it.
5. One finger stands more than 0.3 mm higher: sand its top.

### 12c. Wood out

![Step 12: Both fingers are on, about 45 mm open](guide/step_12d.jpg)

*Both fingers are on, about 45 mm open. Now the wood can come out.*

1. Lay a loop of string round each finger, close to the body. Pull the two strings slowly apart until about 45 mm stand between the pads, never more than 50.
2. Let the second person lift the wood out by its string.
3. Let the strings back slowly, the hand closes.
4. More than 0.5 mm of air at the tips: a strip of paper, 0.1 mm, under one end of a finger foot moves the tip by about 0.2 mm.

**Good when:** Closed, the two pads touch over their whole length.

## Step 13: First tests on the bench

**120 min**

> [!WARNING]
> Glasses on, hands out when the power is on. If only the motor driver stops while the 24 V stay on, an open hand snaps shut in about a quarter of a second, and nothing on the board stops that. A plug goes in or out only with the 24 V off, after 10 seconds, and with the hand closed.

**Tools:** vise with soft jaws · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · luggage scale · foam block 60 mm wide · safety glasses · two loops of strong string · bench cable · meter · phone for slow motion video

### 13a. By hand, no power

![Step 13: Closed and not on the robot yet](guide/step_13.jpg)

*Closed and not on the robot yet.*

1. Go through the list ["Check by hand, before any power"](#check-by-hand-before-any-power) at the end of the guide.
2. Lay the closed hand loose on the table, the board plugged in, the robot cable connected to nothing. Tie one fingertip to a fixed hook and pull the other one with the luggage scale. At 18 to 36 N the hand just opens (calculated). Line B7 of [test T01](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power), 140 mm open, waits until part c has passed.
3. Close the hand and clamp the foot in a vise with soft jaws, only as tight as it needs.

### 13b. First run with power

![Step 13: After homing the hand stands about 90 mm open](guide/step_13b.jpg)

*After homing the hand stands about 90 mm open.*

1. Plug the [bench cable](../../bom/TOOLS.md) onto the robot cable and clip the supply to it while it is off: plus to pin 5, minus to pin 8. Find the two wires with the beeper, never by color.
2. Plug in the USB cable with its 5 V wire cut. Take your hands away from the jaws and switch on, 24 V with a limit of 1 A.
3. [Type `home rail`](../../software/firmware_ak/README.md#e-all-springs-in-home). The fingers close gently, open slowly, close until the pads meet, and open to about 90 mm. It takes 13 to 19 seconds.
4. Type `status`. It must show springs between 0.7 and 1.3 x drawing.
5. Do the first slow moves: [test T07, part A](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass).

### 13c. Brake test with all springs

![Step 13: Fully open, where the brake test with all springs starts](guide/step_13c.jpg)

*Fully open, where the brake test with all springs starts.*

1. Put the 60 mm foam between the fingers with pliers for the first try.
2. Open the hand and pull the robot cable off the supply: [test T06, stage 2](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power). The hand must creep shut in about 1.2 seconds, never under 0.5, five times without the foam.
3. Do the same with the switch of the supply: test T06, stage 3.
4. Parts B and C of test T07 wait for another day, before the robot: about two hours. Stop at the first "no".

**Good when:** The hand creeps shut every time the power goes. If it snaps shut even once, stop, leave it closed, switch the 24 V off and take the springs out as in ["Change a spring"](DESIGN.md#service).

## Step 14: Robot plate on the robot

**10 min**

> [!WARNING]
> The robot stands still, its stop button is pressed and its tool power is off. An older UR5 (CB3) has threads of only 6 mm: grind the four screws to 9.0 mm for it, with glasses on. CR3, UR3e and UR5e have 8 mm by their manuals.

![Step 14: Robot plate on the robot](guide/step_14.jpg)

![Step 14: The side toward the robot, with the pin and the printed ring](guide/step_14b.jpg)

*The side toward the robot, with the pin and the printed ring.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Robot Plate](drawings/robot_plate.pdf) | 1 | metal |
| 2 | [Centering Ring](print/stl/Centring_Ring.stl) | 1 | printed |
| 3 | [M6 x 10 low head screw](https://www.mcmaster.com/93070A141/) | 4 | bought |
| 4 | [Pin 6 x 12](https://www.mcmaster.com/98380A149/) | 1 | bought |

**Tools:** 4 mm hex key · sandpaper 1000 · caliper · dust mask · safety glasses · luggage scale for the 5 N m

**How tight:** M6: 5 N m, crosswise.

1. Measure how deep the threads of your robot flange are. 7 mm or more is good, the screws go 6.3 mm in.
2. Press the 6 mm pin into the robot plate until 5.0 to 5.5 mm stand out on the side of the robot.
3. Rub the pin with 1000 grit paper until it slides into the robot flange by hand. Its hole there has a floor, a pressed pin never comes out again.
4. Push the printed ring into the round recess of the flange, by hand too. Sand it, wet or with a dust mask on, if it does not go in.
5. Lay the plate on, pockets up, and fix it with four M6 x 10 low head screws. It stays on the robot, OLGA Link and OLGA Iris fit on it too.
6. If the plate sits half a turn round, the hand still fits. The cable then leaves on the other side.

**Good when:** The plate lies flat on the flange, no light shows under it.

## Step 15: Gripper onto the robot plate

**5 min**

> [!WARNING]
> The hand is closed, nothing is in the fingers, the stop button is pressed, the tool power is off, and nobody stands under the hand. No power tool: the plastic beside the strips is thin. Do not pull the foot down with the screws.

![Step 15: Gripper onto the robot plate](guide/step_15.jpg)

![Step 15: Seen from below, without the robot: two screws on each side](guide/step_15b.jpg)

*Seen from below, without the robot: two screws on each side. The foil goes into the gap between plate and shell.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [M4 x 10 countersunk screw](https://www.mcmaster.com/91294A190/) | 4 | bought |

**Tools:** 2.5 mm hex key · Loctite 222 · meter · kitchen foil · cable tie or tape · cloth

**How tight:** M4: 1.0 N m, crosswise, by hand key only. Again later: M5 0.55, motor plate 0.3 from below, spring plugs 0.2 N m.

1. Close the hand. Put the foot over the plate, cable to the rear. It must sit flat without force.
2. Look past each side screw. Fill a gap between shell and plate with strips of aluminum foil, else the screw bends the wall for as long as the hand is mounted.
3. Put in four new M4 x 10 through the metal strips, each with a small drop of Loctite 222 on its tip. Wipe the rest off, it can crack plastic.
4. [Check the port of the robot](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power) once with a meter, by pin number: +24 V on pin 5, GND on pin 8. Then switch the tool power off and wait 10 seconds.
5. Plug the cable in. Lay the rest in a flat coil beside the foot and tie it there. Never tie it to the arm behind the last joint, it would wind up and tear.
6. Set the collision limit of the robot to the lowest force that it offers.
7. Go on with ["First run on the robot"](#first-run-on-the-robot) below the steps.
8. After one day and after one week, tighten again, with the hand closed and the tool power off: finger screws, side screws, and the screws of the spring plugs. With the gripper off its plate, the four screws of the motor plate too.

**Good when:** The foot lies on the plate all round, the four heads are flush in their strips. When the tool power comes on, nothing moves. The hand never homes by itself: send the command for it, with everybody's hands away.

# Good to know

## Check by hand, before any power

Do this at the start of step 13. The board is plugged into the motor lead, the robot cable is connected to nothing, and no USB cable is in. Wear glasses. One "no" means: do not switch on.

To open the hand, lay a loop of string round each finger, close to the body, and pull the two strings slowly apart. Your own fingers never go between the pads.

- [ ] Closed, both fingers stand the same distance from the body. One wrong tooth makes 3 mm of difference.
- [ ] The hand closes by itself from 40 mm. Let the strings back slowly.
- [ ] The fingers move without a hard spot up to 40 mm. Do not pull them wider now.
- [ ] The two pads meet over their full length.
- [ ] No wire touches a spring, a rack or a jaw.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight. Paint a line across head and part, so you see later if one has turned.

<!-- source: 3 mm and 50 N: dev/tests/protocols/1_before_power.md, T01 B2 and B8 -->

## The first tests, in this order

Do not change the order. Each line makes the next one less dangerous. Every test has its own page with a sheet to fill in: [test plan](../../dev/tests/README.md).

| When | Test |
|---|---|
| Before step 1 | [Motor alone, T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part A, and [board alone, T05](../../dev/tests/protocols/1_before_power.md#t05-board-on-the-bench), parts A, C, D and E |
| Step 4b | T02, part B, and [how hard the motor pushes, T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) |
| Step 6c | T05, part G: motor on the board, no springs |
| Step 7c | [Brake test, T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), stage 1: thin springs, no power |
| Step 10c | T05, parts B and F: the robot cable |
| Step 13a | [T01, part B](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power): checks with all springs |
| Step 13b and c | [First run, T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A, then T06, stages 2 and 3, then T07, parts B and C |
| Before the robot | [Force](../../dev/tests/protocols/4_force.md), and [power cut with a part](../../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut) |

**Plugs:** switch the 24 V off, wait 10 seconds, then plug in or unplug, with the hand closed. Never connect a normal USB cable while the 24 V are on, use the one with its 5 V wire cut. Plugging USB in can restart the board, and then an open hand snaps shut.

## First run on the robot

**First a grip from your PC,** on the bench: [the first 10 minutes](../../software/README.md#the-first-10-minutes). Then the robot:

1. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
2. Set the speed of the robot to 10 % and its collision limit to the lowest force that it offers. 150 N from the side can crack a printed shell (calculated).
3. Everybody's hands are away. Switch the tool power on. Nothing moves, the hand never homes by itself. It keeps the homing from the bench.
4. If it says "home it first": close the hand, plug in the USB cable with its 5 V wire cut, and type `home rail`. **The fingers move for 13 to 19 seconds.** Then activate the hand.
5. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
6. Touch a soft block with 30 N or less, and lift it 50 mm.
7. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../dev/tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

**For a long wait,** close the hand, or let it wait open at <!--=rail.wait_opening_mm-->90<!--/--> mm or less. There the motor never gets too warm. Open to 140 mm only for the moment you need it.

<!-- source: 10 %, 30 N, 50 N: SAFETY.md. 150 N: mechanical/rail/DESIGN.md, Strength of the body, scaled from 100 N. Power on and homing: software/firmware_ak/README.md -->

## Five rules for the whole build

1. **Inserts: 240 °C, slow, and stop early.** Lay the shell with its outside flat on the thick metal plate, it keeps the outside from getting soft. Stop 0.2 mm before the brass is flush, then press it home with the cold steel bar. An insert that stands out under a rail bends the rail.
2. **Glue: only the gear, the foot strips and the rubber stops.** Clean both faces with alcohol. Try every glued part dry first. Loctite 638 opens again only with heat.
3. **Torque: use the value of the step, never more.** Plastic under a screw head slowly gives way. A tighter screw does not hold better, it breaks the part.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) on the screws of motor, hub, racks and blocks. Loctite 222 (purple) on the four side screws of the foot. None on screws in plastic inserts, also not on the four long ones: it can crack plastic.
5. **Dust: keep it out of the rail blocks.** Drill, sand and clean the printed parts before the first rail comes out of its bag. Sand PET-CF wet or wear a dust mask, the dust holds carbon fibers.

**One high torque:** 5 N m (robot plate) is a push of 50 N, 100 mm away from the screw. A luggage scale shows you this force.

## Print these bench tools first

The files are on the page [Print the parts](../PRINT.md#olga-rail).

| Tool | What it is for |
|---|---|
| **Length Bar** | 140.0 mm long, like the distance of the outer rail screws. Shows how much your plastic shrinks, before you print the shells |
| **Rack Gauge** | Lies under the far end of the jaw plate in step 3, so the teeth of both racks stand at the same height |
| **Spring Stretcher** | A flat bar with two notches. It holds the thick spring as long as the thin one while you turn the plugs in |

<!-- source: mechanical/rail/tools.py -->

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps, with the hand closed and the tool power off.

| When | What |
|---|---|
| After one day | Finger screws, four side screws of the foot, motor plate, fixed spring plugs |
| After one week | The same once more |
| After every crash | Look at the foot, its four side screws and the fingers. Search for cracks and white lines |

## Care and parts that wear

First put the part down, close the hand and switch the power off. Never reach between open jaws to clean them.

| Part | What to do | When |
|---|---|---|
| Springs | Change all four, also when they look good. Cut one spare set now | after 400,000 full strokes, about 400 working days with 1,000 grips a day |
| Pads | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Rails and racks | Deck out, a thin film of light grease in the two grooves of each rail and on both racks. Deck in, then let the motor move the hand ten times, hands away | once a year |
| Rubber stops | Look at them when the deck is out | once a year |
| Chips | Point the fingers down, then wipe the lips and the deck. Blow only outward, never into the slot | every day when you work with chips |
| Brake | Short brake test, see [T21](../../dev/tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |

The numbers are calculated, nobody has run this hand yet.

<!-- source: 400,000: calculated spring life, mechanical/rail/DESIGN.md. 10,000: dev/tests/protocols/7_wear_and_samples.md, T21 step 6 -->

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
| It snaps shut, even once | The brake does not work | Leave it closed. Springs out, see [Change a spring](DESIGN.md#service). Then test the [board](../../electrical/olga_board/README.md) again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Close the hand and switch off. Look at the springs, then type `home rail` with all hands away |
| The motor gets warm while the hand is open | It holds the springs all the time | Wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less, or closed |
| The board or the motor is new | The board does not know yet which way its motor turns. It would stop the first `home` with a fault | Teach it first: [A new board or a new motor in a finished hand](../../software/firmware_ak/DETAILS.md#a-new-board-or-a-new-motor-in-a-finished-hand) |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
