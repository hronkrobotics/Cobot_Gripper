# Build OLGA Link

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Link, the arm gripper: a black printed body with two slim fingers on parallel arms, half open](../../docs/img/link_hero.jpg)

**15 steps, about 16 hours of work without the board, plus 7 days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Two strong springs close this hand, also without power. They go in at step 12. From then on: glasses on, no fingers between the arms, and the board stays plugged into the motor. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_LINK.md)
- [ ] [Printed parts and bench tools](../PRINT.md#olga-link)
- [ ] [Metal parts](../ORDER_METAL.md#olga-link), without the cam disc. That one comes last
- [ ] [Board](../../electrical/README.md), soldered and tested alone
- [ ] [Motor, turned by hand with a meter on its plug, plus contact marked](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first)
- [ ] From the house: strong string, strong rubber bands, two wood blocks 50 mm high, foam 60 mm wide, a stick 100 mm long, a paint marker, a phone that films in slow motion, and a second person for step 13

**The plan:** you build the hand once with a printed trial cam and no springs. When it runs freely, the metal cam and the springs go in, in steps 12 and 13. The hand comes apart three times for that.

**Right** is always the side of the USB window. In pictures from the front it is on the left. The **front** has the word OLGA on it, the **rear** has the cable.

## Measure these things first

Ten minutes with a caliper, before you order the metal parts. The makers do not publish these sizes, or they differ.

| Measure | Good | If not |
|---|---|---|
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the cam disc |
| Length of the whole motor | 45.3 mm or less | Sand the inside of the rear door |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more | Grind the four screws. An older UR5 (CB3) has only 6 mm: 9.0 mm long for it |
| Your 688 bearings, outside | 16.0 mm | Print the [coupon](../PRINT.md#print-the-test-coupon-first) again with your bearing |

<!-- source: dev/tests/protocols/1_before_power.md, T01 A2 to A4. Recess 15 mm: drawings/cam_disc.pdf, the boss is 14.90 0/-0.05 -->

## Step 1: Get the back shell ready

**40 min, then 24 h for the glue, twice**

> [!WARNING]
> Glue inside a bearing ruins it. An iron at 240 °C burns your skin.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Back Shell](print/stl/Back_Shell.stl) | 1 | printed |
| 2 | [Foot Strip](drawings/foot_strip.pdf) | 4 | metal |
| 3 | [Ball bearing 688, 8 x 16 x 5](https://www.aliexpress.com/item/1005008537901204.html) | 4 | bought |
| 4 | [M3 heat-set insert](https://www.mcmaster.com/94459A130/) | 3 | bought |
| | Front Shell, empty | 1 | step 8 |
| | Robot Plate | 1 | step 14 |
| | M4 x 10 countersunk screw | 4 | step 15 |
| | [Epoxy, slow, two parts](https://www.mcmaster.com/1813A221/) | a little | bought |

**Tools:** soldering iron, 240 °C, with an M3 insert tip, tip and barrel at most 10 mm thick · cold flat steel bar · steel ruler · sandpaper 120 · file · grease · nitrile gloves · alcohol

### 1a. Foot strips

![Step 1: Two strips in each shell, flush with the wall](guide/step_01.jpg)

*Two strips in each shell, flush with the wall. The picture shows the back shell.*

1. Stand both empty shells, closed and dry, on the robot plate. If one ledge does not touch, file the other one.
2. Put a little grease on the edges of the plate and on the four M4 x 10.
3. Roughen the four strips and their pockets with sandpaper and wipe both with alcohol.
4. Glue the strips in at the bottom of the narrow sides, two in each shell, countersink outside. Keep the glue 3 mm away from the parting line, so the shells do not stick together.
5. Close the shells again on the robot plate, press them down and put in the four M4 x 10 lightly. A strip must be flush or up to 0.3 mm below the surface.
6. Wait 24 hours, then open the shells.

### 1b. Inserts and bearings

![Step 1: Three inserts and four bearings in the back shell](guide/step_01b.jpg)

*Three inserts and four bearings in the back shell.*

1. Melt three M3 inserts into the lugs for the motor plate. Stop 0.2 mm before they are flush and push the rest with a cold flat bar.
2. Lay the steel ruler over each one. It must touch brass and plastic at the same time, because the motor plate rests on the brass. One went in deeper: lay thin foil on it when the motor plate goes on.
3. Try every 688 bearing dry in its seat, these four and the four of the front shell. It drops in by its own weight. Sand a tight seat.
4. Glue four 688-2RS bearings into the rear seats, glue only on the outer ring.
5. Turn every bearing with a finger after one minute.
6. Wait 24 hours. Full load comes after 72 hours.

**Good when:** Every bearing turns by hand with a light, even drag. The rubber seals cause it, that is normal.

## Step 2: Make the two leads, robot cable into the shell

**90 min**

> [!WARNING]
> In the robot cable RED IS GROUND and gray is +24 V. Swapped, they kill the board. The motor lead does not go onto the motor before step 3, part b.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Robot cable, M8, 8 wires](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-1M-67/16682042) | 1 | bought |
| 2 | [Cable Grommet](print/stl/Cable_Grommet.stl) | 1 | printed |
| 3 | [Cable tie 2.5 x 99](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053) | 2 | bought |
| | [Motor plug XT30(2+2), bare](https://www.aliexpress.com/item/1005008255764206.html) | 1 | bought |
| | Board plug, 6 pins, with its six wires | 1 | board page |
| | Board plug, 4 pins, with its four wires | 1 | board page |
| | [One-time thermal fuse](https://www.lcsc.com/product-detail/C3032538.html) | 1 | bought |
| | [Shrink sleeve, small sizes](https://www.aliexpress.com/item/1005008146302901.html) | a little | bought |
| | Back Shell | 1 | step 1 |

**Tools:** soldering iron · shrink sleeve · long nose pliers · polyimide tape · wire stripper · side cutter · meter · luggage scale

### 2a. Motor lead

![Step 2: Both leads, with their pins and lengths](guide/step_02b.jpg)

*Both leads, with their pins and lengths.*

1. Take the [two plugs with their wires](../../electrical/olga_board/BUILD_PCB.md#make-the-two-plugs) that you made for the board tests.
2. Cut the six wires of the 6 pin plug, so that the finished lead measures 105 mm from the back of the motor plug to the top of the board plug.
3. Slide a shrink sleeve of only 5 mm onto each wire.
4. Lay the power cable from the box of the motor beside the bare plug, the same side up. Your wires go where its wires are: 5 and 6 (24 V) to red, 3 and 4 (GND) to black, 1 (CAN H) to white, 2 (CAN L) to blue. Red must sit on the contact that was plus in [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone).
5. Solder 5 and 6 straight into one big cup, 3 and 4 into the other. Solder 1 and 2 to the two loose small contacts, then push these into the plug.
6. Shrink the sleeves over the joints.

### 2b. Robot lead with the thermal fuse

1. Cut the robot cable to about 450 mm from its round plug and take 45 mm of the jacket off the bare end.
2. Push this end from outside through the rear wall, put the grommet on, and pull 200 mm through, so that you can work beside the shell.
3. Cut the four wires of the 4 pin plug to 40 mm. Solder wire 2 to the RED robot wire (GND), wire 3 to the white one (A) and wire 4 to the brown one (B). Put a shrink sleeve over each joint.
4. Make the [fuse lead](../../electrical/olga_board/docs/THERMAL_FUSE.md#make-the-lead) between wire 1 and a wire of 80 mm, cut from the rests. The page has 14 short steps. Do not skip the tape: the folded lead carries 24 V.
5. Solder the end of the 80 mm wire to the gray robot wire (24 V).
6. Insulate the four other robot wires one by one.

### 2c. Cable into the shell

![Step 2: Make the two leads, robot cable into the shell](guide/step_02.jpg)

1. Beep from each contact to its own wire, and from pin 1 through the thermal fuse to the gray wire. No beep there means that the fuse has opened: take a new one.
2. Pull the cable back until its jacket ends 28 mm inside the wall, and press the grommet in.
3. Tie the cable to its saddle with two cable ties.
4. Pull the cable once with 50 N on a luggage scale. It must not move in its ties.

**Good when:** The meter beeps from each contact to the right wire and to no other, and the cable does not move.

## Step 3: Motor, motor plate, motor plug

**30 min**

> [!WARNING]
> Plus and minus swapped kills the motor. So measure the lead before it goes on, also if you copied the cable of the maker. Never take longer screws than M2.5 x 8 for the motor: the holes are 5 mm deep, and a screw that stands on the bottom feels tight and holds nothing.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Motor AK45-10](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) | 1 | bought |
| 2 | [Motor Plate](drawings/motor_plate.pdf) | 1 | metal |
| 3 | Motor lead | 1 | step 2 |
| 4 | [Cable tie 2.5 x 99](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053) | 1 | bought |
| 5 | [M3 x 8 countersunk screw](https://www.mcmaster.com/91294A128/) | 3 | bought |
| 6 | [M2.5 x 8 countersunk screw](https://www.mcmaster.com/91294A035/) | 3 | bought |
| | Tested board, for part b and c | 1 | step 10 |

**Tools:** torque screwdriver · 1.5 and 2 mm hex key · Loctite 243 · setup adapter of the motor (RUBIK LINK) · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · meter · caliper · side cutter · bench cable

**How tight:** M2.5 in the motor: only 0.25 N m, just the last 1.6 mm of the hole have a thread. M3 of the motor plate: 0.4 N m.

### 3a. Motor into the shell

![Step 3: Motor, motor plate, motor plug](guide/step_03.jpg)

![Step 3: What is connected to what while the motor gets its settings](guide/step_03d.jpg)

*What is connected to what while the motor gets its settings.*

1. Set the motor with its [setup adapter](../../software/firmware_ak/README.md#a-motor-settings): phase current 2.3 A, bus current 1.5 A, CAN 1 Mbps, feedback 500 Hz, timeout 100 ms. Switch it off and on and read the values back.
2. Measure the length of the motor. 45.3 mm or less is good. If it is longer, sand the inside of the rear door in step 11.
3. Push each M2.5 x 8 through the motor plate. What stands out must be 0.1 mm less than the depth of its hole in the motor, else grind the tip.
4. Screw the plate to the front ring of the motor with the three M2.5 x 8 and a small drop of Loctite 243. Count the turns by hand: 3.5 or more.
5. New motor: do [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part B, and [test T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) now, while its disc is free.
6. Slide both into the back shell from the front, the socket of the motor low on the side of the USB window.
7. Look from the rear and center the motor: the gap to the round opening is the same all round, about 0.7 mm.
8. Press the plate onto the brass of the inserts and fix it with three M3 x 8.

### 3b. Find plus and plug the motor in

![Step 3: From the rear: the plug goes straight onto the motor, the tie holds its wires at the wall](guide/step_03b.jpg)

*From the rear: the plug goes straight onto the motor, the tie holds its wires at the wall.*

1. Lay the tested board beside the shell. Push the robot plug and the board end of the motor lead into it, the motor end stays free.
2. Plug the [bench cable](../../bom/TOOLS.md) onto the round plug and connect the supply: 24 V, limit 0.5 A, plus to pin 5, minus to pin 8. Find the two wires with the beeper, never by color.
3. Measure in the free motor plug: write down which big contact is plus. The two small contacts show about 2.5 V, never 24 V.
4. Switch the 24 V off and wait 10 seconds.
5. Compare with the motor. Plus of the lead must meet the contact that was plus when you turned the bare motor by hand in test T02. If not, change the two big contacts of the lead first.
6. Set the [jumper JP3](../../electrical/olga_board/README.md#jumpers) for your motor.
7. Push the lead straight onto the motor. Later nobody can reach this plug.

### 3c. Brake and direction by hand

![Step 3: The face to turn, seen from the front](guide/step_03c.jpg)

*The face to turn, seen from the front. Clockwise is the same turn for all three hands.*

1. Take the supply off the board. Turn the motor disc by hand, first slowly, then fast. Fast it must feel clearly heavier, as if in thick oil. That is the brake.
   **Careful:** If it does not feel heavier, stop here. The brake does not work, and no spring may go into this hand.
2. Switch the 24 V on again with a limit of 0.5 A, with the USB cable that has its 5 V wire cut. Nothing may move.
3. Open the [Serial Monitor](../../software/firmware_ak/README.md#1-flash-it) and type `status`. The brake must read 0.00 A, else switch off at once.
4. [Type `listen`](../../software/firmware_ak/README.md#3-text-commands). It shows about 500 messages in a second. No messages: switch off, swap wires 1 and 2 in the 6 pin board plug and try again. If it says `coarse`, type `motor setup` and answer yes twice.
5. [Type `direction`](../../software/firmware_ak/README.md#b-listen-and-teach-the-direction). Then turn the metal disc of the motor clockwise by hand, about a quarter turn, as you look at its face, and let go. You have 30 seconds.
6. After a second the board says: ok, stored. It adds that the angle grows or that it falls, both are right.
7. Type `direction` and make the same turn once more. Now the answer must begin with: `ok, the same as before`. If it says `ok, stored again`, one of the two turns went the wrong way round: do it again until it is the same as before.
8. Switch the 24 V off, wait 10 seconds and pull both leads out of the board.
9. Tie the wires of the lead to the small wedge on the side wall, head of the tie to the rear, and lead them under the motor to the other side.

**Good when:** The plug sits home, the brake makes a fast turn heavy, the second answer begins with "ok, the same as before", and no wire stands in front of the motor plate, because the cam turns there.

## Step 4: Pins and bearings into the arms

**120 min, with three waits of 24 h for the glue**

> [!WARNING]
> Left and right arms are mirror images: the bed of the lever plate belongs to the front, the side of the cam. Glue on a bearing seal ruins the bearing. No gloves near a turning drill.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Inner Arm Right](print/stl/Inner_Arm_Right.stl) | 1 | printed |
| 2 | [Inner Arm Left](print/stl/Inner_Arm_Left.stl) | 1 | printed |
| 3 | [Outer Arm Left](print/stl/Outer_Arm_Left.stl) | 1 | printed |
| 4 | [Outer Arm Right](print/stl/Outer_Arm_Right.stl) | 1 | printed |
| 5 | [Lever Plate Left](drawings/lever_plate_left.pdf) | 1 | metal |
| 6 | [Lever Plate Right](drawings/lever_plate_right.pdf) | 1 | metal |
| 7 | [Pin 8 x 24](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance) | 6 | bought |
| 8 | [Pin 8 x 12](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance) | 2 | bought |
| 9 | [Ball bearing 695, 5 x 13 x 4](https://www.aliexpress.com/item/1005008537901204.html) | 8 | bought |
| 10 | [Hex sleeve M4 x 8](https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/970080471/6174754) | 6 | bought |
| 11 | [Pin 5 x 10](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance) | 2 | bought |
| | M4 x 10 countersunk screw | 6 | step 7 |
| | Knuckle and one shim, to try | 1 | step 5 |
| | [Loctite 638](https://www.mcmaster.com/91458A433/) | a little | bought |
| | [Epoxy, slow, two parts](https://www.mcmaster.com/1813A221/) | a little | bought |

**Tools:** arm jig and pin gauge (printed bench tools) · 8 mm drill, turned by hand · 8 mm rod, 70 mm long · two 5 mm rods · 2.5 mm hex key · caliper · file · nitrile gloves for the glue

### 4a. Sleeves into the inner arms

![Step 4: Inner arm of the right side, with its lever plate](guide/step_04.jpg)

*Inner arm of the right side, with its lever plate.*

1. Lay the two lever plates down with the countersinks up. They must be a mirror pair, like a left and a right shoe.
2. Lay each plate into the bed of its arm, countersinks in front. It must lie flat, else the shop made two equal ones.
3. Run an 8 mm drill by hand through the front and the rear pin hole of every arm, in one pass.
4. Try the hex sleeves in their holes. They must slide in, else file the holes.
5. Glue three sleeves into each inner arm with epoxy.
6. Screw the lever plate on lightly with greased M4 x 10 and push an 8 mm rod through plate and rear pin hole. The sleeves set in line like this.
7. Wait 24 hours, then take the plates off.

### 4b. Roller pins into the lever plates

![Step 4: The lever plate with its two pins, seen from the rear, the side of the roller](guide/step_04b.jpg)

*The lever plate with its two pins, seen from the rear, the side of the roller.*

1. Measure the two 8 x 12 pins. 12.1 mm long or less is good, else grind one end.
2. Glue the 8 x 12 pins in with Loctite 638. They stand 0.3 mm out at the rear, the side of the roller.
3. Glue the 5 x 10 pins in with Loctite 638. They stand 4.6 mm out at the rear. In front they may stand 0.9 to 1.9 mm out.
4. Hold the pin gauge across the plate and check both pins before the glue sets. Later it opens only with heat.
5. Wait 24 hours. The next part can go on meanwhile.

### 4c. Pins and bearings on the arm jig

![Step 4: The outer arm of the same side: two pins, two bearings](guide/step_04c.jpg)

*The outer arm of the same side: two pins, two bearings. The other side is its mirror image.*

1. Try the knuckle with one shim dry between the two bearings of every arm tip. It goes in by hand, else sand its flat side.
2. One side at a time: glue one 8 x 24 pin into the inner arm with epoxy, 5.85 mm out over the flat face of the arm (5.15 mm over the small collar).
3. Glue two 8 x 24 pins into the outer arm, down to the stop.
4. Glue two 695-2RS bearings into the tip of each of the two arms, glue only on the outer ring, and push a 5 mm rod through both.
5. Lay both arms on the arm jig. Push all pins to the same side of the jig holes.
6. Leave them on the jig for 24 hours. Then do the same with the other side.

**Good when:** The gauge touches pin and face at the same time, and every bearing turns by hand.

## Step 5: Knuckles, arm sets into the shell

**70 min, then 24 h for the glue**

> [!WARNING]
> No springs in this step. Leave springs, posts and tubes in their box until step 12.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Knuckle Seat](print/stl/Knuckle_Seat.stl) | 2 | printed |
| 2 | [M5 flange nut, steel](https://www.mcmaster.com/90374A111/) | 2 | bought |
| 3 | [Pin Cap](print/stl/Pin_Cap.stl) | 4 | printed |
| 4 | [Pin 5 x 36](https://jlcmc.com/product/s/B08/BACA/linear-shaft-solid-straight-g6-tolerance) | 4 | bought |
| 5 | [Shim 5 x 7 x 0.5](https://www.aliexpress.com/item/1005001878233881.html) | 4 | bought |
| | Arms with their pins and bearings | 4 | step 4 |
| | M5 x 16 screw, for a test | 1 | step 9 |
| | [Super glue](https://www.mcmaster.com/7520A13/) | a drop | bought |

**Tools:** hold block (printed bench tool) · 5 mm drill, turned by hand · caliper · grease · epoxy · strong rubber bands · nitrile gloves

### 5a. Nut and shims

![Step 5: The steel flange nut goes in from the front, its flange toward the finger seat](guide/step_05.jpg)

*The steel flange nut goes in from the front, its flange toward the finger seat. In step 9 the screw clamps finger and knuckle between its washer and this nut.*

![Step 5: The shims lie on the flat side of the knuckle, between knuckle and rear bearings](guide/step_05b.jpg)

*The shims lie on the flat side of the knuckle, between knuckle and rear bearings.*

1. Press a steel flange nut M5 into the slot of each knuckle from the front, not from the finger side, flange toward the seat of the finger, until it snaps behind the two small ribs.
2. Turn an M5 x 16 in through the seat. It must turn easily. Take it out again.
3. Turn a 5 mm drill by hand through both pin holes.
4. Put a shim with a little grease on each hole of the flat side of the knuckle.

### 5b. Pins and caps

![Step 5: The two pins go in from the rear, then the caps](guide/step_05c.jpg)

*The two pins go in from the rear, then the caps.*

1. Hold the knuckle between its two arms, flat side to the rear.
2. Push both 5 x 36 pins in from the rear, dry, through the rear bearing.
3. Put a thin film of epoxy into the rear half of the knuckle hole and push each pin on, until its rear end lies 2.9 mm deep in the arm. Measure with the depth rod of the caliper.
4. Close the holes with the soft caps, one drop of super glue under each disc.
5. Wait 24 hours. Now you have two arm sets, each with an inner arm, an outer arm and a knuckle.

### 5c. Arm sets into the shell

![Step 5: Both sets go in from the front, without springs](guide/step_05d.jpg)

*Both sets go in from the front, without springs.*

1. Push both sets from the front into the rear bearings.
2. Put the hold block between the knuckles, right below the faces for the fingers.
3. Put a rubber band round both knuckles. The hand stands 50 mm open now, the right place for the next two steps.

**Good when:** Each knuckle turns freely between its arms, and the hold block sits between them without force.

## Step 6: Cam on the motor, rim guard

**25 min**

> [!WARNING]
> The trial cam is only for a hand without springs, with 0.3 N m at most.

![Step 6: Cam on the motor, rim guard](guide/step_06.jpg)

![Step 6: In place, hand 50 mm open: the small dot is on the side of the USB window](guide/step_06b.jpg)

*In place, hand 50 mm open: the small dot is on the side of the USB window.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Trial cam, a bench tool](bench/print/stl/Cam_Trial.stl) | 1 | printed |
| 2 | [Rim Guard](print/stl/Rim_Guard.stl) | 1 | printed |
| 3 | [Stop Strip](https://www.mcmaster.com/1376N13-1376N134/) | 4 | bought |
| 4 | [M2.5 x 8 countersunk screw](https://www.mcmaster.com/91294A035/) | 3 | bought |

**Tools:** 1.5 mm hex key · super glue · knife

1. Take the printed trial cam. The metal one comes in step 12.
2. Turn the motor disc by hand until the cam goes on with its small dot on the side of the USB window, a little above the middle. The hold block still keeps the hand 50 mm open.
3. Fix it with three M2.5 x 8, only until it does not move.
4. Turn it by hand over the full way. Nothing may rub.
5. Glue the four rubber strips into the round ends of the grooves. One of them would cover the head of a cam screw: cut about 1.5 mm off its corner, so that the key and the screw still pass.
6. Lay the rim guard in from the front, the soft arch over the cam. It keeps chips out. Later the lever plates stand in its way.

**Good when:** The dot stands on the side of the USB window, and the rim guard does not touch the cam.

## Step 7: Lever plates with rollers

**30 min**

> [!WARNING]
> Do not press a plate in with force. If the roller does not drop into its groove, turn the cam a little.

![Step 7: Lever plates with rollers](guide/step_07.jpg)

![Step 7: The roller, seen from the rear: plate, two shims, bearing](guide/step_07b.jpg)

*The roller, seen from the rear: plate, two shims, bearing.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Lever Cover Right](print/stl/Lever_Cover_Right.stl) | 1 | printed |
| 2 | [Lever Cover Left](print/stl/Lever_Cover_Left.stl) | 1 | printed |
| 3 | [Ball bearing 695, 5 x 13 x 4](https://www.aliexpress.com/item/32819517870.html) | 2 | bought |
| 4 | [M4 x 10 countersunk screw](https://www.mcmaster.com/91294A190/) | 6 | bought |
| 5 | [M2.5 x 5 countersunk screw](https://www.mcmaster.com/91294A012/) | 2 | bought |
| 6 | [Shim 5 x 7 x 0.5](https://www.aliexpress.com/item/1005001878233881.html) | 4 | bought |

**Tools:** 2.5 mm hex key · 1.5 mm hex key · feeler gauge · steel ruler · grease · luggage scale

**How tight:** M4: 1.5 N m, that is 15 N on the luggage scale, 100 mm from the screw. M2.5 of the cover: only until the cover does not move. No thread lock in this round, everything comes apart again.

1. Put two shims and then one 695ZZ bearing on each roller pin, with a little grease. Both shims lie between plate and bearing.
2. Turn the cam by hand until both grooves stand under the rollers. The dot is then on the side of the USB window.
3. Push each lever plate into its arm, countersinks in front, and fix it with three M4 x 10.
4. Hook the covers in at the top, swing them down over the pin and fix each one with an M2.5 x 5.
5. Take rubber band and hold block out. Move the hand slowly from closed to open and back.
6. Open it about half. Measure from the middle of the shell to both knuckles: the two distances differ by 2 mm at most. If one runs ahead, the cam sits half a turn wrong.
7. Push each arm to the rear. There must be 0.5 mm of air or more between lever plate and cam. Less: take one of the two shims off this roller pin.
8. Still less than about 0.4 mm of air: lay one paper ring, 0.1 mm thick, over the rear pin between arm and rear bearing.

**Good when:** Both knuckles always stand the same distance from the middle, and with the hand closed the dot stands at the top.

## Step 8: Front shell

**40 min, then 24 h for the glue**

> [!WARNING]
> Never pull a gap closed with the screws. If the shell does not close by hand, a bearing sits crooked, or the three thin ribs in the socket of a post are too thick: scrape them.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Front Shell](print/stl/Front_Shell.stl) | 1 | printed |
| 2 | [Ball bearing 688, 8 x 16 x 5](https://www.aliexpress.com/item/1005008537901204.html) | 4 | bought |
| 3 | [M3 x 50 countersunk screw](https://www.mcmaster.com/92125A151/) | 2 | bought |
| 4 | [M3 heat-set insert](https://www.mcmaster.com/94459A130/) | 2 | bought |

**Tools:** torque screwdriver · 2 mm hex key · soldering iron with an M3 insert tip · steel ruler · feeler gauge · sandpaper 120 · epoxy · nitrile gloves

**How tight:** M3 x 50: only 0.2 N m, the printed posts carry their pull.

### 8a. Dry fit

![Step 8: The front shell from inside: four bearings, two inserts](guide/step_08b.jpg)

*The front shell from inside: four bearings, two inserts.*

1. Melt two M3 inserts into the posts of the front shell, flush or up to 0.1 mm below, never proud.
2. Put the four bearings in dry and push the shell on. It must close by hand.
3. Push each arm to front and rear. It may move 0.1 to 0.6 mm.
4. More than 0.6 mm: lay paper rings, 12.5 mm inside and 15.8 mm outside, into the front bearing seats. One sheet is 0.1 mm. No steel shims there, they rub on the seal.
5. Less than 0.1 mm: sand the small round collar of this arm a little.

### 8b. Glue and close

![Step 8: Front shell](guide/step_08.jpg)

1. Glue the four 688-2RS bearings in, glue only on the outer ring.
2. Push the shell on at once. The four pins go into the bearings, the posts into their sockets.
3. Put in the two M3 x 50 from the rear.
4. Press the arms gently to the front and move the hand slowly over its whole way for the first minutes, so the bearings find their place.
5. Wait 24 hours. The springs of step 12 wait until this glue is 72 hours old.

**Good when:** The hand moves over its whole way with an even drag, and each arm has 0.1 to 0.6 mm of play to front and rear.

## Step 9: Fingers, first check by hand

**25 min**

> [!WARNING]
> Find every hard spot now. With springs in you cannot feel it any more, and the hand can hurt you.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Hard Finger 62](print/stl/Hard_Finger_62.stl) | 2 | printed |
| 2 | [TPU Pad 62](print/stl/TPU_Pad_62.stl) | 2 | printed |
| 3 | [M5 x 16 socket head screw](https://www.mcmaster.com/95263A374/) | 2 | bought |
| 4 | [M5 washer](https://www.digikey.ca/en/products/detail/bfirst-industrial/MFWZ-005/274980) | 2 | bought |

**Tools:** torque screwdriver · 4 mm hex key, long · caliper · steel ruler · needle file · sandpaper 120 · kitchen foil

**How tight:** M5: 0.55 N m, not more, again after one day.

### 9a. Fingers on

![Step 9: Fingers, first check by hand](guide/step_09.jpg)

![Step 9: Washer and screw go in from the tip side](guide/step_09b.jpg)

*Washer and screw go in from the tip side.*

1. Slide a soft pad into the grooves of each finger from its open side, until it clicks.
2. Put each finger on its knuckle with the key in the groove. A tight key: file it until it goes in without force.
3. Put one M5 x 16 with its washer in from the tip side, through the finger into the steel nut.
4. Close the hand until the pads touch lightly, press them together, and only then tighten the two M5.

### 9b. First check by hand

![Step 9: Fully open, seen from the front](guide/step_09c.jpg)

*Fully open, seen from the front. Both fingers stand the same distance from the middle.*

1. Move the hand by hand from closed to open and back. There is still no spring in it.
2. Measure the opening between the pads when the hand is closed, about half open and fully open.
3. Look at rim guard, lever plates and shell on the way. Nothing may touch the moving parts.
4. One end of the closed pads stands more than 0.5 mm open: lay kitchen foil, folded to 0.1 mm, under one end of a finger foot. Tips apart, under the outer end. Lower ends apart, under the inner end. 0.1 mm moves the tip about 0.2 mm.
5. One closed finger stands more than 0.5 mm higher than the other: sand its top.

**Good when:** The two pads meet in the middle over their full length. Fully open the hand measures 138 to 142 mm. The distances of both fingers from the middle always differ by 2 mm at most.

## Step 10: Board

**40 min**

> [!WARNING]
> Only a board that has passed its [bench tests](../../electrical/olga_board/README.md#first-power-on-step-by-step) goes in. Never push a plug in or pull it out while the 24 V are on. From now on the motor stays plugged into the board: the brake works only like this.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Board, soldered and tested | 1 | [board page](../../electrical/olga_board/README.md) |

**Tools:** clear varnish and tape · polyimide tape in strips of 5 mm · tweezers · meter · 24 V bench supply with a current limit · feeler gauge · needle file · bench cable

### 10a. Board and plugs

![Step 10: The strip along the front edge gets the varnish](guide/step_10b.jpg)

*The strip along the front edge gets the varnish. R11 carries the thermal fuse.*

1. Cover plugs and sockets with tape and spray a strip of 10 mm along the front edge of the tested board with clear varnish. Let it dry.
2. Connect the robot cable to the bench supply and switch the 24 V on. Measure in its 4 pin plug: +24 V between pin 1 and pin 2.
3. Switch the 24 V off and wait 10 seconds.
4. Hold the board behind the shell, USB socket on the side of the USB window.
5. Put both [JP1 shunts](../../electrical/olga_board/README.md#jumpers) on, the way your robot needs them. Push both plugs in, the 4 pin robot plug at the rear and the 6 pin motor plug in front of it.
6. [Bind the thermal fuse onto the resistor R11](../../electrical/olga_board/docs/THERMAL_FUSE.md#lay-it-on-r11) with two strips of polyimide tape. Its bent lead must not reach the middle of the holes in row 18, because the cam disc turns there and the lead carries 24 V.

### 10b. Board into the rails

![Step 10: Board](guide/step_10.jpg)

1. Hold the robot cable aside, so that it does not get under the board, and slide the board into its rails. If it is tight, take it out and file the thin ribs of the rails.
2. Lay the spare wire flat above the plugs, away from the motor plate.
3. Try a USB-C plug through the side window. It must go in.
4. Turn the cam by hand. A 0.3 mm feeler gauge passes between board and cam over the whole way. If not, the board is bent or not pushed to the rear.

**Good when:** Both plugs sit home, the thermal fuse lies firmly on R11, and nothing touches the cam.

## Step 11: Rear door, USB flap, trial run

**45 min, then 2 to 3 weeks until the metal cam arrives**

> [!WARNING]
> The command `trial link` is only for a hand without springs. Never connect a normal USB cable while the 24 V are on.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Rear Door](print/stl/Rear_Door.stl) | 1 | printed |
| 2 | [USB Flap](print/stl/USB_Flap.stl) | 1 | printed |
| 3 | [M3 x 8 countersunk screw](https://www.mcmaster.com/91294A128/) | 2 | bought |
| 4 | [M3 heat-set insert](https://www.mcmaster.com/94459A130/) | 2 | bought |

**Tools:** torque screwdriver · 2 mm hex key · soldering iron with an M3 insert tip · steel ruler · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · sandpaper 120 · knife · bench cable

**How tight:** M3 of the rear door: 0.2 N m.

### 11a. Rear door

![Step 11: Rear door, USB flap, trial run](guide/step_11.jpg)

![Step 11: The door from inside, with its two inserts and the tongue at the top](guide/step_11b.jpg)

*The door from inside, with its two inserts and the tongue at the top.*

1. Melt two M3 inserts into the lugs of the door, slowly, flush or up to 0.1 mm below, never proud. The wall beside them is thin. If it bulges, sand it flat.
2. Try the door. If it does not drop in, sand its edge.
3. Look inside: no wire lies between door and motor.
4. Hook the tongue in at the top, swing the door shut and fix it from the two narrow sides with M3 x 8. Its ribs hold the board.

### 11b. Trial run, no springs

![Step 11: Half open and empty, before you type trial link](guide/step_11c.jpg)

*Half open and empty, before you type trial link.*

1. Lay the hand on the table and move it by hand to about half open, with the 24 V off. Then keep your hands away from the arms.
2. Plug in the USB cable with its 5 V wire cut. Limit the 24 V to 1 A and switch them on.
3. [Type `trial link`](../../software/firmware_ak/README.md#c-first-run-without-springs). The hand closes first, then it opens. If it opens first, type `off`: the board has learned the wrong direction. Type `direction`, push the fingers by hand about 5 cm together, which turns the disc clockwise, and type `trial link` again.
4. Read the answer. It must say good, and the tightest place is 0.3 N m or less.
5. Type `trial link` once more, and `silent 1000` while it turns. Write the answer into the sheet of [test T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), line C5.
6. Switch the 24 V off, wait 10 seconds, and take the robot cable off the supply and the USB cable out.
7. Press the USB flap into its window. If it is too big, trim it with a knife.
8. The board said good: [order the metal cam](../ORDER_METAL.md#olga-link) now.

**Good when:** The gap round the door is the same everywhere, and the board says good.

## Step 12: Metal cam, first spring

**180 min**

> [!WARNING]
> Glasses on from the first spring to the end of step 13. A locked spring holds about 140 N, never look along it. Once a spring is on WORK, no finger goes between the arms or between the fingers of the hand: nobody has tried the brake yet. Do part b, c, d and step 13, part a, on one day, a locked spring must not wait overnight.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Cam Disc](drawings/cam_disc.pdf) | 1 | metal |
| 2 | [Closing spring](https://www.mcmaster.com/9657K517/) | 1, the other in step 13 | bought |
| 3 | [Spring Post](print/stl/Spring_Post.stl) | 1, the other in step 13 | printed |
| 4 | [Spring Tube](print/stl/Spring_Tube.stl) | 1, the other in step 13 | printed |
| | [Rubber strip for the grooves, new](https://www.mcmaster.com/1376N13-1376N134/) | 4 | bought |

**Tools:** torque screwdriver · safety glasses · vise that opens 115 mm, and cloth · spring block and hold block (printed bench tools) · two small flat screwdrivers, blade and shaft 2 mm thick · long cable ties, 292 x 4.8 mm · side cutter · strong rubber bands · two wood blocks, 50 mm high or more · hex keys 1.5, 2 and 2.5 mm · Loctite 243 · grease · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · bench cable · luggage scale

**How tight:** Cam M2.5: 0.45 N m, once more after the first 100 grips. Lever plates M4: 1.5 N m, 15 N on the luggage scale at 100 mm. Covers M2.5: only until they do not move. M3 x 50: 0.2 N m.

### 12a. Metal cam in, still without springs

![Step 12: The metal cam takes the place of the trial cam, dot on the side of the USB window](guide/step_12.jpg)

*The metal cam takes the place of the trial cam, dot on the side of the USB window.*

1. The glue of step 8 is 72 hours old now. Switch the 24 V off, wait 10 seconds, and take robot cable and USB cable out. The motor stays plugged into the board, because the turning motor feeds the brake.
2. Unscrew the two M3 x 50 and pull the front shell off to the front. Its glued bearings slide off the pins.
3. Put the hold block between the knuckles. Take off covers, lever plates, rim guard and trial cam.
4. Roll one of the two rollers through both grooves of the metal cam. If it sticks anywhere, send the cam back.
5. Rub a thin film of bearing grease into both grooves and wipe off what stands proud.
6. Put the metal cam on as in step 6, with four new rubber strips and still without Loctite. Then rim guard, lever plates, covers and front shell.
7. Take the hold block and the USB flap out, move the hand by hand over its whole way, and do the trial run of step 11 once more. Go on only when it closes first and the board says good.
8. Switch the 24 V off, wait 10 seconds, and take both cables out. Put the USB flap and the hold block in. Take front shell, covers, lever plates, rim guard and cam off again.

### 12b. Lock one spring in the vise

![Step 12: How to read the lock: the two flange edges, unrolled, seen from outside](guide/step_12b.jpg)

*How to read the lock: the two flange edges, unrolled, seen from outside.*

![Step 12: Locked in the vise, with the loose cable tie](guide/step_12c.jpg)

*Locked in the vise, with the loose cable tie. 8 mm of both flanges stand above the jaws.*

1. Glasses on. Look at the edges of the two flanges: the tube has an arrow between ONE line and TWO lines, the post has a single line. Over the TWO lines is LOCK, over the ONE line is WORK.
2. Put post, spring and tube together. Turn the post until its line stands two notches beyond the TWO lines, on the side away from the arrow. Only like this its two lugs find the open slots of the tube.
3. Set the parts into the vise, so that about 8 mm of both flanges stand above the jaws.
4. Close the vise slowly until the parts stop, with the jaws about 53 mm apart. If it gets hard at once at 80 mm, the lugs stand on the edge of the tube: open the vise and turn the post a little.
5. Put the two small screwdrivers into notches above the jaws. Turn the post along the arrow, two notches, until its line stands over the TWO lines (LOCK). There it stops.
6. Leave the vise closed. Put a long cable tie lengthwise round both flanges, beside the hole, and close it with about 12 mm of slack in the loop.
7. Open the vise slowly, until the lock holds and the jaws let go. The tie must still hang loose then, else close the vise again and take a longer loop.
8. Pull the tie tight, then take the spring out of the vise.

### 12c. Locked spring into its arms

![Step 12: The locked spring on its two studs, and the second tie round both arms](guide/step_12d.jpg)

*The locked spring on its two studs, and the second tie round both arms. The front walls of the arms are cut away here.*

**Careful:** While a spring is locked, never close the hand below 45 mm. The spring slips off its studs and jams.

1. Pull the arm set on the side of the USB window out to the front. Hold its arms on the table as if the hand was 20 to 30 mm open, and swing the outer arm away.
2. Lay the spring on the stud of the inner arm, the end with the post first, the cable tie on the side away from the middle of the hand.
3. Put a second long cable tie loosely round both arms, a little above half their length. Swing the outer arm back until its lower end is still 20 mm away.
4. Cut the tie round the flanges and pull it out. Now the lock and the second tie hold the spring.
5. Close the outer arm, its stud goes into the spring tube. Pull the second tie tight, until the spring sits firmly on both studs.
6. Push the arm set into its rear bearings again. Put the hold block between the knuckles and two rubber bands round both knuckles.
7. Put the metal cam on, this time with Loctite 243, then the rim guard. Now cut the tie round the arms and pull it out.
8. Put lever plates and covers on, with Loctite 243. Leave the front shell off, it would hide the lower flange of the spring.

### 12d. Let the lock go

![Step 12: The hand on its back with the spring block in](guide/step_12e.jpg)

*The hand on its back with the spring block in. Both screwdrivers reach the flanges through the gap between the arms.*

1. Look twice: the motor is plugged into the tested board, and the robot cable is connected to nothing.
2. Lay the hand on its back on two wood blocks, one under the shoulders and one under the foot, so that the cable hangs between them. Take the rubber bands and the hold block away.
3. Hold the foot with one hand. With the other hand push the spring block in from above, nose first, right below the fingers, until its stop touches the arms. The hand now stands 78 mm open.
4. Reach the two flanges from the front with the two screwdrivers, through the gap between the inner and the outer arm. Turn both together until the arrow stands in front and a notch of the lower flange shows in the gap.
5. Hold the lower flange still. Turn the upper one along the arrow, one notch at a time, two notches in all, until its line stands over the ONE line (WORK). There it stops.
   **Careful:** From now on the spring pushes with its full force, and only the spring block holds the hand open.
6. Hold the front shell only by its outside and push it on, behind the handle of the spring block. If it does not go on by hand, do not hammer: move the arms a little with a wood stick.
7. Lift the hand by its foot, put the two M3 x 50 in from the rear, and clamp the foot softly in the vise, with cloth in the jaws.
8. Pull the spring block out slowly by its handle, your other hand away from the gripper. The spring closes the hand, and the motor should brake it.

**Good when:** The line of the upper flange stands over the ONE line, and the hand creeps shut until the pads meet. If it snaps shut, stop, leave it closed, and go to ["When something is wrong"](#when-something-is-wrong) at the end of the guide.

## Step 13: First tests on the bench

**180 min**

> [!WARNING]
> Glasses on. Open the hand only with the two loops of string or the spring block, never with your fingers, and only while the motor is plugged into the board. Never reach between open fingers while the 24 V are on: when the motor electronics fail, the hand snaps shut in about 0.2 s and nothing stops it.

| No. | Part | Pieces | From |
|---|---|---|---|
| | Spring, post and tube for the second side | 1 each | step 12 |

**Tools:** safety glasses · a second person, or a fixed hook · strong string · stick 100 mm long, on a string · long pliers · luggage scale · foam block 60 mm wide · phone for slow motion video · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · all tools of step 12 · bench cable

### 13a. Brake test with one spring, no power

![Step 13: The hand for the first brake test: one spring, on the side of the USB window](guide/step_13.jpg)

*The hand for the first brake test: one spring, on the side of the USB window.*

1. The foot stands softly clamped in the vise, the hand is closed. The motor is plugged into the board, the robot cable is connected to nothing, no USB cable is in.
2. Look with a lamp: no cable tie is left on the spring, and its line stands over the ONE line.
3. Lay one loop of string round each finger. Pull the fingers slowly apart to 100 mm, and let a second person put the stick between the pads with pliers. Alone, tie one loop to a fixed hook.
4. Stand aside and pull the stick out with its string from 2 m away. The hand must creep shut in about 0.7 seconds (calculated). Film it. Under 0.3 seconds the brake does not work: stop. Sheet: [test T06, stage 1](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power).
5. Do it five times. One snap is enough to stop: leave the hand closed and take the spring out as in ["Change a spring"](DESIGN.md#service).

### 13b. Lock the first spring again and take the drive off

![Step 13: Without the front shell you reach the flanges and the drive](guide/step_13b.jpg)

*Without the front shell you reach the flanges and the drive.*

1. Lay the hand on its back on the two wood blocks. Pull the fingers apart to about 60 mm with the two loops, and let the second person hold the foot and push the spring block in until its stop.
2. Lift the hand by its foot, take the two M3 x 50 out, and pull the front shell off.
3. Hold the lower flange of the first spring still and turn the upper one against the arrow, two notches, until its line stands over the TWO lines (LOCK).
4. Pull the spring block out by its handle. The hand stops by itself at about 60 mm, because the locked spring gets no longer.
5. Push the arms together from outside to 50 mm. Put the hold block between the knuckles and two rubber bands round both knuckles.
   **Careful:** When the lever plates come off, nothing brakes the hand any more. Only the lock holds the first spring.
6. Take off covers and lever plates. At once put a long cable tie tightly round both arms of the first side, a little above half their length.
7. Take off rim guard, cam, rubber bands and hold block. Pull both arm sets out to the front and lay the first one aside.

### 13c. Second spring in

![Step 13: Both springs are in, one between the arms of each side](guide/step_13c.jpg)

*Both springs are in, one between the arms of each side.*

1. Lock the second spring in the vise and put it into the other arm set, as in step 12, parts b and c.
2. Push both sets into their rear bearings and build the hand up as in step 12, until the spring block is in and the hand stands 78 mm open.
3. Turn BOTH springs to the ONE line (WORK).
4. Put the front shell on with its two screws, hold the hand by its foot, and pull the spring block out slowly by its handle. The hand must creep shut.
5. Go through the list ["Check by hand, before any power"](#check-by-hand-before-any-power) at the end of the guide.
6. Lay the hand loose on the table. Tie one fingertip to a fixed hook and pull the other one with the luggage scale. [Test T01, part B](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power), has the two forces that are right.

### 13d. First run with power

![Step 13: The finished hand, about half open](guide/step_13d.jpg)

*The finished hand, about half open.*

1. Clamp the foot softly again. Connect supply and USB cable, 24 V with a limit of 1 A. Nothing is between the fingers, all hands are away.
2. [Type `home link`](../../software/firmware_ak/README.md#e-all-springs-in-home). The fingers close gently, open slowly, close until the pads meet, and open again. It takes 13 to 19 seconds.
3. Type `status`. It must show springs between 0.7 and 1.3 x drawing.
4. Do the first slow moves and park the hand: [test T07, part A](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass).
5. Do the brake test with both springs and a power cut: [test T06, stages 2 and 3](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power). The hand must creep shut every time.
6. Parts B and C of test T07 wait for another day, before the robot: about two hours.

**Good when:** The hand creeps shut every time. If it snaps shut even once, stop and take the springs out.

## Step 14: Robot plate on the robot

**10 min**

> [!WARNING]
> The robot stands still, its stop button is pressed and its tool power is off. An older UR5 (CB3) has threads of only 6 mm: grind the four screws to 9.0 mm for it. CR3, UR3e and UR5e have 8 mm by their manuals.

![Step 14: Robot plate on the robot](guide/step_14.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Robot Plate](drawings/robot_plate.pdf) | 1 | metal |
| 2 | [Centering Ring](print/stl/Centring_Ring.stl) | 1 | printed |
| 3 | [M6 x 10 low head screw](https://www.mcmaster.com/93070A141/) | 4 | bought |
| 4 | [Pin 6 x 12](https://www.mcmaster.com/98380A149/) | 1 | bought |

**Tools:** 4 mm hex key · sandpaper 1000 · caliper · luggage scale for the 5 N m

**How tight:** M6: 5 N m, crosswise.

1. Measure how deep the threads of your robot flange are. 7 mm or more is good, the screws go 6.3 mm in.
2. Press the 6 mm pin into the robot plate until 5.0 to 5.5 mm stand out on the side of the robot.
3. Rub the pin with 1000 grit paper until it slides into the robot flange by hand. Its hole there has a floor, a pressed pin never comes out again.
4. Push the printed ring into the round recess of the flange, by hand too. Sand it if it does not go in.
5. Lay the plate on, pockets up, and fix it with four M6 x 10 low head screws. It stays on the robot, OLGA Rail and OLGA Iris fit on it too.

**Good when:** The plate lies flat on the flange, no light shows under it.

## Step 15: Gripper onto the robot plate

**10 min**

> [!WARNING]
> Tool power off, no part in the fingers, nobody under the hand. Do not pull the foot down with the screws. The body is made for 50 N from the side at a fingertip, a printed shell starts to yield at about 125 N (calculated).

![Step 15: Gripper onto the robot plate](guide/step_15.jpg)

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [M4 x 10 countersunk screw](https://www.mcmaster.com/91294A190/) | 4 | bought |

**Tools:** torque screwdriver · 2.5 mm hex key · Loctite 222 · meter · kitchen foil · cable tie or tape

**How tight:** M4: 1.0 N m, crosswise.

1. Close the hand. Put the foot over the plate, cable to the rear. It must sit flat without force.
2. Look past each side screw. Fill a gap between shell and plate with strips of aluminum foil, else the screw bends the wall for as long as the hand is mounted.
3. Put in four new M4 x 10 from the two narrow sides, each with a small drop of Loctite 222.
4. [Check the port of the robot](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power) once with a meter, by pin number: +24 V on pin 5, GND on pin 8. Then switch the tool power off and wait 10 seconds.
5. Plug the cable in. Lay the rest in a flat coil beside the foot and tie it there. Never tie it to the arm behind the last joint, it would wind up and tear.
6. Set the collision limit of the robot to the lowest force that it offers.
7. Go on with ["First run on the robot"](#first-run-on-the-robot) below the steps.
8. After one day and after one week, tighten again: these four, the two M3 x 8 of the door and the two M5 of the fingers, each at the value of its step.

**Good when:** The foot sits flush all round. When the tool power comes on, nothing moves. The hand never homes by itself: send the command for it, with everybody's hands away.

# Good to know

## Check by hand, before any power

Do this in step 13, when both springs are in and before the first run. Power off, robot cable out, the motor plugged into the board. Wear glasses. Open the hand only with the two loops of string. One "no" means: do not switch on.

- [ ] On both springs the line of the upper flange stands over the ONE line (WORK). No cable tie is left on them.
- [ ] The hand creeps shut by itself from 50 mm when you let the string loops go. Nobody holds it.
- [ ] The fingers move over the whole way without a hard spot.
- [ ] The two pads meet over their full length.
- [ ] No wire touches the cam, the arms or the motor plate.
- [ ] Every screw is tight. Paint a line across head and part, so you see later if one has turned.

## The first tests, in this order

Do not change the order. Each line makes the next one less dangerous. Every test has its own page with a sheet to fill in: [test plan](../../dev/tests/README.md).

| When | Test |
|---|---|
| Before step 1 | [Motor alone, T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part A, and [board alone, T05](../../dev/tests/protocols/1_before_power.md#t05-board-on-the-bench), parts A, C, D and E |
| Step 3a | T02, part B, and [how hard the motor pushes, T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) |
| Step 3 | T05, part G: motor on the board, no springs |
| Step 10a | T05, parts B and F: the robot cable |
| Step 13a | [Brake test, T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), stage 1: one spring, no power |
| Step 13c | [T01, part B](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power): checks with both springs |
| Step 13d | [First run, T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A, then T06, stages 2 and 3, then T07, parts B and C |
| Before the robot | [Force](../../dev/tests/protocols/4_force.md), and [power cut with a part](../../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut) |

## First run on the robot

**First a grip from your PC,** on the bench: [the first 10 minutes](../../software/README.md#the-first-10-minutes). Then the robot:

1. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md).
2. Set the speed of the robot to 10 % and its collision limit to the lowest force that it offers. 150 N from the side can crack a printed shell (calculated).
3. Everybody's hands are away. Switch the tool power on. Nothing moves, the hand never looks for its ends by itself.
4. Send the command for homing. **The fingers move.**
5. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
6. Teach the pose for the width of the part. The tips stand about 20 mm farther from the robot when closed than when fully open.
7. Touch a soft block with 30 N or less, and lift it 50 mm.
8. In a bin: foam on the wall for the first try, and at most 50 N from the side at a fingertip. See [T19](../../dev/tests/protocols/6_slip_and_bin.md#t19-bump-against-a-bin-wall).

**Before you reach between the fingers,** put a block between the knuckles with long pliers, 5 mm smaller than the opening. Switch the tool power off. Only then reach in. Take your hands out first, then the block, with the pliers.

**For a long wait** with people near, close the hand. In a running program it can also wait parked, fully open, or at <!--=link.wait_opening_mm-->60<!--/--> mm or less. A knock can release a parked hand, so nobody reaches in.

<!-- source: 20 mm: numbers link.tip_closed_mm and link.tip_open_mm. 10 %, 30 N, 50 N: SAFETY.md. 150 N: strength runs of the printed shells -->

## Five rules for the whole build

1. **Inserts: 240 °C, slow and straight.** Let the brass sink in by its own heat. Stop 0.2 mm before it is flush, then press it home with a cold flat bar. An insert that stands out keeps two parts apart, one that sits too deep gets pulled out by its screw.
2. **Glue: only where the step says it, and thin.** Clean both faces with alcohol. In a bearing seat the glue goes on the outer ring only.
3. **Torque: use the value of the step, never more.** Plastic under a screw head slowly gives way. A tighter screw does not hold better, it breaks the part.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) on the screws of motor, cam and lever plates. Loctite 222 (purple) on the four side screws of the foot. None on screws in plastic inserts, it can crack plastic.
5. **Dust: keep it out of the bearings.** Drill, sand and clean the printed parts before the first bearing comes out of its bag. Carbon fiber dust grinds. Sand wet or with a dust mask.

**Two high torques:** 1.5 N m (lever plates) is a push of 15 N, 100 mm away from the screw. 5 N m (robot plate) is a push of 50 N there. A luggage scale shows you these forces.

## What holds a spring, at every moment

| When | Line of the post stands over | What holds it |
|---|---|---|
| From the vise until it lies between its arms | TWO lines, LOCK | the lock, and a long cable tie round both flanges |
| While its arms go into the shell | TWO lines, LOCK | the lock, and a long cable tie round both arms |
| Until the spring block is in | TWO lines, LOCK | the lock, and the hold block keeps the arms apart |
| Until the front shell is on | ONE line, WORK | the spring block, with its handle in front |
| After you pulled the spring block out | ONE line, WORK | nothing, the hand closes. The motor and the board should brake it |

**Why the cable tie needs 12 mm of slack:** the spring gets nearly 6 mm longer until the lock holds it, and the tie runs along it twice. A tie that is too short stops the spring in the one place where the lock can still turn open.

## Print these bench tools first

The files are on the page [Print the parts](../PRINT.md#olga-link).

| Tool | What it is for |
|---|---|
| **Cam Trial** | The trial cam for steps 6 to 11. Its grooves are a little wider than those of the metal cam. Never use it with springs or for work |
| **Spring Block** | A flat wedge with a long handle. It holds the hand 78 mm open while you turn the springs from LOCK to WORK or back. You hold it by the handle, so no hand comes between the knuckles |
| **Hold Block** | 54 mm wide. It holds the hand 50 mm open while there is no spring in it, or a locked one |
| **Arm Jig** | Holds both arms of one side while the glue sets, so the pins stand at the right distance and square |
| **Pin Gauge** | Shows how far each pin stands out of its part |

<!-- source: mechanical/link/tools.py -->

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
| Brake | Short brake test, see [T21](../../dev/tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |
| Bearings | Feel the play at the fingertip. Change a bearing that is rough or loose | when the play grows |

Nobody has run this hand yet, so nobody knows how long the parts live. Write down what you see.

<!-- source: 10,000: dev/tests/protocols/7_wear_and_samples.md, T21 step 6. Grease and grooves: our guess, no test yet -->

How to change the board, the motor, a spring or a finger: [Service](DESIGN.md#service).

## When something is wrong

| What you see | Why | What to do |
|---|---|---|
| A pin or bearing does not go into its printed hole | The printer makes holes small | Drill by hand with the real size. Do not press with force, an arm splits between its layers |
| A bearing turns roughly after gluing | Glue inside, or the seat is too tight | Push it out at once while the glue is soft. Take a new one |
| The front shell leaves a gap | One bearing sits crooked, or a pin stands too far out | Take the shell off and look. Never pull the gap closed with the screws |
| One finger runs ahead of the other | The cam sits half a turn wrong, or a roller is not in its groove | Lever plates off, hand 50 mm open, dot on the side of the USB window, then step 7 again |
| The hand is hard to move at one place | A screw head or a wire touches the cam, or the groove has a burr | Turn slowly, find the place, look inside with a lamp |
| The hand does not close by itself | A spring is still on LOCK (its line stands over the TWO lines), or something rubs | Look at the lines from the front, with a lamp, no finger between the arms. Then take the springs out as in [Change a spring](DESIGN.md#service) and look for the hard spot |
| It snaps shut, even once | The brake does not work | Leave it closed. Take the springs out as in [Change a spring](DESIGN.md#service): the spring block opens the hand, never your fingers. Then test the [board](../../electrical/olga_board/README.md) again |
| Homing stops with "travel or springs do not fit" | It was homed as the other hand, or a spring is missing | Look at the springs, then type `home link` |
| It does not stay parked | Dirt or wear at the cam | Clean the grooves. The motor holds the hand open until then, and without 24 V it closes |
| The fingertips have play | A finger screw is loose, or a bearing moves in its seat | Tighten the finger screw. If it stays, glue the bearing again |
| The board or the motor is new | The board does not know yet which way its motor turns. It would stop the first `home` with a fault | Teach it first: [A new board or a new motor in a finished hand](../../software/firmware_ak/DETAILS.md#a-new-board-or-a-new-motor-in-a-finished-hand) |

All messages of the board: [Firmware](../../software/firmware_ak/README.md).
